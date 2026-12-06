import { useEffect, useRef, useState } from 'react';
import {
  CheckCircle2,
  Expand,
  Link2,
  Maximize2,
  Minimize2,
  Minus,
  Pause,
  Pin,
  Play,
  RotateCcw,
  RotateCw,
  ShieldAlert,
  Shrink,
  Volume2,
  VolumeX,
  WifiOff,
  X,
} from 'lucide-react';
import {
  VIDEO_COMPLETION_THRESHOLD_PCT,
  VIDEO_SKIP_TOLERANCE_SEC,
  extractYouTubeVideoId,
  formatDurationSeconds,
  type TopicVideoMeta,
  type VideoProgress,
} from '@bca/core';

export type VideoWindowMode = 'minimized' | 'normal' | 'expanded' | 'maximized';

declare global {
  interface Window {
    axisAndroid?: {
      setOrientation?: (mode: 'landscape' | 'portrait' | 'auto') => void;
      setImmersive?: (enabled: boolean) => void;
    };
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
            onError?: (ev: { data: number }) => void;
          };
        },
      ) => YTPlayerInstance;
      PlayerState?: {
        UNSTARTED: number;
        ENDED: number;
        PLAYING: number;
        PAUSED: number;
        BUFFERING: number;
        CUED: number;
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
  getPlaybackRate: () => number;
  setPlaybackRate: (rate: number) => void;
  isMuted: () => boolean;
  mute: () => void;
  unMute: () => void;
  getIframe: () => HTMLIFrameElement;
  destroy: () => void;
}

