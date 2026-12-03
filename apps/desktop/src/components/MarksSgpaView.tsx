import { useState } from 'react';
import { Award, Lock, Unlock } from 'lucide-react';
import {
  computeSemesterSgpa,
  type AppDatabaseSnapshot,
  type GradingSlab,
} from '@bca/core';
import { SegmentedControl, StatusBadge, SurfaceCard } from './ui/Primitives';

interface Props {
  db: AppDatabaseSnapshot;
  onUpdateMarks: (assessmentId: string, marks: number | null, isLocked?: boolean) => void;
}

export function MarksSgpaView({ db, onUpdateMarks }: Props) {
  const [slab, setSlab] = useState<GradingSlab>('SPPU_80_O');
  const report = computeSemesterSgpa(db.subjects, db.assessments, db.labAssignments, slab);

  return (
    <div className="space-y-6">
      {/* Top Symmetrical Summary Bar */}
      <SurfaceCard className="flex flex-wrap items-center justify-between gap-4 p-6">
        <div className="flex items-center gap-4">
          <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-[#FBF4E4] text-[#9A6B16]">
            <Award className="h-6 w-6" />
          </div>
          <div>
            <div className="text-[11px] font-semibold uppercase tracking-[0.06em] text-[#78716C]">
              MES Abasaheb Garware College • 25 CA + 25 SEE (Separate 40% = 10/25 Passing)
            </div>
            <div className="mt-1 flex flex-wrap items-baseline gap-3 tabular-nums">
              <span className="text-3xl font-bold tracking-tight text-[#1C1917]">
                {report.sgpa.toFixed(2)} SGPA
              </span>
              <StatusBadge tone="moss">
                Grade {report.overallGrade.letter} — {report.overallGrade.label}
              </StatusBadge>
              <span className="text-sm text-[#57534E]">
                {report.overallPct}% • {report.totalGradedCredits} Credits
              </span>
            </div>
          </div>
        </div>

        <SegmentedControl
          value={slab}
          onChange={setSlab}
          options={[
            { value: 'SPPU_80_O', label: 'SPPU Standard (80%+ = O)' },
            { value: 'STRICT_90_O', label: 'Strict NEP (90%+ = O)' },
          ]}
        />
      </SurfaceCard>

      {/* Symmetrical Grouped Ledger Grids (Matched Card Heights Per Row) */}
      {[
        {
          heading: 'Major & Core Lab Subjects (Theory + Practical — 4 Credits)',
          items: report.courses.filter((c) => c.practicalTotal !== null),
          cols: 'xl:grid-cols-3',
        },
        {
          heading: 'Skill, Ability & Value Subjects (Theory Only — 2 Credits)',
          items: report.courses.filter((c) => c.practicalTotal === null),
          cols: 'xl:grid-cols-2',
        },
      ].map((group) => (
        <div key={group.heading} className="space-y-3">
          <div className="px-0.5 text-[11px] font-semibold uppercase tracking-[0.07em] text-[#78716C]">
            {group.heading}
          </div>
          <div className={`grid grid-cols-1 gap-5 ${group.cols} items-stretch`}>
            {group.items.map((course) => {
              const subAssess = db.assessments.filter(
                (a) => !a.deletedAt && a.subjectId === course.subjectId,
              );
              return (
                <SurfaceCard key={course.subjectId} className="flex flex-col justify-between">
                  <div>
                    <div className="flex items-start justify-between gap-3 border-b border-[#EFECE4] pb-3.5">
                      <div>
                        <span className="font-mono text-xs font-semibold text-[#2D4F38]">
                          {course.courseCode}
                        </span>
                        <h3 className="mt-0.5 text-sm font-bold text-[#1C1917]">{course.title}</h3>
                      </div>
                      <div className="shrink-0 space-y-1 text-right tabular-nums">
                        <div className="flex items-center justify-end gap-1.5 text-xs font-semibold text-[#1C1917]">
                          <span>Th {course.theoryTotal}/50</span>
                          <StatusBadge tone={course.theoryPassed ? 'moss' : 'brick'}>
                            {course.theoryGrade.letter}
                          </StatusBadge>
                        </div>
                        {course.practicalTotal !== null && course.practicalGrade && (
                          <div className="flex items-center justify-end gap-1.5 text-xs font-medium text-[#57534E]">
                            <span>Pr {course.practicalTotal}/50</span>
                            <StatusBadge tone={course.practicalPassed ? 'slate' : 'brick'}>
                              {course.practicalGrade.letter}
                            </StatusBadge>
                          </div>
                        )}
                      </div>
                    </div>

                    <div className="mt-4 space-y-3">
                      {subAssess.map((a) => (
                        <div key={a.id} className="space-y-1">
                          <div className="flex items-center justify-between text-xs">
                            <span className="flex items-center gap-1.5 text-[#57534E]">
                              <button
                                onClick={() => onUpdateMarks(a.id, a.scoredMarks, !a.isLocked)}
                                title={a.isLocked ? 'Unlock score' : 'Lock official score'}
                                className="text-[#8A8279] hover:text-[#1C1917]"
                              >
                                {a.isLocked ? (
                                  <Lock className="h-3.5 w-3.5 text-[#9A6B16]" />
                                ) : (
                                  <Unlock className="h-3.5 w-3.5" />
                                )}
                              </button>
                              <span className="font-medium text-[#292524]">{a.title}</span>
                            </span>
                            <span className="shrink-0 whitespace-nowrap font-mono font-semibold text-[#1C1917] tabular-nums">
                              {a.scoredMarks ?? 0} / {a.maxMarks}
                            </span>
                          </div>
                          <input
                            type="range"
                            min={0}
                            max={a.maxMarks}
                            step={0.5}
                            value={a.scoredMarks ?? 0}
                            onChange={(e) => onUpdateMarks(a.id, Number(e.target.value))}
                            className="h-1.5 w-full cursor-pointer accent-[#2D4F38]"
                          />
                        </div>
                      ))}
                    </div>
                  </div>
                </SurfaceCard>
              );
            })}
          </div>
        </div>
      ))}
    </div>
  );
}
