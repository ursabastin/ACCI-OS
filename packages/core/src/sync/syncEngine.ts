import type {
  AppDatabaseSnapshot,
  Attachment,
  Note,
  SyncableRecord,
} from '../types';
import { generateUuidV7 } from '../utils/uuid';

export type SyncTableKey = keyof AppDatabaseSnapshot;

export const SYNC_TABLES: SyncTableKey[] = [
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
  'mcqAttempts',
  'videoProgress',
];

export interface SyncDeltaPayload {
  deviceId: string;
  sinceSeq: number;
  records: Partial<Record<SyncTableKey, SyncableRecord[]>>;
}

export interface SyncPullResult {
  latestSeq: number;
  records: Partial<Record<SyncTableKey, SyncableRecord[]>>;
}

export interface MediaBlobAdapter {
  readLocalBase64(attachment: Attachment): Promise<string | null>;
  writeLocalBase64(attachment: Attachment, base64Data: string): Promise<string>;
}

export interface RemoteSyncTransport {
  pushDelta(
    records: Partial<Record<SyncTableKey, SyncableRecord[]>>,
  ): Promise<{ latestSeq: number }>;
  pullDelta(sinceSeq: number): Promise<SyncPullResult>;
  uploadAttachment(attachment: Attachment, base64Data: string): Promise<string>;
  downloadAttachment(remotePath: string): Promise<string>;
}

export interface SyncRunSummary {
  pushedRows: number;
  pulledRows: number;
  uploadedAttachments: number;
  downloadedAttachments: number;
  conflictCopiesCreated: number;
  latestSeq: number;
  syncedAt: number;
}

/**
 * Deterministic LWW merge for any SyncableRecord collection.
 * For `notes`, if BOTH local (dirty) and remote edited the same note offline with different bodies,
 * preserves the older offline body as an explicit Conflict Copy so zero classroom notes are ever lost.
 */
export function mergeTableRecords<T extends SyncableRecord>(
  table: SyncTableKey,
  localRows: T[],
  remoteRows: T[],
  deviceId: string,
  nowMs = Date.now(),
): { merged: T[]; conflictCopies: Note[]; appliedCount: number } {
  const byId = new Map<string, T>(localRows.map((r) => [r.id, r]));
  const conflictCopies: Note[] = [];
  let appliedCount = 0;

  for (const remote of remoteRows) {
    const existing = byId.get(remote.id);
    if (!existing) {
      byId.set(remote.id, { ...remote, dirty: false });
      appliedCount += 1;
      continue;
    }

    // Check concurrent offline note body conflict
    if (
      table === 'notes' &&
      existing.dirty &&
      existing.deviceId !== remote.deviceId &&
      (existing as unknown as Note).markdownBody !==
        (remote as unknown as Note).markdownBody
    ) {
      const localNote = existing as unknown as Note;
      const remoteNote = remote as unknown as Note;
      const remoteWins =
        remote.updatedAt > existing.updatedAt ||
        (remote.updatedAt === existing.updatedAt && remote.deviceId > existing.deviceId);

      const loser = remoteWins ? localNote : remoteNote;
      const winner = remoteWins ? remoteNote : localNote;

      byId.set(remote.id, { ...(winner as unknown as T), dirty: !remoteWins });
      conflictCopies.push({
        ...loser,
        id: generateUuidV7(nowMs),
        title: `${loser.title} (Conflict Copy)`,
        updatedAt: nowMs,
        deviceId,
        serverSeq: undefined,
        dirty: true,
      });
      appliedCount += 1;
      continue;
    }

    // Standard deterministic Field/Row LWW
    const remoteWins =
      !existing.dirty ||
      remote.updatedAt > existing.updatedAt ||
      (remote.updatedAt === existing.updatedAt && remote.deviceId >= existing.deviceId);

    if (remoteWins) {
      byId.set(remote.id, { ...remote, dirty: false });
      appliedCount += 1;
    }
  }

  return {
    merged: Array.from(byId.values()),
    conflictCopies,
    appliedCount,
  };
}

/**
 * Executes a full bi-directional sync cycle:
 * 1. Uploads all local offline attachments (`local_only` / `error`) to remote storage.
 * 2. Pushes all local `dirty` rows across all 14 synced tables.
 * 3. Pulls all remote rows with `server_seq > lastPulledSeq` (handles 2–4 hour delayed sync cleanly).
 * 4. Merges deterministically (creating Conflict Copies for concurrent offline note edits).
 * 5. Downloads any remote attachments missing locally (`download_pending` / missing `localPath`).
 */
