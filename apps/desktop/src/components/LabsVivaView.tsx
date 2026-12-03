import { useMemo, useState } from 'react';
import { Camera, CheckCircle2, Eye, HelpCircle, Image as ImageIcon, Images, X } from 'lucide-react';
import {
  computeWorkbookScaledScore,
  getVisualById,
  type AppDatabaseSnapshot,
  type LabAssignment,
  type LabSignedStatus,
  type VisualAssetMeta,
} from '@bca/core';
import {
  SectionHeader,
  SegmentedControl,
  SlideOverDrawer,
  StatCard,
  StatusBadge,
  SurfaceCard,
} from './ui/Primitives';
import { VisualZoomLightbox } from './VisualFigureCard';

interface Props {
  db: AppDatabaseSnapshot;
  onUpdateLab: (
    labId: string,
    patch: Partial<{ marksScored: number | null; signedStatus: LabSignedStatus; codeOrNotes: string }>,
  ) => void;
  onAttachPhoto: (ownerType: 'lab_assignment', ownerId: string, file: File, caption: string) => Promise<unknown>;
}

export function LabsVivaView({ db, onUpdateLab, onAttachPhoto }: Props) {
  const labSubOptions = useMemo(
    () =>
      db.subjects
        .filter((s) => db.labAssignments.some((l) => !l.deletedAt && l.subjectId === s.id))
        .map((s) => ({
          value: s.id,
          label: `${s.shortName} (${db.labAssignments.filter((l) => !l.deletedAt && l.subjectId === s.id).length})`,
        })),
    [db.subjects, db.labAssignments],
  );
  const [activeSubId, setActiveSubId] = useState(labSubOptions[0]?.value ?? 'sub-c');
  const [vivaLab, setVivaLab] = useState<LabAssignment | null>(null);
  const [revealed, setRevealed] = useState<Record<number, boolean>>({});
  const [lightboxSrc, setLightboxSrc] = useState<string | null>(null);
  const [labVisualDeck, setLabVisualDeck] = useState<{
    visuals: VisualAssetMeta[];
    index: number;
  } | null>(null);

  const labs = useMemo(
    () =>
      db.labAssignments
        .filter((l) => !l.deletedAt && l.subjectId === activeSubId)
        .sort((a, b) => a.assignmentNo - b.assignmentNo),
    [db.labAssignments, activeSubId],
  );

  const activeSubject = db.subjects.find((s) => s.id === activeSubId);
  const scaled10 = computeWorkbookScaledScore(labs, 10);
  const firstHalf = computeWorkbookScaledScore(
    labs.filter((l) => l.halfGroup === 'first_half'),
    5,
  );
  const secondHalf = computeWorkbookScaledScore(
    labs.filter((l) => l.halfGroup === 'second_half'),
    5,
  );

  return (
    <div className="space-y-6">
      {/* Top Subject Selector */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <SegmentedControl
          options={labSubOptions}
          value={activeSubId}
          onChange={(v) => setActiveSubId(v)}
        />
        <span className="font-mono text-xs text-[#78716C]">
          {activeSubject?.practicalCode} • {activeSubject?.teacherName}
        </span>
      </div>

      {/* Symmetrical 3-Column Recovery KPI Strip */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-3 items-stretch">
        <StatCard
          label="Workbook Scaled Score"
          value={`${scaled10.scaled} / 10`}
          sublabel={`Raw ${scaled10.rawSum}/${scaled10.rawMax} (${scaled10.gradedCount}/${labs.length} graded)`}
          icon={<CheckCircle2 className="h-4 w-4" />}
          progressPct={(scaled10.scaled / 10) * 100}
          accent="moss"
        />
        <StatCard
          label="First Half Average"
          value={firstHalf.gradedCount ? `${firstHalf.scaled} / 5` : 'Pending'}
          sublabel="Assignments in 1st half (already signed or ongoing)"
          icon={<HelpCircle className="h-4 w-4" />}
          progressPct={(firstHalf.scaled / 5) * 100}
          accent="ochre"
        />
        <StatCard
          label="Second Half Recovery Target"
          value={secondHalf.gradedCount ? `${secondHalf.scaled} / 5` : 'Target 4.5 / 5'}
          sublabel="Use 2-Min Viva Drawer before walking up to sign"
          icon={<Eye className="h-4 w-4" />}
          progressPct={(secondHalf.scaled / 5) * 100}
          accent="clay"
        />
      </div>

      {/* Commercial Assignment Completion Sheet Ledger */}
      <SurfaceCard padded={false} className="overflow-hidden">
        <div className="px-5 py-4">
          <SectionHeader
            title={`${activeSubject?.shortName} — Official Assignment Completion Sheet`}
            subtitle="Mirrors your physical college workbook index (0–5 continuous assessment marks + offline photo proof + 2-Minute Signing Viva)"
          />
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-y border-[#E6E1D6] bg-[#FAF8F4] text-[11px] font-semibold uppercase tracking-[0.05em] text-[#78716C]">
                <th className="w-14 px-5 py-2.5">No.</th>
                <th className="px-4 py-2.5">Assignment Title</th>
                <th className="w-28 px-4 py-2.5">Phase</th>
                <th className="w-52 px-4 py-2.5">Marks (0–5)</th>
                <th className="w-32 px-4 py-2.5">Status</th>
                <th className="w-28 px-4 py-2.5">Proof</th>
                <th className="w-32 px-5 py-2.5 text-right">Viva Prep</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#F0ECE3]">
              {labs.map((lab) => {
                const photos = db.attachments.filter(
                  (a) => !a.deletedAt && a.ownerType === 'lab_assignment' && a.ownerId === lab.id,
                );
                return (
                  <tr key={lab.id} className="hover:bg-[#FAF8F4]/70">
                    <td className="px-5 py-3.5 font-mono text-xs font-bold text-[#2D4F38] tabular-nums">
                      #{String(lab.assignmentNo).padStart(2, '0')}
                    </td>
                    <td className="px-4 py-3.5 font-medium text-[#1C1917]">{lab.title}</td>
                    <td className="px-4 py-3.5">
                      <StatusBadge tone={lab.halfGroup === 'second_half' ? 'moss' : 'neutral'}>
                        {lab.halfGroup === 'second_half' ? '2nd Half' : '1st Half'}
                      </StatusBadge>
                    </td>
                    <td className="px-4 py-3.5">
                      <div className="flex items-center gap-1 tabular-nums">
                        {[0, 1, 2, 3, 4, 5].map((m) => (
                          <button
                            key={m}
                            onClick={() => onUpdateLab(lab.id, { marksScored: m, signedStatus: 'signed' })}
                            className={`h-7 w-7 rounded-md border text-xs font-semibold transition ${
                              lab.marksScored === m
                                ? m >= 4
                                  ? 'border-[#2D4F38] bg-[#2D4F38] text-white'
                                  : 'border-[#9A6B16] bg-[#9A6B16] text-white'
                                : 'border-[#E6E1D6] bg-[#FAF8F4] text-[#57534E] hover:border-[#2D4F38]'
                            }`}
                          >
                            {m}
                          </button>
                        ))}
                      </div>
                    </td>
                    <td className="px-4 py-3.5">
                      <select
                        value={lab.signedStatus}
                        onChange={(e) =>
                          onUpdateLab(lab.id, { signedStatus: e.target.value as LabSignedStatus })
                        }
                        className="rounded-md border border-[#E6E1D6] bg-[#FAF8F4] px-2 py-1 text-xs font-medium text-[#1C1917] focus:border-[#2D4F38] focus:outline-none"
                      >
                        <option value="pending">Pending</option>
                        <option value="written">Written</option>
                        <option value="executed">Executed</option>
                        <option value="signed">Signed</option>
                      </select>
                    </td>
                    <td className="px-4 py-3.5">
                      <div className="flex items-center gap-1.5">
                        <label
                          className="inline-flex cursor-pointer items-center gap-1 rounded-md border border-[#E6E1D6] bg-white px-2 py-1 text-xs font-medium text-[#57534E] hover:border-[#2D4F38] hover:text-[#1C1917]"
                          title="Attach photo proof offline"
                        >
                          <Camera className="h-3.5 w-3.5 text-[#2D4F38]" />
                          <input
                            type="file"
                            accept="image/*"
                            className="hidden"
                            onChange={(e) => {
                              const file = e.target.files?.[0];
                              if (file) {
                                void onAttachPhoto(
                                  'lab_assignment',
                                  lab.id,
                                  file,
                                  `${activeSubject?.shortName} #${lab.assignmentNo}`,
                                );
                              }
                            }}
                          />
                        </label>
                        {photos.length > 0 && photos[0].localPath && (
                          <button
                            onClick={() => setLightboxSrc(photos[0].localPath!)}
                            className="inline-flex items-center gap-1 rounded-md border border-[#CDE0D2] bg-[#EBF2ED] px-2 py-1 text-[11px] font-semibold text-[#223D2B]"
                          >
                            <ImageIcon className="h-3 w-3" /> {photos.length}
                          </button>
                        )}
                      </div>
                    </td>
                    <td className="px-3 py-3 text-right">
                      <div className="inline-flex items-center justify-end gap-1.5 whitespace-nowrap">
                        {lab.visualIds && lab.visualIds.length > 0 && (
                          <button
                            onClick={() => {
                              const resolved = (lab.visualIds ?? [])
                                .map((id) => getVisualById(id))
                                .filter((v): v is VisualAssetMeta => Boolean(v));
                              if (resolved.length > 0) {
                                setLabVisualDeck({ visuals: resolved, index: 0 });
                              }
                            }}
                            className="inline-flex items-center gap-1 rounded-md border border-[#CDE0D2] bg-[#EBF2ED] px-2 py-1 text-[11px] font-semibold text-[#223D2B] hover:bg-[#DCEAE0]"
                          >
                            <Images className="h-3 w-3" />
                            Diagrams ({lab.visualIds.length})
                          </button>
                        )}
                        <button
                          onClick={() => {
                            setVivaLab(lab);
                            setRevealed({});
                          }}
                          className="inline-flex items-center gap-1 rounded-md border border-[#E6E1D6] bg-[#FAF8F4] px-2 py-1 text-[11px] font-semibold text-[#1C1917] hover:border-[#2D4F38] hover:bg-[#EBF2ED]"
                        >
                          <HelpCircle className="h-3 w-3 text-[#2D4F38]" />
                          Viva ({lab.vivaQa.length})
                        </button>
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </SurfaceCard>

      {/* Slide-Over 2-Minute Signing Viva Flashcard Drawer */}
      <SlideOverDrawer
        open={!!vivaLab}
        eyebrow="2-Minute Pre-Signing Viva Shield"
        title={vivaLab ? `Assignment #${vivaLab.assignmentNo}: ${vivaLab.title}` : ''}
        onClose={() => setVivaLab(null)}
        footer={
          <div className="flex items-center justify-between">
            <button
              onClick={() => {
                if (!vivaLab) return;
                const all: Record<number, boolean> = {};
                vivaLab.vivaQa.forEach((_, i) => (all[i] = true));
                setRevealed(all);
              }}
              className="rounded-lg border border-[#E6E1D6] bg-[#FAF8F4] px-3 py-1.5 text-xs font-semibold text-[#1C1917] hover:bg-[#EFECE4]"
            >
              Reveal All
            </button>
            <button
              onClick={() => setVivaLab(null)}
              className="rounded-lg bg-[#2D4F38] px-4 py-1.5 text-xs font-semibold text-white hover:bg-[#223D2B]"
            >
              Ready to Sign
            </button>
          </div>
        }
      >
        <div className="space-y-3">
          {vivaLab?.vivaQa.map((item, idx) => {
            const isOpen = !!revealed[idx];
            return (
              <div
                key={idx}
                className="rounded-xl border border-[#E6E1D6] bg-white p-4 shadow-[0_1px_2px_rgba(28,25,23,0.03)]"
              >
                <div className="flex items-start justify-between gap-3">
                  <p className="text-sm font-semibold leading-snug text-[#1C1917]">
                    <span className="mr-1.5 font-mono text-xs text-[#2D4F38]">Q{idx + 1}.</span>
                    {item.q}
                  </p>
                  <button
                    onClick={() => setRevealed((p) => ({ ...p, [idx]: !p[idx] }))}
                    className="shrink-0 rounded-md border border-[#E6E1D6] bg-[#FAF8F4] px-2.5 py-1 text-xs font-medium text-[#57534E] hover:text-[#1C1917]"
                  >
                    {isOpen ? 'Hide' : 'Show'}
                  </button>
                </div>
                {isOpen && (
                  <p className="mt-3 rounded-lg border border-[#CDE0D2] bg-[#EBF2ED] px-3 py-2.5 text-sm leading-relaxed text-[#1C1917]">
                    {item.a}
                  </p>
                )}
              </div>
            );
          })}
        </div>
      </SlideOverDrawer>

      {/* Photo Proof Lightbox */}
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
            <img
              src={lightboxSrc}
              alt="Workbook proof"
              className="max-h-[82vh] rounded-xl object-contain"
            />
          </div>
        </div>
      )}
      {/* Lab Diagrams & IC Pinouts Lightbox */}
      {labVisualDeck && (
        <VisualZoomLightbox
          visuals={labVisualDeck.visuals}
          activeIndex={labVisualDeck.index}
          onChangeIndex={(index) =>
            setLabVisualDeck((prev) => (prev ? { ...prev, index } : null))
          }
          onClose={() => setLabVisualDeck(null)}
        />
      )}
    </div>
  );
}
