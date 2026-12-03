import React, { useEffect, useRef, useState } from 'react';
import { Animated, Easing, Image, Pressable, StyleSheet, Text, View } from 'react-native';
import { COLORS, TABULAR_NUMS } from '../theme/tokens';

interface Props {
  onComplete?: () => void;
}

/**
 * 60 FPS Native-Driver Animated Launch Splash for ACCI OS (Android / Web).
 * Smoothly blooms the 5-petal Deep Forest Moss mark with concentric halo ripples
 * and staggered editorial wordmark reveal before dissolving into the workspace.
 */
export function LaunchSplash({ onComplete }: Props) {
  const [visible, setVisible] = useState(true);
  const logoScale = useRef(new Animated.Value(0.45)).current;
  const logoRotate = useRef(new Animated.Value(0)).current;
  const logoOpacity = useRef(new Animated.Value(0)).current;
  const halo1Scale = useRef(new Animated.Value(0.65)).current;
  const halo1Opacity = useRef(new Animated.Value(0.6)).current;
  const halo2Scale = useRef(new Animated.Value(0.75)).current;
  const halo2Opacity = useRef(new Animated.Value(0.45)).current;
  const ruleScale = useRef(new Animated.Value(0)).current;
  const titleY = useRef(new Animated.Value(14)).current;
  const titleOpacity = useRef(new Animated.Value(0)).current;
  const subOpacity = useRef(new Animated.Value(0)).current;
  const rootOpacity = useRef(new Animated.Value(1)).current;

  const dismissNow = () => {
    Animated.timing(rootOpacity, {
      toValue: 0,
      duration: 240,
      easing: Easing.out(Easing.cubic),
      useNativeDriver: true,
    }).start(() => {
      setVisible(false);
      onComplete?.();
    });
  };

  useEffect(() => {
    const seq = Animated.sequence([
      Animated.parallel([
        Animated.timing(logoOpacity, {
          toValue: 1,
          duration: 380,
          easing: Easing.out(Easing.cubic),
          useNativeDriver: true,
        }),
        Animated.spring(logoScale, {
          toValue: 1,
          friction: 6,
          tension: 75,
          useNativeDriver: true,
        }),
        Animated.timing(logoRotate, {
          toValue: 1,
          duration: 780,
          easing: Easing.out(Easing.back(1.25)),
          useNativeDriver: true,
        }),
        Animated.timing(halo1Scale, {
          toValue: 1.75,
          duration: 1200,
          easing: Easing.out(Easing.cubic),
          useNativeDriver: true,
        }),
        Animated.timing(halo1Opacity, {
          toValue: 0,
          duration: 1200,
          easing: Easing.out(Easing.quad),
          useNativeDriver: true,
        }),
        Animated.sequence([
          Animated.delay(140),
          Animated.parallel([
            Animated.timing(halo2Scale, {
              toValue: 2.05,
              duration: 1250,
              easing: Easing.out(Easing.cubic),
              useNativeDriver: true,
            }),
            Animated.timing(halo2Opacity, {
              toValue: 0,
              duration: 1250,
              easing: Easing.out(Easing.quad),
              useNativeDriver: true,
            }),
          ]),
        ]),
        Animated.sequence([
          Animated.delay(280),
          Animated.parallel([
            Animated.timing(ruleScale, {
              toValue: 1,
              duration: 460,
              easing: Easing.out(Easing.cubic),
              useNativeDriver: true,
            }),
            Animated.timing(titleOpacity, {
              toValue: 1,
              duration: 500,
              easing: Easing.out(Easing.cubic),
              useNativeDriver: true,
            }),
            Animated.timing(titleY, {
              toValue: 0,
              duration: 520,
              easing: Easing.out(Easing.cubic),
              useNativeDriver: true,
            }),
          ]),
        ]),
        Animated.sequence([
          Animated.delay(520),
          Animated.timing(subOpacity, {
            toValue: 1,
            duration: 420,
            easing: Easing.out(Easing.quad),
            useNativeDriver: true,
          }),
        ]),
      ]),
      Animated.delay(140),
      Animated.timing(rootOpacity, {
        toValue: 0,
        duration: 340,
        easing: Easing.out(Easing.cubic),
        useNativeDriver: true,
      }),
    ]);

    seq.start(({ finished }) => {
      if (finished) {
        setVisible(false);
        onComplete?.();
      }
    });
    return () => seq.stop();
  }, [
    halo1Opacity,
    halo1Scale,
    halo2Opacity,
    halo2Scale,
    logoOpacity,
    logoRotate,
    logoScale,
    onComplete,
    rootOpacity,
    ruleScale,
    subOpacity,
    titleOpacity,
    titleY,
  ]);

  if (!visible) return null;

  const spin = logoRotate.interpolate({
    inputRange: [0, 1],
    outputRange: ['-28deg', '0deg'],
  });

  return (
    <Animated.View style={[styles.overlay, { opacity: rootOpacity }]} pointerEvents="auto">
      <Pressable style={styles.pressFill} onPress={dismissNow}>
        <View style={styles.centerWrap}>
          <View style={styles.emblemStage}>
            <Animated.View
              style={[
                styles.haloRing1,
                { opacity: halo1Opacity, transform: [{ scale: halo1Scale }] },
              ]}
            />
            <Animated.View
              style={[
                styles.haloRing2,
                { opacity: halo2Opacity, transform: [{ scale: halo2Scale }] },
              ]}
            />
            <View style={styles.emblemCard}>
              <Animated.View
                style={{
                  width: 64,
                  height: 64,
                  opacity: logoOpacity,
                  transform: [{ scale: logoScale }, { rotate: spin }],
                }}
              >
                <Image
                  source={require('../../assets/brand-logo.png')}
                  style={styles.logoImg}
                  resizeMode="contain"
                />
              </Animated.View>
            </View>
          </View>

          <Animated.View
            style={[styles.rule, { transform: [{ scaleX: ruleScale }] }]}
          />

          <Animated.Text
            style={[
              styles.wordmark,
              { opacity: titleOpacity, transform: [{ translateY: titleY }] },
            ]}
          >
            ACCI OS
          </Animated.Text>
          <Animated.Text style={[styles.tagline, { opacity: subOpacity }]}>
            ACADEMIC OPERATING SYSTEM • FY BCA SEM I
          </Animated.Text>
        </View>
      </Pressable>
    </Animated.View>
  );
}

