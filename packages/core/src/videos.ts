import rawTopicVideos from './seeds/topic_videos.json';
import type { TopicVideoMeta, VideoProgress } from './types';

export const TOPIC_VIDEOS: TopicVideoMeta[] = rawTopicVideos as TopicVideoMeta[];

const videoByTopicMap = new Map<string, TopicVideoMeta>(
  TOPIC_VIDEOS.map((v) => [v.topicId, v]),
);

export const VIDEO_COMPLETION_THRESHOLD_PCT = 95;
export const VIDEO_SKIP_TOLERANCE_SEC = 2.5;

export function getVideoForTopic(topicId: string | null | undefined): TopicVideoMeta | undefined {
  if (!topicId) return undefined;
  return videoByTopicMap.get(topicId.trim());
}

export function getVideosForSubject(subjectId: string): TopicVideoMeta[] {
  if (subjectId === 'ALL' || subjectId === 'all') return TOPIC_VIDEOS;
  return TOPIC_VIDEOS.filter((v) => v.subjectId === subjectId);
}

/**
 * Extracts a clean 11-character YouTube video ID from any full URL, short youtu.be link,
 * embed URL, Shorts URL, or raw 11-char ID (used for inline embed-error recovery).
 */
export function extractYouTubeVideoId(input: string | null | undefined): string | null {
  const raw = String(input ?? '').trim();
  if (!raw) return null;
  if (/^[a-zA-Z0-9_-]{11}$/.test(raw)) return raw;
  const patterns = [
    /[?&]v=([a-zA-Z0-9_-]{11})/,
    /youtu\.be\/([a-zA-Z0-9_-]{11})/,
    /youtube(?:-nocookie)?\.com\/embed\/([a-zA-Z0-9_-]{11})/,
    /youtube\.com\/shorts\/([a-zA-Z0-9_-]{11})/,
    /youtube\.com\/live\/([a-zA-Z0-9_-]{11})/,
  ];
  for (const re of patterns) {
    const m = raw.match(re);
    if (m?.[1]) return m[1];
  }
  return null;
}

export function formatDurationSeconds(totalSeconds: number): string {
  const safe = Math.max(0, Math.floor(totalSeconds));
  const hrs = Math.floor(safe / 3600);
  const mins = Math.floor((safe % 3600) / 60);
  const secs = safe % 60;
  if (hrs > 0) {
    return `${hrs}:${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
  }
  return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
}

export interface WatchSampleResult {
  progress: VideoProgress;
  wasSkipBlocked: boolean;
  snapBackSec: number | null;
  justCompleted: boolean;
}

/**
 * Pure deterministic Anti-Skip Forward Guard & Watch Progress reducer.
 * - Strict 1x forward tracking: allows continuous forward playback and ANY rewind.
 * - Blocks forward-scrubbing beyond `maxReachedSec + VIDEO_SKIP_TOLERANCE_SEC` (2.5s) and returns `snapBackSec`.
 * - Marks `isCompleted = true` once `completedPct >= 95%` (or on ENDED).
 */
export function evaluateWatchSample(
  existing: VideoProgress | undefined,
  sample: {
    topicId: string;
    youtubeId: string;
    currentSec: number;
    durationSec: number;
    deltaWatchedSec: number;
    deviceId: string;
    nowMs?: number;
    forceComplete?: boolean;
  },
): WatchSampleResult {
  const now = sample.nowMs ?? Date.now();
  const safeDuration = Math.max(
    1,
    Math.round(sample.durationSec || existing?.durationSec || 600),
  );
  const safeCurrent = Math.max(0, Math.min(safeDuration, sample.currentSec));
  const prevMax = existing?.maxReachedSec ?? 0;
  const prevCompleted = existing?.isCompleted ?? false;
  const prevSkipAttempts = existing?.skipAttempts ?? 0;

  // Forward jump guard: if the player jumped further ahead than maxReachedSec + 2.5s
  if (!sample.forceComplete && !prevCompleted && safeCurrent > prevMax + VIDEO_SKIP_TOLERANCE_SEC) {
    const blocked: VideoProgress = {
      id: existing?.id ?? `vprog-${sample.topicId}`,
      topicId: sample.topicId,
      youtubeId: sample.youtubeId,
      watchedSeconds: existing?.watchedSeconds ?? 0,
      maxReachedSec: prevMax,
      durationSec: safeDuration,
      completedPct:
        existing?.completedPct ??
        Math.min(100, Math.round((prevMax / safeDuration) * 100)),
      isCompleted: prevCompleted,
      skipAttempts: prevSkipAttempts + 1,
      lastWatchedAt: now,
      updatedAt: now,
      deviceId: sample.deviceId,
      dirty: true,
    };
    return {
      progress: blocked,
      wasSkipBlocked: true,
      snapBackSec: Math.max(0, prevMax),
      justCompleted: false,
    };
  }

  const nextMax = sample.forceComplete ? safeDuration : Math.max(prevMax, safeCurrent);
  const safeDelta = Math.max(0, Math.min(10, sample.deltaWatchedSec));
  const nextWatched = Math.min(
    safeDuration * 3,
    Math.round((existing?.watchedSeconds ?? 0) + safeDelta),
  );
  const pct = sample.forceComplete
    ? 100
    : Math.min(100, Math.round((nextMax / safeDuration) * 100));
  const isCompleted =
    prevCompleted || Boolean(sample.forceComplete) || pct >= VIDEO_COMPLETION_THRESHOLD_PCT;

  const progress: VideoProgress = {
    id: existing?.id ?? `vprog-${sample.topicId}`,
    topicId: sample.topicId,
    youtubeId: sample.youtubeId,
    watchedSeconds: nextWatched,
    maxReachedSec: Number(nextMax.toFixed(1)),
    durationSec: safeDuration,
    completedPct: isCompleted ? Math.max(pct, VIDEO_COMPLETION_THRESHOLD_PCT) : pct,
    isCompleted,
    skipAttempts: prevSkipAttempts,
    lastWatchedAt: now,
    updatedAt: now,
    deviceId: sample.deviceId,
    dirty: true,
  };

  return {
    progress,
    wasSkipBlocked: false,
    snapBackSec: null,
    justCompleted: !prevCompleted && isCompleted,
  };
}
