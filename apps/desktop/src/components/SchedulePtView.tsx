import { Check, Dumbbell, RotateCcw, X } from 'lucide-react';
import {
  computeAttendanceStats,
  computePtAttendanceStats,
  type AppDatabaseSnapshot,
  type AttendanceStatus,
  type DayOfWeek,
} from '@bca/core';
import { SectionHeader, StatusBadge, SurfaceCard } from './ui/Primitives';

interface Props {
  db: AppDatabaseSnapshot;
  selectedBatch: string;
  onChangeBatch: (b: string) => void;
  onLogAttendance: (
    subjectId: string,
    dateIso: string,
    slotType: 'lecture' | 'practical' | 'pt',
    status: AttendanceStatus,
  ) => void;
  onUndoPtAttendance: () => void;
}

const DAYS: DayOfWeek[] = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
const BATCHES = ['B1', 'B2', 'B3', 'B4', 'B5', 'B6'];

export function SchedulePtView({
  db,
  selectedBatch,
  onChangeBatch,
  onLogAttendance,
  onUndoPtAttendance,
}: Props) {
  const todayIso = new Date().toISOString().slice(0, 10);
  const subMap = new Map(db.subjects.map((s) => [s.id, s]));
  const ptLogs = db.attendanceLogs.filter(
    (l) => !l.deletedAt && l.subjectId === 'sub-pt' && l.status !== 'cancelled' && l.status !== 'holiday',
  );
  const ptStats = computePtAttendanceStats(
    ptLogs.filter((l) => l.status === 'present').length,
    ptLogs.filter((l) => l.status === 'absent').length,
  );

  return (
    <div className="space-y-6">
      {/* Row 1: Balanced 8 / 4 Split — Wednesday PT (15 Base / 10 Baseline) Card + Batch Selector */}
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-12 items-stretch">
        <SurfaceCard className="flex flex-col justify-between gap-4 border-[#F0CFC0] bg-[#FAEDE7]/45 lg:col-span-8">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div className="flex items-center gap-3.5">
              <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-[#FAEDE7] text-[#B2542D]">
                <Dumbbell className="h-5 w-5" />
              </div>
              <div>
                <div className="flex flex-wrap items-center gap-2">
                  <h2 className="text-base font-bold text-[#1C1917]">
                    Physical Education (P.E.) — Semester I
                  </h2>
                  <StatusBadge tone={ptStats.baselineMet ? 'moss' : ptStats.isAtRisk ? 'brick' : 'clay'}>
                    {ptStats.attended} / {ptStats.totalBase} Base • Min {ptStats.minBaseline} Required
                  </StatusBadge>
                </div>
                <p className="mt-0.5 text-xs text-[#57534E]">
                  {ptStats.baselineMet
                    ? `Qualifying baseline (${ptStats.minBaseline}/${ptStats.totalBase}) reached! ${ptStats.remainingSessions} sessions left in Sem I.`
                    : `${ptStats.attended} of ${ptStats.minBaseline} baseline completed • Need ${ptStats.remainingToBaseline} more present (max ${ptStats.absencesLeft} absences left of ${ptStats.maxAbsencesAllowed}).`}
                </p>
              </div>
            </div>
            <div className="flex flex-wrap gap-2">
              <button
                disabled={ptStats.loggedTotal >= ptStats.totalBase}
                onClick={() => onLogAttendance('sub-pt', todayIso, 'pt', 'present')}
                className="inline-flex items-center gap-1 rounded-lg bg-[#2D4F38] px-3.5 py-2 text-xs font-semibold text-white hover:bg-[#223D2B] disabled:opacity-45"
              >
                <Check className="h-3.5 w-3.5" /> +1 Present
              </button>
              <button
                disabled={ptStats.loggedTotal >= ptStats.totalBase}
                onClick={() => onLogAttendance('sub-pt', todayIso, 'pt', 'absent')}
                className="inline-flex items-center gap-1 rounded-lg border border-[#F0CECC] bg-white px-3 py-2 text-xs font-semibold text-[#8C2D28] hover:bg-[#FBECEB] disabled:opacity-45"
              >
                <X className="h-3.5 w-3.5" /> +1 Missed
              </button>
              <button
                disabled={ptStats.loggedTotal === 0}
                onClick={onUndoPtAttendance}
                title="Undo last P.E. entry"
                className="inline-flex items-center gap-1 rounded-lg border border-[#E6E1D6] bg-white px-2.5 py-2 text-xs font-medium text-[#57534E] hover:bg-[#FAF8F4] disabled:opacity-40"
              >
                <RotateCcw className="h-3.5 w-3.5" /> Undo
              </button>
            </div>
          </div>

          {/* 15-Session Base Bar with 10-Session Qualifying Marker */}
          <div>
            <div className="mb-1 flex items-center justify-between font-mono text-[10.5px] text-[#57534E] tabular-nums">
              <span>0</span>
              <span className="font-semibold text-[#2D4F38]">Baseline: {ptStats.minBaseline} / {ptStats.totalBase}</span>
              <span>Base: {ptStats.totalBase}</span>
            </div>
            <div className="relative h-2.5 w-full overflow-hidden rounded-full bg-[#EFECE4]">
              <div
                className={`h-full rounded-full transition-all duration-300 ${
                  ptStats.baselineMet ? 'bg-[#2D4F38]' : 'bg-[#B2542D]'
                }`}
                style={{ width: `${ptStats.progressOfBasePct}%` }}
              />
              <div
                className="absolute bottom-0 top-0 w-[2px] bg-[#2D4F38]"
                style={{ left: `${Math.round((ptStats.minBaseline / ptStats.totalBase) * 100)}%` }}
                title="10-session qualifying baseline"
              />
            </div>
            <div className="mt-1.5 flex flex-wrap justify-between gap-2 text-[11px] text-[#78716C] tabular-nums">
              <span>Present: <strong className="text-[#1C1917]">{ptStats.attended}</strong> • Missed: <strong className="text-[#1C1917]">{ptStats.missed}</strong> • Remaining: <strong className="text-[#1C1917]">{ptStats.remainingSessions}</strong></span>
              <span>Uniform: Track Suit & Sports Shoes • P.T. Project Book compulsory</span>
            </div>
          </div>
        </SurfaceCard>

        <SurfaceCard className="flex flex-col justify-between lg:col-span-4">
          <div>
            <div className="text-[11px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
              FY BCA Div A Practical Batch
            </div>
            <p className="mt-0.5 text-xs text-[#78716C]">
              Filters afternoon practical slots & lab rooms
            </p>
          </div>
          <div className="mt-3 grid grid-cols-6 gap-1.5">
            {BATCHES.map((b) => (
              <button
                key={b}
                onClick={() => onChangeBatch(b)}
                className={`rounded-lg border py-1.5 text-xs font-semibold transition ${
                  selectedBatch === b
                    ? 'border-[#2D4F38] bg-[#2D4F38] text-white'
                    : 'border-[#E6E1D6] bg-[#FAF8F4] text-[#57534E] hover:bg-[#EFECE4]'
                }`}
              >
                {b}
              </button>
            ))}
          </div>
        </SurfaceCard>
      </div>

      {/* Row 2: Symmetrical 6-Column Mon–Sat Academic Timetable */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3 items-stretch">
        {DAYS.map((day) => {
          const slots = db.timetableSlots
            .filter(
              (s) =>
                !s.deletedAt &&
                s.dayOfWeek === day &&
                (s.batch === 'ALL' || s.batch === selectedBatch),
            )
            .sort((a, b) => a.startTime.localeCompare(b.startTime));
          return (
            <SurfaceCard
              key={day}
              className={`flex flex-col ${day === 'Wed' ? 'border-[#F0CFC0]' : ''}`}
            >
              <div className="mb-3 flex items-center justify-between border-b border-[#EFECE4] pb-2.5">
                <span className="text-sm font-bold text-[#1C1917]">{day}</span>
                {day === 'Wed' ? (
                  <StatusBadge tone="clay">Wednesday P.T.</StatusBadge>
                ) : (
                  <span className="font-mono text-[11px] text-[#8A8279]">
                    {slots.length} {slots.length === 1 ? 'slot' : 'slots'}
                  </span>
                )}
              </div>
              <div className="space-y-2">
                {slots.map((s) => {
                  const sub = subMap.get(s.subjectId);
                  return (
                    <div
                      key={s.id}
                      className="rounded-lg border border-[#EFECE4] bg-[#FAF8F4] px-3 py-2.5"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-sm font-semibold text-[#1C1917]">{sub?.shortName}</span>
                        <span className="font-mono text-[11px] text-[#57534E] tabular-nums">
                          {s.startTime}–{s.endTime}
                        </span>
                      </div>
                      <div className="mt-1.5 flex items-center justify-between text-[11px] text-[#78716C]">
                        <span className="truncate">{s.venue}</span>
                        <div className="flex shrink-0 gap-1">
                          <button
                            onClick={() => onLogAttendance(s.subjectId, todayIso, s.slotType, 'present')}
                            className="rounded border border-[#CDE0D2] bg-[#EBF2ED] px-1.5 py-0.5 font-semibold text-[#223D2B] hover:bg-[#D9EADF]"
                          >
                            P
                          </button>
                          <button
                            onClick={() => onLogAttendance(s.subjectId, todayIso, s.slotType, 'absent')}
                            className="rounded border border-[#F0CECC] bg-[#FBECEB] px-1.5 py-0.5 font-semibold text-[#8C2D28] hover:bg-[#F6DCDA]"
                          >
                            A
                          </button>
                        </div>
                      </div>
                    </div>
                  );
                })}
                {slots.length === 0 && (
                  <p className="py-4 text-center text-xs text-[#8A8279]">
                    No slots scheduled for Batch {selectedBatch}
                  </p>
                )}
              </div>
            </SurfaceCard>
          );
        })}
      </div>

      {/* Row 3: 75% Mandatory Attendance Ledger Table */}
      <SurfaceCard padded={false} className="overflow-hidden">
        <div className="px-5 py-4">
          <SectionHeader
            title="75% Mandatory Attendance Ledger (All Subjects + Wednesday P.T.)"
            subtitle="Per Prospectus p. 6: Minimum 75% attendance is compulsory across lectures, practicals, and P.T."
          />
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm tabular-nums">
            <thead>
              <tr className="border-y border-[#E6E1D6] bg-[#FAF8F4] text-[11px] font-semibold uppercase tracking-[0.05em] text-[#78716C]">
                <th className="px-5 py-2.5">Code</th>
                <th className="px-5 py-2.5">Subject</th>
                <th className="px-5 py-2.5 text-right">Attended</th>
                <th className="px-5 py-2.5 text-right">Percentage</th>
                <th className="px-5 py-2.5 text-right">Guidance</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#F0ECE3]">
              {db.subjects.map((sub) => {
                const logs = db.attendanceLogs.filter(
                  (l) => !l.deletedAt && l.subjectId === sub.id && l.status !== 'cancelled' && l.status !== 'holiday',
                );
                const present = logs.filter((l) => l.status === 'present').length;
                if (sub.id === 'sub-pt') {
                  const pt = computePtAttendanceStats(
                    present,
                    logs.filter((l) => l.status === 'absent').length,
                  );
                  return (
                    <tr key={sub.id} className="bg-[#FAEDE7]/25 hover:bg-[#FAEDE7]/45">
                      <td className="px-5 py-3 font-mono text-xs text-[#57534E]">{sub.courseCode}</td>
                      <td className="px-5 py-3 font-semibold text-[#1C1917]">
                        {sub.shortName} <span className="font-mono text-[10.5px] font-normal text-[#78716C]">(Base 15 / Min 10)</span>
                      </td>
                      <td className="px-5 py-3 text-right font-semibold text-[#1C1917]">
                        {pt.attended} / {pt.totalBase}
                      </td>
                      <td className="px-5 py-3 text-right">
                        <StatusBadge tone={pt.baselineMet ? 'moss' : pt.isAtRisk ? 'brick' : 'clay'}>
                          {pt.baselineMet ? 'Qualified' : `${pt.attended}/${pt.minBaseline} Min`}
                        </StatusBadge>
                      </td>
                      <td className="px-5 py-3 text-right text-xs text-[#57534E]">
                        {pt.baselineMet
                          ? `Baseline met (${pt.remainingSessions} sessions left)`
                          : `Attend ${pt.remainingToBaseline} more of ${pt.remainingSessions} left (max ${pt.absencesLeft} misses)`}
                      </td>
                    </tr>
                  );
                }
                const st = computeAttendanceStats(present, logs.length, 75);
                return (
                  <tr key={sub.id} className="hover:bg-[#FAF8F4]/70">
                    <td className="px-5 py-3 font-mono text-xs text-[#57534E]">{sub.courseCode}</td>
                    <td className="px-5 py-3 font-medium text-[#1C1917]">{sub.shortName}</td>
                    <td className="px-5 py-3 text-right text-[#57534E]">
                      {present} / {logs.length}
                    </td>
                    <td className="px-5 py-3 text-right">
                      <StatusBadge tone={logs.length === 0 ? 'neutral' : st.isSafe ? 'moss' : 'brick'}>
                        {logs.length ? `${st.pct}%` : 'No logs'}
                      </StatusBadge>
                    </td>
                    <td className="px-5 py-3 text-right text-xs text-[#57534E]">
                      {logs.length === 0
                        ? 'Log classes above'
                        : st.isSafe
                          ? `Safe to miss: ${st.safeToMiss}`
                          : `Attend next ${st.neededToReachMin} consecutively`}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </SurfaceCard>
    </div>
  );
}
