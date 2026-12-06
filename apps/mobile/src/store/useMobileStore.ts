import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Platform } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import NetInfo from '@react-native-community/netinfo';
import * as FileSystem from 'expo-file-system';
import * as ImagePicker from 'expo-image-picker';
import {
  FirestoreCloudTransport,
  TOPIC_VIDEOS,
  computeStudentTelemetrySummary,
  createEmptySnapshot,
  deleteClassNotice,
  evaluateWatchSample,
  fetchUserRoleGrant,
  generateUuidV7,
  importSemesterPack,
  listClassNotices,
  listStudentSummaries,
  publishClassNotice,
  recordActivityEvent,
  runDualSyncCycle,
  sha256Hex,
  subscribeToSyncCursor,
  upsertTelemetrySummary,
  type ActivityEventType,
  type AppDatabaseSnapshot,
  type Attachment,
  type AttendanceStatus,
  type ClassNotice,
  type CloudAuthUser,
  type LabSignedStatus,
  type McqAttempt,
  type McqQuestion,
  type MediaBlobAdapter,
  type Note,
  type NoticeCategory,
  type RoleGrant,
  type SemesterPack,
  type TelemetrySummary,
  type TopicMasteryStatus,
  type UserRole,
} from '@bca/core';
import sem1PackRaw from '@bca/core/seeds/sem1_fy.json';
import {
  fetchMobileUserProfile,
  formatMobileAuthError,
  getMobileFirestore,
  isMobileCloudReady,
  mobileResetPassword,
  mobileSignIn,
  mobileSignOut,
  mobileSignUp,
  subscribeMobileAuth,
  updateMobileUserProfile,
} from '../services/firebaseAuth';

const DB_KEY = 'bca_mobile_snapshot_v1';
const META_KEY = 'bca_mobile_meta_v2';
const NOTICES_KEY = 'bca_mobile_notices_v1';
const MEDIA_DIR = `${FileSystem.documentDirectory ?? ''}bca_media/`;
const APP_VERSION = '1.5.0';

export type MobileAvatarTone = 'moss' | 'clay' | 'ochre' | 'slate';

export interface MobileSyncMeta {
  deviceId: string;
  selectedBatch: string;
  division: string;
  rollNo: string;
  targetSgpa: number;
  avatarTone: MobileAvatarTone;
  defaultPaperMode: 'cream' | 'sepia';
  showLaunchSplash: boolean;
  lastPulledSeq: number;
  lastSyncAt: number | null;
  lastLog: string;
}

const DEFAULT_META: MobileSyncMeta = {
  deviceId: `${Platform.OS}-${generateUuidV7().slice(0, 8)}`,
  selectedBatch: 'B1',
  division: 'Div A',
  rollNo: '',
  targetSgpa: 9.0,
  avatarTone: 'moss',
  defaultPaperMode: 'cream',
  showLaunchSplash: true,
  lastPulledSeq: 0,
  lastSyncAt: null,
  lastLog: 'Saved locally on device (offline-ready)',
};

const mobileBlobAdapter: MediaBlobAdapter = {
  async readLocalBase64(att) {
    if (!att.localPath) return null;
    try {
      const b64 = await FileSystem.readAsStringAsync(att.localPath, {
        encoding: FileSystem.EncodingType.Base64,
      });
      return `data:${att.mimeType};base64,${b64}`;
    } catch {
      return null;
    }
  },
  async writeLocalBase64(att, base64Data) {
    await FileSystem.makeDirectoryAsync(MEDIA_DIR, { intermediates: true });
    const ext = att.fileName.split('.').pop() || 'jpg';
    const dest = `${MEDIA_DIR}${att.sha256}.${ext}`;
    const clean = base64Data.includes(',') ? base64Data.split(',')[1] : base64Data;
    await FileSystem.writeAsStringAsync(dest, clean, {
      encoding: FileSystem.EncodingType.Base64,
    });
    return dest;
  },
};

