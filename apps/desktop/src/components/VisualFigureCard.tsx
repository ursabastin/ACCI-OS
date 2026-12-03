import { useEffect, useState } from 'react';
import { ChevronLeft, ChevronRight, Maximize2, X, ZoomIn, ZoomOut } from 'lucide-react';
import { getVisualById, type VisualAssetMeta } from '@bca/core';

export function getDesktopVisualSrc(visualId: string): string {
  return `./visuals/${visualId}.webp`;
}

interface FigureCardProps {
  visualId: string;
  altOverride?: string;
  paperMode?: 'cream' | 'sepia';
  compact?: boolean;
  onOpenZoom?: (visual: VisualAssetMeta) => void;
}

/**
 * Warm-Editorial framed figure card rendered inline inside Notes, Labs, and 4-Option Questions.
 */
export function VisualFigureCard({
  visualId,
  altOverride,
  paperMode = 'cream',
  compact = false,
  onOpenZoom,
}: FigureCardProps) {
  const meta = getVisualById(visualId);
  const [errored, setErrored] = useState(false);

  if (!meta || errored) {
    return null;
  }

  const ratio = meta.width && meta.height ? `${meta.width} / ${meta.height}` : '16 / 10';
  const isSepia = paperMode === 'sepia';

  return (
    <figure
      className={`my-5 overflow-hidden rounded-2xl border transition ${
        isSepia
          ? 'border-[#D9C79E] bg-[#EFE5CE]'
          : 'border-[#E6E1D6] bg-white shadow-[0_1px_4px_rgba(28,25,23,0.04)]'
      }`}
    >
      <div
        className={`flex items-center justify-between gap-2 border-b px-4 py-2 ${
          isSepia ? 'border-[#DFCFA8] bg-[#E8DBBC]/70' : 'border-[#F0ECE3] bg-[#FAF8F4]'
        }`}
      >
        <div className="flex min-w-0 items-center gap-2">
          <span className="shrink-0 rounded-md border border-[#CDE0D2] bg-[#EBF2ED] px-2 py-0.5 font-mono text-[10px] font-bold text-[#223D2B]">
            {meta.figCode}
          </span>
          <span className="truncate text-xs font-semibold text-[#1C1917]">
            {meta.title}
          </span>
        </div>
        {onOpenZoom && (
          <button
            type="button"
            onClick={() => onOpenZoom(meta)}
            className="inline-flex shrink-0 items-center gap-1 rounded-md border border-[#E6E1D6] bg-white px-2 py-0.5 text-[11px] font-medium text-[#57534E] hover:border-[#2D4F38] hover:text-[#2D4F38]"
          >
            <Maximize2 className="h-3 w-3" /> Zoom
          </button>
        )}
      </div>

      <button
        type="button"
        onClick={() => onOpenZoom?.(meta)}
        className="group relative block w-full overflow-hidden bg-[#FAF8F3] text-left"
        style={{ aspectRatio: ratio, maxHeight: compact ? '270px' : '430px' }}
      >
        <img
          src={getDesktopVisualSrc(meta.id)}
          alt={altOverride || meta.title}
          loading="lazy"
          onError={() => setErrored(true)}
          className="h-full w-full object-contain transition duration-200 group-hover:scale-[1.01]"
        />
      </button>

      <figcaption
        className={`flex flex-wrap items-center justify-between gap-2 border-t px-4 py-2.5 text-xs leading-relaxed ${
          isSepia
            ? 'border-[#DFCFA8] bg-[#EAE0C8]/50 text-[#4A3B22]'
            : 'border-[#F0ECE3] bg-[#FAF8F4]/70 text-[#57534E]'
        }`}
      >
        <span className="flex-1">{meta.caption}</span>
        <span className="shrink-0 font-mono text-[10px] text-[#8A8279]">
          {meta.attribution || meta.license}
        </span>
      </figcaption>
    </figure>
  );
}

interface LightboxProps {
  visuals: VisualAssetMeta[];
  activeIndex: number;
  onChangeIndex: (idx: number) => void;
  onClose: () => void;
}

/**
 * Interactive Full-Screen Lightbox with 1x-3x zoom, Prev/Next navigation, and ESC close.
 */
