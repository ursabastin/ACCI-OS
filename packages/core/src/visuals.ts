import rawManifest from './seeds/visual_manifest.json';
import type { VisualAssetMeta } from './types';

export const VISUAL_MANIFEST: VisualAssetMeta[] = rawManifest as VisualAssetMeta[];

const visualMap = new Map<string, VisualAssetMeta>(
  VISUAL_MANIFEST.map((v) => [v.id, v]),
);

export function getVisualById(id: string | null | undefined): VisualAssetMeta | undefined {
  if (!id) return undefined;
  return visualMap.get(id.trim());
}

export function getVisualsBySubject(subjectId: string): VisualAssetMeta[] {
  if (subjectId === 'ALL' || subjectId === 'all') return VISUAL_MANIFEST;
  return VISUAL_MANIFEST.filter((v) => v.subjectId === subjectId);
}

export function searchVisuals(query: string, subjectId?: string): VisualAssetMeta[] {
  const pool = subjectId && subjectId !== 'ALL' && subjectId !== 'all'
    ? VISUAL_MANIFEST.filter((v) => v.subjectId === subjectId)
    : VISUAL_MANIFEST;
  const q = query.trim().toLowerCase();
  if (!q) return pool;
  return pool.filter(
    (v) =>
      v.title.toLowerCase().includes(q) ||
      v.caption.toLowerCase().includes(q) ||
      v.figCode.toLowerCase().includes(q) ||
      v.tags.some((t) => t.toLowerCase().includes(q)),
  );
}

/**
 * Parses `visual://<asset-id>` Markdown image URIs cleanly.
 * Returns null for regular HTTP/file/data URIs.
 */
export function parseVisualUri(src: string | null | undefined): string | null {
  if (!src) return null;
  const trimmed = src.trim();
  if (!trimmed.startsWith('visual://')) return null;
  const id = trimmed.slice('visual://'.length).trim();
  return id.length > 0 ? id : null;
}
