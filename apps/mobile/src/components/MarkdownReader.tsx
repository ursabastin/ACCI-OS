import React, { useMemo, useRef, useState } from 'react';
import {
  FlatList,
  Image,
  Modal,
  Platform,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  View,
} from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import {
  getVisualById,
  parseVisualUri,
  type Attachment,
  type VisualAssetMeta,
} from '@bca/core';
import { MobileVisualCard, VisualZoomModal } from './VisualZoomModal';
import { COLORS, RADIUS, TABULAR_NUMS } from '../theme/tokens';
import { hapticLight } from '../utils/haptics';

type MdBlock =
  | { kind: 'h1'; text: string; key: string }
  | { kind: 'h2'; text: string; key: string }
  | { kind: 'h3'; text: string; key: string }
  | { kind: 'paragraph'; text: string; key: string }
  | { kind: 'bullet'; text: string; key: string }
  | { kind: 'numbered'; num: string; text: string; key: string }
  | { kind: 'quote'; text: string; key: string }
  | { kind: 'code'; lang: string; code: string; key: string }
  | { kind: 'table'; headers: string[]; rows: string[][]; key: string }
  | { kind: 'visual'; visualId: string; alt: string; key: string }
  | { kind: 'hr'; key: string };

function parseMarkdownBlocks(raw: string): MdBlock[] {
  // Strip HTML comments (e.g., <!-- ... -->) cleanly
  const cleaned = raw.replace(/<!--[\s\S]*?-->/g, '').replace(/\r\n/g, '\n');
  const lines = cleaned.split('\n');
  const blocks: MdBlock[] = [];
  let i = 0;
  let k = 0;
  const nextKey = () => `b-${++k}`;

  while (i < lines.length) {
    const rawLine = lines[i];
    const line = rawLine.trim();

    if (!line) {
      i += 1;
      continue;
    }

    // Fenced code block
    if (line.startsWith('```')) {
      const lang = line.slice(3).trim();
      const codeLines: string[] = [];
      i += 1;
      while (i < lines.length && !lines[i].trim().startsWith('```')) {
        codeLines.push(lines[i]);
        i += 1;
      }
      if (i < lines.length) i += 1; // skip closing fence
      blocks.push({ kind: 'code', lang, code: codeLines.join('\n'), key: nextKey() });
      continue;
    }

    // Standalone visual:// image figure block
    const imgMatch = line.match(/^!\[([^\]]*)\]\((visual:\/\/[^)\s]+)\)$/);
    if (imgMatch) {
      const vid = parseVisualUri(imgMatch[2]);
      if (vid) {
        blocks.push({ kind: 'visual', visualId: vid, alt: imgMatch[1].trim(), key: nextKey() });
        i += 1;
        continue;
      }
    }

    // Horizontal rule
    if (/^([-*_]){3,}$/.test(line)) {
      blocks.push({ kind: 'hr', key: nextKey() });
      i += 1;
      continue;
    }

    // Headings
    if (line.startsWith('# ')) {
      blocks.push({ kind: 'h1', text: line.slice(2).trim(), key: nextKey() });
      i += 1;
      continue;
    }
    if (line.startsWith('## ')) {
      blocks.push({ kind: 'h2', text: line.slice(3).trim(), key: nextKey() });
      i += 1;
      continue;
    }
    if (/^#{3,6}\s+/.test(line)) {
      blocks.push({ kind: 'h3', text: line.replace(/^#{3,6}\s+/, '').trim(), key: nextKey() });
      i += 1;
      continue;
    }

    // Markdown Table
    if (
      line.includes('|') &&
      i + 1 < lines.length &&
      /^\s*\|?[\s:-]+\|[\s|:-]*$/.test(lines[i + 1].trim())
    ) {
      const parseRow = (r: string) =>
        r
          .trim()
          .replace(/^\|/, '')
          .replace(/\|$/, '')
          .split('|')
          .map((c) => c.trim());
      const headers = parseRow(line);
      i += 2; // skip header + separator
      const rows: string[][] = [];
      while (i < lines.length && lines[i].trim().includes('|')) {
        const t = lines[i].trim();
        if (!t || /^[-|:\s]+$/.test(t)) {
          i += 1;
          continue;
        }
        rows.push(parseRow(t));
        i += 1;
      }
      blocks.push({ kind: 'table', headers, rows, key: nextKey() });
      continue;
    }

    // Blockquote
    if (line.startsWith('>')) {
      const qLines: string[] = [];
      while (i < lines.length && lines[i].trim().startsWith('>')) {
        qLines.push(lines[i].trim().replace(/^>\s?/, ''));
        i += 1;
      }
      blocks.push({ kind: 'quote', text: qLines.join(' '), key: nextKey() });
      continue;
    }

    // Unordered list item
    if (/^[-*•]\s+/.test(line)) {
      blocks.push({
        kind: 'bullet',
        text: line.replace(/^[-*•]\s+/, '').trim(),
        key: nextKey(),
      });
      i += 1;
      continue;
    }

    // Numbered list item
    const numMatch = line.match(/^(\d+)[.)]\s+(.+)$/);
    if (numMatch) {
      blocks.push({
        kind: 'numbered',
        num: numMatch[1],
        text: numMatch[2].trim(),
        key: nextKey(),
      });
      i += 1;
      continue;
    }

    // Regular paragraph (merge consecutive plain lines, cap length for smooth FlatList recycling)
    const pLines: string[] = [line];
    i += 1;
    while (i < lines.length) {
      const next = lines[i].trim();
      if (
        !next ||
        next.startsWith('#') ||
        next.startsWith('```') ||
        next.startsWith('>') ||
        /^!\[[^\]]*\]\(visual:\/\//.test(next) ||
        /^[-*•]\s+/.test(next) ||
        /^\d+[.)]\s+/.test(next) ||
        /^([-*_]){3,}$/.test(next) ||
        (next.includes('|') &&
          i + 1 < lines.length &&
          /^\s*\|?[\s:-]+\|[\s|:-]*$/.test(lines[i + 1].trim()))
      ) {
        break;
      }
      pLines.push(next);
      i += 1;
      if (pLines.length >= 6) break;
    }
    blocks.push({ kind: 'paragraph', text: pLines.join(' '), key: nextKey() });
  }

  return blocks;
}

