import {
  collection,
  doc,
  getDoc,
  getDocs,
  onSnapshot,
  orderBy,
  query,
  setDoc,
  where,
  writeBatch,
  type Firestore,
  type Unsubscribe,
} from 'firebase/firestore';
import type { Attachment, SyncableRecord } from '../types';
import type {
  RemoteSyncTransport,
  SyncPullResult,
  SyncTableKey,
} from '../sync/syncEngine';

const MAX_BLOB_CHARS = 880_000; // safely below Firestore's 1 MiB document limit (Spark free compatible)

/**
 * Recursively strips `undefined` values because Cloud Firestore rejects `undefined` properties.
 */
export function stripUndefined<T>(value: T): T {
  if (Array.isArray(value)) {
    return value.map((item) => stripUndefined(item)) as unknown as T;
  }
  if (value !== null && typeof value === 'object') {
    const out: Record<string, unknown> = {};
    for (const [k, v] of Object.entries(value as Record<string, unknown>)) {
      if (v !== undefined) {
        out[k] = stripUndefined(v);
      }
    }
    return out as T;
  }
  return value;
}

export interface CloudUserProfile {
  uid: string;
  email: string;
  displayName: string;
  batch: 'B1' | 'B2' | 'B3' | 'B4' | 'B5' | 'B6';
  platform: 'windows' | 'android' | 'ios' | 'web';
  createdAt: number;
  updatedAt: number;
}

const VALID_BATCHES = ['B1', 'B2', 'B3', 'B4', 'B5', 'B6'] as const;

export function normalizeBatch(raw: unknown): CloudUserProfile['batch'] {
  return VALID_BATCHES.includes(raw as CloudUserProfile['batch'])
    ? (raw as CloudUserProfile['batch'])
    : 'B1';
}

/**
 * Loads the signed-in student's canonical cloud profile from `users/{uid}/profile/main`.
 * Guarantees consistent displayName & Practical Batch (B1-B6) across Windows and Android.
 */
export async function loadUserProfile(
  firestore: Firestore,
  uid: string,
): Promise<CloudUserProfile | null> {
  const ref = doc(firestore, 'users', uid, 'profile', 'main');
  const snap = await getDoc(ref);
  if (!snap.exists()) return null;
  const d = snap.data();
  const now = Date.now();
  return {
    uid,
    email: String(d.email ?? ''),
    displayName: String(d.displayName ?? '').trim() || 'Student',
    batch: normalizeBatch(d.batch),
    platform: (d.platform as CloudUserProfile['platform']) ?? 'web',
    createdAt: Number(d.createdAt ?? now),
    updatedAt: Number(d.updatedAt ?? now),
  };
}

/**
 * Persists the signed-in student's profile under `users/{uid}/profile/main`.
 * Strictly adheres to the published firestore.rules `isValidProfile` allowed fields.
 */
export async function saveUserProfile(
  firestore: Firestore,
  uid: string,
  profile: {
    email: string;
    displayName: string;
    batch: string;
    platform: 'windows' | 'android' | 'ios' | 'web';
  },
): Promise<CloudUserProfile> {
  const now = Date.now();
  const ref = doc(firestore, 'users', uid, 'profile', 'main');
  const existing = await getDoc(ref);
  const record: CloudUserProfile = {
    uid,
    email: profile.email,
    displayName: profile.displayName.trim() || profile.email.split('@')[0] || 'Student',
    batch: normalizeBatch(profile.batch),
    platform: profile.platform,
    createdAt: existing.exists() ? Number(existing.data().createdAt ?? now) : now,
    updatedAt: now,
  };
  await setDoc(ref, stripUndefined(record), { merge: true });
  return record;
}

/**
 * Subscribes to `users/{uid}/sync_meta/cursor` (1 single read per remote sync)
 * so edits pushed from Windows trigger an automatic pull on Android (and vice versa).
 */
export function subscribeToSyncCursor(
  firestore: Firestore,
  uid: string,
  currentDeviceId: string,
  onRemoteUpdate: (latestSeq: number) => void,
): Unsubscribe {
  const cursorRef = doc(firestore, 'users', uid, 'sync_meta', 'cursor');
  return onSnapshot(
    cursorRef,
    (snap) => {
      if (!snap.exists()) return;
      const data = snap.data();
      const latestSeq = Number(data.latestSeq ?? 0);
      const lastDeviceId = String(data.lastDeviceId ?? '');
      if (latestSeq > 0 && lastDeviceId && lastDeviceId !== currentDeviceId) {
        onRemoteUpdate(latestSeq);
      }
    },
    () => {
      // Offline or transient listener error — silently tolerated; manual & reconnect sync handles recovery
    },
  );
}

