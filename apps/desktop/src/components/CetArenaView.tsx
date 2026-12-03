import { useEffect, useMemo, useRef, useState } from 'react';
import {
  Bookmark,
  CheckCircle2,
  Clock,
  Flag,
  Play,
  Plus,
  RotateCcw,
  Search,
  XCircle,
} from 'lucide-react';
import {
  buildCetAnalytics,
  createCetAttempt,
  getQuestionsForBank,
  selectAntiReelsFeed,
  submitCetAttempt,
  updateCetResponse,
  type AppDatabaseSnapshot,
  type CetAnalyticsReport,
  type CetPaletteState,
  type McqAttempt,
  type McqBank,
  type McqOptionKey,
  type McqQuestion,
  type VisualAssetMeta,
} from '@bca/core';
import {
  SectionHeader,
  SegmentedControl,
  StatusBadge,
  SurfaceCard,
} from './ui/Primitives';
import { VisualFigureCard, VisualZoomLightbox } from './VisualFigureCard';

interface Props {
  db: AppDatabaseSnapshot;
  deviceId: string;
  onRecordAttempt: (attempt: McqAttempt, updatedQuestions: McqQuestion[]) => void;
  onQuickAnswer: (questionId: string, isCorrect: boolean) => void;
  onToggleBookmark: (questionId: string) => void;
  onAddCustomMcq: (q: {
    subjectId: string;
    questionText: string;
    optionA: string;
    optionB: string;
    optionC: string;
    optionD: string;
    correctOption: McqOptionKey;
    explanation: string;
  }) => void;
}

const PALETTE_STYLE: Record<CetPaletteState, string> = {
  not_visited: 'border-[#E6E1D6] bg-[#FAF8F4] text-[#78716C]',
  not_answered: 'border-[#F0CECC] bg-[#FBECEB] text-[#8C2D28]',
  answered: 'border-[#2D4F38] bg-[#2D4F38] text-white font-semibold',
  marked_review: 'border-[#EFE0B9] bg-[#FBF4E4] text-[#854D0E] font-semibold',
  answered_marked: 'border-[#365369] bg-[#365369] text-white font-semibold',
};

