import React, { useMemo, useState } from 'react';
import { FlatList, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import type { AppDatabaseSnapshot, SyllabusTopic, TopicMasteryStatus } from '@bca/core';
import { ProgressBar, StatusBadge, SurfaceCard, sharedStyles, type BadgeTone } from '../components/Primitives';
import { COLORS, RADIUS, TABULAR_NUMS } from '../theme/tokens';
import { hapticLight } from '../utils/haptics';

interface Props {
  db: AppDatabaseSnapshot;
  onCycleTopic: (topicId: string) => void;
}

const STATUS_META: Record<TopicMasteryStatus, { label: string; tone: BadgeTone }> = {
  not_started: { label: 'Not Started', tone: 'neutral' },
  learning: { label: 'Learning', tone: 'ochre' },
  revised: { label: 'Revised', tone: 'slate' },
  exam_ready: { label: 'Exam Ready', tone: 'moss' },
};

type ListItem =
  | { kind: 'unit'; id: string; title: string; hours: number; unitNumber: number }
  | { kind: 'topic'; id: string; topic: SyllabusTopic };

export function SyllabusScreen({ db, onCycleTopic }: Props) {
  const [selectedSubId, setSelectedSubId] = useState(db.subjects[0]?.id ?? 'sub-c');
  const [query, setQuery] = useState('');

  const subject = db.subjects.find((s) => s.id === selectedSubId) ?? db.subjects[0];
  const subTopics = useMemo(
    () => db.topics.filter((t) => !t.deletedAt && t.subjectId === selectedSubId),
    [db.topics, selectedSubId],
  );
  const doneCount = subTopics.filter(
    (t) => t.status === 'revised' || t.status === 'exam_ready',
  ).length;
  const pct = Math.round((doneCount / Math.max(1, subTopics.length)) * 100);

  const flatRows = useMemo<ListItem[]>(() => {
    const units = db.units
      .filter((u) => !u.deletedAt && u.subjectId === selectedSubId)
      .sort((a, b) => a.unitNumber - b.unitNumber);
    const q = query.trim().toLowerCase();
    const out: ListItem[] = [];
    for (const u of units) {
      const topics = subTopics
        .filter(
          (t) =>
            t.unitId === u.id &&
            (!q || t.verbatimText.toLowerCase().includes(q) || t.topicCode.toLowerCase().includes(q)),
        )
        .sort((a, b) => a.topicCode.localeCompare(b.topicCode, undefined, { numeric: true }));
      if (topics.length === 0) continue;
      out.push({
        kind: 'unit',
        id: u.id,
        title: u.title,
        hours: u.allocatedHours,
        unitNumber: u.unitNumber,
      });
      for (const t of topics) {
        out.push({ kind: 'topic', id: t.id, topic: t });
      }
    }
    return out;
  }, [db.units, selectedSubId, subTopics, query]);

  return (
    <View style={styles.root}>
      {/* Horizontal Subject Rail */}
      <View style={styles.railWrap}>
        <ScrollView
          horizontal
          showsHorizontalScrollIndicator={false}
          contentContainerStyle={styles.railContent}
        >
          {db.subjects.map((sub) => {
            const active = sub.id === selectedSubId;
            const total = db.topics.filter((t) => t.subjectId === sub.id).length;
            const mastered = db.topics.filter(
              (t) => t.subjectId === sub.id && (t.status === 'revised' || t.status === 'exam_ready'),
            ).length;
            return (
              <Pressable
                key={sub.id}
                onPress={() => {
                  hapticLight();
                  setSelectedSubId(sub.id);
                }}
                style={[styles.subChip, active && styles.subChipActive]}
              >
                <Text style={[styles.subChipText, active && styles.subChipTextActive]}>
                  {sub.shortName}
                </Text>
                <Text style={[styles.subChipMeta, active && styles.subChipMetaActive]}>
                  {mastered}/{total}
                </Text>
              </Pressable>
            );
          })}
        </ScrollView>
      </View>

      {/* Subject Summary + Filter */}
      {subject && (
        <View style={styles.headerWrap}>
          <SurfaceCard style={{ padding: 14, gap: 10 }}>
            <View style={styles.subjectTop}>
              <View style={{ flex: 1 }}>
                <View style={styles.codeRow}>
                  <StatusBadge label={subject.courseCode} tone="moss" />
                  <StatusBadge label={subject.category} tone="neutral" />
                  <Text style={styles.creditText}>
                    {subject.creditsTheory} Th
                    {subject.creditsPractical ? ` + ${subject.creditsPractical} Pr` : ''} Cr
                  </Text>
                </View>
                <Text style={styles.subjectTitle}>{subject.title}</Text>
                <Text style={styles.facultyText}>
                  {subject.teacherName} • {subject.classroom}
                </Text>
              </View>
              <Text style={styles.pctLabel}>{pct}%</Text>
            </View>
            <ProgressBar pct={pct} color={COLORS.moss} />
            <View style={styles.searchWrap}>
              <Ionicons name="search-outline" size={15} color={COLORS.inkMuted} />
              <TextInput
                value={query}
                onChangeText={setQuery}
                placeholder="Filter verbatim topics..."
                placeholderTextColor={COLORS.inkSubtle}
                style={styles.searchInput}
              />
            </View>
          </SurfaceCard>
        </View>
      )}

      {/* Virtualized Units & Topics List */}
      <FlatList
        data={flatRows}
        keyExtractor={(item) => item.id}
        contentContainerStyle={styles.listContent}
        showsVerticalScrollIndicator={false}
        renderItem={({ item }) => {
          if (item.kind === 'unit') {
            return (
              <View style={styles.unitHeader}>
                <Text style={sharedStyles.eyebrow}>
                  Unit {item.unitNumber} • {item.title}
                </Text>
                <Text style={styles.unitHrs}>{item.hours} hrs</Text>
              </View>
            );
          }
          const meta = STATUS_META[item.topic.status];
          const isDone = item.topic.status === 'exam_ready';
          return (
            <Pressable
              onPress={() => {
                hapticLight();
                onCycleTopic(item.topic.id);
              }}
              style={({ pressed }) => [styles.topicCard, pressed && { opacity: 0.88 }]}
            >
              <Ionicons
                name={isDone ? 'checkmark-circle' : 'ellipse-outline'}
                size={20}
                color={isDone ? COLORS.moss : COLORS.inkSubtle}
                style={{ marginTop: 1 }}
              />
              <View style={{ flex: 1 }}>
                <Text style={styles.topicTitle}>
                  <Text style={styles.topicCode}>{item.topic.topicCode} </Text>
                  {item.topic.verbatimText}
                </Text>
              </View>
              <StatusBadge label={meta.label} tone={meta.tone} />
            </Pressable>
          );
        }}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1 },
  railWrap: {
    flexShrink: 0,
    height: 56,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.border,
    backgroundColor: COLORS.subtleSurface,
    justifyContent: 'center',
  },
  railContent: { paddingHorizontal: 16, alignItems: 'center', gap: 8 },
  subChip: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: RADIUS.pill,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.surface,
  },
  subChipActive: {
    backgroundColor: COLORS.moss,
    borderColor: COLORS.moss,
  },
  subChipText: {
    fontSize: 12,
    fontWeight: '700',
    color: COLORS.inkSecondary,
  },
  subChipTextActive: {
    color: '#FFFFFF',
  },
  subChipMeta: {
    fontSize: 11,
    color: COLORS.inkMuted,
    ...TABULAR_NUMS,
  },
  subChipMetaActive: {
    color: '#D5E5D9',
  },
  headerWrap: {
    paddingHorizontal: 16,
    paddingTop: 12,
    paddingBottom: 6,
  },
  subjectTop: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    justifyContent: 'space-between',
    gap: 10,
  },
  codeRow: {
    flexDirection: 'row',
    alignItems: 'center',
    flexWrap: 'wrap',
    gap: 6,
    marginBottom: 6,
  },
  creditText: {
    fontSize: 11,
    color: COLORS.inkMuted,
    ...TABULAR_NUMS,
  },
  subjectTitle: {
    fontSize: 15,
    fontWeight: '700',
    color: COLORS.ink,
  },
  facultyText: {
    marginTop: 2,
    fontSize: 12,
    color: COLORS.inkMuted,
  },
  pctLabel: {
    fontSize: 18,
    fontWeight: '700',
    color: COLORS.moss,
    ...TABULAR_NUMS,
  },
  searchWrap: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    borderWidth: 1,
    borderColor: COLORS.border,
    borderRadius: RADIUS.sm,
    backgroundColor: COLORS.subtleSurface,
    paddingHorizontal: 10,
    height: 38,
  },
  searchInput: {
    flex: 1,
    fontSize: 13,
    color: COLORS.ink,
    paddingVertical: 0,
  },
  listContent: {
    paddingHorizontal: 16,
    paddingTop: 8,
    paddingBottom: 32,
    gap: 8,
  },
  unitHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginTop: 10,
    marginBottom: 4,
    paddingHorizontal: 2,
  },
  unitHrs: {
    fontSize: 11,
    fontWeight: '600',
    color: COLORS.inkSubtle,
    ...TABULAR_NUMS,
  },
  topicCard: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 10,
    backgroundColor: COLORS.surface,
    borderRadius: RADIUS.md,
    borderWidth: 1,
    borderColor: COLORS.border,
    paddingHorizontal: 12,
    paddingVertical: 12,
    minHeight: 52,
  },
  topicCode: {
    fontWeight: '700',
    color: COLORS.inkMuted,
    ...TABULAR_NUMS,
  },
  topicTitle: {
    fontSize: 13,
    lineHeight: 18,
    color: COLORS.inkBody,
  },
});
