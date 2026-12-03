import { useMemo, useState } from 'react';
import ReactMarkdown, { defaultUrlTransform } from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { Camera, FileText, Images, List, Plus, Search, X } from 'lucide-react';
import {
  VISUAL_MANIFEST,
  getVisualById,
  parseVisualUri,
  type AppDatabaseSnapshot,
  type Note,
  type VisualAssetMeta,
} from '@bca/core';
import { SegmentedControl, StatusBadge, SurfaceCard } from './ui/Primitives';
import { VisualFigureCard, VisualZoomLightbox } from './VisualFigureCard';
import { VisualAtlasPanel } from './VisualAtlasDrawer';

interface Props {
  db: AppDatabaseSnapshot;
  defaultPaperMode?: 'cream' | 'sepia';
  onUpsertNote: (n: Partial<Note> & { subjectId: string; title: string; markdownBody: string }) => string;
  onAttachPhoto: (ownerType: 'note', ownerId: string, file: File, caption: string) => Promise<unknown>;
}

export function NotesView({ db, defaultPaperMode = 'cream', onUpsertNote, onAttachPhoto }: Props) {
  const [libraryMode, setLibraryMode] = useState<'notes' | 'atlas'>('notes');
  const [subFilter, setSubFilter] = useState('ALL');
  const [search, setSearch] = useState('');
  const [selectedId, setSelectedId] = useState<string>(db.notes[0]?.id ?? '');
  const [editMode, setEditMode] = useState(false);
  const [showOutline, setShowOutline] = useState(false);
  const [paperMode, setPaperMode] = useState<'cream' | 'sepia'>(defaultPaperMode);
  const [fontScale, setFontScale] = useState<number>(15);
  const [lightboxSrc, setLightboxSrc] = useState<string | null>(null);
  const [zoomVisualIdx, setZoomVisualIdx] = useState<number | null>(null);

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase();
    return db.notes.filter(
      (n) =>
        !n.deletedAt &&
        (subFilter === 'ALL' || n.subjectId === subFilter) &&
        (!q || n.title.toLowerCase().includes(q) || n.markdownBody.toLowerCase().includes(q)),
    );
  }, [db.notes, subFilter, search]);

  const activeNote = db.notes.find((n) => n.id === selectedId) ?? filtered[0] ?? null;
  const subMap = new Map(db.subjects.map((s) => [s.id, s.shortName]));

  const noteAttachments = useMemo(
    () =>
      activeNote
        ? db.attachments.filter(
            (a) => !a.deletedAt && a.ownerType === 'note' && a.ownerId === activeNote.id,
          )
        : [],
    [db.attachments, activeNote],
  );

  // Extract ## headings (e.g., Slide 1..106 in EVS) for instant Slide Jump Outline
  const headings = useMemo(() => {
    if (!activeNote) return [];
    return activeNote.markdownBody
      .split('\n')
      .filter((line) => /^#{1,2}\s+/.test(line.trim()))
      .map((line) => line.replace(/^#+\s+/, '').trim())
      .slice(0, 120);
  }, [activeNote]);

  // Extract all visual:// IDs embedded in the active note for Prev/Next Lightbox browsing
  const noteVisuals = useMemo(() => {
    if (!activeNote) return [] as VisualAssetMeta[];
    const matches = activeNote.markdownBody.matchAll(/!\[[^\]]*\]\((visual:\/\/[^)\s]+)\)/g);
    const seen = new Set<string>();
    const out: VisualAssetMeta[] = [];
    for (const m of matches) {
      const id = parseVisualUri(m[1]);
      if (!id || seen.has(id)) continue;
      const meta = getVisualById(id);
      if (meta) {
        seen.add(id);
        out.push(meta);
      }
    }
    return out;
  }, [activeNote]);

  const openNoteVisual = (visual: VisualAssetMeta) => {
    const idx = noteVisuals.findIndex((v) => v.id === visual.id);
    setZoomVisualIdx(idx >= 0 ? idx : 0);
  };

  const createNote = () => {
    const sid = subFilter === 'ALL' ? 'sub-c' : subFilter;
    const id = onUpsertNote({
      subjectId: sid,
      title: `Classroom Note — ${new Date().toLocaleDateString()}`,
      markdownBody: '# Classroom Note\n\n## Key Points\n- \n\n## Examples\n',
      sourceType: 'classroom',
    });
    setSelectedId(id);
    setEditMode(true);
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <SegmentedControl
          value={libraryMode}
          onChange={setLibraryMode}
          options={[
            { value: 'notes', label: `Study Notes (${db.notes.length})` },
            { value: 'atlas', label: `Visual Atlas (${VISUAL_MANIFEST.length})` },
          ]}
        />
        {libraryMode === 'notes' && noteVisuals.length > 0 && !editMode && (
          <button
            type="button"
            onClick={() => setZoomVisualIdx(0)}
            className="inline-flex items-center gap-1.5 rounded-lg border border-[#CDE0D2] bg-[#EBF2ED] px-3 py-1.5 text-xs font-semibold text-[#223D2B] hover:bg-[#DCEAE0]"
          >
            <Images className="h-3.5 w-3.5" /> {noteVisuals.length} Visuals in this Note
          </button>
        )}
      </div>

      {libraryMode === 'atlas' ? (
        <VisualAtlasPanel subjects={db.subjects} initialSubjectId={subFilter} />
      ) : (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12 items-start">
      {/* Left Pane (4 cols): Notes Directory */}
      <SurfaceCard padded={false} className="overflow-hidden lg:col-span-4">
        <div className="space-y-2.5 border-b border-[#EFECE4] bg-[#FAF8F4] p-3.5">
          <div className="flex gap-2">
            <div className="relative flex-1">
              <Search className="pointer-events-none absolute left-3 top-2.5 h-3.5 w-3.5 text-[#8A8279]" />
              <input
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search notes & 302 EVS slides..."
                className="w-full rounded-lg border border-[#E6E1D6] bg-white py-1.5 pl-8 pr-3 text-xs text-[#1C1917] placeholder-[#8A8279] focus:border-[#2D4F38] focus:outline-none"
              />
            </div>
            <button
              onClick={createNote}
              className="inline-flex items-center gap-1 rounded-lg bg-[#2D4F38] px-3 py-1.5 text-xs font-semibold text-white hover:bg-[#223D2B]"
            >
              <Plus className="h-3.5 w-3.5" /> New
            </button>
          </div>
          <select
            value={subFilter}
            onChange={(e) => setSubFilter(e.target.value)}
            className="w-full rounded-lg border border-[#E6E1D6] bg-white px-2.5 py-1.5 text-xs font-medium text-[#1C1917]"
          >
            <option value="ALL">All Subjects ({db.notes.length} Notes)</option>
            {db.subjects.map((s) => (
              <option key={s.id} value={s.id}>
                {s.shortName}
              </option>
            ))}
          </select>
        </div>

        <div className="max-h-[70vh] divide-y divide-[#F0ECE3] overflow-y-auto">
          {filtered.map((n) => {
            const active = activeNote?.id === n.id;
            return (
              <button
                key={n.id}
                onClick={() => {
                  setSelectedId(n.id);
                  setEditMode(false);
                }}
                className={`w-full px-4 py-3.5 text-left transition ${
                  active
                    ? 'border-l-[3px] border-l-[#2D4F38] bg-[#EBF2ED]/50'
                    : 'border-l-[3px] border-l-transparent hover:bg-[#FAF8F4]'
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <StatusBadge tone="neutral">{subMap.get(n.subjectId) ?? 'Note'}</StatusBadge>
                  <span className="font-mono text-[10px] uppercase text-[#8A8279]">
                    {n.sourceType.replace('_', ' ')}
                  </span>
                </div>
                <div className="mt-1.5 line-clamp-2 text-sm font-semibold text-[#1C1917]">
                  {n.title}
                </div>
                <div className="mt-1 text-[11px] text-[#78716C] tabular-nums">
                  {Math.max(1, Math.round(n.markdownBody.length / 1000))}k chars
                  {n.dirty ? ' • Unsynced' : ''}
                </div>
              </button>
            );
          })}
        </div>
      </SurfaceCard>

      {/* Main Editorial Studio Pane (8 cols) */}
      <SurfaceCard padded={false} className="overflow-hidden lg:col-span-8">
        {activeNote ? (
          <div>
            {/* Note Toolbar */}
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#EFECE4] bg-[#FAF8F4] px-6 py-4">
              <div className="flex min-w-0 flex-1 items-center gap-2.5">
                <FileText className="h-4 w-4 shrink-0 text-[#2D4F38]" />
                {editMode ? (
                  <input
                    value={activeNote.title}
                    onChange={(e) =>
                      onUpsertNote({
                        id: activeNote.id,
                        subjectId: activeNote.subjectId,
                        title: e.target.value,
                        markdownBody: activeNote.markdownBody,
                      })
                    }
                    className="w-full rounded-lg border border-[#E6E1D6] bg-white px-3 py-1 text-sm font-bold text-[#1C1917] focus:border-[#2D4F38] focus:outline-none"
                  />
                ) : (
                  <h2 className="truncate text-base font-bold text-[#1C1917]">{activeNote.title}</h2>
                )}
              </div>

              <div className="flex flex-wrap items-center gap-2">
                {!editMode && (
                  <>
                    <button
                      onClick={() => setPaperMode((m) => (m === 'cream' ? 'sepia' : 'cream'))}
                      className={`rounded-lg border px-2.5 py-1.5 text-xs font-medium transition ${
                        paperMode === 'sepia'
                          ? 'border-[#D9C79E] bg-[#F3EBD8] text-[#4A3B22]'
                          : 'border-[#E6E1D6] bg-white text-[#57534E] hover:text-[#1C1917]'
                      }`}
                    >
                      {paperMode === 'sepia' ? 'Sepia' : 'Warm Paper'}
                    </button>
                    <div className="inline-flex items-center rounded-lg border border-[#E6E1D6] bg-white">
                      <button
                        onClick={() => setFontScale((s) => Math.max(13, s - 1))}
                        className="px-2 py-1.5 text-xs font-semibold text-[#57534E] hover:text-[#1C1917]"
                      >
                        A-
                      </button>
                      <button
                        onClick={() => setFontScale((s) => Math.min(19, s + 1))}
                        className="border-l border-[#EFECE4] px-2 py-1.5 text-xs font-semibold text-[#57534E] hover:text-[#1C1917]"
                      >
                        A+
                      </button>
                    </div>
                  </>
                )}
                {headings.length > 3 && !editMode && (
                  <button
                    onClick={() => setShowOutline((v) => !v)}
                    className={`inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1.5 text-xs font-medium ${
                      showOutline
                        ? 'border-[#2D4F38] bg-[#EBF2ED] text-[#223D2B]'
                        : 'border-[#E6E1D6] bg-white text-[#57534E] hover:text-[#1C1917]'
                    }`}
                  >
                    <List className="h-3.5 w-3.5" /> Outline ({headings.length})
                  </button>
                )}
                <label className="inline-flex cursor-pointer items-center gap-1.5 rounded-lg border border-[#E6E1D6] bg-white px-2.5 py-1.5 text-xs font-medium text-[#57534E] hover:border-[#2D4F38] hover:text-[#1C1917]">
                  <Camera className="h-3.5 w-3.5 text-[#2D4F38]" /> Attach Photo
                  <input
                    type="file"
                    accept="image/*,application/pdf"
                    className="hidden"
                    onChange={(e) => {
                      const f = e.target.files?.[0];
                      if (f) void onAttachPhoto('note', activeNote.id, f, activeNote.title);
                    }}
                  />
                </label>
                <button
                  onClick={() => setEditMode((v) => !v)}
                  className="rounded-lg bg-[#2D4F38] px-3 py-1.5 text-xs font-semibold text-white hover:bg-[#223D2B]"
                >
                  {editMode ? 'Preview' : 'Edit'}
                </button>
              </div>
            </div>

            {/* Collapsible Slide/Section Outline */}
            {showOutline && headings.length > 0 && !editMode && (
              <div className="max-h-44 overflow-y-auto border-b border-[#EFECE4] bg-[#FAF8F4]/70 px-6 py-3">
                <div className="mb-1.5 text-[10px] font-semibold uppercase tracking-wider text-[#78716C]">
                  Document Sections & Slides
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {headings.map((h, i) => (
                    <span
                      key={i}
                      className="rounded-md border border-[#E6E1D6] bg-white px-2 py-0.5 text-[11px] text-[#57534E]"
                    >
                      {h}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Offline Photo Gallery Strip */}
            {noteAttachments.length > 0 && (
              <div className="flex flex-wrap gap-3 border-b border-[#EFECE4] bg-[#FAF8F4]/50 px-6 py-3">
                {noteAttachments.map((att) => (
                  <button
                    key={att.id}
                    onClick={() => att.localPath && setLightboxSrc(att.localPath)}
                    className="group w-28 text-left"
                  >
                    {att.localPath && att.mimeType.startsWith('image/') && (
                      <img
                        src={att.localPath}
                        alt={att.fileName}
                        className="h-20 w-28 rounded-lg border border-[#E6E1D6] object-cover transition group-hover:border-[#2D4F38]"
                      />
                    )}
                    <div className="mt-1 flex items-center justify-between gap-1">
                      <span className="truncate text-[10px] text-[#57534E]">{att.fileName}</span>
                      <StatusBadge tone={att.uploadState === 'synced' ? 'moss' : 'ochre'}>
                        {att.uploadState === 'synced' ? 'Synced' : 'Local'}
                      </StatusBadge>
                    </div>
                  </button>
                ))}
              </div>
            )}

            {/* Rich Editorial Markdown Renderer OR Clean Editor */}
            {editMode ? (
              <div className="p-6">
                <textarea
                  rows={24}
                  value={activeNote.markdownBody}
                  onChange={(e) =>
                    onUpsertNote({
                      id: activeNote.id,
                      subjectId: activeNote.subjectId,
                      title: activeNote.title,
                      markdownBody: e.target.value,
                    })
                  }
                  className="w-full rounded-xl border border-[#E6E1D6] bg-[#FAF8F4] p-4 font-mono text-xs leading-relaxed text-[#1C1917] focus:border-[#2D4F38] focus:bg-white focus:outline-none"
                />
              </div>
            ) : (
              <div
                className={`editorial-prose max-h-[68vh] overflow-y-auto px-8 py-7 transition-colors ${
                  paperMode === 'sepia'
                    ? 'bg-[#F3EBD8] text-[#2C261F]'
                    : 'bg-[#FCFBF7] text-[#2E2925]'
                }`}
                style={{ fontSize: `${fontScale}px`, lineHeight: 1.75 }}
              >
                <div className="mx-auto max-w-[68ch]">
                  <ReactMarkdown
                    remarkPlugins={[remarkGfm]}
                    urlTransform={(url) =>
                      url.startsWith('visual://') ? url : defaultUrlTransform(url)
                    }
                    components={{
                      img: ({ src, alt }) => {
                        const visualId = parseVisualUri(src);
                        if (visualId) {
                          return (
                            <VisualFigureCard
                              visualId={visualId}
                              altOverride={alt}
                              paperMode={paperMode}
                              onOpenZoom={openNoteVisual}
                            />
                          );
                        }
                        return (
                          <img
                            src={src}
                            alt={alt ?? ''}
                            className="my-4 max-w-full rounded-xl border border-[#E6E1D6]"
                          />
                        );
                      },
                    }}
                  >
                    {activeNote.markdownBody.replace(/<!--[\s\S]*?-->/g, '')}
                  </ReactMarkdown>
                </div>
              </div>
            )}
          </div>
        ) : (
          <div className="py-20 text-center text-sm text-[#78716C]">
            Select a note on the left or click New to create an offline classroom note.
          </div>
        )}
      </SurfaceCard>

      {lightboxSrc && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-[#1C1917]/75 p-6 backdrop-blur-sm"
          onClick={() => setLightboxSrc(null)}
        >
          <div className="relative max-h-[88vh] max-w-4xl overflow-hidden rounded-2xl bg-white p-2 shadow-2xl">
            <button
              onClick={() => setLightboxSrc(null)}
              className="absolute right-3 top-3 rounded-full bg-white/90 p-1.5 text-[#1C1917] shadow"
            >
              <X className="h-4 w-4" />
            </button>
            <img src={lightboxSrc} alt="Attachment" className="max-h-[82vh] rounded-xl object-contain" />
          </div>
        </div>
      )}
        </div>
      )}

      {zoomVisualIdx !== null && noteVisuals.length > 0 && (
        <VisualZoomLightbox
          visuals={noteVisuals}
          activeIndex={zoomVisualIdx}
          onChangeIndex={setZoomVisualIdx}
          onClose={() => setZoomVisualIdx(null)}
        />
      )}
    </div>
  );
}