export async function runDualSyncCycle(
  snapshot: AppDatabaseSnapshot,
  lastPulledSeq: number,
  deviceId: string,
  transport: RemoteSyncTransport,
  mediaAdapter: MediaBlobAdapter,
  nowMs = Date.now(),
): Promise<{ nextSnapshot: AppDatabaseSnapshot; summary: SyncRunSummary }> {
  const next: AppDatabaseSnapshot = {
    semesters: [...snapshot.semesters],
    subjects: [...snapshot.subjects],
    units: [...snapshot.units],
    topics: [...snapshot.topics],
    labAssignments: [...snapshot.labAssignments],
    assessments: [...snapshot.assessments],
    notes: [...snapshot.notes],
    attachments: [...snapshot.attachments],
    timetableSlots: [...snapshot.timetableSlots],
    attendanceLogs: [...snapshot.attendanceLogs],
    portalTrackers: [...snapshot.portalTrackers],
    mcqBanks: [...snapshot.mcqBanks],
    mcqQuestions: [...snapshot.mcqQuestions],
    mcqAttempts: [...snapshot.mcqAttempts],
    videoProgress: [...(snapshot.videoProgress ?? [])],
  };

  let uploadedAttachments = 0;
  let downloadedAttachments = 0;
  let pushedRows = 0;
  let pulledRows = 0;
  let conflictCopiesCreated = 0;

  // Step 1: Upload queued offline photos/attachments
  for (let i = 0; i < next.attachments.length; i++) {
    const att = next.attachments[i];
    if (
      !att.deletedAt &&
      (att.uploadState === 'local_only' || att.uploadState === 'error')
    ) {
      const data = await mediaAdapter.readLocalBase64(att);
      if (data) {
        const remotePath = await transport.uploadAttachment(att, data);
        next.attachments[i] = {
          ...att,
          remotePath,
          uploadState: 'synced',
          updatedAt: nowMs,
          dirty: true,
        };
        uploadedAttachments += 1;
      }
    }
  }

  // Step 2: PULL remote delta FIRST & MERGE while local offline edits are still dirty
  // (guarantees concurrent offline note edits trigger a Conflict Copy instead of silent overwrite!)
  const pulled = await transport.pullDelta(lastPulledSeq);
  let latestSeq = Math.max(lastPulledSeq, pulled.latestSeq);

  for (const key of SYNC_TABLES) {
    const incoming = pulled.records[key];
    if (!incoming || incoming.length === 0) continue;
    const { merged, conflictCopies, appliedCount } = mergeTableRecords(
      key,
      next[key] as SyncableRecord[],
      incoming,
      deviceId,
      nowMs,
    );
    (next[key] as SyncableRecord[]) = merged;
    pulledRows += appliedCount;

    if (conflictCopies.length > 0) {
      next.notes = [...next.notes, ...conflictCopies];
      conflictCopiesCreated += conflictCopies.length;
    }
  }

  // Step 3: PUSH all remaining local dirty records (including winning local edits & conflict copies)
  const dirtyBatch: Partial<Record<SyncTableKey, SyncableRecord[]>> = {};
  for (const key of SYNC_TABLES) {
    const dirty = (next[key] as SyncableRecord[]).filter((r) => r.dirty);
    if (dirty.length > 0) {
      dirtyBatch[key] =
        key === 'attachments'
          ? dirty.map((r) => ({ ...(r as Attachment), localPath: null }))
          : dirty;
      pushedRows += dirty.length;
    }
  }

  if (pushedRows > 0) {
    const pushRes = await transport.pushDelta(dirtyBatch);
    latestSeq = Math.max(latestSeq, pushRes.latestSeq);
    for (const key of SYNC_TABLES) {
      if (dirtyBatch[key]) {
        const pushedIds = new Set(dirtyBatch[key]!.map((r) => r.id));
        (next[key] as SyncableRecord[]) = (next[key] as SyncableRecord[]).map((r) =>
          pushedIds.has(r.id) ? { ...r, dirty: false, serverSeq: latestSeq } : r,
        );
      }
    }
  }

  // Step 5: Download any newly synced remote attachments not yet cached locally on THIS device
  for (let i = 0; i < next.attachments.length; i++) {
    const att = next.attachments[i];
    if (!att.deletedAt && att.remotePath) {
      const existingBlob = att.localPath ? await mediaAdapter.readLocalBase64(att) : null;
      if (!existingBlob) {
        const base64Data = await transport.downloadAttachment(att.remotePath);
        const localPath = await mediaAdapter.writeLocalBase64(att, base64Data);
        next.attachments[i] = {
          ...att,
          localPath,
          uploadState: 'synced',
          dirty: false,
        };
        downloadedAttachments += 1;
      }
    }
  }

  return {
    nextSnapshot: next,
    summary: {
      pushedRows,
      pulledRows,
      uploadedAttachments,
      downloadedAttachments,
      conflictCopiesCreated,
      latestSeq,
      syncedAt: nowMs,
    },
  };
}
