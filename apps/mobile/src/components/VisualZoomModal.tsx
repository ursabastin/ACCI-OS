import React, { useState } from 'react';
import {
  Image,
  Modal,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  View,
  useWindowDimensions,
} from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { getVisualById, type VisualAssetMeta } from '@bca/core';
import { VISUAL_SOURCES } from '../assets/visualRegistry';
import { COLORS, RADIUS, TABULAR_NUMS } from '../theme/tokens';
import { hapticLight } from '../utils/haptics';

interface InlineCardProps {
  visualId: string;
  paperMode?: 'cream' | 'sepia';
  compact?: boolean;
  onPressZoom?: (visual: VisualAssetMeta) => void;
}

/**
 * Mobile Warm-Editorial inline visual card for Notes, Labs, and 4-Option Questions.
 * Uses exact pixel sizing from useWindowDimensions() so images span the full card width
 * with zero wasted vertical whitespace on Android & Web.
 */
export function MobileVisualCard({
  visualId,
  paperMode = 'cream',
  compact = false,
  onPressZoom,
}: InlineCardProps) {
  const { width: screenW } = useWindowDimensions();
  const meta = getVisualById(visualId);
  const source = VISUAL_SOURCES[visualId];
  if (!meta || !source) return null;

  const isSepia = paperMode === 'sepia';
  const isPhoto = meta.sourceType === 'wikimedia' || meta.sourceType === 'editorial';
  const cardInnerW = Math.max(250, Math.min(540, screenW - (compact ? 64 : 34)));
  const naturalRatio = meta.width && meta.height ? meta.width / meta.height : 1.65;
  const displayRatio = Math.max(1.38, Math.min(1.85, naturalRatio));
  const rawH = Math.round(cardInnerW / displayRatio);
  const imgH = compact ? Math.min(196, rawH) : rawH;

  return (
    <Pressable
      onPress={() => {
        hapticLight();
        onPressZoom?.(meta);
      }}
      style={[
        styles.card,
        {
          backgroundColor: isSepia ? '#EFE5CE' : '#FFFFFF',
          borderColor: isSepia ? '#D9C79E' : COLORS.border,
        },
      ]}
    >
      <View
        style={[
          styles.cardTop,
          {
            backgroundColor: isSepia ? '#E8DBBC' : '#FAF8F4',
            borderBottomColor: isSepia ? '#DFCFA8' : COLORS.borderMuted,
          },
        ]}
      >
        <View style={styles.figBadge}>
          <Text style={styles.figBadgeText}>{meta.figCode}</Text>
        </View>
        <Text style={styles.cardTitle} numberOfLines={1}>
          {meta.title}
        </Text>
        <Ionicons name="expand-outline" size={14} color={COLORS.moss} />
      </View>

      <View style={[styles.imgWrap, { height: imgH }]}>
        <Image
          source={source}
          style={{ width: cardInnerW, height: imgH }}
          resizeMode={isPhoto ? 'cover' : 'contain'}
        />
      </View>

      <View
        style={[
          styles.captionBar,
          {
            backgroundColor: isSepia ? '#EAE0C8' : '#FAF8F4',
            borderTopColor: isSepia ? '#DFCFA8' : COLORS.borderMuted,
          },
        ]}
      >
        <Text style={[styles.captionText, { color: isSepia ? '#4A3B22' : COLORS.inkSecondary }]}>
          {meta.caption}
        </Text>
        <Text style={styles.attrText}>
          {meta.attribution || meta.license} • Tap to zoom
        </Text>
      </View>
    </Pressable>
  );
}

interface ModalProps {
  visuals: VisualAssetMeta[];
  activeIndex: number | null;
  onChangeIndex: (idx: number) => void;
  onClose: () => void;
}

/**
 * Mobile Full-Screen Zoom Lightbox with 1x / 1.8x / 2.6x zoom toggle & Prev/Next switcher.
 */
