import type { Assessment, LabAssignment, Subject } from '../types';

export type GradingSlab = 'SPPU_80_O' | 'STRICT_90_O';

export interface GradeResult {
  letter: 'O' | 'A+' | 'A' | 'B+' | 'B' | 'C' | 'P' | 'F';
  gradePoints: number;
  label: string;
}

export interface CourseEvaluationSummary {
  subjectId: string;
  courseCode: string;
  title: string;
  theoryCredits: number;
  practicalCredits: number;
  theoryInternal: number;
  theoryExternal: number;
  theoryTotal: number;
  theoryPassed: boolean;
  theoryGrade: GradeResult;
  practicalWorkbookScaled10: number | null;
  practicalInternal: number | null;
  practicalExternal: number | null;
  practicalTotal: number | null;
  practicalPassed: boolean;
  practicalGrade: GradeResult | null;
}

export interface SemesterSgpaReport {
  slab: GradingSlab;
  totalGradedCredits: number;
  sgpa: number;
  overallPct: number;
  overallGrade: GradeResult;
  courses: CourseEvaluationSummary[];
  marksNeededForO: Array<{
    subjectId: string;
    courseCode: string;
    title: string;
    currentLocked: number;
    remainingMax: number;
    neededRemainingForO: number;
    achievable: boolean;
  }>;
}

/**
 * Converts percentage (0..100) into CBCS Grade Letter & 10-point Grade Points.
 * Supports both SPPU Autonomous 80%+ = O and Strict NEP 90%+ = O slabs.
 */
export function percentageToGrade(
  pct: number,
  passedBoth: boolean,
  slab: GradingSlab = 'SPPU_80_O',
): GradeResult {
  if (!passedBoth || pct < 40) {
    return { letter: 'F', gradePoints: 0, label: 'Fail' };
  }
  if (slab === 'SPPU_80_O') {
    if (pct >= 80) return { letter: 'O', gradePoints: 10, label: 'Outstanding' };
    if (pct >= 70) return { letter: 'A+', gradePoints: 9, label: 'Excellent' };
    if (pct >= 60) return { letter: 'A', gradePoints: 8, label: 'Very Good' };
    if (pct >= 55) return { letter: 'B+', gradePoints: 7, label: 'Good' };
    if (pct >= 50) return { letter: 'B', gradePoints: 6, label: 'Above Average' };
    if (pct >= 45) return { letter: 'C', gradePoints: 5, label: 'Average' };
    return { letter: 'P', gradePoints: 4, label: 'Pass' };
  }
  // Strict UGC NEP 2020 10-point scale
  if (pct >= 90) return { letter: 'O', gradePoints: 10, label: 'Outstanding' };
  if (pct >= 80) return { letter: 'A+', gradePoints: 9, label: 'Excellent' };
  if (pct >= 70) return { letter: 'A', gradePoints: 8, label: 'Very Good' };
  if (pct >= 60) return { letter: 'B+', gradePoints: 7, label: 'Good' };
  if (pct >= 55) return { letter: 'B', gradePoints: 6, label: 'Above Average' };
  if (pct >= 50) return { letter: 'C', gradePoints: 5, label: 'Average' };
  return { letter: 'P', gradePoints: 4, label: 'Pass' };
}

/**
 * Scales individual 0..5 lab workbook assignments into the official 10-mark (or custom scale) component.
 */
export function computeWorkbookScaledScore(
  assignments: LabAssignment[],
  targetScale = 10,
): { rawSum: number; rawMax: number; scaled: number; gradedCount: number } {
  const active = assignments.filter((a) => !a.deletedAt);
  if (active.length === 0) {
    return { rawSum: 0, rawMax: 0, scaled: 0, gradedCount: 0 };
  }
  let rawSum = 0;
  let rawMax = 0;
  let gradedCount = 0;
  for (const a of active) {
    rawMax += a.maxMarks;
    if (a.marksScored !== null && a.marksScored !== undefined) {
      rawSum += Math.min(a.maxMarks, Math.max(0, a.marksScored));
      gradedCount += 1;
    }
  }
  const scaled = rawMax > 0 ? Number(((rawSum / rawMax) * targetScale).toFixed(2)) : 0;
  return { rawSum, rawMax, scaled, gradedCount };
}

/**
 * Computes exact MES Abasaheb Garware College 50-mark (25 CA + 25 SEE, separate 40% = 10/25 passing)
 * evaluation & SGPA report across all graded subjects in a semester.
 */
