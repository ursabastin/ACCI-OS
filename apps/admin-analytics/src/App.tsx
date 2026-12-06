import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  Activity,
  AlertTriangle,
  BarChart3,
  BookOpen,
  CheckCircle2,
  Download,
  Eye,
  KeyRound,
  Lock,
  LogOut,
  PauseCircle,
  PlayCircle,
  RefreshCw,
  Search,
  ShieldAlert,
  ShieldCheck,
  Trash2,
  UserCheck,
  UserPlus,
  Users,
  X,
} from 'lucide-react';
import {
  TOPIC_VIDEOS,
  deleteClassNotice,
  fetchUserRoleGrant,
  listAllTelemetrySummaries,
  listClassNotices,
  listRecentActivityFeed,
  listRoleGrants,
  recordActivityEvent,
  revokeRoleGrant,
  upsertRoleGrant,
  type ActivityEvent,
  type ClassNotice,
  type CloudAuthUser,
  type RoleGrant,
  type TelemetrySummary,
  type UserRole,
} from '@bca/core';
import sem1PackRaw from '@bca/core/seeds/sem1_fy.json';
import {
  adminSignIn,
  adminSignOut,
  getAdminFirestore,
  isAdminCloudReady,
  subscribeAdminAuth,
} from './services/firebaseAdminClient';

type PulseTab = 'overview' | 'students' | 'teachers' | 'curriculum' | 'access';

const PULSE_NAV: Array<{ id: PulseTab; label: string; icon: typeof Activity }> = [
  { id: 'overview', label: 'Pulse Overview', icon: Activity },
  { id: 'students', label: 'Students Explorer', icon: Users },
  { id: 'teachers', label: 'Teacher Oversight', icon: UserCheck },
  { id: 'curriculum', label: 'Curriculum Insights', icon: BarChart3 },
  { id: 'access', label: 'Access & Export', icon: KeyRound },
];

const BATCHES = ['ALL', 'B1', 'B2', 'B3', 'B4', 'B5', 'B6'] as const;
const SUBJECT_LIST = (
  sem1PackRaw as unknown as {
    subjects: Array<{ id: string; courseCode: string; shortName: string; isGraded: boolean }>;
  }
).subjects;

function formatRelative(ts: number): string {
  const diffMin = Math.max(0, Math.round((Date.now() - ts) / 60_000));
  if (diffMin < 2) return 'Just now';
  if (diffMin < 60) return `${diffMin}m ago`;
  const hrs = Math.round(diffMin / 60);
  if (hrs < 24) return `${hrs}h ago`;
  return `${Math.round(hrs / 24)}d ago`;
}

