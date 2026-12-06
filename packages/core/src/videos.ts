import rawTopicVideos from './seeds/topic_videos.json';
import type { TopicVideoMeta, VideoProgress } from './types';

export const TOPIC_VIDEOS: TopicVideoMeta[] = rawTopicVideos as TopicVideoMeta[];

const videoByTopicMap = new Map<string, TopicVideoMeta>(
  TOPIC_VIDEOS.map((v) => [v.topicId, v]),
);

export const VIDEO_COMPLETION_THRESHOLD_PCT = 85;
export const VIDEO_SKIP_TOLERANCE_SEC = 2.5;

export function getVideoForTopic(topicId: string | null | undefined): TopicVideoMeta | undefined {
  if (!topicId) return undefined;
  return videoByTopicMap.get(topicId.trim());
}

export function getVideosForSubject(subjectId: string): TopicVideoMeta[] {
  if (subjectId === 'ALL' || subjectId === 'all') return TOPIC_VIDEOS;
  return TOPIC_VIDEOS.filter((v) => v.subjectId === subjectId);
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
 * - Allows continuous forward playback (`deltaSec <= VIDEO_SKIP_TOLERANCE_SEC`) and ANY rewind.
 * - Blocks forward-scrubbing beyond `maxReachedSec + VIDEO_SKIP_TOLERANCE_SEC` and returns `snapBackSec`.
 * - Marks `isCompleted = true` once `completedPct >= 85%`.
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

  // Forward jump guard: if the player jumped further ahead than maxReachedSec + tolerance
  if (!prevCompleted && safeCurrent > prevMax + VIDEO_SKIP_TOLERANCE_SEC) {
    const blocked: VideoProgress = {
      id: existing?.id ?? `vprog-${sample.topicId}`,
      topicId: sample.topicId,
      youtubeId: sample.youtubeId,
      watchedSeconds: existing?.watchedSeconds ?? 0,
      maxReachedSec: prevMax,
      durationSec: safeDuration,
      completedPct: existing?.completedPct ?? Math.min(100, Math.round((prevMax / safeDuration) * 100)),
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

  const nextMax = Math.max(prevMax, safeCurrent);
  const safeDelta = Math.max(0, Math.min(10, sample.deltaWatchedSec));
  const nextWatched = Math.min(
    safeDuration * 3,
    Math.round((existing?.watchedSeconds ?? 0) + safeDelta),
  );
  const pct = Math.min(100, Math.round((nextMax / safeDuration) * 100));
  const isCompleted = prevCompleted || pct >= VIDEO_COMPLETION_THRESHOLD_PCT;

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
