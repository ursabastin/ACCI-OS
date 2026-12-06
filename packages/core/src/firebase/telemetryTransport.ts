import {
  collection,
  deleteDoc,
  doc,
  getDoc,
  getDocs,
  limit,
  orderBy,
  query,
  setDoc,
  where,
  type Firestore,
} from 'firebase/firestore';
import type {
  ActivityEvent,
  ActivityEventType,
  AppDatabaseSnapshot,
  ClassNotice,
  NoticeCategory,
  RoleGrant,
  SubjectTelemetryStat,
  TelemetrySummary,
  UserRole,
} from '../types';
import { computePtAttendanceStats, computeSemesterSgpa } from '../sgpa/calculator';
import { generateUuidV7 } from '../utils/uuid';
import { normalizeBatch, stripUndefined } from './firestoreTransport';

export function normalizeEmail(email: string | null | undefined): string {
  return String(email ?? '').trim().toLowerCase();
}

/**
 * Resolves the signed-in user's role grant from `role_grants/{emailLower}`.
 * Returns null (meaning standard 'student') if no active grant exists or if offline.
 */
export async function fetchUserRoleGrant(
  firestore: Firestore,
  email: string | null | undefined,
): Promise<RoleGrant | null> {
  const emailLower = normalizeEmail(email);
  if (!emailLower) return null;
  try {
    const ref = doc(firestore, 'role_grants', emailLower);
    const snap = await getDoc(ref);
    if (!snap.exists()) return null;
    const d = snap.data();
    const grant: RoleGrant = {
      email: String(d.email ?? emailLower).toLowerCase(),
      role: (d.role === 'admin' || d.role === 'teacher' ? d.role : 'student') as UserRole,
      displayName: String(d.displayName ?? '').trim() || emailLower.split('@')[0] || 'Member',
      department: d.department ? String(d.department) : undefined,
      assignedSubjects: Array.isArray(d.assignedSubjects)
        ? d.assignedSubjects.map(String).slice(0, 12)
        : ['ALL'],
      active: Boolean(d.active),
      grantedBy: String(d.grantedBy ?? ''),
      createdAt: Number(d.createdAt ?? Date.now()),
      updatedAt: Number(d.updatedAt ?? Date.now()),
    };
    return grant.active ? grant : null;
  } catch {
    return null;
  }
}

/**
 * Computes a compact (~1.5 KB) `TelemetrySummary` directly from the local `AppDatabaseSnapshot`.
 * Never includes private notes, raw classroom text, or personal photos.
 */
