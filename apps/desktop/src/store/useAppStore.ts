import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import {
  FirestoreCloudTransport,
  createEmptySnapshot,
  generateUuidV7,
  importSemesterPack,
  runDualSyncCycle,
  sha256Hex,
  subscribeToSyncCursor,
  type AppDatabaseSnapshot,
  type Assessment,
  type Attachment,
  type AttendanceStatus,
  type CloudAuthUser,
  type LabSignedStatus,
  type McqAttempt,
  type McqOptionKey,
  type McqQuestion,
  type MediaBlobAdapter,
  type Note,
  type SemesterPack,
  type SyncRunSummary,
  type TopicMasteryStatus,
} from '@bca/core';
import sem1PackRaw from '@bca/core/seeds/sem1_fy.json';
import {
  fetchDesktopUserProfile,
  formatAuthError,
  getDesktopFirestore,
  isCloudReady,
  sendResetPassword,
  signInWithEmail,
  signOutAccount,
  signUpWithEmail,
  subscribeAuth,
  updateDesktopUserProfile,
} from '../services/firebaseAuth';

const DB_STORAGE_KEY = 'bca_tracker_snapshot_v1';
const META_STORAGE_KEY = 'bca_tracker_meta_v2';
const BLOB_PREFIX = 'bca_tracker_blob_';

export type AvatarTone = 'moss' | 'clay' | 'ochre' | 'slate';

export interface DeviceMeta {
  deviceId: string;
  selectedBatch: string;
  division: string;
  rollNo: string;
  targetSgpa: number;
  avatarTone: AvatarTone;
  defaultPaperMode: 'cream' | 'sepia';
  showLaunchSplash: boolean;
  ptWedTime: string;
  lastPulledSeq: number;
  lastCloudSyncAt: number | null;
  syncLogs: Array<{ ts: number; text: string; ok: boolean }>;
}

const DEFAULT_META_EXTRAS = {
  division: 'Div A',
  rollNo: '',
  targetSgpa: 9.0,
  avatarTone: 'moss' as AvatarTone,
  defaultPaperMode: 'cream' as const,
  showLaunchSplash: true,
};

function loadInitialSnapshot(): AppDatabaseSnapshot {
  const bundled = sem1PackRaw as unknown as SemesterPack;
  try {
    const raw = localStorage.getItem(DB_STORAGE_KEY);
    if (raw) {
      const parsed = JSON.parse(raw) as AppDatabaseSnapshot;
      const cachedVer = parsed.semesters.find((s) => s.id === bundled.semester.id)?.packVersion;
      return cachedVer !== bundled.packVersion ? importSemesterPack(parsed, bundled) : parsed;
    }
  } catch {
    // fallback to clean seed
  }
  return importSemesterPack(createEmptySnapshot(), bundled);
}

function loadInitialMeta(): DeviceMeta {
  try {
    const raw = localStorage.getItem(META_STORAGE_KEY);
    if (raw) {
      const parsed = JSON.parse(raw) as Partial<DeviceMeta>;
      return {
        ...DEFAULT_META_EXTRAS,
        deviceId: parsed.deviceId || `win-${generateUuidV7().slice(0, 8)}`,
        selectedBatch: parsed.selectedBatch || 'B1',
        ptWedTime: parsed.ptWedTime || '08:00 – 09:00',
        lastPulledSeq: parsed.lastPulledSeq ?? 0,
        lastCloudSyncAt: parsed.lastCloudSyncAt ?? null,
        syncLogs: Array.isArray(parsed.syncLogs) ? parsed.syncLogs : [],
        division: parsed.division ?? DEFAULT_META_EXTRAS.division,
        rollNo: parsed.rollNo ?? DEFAULT_META_EXTRAS.rollNo,
        targetSgpa: parsed.targetSgpa ?? DEFAULT_META_EXTRAS.targetSgpa,
        avatarTone: parsed.avatarTone ?? DEFAULT_META_EXTRAS.avatarTone,
        defaultPaperMode: parsed.defaultPaperMode ?? DEFAULT_META_EXTRAS.defaultPaperMode,
        showLaunchSplash: parsed.showLaunchSplash ?? DEFAULT_META_EXTRAS.showLaunchSplash,
      };
    }
  } catch {
    // ignore
  }
  return {
    ...DEFAULT_META_EXTRAS,
    deviceId: `win-${generateUuidV7().slice(0, 8)}`,
    selectedBatch: 'B1',
    ptWedTime: '08:00 – 09:00',
    lastPulledSeq: 0,
    lastCloudSyncAt: null,
    syncLogs: [],
  };
}