export function CetArenaView({
  db,
  deviceId,
  onRecordAttempt,
  onQuickAnswer,
  onToggleBookmark,
  onAddCustomMcq,
}: Props) {
  const [mode, setMode] = useState<'anti_reels' | 'mocks' | 'add_q'>('anti_reels');

  // Quick Sprint (4-Option) State — pinned by questionId so answering NEVER re-sorts mid-question!
  const [subFilter, setSubFilter] = useState('ALL');
  const [onlyMistakes, setOnlyMistakes] = useState(false);
  const [onlyBookmarked, setOnlyBookmarked] = useState(false);
  const [sprintIdx, setSprintIdx] = useState(0);
  const [queueVersion, setQueueVersion] = useState(0);
  const [lockedAnswer, setLockedAnswer] = useState<{
    questionId: string;
    choice: McqOptionKey;
  } | null>(null);
  const [streak, setStreak] = useState(0);
  const [zoomVisual, setZoomVisual] = useState<VisualAssetMeta | null>(null);
  const [showReview, setShowReview] = useState(false);

  const questionsRef = useRef(db.mcqQuestions);
  questionsRef.current = db.mcqQuestions;
  const totalQuestionsCount = db.mcqQuestions.length;

  const sprintQueueIds = useMemo(
    () =>
      selectAntiReelsFeed(questionsRef.current, {
        subjectId: subFilter === 'ALL' ? null : subFilter,
        onlyMistakes,
        onlyBookmarked,
      }).map((q) => q.id),
    [subFilter, onlyMistakes, onlyBookmarked, queueVersion, totalQuestionsCount],
  );
  const activeQId = sprintQueueIds[sprintIdx % Math.max(1, sprintQueueIds.length)];
  const currentQ = useMemo(
    () => (activeQId ? db.mcqQuestions.find((q) => q.id === activeQId) : undefined),
    [activeQId, db.mcqQuestions],
  );
  const picked =
    currentQ && lockedAnswer?.questionId === currentQ.id ? lockedAnswer.choice : null;

  // Keyboard shortcuts (1-4 select, Enter next, B bookmark) in Quick Sprint mode
  useEffect(() => {
    if (mode !== 'anti_reels' || !currentQ) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) return;
      const map: Record<string, McqOptionKey> = { '1': 'A', '2': 'B', '3': 'C', '4': 'D' };
      if (map[e.key] && !picked) {
        const k = map[e.key];
        setLockedAnswer({ questionId: currentQ.id, choice: k });
        const ok = k === currentQ.correctOption;
        onQuickAnswer(currentQ.id, ok);
        setStreak((s) => (ok ? s + 1 : 0));
      } else if (e.key === 'Enter' && picked) {
        setSprintIdx((i) => i + 1);
        setLockedAnswer(null);
      } else if (e.key.toLowerCase() === 'b') {
        onToggleBookmark(currentQ.id);
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [mode, currentQ, picked, onQuickAnswer, onToggleBookmark]);

  // 50 Mock Tests Catalog & Active Timed Exam State
  const [mockFilter, setMockFilter] = useState('ALL');
  const [mockSearch, setMockSearch] = useState('');
  const [activeBank, setActiveBank] = useState<McqBank | null>(null);
  const [activeAttempt, setActiveAttempt] = useState<McqAttempt | null>(null);
  const [examIdx, setExamIdx] = useState(0);
  const [tempOpt, setTempOpt] = useState<McqOptionKey | null>(null);
  const [secLeft, setSecLeft] = useState(30 * 60);
  const [report, setReport] = useState<{
    bank: McqBank;
    attempt: McqAttempt;
    analytics: CetAnalyticsReport;
  } | null>(null);

  const sortedBanks = useMemo(
    () =>
      db.mcqBanks
        .filter((b) => !b.deletedAt)
        .sort((a, b) => (a.mockNumber ?? 999) - (b.mockNumber ?? 999)),
    [db.mcqBanks],
  );

  const filteredBanks = useMemo(() => {
    const q = mockSearch.trim().toLowerCase();
    return sortedBanks.filter((b) => {
      if (mockFilter === 'GRAND' && b.category !== 'grand_mock') return false;
      if (mockFilter === 'SUBJECT' && b.category !== 'subject_mock') return false;
      if (mockFilter === 'VIVA' && b.category !== 'practical_viva') return false;
      if (
        mockFilter !== 'ALL' &&
        mockFilter !== 'GRAND' &&
        mockFilter !== 'SUBJECT' &&
        mockFilter !== 'VIVA' &&
        b.subjectId !== mockFilter
      ) {
        return false;
      }
      if (q && !b.title.toLowerCase().includes(q) && !b.description.toLowerCase().includes(q)) {
        return false;
      }
      return true;
    });
  }, [sortedBanks, mockFilter, mockSearch]);

  const bestByBank = useMemo(() => {
    const m = new Map<string, { score: number; max: number }>();
    for (const att of db.mcqAttempts) {
      if (att.status !== 'completed') continue;
      const prev = m.get(att.bankId);
      if (!prev || att.scoreMarks > prev.score) {
        m.set(att.bankId, { score: att.scoreMarks, max: att.maxMarks });
      }
    }
    return m;
  }, [db.mcqAttempts]);

  const activeQuestions = useMemo(
    () => (activeBank ? getQuestionsForBank(activeBank, db.mcqQuestions) : []),
    [activeBank, db.mcqQuestions],
  );

  useEffect(() => {
    if (!activeAttempt || activeAttempt.status !== 'in_progress') return;
    const t = setInterval(() => setSecLeft((s) => (s > 0 ? s - 1 : 0)), 1000);
    return () => clearInterval(t);
  }, [activeAttempt]);

  const startMockTest = (bank: McqBank) => {
    const att = createCetAttempt({
      bank,
      questions: db.mcqQuestions,
      mode: 'cet_exam',
      deviceId,
    });
    setActiveBank(bank);
    setActiveAttempt(att);
    setExamIdx(0);
    setTempOpt(null);
    setSecLeft(bank.durationMinutes * 60);
    setReport(null);
  };

  const jumpExam = (idx: number) => {
    if (!activeAttempt || !activeQuestions[idx]) return;
    const visited = updateCetResponse(activeAttempt, activeQuestions[idx].id, 'visit');
    setActiveAttempt(visited);
    setExamIdx(idx);
    setTempOpt(visited.responses[idx]?.selectedOption ?? null);
  };

  const saveNext = () => {
    if (!activeAttempt || !activeQuestions[examIdx]) return;
    const updated = updateCetResponse(
      activeAttempt,
      activeQuestions[examIdx].id,
      'save',
      tempOpt,
      15,
    );
    const nextIdx = Math.min(activeQuestions.length - 1, examIdx + 1);
    const visited = updateCetResponse(updated, activeQuestions[nextIdx].id, 'visit');
    setActiveAttempt(visited);
    setExamIdx(nextIdx);
    setTempOpt(visited.responses[nextIdx]?.selectedOption ?? null);
  };

  const markNext = () => {
    if (!activeAttempt || !activeQuestions[examIdx]) return;
    const updated = updateCetResponse(
      activeAttempt,
      activeQuestions[examIdx].id,
      'mark_review',
      tempOpt,
      15,
    );
    const nextIdx = Math.min(activeQuestions.length - 1, examIdx + 1);
    setActiveAttempt(updated);
    setExamIdx(nextIdx);
    setTempOpt(updated.responses[nextIdx]?.selectedOption ?? null);
  };

  const submitTest = () => {
    if (!activeAttempt || !activeBank) return;
    // Flush currently selected option on the active question even if user clicked Submit directly
    const flushedAttempt =
      activeQuestions[examIdx] && tempOpt
        ? updateCetResponse(activeAttempt, activeQuestions[examIdx].id, 'save', tempOpt, 5)
        : activeAttempt;
    const { completedAttempt, updatedQuestions } = submitCetAttempt(
      flushedAttempt,
      activeBank,
      db.mcqQuestions,
    );
    onRecordAttempt(completedAttempt, updatedQuestions);
    setShowReview(false);
    setReport({
      bank: activeBank,
      attempt: completedAttempt,
      analytics: buildCetAnalytics(completedAttempt, db.mcqQuestions, db.subjects),
    });
    setActiveAttempt(null);
  };

  const [newQ, setNewQ] = useState({
    subjectId: 'sub-c',
    questionText: '',
    optionA: '',
    optionB: '',
    optionC: '',
    optionD: '',
    correctOption: 'A' as McqOptionKey,
    explanation: '',
  });

  const subMap = new Map(db.subjects.map((s) => [s.id, s.shortName]));
  const fmtTime = (s: number) =>
    `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <SegmentedControl
          value={mode}
          onChange={setMode}
          options={[
            { value: 'anti_reels', label: 'Quick Sprint (4-Option)' },
            { value: 'mocks', label: `${sortedBanks.length} Mock Tests` },
            { value: 'add_q', label: `Add Question (${db.mcqQuestions.length})` },
          ]}
        />
        <div className="flex items-center gap-3 text-xs text-[#57534E] tabular-nums">
          <StatusBadge tone="clay">Streak: {streak}</StatusBadge>
          <span>Completed Tests: {db.mcqAttempts.length}</span>
        </div>
      </div>

      {/* MODE 1: QUICK 4-OPTION SPRINT */}
      {mode === 'anti_reels' && (
        <div className="mx-auto max-w-3xl space-y-4">
          <SurfaceCard className="flex flex-wrap items-center justify-between gap-3 py-3">
            <div className="flex flex-wrap items-center gap-2">
              <select
                value={subFilter}
                onChange={(e) => {
                  setSubFilter(e.target.value);
                  setSprintIdx(0);
                  setLockedAnswer(null);
                }}
                className="rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-3 py-1.5 text-xs font-medium text-[#1C1917] focus:border-[#2D4F38] focus:outline-none"
              >
                <option value="ALL">All Semester I Subjects ({db.mcqQuestions.length})</option>
                {db.subjects.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.shortName}
                  </option>
                ))}
              </select>
              <button
                onClick={() => {
                  setOnlyMistakes((v) => !v);
                  setSprintIdx(0);
                  setLockedAnswer(null);
                }}
                className={`rounded-lg border px-3 py-1.5 text-xs font-medium transition ${
                  onlyMistakes
                    ? 'border-[#F0CECC] bg-[#FBECEB] text-[#8C2D28]'
                    : 'border-[#E6E1D6] bg-white text-[#57534E]'
                }`}
              >
                Mistakes Only
              </button>
              <button
                onClick={() => {
                  setOnlyBookmarked((v) => !v);
                  setSprintIdx(0);
                  setLockedAnswer(null);
                }}
                className={`rounded-lg border px-3 py-1.5 text-xs font-medium transition ${
                  onlyBookmarked
                    ? 'border-[#EFE0B9] bg-[#FBF4E4] text-[#854D0E]'
                    : 'border-[#E6E1D6] bg-white text-[#57534E]'
                }`}
              >
                Bookmarked
              </button>
              <button
                onClick={() => {
                  setQueueVersion((v) => v + 1);
                  setSprintIdx(0);
                  setLockedAnswer(null);
                }}
                title="Reshuffle priority queue"
                className="inline-flex items-center gap-1 rounded-lg border border-[#E6E1D6] bg-white px-2.5 py-1.5 text-xs font-medium text-[#57534E] hover:bg-[#FAF8F4]"
              >
                <RotateCcw className="h-3 w-3" /> Refresh
              </button>
            </div>
            <span className="font-mono text-[11px] text-[#78716C] tabular-nums">
              {sprintQueueIds.length > 0 ? `${(sprintIdx % sprintQueueIds.length) + 1} / ${sprintQueueIds.length}` : '0'} queued • Keys 1–4 & Enter
            </span>
          </SurfaceCard>

          {currentQ ? (
            <SurfaceCard className="p-7">
              <div className="flex items-center justify-between gap-3">
                <div className="flex items-center gap-2">
                  <StatusBadge tone="moss">
                    {subMap.get(currentQ.subjectId ?? '') ?? 'BCA Sem I'}
                  </StatusBadge>
                  <StatusBadge tone="neutral">{currentQ.difficulty}</StatusBadge>
                </div>
                <button
                  onClick={() => onToggleBookmark(currentQ.id)}
                  title="Bookmark (B)"
                  className={`rounded-lg border p-2 transition ${
                    currentQ.isBookmarked
                      ? 'border-[#EFE0B9] bg-[#FBF4E4] text-[#9A6B16]'
                      : 'border-[#E6E1D6] bg-white text-[#78716C] hover:text-[#1C1917]'
                  }`}
                >
                  <Bookmark className="h-4 w-4" />
                </button>
              </div>

              <h3 className="mt-5 text-lg font-bold leading-snug text-[#1C1917]">
                {currentQ.questionText}
              </h3>

              {currentQ.codeSnippet && (
                <pre className="mt-3 overflow-x-auto rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] p-3.5 font-mono text-xs text-[#1C1917]">
                  {currentQ.codeSnippet}
                </pre>
              )}

              {currentQ.visualId && (
                <VisualFigureCard
                  visualId={currentQ.visualId}
                  compact
                  onOpenZoom={(v) => setZoomVisual(v)}
                />
              )}

              <div className="mt-6 space-y-2.5">
                {(['A', 'B', 'C', 'D'] as const).map((k) => {
                  const text =
                    k === 'A'
                      ? currentQ.optionA
                      : k === 'B'
                        ? currentQ.optionB
                        : k === 'C'
                          ? currentQ.optionC
                          : currentQ.optionD;
                  const isCorrect = k === currentQ.correctOption;
                  const isPicked = picked === k;
                  let cls =
                    'border-[#E6E1D6] bg-[#FAF8F4] text-[#292524] hover:border-[#C5BEB0] hover:bg-white';
                  if (picked) {
                    if (isCorrect)
                      cls = 'border-[#2D4F38] bg-[#EBF2ED] text-[#1C3323] font-medium';
                    else if (isPicked) cls = 'border-[#B83B33] bg-[#FBECEB] text-[#8C2D28]';
                    else cls = 'border-[#EFECE4] bg-[#FAF8F4]/50 text-[#8A8279]';
                  }
                  return (
                    <button
                      key={k}
                      disabled={picked !== null}
                      onClick={() => {
                        setLockedAnswer({ questionId: currentQ.id, choice: k });
                        const ok = k === currentQ.correctOption;
                        onQuickAnswer(currentQ.id, ok);
                        setStreak((s) => (ok ? s + 1 : 0));
                      }}
                      className={`flex w-full items-center justify-between gap-3 rounded-xl border px-4 py-3.5 text-left text-sm transition ${cls}`}
                    >
                      <span>
                        <strong className="mr-2.5 font-mono text-xs">{k}.</strong>
                        {text}
                      </span>
                      {picked && isCorrect && (
                        <CheckCircle2 className="h-4 w-4 shrink-0 text-[#2D4F38]" />
                      )}
                      {picked && isPicked && !isCorrect && (
                        <XCircle className="h-4 w-4 shrink-0 text-[#B83B33]" />
                      )}
                    </button>
                  );
                })}
              </div>

              {picked && (
                <div className="mt-5 rounded-xl border border-[#E6E1D6] bg-[#FAF8F4] p-4">
                  <div className="flex items-center justify-between gap-2">
                    <div
                      className={`text-xs font-bold uppercase tracking-wider ${
                        picked === currentQ.correctOption ? 'text-[#2D4F38]' : 'text-[#8C2D28]'
                      }`}
                    >
                      {picked === currentQ.correctOption
                        ? `Correct (${currentQ.correctOption})`
                        : `You chose ${picked} • Correct Option: ${currentQ.correctOption}`}
                    </div>
                  </div>
                  <p className="mt-1.5 text-sm leading-relaxed text-[#292524]">
                    {currentQ.explanation}
                  </p>
                  <div className="mt-4 flex justify-end">
                    <button
                      onClick={() => {
                        setSprintIdx((i) => i + 1);
                        setLockedAnswer(null);
                      }}
                      className="rounded-lg bg-[#2D4F38] px-4 py-2 text-xs font-semibold text-white hover:bg-[#223D2B]"
                    >
                      Next Question →
                    </button>
                  </div>
                </div>
              )}
            </SurfaceCard>
          ) : (
            <SurfaceCard className="py-12 text-center text-sm text-[#78716C]">
              No 4-option questions match this filter yet.
            </SurfaceCard>
          )}
        </div>
      )}

      {/* MODE 2: 50 SEMESTER I 4-OPTION MOCK TESTS */}
      {mode === 'mocks' && (
        <div>
          {!activeAttempt && !report && (
            <div className="space-y-5">
              {/* Filter & Search Header */}
              <SurfaceCard className="flex flex-wrap items-center justify-between gap-3 py-3.5">
                <div className="flex flex-wrap items-center gap-1.5">
                  {[
                    { id: 'ALL', label: `All (${sortedBanks.length})` },
                    { id: 'GRAND', label: 'Grand 100M (10)' },
                    { id: 'SUBJECT', label: 'Full Subject (5)' },
                    { id: 'VIVA', label: 'Viva & Code' },
                    ...db.subjects
                      .filter((s) => s.id !== 'sub-pt')
                      .map((s) => ({ id: s.id, label: s.shortName })),
                  ].map((f) => (
                    <button
                      key={f.id}
                      onClick={() => setMockFilter(f.id)}
                      className={`rounded-lg border px-2.5 py-1.5 text-xs font-medium transition ${
                        mockFilter === f.id
                          ? 'border-[#2D4F38] bg-[#2D4F38] text-white'
                          : 'border-[#E6E1D6] bg-[#FAF8F4] text-[#57534E] hover:bg-white hover:text-[#1C1917]'
                      }`}
                    >
                      {f.label}
                    </button>
                  ))}
                </div>
                <div className="relative w-full sm:w-64">
                  <Search className="pointer-events-none absolute left-3 top-2.5 h-3.5 w-3.5 text-[#8A8279]" />
                  <input
                    value={mockSearch}
                    onChange={(e) => setMockSearch(e.target.value)}
                    placeholder="Search 50 mock tests..."
                    className="w-full rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] py-1.5 pl-8 pr-3 text-xs text-[#1C1917] focus:border-[#2D4F38] focus:bg-white focus:outline-none"
                  />
                </div>
              </SurfaceCard>

              {/* Symmetrical 3-Column Mock Test Grid */}
              <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3 items-stretch">
                {filteredBanks.map((bank) => {
                  const qCount = getQuestionsForBank(bank, db.mcqQuestions).length;
                  const best = bestByBank.get(bank.id);
                  const subName = bank.subjectId
                    ? subMap.get(bank.subjectId) ?? 'Subject'
                    : 'All 8 Subjects';
                  const tone =
                    bank.category === 'grand_mock'
                      ? 'clay'
                      : bank.category === 'subject_mock'
                        ? 'slate'
                        : bank.category === 'practical_viva'
                          ? 'ochre'
                          : 'moss';
                  return (
                    <SurfaceCard key={bank.id} className="flex flex-col justify-between gap-4">
                      <div>
                        <div className="flex items-center justify-between gap-2">
                          <StatusBadge tone={tone}>{subName}</StatusBadge>
                          {best ? (
                            <StatusBadge tone="moss">
                              Best {best.score}/{best.max}
                            </StatusBadge>
                          ) : (
                            <span className="font-mono text-[11px] text-[#78716C] tabular-nums">
                              {qCount} Qs • {bank.totalMarks}M
                            </span>
                          )}
                        </div>
                        <h3 className="mt-3 text-sm font-bold leading-snug text-[#1C1917]">
                          {bank.title}
                        </h3>
                        <p className="mt-1.5 line-clamp-2 text-xs leading-relaxed text-[#57534E]">
                          {bank.description}
                        </p>
                      </div>

                      <div className="flex items-center justify-between border-t border-[#EFECE4] pt-3">
                        <span className="font-mono text-[11px] text-[#78716C] tabular-nums">
                          {bank.durationMinutes} min • 4-Option
                        </span>
                        <button
                          onClick={() => startMockTest(bank)}
                          className={`inline-flex items-center gap-1.5 rounded-lg px-3.5 py-1.5 text-xs font-semibold text-white transition ${
                            bank.category === 'grand_mock'
                              ? 'bg-[#B2542D] hover:bg-[#934222]'
                              : 'bg-[#2D4F38] hover:bg-[#223D2B]'
                          }`}
                        >
                          <Play className="h-3 w-3" /> Start Test
                        </button>
                      </div>
                    </SurfaceCard>
                  );
                })}
              </div>
            </div>
          )}

          {activeAttempt && activeBank && activeQuestions[examIdx] && (
            <div className="grid grid-cols-1 gap-6 lg:grid-cols-12 items-start">
              <SurfaceCard className="p-6 lg:col-span-8">
                <div className="mb-2 text-[11px] font-semibold uppercase tracking-wider text-[#78716C]">
                  {activeBank.title}
                </div>
                <div className="flex items-center justify-between border-b border-[#EFECE4] pb-4">
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-sm font-bold text-[#1C1917] tabular-nums">
                      Question {examIdx + 1} / {activeQuestions.length}
                    </span>
                    <StatusBadge tone="neutral">
                      {subMap.get(activeQuestions[examIdx].subjectId ?? '') ?? 'General'}
                    </StatusBadge>
                  </div>
                  <div className="inline-flex items-center gap-1.5 rounded-lg border border-[#F0CFC0] bg-[#FAEDE7] px-3 py-1 font-mono text-sm font-bold text-[#9A3412] tabular-nums">
                    <Clock className="h-4 w-4" /> {fmtTime(secLeft)}
                  </div>
                </div>

                {(() => {
                  const q = activeQuestions[examIdx];
                  return (
                    <>
                      <p className="mt-5 text-base font-semibold leading-relaxed text-[#1C1917]">
                        {q.questionText}
                      </p>
                      {q.codeSnippet && (
                        <pre className="mt-3 overflow-x-auto rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] p-3.5 font-mono text-xs text-[#1C1917]">
                          {q.codeSnippet}
                        </pre>
                      )}
                      {q.visualId && (
                        <VisualFigureCard
                          visualId={q.visualId}
                          compact
                          onOpenZoom={(v) => setZoomVisual(v)}
                        />
                      )}
                      <div className="mt-5 space-y-2.5">
                        {(['A', 'B', 'C', 'D'] as const).map((k) => {
                          const txt =
                            k === 'A'
                              ? q.optionA
                              : k === 'B'
                                ? q.optionB
                                : k === 'C'
                                  ? q.optionC
                                  : q.optionD;
                          const sel = tempOpt === k;
                          return (
                            <button
                              key={k}
                              onClick={() => setTempOpt(k)}
                              className={`flex w-full items-center gap-3 rounded-xl border px-4 py-3 text-left text-sm transition ${
                                sel
                                  ? 'border-[#2D4F38] bg-[#EBF2ED] font-medium text-[#1C1917]'
                                  : 'border-[#E6E1D6] bg-[#FAF8F4] text-[#292524] hover:bg-white'
                              }`}
                            >
                              <span className="font-mono text-xs font-bold">{k}.</span>
                              <span>{txt}</span>
                            </button>
                          );
                        })}
                      </div>
                    </>
                  );
                })()}

                <div className="mt-6 flex flex-wrap items-center justify-between gap-2 border-t border-[#EFECE4] pt-4">
                  <div className="flex gap-2">
                    <button
                      onClick={markNext}
                      className="inline-flex items-center gap-1.5 rounded-lg border border-[#EFE0B9] bg-[#FBF4E4] px-3 py-2 text-xs font-semibold text-[#854D0E] hover:bg-[#F5E7C4]"
                    >
                      <Flag className="h-3.5 w-3.5" /> Mark for Review & Next
                    </button>
                    <button
                      onClick={() => {
                        setActiveAttempt(
                          updateCetResponse(activeAttempt, activeQuestions[examIdx].id, 'clear'),
                        );
                        setTempOpt(null);
                      }}
                      className="inline-flex items-center gap-1.5 rounded-lg border border-[#E6E1D6] bg-white px-3 py-2 text-xs font-medium text-[#57534E] hover:bg-[#FAF8F4]"
                    >
                      <RotateCcw className="h-3.5 w-3.5" /> Clear
                    </button>
                  </div>
                  <div className="flex gap-2">
                    <button
                      onClick={saveNext}
                      className="rounded-lg bg-[#2D4F38] px-4 py-2 text-xs font-semibold text-white hover:bg-[#223D2B]"
                    >
                      Save & Next →
                    </button>
                    <button
                      onClick={submitTest}
                      className="rounded-lg bg-[#B2542D] px-4 py-2 text-xs font-semibold text-white hover:bg-[#934222]"
                    >
                      Submit Test
                    </button>
                  </div>
                </div>
              </SurfaceCard>

              <SurfaceCard className="lg:col-span-4">
                <SectionHeader title="Question Palette" subtitle="Click any number to jump" />
                <div className="mt-3 flex flex-wrap gap-1.5 text-[10px]">
                  <StatusBadge tone="moss">Answered</StatusBadge>
                  <StatusBadge tone="brick">Not Answered</StatusBadge>
                  <StatusBadge tone="ochre">Review</StatusBadge>
                  <StatusBadge tone="slate">Ans+Rev</StatusBadge>
                  <StatusBadge tone="neutral">Unvisited</StatusBadge>
                </div>
                <div className="mt-4 grid grid-cols-5 gap-2 tabular-nums">
                  {activeAttempt.responses.map((r, i) => (
                    <button
                      key={r.questionId}
                      onClick={() => jumpExam(i)}
                      className={`h-9 rounded-lg border text-xs transition ${PALETTE_STYLE[r.paletteState]} ${
                        i === examIdx ? 'ring-2 ring-[#1C1917] ring-offset-1' : ''
                      }`}
                    >
                      {i + 1}
                    </button>
                  ))}
                </div>
              </SurfaceCard>
            </div>
          )}

          {report && (
            <SurfaceCard className="space-y-5 p-6">
              <SectionHeader
                title={`${report.bank.title} — ${report.analytics.scoreMarks} / ${report.analytics.maxMarks} (${report.analytics.percentage}%)`}
                subtitle="Result & weak-question spaced-repetition markers saved locally and queued for sync"
                right={
                  <div className="flex gap-2">
                    <button
                      onClick={() => setReport(null)}
                      className="rounded-lg border border-[#E6E1D6] bg-white px-4 py-2 text-xs font-semibold text-[#1C1917] hover:bg-[#FAF8F4]"
                    >
                      All 50 Mocks
                    </button>
                    <button
                      onClick={() => startMockTest(report.bank)}
                      className="rounded-lg bg-[#2D4F38] px-4 py-2 text-xs font-semibold text-white hover:bg-[#223D2B]"
                    >
                      Retake Test
                    </button>
                  </div>
                }
              />
              <div className="grid grid-cols-2 gap-3 sm:grid-cols-4 tabular-nums">
                {[
                  ['Correct', String(report.analytics.correct)],
                  ['Wrong', String(report.analytics.wrong)],
                  ['Accuracy', `${report.analytics.accuracyPct}%`],
                  ['Queued for Review', String(report.analytics.weakQuestionIds.length)],
                ].map(([k, v]) => (
                  <div key={k} className="rounded-xl border border-[#E6E1D6] bg-[#FAF8F4] p-4">
                    <div className="text-xs text-[#78716C]">{k}</div>
                    <div className="mt-1 text-2xl font-bold text-[#1C1917]">{v}</div>
                  </div>
                ))}
              </div>
              <table className="w-full text-left text-sm tabular-nums">
                <thead>
                  <tr className="border-y border-[#E6E1D6] bg-[#FAF8F4] text-[11px] font-semibold uppercase text-[#78716C]">
                    <th className="px-4 py-2">Subject</th>
                    <th className="px-4 py-2 text-right">Attempted</th>
                    <th className="px-4 py-2 text-right">Correct</th>
                    <th className="px-4 py-2 text-right">Accuracy</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#F0ECE3]">
                  {report.analytics.bySubject.map((s) => (
                    <tr key={s.subjectId}>
                      <td className="px-4 py-2.5 font-medium text-[#1C1917]">{s.subjectName}</td>
                      <td className="px-4 py-2.5 text-right text-[#57534E]">
                        {s.attempted}/{s.total}
                      </td>
                      <td className="px-4 py-2.5 text-right font-semibold text-[#2D4F38]">
                        {s.correct}
                      </td>
                      <td className="px-4 py-2.5 text-right text-[#1C1917]">{s.accuracyPct}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>

              {/* Post-Submit Answer Key & Explanations Review */}
              <div className="border-t border-[#EFECE4] pt-4">
                <button
                  type="button"
                  onClick={() => setShowReview((v) => !v)}
                  className="rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-3.5 py-2 text-xs font-semibold text-[#1C1917] hover:border-[#2D4F38]"
                >
                  {showReview ? 'Hide Answer Review' : `Review All ${report.attempt.responses.length} Answers & Explanations`}
                </button>
                {showReview && (
                  <div className="mt-4 max-h-[46vh] space-y-3 overflow-y-auto pr-1">
                    {report.attempt.responses.map((r, idx) => {
                      const q = db.mcqQuestions.find((item) => item.id === r.questionId);
                      if (!q) return null;
                      return (
                        <div
                          key={r.questionId}
                          className="rounded-xl border border-[#E6E1D6] bg-[#FAF8F4] p-4 text-xs"
                        >
                          <div className="flex items-center justify-between gap-2">
                            <span className="font-mono font-bold text-[#1C1917]">Q{idx + 1}</span>
                            <StatusBadge
                              tone={
                                !r.selectedOption
                                  ? 'neutral'
                                  : r.isCorrect
                                    ? 'moss'
                                    : 'brick'
                              }
                            >
                              {!r.selectedOption
                                ? `Skipped • Key: ${q.correctOption}`
                                : r.isCorrect
                                  ? `Correct (${r.selectedOption})`
                                  : `Chose ${r.selectedOption} • Key: ${q.correctOption}`}
                            </StatusBadge>
                          </div>
                          <p className="mt-1.5 font-semibold text-[#1C1917]">{q.questionText}</p>
                          <p className="mt-1 leading-relaxed text-[#57534E]">{q.explanation}</p>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            </SurfaceCard>
          )}
        </div>
      )}

      {zoomVisual && (
        <VisualZoomLightbox
          visuals={[zoomVisual]}
          activeIndex={0}
          onChangeIndex={() => {}}
          onClose={() => setZoomVisual(null)}
        />
      )}

      {/* MODE 3: ADD CUSTOM 4-OPTION QUESTION */}
      {mode === 'add_q' && (
        <SurfaceCard className="mx-auto max-w-2xl space-y-4 p-6">
          <SectionHeader
            title="Add Custom 4-Option Question"
            subtitle="Saved offline immediately and synced to your mobile phone automatically"
          />
          <select
            value={newQ.subjectId}
            onChange={(e) => setNewQ({ ...newQ, subjectId: e.target.value })}
            className="w-full rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-3 py-2 text-sm text-[#1C1917]"
          >
            {db.subjects.map((s) => (
              <option key={s.id} value={s.id}>
                {s.shortName} ({s.courseCode})
              </option>
            ))}
          </select>
          <textarea
            rows={3}
            placeholder="Question stem..."
            value={newQ.questionText}
            onChange={(e) => setNewQ({ ...newQ, questionText: e.target.value })}
            className="w-full rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] p-3 text-sm text-[#1C1917] focus:border-[#2D4F38] focus:bg-white focus:outline-none"
          />
          <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2">
            {(['optionA', 'optionB', 'optionC', 'optionD'] as const).map((field, idx) => (
              <input
                key={field}
                placeholder={`Option ${['A', 'B', 'C', 'D'][idx]}`}
                value={newQ[field]}
                onChange={(e) => setNewQ({ ...newQ, [field]: e.target.value })}
                className="rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-3 py-2 text-sm text-[#1C1917] focus:border-[#2D4F38] focus:bg-white focus:outline-none"
              />
            ))}
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <span className="text-xs font-medium text-[#57534E]">Correct Option:</span>
            {(['A', 'B', 'C', 'D'] as const).map((k) => (
              <button
                key={k}
                onClick={() => setNewQ({ ...newQ, correctOption: k })}
                className={`h-8 w-8 rounded-lg border text-xs font-bold ${
                  newQ.correctOption === k
                    ? 'border-[#2D4F38] bg-[#2D4F38] text-white'
                    : 'border-[#E6E1D6] bg-white text-[#57534E]'
                }`}
              >
                {k}
              </button>
            ))}
          </div>
          <input
            placeholder="Brief explanation (shown after answering)"
            value={newQ.explanation}
            onChange={(e) => setNewQ({ ...newQ, explanation: e.target.value })}
            className="w-full rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-3 py-2 text-sm text-[#1C1917]"
          />
          <button
            onClick={() => {
              if (!newQ.questionText.trim() || !newQ.optionA.trim()) return;
              onAddCustomMcq(newQ);
              setNewQ({
                ...newQ,
                questionText: '',
                optionA: '',
                optionB: '',
                optionC: '',
                optionD: '',
                explanation: '',
              });
              setMode('anti_reels');
            }}
            className="inline-flex items-center gap-2 rounded-lg bg-[#2D4F38] px-4 py-2.5 text-xs font-semibold text-white hover:bg-[#223D2B]"
          >
            <Plus className="h-4 w-4" /> Save Question Offline
          </button>
        </SurfaceCard>
      )}
    </div>
  );
}
