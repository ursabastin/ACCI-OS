-- ============================================================================
-- BCA Academic Command Center — Supabase Cloud Dual-Sync Schema (v1.0)
-- Supports: Windows Tauri 2 + Mobile Expo (Android & iOS) Offline-First Sync
-- Features: Monotonic server_seq cursor, strict RLS, private media storage
-- ============================================================================

-- 1. Unified Delta Sync Document Store
-- Stores every synced record across all 14 tables (semesters, subjects, units,
-- topics, labAssignments, assessments, notes, attachments, timetableSlots,
-- attendanceLogs, portalTrackers, mcqBanks, mcqQuestions, mcqAttempts).
CREATE TABLE IF NOT EXISTS public.sync_documents (
  user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  table_name TEXT NOT NULL CHECK (table_name IN (
    'semesters',
    'subjects',
    'units',
    'topics',
    'labAssignments',
    'assessments',
    'notes',
    'attachments',
    'timetableSlots',
    'attendanceLogs',
    'portalTrackers',
    'mcqBanks',
    'mcqQuestions',
    'mcqAttempts'
  )),
  id TEXT NOT NULL,
  payload JSONB NOT NULL,
  updated_at BIGINT NOT NULL,
  device_id TEXT NOT NULL,
  deleted_at BIGINT NULL,
  server_seq BIGINT GENERATED ALWAYS AS IDENTITY,
  PRIMARY KEY (user_id, table_name, id)
);

-- Separate sequence to guarantee server_seq ALWAYS advances on UPDATE (not only INSERT)
CREATE SEQUENCE IF NOT EXISTS public.sync_global_seq START 1;

ALTER TABLE public.sync_documents
  ALTER COLUMN server_seq DROP IDENTITY IF EXISTS;

ALTER TABLE public.sync_documents
  ALTER COLUMN server_seq SET DEFAULT nextval('public.sync_global_seq');

CREATE OR REPLACE FUNCTION public.bump_sync_server_seq()
RETURNS TRIGGER
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = public
AS $$
BEGIN
  NEW.server_seq := nextval('public.sync_global_seq');
  RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_sync_documents_bump_seq ON public.sync_documents;
CREATE TRIGGER trg_sync_documents_bump_seq
  BEFORE INSERT OR UPDATE ON public.sync_documents
  FOR EACH ROW
  EXECUTE FUNCTION public.bump_sync_server_seq();

-- Fast index for delayed cross-location delta pulls (WHERE user_id = ? AND server_seq > ?)
CREATE INDEX IF NOT EXISTS idx_sync_documents_user_seq
  ON public.sync_documents (user_id, server_seq ASC);

CREATE INDEX IF NOT EXISTS idx_sync_documents_user_table
  ON public.sync_documents (user_id, table_name);

-- 2. Strict Row-Level Security (RLS) — Only the authenticated student owns their rows
ALTER TABLE public.sync_documents ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "Users select own sync documents" ON public.sync_documents;
CREATE POLICY "Users select own sync documents"
  ON public.sync_documents
  FOR SELECT
  TO authenticated
  USING ((SELECT auth.uid()) = user_id);

DROP POLICY IF EXISTS "Users insert own sync documents" ON public.sync_documents;
CREATE POLICY "Users insert own sync documents"
  ON public.sync_documents
  FOR INSERT
  TO authenticated
  WITH CHECK ((SELECT auth.uid()) = user_id);

DROP POLICY IF EXISTS "Users update own sync documents" ON public.sync_documents;
CREATE POLICY "Users update own sync documents"
  ON public.sync_documents
  FOR UPDATE
  TO authenticated
  USING ((SELECT auth.uid()) = user_id)
  WITH CHECK ((SELECT auth.uid()) = user_id);

DROP POLICY IF EXISTS "Users delete own sync documents" ON public.sync_documents;
CREATE POLICY "Users delete own sync documents"
  ON public.sync_documents
  FOR DELETE
  TO authenticated
  USING ((SELECT auth.uid()) = user_id);

-- Enable Realtime wake-up notifications when another device pushes changes
ALTER PUBLICATION supabase_realtime ADD TABLE public.sync_documents;

-- 3. Private Storage Bucket for Offline Photos, Whiteboard Scans & PDFs
INSERT INTO storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
VALUES (
  'attachments',
  'attachments',
  false,
  26214400, -- 25 MB max per file
  ARRAY['image/webp', 'image/jpeg', 'image/png', 'application/pdf', 'text/markdown', 'text/plain']
)
ON CONFLICT (id) DO NOTHING;

DROP POLICY IF EXISTS "Users manage own attachment objects" ON storage.objects;
CREATE POLICY "Users manage own attachment objects"
  ON storage.objects
  FOR ALL
  TO authenticated
  USING (
    bucket_id = 'attachments'
    AND (storage.foldername(name))[1] = (SELECT auth.uid())::text
  )
  WITH CHECK (
    bucket_id = 'attachments'
    AND (storage.foldername(name))[1] = (SELECT auth.uid())::text
  );
