import type { WorkbookErrataItem } from './types';

/**
 * Verified Errata found during our page-by-page audit of all 4 official
 * MES Abasaheb Garware College Semester I Practical Workbooks.
 * Surfaced inside Faculty Desk (Teaching & Labs) and Student Lab Details
 * so teachers can brief students and students don't lose viva marks.
 */
export const WORKBOOK_ERRATA: WorkbookErrataItem[] = [
  {
    id: 'errata-math-bfs-dfs-swap',
    subjectId: 'sub-math',
    labId: 'sub-math-lab-08',
    assignmentNo: 8,
    workbookRef: 'MTC-112-PR Official Workbook (Index vs Pages 19–20)',
    severity: 'high',
    printedIssue:
      'The printed Index lists Assignment #8 as BFS and Assignment #9 as DFS, while pages 19–20 print them in swapped order (#8 DFS, #9 BFS).',
    correctedGuidance:
      'Keep your journal index and page headers consistent (BFS uses a Queue FIFO; DFS uses a Stack/Recursion LIFO) and confirm the numbering preference with your batch faculty before signing.',
  },
  {
    id: 'errata-elec-7447-74138',
    subjectId: 'sub-elec',
    labId: 'sub-elec-lab-07',
    assignmentNo: 7,
    workbookRef: 'ELC-114-PR Official Workbook (Experiment #7)',
    severity: 'medium',
    printedIssue:
      'The printed title mentions both IC 74138 and IC 7447 together for BCD-to-7-Segment Display, which confuses students during viva.',
    correctedGuidance:
      'Clarify that IC 7447 is the actual BCD-to-7-Segment Decoder/Driver (active-low outputs for Common Anode display), whereas IC 74138 is a 3-to-8 line binary decoder used separately for demultiplexing/address decoding.',
  },
  {
    id: 'errata-elec-nand-typo',
    subjectId: 'sub-elec',
    labId: 'sub-elec-lab-01',
    assignmentNo: 1,
    workbookRef: 'ELC-114-PR Official Workbook (Logic Gates)',
    severity: 'medium',
    printedIssue:
      'Printed NAND gate truth-table/expression caption contains a minor gate notation typo in some printings.',
    correctedGuidance:
      'Verify exact NAND expression Y = (A·B)\' using IC 7400 (output is LOW only when both inputs A=1 and B=1; HIGH otherwise).',
  },
  {
    id: 'errata-c-formula-notes',
    subjectId: 'sub-c',
    labId: 'sub-c-lab-01',
    assignmentNo: 1,
    workbookRef: 'CA-112-PR Official Workbook (Basic Formula Programs)',
    severity: 'info',
    printedIssue:
      'Several printed C sample snippets omit #include <stdio.h>, use void main(), or write integer division (e.g., 5/9 instead of 5.0/9.0) which evaluates to 0 in GCC.',
    correctedGuidance:
      'Always use int main(void) with return 0;, include <stdio.h>, and use floating-point literals (5.0 / 9.0) when compiling with GCC in Linux lab.',
  },
  {
    id: 'errata-web-jquery-casing',
    subjectId: 'sub-web',
    labId: 'sub-web-lab-08',
    assignmentNo: 8,
    workbookRef: 'SEC-101-CA Official LabBook (Assignment #8)',
    severity: 'info',
    printedIssue:
      'Printed index spells the library "Jquery" and omits the $(document).ready(...) / defer wrapper note.',
    correctedGuidance:
      'Use standard casing "jQuery" and wrap DOM selectors inside $(function() { ... }) or load the script with defer so elements exist before binding events.',
  },
];

export function getErrataForSubject(subjectId: string): WorkbookErrataItem[] {
  if (subjectId === 'ALL' || subjectId === 'all') return WORKBOOK_ERRATA;
  return WORKBOOK_ERRATA.filter((e) => e.subjectId === subjectId);
}

export function getErrataForLab(labId: string): WorkbookErrataItem[] {
  return WORKBOOK_ERRATA.filter((e) => e.labId === labId);
}
