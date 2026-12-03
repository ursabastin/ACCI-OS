import React, { useMemo } from 'react';
import { Pressable, RefreshControl, ScrollView, StyleSheet, Text, View } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import {
  computePtAttendanceStats,
  computeSemesterSgpa,
  type AppDatabaseSnapshot,
  type AttendanceStatus,
  type DayOfWeek,
} from '@bca/core';
import {
  PrimaryButton,
  ProgressBar,
  SectionTitle,
  StatusBadge,
  SurfaceCard,
  sharedStyles,
} from '../components/Primitives';
import { COLORS, RADIUS, TABULAR_NUMS } from '../theme/tokens';
import { hapticLight, hapticSuccess } from '../utils/haptics';

interface Props {
  db: AppDatabaseSnapshot;
  selectedBatch: string;
  isSyncing: boolean;
  pendingRows: number;
  pendingPhotos: number;
  onRefreshSync: () => void;
  onLogAttendance: (subjectId: string, slotType: 'lecture' | 'practical' | 'pt', status: AttendanceStatus) => void;
  onUndoPtAttendance: () => void;
  onIncrementIks: (delta: number) => void;
  onCapturePhoto: () => void;
  onNavigate: (tab: 'syllabus' | 'cet' | 'labs' | 'notes', sub?: string) => void;
}

const DAY_NAMES: (DayOfWeek | 'Sun')[] = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
const BATCHES = ['B1', 'B2', 'B3', 'B4', 'B5', 'B6'];

