import type { ReactNode } from 'react';
import { X } from 'lucide-react';

export function SurfaceCard({
  children,
  className = '',
  padded = true,
}: {
  children: ReactNode;
  className?: string;
  padded?: boolean;
}) {
  return (
    <div
      className={`rounded-xl border border-[#E6E1D6] bg-white shadow-[0_1px_2px_rgba(28,25,23,0.04)] ${
        padded ? 'p-5' : ''
      } ${className}`}
    >
      {children}
    </div>
  );
}

export function StatCard({
  label,
  value,
  sublabel,
  icon,
  progressPct,
  accent = 'moss',
  action,
}: {
  label: string;
  value: string;
  sublabel: string;
  icon: ReactNode;
  progressPct?: number;
  accent?: 'moss' | 'clay' | 'ochre' | 'slate';
  action?: ReactNode;
}) {
  const barColors = {
    moss: 'bg-[#2D4F38]',
    clay: 'bg-[#B2542D]',
    ochre: 'bg-[#9A6B16]',
    slate: 'bg-[#365369]',
  };
  const iconBg = {
    moss: 'bg-[#EBF2ED] text-[#2D4F38]',
    clay: 'bg-[#FAEDE7] text-[#B2542D]',
    ochre: 'bg-[#FBF4E4] text-[#9A6B16]',
    slate: 'bg-[#EDF3F7] text-[#365369]',
  };
  return (
    <SurfaceCard className="flex h-full flex-col justify-between">
      <div>
        <div className="flex items-center justify-between gap-2">
          <span className="text-[11px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
            {label}
          </span>
          <div className={`flex h-8 w-8 items-center justify-center rounded-lg ${iconBg[accent]}`}>
            {icon}
          </div>
        </div>
        <div className="mt-3 text-[28px] font-bold leading-none tracking-tight text-[#1C1917] tabular-nums">
          {value}
        </div>
      </div>
      <div className="mt-4 space-y-2">
        {progressPct !== undefined && (
          <div className="h-1.5 w-full overflow-hidden rounded-full bg-[#EFECE4]">
            <div
              className={`h-full rounded-full transition-all duration-300 ${barColors[accent]}`}
              style={{ width: `${Math.min(100, Math.max(0, progressPct))}%` }}
            />
          </div>
        )}
        <div className="flex items-center justify-between gap-2 text-xs text-[#57534E]">
          <span className="truncate">{sublabel}</span>
          {action}
        </div>
      </div>
    </SurfaceCard>
  );
}

export type BadgeTone = 'neutral' | 'moss' | 'clay' | 'ochre' | 'slate' | 'brick';

const BADGE_STYLES: Record<BadgeTone, string> = {
  neutral: 'bg-[#F3F0E8] text-[#57534E] border-[#E6E1D6]',
  moss: 'bg-[#EBF2ED] text-[#223D2B] border-[#CDE0D2]',
  clay: 'bg-[#FAEDE7] text-[#9A3412] border-[#F0CFC0]',
  ochre: 'bg-[#FBF4E4] text-[#854D0E] border-[#EFE0B9]',
  slate: 'bg-[#EDF3F7] text-[#2B4354] border-[#D1E0EA]',
  brick: 'bg-[#FBECEB] text-[#8C2D28] border-[#F0CECC]',
};

export function StatusBadge({
  children,
  tone = 'neutral',
  className = '',
}: {
  children: ReactNode;
  tone?: BadgeTone;
  className?: string;
}) {
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-md border px-2 py-0.5 text-[11px] font-medium whitespace-nowrap ${BADGE_STYLES[tone]} ${className}`}
    >
      {children}
    </span>
  );
}

export function SegmentedControl<T extends string>({
  options,
  value,
  onChange,
}: {
  options: Array<{ value: T; label: string }>;
  value: T;
  onChange: (v: T) => void;
}) {
  return (
    <div className="inline-flex rounded-lg border border-[#E6E1D6] bg-[#F3F0E8] p-0.5">
      {options.map((opt) => {
        const active = opt.value === value;
        return (
          <button
            key={opt.value}
            type="button"
            onClick={() => onChange(opt.value)}
            className={`rounded-md px-3 py-1.5 text-xs font-medium transition-all ${
              active
                ? 'bg-white text-[#1C1917] shadow-[0_1px_2px_rgba(28,25,23,0.08)]'
                : 'text-[#57534E] hover:text-[#1C1917]'
            }`}
          >
            {opt.label}
          </button>
        );
      })}
    </div>
  );
}

export function SectionHeader({
  title,
  subtitle,
  right,
}: {
  title: string;
  subtitle?: string;
  right?: ReactNode;
}) {
  return (
    <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#EFECE4] pb-3.5">
      <div>
        <h3 className="text-sm font-semibold tracking-tight text-[#1C1917]">{title}</h3>
        {subtitle && <p className="mt-0.5 text-xs text-[#78716C]">{subtitle}</p>}
      </div>
      {right}
    </div>
  );
}

export function SlideOverDrawer({
  open,
  title,
  eyebrow,
  onClose,
  children,
  footer,
}: {
  open: boolean;
  title: string;
  eyebrow?: string;
  onClose: () => void;
  children: ReactNode;
  footer?: ReactNode;
}) {
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 flex justify-end bg-[#1C1917]/30 backdrop-blur-[2px]">
      <div className="flex h-full w-full max-w-xl flex-col border-l border-[#E6E1D6] bg-[#FAF8F4] shadow-2xl">
        <div className="flex items-start justify-between gap-4 border-b border-[#E6E1D6] bg-white px-6 py-4">
          <div>
            {eyebrow && (
              <div className="text-[11px] font-semibold uppercase tracking-[0.06em] text-[#2D4F38]">
                {eyebrow}
              </div>
            )}
            <h3 className="mt-0.5 text-base font-bold text-[#1C1917]">{title}</h3>
          </div>
          <button
            onClick={onClose}
            className="rounded-lg p-1.5 text-[#78716C] hover:bg-[#F3F0E8] hover:text-[#1C1917]"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
        <div className="flex-1 overflow-y-auto px-6 py-5">{children}</div>
        {footer && (
          <div className="border-t border-[#E6E1D6] bg-white px-6 py-3.5">{footer}</div>
        )}
      </div>
    </div>
  );
}