/**
 * Cloud Firestore implementation of `RemoteSyncTransport`.
 * Works 100% on Firebase's FREE Spark tier (no Blaze credit card required):
 * - Delta records: `users/{uid}/sync_docs/{table}__{recordId}` ordered by monotonic `serverSeq`
 * - Compressed offline photos: `users/{uid}/media_blobs/{sha256}` (content-addressed deduplication)
 * - Live cross-device trigger: `users/{uid}/sync_meta/cursor`
 */
export class FirestoreCloudTransport implements RemoteSyncTransport {
  constructor(
    private firestore: Firestore,
    private userId: string,
    private deviceId: string,
  ) {}

  async pushDelta(
    records: Partial<Record<SyncTableKey, SyncableRecord[]>>,
  ): Promise<{ latestSeq: number }> {
    const flat: Array<{ table: SyncTableKey; item: SyncableRecord }> = [];
    for (const [tableName, items] of Object.entries(records)) {
      for (const item of items ?? []) {
        if (item?.id) {
          flat.push({ table: tableName as SyncTableKey, item });
        }
      }
    }
    if (flat.length === 0) return { latestSeq: 0 };

    const cursorRef = doc(this.firestore, 'users', this.userId, 'sync_meta', 'cursor');
    const cursorSnap = await getDoc(cursorRef);
    const prevSeq = cursorSnap.exists() ? Number(cursorSnap.data().latestSeq ?? 0) : 0;
    const baseSeq = Math.max(Date.now(), prevSeq + 1);

    let seq = baseSeq;
    const CHUNK_SIZE = 400; // Firestore writeBatch hard limit is 500 ops

    for (let start = 0; start < flat.length; start += CHUNK_SIZE) {
      const chunk = flat.slice(start, start + CHUNK_SIZE);
      const batch = writeBatch(this.firestore);
      for (const { table, item } of chunk) {
        seq += 1;
        const docId = `${table}__${item.id}`.replace(/\//g, '_');
        const ref = doc(this.firestore, 'users', this.userId, 'sync_docs', docId);
        const cleanPayload = stripUndefined({
          ...item,
          serverSeq: seq,
          dirty: false,
        });
        batch.set(ref, {
          uid: this.userId,
          table,
          recordId: item.id,
          serverSeq: seq,
          updatedAt: item.updatedAt || Date.now(),
          deviceId: item.deviceId || this.deviceId,
          payload: cleanPayload,
        });
      }
      await batch.commit();
    }

    await setDoc(cursorRef, {
      uid: this.userId,
      latestSeq: seq,
      lastDeviceId: this.deviceId,
      updatedAt: Date.now(),
    });

    return { latestSeq: seq };
  }

  async pullDelta(sinceSeq: number): Promise<SyncPullResult> {
    const syncCol = collection(this.firestore, 'users', this.userId, 'sync_docs');
    const q = query(
      syncCol,
      where('serverSeq', '>', sinceSeq),
      orderBy('serverSeq', 'asc'),
    );
    const snap = await getDocs(q);

    const records: Partial<Record<SyncTableKey, SyncableRecord[]>> = {};
    let latestSeq = sinceSeq;

    snap.forEach((docSnap) => {
      const data = docSnap.data();
      const table = data.table as SyncTableKey;
      const seq = Number(data.serverSeq ?? 0);
      latestSeq = Math.max(latestSeq, seq);
      if (!records[table]) records[table] = [];
      records[table]!.push({
        ...(data.payload as SyncableRecord),
        serverSeq: seq,
        dirty: false,
      });
    });

    return { latestSeq, records };
  }

  async uploadAttachment(attachment: Attachment, base64Data: string): Promise<string> {
    if (base64Data.length > MAX_BLOB_CHARS) {
      throw new Error(
        `Photo "${attachment.fileName}" is too large for cloud sync after compression (${Math.round(base64Data.length / 1024)} KB).`,
      );
    }
    const blobRef = doc(this.firestore, 'users', this.userId, 'media_blobs', attachment.sha256);
    const existing = await getDoc(blobRef);
    if (!existing.exists()) {
      await setDoc(blobRef, {
        uid: this.userId,
        sha256: attachment.sha256,
        mimeType: attachment.mimeType || 'image/jpeg',
        fileName: attachment.fileName || `${attachment.sha256}.jpg`,
        base64Data,
        updatedAt: Date.now(),
      });
    }
    return `users/${this.userId}/media_blobs/${attachment.sha256}`;
  }

  async downloadAttachment(remotePath: string): Promise<string> {
    const sha = remotePath.split('/').pop() ?? remotePath;
    const blobRef = doc(this.firestore, 'users', this.userId, 'media_blobs', sha);
    const snap = await getDoc(blobRef);
    if (!snap.exists()) {
      throw new Error(`Cloud photo not found (${sha})`);
    }
    return String(snap.data().base64Data ?? '');
  }
}
