import { useState } from 'react';
import {
  CheckCircle2,
  Cloud,
  Lock,
  Mail,
  ShieldCheck,
  Sparkles,
  UserPlus,
} from 'lucide-react';
import { SegmentedControl, StatusBadge } from './ui/Primitives';

interface Props {
  defaultBatch: string;
  authBusy: boolean;
  authError: string | null;
  isOnline: boolean;
  onSignIn: (email: string, password: string) => Promise<boolean>;
  onSignUp: (
    email: string,
    password: string,
    displayName: string,
    batch: string,
  ) => Promise<boolean>;
  onSendReset: (email: string) => Promise<boolean>;
}

const BATCHES = ['B1', 'B2', 'B3', 'B4', 'B5', 'B6'];

export function AuthGate({
  defaultBatch,
  authBusy,
  authError,
  isOnline,
  onSignIn,
  onSignUp,
  onSendReset,
}: Props) {
  const [mode, setMode] = useState<'signup' | 'signin'>('signup');
  const [displayName, setDisplayName] = useState('');
  const [batch, setBatch] = useState(
    BATCHES.includes(defaultBatch) ? defaultBatch : 'B1',
  );
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [resetSent, setResetSent] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setResetSent(false);
    if (!email.trim() || !password) return;
    if (mode === 'signup') {
      await onSignUp(email.trim(), password, displayName.trim(), batch);
    } else {
      await onSignIn(email.trim(), password);
    }
  };

  const handleReset = async () => {
    if (!email.trim()) return;
    const ok = await onSendReset(email.trim());
    if (ok) setResetSent(true);
  };

  return (
    <div className="flex min-h-screen w-full items-center justify-center bg-[#F6F4EF] px-4 py-10 text-[#1C1917]">
      <div className="grid w-full max-w-[980px] grid-cols-1 overflow-hidden rounded-3xl border border-[#E6E1D6] bg-white shadow-[0_18px_48px_rgba(28,25,23,0.08)] md:grid-cols-12">
        {/* Left Editorial Brand & Guarantee Panel */}
        <div className="flex flex-col justify-between border-b border-[#E6E1D6] bg-[#EFECE4] p-8 md:col-span-5 md:border-b-0 md:border-r">
          <div>
            <div className="flex items-center gap-3">
              <div className="flex h-12 w-12 items-center justify-center rounded-2xl border border-[#D8D2C5] bg-[#FAF8F4] p-2 shadow-sm">
                <img
                  src="./brand-logo.png"
                  alt="ACCI OS"
                  className="h-full w-full object-contain"
                />
              </div>
              <div>
                <h1 className="text-lg font-extrabold tracking-tight text-[#1C1917]">
                  ACCI OS
                </h1>
                <p className="text-xs font-medium text-[#57534E]">
                  MES Abasaheb Garware College • BCA Science
                </p>
              </div>
            </div>

            <div className="mt-7">
              <StatusBadge tone="moss">
                <Sparkles className="h-3 w-3" /> Private Academic Workspace
              </StatusBadge>
              <h2 className="mt-3 text-2xl font-bold leading-snug tracking-tight text-[#1C1917]">
                Link your student account before you begin.
              </h2>
              <p className="mt-2.5 text-xs leading-relaxed text-[#57534E]">
                Every note, lab photo, 4-option mock test, SGPA projection, P.E.
                session, and practical batch stays tied permanently to your own
                account across Windows and Android.
              </p>
            </div>

            <div className="mt-6 space-y-2.5">
              {[
                {
                  icon: Cloud,
                  title: 'Synced Batch & Progress',
                  desc: 'Your Batch (B1–B6), marks, labs, and notes stay identical on PC and phone.',
                },
                {
                  icon: ShieldCheck,
                  title: 'Offline-First After Sign-In',
                  desc: 'Sign in once — then study in college classrooms even with zero internet.',
                },
                {
                  icon: Lock,
                  title: 'Zero Unlinked Data Loss',
                  desc: 'No guest profiles that get wiped or split across devices.',
                },
              ].map((item) => {
                const Icon = item.icon;
                return (
                  <div
                    key={item.title}
                    className="flex items-start gap-2.5 rounded-xl border border-[#E6E1D6] bg-[#FAF8F4] px-3.5 py-2.5"
                  >
                    <Icon className="mt-0.5 h-4 w-4 shrink-0 text-[#2D4F38]" />
                    <div>
                      <div className="text-xs font-bold text-[#1C1917]">
                        {item.title}
                      </div>
                      <p className="mt-0.5 text-[11px] leading-relaxed text-[#57534E]">
                        {item.desc}
                      </p>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          <div className="mt-6 flex items-center justify-between border-t border-[#E0DBD0] pt-4 text-[11px] text-[#78716C]">
            <span>3-Year BCA (Semesters 1–6)</span>
            <span className="inline-flex items-center gap-1.5 font-semibold text-[#2D4F38]">
              <span
                className={`h-1.5 w-1.5 rounded-full ${
                  isOnline ? 'bg-[#2D4F38]' : 'bg-[#B2542D]'
                }`}
              />
              {isOnline ? 'Cloud Ready' : 'Connect to Sign In'}
            </span>
          </div>
        </div>

        {/* Right Form Panel */}
        <div className="flex flex-col justify-center p-8 md:col-span-7 md:p-10">
          <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
            <div>
              <h3 className="text-lg font-bold tracking-tight text-[#1C1917]">
                {mode === 'signup'
                  ? 'Create Your Student Account'
                  : 'Sign In to ACCI OS'}
              </h3>
              <p className="mt-0.5 text-xs text-[#78716C]">
                {mode === 'signup'
                  ? 'New to ACCI OS? Register once to lock in your batch and study history.'
                  : 'Already have an account on phone or PC? Sign in to restore everything.'}
              </p>
            </div>
            <SegmentedControl
              value={mode}
              onChange={(v) => {
                setMode(v);
                setResetSent(false);
              }}
              options={[
                { value: 'signup', label: 'Create Account' },
                { value: 'signin', label: 'Sign In' },
              ]}
            />
          </div>

          <form onSubmit={(e) => void handleSubmit(e)} className="space-y-4">
            {mode === 'signup' && (
              <>
                <div>
                  <label className="mb-1.5 block text-[11px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                    Full Name
                  </label>
                  <input
                    required
                    autoFocus
                    placeholder="e.g. Rohan Deshmukh"
                    value={displayName}
                    onChange={(e) => setDisplayName(e.target.value)}
                    className="w-full rounded-xl border border-[#E6E1D6] bg-[#FAF8F4] px-3.5 py-2.5 text-sm text-[#1C1917] transition focus:border-[#2D4F38] focus:bg-white focus:outline-none"
                  />
                </div>

                <div>
                  <label className="mb-1.5 block text-[11px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                    Practical Batch (Synced Across Devices)
                  </label>
                  <div className="grid grid-cols-6 gap-2">
                    {BATCHES.map((b) => {
                      const active = batch === b;
                      return (
                        <button
                          key={b}
                          type="button"
                          onClick={() => setBatch(b)}
                          className={`rounded-lg border py-2 text-xs font-bold transition ${
                            active
                              ? 'border-[#2D4F38] bg-[#2D4F38] text-white shadow-sm'
                              : 'border-[#E6E1D6] bg-[#FAF8F4] text-[#57534E] hover:border-[#C7DBC9] hover:bg-[#EBF2ED]'
                          }`}
                        >
                          {b}
                        </button>
                      );
                    })}
                  </div>
                </div>
              </>
            )}

            <div>
              <label className="mb-1.5 block text-[11px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                Email Address
              </label>
              <input
                type="email"
                required
                placeholder="student@email.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full rounded-xl border border-[#E6E1D6] bg-[#FAF8F4] px-3.5 py-2.5 text-sm text-[#1C1917] transition focus:border-[#2D4F38] focus:bg-white focus:outline-none"
              />
            </div>

            <div>
              <div className="mb-1.5 flex items-center justify-between">
                <label className="text-[11px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
                  Password
                </label>
                {mode === 'signin' && (
                  <button
                    type="button"
                    onClick={() => void handleReset()}
                    className="text-xs font-semibold text-[#2D4F38] hover:underline"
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
                className="w-full rounded-xl border border-[#E6E1D6] bg-[#FAF8F4] px-3.5 py-2.5 text-sm text-[#1C1917] transition focus:border-[#2D4F38] focus:bg-white focus:outline-none"
              />
            </div>

            {!isOnline && (
              <div className="rounded-xl border border-[#ECD6A3] bg-[#FBF4E4] px-3.5 py-2.5 text-xs text-[#7A5310]">
                Connect briefly to the internet for your first sign-in or
                registration. After signing in once, ACCI OS works 100% offline.
              </div>
            )}

            {authError && (
              <div className="rounded-xl border border-[#F0CECC] bg-[#FBECEB] px-3.5 py-2.5 text-xs font-medium text-[#8C2D28]">
                {authError}
              </div>
            )}

            {resetSent && (
              <div className="flex items-center gap-2 rounded-xl border border-[#C7DBC9] bg-[#EBF2ED] px-3.5 py-2.5 text-xs font-medium text-[#223D2B]">
                <CheckCircle2 className="h-4 w-4 shrink-0" />
                Password reset email sent to {email}. Check your inbox.
              </div>
            )}

            <button
              type="submit"
              disabled={authBusy}
              className="mt-2 inline-flex w-full items-center justify-center gap-2 rounded-xl bg-[#2D4F38] py-3 text-sm font-semibold text-white shadow-[0_2px_6px_rgba(45,79,56,0.22)] transition hover:bg-[#223D2B] disabled:opacity-50"
            >
              {mode === 'signup' ? (
                <UserPlus className="h-4 w-4" />
              ) : (
                <Mail className="h-4 w-4" />
              )}
              {authBusy
                ? 'Please wait...'
                : mode === 'signup'
                  ? 'Create Account & Enter Workspace'
                  : 'Sign In & Sync Workspace'}
            </button>
          </form>

          <p className="mt-5 text-center text-[11px] text-[#78716C]">
            {mode === 'signup' ? (
              <>
                Already registered on another device?{' '}
                <button
                  type="button"
                  onClick={() => setMode('signin')}
                  className="font-semibold text-[#2D4F38] hover:underline"
                >
                  Sign In instead
                </button>
              </>
            ) : (
              <>
                First time installing ACCI OS?{' '}
                <button
                  type="button"
                  onClick={() => setMode('signup')}
                  className="font-semibold text-[#2D4F38] hover:underline"
                >
                  Create your free student account
                </button>
              </>
            )}
          </p>
        </div>
      </div>
    </div>
  );
}
