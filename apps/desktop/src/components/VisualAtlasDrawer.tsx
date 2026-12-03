import { useMemo, useState } from 'react';
import { Maximize2, Search } from 'lucide-react';
import {
  VISUAL_MANIFEST,
  searchVisuals,
  type Subject,
  type VisualAssetMeta,
} from '@bca/core';
import { StatusBadge, SurfaceCard } from './ui/Primitives';
import { getDesktopVisualSrc, VisualZoomLightbox } from './VisualFigureCard';

interface Props {
  subjects: Subject[];
  initialSubjectId?: string;
}

/**
 * Full-subject Visual Atlas browser inside Notes Library for fast visual revision before exams.
 */
export function VisualAtlasPanel({ subjects, initialSubjectId = 'ALL' }: Props) {
  const [subFilter, setSubFilter] = useState(initialSubjectId);
  const [query, setQuery] = useState('');
  const [lightboxIdx, setLightboxIdx] = useState<number | null>(null);

  const subMap = useMemo(() => new Map(subjects.map((s) => [s.id, s.shortName])), [subjects]);

  const items: VisualAssetMeta[] = useMemo(
    () => searchVisuals(query, subFilter),
    [query, subFilter],
  );

  return (
    <div className="space-y-4">
      <SurfaceCard className="flex flex-wrap items-center justify-between gap-3 py-3.5">
        <div className="flex flex-wrap items-center gap-1.5">
          <button
            type="button"
            onClick={() => setSubFilter('ALL')}
            className={`rounded-lg border px-3 py-1.5 text-xs font-semibold transition ${
              subFilter === 'ALL'
                ? 'border-[#2D4F38] bg-[#2D4F38] text-white'
                : 'border-[#E6E1D6] bg-white text-[#57534E] hover:bg-[#FAF8F4]'
            }`}
          >
            All ({VISUAL_MANIFEST.length})
          </button>
          {subjects.map((s) => {
            const count = VISUAL_MANIFEST.filter((v) => v.subjectId === s.id).length;
            if (count === 0) return null;
            const active = subFilter === s.id;
            return (
              <button
                key={s.id}
                type="button"
                onClick={() => setSubFilter(s.id)}
                className={`rounded-lg border px-2.5 py-1.5 text-xs font-medium transition ${
                  active
                    ? 'border-[#2D4F38] bg-[#2D4F38] text-white'
                    : 'border-[#E6E1D6] bg-white text-[#57534E] hover:bg-[#FAF8F4]'
                }`}
              >
                {s.shortName} ({count})
              </button>
            );
          })}
        </div>

        <div className="relative w-full sm:w-64">
          <Search className="pointer-events-none absolute left-3 top-2.5 h-3.5 w-3.5 text-[#8A8279]" />
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search K-Map, Dijkstra, IC 7447..."
            className="w-full rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] py-1.5 pl-8 pr-3 text-xs text-[#1C1917] placeholder-[#8A8279] focus:border-[#2D4F38] focus:bg-white focus:outline-none"
          />
        </div>
      </SurfaceCard>

      {items.length === 0 ? (
        <SurfaceCard className="py-16 text-center text-sm text-[#78716C]">
          No visuals matched "{query}". Try searching for "K-Map", "Recursion", "Dijkstra", or "Banyan".
        </SurfaceCard>
      ) : (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
          {items.map((v, idx) => (
            <button
              key={v.id}
              type="button"
              onClick={() => setLightboxIdx(idx)}
              className="group flex flex-col overflow-hidden rounded-2xl border border-[#E6E1D6] bg-white text-left shadow-[0_1px_3px_rgba(28,25,23,0.04)] transition hover:border-[#2D4F38]"
            >
              <div className="relative aspect-[16/10] w-full overflow-hidden border-b border-[#F0ECE3] bg-[#FAF8F3]">
                <img
                  src={getDesktopVisualSrc(v.id)}
                  alt={v.title}
                  loading="lazy"
                  className="h-full w-full object-contain p-1.5 transition duration-200 group-hover:scale-[1.02]"
                />
                <span className="absolute right-2.5 top-2.5 rounded-md bg-white/90 p-1.5 text-[#57534E] opacity-0 shadow-sm transition group-hover:opacity-100">
                  <Maximize2 className="h-3.5 w-3.5" />
                </span>
              </div>
              <div className="flex flex-1 flex-col justify-between p-4">
                <div>
                  <div className="flex items-center justify-between gap-2">
                    <StatusBadge tone="moss">{v.figCode}</StatusBadge>
                    <span className="text-[11px] font-medium text-[#78716C]">
                      {subMap.get(v.subjectId) ?? 'BCA Sem I'}
                    </span>
                  </div>
                  <h4 className="mt-2 line-clamp-2 text-sm font-bold text-[#1C1917]">{v.title}</h4>
                  <p className="mt-1 line-clamp-2 text-xs leading-relaxed text-[#57534E]">
                    {v.caption}
                  </p>
                </div>
                <div className="mt-3 border-t border-[#F0ECE3] pt-2 font-mono text-[10px] text-[#8A8279]">
                  {v.attribution || v.license}
                </div>
              </div>
            </button>
          ))}
        </div>
      )}

      {lightboxIdx !== null && (
        <VisualZoomLightbox
          visuals={items}
          activeIndex={lightboxIdx}
          onChangeIndex={setLightboxIdx}
          onClose={() => setLightboxIdx(null)}
        />
      )}
    </div>
  );
}