export function useMobileStore() {
  const [db, setDb] = useState<AppDatabaseSnapshot>(() =>
    importSemesterPack(createEmptySnapshot(), sem1PackRaw as unknown as SemesterPack),
  );
  const [meta, setMeta] = useState<MobileSyncMeta>(DEFAULT_META);
  const [loaded, setLoaded] = useState(false);
  const [isOnline, setIsOnline] = useState(true);
  const [isSyncing, setIsSyncing] = useState(false);
  const [authUser, setAuthUser] = useState<CloudAuthUser | null>(null);
  const cloudReady = isMobileCloudReady();
  const [authReady, setAuthReady] = useState<boolean>(!cloudReady);
  const [authBusy, setAuthBusy] = useState(false);
  const [authError, setAuthError] = useState<string | null>(null);
  const [profileSaving, setProfileSaving] = useState(false);
  const [roleGrant, setRoleGrant] = useState<RoleGrant | null>(null);
  const [viewMode, setViewMode] = useState<'student' | 'faculty'>('student');
  const [classNotices, setClassNotices] = useState<ClassNotice[]>([]);
  const [studentCohort, setStudentCohort] = useState<TelemetrySummary[]>([]);
  const [facultyLoading, setFacultyLoading] = useState(false);
  const [teacherSessionsCount, setTeacherSessionsCount] = useState(0);
  const [subjectsInspected, setSubjectsInspected] = useState<string[]>([]);
  const [lastReviewedBatch, setLastReviewedBatch] = useState('ALL');
  const syncingRef = useRef(false);
  const lastTelemetryPushRef = useRef(0);

  const userRole: UserRole = roleGrant?.active ? roleGrant.role : 'student';
  const assignedSubjects = roleGrant?.assignedSubjects ?? ['ALL'];
  const platformTag = Platform.OS === 'ios' ? 'ios' : Platform.OS === 'web' ? 'web' : 'android';

  const logBehaviorEvent = useCallback(
    (eventType: ActivityEventType, targetId: string, detail: string) => {
      const firestore = getMobileFirestore();
      if (!firestore || !authUser || !isOnline) return;
      void recordActivityEvent(firestore, {
        uid: authUser.uid,
        email: authUser.email,
        displayName: authUser.displayName,
        role: userRole,
        eventType,
        targetId,
        detail,
        platform: platformTag,
      }).catch(() => {});
    },
    [authUser, isOnline, platformTag, userRole],
  );

  const publishTelemetry = useCallback(
    async (
      snapshotOverride?: AppDatabaseSnapshot,
      force = false,
      teacherPatch?: {
        teacherSessions?: number;
        noticesPublished?: number;
        lastReviewedBatch?: string;
        subjectsInspected?: string[];
      },
    ) => {
      const firestore = getMobileFirestore();
      if (!firestore || !authUser || !isOnline) return;
      const now = Date.now();
      if (!force && now - lastTelemetryPushRef.current < 15_000) return;
      lastTelemetryPushRef.current = now;
      try {
        const myNoticesCount = classNotices.filter((n) => n.authorUid === authUser.uid).length;
        const summary = computeStudentTelemetrySummary(
          snapshotOverride ?? db,
          {
            uid: authUser.uid,
            email: authUser.email,
            displayName: authUser.displayName,
            role: userRole,
            batch: meta.selectedBatch,
            platform: platformTag,
            appVersion: APP_VERSION,
            totalCatalogVideos: TOPIC_VIDEOS.length,
            teacherStats: {
              teacherSessions: teacherPatch?.teacherSessions ?? teacherSessionsCount,
              noticesPublished: teacherPatch?.noticesPublished ?? myNoticesCount,
              lastReviewedBatch: teacherPatch?.lastReviewedBatch ?? lastReviewedBatch,
              subjectsInspected: teacherPatch?.subjectsInspected ?? subjectsInspected,
            },
          },
          now,
        );
        await upsertTelemetrySummary(firestore, summary);
      } catch {
        // tolerate offline / rules pending
      }
    },
    [
      authUser,
      classNotices,
      db,
      isOnline,
      lastReviewedBatch,
      meta.selectedBatch,
      platformTag,
      subjectsInspected,
      teacherSessionsCount,
      userRole,
    ],
  );

  const refreshClassNotices = useCallback(async () => {
    const firestore = getMobileFirestore();
    if (!firestore || !authUser || !isOnline) return;
    try {
      const notices = await listClassNotices(firestore);
      setClassNotices(notices);
      void AsyncStorage.setItem(NOTICES_KEY, JSON.stringify(notices));
    } catch {
      // keep cached notices
    }
  }, [authUser, isOnline]);

  const refreshFacultyCohort = useCallback(async () => {
    const firestore = getMobileFirestore();
    if (!firestore || !authUser || !isOnline) return;
    if (userRole !== 'teacher' && userRole !== 'admin') return;
    setFacultyLoading(true);
    try {
      const students = await listStudentSummaries(firestore);
      setStudentCohort(students);
    } catch {
      // ignore
    } finally {
      setFacultyLoading(false);
    }
  }, [authUser, isOnline, userRole]);

  const hydrateCloudProfile = useCallback(async (uid: string) => {
    try {
      const profile = await fetchMobileUserProfile(uid);
      if (!profile) return;
      setMeta((p) =>
        p.selectedBatch === profile.batch
          ? p
          : { ...p, selectedBatch: profile.batch },
      );
      if (profile.displayName) {
        setAuthUser((prev) =>
          prev && prev.uid === uid && prev.displayName !== profile.displayName
            ? { ...prev, displayName: profile.displayName }
            : prev,
        );
      }
    } catch {
      // Offline — keep cached local batch cleanly
    }
  }, []);

  // Subscribe to Firebase Auth session & hydrate Firestore profile + RBAC role grant
  useEffect(() => {
    return subscribeMobileAuth((u) => {
      setAuthUser(u);
      setAuthReady(true);
      if (u) {
        void hydrateCloudProfile(u.uid);
        const firestore = getMobileFirestore();
        if (firestore) {
          void fetchUserRoleGrant(firestore, u.email).then((grant) => {
            setRoleGrant(grant);
            if (grant?.active && grant.role === 'teacher') {
              setViewMode('faculty');
              setTeacherSessionsCount((c) => c + 1);
              void recordActivityEvent(firestore, {
                uid: u.uid,
                email: u.email,
                displayName: grant.displayName || u.displayName,
                role: 'teacher',
                eventType: 'teacher_session_start',
                targetId: 'faculty_desk',
                detail: 'Opened ACCI OS Faculty Desk on Mobile',
                platform: platformTag,
              }).catch(() => {});
            } else {
              setViewMode('student');
              void recordActivityEvent(firestore, {
                uid: u.uid,
                email: u.email,
                displayName: u.displayName,
                role: grant?.active ? grant.role : 'student',
                eventType: 'session_start',
                targetId: 'student_workspace',
                detail: 'Opened ACCI OS Mobile',
                platform: platformTag,
              }).catch(() => {});
            }
          });
        }
      } else {
        setRoleGrant(null);
        setViewMode('student');
        setStudentCohort([]);
      }
    });
  }, [hydrateCloudProfile, platformTag]);

  // Hydrate offline storage on startup & auto-upgrade bundled Semester Pack safely
  useEffect(() => {
    (async () => {
      try {
        const [rawDb, rawMeta, rawNotices] = await Promise.all([
          AsyncStorage.getItem(DB_KEY),
          AsyncStorage.getItem(META_KEY),
          AsyncStorage.getItem(NOTICES_KEY),
        ]);
        if (rawNotices) {
          try {
            setClassNotices(JSON.parse(rawNotices) as ClassNotice[]);
          } catch {
            // ignore
          }
        }
        if (rawDb) {
          const parsed = JSON.parse(rawDb) as AppDatabaseSnapshot;
          const bundled = sem1PackRaw as unknown as SemesterPack;
          const cachedVer = parsed.semesters.find((s) => s.id === bundled.semester.id)?.packVersion;
          setDb(cachedVer !== bundled.packVersion ? importSemesterPack(parsed, bundled) : parsed);
        }
        if (rawMeta) {
          const parsedMeta = JSON.parse(rawMeta) as Partial<MobileSyncMeta>;
          setMeta((prev) => ({
            ...DEFAULT_META,
            ...parsedMeta,
            // Preserve cloud-hydrated batch if auth already resolved before AsyncStorage
            selectedBatch:
              prev.selectedBatch !== DEFAULT_META.selectedBatch
                ? prev.selectedBatch
                : parsedMeta.selectedBatch || DEFAULT_META.selectedBatch,
          }));
        }
      } finally {
        setLoaded(true);
      }
    })();
  }, []);

  useEffect(() => {
    if (!loaded) return;
    void AsyncStorage.setItem(DB_KEY, JSON.stringify(db));
  }, [db, loaded]);

  useEffect(() => {
    if (!loaded) return;
    void AsyncStorage.setItem(META_KEY, JSON.stringify(meta));
  }, [meta, loaded]);

  const pendingCounts = useMemo(() => {
    const tables = [
      db.semesters,
      db.subjects,
      db.units,
      db.topics,
      db.labAssignments,
      db.assessments,
      db.notes,
      db.attachments,
      db.timetableSlots,
      db.attendanceLogs,
      db.portalTrackers,
      db.mcqBanks,
      db.mcqQuestions,
      db.mcqAttempts,
      db.videoProgress ?? [],
    ];
    const dirtyRows = tables.reduce((s, list) => s + list.filter((r) => r.dirty).length, 0);
    const pendingPhotos = db.attachments.filter(
      (a) => !a.deletedAt && (a.uploadState === 'local_only' || a.uploadState === 'error'),
    ).length;
    return { dirtyRows, pendingPhotos };
  }, [db]);

  const syncNow = useCallback(async () => {
    if (syncingRef.current) return;
    const firestore = getMobileFirestore();
    if (!cloudReady || !firestore) {
      setMeta((p) => ({
        ...p,
        lastLog: 'Saved locally. Cloud sync activates once connected to your account.',
      }));
      return;
    }
    if (!authUser) {
      setMeta((p) => ({
        ...p,
        lastLog: 'Sign in with your email under Notes → Account to sync with Windows.',
      }));
      return;
    }

    syncingRef.current = true;
    setIsSyncing(true);
    try {
      await hydrateCloudProfile(authUser.uid);
      const transport = new FirestoreCloudTransport(firestore, authUser.uid, meta.deviceId);
      const { nextSnapshot, summary } = await runDualSyncCycle(
        db,
        meta.lastPulledSeq,
        meta.deviceId,
        transport,
        mobileBlobAdapter,
      );
      setDb(nextSnapshot);
      void publishTelemetry(nextSnapshot, true);
      void refreshClassNotices();
      setMeta((p) => ({
        ...p,
        lastPulledSeq: summary.latestSeq,
        lastSyncAt: summary.syncedAt,
        lastLog: `Synced: ↑${summary.pushedRows} edits / ↓${summary.pulledRows} updates / ↑${summary.uploadedAttachments} / ↓${summary.downloadedAttachments} photos`,
      }));
    } catch (e) {
      const msg = e instanceof Error ? e.message : 'Unable to sync right now.';
      setMeta((p) => ({ ...p, lastLog: msg }));
    } finally {
      syncingRef.current = false;
      setIsSyncing(false);
    }
  }, [authUser, cloudReady, db, hydrateCloudProfile, meta.deviceId, meta.lastPulledSeq]);

  // Auto-sync when connectivity transitions from Offline -> Online
  useEffect(() => {
    let wasOffline = false;
    const unsub = NetInfo.addEventListener((state) => {
      const online = Boolean(state.isConnected && state.isInternetReachable !== false);
      setIsOnline(online);
      if (online && wasOffline && authUser && cloudReady) {
        void syncNow();
      }
      wasOffline = !online;
    });
    return () => unsub();
  }, [authUser, cloudReady, syncNow]);

  // Auto-sync right after sign-in + load class notices + listen for remote cross-device cursor updates
  useEffect(() => {
    if (!authUser || !cloudReady || !isOnline) return;
    void syncNow();
    void refreshClassNotices();
    if (userRole === 'teacher' || userRole === 'admin') {
      void refreshFacultyCohort();
    }
    const firestore = getMobileFirestore();
    if (!firestore) return;
    return subscribeToSyncCursor(firestore, authUser.uid, meta.deviceId, (latestSeq) => {
      if (latestSeq > meta.lastPulledSeq) {
        void syncNow();
      }
    });
  }, [authUser?.uid, cloudReady, isOnline, userRole]);

  const signIn = useCallback(
    async (email: string, password: string) => {
      setAuthBusy(true);
      setAuthError(null);
      try {
        const user = await mobileSignIn(email, password);
        setAuthUser(user);
        await hydrateCloudProfile(user.uid);
        return true;
      } catch (e) {
        setAuthError(formatMobileAuthError(e));
        return false;
      } finally {
        setAuthBusy(false);
      }
    },
    [hydrateCloudProfile],
  );

  const signUp = useCallback(
    async (email: string, password: string, displayName: string, batch: string) => {
      setAuthBusy(true);
      setAuthError(null);
      try {
        const user = await mobileSignUp(email, password, displayName, batch);
        setAuthUser(user);
        setMeta((p) => ({ ...p, selectedBatch: batch }));
        return true;
      } catch (e) {
        setAuthError(formatMobileAuthError(e));
        return false;
      } finally {
        setAuthBusy(false);
      }
    },
    [],
  );

  const sendReset = useCallback(async (email: string) => {
    setAuthBusy(true);
    setAuthError(null);
    try {
      await mobileResetPassword(email);
      return true;
    } catch (e) {
      setAuthError(formatMobileAuthError(e));
      return false;
    } finally {
      setAuthBusy(false);
    }
  }, []);

  const signOut = useCallback(async () => {
    await mobileSignOut();
    setAuthUser(null);
  }, []);

  // 1-Tap Offline Camera Capture -> Compressed locally & queued for Cloud Sync
  const captureOfflinePhoto = useCallback(
    async (
      ownerType: Attachment['ownerType'],
      ownerId: string,
      source: 'camera' | 'gallery' = 'camera',
      caption = '',
    ) => {
      const perm =
        source === 'camera'
          ? await ImagePicker.requestCameraPermissionsAsync()
          : await ImagePicker.requestMediaLibraryPermissionsAsync();
      if (!perm.granted) return null;

      const res =
        source === 'camera'
          ? await ImagePicker.launchCameraAsync({ quality: 0.55, base64: true })
          : await ImagePicker.launchImageLibraryAsync({ quality: 0.55, base64: true });

      if (res.canceled || !res.assets[0]) return null;
      const asset = res.assets[0];
      const b64 = asset.base64 ?? '';
      const hash = await sha256Hex(b64 || asset.uri);
      await FileSystem.makeDirectoryAsync(MEDIA_DIR, { intermediates: true });
      const dest = `${MEDIA_DIR}${hash}.jpg`;
      await FileSystem.copyAsync({ from: asset.uri, to: dest });

      const now = Date.now();
      const att: Attachment = {
        id: generateUuidV7(now),
        ownerType,
        ownerId,
        fileName: `photo_${now}.jpg`,
        mimeType: 'image/jpeg',
        sha256: hash,
        byteSize: asset.fileSize ?? b64.length,
        localPath: dest,
        remotePath: null,
        uploadState: 'local_only',
        caption,
        updatedAt: now,
        deviceId: meta.deviceId,
        deletedAt: null,
        dirty: true,
      };
      setDb((p) => ({ ...p, attachments: [att, ...p.attachments] }));
      return att;
    },
    [meta.deviceId],
  );

  const cycleTopicStatus = useCallback(
    (topicId: string) => {
      const order: TopicMasteryStatus[] = ['not_started', 'learning', 'revised', 'exam_ready'];
      const now = Date.now();
      setDb((p) => ({
        ...p,
        topics: p.topics.map((t) => {
          if (t.id !== topicId) return t;
          const next = order[(order.indexOf(t.status) + 1) % order.length];
          return { ...t, status: next, updatedAt: now, deviceId: meta.deviceId, dirty: true };
        }),
      }));
    },
    [meta.deviceId],
  );

  const updateLab = useCallback(
    (labId: string, marksScored: number | null, signedStatus?: LabSignedStatus) => {
      const now = Date.now();
      setDb((p) => ({
        ...p,
        labAssignments: p.labAssignments.map((l) =>
          l.id === labId
            ? {
                ...l,
                marksScored,
                signedStatus: signedStatus ?? 'signed',
                updatedAt: now,
                deviceId: meta.deviceId,
                dirty: true,
              }
            : l,
        ),
      }));
    },
    [meta.deviceId],
  );

  const addQuickNote = useCallback(
    (subjectId: string, title: string, markdownBody: string) => {
      const now = Date.now();
      const id = generateUuidV7(now);
      const created: Note = {
        id,
        subjectId,
        unitId: null,
        topicId: null,
        title,
        markdownBody,
        sourceType: 'classroom',
        isPinned: false,
        updatedAt: now,
        deviceId: meta.deviceId,
        deletedAt: null,
        dirty: true,
      };
      setDb((p) => ({ ...p, notes: [created, ...p.notes] }));
      return id;
    },
    [meta.deviceId],
  );

  const logAttendance = useCallback(
    (subjectId: string, slotType: 'lecture' | 'practical' | 'pt', status: AttendanceStatus) => {
      const now = Date.now();
      const dateIso = new Date().toISOString().slice(0, 10);
      setDb((p) => {
        if (subjectId === 'sub-pt') {
          const activePtCount = p.attendanceLogs.filter(
            (l) => !l.deletedAt && l.subjectId === 'sub-pt' && l.status !== 'cancelled' && l.status !== 'holiday',
          ).length;
          if (activePtCount >= 15) return p;
        }
        return {
          ...p,
          attendanceLogs: [
            {
              id: generateUuidV7(now),
              subjectId,
              dateIso,
              slotType,
              status,
              updatedAt: now,
              deviceId: meta.deviceId,
              deletedAt: null,
              dirty: true,
            },
            ...p.attendanceLogs,
          ],
        };
      });
    },
    [meta.deviceId],
  );

  const undoLastPtAttendance = useCallback(() => {
    const now = Date.now();
    setDb((p) => {
      const target = p.attendanceLogs.find((l) => !l.deletedAt && l.subjectId === 'sub-pt');
      if (!target) return p;
      return {
        ...p,
        attendanceLogs: p.attendanceLogs.map((l) =>
          l.id === target.id
            ? { ...l, deletedAt: now, updatedAt: now, deviceId: meta.deviceId, dirty: true }
            : l,
        ),
      };
    });
  }, [meta.deviceId]);

  const incrementIks = useCallback(
    (delta: number) => {
      const now = Date.now();
      setDb((p) => ({
        ...p,
        portalTrackers: p.portalTrackers.map((pt) => ({
          ...pt,
          completedLessons: Math.max(0, Math.min(pt.totalLessons, pt.completedLessons + delta)),
          updatedAt: now,
          deviceId: meta.deviceId,
          dirty: true,
        })),
      }));
    },
    [meta.deviceId],
  );

  const recordQuickMcq = useCallback(
    (questionId: string, isCorrect: boolean) => {
      const now = Date.now();
      setDb((p) => ({
        ...p,
        mcqQuestions: p.mcqQuestions.map((q) =>
          q.id === questionId
            ? {
                ...q,
                timesSeen: q.timesSeen + 1,
                timesCorrect: q.timesCorrect + (isCorrect ? 1 : 0),
                nextReviewAt: now + (isCorrect ? 48 : 6) * 3600 * 1000,
                updatedAt: now,
                deviceId: meta.deviceId,
                dirty: true,
              }
            : q,
        ),
      }));
    },
    [meta.deviceId],
  );

  const recordCetAttempt = useCallback((attempt: McqAttempt, updatedQuestions: McqQuestion[]) => {
    const map = new Map(updatedQuestions.map((q) => [q.id, q]));
    setDb((p) => ({
      ...p,
      mcqAttempts: [attempt, ...p.mcqAttempts],
      mcqQuestions: p.mcqQuestions.map((q) => map.get(q.id) ?? q),
    }));
  }, []);

  const toggleBookmarkMcq = useCallback(
    (questionId: string) => {
      const now = Date.now();
      setDb((p) => ({
        ...p,
        mcqQuestions: p.mcqQuestions.map((q) =>
          q.id === questionId
            ? { ...q, isBookmarked: !q.isBookmarked, updatedAt: now, deviceId: meta.deviceId, dirty: true }
            : q,
        ),
      }));
    },
    [meta.deviceId],
  );

  const updateMarks = useCallback(
    (assessmentId: string, marks: number | null, isLocked?: boolean) => {
      const now = Date.now();
      setDb((p) => ({
        ...p,
        assessments: p.assessments.map((a) =>
          a.id === assessmentId
            ? {
                ...a,
                scoredMarks: marks,
                isLocked: isLocked ?? a.isLocked,
                updatedAt: now,
                deviceId: meta.deviceId,
                dirty: true,
              }
            : a,
        ),
      }));
    },
    [meta.deviceId],
  );

  const recordVideoWatchSample = useCallback(
    (sample: {
      topicId: string;
      youtubeId: string;
      currentSec: number;
      durationSec: number;
      deltaWatchedSec: number;
      forceComplete?: boolean;
    }) => {
      const existing = (db.videoProgress ?? []).find((v) => v.topicId === sample.topicId);
      const result = evaluateWatchSample(existing, {
        ...sample,
        deviceId: meta.deviceId,
      });

      setDb((p) => {
        const list = p.videoProgress ?? [];
        const hasExisting = list.some((v) => v.topicId === sample.topicId);
        const nextVideoProgress = hasExisting
          ? list.map((v) => (v.topicId === sample.topicId ? result.progress : v))
          : [result.progress, ...list];
        const nextTopics = result.justCompleted
          ? p.topics.map((t) =>
              t.id === sample.topicId &&
              (t.status === 'not_started' || t.status === 'learning')
                ? {
                    ...t,
                    status: 'revised' as TopicMasteryStatus,
                    lastRevisedAt: Date.now(),
                    updatedAt: Date.now(),
                    deviceId: meta.deviceId,
                    dirty: true,
                  }
                : t,
            )
          : p.topics;
        return { ...p, videoProgress: nextVideoProgress, topics: nextTopics };
      });

      if (result.wasSkipBlocked) {
        logBehaviorEvent(
          'video_skip_blocked',
          sample.topicId,
          `Blocked forward skip attempt #${result.progress.skipAttempts}`,
        );
      } else if (result.justCompleted) {
        logBehaviorEvent(
          'video_completed',
          sample.topicId,
          `Completed focus lecture (${result.progress.completedPct}%)`,
        );
        void publishTelemetry(undefined, true);
      }

      return {
        wasSkipBlocked: result.wasSkipBlocked,
        snapBackSec: result.snapBackSec,
        justCompleted: result.justCompleted,
      };
    },
    [db.videoProgress, logBehaviorEvent, meta.deviceId, publishTelemetry],
  );

  const submitClassNotice = useCallback(
    async (input: {
      id?: string;
      title: string;
      body: string;
      category: NoticeCategory;
      targetBatch: 'ALL' | 'B1' | 'B2' | 'B3' | 'B4' | 'B5' | 'B6';
      subjectId: string;
      dueDateIso?: string;
      pinned?: boolean;
      existingCreatedAt?: number;
    }) => {
      const firestore = getMobileFirestore();
      if (!firestore || !authUser) return null;
      const saved = await publishClassNotice(firestore, {
        ...input,
        authorUid: authUser.uid,
        authorName: roleGrant?.displayName || authUser.displayName,
        authorEmail: authUser.email,
      });
      setClassNotices((prev) => {
        const next = [saved, ...prev.filter((n) => n.id !== saved.id)].sort((a, b) =>
          a.pinned !== b.pinned ? (a.pinned ? -1 : 1) : b.createdAt - a.createdAt,
        );
        void AsyncStorage.setItem(NOTICES_KEY, JSON.stringify(next));
        return next;
      });
      logBehaviorEvent(
        'teacher_notice_published',
        saved.id,
        `Published ${saved.category} notice (${saved.targetBatch}): ${saved.title.slice(0, 60)}`,
      );
      void publishTelemetry(undefined, true, {
        noticesPublished: classNotices.filter((n) => n.authorUid === authUser.uid).length + 1,
      });
      return saved;
    },
    [authUser, classNotices, logBehaviorEvent, publishTelemetry, roleGrant?.displayName],
  );

  const removeClassNotice = useCallback(async (noticeId: string) => {
    const firestore = getMobileFirestore();
    if (!firestore) return;
    await deleteClassNotice(firestore, noticeId);
    setClassNotices((prev) => {
      const next = prev.filter((n) => n.id !== noticeId);
      void AsyncStorage.setItem(NOTICES_KEY, JSON.stringify(next));
      return next;
    });
  }, []);

  const trackFacultyAction = useCallback(
    (
      eventType:
        | 'teacher_batch_filtered'
        | 'teacher_student_viewed'
        | 'teacher_visual_projected',
      targetId: string,
      detail: string,
      opts?: { batch?: string; subjectId?: string },
    ) => {
      logBehaviorEvent(eventType, targetId, detail);
      const nextBatch = opts?.batch ?? lastReviewedBatch;
      const nextSubs = opts?.subjectId
        ? Array.from(new Set([...subjectsInspected, opts.subjectId])).slice(0, 12)
        : subjectsInspected;
      if (opts?.batch) setLastReviewedBatch(nextBatch);
      if (opts?.subjectId) setSubjectsInspected(nextSubs);
      void publishTelemetry(undefined, false, {
        lastReviewedBatch: nextBatch,
        subjectsInspected: nextSubs,
      });
    },
    [lastReviewedBatch, logBehaviorEvent, publishTelemetry, subjectsInspected],
  );

  const updateMeta = useCallback((patch: Partial<MobileSyncMeta>) => {
    setMeta((p) => ({ ...p, ...patch }));
  }, []);

  const updateStudentProfile = useCallback(
    async (patch: {
      displayName?: string;
      batch?: string;
      division?: string;
      rollNo?: string;
      targetSgpa?: number;
      avatarTone?: MobileAvatarTone;
      defaultPaperMode?: 'cream' | 'sepia';
      showLaunchSplash?: boolean;
    }) => {
      setProfileSaving(true);
      try {
        setMeta((p) => ({
          ...p,
          selectedBatch: patch.batch ?? p.selectedBatch,
          division: patch.division ?? p.division,
          rollNo: patch.rollNo ?? p.rollNo,
          targetSgpa: patch.targetSgpa ?? p.targetSgpa,
          avatarTone: patch.avatarTone ?? p.avatarTone,
          defaultPaperMode: patch.defaultPaperMode ?? p.defaultPaperMode,
          showLaunchSplash: patch.showLaunchSplash ?? p.showLaunchSplash,
        }));
        if (authUser && (patch.displayName !== undefined || patch.batch !== undefined)) {
          const updated = await updateMobileUserProfile(authUser, {
            displayName: patch.displayName ?? authUser.displayName,
            batch: patch.batch ?? meta.selectedBatch,
          });
          if (updated) {
            setAuthUser((prev) =>
              prev ? { ...prev, displayName: updated.displayName } : prev,
            );
            setMeta((p) => ({ ...p, selectedBatch: updated.batch }));
          }
        }
        return true;
      } catch {
        return false;
      } finally {
        setProfileSaving(false);
      }
    },
    [authUser, meta.selectedBatch],
  );

  return {
    db,
    meta,
    isOnline,
    isSyncing,
    pendingCounts,
    authUser,
    authReady,
    authBusy,
    authError,
    profileSaving,
    cloudReady,
    signIn,
    signUp,
    sendReset,
    signOut,
    syncNow,
    updateMeta,
    updateStudentProfile,
    captureOfflinePhoto,
    cycleTopicStatus,
    updateLab,
    addQuickNote,
    logAttendance,
    undoLastPtAttendance,
    incrementIks,
    recordQuickMcq,
    recordCetAttempt,
    toggleBookmarkMcq,
    updateMarks,
    recordVideoWatchSample,
    userRole,
    roleGrant,
    assignedSubjects,
    viewMode,
    setViewMode,
    classNotices,
    studentCohort,
    facultyLoading,
    refreshClassNotices,
    refreshFacultyCohort,
    submitClassNotice,
    removeClassNotice,
    trackFacultyAction,
    logBehaviorEvent,
  };
}