const styles = StyleSheet.create({
  overlay: {
    ...StyleSheet.absoluteFillObject,
    zIndex: 999,
    backgroundColor: COLORS.canvas,
  },
  pressFill: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
  },
  centerWrap: {
    alignItems: 'center',
    paddingHorizontal: 28,
  },
  emblemStage: {
    width: 124,
    height: 124,
    alignItems: 'center',
    justifyContent: 'center',
  },
  haloRing1: {
    position: 'absolute',
    width: 112,
    height: 112,
    borderRadius: 56,
    borderWidth: 1.5,
    borderColor: COLORS.moss,
    backgroundColor: COLORS.mossBg,
  },
  haloRing2: {
    position: 'absolute',
    width: 112,
    height: 112,
    borderRadius: 56,
    borderWidth: 1,
    borderColor: COLORS.clay,
  },
  emblemCard: {
    width: 96,
    height: 96,
    borderRadius: 26,
    backgroundColor: '#FAF8F3',
    borderWidth: 1.5,
    borderColor: COLORS.border,
    alignItems: 'center',
    justifyContent: 'center',
    shadowColor: COLORS.moss,
    shadowOffset: { width: 0, height: 10 },
    shadowOpacity: 0.16,
    shadowRadius: 22,
    elevation: 8,
  },
  logoImg: {
    width: '100%',
    height: '100%',
  },
  rule: {
    marginTop: 22,
    width: 84,
    height: 2,
    borderRadius: 2,
    backgroundColor: COLORS.moss,
    opacity: 0.6,
  },
  wordmark: {
    marginTop: 14,
    fontSize: 24,
    fontWeight: '800',
    letterSpacing: 3.4,
    color: COLORS.ink,
  },
  tagline: {
    marginTop: 6,
    fontSize: 10.5,
    fontWeight: '600',
    letterSpacing: 1.6,
    color: COLORS.inkMuted,
    ...TABULAR_NUMS,
  },
});
