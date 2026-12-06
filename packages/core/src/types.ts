export type SyncableRecord = {
  id: string;
  userId?: string;
  updatedAt: number; // epoch ms UTC
  serverSeq?: number;
  deviceId: string;
  deletedAt?: number | null;
  dirty?: boolean; // local-only flag
};

export type SubjectCategory =
  | 'Major'
  | 'Minor'
  | 'SEC'
  | 'AEC'
  | 'VEC'
  | 'IKS'
  | 'PT';

export type TopicMasteryStatus =
  | 'not_started'
  | 'learning'
  | 'revised'
  | 'exam_ready';

export type LabSignedStatus = 'pending' | 'written' | 'executed' | 'signed';

export type AssessmentComponentType =
  | 'CA_TEST_10'
  | 'CA_OTHER_15'
  | 'SEE_25'
  | 'LAB_WORKBOOK_10'
  | 'LAB_INTERNAL_15'
  | 'LAB_EXTERNAL_25'
  | 'PT_PROJECT'
  | 'PT_EXAM';

export type NoteSourceType =
  | 'classroom'
  | 'official_slide'
  | 'generated_companion'
  | 'exam_cheat_sheet';

export type AttachmentUploadState =
  | 'local_only'
  | 'uploading'
  | 'synced'
  | 'download_pending'
  | 'error';

export type DayOfWeek = 'Mon' | 'Tue' | 'Wed' | 'Thu' | 'Fri' | 'Sat';

export type AttendanceStatus = 'present' | 'absent' | 'cancelled' | 'holiday';

export type McqOptionKey = 'A' | 'B' | 'C' | 'D';

export type CetPaletteState =
  | 'not_visited'
  | 'not_answered'
  | 'answered'
  | 'marked_review'
  | 'answered_marked';

export interface Semester extends SyncableRecord {
  yearNumber: 1 | 2 | 3; // 3-Year BCA Degree (Sem 1..6 only)
  semesterNumber: 1 | 2 | 3 | 4 | 5 | 6;
  academicYear: string;
  title: string;
  isActive: boolean;
  packVersion: string;
}

export interface Subject extends SyncableRecord {
  semesterId: string;
  courseCode: string;
  practicalCode?: string;
  title: string;
  shortName: string;
  category: SubjectCategory;
  creditsTheory: number;
  creditsPractical: number;
  teacherName: string;
  classroom: string;
  colorHex: string;
  isGraded: boolean;
  workbookScaleMax?: number; // e.g., 15 for C, 5 for Web, 10 standard
}

export interface SyllabusUnit extends SyncableRecord {
  subjectId: string;
  unitNumber: number;
  title: string;
  allocatedHours: number;
  sortOrder: number;
}

export interface SyllabusTopic extends SyncableRecord {
  unitId: string;
  subjectId: string;
  topicCode: string;
  verbatimText: string;
  status: TopicMasteryStatus;
  confidence: 1 | 2 | 3 | 4 | 5;
  lastRevisedAt?: number | null;
}

export interface VivaQA {
  q: string;
  a: string;
}

export interface VisualAssetMeta {
  id: string;
  subjectId: string;
  unitId?: string | null;
  figCode: string;
  title: string;
  caption: string;
  sourceType: 'diagram' | 'wikimedia' | 'editorial';
  license: string;
  attribution?: string;
  width: number;
  height: number;
  tags: string[];
}

export interface LabAssignment extends SyncableRecord {
  subjectId: string;
  assignmentNo: number;
  title: string;
  workbookRef: string;
  marksScored: number | null; // 0..5
  maxMarks: number; // 5
  signedStatus: LabSignedStatus;
  halfGroup: 'first_half' | 'second_half';
  vivaQa: VivaQA[];
  codeOrNotes: string;
  visualIds?: string[];
}

export interface Assessment extends SyncableRecord {
  subjectId: string;
  componentType: AssessmentComponentType;
  title: string;
  scoredMarks: number | null;
  maxMarks: number;
  isLocked: boolean;
  examDate?: string | null;
}

export interface Note extends SyncableRecord {
  subjectId: string;
  unitId?: string | null;
  topicId?: string | null;
  title: string;
  markdownBody: string;
  sourceType: NoteSourceType;
  isPinned: boolean;
}

export interface Attachment extends SyncableRecord {
  ownerType: 'note' | 'lab_assignment' | 'pt_log';
  ownerId: string;
  fileName: string;
  mimeType: string;
  sha256: string;
  byteSize: number;
  localPath?: string | null; // file URI or base64 data URL in web preview
  remotePath?: string | null; // Supabase storage key: {userId}/{sha256}.{ext}
  uploadState: AttachmentUploadState;
  caption: string;
}