// Singleton YouTube IFrame API loader — guarantees script is loaded exactly once
let ytApiSingletonPromise: Promise<void> | null = null;
function loadYouTubeIframeApi(): Promise<void> {
  if (typeof window === 'undefined') return Promise.resolve();
  if (window.YT?.Player) return Promise.resolve();
  if (ytApiSingletonPromise) return ytApiSingletonPromise;

  ytApiSingletonPromise = new Promise<void>((resolve) => {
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
  return ytApiSingletonPromise;
}

interface Props {
  video: TopicVideoMeta;
  topicCode: string;
  topicTitle: string;
  progress: VideoProgress | undefined;
  isOnline: boolean;
  startSec?: number;
  endSec?: number | null;
  windowMode?: VideoWindowMode;
  onWindowModeChange?: (mode: VideoWindowMode) => void;
  onSampleProgress: (sample: {
    topicId: string;
    youtubeId: string;
    currentSec: number;
    durationSec: number;
    deltaWatchedSec: number;
    forceComplete?: boolean;
  }) => { wasSkipBlocked: boolean; snapBackSec: number | null; justCompleted: boolean };
  onPinNote?: (payload: {
    topicCode: string;
    topicTitle: string;
    timestampSec: number;
    videoTitle: string;
  }) => void;
  onClose?: () => void;
}

export function FocusVideoPlayer({
  video,
  topicCode,
  topicTitle,
  progress,
  isOnline,
  startSec = 0,
  endSec = null,
  windowMode: controlledMode,
  onWindowModeChange,
  onSampleProgress,
  onPinNote,
  onClose,
}: Props) {
  const wrapperRef = useRef<HTMLDivElement | null>(null);
  const hostContainerRef = useRef<HTMLDivElement | null>(null);
  const playerRef = useRef<YTPlayerInstance | null>(null);

  // Store callbacks in refs so parent re-renders or Firestore snapshots NEVER remount YT.Player
  const onProgressSyncRef = useRef(onSampleProgress);
  onProgressSyncRef.current = onSampleProgress;
  const onPinNoteRef = useRef(onPinNote);
  onPinNoteRef.current = onPinNote;

  // Live contiguous tracking refs (updated without triggering player recreation)
  const maxWatchedRef = useRef<number>(Math.max(startSec, progress?.maxReachedSec ?? 0));
  const completedRef = useRef<boolean>(Boolean(progress?.isCompleted));
  const durationRef = useRef<number>(
    endSec && endSec > startSec
      ? endSec
      : progress?.durationSec || video.durationSec || 600,
  );
  const currentSecRef = useRef<number>(
    progress && !progress.isCompleted && progress.maxReachedSec > startSec + 3
      ? progress.maxReachedSec
      : startSec,
  );
  const pendingDeltaRef = useRef<number>(0);
  const tickCounterRef = useRef<number>(0);

  const [internalMode, setInternalMode] = useState<VideoWindowMode>('normal');
  const mode = controlledMode ?? internalMode;
  const setMode = (next: VideoWindowMode) => {
    setInternalMode(next);
    onWindowModeChange?.(next);
  };

  const [customVideoId, setCustomVideoId] = useState<string | null>(null);
  const [customUrlInput, setCustomUrlInput] = useState('');
  const [customUrlError, setCustomUrlError] = useState<string | null>(null);

  const [isReady, setIsReady] = useState(false);
  const [isPlaying, setIsPlaying] = useState(false);
  const [isMuted, setIsMuted] = useState(false);
  const [isLandscape, setIsLandscape] = useState(false);
  const [currentSec, setCurrentSec] = useState<number>(currentSecRef.current);
  const [maxWatchedSec, setMaxWatchedSec] = useState<number>(maxWatchedRef.current);
  const [realDurationSec, setRealDurationSec] = useState<number>(durationRef.current);
  const [isCompleted, setIsCompleted] = useState<boolean>(completedRef.current);
  const [embedErrorCode, setEmbedErrorCode] = useState<number | null>(null);
  const [toastMsg, setToastMsg] = useState<string | null>(null);
  const [pinFlash, setPinFlash] = useState(false);

  const moduleId = video.topicId;
  const activeVideoId = customVideoId ?? video.youtubeId;
  const toastTimerRef = useRef<number | null>(null);

  const showToast = (msg: string) => {
    setToastMsg(msg);
    if (toastTimerRef.current) window.clearTimeout(toastTimerRef.current);
    toastTimerRef.current = window.setTimeout(() => setToastMsg(null), 2600);
  };

  // Reset per-module custom override cleanly when switching lessons
  useEffect(() => {
    setCustomVideoId(null);
    setCustomUrlInput('');
    setCustomUrlError(null);
    setEmbedErrorCode(null);
    const initialMax = Math.max(startSec, progress?.maxReachedSec ?? 0);
    maxWatchedRef.current = initialMax;
    completedRef.current = Boolean(progress?.isCompleted);
    durationRef.current =
      endSec && endSec > startSec
        ? endSec
        : progress?.durationSec || video.durationSec || 600;
    const resumeAt =
      progress && !progress.isCompleted && progress.maxReachedSec > startSec + 3
        ? progress.maxReachedSec
        : startSec;
    currentSecRef.current = resumeAt;
    setCurrentSec(resumeAt);
    setMaxWatchedSec(initialMax);
    setRealDurationSec(durationRef.current);
    setIsCompleted(completedRef.current);
  }, [moduleId, video.youtubeId, startSec, endSec]);

  // Lightweight sync for higher incoming Firestore progress — NEVER touches playerRef!
  useEffect(() => {
    if (!progress) return;
    if (progress.maxReachedSec > maxWatchedRef.current) {
      maxWatchedRef.current = progress.maxReachedSec;
      setMaxWatchedSec(progress.maxReachedSec);
    }
    if (progress.isCompleted && !completedRef.current) {
      completedRef.current = true;
      setIsCompleted(true);
    }
  }, [progress?.maxReachedSec, progress?.isCompleted]);

  const flushProgressToStore = (opts?: { forceComplete?: boolean }) => {
    const delta = pendingDeltaRef.current;
    pendingDeltaRef.current = 0;
    const dur = Math.max(1, durationRef.current);
    const cur = opts?.forceComplete ? dur : Math.min(dur, Math.max(0, maxWatchedRef.current));
    const res = onProgressSyncRef.current({
      topicId: moduleId,
      youtubeId: activeVideoId,
      currentSec: cur,
      durationSec: dur,
      deltaWatchedSec: delta,
      forceComplete: opts?.forceComplete,
    });
    if (res.justCompleted) {
      completedRef.current = true;
      setIsCompleted(true);
      showToast('Lesson verified (≥95%) — Topic marked Revised!');
    }
  };

  // Strict Lifecycle Mounting: ONLY depends on [moduleId, activeVideoId, startSec, endSec, isOnline]
  useEffect(() => {
    if (!isOnline) {
      setIsPlaying(false);
      setIsReady(false);
      return;
    }

    let cancelled = false;
    setIsReady(false);
    setIsPlaying(false);
    setEmbedErrorCode(null);

    const resolveDynamicDuration = (p: YTPlayerInstance) => {
      try {
        const liveDur = p.getDuration?.() ?? 0;
        if (liveDur > 0) {
          const effDur = endSec && endSec > startSec ? Math.min(liveDur, endSec) : liveDur;
          durationRef.current = Math.round(effDur);
          setRealDurationSec(Math.round(effDur));
        }
      } catch {
        // ignore
      }
    };

    const enforceSpeedLock = (p: YTPlayerInstance) => {
      try {
        if (p.getPlaybackRate?.() !== 1) {
          p.setPlaybackRate(1);
        }
      } catch {
        // ignore
      }
    };

    void loadYouTubeIframeApi().then(() => {
      if (cancelled || !hostContainerRef.current || !window.YT?.Player) return;
      hostContainerRef.current.innerHTML = '';
      const mountNode = document.createElement('div');
      mountNode.style.width = '100%';
      mountNode.style.height = '100%';
      hostContainerRef.current.appendChild(mountNode);

      const resumeAt = Math.max(
        startSec,
        completedRef.current ? startSec : Math.floor(maxWatchedRef.current),
      );
      const isHttpOrigin =
        typeof window !== 'undefined' && /^https?:\/\//i.test(window.location.origin);

      const playerVars: Record<string, string | number> = {
        autoplay: 0,
        controls: 0,
        disablekb: 1,
        modestbranding: 1,
        rel: 0,
        fs: 0,
        playsinline: 1,
        iv_load_policy: 3,
        enablejsapi: 1,
        start: Math.floor(resumeAt),
      };
      if (endSec && endSec > startSec) {
        playerVars.end = Math.floor(endSec);
      }
      if (isHttpOrigin) {
        playerVars.origin = window.location.origin;
      }

      playerRef.current = new window.YT.Player(mountNode, {
        host: 'https://www.youtube-nocookie.com',
        width: '100%',
        height: '100%',
        videoId: activeVideoId,
        playerVars,
        events: {
          onReady: (ev) => {
            if (cancelled) return;
            const p = ev.target;
            // Lock iframe non-interactive so YouTube hover chrome/logo/Share never wake up
            try {
              const iframe = p.getIframe?.();
              if (iframe) {
                iframe.style.pointerEvents = 'none';
                iframe.style.width = '100%';
                iframe.style.height = '100%';
                iframe.setAttribute('tabindex', '-1');
              }
            } catch {
              // ignore
            }
            resolveDynamicDuration(p);
            enforceSpeedLock(p);
            setIsMuted(Boolean(p.isMuted?.()));
            setIsReady(true);
          },
          onStateChange: (ev) => {
            if (cancelled) return;
            const st = window.YT?.PlayerState;
            const p = ev.target;
            resolveDynamicDuration(p);

            if (ev.data === (st?.PLAYING ?? 1)) {
              enforceSpeedLock(p);
              setIsPlaying(true);
            } else if (ev.data === (st?.PAUSED ?? 2)) {
              setIsPlaying(false);
              flushProgressToStore();
            } else if (ev.data === (st?.ENDED ?? 0)) {
              setIsPlaying(false);
              maxWatchedRef.current = durationRef.current;
              setMaxWatchedSec(durationRef.current);
              setCurrentSec(durationRef.current);
              flushProgressToStore({ forceComplete: true });
            } else if (ev.data === (st?.UNSTARTED ?? -1) || ev.data === (st?.CUED ?? 5)) {
              setIsPlaying(false);
            }
          },
          onError: (ev) => {
            if (!cancelled) {
              setIsPlaying(false);
              setEmbedErrorCode(ev?.data ?? 150);
            }
          },
        },
      });
    });

    // 250ms Strict 1x Speed Lock + Anti-Skip Watchdog + Dynamic Duration + 8s Periodic Sync
    tickCounterRef.current = 0;
    const watchdog = window.setInterval(() => {
      const p = playerRef.current;
      if (!p || cancelled) return;

      // Always keep dynamic duration fresh
      resolveDynamicDuration(p);

      let cur = 0;
      try {
        cur = p.getCurrentTime?.() ?? 0;
      } catch {
        return;
      }

      // Hard 1x speed lock on every tick
      enforceSpeedLock(p);

      // End-sec clip guard if an endSec cap was specified
      if (endSec && cur >= endSec) {
        try {
          p.pauseVideo();
        } catch {
          // ignore
        }
        maxWatchedRef.current = endSec;
        setMaxWatchedSec(endSec);
        setCurrentSec(endSec);
        flushProgressToStore({ forceComplete: true });
        return;
      }

      // Forward-skip watchdog: clamp immediately if currentTime > maxWatched + 2.5s
      if (!completedRef.current && cur > maxWatchedRef.current + VIDEO_SKIP_TOLERANCE_SEC) {
        const clampSec = Math.max(startSec, maxWatchedRef.current);
        try {
          p.seekTo(clampSec, true);
        } catch {
          // ignore
        }
        currentSecRef.current = clampSec;
        setCurrentSec(clampSec);
        onProgressSyncRef.current({
          topicId: moduleId,
          youtubeId: activeVideoId,
          currentSec: cur,
          durationSec: durationRef.current,
          deltaWatchedSec: 0,
        });
        showToast('Focus Guard: finish watching at 1× to unlock ahead');
        return;
      }

      // Advance contiguous progress when playing forward
      const prevCur = currentSecRef.current;
      currentSecRef.current = cur;
      setCurrentSec(cur);

      if (cur > prevCur && cur - prevCur <= 1.2) {
        pendingDeltaRef.current += cur - prevCur;
        if (cur > maxWatchedRef.current) {
          maxWatchedRef.current = cur;
          setMaxWatchedSec(cur);
        }
        // Check 95% completion threshold immediately
        const dur = Math.max(1, durationRef.current);
        const pct = Math.round((maxWatchedRef.current / dur) * 100);
        if (!completedRef.current && pct >= VIDEO_COMPLETION_THRESHOLD_PCT) {
          flushProgressToStore();
        }
      }

      // Sync to store/Firestore every ~8 seconds (32 * 250ms = 8000ms)
      tickCounterRef.current += 1;
      if (tickCounterRef.current % 32 === 0 && pendingDeltaRef.current > 0.5) {
        flushProgressToStore();
      }
    }, 250);

    return () => {
      cancelled = true;
      window.clearInterval(watchdog);
      if (pendingDeltaRef.current > 0.5) {
        flushProgressToStore();
      }
      try {
        playerRef.current?.destroy();
      } catch {
        // ignore
      }
      playerRef.current = null;
    };
  }, [moduleId, activeVideoId, startSec, endSec, isOnline]);

  // Maximized mode side-effects: Esc exits to normal, Desktop Fullscreen API, Android Immersive bridge
  useEffect(() => {
    const isMax = mode === 'maximized';
    if (isMax) {
      if (window.axisAndroid?.setImmersive) {
        window.axisAndroid.setImmersive(true);
      } else {
        void wrapperRef.current?.requestFullscreen?.().catch(() => {
          // Graceful fallback to CSS fixed inset-0 z-50
        });
      }
    } else {
      if (window.axisAndroid?.setImmersive) {
        window.axisAndroid.setImmersive(false);
      } else if (document.fullscreenElement === wrapperRef.current) {
        void document.exitFullscreen?.().catch(() => {});
      }
    }

    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && mode === 'maximized') {
        e.preventDefault();
        setMode('normal');
      }
    };
    const onFullscreenChange = () => {
      if (!document.fullscreenElement && mode === 'maximized' && !window.axisAndroid) {
        setMode('normal');
      }
    };
    window.addEventListener('keydown', onKeyDown);
    document.addEventListener('fullscreenchange', onFullscreenChange);
    return () => {
      window.removeEventListener('keydown', onKeyDown);
      document.removeEventListener('fullscreenchange', onFullscreenChange);
    };
  }, [mode]);

  // Always reset Android orientation & immersive flags on unmount
  useEffect(() => {
    return () => {
      window.axisAndroid?.setImmersive?.(false);
      window.axisAndroid?.setOrientation?.('auto');
      if (toastTimerRef.current) window.clearTimeout(toastTimerRef.current);
    };
  }, []);

  const togglePlay = () => {
    const p = playerRef.current;
    if (!p || !isReady) return;
    if (isPlaying) {
      p.pauseVideo();
    } else {
      try {
        if (p.getPlaybackRate?.() !== 1) p.setPlaybackRate(1);
      } catch {
        // ignore
      }
      p.playVideo();
    }
  };

  const rewindBy = (seconds: number) => {
    const p = playerRef.current;
    if (!p || !isReady) return;
    const next = Math.max(startSec, (p.getCurrentTime?.() ?? currentSec) - seconds);
    p.seekTo(next, true);
    currentSecRef.current = next;
    setCurrentSec(next);
  };

  const toggleMute = () => {
    const p = playerRef.current;
    if (!p || !isReady) return;
    if (isMuted) {
      p.unMute();
      setIsMuted(false);
    } else {
      p.mute();
      setIsMuted(true);
    }
  };

  const handleProgressBarClick = (e: React.MouseEvent<HTMLDivElement>) => {
    const p = playerRef.current;
    if (!p || !isReady) return;
    const rect = e.currentTarget.getBoundingClientRect();
    const ratio = Math.max(0, Math.min(1, (e.clientX - rect.left) / Math.max(1, rect.width)));
    const targetSec = ratio * realDurationSec;
    const allowedMax = isCompleted ? realDurationSec : maxWatchedRef.current;

    if (targetSec > allowedMax + VIDEO_SKIP_TOLERANCE_SEC) {
      onProgressSyncRef.current({
        topicId: moduleId,
        youtubeId: activeVideoId,
        currentSec: targetSec,
        durationSec: realDurationSec,
        deltaWatchedSec: 0,
      });
      showToast('Rewind only — finish watching at 1× to unlock ahead');
      return;
    }

    p.seekTo(targetSec, true);
    currentSecRef.current = targetSec;
    setCurrentSec(targetSec);
  };

  const handleToggleRotate = () => {
    const next = !isLandscape;
    setIsLandscape(next);
    window.axisAndroid?.setOrientation?.(next ? 'landscape' : 'portrait');
    if (next && mode !== 'maximized') {
      setMode('maximized');
    }
  };

  const handleApplyCustomUrl = (e: React.FormEvent) => {
    e.preventDefault();
    const parsed = extractYouTubeVideoId(customUrlInput);
    if (!parsed) {
      setCustomUrlError('Enter a valid YouTube link or 11-character video ID.');
      return;
    }
    setCustomUrlError(null);
    setEmbedErrorCode(null);
    setCustomVideoId(parsed);
    showToast('Switched to custom YouTube lecture');
  };

  const handlePinNote = () => {
    onPinNoteRef.current?.({
      topicCode,
      topicTitle,
      timestampSec: Math.floor(currentSec),
      videoTitle: video.title,
    });
    setPinFlash(true);
    showToast(`Pinned note at ${formatDurationSeconds(currentSec)}`);
    window.setTimeout(() => setPinFlash(false), 1800);
  };

  // UNIFIED OFFLINE LOGO STATE — Zero broken iframe or empty video banner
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
            type="button"
            onClick={onClose}
            className="mt-4 rounded-lg border border-[#E6E1D6] bg-white px-3.5 py-1.5 text-xs font-semibold text-[#1C1917] hover:bg-[#EFECE4]"
          >
            Back to Topic
          </button>
        )}
      </div>
    );
  }

  const isMinimized = mode === 'minimized';
  const isExpanded = mode === 'expanded';
  const isMaximized = mode === 'maximized';

  const watchedPct = isCompleted
    ? 100
    : Math.min(100, Math.round((maxWatchedSec / Math.max(1, realDurationSec)) * 100));
  const playedPct = Math.min(100, (currentSec / Math.max(1, realDurationSec)) * 100);
  const unlockedPct = isCompleted
    ? 100
    : Math.min(100, (maxWatchedSec / Math.max(1, realDurationSec)) * 100);

  // ONE persistent root wrapper & ONE persistent hostContainerRef across all 4 modes (zero remount!)
  return (
    <div
      ref={wrapperRef}
      data-testid="focus-video-player"
      data-window-mode={mode}
      className={
        isMaximized
          ? 'fixed inset-0 z-50 flex flex-col bg-[#111110] text-white'
          : 'overflow-hidden rounded-xl border border-[#E6E1D6] bg-white shadow-sm'
      }
    >
      {/* Slim Top Bar (h-9) */}
      <div
        className={`flex h-9 shrink-0 items-center justify-between gap-2 border-b px-3 ${
          isMaximized
            ? 'border-white/10 bg-[#141412]/95 text-white'
            : 'border-[#EFECE4] bg-[#FAF8F4] text-[#1C1917]'
        }`}
      >
        <div className="flex min-w-0 items-center gap-2">
          <span
            className={`shrink-0 rounded px-1.5 py-0.5 font-mono text-[10px] font-bold ${
              isMaximized ? 'bg-[#2D4F38] text-white' : 'bg-[#EBF2ED] text-[#2D4F38]'
            }`}
          >
            {topicCode}
          </span>
          <span className="truncate text-xs font-semibold" title={video.title}>
            {video.title}
          </span>
          <span
            className={`hidden shrink-0 text-[10px] sm:inline ${
              isMaximized ? 'text-white/60' : 'text-[#78716C]'
            }`}
          >
            • {video.channel}
          </span>
          {isCompleted && (
            <span className="inline-flex shrink-0 items-center gap-1 rounded-full bg-[#2D4F38] px-1.5 py-0.5 text-[10px] font-bold text-white">
              <CheckCircle2 className="h-2.5 w-2.5" /> Verified
            </span>
          )}
        </div>

        {/* Mode Controls: Rotate (mobile), Min, Expand (desktop), Max, Close */}
        <div className="flex shrink-0 items-center gap-1">
          <button
            type="button"
            onClick={handleToggleRotate}
            title="Rotate landscape / portrait"
            className={`inline-flex h-6 items-center gap-1 rounded px-1.5 text-[11px] font-medium md:hidden ${
              isMaximized ? 'text-white/80 hover:bg-white/10' : 'text-[#57534E] hover:bg-[#EFECE4]'
            }`}
          >
            <RotateCw className="h-3.5 w-3.5" />
          </button>

          <button
            type="button"
            data-testid="video-mode-min"
            onClick={() => setMode(isMinimized ? 'normal' : 'minimized')}
            title={isMinimized ? 'Restore video canvas' : 'Minimize (audio keeps playing)'}
            className={`inline-flex h-6 items-center gap-1 rounded px-1.5 text-[11px] font-medium ${
              isMinimized
                ? 'bg-[#2D4F38] text-white'
                : isMaximized
                  ? 'text-white/80 hover:bg-white/10'
                  : 'text-[#57534E] hover:bg-[#EFECE4]'
            }`}
          >
            <Minus className="h-3.5 w-3.5" />
            <span className="hidden sm:inline">Min</span>
          </button>

          <button
            type="button"
            data-testid="video-mode-expand"
            onClick={() => setMode(isExpanded ? 'normal' : 'expanded')}
            title={isExpanded ? 'Standard column width' : 'Expand theater width'}
            className={`hidden h-6 items-center gap-1 rounded px-1.5 text-[11px] font-medium md:inline-flex ${
              isExpanded
                ? 'bg-[#2D4F38] text-white'
                : isMaximized
                  ? 'text-white/80 hover:bg-white/10'
                  : 'text-[#57534E] hover:bg-[#EFECE4]'
            }`}
          >
            {isExpanded ? <Shrink className="h-3.5 w-3.5" /> : <Expand className="h-3.5 w-3.5" />}
            <span>{isExpanded ? 'Normal' : 'Expand'}</span>
          </button>

          <button
            type="button"
            data-testid="video-mode-max"
            onClick={() => setMode(isMaximized ? 'normal' : 'maximized')}
            title={isMaximized ? 'Exit full-screen focus (Esc)' : 'Maximize full-screen focus'}
            className={`inline-flex h-6 items-center gap-1 rounded px-1.5 text-[11px] font-medium ${
              isMaximized
                ? 'bg-white/15 text-white hover:bg-white/25'
                : 'text-[#57534E] hover:bg-[#EFECE4]'
            }`}
          >
            {isMaximized ? <Minimize2 className="h-3.5 w-3.5" /> : <Maximize2 className="h-3.5 w-3.5" />}
            <span className="hidden sm:inline">{isMaximized ? 'Exit' : 'Max'}</span>
          </button>

          {onClose && (
            <button
              type="button"
              onClick={() => {
                if (isMaximized) setMode('normal');
                onClose();
              }}
              title="Close lecture player"
              className={`inline-flex h-6 w-6 items-center justify-center rounded ${
                isMaximized ? 'text-white/80 hover:bg-white/10' : 'text-[#57534E] hover:bg-[#EFECE4]'
              }`}
            >
              <X className="h-3.5 w-3.5" />
            </button>
          )}
        </div>
      </div>

      {/* Persistent Single Video Canvas — switches purely via CSS classes so YT.Player NEVER remounts */}
      <div
        className={`relative w-full overflow-hidden bg-[#111110] ${
          isMinimized
            ? 'pointer-events-none h-0 opacity-0'
            : isMaximized
              ? 'min-h-0 flex-1'
              : 'aspect-video'
        }`}
      >
        {/* Non-interactive iframe host: hover/tap NEVER wakes up YouTube Share/Title/Logo chrome */}
        <div
          ref={hostContainerRef}
          className="pointer-events-none absolute inset-0 h-full w-full [&>iframe]:pointer-events-none [&>iframe]:h-full [&>iframe]:w-full"
        />

        {/* Full-Canvas Click/Tap Shield + Opaque Pause Veil (hides YouTube pause recommendations & logo) */}
        {!embedErrorCode && (
          <button
            type="button"
            data-testid="focus-video-shield"
            onClick={togglePlay}
            aria-label={isPlaying ? 'Pause lecture' : 'Play lecture'}
            className={`absolute inset-0 z-10 flex flex-col items-center justify-center transition-opacity duration-200 ${
              isPlaying
                ? 'bg-transparent opacity-0'
                : 'bg-[#141412]/95 px-6 text-center text-white backdrop-blur-sm opacity-100'
            }`}
          >
            {!isPlaying && (
              <>
                <span className="flex h-16 w-16 items-center justify-center rounded-full bg-[#2D4F38] text-white shadow-xl ring-4 ring-white/15 transition hover:scale-105">
                  <Play className="ml-0.5 h-7 w-7 fill-current" />
                </span>
                <span className="mt-3 max-w-lg text-sm font-bold tracking-tight text-white">
                  {video.title}
                </span>
                <span className="mt-1 text-xs text-white/65">
                  Topic {topicCode} • Strict 1× Focus Mode • {isReady ? 'Click to play' : 'Loading lecture...'}
                </span>
              </>
            )}
          </button>
        )}

        {/* Embed Error Recovery (101 / 150 disabled embeds) + Inline Custom YouTube URL Replacement */}
        {embedErrorCode !== null && (
          <div
            data-testid="focus-video-error-recovery"
            className="absolute inset-0 z-20 flex flex-col items-center justify-center bg-[#141412]/95 p-6 text-center text-white"
          >
            <img src="./brand-logo.png" alt="ACCI OS" className="h-10 w-10 object-contain" />
            <p className="mt-2.5 text-sm font-bold">
              Video embed unavailable (YouTube Error {embedErrorCode})
            </p>
            <p className="mt-1 max-w-md text-xs text-white/70">
              The uploader may have restricted embedding. Paste an alternate YouTube lecture URL below to continue inside Focus Mode.
            </p>
            <form
              onSubmit={handleApplyCustomUrl}
              className="mt-3 flex w-full max-w-md items-center gap-2"
            >
              <div className="relative flex-1">
                <Link2 className="pointer-events-none absolute left-2.5 top-2.5 h-3.5 w-3.5 text-white/50" />
                <input
                  value={customUrlInput}
                  onChange={(e) => setCustomUrlInput(e.target.value)}
                  placeholder="https://www.youtube.com/watch?v=..."
                  className="w-full rounded-lg border border-white/20 bg-white/10 py-2 pl-8 pr-3 text-xs text-white placeholder-white/45 focus:border-[#2D4F38] focus:outline-none"
                />
              </div>
              <button
                type="submit"
                className="shrink-0 rounded-lg bg-[#2D4F38] px-3 py-2 text-xs font-semibold text-white hover:bg-[#223D2B]"
              >
                Load Video
              </button>
            </form>
            {customUrlError && (
              <p className="mt-1.5 text-[11px] text-[#FCA5A5]">{customUrlError}</p>
            )}
          </div>
        )}

        {/* Brief Toast Notification */}
        {toastMsg && (
          <div
            data-testid="skip-guard-toast"
            className="pointer-events-none absolute bottom-3 left-1/2 z-30 flex -translate-x-1/2 items-center gap-1.5 rounded-full bg-[#1C1917]/95 px-3.5 py-1.5 text-xs font-semibold text-white shadow-lg ring-1 ring-white/15"
          >
            <ShieldAlert className="h-3.5 w-3.5 text-[#FACC15]" />
            <span>{toastMsg}</span>
          </div>
        )}
      </div>

      {/* Always-Visible Bottom Tracking Bar (Rewind-Only Slider, Play/Pause, -10s, -30s, Mute, 1x Lock, Pin Note) */}
      <div
        className={`shrink-0 space-y-2 border-t px-3.5 py-2.5 ${
          isMaximized
            ? 'border-white/10 bg-[#141412]/95 text-white'
            : 'border-[#EFECE4] bg-[#FAF8F4] text-[#1C1917]'
        }`}
      >
        {/* Dual-layer rewind-only progress bar */}
        <div
          data-testid="focus-video-progress-bar"
          onClick={handleProgressBarClick}
          className={`relative h-2.5 w-full cursor-pointer overflow-hidden rounded-full ${
            isMaximized ? 'bg-white/15' : 'bg-[#E6E1D6]'
          }`}
          title={
            isCompleted
              ? 'Lecture verified (seek anywhere)'
              : 'Rewind-only slider: click anywhere up to your watched mark'
          }
        >
          {/* Contiguous watched bar */}
          <div
            className="absolute inset-y-0 left-0 rounded-full bg-[#689F77]/70"
            style={{ width: `${unlockedPct}%` }}
          />
          {/* Current playhead bar */}
          <div
            className="absolute inset-y-0 left-0 rounded-full bg-[#2D4F38] transition-all"
            style={{ width: `${playedPct}%` }}
          />
        </div>

        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex flex-wrap items-center gap-1.5">
            <button
              type="button"
              onClick={togglePlay}
              disabled={!isReady}
              className="inline-flex items-center gap-1.5 rounded-lg bg-[#2D4F38] px-3 py-1.5 text-xs font-semibold text-white hover:bg-[#223D2B] disabled:opacity-50"
            >
              {isPlaying ? <Pause className="h-3.5 w-3.5" /> : <Play className="h-3.5 w-3.5" />}
              <span>{isPlaying ? 'Pause' : 'Play'}</span>
            </button>

            <button
              type="button"
              onClick={() => rewindBy(10)}
              disabled={!isReady}
              title="Rewind 10 seconds"
              className={`inline-flex items-center gap-1 rounded-lg border px-2 py-1.5 text-xs font-semibold disabled:opacity-50 ${
                isMaximized
                  ? 'border-white/15 bg-white/10 text-white hover:bg-white/15'
                  : 'border-[#E6E1D6] bg-white text-[#1C1917] hover:bg-[#EFECE4]'
              }`}
            >
              <RotateCcw className="h-3 w-3" /> −10s
            </button>

            <button
              type="button"
              onClick={() => rewindBy(30)}
              disabled={!isReady}
              title="Rewind 30 seconds"
              className={`inline-flex items-center gap-1 rounded-lg border px-2 py-1.5 text-xs font-semibold disabled:opacity-50 ${
                isMaximized
                  ? 'border-white/15 bg-white/10 text-white hover:bg-white/15'
                  : 'border-[#E6E1D6] bg-white text-[#1C1917] hover:bg-[#EFECE4]'
              }`}
            >
              −30s
            </button>

            <button
              type="button"
              onClick={toggleMute}
              disabled={!isReady}
              title={isMuted ? 'Unmute' : 'Mute'}
              className={`inline-flex h-7 w-7 items-center justify-center rounded-lg border disabled:opacity-50 ${
                isMaximized
                  ? 'border-white/15 bg-white/10 text-white hover:bg-white/15'
                  : 'border-[#E6E1D6] bg-white text-[#1C1917] hover:bg-[#EFECE4]'
              }`}
            >
              {isMuted ? <VolumeX className="h-3.5 w-3.5" /> : <Volume2 className="h-3.5 w-3.5" />}
            </button>

            <span
              className={`ml-1 font-mono text-xs tabular-nums ${
                isMaximized ? 'text-white/85' : 'text-[#57534E]'
              }`}
            >
              {formatDurationSeconds(currentSec)} / {formatDurationSeconds(realDurationSec)}{' '}
              <strong className={isMaximized ? 'text-[#86EFAC]' : 'text-[#2D4F38]'}>
                ({watchedPct}%)
              </strong>
            </span>
          </div>

          <div className="flex items-center gap-2">
            <span
              className={`rounded border px-2 py-1 font-mono text-[10px] font-bold ${
                isMaximized
                  ? 'border-white/15 bg-white/10 text-white/80'
                  : 'border-[#E6E1D6] bg-white text-[#57534E]'
              }`}
              title="Playback speed is locked to 1x for verified completion"
            >
              1× Locked
            </span>

            {onPinNote && (
              <button
                type="button"
                onClick={handlePinNote}
                className={`inline-flex items-center gap-1 rounded-lg border px-2.5 py-1.5 text-xs font-semibold transition ${
                  pinFlash
                    ? 'border-[#2D4F38] bg-[#2D4F38] text-white'
                    : isMaximized
                      ? 'border-white/15 bg-white/10 text-white hover:bg-white/20'
                      : 'border-[#E6E1D6] bg-white text-[#1C1917] hover:bg-[#EFECE4]'
                }`}
              >
                <Pin className="h-3 w-3" />
                <span>{pinFlash ? 'Pinned ✓' : 'Pin Note'}</span>
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
