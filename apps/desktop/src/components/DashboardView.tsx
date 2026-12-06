import {
  ArrowRight,
  Award,
  BookOpen,
  CheckCircle2,
  Dumbbell,
  FlaskConical,
  Megaphone,
  Pin,
  RotateCcw,
  ShieldCheck,
  Sparkles,
  Zap,
} from 'lucide-react';
import {
  computePtAttendanceStats,
  computeSemesterSgpa,
  type AppDatabaseSnapshot,
  type AttendanceStatus,
  type ClassNotice,
} from '@bca/core';
import { SectionHeader, StatCard, StatusBadge, SurfaceCard } from './ui/Primitives';

interface Props {
  db: AppDatabaseSnapshot;
  selectedBatch: string;
  division: string;
  targetSgpa: number;
  pendingRows: number;
  pendingPhotos: number;
  classNotices?: ClassNotice[];
  onNavigate: (tab: string) => void;
  onSyncNow: () => void;
  onUpdatePortal: (id: string, lessons: number) => void;
  onLogAttendance: (
    subjectId: string,
    dateIso: string,
    slotType: 'lecture' | 'practical' | 'pt',
    status: AttendanceStatus,
  ) => void;
  onUndoPtAttendance: () => void;
}

export function DashboardView({
  db,
  selectedBatch,
  division,
  targetSgpa,
  pendingRows,
  pendingPhotos,
  classNotices = [],
  onNavigate,
  onSyncNow,
  onUpdatePortal,
  onLogAttendance,
  onUndoPtAttendance,
}: Props) {
  const sppu = computeSemesterSgpa(db.subjects, db.assessments, db.labAssignments, 'SPPU_80_O');
  const strict = computeSemesterSgpa(db.subjects, db.assessments, db.labAssignments, 'STRICT_90_O');
  const todayIso = new Date().toISOString().slice(0, 10);

  const masteredTopics = db.topics.filter(
    (t) => t.status === 'revised' || t.status === 'exam_ready',
  ).length;
  const topicPct = Math.round((masteredTopics / Math.max(1, db.topics.length)) * 100);

  const signedLabs = db.labAssignments.filter((l) => l.signedStatus === 'signed').length;
  const labPct = Math.round((signedLabs / Math.max(1, db.labAssignments.length)) * 100);
  const secondHalfOpen = db.labAssignments.filter(
    (l) => l.halfGroup === 'second_half' && l.signedStatus !== 'signed',
  );

  const iks = db.portalTrackers[0];
  const totalMcqSolved = db.mcqQuestions.reduce((s, q) => s + q.timesSeen, 0);
  const totalMcqCorrect = db.mcqQuestions.reduce((s, q) => s + q.timesCorrect, 0);

  const ptLogs = db.attendanceLogs.filter(
    (l) => !l.deletedAt && l.subjectId === 'sub-pt' && l.status !== 'cancelled' && l.status !== 'holiday',
  );
  const ptStats = computePtAttendanceStats(
    ptLogs.filter((l) => l.status === 'present').length,
    ptLogs.filter((l) => l.status === 'absent').length,
  );

  const relevantNotices = classNotices
    .filter((n) => n.targetBatch === 'ALL' || n.targetBatch === selectedBatch)
    .slice(0, 3);

  return (
    <div className="space-y-6">
      {/* Official Faculty Notices Strip (when published by teachers) */}
      {relevantNotices.length > 0 && (
        <SurfaceCard className="border-[#D4DFEA] bg-[#F4F8FB]">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Megaphone className="h-4 w-4 text-[#1E3A4C]" />
              <h3 className="text-xs font-bold uppercase tracking-wider text-[#1E3A4C]">
                Official Faculty Notices ({relevantNotices.length})
              </h3>
            </div>
            <span className="font-mono text-[11px] text-[#57534E]">
              Div A • Batch {selectedBatch}
            </span>
          </div>
          <div className="mt-3 grid grid-cols-1 gap-2.5 md:grid-cols-3">
            {relevantNotices.map((n) => (
              <div
                key={n.id}
                className="rounded-lg border border-[#DCE6EE] bg-white p-3 text-xs"
              >
                <div className="flex items-center gap-1.5">
                  {n.pinned && <Pin className="h-3 w-3 text-[#9A6B16]" />}
                  <span className="rounded bg-[#1E3A4C] px-1.5 py-0.5 text-[9px] font-bold uppercase text-white">
                    {n.category}
                  </span>
                  {n.dueDateIso && (
                    <span className="font-mono text-[10px] font-semibold text-[#9A3412]">
                      Due {n.dueDateIso}
                    </span>
                  )}
                </div>
                <div className="mt-1.5 font-bold text-[#1C1917]">{n.title}</div>
                <p className="mt-0.5 line-clamp-2 text-[11px] text-[#57534E]">{n.body}</p>
                <div className="mt-1.5 text-[10px] text-[#78716C]">— {n.authorName}</div>
              </div>
            ))}
          </div>
        </SurfaceCard>
      )}

      {/* Row 1: Strict 4-Column Symmetrical Equal-Height KPI Row */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4 items-stretch">
        <StatCard
          label="Projected SGPA"
          value={sppu.sgpa.toFixed(2)}
          sublabel={`Target ${targetSgpa.toFixed(1)} • Grade ${sppu.overallGrade.letter} (Strict: ${strict.sgpa.toFixed(2)})`}
          icon={<Award className="h-4 w-4" />}
          progressPct={sppu.overallPct}
          accent="ochre"
          action={
            <button
              onClick={() => onNavigate('marks')}
              className="shrink-0 font-semibold text-[#2D4F38] hover:underline"
            >
              Simulate
            </button>
          }
        />

        <StatCard
          label="Syllabus Mastery"
          value={`${masteredTopics} / ${db.topics.length}`}
          sublabel={`${topicPct}% verbatim topics revised`}
          icon={<BookOpen className="h-4 w-4" />}
          progressPct={topicPct}
          accent="moss"
          action={
            <button
              onClick={() => onNavigate('syllabus')}
              className="shrink-0 font-semibold text-[#2D4F38] hover:underline"
            >
              Browse
            </button>
          }
        />

        <StatCard
          label="Lab Workbooks"
          value={`${signedLabs} / ${db.labAssignments.length}`}
          sublabel={`${secondHalfOpen.length} labs open for 4–5/5`}
          icon={<FlaskConical className="h-4 w-4" />}
          progressPct={labPct}
          accent="slate"
          action={
            <button
              onClick={() => onNavigate('labs')}
              className="shrink-0 font-semibold text-[#2D4F38] hover:underline"
            >
              Viva Prep
            </button>
          }
        />

        <StatCard
          label="Physical Ed (P.E.)"
          value={`${ptStats.attended} / ${ptStats.totalBase}`}
          sublabel={
            ptStats.baselineMet
              ? `Baseline ${ptStats.minBaseline}/${ptStats.totalBase} qualified!`
              : `Min ${ptStats.minBaseline} required • ${ptStats.remainingToBaseline} more needed`
          }
          icon={<Dumbbell className="h-4 w-4" />}
          progressPct={ptStats.progressToBaselinePct}
          accent={ptStats.baselineMet ? 'moss' : 'clay'}
          action={
            <button
              onClick={() => onNavigate('notes')}
              className="shrink-0 font-semibold text-[#B2542D] hover:underline"
            >
              P.E. Guide
            </button>
          }
        />
      </div>

      {/* Row 2: Balanced 7 / 5 Symmetrical Split */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12 items-stretch">
        {/* Left 7 Cols: Interactive Physical Education (P.E. 15/10) Tracker — Calendar Removed */}
        <SurfaceCard className="flex flex-col justify-between lg:col-span-7">
          <div>
            <SectionHeader
              title="Physical Education (P.E. — Sem I: Base 15 / Min 10)"
              subtitle={`Compulsory Every Wednesday • ${division} • Batch ${selectedBatch}`}
              right={
                <StatusBadge tone={ptStats.baselineMet ? 'moss' : 'clay'}>
                  {ptStats.baselineMet
                    ? 'Qualified (10+)'
                    : `${ptStats.remainingToBaseline} more needed`}
                </StatusBadge>
              }
            />

            {/* Progress Bar with 10/15 Qualifying Baseline Marker */}
            <div className="mt-5 rounded-xl border border-[#E6E1D6] bg-[#FAF8F4] p-4">
              <div className="flex items-baseline justify-between gap-2">
                <div>
                  <span className="font-mono text-2xl font-extrabold text-[#1C1917] tabular-nums">
                    {ptStats.attended}
                  </span>
                  <span className="ml-1 font-mono text-sm font-semibold text-[#78716C] tabular-nums">
                    / {ptStats.totalBase} sessions attended
                  </span>
                </div>
                <span className="text-xs font-semibold text-[#57534E] tabular-nums">
                  {ptStats.missed} missed • {ptStats.remainingSessions} remaining
                </span>
              </div>

              <div className="relative mt-3 h-3 w-full overflow-hidden rounded-full bg-[#E6E1D6]">
                <div
                  className={`h-full rounded-full transition-all ${
                    ptStats.baselineMet ? 'bg-[#2D4F38]' : 'bg-[#B2542D]'
                  }`}
                  style={{ width: `${Math.min(100, (ptStats.attended / ptStats.totalBase) * 100)}%` }}
                />
                {/* 10/15 Qualifying Floor Marker at 66.7% */}
                <div
                  title="10/15 Mandatory Baseline"
                  className="absolute bottom-0 top-0 w-0.5 bg-[#1C1917]"
                  style={{ left: '66.67%' }}
                />
              </div>

              <div className="mt-2 flex items-center justify-between text-[11px] text-[#78716C]">
                <span>0</span>
                <span className="font-semibold text-[#1C1917]">
                  Pass Baseline: 10 / 15
                </span>
                <span>15 Base</span>
              </div>

              {/* Interactive Controls */}
              <div className="mt-4 flex flex-wrap items-center gap-2">
                <button
                  disabled={ptStats.attended + ptStats.missed >= ptStats.totalBase}
                  onClick={() => onLogAttendance('sub-pt', todayIso, 'pt', 'present')}
                  className="rounded-lg bg-[#2D4F38] px-3.5 py-2 text-xs font-semibold text-white transition hover:bg-[#223D2B] disabled:opacity-40"
                >
                  +1 P.E. Present
                </button>
                <button
                  disabled={ptStats.attended + ptStats.missed >= ptStats.totalBase}
                  onClick={() => onLogAttendance('sub-pt', todayIso, 'pt', 'absent')}
                  className="rounded-lg border border-[#F0CFC0] bg-[#FAEDE7] px-3.5 py-2 text-xs font-semibold text-[#9A3412] transition hover:bg-[#F5DDD2] disabled:opacity-40"
                >
                  +1 Missed
                </button>
                <button
                  disabled={ptLogs.length === 0}
                  onClick={onUndoPtAttendance}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-[#E6E1D6] bg-white px-3 py-2 text-xs font-semibold text-[#57534E] transition hover:bg-[#EFECE4] hover:text-[#1C1917] disabled:opacity-40"
                >
                  <RotateCcw className="h-3.5 w-3.5" /> Undo Last
                </button>
              </div>
            </div>

            {/* Strictly In-Syllabus Garware FY P.E. Checklist */}
            <div className="mt-4 grid grid-cols-1 gap-2.5 sm:grid-cols-2">
              {[
                {
                  title: 'Track Suit & Sports Shoes',
                  desc: 'Mandatory uniform for every Wednesday ground period & exam.',
                },
                {
                  title: 'Compulsory P.T. Project Book',
                  desc: 'Required submission counted directly toward P.E. evaluation.',
                },
                {
                  title: 'Term 2 P.T. Practical Exam',
                  desc: 'Compulsory for all FY students (including NSS/NCC cadets).',
                },
                {
                  title: 'First-Year Medical Checkup',
                  desc: 'Mandatory under University Health Service Scheme (Prospectus p. 44).',
                },
              ].map((rule) => (
                <div
                  key={rule.title}
                  className="flex items-start gap-2 rounded-lg border border-[#EFECE4] bg-[#FAF8F4] px-3 py-2.5"
                >
                  <ShieldCheck className="mt-0.5 h-3.5 w-3.5 shrink-0 text-[#2D4F38]" />
                  <div>
                    <div className="text-xs font-bold text-[#1C1917]">{rule.title}</div>
                    <p className="mt-0.5 text-[11px] leading-snug text-[#57534E]">{rule.desc}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="mt-4 flex items-center justify-between border-t border-[#EFECE4] pt-3 text-xs">
            <span className="text-[#78716C]">
              Max {ptStats.totalBase - ptStats.minBaseline} absences allowed across Semester I ({ptStats.absencesLeft} left)
            </span>
            <button
              onClick={() => onNavigate('notes')}
              className="inline-flex items-center gap-1 font-semibold text-[#2D4F38] hover:underline"
            >
              Open P.E. Visual Guide <ArrowRight className="h-3.5 w-3.5" />
            </button>
          </div>
        </SurfaceCard>

        {/* Right 5 Cols: Daily Focus Stack (IKS + Anti-Reels + Dual-Sync) */}
        <div className="flex flex-col justify-between gap-4 lg:col-span-5">
          {/* 4-Option Questions & 50 Mock Tests Quick Launch */}
          <SurfaceCard className="flex flex-1 flex-col justify-between">
            <div className="flex items-start justify-between gap-3">
              <div>
                <StatusBadge tone="clay">4-Option Questions</StatusBadge>
                <h3 className="mt-2 text-sm font-bold text-[#1C1917]">
                  50 Semester I Mock Tests & Quick Sprint
                </h3>
                <p className="mt-1 text-xs leading-relaxed text-[#57534E]">
                  Solved <strong className="text-[#1C1917] tabular-nums">{totalMcqSolved}</strong> questions
                  {' '}({totalMcqSolved ? Math.round((totalMcqCorrect / totalMcqSolved) * 100) : 0}% accuracy) across {db.mcqQuestions.length} offline Semester 1 questions & {db.mcqBanks.length} mock tests.
                </p>
              </div>
              <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-[#FAEDE7] text-[#B2542D]">
                <Zap className="h-4 w-4" />
              </div>
            </div>
            <div className="mt-4 flex gap-2">
              <button
                onClick={() => onNavigate('cet')}
                className="flex-1 rounded-lg bg-[#2D4F38] px-3 py-2 text-xs font-semibold text-white transition hover:bg-[#223D2B]"
              >
                Start Quick Sprint
              </button>
              <button
                onClick={() => onNavigate('cet')}
                className="rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-3 py-2 text-xs font-semibold text-[#1C1917] hover:bg-[#EFECE4]"
              >
                {db.mcqBanks.length} Mock Tests
              </button>
            </div>
          </SurfaceCard>

          {/* IKS Portal Progress Card */}
          {iks && (
            <SurfaceCard className="flex flex-1 flex-col justify-between">
              <div>
                <div className="flex items-center justify-between">
                  <span className="text-[11px] font-semibold uppercase tracking-[0.06em] text-[#9A6B16]">
                    IKS Bharatvidya–BORI Portal
                  </span>
                  <span className="font-mono text-xs font-bold text-[#1C1917] tabular-nums">
                    {iks.completedLessons} / {iks.totalLessons}
                  </span>
                </div>
                <div className="mt-2.5 h-1.5 w-full overflow-hidden rounded-full bg-[#EFECE4]">
                  <div
                    className="h-full rounded-full bg-[#9A6B16] transition-all"
                    style={{ width: `${(iks.completedLessons / iks.totalLessons) * 100}%` }}
                  />
                </div>
              </div>
              <div className="mt-3.5 flex items-center justify-between">
                <span className="text-xs text-[#78716C] tabular-nums">
                  {iks.totalLessons - iks.completedLessons} lessons remaining
                </span>
                <div className="flex gap-1.5">
                  <button
                    onClick={() => onUpdatePortal(iks.id, iks.completedLessons + 1)}
                    className="rounded-md border border-[#E6E1D6] bg-[#FAF8F4] px-2.5 py-1 text-xs font-semibold text-[#1C1917] hover:bg-[#EFECE4]"
                  >
                    +1 Lesson
                  </button>
                  <button
                    onClick={() => onUpdatePortal(iks.id, iks.completedLessons + 5)}
                    className="rounded-md border border-[#EFE0B9] bg-[#FBF4E4] px-2.5 py-1 text-xs font-semibold text-[#854D0E] hover:bg-[#F5E7C4]"
                  >
                    +5
                  </button>
                </div>
              </div>
            </SurfaceCard>
          )}

          {/* Compact Sync Strip */}
          <SurfaceCard className="flex items-center justify-between gap-3 py-3.5">
            <div className="flex items-center gap-2.5">
              <Sparkles className="h-4 w-4 text-[#365369]" />
              <div className="text-xs text-[#57534E]">
                <strong className="text-[#1C1917] tabular-nums">{pendingRows}</strong> edits •{' '}
                <strong className="text-[#1C1917] tabular-nums">{pendingPhotos}</strong> offline photos queued
              </div>
            </div>
            <button
              onClick={onSyncNow}
              className="rounded-md border border-[#D1E0EA] bg-[#EDF3F7] px-3 py-1 text-xs font-semibold text-[#2B4354] hover:bg-[#DCE9F1]"
            >
              Sync Now
            </button>
          </SurfaceCard>
        </div>
      </div>

      {/* Row 3: Clean Commercial O-Grade Progress Ledger Table */}
      <SurfaceCard padded={false} className="overflow-hidden">
        <div className="px-5 py-4">
          <SectionHeader
            title="O-Grade Path — Remaining Marks Ledger (Garware 50-Mark NEP Pattern)"
            subtitle="Shows locked scores vs. exact remaining marks needed in open CA (15) + SEE (25) to achieve 40/50 (SPPU O Grade)"
            right={
              <button
                onClick={() => onNavigate('marks')}
                className="inline-flex items-center gap-1 text-xs font-semibold text-[#2D4F38] hover:underline"
              >
                Open Full Marks Ledger <ArrowRight className="h-3.5 w-3.5" />
              </button>
            }
          />
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-y border-[#E6E1D6] bg-[#FAF8F4] text-[11px] font-semibold uppercase tracking-[0.05em] text-[#78716C]">
                <th className="px-5 py-2.5">Code</th>
                <th className="px-5 py-2.5">Subject</th>
                <th className="px-5 py-2.5 text-right">Locked Marks</th>
                <th className="px-5 py-2.5 text-right">Open Pool</th>
                <th className="px-5 py-2.5 text-right">Needed for O (40/50)</th>
                <th className="px-5 py-2.5 text-right">Feasibility</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#F0ECE3] tabular-nums">
              {sppu.marksNeededForO.map((row) => (
                <tr key={row.subjectId} className="hover:bg-[#FAF8F4]/70">
                  <td className="px-5 py-3 font-mono text-xs font-medium text-[#57534E]">
                    {row.courseCode}
                  </td>
                  <td className="px-5 py-3 font-medium text-[#1C1917]">{row.title}</td>
                  <td className="px-5 py-3 text-right text-[#57534E]">{row.currentLocked}</td>
                  <td className="px-5 py-3 text-right text-[#57534E]">{row.remainingMax}</td>
                  <td className="px-5 py-3 text-right font-semibold text-[#1C1917]">
                    {row.neededRemainingForO} / {row.remainingMax}
                  </td>
                  <td className="px-5 py-3 text-right">
                    <StatusBadge tone={row.achievable ? 'moss' : 'brick'}>
                      <CheckCircle2 className="h-3 w-3" />
                      {row.achievable ? 'Achievable' : 'Stretch'}
                    </StatusBadge>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </SurfaceCard>
    </div>
  );
}