export interface TimetableSlot extends SyncableRecord {
  semesterId: string;
  subjectId: string;
  dayOfWeek: DayOfWeek;
  startTime: string;
  endTime: string;
  slotType: 'lecture' | 'practical' | 'pt';
  batch: string; // 'ALL' | 'B1'..'B6'
  venue: string;
}

export interface AttendanceLog extends SyncableRecord {
  subjectId: string;
  dateIso: string; // YYYY-MM-DD
  slotType: 'lecture' | 'practical' | 'pt';
  status: AttendanceStatus;
  note?: string;
}

export interface PortalTracker extends SyncableRecord {
  subjectId: string;
  platformName: string;
  courseTitle: string;
  totalLessons: number;
  completedLessons: number;
  examCompleted: boolean;
  certificateEarned: boolean;
}

export interface McqBank extends SyncableRecord {
  semesterId?: string | null;
  subjectId?: string | null;
  mockNumber?: number;
  category?: 'unit_test' | 'subject_mock' | 'practical_viva' | 'grand_mock';
  questionIds?: string[];
  title: string;
  description: string;
  examMode: 'cet_100' | 'subject_mock' | 'anti_reels_feed';
  totalMarks: number;
  marksPerQuestion: number;
  negativeMarking: number; // 0 or -0.25
  durationMinutes: number;
}

export interface McqQuestion extends SyncableRecord {
  bankId: string;
  subjectId?: string | null;
  unitId?: string | null;
  topicId?: string | null;
  questionText: string;
  codeSnippet?: string | null;
  visualId?: string | null;
  optionA: string;
  optionB: string;
  optionC: string;
  optionD: string;
  correctOption: McqOptionKey;
  explanation: string;
  difficulty: 'easy' | 'medium' | 'hard';
  timesSeen: number;
  timesCorrect: number;
  nextReviewAt?: number | null;
  isBookmarked: boolean;
}

export interface McqResponse {
  questionId: string;
  selectedOption: McqOptionKey | null;
  paletteState: CetPaletteState;
  isCorrect: boolean | null;
  timeSpentSec: number;
}

export interface McqAttempt extends SyncableRecord {
  bankId: string;
  mode: 'cet_exam' | 'quick_sprint' | 'mistakes_drill';
  startedAt: number;
  submittedAt?: number | null;
  durationSeconds: number;
  totalQuestions: number;
  attemptedCount: number;
  correctCount: number;
  wrongCount: number;
  scoreMarks: number;
  maxMarks: number;
  accuracyPct: number;
  status: 'in_progress' | 'completed';
  responses: McqResponse[];
}

export interface SyncState {
  deviceId: string;
  deviceName: string;
  platform: 'windows' | 'android' | 'ios' | 'web';
  lastPulledSeq: number;
  lastCloudSyncAt: number | null;
  lastLanSyncAt: number | null;
  lanHostUrl: string | null;
  isSyncing: boolean;
  pendingRows: number;
  pendingAttachments: number;
  lastError: string | null;
}

export type UserRole = 'student' | 'teacher' | 'admin';

export interface TopicVideoMeta {
  topicId: string;
  subjectId: string;
  unitId: string;
  youtubeId: string;
  title: string;
  channel: string;
  durationSec: number;
  language: 'English' | 'Hinglish';
  verifiedEmbeddable: boolean;
}

export interface VideoProgress extends SyncableRecord {
  topicId: string;
  youtubeId: string;
  watchedSeconds: number;
  maxReachedSec: number;
  durationSec: number;
  completedPct: number; // 0..100
  isCompleted: boolean;
  skipAttempts: number;
  lastWatchedAt: number;
}

export interface RoleGrant {
  email: string; // lowercase email (Firestore doc ID)
  role: UserRole;
  displayName: string;
  department?: string;
  assignedSubjects: string[]; // subjectIds or ['ALL']
  active: boolean;
  grantedBy: string;
  createdAt: number;
  updatedAt: number;
}

export interface SubjectTelemetryStat {
  subjectId: string;
  courseCode: string;
  shortName: string;
  topicsTotal: number;
  topicsDone: number;
  labsTotal: number;
  labsSigned: number;
  mcqAttempted: number;
  mcqAccuracyPct: number;
  videosTotal: number;
  videosCompleted: number;
  theoryTotal50: number;
  practicalTotal50: number | null;
}

