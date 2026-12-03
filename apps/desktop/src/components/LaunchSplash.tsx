import { useEffect, useState } from 'react';

interface Props {
  onComplete?: () => void;
}

/**
 * Rich, GPU-accelerated editorial launch splash for ACCI OS (Desktop).
 * Features a 5-petal Deep Forest Moss bloom + expanding moss halo + wordmark reveal.
 * Click anywhere or press Escape to skip immediately; respects prefers-reduced-motion.
 */
export function LaunchSplash({ onComplete }: Props) {
  const [phase, setPhase] = useState<'active' | 'exiting' | 'done'>(() => {
    if (
      typeof window !== 'undefined' &&
      window.matchMedia?.('(prefers-reduced-motion: reduce)').matches
    ) {
      return 'done';
    }
    return 'active';
  });

  useEffect(() => {
    if (phase === 'done') {
      onComplete?.();
      return;
    }
    const exitTimer = window.setTimeout(() => setPhase('exiting'), 1350);
    const doneTimer = window.setTimeout(() => {
      setPhase('done');
      onComplete?.();
    }, 1780);

    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape' || e.key === 'Enter' || e.key === ' ') {
        setPhase('exiting');
        window.setTimeout(() => {
          setPhase('done');
          onComplete?.();
        }, 240);
      }
    };
    window.addEventListener('keydown', onKey);
    return () => {
      window.clearTimeout(exitTimer);
      window.clearTimeout(doneTimer);
      window.removeEventListener('keydown', onKey);
    };
  }, [phase, onComplete]);

  if (phase === 'done') return null;

  return (
    <div
      role="status"
      aria-label="Launching ACCI OS"
      onClick={() => {
        setPhase('exiting');
        window.setTimeout(() => {
          setPhase('done');
          onComplete?.();
        }, 220);
      }}
      className={`fixed inset-0 z-[100] flex cursor-pointer select-none flex-col items-center justify-center bg-[#F6F4EF] transition-all duration-400 ease-out ${
        phase === 'exiting' ? 'pointer-events-none opacity-0 scale-[1.02]' : 'opacity-100 scale-100'
      }`}
    >
      <style>{`
        @keyframes acci-halo-ring {
          0%   { transform: scale(0.55); opacity: 0; }
          35%  { opacity: 0.65; }
          100% { transform: scale(1.65); opacity: 0; }
        }
        @keyframes acci-halo-ring-2 {
          0%   { transform: scale(0.7); opacity: 0; }
          45%  { opacity: 0.45; }
          100% { transform: scale(1.95); opacity: 0; }
        }
        @keyframes acci-petal-bloom {
          0%   { transform: scale(0.45) rotate(-32deg); opacity: 0; }
          55%  { transform: scale(1.07) rotate(5deg); opacity: 1; }
          78%  { transform: scale(0.98) rotate(-1.5deg); opacity: 1; }
          100% { transform: scale(1) rotate(0deg); opacity: 1; }
        }
        @keyframes acci-badge-glow {
          0%   { box-shadow: 0 0 0 0 rgba(45, 79, 56, 0.22); }
          50%  { box-shadow: 0 18px 44px -10px rgba(45, 79, 56, 0.28); }
          100% { box-shadow: 0 10px 28px -12px rgba(45, 79, 56, 0.16); }
        }
        @keyframes acci-rule-expand {
          0%   { transform: scaleX(0); opacity: 0; }
          100% { transform: scaleX(1); opacity: 1; }
        }
        @keyframes acci-word-rise {
          0%   { transform: translateY(14px); opacity: 0; letter-spacing: 0.26em; }
          100% { transform: translateY(0); opacity: 1; letter-spacing: 0.14em; }
        }
        @keyframes acci-sub-rise {
          0%   { transform: translateY(8px); opacity: 0; }
          100% { transform: translateY(0); opacity: 1; }
        }
      `}</style>

      <div className="relative flex flex-col items-center">
        {/* Expanding Concentric Forest Moss Halo Rings */}
        <div className="relative flex h-32 w-32 items-center justify-center">
          <div
            className="absolute inset-0 rounded-full border border-[#2D4F38]/30 bg-[#EBF2ED]/40"
            style={{ animation: 'acci-halo-ring 1.45s cubic-bezier(0.16, 1, 0.3, 1) forwards' }}
          />
          <div
            className="absolute inset-0 rounded-full border border-[#B2542D]/25"
            style={{ animation: 'acci-halo-ring-2 1.6s cubic-bezier(0.16, 1, 0.3, 1) 0.15s forwards' }}
          />
          {/* Warm Editorial Emblem Container */}
          <div
            className="relative flex h-24 w-24 items-center justify-center rounded-[26px] border border-[#DDD6C8] bg-[#FAF8F3] p-4"
            style={{ animation: 'acci-badge-glow 1.3s ease-out forwards' }}
          >
            <img
              src="./brand-logo.png"
              alt="ACCI OS Emblem"
              className="h-full w-full object-contain"
              style={{ animation: 'acci-petal-bloom 0.88s cubic-bezier(0.22, 1, 0.36, 1) forwards' }}
            />
          </div>
        </div>

        {/* Hairline Moss Rule */}
        <div
          className="mt-6 h-[1.5px] w-24 origin-center rounded-full bg-gradient-to-r from-transparent via-[#2D4F38]/65 to-transparent"
          style={{ animation: 'acci-rule-expand 0.55s ease-out 0.32s both' }}
        />

        {/* Editorial Wordmark */}
        <h1
          className="mt-4 text-2xl font-extrabold text-[#1C1917]"
          style={{ animation: 'acci-word-rise 0.65s cubic-bezier(0.22, 1, 0.36, 1) 0.36s both' }}
        >
          ACCI OS
        </h1>
        <p
          className="mt-1.5 font-mono text-[11px] font-medium uppercase tracking-[0.18em] text-[#78716C]"
          style={{ animation: 'acci-sub-rise 0.55s ease-out 0.58s both' }}
        >
          Academic Operating System • FY BCA Sem I
        </p>
      </div>
    </div>
  );
}