export function HomeScreen({
  db,
  selectedBatch,
  isSyncing,
  pendingRows,
  pendingPhotos,
  onRefreshSync,
  onLogAttendance,
  onUndoPtAttendance,
  onIncrementIks,
  onCapturePhoto,
  onNavigate,
}: Props) {
  const sppu = useMemo(
    () => computeSemesterSgpa(db.subjects, db.assessments, db.labAssignments, 'SPPU_80_O'),
    [db.subjects, db.assessments, db.labAssignments],
  );
  const strict = useMemo(
    () => computeSemesterSgpa(db.subjects, db.assessments, db.labAssignments, 'STRICT_90_O'),
    [db.subjects, db.assessments, db.labAssignments],
  );

  const masteredTopics = db.topics.filter(
    (t) => t.status === 'revised' || t.status === 'exam_ready',
  ).length;
  const topicPct = Math.round((masteredTopics / Math.max(1, db.topics.length)) * 100);

  const signedLabs = db.labAssignments.filter((l) => l.signedStatus === 'signed').length;
  const labPct = Math.round((signedLabs / Math.max(1, db.labAssignments.length)) * 100);
  const secondHalfOpen = db.labAssignments.filter(
    (l) => l.halfGroup === 'second_half' && l.signedStatus !== 'signed',
  ).length;

  const ptLogs = db.attendanceLogs.filter(
    (l) => !l.deletedAt && l.subjectId === 'sub-pt' && l.status !== 'cancelled' && l.status !== 'holiday',
  );
  const ptStats = computePtAttendanceStats(
    ptLogs.filter((l) => l.status === 'present').length,
    ptLogs.filter((l) => l.status === 'absent').length,
  );

  const iks = db.portalTrackers[0];
  const iksPct = iks ? Math.round((iks.completedLessons / Math.max(1, iks.totalLessons)) * 100) : 0;

  const today = DAY_NAMES[new Date().getDay()];
  const displayDay: DayOfWeek = today === 'Sun' ? 'Mon' : today;
  const subMap = useMemo(() => new Map(db.subjects.map((s) => [s.id, s])), [db.subjects]);
  const todaySlots = useMemo(
    () =>
      db.timetableSlots
        .filter(
          (s) =>
            !s.deletedAt &&
            s.dayOfWeek === displayDay &&
            (s.batch === 'ALL' || s.batch === selectedBatch),
        )
        .sort((a, b) => a.startTime.localeCompare(b.startTime)),
    [db.timetableSlots, displayDay, selectedBatch],
  );

  const totalSolved = db.mcqQuestions.reduce((s, q) => s + q.timesSeen, 0);

  return (
    <ScrollView
      style={styles.scroll}
      contentContainerStyle={styles.content}
      refreshControl={
        <RefreshControl
          refreshing={isSyncing}
          onRefresh={onRefreshSync}
          tintColor={COLORS.moss}
          colors={[COLORS.moss]}
        />
      }
      showsVerticalScrollIndicator={false}
    >
      {/* Row 1: Strict 2x2 Symmetrical KPI Grid */}
      <View style={styles.kpiGrid}>
        <Pressable
          style={({ pressed }) => [styles.kpiTile, pressed && { opacity: 0.9 }]}
          onPress={() => onNavigate('notes', 'marks')}
        >
          <View style={styles.kpiTop}>
            <Text style={sharedStyles.eyebrow}>Projected SGPA</Text>
            <View style={[styles.iconBox, { backgroundColor: COLORS.ochreBg }]}>
              <Ionicons name="ribbon-outline" size={15} color={COLORS.ochre} />
            </View>
          </View>
          <Text style={sharedStyles.metricLg}>{sppu.sgpa.toFixed(2)}</Text>
          <ProgressBar pct={sppu.overallPct} color={COLORS.ochre} />
          <Text style={styles.kpiSub} numberOfLines={1}>
            Grade {sppu.overallGrade.letter} ({sppu.overallPct}%) • Strict {strict.sgpa.toFixed(2)}
          </Text>
        </Pressable>

        <Pressable
          style={({ pressed }) => [styles.kpiTile, pressed && { opacity: 0.9 }]}
          onPress={() => onNavigate('syllabus')}
        >
          <View style={styles.kpiTop}>
            <Text style={sharedStyles.eyebrow}>Syllabus</Text>
            <View style={[styles.iconBox, { backgroundColor: COLORS.mossBg }]}>
              <Ionicons name="book-outline" size={15} color={COLORS.moss} />
            </View>
          </View>
          <Text style={sharedStyles.metricLg}>
            {masteredTopics} / {db.topics.length}
          </Text>
          <ProgressBar pct={topicPct} color={COLORS.moss} />
          <Text style={styles.kpiSub} numberOfLines={1}>
            {topicPct}% verbatim topics revised
          </Text>
        </Pressable>

        <Pressable
          style={({ pressed }) => [styles.kpiTile, pressed && { opacity: 0.9 }]}
          onPress={() => onNavigate('labs')}
        >
          <View style={styles.kpiTop}>
            <Text style={sharedStyles.eyebrow}>Workbooks</Text>
            <View style={[styles.iconBox, { backgroundColor: COLORS.slateBg }]}>
              <Ionicons name="flask-outline" size={15} color={COLORS.slate} />
            </View>
          </View>
          <Text style={sharedStyles.metricLg}>
            {signedLabs} / {db.labAssignments.length}
          </Text>
          <ProgressBar pct={labPct} color={COLORS.slate} />
          <Text style={styles.kpiSub} numberOfLines={1}>
            {secondHalfOpen} open for 4–5/5
          </Text>
        </Pressable>

        <View style={styles.kpiTile}>
          <View style={styles.kpiTop}>
            <Text style={sharedStyles.eyebrow}>P.E. (Base 15)</Text>
            <View style={[styles.iconBox, { backgroundColor: ptStats.baselineMet ? COLORS.mossBg : COLORS.clayBg }]}>
              <Ionicons
                name="fitness-outline"
                size={15}
                color={ptStats.baselineMet ? COLORS.moss : COLORS.clay}
              />
            </View>
          </View>
          <Text style={sharedStyles.metricLg}>
            {ptStats.attended} / {ptStats.totalBase}
          </Text>
          <ProgressBar
            pct={ptStats.progressToBaselinePct}
            color={ptStats.baselineMet ? COLORS.moss : COLORS.clay}
          />
          <Text style={styles.kpiSub} numberOfLines={1}>
            {ptStats.baselineMet
              ? `Min ${ptStats.minBaseline} qualified!`
              : `Min ${ptStats.minBaseline} • ${ptStats.remainingToBaseline} more needed`}
          </Text>
        </View>
      </View>

      {/* Wednesday Physical Education Card (Base 15 / Baseline 10) */}
      <SurfaceCard style={styles.ptCard}>
        <View style={styles.ptHeader}>
          <View style={[styles.ptIconBox]}>
            <Ionicons name="fitness-outline" size={18} color={COLORS.clay} />
          </View>
          <View style={{ flex: 1 }}>
            <View style={styles.rowInline}>
              <Text style={styles.ptTitle}>Physical Ed (P.E.) — Sem I</Text>
              <StatusBadge
                label={ptStats.baselineMet ? 'Qualified' : `Min ${ptStats.minBaseline}/${ptStats.totalBase}`}
                tone={ptStats.baselineMet ? 'moss' : 'clay'}
              />
            </View>
            <Text style={styles.ptBody}>
              {ptStats.baselineMet
                ? `${ptStats.attended}/${ptStats.totalBase} completed — qualifying baseline of ${ptStats.minBaseline} reached!`
                : `${ptStats.attended}/${ptStats.totalBase} completed • Need ${ptStats.remainingToBaseline} more to hit ${ptStats.minBaseline} baseline (max ${ptStats.absencesLeft} misses left).`}
            </Text>
          </View>
        </View>
        <ProgressBar
          pct={ptStats.progressOfBasePct}
          color={ptStats.baselineMet ? COLORS.moss : COLORS.clay}
        />
        <View style={styles.twoColBtns}>
          <PrimaryButton
            label="+1 Present"
            variant="moss"
            disabled={ptStats.loggedTotal >= ptStats.totalBase}
            icon={<Ionicons name="checkmark-circle-outline" size={16} color="#FFFFFF" />}
            onPress={() => {
              hapticSuccess();
              onLogAttendance('sub-pt', 'pt', 'present');
            }}
            style={{ flex: 1 }}
          />
          <PrimaryButton
            label="Missed"
            variant="outline"
            disabled={ptStats.loggedTotal >= ptStats.totalBase}
            icon={<Ionicons name="close-circle-outline" size={16} color={COLORS.brick} />}
            onPress={() => {
              hapticLight();
              onLogAttendance('sub-pt', 'pt', 'absent');
            }}
            style={{ flex: 0.65 }}
          />
          <PrimaryButton
            label="Undo"
            variant="outline"
            disabled={ptStats.loggedTotal === 0}
            icon={<Ionicons name="arrow-undo-outline" size={15} color={COLORS.inkSecondary} />}
            onPress={() => {
              hapticLight();
              onUndoPtAttendance();
            }}
            style={{ flex: 0.55 }}
          />
        </View>
      </SurfaceCard>

      {/* Anti-Reels Habit + 4-Option Mock Tests Launcher */}
      <SurfaceCard>
        <View style={styles.cetHead}>
          <StatusBadge label="4-Option Questions" tone="clay" />
          <View style={[styles.iconBox, { backgroundColor: COLORS.clayBg }]}>
            <Ionicons name="flash-outline" size={15} color={COLORS.clay} />
          </View>
        </View>
        <Text style={styles.cardHeadline}>50 Semester I Mock Tests & Quick Sprint</Text>
        <Text style={styles.cardDesc}>
          Solved {totalSolved} of {db.mcqQuestions.length} offline 4-option questions across{' '}
          {db.mcqBanks.length} curated Semester I mock tests.
        </Text>
        <View style={styles.twoColBtns}>
          <PrimaryButton
            label="Quick Sprint"
            variant="moss"
            icon={<Ionicons name="play-outline" size={15} color="#FFFFFF" />}
            onPress={() => onNavigate('cet', 'sprint')}
            style={{ flex: 1.1 }}
          />
          <PrimaryButton
            label={`${db.mcqBanks.length} Mocks`}
            variant="outline"
            icon={<Ionicons name="checkbox-outline" size={15} color={COLORS.ink} />}
            onPress={() => onNavigate('cet', 'exam')}
            style={{ flex: 0.9 }}
          />
        </View>
      </SurfaceCard>

      {/* Today's Schedule */}
      <SurfaceCard>
        <SectionTitle
          title={`${displayDay} Schedule — Batch ${selectedBatch}`}
          subtitle="Classroom CS 07 • Tap P / A to log attendance"
          right={<StatusBadge label={`${todaySlots.length} slots`} tone="neutral" />}
        />
        <View style={styles.slotList}>
          {todaySlots.map((slot) => {
            const sub = subMap.get(slot.subjectId);
            return (
              <View key={slot.id} style={styles.slotRow}>
                <Text style={styles.slotTime}>
                  {slot.startTime}
                  {'\n'}
                  {slot.endTime}
                </Text>
                <View style={{ flex: 1 }}>
                  <Text style={styles.slotTitle} numberOfLines={1}>
                    {sub?.shortName ?? slot.subjectId}
                  </Text>
                  <Text style={styles.slotVenue} numberOfLines={1}>
                    {slot.venue} • {slot.slotType}
                  </Text>
                </View>
                <View style={styles.attPair}>
                  <Pressable
                    onPress={() => {
                      hapticSuccess();
                      onLogAttendance(slot.subjectId, slot.slotType, 'present');
                    }}
                    style={[styles.attBtn, { backgroundColor: COLORS.mossBg, borderColor: COLORS.mossBorder }]}
                  >
                    <Text style={[styles.attBtnText, { color: COLORS.moss }]}>P</Text>
                  </Pressable>
                  <Pressable
                    onPress={() => {
                      hapticLight();
                      onLogAttendance(slot.subjectId, slot.slotType, 'absent');
                    }}
                    style={[styles.attBtn, { backgroundColor: COLORS.brickBg, borderColor: COLORS.brickBorder }]}
                  >
                    <Text style={[styles.attBtnText, { color: COLORS.brick }]}>A</Text>
                  </Pressable>
                </View>
              </View>
            );
          })}
        </View>
      </SurfaceCard>

      {/* IKS Bharatvidya-BORI Portal Tracker */}
      {iks && (
        <SurfaceCard>
          <View style={styles.iksTop}>
            <Text style={[sharedStyles.eyebrow, { color: COLORS.ochre }]}>
              IKS Bharatvidya–BORI Portal
            </Text>
            <Text style={styles.iksCount}>
              {iks.completedLessons} / {iks.totalLessons}
            </Text>
          </View>
          <View style={{ marginTop: 10 }}>
            <ProgressBar pct={iksPct} color={COLORS.ochre} />
          </View>
          <View style={styles.iksBottom}>
            <Text style={styles.kpiSub}>
              {iks.totalLessons - iks.completedLessons} lessons remaining
            </Text>
            <View style={styles.iksBtns}>
              <Pressable
                onPress={() => {
                  hapticLight();
                  onIncrementIks(1);
                }}
                style={styles.smallBtn}
              >
                <Text style={styles.smallBtnText}>+1 Lesson</Text>
              </Pressable>
              <Pressable
                onPress={() => {
                  hapticSuccess();
                  onIncrementIks(5);
                }}
                style={[styles.smallBtn, { backgroundColor: COLORS.ochreBg, borderColor: COLORS.ochreBorder }]}
              >
                <Text style={[styles.smallBtnText, { color: COLORS.ochre }]}>+5</Text>
              </Pressable>
            </View>
          </View>
        </SurfaceCard>
      )}

      {/* Offline Quick Photo Capture & Sync Queue Footer */}
      <SurfaceCard style={styles.captureCard}>
        <View style={styles.captureLeft}>
          <View style={[styles.iconBox, { backgroundColor: COLORS.slateBg }]}>
            <Ionicons name="camera-outline" size={16} color={COLORS.slate} />
          </View>
          <View style={{ flex: 1 }}>
            <Text style={styles.slotTitle}>Offline Whiteboard & Workbook Capture</Text>
            <Text style={styles.slotVenue}>
              {pendingRows} edits • {pendingPhotos} photos queued for sync
            </Text>
          </View>
        </View>
        <PrimaryButton
          label="Snap"
          variant="slate"
          onPress={onCapturePhoto}
          style={{ minHeight: 38, paddingHorizontal: 14, paddingVertical: 6 }}
        />
      </SurfaceCard>
    </ScrollView>
  );
}

