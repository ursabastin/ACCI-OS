import { useMemo, useState } from 'react';
import {
  Activity,
  AlertTriangle,
  BookOpen,
  CheckCircle2,
  ClipboardList,
  Eye,
  GraduationCap,
  LogOut,
  Megaphone,
  Pin,
  PlayCircle,
  RefreshCw,
  Search,
  Send,
  ShieldCheck,
  Trash2,
  Users,
  X,
} from 'lucide-react';
import {
  TOPIC_VIDEOS,
  VISUAL_MANIFEST,
  WORKBOOK_ERRATA,
  formatDurationSeconds,
  type AppDatabaseSnapshot,
  type ClassNotice,
  type CloudAuthUser,
  type NoticeCategory,
  type RoleGrant,
  type TelemetrySummary,
} from '@bca/core';
import { VisualFigureCard, VisualZoomLightbox } from '../VisualFigureCard';
import { FocusVideoPlayer } from '../FocusVideoPlayer';

type FacultyTab = 'pulse' | 'roster' | 'labs' | 'notices' | 'curriculum';

interface Props {
  db: AppDatabaseSnapshot;
  authUser: CloudAuthUser;
  roleGrant: RoleGrant | null;
  isOnline: boolean;
  isAdminPreview: boolean;
  studentCohort: TelemetrySummary[];
  facultyLoading: boolean;
  classNotices: ClassNotice[];
  onRefresh: () => void;
  onPublishNotice: (input: {
    title: string;
    body: string;
    category: NoticeCategory;
    targetBatch: 'ALL' | 'B1' | 'B2' | 'B3' | 'B4' | 'B5' | 'B6';
    subjectId: string;
    dueDateIso?: string;
    pinned?: boolean;
  }) => Promise<ClassNotice | null>;
  onDeleteNotice: (id: string) => Promise<void>;
  onTrackFacultyAction: (
    eventType: 'teacher_batch_filtered' | 'teacher_student_viewed' | 'teacher_visual_projected',
    targetId: string,
    detail: string,
    opts?: { batch?: string; subjectId?: string },
  ) => void;
  onExitFacultyPreview?: () => void;
  onSendReset: (email: string) => Promise<boolean>;
  onSignOut: () => Promise<void>;
}

const FACULTY_NAV: Array<{ id: FacultyTab; label: string; icon: typeof Activity }> = [
  { id: 'pulse', label: 'Class Pulse', icon: Activity },
  { id: 'roster', label: 'Students & Batches', icon: Users },
  { id: 'labs', label: 'Teaching & Labs', icon: ClipboardList },
  { id: 'notices', label: 'Notices & Deadlines', icon: Megaphone },
  { id: 'curriculum', label: 'Curriculum & Profile', icon: BookOpen },
];

const BATCHES = ['ALL', 'B1', 'B2', 'B3', 'B4', 'B5', 'B6'] as const;
const NOTICE_CATEGORIES: Array<{ id: NoticeCategory; label: string }> = [
  { id: 'viva', label: 'Viva' },
  { id: 'lab', label: 'Lab Signing' },
  { id: 'test', label: 'Internal Test' },
  { id: 'exam', label: 'Exam Notice' },
  { id: 'pe', label: 'P.E. / Ground' },
  { id: 'general', label: 'General' },
];

function formatLastSeen(ts: number): string {
  const diffMin = Math.max(0, Math.round((Date.now() - ts) / 60_000));
  if (diffMin < 2) return 'Just now';
  if (diffMin < 60) return `${diffMin}m ago`;
  const hrs = Math.round(diffMin / 60);
  if (hrs < 24) return `${hrs}h ago`;
  return `${Math.round(hrs / 24)}d ago`;
}