export function VisualZoomModal({ visuals, activeIndex, onChangeIndex, onClose }: ModalProps) {
  const insets = useSafeAreaInsets();
  const { width: screenW } = useWindowDimensions();
  const [zoomLevel, setZoomLevel] = useState<1 | 1.8 | 2.6>(1);

  if (activeIndex === null || !visuals[activeIndex]) return null;
  const current = visuals[activeIndex];
  const source = VISUAL_SOURCES[current.id];
  if (!source) return null;

  const baseW = Math.max(280, screenW - 24);
  const ratio = current.width && current.height ? current.width / current.height : 1.65;
  const imgW = Math.round(baseW * zoomLevel);
  const imgH = Math.round(imgW / ratio);

  const cycleZoom = () => {
    hapticLight();
    setZoomLevel((z) => (z === 1 ? 1.8 : z === 1.8 ? 2.6 : 1));
  };

  return (
    <Modal visible animationType="fade" transparent statusBarTranslucent onRequestClose={onClose}>
      <View style={[styles.modalRoot, { paddingTop: insets.top + 8, paddingBottom: Math.max(insets.bottom + 12, 18) }]}>
        {/* Top Controls */}
        <View style={styles.modalHeader}>
          <View style={styles.modalTitleRow}>
            <View style={[styles.figBadge, { backgroundColor: COLORS.moss, borderColor: COLORS.moss }]}>
              <Text style={[styles.figBadgeText, { color: '#FFFFFF' }]}>{current.figCode}</Text>
            </View>
            <Text style={styles.modalTitle} numberOfLines={1}>
              {current.title}
            </Text>
          </View>
          <View style={styles.modalActions}>
            <Pressable onPress={cycleZoom} style={styles.modalBtn}>
              <Ionicons name={zoomLevel > 1 ? 'contract-outline' : 'search-outline'} size={16} color="#FFFFFF" />
              <Text style={styles.modalBtnText}>{Math.round(zoomLevel * 100)}%</Text>
            </Pressable>
            <Pressable
              onPress={() => {
                setZoomLevel(1);
                onClose();
              }}
              style={styles.modalCloseBtn}
            >
              <Ionicons name="close" size={20} color="#FFFFFF" />
            </Pressable>
          </View>
        </View>

        {/* Scrollable & Zoomable Canvas */}
        <ScrollView
          style={{ flex: 1 }}
          contentContainerStyle={styles.zoomOuter}
          maximumZoomScale={3}
          minimumZoomScale={1}
          showsVerticalScrollIndicator={false}
        >
          <ScrollView
            horizontal
            contentContainerStyle={styles.zoomInner}
            showsHorizontalScrollIndicator={false}
          >
            <Pressable onPress={cycleZoom} style={styles.imageFrame}>
              <Image
                source={source}
                style={{ width: imgW, height: imgH }}
                resizeMode="contain"
              />
            </Pressable>
          </ScrollView>
        </ScrollView>

        {/* Caption & Prev/Next Footer */}
        <View style={styles.modalFooter}>
          <Text style={styles.modalCaption}>{current.caption}</Text>
          <Text style={styles.modalCredit}>
            {current.license}
            {current.attribution ? ` • ${current.attribution}` : ''}
          </Text>
          {visuals.length > 1 && (
            <View style={styles.navRow}>
              <Pressable
                disabled={activeIndex === 0}
                onPress={() => {
                  hapticLight();
                  setZoomLevel(1);
                  onChangeIndex(Math.max(0, activeIndex - 1));
                }}
                style={[styles.navBtn, activeIndex === 0 && { opacity: 0.35 }]}
              >
                <Ionicons name="chevron-back" size={16} color="#FFFFFF" />
                <Text style={styles.navBtnText}>Prev</Text>
              </Pressable>
              <Text style={styles.navCount}>
                {activeIndex + 1} / {visuals.length}
              </Text>
              <Pressable
                disabled={activeIndex >= visuals.length - 1}
                onPress={() => {
                  hapticLight();
                  setZoomLevel(1);
                  onChangeIndex(Math.min(visuals.length - 1, activeIndex + 1));
                }}
                style={[styles.navBtn, activeIndex >= visuals.length - 1 && { opacity: 0.35 }]}
              >
                <Text style={styles.navBtnText}>Next</Text>
                <Ionicons name="chevron-forward" size={16} color="#FFFFFF" />
              </Pressable>
            </View>
          )}
        </View>
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  card: {
    marginVertical: 10,
    borderRadius: RADIUS.lg,
    borderWidth: 1,
    overflow: 'hidden',
  },
  cardTop: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderBottomWidth: 1,
  },
  figBadge: {
    paddingHorizontal: 7,
    paddingVertical: 2,
    borderRadius: 6,
    backgroundColor: COLORS.mossBg,
    borderWidth: 1,
    borderColor: COLORS.mossBorder,
  },
  figBadgeText: {
    fontSize: 10,
    fontWeight: '800',
    color: COLORS.moss,
    ...TABULAR_NUMS,
  },
  cardTitle: {
    flex: 1,
    fontSize: 12.5,
    fontWeight: '700',
    color: COLORS.ink,
  },
  imgWrap: {
    width: '100%',
    backgroundColor: '#FAF8F3',
    padding: 0,
    alignItems: 'center',
    justifyContent: 'center',
    overflow: 'hidden',
  },
  captionBar: {
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderTopWidth: 1,
    gap: 3,
  },
  captionText: {
    fontSize: 12,
    lineHeight: 17,
  },
  attrText: {
    fontSize: 10,
    color: COLORS.inkMuted,
    fontWeight: '600',
  },
  modalRoot: {
    flex: 1,
    backgroundColor: 'rgba(20, 18, 16, 0.94)',
  },
  modalHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: 10,
    paddingHorizontal: 14,
    paddingBottom: 10,
    borderBottomWidth: 1,
    borderBottomColor: 'rgba(255,255,255,0.12)',
  },
  modalTitleRow: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  modalTitle: {
    flex: 1,
    fontSize: 13.5,
    fontWeight: '700',
    color: '#FFFFFF',
  },
  modalActions: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  modalBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 5,
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: 8,
    backgroundColor: 'rgba(255,255,255,0.14)',
  },
  modalBtnText: {
    fontSize: 11.5,
    fontWeight: '700',
    color: '#FFFFFF',
    ...TABULAR_NUMS,
  },
  modalCloseBtn: {
    width: 34,
    height: 34,
    borderRadius: 10,
    backgroundColor: 'rgba(255,255,255,0.16)',
    alignItems: 'center',
    justifyContent: 'center',
  },
  zoomOuter: {
    flexGrow: 1,
    justifyContent: 'center',
    paddingVertical: 14,
  },
  zoomInner: {
    flexGrow: 1,
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: 12,
  },
  imageFrame: {
    borderRadius: 14,
    backgroundColor: '#FAF8F3',
    padding: 6,
    overflow: 'hidden',
  },
  modalFooter: {
    paddingHorizontal: 16,
    paddingTop: 10,
    borderTopWidth: 1,
    borderTopColor: 'rgba(255,255,255,0.12)',
    gap: 5,
  },
  modalCaption: {
    fontSize: 12.5,
    lineHeight: 18,
    color: 'rgba(255,255,255,0.92)',
    textAlign: 'center',
  },
  modalCredit: {
    fontSize: 10.5,
    color: 'rgba(255,255,255,0.58)',
    textAlign: 'center',
  },
  navRow: {
    marginTop: 8,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  navBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
    paddingHorizontal: 12,
    paddingVertical: 7,
    borderRadius: 9,
    backgroundColor: 'rgba(255,255,255,0.15)',
  },
  navBtnText: {
    fontSize: 12,
    fontWeight: '700',
    color: '#FFFFFF',
  },
  navCount: {
    fontSize: 12,
    fontWeight: '700',
    color: 'rgba(255,255,255,0.8)',
    ...TABULAR_NUMS,
  },
});
