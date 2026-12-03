/**
 * Local SQLite DDL migrations (used by Tauri SQLite on Windows and expo-sqlite on Android/iOS).
 */
export const SQLITE_MIGRATION_V1 = `
PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS semesters (
  id TEXT PRIMARY KEY,
  year_number INTEGER NOT NULL CHECK(year_number BETWEEN 1 AND 3),
  semester_number INTEGER NOT NULL CHECK(semester_number BETWEEN 1 AND 6),
  academic_year TEXT NOT NULL,
  title TEXT NOT NULL,
  is_active INTEGER NOT NULL DEFAULT 1,
  pack_version TEXT NOT NULL,
  updated_at INTEGER NOT NULL,
  server_seq INTEGER DEFAULT 0,
  device_id TEXT NOT NULL,
  deleted_at INTEGER,
  dirty INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS subjects (
  id TEXT PRIMARY KEY,
  semester_id TEXT NOT NULL REFERENCES semesters(id),
  course_code TEXT NOT NULL,
  practical_code TEXT,
  title TEXT NOT NULL,
  short_name TEXT NOT NULL,
  category TEXT NOT NULL,
  credits_theory INTEGER NOT NULL DEFAULT 0,
  credits_practical INTEGER NOT NULL DEFAULT 0,
  teacher_name TEXT NOT NULL DEFAULT '',
  classroom TEXT NOT NULL DEFAULT '',
  color_hex TEXT NOT NULL DEFAULT '#3B82F6',
  is_graded INTEGER NOT NULL DEFAULT 1,
  workbook_scale_max INTEGER,
  updated_at INTEGER NOT NULL,
  server_seq INTEGER DEFAULT 0,
  device_id TEXT NOT NULL,
  deleted_at INTEGER,
  dirty INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS syllabus_units (
  id TEXT PRIMARY KEY,
  subject_id TEXT NOT NULL REFERENCES subjects(id),
  unit_number INTEGER NOT NULL,
  title TEXT NOT NULL,
  allocated_hours INTEGER NOT NULL DEFAULT 0,
  sort_order INTEGER NOT NULL DEFAULT 0,
  updated_at INTEGER NOT NULL,
  server_seq INTEGER DEFAULT 0,
  device_id TEXT NOT NULL,
  deleted_at INTEGER,
  dirty INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS syllabus_topics (
  id TEXT PRIMARY KEY,
  unit_id TEXT NOT NULL REFERENCES syllabus_units(id),
  subject_id TEXT NOT NULL REFERENCES subjects(id),
  topic_code TEXT NOT NULL,
  verbatim_text TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'not_started',
  confidence INTEGER NOT NULL DEFAULT 1,
  last_revised_at INTEGER,
  updated_at INTEGER NOT NULL,
  server_seq INTEGER DEFAULT 0,
  device_id TEXT NOT NULL,
  deleted_at INTEGER,
  dirty INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS lab_assignments (
  id TEXT PRIMARY KEY,
  subject_id TEXT NOT NULL REFERENCES subjects(id),
  assignment_no INTEGER NOT NULL,
  title TEXT NOT NULL,
  workbook_ref TEXT NOT NULL DEFAULT '',
  marks_scored REAL,
  max_marks REAL NOT NULL DEFAULT 5,
  signed_status TEXT NOT NULL DEFAULT 'pending',
  half_group TEXT NOT NULL DEFAULT 'first_half',
  viva_qa_json TEXT NOT NULL DEFAULT '[]',
  code_or_notes TEXT NOT NULL DEFAULT '',
  updated_at INTEGER NOT NULL,
  server_seq INTEGER DEFAULT 0,
  device_id TEXT NOT NULL,
  deleted_at INTEGER,
  dirty INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS assessments (
  id TEXT PRIMARY KEY,
  subject_id TEXT NOT NULL REFERENCES subjects(id),
  component_type TEXT NOT NULL,
  title TEXT NOT NULL,
  scored_marks REAL,
  max_marks REAL NOT NULL,
  is_locked INTEGER NOT NULL DEFAULT 0,
  exam_date TEXT,
  updated_at INTEGER NOT NULL,
  server_seq INTEGER DEFAULT 0,
  device_id TEXT NOT NULL,
  deleted_at INTEGER,
  dirty INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS notes (
  id TEXT PRIMARY KEY,
  subject_id TEXT NOT NULL REFERENCES subjects(id),
  unit_id TEXT,
  topic_id TEXT,
  title TEXT NOT NULL,
  markdown_body TEXT NOT NULL DEFAULT '',
  source_type TEXT NOT NULL DEFAULT 'classroom',
  is_pinned INTEGER NOT NULL DEFAULT 0,
  updated_at INTEGER NOT NULL,
  server_seq INTEGER DEFAULT 0,
  device_id TEXT NOT NULL,
  deleted_at INTEGER,
  dirty INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS attachments (
  id TEXT PRIMARY KEY,
  owner_type TEXT NOT NULL,
  owner_id TEXT NOT NULL,
  file_name TEXT NOT NULL,
  mime_type TEXT NOT NULL,
  sha256 TEXT NOT NULL,
  byte_size INTEGER NOT NULL DEFAULT 0,
  local_path TEXT,
  remote_path TEXT,
  upload_state TEXT NOT NULL DEFAULT 'local_only',
  caption TEXT NOT NULL DEFAULT '',
  updated_at INTEGER NOT NULL,
  server_seq INTEGER DEFAULT 0,
  device_id TEXT NOT NULL,
  deleted_at INTEGER,
  dirty INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS timetable_slots (
  id TEXT PRIMARY KEY,
  semester_id TEXT NOT NULL REFERENCES semesters(id),
  subject_id TEXT NOT NULL REFERENCES subjects(id),
  day_of_week TEXT NOT NULL,
  start_time TEXT NOT NULL,
  end_time TEXT NOT NULL,
  slot_type TEXT NOT NULL,
  batch TEXT NOT NULL DEFAULT 'ALL',
  venue TEXT NOT NULL DEFAULT '',
  updated_at INTEGER NOT NULL,
  server_seq INTEGER DEFAULT 0,
  device_id TEXT NOT NULL,
  deleted_at INTEGER,
  dirty INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS attendance_logs (
  id TEXT PRIMARY KEY,
  subject_id TEXT NOT NULL REFERENCES subjects(id),
  date_iso TEXT NOT NULL,
  slot_type TEXT NOT NULL,
  status TEXT NOT NULL,
  note TEXT DEFAULT '',
  updated_at INTEGER NOT NULL,
  server_seq INTEGER DEFAULT 0,
  device_id TEXT NOT NULL,
  deleted_at INTEGER,
  dirty INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS portal_trackers (
  id TEXT PRIMARY KEY,
  subject_id TEXT NOT NULL REFERENCES subjects(id),
  platform_name TEXT NOT NULL,
  course_title TEXT NOT NULL,
  total_lessons INTEGER NOT NULL,
  completed_lessons INTEGER NOT NULL DEFAULT 0,
  exam_completed INTEGER NOT NULL DEFAULT 0,
  certificate_earned INTEGER NOT NULL DEFAULT 0,
  updated_at INTEGER NOT NULL,
  server_seq INTEGER DEFAULT 0,
  device_id TEXT NOT NULL,
  deleted_at INTEGER,
  dirty INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS mcq_banks (
  id TEXT PRIMARY KEY,
  semester_id TEXT,
  title TEXT NOT NULL,
  description TEXT NOT NULL DEFAULT '',
  exam_mode TEXT NOT NULL DEFAULT 'cet_100',
  total_marks INTEGER NOT NULL DEFAULT 100,
  marks_per_question REAL NOT NULL DEFAULT 1,
  negative_marking REAL NOT NULL DEFAULT 0,
  duration_minutes INTEGER NOT NULL DEFAULT 90,
  updated_at INTEGER NOT NULL,
  server_seq INTEGER DEFAULT 0,
  device_id TEXT NOT NULL,
  deleted_at INTEGER,
  dirty INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS mcq_questions (
  id TEXT PRIMARY KEY,
  bank_id TEXT NOT NULL REFERENCES mcq_banks(id),
  subject_id TEXT,
  unit_id TEXT,
  topic_id TEXT,
  question_text TEXT NOT NULL,
  code_snippet TEXT,
  option_a TEXT NOT NULL,
  option_b TEXT NOT NULL,
  option_c TEXT NOT NULL,
  option_d TEXT NOT NULL,
  correct_option TEXT NOT NULL CHECK(correct_option IN ('A','B','C','D')),
  explanation TEXT NOT NULL DEFAULT '',
  difficulty TEXT NOT NULL DEFAULT 'medium',
  times_seen INTEGER NOT NULL DEFAULT 0,
  times_correct INTEGER NOT NULL DEFAULT 0,
  next_review_at INTEGER,
  is_bookmarked INTEGER NOT NULL DEFAULT 0,
  updated_at INTEGER NOT NULL,
  server_seq INTEGER DEFAULT 0,
  device_id TEXT NOT NULL,
  deleted_at INTEGER,
  dirty INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS mcq_attempts (
  id TEXT PRIMARY KEY,
  bank_id TEXT NOT NULL REFERENCES mcq_banks(id),
  mode TEXT NOT NULL,
  started_at INTEGER NOT NULL,
  submitted_at INTEGER,
  duration_seconds INTEGER NOT NULL DEFAULT 0,
  total_questions INTEGER NOT NULL,
  attempted_count INTEGER NOT NULL DEFAULT 0,
  correct_count INTEGER NOT NULL DEFAULT 0,
  wrong_count INTEGER NOT NULL DEFAULT 0,
  score_marks REAL NOT NULL DEFAULT 0,
  max_marks REAL NOT NULL DEFAULT 100,
  accuracy_pct REAL NOT NULL DEFAULT 0,
  status TEXT NOT NULL DEFAULT 'in_progress',
  responses_json TEXT NOT NULL DEFAULT '[]',
  updated_at INTEGER NOT NULL,
  server_seq INTEGER DEFAULT 0,
  device_id TEXT NOT NULL,
  deleted_at INTEGER,
  dirty INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS sync_meta (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL
);

-- FTS5 Offline Instant Search Indexes
CREATE VIRTUAL TABLE IF NOT EXISTS notes_fts USING fts5(
  note_id UNINDEXED,
  title,
  markdown_body
);

CREATE VIRTUAL TABLE IF NOT EXISTS topics_fts USING fts5(
  topic_id UNINDEXED,
  topic_code,
  verbatim_text
);

CREATE INDEX IF NOT EXISTS idx_topics_subject ON syllabus_topics(subject_id);
CREATE INDEX IF NOT EXISTS idx_labs_subject ON lab_assignments(subject_id);
CREATE INDEX IF NOT EXISTS idx_assessments_subject ON assessments(subject_id);
CREATE INDEX IF NOT EXISTS idx_notes_subject ON notes(subject_id);
CREATE INDEX IF NOT EXISTS idx_attachments_owner ON attachments(owner_type, owner_id);
CREATE INDEX IF NOT EXISTS idx_attendance_subject ON attendance_logs(subject_id, date_iso);
CREATE INDEX IF NOT EXISTS idx_mcq_subject ON mcq_questions(subject_id, bank_id);
`;