export function FacultyAppShell({
  db,
  authUser,
  roleGrant,
  isOnline,
  isAdminPreview,
  studentCohort,
  facultyLoading,
  classNotices,
  onRefresh,
  onPublishNotice,
  onDeleteNotice,
  onTrackFacultyAction,
  onExitFacultyPreview,
  onSendReset,
  onSignOut,
}: Props) {
  const [tab, setTab] = useState<FacultyTab>('pulse');
  const [batchFilter, setBatchFilter] = useState<(typeof BATCHES)[number]>('ALL');
  const [statusFilter, setStatusFilter] = useState<'all' | 'on_track' | 'behind' | 'inactive'>('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedStudent, setSelectedStudent] = useState<TelemetrySummary | null>(null);

  // Labs & Teaching state
  const [labSubjectId, setLabSubjectId] = useState('sub-c');

  // Notice composer state
  const [noticeTitle, setNoticeTitle] = useState('');
  const [noticeBody, setNoticeBody] = useState('');
  const [noticeCat, setNoticeCat] = useState<NoticeCategory>('viva');
  const [noticeBatch, setNoticeBatch] = useState<(typeof BATCHES)[number]>('ALL');
  const [noticeSubject, setNoticeSubject] = useState('ALL');
  const [noticeDue, setNoticeDue] = useState('');
  const [noticePinned, setNoticePinned] = useState(true);
  const [noticeSaving, setNoticeSaving] = useState(false);
  const [noticeToast, setNoticeToast] = useState<string | null>(null);

  // Curriculum Projector state
  const [currTab, setCurrTab] = useState<'visuals' | 'videos' | 'notes' | 'profile'>('visuals');
  const [currSubId, setCurrSubId] = useState('ALL');
  const [lightboxIdx, setLightboxIdx] = useState<number | null>(null);
  const [previewTopicId, setPreviewTopicId] = useState<string | null>(null);
  const [resetSent, setResetSent] = useState(false);

  const filteredVisuals = useMemo(
    () => VISUAL_MANIFEST.filter((v) => currSubId === 'ALL' || v.subjectId === currSubId).slice(0, 48),
    [currSubId],
  );

  const now = Date.now();
  const sevenDaysMs = 7 * 24 * 3600 * 1000;

  // Cohort KPI rollups
  const cohortStats = useMemo(() => {
    const total = studentCohort.length;
    const active7d = studentCohort.filter((s) => now - s.lastActiveAt <= sevenDaysMs).length;
    const avgSgpa = total
      ? Number((studentCohort.reduce((acc, s) => acc + s.projectedSgpa, 0) / total).toFixed(2))
      : 0;
    const avgTopicsPct = total
      ? Math.round(
          studentCohort.reduce(
            (acc, s) => acc + (s.topicsCompleted / Math.max(1, s.topicsTotal)) * 100,
            0,
          ) / total,
        )
      : 0;
    const avgLabsPct = total
      ? Math.round(
          studentCohort.reduce(
            (acc, s) => acc + (s.labsSigned / Math.max(1, s.labsTotal)) * 100,
            0,
          ) / total,
        )
      : 0;
    const avgVideoPct = total
      ? Math.round(
          studentCohort.reduce(
            (acc, s) => acc + (s.videosCompleted / Math.max(1, s.videosTotal || 110)) * 100,
            0,
          ) / total,
        )
      : 0;
    const peAtRisk = studentCohort.filter((s) => s.ptAtRisk || s.ptAttended < 6).length;

    // Subject-level weak concept radar
    const subRadar = db.subjects
      .filter((s) => s.isGraded)
      .map((sub) => {
        const rows = studentCohort
          .map((st) => st.subjectBreakdown?.find((b) => b.subjectId === sub.id))
          .filter(Boolean);
        const avgTopicDonePct = rows.length
          ? Math.round(
              rows.reduce((a, r) => a + ((r!.topicsDone / Math.max(1, r!.topicsTotal)) * 100), 0) /
                rows.length,
            )
          : 0;
        const avgMcqAcc = rows.length
          ? Math.round(rows.reduce((a, r) => a + r!.mcqAccuracyPct, 0) / rows.length)
          : 0;
        const avgLabsSigned = rows.length
          ? Number((rows.reduce((a, r) => a + r!.labsSigned, 0) / rows.length).toFixed(1))
          : 0;
        return {
          subject: sub,
          avgTopicDonePct,
          avgMcqAcc,
          avgLabsSigned,
        };
      })
      .sort((a, b) => a.avgMcqAcc - b.avgMcqAcc);

    const atRiskStudents = studentCohort.filter(
      (s) =>
        s.ptAtRisk ||
        s.projectedSgpa < 6.0 ||
        now - s.lastActiveAt > sevenDaysMs ||
        s.labsSigned < Math.floor(s.labsTotal * 0.25),
    );

    return {
      total,
      active7d,
      avgSgpa,
      avgTopicsPct,
      avgLabsPct,
      avgVideoPct,
      peAtRisk,
      subRadar,
      atRiskStudents,
    };
  }, [db.subjects, now, sevenDaysMs, studentCohort]);

  const filteredRoster = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return studentCohort.filter((s) => {
      if (batchFilter !== 'ALL' && s.batch !== batchFilter) return false;
      const isInactive = now - s.lastActiveAt > sevenDaysMs;
      const isBehind = s.projectedSgpa < 6.5 || s.ptAtRisk;
      if (statusFilter === 'inactive' && !isInactive) return false;
      if (statusFilter === 'behind' && !isBehind) return false;
      if (statusFilter === 'on_track' && (isInactive || isBehind)) return false;
      if (q && !s.displayName.toLowerCase().includes(q) && !s.email.toLowerCase().includes(q)) {
        return false;
      }
      return true;
    });
  }, [batchFilter, now, searchQuery, sevenDaysMs, statusFilter, studentCohort]);

  const handlePublish = async (e: React.FormEvent) => {
    e.preventDefault();
    if (noticeTitle.trim().length < 2 || noticeBody.trim().length < 2) return;
    setNoticeSaving(true);
    try {
      const saved = await onPublishNotice({
        title: noticeTitle.trim(),
        body: noticeBody.trim(),
        category: noticeCat,
        targetBatch: noticeBatch,
        subjectId: noticeSubject,
        dueDateIso: noticeDue.trim(),
        pinned: noticePinned,
      });
      if (saved) {
        setNoticeTitle('');
        setNoticeBody('');
        setNoticeDue('');
        setNoticeToast('Notice published live to students!');
        window.setTimeout(() => setNoticeToast(null), 3000);
      }
    } finally {
      setNoticeSaving(false);
    }
  };

  const previewTopic = previewTopicId ? db.topics.find((t) => t.id === previewTopicId) : null;
  const previewVideo = previewTopicId ? TOPIC_VIDEOS.find((v) => v.topicId === previewTopicId) : null;

  return (
    <div
      data-testid="faculty-desk-shell"
      className="flex h-full overflow-hidden bg-[#F8F7F4] text-[#1C1917]"
    >
      {/* Distinct Deep Academic Slate Faculty Sidebar */}
      <aside className="hidden h-full w-[256px] shrink-0 flex-col bg-[#1E3A4C] px-3.5 py-5 text-[#F8F7F4] md:flex">
        <div className="mb-6 flex items-center gap-3 px-2">
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-white/95 p-1.5 shadow-sm">
            <img src="./brand-logo.png" alt="ACCI OS" className="h-full w-full object-contain" />
          </div>
          <div className="min-w-0">
            <div className="flex items-center gap-1.5">
              <h1 className="truncate text-sm font-bold tracking-tight text-white">ACCI OS</h1>
              <span className="rounded bg-[#9A6B16] px-1.5 py-0.5 text-[9px] font-bold uppercase tracking-wider text-white">
                Faculty Desk
              </span>
            </div>
            <p className="truncate text-[11px] text-[#B7CBD8]">
              {roleGrant?.department || 'Dept. of Computer Science'}
            </p>
          </div>
        </div>

        <nav className="flex-1 space-y-1">
          <div className="mb-2 px-2.5 text-[10px] font-semibold uppercase tracking-[0.09em] text-[#8DA9BC]">
            Academic Oversight
          </div>
          {FACULTY_NAV.map((item) => {
            const Icon = item.icon;
            const active = tab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setTab(item.id)}
                className={`flex w-full items-center gap-2.5 rounded-lg px-3 py-2.5 text-[13px] font-medium transition ${
                  active
                    ? 'bg-white text-[#1E3A4C] shadow-sm'
                    : 'text-[#DCE7EE] hover:bg-white/10 hover:text-white'
                }`}
              >
                <Icon className={`h-4 w-4 ${active ? 'text-[#9A6B16]' : 'text-[#A3BCCB]'}`} />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>

        <div className="mt-4 space-y-2">
          {isAdminPreview && onExitFacultyPreview && (
            <button
              onClick={onExitFacultyPreview}
              className="flex w-full items-center justify-center gap-1.5 rounded-lg border border-white/20 bg-white/10 px-3 py-2 text-xs font-semibold text-white hover:bg-white/15"
            >
              <GraduationCap className="h-3.5 w-3.5" /> Return to Student View
            </button>
          )}
          <div className="rounded-xl border border-white/15 bg-white/5 p-3 text-xs">
            <div className="truncate font-semibold text-white">
              {roleGrant?.displayName || authUser.displayName}
            </div>
            <div className="mt-0.5 truncate text-[11px] text-[#B7CBD8]">{authUser.email}</div>
            <div className="mt-2 flex items-center justify-between text-[10px] text-[#9EB7C7]">
              <span>{isOnline ? '● Connected' : '● Offline'}</span>
              <span>FY BCA Sem I</span>
            </div>
          </div>
        </div>
      </aside>

      {/* Main Faculty Workspace — App-Frame scroll */}
      <div className="flex min-h-0 min-w-0 flex-1 flex-col overflow-hidden">
        <header className="z-20 flex h-14 shrink-0 items-center justify-between gap-4 border-b border-[#E5E0D5] bg-[#F8F7F4]/95 px-6 backdrop-blur-md">
          <div className="flex items-center gap-2.5">
            <h2 className="text-[15px] font-bold tracking-tight text-[#1E3A4C]">
              {FACULTY_NAV.find((n) => n.id === tab)?.label}
            </h2>
            <span className="hidden rounded-md border border-[#D4DFEA] bg-[#EDF3F7] px-2 py-0.5 text-[11px] font-semibold text-[#1E3A4C] sm:inline">
              FY BCA (Science) • Division A
            </span>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={onRefresh}
              disabled={facultyLoading}
              className="inline-flex items-center gap-1.5 rounded-lg bg-[#1E3A4C] px-3.5 py-1.5 text-xs font-semibold text-white transition hover:bg-[#152B39] disabled:opacity-50"
            >
              <RefreshCw className={`h-3.5 w-3.5 ${facultyLoading ? 'animate-spin' : ''}`} />
              <span>{facultyLoading ? 'Refreshing' : 'Refresh Cohort'}</span>
            </button>
          </div>
        </header>

        <div className="min-h-0 flex-1 overflow-y-auto">
          <main className="mx-auto w-full max-w-[1320px] space-y-6 px-6 py-6">
          {/* ── TAB 1: CLASS PULSE ───────────────────────────────────────────── */}
          {tab === 'pulse' && (
            <>
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
                {[
                  {
                    label: 'Active Students (7d)',
                    value: `${cohortStats.active7d} / ${cohortStats.total}`,
                    sub: 'Synced rollups in Division A',
                    tone: 'text-[#1E3A4C]',
                  },
                  {
                    label: 'Class Avg Projected SGPA',
                    value: cohortStats.avgSgpa.toFixed(2),
                    sub: 'SPPU 50-mark NEP pattern',
                    tone: 'text-[#9A6B16]',
                  },
                  {
                    label: 'Avg Syllabus & Video Mastery',
                    value: `${cohortStats.avgTopicsPct}%`,
                    sub: `${cohortStats.avgVideoPct}% focus lectures completed`,
                    tone: 'text-[#2D4F38]',
                  },
                  {
                    label: 'Lab Signing & P.E. Alerts',
                    value: `${cohortStats.avgLabsPct}% Labs`,
                    sub: `${cohortStats.peAtRisk} students need P.E. attention`,
                    tone: cohortStats.peAtRisk > 0 ? 'text-[#9A3412]' : 'text-[#2D4F38]',
                  },
                ].map((kpi) => (
                  <div
                    key={kpi.label}
                    className="rounded-xl border border-[#E5E0D5] bg-white p-5 shadow-[0_1px_2px_rgba(28,25,23,0.04)]"
                  >
                    <div className="text-[11px] font-semibold uppercase tracking-wider text-[#78716C]">
                      {kpi.label}
                    </div>
                    <div className={`mt-2 font-mono text-2xl font-extrabold tabular-nums ${kpi.tone}`}>
                      {kpi.value}
                    </div>
                    <div className="mt-1 text-xs text-[#78716C]">{kpi.sub}</div>
                  </div>
                ))}
              </div>

              <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
                {/* Weak-Concept Radar */}
                <div className="rounded-xl border border-[#E5E0D5] bg-white p-5 lg:col-span-7">
                  <h3 className="text-sm font-bold text-[#1E3A4C]">
                    Weak-Concept Radar — Subject Mastery vs MCQ Accuracy
                  </h3>
                  <p className="mt-0.5 text-xs text-[#78716C]">
                    Sorted lowest MCQ accuracy first so you can target classroom revision immediately.
                  </p>
                  <div className="mt-4 space-y-3">
                    {cohortStats.subRadar.map((row) => (
                      <div
                        key={row.subject.id}
                        className="rounded-lg border border-[#EFECE4] bg-[#F8F7F4] p-3"
                      >
                        <div className="flex items-center justify-between gap-2 text-xs">
                          <div>
                            <span className="font-mono font-bold text-[#1E3A4C]">
                              {row.subject.courseCode}
                            </span>{' '}
                            <span className="font-semibold text-[#1C1917]">
                              {row.subject.shortName}
                            </span>
                          </div>
                          <div className="flex items-center gap-3 font-mono text-[11px] tabular-nums">
                            <span className="text-[#57534E]">
                              Syllabus: <strong>{row.avgTopicDonePct}%</strong>
                            </span>
                            <span className="text-[#9A6B16]">
                              MCQ Acc: <strong>{row.avgMcqAcc}%</strong>
                            </span>
                          </div>
                        </div>
                        <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-[#E5E0D5]">
                          <div
                            className="h-full rounded-full bg-[#1E3A4C]"
                            style={{ width: `${row.avgTopicDonePct}%` }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* At-Risk Student Alerts */}
                <div className="rounded-xl border border-[#E5E0D5] bg-white p-5 lg:col-span-5">
                  <div className="flex items-center justify-between">
                    <h3 className="text-sm font-bold text-[#1E3A4C]">Attention & At-Risk Alerts</h3>
                    <span className="rounded-full bg-[#FAEDE7] px-2.5 py-0.5 font-mono text-xs font-bold text-[#9A3412]">
                      {cohortStats.atRiskStudents.length}
                    </span>
                  </div>
                  <p className="mt-0.5 text-xs text-[#78716C]">
                    Students with low SGPA, P.E. risk, low lab signings, or 7+ days inactive.
                  </p>
                  <div className="mt-4 space-y-2.5">
                    {cohortStats.atRiskStudents.length === 0 ? (
                      <div className="rounded-lg border border-[#EFECE4] bg-[#F8F7F4] p-4 text-center text-xs text-[#57534E]">
                        {studentCohort.length === 0
                          ? 'No synced student rollups yet. Students appear automatically once they sign in and sync.'
                          : 'Every synced student is currently on track!'}
                      </div>
                    ) : (
                      cohortStats.atRiskStudents.slice(0, 8).map((st) => (
                        <button
                          key={st.uid}
                          onClick={() => {
                            setSelectedStudent(st);
                            setTab('roster');
                            onTrackFacultyAction(
                              'teacher_student_viewed',
                              st.uid,
                              `Inspected at-risk student ${st.displayName} (${st.batch})`,
                              { batch: st.batch },
                            );
                          }}
                          className="flex w-full items-center justify-between rounded-lg border border-[#F0CFC0] bg-[#FCF6F3] px-3.5 py-2.5 text-left transition hover:border-[#9A3412]"
                        >
                          <div className="min-w-0">
                            <div className="truncate text-xs font-bold text-[#1C1917]">
                              {st.displayName}{' '}
                              <span className="font-mono text-[#78716C]">• {st.batch}</span>
                            </div>
                            <div className="mt-0.5 text-[11px] text-[#9A3412]">
                              SGPA {st.projectedSgpa.toFixed(2)} • Labs {st.labsSigned}/{st.labsTotal}{' '}
                              • P.E. {st.ptAttended}/15
                            </div>
                          </div>
                          <AlertTriangle className="h-4 w-4 shrink-0 text-[#B2542D]" />
                        </button>
                      ))
                    )}
                  </div>
                </div>
              </div>
            </>
          )}

          {/* ── TAB 2: STUDENTS & BATCHES ────────────────────────────────────── */}
          {tab === 'roster' && (
            <div className="space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-[#E5E0D5] bg-white p-4">
                <div className="flex flex-wrap items-center gap-1.5">
                  {BATCHES.map((b) => (
                    <button
                      key={b}
                      onClick={() => {
                        setBatchFilter(b);
                        onTrackFacultyAction(
                          'teacher_batch_filtered',
                          b,
                          `Filtered roster to batch ${b}`,
                          { batch: b },
                        );
                      }}
                      className={`rounded-lg px-2.5 py-1.5 font-mono text-xs font-semibold transition ${
                        batchFilter === b
                          ? 'bg-[#1E3A4C] text-white'
                          : 'border border-[#E5E0D5] bg-[#F8F7F4] text-[#57534E] hover:bg-[#EFECE4]'
                      }`}
                    >
                      {b === 'ALL' ? 'All Batches' : b}
                    </button>
                  ))}
                </div>

                <div className="flex flex-wrap items-center gap-2">
                  <select
                    value={statusFilter}
                    onChange={(e) => setStatusFilter(e.target.value as typeof statusFilter)}
                    className="rounded-lg border border-[#E5E0D5] bg-[#F8F7F4] px-2.5 py-1.5 text-xs font-medium text-[#1C1917]"
                  >
                    <option value="all">All Statuses</option>
                    <option value="on_track">On Track</option>
                    <option value="behind">Needs Support</option>
                    <option value="inactive">Inactive (7d+)</option>
                  </select>
                  <div className="relative">
                    <Search className="pointer-events-none absolute left-2.5 top-2 h-3.5 w-3.5 text-[#78716C]" />
                    <input
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      placeholder="Search student..."
                      className="rounded-lg border border-[#E5E0D5] bg-[#F8F7F4] py-1.5 pl-8 pr-3 text-xs text-[#1C1917] focus:border-[#1E3A4C] focus:bg-white focus:outline-none"
                    />
                  </div>
                </div>
              </div>

              <div className="overflow-hidden rounded-xl border border-[#E5E0D5] bg-white">
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs">
                    <thead>
                      <tr className="border-b border-[#E5E0D5] bg-[#F8F7F4] text-[10px] font-bold uppercase tracking-wider text-[#78716C]">
                        <th className="px-4 py-3">Student</th>
                        <th className="px-3 py-3">Batch</th>
                        <th className="px-3 py-3 text-right">SGPA</th>
                        <th className="px-3 py-3 text-right">Topics</th>
                        <th className="px-3 py-3 text-right">Labs</th>
                        <th className="px-3 py-3 text-right">MCQ Acc</th>
                        <th className="px-3 py-3 text-right">Videos</th>
                        <th className="px-3 py-3 text-right">P.E.</th>
                        <th className="px-3 py-3 text-right">Last Active</th>
                        <th className="px-4 py-3 text-right">Progress</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-[#F0ECE3] tabular-nums">
                      {filteredRoster.length === 0 ? (
                        <tr>
                          <td colSpan={10} className="px-4 py-10 text-center text-[#78716C]">
                            No students match the current batch/search filter.
                          </td>
                        </tr>
                      ) : (
                        filteredRoster.map((st) => (
                          <tr key={st.uid} className="hover:bg-[#F8F7F4]">
                            <td className="px-4 py-3">
                              <div className="font-semibold text-[#1C1917]">{st.displayName}</div>
                              <div className="text-[11px] text-[#78716C]">{st.email}</div>
                            </td>
                            <td className="px-3 py-3 font-mono font-bold text-[#1E3A4C]">
                              {st.batch}
                            </td>
                            <td className="px-3 py-3 text-right font-mono font-bold text-[#9A6B16]">
                              {st.projectedSgpa.toFixed(2)}
                            </td>
                            <td className="px-3 py-3 text-right font-mono">
                              {st.topicsCompleted}/{st.topicsTotal}
                            </td>
                            <td className="px-3 py-3 text-right font-mono">
                              {st.labsSigned}/{st.labsTotal}
                            </td>
                            <td className="px-3 py-3 text-right font-mono">
                              {st.mcqAvgAccuracyPct}%
                            </td>
                            <td className="px-3 py-3 text-right font-mono">
                              {st.videosCompleted}/{st.videosTotal}
                            </td>
                            <td className="px-3 py-3 text-right font-mono">
                              <span className={st.ptAtRisk ? 'font-bold text-[#9A3412]' : ''}>
                                {st.ptAttended}/15
                              </span>
                            </td>
                            <td className="px-3 py-3 text-right text-[#78716C]">
                              {formatLastSeen(st.lastActiveAt)}
                            </td>
                            <td className="px-4 py-3 text-right">
                              <button
                                onClick={() => {
                                  setSelectedStudent(st);
                                  onTrackFacultyAction(
                                    'teacher_student_viewed',
                                    st.uid,
                                    `Opened academic card for ${st.displayName} (${st.batch})`,
                                    { batch: st.batch },
                                  );
                                }}
                                className="inline-flex items-center gap-1 rounded-md border border-[#D4DFEA] bg-[#EDF3F7] px-2.5 py-1 text-[11px] font-semibold text-[#1E3A4C] hover:bg-[#DCE9F1]"
                              >
                                <Eye className="h-3 w-3" /> Inspect
                              </button>
                            </td>
                          </tr>
                        ))
                      )}
                    </tbody>
                  </table>
                </div>
              </div>

              {/* Read-Only Student Academic Progress Drawer (Zero Private Notes/Photos) */}
              {selectedStudent && (
                <div className="rounded-xl border border-[#1E3A4C]/25 bg-white p-5 shadow-sm">
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="rounded bg-[#1E3A4C] px-2 py-0.5 font-mono text-[11px] font-bold text-white">
                          Batch {selectedStudent.batch}
                        </span>
                        <span className="text-[11px] text-[#78716C]">
                          Read-Only Academic Rollup • Private notes & camera photos are hidden
                        </span>
                      </div>
                      <h3 className="mt-1.5 text-base font-bold text-[#1C1917]">
                        {selectedStudent.displayName}
                      </h3>
                      <p className="text-xs text-[#78716C]">
                        {selectedStudent.email} • {selectedStudent.platform} • v
                        {selectedStudent.appVersion}
                      </p>
                    </div>
                    <button
                      onClick={() => setSelectedStudent(null)}
                      className="rounded-lg border border-[#E5E0D5] p-1.5 text-[#57534E] hover:bg-[#F8F7F4]"
                    >
                      <X className="h-4 w-4" />
                    </button>
                  </div>

                  <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
                    {(selectedStudent.subjectBreakdown ?? []).map((sub) => (
                      <div
                        key={sub.subjectId}
                        className="rounded-lg border border-[#EFECE4] bg-[#F8F7F4] p-3 text-xs"
                      >
                        <div className="font-mono text-[10px] font-bold text-[#1E3A4C]">
                          {sub.courseCode}
                        </div>
                        <div className="mt-0.5 font-semibold text-[#1C1917]">{sub.shortName}</div>
                        <div className="mt-2 space-y-1 text-[11px] text-[#57534E] tabular-nums">
                          <div>
                            Topics: <strong>{sub.topicsDone}/{sub.topicsTotal}</strong>
                          </div>
                          {sub.labsTotal > 0 && (
                            <div>
                              Labs Signed: <strong>{sub.labsSigned}/{sub.labsTotal}</strong>
                            </div>
                          )}
                          <div>
                            Videos: <strong>{sub.videosCompleted}/{sub.videosTotal}</strong>
                          </div>
                          <div>
                            MCQ Acc: <strong>{sub.mcqAccuracyPct}%</strong>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* ── TAB 3: TEACHING, LABS & PRINTED WORKBOOK ERRATA ──────────────── */}
          {tab === 'labs' && (
            <div className="space-y-6">
              {/* Verified Printed Workbook Errata Box */}
              <div className="rounded-xl border border-[#EFE0B9] bg-[#FBF4E4] p-5">
                <div className="flex items-center gap-2">
                  <AlertTriangle className="h-4 w-4 text-[#9A6B16]" />
                  <h3 className="text-sm font-bold text-[#1C1917]">
                    Verified Printed Lab Workbook Errata (Sem I Audit)
                  </h3>
                </div>
                <p className="mt-1 text-xs text-[#57534E]">
                  Confirmed discrepancies inside the 4 printed Garware College Semester I lab workbooks — brief your batches before journal signing and viva.
                </p>
                <div className="mt-3 grid grid-cols-1 gap-3 md:grid-cols-2">
                  {WORKBOOK_ERRATA.map((err) => (
                    <div
                      key={err.id}
                      className="rounded-lg border border-[#E5D3A6] bg-white p-3.5 text-xs"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-mono font-bold text-[#1E3A4C]">
                          {err.workbookRef}
                        </span>
                        <span
                          className={`rounded px-1.5 py-0.5 text-[10px] font-bold uppercase ${
                            err.severity === 'high'
                              ? 'bg-[#FAEDE7] text-[#9A3412]'
                              : err.severity === 'medium'
                                ? 'bg-[#FBF4E4] text-[#9A6B16]'
                                : 'bg-[#EDF3F7] text-[#1E3A4C]'
                          }`}
                        >
                          {err.severity}
                        </span>
                      </div>
                      <p className="mt-1.5 text-[#1C1917]">{err.printedIssue}</p>
                      <p className="mt-1.5 text-[11px] font-medium text-[#2D4F38]">
                        Guidance: {err.correctedGuidance}
                      </p>
                    </div>
                  ))}
                </div>
              </div>

              {/* Practical Lab Signing & 2-Min Viva Question Bank */}
              <div className="rounded-xl border border-[#E5E0D5] bg-white p-5">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <h3 className="text-sm font-bold text-[#1E3A4C]">
                      Practical Labs & 2-Minute Viva Question Bank (35 Assignments)
                    </h3>
                    <p className="mt-0.5 text-xs text-[#78716C]">
                      Inspect syllabus practicals and ready-to-ask oral viva questions by subject.
                    </p>
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    {['sub-c', 'sub-web', 'sub-elec', 'sub-math'].map((sid) => {
                      const sub = db.subjects.find((s) => s.id === sid);
                      return (
                        <button
                          key={sid}
                          onClick={() => setLabSubjectId(sid)}
                          className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                            labSubjectId === sid
                              ? 'bg-[#1E3A4C] text-white'
                              : 'border border-[#E5E0D5] bg-[#F8F7F4] text-[#57534E]'
                          }`}
                        >
                          {sub?.shortName || sid}
                        </button>
                      );
                    })}
                  </div>
                </div>

                <div className="mt-4 divide-y divide-[#F0ECE3]">
                  {db.labAssignments
                    .filter((l) => !l.deletedAt && l.subjectId === labSubjectId)
                    .sort((a, b) => a.assignmentNo - b.assignmentNo)
                    .map((lab) => (
                      <div key={lab.id} className="py-3.5">
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <div className="text-sm font-semibold text-[#1C1917]">
                            <span className="mr-2 font-mono text-xs text-[#1E3A4C]">
                              #{lab.assignmentNo}
                            </span>
                            {lab.title}
                          </div>
                          <span className="font-mono text-[11px] text-[#78716C]">
                            {lab.workbookRef}
                          </span>
                        </div>
                        {lab.vivaQa.length > 0 && (
                          <div className="mt-2 grid grid-cols-1 gap-2 md:grid-cols-2">
                            {lab.vivaQa.slice(0, 2).map((qa, idx) => (
                              <div
                                key={idx}
                                className="rounded-lg border border-[#EFECE4] bg-[#F8F7F4] p-2.5 text-xs"
                              >
                                <div className="font-semibold text-[#1E3A4C]">Q: {qa.q}</div>
                                <div className="mt-1 text-[#57534E]">A: {qa.a}</div>
                              </div>
                            ))}
                          </div>
                        )}
                      </div>
                    ))}
                </div>
              </div>
            </div>
          )}

          {/* ── TAB 4: NOTICES & DEADLINES ───────────────────────────────────── */}
          {tab === 'notices' && (
            <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
              <form
                onSubmit={(e) => void handlePublish(e)}
                className="space-y-4 rounded-xl border border-[#E5E0D5] bg-white p-5 lg:col-span-5"
              >
                <div>
                  <h3 className="text-sm font-bold text-[#1E3A4C]">Publish Official Class Notice</h3>
                  <p className="mt-0.5 text-xs text-[#78716C]">
                    Syncs live to students&apos; Overview/Home screen and caches offline.
                  </p>
                </div>

                <div>
                  <label className="text-[11px] font-semibold uppercase tracking-wider text-[#57534E]">
                    Headline
                  </label>
                  <input
                    required
                    value={noticeTitle}
                    onChange={(e) => setNoticeTitle(e.target.value)}
                    placeholder="e.g., C Lab Workbook #6–#10 Signing on Friday"
                    className="mt-1 w-full rounded-lg border border-[#E5E0D5] bg-[#F8F7F4] px-3 py-2 text-xs text-[#1C1917] focus:border-[#1E3A4C] focus:bg-white focus:outline-none"
                  />
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="text-[11px] font-semibold uppercase tracking-wider text-[#57534E]">
                      Category
                    </label>
                    <select
                      value={noticeCat}
                      onChange={(e) => setNoticeCat(e.target.value as NoticeCategory)}
                      className="mt-1 w-full rounded-lg border border-[#E5E0D5] bg-[#F8F7F4] px-2.5 py-2 text-xs text-[#1C1917]"
                    >
                      {NOTICE_CATEGORIES.map((c) => (
                        <option key={c.id} value={c.id}>
                          {c.label}
                        </option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="text-[11px] font-semibold uppercase tracking-wider text-[#57534E]">
                      Target Batch
                    </label>
                    <select
                      value={noticeBatch}
                      onChange={(e) => setNoticeBatch(e.target.value as (typeof BATCHES)[number])}
                      className="mt-1 w-full rounded-lg border border-[#E5E0D5] bg-[#F8F7F4] px-2.5 py-2 text-xs text-[#1C1917]"
                    >
                      {BATCHES.map((b) => (
                        <option key={b} value={b}>
                          {b === 'ALL' ? 'All Division A' : `Batch ${b}`}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="text-[11px] font-semibold uppercase tracking-wider text-[#57534E]">
                      Subject
                    </label>
                    <select
                      value={noticeSubject}
                      onChange={(e) => setNoticeSubject(e.target.value)}
                      className="mt-1 w-full rounded-lg border border-[#E5E0D5] bg-[#F8F7F4] px-2.5 py-2 text-xs text-[#1C1917]"
                    >
                      <option value="ALL">All Subjects</option>
                      {db.subjects.map((s) => (
                        <option key={s.id} value={s.id}>
                          {s.shortName}
                        </option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="text-[11px] font-semibold uppercase tracking-wider text-[#57534E]">
                      Due Date (Optional)
                    </label>
                    <input
                      type="date"
                      value={noticeDue}
                      onChange={(e) => setNoticeDue(e.target.value)}
                      className="mt-1 w-full rounded-lg border border-[#E5E0D5] bg-[#F8F7F4] px-2.5 py-2 text-xs text-[#1C1917]"
                    />
                  </div>
                </div>

                <div>
                  <label className="text-[11px] font-semibold uppercase tracking-wider text-[#57534E]">
                    Announcement Details
                  </label>
                  <textarea
                    required
                    rows={4}
                    value={noticeBody}
                    onChange={(e) => setNoticeBody(e.target.value)}
                    placeholder="Instructions, lab room number, viva topics, or submission deadline..."
                    className="mt-1 w-full rounded-lg border border-[#E5E0D5] bg-[#F8F7F4] px-3 py-2 text-xs text-[#1C1917] focus:border-[#1E3A4C] focus:bg-white focus:outline-none"
                  />
                </div>

                <label className="flex items-center gap-2 text-xs text-[#57534E]">
                  <input
                    type="checkbox"
                    checked={noticePinned}
                    onChange={(e) => setNoticePinned(e.target.checked)}
                  />
                  Pin notice at top of student Overview
                </label>

                {noticeToast && (
                  <div className="flex items-center gap-1.5 rounded-lg bg-[#EBF2ED] px-3 py-2 text-xs font-semibold text-[#2D4F38]">
                    <CheckCircle2 className="h-3.5 w-3.5" /> {noticeToast}
                  </div>
                )}

                <button
                  type="submit"
                  disabled={noticeSaving || !isOnline}
                  className="inline-flex w-full items-center justify-center gap-2 rounded-lg bg-[#1E3A4C] px-4 py-2.5 text-xs font-semibold text-white hover:bg-[#152B39] disabled:opacity-50"
                >
                  <Send className="h-3.5 w-3.5" />
                  <span>{noticeSaving ? 'Publishing...' : 'Publish to Students'}</span>
                </button>
              </form>

              <div className="space-y-3 rounded-xl border border-[#E5E0D5] bg-white p-5 lg:col-span-7">
                <div className="flex items-center justify-between">
                  <h3 className="text-sm font-bold text-[#1E3A4C]">
                    Active Class Notices ({classNotices.length})
                  </h3>
                </div>
                {classNotices.length === 0 ? (
                  <p className="py-8 text-center text-xs text-[#78716C]">
                    No notices published yet. Compose one on the left to notify Division A.
                  </p>
                ) : (
                  classNotices.map((n) => (
                    <div
                      key={n.id}
                      className="rounded-lg border border-[#EFECE4] bg-[#F8F7F4] p-4"
                    >
                      <div className="flex items-start justify-between gap-2">
                        <div className="flex flex-wrap items-center gap-1.5">
                          {n.pinned && <Pin className="h-3.5 w-3.5 text-[#9A6B16]" />}
                          <span className="rounded bg-[#1E3A4C] px-2 py-0.5 text-[10px] font-bold uppercase text-white">
                            {n.category}
                          </span>
                          <span className="rounded bg-white px-2 py-0.5 font-mono text-[10px] font-semibold text-[#1E3A4C] ring-1 ring-[#E5E0D5]">
                            {n.targetBatch === 'ALL' ? 'All Div A' : `Batch ${n.targetBatch}`}
                          </span>
                          {n.dueDateIso && (
                            <span className="font-mono text-[10px] font-semibold text-[#9A3412]">
                              Due {n.dueDateIso}
                            </span>
                          )}
                        </div>
                        <button
                          onClick={() => void onDeleteNotice(n.id)}
                          className="rounded p-1 text-[#78716C] hover:bg-[#FAEDE7] hover:text-[#9A3412]"
                          title="Delete notice"
                        >
                          <Trash2 className="h-3.5 w-3.5" />
                        </button>
                      </div>
                      <h4 className="mt-2 text-sm font-bold text-[#1C1917]">{n.title}</h4>
                      <p className="mt-1 whitespace-pre-wrap text-xs leading-relaxed text-[#57534E]">
                        {n.body}
                      </p>
                      <div className="mt-2 text-[10px] text-[#78716C]">
                        Posted by {n.authorName} • {formatLastSeen(n.createdAt)}
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>
          )}

          {/* ── TAB 5: CLASSROOM PROJECTOR & FACULTY PROFILE ─────────────────── */}
          {tab === 'curriculum' && (
            <div className="space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-[#E5E0D5] bg-white p-4">
                <div className="flex gap-1.5">
                  {(
                    [
                      ['visuals', `Projector Visuals (${VISUAL_MANIFEST.length})`],
                      ['videos', `Focus Lectures (${TOPIC_VIDEOS.length})`],
                      ['notes', `Study Notes (${db.notes.length})`],
                      ['profile', 'Faculty Profile'],
                    ] as const
                  ).map(([id, label]) => (
                    <button
                      key={id}
                      onClick={() => setCurrTab(id)}
                      className={`rounded-lg px-3 py-1.5 text-xs font-semibold ${
                        currTab === id
                          ? 'bg-[#1E3A4C] text-white'
                          : 'border border-[#E5E0D5] bg-[#F8F7F4] text-[#57534E]'
                      }`}
                    >
                      {label}
                    </button>
                  ))}
                </div>

                {currTab !== 'profile' && (
                  <select
                    value={currSubId}
                    onChange={(e) => setCurrSubId(e.target.value)}
                    className="rounded-lg border border-[#E5E0D5] bg-[#F8F7F4] px-2.5 py-1.5 text-xs font-medium text-[#1C1917]"
                  >
                    <option value="ALL">All Subjects</option>
                    {db.subjects.map((s) => (
                      <option key={s.id} value={s.id}>
                        {s.shortName}
                      </option>
                    ))}
                  </select>
                )}
              </div>

              {currTab === 'visuals' && (
                <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
                  {filteredVisuals.map((v, idx) => (
                    <div
                      key={v.id}
                      className="cursor-pointer rounded-xl border border-[#E5E0D5] bg-white px-3 transition hover:border-[#1E3A4C]"
                      onClick={() => {
                        setLightboxIdx(idx);
                        onTrackFacultyAction(
                          'teacher_visual_projected',
                          v.id,
                          `Projected visual ${v.figCode}: ${v.title}`,
                          { subjectId: v.subjectId },
                        );
                      }}
                    >
                      <VisualFigureCard
                        visualId={v.id}
                        compact
                        onOpenZoom={() => setLightboxIdx(idx)}
                      />
                    </div>
                  ))}
                </div>
              )}

              {currTab === 'videos' && (
                <div className="space-y-4">
                  {previewTopic && previewVideo && (
                    <FocusVideoPlayer
                      video={previewVideo}
                      topicCode={previewTopic.topicCode}
                      topicTitle={previewTopic.verbatimText}
                      progress={undefined}
                      isOnline={isOnline}
                      onSampleProgress={() => ({
                        wasSkipBlocked: false,
                        snapBackSec: null,
                        justCompleted: false,
                      })}
                      onClose={() => setPreviewTopicId(null)}
                    />
                  )}
                  <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
                    {TOPIC_VIDEOS.filter((v) => currSubId === 'ALL' || v.subjectId === currSubId).map(
                      (v) => (
                        <div
                          key={v.topicId}
                          className="flex items-center justify-between gap-3 rounded-xl border border-[#E5E0D5] bg-white p-3.5"
                        >
                          <div className="min-w-0">
                            <div className="truncate text-xs font-bold text-[#1C1917]">
                              {v.title}
                            </div>
                            <div className="mt-0.5 text-[11px] text-[#78716C]">
                              {v.channel} • {formatDurationSeconds(v.durationSec)} • {v.language}
                            </div>
                          </div>
                          <button
                            onClick={() => setPreviewTopicId(v.topicId)}
                            className="inline-flex shrink-0 items-center gap-1 rounded-lg bg-[#1E3A4C] px-3 py-1.5 text-xs font-semibold text-white hover:bg-[#152B39]"
                          >
                            <PlayCircle className="h-3.5 w-3.5" /> Preview
                          </button>
                        </div>
                      ),
                    )}
                  </div>
                </div>
              )}

              {currTab === 'notes' && (
                <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
                  {db.notes
                    .filter((n) => !n.deletedAt && (currSubId === 'ALL' || n.subjectId === currSubId))
                    .map((n) => (
                      <div
                        key={n.id}
                        className="rounded-xl border border-[#E5E0D5] bg-white p-4"
                      >
                        <div className="text-sm font-bold text-[#1E3A4C]">{n.title}</div>
                        <p className="mt-1.5 line-clamp-3 text-xs leading-relaxed text-[#57534E]">
                          {n.markdownBody.replace(/[#*`]/g, '').slice(0, 220)}...
                        </p>
                      </div>
                    ))}
                </div>
              )}

              {currTab === 'profile' && (
                <div className="max-w-xl rounded-xl border border-[#E5E0D5] bg-white p-6 space-y-4">
                  <div className="flex items-center gap-3">
                    <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-[#1E3A4C] text-white">
                      <ShieldCheck className="h-6 w-6" />
                    </div>
                    <div>
                      <h3 className="text-base font-bold text-[#1C1917]">
                        {roleGrant?.displayName || authUser.displayName}
                      </h3>
                      <p className="text-xs text-[#78716C]">{authUser.email}</p>
                    </div>
                  </div>
                  <div className="rounded-lg border border-[#EFECE4] bg-[#F8F7F4] p-3 text-xs text-[#57534E] space-y-1">
                    <div>
                      Role: <strong className="uppercase text-[#1E3A4C]">{roleGrant?.role ?? 'teacher'}</strong>
                    </div>
                    <div>
                      Department: <strong>{roleGrant?.department || 'Computer Science'}</strong>
                    </div>
                    <div>
                      Assigned Scope:{' '}
                      <strong>{(roleGrant?.assignedSubjects ?? ['ALL']).join(', ')}</strong>
                    </div>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    <button
                      onClick={() =>
                        void onSendReset(authUser.email).then((ok) => {
                          if (ok) setResetSent(true);
                        })
                      }
                      className="rounded-lg border border-[#E5E0D5] bg-[#F8F7F4] px-3.5 py-2 text-xs font-semibold text-[#1C1917] hover:bg-[#EFECE4]"
                    >
                      {resetSent ? 'Password Reset Sent ✓' : 'Send Password Reset Email'}
                    </button>
                    <button
                      onClick={() => void onSignOut()}
                      className="inline-flex items-center gap-1.5 rounded-lg border border-[#F0CFC0] bg-[#FAEDE7] px-3.5 py-2 text-xs font-semibold text-[#9A3412] hover:bg-[#F5DDD2]"
                    >
                      <LogOut className="h-3.5 w-3.5" /> Sign Out
                    </button>
                  </div>
                </div>
              )}
            </div>
          )}
          </main>
        </div>
      </div>

      {lightboxIdx !== null && (
        <VisualZoomLightbox
          visuals={filteredVisuals}
          activeIndex={lightboxIdx}
          onChangeIndex={setLightboxIdx}
          onClose={() => setLightboxIdx(null)}
        />
      )}
    </div>
  );
}