export function computeStudentTelemetrySummary(
  snapshot: AppDatabaseSnapshot,
  meta: {
    uid: string;
    email: string;
    displayName: string;
    role: UserRole;
    batch: string;
    platform: 'windows' | 'android' | 'ios' | 'web';
    appVersion: string;
    totalCatalogVideos?: number;
    teacherStats?: {
      teacherSessions: number;
      noticesPublished: number;
      lastReviewedBatch: string;
      subjectsInspected: string[];
    };
  },
  nowMs = Date.now(),
): TelemetrySummary {
  const activeSubjects = snapshot.subjects.filter((s) => !s.deletedAt);
  const activeTopics = snapshot.topics.filter((t) => !t.deletedAt);
  const activeLabs = snapshot.labAssignments.filter((l) => !l.deletedAt);
  const completedAttempts = snapshot.mcqAttempts.filter(
    (a) => !a.deletedAt && a.status === 'completed',
  );
  const activeVideos = (snapshot.videoProgress ?? []).filter((v) => !v.deletedAt);

  const sgpaReport = computeSemesterSgpa(
    activeSubjects,
    snapshot.assessments,
    activeLabs,
    'SPPU_80_O',
  );

  const topicsCompleted = activeTopics.filter(
    (t) => t.status === 'revised' || t.status === 'exam_ready',
  ).length;
  const topicsLearning = activeTopics.filter((t) => t.status === 'learning').length;

  const labsSigned = activeLabs.filter((l) => l.signedStatus === 'signed').length;
  const labsExecuted = activeLabs.filter(
    (l) => l.signedStatus === 'executed' || l.signedStatus === 'signed',
  ).length;

  const mcqQuestionsAnswered = completedAttempts.reduce(
    (acc, a) => acc + (a.attemptedCount || 0),
    0,
  );
  const mcqAvgAccuracyPct =
    completedAttempts.length > 0
      ? Number(
          (
            completedAttempts.reduce((acc, a) => acc + (a.accuracyPct || 0), 0) /
            completedAttempts.length
          ).toFixed(1),
        )
      : 0;

  const videosTotal = meta.totalCatalogVideos ?? 110;
  const videosCompleted = activeVideos.filter((v) => v.isCompleted).length;
  const totalWatchMinutes = Math.round(
    activeVideos.reduce((acc, v) => acc + (v.watchedSeconds || 0), 0) / 60,
  );
  const totalSkipAttempts = activeVideos.reduce((acc, v) => acc + (v.skipAttempts || 0), 0);

  const ptLogs = snapshot.attendanceLogs.filter(
    (l) => !l.deletedAt && l.subjectId === 'sub-pt',
  );
  const ptAttended = ptLogs.filter((l) => l.status === 'present').length;
  const ptMissed = ptLogs.filter((l) => l.status === 'absent').length;
  const ptStats = computePtAttendanceStats(ptAttended, ptMissed);

  const iksTracker = snapshot.portalTrackers.find(
    (p) => !p.deletedAt && p.subjectId === 'sub-iks',
  );
  const iksPct =
    iksTracker && iksTracker.totalLessons > 0
      ? Math.min(100, Math.round((iksTracker.completedLessons / iksTracker.totalLessons) * 100))
      : 0;

  const bankSubjectMap = new Map<string, string>();
  for (const bank of snapshot.mcqBanks) {
    if (bank.subjectId) bankSubjectMap.set(bank.id, bank.subjectId);
  }
  const topicSubjectMap = new Map<string, string>();
  for (const t of activeTopics) {
    topicSubjectMap.set(t.id, t.subjectId);
  }

  const courseBySub = new Map(sgpaReport.courses.map((c) => [c.subjectId, c]));

  const subjectBreakdown: SubjectTelemetryStat[] = activeSubjects
    .slice(0, 12)
    .map((sub) => {
      const subTopics = activeTopics.filter((t) => t.subjectId === sub.id);
      const subTopicsDone = subTopics.filter(
        (t) => t.status === 'revised' || t.status === 'exam_ready',
      ).length;
      const subLabs = activeLabs.filter((l) => l.subjectId === sub.id);
      const subLabsSigned = subLabs.filter((l) => l.signedStatus === 'signed').length;
      const subAttempts = completedAttempts.filter(
        (a) => bankSubjectMap.get(a.bankId) === sub.id,
      );
      const subMcqAcc =
        subAttempts.length > 0
          ? Math.round(
              subAttempts.reduce((acc, a) => acc + (a.accuracyPct || 0), 0) /
                subAttempts.length,
            )
          : 0;
      const subVideosDone = activeVideos.filter(
        (v) => v.isCompleted && topicSubjectMap.get(v.topicId) === sub.id,
      ).length;
      const evalRow = courseBySub.get(sub.id);

      return {
        subjectId: sub.id,
        courseCode: sub.courseCode,
        shortName: sub.shortName,
        topicsTotal: subTopics.length,
        topicsDone: subTopicsDone,
        labsTotal: subLabs.length,
        labsSigned: subLabsSigned,
        mcqAttempted: subAttempts.reduce((acc, a) => acc + (a.attemptedCount || 0), 0),
        mcqAccuracyPct: subMcqAcc,
        videosTotal: sub.isGraded ? subTopics.length : 0,
        videosCompleted: subVideosDone,
        theoryTotal50: evalRow?.theoryTotal ?? 0,
        practicalTotal50: evalRow?.practicalTotal ?? null,
      };
    });

  return {
    uid: meta.uid,
    email: normalizeEmail(meta.email),
    displayName: (meta.displayName || '').trim().slice(0, 80) || 'Student',
    role: meta.role,
    batch: normalizeBatch(meta.batch),
    platform: meta.platform,
    appVersion: (meta.appVersion || '1.5.0').slice(0, 24),
    lastActiveAt: nowMs,
    updatedAt: nowMs,
    projectedSgpa: Number(Math.min(10, Math.max(0, sgpaReport.sgpa)).toFixed(2)),
    overallPct: Number(Math.min(100, Math.max(0, sgpaReport.overallPct)).toFixed(1)),
    topicsTotal: activeTopics.length,
    topicsCompleted,
    topicsLearning,
    labsTotal: activeLabs.length,
    labsSigned,
    labsExecuted,
    mcqAttemptsCount: completedAttempts.length,
    mcqQuestionsAnswered,
    mcqAvgAccuracyPct,
    videosTotal,
    videosCompleted,
    totalWatchMinutes,
    totalSkipAttempts,
    ptAttended: ptStats.attended,
    ptMissed: ptStats.missed,
    ptAtRisk: ptStats.isAtRisk,
    iksPct,
    subjectBreakdown,
    teacherSessions: meta.teacherStats?.teacherSessions ?? 0,
    noticesPublished: meta.teacherStats?.noticesPublished ?? 0,
    lastReviewedBatch: (meta.teacherStats?.lastReviewedBatch ?? 'ALL').slice(0, 16),
    subjectsInspected: (meta.teacherStats?.subjectsInspected ?? []).slice(0, 12),
  };
}

