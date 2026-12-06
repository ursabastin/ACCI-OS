import { useMemo, useState } from 'react';
import { BookOpen, CheckCircle2, Circle, PlayCircle, Search, Star } from 'lucide-react';
import {
  formatDurationSeconds,
  getVideoForTopic,
  type AppDatabaseSnapshot,
  type SyllabusTopic,
  type TopicMasteryStatus,
  type VideoProgress,
} from '@bca/core';
import { SectionHeader, StatusBadge, SurfaceCard, type BadgeTone } from './ui/Primitives';
import { FocusVideoPlayer, type VideoWindowMode } from './FocusVideoPlayer';

interface Props {
  db: AppDatabaseSnapshot;
  isOnline: boolean;
  onUpdateTopic: (id: string, status: TopicMasteryStatus, confidence?: 1 | 2 | 3 | 4 | 5) => void;
  onSampleVideoProgress: (sample: {
    topicId: string;
    youtubeId: string;
    currentSec: number;
    durationSec: number;
    deltaWatchedSec: number;
    forceComplete?: boolean;
  }) => { wasSkipBlocked: boolean; snapBackSec: number | null; justCompleted: boolean };
  onUpsertNote?: (note: {
    subjectId: string;
    unitId?: string | null;
    topicId?: string | null;
    title: string;
    markdownBody: string;
    isPinned?: boolean;
  }) => string;
}

const STATUS_META: Record<TopicMasteryStatus, { label: string; tone: BadgeTone }> = {
  not_started: { label: 'Not Started', tone: 'neutral' },
  learning: { label: 'Learning', tone: 'slate' },
  revised: { label: 'Revised', tone: 'ochre' },
  exam_ready: { label: 'Exam Ready', tone: 'moss' },
};
const STATUS_ORDER: TopicMasteryStatus[] = ['not_started', 'learning', 'revised', 'exam_ready'];

