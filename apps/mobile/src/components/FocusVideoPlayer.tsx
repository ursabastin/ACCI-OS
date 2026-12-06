import React, { useEffect, useRef, useState } from 'react';
import {
  Image,
  Modal,
  Platform,
  Pressable,
  SafeAreaView,
  StyleSheet,
  Text,
  View,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import {
  VIDEO_COMPLETION_THRESHOLD_PCT,
  formatDurationSeconds,
  type TopicVideoMeta,
  type VideoProgress,
} from '@bca/core';
import { COLORS, RADIUS, TABULAR_NUMS } from '../theme/tokens';
import { hapticLight } from '../utils/haptics';

// Lazy-require WebView only on native so web bundle never crashes
const NativeWebView: React.ComponentType<Record<string, unknown>> | null =
  Platform.OS !== 'web'
    ? // eslint-disable-next-line @typescript-eslint/no-require-imports
      require('react-native-webview').WebView
    : null;

interface Props {
  visible: boolean;
  video: TopicVideoMeta | null;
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
  onClose: () => void;
}

const SPEEDS = [1, 1.25, 1.5] as const;

function buildNativePlayerHtml(youtubeId: string, startSec: number): string {
  return `<!DOCTYPE html>
<html>
<head>
  <meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no" />
  <style>
    html, body { margin:0; padding:0; width:100%; height:100%; background:#1C1917; overflow:hidden; }
    #player { position:fixed; inset:0; width:100%; height:100%; }
    #shield { position:fixed; inset:0; z-index:10; background:transparent; }
  </style>
</head>
<body>
  <div id="player"></div>
  <div id="shield" onclick="togglePlay()"></div>
  <script src="https://www.youtube.com/iframe_api"></script>
  <script>
    var player = null;
    var playing = false;
    var tickTimer = null;
    var lastTick = Date.now();
    function send(obj) {
      if (window.ReactNativeWebView) {
        window.ReactNativeWebView.postMessage(JSON.stringify(obj));
      }
    }
    function onYouTubeIframeAPIReady() {
      player = new YT.Player('player', {
        host: 'https://www.youtube-nocookie.com',
        videoId: '${youtubeId}',
        playerVars: {
          controls: 0,
          disablekb: 1,
          rel: 0,
          modestbranding: 1,
          fs: 0,
          playsinline: 1,
          iv_load_policy: 3,
          start: ${Math.max(0, Math.floor(startSec))}
        },
        events: {
          onReady: function(e) {
            send({ type: 'ready', duration: Math.round(e.target.getDuration() || 0) });
          },
          onStateChange: function(e) {
            playing = (e.data === 1);
            send({ type: 'state', playing: playing, ended: e.data === 0 });
            if (playing && !tickTimer) {
              lastTick = Date.now();
              tickTimer = setInterval(function() {
                if (!player || !playing) return;
                var now = Date.now();
                var dt = Math.min(3, (now - lastTick) / 1000);
                lastTick = now;
                send({
                  type: 'tick',
                  current: player.getCurrentTime() || 0,
                  duration: player.getDuration() || 0,
                  dt: dt
                });
              }, 1000);
            } else if (!playing && tickTimer) {
              clearInterval(tickTimer);
              tickTimer = null;
            }
          },
          onError: function() {
            send({ type: 'error' });
          }
        }
      });
    }
    function togglePlay() {
      if (!player) return;
      if (playing) player.pauseVideo(); else player.playVideo();
    }
    function rewind10() {
      if (!player) return;
      var next = Math.max(0, (player.getCurrentTime() || 0) - 10);
      player.seekTo(next, true);
      send({ type: 'seeked', current: next });
    }
    function seekToSec(sec) {
      if (!player) return;
      player.seekTo(sec, true);
      send({ type: 'seeked', current: sec });
    }
    function setRate(rate) {
      if (!player) return;
      player.setPlaybackRate(rate);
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
  onSampleProgress,
  onClose,
}: Props) {
  const webViewRef = useRef<{ injectJavaScript?: (js: string) => void } | null>(null);
  const [ready, setReady] = useState(false);
  const [playing, setPlaying] = useState(false);
  const [currentSec, setCurrentSec] = useState(progress?.maxReachedSec ?? 0);
  const [durationSec, setDurationSec] = useState(progress?.durationSec || video?.durationSec || 600);
  const [speedIdx, setSpeedIdx] = useState(0);
  const [skipToast, setSkipToast] = useState<string | null>(null);
  const [barWidth, setBarWidth] = useState(1);

  useEffect(() => {
    if (visible && video) {
      setCurrentSec(progress?.maxReachedSec ?? 0);
      setDurationSec(progress?.durationSec || video.durationSec || 600);
      setPlaying(false);
      setReady(false);
      setSkipToast(null);
    }
  }, [visible, video?.topicId]);

  if (!video) return null;

  const isCompleted = Boolean(progress?.isCompleted);
  const maxReached = Math.max(progress?.maxReachedSec ?? 0, currentSec);
  const completedPct =
    progress?.completedPct ??
    Math.min(100, Math.round((maxReached / Math.max(1, durationSec)) * 100));
  const playedPct = Math.min(100, (currentSec / Math.max(1, durationSec)) * 100);
  const unlockedPct = isCompleted
    ? 100
    : Math.min(100, ((progress?.maxReachedSec ?? 0) / Math.max(1, durationSec)) * 100);

  const flashSkipToast = (msg: string) => {
    setSkipToast(msg);
    setTimeout(() => setSkipToast(null), 2600);
  };

  const handleNativeMessage = (event: { nativeEvent?: { data?: string } }) => {
    try {
      const msg = JSON.parse(event.nativeEvent?.data ?? '{}');
      if (msg.type === 'ready') {
        if (msg.duration > 0) setDurationSec(Math.round(msg.duration));
        setReady(true);
      } else if (msg.type === 'state') {
        setPlaying(Boolean(msg.playing));
        if (msg.ended) {
          onSampleProgress({
            topicId: video.topicId,
            youtubeId: video.youtubeId,
            currentSec: durationSec,
            durationSec,
            deltaWatchedSec: 1,
          });
        }
      } else if (msg.type === 'seeked') {
        setCurrentSec(Number(msg.current ?? 0));
      } else if (msg.type === 'tick') {
        const cur = Number(msg.current ?? 0);
        const dur = Number(msg.duration ?? durationSec) || durationSec;
        if (dur > 0) setDurationSec(Math.round(dur));
        setCurrentSec(cur);
        const res = onSampleProgress({
          topicId: video.topicId,
          youtubeId: video.youtubeId,
          currentSec: cur,
          durationSec: dur,
          deltaWatchedSec: Number(msg.dt ?? 1),
        });
        if (res.wasSkipBlocked && res.snapBackSec !== null) {
          webViewRef.current?.injectJavaScript?.(`seekToSec(${res.snapBackSec}); true;`);
          setCurrentSec(res.snapBackSec);
          flashSkipToast('Focus Guard: finish watching to unlock ahead');
        }
      }
    } catch {
      // ignore malformed bridge message
    }
  };

  const handleBarPress = (e: { nativeEvent?: { locationX?: number; offsetX?: number; pageX?: number }; currentTarget?: { getBoundingClientRect?: () => { left: number; width: number } } }) => {
    const ne = e.nativeEvent ?? {};
    let x = typeof ne.locationX === 'number' ? ne.locationX : typeof ne.offsetX === 'number' ? ne.offsetX : 0;
    let width = Math.max(1, barWidth);
    if (Platform.OS === 'web' && e.currentTarget?.getBoundingClientRect && typeof ne.pageX === 'number') {
      const rect = e.currentTarget.getBoundingClientRect();
      if (rect.width > 0) {
        x = ne.pageX - rect.left;
        width = rect.width;
      }
    }
    const ratio = Math.max(0, Math.min(1, x / width));
    const targetSec = ratio * durationSec;
    const allowedMax = isCompleted ? durationSec : (progress?.maxReachedSec ?? 0);
    if (targetSec > allowedMax + 2) {
      onSampleProgress({
        topicId: video.topicId,
        youtubeId: video.youtubeId,
        currentSec: targetSec,
        durationSec,
        deltaWatchedSec: 0,
      });
      flashSkipToast('Finish watching to unlock ahead — rewind anytime');
      return;
    }
    webViewRef.current?.injectJavaScript?.(`seekToSec(${targetSec}); true;`);
    setCurrentSec(targetSec);
  };

  const startAt =
    progress && !progress.isCompleted && progress.maxReachedSec > 5
      ? progress.maxReachedSec
      : 0;

  return (
    <Modal visible={visible} animationType="slide" onRequestClose={onClose}>
      <SafeAreaView style={styles.root}>
        {/* Top Modal Header */}
        <View style={styles.header}>
          <View style={{ flex: 1 }}>
            <View style={styles.badgeRow}>
              <View style={styles.codePill}>
                <Text style={styles.codePillText}>Topic {topicCode}</Text>
              </View>
              <Text style={styles.channelText} numberOfLines={1}>
                {video.channel} • {video.language}
              </Text>
            </View>
            <Text style={styles.titleText} numberOfLines={2}>
              {video.title}
            </Text>
          </View>
          <Pressable
            onPress={() => {
              hapticLight();
              onClose();
            }}
            style={styles.closeBtn}
          >
            <Ionicons name="close" size={20} color={COLORS.ink} />
          </Pressable>
        </View>

        <View style={styles.content}>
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
                and 50 mock tests remain 100% ready offline.
              </Text>
              <Pressable onPress={onClose} style={styles.offlineBackBtn}>
                <Text style={styles.offlineBackText}>Back to Syllabus</Text>
              </Pressable>
            </View>
          ) : (
            <View style={styles.playerCard} testID="focus-video-player">
              {/* 16:9 Focus Viewport */}
              <View style={styles.videoFrame}>
                {Platform.OS === 'web' ? (
                  <iframe
                    src={`https://www.youtube-nocookie.com/embed/${video.youtubeId}?controls=0&disablekb=1&rel=0&modestbranding=1&fs=0&playsinline=1&start=${Math.floor(startAt)}`}
                    style={{ width: '100%', height: '100%', border: 0 }}
                    allow="accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture"
                    title={video.title}
                  />
                ) : NativeWebView ? (
                  <NativeWebView
                    ref={webViewRef}
                    source={{
                      html: buildNativePlayerHtml(video.youtubeId, startAt),
                      baseUrl: 'https://acci-os.app',
                    }}
                    style={styles.webview}
                    javaScriptEnabled
                    domStorageEnabled
                    allowsInlineMediaPlayback
                    mediaPlaybackRequiresUserAction={false}
                    onMessage={handleNativeMessage}
                  />
                ) : null}

                {skipToast && (
                  <View style={styles.toast}>
                    <Ionicons name="shield-checkmark-outline" size={14} color="#FDE047" />
                    <Text style={styles.toastText}>{skipToast}</Text>
                  </View>
                )}
              </View>

              {/* Anti-Skip Progress Bar & Custom ACCI OS Controls */}
              <View style={styles.controlsWrap}>
                <Pressable
                  testID="focus-video-progress-bar"
                  onLayout={(e) => setBarWidth(e.nativeEvent.layout.width)}
                  onPress={(e) => handleBarPress(e as unknown as Parameters<typeof handleBarPress>[0])}
                  style={styles.barTrack}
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
                    <Ionicons name={playing ? 'pause' : 'play'} size={15} color="#FFFFFF" />
                    <Text style={styles.playBtnText}>{playing ? 'Pause' : 'Play'}</Text>
                  </Pressable>

                  <Pressable
                    onPress={() => {
                      hapticLight();
                      webViewRef.current?.injectJavaScript?.('rewind10(); true;');
                    }}
                    style={styles.ctrlBtn}
                  >
                    <Ionicons name="play-back-outline" size={14} color={COLORS.ink} />
                    <Text style={styles.ctrlBtnText}>−10s</Text>
                  </Pressable>

                  <Pressable
                    onPress={() => {
                      hapticLight();
                      const nextIdx = (speedIdx + 1) % SPEEDS.length;
                      setSpeedIdx(nextIdx);
                      webViewRef.current?.injectJavaScript?.(`setRate(${SPEEDS[nextIdx]}); true;`);
                    }}
                    style={styles.ctrlBtn}
                  >
                    <Text style={styles.ctrlBtnText}>{SPEEDS[speedIdx]}×</Text>
                  </Pressable>

                  <Text style={styles.timeText}>
                    {formatDurationSeconds(currentSec)} / {formatDurationSeconds(durationSec)}
                  </Text>
                </View>

                <View style={styles.statusFooter}>
                  <Text style={styles.pctBadge}>
                    {completedPct}% watched
                    {isCompleted ? ' • Completed ✓' : ` (≥${VIDEO_COMPLETION_THRESHOLD_PCT}% marks Revised)`}
                  </Text>
                </View>
              </View>
            </View>
          )}

          {/* Topic Verbatim Context */}
          <View style={styles.topicInfoCard}>
            <Text style={styles.topicInfoLabel}>SYLLABUS TOPIC</Text>
            <Text style={styles.topicInfoBody}>{topicTitle}</Text>
          </View>
        </View>
      </SafeAreaView>
    </Modal>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, backgroundColor: COLORS.canvas },
  header: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: 10,
    paddingHorizontal: 16,
    paddingVertical: 14,
    backgroundColor: COLORS.rail,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.border,
  },
  badgeRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    marginBottom: 4,
  },
  codePill: {
    backgroundColor: COLORS.mossBg,
    borderRadius: 6,
    paddingHorizontal: 8,
    paddingVertical: 2,
  },
  codePillText: {
    fontSize: 11,
    fontWeight: '700',
    color: COLORS.moss,
    ...TABULAR_NUMS,
  },
  channelText: {
    fontSize: 11,
    color: COLORS.inkMuted,
    flex: 1,
  },
  titleText: {
    fontSize: 15,
    fontWeight: '700',
    color: COLORS.ink,
    lineHeight: 20,
  },
  closeBtn: {
    width: 36,
    height: 36,
    borderRadius: 10,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.surface,
    alignItems: 'center',
    justifyContent: 'center',
  },
  content: {
    flex: 1,
    padding: 16,
    gap: 14,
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
  offlinePillText: {
    fontSize: 11,
    fontWeight: '700',
    color: COLORS.clay,
  },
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
  offlineBackText: {
    fontSize: 12,
    fontWeight: '700',
    color: COLORS.ink,
  },
  playerCard: {
    backgroundColor: COLORS.surface,
    borderRadius: RADIUS.lg,
    borderWidth: 1,
    borderColor: COLORS.border,
    overflow: 'hidden',
  },
  videoFrame: {
    width: '100%',
    aspectRatio: 16 / 9,
    backgroundColor: '#1C1917',
    position: 'relative',
  },
  webview: {
    flex: 1,
    backgroundColor: '#1C1917',
  },
  toast: {
    position: 'absolute',
    bottom: 10,
    left: 12,
    right: 12,
    backgroundColor: 'rgba(28, 25, 23, 0.94)',
    borderRadius: RADIUS.pill,
    paddingHorizontal: 12,
    paddingVertical: 7,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 6,
  },
  toastText: {
    color: '#FFFFFF',
    fontSize: 11,
    fontWeight: '600',
  },
  controlsWrap: {
    padding: 14,
    gap: 10,
    backgroundColor: COLORS.subtleSurface,
    borderTopWidth: 1,
    borderTopColor: COLORS.border,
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
    backgroundColor: '#B9D3C0',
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
    gap: 8,
  },
  playBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 5,
    backgroundColor: COLORS.moss,
    borderRadius: RADIUS.sm,
    paddingHorizontal: 12,
    paddingVertical: 7,
  },
  playBtnText: {
    fontSize: 12,
    fontWeight: '700',
    color: '#FFFFFF',
  },
  ctrlBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
    backgroundColor: COLORS.surface,
    borderWidth: 1,
    borderColor: COLORS.border,
    borderRadius: RADIUS.sm,
    paddingHorizontal: 10,
    paddingVertical: 7,
  },
  ctrlBtnText: {
    fontSize: 12,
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
  statusFooter: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  pctBadge: {
    fontSize: 11,
    fontWeight: '700',
    color: COLORS.moss,
    ...TABULAR_NUMS,
  },
  topicInfoCard: {
    backgroundColor: COLORS.surface,
    borderRadius: RADIUS.md,
    borderWidth: 1,
    borderColor: COLORS.border,
    padding: 14,
  },
  topicInfoLabel: {
    fontSize: 10,
    fontWeight: '700',
    letterSpacing: 0.8,
    color: COLORS.inkMuted,
  },
  topicInfoBody: {
    marginTop: 4,
    fontSize: 13,
    lineHeight: 19,
    color: COLORS.inkBody,
  },
});
