import type { AppDatabaseSnapshot, SemesterPack } from '../types';

export function createEmptySnapshot(): AppDatabaseSnapshot {
  return {
    semesters: [],
    subjects: [],
    units: [],
    topics: [],
    labAssignments: [],
    assessments: [],
    notes: [],
    attachments: [],
    timetableSlots: [],
    attendanceLogs: [],
    portalTrackers: [],
    mcqBanks: [],
    mcqQuestions: [],
    mcqAttempts: [],
  };
}

/**
 * Validates that a Semester Pack belongs to the 3-Year BCA (Science) track (Semesters 1–6 only).
 */
export function validateSemesterPack(pack: SemesterPack): { valid: boolean; errors: string[] } {
  const errors: string[] = [];
  if (pack.degreeTrack !== 'BCA_SCIENCE_3YR') {
    errors.push('Unsupported degree track: expected BCA_SCIENCE_3YR');
  }
  if (!pack.semester || pack.semester.yearNumber < 1 || pack.semester.yearNumber > 3) {
    errors.push('Only 3-Year BCA (Years 1–3, Semesters 1–6) packs are supported.');
  }
  if (!pack.semester || pack.semester.semesterNumber < 1 || pack.semester.semesterNumber > 6) {
    errors.push('Semester number must be between 1 and 6.');
  }
  if (!Array.isArray(pack.subjects) || pack.subjects.length === 0) {
    errors.push('Semester pack must contain at least one subject.');
  }
  return { valid: errors.length === 0, errors };
}

/**
 * Idempotently imports a Semester Pack into an AppDatabaseSnapshot without overwriting
 * existing user progress (marks, topic statuses, notes, or prior semesters).
 */
export function importSemesterPack(
  current: AppDatabaseSnapshot,
  pack: SemesterPack,
): AppDatabaseSnapshot {
  const validation = validateSemesterPack(pack);
  if (!validation.valid) {
    throw new Error(`Invalid Semester Pack: ${validation.errors.join('; ')}`);
  }

  const upsertById = <T extends { id: string }>(existing: T[], incoming: T[]): T[] => {
    const existingIds = new Set(existing.map((e) => e.id));
    const additions = incoming.filter((item) => !existingIds.has(item.id));
    return [...existing, ...additions];
  };

  // For seed-owned structural records (semesters & mock banks), refresh metadata on pack upgrade
  // while strictly preserving user-modified (dirty) records and any custom entries.
  const upgradeSeedMeta = <T extends { id: string; dirty?: boolean }>(
    existing: T[],
    incoming: T[],
  ): T[] => {
    const incomingMap = new Map(incoming.map((i) => [i.id, i]));
    const updated = existing.map((item) => {
      const fresh = incomingMap.get(item.id);
      if (fresh && !item.dirty) {
        return { ...item, ...fresh, dirty: false };
      }
      return item;
    });
    const existingIds = new Set(existing.map((e) => e.id));
    const additions = incoming.filter((item) => !existingIds.has(item.id));
    return [...updated, ...additions];
  };

  // Drop obsolete legacy v1.0.0 single-CET bank when upgrading to the v1.1.0 50-mock catalog
  // (only if the user has not dirtied it and new banks exist).
  const incomingBankIds = new Set(pack.mcqBanks.map((b) => b.id));
  const filteredExistingBanks =
    incomingBankIds.size >= 10
      ? current.mcqBanks.filter(
          (b) => b.id !== 'bank-sem1-cet-100' || incomingBankIds.has(b.id) || b.dirty,
        )
      : current.mcqBanks;

  return {
    semesters: upgradeSeedMeta(current.semesters, [{ ...pack.semester, dirty: false }]),
    subjects: upsertById(
      current.subjects,
      pack.subjects.map((s) => ({ ...s, dirty: false })),
    ),
    units: upsertById(
      current.units,
      pack.units.map((u) => ({ ...u, dirty: false })),
    ),
    topics: upsertById(
      current.topics,
      pack.topics.map((t) => ({ ...t, dirty: false })),
    ),
    labAssignments: upsertById(
      current.labAssignments,
      pack.labAssignments.map((l) => ({ ...l, dirty: false })),
    ),
    assessments: upsertById(
      current.assessments,
      pack.assessments.map((a) => ({ ...a, dirty: false })),
    ),
    notes: upsertById(
      current.notes,
      pack.notes.map((n) => ({ ...n, dirty: false })),
    ),
    attachments: current.attachments,
    timetableSlots: upsertById(
      current.timetableSlots,
      pack.timetableSlots.map((t) => ({ ...t, dirty: false })),
    ),
    attendanceLogs: current.attendanceLogs,
    portalTrackers: upsertById(
      current.portalTrackers,
      pack.portalTrackers.map((p) => ({ ...p, dirty: false })),
    ),
    mcqBanks: upgradeSeedMeta(
      filteredExistingBanks,
      pack.mcqBanks.map((b) => ({ ...b, dirty: false })),
    ),
    mcqQuestions: upsertById(
      current.mcqQuestions,
      pack.mcqQuestions.map((q) => ({ ...q, dirty: false })),
    ),
    mcqAttempts: current.mcqAttempts,
  };
}