function renderInlineSpans(
  text: string,
  baseColor: string,
  codeBg: string,
  fontSize: number,
): React.ReactNode {
  // Split by **bold**, `code`, and *italic* tokens cleanly
  const regex = /(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)/g;
  const parts = text.split(regex);
  if (parts.length === 1) return text;
  return parts.map((part, idx) => {
    if (part.startsWith('**') && part.endsWith('**') && part.length > 4) {
      return (
        <Text key={idx} style={{ fontWeight: '700', color: COLORS.ink }}>
          {part.slice(2, -2)}
        </Text>
      );
    }
    if (part.startsWith('`') && part.endsWith('`') && part.length > 2) {
      return (
        <Text
          key={idx}
          style={{
            fontFamily: Platform.OS === 'ios' ? 'Menlo' : 'monospace',
            fontSize: Math.max(12, fontSize - 1.5),
            backgroundColor: codeBg,
            color: COLORS.moss,
          }}
        >
          {` ${part.slice(1, -1)} `}
        </Text>
      );
    }
    if (part.startsWith('*') && part.endsWith('*') && part.length > 2) {
      return (
        <Text key={idx} style={{ fontStyle: 'italic', color: baseColor }}>
          {part.slice(1, -1)}
        </Text>
      );
    }
    return <Text key={idx}>{part}</Text>;
  });
}

interface Props {
  title: string;
  subjectLabel: string;
  markdownBody: string;
  photos: Attachment[];
  initialPaperMode?: 'cream' | 'sepia';
  onClose: () => void;
  onCapturePhoto: () => void;
}

