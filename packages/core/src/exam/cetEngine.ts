import type {
  CetPaletteState,
  McqAttempt,
  McqBank,
  McqOptionKey,
  McqQuestion,
  McqResponse,
  Subject,
} from '../types';
import { generateUuidV7 } from '../utils/uuid';

export interface CetExamConfig {
  bank: McqBank;
  questions: McqQuestion[];
  mode: McqAttempt['mode'];
  deviceId: string;
}

export interface CetSubjectBreakdown {
  subjectId: string;
  subjectName: string;
  total: number;
  attempted: number;
  correct: number;
  wrong: number;
  accuracyPct: number;
}

export interface CetAnalyticsReport {
  attemptId: string;
  scoreMarks: number;
  maxMarks: number;
  percentage: number;
  attempted: number;
  unattempted: number;
  correct: number;
  wrong: number;
  accuracyPct: number;
  avgTimePerQuestionSec: number;
  paletteCounts: Record<CetPaletteState, number>;
  bySubject: CetSubjectBreakdown[];
  weakQuestionIds: string[];
}

/**
 * Resolves the exact ordered list of 4-option questions belonging to a Mock Test bank.
 * Supports both explicit bank.questionIds (used by Subject Full Papers & 100-Mark Grand Mocks)
 * and direct q.bankId membership (used by Unit & Topic Mastery Mocks).
 */
export function getQuestionsForBank(
  bank: McqBank,
  allQuestions: McqQuestion[],
): McqQuestion[] {
  const active = allQuestions.filter((q) => !q.deletedAt);
  if (bank.questionIds && bank.questionIds.length > 0) {
    const map = new Map(active.map((q) => [q.id, q]));
    const resolved: McqQuestion[] = [];
    for (const id of bank.questionIds) {
      const q = map.get(id);
      if (q) resolved.push(q);
    }
    if (resolved.length > 0) return resolved;
  }
  const byBank = active.filter((q) => q.bankId === bank.id);
  return byBank.length > 0 ? byBank : active;
}

/**
 * Starts a new timed 4-Option Mock Test / Quick Sprint / Mistakes Drill attempt offline.
 */
export function createCetAttempt(config: CetExamConfig, nowMs = Date.now()): McqAttempt {
  const activeQs = getQuestionsForBank(config.bank, config.questions);
  const responses: McqResponse[] = activeQs.map((q, idx) => ({
    questionId: q.id,
    selectedOption: null,
    paletteState: idx === 0 ? 'not_answered' : 'not_visited',
    isCorrect: null,
    timeSpentSec: 0,
  }));

  const maxMarks = activeQs.length * config.bank.marksPerQuestion;

  return {
    id: generateUuidV7(nowMs),
    bankId: config.bank.id,
    mode: config.mode,
    startedAt: nowMs,
    submittedAt: null,
    durationSeconds: config.bank.durationMinutes * 60,
    totalQuestions: activeQs.length,
    attemptedCount: 0,
    correctCount: 0,
    wrongCount: 0,
    scoreMarks: 0,
    maxMarks,
    accuracyPct: 0,
    status: 'in_progress',
    responses,
    updatedAt: nowMs,
    deviceId: config.deviceId,
    deletedAt: null,
    dirty: true,
  };
}

/**
 * Applies authentic CBT question palette actions:
 * - visit: not_visited -> not_answered
 * - save: sets selectedOption -> answered (or not_answered if null)
 * - mark_review: marks for review (answered_marked if option selected, else marked_review)
 * - clear: clears selectedOption -> not_answered
 */
