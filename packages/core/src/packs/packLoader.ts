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
    videoProgress: [],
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

  // Upgrade lab assignments non-destructively: keep marks, signatures, and user notes,
  // while attaching newly added v1.3+ diagram references (`visualIds`) and updated viva Q&A.
  const incomingLabMap = new Map(pack.labAssignments.map((l) => [l.id, l]));
  const existingLabIds = new Set(current.labAssignments.map((l) => l.id));
  const mergedLabs = [
    ...current.labAssignments.map((lab) => {
      const fresh = incomingLabMap.get(lab.id);
      if (!fresh) return lab;
      return {
        ...lab,
        title: !lab.dirty ? fresh.title : lab.title,
        workbookRef: !lab.dirty ? fresh.workbookRef : lab.workbookRef,
        visualIds: fresh.visualIds ?? lab.visualIds,
        vivaQa: fresh.vivaQa?.length ? fresh.vivaQa : lab.vivaQa,
      };
    }),
    ...pack.labAssignments
      .filter((l) => !existingLabIds.has(l.id))
      .map((l) => ({ ...l, dirty: false })),
  ];

  // Upgrade MCQ questions non-destructively: keep user spaced-repetition stats & bookmarks,
  // while attaching newly added v1.3+ diagram references (`visualId`).
  const incomingQMap = new Map(pack.mcqQuestions.map((q) => [q.id, q]));
  const existingQIds = new Set(current.mcqQuestions.map((q) => q.id));
  const mergedQuestions = [
    ...current.mcqQuestions.map((q) => {
      const fresh = incomingQMap.get(q.id);
      if (!fresh) return q;
      return {
        ...q,
        visualId: fresh.visualId !== undefined ? fresh.visualId : q.visualId,
      };
    }),
    ...pack.mcqQuestions
      .filter((q) => !existingQIds.has(q.id))
      .map((q) => ({ ...q, dirty: false })),
  ];

  // Seed initial P.E. baseline logs (e.g. 5 completed Semester I sessions out of 15 base / 10 required)
  // ONLY if the user has zero existing P.T. attendance logs (including soft-deleted ones).
  const hasAnyPtLog = current.attendanceLogs.some((l) => l.subjectId === 'sub-pt');
  const seededAttendanceLogs =
    !hasAnyPtLog && pack.initialAttendanceLogs && pack.initialAttendanceLogs.length > 0
      ? [
          ...current.attendanceLogs,
          ...pack.initialAttendanceLogs.map((l) => ({ ...l, dirty: false })),
        ]
      : current.attendanceLogs;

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
    labAssignments: mergedLabs,
    assessments: upsertById(
      current.assessments,
      pack.assessments.map((a) => ({ ...a, dirty: false })),
    ),
    notes: upgradeSeedMeta(
      current.notes,
      pack.notes.map((n) => ({ ...n, dirty: false })),
    ),
    attachments: current.attachments,
    timetableSlots: upsertById(
      current.timetableSlots,
      pack.timetableSlots.map((t) => ({ ...t, dirty: false })),
    ),
    attendanceLogs: seededAttendanceLogs,
    portalTrackers: upsertById(
      current.portalTrackers,
      pack.portalTrackers.map((p) => ({ ...p, dirty: false })),
    ),
    mcqBanks: upgradeSeedMeta(
      filteredExistingBanks,
      pack.mcqBanks.map((b) => ({ ...b, dirty: false })),
    ),
    mcqQuestions: mergedQuestions,
    mcqAttempts: current.mcqAttempts,
    videoProgress: current.videoProgress ?? [],
  };
}