export function MarkdownReader({
  title,
  subjectLabel,
  markdownBody,
  photos,
  initialPaperMode = 'cream',
  onClose,
  onCapturePhoto,
}: Props) {
  const insets = useSafeAreaInsets();
  const listRef = useRef<FlatList<MdBlock>>(null);
  const [paperMode, setPaperMode] = useState<'cream' | 'sepia'>(initialPaperMode);
  const [fontSize, setFontSize] = useState(15.5);
  const [outlineOpen, setOutlineOpen] = useState(false);
  const [zoomIdx, setZoomIdx] = useState<number | null>(null);

  const blocks = useMemo(() => parseMarkdownBlocks(markdownBody), [markdownBody]);

  const noteVisuals = useMemo(() => {
    const seen = new Set<string>();
    const list: VisualAssetMeta[] = [];
    for (const b of blocks) {
      if (b.kind === 'visual' && !seen.has(b.visualId)) {
        const meta = getVisualById(b.visualId);
        if (meta) {
          seen.add(b.visualId);
          list.push(meta);
        }
      }
    }
    return list;
  }, [blocks]);

  const openVisualZoom = (v: VisualAssetMeta) => {
    const idx = noteVisuals.findIndex((item) => item.id === v.id);
    setZoomIdx(idx >= 0 ? idx : 0);
  };

  const headings = useMemo(
    () =>
      blocks
        .map((b, index) => ({ b, index }))
        .filter(({ b }) => b.kind === 'h1' || b.kind === 'h2')
        .map(({ b, index }) => ({
          index,
          level: b.kind === 'h1' ? 1 : 2,
          text: (b as { text: string }).text,
        })),
    [blocks],
  );

  const theme =
    paperMode === 'sepia'
      ? {
          bg: '#F3EBD8',
          headerBg: '#EAE0C8',
          cardBg: '#EFE5CE',
          border: '#DDD1B5',
          ink: '#2C261F',
          muted: '#665D50',
          codeBg: '#E6DAC0',
        }
      : {
          bg: '#FAF8F3',
          headerBg: '#EFECE4',
          cardBg: '#FFFFFF',
          border: '#E6E1D6',
          ink: '#2E2925',
          muted: '#6B655E',
          codeBg: '#EFECE4',
        };

  const lineHeight = Math.round(fontSize * 1.65);

  const jumpToBlock = (index: number) => {
    hapticLight();
    setOutlineOpen(false);
    setTimeout(() => {
      try {
        listRef.current?.scrollToIndex({ index, animated: true, viewPosition: 0 });
      } catch {
        // ignore if out of viewport estimate
      }
    }, 80);
  };

  return (
    <View style={[styles.container, { backgroundColor: theme.bg, paddingTop: insets.top }]}>
      {/* Top Reader Navigation Bar */}
      <View
        style={[
          styles.header,
          { backgroundColor: theme.headerBg, borderBottomColor: theme.border },
        ]}
      >
        <Pressable
          onPress={onClose}
          style={[styles.iconBtn, { borderColor: theme.border, backgroundColor: theme.cardBg }]}
        >
          <Ionicons name="arrow-back" size={19} color={COLORS.ink} />
        </Pressable>
        <View style={{ flex: 1 }}>
          <Text style={[styles.subjectEyebrow, { color: COLORS.moss }]} numberOfLines={1}>
            {subjectLabel}
          </Text>
          <Text style={[styles.headerTitle, { color: COLORS.ink }]} numberOfLines={1}>
            {title}
          </Text>
        </View>
        <Pressable
          onPress={onCapturePhoto}
          style={[styles.iconBtn, { borderColor: theme.border, backgroundColor: theme.cardBg }]}
        >
          <Ionicons name="camera-outline" size={19} color={COLORS.moss} />
        </Pressable>
      </View>

      {/* Eye-Comfort Reading Controls Strip */}
      <View
        style={[
          styles.comfortBar,
          { backgroundColor: theme.bg, borderBottomColor: theme.border },
        ]}
      >
        <View style={styles.comfortGroup}>
          <Pressable
            onPress={() => {
              hapticLight();
              setPaperMode((m) => (m === 'cream' ? 'sepia' : 'cream'));
            }}
            style={[
              styles.toolPill,
              { borderColor: theme.border, backgroundColor: theme.cardBg },
            ]}
          >
            <Ionicons
              name={paperMode === 'sepia' ? 'sunny-outline' : 'moon-outline'}
              size={14}
              color={COLORS.ochre}
            />
            <Text style={[styles.toolPillText, { color: theme.ink }]}>
              {paperMode === 'sepia' ? 'Sepia' : 'Warm Paper'}
            </Text>
          </Pressable>

          <Pressable
            onPress={() => {
              hapticLight();
              setFontSize((s) => Math.max(13.5, Number((s - 1).toFixed(1))));
            }}
            style={[
              styles.sizeBtn,
              { borderColor: theme.border, backgroundColor: theme.cardBg },
            ]}
          >
            <Text style={[styles.toolPillText, { color: theme.ink }]}>A-</Text>
          </Pressable>
          <Pressable
            onPress={() => {
              hapticLight();
              setFontSize((s) => Math.min(19.5, Number((s + 1).toFixed(1))));
            }}
            style={[
              styles.sizeBtn,
              { borderColor: theme.border, backgroundColor: theme.cardBg },
            ]}
          >
            <Text style={[styles.toolPillText, { color: theme.ink }]}>A+</Text>
          </Pressable>
        </View>

        {headings.length > 1 && (
          <Pressable
            onPress={() => {
              hapticLight();
              setOutlineOpen(true);
            }}
            style={[
              styles.toolPill,
              { borderColor: COLORS.mossBorder, backgroundColor: COLORS.mossBg },
            ]}
          >
            <Ionicons name="list-outline" size={14} color={COLORS.moss} />
            <Text style={[styles.toolPillText, { color: COLORS.moss }]}>
              Jump ({headings.length})
            </Text>
          </Pressable>
        )}
      </View>

      {/* Virtualized 60 FPS Scrollable Content */}
      <FlatList
        ref={listRef}
        style={styles.list}
        data={blocks}
        keyExtractor={(item) => item.key}
        initialNumToRender={18}
        maxToRenderPerBatch={24}
        windowSize={9}
        contentContainerStyle={[
          styles.listContent,
          { paddingBottom: Math.max(insets.bottom + 40, 56) },
        ]}
        onScrollToIndexFailed={(info) => {
          listRef.current?.scrollToOffset({
            offset: info.averageItemLength * info.index,
            animated: true,
          });
        }}
        ListHeaderComponent={
          photos.length > 0 ? (
            <ScrollView
              horizontal
              showsHorizontalScrollIndicator={false}
              contentContainerStyle={styles.photoStrip}
            >
              {photos.map((p) =>
                p.localPath ? (
                  <Image
                    key={p.id}
                    source={{ uri: p.localPath }}
                    style={[styles.photoThumb, { borderColor: theme.border }]}
                  />
                ) : null,
              )}
            </ScrollView>
          ) : null
        }
        renderItem={({ item }) => {
          switch (item.kind) {
            case 'h1':
              return (
                <View style={[styles.h1Wrap, { borderBottomColor: theme.border }]}>
                  <Text style={[styles.h1Text, { color: COLORS.ink, fontSize: fontSize + 5.5 }]}>
                    {item.text}
                  </Text>
                </View>
              );
            case 'h2':
              return (
                <View style={styles.h2Wrap}>
                  <View style={styles.h2Accent} />
                  <Text style={[styles.h2Text, { color: COLORS.ink, fontSize: fontSize + 2.5 }]}>
                    {item.text}
                  </Text>
                </View>
              );
            case 'h3':
              return (
                <Text style={[styles.h3Text, { color: COLORS.moss, fontSize: fontSize + 0.5 }]}>
                  {item.text}
                </Text>
              );
            case 'paragraph':
              return (
                <Text style={[styles.bodyText, { color: theme.ink, fontSize, lineHeight }]}>
                  {renderInlineSpans(item.text, theme.ink, theme.codeBg, fontSize)}
                </Text>
              );
            case 'bullet':
              return (
                <View style={styles.listRow}>
                  <View style={styles.bulletDot} />
                  <Text style={[styles.listText, { color: theme.ink, fontSize, lineHeight }]}>
                    {renderInlineSpans(item.text, theme.ink, theme.codeBg, fontSize)}
                  </Text>
                </View>
              );
            case 'numbered':
              return (
                <View style={styles.listRow}>
                  <Text style={[styles.numLabel, { fontSize: fontSize - 1 }]}>{item.num}.</Text>
                  <Text style={[styles.listText, { color: theme.ink, fontSize, lineHeight }]}>
                    {renderInlineSpans(item.text, theme.ink, theme.codeBg, fontSize)}
                  </Text>
                </View>
              );
            case 'quote':
              return (
                <View
                  style={[
                    styles.quoteBox,
                    { backgroundColor: theme.cardBg, borderColor: theme.border },
                  ]}
                >
                  <Text style={[styles.quoteText, { color: theme.muted, fontSize, lineHeight }]}>
                    {renderInlineSpans(item.text, theme.muted, theme.codeBg, fontSize)}
                  </Text>
                </View>
              );
            case 'code':
              return (
                <View
                  style={[
                    styles.codeCard,
                    { backgroundColor: theme.codeBg, borderColor: theme.border },
                  ]}
                >
                  {item.lang ? (
                    <Text style={[styles.codeLang, { color: theme.muted }]}>{item.lang}</Text>
                  ) : null}
                  <ScrollView horizontal showsHorizontalScrollIndicator={false}>
                    <Text
                      style={[
                        styles.codeText,
                        { color: COLORS.ink, fontSize: Math.max(12, fontSize - 2) },
                      ]}
                    >
                      {item.code}
                    </Text>
                  </ScrollView>
                </View>
              );
            case 'table':
              return (
                <ScrollView
                  horizontal
                  showsHorizontalScrollIndicator={true}
                  style={[styles.tableScroll, { borderColor: theme.border, backgroundColor: theme.cardBg }]}
                >
                  <View>
                    <View
                      style={[
                        styles.tableHeaderRow,
                        { backgroundColor: theme.headerBg, borderBottomColor: theme.border },
                      ]}
                    >
                      {item.headers.map((h, idx) => (
                        <Text
                          key={idx}
                          style={[
                            styles.tableHeadCell,
                            { color: COLORS.ink, fontSize: fontSize - 1.5 },
                          ]}
                        >
                          {h}
                        </Text>
                      ))}
                    </View>
                    {item.rows.map((row, rIdx) => (
                      <View
                        key={rIdx}
                        style={[styles.tableRow, { borderBottomColor: theme.border }]}
                      >
                        {item.headers.map((_, cIdx) => (
                          <Text
                            key={cIdx}
                            style={[
                              styles.tableCell,
                              { color: theme.ink, fontSize: fontSize - 1.5 },
                            ]}
                          >
                            {renderInlineSpans(row[cIdx] ?? '', theme.ink, theme.codeBg, fontSize - 1.5)}
                          </Text>
                        ))}
                      </View>
                    ))}
                  </View>
                </ScrollView>
              );
            case 'visual':
              return (
                <MobileVisualCard
                  visualId={item.visualId}
                  paperMode={paperMode}
                  onPressZoom={openVisualZoom}
                />
              );
            case 'hr':
              return <View style={[styles.hr, { backgroundColor: theme.border }]} />;
          }
        }}
      />

      {/* Section / Slide Jump Outline Modal */}
      <Modal
        visible={outlineOpen}
        animationType="slide"
        transparent
        onRequestClose={() => setOutlineOpen(false)}
      >
        <View style={styles.sheetBackdrop}>
          <View style={styles.sheet}>
            <View style={styles.sheetHandle} />
            <View style={styles.sheetHeader}>
              <Text style={styles.sheetTitle}>Jump to Section / Slide</Text>
              <Pressable
                onPress={() => setOutlineOpen(false)}
                style={[styles.iconBtn, { borderColor: COLORS.border, backgroundColor: COLORS.subtleSurface }]}
              >
                <Ionicons name="close" size={19} color={COLORS.ink} />
              </Pressable>
            </View>
            <FlatList
              data={headings}
              keyExtractor={(h) => `${h.index}`}
              contentContainerStyle={{ gap: 6, paddingBottom: 24 }}
              renderItem={({ item }) => (
                <Pressable
                  onPress={() => jumpToBlock(item.index)}
                  style={({ pressed }) => [
                    styles.outlineRow,
                    pressed && { backgroundColor: COLORS.mossBg },
                  ]}
                >
                  <Text
                    style={[
                      styles.outlineText,
                      item.level === 1 && { fontWeight: '700', color: COLORS.ink },
                    ]}
                    numberOfLines={2}
                  >
                    {item.text}
                  </Text>
                  <Ionicons name="chevron-forward" size={15} color={COLORS.inkSubtle} />
                </Pressable>
              )}
            />
          </View>
        </View>
      </Modal>

      <VisualZoomModal
        visuals={noteVisuals}
        activeIndex={zoomIdx}
        onChangeIndex={setZoomIdx}
        onClose={() => setZoomIdx(null)}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 10,
    paddingHorizontal: 14,
    paddingVertical: 11,
    borderBottomWidth: 1,
  },
  iconBtn: {
    width: 38,
    height: 38,
    borderRadius: RADIUS.sm,
    borderWidth: 1,
    alignItems: 'center',
    justifyContent: 'center',
  },
  subjectEyebrow: {
    fontSize: 10,
    fontWeight: '700',
    letterSpacing: 0.7,
    textTransform: 'uppercase',
  },
  headerTitle: {
    fontSize: 15,
    fontWeight: '700',
    marginTop: 1,
  },
  comfortBar: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: 14,
    paddingVertical: 8,
    borderBottomWidth: 1,
  },
  comfortGroup: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
  },
  toolPill: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 5,
    paddingHorizontal: 10,
    height: 32,
    borderRadius: RADIUS.pill,
    borderWidth: 1,
  },
  sizeBtn: {
    paddingHorizontal: 10,
    height: 32,
    borderRadius: RADIUS.pill,
    borderWidth: 1,
    alignItems: 'center',
    justifyContent: 'center',
  },
  toolPillText: {
    fontSize: 12,
    fontWeight: '700',
  },
  list: { flex: 1 },
  listContent: {
    paddingHorizontal: 20,
    paddingTop: 18,
    gap: 10,
  },
  photoStrip: { gap: 10, marginBottom: 14 },
  photoThumb: {
    width: 144,
    height: 144,
    borderRadius: RADIUS.md,
    borderWidth: 1,
  },
  h1Wrap: {
    paddingBottom: 8,
    marginTop: 6,
    marginBottom: 4,
    borderBottomWidth: 1,
  },
  h1Text: {
    fontWeight: '800',
    lineHeight: 28,
    letterSpacing: -0.3,
  },
  h2Wrap: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    marginTop: 14,
    marginBottom: 2,
  },
  h2Accent: {
    width: 4,
    height: 18,
    borderRadius: 2,
    backgroundColor: COLORS.moss,
  },
  h2Text: {
    flex: 1,
    fontWeight: '700',
    lineHeight: 24,
  },
  h3Text: {
    fontWeight: '700',
    marginTop: 8,
    marginBottom: 2,
  },
  bodyText: {
    fontWeight: '400',
  },
  listRow: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: 10,
    paddingLeft: 4,
  },
  bulletDot: {
    width: 6,
    height: 6,
    borderRadius: 3,
    backgroundColor: COLORS.moss,
    marginTop: 10,
  },
  numLabel: {
    minWidth: 20,
    fontWeight: '700',
    color: COLORS.moss,
    marginTop: 2,
    ...TABULAR_NUMS,
  },
  listText: { flex: 1 },
  quoteBox: {
    borderLeftWidth: 3,
    borderLeftColor: COLORS.moss,
    borderWidth: 1,
    borderRadius: RADIUS.sm,
    paddingHorizontal: 14,
    paddingVertical: 10,
    marginVertical: 4,
  },
  quoteText: { fontStyle: 'italic' },
  codeCard: {
    borderWidth: 1,
    borderRadius: RADIUS.md,
    padding: 12,
    marginVertical: 4,
  },
  codeLang: {
    fontSize: 10,
    fontWeight: '700',
    textTransform: 'uppercase',
    marginBottom: 6,
  },
  codeText: {
    fontFamily: Platform.OS === 'ios' ? 'Menlo' : 'monospace',
    lineHeight: 20,
  },
  tableScroll: {
    borderWidth: 1,
    borderRadius: RADIUS.md,
    marginVertical: 6,
  },
  tableHeaderRow: {
    flexDirection: 'row',
    borderBottomWidth: 1,
  },
  tableRow: {
    flexDirection: 'row',
    borderBottomWidth: 1,
  },
  tableHeadCell: {
    width: 138,
    paddingHorizontal: 10,
    paddingVertical: 9,
    fontWeight: '700',
  },
  tableCell: {
    width: 138,
    paddingHorizontal: 10,
    paddingVertical: 9,
    lineHeight: 19,
  },
  hr: {
    height: 1,
    marginVertical: 10,
  },
  sheetBackdrop: {
    flex: 1,
    backgroundColor: 'rgba(28, 25, 23, 0.45)',
    justifyContent: 'flex-end',
  },
  sheet: {
    backgroundColor: COLORS.surface,
    borderTopLeftRadius: RADIUS.xl,
    borderTopRightRadius: RADIUS.xl,
    padding: 18,
    maxHeight: '72%',
    gap: 12,
  },
  sheetHandle: {
    alignSelf: 'center',
    width: 40,
    height: 4,
    borderRadius: 2,
    backgroundColor: COLORS.border,
  },
  sheetHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  sheetTitle: { fontSize: 16, fontWeight: '700', color: COLORS.ink },
  outlineRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: 8,
    paddingHorizontal: 12,
    paddingVertical: 11,
    borderRadius: RADIUS.md,
    borderWidth: 1,
    borderColor: COLORS.borderMuted,
    backgroundColor: COLORS.subtleSurface,
  },
  outlineText: { flex: 1, fontSize: 13, color: COLORS.inkBody },
});
