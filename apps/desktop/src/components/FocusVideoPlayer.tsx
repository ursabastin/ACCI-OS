import { useEffect, useRef, useState } from 'react';
import {
  CheckCircle2,
  Maximize2,
  Pause,
  Play,
  RotateCcw,
  ShieldAlert,
  WifiOff,
  X,
} from 'lucide-react';
import {
  VIDEO_COMPLETION_THRESHOLD_PCT,
  formatDurationSeconds,
  type TopicVideoMeta,
  type VideoProgress,
} from '@bca/core';

declare global {
  interface Window {
    YT?: {
      Player: new (
        el: HTMLElement | string,
        opts: {
          host?: string;
          width?: string | number;
          height?: string | number;
          videoId: string;
          playerVars?: Record<string, string | number>;
          events?: {
            onReady?: (ev: { target: YTPlayerInstance }) => void;
            onStateChange?: (ev: { data: number; target: YTPlayerInstance }) => void;
            onError?: () => void;
          };
        },
      ) => YTPlayerInstance;
      PlayerState?: {
        PLAYING: number;
        PAUSED: number;
        ENDED: number;
      };
    };
    onYouTubeIframeAPIReady?: () => void;
  }
}

interface YTPlayerInstance {
  playVideo: () => void;
  pauseVideo: () => void;
  seekTo: (seconds: number, allowSeekAhead?: boolean) => void;
  getCurrentTime: () => number;
  getDuration: () => number;
  setPlaybackRate: (rate: number) => void;
  destroy: () => void;
}

let ytApiPromise: Promise<void> | null = null;
function loadYouTubeIframeApi(): Promise<void> {
  if (typeof window === 'undefined') return Promise.resolve();
  if (window.YT?.Player) return Promise.resolve();
  if (ytApiPromise) return ytApiPromise;
  ytApiPromise = new Promise((resolve) => {
    const prev = window.onYouTubeIframeAPIReady;
    window.onYouTubeIframeAPIReady = () => {
      prev?.();
      resolve();
    };
    const existing = document.querySelector('script[src*="youtube.com/iframe_api"]');
    if (!existing) {
      const tag = document.createElement('script');
      tag.src = 'https://www.youtube.com/iframe_api';
      tag.async = true;
      document.head.appendChild(tag);
    }
  });
  return ytApiPromise;
}

interface Props {
  video: TopicVideoMeta;
  topicCode: string;
  topicTitle: string;
  progress: VideoProgress | undefined;
  isOnline: boolean;
  onSampleProgress: (sample: {
    topicId: string;
    youtubeId: string;
    currentSec: number;
    durationSec: number;
    deltaWatchedSec: number;
  }) => { wasSkipBlocked: boolean; snapBackSec: number | null; justCompleted: boolean };
  onClose?: () => void;
}

const SPEEDS = [1, 1.25, 1.5] as const;