export const HOME_BATCHES = BATCHES;

const styles = StyleSheet.create({
  scroll: { flex: 1 },
  content: { padding: 16, gap: 14, paddingBottom: 32 },
  kpiGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 12,
  },
  kpiTile: {
    width: '48%',
    flexGrow: 1,
    backgroundColor: COLORS.surface,
    borderRadius: RADIUS.lg,
    borderWidth: 1,
    borderColor: COLORS.border,
    padding: 14,
    gap: 8,
  },
  kpiTop: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  iconBox: {
    width: 28,
    height: 28,
    borderRadius: 8,
    alignItems: 'center',
    justifyContent: 'center',
  },
  kpiSub: {
    fontSize: 11,
    color: COLORS.inkMuted,
    ...TABULAR_NUMS,
  },
  ptCard: {
    borderColor: COLORS.clayBorder,
    backgroundColor: '#FCF6F3',
    gap: 12,
  },
  ptHeader: {
    flexDirection: 'row',
    gap: 12,
    alignItems: 'flex-start',
  },
  ptIconBox: {
    width: 36,
    height: 36,
    borderRadius: 10,
    backgroundColor: COLORS.clayBg,
    alignItems: 'center',
    justifyContent: 'center',
  },
  rowInline: {
    flexDirection: 'row',
    alignItems: 'center',
    flexWrap: 'wrap',
    gap: 8,
  },
  ptTitle: {
    fontSize: 14,
    fontWeight: '700',
    color: COLORS.ink,
  },
  ptBody: {
    marginTop: 3,
    fontSize: 12,
    lineHeight: 17,
    color: COLORS.inkSecondary,
  },
  twoColBtns: {
    flexDirection: 'row',
    gap: 10,
  },
  cetHead: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginBottom: 8,
  },
  cardHeadline: {
    fontSize: 16,
    fontWeight: '700',
    color: COLORS.ink,
  },
  cardDesc: {
    marginTop: 4,
    marginBottom: 14,
    fontSize: 13,
    lineHeight: 19,
    color: COLORS.inkSecondary,
  },
  slotList: {
    marginTop: 12,
    gap: 8,
  },
  slotRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 10,
    padding: 10,
    borderRadius: RADIUS.md,
    borderWidth: 1,
    borderColor: COLORS.borderMuted,
    backgroundColor: COLORS.subtleSurface,
  },
  slotTime: {
    width: 48,
    fontSize: 11,
    fontWeight: '600',
    color: COLORS.inkMuted,
    ...TABULAR_NUMS,
  },
  slotTitle: {
    fontSize: 13,
    fontWeight: '700',
    color: COLORS.ink,
  },
  slotVenue: {
    marginTop: 2,
    fontSize: 11,
    color: COLORS.inkMuted,
  },
  attPair: {
    flexDirection: 'row',
    gap: 6,
  },
  attBtn: {
    width: 34,
    height: 34,
    borderRadius: 8,
    borderWidth: 1,
    alignItems: 'center',
    justifyContent: 'center',
  },
  attBtnText: {
    fontSize: 12,
    fontWeight: '700',
  },
  iksTop: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  iksCount: {
    fontSize: 14,
    fontWeight: '700',
    color: COLORS.ink,
    ...TABULAR_NUMS,
  },
  iksBottom: {
    marginTop: 12,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  iksBtns: {
    flexDirection: 'row',
    gap: 8,
  },
  smallBtn: {
    paddingHorizontal: 12,
    paddingVertical: 7,
    borderRadius: RADIUS.sm,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.subtleSurface,
  },
  smallBtnText: {
    fontSize: 12,
    fontWeight: '700',
    color: COLORS.ink,
  },
  captureCard: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: 12,
  },
  captureLeft: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    gap: 10,
  },
});
