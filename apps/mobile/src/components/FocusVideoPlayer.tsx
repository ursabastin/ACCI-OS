import React, { useEffect, useMemo, useRef, useState } from 'react';
import {
  Image,
  Modal,
  NativeModules,
  Platform,
  Pressable,
  SafeAreaView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import {
  VIDEO_COMPLETION_THRESHOLD_PCT,
  VIDEO_SKIP_TOLERANCE_SEC,
  extractYouTubeVideoId,
  formatDurationSeconds,
  type TopicVideoMeta,
  type VideoProgress,
} from '@bca/core';
import { COLORS, RADIUS, TABULAR_NUMS } from '../theme/tokens';
import { hapticLight, hapticSuccess } from '../utils/haptics';

type MobileWindowMode = 'normal' | 'minimized' | 'maximized';

const NativeWebView: React.ComponentType<Record<string, unknown>> | null =
  Platform.OS !== 'web'
    ? // eslint-disable-next-line @typescript-eslint/no-require-imports
      require('react-native-webview').WebView
    : null;

const androidBridge =
  Platform.OS === 'android'
    ? (NativeModules.AxisAndroidBridge as
        | {
            setOrientation?: (mode: 'landscape' | 'portrait' | 'auto') => void;
            setImmersive?: (enabled: boolean) => void;
          }
        | undefined)
    : undefined;

const WEBVIEW_ORIGIN = 'https://appassets.androidplatform.net';

interface Props {
  visible: boolean;
  video: TopicVideoMeta | null;
  topicCode: string;
  topicTitle: string;
  progress: VideoProgress | undefined;
  isOnline: boolean;
  startSec?: number;
  endSec?: number | null;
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
  onClose: () => void;
}

/**
 * Self-contained HTTPS-origin YouTube IFrame API harness for Android WebView:
 * - Strict 1x speed lock enforced every 250ms
 * - Non-interactive iframe (`pointer-events: none`) so YouTube Share/Logo/Title never wake up
 * - 250ms anti-skip watchdog clamping any jump > maxWatched + 2.5s
 * - Dynamic real duration resolution via player.getDuration()
 * - Periodic sync every ~8 seconds (32 ticks), on PAUSED, and on ENDED
 */
function buildNativePlayerHtml(
  youtubeId: string,
  startSec: number,
  endSec: number | null,
  initialMaxWatched: number,
  initialCompleted: boolean,
): string {
  const safeStart = Math.max(0, Math.floor(startSec));
  const safeMax = Math.max(safeStart, Number(initialMaxWatched || 0));
  const endClause = endSec && endSec > safeStart ? `end: ${Math.floor(endSec)},` : '';
  return `<!DOCTYPE html>
<html>
<head>
  <meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no" />
  <style>
    html, body { margin:0; padding:0; width:100%; height:100%; background:#111110; overflow:hidden; }
    #player, #player iframe { position:fixed; inset:0; width:100%; height:100%; pointer-events:none; border:0; }
  </style>
</head>
<body>
  <div id="player"></div>
  <script src="https://www.youtube.com/iframe_api"></script>
  <script>
    var player = null;
    var isPlaying = false;
    var isCompleted = ${initialCompleted ? 'true' : 'false'};
    var maxWatched = ${safeMax};
    var durationSec = 0;
    var lastCur = ${safeStart};
    var pendingDelta = 0;
    var tickCount = 0;
    var endCap = ${endSec && endSec > safeStart ? Math.floor(endSec) : 'null'};

    function send(obj) {
      if (window.ReactNativeWebView) {
        window.ReactNativeWebView.postMessage(JSON.stringify(obj));
      }
    }

    function resolveDuration() {
      if (!player) return;
      try {
        var d = player.getDuration ? player.getDuration() : 0;
        if (d > 0) {
          durationSec = endCap ? Math.min(d, endCap) : d;
        }
      } catch (e) {}
    }

    function enforceSpeedLock() {
      if (!player) return;
      try {
        if (player.getPlaybackRate && player.getPlaybackRate() !== 1) {
          player.setPlaybackRate(1);
        }
      } catch (e) {}
    }

    function onYouTubeIframeAPIReady() {
      player = new YT.Player('player', {
        host: 'https://www.youtube-nocookie.com',
        width: '100%',
        height: '100%',
        videoId: '${youtubeId}',
        playerVars: {
          autoplay: 0,
          controls: 0,
          disablekb: 1,
          modestbranding: 1,
          rel: 0,
          fs: 0,
          playsinline: 1,
          iv_load_policy: 3,
          enablejsapi: 1,
          start: ${safeStart},
          ${endClause}
          origin: '${WEBVIEW_ORIGIN}'
        },
        events: {
          onReady: function(e) {
            try {
              var ifr = e.target.getIframe();
              if (ifr) {
                ifr.style.pointerEvents = 'none';
                ifr.style.width = '100%';
                ifr.style.height = '100%';
              }
            } catch (err) {}
            resolveDuration();
            enforceSpeedLock();
            send({ type: 'ready', duration: Math.round(durationSec), muted: !!(e.target.isMuted && e.target.isMuted()) });
          },
          onStateChange: function(e) {
            resolveDuration();
            if (e.data === 1) {
              isPlaying = true;
              enforceSpeedLock();
              send({ type: 'state', playing: true, ended: false, duration: Math.round(durationSec) });
            } else if (e.data === 2) {
              isPlaying = false;
              var d = pendingDelta; pendingDelta = 0;
              send({ type: 'sync', playing: false, current: lastCur, maxWatched: maxWatched, duration: Math.round(durationSec), delta: d, forceComplete: false });
            } else if (e.data === 0) {
              isPlaying = false;
              isCompleted = true;
              if (durationSec > 0) { maxWatched = durationSec; lastCur = durationSec; }
              var d2 = pendingDelta; pendingDelta = 0;
              send({ type: 'sync', playing: false, ended: true, current: lastCur, maxWatched: maxWatched, duration: Math.round(durationSec), delta: d2, forceComplete: true });
            } else {
              isPlaying = false;
              send({ type: 'state', playing: false, ended: false, duration: Math.round(durationSec) });
            }
          },
          onError: function(e) {
            isPlaying = false;
            send({ type: 'error', code: e && e.data ? e.data : 150 });
          }
        }
      });

      setInterval(function() {
        if (!player) return;
        resolveDuration();
        enforceSpeedLock();
        var cur = 0;
        try { cur = player.getCurrentTime ? player.getCurrentTime() : 0; } catch (e) { return; }

        if (endCap && cur >= endCap) {
          try { player.pauseVideo(); } catch (e) {}
          isPlaying = false;
          isCompleted = true;
          maxWatched = endCap;
          lastCur = endCap;
          var dc = pendingDelta; pendingDelta = 0;
          send({ type: 'sync', playing: false, ended: true, current: endCap, maxWatched: endCap, duration: endCap, delta: dc, forceComplete: true });
          return;
        }

        if (!isCompleted && cur > maxWatched + ${VIDEO_SKIP_TOLERANCE_SEC}) {
          var clamp = Math.max(${safeStart}, maxWatched);
          try { player.seekTo(clamp, true); } catch (e) {}
          lastCur = clamp;
          send({ type: 'skip_blocked', attempted: cur, snapBack: clamp, duration: Math.round(durationSec) });
          return;
        }

        var prev = lastCur;
        lastCur = cur;
        if (cur > prev && cur - prev <= 1.2) {
          pendingDelta += (cur - prev);
          if (cur > maxWatched) maxWatched = cur;
        }

        tickCount++;
        if (tickCount % 2 === 0) {
          send({ type: 'ui_tick', current: cur, maxWatched: maxWatched, duration: Math.round(durationSec) });
        }
        var pct = durationSec > 0 ? Math.round((maxWatched / durationSec) * 100) : 0;
        if (!isCompleted && pct >= ${VIDEO_COMPLETION_THRESHOLD_PCT}) {
          isCompleted = true;
          var dm = pendingDelta; pendingDelta = 0;
          send({ type: 'sync', playing: isPlaying, current: cur, maxWatched: maxWatched, duration: Math.round(durationSec), delta: dm, forceComplete: false });
        } else if (tickCount % 32 === 0 && pendingDelta > 0.5) {
          var dp = pendingDelta; pendingDelta = 0;
          send({ type: 'sync', playing: isPlaying, current: cur, maxWatched: maxWatched, duration: Math.round(durationSec), delta: dp, forceComplete: false });
        }
      }, 250);
    }

    function togglePlay() {
      if (!player) return;
      if (isPlaying) { player.pauseVideo(); }
      else { enforceSpeedLock(); player.playVideo(); }
    }
    function rewindBy(sec) {
      if (!player) return;
      var next = Math.max(${safeStart}, (player.getCurrentTime() || 0) - sec);
      player.seekTo(next, true);
      lastCur = next;
      send({ type: 'ui_tick', current: next, maxWatched: maxWatched, duration: Math.round(durationSec) });
    }
    function seekToSec(sec) {
      if (!player) return;
      player.seekTo(sec, true);
      lastCur = sec;
      send({ type: 'ui_tick', current: sec, maxWatched: maxWatched, duration: Math.round(durationSec) });
    }
    function toggleMute() {
      if (!player) return;
      if (player.isMuted && player.isMuted()) { player.unMute(); send({ type: 'muted', muted: false }); }
      else { player.mute(); send({ type: 'muted', muted: true }); }
    }
    function raiseMaxWatched(val, done) {
      if (val > maxWatched) maxWatched = val;
      if (done) isCompleted = true;
    }
  </script>
</body>
</html>`;
}

export function FocusVideoPlayer({
  visible,
  video,
  topicCode,
  topicTitle,
  progress,
  isOnline,
  startSec = 0,
  endSec = null,
  onSampleProgress,
  onPinNote,
  onClose,
}: Props) {
  const webViewRef = useRef<{ injectJavaScript?: (js: string) => void } | null>(null);
  const onSampleRef = useRef(onSampleProgress);
  onSampleRef.current = onSampleProgress;
  const maxWatchedRef = useRef(Math.max(startSec, progress?.maxReachedSec ?? 0));
  const completedRef = useRef(Boolean(progress?.isCompleted));

  const [mode, setMode] = useState<MobileWindowMode>('normal');
  const [isLandscape, setIsLandscape] = useState(false);
  const [ready, setReady] = useState(false);
  const [playing, setPlaying] = useState(false);
  const [muted, setMuted] = useState(false);
  const [currentSec, setCurrentSec] = useState(progress?.maxReachedSec ?? startSec);
  const [maxWatchedSec, setMaxWatchedSec] = useState(progress?.maxReachedSec ?? startSec);
  const [durationSec, setDurationSec] = useState(progress?.durationSec || video?.durationSec || 600);
  const [isCompleted, setIsCompleted] = useState(Boolean(progress?.isCompleted));
  const [skipToast, setSkipToast] = useState<string | null>(null);
  const [barWidth, setBarWidth] = useState(1);
  const [embedErrorCode, setEmbedErrorCode] = useState<number | null>(null);
  const [customVideoId, setCustomVideoId] = useState<string | null>(null);
  const [customUrlInput, setCustomUrlInput] = useState('');
  const [pinFlash, setPinFlash] = useState(false);

  const activeVideoId = customVideoId ?? video?.youtubeId ?? '';
  const initialStartAt = useRef(0);

  // Reset only when modal opens for a new lesson or custom override changes (NEVER on progress sync!)
  useEffect(() => {
    if (visible && video) {
      const initMax = Math.max(startSec, progress?.maxReachedSec ?? 0);
      const initDone = Boolean(progress?.isCompleted);
      maxWatchedRef.current = initMax;
      completedRef.current = initDone;
      initialStartAt.current = !initDone && initMax > startSec + 3 ? initMax : startSec;
      setCurrentSec(initialStartAt.current);
      setMaxWatchedSec(initMax);
      setDurationSec(progress?.durationSec || video.durationSec || 600);
      setIsCompleted(initDone);
      setPlaying(false);
      setReady(false);
      setMode('normal');
      setIsLandscape(false);
      setEmbedErrorCode(null);
      setCustomVideoId(null);
      setCustomUrlInput('');
      setSkipToast(null);
    }
  }, [visible, video?.topicId]);

  // Sync higher incoming Firestore progress without touching WebView source!
  useEffect(() => {
    if (!progress) return;
    if (progress.maxReachedSec > maxWatchedRef.current) {
      maxWatchedRef.current = progress.maxReachedSec;
      setMaxWatchedSec(progress.maxReachedSec);
      webViewRef.current?.injectJavaScript?.(
        `raiseMaxWatched(${progress.maxReachedSec}, ${Boolean(progress.isCompleted)}); true;`,
      );
    }
    if (progress.isCompleted && !completedRef.current) {
      completedRef.current = true;
      setIsCompleted(true);
    }
  }, [progress?.maxReachedSec, progress?.isCompleted]);

  // Keep native Android immersive mode synced with Maximized / Landscape state, and reset on close
  useEffect(() => {
    if (!visible) {
      androidBridge?.setImmersive?.(false);
      androidBridge?.setOrientation?.('portrait');
      return;
    }
    androidBridge?.setImmersive?.(mode === 'maximized' || isLandscape);
    return () => {
      androidBridge?.setImmersive?.(false);
      androidBridge?.setOrientation?.('portrait');
    };
  }, [visible, mode, isLandscape]);

  // Memoize WebView HTML strictly by [visible, video?.topicId, activeVideoId, startSec, endSec]
  // so progress updates or mode/orientation flips NEVER reload the WebView!
  const nativeHtml = useMemo(() => {
    if (!visible || !video || !activeVideoId) return '';
    return buildNativePlayerHtml(
      activeVideoId,
      initialStartAt.current,
      endSec,
      maxWatchedRef.current,
      completedRef.current,
    );
  }, [visible, video?.topicId, activeVideoId, startSec, endSec]);

  if (!video) return null;

  const isMinimized = mode === 'minimized';
  const isMaximized = mode === 'maximized' || isLandscape;

  const watchedPct = isCompleted
    ? 100
    : Math.min(100, Math.round((maxWatchedSec / Math.max(1, durationSec)) * 100));
  const playedPct = Math.min(100, (currentSec / Math.max(1, durationSec)) * 100);
  const unlockedPct = isCompleted
    ? 100
    : Math.min(100, (maxWatchedSec / Math.max(1, durationSec)) * 100);

  const flashToast = (msg: string) => {
    setSkipToast(msg);
    setTimeout(() => setSkipToast(null), 2600);
  };

  const handleNativeMessage = (event: { nativeEvent?: { data?: string } }) => {
    try {
      const msg = JSON.parse(event.nativeEvent?.data ?? '{}');
      if (msg.type === 'ready') {
        if (msg.duration > 0) setDurationSec(Math.round(msg.duration));
        setMuted(Boolean(msg.muted));
        setReady(true);
      } else if (msg.type === 'state') {
        setPlaying(Boolean(msg.playing));
        if (msg.duration > 0) setDurationSec(Math.round(msg.duration));
      } else if (msg.type === 'muted') {
        setMuted(Boolean(msg.muted));
      } else if (msg.type === 'error') {
        setPlaying(false);
        setEmbedErrorCode(Number(msg.code ?? 150));
      } else if (msg.type === 'ui_tick') {
        setCurrentSec(Number(msg.current ?? 0));
        if (typeof msg.maxWatched === 'number' && msg.maxWatched > maxWatchedRef.current) {
          maxWatchedRef.current = msg.maxWatched;
          setMaxWatchedSec(msg.maxWatched);
        }
        if (msg.duration > 0) setDurationSec(Math.round(msg.duration));
      } else if (msg.type === 'skip_blocked') {
        const snap = Number(msg.snapBack ?? maxWatchedRef.current);
        setCurrentSec(snap);
        onSampleRef.current({
          topicId: video.topicId,
          youtubeId: activeVideoId,
          currentSec: Number(msg.attempted ?? snap + 10),
          durationSec: Number(msg.duration || durationSec),
          deltaWatchedSec: 0,
        });
        flashToast('Focus Guard: finish watching at 1× to unlock ahead');
      } else if (msg.type === 'sync') {
        setPlaying(Boolean(msg.playing));
        const cur = Number(msg.current ?? currentSec);
        const maxW = Math.max(maxWatchedRef.current, Number(msg.maxWatched ?? cur));
        const dur = Math.max(1, Number(msg.duration || durationSec));
        maxWatchedRef.current = maxW;
        setCurrentSec(cur);
        setMaxWatchedSec(maxW);
        setDurationSec(Math.round(dur));
        const res = onSampleRef.current({
          topicId: video.topicId,
          youtubeId: activeVideoId,
          currentSec: maxW,
          durationSec: dur,
          deltaWatchedSec: Number(msg.delta ?? 0),
          forceComplete: Boolean(msg.forceComplete),
        });
        if (res.justCompleted || msg.forceComplete) {
          completedRef.current = true;
          setIsCompleted(true);
          hapticSuccess();
          flashToast('Lesson verified (≥95%) — Topic marked Revised!');
        }
      }
    } catch {
      // ignore malformed bridge message
    }
  };

  const handleBarPress = (e: {
    nativeEvent?: { locationX?: number; offsetX?: number; pageX?: number };
    currentTarget?: { getBoundingClientRect?: () => { left: number; width: number } };
  }) => {
    const ne = e.nativeEvent ?? {};
    let x =
      typeof ne.locationX === 'number'
        ? ne.locationX
        : typeof ne.offsetX === 'number'
          ? ne.offsetX
          : 0;
    let width = Math.max(1, barWidth);
    if (
      Platform.OS === 'web' &&
      e.currentTarget?.getBoundingClientRect &&
      typeof ne.pageX === 'number'
    ) {
      const rect = e.currentTarget.getBoundingClientRect();
      if (rect.width > 0) {
        x = ne.pageX - rect.left;
        width = rect.width;
      }
    }
    const ratio = Math.max(0, Math.min(1, x / width));
    const targetSec = ratio * durationSec;
    const allowedMax = isCompleted ? durationSec : maxWatchedRef.current;

    if (targetSec > allowedMax + VIDEO_SKIP_TOLERANCE_SEC) {
      onSampleRef.current({
        topicId: video.topicId,
        youtubeId: activeVideoId,
        currentSec: targetSec,
        durationSec,
        deltaWatchedSec: 0,
      });
      flashToast('Rewind only — finish watching at 1× to unlock ahead');
      return;
    }
    webViewRef.current?.injectJavaScript?.(`seekToSec(${targetSec}); true;`);
    setCurrentSec(targetSec);
  };

  const handleToggleRotate = () => {
    hapticLight();
    const next = !isLandscape;
    setIsLandscape(next);
    if (next) setMode('maximized');
    androidBridge?.setOrientation?.(next ? 'landscape' : 'portrait');
  };

  const handleClose = () => {
    hapticLight();
    androidBridge?.setImmersive?.(false);
    androidBridge?.setOrientation?.('portrait');
    onClose();
  };

  const handleApplyCustomUrl = () => {
    const parsed = extractYouTubeVideoId(customUrlInput);
    if (!parsed) {
      flashToast('Paste a valid YouTube link or 11-char ID');
      return;
    }
    setEmbedErrorCode(null);
    setCustomVideoId(parsed);
    flashToast('Loaded custom YouTube lecture');
  };

  const handlePinNote = () => {
    if (!onPinNote) return;
    hapticSuccess();
    onPinNote({
      topicCode,
      topicTitle,
      timestampSec: Math.floor(currentSec),
      videoTitle: video.title,
    });
    setPinFlash(true);
    flashToast(`Pinned note at ${formatDurationSeconds(currentSec)}`);
    setTimeout(() => setPinFlash(false), 1800);
  };

  return (
    <Modal
      visible={visible}
      animationType="slide"
      supportedOrientations={['portrait', 'landscape', 'landscape-left', 'landscape-right']}
      onRequestClose={handleClose}
    >
      <SafeAreaView style={[styles.root, isMaximized && styles.rootDark]}>
        {/* Slim Top Bar */}
        <View style={[styles.topBar, isMaximized && styles.topBarDark]}>
          <View style={styles.topLeft}>
            <View style={[styles.codePill, isMaximized && styles.codePillDark]}>
              <Text style={[styles.codePillText, isMaximized && { color: '#FFFFFF' }]}>
                {topicCode}
              </Text>
            </View>
            <Text style={[styles.topTitle, isMaximized && { color: '#FFFFFF' }]} numberOfLines={1}>
              {video.title}
            </Text>
          </View>

          <View style={styles.topActions}>
            <Pressable onPress={handleToggleRotate} style={[styles.iconBtn, isMaximized && styles.iconBtnDark]}>
              <Ionicons
                name="phone-landscape-outline"
                size={15}
                color={isMaximized ? '#FFFFFF' : COLORS.ink}
              />
            </Pressable>

            <Pressable
              onPress={() => {
                hapticLight();
                setMode(isMinimized ? 'normal' : 'minimized');
                if (!isMinimized && isLandscape) {
                  setIsLandscape(false);
                  androidBridge?.setOrientation?.('portrait');
                }
              }}
              style={[styles.iconBtn, isMinimized && styles.iconBtnActive, isMaximized && styles.iconBtnDark]}
            >
              <Ionicons
                name="remove-outline"
                size={16}
                color={isMinimized || isMaximized ? '#FFFFFF' : COLORS.ink}
              />
            </Pressable>

            <Pressable
              onPress={() => {
                hapticLight();
                if (isMaximized) {
                  setMode('normal');
                  setIsLandscape(false);
                  androidBridge?.setOrientation?.('portrait');
                } else {
                  setMode('maximized');
                }
              }}
              style={[styles.iconBtn, isMaximized && styles.iconBtnDark]}
            >
              <Ionicons
                name={isMaximized ? 'contract-outline' : 'expand-outline'}
                size={15}
                color={isMaximized ? '#FFFFFF' : COLORS.ink}
              />
            </Pressable>

            <Pressable onPress={handleClose} style={[styles.iconBtn, isMaximized && styles.iconBtnDark]}>
              <Ionicons name="close" size={16} color={isMaximized ? '#FFFFFF' : COLORS.ink} />
            </Pressable>
          </View>
        </View>

        <View style={[styles.body, isMaximized && styles.bodyMax]}>
          {/* UNIFIED OFFLINE LOGO STATE — Zero broken WebView or empty video banner */}
          {!isOnline ? (
            <View style={styles.offlineCard} testID="focus-video-offline-card">
              <View style={styles.offlineLogoWrap}>
                <Image
                  source={require('../../assets/brand-logo.png')}
                  style={styles.offlineLogo}
                  resizeMode="contain"
                />
              </View>
              <View style={styles.offlinePill}>
                <Ionicons name="cloud-offline-outline" size={13} color={COLORS.clay} />
                <Text style={styles.offlinePillText}>Offline Mode</Text>
              </View>
              <Text style={styles.offlineTitle}>Connect briefly to stream this lecture</Text>
              <Text style={styles.offlineBody}>
                You&apos;re offline right now. Your 34 study notes, 151 visuals, 35 lab workbooks,
                and 50 mock tests stay 100% ready offline.
              </Text>
              <Pressable onPress={handleClose} style={styles.offlineBackBtn}>
                <Text style={styles.offlineBackText}>Back to Syllabus</Text>
              </Pressable>
            </View>
          ) : (
            <View style={[styles.playerShell, isMaximized && styles.playerShellMax]} testID="focus-video-player">
              {/* Persistent Single Video Canvas — mode switches purely via styles (ZERO reload!) */}
              <View
                style={[
                  styles.videoFrame,
                  isMinimized && styles.videoFrameMin,
                  isMaximized && !isMinimized && styles.videoFrameMax,
                ]}
              >
                {Platform.OS === 'web' ? (
                  <View style={styles.iframeWrap} pointerEvents="none">
                    <iframe
                      src={`https://www.youtube-nocookie.com/embed/${activeVideoId}?controls=0&disablekb=1&rel=0&modestbranding=1&fs=0&playsinline=1&iv_load_policy=3&enablejsapi=1&start=${Math.floor(initialStartAt.current)}`}
                      style={{ width: '100%', height: '100%', border: 0, pointerEvents: 'none' }}
                      allow="accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture"
                      title={video.title}
                    />
                  </View>
                ) : NativeWebView ? (
                  <View style={styles.iframeWrap} pointerEvents="none">
                    <NativeWebView
                      ref={webViewRef}
                      source={{
                        html: nativeHtml,
                        baseUrl: WEBVIEW_ORIGIN,
                      }}
                      originWhitelist={['*']}
                      style={styles.webview}
                      javaScriptEnabled
                      domStorageEnabled
                      thirdPartyCookiesEnabled
                      sharedCookiesEnabled
                      allowsInlineMediaPlayback
                      mediaPlaybackRequiresUserAction={false}
                      onMessage={handleNativeMessage}
                    />
                  </View>
                ) : null}

                {/* Full-Canvas Tap Shield + Opaque Pause Veil (hides YouTube pause recs, Share & logo) */}
                {!embedErrorCode && !isMinimized && (
                  <Pressable
                    onPress={() => {
                      hapticLight();
                      if (Platform.OS !== 'web') {
                        webViewRef.current?.injectJavaScript?.('togglePlay(); true;');
                      } else {
                        setPlaying((v) => !v);
                      }
                    }}
                    style={[
                      styles.tapShield,
                      playing ? styles.tapShieldPlaying : styles.tapShieldPaused,
                    ]}
                  >
                    {!playing && (
                      <View style={styles.veilCenter}>
                        <View style={styles.veilPlayCircle}>
                          <Ionicons name="play" size={28} color="#FFFFFF" style={{ marginLeft: 3 }} />
                        </View>
                        <Text style={styles.veilTitle} numberOfLines={2}>
                          {video.title}
                        </Text>
                        <Text style={styles.veilSub}>
                          Topic {topicCode} • Strict 1× Focus Mode • {ready || Platform.OS === 'web' ? 'Tap to play' : 'Loading...'}
                        </Text>
                      </View>
                    )}
                  </Pressable>
                )}

                {/* Embed Error 101/150 Recovery Overlay */}
                {embedErrorCode !== null && !isMinimized && (
                  <View style={styles.errorVeil}>
                    <Text style={styles.veilTitle}>
                      Embed Restricted (Error {embedErrorCode})
                    </Text>
                    <Text style={styles.veilSub}>
                      Paste an alternate YouTube URL to continue inside Focus Mode:
                    </Text>
                    <View style={styles.errorRow}>
                      <TextInput
                        value={customUrlInput}
                        onChangeText={setCustomUrlInput}
                        placeholder="https://youtube.com/watch?v=..."
                        placeholderTextColor="rgba(255,255,255,0.45)"
                        style={styles.errorInput}
                      />
                      <Pressable onPress={handleApplyCustomUrl} style={styles.errorBtn}>
                        <Text style={styles.errorBtnText}>Load</Text>
                      </Pressable>
                    </View>
                  </View>
                )}

                {skipToast && !isMinimized && (
                  <View style={styles.toast}>
                    <Ionicons name="shield-checkmark-outline" size={14} color="#FDE047" />
                    <Text style={styles.toastText}>{skipToast}</Text>
                  </View>
                )}
              </View>

              {/* Always-Visible Bottom Tracking Bar (Rewind-only bar, Play/Pause, -10s, -30s, Mute, 1x Locked, Pin Note) */}
              <View style={[styles.controlsWrap, isMaximized && styles.controlsWrapDark]}>
                <Pressable
                  testID="focus-video-progress-bar"
                  onLayout={(e) => setBarWidth(e.nativeEvent.layout.width)}
                  onPress={(e) => handleBarPress(e as unknown as Parameters<typeof handleBarPress>[0])}
                  style={[styles.barTrack, isMaximized && { backgroundColor: 'rgba(255,255,255,0.18)' }]}
                >
                  <View style={[styles.barUnlocked, { width: `${unlockedPct}%` }]} />
                  <View style={[styles.barPlayed, { width: `${playedPct}%` }]} />
                </Pressable>

                <View style={styles.controlsRow}>
                  <Pressable
                    onPress={() => {
                      hapticLight();
                      if (Platform.OS !== 'web') {
                        webViewRef.current?.injectJavaScript?.('togglePlay(); true;');
                      } else {
                        setPlaying((v) => !v);
                      }
                    }}
                    disabled={Platform.OS !== 'web' && !ready}
                    style={[styles.playBtn, Platform.OS !== 'web' && !ready && { opacity: 0.5 }]}
                  >
                    <Ionicons name={playing ? 'pause' : 'play'} size={14} color="#FFFFFF" />
                    <Text style={styles.playBtnText}>{playing ? 'Pause' : 'Play'}</Text>
                  </Pressable>

                  <Pressable
                    onPress={() => {
                      hapticLight();
                      webViewRef.current?.injectJavaScript?.('rewindBy(10); true;');
                    }}
                    style={[styles.ctrlBtn, isMaximized && styles.ctrlBtnDark]}
                  >
                    <Text style={[styles.ctrlBtnText, isMaximized && { color: '#FFFFFF' }]}>−10s</Text>
                  </Pressable>

                  <Pressable
                    onPress={() => {
                      hapticLight();
                      webViewRef.current?.injectJavaScript?.('rewindBy(30); true;');
                    }}
                    style={[styles.ctrlBtn, isMaximized && styles.ctrlBtnDark]}
                  >
                    <Text style={[styles.ctrlBtnText, isMaximized && { color: '#FFFFFF' }]}>−30s</Text>
                  </Pressable>

                  <Pressable
                    onPress={() => {
                      hapticLight();
                      webViewRef.current?.injectJavaScript?.('toggleMute(); true;');
                      setMuted((m) => !m);
                    }}
                    style={[styles.ctrlBtn, isMaximized && styles.ctrlBtnDark]}
                  >
                    <Ionicons
                      name={muted ? 'volume-mute-outline' : 'volume-high-outline'}
                      size={14}
                      color={isMaximized ? '#FFFFFF' : COLORS.ink}
                    />
                  </Pressable>

                  <Text style={[styles.timeText, isMaximized && { color: 'rgba(255,255,255,0.85)' }]}>
                    {formatDurationSeconds(currentSec)} / {formatDurationSeconds(durationSec)} ({watchedPct}%)
                  </Text>
                </View>

                <View style={styles.footerRow}>
                  <View style={[styles.lockPill, isMaximized && styles.ctrlBtnDark]}>
                    <Text style={[styles.lockPillText, isMaximized && { color: '#86EFAC' }]}>
                      1× Locked {isCompleted ? '• Verified ✓' : `• ≥${VIDEO_COMPLETION_THRESHOLD_PCT}%`}
                    </Text>
                  </View>

                  {onPinNote && (
                    <Pressable
                      onPress={handlePinNote}
                      style={[
                        styles.ctrlBtn,
                        isMaximized && styles.ctrlBtnDark,
                        pinFlash && { backgroundColor: COLORS.moss, borderColor: COLORS.moss },
                      ]}
                    >
                      <Ionicons
                        name="pin-outline"
                        size={13}
                        color={pinFlash || isMaximized ? '#FFFFFF' : COLORS.ink}
                      />
                      <Text
                        style={[
                          styles.ctrlBtnText,
                          (pinFlash || isMaximized) && { color: '#FFFFFF' },
                        ]}
                      >
                        {pinFlash ? 'Pinned ✓' : 'Pin Note'}
                      </Text>
                    </Pressable>
                  )}
                </View>
              </View>
            </View>
          )}

          {!isMaximized && (
            <View style={styles.topicInfoCard}>
              <Text style={styles.topicInfoLabel}>SYLLABUS TOPIC • {video.channel}</Text>
              <Text style={styles.topicInfoBody}>{topicTitle}</Text>
            </View>
          )}
        </View>
      </SafeAreaView>
    </Modal>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, backgroundColor: COLORS.canvas },
  rootDark: { backgroundColor: '#111110' },
  topBar: {
    height: 44,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: 8,
    paddingHorizontal: 12,
    backgroundColor: COLORS.rail,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.border,
  },
  topBarDark: {
    backgroundColor: 'rgba(20, 20, 18, 0.95)',
    borderBottomColor: 'rgba(255,255,255,0.1)',
  },
  topLeft: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  codePill: {
    backgroundColor: COLORS.mossBg,
    borderRadius: 6,
    paddingHorizontal: 7,
    paddingVertical: 2,
  },
  codePillDark: { backgroundColor: COLORS.moss },
  codePillText: {
    fontSize: 10,
    fontWeight: '700',
    color: COLORS.moss,
    ...TABULAR_NUMS,
  },
  topTitle: {
    flex: 1,
    fontSize: 12,
    fontWeight: '700',
    color: COLORS.ink,
  },
  topActions: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
  },
  iconBtn: {
    width: 30,
    height: 30,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.surface,
    alignItems: 'center',
    justifyContent: 'center',
  },
  iconBtnDark: {
    backgroundColor: 'rgba(255,255,255,0.1)',
    borderColor: 'rgba(255,255,255,0.15)',
  },
  iconBtnActive: {
    backgroundColor: COLORS.moss,
    borderColor: COLORS.moss,
  },
  body: {
    flex: 1,
    padding: 14,
    gap: 12,
  },
  bodyMax: {
    padding: 0,
    gap: 0,
  },
  offlineCard: {
    backgroundColor: COLORS.surface,
    borderRadius: RADIUS.lg,
    borderWidth: 1,
    borderColor: COLORS.border,
    padding: 24,
    alignItems: 'center',
  },
  offlineLogoWrap: {
    width: 68,
    height: 68,
    borderRadius: 18,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.subtleSurface,
    padding: 12,
    alignItems: 'center',
    justifyContent: 'center',
  },
  offlineLogo: { width: '100%', height: '100%' },
  offlinePill: {
    marginTop: 12,
    flexDirection: 'row',
    alignItems: 'center',
    gap: 5,
    backgroundColor: COLORS.clayBg,
    borderColor: COLORS.clayBorder,
    borderWidth: 1,
    borderRadius: RADIUS.pill,
    paddingHorizontal: 10,
    paddingVertical: 3,
  },
  offlinePillText: { fontSize: 11, fontWeight: '700', color: COLORS.clay },
  offlineTitle: {
    marginTop: 10,
    fontSize: 15,
    fontWeight: '700',
    color: COLORS.ink,
    textAlign: 'center',
  },
  offlineBody: {
    marginTop: 6,
    fontSize: 12,
    lineHeight: 18,
    color: COLORS.inkSecondary,
    textAlign: 'center',
  },
  offlineBackBtn: {
    marginTop: 16,
    paddingHorizontal: 16,
    paddingVertical: 9,
    borderRadius: RADIUS.sm,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.subtleSurface,
  },
  offlineBackText: { fontSize: 12, fontWeight: '700', color: COLORS.ink },
  playerShell: {
    backgroundColor: COLORS.surface,
    borderRadius: RADIUS.lg,
    borderWidth: 1,
    borderColor: COLORS.border,
    overflow: 'hidden',
  },
  playerShellMax: {
    flex: 1,
    borderRadius: 0,
    borderWidth: 0,
    backgroundColor: '#111110',
  },
  videoFrame: {
    width: '100%',
    aspectRatio: 16 / 9,
    backgroundColor: '#111110',
    position: 'relative',
    overflow: 'hidden',
  },
  videoFrameMin: {
    height: 0,
    aspectRatio: undefined,
    opacity: 0,
  },
  videoFrameMax: {
    flex: 1,
    aspectRatio: undefined,
  },
  iframeWrap: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
  },
  webview: { flex: 1, backgroundColor: '#111110' },
  tapShield: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    zIndex: 10,
    alignItems: 'center',
    justifyContent: 'center',
  },
  tapShieldPlaying: {
    backgroundColor: 'transparent',
  },
  tapShieldPaused: {
    backgroundColor: 'rgba(20, 20, 18, 0.95)',
    paddingHorizontal: 20,
  },
  veilCenter: {
    alignItems: 'center',
    gap: 8,
  },
  veilPlayCircle: {
    width: 60,
    height: 60,
    borderRadius: 30,
    backgroundColor: COLORS.moss,
    alignItems: 'center',
    justifyContent: 'center',
    borderWidth: 3,
    borderColor: 'rgba(255,255,255,0.2)',
  },
  veilTitle: {
    color: '#FFFFFF',
    fontSize: 14,
    fontWeight: '700',
    textAlign: 'center',
  },
  veilSub: {
    color: 'rgba(255,255,255,0.7)',
    fontSize: 11,
    textAlign: 'center',
  },
  errorVeil: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    zIndex: 20,
    backgroundColor: 'rgba(20, 20, 18, 0.96)',
    padding: 18,
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
  },
  errorRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    width: '100%',
    marginTop: 4,
  },
  errorInput: {
    flex: 1,
    height: 36,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: 'rgba(255,255,255,0.25)',
    backgroundColor: 'rgba(255,255,255,0.1)',
    paddingHorizontal: 10,
    fontSize: 12,
    color: '#FFFFFF',
  },
  errorBtn: {
    height: 36,
    paddingHorizontal: 14,
    borderRadius: 8,
    backgroundColor: COLORS.moss,
    alignItems: 'center',
    justifyContent: 'center',
  },
  errorBtnText: { color: '#FFFFFF', fontSize: 12, fontWeight: '700' },
  toast: {
    position: 'absolute',
    bottom: 10,
    left: 12,
    right: 12,
    zIndex: 30,
    backgroundColor: 'rgba(28, 25, 23, 0.95)',
    borderRadius: RADIUS.pill,
    paddingHorizontal: 12,
    paddingVertical: 7,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 6,
  },
  toastText: { color: '#FFFFFF', fontSize: 11, fontWeight: '600' },
  controlsWrap: {
    padding: 12,
    gap: 9,
    backgroundColor: COLORS.subtleSurface,
    borderTopWidth: 1,
    borderTopColor: COLORS.border,
  },
  controlsWrapDark: {
    backgroundColor: 'rgba(20, 20, 18, 0.95)',
    borderTopColor: 'rgba(255,255,255,0.1)',
  },
  barTrack: {
    height: 10,
    borderRadius: 999,
    backgroundColor: COLORS.border,
    overflow: 'hidden',
    position: 'relative',
  },
  barUnlocked: {
    position: 'absolute',
    left: 0,
    top: 0,
    bottom: 0,
    backgroundColor: 'rgba(104, 159, 119, 0.7)',
  },
  barPlayed: {
    position: 'absolute',
    left: 0,
    top: 0,
    bottom: 0,
    backgroundColor: COLORS.moss,
  },
  controlsRow: {
    flexDirection: 'row',
    alignItems: 'center',
    flexWrap: 'wrap',
    gap: 6,
  },
  playBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 5,
    backgroundColor: COLORS.moss,
    borderRadius: RADIUS.sm,
    paddingHorizontal: 11,
    paddingVertical: 6,
  },
  playBtnText: { fontSize: 12, fontWeight: '700', color: '#FFFFFF' },
  ctrlBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
    backgroundColor: COLORS.surface,
    borderWidth: 1,
    borderColor: COLORS.border,
    borderRadius: RADIUS.sm,
    paddingHorizontal: 9,
    paddingVertical: 6,
  },
  ctrlBtnDark: {
    backgroundColor: 'rgba(255,255,255,0.1)',
    borderColor: 'rgba(255,255,255,0.15)',
  },
  ctrlBtnText: {
    fontSize: 11,
    fontWeight: '700',
    color: COLORS.ink,
    ...TABULAR_NUMS,
  },
  timeText: {
    marginLeft: 'auto',
    fontSize: 11,
    fontWeight: '600',
    color: COLORS.inkSecondary,
    ...TABULAR_NUMS,
  },
  footerRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: 8,
  },
  lockPill: {
    borderRadius: 6,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.surface,
    paddingHorizontal: 8,
    paddingVertical: 4,
  },
  lockPillText: {
    fontSize: 10,
    fontWeight: '700',
    color: COLORS.moss,
    ...TABULAR_NUMS,
  },
  topicInfoCard: {
    backgroundColor: COLORS.surface,
    borderRadius: RADIUS.md,
    borderWidth: 1,
    borderColor: COLORS.border,
    padding: 13,
  },
  topicInfoLabel: {
    fontSize: 10,
    fontWeight: '700',
    letterSpacing: 0.7,
    color: COLORS.inkMuted,
  },
  topicInfoBody: {
    marginTop: 4,
    fontSize: 13,
    lineHeight: 19,
    color: COLORS.inkBody,
  },
});