/**
 * Upserts the signed-in user's compact rollup doc to `telemetry_summary/{uid}`.
 */
export async function upsertTelemetrySummary(
  firestore: Firestore,
  summary: TelemetrySummary,
): Promise<void> {
  const ref = doc(firestore, 'telemetry_summary', summary.uid);
  await setDoc(ref, stripUndefined(summary));
}

/**
 * Appends a compact (< 500 bytes) behavior event to `activity_feed/{eventId}`.
 * Only Founder Admin can read `activity_feed`.
 */
export async function recordActivityEvent(
  firestore: Firestore,
  input: {
    uid: string;
    email: string;
    displayName: string;
    role: UserRole;
    eventType: ActivityEventType;
    targetId: string;
    detail: string;
    platform: 'windows' | 'android' | 'ios' | 'web';
  },
): Promise<ActivityEvent> {
  const now = Date.now();
  const id = generateUuidV7(now);
  const event: ActivityEvent = {
    id,
    uid: input.uid,
    email: normalizeEmail(input.email),
    displayName: (input.displayName || '').trim().slice(0, 80) || 'Member',
    role: input.role,
    eventType: input.eventType,
    targetId: String(input.targetId ?? '').slice(0, 120),
    detail: String(input.detail ?? '').slice(0, 180),
    platform: input.platform,
    createdAt: now,
  };
  await setDoc(doc(firestore, 'activity_feed', id), stripUndefined(event));
  return event;
}

/**
 * Lists all student telemetry rollups (`where('role', '==', 'student')`).
 * Allowed for Teachers AND Founder Admin per `firestore.rules`.
 */
export async function listStudentSummaries(
  firestore: Firestore,
): Promise<TelemetrySummary[]> {
  const q = query(
    collection(firestore, 'telemetry_summary'),
    where('role', '==', 'student'),
  );
  const snap = await getDocs(q);
  const out: TelemetrySummary[] = [];
  snap.forEach((docSnap) => {
    out.push(docSnap.data() as TelemetrySummary);
  });
  return out.sort((a, b) => b.lastActiveAt - a.lastActiveAt);
}

/**
 * Lists ALL telemetry summaries (students + teachers + admin).
 * Allowed ONLY for Founder Admin (`isAdmin()`).
 */
export async function listAllTelemetrySummaries(
  firestore: Firestore,
): Promise<TelemetrySummary[]> {
  const snap = await getDocs(collection(firestore, 'telemetry_summary'));
  const out: TelemetrySummary[] = [];
  snap.forEach((docSnap) => {
    out.push(docSnap.data() as TelemetrySummary);
  });
  return out.sort((a, b) => b.lastActiveAt - a.lastActiveAt);
}

/**
 * Lists the most recent activity events across all students and teachers.
 * Allowed ONLY for Founder Admin (`isAdmin()`).
 */
export async function listRecentActivityFeed(
  firestore: Firestore,
  limitCount = 120,
): Promise<ActivityEvent[]> {
  const q = query(
    collection(firestore, 'activity_feed'),
    orderBy('createdAt', 'desc'),
    limit(Math.min(300, Math.max(10, limitCount))),
  );
  const snap = await getDocs(q);
  const out: ActivityEvent[] = [];
  snap.forEach((docSnap) => {
    out.push(docSnap.data() as ActivityEvent);
  });
  return out;
}