export function computeSemesterSgpa(
  subjects: Subject[],
  assessments: Assessment[],
  labAssignments: LabAssignment[],
  slab: GradingSlab = 'SPPU_80_O',
): SemesterSgpaReport {
  const activeSubjects = subjects.filter((s) => !s.deletedAt && s.isGraded);
  const activeAssessments = assessments.filter((a) => !a.deletedAt);
  const courses: CourseEvaluationSummary[] = [];
  const marksNeededForO: SemesterSgpaReport['marksNeededForO'] = [];

  let weightedGpSum = 0;
  let totalGradedCredits = 0;
  let totalMarksScored = 0;
  let totalMarksMax = 0;
  const oThresholdMarks = slab === 'SPPU_80_O' ? 40 : 45; // out of 50

  for (const sub of activeSubjects) {
    const subAssess = activeAssessments.filter((a) => a.subjectId === sub.id);
    const subLabs = labAssignments.filter((l) => !l.deletedAt && l.subjectId === sub.id);

    const getScore = (type: Assessment['componentType']) => {
      const found = subAssess.find((a) => a.componentType === type);
      return found?.scoredMarks ?? 0;
    };

    // Theory 50-mark calculation (25 CA = 10 Test + 15 Other; 25 SEE)
    const caTest = getScore('CA_TEST_10');
    const caOther = getScore('CA_OTHER_15');
    const see = getScore('SEE_25');
    const theoryInternal = Number((caTest + caOther).toFixed(2));
    const theoryExternal = Number(see.toFixed(2));
    const theoryTotal = Number((theoryInternal + theoryExternal).toFixed(2));
    const theoryPassed = theoryInternal >= 10 && theoryExternal >= 10;
    const theoryPct = (theoryTotal / 50) * 100;
    const theoryGrade = percentageToGrade(theoryPct, theoryPassed, slab);

    // SEC (e.g., Web Designing 1+1 = 2 credits combined into one 50-mark paper) vs 2+2 separate practical
    const hasSeparatePractical = sub.creditsPractical >= 2;
    const theoryWeightCredits = hasSeparatePractical
      ? sub.creditsTheory
      : sub.creditsTheory + sub.creditsPractical;

    weightedGpSum += theoryGrade.gradePoints * theoryWeightCredits;
    totalGradedCredits += theoryWeightCredits;
    totalMarksScored += theoryTotal;
    totalMarksMax += 50;

    // Locked marks vs remaining open marks for O-Grade coaching
    const lockedTheoryMarks = subAssess
      .filter(
        (a) =>
          (a.componentType === 'CA_TEST_10' ||
            a.componentType === 'CA_OTHER_15' ||
            a.componentType === 'SEE_25') &&
          a.isLocked,
      )
      .reduce((acc, a) => acc + (a.scoredMarks ?? 0), 0);
    const lockedTheoryMax = subAssess
      .filter(
        (a) =>
          (a.componentType === 'CA_TEST_10' ||
            a.componentType === 'CA_OTHER_15' ||
            a.componentType === 'SEE_25') &&
          a.isLocked,
      )
      .reduce((acc, a) => acc + a.maxMarks, 0);
    const remainingMax = Math.max(0, 50 - lockedTheoryMax);
    const neededRemainingForO = Math.max(0, oThresholdMarks - lockedTheoryMarks);

    marksNeededForO.push({
      subjectId: sub.id,
      courseCode: sub.courseCode,
      title: sub.shortName,
      currentLocked: lockedTheoryMarks,
      remainingMax,
      neededRemainingForO,
      achievable: neededRemainingForO <= remainingMax,
    });

    let practicalWorkbookScaled10: number | null = null;
    let practicalInternal: number | null = null;
    let practicalExternal: number | null = null;
    let practicalTotal: number | null = null;
    let practicalPassed = true;
    let practicalGrade: GradeResult | null = null;

    if (hasSeparatePractical) {
      const wbAssess = subAssess.find((a) => a.componentType === 'LAB_WORKBOOK_10');
      const wbFromLabs = computeWorkbookScaledScore(subLabs, 10);
      practicalWorkbookScaled10 =
        wbAssess?.scoredMarks !== null && wbAssess?.scoredMarks !== undefined
          ? wbAssess.scoredMarks
          : wbFromLabs.scaled;

      const labIntTest = getScore('LAB_INTERNAL_15');
      practicalInternal = Number((practicalWorkbookScaled10 + labIntTest).toFixed(2));
      practicalExternal = Number(getScore('LAB_EXTERNAL_25').toFixed(2));
      practicalTotal = Number((practicalInternal + practicalExternal).toFixed(2));
      practicalPassed = practicalInternal >= 10 && practicalExternal >= 10;
      const pracPct = (practicalTotal / 50) * 100;
      practicalGrade = percentageToGrade(pracPct, practicalPassed, slab);

      weightedGpSum += practicalGrade.gradePoints * sub.creditsPractical;
      totalGradedCredits += sub.creditsPractical;
      totalMarksScored += practicalTotal;
      totalMarksMax += 50;
    }

    courses.push({
      subjectId: sub.id,
      courseCode: sub.courseCode,
      title: sub.title,
      theoryCredits: sub.creditsTheory,
      practicalCredits: sub.creditsPractical,
      theoryInternal,
      theoryExternal,
      theoryTotal,
      theoryPassed,
      theoryGrade,
      practicalWorkbookScaled10,
      practicalInternal,
      practicalExternal,
      practicalTotal,
      practicalPassed,
      practicalGrade,
    });
  }

  const sgpa =
    totalGradedCredits > 0 ? Number((weightedGpSum / totalGradedCredits).toFixed(2)) : 0;
  const overallPct =
    totalMarksMax > 0 ? Number(((totalMarksScored / totalMarksMax) * 100).toFixed(2)) : 0;
  const allPassed = courses.every((c) => c.theoryPassed && c.practicalPassed);
  const overallGrade = percentageToGrade(overallPct, allPassed, slab);

  return {
    slab,
    totalGradedCredits,
    sgpa,
    overallPct,
    overallGrade,
    courses,
    marksNeededForO,
  };
}