export function SyllabusView({
  db,
  isOnline,
  onUpdateTopic,
  onSampleVideoProgress,
  onUpsertNote,
}: Props) {
  const [selectedSubjectId, setSelectedSubjectId] = useState(db.subjects[0]?.id ?? '');
  const [selectedTopicId, setSelectedTopicId] = useState<string | null>(null);
  const [watchingTopicId, setWatchingTopicId] = useState<string | null>(null);
  const [playerMode, setPlayerMode] = useState<VideoWindowMode>('normal');
  const [query, setQuery] = useState('');

  const selectedSubject = db.subjects.find((s) => s.id === selectedSubjectId) ?? db.subjects[0];

  const videoProgressMap = useMemo(() => {
    const map = new Map<string, VideoProgress>();
    for (const vp of db.videoProgress ?? []) {
      if (!vp.deletedAt) map.set(vp.topicId, vp);
    }
    return map;
  }, [db.videoProgress]);

  const subjectUnits = useMemo(
    () =>
      db.units
        .filter((u) => !u.deletedAt && u.subjectId === selectedSubject?.id)
        .sort((a, b) => a.sortOrder - b.sortOrder),
    [db.units, selectedSubject],
  );

  const subjectTopics = useMemo(() => {
    const q = query.trim().toLowerCase();
    return db.topics.filter(
      (t) =>
        !t.deletedAt &&
        t.subjectId === selectedSubject?.id &&
        (!q || t.verbatimText.toLowerCase().includes(q) || t.topicCode.toLowerCase().includes(q)),
    );
  }, [db.topics, selectedSubject, query]);

  const activeTopic: SyllabusTopic | null =
    db.topics.find((t) => t.id === selectedTopicId) ?? subjectTopics[0] ?? null;

  const watchingTopic: SyllabusTopic | null = watchingTopicId
    ? db.topics.find((t) => t.id === watchingTopicId) ?? null
    : null;
  const watchingVideo = watchingTopic ? getVideoForTopic(watchingTopic.id) : undefined;
  const activeTopicVideo = activeTopic ? getVideoForTopic(activeTopic.id) : undefined;
  const activeTopicProgress = activeTopic ? videoProgressMap.get(activeTopic.id) : undefined;

  const relatedMcqs = useMemo(
    () =>
      activeTopic
        ? db.mcqQuestions.filter(
            (m) => !m.deletedAt && (m.unitId === activeTopic.unitId || m.subjectId === activeTopic.subjectId),
          ).length
        : 0,
    [db.mcqQuestions, activeTopic],
  );

  const relatedNotes = useMemo(
    () =>
      activeTopic
        ? db.notes.filter((n) => !n.deletedAt && n.subjectId === activeTopic.subjectId)
        : [],
    [db.notes, activeTopic],
  );

  return (
    <div className="grid grid-cols-1 items-start gap-6 lg:grid-cols-12">
      {/* Column 1 (3 cols): Clean Subject Rail — hidden only during Expanded Theater so same video DOM node spans full 12 cols */}
      <SurfaceCard
        padded={false}
        className={`overflow-hidden ${playerMode === 'expanded' && watchingTopic ? 'lg:col-span-3 lg:order-2' : 'lg:col-span-3'}`}
      >
        <div className="border-b border-[#EFECE4] bg-[#FAF8F4] px-4 py-3">
          <div className="text-[11px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
            Semester I Curriculum ({db.subjects.length})
          </div>
        </div>
        <div className="divide-y divide-[#F0ECE3]">
          {db.subjects.map((sub) => {
            const list = db.topics.filter((t) => !t.deletedAt && t.subjectId === sub.id);
            const done = list.filter((t) => t.status === 'revised' || t.status === 'exam_ready').length;
            const pct = list.length ? Math.round((done / list.length) * 100) : 0;
            const active = sub.id === selectedSubject?.id;
            return (
              <button
                key={sub.id}
                onClick={() => {
                  setSelectedSubjectId(sub.id);
                  setSelectedTopicId(null);
                  setWatchingTopicId(null);
                }}
                className={`w-full px-4 py-3 text-left transition ${
                  active
                    ? 'border-l-[3px] border-l-[#2D4F38] bg-[#EBF2ED]/50'
                    : 'border-l-[3px] border-l-transparent hover:bg-[#FAF8F4]'
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="truncate text-sm font-semibold text-[#1C1917]">{sub.shortName}</span>
                  <span className="font-mono text-[11px] text-[#78716C] tabular-nums">{pct}%</span>
                </div>
                <div className="mt-0.5 flex items-center justify-between text-[11px] text-[#78716C]">
                  <span className="font-mono">{sub.courseCode}</span>
                  <span className="tabular-nums">
                    {done}/{list.length}
                  </span>
                </div>
                <div className="mt-2 h-1 overflow-hidden rounded-full bg-[#EFECE4]">
                  <div
                    className="h-full rounded-full bg-[#2D4F38] transition-all"
                    style={{ width: `${pct}%` }}
                  />
                </div>
              </button>
            );
          })}
        </div>
      </SurfaceCard>

      {/* Column 2: Normal 6 cols -> Expanded Theater 12 cols (SAME DOM NODE — ZERO YT.Player remount!) */}
      <div
        className={`space-y-4 ${
          playerMode === 'expanded' && watchingTopic ? 'lg:col-span-12 lg:order-1' : 'lg:col-span-6'
        }`}
      >
        {selectedSubject && (
          <SurfaceCard>
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <div className="flex items-center gap-2">
                  <StatusBadge tone="moss">{selectedSubject.courseCode}</StatusBadge>
                  <StatusBadge tone="neutral">{selectedSubject.category}</StatusBadge>
                  {selectedSubject.isGraded && (
                    <span className="text-xs text-[#78716C]">
                      {selectedSubject.creditsTheory} Th + {selectedSubject.creditsPractical} Pr Credits
                    </span>
                  )}
                </div>
                <h2 className="mt-1.5 text-lg font-bold tracking-tight text-[#1C1917]">
                  {selectedSubject.title}
                </h2>
                <p className="text-xs text-[#78716C]">
                  {selectedSubject.teacherName} • {selectedSubject.classroom}
                </p>
              </div>
              <div className="relative w-full sm:w-56">
                <Search className="pointer-events-none absolute left-3 top-2.5 h-3.5 w-3.5 text-[#8A8279]" />
                <input
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="Filter topics..."
                  className="w-full rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] py-1.5 pl-8 pr-3 text-xs text-[#1C1917] placeholder-[#8A8279] focus:border-[#2D4F38] focus:bg-white focus:outline-none"
                />
              </div>
            </div>
          </SurfaceCard>
        )}

        {/* Active In-App Focus Video Player (Strict 1x Lock + 4 Persistent Modes + Unified Offline Logo Card) */}
        {watchingTopic && watchingVideo && (
          <FocusVideoPlayer
            video={watchingVideo}
            topicCode={watchingTopic.topicCode}
            topicTitle={watchingTopic.verbatimText}
            progress={videoProgressMap.get(watchingTopic.id)}
            isOnline={isOnline}
            endSec={null}
            windowMode={playerMode}
            onWindowModeChange={setPlayerMode}
            onSampleProgress={onSampleVideoProgress}
            onPinNote={
              onUpsertNote
                ? ({ topicCode, topicTitle, timestampSec, videoTitle }) => {
                    onUpsertNote({
                      subjectId: watchingTopic.subjectId,
                      unitId: watchingTopic.unitId,
                      topicId: watchingTopic.id,
                      title: `Lecture Note — Topic ${topicCode} (${formatDurationSeconds(timestampSec)})`,
                      markdownBody: `### Topic ${topicCode}: ${topicTitle}\n\n- **Lecture:** ${videoTitle}\n- **Timestamp:** \`${formatDurationSeconds(timestampSec)}\`\n\nKey takeaway:\n- `,
                      isPinned: true,
                    });
                  }
                : undefined
            }
            onClose={() => {
              setPlayerMode('normal');
              setWatchingTopicId(null);
            }}
          />
        )}

        {subjectUnits.map((unit) => {
          const unitTopics = subjectTopics.filter((t) => t.unitId === unit.id);
          if (query && unitTopics.length === 0) return null;
          return (
            <SurfaceCard key={unit.id} padded={false} className="overflow-hidden">
              <div className="flex items-center justify-between border-b border-[#EFECE4] bg-[#FAF8F4] px-5 py-3">
                <h3 className="text-sm font-semibold text-[#1C1917]">
                  Unit {unit.unitNumber}: {unit.title}
                </h3>
                <span className="font-mono text-xs text-[#78716C] tabular-nums">
                  {unit.allocatedHours} hrs
                </span>
              </div>
              <div className="divide-y divide-[#F0ECE3]">
                {unitTopics.map((topic) => {
                  const st = STATUS_META[topic.status];
                  const next = STATUS_ORDER[(STATUS_ORDER.indexOf(topic.status) + 1) % STATUS_ORDER.length];
                  const isSel = activeTopic?.id === topic.id;
                  const vid = getVideoForTopic(topic.id);
                  const vp = videoProgressMap.get(topic.id);
                  const isWatching = watchingTopicId === topic.id;

                  return (
                    <div
                      key={topic.id}
                      onClick={() => setSelectedTopicId(topic.id)}
                      className={`flex cursor-pointer items-start justify-between gap-3 px-5 py-3 transition ${
                        isSel ? 'bg-[#EBF2ED]/45' : 'hover:bg-[#FAF8F4]'
                      }`}
                    >
                      <div className="flex min-w-0 flex-1 items-start gap-2.5">
                        {topic.status === 'exam_ready' ? (
                          <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-[#2D4F38]" />
                        ) : (
                          <Circle className="mt-0.5 h-4 w-4 shrink-0 text-[#D6CFC2]" />
                        )}
                        <div className="min-w-0 flex-1">
                          <p className="text-sm leading-snug text-[#292524]">
                            <span className="mr-2 font-mono text-xs font-semibold text-[#2D4F38]">
                              {topic.topicCode}
                            </span>
                            {topic.verbatimText}
                          </p>
                          {vid && (
                            <div className="mt-1.5 flex flex-wrap items-center gap-2">
                              <button
                                type="button"
                                onClick={(e) => {
                                  e.stopPropagation();
                                  setSelectedTopicId(topic.id);
                                  setWatchingTopicId(isWatching ? null : topic.id);
                                }}
                                className={`inline-flex items-center gap-1 rounded-md border px-2 py-0.5 text-[11px] font-semibold transition ${
                                  isWatching
                                    ? 'border-[#2D4F38] bg-[#2D4F38] text-white'
                                    : vp?.isCompleted
                                      ? 'border-[#C7DBC9] bg-[#EBF2ED] text-[#2D4F38]'
                                      : 'border-[#E6E1D6] bg-white text-[#292524] hover:border-[#2D4F38] hover:text-[#2D4F38]'
                                }`}
                              >
                                <PlayCircle className="h-3 w-3" />
                                <span>
                                  {isWatching
                                    ? 'Playing'
                                    : vp?.isCompleted
                                      ? 'Watched ✓'
                                      : vp && vp.completedPct > 0
                                        ? `Resume ${vp.completedPct}%`
                                        : 'Watch Lecture'}
                                </span>
                              </button>
                              <span className="font-mono text-[10px] text-[#78716C] tabular-nums">
                                {formatDurationSeconds(vid.durationSec)} • {vid.channel}
                              </span>
                            </div>
                          )}
                        </div>
                      </div>
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          onUpdateTopic(topic.id, next);
                        }}
                        className="shrink-0"
                        title="Click to advance mastery state"
                      >
                        <StatusBadge tone={st.tone}>{st.label}</StatusBadge>
                      </button>
                    </div>
                  );
                })}
              </div>
            </SurfaceCard>
          );
        })}
      </div>

      {/* Column 3 (3 cols): Topic Inspector Panel — pushes below during Expanded Theater */}
      <SurfaceCard
        className={`space-y-5 ${
          playerMode === 'expanded' && watchingTopic
            ? 'lg:col-span-9 lg:order-3'
            : 'sticky top-6 lg:col-span-3'
        }`}
      >
        <SectionHeader
          title="Topic Inspector"
          subtitle="Mastery, focus lecture & linked material"
        />
        {activeTopic ? (
          <div className="space-y-4">
            <div>
              <span className="font-mono text-xs font-bold text-[#2D4F38]">
                Topic {activeTopic.topicCode}
              </span>
              <p className="mt-1 text-sm leading-relaxed text-[#1C1917]">
                {activeTopic.verbatimText}
              </p>
            </div>

            {activeTopicVideo && (
              <div className="rounded-xl border border-[#E6E1D6] bg-[#FAF8F4] p-3">
                <div className="flex items-center justify-between gap-2">
                  <span className="text-[10px] font-semibold uppercase tracking-wider text-[#2D4F38]">
                    Focus Lecture
                  </span>
                  <span className="font-mono text-[11px] font-bold text-[#1C1917] tabular-nums">
                    {activeTopicProgress?.completedPct ?? 0}%
                  </span>
                </div>
                <p className="mt-1 line-clamp-2 text-xs font-semibold text-[#1C1917]">
                  {activeTopicVideo.title}
                </p>
                <p className="mt-0.5 text-[11px] text-[#78716C]">
                  {activeTopicVideo.channel} • {formatDurationSeconds(activeTopicVideo.durationSec)}
                </p>
                <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-[#E6E1D6]">
                  <div
                    className="h-full rounded-full bg-[#2D4F38] transition-all"
                    style={{ width: `${activeTopicProgress?.completedPct ?? 0}%` }}
                  />
                </div>
                <button
                  type="button"
                  onClick={() => setWatchingTopicId(activeTopic.id)}
                  className="mt-2.5 inline-flex w-full items-center justify-center gap-1.5 rounded-lg bg-[#2D4F38] px-3 py-2 text-xs font-semibold text-white transition hover:bg-[#223D2B]"
                >
                  <PlayCircle className="h-3.5 w-3.5" />
                  <span>
                    {activeTopicProgress?.isCompleted
                      ? 'Replay Lecture'
                      : activeTopicProgress && activeTopicProgress.completedPct > 0
                        ? 'Resume Focus Lecture'
                        : 'Watch Focus Lecture'}
                  </span>
                </button>
              </div>
            )}

            <div>
              <div className="mb-1.5 text-[11px] font-semibold uppercase tracking-wider text-[#78716C]">
                Mastery State
              </div>
              <div className="grid grid-cols-2 gap-1.5">
                {STATUS_ORDER.map((s) => (
                  <button
                    key={s}
                    onClick={() => onUpdateTopic(activeTopic.id, s)}
                    className={`rounded-lg border px-2.5 py-1.5 text-xs font-medium transition ${
                      activeTopic.status === s
                        ? 'border-[#2D4F38] bg-[#2D4F38] text-white'
                        : 'border-[#E6E1D6] bg-[#FAF8F4] text-[#57534E] hover:bg-[#EFECE4]'
                    }`}
                  >
                    {STATUS_META[s].label}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <div className="mb-1.5 text-[11px] font-semibold uppercase tracking-wider text-[#78716C]">
                Exam Confidence ({activeTopic.confidence}/5)
              </div>
              <div className="flex gap-1">
                {([1, 2, 3, 4, 5] as const).map((star) => (
                  <button
                    key={star}
                    onClick={() => onUpdateTopic(activeTopic.id, activeTopic.status, star)}
                    className="rounded-md border border-[#E6E1D6] bg-[#FAF8F4] p-1.5 hover:bg-[#EFECE4]"
                  >
                    <Star
                      className={`h-4 w-4 ${
                        star <= activeTopic.confidence
                          ? 'fill-[#9A6B16] text-[#9A6B16]'
                          : 'text-[#D6CFC2]'
                      }`}
                    />
                  </button>
                ))}
              </div>
            </div>

            <div className="space-y-2 border-t border-[#EFECE4] pt-4 text-xs text-[#57534E]">
              <div className="flex items-center justify-between">
                <span className="inline-flex items-center gap-1.5">
                  <BookOpen className="h-3.5 w-3.5 text-[#2D4F38]" /> Linked Notes
                </span>
                <strong className="font-mono text-[#1C1917]">{relatedNotes.length}</strong>
              </div>
              <div className="flex items-center justify-between">
                <span>Linked 4-Option Questions</span>
                <strong className="font-mono text-[#1C1917]">{relatedMcqs}</strong>
              </div>
            </div>
          </div>
        ) : (
          <p className="text-xs text-[#78716C]">Select any topic row to inspect details.</p>
        )}
      </SurfaceCard>
    </div>
  );
}
