import React, { useMemo, useState } from 'react';
import {
  FlatList,
  Image,
  Modal,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  View,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import {
  computeWorkbookScaledScore,
  getVisualById,
  type AppDatabaseSnapshot,
  type LabAssignment,
  type LabSignedStatus,
  type VisualAssetMeta,
} from '@bca/core';
import {
  PrimaryButton,
  ProgressBar,
  StatusBadge,
  SurfaceCard,
  sharedStyles,
} from '../components/Primitives';
import { VisualZoomModal } from '../components/VisualZoomModal';
import { COLORS, RADIUS, TABULAR_NUMS } from '../theme/tokens';
import { hapticLight, hapticSuccess } from '../utils/haptics';

interface Props {
  db: AppDatabaseSnapshot;
  onUpdateLab: (labId: string, marksScored: number | null, signedStatus?: LabSignedStatus) => void;
  onCaptureLabPhoto: (labId: string) => void;
}

export function LabsScreen({ db, onUpdateLab, onCaptureLabPhoto }: Props) {
  const labSubjects = useMemo(
    () =>
      db.subjects.filter((s) =>
        db.labAssignments.some((l) => !l.deletedAt && l.subjectId === s.id),
      ),
    [db.subjects, db.labAssignments],
  );
  const [selectedSubId, setSelectedSubId] = useState(labSubjects[0]?.id ?? 'sub-c');
  const [vivaLab, setVivaLab] = useState<LabAssignment | null>(null);
  const [revealed, setRevealed] = useState<Record<number, boolean>>({});
  const [labVisualDeck, setLabVisualDeck] = useState<{
    visuals: VisualAssetMeta[];
    index: number;
  } | null>(null);

  const activeSubject = labSubjects.find((s) => s.id === selectedSubId) ?? labSubjects[0];
  const assignments = useMemo(
    () =>
      db.labAssignments
        .filter((l) => !l.deletedAt && l.subjectId === (activeSubject?.id ?? selectedSubId))
        .sort((a, b) => a.assignmentNo - b.assignmentNo),
    [db.labAssignments, activeSubject, selectedSubId],
  );

  const scaled = useMemo(
    () => computeWorkbookScaledScore(assignments, 10),
    [assignments],
  );
  const scaledPct = Math.round((scaled.scaled / 10) * 100);

  const openViva = (lab: LabAssignment) => {
    hapticLight();
    setRevealed({});
    setVivaLab(lab);
  };

  return (
    <View style={styles.root}>
      {/* Horizontal Lab Subject Switcher */}
      <View style={styles.railWrap}>
        <ScrollView
          horizontal
          showsHorizontalScrollIndicator={false}
          contentContainerStyle={styles.railContent}
        >
          {labSubjects.map((sub) => {
            const active = sub.id === selectedSubId;
            const count = db.labAssignments.filter((l) => l.subjectId === sub.id).length;
            return (
              <Pressable
                key={sub.id}
                onPress={() => {
                  hapticLight();
                  setSelectedSubId(sub.id);
                }}
                style={[styles.chip, active && styles.chipActive]}
              >
                <Text style={[styles.chipText, active && styles.chipTextActive]}>
                  {sub.shortName} ({count})
                </Text>
              </Pressable>
            );
          })}
        </ScrollView>
      </View>

      {/* Symmetrical 2-Column Workbook KPI Strip */}
      <View style={styles.summaryRow}>
        <SurfaceCard style={styles.summaryTile}>
          <Text style={sharedStyles.eyebrow}>Scaled Score</Text>
          <Text style={sharedStyles.metricLg}>{scaled.scaled} / 10</Text>
          <ProgressBar pct={scaledPct} color={COLORS.moss} />
          <Text style={styles.summaryMeta}>
            Raw {scaled.rawSum}/{scaled.rawMax} ({scaled.gradedCount}/{assignments.length} graded)
          </Text>
        </SurfaceCard>
        <SurfaceCard style={styles.summaryTile}>
          <Text style={sharedStyles.eyebrow}>2nd Half Goal</Text>
          <Text style={[sharedStyles.metricLg, { color: COLORS.clay }]}>4.5 / 5</Text>
          <ProgressBar pct={90} color={COLORS.clay} />
          <Text style={styles.summaryMeta}>Review 2-Min Viva before signing</Text>
        </SurfaceCard>
      </View>

      {/* Virtualized Workbook Completion Sheet */}
      <FlatList
        data={assignments}
        keyExtractor={(item) => item.id}
        contentContainerStyle={styles.listContent}
        showsVerticalScrollIndicator={false}
        renderItem={({ item }) => {
          const photos = db.attachments.filter(
            (a) => !a.deletedAt && a.ownerType === 'lab_assignment' && a.ownerId === item.id,
          );
          const signed = item.signedStatus === 'signed';
          return (
            <SurfaceCard style={styles.labCard}>
              <View style={styles.labTop}>
                <View style={styles.labNoBox}>
                  <Text style={styles.labNo}>#{String(item.assignmentNo).padStart(2, '0')}</Text>
                </View>
                <View style={{ flex: 1 }}>
                  <Text style={styles.labTitle}>{item.title}</Text>
                  <View style={styles.badgeRow}>
                    <StatusBadge
                      label={item.halfGroup === 'first_half' ? '1st Half' : '2nd Half'}
                      tone={item.halfGroup === 'second_half' ? 'clay' : 'neutral'}
                    />
                    <StatusBadge
                      label={signed ? 'Signed' : item.signedStatus.replace('_', ' ')}
                      tone={signed ? 'moss' : 'ochre'}
                    />
                    {photos.length > 0 && (
                      <StatusBadge label={`${photos.length} photo`} tone="slate" />
                    )}
                  </View>
                </View>
              </View>

              {/* Inline 0-5 Score Selector */}
              <View style={styles.scoreRow}>
                {[0, 1, 2, 3, 4, 5].map((mark) => {
                  const chosen = item.marksScored === mark;
                  return (
                    <Pressable
                      key={mark}
                      onPress={() => {
                        hapticSuccess();
                        onUpdateLab(item.id, mark, 'signed');
                      }}
                      style={[styles.scoreBtn, chosen && styles.scoreBtnActive]}
                    >
                      <Text style={[styles.scoreText, chosen && styles.scoreTextActive]}>
                        {mark}
                      </Text>
                    </Pressable>
                  );
                })}
              </View>

              {/* Action Bar: Diagrams + Viva Shield + Offline Photo Proof */}
              <View style={styles.actionRow}>
                {item.visualIds && item.visualIds.length > 0 && (
                  <Pressable
                    onPress={() => {
                      hapticLight();
                      const resolved = (item.visualIds ?? [])
                        .map((id) => getVisualById(id))
                        .filter((v): v is VisualAssetMeta => Boolean(v));
                      if (resolved.length > 0) {
                        setLabVisualDeck({ visuals: resolved, index: 0 });
                      }
                    }}
                    style={[styles.actionBtn, { borderColor: COLORS.clayBorder, backgroundColor: COLORS.clayBg }]}
                  >
                    <Ionicons name="images-outline" size={16} color={COLORS.clay} />
                    <Text style={[styles.actionText, { color: COLORS.clay }]}>
                      Diagrams ({item.visualIds.length})
                    </Text>
                  </Pressable>
                )}
                <Pressable
                  onPress={() => openViva(item)}
                  style={[styles.actionBtn, { borderColor: COLORS.mossBorder, backgroundColor: COLORS.mossBg }]}
                >
                  <Ionicons name="help-circle-outline" size={16} color={COLORS.moss} />
                  <Text style={[styles.actionText, { color: COLORS.moss }]}>
                    Viva ({item.vivaQa.length})
                  </Text>
                </Pressable>
                <Pressable
                  onPress={() => {
                    hapticLight();
                    onCaptureLabPhoto(item.id);
                  }}
                  style={styles.actionBtn}
                >
                  <Ionicons name="camera-outline" size={16} color={COLORS.inkSecondary} />
                  <Text style={styles.actionText}>Photo</Text>
                </Pressable>
              </View>

              {photos.length > 0 && (
                <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.thumbRow}>
                  {photos.map((p) =>
                    p.localPath ? (
                      <Image key={p.id} source={{ uri: p.localPath }} style={styles.thumb} />
                    ) : null,
                  )}
                </ScrollView>
              )}
            </SurfaceCard>
          );
        }}
      />

      {/* Native Modal Bottom Sheet: 2-Minute Pre-Signing Viva Shield */}
      <Modal
        visible={Boolean(vivaLab)}
        animationType="slide"
        transparent
        onRequestClose={() => setVivaLab(null)}
      >
        <View style={styles.backdrop}>
          <View style={styles.sheet}>
            <View style={styles.handle} />
            <View style={styles.sheetHead}>
              <View style={{ flex: 1 }}>
                <Text style={sharedStyles.eyebrow}>2-Minute Pre-Signing Viva Shield</Text>
                <Text style={styles.sheetTitle}>
                  Assignment #{vivaLab?.assignmentNo}: {vivaLab?.title}
                </Text>
              </View>
              <Pressable onPress={() => setVivaLab(null)} style={styles.closeBtn}>
                <Ionicons name="close" size={20} color={COLORS.ink} />
              </Pressable>
            </View>

            <ScrollView contentContainerStyle={styles.vivaList}>
              {vivaLab?.vivaQa.map((qa, idx) => {
                const open = Boolean(revealed[idx]);
                return (
                  <Pressable
                    key={idx}
                    onPress={() => {
                      hapticLight();
                      setRevealed((p) => ({ ...p, [idx]: !p[idx] }));
                    }}
                    style={styles.qaCard}
                  >
                    <View style={styles.qaTop}>
                      <Text style={styles.qaQuestion}>
                        Q{idx + 1}. {qa.q}
                      </Text>
                      <StatusBadge label={open ? 'Hide' : 'Show'} tone={open ? 'moss' : 'neutral'} />
                    </View>
                    {open && <Text style={styles.qaAnswer}>{qa.a}</Text>}
                  </Pressable>
                );
              })}
            </ScrollView>

            <View style={styles.sheetFooter}>
              <PrimaryButton
                label="Reveal All"
                variant="outline"
                onPress={() => {
                  const next: Record<number, boolean> = {};
                  vivaLab?.vivaQa.forEach((_, i) => {
                    next[i] = true;
                  });
                  setRevealed(next);
                }}
                style={{ flex: 0.8 }}
              />
              <PrimaryButton
                label="Ready to Sign"
                variant="moss"
                onPress={() => setVivaLab(null)}
                style={{ flex: 1.2 }}
              />
            </View>
          </View>
        </View>
      </Modal>

      <VisualZoomModal
        visuals={labVisualDeck?.visuals ?? []}
        activeIndex={labVisualDeck ? labVisualDeck.index : null}
        onChangeIndex={(index) =>
          setLabVisualDeck((prev) => (prev ? { ...prev, index } : null))
        }
        onClose={() => setLabVisualDeck(null)}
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
  chip: {
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: RADIUS.pill,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.surface,
  },
  chipActive: { backgroundColor: COLORS.moss, borderColor: COLORS.moss },
  chipText: { fontSize: 12, fontWeight: '700', color: COLORS.inkSecondary },
  chipTextActive: { color: '#FFFFFF' },
  summaryRow: { flexDirection: 'row', gap: 12, paddingHorizontal: 16, paddingTop: 12, paddingBottom: 6 },
  summaryTile: { flex: 1, padding: 14, gap: 6 },
  summaryMeta: { fontSize: 11, color: COLORS.inkMuted, ...TABULAR_NUMS },
  listContent: { padding: 16, paddingTop: 8, gap: 12, paddingBottom: 32 },
  labCard: { gap: 12 },
  labTop: { flexDirection: 'row', gap: 10, alignItems: 'flex-start' },
  labNoBox: {
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: RADIUS.sm,
    backgroundColor: COLORS.rail,
  },
  labNo: { fontSize: 12, fontWeight: '700', color: COLORS.inkSecondary, ...TABULAR_NUMS },
  labTitle: { fontSize: 14, fontWeight: '700', lineHeight: 20, color: COLORS.ink },
  badgeRow: { flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginTop: 6 },
  scoreRow: { flexDirection: 'row', gap: 6 },
  scoreBtn: {
    flex: 1,
    height: 38,
    borderRadius: RADIUS.sm,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.subtleSurface,
    alignItems: 'center',
    justifyContent: 'center',
  },
  scoreBtnActive: { backgroundColor: COLORS.moss, borderColor: COLORS.moss },
  scoreText: { fontSize: 13, fontWeight: '700', color: COLORS.inkSecondary, ...TABULAR_NUMS },
  scoreTextActive: { color: '#FFFFFF' },
  actionRow: { flexDirection: 'row', gap: 8 },
  actionBtn: {
    flex: 1,
    minHeight: 40,
    borderRadius: RADIUS.sm,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.subtleSurface,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 6,
  },
  actionText: { fontSize: 12, fontWeight: '700', color: COLORS.inkSecondary },
  thumbRow: { gap: 8, paddingTop: 4 },
  thumb: { width: 64, height: 64, borderRadius: RADIUS.sm, borderWidth: 1, borderColor: COLORS.border },
  backdrop: {
    flex: 1,
    backgroundColor: 'rgba(28, 25, 23, 0.45)',
    justifyContent: 'flex-end',
  },
  sheet: {
    backgroundColor: COLORS.surface,
    borderTopLeftRadius: RADIUS.xl,
    borderTopRightRadius: RADIUS.xl,
    padding: 20,
    maxHeight: '84%',
    gap: 14,
  },
  handle: { alignSelf: 'center', width: 40, height: 4, borderRadius: 2, backgroundColor: COLORS.border },
  sheetHead: { flexDirection: 'row', alignItems: 'flex-start', gap: 10 },
  sheetTitle: { marginTop: 4, fontSize: 16, fontWeight: '700', color: COLORS.ink },
  closeBtn: {
    width: 36,
    height: 36,
    borderRadius: RADIUS.sm,
    borderWidth: 1,
    borderColor: COLORS.border,
    alignItems: 'center',
    justifyContent: 'center',
  },
  vivaList: { gap: 10, paddingBottom: 16 },
  qaCard: {
    borderRadius: RADIUS.md,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.subtleSurface,
    padding: 12,
    gap: 8,
  },
  qaTop: { flexDirection: 'row', alignItems: 'flex-start', justifyContent: 'space-between', gap: 8 },
  qaQuestion: { flex: 1, fontSize: 13, fontWeight: '700', lineHeight: 19, color: COLORS.ink },
  qaAnswer: { fontSize: 13, lineHeight: 19, color: COLORS.inkSecondary },
  sheetFooter: { flexDirection: 'row', gap: 10 },
});