/**
 * Attendance 75% mandatory rule helper (covers lectures, practicals, and Wednesday PT).
 */
export function computeAttendanceStats(present: number, totalConducted: number, minPct = 75) {
  const pct = totalConducted > 0 ? Number(((present / totalConducted) * 100).toFixed(1)) : 100;
  const safeToMiss =
    totalConducted > 0
      ? Math.max(0, Math.floor((present * 100) / minPct - totalConducted))
      : 0;
  const neededToReachMin =
    pct >= minPct
      ? 0
      : Math.max(
          0,
          Math.ceil((minPct * totalConducted - 100 * present) / (100 - minPct)),
        );
  return {
    present,
    totalConducted,
    pct,
    isSafe: pct >= minPct,
    safeToMiss,
    neededToReachMin,
  };
}

export const PT_SEM1_TOTAL_SESSIONS = 15;
export const PT_SEM1_MIN_BASELINE = 10;

export interface PtAttendanceSummary {
  attended: number;
  missed: number;
  loggedTotal: number;
  totalBase: number;
  minBaseline: number;
  remainingToBaseline: number;
  remainingSessions: number;
  maxAbsencesAllowed: number;
  absencesLeft: number;
  baselineMet: boolean;
  isAtRisk: boolean;
  progressToBaselinePct: number;
  progressOfBasePct: number;
}

/**
 * Physical Education (P.E. / Wednesday P.T.) Semester I attendance model:
 * - Total semester base: 15 sessions
 * - Qualifying minimum baseline: 10 sessions (max 5 absences allowed)
 */
export function computePtAttendanceStats(
  attended: number,
  missed = 0,
  totalBase = PT_SEM1_TOTAL_SESSIONS,
  minBaseline = PT_SEM1_MIN_BASELINE,
): PtAttendanceSummary {
  const safeAttended = Math.max(0, attended);
  const safeMissed = Math.max(0, missed);
  const loggedTotal = safeAttended + safeMissed;
  const remainingToBaseline = Math.max(0, minBaseline - safeAttended);
  const remainingSessions = Math.max(0, totalBase - loggedTotal);
  const maxAbsencesAllowed = Math.max(0, totalBase - minBaseline);
  const absencesLeft = Math.max(0, maxAbsencesAllowed - safeMissed);
  const baselineMet = safeAttended >= minBaseline;
  const isAtRisk = !baselineMet && safeAttended + remainingSessions < minBaseline;
  const progressToBaselinePct = Math.min(
    100,
    Math.round((safeAttended / Math.max(1, minBaseline)) * 100),
  );
  const progressOfBasePct = Math.min(
    100,
    Math.round((safeAttended / Math.max(1, totalBase)) * 100),
  );

  return {
    attended: safeAttended,
    missed: safeMissed,
    loggedTotal,
    totalBase,
    minBaseline,
    remainingToBaseline,
    remainingSessions,
    maxAbsencesAllowed,
    absencesLeft,
    baselineMet,
    isAtRisk,
    progressToBaselinePct,
    progressOfBasePct,
  };
}
