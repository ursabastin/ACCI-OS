import React, { useEffect, useMemo, useRef, useState } from 'react';
import {
  FlatList,
  Modal,
  Platform,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import {
  createCetAttempt,
  getQuestionsForBank,
  selectAntiReelsFeed,
  submitCetAttempt,
  updateCetResponse,
  type AppDatabaseSnapshot,
  type McqAttempt,
  type McqBank,
  type McqOptionKey,
  type McqQuestion,
  type VisualAssetMeta,
} from '@bca/core';
import {
  PrimaryButton,
  SegmentedControl,
  StatusBadge,
  SurfaceCard,
  sharedStyles,
} from '../components/Primitives';
import { MobileVisualCard, VisualZoomModal } from '../components/VisualZoomModal';
import { COLORS, RADIUS, TABULAR_NUMS } from '../theme/tokens';
import { hapticError, hapticLight, hapticSuccess } from '../utils/haptics';

interface Props {
  db: AppDatabaseSnapshot;
  deviceId: string;
  initialMode?: 'sprint' | 'exam';
  onRecordQuickMcq: (questionId: string, isCorrect: boolean) => void;
  onRecordCetAttempt: (attempt: McqAttempt, updatedQuestions: McqQuestion[]) => void;
  onToggleBookmark: (questionId: string) => void;
}

const OPTIONS: { key: McqOptionKey; field: keyof McqQuestion }[] = [
  { key: 'A', field: 'optionA' },
  { key: 'B', field: 'optionB' },
  { key: 'C', field: 'optionC' },
  { key: 'D', field: 'optionD' },
];

export function CetArenaScreen({
  db,
  deviceId,
  initialMode = 'sprint',
  onRecordQuickMcq,
  onRecordCetAttempt,
  onToggleBookmark,
}: Props) {
  const [mode, setMode] = useState<'sprint' | 'exam' | 'saved'>(initialMode);
  const [subjectFilter, setSubjectFilter] = useState<string>('all');
  const [sprintIdx, setSprintIdx] = useState(0);
  const [queueVersion, setQueueVersion] = useState(0);
  const [lockedAnswer, setLockedAnswer] = useState<{
    questionId: string;
    choice: McqOptionKey;
  } | null>(null);
  const [streak, setStreak] = useState(0);
  const [zoomVisual, setZoomVisual] = useState<VisualAssetMeta | null>(null);
  const [showReview, setShowReview] = useState(false);

  // 50-Mock Test Library & Active Timed 4-Option Test State
  const [mockFilter, setMockFilter] = useState<string>('all');
  const [mockSearch, setMockSearch] = useState('');
  const [activeBank, setActiveBank] = useState<McqBank | null>(null);
  const [activeExam, setActiveExam] = useState<McqAttempt | null>(null);
  const [examIdx, setExamIdx] = useState(0);
  const [secondsLeft, setSecondsLeft] = useState(30 * 60);
  const [paletteOpen, setPaletteOpen] = useState(false);
  const [lastResult, setLastResult] = useState<{
    bankTitle: string;
    score: number;
    max: number;
    pct: number;
    correct: number;
    wrong: number;
    unanswered: number;
    responses: McqAttempt['responses'];
  } | null>(null);

  useEffect(() => {
    setMode(initialMode);
  }, [initialMode]);

  useEffect(() => {
    if (!activeExam || activeExam.submittedAt) return;
    const id = setInterval(() => {
      setSecondsLeft((s) => (s > 0 ? s - 1 : 0));
    }, 1000);
    return () => clearInterval(id);
  }, [activeExam]);

  const subMap = useMemo(() => new Map(db.subjects.map((s) => [s.id, s])), [db.subjects]);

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
      if (mockFilter === 'grand' && b.category !== 'grand_mock') return false;
      if (mockFilter === 'subject' && b.category !== 'subject_mock') return false;
      if (mockFilter === 'practical' && b.category !== 'practical_viva') return false;
      if (
        mockFilter !== 'all' &&
        mockFilter !== 'grand' &&
        mockFilter !== 'subject' &&
        mockFilter !== 'practical' &&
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

  const bestScoreByBank = useMemo(() => {
    const map = new Map<string, { score: number; max: number }>();
    for (const att of db.mcqAttempts) {
      if (att.status !== 'completed') continue;
      const prev = map.get(att.bankId);
      if (!prev || att.scoreMarks > prev.score) {
        map.set(att.bankId, { score: att.scoreMarks, max: att.maxMarks });
      }
    }
    return map;
  }, [db.mcqAttempts]);

  // Pin Quick Sprint session queue by questionId so answering NEVER re-sorts mid-question!
  const questionsRef = useRef(db.mcqQuestions);
  questionsRef.current = db.mcqQuestions;
  const totalQuestionsCount = db.mcqQuestions.length;

  const sprintQueueIds = useMemo(
    () =>
      selectAntiReelsFeed(questionsRef.current, {
        subjectId: subjectFilter === 'all' ? undefined : subjectFilter,
        onlyBookmarked: mode === 'saved',
      }).map((q) => q.id),
    [subjectFilter, mode, queueVersion, totalQuestionsCount],
  );
  const activeQId = sprintQueueIds[sprintIdx % Math.max(1, sprintQueueIds.length)];
  const currentQ = useMemo(
    () => (activeQId ? db.mcqQuestions.find((q) => q.id === activeQId) : undefined),
    [activeQId, db.mcqQuestions],
  );
  const sprintChoice =
    currentQ && lockedAnswer?.questionId === currentQ.id ? lockedAnswer.choice : null;

  const startMockTest = (bank: McqBank) => {
    hapticLight();
    const attempt = createCetAttempt({
      bank,
      questions: db.mcqQuestions,
      mode: 'cet_exam',
      deviceId,
    });
    setActiveBank(bank);
    setActiveExam(attempt);
    setExamIdx(0);
    setSecondsLeft(bank.durationMinutes * 60);
    setLastResult(null);
    setShowReview(false);
  };

  const handleSprintAnswer = (key: McqOptionKey) => {
    if (!currentQ || sprintChoice) return;
    setLockedAnswer({ questionId: currentQ.id, choice: key });
    const ok = key === currentQ.correctOption;
    if (ok) {
      hapticSuccess();
      setStreak((s) => s + 1);
    } else {
      hapticError();
      setStreak(0);
    }
    onRecordQuickMcq(currentQ.id, ok);
  };

  const formatTimer = (sec: number) => {
    const m = Math.floor(sec / 60);
    const s = sec % 60;
    return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
  };

  const examQuestion = activeExam
    ? db.mcqQuestions.find((q) => q.id === activeExam.responses[examIdx]?.questionId)
    : null;
  const examResponse = activeExam?.responses[examIdx];

  const finishExam = () => {
    if (!activeExam || !activeBank) return;
    const { completedAttempt, updatedQuestions } = submitCetAttempt(
      activeExam,
      activeBank,
      db.mcqQuestions,
    );
    hapticSuccess();
    onRecordCetAttempt(completedAttempt, updatedQuestions);
    setLastResult({
      bankTitle: activeBank.title,
      score: completedAttempt.scoreMarks,
      max: completedAttempt.maxMarks,
      pct: completedAttempt.accuracyPct,
      correct: completedAttempt.correctCount,
      wrong: completedAttempt.wrongCount,
      unanswered: completedAttempt.totalQuestions - completedAttempt.attemptedCount,
      responses: completedAttempt.responses,
    });
    setActiveExam(null);
    setActiveBank(null);
    setPaletteOpen(false);
  };

  return (
    <View style={styles.root}>
      {/* Top Mode Switcher + Streak */}
      <View style={styles.topBarWrap}>
        <View style={{ flex: 1 }}>
          <SegmentedControl
            value={mode}
            onChange={(v) => {
              hapticLight();
              setMode(v);
              setLockedAnswer(null);
              setSprintIdx(0);
              setQueueVersion((q) => q + 1);
            }}
            options={[
              { value: 'sprint', label: 'Sprint' },
              { value: 'exam', label: `Mocks (${sortedBanks.length})` },
              { value: 'saved', label: 'Saved' },
            ]}
          />
        </View>
        <StatusBadge label={`Streak ${streak}`} tone="clay" />
      </View>

      {/* MODE 1: QUICK 4-OPTION SPRINT & SAVED */}
      {(mode === 'sprint' || mode === 'saved') && (
        <ScrollView
          style={styles.root}
          contentContainerStyle={styles.content}
          showsVerticalScrollIndicator={false}
        >
          <ScrollView
            horizontal
            showsHorizontalScrollIndicator={false}
            contentContainerStyle={styles.filterRow}
          >
            <Pressable
              onPress={() => {
                setSubjectFilter('all');
                setSprintIdx(0);
                setLockedAnswer(null);
              }}
              style={[styles.filterChip, subjectFilter === 'all' && styles.filterChipActive]}
            >
              <Text
                style={[
                  styles.filterChipText,
                  subjectFilter === 'all' && styles.filterChipTextActive,
                ]}
              >
                All ({db.mcqQuestions.length})
              </Text>
            </Pressable>
            {db.subjects.map((s) => (
              <Pressable
                key={s.id}
                onPress={() => {
                  setSubjectFilter(s.id);
                  setSprintIdx(0);
                  setLockedAnswer(null);
                }}
                style={[styles.filterChip, subjectFilter === s.id && styles.filterChipActive]}
              >
                <Text
                  style={[
                    styles.filterChipText,
                    subjectFilter === s.id && styles.filterChipTextActive,
                  ]}
                >
                  {s.shortName}
                </Text>
              </Pressable>
            ))}
          </ScrollView>

          {!currentQ ? (
            <SurfaceCard style={{ alignItems: 'center', paddingVertical: 32, gap: 8 }}>
              <Ionicons name="bookmark-outline" size={28} color={COLORS.inkSubtle} />
              <Text style={styles.emptyTitle}>No 4-option questions in this filter</Text>
              <Text style={styles.emptySub}>
                Bookmark tricky questions during a sprint to revise them here offline.
              </Text>
            </SurfaceCard>
          ) : (
            <SurfaceCard style={{ gap: 14 }}>
              <View style={styles.cardMeta}>
                <View style={styles.metaBadges}>
                  <StatusBadge
                    label={subMap.get(currentQ.subjectId ?? '')?.shortName ?? 'BCA'}
                    tone="moss"
                  />
                  <StatusBadge label={currentQ.difficulty} tone="neutral" />
                  <Text style={styles.counterText}>
                    {(sprintIdx % Math.max(1, sprintQueueIds.length)) + 1} / {sprintQueueIds.length}
                  </Text>
                </View>
                <Pressable
                  onPress={() => {
                    hapticLight();
                    onToggleBookmark(currentQ.id);
                  }}
                  style={styles.iconBtn}
                >
                  <Ionicons
                    name={currentQ.isBookmarked ? 'bookmark' : 'bookmark-outline'}
                    size={18}
                    color={currentQ.isBookmarked ? COLORS.ochre : COLORS.inkMuted}
                  />
                </Pressable>
              </View>

              <Text style={styles.questionText}>{currentQ.questionText}</Text>

              {currentQ.codeSnippet ? (
                <View style={styles.codeBox}>
                  <Text style={styles.codeText}>{currentQ.codeSnippet}</Text>
                </View>
              ) : null}

              {currentQ.visualId ? (
                <MobileVisualCard
                  visualId={currentQ.visualId}
                  compact
                  onPressZoom={(v) => setZoomVisual(v)}
                />
              ) : null}

              <View style={styles.optionsList}>
                {OPTIONS.map(({ key, field }) => {
                  const chosen = sprintChoice === key;
                  const isCorrect = key === currentQ.correctOption;
                  let bg: string = COLORS.subtleSurface;
                  let border: string = COLORS.border;
                  let badgeBg: string = COLORS.rail;
                  let badgeInk: string = COLORS.inkSecondary;

                  if (sprintChoice) {
                    if (isCorrect) {
                      bg = COLORS.mossBg;
                      border = COLORS.moss;
                      badgeBg = COLORS.moss;
                      badgeInk = '#FFFFFF';
                    } else if (chosen) {
                      bg = COLORS.brickBg;
                      border = COLORS.brick;
                      badgeBg = COLORS.brick;
                      badgeInk = '#FFFFFF';
                    }
                  }

                  return (
                    <Pressable
                      key={key}
                      disabled={Boolean(sprintChoice)}
                      onPress={() => handleSprintAnswer(key)}
                      style={({ pressed }) => [
                        styles.optionRow,
                        { backgroundColor: bg, borderColor: border },
                        pressed && !sprintChoice && { opacity: 0.85 },
                      ]}
                    >
                      <View style={[styles.optionKey, { backgroundColor: badgeBg }]}>
                        <Text style={[styles.optionKeyText, { color: badgeInk }]}>{key}</Text>
                      </View>
                      <Text style={styles.optionLabel}>{String(currentQ[field])}</Text>
                    </Pressable>
                  );
                })}
              </View>

              {sprintChoice && (
                <View style={styles.explainBox}>
                  <Text style={sharedStyles.eyebrow}>
                    {sprintChoice === currentQ.correctOption
                      ? 'Correct Answer'
                      : `Correct Option: ${currentQ.correctOption}`}
                  </Text>
                  <Text style={styles.explainText}>{currentQ.explanation}</Text>
                  <PrimaryButton
                    label="Next Question"
                    variant="moss"
                    icon={<Ionicons name="arrow-forward" size={16} color="#FFFFFF" />}
                    onPress={() => {
                      hapticLight();
                      setLockedAnswer(null);
                      setSprintIdx((i) => i + 1);
                    }}
                    style={{ marginTop: 10 }}
                  />
                </View>
              )}
            </SurfaceCard>
          )}
        </ScrollView>
      )}

      {/* MODE 2A: 50 SEMESTER I 4-OPTION MOCK TESTS CATALOG */}
      {mode === 'exam' && !activeExam && (
        <View style={styles.root}>
          <View style={styles.railWrap}>
            <ScrollView
              horizontal
              showsHorizontalScrollIndicator={false}
              contentContainerStyle={styles.railContent}
            >
              {[
                { id: 'all', label: `All (${sortedBanks.length})` },
                { id: 'grand', label: 'Grand 100M (10)' },
                { id: 'subject', label: 'Full Subject (5)' },
                { id: 'practical', label: 'Viva & Code' },
                ...db.subjects
                  .filter((s) => s.id !== 'sub-pt')
                  .map((s) => ({ id: s.id, label: s.shortName })),
              ].map((chip) => {
                const active = mockFilter === chip.id;
                return (
                  <Pressable
                    key={chip.id}
                    onPress={() => {
                      hapticLight();
                      setMockFilter(chip.id);
                    }}
                    style={[styles.filterChip, active && styles.filterChipActive]}
                  >
                    <Text style={[styles.filterChipText, active && styles.filterChipTextActive]}>
                      {chip.label}
                    </Text>
                  </Pressable>
                );
              })}
            </ScrollView>
          </View>

          <FlatList
            style={styles.root}
            data={filteredBanks}
            keyExtractor={(b) => b.id}
            contentContainerStyle={styles.content}
            showsVerticalScrollIndicator={false}
            ListHeaderComponent={
              <View style={{ gap: 12, marginBottom: 4 }}>
                {lastResult && (
                  <SurfaceCard style={styles.resultCard}>
                    <Text style={sharedStyles.eyebrow}>Completed: {lastResult.bankTitle}</Text>
                    <Text style={styles.resultScore}>
                      {lastResult.score} / {lastResult.max} Marks ({lastResult.pct}%)
                    </Text>
                    <Text style={styles.emptySub}>
                      Correct: {lastResult.correct} • Wrong: {lastResult.wrong} • Unanswered:{' '}
                      {lastResult.unanswered}
                    </Text>
                    <PrimaryButton
                      label={showReview ? 'Hide Answer Key' : `Review ${lastResult.responses.length} Answers`}
                      variant="outline"
                      onPress={() => {
                        hapticLight();
                        setShowReview((v) => !v);
                      }}
                      style={{ marginTop: 8, minHeight: 38, paddingVertical: 6 }}
                    />
                    {showReview && (
                      <View style={{ marginTop: 10, gap: 8 }}>
                        {lastResult.responses.map((r, i) => {
                          const q = db.mcqQuestions.find((item) => item.id === r.questionId);
                          if (!q) return null;
                          return (
                            <View
                              key={r.questionId}
                              style={{
                                borderWidth: 1,
                                borderColor: COLORS.border,
                                borderRadius: RADIUS.md,
                                padding: 10,
                                backgroundColor: COLORS.subtleSurface,
                                gap: 4,
                              }}
                            >
                              <Text style={{ fontSize: 11, fontWeight: '700', color: r.isCorrect ? COLORS.moss : COLORS.brick }}>
                                Q{i + 1} • {!r.selectedOption ? `Skipped (Key: ${q.correctOption})` : r.isCorrect ? `Correct (${r.selectedOption})` : `Chose ${r.selectedOption} • Key: ${q.correctOption}`}
                              </Text>
                              <Text style={{ fontSize: 12.5, fontWeight: '600', color: COLORS.ink }}>
                                {q.questionText}
                              </Text>
                              <Text style={{ fontSize: 11.5, color: COLORS.inkSecondary, lineHeight: 16 }}>
                                {q.explanation}
                              </Text>
                            </View>
                          );
                        })}
                      </View>
                    )}
                  </SurfaceCard>
                )}

                <View style={styles.searchBox}>
                  <Ionicons name="search-outline" size={16} color={COLORS.inkMuted} />
                  <TextInput
                    value={mockSearch}
                    onChangeText={setMockSearch}
                    placeholder="Search 50 Semester I 4-option mock tests..."
                    placeholderTextColor={COLORS.inkSubtle}
                    style={styles.searchInput}
                  />
                </View>
              </View>
            }
            renderItem={({ item: bank }) => {
              const qCount = getQuestionsForBank(bank, db.mcqQuestions).length;
              const best = bestScoreByBank.get(bank.id);
              const subName = bank.subjectId
                ? subMap.get(bank.subjectId)?.shortName ?? 'Subject'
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
                <SurfaceCard style={styles.mockCard}>
                  <View style={styles.cardMeta}>
                    <View style={styles.metaBadges}>
                      <StatusBadge label={subName} tone={tone} />
                      <StatusBadge
                        label={`${qCount} Qs • ${bank.totalMarks}M • ${bank.durationMinutes}m`}
                        tone="neutral"
                      />
                    </View>
                    {best && (
                      <StatusBadge label={`Best ${best.score}/${best.max}`} tone="moss" />
                    )}
                  </View>
                  <Text style={styles.mockTitle}>{bank.title}</Text>
                  <Text style={styles.mockDesc} numberOfLines={2}>
                    {bank.description}
                  </Text>
                  <PrimaryButton
                    label="Start 4-Option Test"
                    variant={bank.category === 'grand_mock' ? 'clay' : 'moss'}
                    icon={<Ionicons name="play-outline" size={15} color="#FFFFFF" />}
                    onPress={() => startMockTest(bank)}
                    style={{ minHeight: 40, paddingVertical: 8 }}
                  />
                </SurfaceCard>
              );
            }}
          />
        </View>
      )}

      {/* MODE 2B: ACTIVE TIMED 4-OPTION TEST WINDOW */}
      {mode === 'exam' && activeExam && activeBank && examQuestion && examResponse && (
        <ScrollView
          style={styles.root}
          contentContainerStyle={styles.content}
          showsVerticalScrollIndicator={false}
        >
          <SurfaceCard style={{ gap: 14 }}>
            <Text style={sharedStyles.eyebrow} numberOfLines={1}>
              {activeBank.title}
            </Text>
            <View style={styles.cardMeta}>
              <View style={styles.metaBadges}>
                <Text style={styles.examQNum}>
                  Q {examIdx + 1} / {activeExam.responses.length}
                </Text>
                <StatusBadge
                  label={subMap.get(examQuestion.subjectId ?? '')?.shortName ?? 'BCA'}
                  tone="neutral"
                />
              </View>
              <View style={styles.timerRow}>
                <View style={styles.timerPill}>
                  <Ionicons name="time-outline" size={14} color={COLORS.clay} />
                  <Text style={styles.timerText}>{formatTimer(secondsLeft)}</Text>
                </View>
                <Pressable onPress={() => setPaletteOpen(true)} style={styles.paletteTrigger}>
                  <Ionicons name="grid-outline" size={16} color={COLORS.ink} />
                </Pressable>
              </View>
            </View>

            <Text style={styles.questionText}>{examQuestion.questionText}</Text>

            {examQuestion.codeSnippet ? (
              <View style={styles.codeBox}>
                <Text style={styles.codeText}>{examQuestion.codeSnippet}</Text>
              </View>
            ) : null}

            {examQuestion.visualId ? (
              <MobileVisualCard
                visualId={examQuestion.visualId}
                compact
                onPressZoom={(v) => setZoomVisual(v)}
              />
            ) : null}

            <View style={styles.optionsList}>
              {OPTIONS.map(({ key, field }) => {
                const selected = examResponse.selectedOption === key;
                return (
                  <Pressable
                    key={key}
                    onPress={() => {
                      hapticLight();
                      setActiveExam(updateCetResponse(activeExam, examQuestion.id, 'save', key));
                    }}
                    style={[
                      styles.optionRow,
                      {
                        backgroundColor: selected ? COLORS.mossBg : COLORS.subtleSurface,
                        borderColor: selected ? COLORS.moss : COLORS.border,
                      },
                    ]}
                  >
                    <View
                      style={[
                        styles.optionKey,
                        { backgroundColor: selected ? COLORS.moss : COLORS.rail },
                      ]}
                    >
                      <Text
                        style={[
                          styles.optionKeyText,
                          { color: selected ? '#FFFFFF' : COLORS.inkSecondary },
                        ]}
                      >
                        {key}
                      </Text>
                    </View>
                    <Text style={styles.optionLabel}>{String(examQuestion[field])}</Text>
                  </Pressable>
                );
              })}
            </View>

            <View style={styles.cbtFooter}>
              <PrimaryButton
                label="Review"
                variant="outline"
                onPress={() => {
                  setActiveExam(
                    updateCetResponse(
                      activeExam,
                      examQuestion.id,
                      'mark_review',
                      examResponse.selectedOption,
                    ),
                  );
                  if (examIdx < activeExam.responses.length - 1) setExamIdx((i) => i + 1);
                }}
                style={{ flex: 1 }}
              />
              <PrimaryButton
                label={examIdx < activeExam.responses.length - 1 ? 'Save & Next' : 'Finish'}
                variant="moss"
                onPress={() => {
                  if (examIdx < activeExam.responses.length - 1) {
                    setExamIdx((i) => i + 1);
                  } else {
                    finishExam();
                  }
                }}
                style={{ flex: 1.2 }}
              />
              <PrimaryButton
                label="Submit"
                variant="clay"
                onPress={finishExam}
                style={{ flex: 0.9 }}
              />
            </View>
          </SurfaceCard>
        </ScrollView>
      )}

      {/* Native Modal Bottom Sheet: 5-State Question Palette */}
      <Modal
        visible={paletteOpen}
        animationType="slide"
        transparent
        onRequestClose={() => setPaletteOpen(false)}
      >
        <View style={styles.modalBackdrop}>
          <View style={styles.sheet}>
            <View style={styles.sheetHandle} />
            <View style={styles.sheetHeader}>
              <Text style={styles.examHeroTitle}>Question Palette</Text>
              <Pressable onPress={() => setPaletteOpen(false)} style={styles.iconBtn}>
                <Ionicons name="close" size={20} color={COLORS.ink} />
              </Pressable>
            </View>
            <View style={styles.legendRow}>
              <StatusBadge label="Answered" tone="moss" />
              <StatusBadge label="Review" tone="ochre" />
              <StatusBadge label="Ans+Rev" tone="slate" />
              <StatusBadge label="Unvisited" tone="neutral" />
            </View>
            <ScrollView contentContainerStyle={styles.paletteGrid}>
              {activeExam?.responses.map((r, idx) => {
                const bg =
                  r.paletteState === 'answered'
                    ? COLORS.mossBg
                    : r.paletteState === 'marked_review'
                      ? COLORS.ochreBg
                      : r.paletteState === 'answered_marked'
                        ? COLORS.slateBg
                        : r.paletteState === 'not_answered'
                          ? COLORS.brickBg
                          : COLORS.subtleSurface;
                const border = idx === examIdx ? COLORS.ink : COLORS.border;
                return (
                  <Pressable
                    key={r.questionId}
                    onPress={() => {
                      setExamIdx(idx);
                      setPaletteOpen(false);
                    }}
                    style={[styles.palCell, { backgroundColor: bg, borderColor: border }]}
                  >
                    <Text style={styles.palNum}>{idx + 1}</Text>
                  </Pressable>
                );
              })}
            </ScrollView>
          </View>
        </View>
      </Modal>

      <VisualZoomModal
        visuals={zoomVisual ? [zoomVisual] : []}
        activeIndex={zoomVisual ? 0 : null}
        onChangeIndex={() => {}}
        onClose={() => setZoomVisual(null)}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1 },
  topBarWrap: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 10,
    paddingHorizontal: 16,
    paddingTop: 12,
    paddingBottom: 8,
  },
  railWrap: {
    flexShrink: 0,
    height: 48,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.border,
    backgroundColor: COLORS.subtleSurface,
    justifyContent: 'center',
  },
  railContent: { paddingHorizontal: 16, alignItems: 'center', gap: 8 },
  content: { padding: 16, paddingTop: 12, gap: 12, paddingBottom: 32 },
  filterRow: { gap: 8, paddingVertical: 2 },
  filterChip: {
    paddingHorizontal: 12,
    paddingVertical: 7,
    borderRadius: RADIUS.pill,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.surface,
  },
  filterChipActive: { backgroundColor: COLORS.moss, borderColor: COLORS.moss },
  filterChipText: { fontSize: 12, fontWeight: '600', color: COLORS.inkSecondary },
  filterChipTextActive: { color: '#FFFFFF' },
  searchBox: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    backgroundColor: COLORS.surface,
    borderRadius: RADIUS.md,
    borderWidth: 1,
    borderColor: COLORS.border,
    paddingHorizontal: 12,
    height: 42,
  },
  searchInput: { flex: 1, fontSize: 13, color: COLORS.ink },
  cardMeta: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: 8,
  },
  metaBadges: { flexDirection: 'row', alignItems: 'center', flexWrap: 'wrap', gap: 6, flex: 1 },
  counterText: { fontSize: 12, color: COLORS.inkMuted, ...TABULAR_NUMS },
  iconBtn: {
    width: 36,
    height: 36,
    borderRadius: RADIUS.sm,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.subtleSurface,
    alignItems: 'center',
    justifyContent: 'center',
  },
  questionText: {
    fontSize: 16,
    fontWeight: '700',
    lineHeight: 23,
    color: COLORS.ink,
  },
  codeBox: {
    borderRadius: RADIUS.sm,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.rail,
    padding: 10,
  },
  codeText: {
    fontFamily: Platform.OS === 'ios' ? 'Menlo' : 'monospace',
    fontSize: 12.5,
    lineHeight: 19,
    color: COLORS.ink,
  },
  optionsList: { gap: 10 },
  optionRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
    borderWidth: 1,
    borderRadius: RADIUS.md,
    padding: 12,
    minHeight: 52,
  },
  optionKey: {
    width: 28,
    height: 28,
    borderRadius: 8,
    alignItems: 'center',
    justifyContent: 'center',
  },
  optionKeyText: { fontSize: 12, fontWeight: '700' },
  optionLabel: { flex: 1, fontSize: 14, lineHeight: 20, color: COLORS.inkBody },
  explainBox: {
    borderRadius: RADIUS.md,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.subtleSurface,
    padding: 14,
  },
  explainText: { marginTop: 6, fontSize: 13, lineHeight: 19, color: COLORS.inkSecondary },
  emptyTitle: { fontSize: 15, fontWeight: '700', color: COLORS.ink },
  emptySub: { fontSize: 13, lineHeight: 19, color: COLORS.inkSecondary },
  mockCard: { gap: 8 },
  mockTitle: { fontSize: 14, fontWeight: '700', lineHeight: 20, color: COLORS.ink },
  mockDesc: { fontSize: 12, lineHeight: 18, color: COLORS.inkMuted },
  resultCard: {
    borderColor: COLORS.mossBorder,
    backgroundColor: COLORS.mossBg,
    gap: 4,
  },
  resultScore: { fontSize: 22, fontWeight: '700', color: COLORS.moss, ...TABULAR_NUMS },
  examHeroTitle: { fontSize: 17, fontWeight: '700', color: COLORS.ink },
  examQNum: { fontSize: 14, fontWeight: '700', color: COLORS.ink, ...TABULAR_NUMS },
  timerRow: { flexDirection: 'row', alignItems: 'center', gap: 8 },
  timerPill: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: RADIUS.sm,
    borderWidth: 1,
    borderColor: COLORS.clayBorder,
    backgroundColor: COLORS.clayBg,
  },
  timerText: { fontSize: 13, fontWeight: '700', color: COLORS.clay, ...TABULAR_NUMS },
  paletteTrigger: {
    width: 34,
    height: 34,
    borderRadius: RADIUS.sm,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.subtleSurface,
    alignItems: 'center',
    justifyContent: 'center',
  },
  cbtFooter: { flexDirection: 'row', gap: 8, marginTop: 4 },
  modalBackdrop: {
    flex: 1,
    backgroundColor: 'rgba(28, 25, 23, 0.45)',
    justifyContent: 'flex-end',
  },
  sheet: {
    backgroundColor: COLORS.surface,
    borderTopLeftRadius: RADIUS.xl,
    borderTopRightRadius: RADIUS.xl,
    padding: 20,
    maxHeight: '78%',
    gap: 14,
  },
  sheetHandle: {
    alignSelf: 'center',
    width: 40,
    height: 4,
    borderRadius: 2,
    backgroundColor: COLORS.border,
  },
  sheetHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  legendRow: { flexDirection: 'row', flexWrap: 'wrap', gap: 6 },
  paletteGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
    paddingBottom: 24,
  },
  palCell: {
    width: '17.8%',
    height: 42,
    borderRadius: RADIUS.sm,
    borderWidth: 1.5,
    alignItems: 'center',
    justifyContent: 'center',
  },
  palNum: { fontSize: 13, fontWeight: '700', color: COLORS.ink, ...TABULAR_NUMS },
});
