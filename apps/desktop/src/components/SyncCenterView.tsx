import { useEffect, useState } from 'react';
import {
  Award,
  CheckCircle2,
  Cloud,
  Download,
  Dumbbell,
  FlaskConical,
  FolderPlus,
  KeyRound,
  LogOut,
  Mail,
  RefreshCw,
  Save,
  ShieldCheck,
  Target,
  UserCheck,
  Zap,
} from 'lucide-react';
import {
  computePtAttendanceStats,
  computeSemesterSgpa,
  type AppDatabaseSnapshot,
  type CloudAuthUser,
  type SemesterPack,
} from '@bca/core';
import type { AvatarTone, DeviceMeta } from '../store/useAppStore';
import { SectionHeader, SegmentedControl, StatusBadge, SurfaceCard } from './ui/Primitives';

interface Props {
  db: AppDatabaseSnapshot;
  meta: DeviceMeta;
  isOnline: boolean;
  isSyncing: boolean;
  pendingRows: number;
  pendingPhotos: number;
  authUser: CloudAuthUser | null;
  authBusy: boolean;
  authError: string | null;
  profileSaving: boolean;
  cloudReady: boolean;
  onSignIn: (email: string, password: string) => Promise<boolean>;
  onSignUp: (email: string, password: string, displayName: string, batch: string) => Promise<boolean>;
  onSendReset: (email: string) => Promise<boolean>;
  onSignOut: () => Promise<void>;
  onSyncNow: () => void;
  onImportPack: (pack: SemesterPack) => void;
  onUpdateProfile: (patch: {
    displayName?: string;
    batch?: string;
    division?: string;
    rollNo?: string;
    targetSgpa?: number;
    avatarTone?: AvatarTone;
    defaultPaperMode?: 'cream' | 'sepia';
    showLaunchSplash?: boolean;
  }) => Promise<boolean>;
}

const BATCHES = ['B1', 'B2', 'B3', 'B4', 'B5', 'B6'];
const TARGET_SGPAS = [8.0, 8.5, 9.0, 9.5, 10.0];
const AVATAR_TONES: Array<{ id: AvatarTone; label: string; bg: string; ring: string }> = [
  { id: 'moss', label: 'Forest Moss', bg: 'bg-[#2D4F38]', ring: 'ring-[#2D4F38]' },
  { id: 'clay', label: 'Terracotta', bg: 'bg-[#B2542D]', ring: 'ring-[#B2542D]' },
  { id: 'ochre', label: 'Warm Ochre', bg: 'bg-[#9A6B16]', ring: 'ring-[#9A6B16]' },
  { id: 'slate', label: 'Deep Slate', bg: 'bg-[#365369]', ring: 'ring-[#365369]' },
];

function getInitials(name: string): string {
  const parts = name.trim().split(/\s+/).filter(Boolean);
  if (parts.length === 0) return 'ST';
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
  return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
}