/**
 * Compresses large image files cleanly (<= 1280px JPEG q=0.65) so whiteboard & lab photos
 * stay ~120-180 KB and sync reliably over Firebase Spark free tier.
 */
async function compressImageToDataUrl(file: File): Promise<{ dataUrl: string; mimeType: string }> {
  const rawDataUrl = await new Promise<string>((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result));
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });

  if (!file.type.startsWith('image/')) {
    return { dataUrl: rawDataUrl, mimeType: file.type || 'application/octet-stream' };
  }

  try {
    const img = await new Promise<HTMLImageElement>((resolve, reject) => {
      const el = new Image();
      el.onload = () => resolve(el);
      el.onerror = reject;
      el.src = rawDataUrl;
    });
    const maxDim = 1280;
    const scale = Math.min(1, maxDim / Math.max(img.width, img.height));
    const w = Math.max(1, Math.round(img.width * scale));
    const h = Math.max(1, Math.round(img.height * scale));
    const canvas = document.createElement('canvas');
    canvas.width = w;
    canvas.height = h;
    const ctx = canvas.getContext('2d');
    if (!ctx) return { dataUrl: rawDataUrl, mimeType: file.type };
    ctx.drawImage(img, 0, 0, w, h);
    const compressed = canvas.toDataURL('image/jpeg', 0.65);
    return {
      dataUrl: compressed.length < rawDataUrl.length ? compressed : rawDataUrl,
      mimeType: compressed.length < rawDataUrl.length ? 'image/jpeg' : file.type,
    };
  } catch {
    return { dataUrl: rawDataUrl, mimeType: file.type || 'image/jpeg' };
  }
}

const localBlobAdapter: MediaBlobAdapter = {
  async readLocalBase64(att) {
    if (att.localPath?.startsWith('data:')) return att.localPath;
    return localStorage.getItem(`${BLOB_PREFIX}${att.sha256}`);
  },
  async writeLocalBase64(att, base64Data) {
    try {
      localStorage.setItem(`${BLOB_PREFIX}${att.sha256}`, base64Data);
    } catch {
      // quota exceeded fallback: keep in-memory data URI
    }
    return base64Data;
  },
};