export function updateCetResponse(
  attempt: McqAttempt,
  questionId: string,
  action: 'visit' | 'save' | 'mark_review' | 'clear',
  selectedOption: McqOptionKey | null = null,
  elapsedSec = 0,
  nowMs = Date.now(),
): McqAttempt {
  const responses = attempt.responses.map((r) => {
    if (r.questionId !== questionId) return r;
    const nextTime = r.timeSpentSec + Math.max(0, elapsedSec);

    if (action === 'visit') {
      return {
        ...r,
        paletteState: r.paletteState === 'not_visited' ? 'not_answered' : r.paletteState,
        timeSpentSec: nextTime,
      };
    }
    if (action === 'clear') {
      return {
        ...r,
        selectedOption: null,
        paletteState: 'not_answered' as CetPaletteState,
        timeSpentSec: nextTime,
      };
    }
    if (action === 'mark_review') {
      const opt = selectedOption ?? r.selectedOption;
      return {
        ...r,
        selectedOption: opt,
        paletteState: (opt ? 'answered_marked' : 'marked_review') as CetPaletteState,
        timeSpentSec: nextTime,
      };
    }
    // save
    return {
      ...r,
      selectedOption,
      paletteState: (selectedOption ? 'answered' : 'not_answered') as CetPaletteState,
      timeSpentSec: nextTime,
    };
  });

  return {
    ...attempt,
    responses,
    updatedAt: nowMs,
    dirty: true,
  };
}

/**
 * Finalizes and scores a CET exam attempt (handles positive marks + optional negative marking).
 * Also returns updated spaced-repetition metadata for every answered question.
 */
export function submitCetAttempt(
  attempt: McqAttempt,
  bank: McqBank,
  questions: McqQuestion[],
  nowMs = Date.now(),
): {
  completedAttempt: McqAttempt;
  updatedQuestions: McqQuestion[];
} {
  const qMap = new Map(questions.map((q) => [q.id, q]));
  let attemptedCount = 0;
  let correctCount = 0;
  let wrongCount = 0;
  let rawScore = 0;

  const updatedQuestions: McqQuestion[] = [];
  const scoredResponses: McqResponse[] = attempt.responses.map((r) => {
    const q = qMap.get(r.questionId);
    if (!q || !r.selectedOption) {
      return { ...r, isCorrect: null };
    }
    attemptedCount += 1;
    const isCorrect = r.selectedOption === q.correctOption;
    if (isCorrect) {
      correctCount += 1;
      rawScore += bank.marksPerQuestion;
    } else {
      wrongCount += 1;
      rawScore += bank.negativeMarking; // negative or 0
    }

    // Spaced repetition scheduling: wrong -> review in 6 hours; right -> push out 2..7 days
    const nextIntervalHours = isCorrect ? Math.min(168, (q.timesCorrect + 1) * 48) : 6;
    updatedQuestions.push({
      ...q,
      timesSeen: q.timesSeen + 1,
      timesCorrect: q.timesCorrect + (isCorrect ? 1 : 0),
      nextReviewAt: nowMs + nextIntervalHours * 3600 * 1000,
      updatedAt: nowMs,
      dirty: true,
    });

    return { ...r, isCorrect };
  });

  // Scale score proportionally to bank.totalMarks if bank has fewer/more questions than totalMarks/marksPerQ
  const naturalMax = attempt.totalQuestions * bank.marksPerQuestion;
  const maxMarks = attempt.mode === 'cet_exam' ? bank.totalMarks : naturalMax;
  const scaledScore =
    naturalMax > 0 && attempt.mode === 'cet_exam'
      ? Number(((Math.max(0, rawScore) / naturalMax) * maxMarks).toFixed(2))
      : Number(Math.max(0, rawScore).toFixed(2));

  const accuracyPct =
    attemptedCount > 0 ? Number(((correctCount / attemptedCount) * 100).toFixed(1)) : 0;

  const completedAttempt: McqAttempt = {
    ...attempt,
    submittedAt: nowMs,
    attemptedCount,
    correctCount,
    wrongCount,
    scoreMarks: scaledScore,
    maxMarks,
    accuracyPct,
    status: 'completed',
    responses: scoredResponses,
    updatedAt: nowMs,
    dirty: true,
  };

  return { completedAttempt, updatedQuestions };
}

/**
 * Generates post-exam analytics report (score, palette counts, subject breakdown, weak questions).
 */
