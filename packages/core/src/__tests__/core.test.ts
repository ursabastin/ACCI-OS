import { describe, expect, it } from 'vitest';
import sem1Pack from '../seeds/sem1_fy.json';
import {
  TOPIC_VIDEOS,
  VISUAL_MANIFEST,
  WORKBOOK_ERRATA,
  buildCetAnalytics,
  computeAttendanceStats,
  computePtAttendanceStats,
  computeSemesterSgpa,
  computeStudentTelemetrySummary,
  computeWorkbookScaledScore,
  createCetAttempt,
  createEmptySnapshot,
  evaluateWatchSample,
  extractYouTubeVideoId,
  getQuestionsForBank,
  getVideoForTopic,
  getVisualById,
  importSemesterPack,
  parseVisualUri,
  runDualSyncCycle,
  selectAntiReelsFeed,
  submitCetAttempt,
  updateCetResponse,
  validateSemesterPack,
  type AppDatabaseSnapshot,
  type Attachment,
  type MediaBlobAdapter,
  type Note,
  type RemoteSyncTransport,
  type SemesterPack,
  type SyncTableKey,
  type SyncableRecord,
} from '../index';

function createMockCloudServer() {
  let seq = 0;
  const store = new Map<string, { table: SyncTableKey; record: SyncableRecord; seq: number }>();
  const blobs = new Map<string, string>();

  const transport: RemoteSyncTransport = {
    async pushDelta(records) {
      for (const [table, items] of Object.entries(records)) {
        for (const item of items ?? []) {
          seq += 1;
          store.set(`${table}:${item.id}`, {
            table: table as SyncTableKey,
            record: { ...item, serverSeq: seq, dirty: false },
            seq,
          });
        }
      }
      return { latestSeq: seq };
    },
    async pullDelta(sinceSeq) {
      const out: Partial<Record<SyncTableKey, SyncableRecord[]>> = {};
      let latestSeq = sinceSeq;
      for (const entry of store.values()) {
        if (entry.seq > sinceSeq) {
          latestSeq = Math.max(latestSeq, entry.seq);
          if (!out[entry.table]) out[entry.table] = [];
          out[entry.table]!.push(entry.record);
        }
      }
      return { latestSeq, records: out };
    },
    async uploadAttachment(attachment, base64Data) {
      const key = `user-1/${attachment.sha256}.webp`;
      blobs.set(key, base64Data);
      return key;
    },
    async downloadAttachment(remotePath) {
      const val = blobs.get(remotePath);
      if (!val) throw new Error('Missing remote blob');
      return val;
    },
  };

  return { transport, blobs };
}

function createMemoryBlobAdapter(): MediaBlobAdapter & { localBlobs: Map<string, string> } {
  const localBlobs = new Map<string, string>();
  return {
    localBlobs,
    async readLocalBase64(att) {
      return att.localPath ? (localBlobs.get(att.localPath) ?? null) : null;
    },
    async writeLocalBase64(att, base64Data) {
      const path = `local://${att.sha256}`;
      localBlobs.set(path, base64Data);
      return path;
    },
  };
}