export function FocusVideoPlayer({
  video,
  topicCode,
  topicTitle,
  progress,
  isOnline,
  onSampleProgress,
  onClose,
}: Props) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const playerHostRef = useRef<HTMLDivElement | null>(null);
  const playerRef = useRef<YTPlayerInstance | null>(null);
  const sampleRef = useRef(onSampleProgress);
  sampleRef.current = onSampleProgress;

  const [ready, setReady] = useState(false);
  const [playing, setPlaying] = useState(false);
  const [currentSec, setCurrentSec] = useState(progress?.maxReachedSec ?? 0);
  const [durationSec, setDurationSec] = useState(progress?.durationSec || video.durationSec || 600);
  const [speed, setSpeed] = useState<(typeof SPEEDS)[number]>(1);
  const [skipNotice, setSkipNotice] = useState<string | null>(null);
  const [embedError, setEmbedError] = useState(false);

  const maxReached = Math.max(progress?.maxReachedSec ?? 0, currentSec);
  const completedPct = progress?.completedPct ?? Math.min(100, Math.round((maxReached / Math.max(1, durationSec)) * 100));
  const isCompleted = Boolean(progress?.isCompleted);

  const showSkipToast = (msg: string) => {
    setSkipNotice(msg);
    window.setTimeout(() => setSkipNotice(null), 2600);
  };

  // Mount YouTube IFrame Player ONLY when online
  useEffect(() => {
    if (!isOnline) {
      setPlaying(false);
      setReady(false);
      return;
    }

    let cancelled = false;
    setEmbedError(false);
    setReady(false);

    void loadYouTubeIframeApi().then(() => {
      if (cancelled || !playerHostRef.current || !window.YT?.Player) return;
      playerHostRef.current.innerHTML = '';
      const mountEl = document.createElement('div');
      mountEl.style.width = '100%';
      mountEl.style.height = '100%';
      playerHostRef.current.appendChild(mountEl);

      const startAt = Math.floor(
        progress && !progress.isCompleted && progress.maxReachedSec > 5
          ? progress.maxReachedSec
          : 0,
      );

      playerRef.current = new window.YT.Player(mountEl, {
        host: 'https://www.youtube-nocookie.com',
        width: '100%',
        height: '100%',
        videoId: video.youtubeId,
        playerVars: {
          controls: 0,
          disablekb: 1,
          rel: 0,
          modestbranding: 1,
          fs: 0,
          playsinline: 1,
          iv_load_policy: 3,
          start: startAt,
        },
        events: {
          onReady: (ev) => {
            if (cancelled) return;
            const d = ev.target.getDuration?.() || video.durationSec || 600;
            if (d > 0) setDurationSec(Math.round(d));
            setReady(true);
          },
          onStateChange: (ev) => {
            if (cancelled) return;
            const st = window.YT?.PlayerState;
            const isNowPlaying = ev.data === (st?.PLAYING ?? 1);
            setPlaying(isNowPlaying);
            if (ev.data === (st?.ENDED ?? 0)) {
              const d = ev.target.getDuration?.() || durationSec;
              sampleRef.current({
                topicId: video.topicId,
                youtubeId: video.youtubeId,
                currentSec: d,
                durationSec: d,
                deltaWatchedSec: 1,
              });
            }
          },
          onError: () => {
            if (!cancelled) setEmbedError(true);
          },
        },
      });
    });

    return () => {
      cancelled = true;
      try {
        playerRef.current?.destroy();
      } catch {
        // ignore teardown error
      }
      playerRef.current = null;
    };
  }, [isOnline, video.topicId, video.youtubeId]);

  // Real-time Anti-Skip & Progress Polling (every 1s while playing)
  useEffect(() => {
    if (!isOnline || !playing) return;
    let lastTick = Date.now();
    const timer = window.setInterval(() => {
      const p = playerRef.current;
      if (!p) return;
      const now = Date.now();
      const dt = Math.min(3, (now - lastTick) / 1000);
      lastTick = now;
      const cur = p.getCurrentTime?.() ?? 0;
      const dur = p.getDuration?.() || durationSec || video.durationSec;
      if (dur > 0) setDurationSec(Math.round(dur));
      setCurrentSec(cur);

      const res = sampleRef.current({
        topicId: video.topicId,
        youtubeId: video.youtubeId,
        currentSec: cur,
        durationSec: dur,
        deltaWatchedSec: dt,
      });

      if (res.wasSkipBlocked && res.snapBackSec !== null) {
        p.seekTo(res.snapBackSec, true);
        setCurrentSec(res.snapBackSec);
        showSkipToast('Focus Guard: finish watching to unlock ahead');
      }
    }, 1000);

    return () => window.clearInterval(timer);
  }, [isOnline, playing, durationSec, video.topicId, video.youtubeId, video.durationSec]);

  const togglePlay = () => {
    const p = playerRef.current;
    if (!p || !ready) return;
    if (playing) {
      p.pauseVideo();
    } else {
      p.playVideo();
    }
  };

  const rewind10 = () => {
    const p = playerRef.current;
    if (!p || !ready) return;
    const next = Math.max(0, (p.getCurrentTime?.() ?? currentSec) - 10);
    p.seekTo(next, true);
    setCurrentSec(next);
  };

  const cycleSpeed = () => {
    const idx = SPEEDS.indexOf(speed);
    const next = SPEEDS[(idx + 1) % SPEEDS.length];
    setSpeed(next);
    try {
      playerRef.current?.setPlaybackRate(next);
    } catch {
      // ignore
    }
  };

  const handleBarClick = (e: React.MouseEvent<HTMLDivElement>) => {
    const p = playerRef.current;
    if (!p || !ready) return;
    const rect = e.currentTarget.getBoundingClientRect();
    const ratio = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
    const targetSec = ratio * durationSec;
    const allowedMax = isCompleted ? durationSec : (progress?.maxReachedSec ?? 0);

    if (targetSec > allowedMax + 2) {
      sampleRef.current({
        topicId: video.topicId,
        youtubeId: video.youtubeId,
        currentSec: targetSec,
        durationSec,
        deltaWatchedSec: 0,
      });
      showSkipToast('Finish watching to unlock ahead — rewind anytime');
      return;
    }

    p.seekTo(targetSec, true);
    setCurrentSec(targetSec);
  };

  const toggleFullscreen = () => {
    if (!containerRef.current) return;
    if (document.fullscreenElement) {
      void document.exitFullscreen();
    } else {
      void containerRef.current.requestFullscreen?.();
    }
  };

  // UNIFIED OFFLINE LOGO STATE — Zero broken iframe or empty video banner!
  if (!isOnline) {
    return (
      <div
        data-testid="focus-video-offline-card"
        className="overflow-hidden rounded-xl border border-[#E6E1D6] bg-[#FAF8F4] p-6 text-center"
      >
        <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-2xl border border-[#E6E1D6] bg-white p-3 shadow-sm">
          <img
            src="./brand-logo.png"
            alt="ACCI OS Logo"
            className="h-full w-full object-contain"
          />
        </div>
        <div className="mt-3 inline-flex items-center gap-1.5 rounded-full border border-[#F0CFC0] bg-[#FAEDE7] px-2.5 py-0.5 text-[11px] font-semibold text-[#9A3412]">
          <WifiOff className="h-3 w-3" /> Offline Mode
        </div>
        <h4 className="mt-2.5 text-sm font-bold text-[#1C1917]">
          Connect briefly to stream this lecture
        </h4>
        <p className="mx-auto mt-1 max-w-md text-xs leading-relaxed text-[#57534E]">
          You&apos;re offline right now. Your 34 notes, 151 visuals, 35 lab workbooks, and 50 mock
          tests stay 100% ready offline — reconnect anytime to watch{' '}
          <span className="font-semibold text-[#1C1917]">Topic {topicCode}</span>.
        </p>
        {onClose && (
          <button
            onClick={onClose}
            className="mt-4 rounded-lg border border-[#E6E1D6] bg-white px-3.5 py-1.5 text-xs font-semibold text-[#1C1917] hover:bg-[#EFECE4]"
          >
            Back to Topic
          </button>
        )}
      </div>
    );
  }

  const playedPct = Math.min(100, (currentSec / Math.max(1, durationSec)) * 100);
  const unlockedPct = isCompleted
    ? 100
    : Math.min(100, ((progress?.maxReachedSec ?? 0) / Math.max(1, durationSec)) * 100);

  return (
    <div
      ref={containerRef}
      data-testid="focus-video-player"
      className="overflow-hidden rounded-xl border border-[#E6E1D6] bg-white shadow-sm"
    >
      {/* Header strip */}
      <div className="flex items-start justify-between gap-3 border-b border-[#EFECE4] bg-[#FAF8F4] px-4 py-3">
        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded-md bg-[#EBF2ED] px-2 py-0.5 font-mono text-[11px] font-bold text-[#2D4F38]">
              Topic {topicCode}
            </span>
            <span className="text-[11px] font-medium text-[#78716C]">{video.channel}</span>
            <span className="rounded border border-[#E6E1D6] bg-white px-1.5 py-0.5 text-[10px] font-semibold text-[#57534E]">
              {video.language}
            </span>
            {isCompleted && (
              <span className="inline-flex items-center gap-1 rounded-full bg-[#EBF2ED] px-2 py-0.5 text-[10px] font-bold text-[#2D4F38]">
                <CheckCircle2 className="h-3 w-3" /> Completed
              </span>
            )}
          </div>
          <h4 className="mt-1 truncate text-sm font-bold text-[#1C1917]" title={video.title}>
            {video.title}
          </h4>
          <p className="truncate text-[11px] text-[#78716C]">{topicTitle}</p>
        </div>
        {onClose && (
          <button
            onClick={onClose}
            className="rounded-lg border border-[#E6E1D6] bg-white p-1.5 text-[#57534E] hover:bg-[#EFECE4] hover:text-[#1C1917]"
            title="Close lecture player"
          >
            <X className="h-4 w-4" />
          </button>
        )}
      </div>

      {/* 16:9 Focus Viewport + Transparent Click-Shield (blocks YouTube escape clicks) */}
      <div className="relative aspect-video w-full overflow-hidden bg-[#1C1917]">
        <div ref={playerHostRef} className="absolute inset-0 h-full w-full [&>iframe]:h-full [&>iframe]:w-full" />

        {/* Click-shield prevents escaping to youtube.com while toggling Play/Pause */}
        <button
          type="button"
          onClick={togglePlay}
          aria-label={playing ? 'Pause lecture' : 'Play lecture'}
          className="absolute inset-0 z-10 flex items-center justify-center bg-transparent transition hover:bg-black/10"
        >
          {!playing && !embedError && (
            <span className="flex h-14 w-14 items-center justify-center rounded-full bg-[#2D4F38]/95 text-white shadow-lg ring-4 ring-white/25">
              <Play className="ml-0.5 h-6 w-6 fill-current" />
            </span>
          )}
        </button>

        {embedError && (
          <div className="absolute inset-0 z-20 flex flex-col items-center justify-center bg-[#FAF8F4] p-6 text-center">
            <img src="./brand-logo.png" alt="ACCI OS" className="h-12 w-12 object-contain" />
            <p className="mt-2 text-xs font-semibold text-[#1C1917]">
              Unable to load lecture stream right now.
            </p>
            <p className="mt-1 text-[11px] text-[#78716C]">
              Check your internet connection or study the offline notes & visuals below.
            </p>
          </div>
        )}

        {skipNotice && (
          <div
            data-testid="skip-guard-toast"
            className="absolute bottom-3 left-1/2 z-20 flex -translate-x-1/2 items-center gap-1.5 rounded-full bg-[#1C1917]/95 px-3.5 py-1.5 text-xs font-semibold text-white shadow-lg"
          >
            <ShieldAlert className="h-3.5 w-3.5 text-[#EAB308]" />
            <span>{skipNotice}</span>
          </div>
        )}
      </div>

      {/* Custom ACCI OS Anti-Skip Control Bar */}
      <div className="space-y-2.5 border-t border-[#EFECE4] bg-[#FAF8F4] px-4 py-3">
        {/* Progress bar: darker moss = current pos, light sage = unlocked watched range */}
        <div
          data-testid="focus-video-progress-bar"
          onClick={handleBarClick}
          className="relative h-2.5 w-full cursor-pointer overflow-hidden rounded-full bg-[#E6E1D6]"
          title={
            isCompleted
              ? 'Seek anywhere (lecture completed)'
              : 'Rewind anywhere up to watched progress; forward skipping is locked'
          }
        >
          <div
            className="absolute inset-y-0 left-0 rounded-full bg-[#B9D3C0]"
            style={{ width: `${unlockedPct}%` }}
          />
          <div
            className="absolute inset-y-0 left-0 rounded-full bg-[#2D4F38] transition-all"
            style={{ width: `${playedPct}%` }}
          />
        </div>

        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={togglePlay}
              disabled={!ready}
              className="inline-flex items-center gap-1.5 rounded-lg bg-[#2D4F38] px-3 py-1.5 text-xs font-semibold text-white hover:bg-[#223D2B] disabled:opacity-50"
            >
              {playing ? <Pause className="h-3.5 w-3.5" /> : <Play className="h-3.5 w-3.5" />}
              <span>{playing ? 'Pause' : 'Play'}</span>
            </button>

            <button
              type="button"
              onClick={rewind10}
              disabled={!ready}
              className="inline-flex items-center gap-1 rounded-lg border border-[#E6E1D6] bg-white px-2.5 py-1.5 text-xs font-semibold text-[#1C1917] hover:bg-[#EFECE4] disabled:opacity-50"
              title="Rewind 10 seconds"
            >
              <RotateCcw className="h-3.5 w-3.5" /> −10s
            </button>

            <button
              type="button"
              onClick={cycleSpeed}
              disabled={!ready}
              className="rounded-lg border border-[#E6E1D6] bg-white px-2.5 py-1.5 font-mono text-xs font-semibold text-[#1C1917] hover:bg-[#EFECE4] disabled:opacity-50"
              title="Playback speed"
            >
              {speed}×
            </button>

            <span className="ml-1 font-mono text-xs text-[#57534E] tabular-nums">
              {formatDurationSeconds(currentSec)} / {formatDurationSeconds(durationSec)}
            </span>
          </div>

          <div className="flex items-center gap-2">
            <span className="rounded-md border border-[#E6E1D6] bg-white px-2 py-1 font-mono text-[11px] font-semibold text-[#2D4F38] tabular-nums">
              {completedPct}% watched
              {!isCompleted ? ` (≥${VIDEO_COMPLETION_THRESHOLD_PCT}% marks Revised)` : ''}
            </span>
            <button
              type="button"
              onClick={toggleFullscreen}
              className="rounded-lg border border-[#E6E1D6] bg-white p-1.5 text-[#57534E] hover:bg-[#EFECE4] hover:text-[#1C1917]"
              title="Toggle fullscreen"
            >
              <Maximize2 className="h-3.5 w-3.5" />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