/**
 * Lists all official class notices ordered newest-first (pinned sorted to top client-side).
 */
export async function listClassNotices(
  firestore: Firestore,
  limitCount = 50,
): Promise<ClassNotice[]> {
  const q = query(
    collection(firestore, 'class_notices'),
    orderBy('createdAt', 'desc'),
    limit(limitCount),
  );
  const snap = await getDocs(q);
  const out: ClassNotice[] = [];
  snap.forEach((docSnap) => {
    out.push(docSnap.data() as ClassNotice);
  });
  return out.sort((a, b) => {
    if (a.pinned !== b.pinned) return a.pinned ? -1 : 1;
    return b.createdAt - a.createdAt;
  });
}

/**
 * Publishes or updates an official class notice (Teacher or Admin only).
 */
export async function publishClassNotice(
  firestore: Firestore,
  input: {
    id?: string;
    title: string;
    body: string;
    category: NoticeCategory;
    targetBatch: 'ALL' | 'B1' | 'B2' | 'B3' | 'B4' | 'B5' | 'B6';
    subjectId: string;
    dueDateIso?: string;
    pinned?: boolean;
    authorUid: string;
    authorName: string;
    authorEmail: string;
    existingCreatedAt?: number;
  },
): Promise<ClassNotice> {
  const now = Date.now();
  const id = input.id || generateUuidV7(now);
  const notice: ClassNotice = {
    id,
    title: input.title.trim().slice(0, 140),
    body: input.body.trim().slice(0, 1200),
    category: input.category,
    targetBatch: input.targetBatch,
    subjectId: (input.subjectId || 'ALL').slice(0, 64),
    dueDateIso: (input.dueDateIso ?? '').trim().slice(0, 24),
    pinned: Boolean(input.pinned),
    authorUid: input.authorUid,
    authorName: input.authorName.trim().slice(0, 80) || 'Faculty',
    authorEmail: normalizeEmail(input.authorEmail),
    createdAt: input.existingCreatedAt ?? now,
    updatedAt: now,
  };
  await setDoc(doc(firestore, 'class_notices', id), stripUndefined(notice));
  return notice;
}

export async function deleteClassNotice(
  firestore: Firestore,
  noticeId: string,
): Promise<void> {
  await deleteDoc(doc(firestore, 'class_notices', noticeId));
}

/**
 * Admin-only RBAC Grant Management (`role_grants/{emailLower}`).
 */
export async function listRoleGrants(firestore: Firestore): Promise<RoleGrant[]> {
  const snap = await getDocs(collection(firestore, 'role_grants'));
  const out: RoleGrant[] = [];
  snap.forEach((docSnap) => {
    out.push(docSnap.data() as RoleGrant);
  });
  return out.sort((a, b) => b.updatedAt - a.updatedAt);
}

export async function upsertRoleGrant(
  firestore: Firestore,
  input: {
    email: string;
    role: UserRole;
    displayName: string;
    department?: string;
    assignedSubjects: string[];
    active: boolean;
    grantedBy: string;
    existingCreatedAt?: number;
  },
): Promise<RoleGrant> {
  const now = Date.now();
  const emailLower = normalizeEmail(input.email);
  const ref = doc(firestore, 'role_grants', emailLower);
  let createdAt = input.existingCreatedAt ?? now;
  if (!input.existingCreatedAt) {
    try {
      const existing = await getDoc(ref);
      if (existing.exists() && existing.data().createdAt) {
        createdAt = Number(existing.data().createdAt);
      }
    } catch {
      // ignore
    }
  }
  const grant: RoleGrant = {
    email: emailLower,
    role: input.role,
    displayName: input.displayName.trim().slice(0, 80) || emailLower.split('@')[0] || 'Member',
    department: input.department?.trim().slice(0, 80) || 'Computer Science',
    assignedSubjects:
      input.assignedSubjects.length > 0 ? input.assignedSubjects.slice(0, 12) : ['ALL'],
    active: Boolean(input.active),
    grantedBy: normalizeEmail(input.grantedBy),
    createdAt,
    updatedAt: now,
  };
  await setDoc(ref, stripUndefined(grant));
  return grant;
}

export async function revokeRoleGrant(
  firestore: Firestore,
  email: string,
): Promise<void> {
  const emailLower = normalizeEmail(email);
  await deleteDoc(doc(firestore, 'role_grants', emailLower));
}