function downloadFile(filename: string, content: string, mime: string) {
  const blob = new Blob([content], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

export default function App() {
  const [authUser, setAuthUser] = useState<CloudAuthUser | null>(null);
  const [authReady, setAuthReady] = useState(false);
  const [adminGrant, setAdminGrant] = useState<RoleGrant | null>(null);
  const [checkingRole, setCheckingRole] = useState(false);

  // Login form state
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [authError, setAuthError] = useState<string | null>(null);
  const [authBusy, setAuthBusy] = useState(false);

  // Live data state
  const [tab, setTab] = useState<PulseTab>('overview');
  const [loading, setLoading] = useState(false);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [summaries, setSummaries] = useState<TelemetrySummary[]>([]);
  const [activityFeed, setActivityFeed] = useState<ActivityEvent[]>([]);
  const [roleGrants, setRoleGrants] = useState<RoleGrant[]>([]);
  const [notices, setNotices] = useState<ClassNotice[]>([]);
  const [lastRefreshedAt, setLastRefreshedAt] = useState<number | null>(null);

  // Students explorer filters
  const [batchFilter, setBatchFilter] = useState<(typeof BATCHES)[number]>('ALL');
  const [studentQuery, setStudentQuery] = useState('');
  const [sortBy, setSortBy] = useState<'lastActiveAt' | 'projectedSgpa' | 'totalWatchMinutes' | 'labsSigned'>('lastActiveAt');
  const [inspectedStudent, setInspectedStudent] = useState<TelemetrySummary | null>(null);

  // Access Control Grant Composer
  const [grantEmail, setGrantEmail] = useState('');
  const [grantName, setGrantName] = useState('');
  const [grantDept, setGrantDept] = useState('Computer Science');
  const [grantRole, setGrantRole] = useState<UserRole>('teacher');
  const [grantSubjects, setGrantSubjects] = useState('ALL');
  const [grantSaving, setGrantSaving] = useState(false);
  const [grantToast, setGrantToast] = useState<string | null>(null);

  const cloudReady = isAdminCloudReady();

  const loadAllAnalytics = useCallback(async () => {
    const db = getAdminFirestore();
    if (!db) return;
    setLoading(true);
    setLoadError(null);
    try {
      const [allSums, feed, grants, classNotices] = await Promise.all([
        listAllTelemetrySummaries(db),
        listRecentActivityFeed(db, 150),
        listRoleGrants(db),
        listClassNotices(db, 50),
      ]);
      setSummaries(allSums);
      setActivityFeed(feed);
      setRoleGrants(grants);
      setNotices(classNotices);
      setLastRefreshedAt(Date.now());
    } catch (err) {
      setLoadError(
        err instanceof Error
          ? err.message
          : 'Could not read Firestore analytics. Verify admin role_grant and firestore.rules.',
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    return subscribeAdminAuth((u) => {
      setAuthUser(u);
      setAuthReady(true);
      if (u) {
        const db = getAdminFirestore();
        if (db) {
          setCheckingRole(true);
          void fetchUserRoleGrant(db, u.email)
            .then((g) => {
              setAdminGrant(g);
              if (g?.active && g.role === 'admin') {
                void loadAllAnalytics();
              }
            })
            .finally(() => setCheckingRole(false));
        }
      } else {
        setAdminGrant(null);
        setSummaries([]);
        setActivityFeed([]);
        setRoleGrants([]);
        setNotices([]);
      }
    });
  }, [loadAllAnalytics]);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setAuthBusy(true);
    setAuthError(null);
    try {
      await adminSignIn(email, password);
    } catch (err) {
      setAuthError(err instanceof Error ? err.message : 'Sign in failed.');
    } finally {
      setAuthBusy(false);
    }
  };

  const students = useMemo(() => summaries.filter((s) => s.role === 'student'), [summaries]);
  const teacherSummaries = useMemo(() => summaries.filter((s) => s.role === 'teacher'), [summaries]);
  const teacherEvents = useMemo(
    () => activityFeed.filter((e) => e.role === 'teacher'),
    [activityFeed],
  );

  const kpis = useMemo(() => {
    const now = Date.now();
    const dayMs = 24 * 3600 * 1000;
    const active24h = students.filter((s) => now - s.lastActiveAt <= dayMs).length;
    const active7d = students.filter((s) => now - s.lastActiveAt <= 7 * dayMs).length;
    const activeTeachers = roleGrants.filter((g) => g.role === 'teacher' && g.active).length;
    const avgSgpa = students.length
      ? Number((students.reduce((a, s) => a + s.projectedSgpa, 0) / students.length).toFixed(2))
      : 0;
    const totalMcqs = students.reduce((a, s) => a + s.mcqQuestionsAnswered, 0);
    const totalWatchHrs = Number(
      (students.reduce((a, s) => a + s.totalWatchMinutes, 0) / 60).toFixed(1),
    );
    const totalSkipsBlocked = students.reduce((a, s) => a + s.totalSkipAttempts, 0);
    const peAtRisk = students.filter((s) => s.ptAtRisk || s.ptAttended < 6).length;

    const batchMetrics = (['B1', 'B2', 'B3', 'B4', 'B5', 'B6'] as const).map((b) => {
      const list = students.filter((s) => s.batch === b);
      const avg = list.length
        ? Number((list.reduce((a, s) => a + s.projectedSgpa, 0) / list.length).toFixed(2))
        : 0;
      const labsPct = list.length
        ? Math.round(
            list.reduce((a, s) => a + (s.labsSigned / Math.max(1, s.labsTotal)) * 100, 0) /
              list.length,
          )
        : 0;
      return { batch: b, count: list.length, avgSgpa: avg, labsPct };
    });

    return {
      totalStudents: students.length,
      active24h,
      active7d,
      activeTeachers,
      avgSgpa,
      totalMcqs,
      totalWatchHrs,
      totalSkipsBlocked,
      peAtRisk,
      batchMetrics,
    };
  }, [roleGrants, students]);

  const filteredStudents = useMemo(() => {
    const q = studentQuery.trim().toLowerCase();
    return students
      .filter((s) => {
        if (batchFilter !== 'ALL' && s.batch !== batchFilter) return false;
        if (q && !s.displayName.toLowerCase().includes(q) && !s.email.toLowerCase().includes(q)) {
          return false;
        }
        return true;
      })
      .sort((a, b) => b[sortBy] - a[sortBy]);
  }, [batchFilter, sortBy, studentQuery, students]);

  const handleSaveGrant = async (e: React.FormEvent) => {
    e.preventDefault();
    const db = getAdminFirestore();
    if (!db || !authUser || !grantEmail.trim()) return;
    setGrantSaving(true);
    try {
      const subs = grantSubjects
        .split(',')
        .map((s) => s.trim())
        .filter(Boolean);
      const saved = await upsertRoleGrant(db, {
        email: grantEmail.trim().toLowerCase(),
        role: grantRole,
        displayName: grantName.trim() || grantEmail.trim().split('@')[0] || 'Faculty',
        department: grantDept.trim() || 'Computer Science',
        assignedSubjects: subs.length > 0 ? subs : ['ALL'],
        active: true,
        grantedBy: authUser.email,
      });
      await recordActivityEvent(db, {
        uid: authUser.uid,
        email: authUser.email,
        displayName: authUser.displayName,
        role: 'admin',
        eventType: 'admin_grant_updated',
        targetId: saved.email,
        detail: `Granted ${saved.role} access to ${saved.email}`,
        platform: 'windows',
      }).catch(() => {});
      setGrantEmail('');
      setGrantName('');
      setGrantToast(`Approved ${saved.email} as ${saved.role.toUpperCase()}`);
      window.setTimeout(() => setGrantToast(null), 3000);
      await loadAllAnalytics();
    } finally {
      setGrantSaving(false);
    }
  };

  const handleToggleGrantActive = async (g: RoleGrant) => {
    const db = getAdminFirestore();
    if (!db || !authUser) return;
    await upsertRoleGrant(db, {
      ...g,
      active: !g.active,
      grantedBy: authUser.email,
      existingCreatedAt: g.createdAt,
    });
    await loadAllAnalytics();
  };

  const handleRevokeGrant = async (targetEmail: string) => {
    const db = getAdminFirestore();
    if (!db || !authUser || targetEmail.toLowerCase() === authUser.email.toLowerCase()) return;
    await revokeRoleGrant(db, targetEmail);
    await loadAllAnalytics();
  };

  const handleExportCsv = () => {
    const header = [
      'Name',
      'Email',
      'Batch',
      'Platform',
      'SGPA',
      'TopicsDone',
      'TopicsTotal',
      'LabsSigned',
      'LabsTotal',
      'McqAccPct',
      'VideosDone',
      'WatchMins',
      'SkipAttempts',
      'PEAttended',
      'LastActiveISO',
    ].join(',');
    const rows = students.map((s) =>
      [
        `"${s.displayName.replace(/"/g, '""')}"`,
        s.email,
        s.batch,
        s.platform,
        s.projectedSgpa,
        s.topicsCompleted,
        s.topicsTotal,
        s.labsSigned,
        s.labsTotal,
        s.mcqAvgAccuracyPct,
        s.videosCompleted,
        s.totalWatchMinutes,
        s.totalSkipAttempts,
        s.ptAttended,
        new Date(s.lastActiveAt).toISOString(),
      ].join(','),
    );
    downloadFile(
      `acci-os-pulse-students-${new Date().toISOString().slice(0, 10)}.csv`,
      [header, ...rows].join('\n'),
      'text/csv;charset=utf-8',
    );
  };

  const handleExportJson = () => {
    downloadFile(
      `acci-os-pulse-export-${new Date().toISOString().slice(0, 10)}.json`,
      JSON.stringify(
        { exportedAt: new Date().toISOString(), students, teacherSummaries, roleGrants, notices, activityFeed },
        null,
        2,
      ),
      'application/json',
    );
  };

  // ── GATE 1: Loading / Sign-In ──────────────────────────────────────────────
  if (!authReady || checkingRole) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#F6F4EF]">
        <div className="text-xs font-medium text-[#78716C]">Verifying Founder Admin session...</div>
      </div>
    );
  }

  if (!authUser) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#F6F4EF] p-6">
        <div className="w-full max-w-md rounded-2xl border border-[#E6E1D6] bg-white p-8 shadow-sm">
          <div className="flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-xl border border-[#E6E1D6] bg-[#FAF8F4] p-2">
              <img src="./brand-logo.png" alt="ACCI OS Pulse" className="h-full w-full object-contain" />
            </div>
            <div>
              <div className="flex items-center gap-1.5">
                <h1 className="text-base font-extrabold tracking-tight text-[#1C1917]">
                  ACCI OS Pulse
                </h1>
                <span className="rounded bg-[#1C1917] px-1.5 py-0.5 text-[9px] font-bold uppercase text-white">
                  Founder
                </span>
              </div>
              <p className="text-xs text-[#78716C]">Standalone Admin Analytics • Windows Only</p>
            </div>
          </div>

          {!cloudReady ? (
            <div className="mt-5 rounded-lg border border-[#F0CFC0] bg-[#FAEDE7] p-3 text-xs text-[#9A3412]">
              Firebase config missing. Copy your `.env` into `apps/admin-analytics/.env` and rebuild.
            </div>
          ) : (
            <form onSubmit={(e) => void handleLogin(e)} className="mt-6 space-y-4">
              <div>
                <label className="text-[11px] font-semibold uppercase tracking-wider text-[#57534E]">
                  Founder Admin Email
                </label>
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="admin@email.com"
                  className="mt-1 w-full rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-3 py-2 text-sm text-[#1C1917] focus:border-[#2D4F38] focus:bg-white focus:outline-none"
                />
              </div>
              <div>
                <label className="text-[11px] font-semibold uppercase tracking-wider text-[#57534E]">
                  Password
                </label>
                <input
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-3 py-2 text-sm text-[#1C1917] focus:border-[#2D4F38] focus:bg-white focus:outline-none"
                />
              </div>
              {authError && (
                <div className="rounded-lg border border-[#F0CFC0] bg-[#FAEDE7] px-3 py-2 text-xs font-medium text-[#9A3412]">
                  {authError}
                </div>
              )}
              <button
                type="submit"
                disabled={authBusy}
                className="flex w-full items-center justify-center gap-2 rounded-lg bg-[#1C1917] px-4 py-2.5 text-xs font-bold text-white hover:bg-[#292524] disabled:opacity-50"
              >
                <Lock className="h-3.5 w-3.5" />
                <span>{authBusy ? 'Signing In...' : 'Sign In to ACCI OS Pulse'}</span>
              </button>
            </form>
          )}
        </div>
      </div>
    );
  }

  // ── GATE 2: Strictly enforce role_grants/{email}.role === 'admin' ──────────
  if (!adminGrant || !adminGrant.active || adminGrant.role !== 'admin') {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#F6F4EF] p-6">
        <div className="w-full max-w-md rounded-2xl border border-[#F0CFC0] bg-white p-8 text-center shadow-sm">
          <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-xl bg-[#FAEDE7] text-[#9A3412]">
            <ShieldAlert className="h-6 w-6" />
          </div>
          <h2 className="mt-3 text-base font-bold text-[#1C1917]">Founder Admin Access Required</h2>
          <p className="mt-1.5 text-xs leading-relaxed text-[#57534E]">
            Signed in as <strong>{authUser.email}</strong>, which does not have an active{' '}
            <code className="rounded bg-[#EFECE4] px-1 py-0.5 font-mono text-[11px]">admin</code>{' '}
            grant in Firestore <code className="rounded bg-[#EFECE4] px-1 py-0.5 font-mono text-[11px]">role_grants</code>.
          </p>
          <button
            onClick={() => void adminSignOut()}
            className="mt-5 inline-flex items-center gap-1.5 rounded-lg bg-[#1C1917] px-4 py-2 text-xs font-semibold text-white hover:bg-[#292524]"
          >
            <LogOut className="h-3.5 w-3.5" /> Sign Out
          </button>
        </div>
      </div>
    );
  }

  // ── MAIN FOUNDER ANALYTICS WORKSPACE ───────────────────────────────────────
  return (
    <div data-testid="acci-pulse-shell" className="flex min-h-screen bg-[#F6F4EF] text-[#1C1917]">
      {/* Dark Charcoal Founder Sidebar */}
      <aside className="sticky top-0 hidden h-screen w-[256px] shrink-0 flex-col bg-[#1C1917] px-3.5 py-5 text-[#F6F4EF] md:flex">
        <div className="mb-6 flex items-center gap-3 px-2">
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-white p-1.5">
            <img src="./brand-logo.png" alt="ACCI OS Pulse" className="h-full w-full object-contain" />
          </div>
          <div className="min-w-0">
            <div className="flex items-center gap-1.5">
              <h1 className="truncate text-sm font-extrabold tracking-tight text-white">
                ACCI OS Pulse
              </h1>
              <span className="rounded bg-[#2D4F38] px-1.5 py-0.5 text-[9px] font-bold uppercase text-white">
                v1.5
              </span>
            </div>
            <p className="truncate text-[11px] text-[#A8A29E]">Founder Oversight Console</p>
          </div>
        </div>

        <nav className="flex-1 space-y-1">
          {PULSE_NAV.map((item) => {
            const Icon = item.icon;
            const active = tab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setTab(item.id)}
                className={`flex w-full items-center gap-2.5 rounded-lg px-3 py-2.5 text-[13px] font-medium transition ${
                  active
                    ? 'bg-white text-[#1C1917] shadow-sm'
                    : 'text-[#D6D3D1] hover:bg-white/10 hover:text-white'
                }`}
              >
                <Icon className={`h-4 w-4 ${active ? 'text-[#2D4F38]' : 'text-[#A8A29E]'}`} />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>

        <div className="mt-4 rounded-xl border border-white/10 bg-white/5 p-3 text-xs">
          <div className="flex items-center gap-1.5 font-semibold text-white">
            <ShieldCheck className="h-3.5 w-3.5 text-[#86EFAC]" />
            <span className="truncate">{adminGrant.displayName}</span>
          </div>
          <div className="mt-0.5 truncate text-[11px] text-[#A8A29E]">{authUser.email}</div>
          <button
            onClick={() => void adminSignOut()}
            className="mt-2.5 inline-flex w-full items-center justify-center gap-1.5 rounded-lg border border-white/15 bg-white/10 py-1.5 text-[11px] font-semibold text-white hover:bg-white/15"
          >
            <LogOut className="h-3 w-3" /> Sign Out
          </button>
        </div>
      </aside>

      {/* Main Analytics Canvas */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-20 flex h-14 items-center justify-between gap-4 border-b border-[#E6E1D6] bg-[#F6F4EF]/95 px-6 backdrop-blur-md">
          <div className="flex items-center gap-2.5">
            <h2 className="text-[15px] font-bold text-[#1C1917]">
              {PULSE_NAV.find((n) => n.id === tab)?.label}
            </h2>
            {lastRefreshedAt && (
              <span className="hidden font-mono text-[11px] text-[#78716C] sm:inline">
                Updated {formatRelative(lastRefreshedAt)}
              </span>
            )}
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={handleExportCsv}
              className="inline-flex items-center gap-1.5 rounded-lg border border-[#E6E1D6] bg-white px-3 py-1.5 text-xs font-semibold text-[#1C1917] hover:bg-[#EFECE4]"
            >
              <Download className="h-3.5 w-3.5" /> CSV
            </button>
            <button
              onClick={() => void loadAllAnalytics()}
              disabled={loading}
              className="inline-flex items-center gap-1.5 rounded-lg bg-[#2D4F38] px-3.5 py-1.5 text-xs font-semibold text-white hover:bg-[#223D2B] disabled:opacity-50"
            >
              <RefreshCw className={`h-3.5 w-3.5 ${loading ? 'animate-spin' : ''}`} />
              <span>{loading ? 'Refreshing' : 'Refresh Live'}</span>
            </button>
          </div>
        </header>

        <main className="mx-auto w-full max-w-[1360px] flex-1 space-y-6 px-6 py-6">
          {loadError && (
            <div className="rounded-xl border border-[#F0CFC0] bg-[#FAEDE7] p-4 text-xs font-medium text-[#9A3412]">
              {loadError}
            </div>
          )}

          {/* ── 1. PULSE OVERVIEW ──────────────────────────────────────────── */}
          {tab === 'overview' && (
            <>
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
                {[
                  {
                    label: 'Students (Active 24h / 7d)',
                    value: `${kpis.totalStudents}`,
                    sub: `${kpis.active24h} active today • ${kpis.active7d} this week`,
                  },
                  {
                    label: 'Allowlisted Faculty',
                    value: `${kpis.activeTeachers}`,
                    sub: `${teacherEvents.length} logged faculty actions`,
                  },
                  {
                    label: 'Class Avg SGPA & MCQs',
                    value: `${kpis.avgSgpa.toFixed(2)}`,
                    sub: `${kpis.totalMcqs.toLocaleString()} MCQ answers submitted`,
                  },
                  {
                    label: 'Focus Lecture Hours',
                    value: `${kpis.totalWatchHrs}h`,
                    sub: `${kpis.totalSkipsBlocked} skip attempts blocked • ${kpis.peAtRisk} P.E. alerts`,
                  },
                ].map((c) => (
                  <div
                    key={c.label}
                    className="rounded-xl border border-[#E6E1D6] bg-white p-5 shadow-xs"
                  >
                    <div className="text-[11px] font-semibold uppercase tracking-wider text-[#78716C]">
                      {c.label}
                    </div>
                    <div className="mt-2 font-mono text-2xl font-extrabold text-[#1C1917] tabular-nums">
                      {c.value}
                    </div>
                    <div className="mt-1 text-xs text-[#78716C]">{c.sub}</div>
                  </div>
                ))}
              </div>

              <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
                {/* Batch B1-B6 Comparison */}
                <div className="rounded-xl border border-[#E6E1D6] bg-white p-5 lg:col-span-7">
                  <h3 className="text-sm font-bold text-[#1C1917]">
                    Practical Batch Comparison (B1–B6)
                  </h3>
                  <div className="mt-4 space-y-3">
                    {kpis.batchMetrics.map((b) => (
                      <div key={b.batch} className="rounded-lg border border-[#EFECE4] bg-[#FAF8F4] p-3">
                        <div className="flex items-center justify-between text-xs tabular-nums">
                          <span className="font-mono font-bold text-[#1C1917]">
                            Batch {b.batch} ({b.count} students)
                          </span>
                          <span className="text-[#57534E]">
                            Avg SGPA <strong>{b.avgSgpa.toFixed(2)}</strong> • Labs{' '}
                            <strong>{b.labsPct}%</strong>
                          </span>
                        </div>
                        <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-[#E6E1D6]">
                          <div
                            className="h-full rounded-full bg-[#2D4F38]"
                            style={{ width: `${Math.min(100, b.avgSgpa * 10)}%` }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Live Activity Pulse Stream */}
                <div className="rounded-xl border border-[#E6E1D6] bg-white p-5 lg:col-span-5">
                  <h3 className="text-sm font-bold text-[#1C1917]">
                    Live Activity Feed ({activityFeed.length})
                  </h3>
                  <div className="mt-3 max-h-[380px] space-y-2 overflow-y-auto pr-1">
                    {activityFeed.length === 0 ? (
                      <p className="py-8 text-center text-xs text-[#78716C]">
                        No activity events logged yet.
                      </p>
                    ) : (
                      activityFeed.slice(0, 25).map((ev) => (
                        <div
                          key={ev.id}
                          className="rounded-lg border border-[#EFECE4] bg-[#FAF8F4] p-2.5 text-xs"
                        >
                          <div className="flex items-center justify-between gap-2">
                            <span className="font-semibold text-[#1C1917]">
                              {ev.displayName}{' '}
                              <span
                                className={`ml-1 rounded px-1.5 py-0.5 text-[9px] font-bold uppercase ${
                                  ev.role === 'teacher'
                                    ? 'bg-[#1E3A4C] text-white'
                                    : ev.role === 'admin'
                                      ? 'bg-[#1C1917] text-white'
                                      : 'bg-[#EBF2ED] text-[#2D4F38]'
                                }`}
                              >
                                {ev.role}
                              </span>
                            </span>
                            <span className="font-mono text-[10px] text-[#78716C]">
                              {formatRelative(ev.createdAt)}
                            </span>
                          </div>
                          <div className="mt-1 text-[11px] text-[#57534E]">{ev.detail}</div>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              </div>
            </>
          )}

          {/* ── 2. STUDENTS EXPLORER ───────────────────────────────────────── */}
          {tab === 'students' && (
            <div className="space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-[#E6E1D6] bg-white p-4">
                <div className="flex flex-wrap gap-1.5">
                  {BATCHES.map((b) => (
                    <button
                      key={b}
                      onClick={() => setBatchFilter(b)}
                      className={`rounded-lg px-2.5 py-1.5 font-mono text-xs font-semibold ${
                        batchFilter === b
                          ? 'bg-[#1C1917] text-white'
                          : 'border border-[#E6E1D6] bg-[#FAF8F4] text-[#57534E]'
                      }`}
                    >
                      {b}
                    </button>
                  ))}
                </div>
                <div className="flex flex-wrap items-center gap-2">
                  <select
                    value={sortBy}
                    onChange={(e) => setSortBy(e.target.value as typeof sortBy)}
                    className="rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-2.5 py-1.5 text-xs font-medium"
                  >
                    <option value="lastActiveAt">Sort: Last Active</option>
                    <option value="projectedSgpa">Sort: Highest SGPA</option>
                    <option value="totalWatchMinutes">Sort: Video Watch Mins</option>
                    <option value="labsSigned">Sort: Labs Signed</option>
                  </select>
                  <div className="relative">
                    <Search className="pointer-events-none absolute left-2.5 top-2 h-3.5 w-3.5 text-[#78716C]" />
                    <input
                      value={studentQuery}
                      onChange={(e) => setStudentQuery(e.target.value)}
                      placeholder="Search student..."
                      className="rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] py-1.5 pl-8 pr-3 text-xs"
                    />
                  </div>
                </div>
              </div>

              <div className="overflow-hidden rounded-xl border border-[#E6E1D6] bg-white">
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs">
                    <thead>
                      <tr className="border-b border-[#E6E1D6] bg-[#FAF8F4] text-[10px] font-bold uppercase tracking-wider text-[#78716C]">
                        <th className="px-4 py-3">Student</th>
                        <th className="px-3 py-3">Batch / OS</th>
                        <th className="px-3 py-3 text-right">SGPA</th>
                        <th className="px-3 py-3 text-right">Topics</th>
                        <th className="px-3 py-3 text-right">Labs</th>
                        <th className="px-3 py-3 text-right">MCQ Acc</th>
                        <th className="px-3 py-3 text-right">Videos / Mins</th>
                        <th className="px-3 py-3 text-right">Skips</th>
                        <th className="px-3 py-3 text-right">P.E.</th>
                        <th className="px-3 py-3 text-right">Last Seen</th>
                        <th className="px-4 py-3 text-right">Inspect</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-[#F0ECE3] tabular-nums">
                      {filteredStudents.map((st) => (
                        <tr key={st.uid} className="hover:bg-[#FAF8F4]">
                          <td className="px-4 py-3">
                            <div className="font-semibold text-[#1C1917]">{st.displayName}</div>
                            <div className="text-[11px] text-[#78716C]">{st.email}</div>
                          </td>
                          <td className="px-3 py-3 font-mono text-[11px]">
                            <strong>{st.batch}</strong> • {st.platform}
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
                          <td className="px-3 py-3 text-right font-mono">{st.mcqAvgAccuracyPct}%</td>
                          <td className="px-3 py-3 text-right font-mono">
                            {st.videosCompleted}/{st.videosTotal} ({st.totalWatchMinutes}m)
                          </td>
                          <td className="px-3 py-3 text-right font-mono text-[#9A3412]">
                            {st.totalSkipAttempts}
                          </td>
                          <td className="px-3 py-3 text-right font-mono">{st.ptAttended}/15</td>
                          <td className="px-3 py-3 text-right text-[#78716C]">
                            {formatRelative(st.lastActiveAt)}
                          </td>
                          <td className="px-4 py-3 text-right">
                            <button
                              onClick={() => setInspectedStudent(st)}
                              className="inline-flex items-center gap-1 rounded-md border border-[#E6E1D6] bg-[#FAF8F4] px-2.5 py-1 text-[11px] font-semibold hover:bg-[#EFECE4]"
                            >
                              <Eye className="h-3 w-3" /> Open
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              {inspectedStudent && (
                <div className="rounded-xl border border-[#1C1917]/20 bg-white p-5 shadow-sm">
                  <div className="flex items-start justify-between">
                    <div>
                      <h3 className="text-base font-bold text-[#1C1917]">
                        {inspectedStudent.displayName} ({inspectedStudent.batch})
                      </h3>
                      <p className="text-xs text-[#78716C]">
                        {inspectedStudent.email} • Skip attempts blocked:{' '}
                        <strong>{inspectedStudent.totalSkipAttempts}</strong> • IKS:{' '}
                        <strong>{inspectedStudent.iksPct}%</strong>
                      </p>
                    </div>
                    <button
                      onClick={() => setInspectedStudent(null)}
                      className="rounded-lg border border-[#E6E1D6] p-1.5"
                    >
                      <X className="h-4 w-4" />
                    </button>
                  </div>
                  <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
                    {(inspectedStudent.subjectBreakdown ?? []).map((b) => (
                      <div key={b.subjectId} className="rounded-lg border border-[#EFECE4] bg-[#FAF8F4] p-3 text-xs">
                        <div className="font-mono text-[10px] font-bold text-[#2D4F38]">
                          {b.courseCode}
                        </div>
                        <div className="font-semibold text-[#1C1917]">{b.shortName}</div>
                        <div className="mt-1.5 text-[11px] text-[#57534E] tabular-nums">
                          Topics {b.topicsDone}/{b.topicsTotal} • Labs {b.labsSigned}/{b.labsTotal} •
                          Videos {b.videosCompleted}/{b.videosTotal} • MCQ {b.mcqAccuracyPct}%
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* ── 3. TEACHER OVERSIGHT (BEHAVIOR & ENGAGEMENT) ───────────────── */}
          {tab === 'teachers' && (
            <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
              <div className="space-y-3 rounded-xl border border-[#E6E1D6] bg-white p-5 lg:col-span-6">
                <h3 className="text-sm font-bold text-[#1C1917]">
                  Faculty Accounts & Engagement ({roleGrants.filter((g) => g.role === 'teacher').length})
                </h3>
                {roleGrants.filter((g) => g.role === 'teacher').length === 0 ? (
                  <p className="py-6 text-center text-xs text-[#78716C]">
                    No teachers allowlisted yet. Add one under Access & Export.
                  </p>
                ) : (
                  roleGrants
                    .filter((g) => g.role === 'teacher')
                    .map((g) => {
                      const sum = teacherSummaries.find((s) => s.email === g.email);
                      return (
                        <div
                          key={g.email}
                          className="rounded-xl border border-[#E5E0D5] bg-[#F8F7F4] p-4 text-xs"
                        >
                          <div className="flex items-center justify-between gap-2">
                            <div>
                              <div className="font-bold text-[#1E3A4C]">{g.displayName}</div>
                              <div className="text-[11px] text-[#78716C]">
                                {g.email} • {g.department || 'Computer Science'}
                              </div>
                            </div>
                            <span
                              className={`rounded-full px-2.5 py-0.5 text-[10px] font-bold uppercase ${
                                g.active
                                  ? 'bg-[#EBF2ED] text-[#2D4F38]'
                                  : 'bg-[#FAEDE7] text-[#9A3412]'
                              }`}
                            >
                              {g.active ? 'Active' : 'Paused'}
                            </span>
                          </div>
                          <div className="mt-2.5 grid grid-cols-3 gap-2 font-mono text-[11px] tabular-nums">
                            <div className="rounded bg-white p-2 border border-[#EFECE4]">
                              Sessions: <strong>{sum?.teacherSessions ?? 0}</strong>
                            </div>
                            <div className="rounded bg-white p-2 border border-[#EFECE4]">
                              Notices: <strong>{sum?.noticesPublished ?? 0}</strong>
                            </div>
                            <div className="rounded bg-white p-2 border border-[#EFECE4]">
                              Batch: <strong>{sum?.lastReviewedBatch || '—'}</strong>
                            </div>
                          </div>
                          <div className="mt-2 text-[11px] text-[#78716C]">
                            Last Active: {sum ? formatRelative(sum.lastActiveAt) : 'Not signed in yet'}
                          </div>
                        </div>
                      );
                    })
                )}
              </div>

              <div className="rounded-xl border border-[#E6E1D6] bg-white p-5 lg:col-span-6">
                <h3 className="text-sm font-bold text-[#1C1917]">
                  Chronological Teacher Behavior Log ({teacherEvents.length})
                </h3>
                <p className="mt-0.5 text-xs text-[#78716C]">
                  Every faculty login, batch filter, student view, notice broadcast, and classroom visual projection.
                </p>
                <div className="mt-3 max-h-[460px] space-y-2 overflow-y-auto pr-1">
                  {teacherEvents.length === 0 ? (
                    <p className="py-8 text-center text-xs text-[#78716C]">
                      No teacher behavior events recorded yet.
                    </p>
                  ) : (
                    teacherEvents.map((ev) => (
                      <div
                        key={ev.id}
                        className="rounded-lg border border-[#DCE6EE] bg-[#F4F8FB] p-3 text-xs"
                      >
                        <div className="flex items-center justify-between gap-2">
                          <span className="font-bold text-[#1E3A4C]">
                            {ev.displayName} ({ev.email})
                          </span>
                          <span className="font-mono text-[10px] text-[#78716C]">
                            {formatRelative(ev.createdAt)} • {ev.platform}
                          </span>
                        </div>
                        <div className="mt-1 flex items-center gap-2">
                          <span className="rounded bg-[#1E3A4C] px-1.5 py-0.5 font-mono text-[10px] text-white">
                            {ev.eventType}
                          </span>
                          <span className="text-[#1C1917]">{ev.detail}</span>
                        </div>
                      </div>
                    ))
                  )}
                </div>
              </div>
            </div>
          )}

          {/* ── 4. CURRICULUM INSIGHTS ─────────────────────────────────────── */}
          {tab === 'curriculum' && (
            <div className="rounded-xl border border-[#E6E1D6] bg-white p-5">
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="text-sm font-bold text-[#1C1917]">
                    Semester I Subject Mastery, Videos & MCQ Accuracy Heatmap
                  </h3>
                  <p className="mt-0.5 text-xs text-[#78716C]">
                    Across all {SUBJECT_LIST.length} subjects and {TOPIC_VIDEOS.length} curated Focus Lectures.
                  </p>
                </div>
                <BookOpen className="h-4 w-4 text-[#2D4F38]" />
              </div>

              <div className="mt-4 grid grid-cols-1 gap-3 md:grid-cols-2">
                {SUBJECT_LIST.map((sub) => {
                  const rows = students
                    .map((s) => s.subjectBreakdown?.find((b) => b.subjectId === sub.id))
                    .filter(Boolean);
                  const topicPct = rows.length
                    ? Math.round(
                        rows.reduce(
                          (a, r) => a + (r!.topicsDone / Math.max(1, r!.topicsTotal)) * 100,
                          0,
                        ) / rows.length,
                      )
                    : 0;
                  const vidPct = rows.length
                    ? Math.round(
                        rows.reduce(
                          (a, r) =>
                            a +
                            (r!.videosTotal > 0 ? (r!.videosCompleted / r!.videosTotal) * 100 : 0),
                          0,
                        ) / rows.length,
                      )
                    : 0;
                  const mcqAcc = rows.length
                    ? Math.round(rows.reduce((a, r) => a + r!.mcqAccuracyPct, 0) / rows.length)
                    : 0;
                  return (
                    <div
                      key={sub.id}
                      className="rounded-xl border border-[#EFECE4] bg-[#FAF8F4] p-4 text-xs"
                    >
                      <div className="flex items-center justify-between">
                        <div>
                          <span className="font-mono font-bold text-[#2D4F38]">
                            {sub.courseCode}
                          </span>{' '}
                          <span className="font-bold text-[#1C1917]">{sub.shortName}</span>
                        </div>
                        <span className="font-mono font-bold text-[#9A6B16]">
                          MCQ {mcqAcc}%
                        </span>
                      </div>
                      <div className="mt-2.5 space-y-1.5">
                        <div className="flex justify-between text-[11px] text-[#57534E]">
                          <span>Syllabus Mastery</span>
                          <span className="font-mono">{topicPct}%</span>
                        </div>
                        <div className="h-1.5 overflow-hidden rounded-full bg-[#E6E1D6]">
                          <div
                            className="h-full rounded-full bg-[#2D4F38]"
                            style={{ width: `${topicPct}%` }}
                          />
                        </div>
                        {sub.isGraded && (
                          <>
                            <div className="flex justify-between text-[11px] text-[#57534E]">
                              <span>Focus Lectures Watched</span>
                              <span className="font-mono">{vidPct}%</span>
                            </div>
                            <div className="h-1.5 overflow-hidden rounded-full bg-[#E6E1D6]">
                              <div
                                className="h-full rounded-full bg-[#1E3A4C]"
                                style={{ width: `${vidPct}%` }}
                              />
                            </div>
                          </>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {/* ── 5. ACCESS CONTROL & EXPORT ─────────────────────────────────── */}
          {tab === 'access' && (
            <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
              <form
                onSubmit={(e) => void handleSaveGrant(e)}
                className="space-y-4 rounded-xl border border-[#E6E1D6] bg-white p-5 lg:col-span-5"
              >
                <div className="flex items-center gap-2">
                  <UserPlus className="h-4 w-4 text-[#2D4F38]" />
                  <h3 className="text-sm font-bold text-[#1C1917]">Approve Teacher / Admin Grant</h3>
                </div>
                <p className="text-xs text-[#78716C]">
                  Writes directly to Firestore <code className="font-mono">role_grants/&#123;email&#125;</code>. The user unlocks Faculty Desk on their next sign-in.
                </p>

                <div>
                  <label className="text-[11px] font-semibold uppercase text-[#57534E]">Email</label>
                  <input
                    type="email"
                    required
                    value={grantEmail}
                    onChange={(e) => setGrantEmail(e.target.value)}
                    placeholder="professor@garwarecollege.edu.in"
                    className="mt-1 w-full rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-3 py-2 text-xs"
                  />
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="text-[11px] font-semibold uppercase text-[#57534E]">
                      Display Name
                    </label>
                    <input
                      required
                      value={grantName}
                      onChange={(e) => setGrantName(e.target.value)}
                      placeholder="Prof. A. Kulkarni"
                      className="mt-1 w-full rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-3 py-2 text-xs"
                    />
                  </div>
                  <div>
                    <label className="text-[11px] font-semibold uppercase text-[#57534E]">Role</label>
                    <select
                      value={grantRole}
                      onChange={(e) => setGrantRole(e.target.value as UserRole)}
                      className="mt-1 w-full rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-2.5 py-2 text-xs"
                    >
                      <option value="teacher">Teacher (Faculty Desk)</option>
                      <option value="admin">Admin (Founder Pulse)</option>
                    </select>
                  </div>
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="text-[11px] font-semibold uppercase text-[#57534E]">
                      Department
                    </label>
                    <input
                      value={grantDept}
                      onChange={(e) => setGrantDept(e.target.value)}
                      className="mt-1 w-full rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-3 py-2 text-xs"
                    />
                  </div>
                  <div>
                    <label className="text-[11px] font-semibold uppercase text-[#57534E]">
                      Subjects (CSV or ALL)
                    </label>
                    <input
                      value={grantSubjects}
                      onChange={(e) => setGrantSubjects(e.target.value)}
                      className="mt-1 w-full rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-3 py-2 font-mono text-xs"
                    />
                  </div>
                </div>

                {grantToast && (
                  <div className="flex items-center gap-1.5 rounded-lg bg-[#EBF2ED] px-3 py-2 text-xs font-semibold text-[#2D4F38]">
                    <CheckCircle2 className="h-3.5 w-3.5" /> {grantToast}
                  </div>
                )}

                <button
                  type="submit"
                  disabled={grantSaving}
                  className="w-full rounded-lg bg-[#2D4F38] px-4 py-2.5 text-xs font-semibold text-white hover:bg-[#223D2B] disabled:opacity-50"
                >
                  {grantSaving ? 'Saving Grant...' : 'Approve & Activate Access'}
                </button>

                <div className="border-t border-[#EFECE4] pt-4">
                  <div className="text-[11px] font-semibold uppercase text-[#57534E]">
                    Full Dataset Export
                  </div>
                  <div className="mt-2 flex gap-2">
                    <button
                      type="button"
                      onClick={handleExportCsv}
                      className="flex-1 rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] py-2 text-xs font-semibold hover:bg-[#EFECE4]"
                    >
                      Export Students CSV
                    </button>
                    <button
                      type="button"
                      onClick={handleExportJson}
                      className="flex-1 rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] py-2 text-xs font-semibold hover:bg-[#EFECE4]"
                    >
                      Export Full JSON
                    </button>
                  </div>
                </div>
              </form>

              <div className="space-y-4 lg:col-span-7">
                <div className="rounded-xl border border-[#E6E1D6] bg-white p-5">
                  <h3 className="text-sm font-bold text-[#1C1917]">
                    Active Role Grants ({roleGrants.length})
                  </h3>
                  <div className="mt-3 space-y-2.5">
                    {roleGrants.map((g) => (
                      <div
                        key={g.email}
                        className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-[#EFECE4] bg-[#FAF8F4] p-3 text-xs"
                      >
                        <div>
                          <div className="font-bold text-[#1C1917]">
                            {g.displayName}{' '}
                            <span className="ml-1 rounded bg-[#1E3A4C] px-1.5 py-0.5 text-[9px] uppercase text-white">
                              {g.role}
                            </span>
                            {!g.active && (
                              <span className="ml-1 rounded bg-[#FAEDE7] px-1.5 py-0.5 text-[9px] uppercase text-[#9A3412]">
                                Paused
                              </span>
                            )}
                          </div>
                          <div className="text-[11px] text-[#78716C]">
                            {g.email} • {g.department} • Scope: {g.assignedSubjects.join(', ')}
                          </div>
                        </div>
                        <div className="flex items-center gap-1.5">
                          <button
                            onClick={() => void handleToggleGrantActive(g)}
                            disabled={g.email === authUser.email.toLowerCase()}
                            className="inline-flex items-center gap-1 rounded-md border border-[#E6E1D6] bg-white px-2.5 py-1 text-[11px] font-semibold hover:bg-[#EFECE4] disabled:opacity-40"
                          >
                            {g.active ? (
                              <>
                                <PauseCircle className="h-3.5 w-3.5" /> Pause
                              </>
                            ) : (
                              <>
                                <PlayCircle className="h-3.5 w-3.5" /> Resume
                              </>
                            )}
                          </button>
                          <button
                            onClick={() => void handleRevokeGrant(g.email)}
                            disabled={g.email === authUser.email.toLowerCase()}
                            className="rounded-md border border-[#F0CFC0] bg-[#FAEDE7] p-1.5 text-[#9A3412] hover:bg-[#F5DDD2] disabled:opacity-40"
                            title="Revoke grant"
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Moderate Class Notices */}
                <div className="rounded-xl border border-[#E6E1D6] bg-white p-5">
                  <div className="flex items-center gap-2">
                    <AlertTriangle className="h-4 w-4 text-[#9A6B16]" />
                    <h3 className="text-sm font-bold text-[#1C1917]">
                      Class Notice Moderation ({notices.length})
                    </h3>
                  </div>
                  <div className="mt-3 space-y-2">
                    {notices.length === 0 ? (
                      <p className="text-xs text-[#78716C]">No active class notices.</p>
                    ) : (
                      notices.map((n) => (
                        <div
                          key={n.id}
                          className="flex items-center justify-between gap-2 rounded-lg border border-[#EFECE4] bg-[#FAF8F4] px-3 py-2 text-xs"
                        >
                          <div className="min-w-0">
                            <div className="truncate font-semibold text-[#1C1917]">{n.title}</div>
                            <div className="text-[10px] text-[#78716C]">
                              {n.category.toUpperCase()} • {n.targetBatch} • by {n.authorName}
                            </div>
                          </div>
                          <button
                            onClick={async () => {
                              const db = getAdminFirestore();
                              if (!db) return;
                              await deleteClassNotice(db, n.id);
                              await loadAllAnalytics();
                            }}
                            className="rounded p-1 text-[#9A3412] hover:bg-[#FAEDE7]"
                            title="Remove notice"
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                          </button>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              </div>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