export function buildCetAnalytics(
  attempt: McqAttempt,
  questions: McqQuestion[],
  subjects: Subject[],
): CetAnalyticsReport {
  const qMap = new Map(questions.map((q) => [q.id, q]));
  const sMap = new Map(subjects.map((s) => [s.id, s]));

  const paletteCounts: Record<CetPaletteState, number> = {
    not_visited: 0,
    not_answered: 0,
    answered: 0,
    marked_review: 0,
    answered_marked: 0,
  };

  const subjBuckets = new Map<string, CetSubjectBreakdown>();
  const weakQuestionIds: string[] = [];
  let totalTime = 0;

  for (const r of attempt.responses) {
    paletteCounts[r.paletteState] = (paletteCounts[r.paletteState] ?? 0) + 1;
    totalTime += r.timeSpentSec;

    const q = qMap.get(r.questionId);
    const sid = q?.subjectId ?? 'general';
    const sName = sMap.get(sid)?.shortName ?? 'General';
    if (!subjBuckets.has(sid)) {
      subjBuckets.set(sid, {
        subjectId: sid,
        subjectName: sName,
        total: 0,
        attempted: 0,
        correct: 0,
        wrong: 0,
        accuracyPct: 0,
      });
    }
    const bucket = subjBuckets.get(sid)!;
    bucket.total += 1;
    if (r.selectedOption) {
      bucket.attempted += 1;
      if (r.isCorrect) {
        bucket.correct += 1;
      } else {
        bucket.wrong += 1;
        weakQuestionIds.push(r.questionId);
      }
    }
  }

  const bySubject = Array.from(subjBuckets.values()).map((b) => ({
    ...b,
    accuracyPct: b.attempted > 0 ? Number(((b.correct / b.attempted) * 100).toFixed(1)) : 0,
  }));

  return {
    attemptId: attempt.id,
    scoreMarks: attempt.scoreMarks,
    maxMarks: attempt.maxMarks,
    percentage:
      attempt.maxMarks > 0
        ? Number(((attempt.scoreMarks / attempt.maxMarks) * 100).toFixed(1))
        : 0,
    attempted: attempt.attemptedCount,
    unattempted: attempt.totalQuestions - attempt.attemptedCount,
    correct: attempt.correctCount,
    wrong: attempt.wrongCount,
    accuracyPct: attempt.accuracyPct,
    avgTimePerQuestionSec:
      attempt.totalQuestions > 0 ? Math.round(totalTime / attempt.totalQuestions) : 0,
    paletteCounts,
    bySubject,
    weakQuestionIds,
  };
}

/**
 * Selects the next prioritized Anti-Reels MCQ sprint queue using spaced repetition:
 * 1) Due/wrong questions first, 2) Unseen questions, 3) Lowest accuracy questions.
 */
export function selectAntiReelsFeed(
  questions: McqQuestion[],
  options: {
    subjectId?: string | null;
    unitId?: string | null;
    onlyMistakes?: boolean;
    onlyBookmarked?: boolean;
    limit?: number;
    nowMs?: number;
  } = {},
): McqQuestion[] {
  const now = options.nowMs ?? Date.now();
  let pool = questions.filter((q) => !q.deletedAt);

  if (options.subjectId) {
    pool = pool.filter((q) => q.subjectId === options.subjectId);
  }
  if (options.unitId) {
    pool = pool.filter((q) => q.unitId === options.unitId);
  }
  if (options.onlyBookmarked) {
    pool = pool.filter((q) => q.isBookmarked);
  }
  if (options.onlyMistakes) {
    pool = pool.filter((q) => q.timesSeen > q.timesCorrect);
  }

  const scorePriority = (q: McqQuestion) => {
    const isDue = q.nextReviewAt != null && q.nextReviewAt <= now;
    const wrongCount = Math.max(0, q.timesSeen - q.timesCorrect);
    if (isDue && wrongCount > 0) return 0;
    if (q.timesSeen === 0) return 1;
    if (isDue) return 2;
    return 3 + (q.timesCorrect / Math.max(1, q.timesSeen));
  };

  pool.sort((a, b) => scorePriority(a) - scorePriority(b));
  return options.limit ? pool.slice(0, options.limit) : pool;
}