export function useAppStore() {
  const [db, setDb] = useState<AppDatabaseSnapshot>(loadInitialSnapshot);
  const [meta, setMeta] = useState<DeviceMeta>(loadInitialMeta);
  const [isOnline, setIsOnline] = useState<boolean>(
    typeof navigator !== 'undefined' ? navigator.onLine : true,
  );
  const [isSyncing, setIsSyncing] = useState(false);
  const [authUser, setAuthUser] = useState<CloudAuthUser | null>(null);
  const cloudReady = isCloudReady();
  const [authReady, setAuthReady] = useState<boolean>(!cloudReady);
  const [authBusy, setAuthBusy] = useState(false);
  const [authError, setAuthError] = useState<string | null>(null);
  const [profileSaving, setProfileSaving] = useState(false);
  const syncingRef = useRef(false);

  const hydrateCloudProfile = useCallback(async (uid: string) => {
    try {
      const profile = await fetchDesktopUserProfile(uid);
      if (!profile) return;
      setMeta((prev) =>
        prev.selectedBatch === profile.batch
          ? prev
          : { ...prev, selectedBatch: profile.batch },
      );
      if (profile.displayName) {
        setAuthUser((prev) =>
          prev && prev.uid === uid && prev.displayName !== profile.displayName
            ? { ...prev, displayName: profile.displayName }
            : prev,
        );
      }
    } catch {
      // Offline or unreachable — keep cached local batch cleanly
    }
  }, []);

  // Subscribe to Firebase Email Auth session & hydrate Firestore profile (fixes B1/B2 batch drift)
  useEffect(() => {
    return subscribeAuth((u) => {
      setAuthUser(u);
      setAuthReady(true);
      if (u) {
        void hydrateCloudProfile(u.uid);
      }
    });
  }, [hydrateCloudProfile]);

  // Persist locally on every write (offline-first source of truth)
  useEffect(() => {
    try {
      localStorage.setItem(DB_STORAGE_KEY, JSON.stringify(db));
    } catch {
      // storage quota guard
    }
  }, [db]);

  useEffect(() => {
    try {
      localStorage.setItem(META_STORAGE_KEY, JSON.stringify(meta));
    } catch {
      // ignore
    }
  }, [meta]);

  const pendingCounts = useMemo(() => {
    const allTables = [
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
    ];
    const dirtyRows = allTables.reduce(
      (sum, list) => sum + list.filter((r) => r.dirty).length,
      0,
    );
    const pendingPhotos = db.attachments.filter(
      (a) => !a.deletedAt && (a.uploadState === 'local_only' || a.uploadState === 'error'),
    ).length;
    return { dirtyRows, pendingPhotos };
  }, [db]);

  const syncNow = useCallback(async (): Promise<SyncRunSummary | null> => {
    if (syncingRef.current) return null;
    const firestore = getDesktopFirestore();
    if (!cloudReady || !firestore) {
      setMeta((prev) => ({
        ...prev,
        syncLogs: [
          {
            ts: Date.now(),
            text: 'Saved locally. Cloud sync activates once connected to your account.',
            ok: false,
          },
          ...prev.syncLogs.slice(0, 19),
        ],
      }));
      return null;
    }
    if (!authUser) {
      setMeta((prev) => ({
        ...prev,
        syncLogs: [
          { ts: Date.now(), text: 'Sign in with your email under Account & Sync to sync devices.', ok: false },
          ...prev.syncLogs.slice(0, 19),
        ],
      }));
      return null;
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
        localBlobAdapter,
      );

      setDb(nextSnapshot);
      setMeta((prev) => ({
        ...prev,
        lastPulledSeq: summary.latestSeq,
        lastCloudSyncAt: summary.syncedAt,
        syncLogs: [
          {
            ts: summary.syncedAt,
            text: `Synced: ↑${summary.pushedRows} edits, ↓${summary.pulledRows} updates, ↑${summary.uploadedAttachments} / ↓${summary.downloadedAttachments} photos.`,
            ok: true,
          },
          ...prev.syncLogs.slice(0, 19),
        ],
      }));
      return summary;
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Unable to sync right now.';
      setMeta((prev) => ({
        ...prev,
        syncLogs: [{ ts: Date.now(), text: msg, ok: false }, ...prev.syncLogs.slice(0, 19)],
      }));
      return null;
    } finally {
      syncingRef.current = false;
      setIsSyncing(false);
    }
  }, [authUser, cloudReady, db, hydrateCloudProfile, meta.deviceId, meta.lastPulledSeq]);

  // Automatic online detection & auto-sync when connectivity returns
  useEffect(() => {
    const onOnline = () => {
      setIsOnline(true);
      if (authUser && cloudReady) void syncNow();
    };
    const onOffline = () => setIsOnline(false);
    window.addEventListener('online', onOnline);
    window.addEventListener('offline', onOffline);
    return () => {
      window.removeEventListener('online', onOnline);
      window.removeEventListener('offline', onOffline);
    };
  }, [authUser, cloudReady, syncNow]);

  // Auto-sync right after signing in + subscribe to remote cross-device cursor updates
  useEffect(() => {
    if (!authUser || !cloudReady || !isOnline) return;
    void syncNow();
    const firestore = getDesktopFirestore();
    if (!firestore) return;
    return subscribeToSyncCursor(firestore, authUser.uid, meta.deviceId, (latestSeq) => {
      if (latestSeq > meta.lastPulledSeq) {
        void syncNow();
      }
    });
  }, [authUser?.uid, cloudReady, isOnline]);

  const signIn = useCallback(
    async (email: string, password: string) => {
      setAuthBusy(true);
      setAuthError(null);
      try {
        const user = await signInWithEmail(email, password);
        setAuthUser(user);
        await hydrateCloudProfile(user.uid);
        return true;
      } catch (err) {
        setAuthError(formatAuthError(err));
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
        const user = await signUpWithEmail(email, password, displayName, batch);
        setAuthUser(user);
        setMeta((prev) => ({ ...prev, selectedBatch: batch }));
        return true;
      } catch (err) {
        setAuthError(formatAuthError(err));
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
      await sendResetPassword(email);
      return true;
    } catch (err) {
      setAuthError(formatAuthError(err));
      return false;
    } finally {
      setAuthBusy(false);
    }
  }, []);

  const signOut = useCallback(async () => {
    await signOutAccount();
    setAuthUser(null);
  }, []);

  // Domain Mutations (all mark dirty = true for offline-first sync!)
  const updateTopicStatus = useCallback(
    (topicId: string, status: TopicMasteryStatus, confidence?: 1 | 2 | 3 | 4 | 5) => {
      const now = Date.now();
      setDb((prev) => ({
        ...prev,
        topics: prev.topics.map((t) =>
          t.id === topicId
            ? {
                ...t,
                status,
                confidence: confidence ?? t.confidence,
                lastRevisedAt: status === 'revised' || status === 'exam_ready' ? now : t.lastRevisedAt,
                updatedAt: now,
                deviceId: meta.deviceId,
                dirty: true,
              }
            : t,
        ),
      }));
    },
    [meta.deviceId],
  );

  const updateLabAssignment = useCallback(
    (
      labId: string,
      patch: Partial<{ marksScored: number | null; signedStatus: LabSignedStatus; codeOrNotes: string }>,
    ) => {
      const now = Date.now();
      setDb((prev) => ({
        ...prev,
        labAssignments: prev.labAssignments.map((l) =>
          l.id === labId
            ? { ...l, ...patch, updatedAt: now, deviceId: meta.deviceId, dirty: true }
            : l,
        ),
      }));
    },
    [meta.deviceId],
  );

  const updateAssessmentMarks = useCallback(
    (assessmentId: string, scoredMarks: number | null, isLocked?: boolean) => {
      const now = Date.now();
      setDb((prev) => ({
        ...prev,
        assessments: prev.assessments.map((a) =>
          a.id === assessmentId
            ? {
                ...a,
                scoredMarks,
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

  const upsertNote = useCallback(
    (note: Partial<Note> & { subjectId: string; title: string; markdownBody: string }) => {
      const now = Date.now();
      const id = note.id ?? generateUuidV7(now);
      setDb((prev) => {
        const exists = prev.notes.some((n) => n.id === id);
        if (exists) {
          return {
            ...prev,
            notes: prev.notes.map((n) =>
              n.id === id
                ? { ...n, ...note, updatedAt: now, deviceId: meta.deviceId, dirty: true }
                : n,
            ),
          };
        }
        const created: Note = {
          id,
          subjectId: note.subjectId,
          unitId: note.unitId ?? null,
          topicId: note.topicId ?? null,
          title: note.title,
          markdownBody: note.markdownBody,
          sourceType: note.sourceType ?? 'classroom',
          isPinned: note.isPinned ?? false,
          updatedAt: now,
          deviceId: meta.deviceId,
          deletedAt: null,
          dirty: true,
        };
        return { ...prev, notes: [created, ...prev.notes] };
      });
      return id;
    },
    [meta.deviceId],
  );

  const attachFileOffline = useCallback(
    async (
      ownerType: Attachment['ownerType'],
      ownerId: string,
      file: File,
      caption = '',
    ): Promise<Attachment> => {
      const { dataUrl, mimeType } = await compressImageToDataUrl(file);
      const hash = await sha256Hex(dataUrl);
      const now = Date.now();
      const att: Attachment = {
        id: generateUuidV7(now),
        ownerType,
        ownerId,
        fileName: file.name,
        mimeType,
        sha256: hash,
        byteSize: dataUrl.length,
        localPath: dataUrl,
        remotePath: null,
        uploadState: 'local_only',
        caption,
        updatedAt: now,
        deviceId: meta.deviceId,
        deletedAt: null,
        dirty: true,
      };
      await localBlobAdapter.writeLocalBase64(att, dataUrl);
      setDb((prev) => ({ ...prev, attachments: [att, ...prev.attachments] }));
      return att;
    },
    [meta.deviceId],
  );

  const logAttendance = useCallback(
    (subjectId: string, dateIso: string, slotType: 'lecture' | 'practical' | 'pt', status: AttendanceStatus) => {
      const now = Date.now();
      setDb((prev) => {
        if (subjectId === 'sub-pt') {
          const activePtCount = prev.attendanceLogs.filter(
            (l) => !l.deletedAt && l.subjectId === 'sub-pt' && l.status !== 'cancelled' && l.status !== 'holiday',
          ).length;
          if (activePtCount >= 15) return prev;
        }
        return {
          ...prev,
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
            ...prev.attendanceLogs,
          ],
        };
      });
    },
    [meta.deviceId],
  );

  const undoLastPtAttendance = useCallback(() => {
    const now = Date.now();
    setDb((prev) => {
      const target = prev.attendanceLogs.find((l) => !l.deletedAt && l.subjectId === 'sub-pt');
      if (!target) return prev;
      return {
        ...prev,
        attendanceLogs: prev.attendanceLogs.map((l) =>
          l.id === target.id
            ? { ...l, deletedAt: now, updatedAt: now, deviceId: meta.deviceId, dirty: true }
            : l,
        ),
      };
    });
  }, [meta.deviceId]);

  const updatePortalLessons = useCallback(
    (trackerId: string, completedLessons: number, examCompleted?: boolean) => {
      const now = Date.now();
      setDb((prev) => ({
        ...prev,
        portalTrackers: prev.portalTrackers.map((p) =>
          p.id === trackerId
            ? {
                ...p,
                completedLessons: Math.max(0, Math.min(p.totalLessons, completedLessons)),
                examCompleted: examCompleted ?? p.examCompleted,
                updatedAt: now,
                deviceId: meta.deviceId,
                dirty: true,
              }
            : p,
        ),
      }));
    },
    [meta.deviceId],
  );

  const recordCetAttempt = useCallback(
    (completedAttempt: McqAttempt, updatedQuestions: McqQuestion[]) => {
      const updMap = new Map(updatedQuestions.map((q) => [q.id, q]));
      setDb((prev) => ({
        ...prev,
        mcqAttempts: [completedAttempt, ...prev.mcqAttempts],
        mcqQuestions: prev.mcqQuestions.map((q) => updMap.get(q.id) ?? q),
      }));
    },
    [],
  );

  const recordQuickMcqAnswer = useCallback(
    (questionId: string, isCorrect: boolean) => {
      const now = Date.now();
      setDb((prev) => ({
        ...prev,
        mcqQuestions: prev.mcqQuestions.map((q) => {
          if (q.id !== questionId) return q;
          const nextIntervalHours = isCorrect ? Math.min(168, (q.timesCorrect + 1) * 48) : 6;
          return {
            ...q,
            timesSeen: q.timesSeen + 1,
            timesCorrect: q.timesCorrect + (isCorrect ? 1 : 0),
            nextReviewAt: now + nextIntervalHours * 3600 * 1000,
            updatedAt: now,
            deviceId: meta.deviceId,
            dirty: true,
          };
        }),
      }));
    },
    [meta.deviceId],
  );

  const toggleMcqBookmark = useCallback(
    (questionId: string) => {
      const now = Date.now();
      setDb((prev) => ({
        ...prev,
        mcqQuestions: prev.mcqQuestions.map((q) =>
          q.id === questionId
            ? { ...q, isBookmarked: !q.isBookmarked, updatedAt: now, deviceId: meta.deviceId, dirty: true }
            : q,
        ),
      }));
    },
    [meta.deviceId],
  );

  const addCustomMcq = useCallback(
    (q: {
      subjectId: string;
      questionText: string;
      optionA: string;
      optionB: string;
      optionC: string;
      optionD: string;
      correctOption: McqOptionKey;
      explanation: string;
    }) => {
      const now = Date.now();
      const bankId = db.mcqBanks[0]?.id ?? 'bank-sem1-cet-100';
      const created: McqQuestion = {
        id: generateUuidV7(now),
        bankId,
        subjectId: q.subjectId,
        unitId: null,
        topicId: null,
        questionText: q.questionText,
        codeSnippet: null,
        optionA: q.optionA,
        optionB: q.optionB,
        optionC: q.optionC,
        optionD: q.optionD,
        correctOption: q.correctOption,
        explanation: q.explanation,
        difficulty: 'medium',
        timesSeen: 0,
        timesCorrect: 0,
        nextReviewAt: null,
        isBookmarked: false,
        updatedAt: now,
        deviceId: meta.deviceId,
        deletedAt: null,
        dirty: true,
      };
      setDb((prev) => ({ ...prev, mcqQuestions: [created, ...prev.mcqQuestions] }));
    },
    [db.mcqBanks, meta.deviceId],
  );

  const importPackJson = useCallback((pack: SemesterPack) => {
    setDb((prev) => importSemesterPack(prev, pack));
  }, []);

  const updateMeta = useCallback((patch: Partial<DeviceMeta>) => {
    setMeta((prev) => ({ ...prev, ...patch }));
  }, []);

  const updateStudentProfile = useCallback(
    async (patch: {
      displayName?: string;
      batch?: string;
      division?: string;
      rollNo?: string;
      targetSgpa?: number;
      avatarTone?: AvatarTone;
      defaultPaperMode?: 'cream' | 'sepia';
      showLaunchSplash?: boolean;
    }) => {
      setProfileSaving(true);
      try {
        setMeta((prev) => ({
          ...prev,
          selectedBatch: patch.batch ?? prev.selectedBatch,
          division: patch.division ?? prev.division,
          rollNo: patch.rollNo ?? prev.rollNo,
          targetSgpa: patch.targetSgpa ?? prev.targetSgpa,
          avatarTone: patch.avatarTone ?? prev.avatarTone,
          defaultPaperMode: patch.defaultPaperMode ?? prev.defaultPaperMode,
          showLaunchSplash: patch.showLaunchSplash ?? prev.showLaunchSplash,
        }));
        if (authUser && (patch.displayName !== undefined || patch.batch !== undefined)) {
          const updated = await updateDesktopUserProfile(authUser, {
            displayName: patch.displayName ?? authUser.displayName,
            batch: patch.batch ?? meta.selectedBatch,
          });
          if (updated) {
            setAuthUser((prev) =>
              prev ? { ...prev, displayName: updated.displayName } : prev,
            );
            setMeta((prev) => ({ ...prev, selectedBatch: updated.batch }));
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
    updateTopicStatus,
    updateLabAssignment,
    updateAssessmentMarks,
    upsertNote,
    attachFileOffline,
    logAttendance,
    undoLastPtAttendance,
    updatePortalLessons,
    recordCetAttempt,
    recordQuickMcqAnswer,
    toggleMcqBookmark,
    addCustomMcq,
    importPackJson,
  };
}