export function SyncCenterView({
  db,
  meta,
  isOnline,
  isSyncing,
  pendingRows,
  pendingPhotos,
  authUser,
  authBusy,
  authError,
  profileSaving,
  cloudReady,
  onSignIn,
  onSignUp,
  onSendReset,
  onSignOut,
  onSyncNow,
  onImportPack,
  onUpdateProfile,
}: Props) {
  const [authMode, setAuthMode] = useState<'signin' | 'signup'>('signin');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [displayNameInput, setDisplayNameInput] = useState('');
  const [signupBatch, setSignupBatch] = useState(meta.selectedBatch || 'B1');
  const [resetSent, setResetSent] = useState(false);

  // Editable Profile State
  const [editName, setEditName] = useState(authUser?.displayName || 'BCA Student');
  const [editBatch, setEditBatch] = useState(meta.selectedBatch || 'B1');
  const [editDivision, setEditDivision] = useState(meta.division || 'Div A');
  const [editRollNo, setEditRollNo] = useState(meta.rollNo || '');
  const [editTargetSgpa, setEditTargetSgpa] = useState(meta.targetSgpa || 9.0);
  const [editAvatarTone, setEditAvatarTone] = useState<AvatarTone>(meta.avatarTone || 'moss');
  const [editPaperMode, setEditPaperMode] = useState<'cream' | 'sepia'>(
    meta.defaultPaperMode || 'cream',
  );
  const [editShowSplash, setEditShowSplash] = useState<boolean>(meta.showLaunchSplash !== false);
  const [savedToast, setSavedToast] = useState(false);
  const [pwdResetStatus, setPwdResetStatus] = useState<string | null>(null);

  useEffect(() => {
    if (authUser?.displayName) setEditName(authUser.displayName);
  }, [authUser?.displayName]);

  useEffect(() => {
    setEditBatch(meta.selectedBatch || 'B1');
    setEditDivision(meta.division || 'Div A');
    setEditRollNo(meta.rollNo || '');
    setEditTargetSgpa(meta.targetSgpa || 9.0);
    setEditAvatarTone(meta.avatarTone || 'moss');
    setEditPaperMode(meta.defaultPaperMode || 'cream');
    setEditShowSplash(meta.showLaunchSplash !== false);
  }, [meta]);

  // Live Academic Snapshot Metrics
  const sppu = computeSemesterSgpa(db.subjects, db.assessments, db.labAssignments, 'SPPU_80_O');
  const signedLabs = db.labAssignments.filter((l) => l.signedStatus === 'signed').length;
  const totalMcqSolved = db.mcqQuestions.reduce((s, q) => s + q.timesSeen, 0);
  const totalMcqCorrect = db.mcqQuestions.reduce((s, q) => s + q.timesCorrect, 0);
  const mcqAccuracy = totalMcqSolved ? Math.round((totalMcqCorrect / totalMcqSolved) * 100) : 0;
  const ptLogs = db.attendanceLogs.filter(
    (l) => !l.deletedAt && l.subjectId === 'sub-pt' && l.status !== 'cancelled' && l.status !== 'holiday',
  );
  const ptStats = computePtAttendanceStats(
    ptLogs.filter((l) => l.status === 'present').length,
    ptLogs.filter((l) => l.status === 'absent').length,
  );

  const toneObj = AVATAR_TONES.find((t) => t.id === editAvatarTone) ?? AVATAR_TONES[0];

  const handleAuthSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setResetSent(false);
    if (!email.trim() || !password) return;
    if (authMode === 'signin') {
      await onSignIn(email, password);
    } else {
      await onSignUp(email, password, displayNameInput, signupBatch);
    }
  };

  const handleSaveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavedToast(false);
    const ok = await onUpdateProfile({
      displayName: editName.trim() || authUser?.displayName || 'BCA Student',
      batch: editBatch,
      division: editDivision.trim() || 'Div A',
      rollNo: editRollNo.trim(),
      targetSgpa: editTargetSgpa,
      avatarTone: editAvatarTone,
      defaultPaperMode: editPaperMode,
      showLaunchSplash: editShowSplash,
    });
    if (ok) {
      setSavedToast(true);
      window.setTimeout(() => setSavedToast(false), 3000);
    }
  };

  const handleProfilePasswordReset = async () => {
    const targetEmail = authUser?.email || email.trim();
    if (!targetEmail) return;
    setPwdResetStatus(null);
    const ok = await onSendReset(targetEmail);
    setPwdResetStatus(
      ok
        ? `Reset link sent to ${targetEmail}.`
        : 'Could not send reset email right now.',
    );
  };

  const handleExportBackup = () => {
    const payload = {
      exportedAt: new Date().toISOString(),
      app: 'ACCI OS v1.4.0',
      profile: {
        displayName: authUser?.displayName ?? editName,
        email: authUser?.email ?? null,
        batch: meta.selectedBatch,
        division: meta.division,
        rollNo: meta.rollNo,
        targetSgpa: meta.targetSgpa,
      },
      snapshot: db,
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `acci-os-backup-${new Date().toISOString().slice(0, 10)}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      {/* Row 1: Student Profile Hero + Live Academic Snapshot */}
      <SurfaceCard>
        <div className="flex flex-col justify-between gap-5 lg:flex-row lg:items-center">
          <div className="flex items-center gap-4">
            <div
              className={`flex h-16 w-16 shrink-0 items-center justify-center rounded-2xl text-xl font-extrabold tracking-tight text-white shadow-sm ${toneObj.bg}`}
            >
              {getInitials(authUser?.displayName || editName)}
            </div>
            <div className="min-w-0">
              <div className="flex flex-wrap items-center gap-2">
                <h2 className="truncate text-lg font-bold tracking-tight text-[#1C1917]">
                  {authUser?.displayName || editName}
                </h2>
                <StatusBadge tone="moss">
                  <UserCheck className="h-3 w-3" /> {meta.division || 'Div A'} • Batch{' '}
                  {meta.selectedBatch}
                </StatusBadge>
                {meta.rollNo && <StatusBadge tone="neutral">Roll #{meta.rollNo}</StatusBadge>}
              </div>
              <p className="mt-0.5 truncate text-xs text-[#57534E]">
                {authUser ? authUser.email : 'Offline Preview Profile'} • MES Abasaheb Garware College (FY BCA Science)
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <StatusBadge tone={isOnline ? 'moss' : 'ochre'}>
              <Cloud className="h-3 w-3" /> {isOnline ? 'Cloud Sync Active' : 'Offline Mode'}
            </StatusBadge>
            <button
              disabled={isSyncing}
              onClick={onSyncNow}
              className="inline-flex items-center gap-1.5 rounded-lg bg-[#2D4F38] px-3.5 py-2 text-xs font-semibold text-white transition hover:bg-[#223D2B] disabled:opacity-50"
            >
              <RefreshCw className={`h-3.5 w-3.5 ${isSyncing ? 'animate-spin' : ''}`} />
              {isSyncing ? 'Syncing...' : 'Sync Now'}
            </button>
            <button
              onClick={handleExportBackup}
              className="inline-flex items-center gap-1.5 rounded-lg border border-[#E6E1D6] bg-white px-3 py-2 text-xs font-semibold text-[#1C1917] transition hover:bg-[#FAF8F4]"
            >
              <Download className="h-3.5 w-3.5 text-[#2D4F38]" /> Export Backup
            </button>
            {authUser && (
              <button
                onClick={() => void onSignOut()}
                className="inline-flex items-center gap-1.5 rounded-lg border border-[#F0CECC] bg-[#FBECEB]/60 px-3 py-2 text-xs font-semibold text-[#8C2D28] transition hover:bg-[#FBECEB]"
              >
                <LogOut className="h-3.5 w-3.5" /> Sign Out
              </button>
            )}
          </div>
        </div>

        {/* 4-Stat Academic Snapshot Strip */}
        <div className="mt-5 grid grid-cols-2 gap-3 border-t border-[#EFECE4] pt-5 lg:grid-cols-4 tabular-nums">
          <div className="rounded-xl border border-[#E6E1D6] bg-[#FAF8F4] p-3.5">
            <div className="flex items-center justify-between text-[11px] font-semibold uppercase tracking-[0.05em] text-[#78716C]">
              <span>Projected SGPA</span>
              <Award className="h-3.5 w-3.5 text-[#9A6B16]" />
            </div>
            <div className="mt-1.5 text-lg font-extrabold text-[#1C1917]">
              {sppu.sgpa.toFixed(2)}{' '}
              <span className="text-xs font-semibold text-[#78716C]">
                / {meta.targetSgpa.toFixed(1)} goal
              </span>
            </div>
          </div>

          <div className="rounded-xl border border-[#E6E1D6] bg-[#FAF8F4] p-3.5">
            <div className="flex items-center justify-between text-[11px] font-semibold uppercase tracking-[0.05em] text-[#78716C]">
              <span>4-Option Practice</span>
              <Zap className="h-3.5 w-3.5 text-[#B2542D]" />
            </div>
            <div className="mt-1.5 text-lg font-extrabold text-[#1C1917]">
              {totalMcqSolved}{' '}
              <span className="text-xs font-semibold text-[#78716C]">
                solved ({mcqAccuracy}%)
              </span>
            </div>
          </div>

          <div className="rounded-xl border border-[#E6E1D6] bg-[#FAF8F4] p-3.5">
            <div className="flex items-center justify-between text-[11px] font-semibold uppercase tracking-[0.05em] text-[#78716C]">
              <span>Signed Labs</span>
              <FlaskConical className="h-3.5 w-3.5 text-[#365369]" />
            </div>
            <div className="mt-1.5 text-lg font-extrabold text-[#1C1917]">
              {signedLabs}{' '}
              <span className="text-xs font-semibold text-[#78716C]">
                / {db.labAssignments.length} labs
              </span>
            </div>
          </div>

          <div className="rounded-xl border border-[#E6E1D6] bg-[#FAF8F4] p-3.5">
            <div className="flex items-center justify-between text-[11px] font-semibold uppercase tracking-[0.05em] text-[#78716C]">
              <span>P.E. Attendance</span>
              <Dumbbell className="h-3.5 w-3.5 text-[#2D4F38]" />
            </div>
            <div className="mt-1.5 text-lg font-extrabold text-[#1C1917]">
              {ptStats.attended} / {ptStats.totalBase}{' '}
              <span className="text-xs font-semibold text-[#78716C]">
                ({ptStats.baselineMet ? 'Qualified' : `${ptStats.remainingToBaseline} to go`})
              </span>
            </div>
          </div>
        </div>
      </SurfaceCard>

      {/* Row 2: Symmetrical 2-Column Edit Profile & Cloud Security */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-12 items-stretch">
        {/* Left 7 Cols: Edit Student Profile & Study Preferences */}
        <SurfaceCard className="lg:col-span-7">
          <SectionHeader
            title="Student Profile & Study Preferences"
            subtitle="Display Name & Practical Batch sync to Firestore so Windows and Android always match"
            right={
              savedToast ? (
                <StatusBadge tone="moss">
                  <CheckCircle2 className="h-3 w-3" /> Saved & Synced
                </StatusBadge>
              ) : null
            }
          />

          <form onSubmit={(e) => void handleSaveProfile(e)} className="mt-5 space-y-4">
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <div>
                <label className="mb-1 block text-[10px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                  Display Name (Cloud Synced)
                </label>
                <input
                  value={editName}
                  onChange={(e) => setEditName(e.target.value)}
                  className="w-full rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-3 py-2 text-xs font-medium text-[#1C1917] focus:border-[#2D4F38] focus:bg-white focus:outline-none"
                />
              </div>
              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className="mb-1 block text-[10px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                    Division
                  </label>
                  <input
                    value={editDivision}
                    onChange={(e) => setEditDivision(e.target.value)}
                    placeholder="Div A"
                    className="w-full rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-3 py-2 text-xs font-medium text-[#1C1917] focus:border-[#2D4F38] focus:bg-white focus:outline-none"
                  />
                </div>
                <div>
                  <label className="mb-1 block text-[10px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                    Roll No
                  </label>
                  <input
                    value={editRollNo}
                    onChange={(e) => setEditRollNo(e.target.value)}
                    placeholder="Optional"
                    className="w-full rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-3 py-2 text-xs font-medium text-[#1C1917] focus:border-[#2D4F38] focus:bg-white focus:outline-none"
                  />
                </div>
              </div>
            </div>

            {/* Cloud-Synced Practical Batch Selector (Fixes B1/B2 drift) */}
            <div>
              <label className="mb-1.5 block text-[10px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                Practical Batch (Synced to Cloud Account)
              </label>
              <div className="grid grid-cols-6 gap-2">
                {BATCHES.map((b) => (
                  <button
                    key={b}
                    type="button"
                    onClick={() => setEditBatch(b)}
                    className={`rounded-lg border py-1.5 text-xs font-bold transition ${
                      editBatch === b
                        ? 'border-[#2D4F38] bg-[#2D4F38] text-white'
                        : 'border-[#E6E1D6] bg-[#FAF8F4] text-[#57534E] hover:bg-[#EFECE4]'
                    }`}
                  >
                    {b}
                  </button>
                ))}
              </div>
            </div>

            {/* Target SGPA & Avatar Accent */}
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div>
                <label className="mb-1.5 flex items-center gap-1 text-[10px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                  <Target className="h-3 w-3" /> Semester Target SGPA
                </label>
                <div className="flex flex-wrap gap-1.5">
                  {TARGET_SGPAS.map((g) => (
                    <button
                      key={g}
                      type="button"
                      onClick={() => setEditTargetSgpa(g)}
                      className={`rounded-md border px-2.5 py-1 font-mono text-xs font-bold transition ${
                        editTargetSgpa === g
                          ? 'border-[#9A6B16] bg-[#FBF4E4] text-[#854D0E]'
                          : 'border-[#E6E1D6] bg-[#FAF8F4] text-[#57534E] hover:bg-[#EFECE4]'
                      }`}
                    >
                      {g.toFixed(1)}
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <label className="mb-1.5 block text-[10px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                  Profile Avatar Color
                </label>
                <div className="flex items-center gap-2">
                  {AVATAR_TONES.map((t) => (
                    <button
                      key={t.id}
                      type="button"
                      title={t.label}
                      onClick={() => setEditAvatarTone(t.id)}
                      className={`h-7 w-7 rounded-full ${t.bg} transition ${
                        editAvatarTone === t.id ? `ring-2 ring-offset-2 ${t.ring}` : 'opacity-70 hover:opacity-100'
                      }`}
                    />
                  ))}
                </div>
              </div>
            </div>

            {/* Study Reader & Launch Preferences */}
            <div className="grid grid-cols-1 gap-3 rounded-xl border border-[#EFECE4] bg-[#FAF8F4] p-3.5 sm:grid-cols-2">
              <div>
                <div className="text-[11px] font-bold text-[#1C1917]">Default Notes Paper Tone</div>
                <div className="mt-2">
                  <SegmentedControl
                    value={editPaperMode}
                    onChange={setEditPaperMode}
                    options={[
                      { value: 'cream', label: 'Warm Cream' },
                      { value: 'sepia', label: 'Book Sepia' },
                    ]}
                  />
                </div>
              </div>

              <div className="flex items-center justify-between gap-3">
                <div>
                  <div className="text-[11px] font-bold text-[#1C1917]">ACCI OS Launch Animation</div>
                  <p className="text-[11px] text-[#78716C]">Show smooth logo splash on startup</p>
                </div>
                <button
                  type="button"
                  onClick={() => setEditShowSplash((v) => !v)}
                  className={`rounded-full px-3 py-1 text-xs font-bold transition ${
                    editShowSplash
                      ? 'bg-[#2D4F38] text-white'
                      : 'border border-[#E6E1D6] bg-white text-[#57534E]'
                  }`}
                >
                  {editShowSplash ? 'On' : 'Off'}
                </button>
              </div>
            </div>

            <button
              type="submit"
              disabled={profileSaving}
              className="inline-flex items-center gap-2 rounded-lg bg-[#2D4F38] px-4 py-2.5 text-xs font-semibold text-white transition hover:bg-[#223D2B] disabled:opacity-50"
            >
              <Save className="h-3.5 w-3.5" />
              {profileSaving ? 'Saving Profile...' : 'Save Profile & Sync Batch'}
            </button>
          </form>
        </SurfaceCard>

        {/* Right 5 Cols: Account Sync Health, Security & Offline Sign-In Fallback */}
        <SurfaceCard className="flex flex-col justify-between lg:col-span-5">
          <div>
            <SectionHeader
              title="Cloud Sync & Account Security"
              subtitle="Offline-first storage with private Firestore sync"
              right={
                <StatusBadge tone="moss">
                  <ShieldCheck className="h-3 w-3" /> Private
                </StatusBadge>
              }
            />

            {!authUser ? (
              <form onSubmit={(e) => void handleAuthSubmit(e)} className="mt-4 space-y-3">
                <SegmentedControl
                  value={authMode}
                  onChange={(v) => {
                    setAuthMode(v);
                    setResetSent(false);
                  }}
                  options={[
                    { value: 'signin', label: 'Sign In' },
                    { value: 'signup', label: 'Create Account' },
                  ]}
                />
                {authMode === 'signup' && (
                  <div className="grid grid-cols-3 gap-2">
                    <input
                      required
                      placeholder="Full Name"
                      value={displayNameInput}
                      onChange={(e) => setDisplayNameInput(e.target.value)}
                      className="col-span-2 rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-3 py-2 text-xs"
                    />
                    <select
                      value={signupBatch}
                      onChange={(e) => setSignupBatch(e.target.value)}
                      className="rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-2 py-2 text-xs"
                    >
                      {BATCHES.map((b) => (
                        <option key={b} value={b}>
                          Batch {b}
                        </option>
                      ))}
                    </select>
                  </div>
                )}
                <input
                  type="email"
                  required
                  placeholder="student@email.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-3 py-2 text-xs"
                />
                <input
                  type="password"
                  required
                  minLength={6}
                  placeholder="Password (min 6 chars)"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="w-full rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-3 py-2 text-xs"
                />
                {authError && (
                  <div className="rounded-lg border border-[#F0CECC] bg-[#FBECEB] px-3 py-2 text-xs text-[#8C2D28]">
                    {authError}
                  </div>
                )}
                {resetSent && (
                  <div className="rounded-lg border border-[#C7DBC9] bg-[#EBF2ED] px-3 py-2 text-xs text-[#223D2B]">
                    Reset link sent to {email}.
                  </div>
                )}
                <button
                  type="submit"
                  disabled={authBusy || !cloudReady}
                  className="inline-flex w-full items-center justify-center gap-2 rounded-lg bg-[#2D4F38] py-2 text-xs font-semibold text-white disabled:opacity-50"
                >
                  <Mail className="h-3.5 w-3.5" />
                  {authMode === 'signin' ? 'Sign In' : 'Create Account'}
                </button>
              </form>
            ) : (
              <div className="mt-4 space-y-3">
                <div className="grid grid-cols-2 gap-2.5 tabular-nums">
                  <div className="rounded-xl border border-[#E6E1D6] bg-[#FAF8F4] p-3">
                    <div className="text-[10px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                      Queued Locally
                    </div>
                    <div className="mt-1 text-xs font-bold text-[#1C1917]">
                      {pendingRows} edits • {pendingPhotos} photos
                    </div>
                  </div>
                  <div className="rounded-xl border border-[#E6E1D6] bg-[#FAF8F4] p-3">
                    <div className="text-[10px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                      Last Cloud Sync
                    </div>
                    <div className="mt-1 text-xs font-bold text-[#1C1917]">
                      {meta.lastCloudSyncAt
                        ? new Date(meta.lastCloudSyncAt).toLocaleTimeString([], {
                            hour: '2-digit',
                            minute: '2-digit',
                          })
                        : 'Pending'}
                    </div>
                  </div>
                </div>

                <div className="rounded-xl border border-[#EFECE4] bg-[#FAF8F4] p-3.5">
                  <div className="flex items-center justify-between gap-2">
                    <div>
                      <div className="text-xs font-bold text-[#1C1917]">Password Reset</div>
                      <p className="text-[11px] text-[#78716C]">
                        Email a secure reset link to {authUser.email}
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => void handleProfilePasswordReset()}
                      className="inline-flex shrink-0 items-center gap-1 rounded-lg border border-[#E6E1D6] bg-white px-2.5 py-1.5 text-xs font-semibold text-[#1C1917] hover:bg-[#EFECE4]"
                    >
                      <KeyRound className="h-3.5 w-3.5 text-[#2D4F38]" /> Send Link
                    </button>
                  </div>
                  {pwdResetStatus && (
                    <p className="mt-2 text-[11px] font-medium text-[#2D4F38]">{pwdResetStatus}</p>
                  )}
                </div>

                <div className="rounded-xl border border-[#EFECE4] bg-[#FAF8F4] p-3.5">
                  <div className="text-[10px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                    Recent Sync Activity
                  </div>
                  <div className="mt-2 max-h-28 space-y-1.5 overflow-y-auto text-[11px]">
                    {meta.syncLogs.length === 0 ? (
                      <p className="text-[#78716C]">No sync runs recorded yet.</p>
                    ) : (
                      meta.syncLogs.slice(0, 5).map((log, i) => (
                        <div key={`${log.ts}-${i}`} className="flex items-start gap-1.5">
                          <span
                            className={`mt-1 h-1.5 w-1.5 shrink-0 rounded-full ${
                              log.ok ? 'bg-[#2D4F38]' : 'bg-[#B2542D]'
                            }`}
                          />
                          <span className="text-[#57534E]">{log.text}</span>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              </div>
            )}
          </div>

          <div className="mt-4 flex items-center justify-between border-t border-[#EFECE4] pt-3 text-[11px] text-[#78716C] tabular-nums">
            <span>Device: {meta.deviceId}</span>
            <span>ACCI OS v1.4.0</span>
          </div>
        </SurfaceCard>
      </div>

      {/* Row 3: 3-Year BCA (Science) Pluggable Semester Packs (Sem 1–6 Only) */}
      <SurfaceCard>
        <SectionHeader
          title="3-Year BCA (Science) Semester Packs (Semesters 1–6)"
          subtitle="Semester 1 is active now. Import Semester 2–6 JSON packs as you progress without touching prior semesters."
          right={
            <label className="inline-flex cursor-pointer items-center gap-1.5 rounded-lg border border-[#E6E1D6] bg-white px-3 py-1.5 text-xs font-semibold text-[#1C1917] hover:border-[#2D4F38]">
              <FolderPlus className="h-3.5 w-3.5 text-[#2D4F38]" /> Import Semester Pack (.json)
              <input
                type="file"
                accept="application/json"
                className="hidden"
                onChange={(e) => {
                  const f = e.target.files?.[0];
                  if (!f) return;
                  f.text().then((txt) => {
                    try {
                      onImportPack(JSON.parse(txt) as SemesterPack);
                    } catch {
                      // invalid JSON ignored cleanly
                    }
                  });
                }}
              />
            </label>
          }
        />

        <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
          {[1, 2, 3, 4, 5, 6].map((semNum) => {
            const installed = db.semesters.find((s) => s.semesterNumber === semNum);
            return (
              <div
                key={semNum}
                className={`rounded-xl border px-3.5 py-3 text-center ${
                  installed
                    ? 'border-[#C7DBC9] bg-[#EBF2ED]'
                    : 'border-dashed border-[#DFDAD0] bg-[#FAF8F4]'
                }`}
              >
                <div className="text-xs font-bold text-[#1C1917]">Semester {semNum}</div>
                <div className="mt-1 text-[11px] text-[#57534E]">
                  {installed ? `Installed (${installed.packVersion})` : 'Ready to import'}
                </div>
              </div>
            );
          })}
        </div>
      </SurfaceCard>
    </div>
  );
}