describe('@bca/core — Semester 1 Pack, SGPA, CET Engine & Dual Sync', () => {
  it('validates and idempotently imports the real Semester 1 FY pack (3-Year BCA only)', () => {
    const pack = sem1Pack as unknown as SemesterPack;
    expect(validateSemesterPack(pack).valid).toBe(true);

    const snap1 = importSemesterPack(createEmptySnapshot(), pack);
    expect(snap1.subjects.length).toBe(8); // 7 credit subjects + Wednesday PT
    expect(snap1.labAssignments.length).toBe(35); // 10 C + 8 Web + 8 Elec + 9 Math
    expect(snap1.mcqBanks.length).toBe(50); // 50 Semester I 4-option mock tests
    expect(snap1.mcqQuestions.length).toBe(1040); // 1,040 unique syllabus-verified MCQs
    expect(snap1.notes.length).toBe(34); // 28 core notes + 6 C/Math deep-dive notes
    expect(snap1.attendanceLogs.filter((l) => l.subjectId === 'sub-pt').length).toBe(5);
    expect(VISUAL_MANIFEST.length).toBeGreaterThanOrEqual(150);
    expect(parseVisualUri('visual://c-1d-array-memory')).toBe('c-1d-array-memory');
    expect(getVisualById('c-1d-array-memory')?.subjectId).toBe('sub-c');
    // v1.4.0 quality guarantees: zero Slide N headers in EVS notes & strictly in-syllabus P.E. visuals
    const evsNotes = snap1.notes.filter((n) => n.subjectId === 'sub-evs');
    expect(evsNotes.length).toBe(7);
    for (const evs of evsNotes) {
      expect(/^#{1,4}\s*Slide\s+\d+\b/im.test(evs.markdownBody)).toBe(false);
    }
    expect(getVisualById('pt-surya-namaskar-12')).toBeUndefined();
    expect(getVisualById('pt-fitness-bmi-zones')).toBeUndefined();
    expect(getVisualById('pt-official-requirements')?.subjectId).toBe('sub-pt');
    expect(getVisualById('pt-college-ground-real')?.subjectId).toBe('sub-pt');
    for (const s of snap1.subjects) {
      expect(snap1.notes.some((n) => n.subjectId === s.id)).toBe(true);
    }
    expect(snap1.portalTrackers[0].totalLessons).toBe(114);

    // Re-importing must remain idempotent
    const snap2 = importSemesterPack(snap1, pack);
    expect(snap2.subjects.length).toBe(8);
    expect(snap2.labAssignments.length).toBe(35);
    expect(snap2.mcqBanks.length).toBe(50);
    expect(snap2.notes.length).toBe(34);
    expect(snap2.attendanceLogs.filter((l) => l.subjectId === 'sub-pt').length).toBe(5);

    // Non-destructive v1.0.0 -> v1.4.0 upgrade preserves user progress while adding new notes, visuals & 50 mocks
    const legacySnap: AppDatabaseSnapshot = {
      ...snap1,
      semesters: [{ ...snap1.semesters[0], packVersion: '1.0.0-sem1' }],
      notes: snap1.notes.slice(0, 9),
      mcqBanks: [{ ...snap1.mcqBanks[0], id: 'bank-sem1-cet-100', title: 'Legacy CET' }],
      mcqQuestions: snap1.mcqQuestions.slice(0, 50),
      assessments: snap1.assessments.map((a) =>
        a.id === 'sub-c-see' ? { ...a, scoredMarks: 24, dirty: true } : a,
      ),
    };
    const upgraded = importSemesterPack(legacySnap, pack);
    expect(upgraded.semesters[0].packVersion).toBe('1.5.0-sem1');
    expect(upgraded.notes.length).toBe(34);
    expect(upgraded.mcqBanks.length).toBe(50);
    expect(upgraded.mcqBanks.some((b) => b.id === 'bank-sem1-cet-100')).toBe(false);
    expect(upgraded.assessments.find((a) => a.id === 'sub-c-see')?.scoredMarks).toBe(24);
    expect(upgraded.videoProgress).toEqual([]);
  });

  it('maps all 110 academic topics to verified embeddable YouTube lectures and enforces Anti-Skip guard + telemetry rollup', () => {
    const snap = importSemesterPack(createEmptySnapshot(), sem1Pack as unknown as SemesterPack);
    const academicTopics = snap.topics.filter((t) => t.subjectId !== 'sub-pt');
    expect(academicTopics.length).toBe(110);
    expect(TOPIC_VIDEOS.length).toBe(110);
    for (const t of academicTopics) {
      const v = getVideoForTopic(t.id);
      expect(v).toBeDefined();
      expect(v?.verifiedEmbeddable).toBe(true);
      expect(v?.youtubeId.length).toBeGreaterThanOrEqual(8);
    }
    expect(WORKBOOK_ERRATA.length).toBeGreaterThanOrEqual(5);

    // Anti-Skip Forward Guard test
    const first = evaluateWatchSample(undefined, {
      topicId: 'sub-c-t-1-1',
      youtubeId: getVideoForTopic('sub-c-t-1-1')!.youtubeId,
      currentSec: 2,
      durationSec: 100,
      deltaWatchedSec: 2,
      deviceId: 'win-test',
      nowMs: 1000,
    });
    expect(first.wasSkipBlocked).toBe(false);
    expect(first.progress.maxReachedSec).toBe(2);

    // Jumping ahead to 60s must be blocked & snapped back to 2s
    const skipAttempt = evaluateWatchSample(first.progress, {
      topicId: 'sub-c-t-1-1',
      youtubeId: first.progress.youtubeId,
      currentSec: 60,
      durationSec: 100,
      deltaWatchedSec: 0,
      deviceId: 'win-test',
      nowMs: 2000,
    });
    expect(skipAttempt.wasSkipBlocked).toBe(true);
    expect(skipAttempt.snapBackSec).toBe(2);
    expect(skipAttempt.progress.skipAttempts).toBe(1);

    // URL extraction helper for inline Embed Error 101/150 recovery
    expect(extractYouTubeVideoId('https://www.youtube.com/watch?v=W7V6NXuKSxA')).toBe('W7V6NXuKSxA');
    expect(extractYouTubeVideoId('https://youtu.be/W7V6NXuKSxA?si=abc')).toBe('W7V6NXuKSxA');
    expect(extractYouTubeVideoId('W7V6NXuKSxA')).toBe('W7V6NXuKSxA');
    expect(extractYouTubeVideoId('not a valid video!')).toBeNull();

    // Reaching 95% legitimately completes the focus lecture (86% is NOT yet verified)
    let cur = skipAttempt.progress;
    for (let sec = 4; sec <= 86; sec += 2) {
      cur = evaluateWatchSample(cur, {
        topicId: 'sub-c-t-1-1',
        youtubeId: cur.youtubeId,
        currentSec: sec,
        durationSec: 100,
        deltaWatchedSec: 2,
        deviceId: 'win-test',
        nowMs: 2000 + sec * 1000,
      }).progress;
    }
    expect(cur.isCompleted).toBe(false);

    for (let sec = 88; sec <= 96; sec += 2) {
      cur = evaluateWatchSample(cur, {
        topicId: 'sub-c-t-1-1',
        youtubeId: cur.youtubeId,
        currentSec: sec,
        durationSec: 100,
        deltaWatchedSec: 2,
        deviceId: 'win-test',
        nowMs: 2000 + sec * 1000,
      }).progress;
    }
    expect(cur.isCompleted).toBe(true);
    expect(cur.completedPct).toBeGreaterThanOrEqual(95);

    // Telemetry Rollup Summary check
    const snapWithVideo: AppDatabaseSnapshot = {
      ...snap,
      videoProgress: [cur],
    };
    const rollup = computeStudentTelemetrySummary(snapWithVideo, {
      uid: 'uid-123',
      email: 'student@garware.edu',
      displayName: 'Test Student',
      role: 'student',
      batch: 'B2',
      platform: 'windows',
      appVersion: '1.5.0',
      totalCatalogVideos: TOPIC_VIDEOS.length,
    });
    expect(rollup.videosTotal).toBe(110);
    expect(rollup.videosCompleted).toBe(1);
    expect(rollup.totalSkipAttempts).toBe(1);
    expect(rollup.batch).toBe('B2');
    expect(rollup.subjectBreakdown.length).toBe(8);
  });

  it('rejects 4th year honours packs (strictly 3-year Sem 1..6)', () => {
    const badPack = {
      ...(sem1Pack as unknown as SemesterPack),
      semester: { ...(sem1Pack as unknown as SemesterPack).semester, yearNumber: 4 as unknown as 1 },
    };
    expect(validateSemesterPack(badPack).valid).toBe(false);
  });

  it('calculates Garware 25+25 SGPA, separate passing, and 7/10 workbook recovery math accurately', () => {
    const snap = importSemesterPack(createEmptySnapshot(), sem1Pack as unknown as SemesterPack);
    const sppuReport = computeSemesterSgpa(snap.subjects, snap.assessments, snap.labAssignments, 'SPPU_80_O');
    expect(sppuReport.totalGradedCredits).toBe(20);
    expect(sppuReport.sgpa).toBeGreaterThanOrEqual(9.5);

    const strictReport = computeSemesterSgpa(snap.subjects, snap.assessments, snap.labAssignments, 'STRICT_90_O');
    expect(strictReport.sgpa).toBeGreaterThanOrEqual(9.0);

    // First half 2.5/5 + second half 4.5/5 = 7.0/10
    const cLabs = snap.labAssignments
      .filter((l) => l.subjectId === 'sub-c')
      .map((l) => ({ ...l, marksScored: l.halfGroup === 'first_half' ? 2.5 : 4.5 }));
    expect(computeWorkbookScaledScore(cLabs, 10).scaled).toBe(7);

    // 75% Attendance check (lectures & practicals)
    const lecStats = computeAttendanceStats(6, 8, 75);
    expect(lecStats.pct).toBe(75);
    expect(lecStats.isSafe).toBe(true);
    expect(computeAttendanceStats(5, 8, 75).neededToReachMin).toBe(4);

    // Semester I Physical Education (P.E.) 15-session base / 10-session qualifying baseline check
    const peAt5 = computePtAttendanceStats(5, 0);
    expect(peAt5.totalBase).toBe(15);
    expect(peAt5.minBaseline).toBe(10);
    expect(peAt5.remainingToBaseline).toBe(5);
    expect(peAt5.remainingSessions).toBe(10);
    expect(peAt5.absencesLeft).toBe(5);
    expect(peAt5.baselineMet).toBe(false);
    expect(peAt5.isAtRisk).toBe(false);

    const peAt10 = computePtAttendanceStats(10, 2);
    expect(peAt10.baselineMet).toBe(true);
    expect(peAt10.remainingToBaseline).toBe(0);

    const peAtRisk = computePtAttendanceStats(4, 6);
    expect(peAtRisk.isAtRisk).toBe(true);
    expect(peAtRisk.absencesLeft).toBe(0);
  });

  it('runs timed 4-option mock tests (unit & 100-mark grand) with palette states, scoring & spaced repetition', () => {
    const snap = importSemesterPack(createEmptySnapshot(), sem1Pack as unknown as SemesterPack);
    const unitBank = snap.mcqBanks.find((b) => b.mockNumber === 1)!;
    const grandBank = snap.mcqBanks.find((b) => b.mockNumber === 41)!;
    expect(getQuestionsForBank(unitBank, snap.mcqQuestions).length).toBe(30);
    expect(getQuestionsForBank(grandBank, snap.mcqQuestions).length).toBe(50);

    const bankQs = getQuestionsForBank(grandBank, snap.mcqQuestions);
    let attempt = createCetAttempt({
      bank: grandBank,
      questions: snap.mcqQuestions,
      mode: 'cet_exam',
      deviceId: 'mobile-1',
    });
    expect(attempt.responses.length).toBe(50);

    const q1 = bankQs[0];
    const q2 = bankQs[1];
    attempt = updateCetResponse(attempt, q1.id, 'save', q1.correctOption, 25);
    attempt = updateCetResponse(attempt, q2.id, 'mark_review', q2.correctOption === 'A' ? 'B' : 'A', 30);

    expect(attempt.responses[0].paletteState).toBe('answered');
    expect(attempt.responses[1].paletteState).toBe('answered_marked');

    const { completedAttempt, updatedQuestions } = submitCetAttempt(attempt, grandBank, snap.mcqQuestions);
    expect(completedAttempt.correctCount).toBe(1);
    expect(completedAttempt.wrongCount).toBe(1);
    expect(completedAttempt.scoreMarks).toBe(2); // 1 correct x 2 marks

    const analytics = buildCetAnalytics(completedAttempt, snap.mcqQuestions, snap.subjects);
    expect(analytics.weakQuestionIds).toContain(q2.id);

    // Spaced repetition prioritizes wrong/due questions first
    const mergedQs = snap.mcqQuestions.map(
      (q) => updatedQuestions.find((u) => u.id === q.id) ?? q,
    );
    const dueFeed = selectAntiReelsFeed(mergedQs, { nowMs: Date.now() + 7 * 3600 * 1000, limit: 5 });
    expect(dueFeed[0].id).toBe(q2.id);
  });

  it('syncs offline mobile photo + note to cloud, then installs on Windows 3 hours later + handles note conflicts safely', async () => {
    const cloud = createMockCloudServer();
    const mobileBlobs = createMemoryBlobAdapter();
    const winBlobs = createMemoryBlobAdapter();

    let mobileSnap: AppDatabaseSnapshot = importSemesterPack(
      createEmptySnapshot(),
      sem1Pack as unknown as SemesterPack,
    );
    let winSnap: AppDatabaseSnapshot = importSemesterPack(
      createEmptySnapshot(),
      sem1Pack as unknown as SemesterPack,
    );

    // 1. Mobile captures whiteboard photo + classroom note OFFLINE
    const photoPath = 'local://photo-whiteboard-1';
    mobileBlobs.localBlobs.set(photoPath, 'data:image/webp;base64,UklGRh4AAABXRUJQVlA4TBEAAAAvAAAAAAfQ//73v/+BiOh/AAA=');
    const offlineNote: Note = {
      id: 'note-c-class-1',
      subjectId: 'sub-c',
      unitId: 'sub-c-u2',
      title: 'Switch-Case Whiteboard Notes',
      markdownBody: 'Remember: break prevents fall-through!',
      sourceType: 'classroom',
      isPinned: false,
      updatedAt: 1000,
      deviceId: 'mobile-1',
      deletedAt: null,
      dirty: true,
    };
    const offlinePhoto: Attachment = {
      id: 'att-photo-1',
      ownerType: 'note',
      ownerId: offlineNote.id,
      fileName: 'board_c_switch.webp',
      mimeType: 'image/webp',
      sha256: 'abc123sha',
      byteSize: 128,
      localPath: photoPath,
      remotePath: null,
      uploadState: 'local_only',
      caption: 'CS 07 whiteboard',
      updatedAt: 1000,
      deviceId: 'mobile-1',
      deletedAt: null,
      dirty: true,
    };
    mobileSnap = {
      ...mobileSnap,
      notes: [...mobileSnap.notes, offlineNote],
      attachments: [...mobileSnap.attachments, offlinePhoto],
    };

    // 2. Mobile comes online -> auto-sync pushes photo & note to cloud
    const mSync = await runDualSyncCycle(mobileSnap, 0, 'mobile-1', cloud.transport, mobileBlobs, 2000);
    mobileSnap = mSync.nextSnapshot;
    expect(mSync.summary.uploadedAttachments).toBe(1);
    expect(mSync.summary.pushedRows).toBe(2);

    // 3. Windows opens 3 hours later at another location -> taps "Sync Now"
    const wSync = await runDualSyncCycle(winSnap, 0, 'win-1', cloud.transport, winBlobs, 12_000_000);
    winSnap = wSync.nextSnapshot;
    expect(wSync.summary.pulledRows).toBe(2);
    expect(wSync.summary.downloadedAttachments).toBe(1);
    expect(winSnap.notes.some((n) => n.id === 'note-c-class-1')).toBe(true);
    expect(winBlobs.localBlobs.get('local://abc123sha')).toContain('base64,');

    // 4. Concurrent offline edit on same note -> preserves Conflict Copy with zero data loss
    mobileSnap.notes = mobileSnap.notes.map((n) =>
      n.id === 'note-c-class-1'
        ? { ...n, markdownBody: 'Mobile edit on bus', updatedAt: 15_000_000, deviceId: 'mobile-1', dirty: true }
        : n,
    );
    winSnap.notes = winSnap.notes.map((n) =>
      n.id === 'note-c-class-1'
        ? { ...n, markdownBody: 'Windows desktop edit at home', updatedAt: 16_000_000, deviceId: 'win-1', dirty: true }
        : n,
    );
    const mSync2 = await runDualSyncCycle(mobileSnap, mSync.summary.latestSeq, 'mobile-1', cloud.transport, mobileBlobs, 15_000_500);
    mobileSnap = mSync2.nextSnapshot;
    const wSync2 = await runDualSyncCycle(winSnap, wSync.summary.latestSeq, 'win-1', cloud.transport, winBlobs, 16_000_500);
    winSnap = wSync2.nextSnapshot;

    expect(wSync2.summary.conflictCopiesCreated).toBe(1);
    expect(winSnap.notes.some((n) => n.title.includes('(Conflict Copy)'))).toBe(true);
  });
});