export function VisualZoomLightbox({ visuals, activeIndex, onChangeIndex, onClose }: LightboxProps) {
  const [zoom, setZoom] = useState(1);
  const current = visuals[activeIndex];

  useEffect(() => {
    setZoom(1);
  }, [activeIndex]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
      else if (e.key === 'ArrowRight' && activeIndex < visuals.length - 1) onChangeIndex(activeIndex + 1);
      else if (e.key === 'ArrowLeft' && activeIndex > 0) onChangeIndex(activeIndex - 1);
      else if (e.key === '+' || e.key === '=') setZoom((z) => Math.min(3, Number((z + 0.5).toFixed(1))));
      else if (e.key === '-') setZoom((z) => Math.max(1, Number((z - 0.5).toFixed(1))));
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [activeIndex, visuals.length, onChangeIndex, onClose]);

  if (!current) return null;

  return (
    <div
      className="fixed inset-0 z-[90] flex flex-col bg-[#1C1917]/88 backdrop-blur-sm"
      onClick={onClose}
    >
      {/* Top Bar */}
      <div
        className="flex items-center justify-between gap-4 border-b border-white/10 bg-[#1C1917]/90 px-6 py-3.5 text-white"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex min-w-0 items-center gap-2.5">
          <span className="rounded-md bg-[#2D4F38] px-2 py-0.5 font-mono text-xs font-bold text-[#EBF2ED]">
            {current.figCode}
          </span>
          <h3 className="truncate text-sm font-bold">{current.title}</h3>
          {visuals.length > 1 && (
            <span className="font-mono text-xs text-white/60 tabular-nums">
              ({activeIndex + 1} / {visuals.length})
            </span>
          )}
        </div>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => setZoom((z) => Math.max(1, Number((z - 0.5).toFixed(1))))}
            className="rounded-lg border border-white/15 bg-white/10 p-1.5 text-white hover:bg-white/20"
            title="Zoom Out (-)"
          >
            <ZoomOut className="h-4 w-4" />
          </button>
          <span className="w-10 text-center font-mono text-xs tabular-nums">{Math.round(zoom * 100)}%</span>
          <button
            type="button"
            onClick={() => setZoom((z) => Math.min(3, Number((z + 0.5).toFixed(1))))}
            className="rounded-lg border border-white/15 bg-white/10 p-1.5 text-white hover:bg-white/20"
            title="Zoom In (+)"
          >
            <ZoomIn className="h-4 w-4" />
          </button>
          <button
            type="button"
            onClick={onClose}
            className="ml-2 rounded-lg bg-white/15 p-1.5 text-white hover:bg-white/25"
            title="Close (Esc)"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
      </div>

      {/* Main Zoomable Canvas */}
      <div
        className="relative flex flex-1 items-center justify-center overflow-auto p-6"
        onClick={(e) => e.stopPropagation()}
      >
        {activeIndex > 0 && (
          <button
            type="button"
            onClick={() => onChangeIndex(activeIndex - 1)}
            className="fixed left-5 top-1/2 z-10 -translate-y-1/2 rounded-full border border-white/20 bg-[#1C1917]/80 p-2.5 text-white shadow-lg hover:bg-[#2D4F38]"
          >
            <ChevronLeft className="h-5 w-5" />
          </button>
        )}

        <div className="overflow-auto rounded-2xl bg-[#FAF8F3] p-3 shadow-2xl">
          <img
            src={getDesktopVisualSrc(current.id)}
            alt={current.title}
            style={{
              width: `${Math.round(zoom * 100)}%`,
              maxWidth: zoom === 1 ? '86vw' : 'none',
              maxHeight: zoom === 1 ? '72vh' : 'none',
            }}
            className="block rounded-xl object-contain transition-all duration-150"
          />
        </div>

        {activeIndex < visuals.length - 1 && (
          <button
            type="button"
            onClick={() => onChangeIndex(activeIndex + 1)}
            className="fixed right-5 top-1/2 z-10 -translate-y-1/2 rounded-full border border-white/20 bg-[#1C1917]/80 p-2.5 text-white shadow-lg hover:bg-[#2D4F38]"
          >
            <ChevronRight className="h-5 w-5" />
          </button>
        )}
      </div>

      {/* Caption Footer */}
      <div
        className="border-t border-white/10 bg-[#1C1917]/90 px-6 py-3 text-center"
        onClick={(e) => e.stopPropagation()}
      >
        <p className="mx-auto max-w-3xl text-xs text-white/90">{current.caption}</p>
        <p className="mt-1 font-mono text-[10px] text-white/55">
          {current.license} {current.attribution ? `• ${current.attribution}` : ''}
        </p>
      </div>
    </div>
  );
}
