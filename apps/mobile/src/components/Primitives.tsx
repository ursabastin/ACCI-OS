import React from 'react';
import { Pressable, StyleSheet, Text, View, type StyleProp, type ViewStyle } from 'react-native';
import { CARD_SHADOW, COLORS, RADIUS, TABULAR_NUMS } from '../theme/tokens';

export type BadgeTone = 'neutral' | 'moss' | 'clay' | 'ochre' | 'slate' | 'brick';

const TONE_MAP: Record<BadgeTone, { bg: string; border: string; text: string }> = {
  neutral: { bg: COLORS.subtleSurface, border: COLORS.border, text: COLORS.inkSecondary },
  moss: { bg: COLORS.mossBg, border: COLORS.mossBorder, text: COLORS.moss },
  clay: { bg: COLORS.clayBg, border: COLORS.clayBorder, text: COLORS.clay },
  ochre: { bg: COLORS.ochreBg, border: COLORS.ochreBorder, text: COLORS.ochre },
  slate: { bg: COLORS.slateBg, border: COLORS.slateBorder, text: COLORS.slate },
  brick: { bg: COLORS.brickBg, border: COLORS.brickBorder, text: COLORS.brick },
};

export function SurfaceCard({
  children,
  style,
}: {
  children: React.ReactNode;
  style?: StyleProp<ViewStyle>;
}) {
  return <View style={[styles.card, style]}>{children}</View>;
}

export function StatusBadge({
  label,
  tone = 'neutral',
}: {
  label: string;
  tone?: BadgeTone;
}) {
  const palette = TONE_MAP[tone];
  return (
    <View
      style={[
        styles.badge,
        { backgroundColor: palette.bg, borderColor: palette.border },
      ]}
    >
      <Text style={[styles.badgeText, { color: palette.text }]} numberOfLines={1}>
        {label}
      </Text>
    </View>
  );
}

export function ProgressBar({
  pct,
  color = COLORS.moss,
}: {
  pct: number;
  color?: string;
}) {
  const clamped = Math.max(0, Math.min(100, pct));
  return (
    <View style={styles.track}>
      <View style={[styles.fill, { width: `${clamped}%`, backgroundColor: color }]} />
    </View>
  );
}

export function SegmentedControl<T extends string>({
  value,
  options,
  onChange,
}: {
  value: T;
  options: { value: T; label: string }[];
  onChange: (v: T) => void;
}) {
  return (
    <View style={styles.segmentWrap}>
      {options.map((opt) => {
        const active = opt.value === value;
        return (
          <Pressable
            key={opt.value}
            onPress={() => onChange(opt.value)}
            style={({ pressed }) => [
              styles.segmentBtn,
              active && styles.segmentBtnActive,
              pressed && { opacity: 0.85 },
            ]}
          >
            <Text
              style={[styles.segmentText, active && styles.segmentTextActive]}
              numberOfLines={1}
            >
              {opt.label}
            </Text>
          </Pressable>
        );
      })}
    </View>
  );
}

export function SectionTitle({
  title,
  subtitle,
  right,
}: {
  title: string;
  subtitle?: string;
  right?: React.ReactNode;
}) {
  return (
    <View style={styles.sectionHeader}>
      <View style={{ flex: 1 }}>
        <Text style={styles.sectionTitle}>{title}</Text>
        {subtitle ? <Text style={styles.sectionSubtitle}>{subtitle}</Text> : null}
      </View>
      {right}
    </View>
  );
}

export function PrimaryButton({
  label,
  onPress,
  disabled,
  icon,
  variant = 'moss',
  style,
}: {
  label: string;
  onPress: () => void;
  disabled?: boolean;
  icon?: React.ReactNode;
  variant?: 'moss' | 'clay' | 'outline' | 'slate';
  style?: StyleProp<ViewStyle>;
}) {
  const bg =
    variant === 'moss'
      ? COLORS.moss
      : variant === 'clay'
        ? COLORS.clay
        : variant === 'slate'
          ? COLORS.slateBg
          : COLORS.surface;
  const border =
    variant === 'outline'
      ? COLORS.border
      : variant === 'slate'
        ? COLORS.slateBorder
        : bg;
  const textColor =
    variant === 'outline'
      ? COLORS.ink
      : variant === 'slate'
        ? COLORS.slate
        : '#FFFFFF';

  return (
    <Pressable
      disabled={disabled}
      onPress={onPress}
      style={({ pressed }) => [
        styles.primaryBtn,
        { backgroundColor: bg, borderColor: border },
        pressed && !disabled && { opacity: 0.86, transform: [{ scale: 0.99 }] },
        disabled && { opacity: 0.5 },
        style,
      ]}
    >
      {icon}
      <Text style={[styles.primaryBtnText, { color: textColor }]} numberOfLines={1}>
        {label}
      </Text>
    </Pressable>
  );
}

export const sharedStyles = StyleSheet.create({
  eyebrow: {
    fontSize: 10,
    fontWeight: '700',
    letterSpacing: 0.8,
    textTransform: 'uppercase',
    color: COLORS.inkMuted,
  },
  metricLg: {
    fontSize: 24,
    fontWeight: '700',
    color: COLORS.ink,
    ...TABULAR_NUMS,
  },
  input: {
    borderWidth: 1,
    borderColor: COLORS.border,
    borderRadius: RADIUS.sm,
    backgroundColor: COLORS.subtleSurface,
    paddingHorizontal: 12,
    paddingVertical: 10,
    fontSize: 13,
    color: COLORS.ink,
  },
});

const styles = StyleSheet.create({
  card: {
    backgroundColor: COLORS.surface,
    borderRadius: RADIUS.lg,
    borderWidth: 1,
    borderColor: COLORS.border,
    padding: 16,
    ...CARD_SHADOW,
  },
  badge: {
    alignSelf: 'flex-start',
    borderRadius: RADIUS.pill,
    borderWidth: 1,
    paddingHorizontal: 8,
    paddingVertical: 3,
  },
  badgeText: {
    fontSize: 11,
    fontWeight: '600',
  },
  track: {
    height: 6,
    borderRadius: RADIUS.pill,
    backgroundColor: COLORS.rail,
    overflow: 'hidden',
  },
  fill: {
    height: '100%',
    borderRadius: RADIUS.pill,
  },
  segmentWrap: {
    flexDirection: 'row',
    backgroundColor: COLORS.rail,
    borderRadius: RADIUS.md,
    borderWidth: 1,
    borderColor: COLORS.border,
    padding: 3,
    gap: 3,
  },
  segmentBtn: {
    flex: 1,
    minHeight: 36,
    borderRadius: RADIUS.sm,
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: 8,
  },
  segmentBtnActive: {
    backgroundColor: COLORS.surface,
    ...CARD_SHADOW,
  },
  segmentText: {
    fontSize: 12,
    fontWeight: '600',
    color: COLORS.inkSecondary,
  },
  segmentTextActive: {
    color: COLORS.ink,
  },
  sectionHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: 12,
  },
  sectionTitle: {
    fontSize: 15,
    fontWeight: '700',
    color: COLORS.ink,
  },
  sectionSubtitle: {
    marginTop: 2,
    fontSize: 12,
    color: COLORS.inkMuted,
  },
  primaryBtn: {
    minHeight: 44,
    borderRadius: RADIUS.md,
    borderWidth: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 6,
    paddingHorizontal: 14,
    paddingVertical: 10,
  },
  primaryBtnText: {
    fontSize: 13,
    fontWeight: '700',
  },
});
