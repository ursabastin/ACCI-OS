import { useState } from 'react';
import {
  CheckCircle2,
  Cloud,
  FolderPlus,
  LogOut,
  Mail,
  RefreshCw,
  ShieldCheck,
  UserCheck,
} from 'lucide-react';
import type { AppDatabaseSnapshot, CloudAuthUser, SemesterPack } from '@bca/core';
import type { DeviceMeta } from '../store/useAppStore';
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
  cloudReady: boolean;
  onSignIn: (email: string, password: string) => Promise<boolean>;
  onSignUp: (email: string, password: string, displayName: string, batch: string) => Promise<boolean>;
  onSendReset: (email: string) => Promise<boolean>;
  onSignOut: () => Promise<void>;
  onSyncNow: () => void;
  onImportPack: (pack: SemesterPack) => void;
}

const BATCHES = ['B1', 'B2', 'B3', 'B4', 'B5', 'B6'];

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
  cloudReady,
  onSignIn,
  onSignUp,
  onSendReset,
  onSignOut,
  onSyncNow,
  onImportPack,
}: Props) {
  const [authMode, setAuthMode] = useState<'signin' | 'signup'>('signin');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [displayName, setDisplayName] = useState('');
  const [batch, setBatch] = useState(meta.selectedBatch || 'B1');
  const [resetSent, setResetSent] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setResetSent(false);
    if (!email.trim() || !password) return;
    if (authMode === 'signin') {
      await onSignIn(email, password);
    } else {
      await onSignUp(email, password, displayName, batch);
    }
  };

  const handleReset = async () => {
    if (!email.trim()) return;
    const ok = await onSendReset(email);
    if (ok) setResetSent(true);
  };

  return (
    <div className="space-y-6">
      {/* Row 1: Symmetrical 2-Column Account & Cloud Sync Status */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2 items-stretch">
        {/* Left Card: Clean Email Sign-In / Signed-In Account */}
        <SurfaceCard className="flex flex-col justify-between">
          <div>
            <SectionHeader
              title={authUser ? 'Connected Student Account' : 'Sign In to Cloud Sync'}
              subtitle={
                authUser
                  ? 'Your Windows PC and Android phone sync automatically through your private account'
                  : 'Use the same email on Windows & Android to keep notes, photos, marks, and mocks in sync'
              }
              right={
                <StatusBadge tone={authUser ? 'moss' : isOnline ? 'neutral' : 'ochre'}>
                  <Cloud className="h-3 w-3" />{' '}
                  {authUser ? 'Connected' : isOnline ? 'Offline Ready' : 'Offline'}
                </StatusBadge>
              }
            />

            {authUser ? (
              <div className="mt-5 space-y-4">
                <div className="flex items-center gap-3.5 rounded-xl border border-[#C7DBC9] bg-[#EBF2ED]/60 p-4">
                  <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl border border-[#C7DBC9] bg-white p-2">
                    <img
                      src="./brand-logo.png"
                      alt="Account"
                      className="h-full w-full object-contain"
                    />
                  </div>
                  <div className="min-w-0 flex-1">
                    <div className="truncate text-sm font-bold text-[#1C1917]">
                      {authUser.displayName}
                    </div>
                    <div className="truncate text-xs text-[#57534E]">{authUser.email}</div>
                  </div>
                  <StatusBadge tone="moss">
                    <UserCheck className="h-3 w-3" /> Batch {meta.selectedBatch}
                  </StatusBadge>
                </div>

                <div className="grid grid-cols-2 gap-3 tabular-nums">
                  <div className="rounded-xl border border-[#E6E1D6] bg-[#FAF8F4] p-3.5">
                    <div className="text-[10px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                      Queued Locally
                    </div>
                    <div className="mt-1 text-sm font-bold text-[#1C1917]">
                      {pendingRows} edits • {pendingPhotos} photos
                    </div>
                  </div>
                  <div className="rounded-xl border border-[#E6E1D6] bg-[#FAF8F4] p-3.5">
                    <div className="text-[10px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                      Last Cloud Sync
                    </div>
                    <div className="mt-1 text-sm font-bold text-[#1C1917]">
                      {meta.lastCloudSyncAt
                        ? new Date(meta.lastCloudSyncAt).toLocaleTimeString([], {
                            hour: '2-digit',
                            minute: '2-digit',
                          })
                        : 'Pending'}
                    </div>
                  </div>
                </div>
              </div>
            ) : (
              <form onSubmit={(e) => void handleSubmit(e)} className="mt-5 space-y-3.5">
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
                  <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
                    <div className="sm:col-span-2">
                      <label className="mb-1 block text-[10px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                        Full Name
                      </label>
                      <input
                        required
                        placeholder="Your name"
                        value={displayName}
                        onChange={(e) => setDisplayName(e.target.value)}
                        className="w-full rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-3 py-2 text-xs text-[#1C1917] focus:border-[#2D4F38] focus:bg-white focus:outline-none"
                      />
                    </div>
                    <div>
                      <label className="mb-1 block text-[10px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                        Batch
                      </label>
                      <select
                        value={batch}
                        onChange={(e) => setBatch(e.target.value)}
                        className="w-full rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-2.5 py-2 text-xs font-medium text-[#1C1917] focus:border-[#2D4F38] focus:bg-white focus:outline-none"
                      >
                        {BATCHES.map((b) => (
                          <option key={b} value={b}>
                            Batch {b}
                          </option>
                        ))}
                      </select>
                    </div>
                  </div>
                )}

                <div>
                  <label className="mb-1 block text-[10px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                    Email Address
                  </label>
                  <input
                    type="email"
                    required
                    placeholder="student@email.com"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    className="w-full rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-3 py-2 text-xs text-[#1C1917] focus:border-[#2D4F38] focus:bg-white focus:outline-none"
                  />
                </div>

                <div>
                  <div className="mb-1 flex items-center justify-between">
                    <label className="text-[10px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                      Password
                    </label>
                    {authMode === 'signin' && (
                      <button
                        type="button"
                        onClick={() => void handleReset()}
                        className="text-[11px] font-medium text-[#2D4F38] hover:underline"
                      >
                        Forgot password?
                      </button>
                    )}
                  </div>
                  <input
                    type="password"
                    required
                    minLength={6}
                    placeholder="Minimum 6 characters"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    className="w-full rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-3 py-2 text-xs text-[#1C1917] focus:border-[#2D4F38] focus:bg-white focus:outline-none"
                  />
                </div>

                {authError && (
                  <div className="rounded-lg border border-[#F0CECC] bg-[#FBECEB] px-3 py-2 text-xs text-[#8C2D28]">
                    {authError}
                  </div>
                )}

                {resetSent && (
                  <div className="rounded-lg border border-[#C7DBC9] bg-[#EBF2ED] px-3 py-2 text-xs text-[#223D2B]">
                    Password reset link sent to {email}. Check your inbox.
                  </div>
                )}

                {!cloudReady && (
                  <div className="rounded-lg border border-[#ECD6A3] bg-[#FBF4E4] px-3 py-2 text-xs text-[#7A5310]">
                    Cloud account backend is currently in offline-only preview mode until connected to Firebase.
                  </div>
                )}

                <button
                  type="submit"
                  disabled={authBusy || !cloudReady}
                  className="inline-flex w-full items-center justify-center gap-2 rounded-lg bg-[#2D4F38] py-2.5 text-xs font-semibold text-white transition hover:bg-[#223D2B] disabled:opacity-50"
                >
                  <Mail className="h-3.5 w-3.5" />
                  {authBusy
                    ? 'Please wait...'
                    : authMode === 'signin'
                      ? 'Sign In with Email'
                      : 'Create Free Student Account'}
                </button>
              </form>
            )}
          </div>

          {authUser && (
            <div className="mt-5 flex gap-2.5">
              <button
                disabled={isSyncing}
                onClick={onSyncNow}
                className="inline-flex flex-1 items-center justify-center gap-2 rounded-lg bg-[#2D4F38] py-2.5 text-xs font-semibold text-white transition hover:bg-[#223D2B] disabled:opacity-50"
              >
                <RefreshCw className={`h-3.5 w-3.5 ${isSyncing ? 'animate-spin' : ''}`} />
                {isSyncing ? 'Syncing...' : 'Sync Now'}
              </button>
              <button
                onClick={() => void onSignOut()}
                className="inline-flex items-center justify-center gap-1.5 rounded-lg border border-[#E6E1D6] bg-white px-4 py-2.5 text-xs font-semibold text-[#57534E] hover:bg-[#FAF8F4] hover:text-[#1C1917]"
              >
                <LogOut className="h-3.5 w-3.5" /> Sign Out
              </button>
            </div>
          )}
        </SurfaceCard>

        {/* Right Card: Private Cloud Sync & Offline Safety Guarantees */}
        <SurfaceCard className="flex flex-col justify-between">
          <div>
            <SectionHeader
              title="How Automatic Cross-Device Sync Works"
              subtitle="Offline-first design — works in class without internet, syncs whenever online"
              right={
                <StatusBadge tone="moss">
                  <ShieldCheck className="h-3 w-3" /> Private
                </StatusBadge>
              }
            />

            <div className="mt-4 space-y-2.5">
              {[
                {
                  title: 'Instant Offline Capture',
                  desc: 'Create notes, attach whiteboard/lab photos, log Wednesday P.T., and take 4-option mock tests completely offline.',
                },
                {
                  title: 'Automatic Cross-Location Sync',
                  desc: 'Open the app hours later on your phone or Windows PC — edits and compressed photos upload and download automatically.',
                },
                {
                  title: 'Zero Data Loss Protection',
                  desc: 'If the same note is edited offline on both devices, both versions are preserved safely with a Conflict Copy.',
                },
                {
                  title: 'Strict Private Account Lock',
                  desc: 'Your marks, SGPA, attendance, and personal photos are strictly private to your own signed-in email account.',
                },
              ].map((item) => (
                <div
                  key={item.title}
                  className="flex items-start gap-2.5 rounded-xl border border-[#EFECE4] bg-[#FAF8F4] px-3.5 py-2.5"
                >
                  <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-[#2D4F38]" />
                  <div>
                    <div className="text-xs font-bold text-[#1C1917]">{item.title}</div>
                    <p className="mt-0.5 text-[11px] leading-relaxed text-[#57534E]">{item.desc}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="mt-4 flex items-center justify-between border-t border-[#EFECE4] pt-3 text-xs text-[#78716C] tabular-nums">
            <span>Status: {isOnline ? 'Online' : 'Offline Mode'}</span>
            <span>
              {pendingRows === 0 && pendingPhotos === 0
                ? 'All local changes saved'
                : `${pendingRows} edits • ${pendingPhotos} photos waiting`}
            </span>
          </div>
        </SurfaceCard>
      </div>

      {/* Row 2: 3-Year BCA (Science) Pluggable Semester Packs (Sem 1–6 Only) */}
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
                    : 'border-[#EFECE4] bg-[#FAF8F4]'
                }`}
              >
                <div
                  className={`text-xs font-bold ${
                    installed ? 'text-[#223D2B]' : 'text-[#57534E]'
                  }`}
                >
                  Semester {semNum}
                </div>
                <div className="mt-1 font-mono text-[10px] text-[#78716C]">
                  {installed ? `Active • ${installed.packVersion}` : 'Ready to Import'}
                </div>
              </div>
            );
          })}
        </div>
      </SurfaceCard>

      {/* Row 3: Sync Activity Log */}
      <SurfaceCard>
        <SectionHeader
          title="Sync Activity Log"
          subtitle="Most recent cloud sync updates for this device"
        />
        <div className="mt-3 space-y-2">
          {meta.syncLogs.length === 0 ? (
            <p className="text-xs text-[#78716C]">
              All study edits and offline photos are safely saved on this PC.
            </p>
          ) : (
            meta.syncLogs.slice(0, 8).map((log, i) => (
              <div
                key={i}
                className="flex items-center justify-between gap-3 rounded-lg border border-[#EFECE4] bg-[#FAF8F4] px-3.5 py-2 text-xs"
              >
                <span className={log.ok ? 'text-[#292524]' : 'text-[#8C2D28]'}>{log.text}</span>
                <span className="shrink-0 font-mono text-[10px] text-[#8A8279] tabular-nums">
                  {new Date(log.ts).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                </span>
              </div>
            ))
          )}
        </div>
      </SurfaceCard>
    </div>
  );
}