export interface TelemetrySummary {
  uid: string;
  email: string;
  displayName: string;
  role: UserRole;
  batch: 'B1' | 'B2' | 'B3' | 'B4' | 'B5' | 'B6';
  platform: 'windows' | 'android' | 'ios' | 'web';
  appVersion: string;
  lastActiveAt: number;
  updatedAt: number;
  projectedSgpa: number;
  overallPct: number;
  topicsTotal: number;
  topicsCompleted: number;
  topicsLearning: number;
  labsTotal: number;
  labsSigned: number;
  labsExecuted: number;
  mcqAttemptsCount: number;
  mcqQuestionsAnswered: number;
  mcqAvgAccuracyPct: number;
  videosTotal: number;
  videosCompleted: number;
  totalWatchMinutes: number;
  totalSkipAttempts: number;
  ptAttended: number;
  ptMissed: number;
  ptAtRisk: boolean;
  iksPct: number;
  subjectBreakdown: SubjectTelemetryStat[];
  teacherSessions: number;
  noticesPublished: number;
  lastReviewedBatch: string;
  subjectsInspected: string[];
}

export type ActivityEventType =
  | 'session_start'
  | 'sync_completed'
  | 'video_progress'
  | 'video_completed'
  | 'video_skip_blocked'
  | 'mcq_submitted'
  | 'lab_updated'
  | 'teacher_session_start'
  | 'teacher_batch_filtered'
  | 'teacher_student_viewed'
  | 'teacher_notice_published'
  | 'teacher_visual_projected'
  | 'admin_grant_updated';

export interface ActivityEvent {
  id: string;
  uid: string;
  email: string;
  displayName: string;
  role: UserRole;
  eventType: ActivityEventType;
  targetId: string;
  detail: string;
  platform: 'windows' | 'android' | 'ios' | 'web';
  createdAt: number;
}

export type NoticeCategory = 'viva' | 'lab' | 'test' | 'exam' | 'pe' | 'general';

export interface ClassNotice {
  id: string;
  title: string;
  body: string;
  category: NoticeCategory;
  targetBatch: 'ALL' | 'B1' | 'B2' | 'B3' | 'B4' | 'B5' | 'B6';
  subjectId: string; // 'ALL' or subjectId
  dueDateIso: string;
  pinned: boolean;
  authorUid: string;
  authorName: string;
  authorEmail: string;
  createdAt: number;
  updatedAt: number;
}

export interface WorkbookErrataItem {
  id: string;
  subjectId: string;
  labId: string;
  assignmentNo: number;
  workbookRef: string;
  severity: 'high' | 'medium' | 'info';
  printedIssue: string;
  correctedGuidance: string;
}

export interface AppDatabaseSnapshot {
  semesters: Semester[];
  subjects: Subject[];
  units: SyllabusUnit[];
  topics: SyllabusTopic[];
  labAssignments: LabAssignment[];
  assessments: Assessment[];
  notes: Note[];
  attachments: Attachment[];
  timetableSlots: TimetableSlot[];
  attendanceLogs: AttendanceLog[];
  portalTrackers: PortalTracker[];
  mcqBanks: McqBank[];
  mcqQuestions: McqQuestion[];
  mcqAttempts: McqAttempt[];
  videoProgress: VideoProgress[];
}

export interface SemesterPack {
  packVersion: string;
  degreeTrack: 'BCA_SCIENCE_3YR';
  semester: Omit<Semester, 'userId' | 'serverSeq' | 'dirty'>;
  subjects: Omit<Subject, 'userId' | 'serverSeq' | 'dirty'>[];
  units: Omit<SyllabusUnit, 'userId' | 'serverSeq' | 'dirty'>[];
  topics: Omit<SyllabusTopic, 'userId' | 'serverSeq' | 'dirty'>[];
  labAssignments: Omit<LabAssignment, 'userId' | 'serverSeq' | 'dirty'>[];
  assessments: Omit<Assessment, 'userId' | 'serverSeq' | 'dirty'>[];
  notes: Omit<Note, 'userId' | 'serverSeq' | 'dirty'>[];
  timetableSlots: Omit<TimetableSlot, 'userId' | 'serverSeq' | 'dirty'>[];
  initialAttendanceLogs?: Omit<AttendanceLog, 'userId' | 'serverSeq' | 'dirty'>[];
  portalTrackers: Omit<PortalTracker, 'userId' | 'serverSeq' | 'dirty'>[];
  mcqBanks: Omit<McqBank, 'userId' | 'serverSeq' | 'dirty'>[];
  mcqQuestions: Omit<McqQuestion, 'userId' | 'serverSeq' | 'dirty'>[];
}
