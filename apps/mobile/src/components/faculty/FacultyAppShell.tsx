import React, { useMemo, useState } from 'react';
import {
  Image,
  Pressable,
  RefreshControl,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { StatusBar } from 'expo-status-bar';
import { Ionicons } from '@expo/vector-icons';
import {
  WORKBOOK_ERRATA,
  type AppDatabaseSnapshot,
  type ClassNotice,
  type CloudAuthUser,
  type NoticeCategory,
  type RoleGrant,
  type TelemetrySummary,
} from '@bca/core';
import { RADIUS, TABULAR_NUMS } from '../../theme/tokens';
import { hapticLight, hapticSuccess } from '../../utils/haptics';

type FacultyTab = 'pulse' | 'students' | 'labs' | 'notices' | 'more';

const FACULTY_COLORS = {
  ivory: '#F8F7F4',
  surface: '#FFFFFF',
  slate: '#1E3A4C',
  slateSoft: '#EDF3F7',
  brass: '#9A6B16',
  brassSoft: '#FBF4E4',
  moss: '#2D4F38',
  clay: '#9A3412',
  claySoft: '#FAEDE7',
  ink: '#1C1917',
  inkMuted: '#78716C',
  border: '#E5E0D5',
};

const TABS: Array<{
  id: FacultyTab;
  label: string;
  icon: keyof typeof Ionicons.glyphMap;
}> = [
  { id: 'pulse', label: 'Pulse', icon: 'pulse-outline' },
  { id: 'students', label: 'Students', icon: 'people-outline' },
  { id: 'labs', label: 'Labs', icon: 'flask-outline' },
  { id: 'notices', label: 'Notices', icon: 'megaphone-outline' },
  { id: 'more', label: 'More', icon: 'school-outline' },
];

const BATCHES = ['ALL', 'B1', 'B2', 'B3', 'B4', 'B5', 'B6'] as const;

interface Props {
  db: AppDatabaseSnapshot;
  authUser: CloudAuthUser;
  roleGrant: RoleGrant | null;
  isOnline: boolean;
  isAdminPreview: boolean;
  studentCohort: TelemetrySummary[];
  facultyLoading: boolean;
  classNotices: ClassNotice[];
  onRefresh: () => void;
  onPublishNotice: (input: {
    title: string;
    body: string;
    category: NoticeCategory;
    targetBatch: 'ALL' | 'B1' | 'B2' | 'B3' | 'B4' | 'B5' | 'B6';
    subjectId: string;
    dueDateIso?: string;
    pinned?: boolean;
  }) => Promise<ClassNotice | null>;
  onDeleteNotice: (id: string) => Promise<void>;
  onTrackFacultyAction: (
    eventType: 'teacher_batch_filtered' | 'teacher_student_viewed' | 'teacher_visual_projected',
    targetId: string,
    detail: string,
    opts?: { batch?: string; subjectId?: string },
  ) => void;
  onExitFacultyPreview?: () => void;
  onSignOut: () => Promise<void>;
}

export function FacultyAppShell({
  db,
  authUser,
  roleGrant,
  isOnline,
  isAdminPreview,
  studentCohort,
  facultyLoading,
  classNotices,
  onRefresh,
  onPublishNotice,
  onDeleteNotice,
  onTrackFacultyAction,
  onExitFacultyPreview,
  onSignOut,
}: Props) {
  const insets = useSafeAreaInsets();
  const [tab, setTab] = useState<FacultyTab>('pulse');
  const [batchFilter, setBatchFilter] = useState<(typeof BATCHES)[number]>('ALL');
  const [search, setSearch] = useState('');
  const [selectedStudent, setSelectedStudent] = useState<TelemetrySummary | null>(null);
  const [noticeTitle, setNoticeTitle] = useState('');
  const [noticeBody, setNoticeBody] = useState('');
  const [noticeBatch, setNoticeBatch] = useState<(typeof BATCHES)[number]>('ALL');
  const [noticeCat, setNoticeCat] = useState<NoticeCategory>('viva');
  const [savingNotice, setSavingNotice] = useState(false);

  const avgSgpa = useMemo(() => {
    if (studentCohort.length === 0) return 0;
    return Number(
      (studentCohort.reduce((a, s) => a + s.projectedSgpa, 0) / studentCohort.length).toFixed(2),
    );
  }, [studentCohort]);

  const peAtRiskCount = studentCohort.filter((s) => s.ptAtRisk || s.ptAttended < 6).length;

  const filteredStudents = useMemo(() => {
    const q = search.trim().toLowerCase();
    return studentCohort.filter((s) => {
      if (batchFilter !== 'ALL' && s.batch !== batchFilter) return false;
      if (q && !s.displayName.toLowerCase().includes(q) && !s.email.toLowerCase().includes(q)) {
        return false;
      }
      return true;
    });
  }, [batchFilter, search, studentCohort]);

  const handlePublish = async () => {
    if (noticeTitle.trim().length < 2 || noticeBody.trim().length < 2) return;
    setSavingNotice(true);
    try {
      const res = await onPublishNotice({
        title: noticeTitle.trim(),
        body: noticeBody.trim(),
        category: noticeCat,
        targetBatch: noticeBatch,
        subjectId: 'ALL',
        pinned: true,
      });
      if (res) {
        hapticSuccess();
        setNoticeTitle('');
        setNoticeBody('');
      }
    } finally {
      setSavingNotice(false);
    }
  };

  return (
    <View style={[styles.root, { paddingTop: insets.top }]} testID="faculty-desk-shell">
      <StatusBar style="light" backgroundColor={FACULTY_COLORS.slate} />

      {/* Distinct Deep Academic Slate Faculty Header */}
      <View style={styles.header}>
        <View style={styles.brandRow}>
          <View style={styles.logoWrap}>
            <Image
              source={require('../../../assets/brand-logo.png')}
              style={styles.logo}
              resizeMode="contain"
            />
          </View>
          <View style={{ flex: 1 }}>
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }}>
              <Text style={styles.brandTitle}>ACCI OS</Text>
              <View style={styles.facultyBadge}>
                <Text style={styles.facultyBadgeText}>FACULTY DESK</Text>
              </View>
            </View>
            <Text style={styles.brandSub} numberOfLines={1}>
              {roleGrant?.department || 'Computer Science'} • {isOnline ? 'Online' : 'Offline'}
            </Text>
          </View>
        </View>
        <Pressable
          onPress={() => {
            hapticLight();
            onRefresh();
          }}
          style={styles.refreshBtn}
        >
          <Ionicons name="refresh-outline" size={16} color="#FFFFFF" />
        </Pressable>
      </View>

      {/* Active Faculty Tab Content */}
      <ScrollView
        style={{ flex: 1 }}
        contentContainerStyle={styles.scrollContent}
        refreshControl={
          <RefreshControl
            refreshing={facultyLoading}
            onRefresh={onRefresh}
            tintColor={FACULTY_COLORS.slate}
          />
        }
      >
        {tab === 'pulse' && (
          <>
            <View style={styles.kpiGrid}>
              <View style={styles.kpiCard}>
                <Text style={styles.kpiLabel}>STUDENTS SYNCED</Text>
                <Text style={styles.kpiVal}>{studentCohort.length}</Text>
                <Text style={styles.kpiSub}>FY BCA Div A</Text>
              </View>
              <View style={styles.kpiCard}>
                <Text style={styles.kpiLabel}>AVG SGPA</Text>
                <Text style={[styles.kpiVal, { color: FACULTY_COLORS.brass }]}>
                  {avgSgpa.toFixed(2)}
                </Text>
                <Text style={styles.kpiSub}>SPPU 50-mark pattern</Text>
              </View>
              <View style={styles.kpiCard}>
                <Text style={styles.kpiLabel}>P.E. ALERTS</Text>
                <Text style={[styles.kpiVal, { color: FACULTY_COLORS.clay }]}>
                  {peAtRiskCount}
                </Text>
                <Text style={styles.kpiSub}>Below safe pace</Text>
              </View>
              <View style={styles.kpiCard}>
                <Text style={styles.kpiLabel}>ACTIVE NOTICES</Text>
                <Text style={[styles.kpiVal, { color: FACULTY_COLORS.moss }]}>
                  {classNotices.length}
                </Text>
                <Text style={styles.kpiSub}>Live on student Home</Text>
              </View>
            </View>

            <View style={styles.card}>
              <Text style={styles.cardTitle}>Subject Readiness Snapshot</Text>
              {db.subjects
                .filter((s) => s.isGraded)
                .map((sub) => {
                  const rows = studentCohort
                    .map((st) => st.subjectBreakdown?.find((b) => b.subjectId === sub.id))
                    .filter(Boolean);
                  const pct = rows.length
                    ? Math.round(
                        rows.reduce(
                          (a, r) => a + (r!.topicsDone / Math.max(1, r!.topicsTotal)) * 100,
                          0,
                        ) / rows.length,
                      )
                    : 0;
                  return (
                    <View key={sub.id} style={styles.radarRow}>
                      <Text style={styles.radarName} numberOfLines={1}>
                        {sub.shortName}
                      </Text>
                      <Text style={styles.radarPct}>{pct}%</Text>
                    </View>
                  );
                })}
            </View>
          </>
        )}

        {tab === 'students' && (
          <>
            <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 6 }}>
              {BATCHES.map((b) => (
                <Pressable
                  key={b}
                  onPress={() => {
                    hapticLight();
                    setBatchFilter(b);
                    onTrackFacultyAction('teacher_batch_filtered', b, `Filtered mobile roster to ${b}`, {
                      batch: b,
                    });
                  }}
                  style={[styles.chip, batchFilter === b && styles.chipActive]}
                >
                  <Text style={[styles.chipText, batchFilter === b && styles.chipTextActive]}>
                    {b === 'ALL' ? 'All' : b}
                  </Text>
                </Pressable>
              ))}
            </ScrollView>

            <TextInput
              value={search}
              onChangeText={setSearch}
              placeholder="Search student name or email..."
              placeholderTextColor={FACULTY_COLORS.inkMuted}
              style={styles.input}
            />

            {filteredStudents.length === 0 ? (
              <View style={styles.card}>
                <Text style={styles.muted}>No synced students found for this batch filter.</Text>
              </View>
            ) : (
              filteredStudents.map((st) => (
                <Pressable
                  key={st.uid}
                  onPress={() => {
                    setSelectedStudent(selectedStudent?.uid === st.uid ? null : st);
                    onTrackFacultyAction(
                      'teacher_student_viewed',
                      st.uid,
                      `Viewed ${st.displayName} (${st.batch}) on mobile`,
                      { batch: st.batch },
                    );
                  }}
                  style={styles.card}
                >
                  <View style={styles.rowBetween}>
                    <View style={{ flex: 1 }}>
                      <Text style={styles.cardTitle}>{st.displayName}</Text>
                      <Text style={styles.muted}>
                        Batch {st.batch} • {st.email}
                      </Text>
                    </View>
                    <Text style={styles.sgpaPill}>{st.projectedSgpa.toFixed(2)}</Text>
                  </View>
                  <Text style={styles.statsLine}>
                    Topics {st.topicsCompleted}/{st.topicsTotal} • Labs {st.labsSigned}/
                    {st.labsTotal} • Videos {st.videosCompleted}/{st.videosTotal} • P.E.{' '}
                    {st.ptAttended}/15
                  </Text>
                  {selectedStudent?.uid === st.uid && (
                    <View style={styles.detailBox}>
                      <Text style={styles.detailHeader}>
                        Subject Breakdown (Read-Only • Private notes hidden)
                      </Text>
                      {(st.subjectBreakdown ?? []).map((b) => (
                        <Text key={b.subjectId} style={styles.detailRow}>
                          • {b.shortName}: {b.topicsDone}/{b.topicsTotal} topics • {b.mcqAccuracyPct}% MCQ
                        </Text>
                      ))}
                    </View>
                  )}
                </Pressable>
              ))
            )}
          </>
        )}

        {tab === 'labs' && (
          <>
            <View style={[styles.card, { backgroundColor: FACULTY_COLORS.brassSoft, borderColor: '#E5D3A6' }]}>
              <Text style={styles.cardTitle}>Verified Printed Workbook Errata</Text>
              <Text style={styles.muted}>
                Brief students before signing and oral viva:
              </Text>
              {WORKBOOK_ERRATA.map((e) => (
                <View key={e.id} style={styles.errataItem}>
                  <Text style={styles.errataRef}>{e.workbookRef}</Text>
                  <Text style={styles.errataBody}>{e.printedIssue}</Text>
                  <Text style={styles.errataFix}>Fix: {e.correctedGuidance}</Text>
                </View>
              ))}
            </View>
          </>
        )}

        {tab === 'notices' && (
          <>
            <View style={styles.card}>
              <Text style={styles.cardTitle}>Broadcast Official Class Notice</Text>
              <TextInput
                value={noticeTitle}
                onChangeText={setNoticeTitle}
                placeholder="Notice headline (e.g., ELC Viva on Monday)"
                placeholderTextColor={FACULTY_COLORS.inkMuted}
                style={styles.input}
              />
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6 }}>
                {(['viva', 'lab', 'test', 'exam', 'pe', 'general'] as NoticeCategory[]).map((c) => (
                  <Pressable
                    key={c}
                    onPress={() => setNoticeCat(c)}
                    style={[styles.chip, noticeCat === c && styles.chipActive]}
                  >
                    <Text style={[styles.chipText, noticeCat === c && styles.chipTextActive]}>
                      {c.toUpperCase()}
                    </Text>
                  </Pressable>
                ))}
              </View>
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6 }}>
                {BATCHES.map((b) => (
                  <Pressable
                    key={b}
                    onPress={() => setNoticeBatch(b)}
                    style={[styles.chip, noticeBatch === b && styles.chipActive]}
                  >
                    <Text style={[styles.chipText, noticeBatch === b && styles.chipTextActive]}>
                      {b}
                    </Text>
                  </Pressable>
                ))}
              </View>
              <TextInput
                value={noticeBody}
                onChangeText={setNoticeBody}
                placeholder="Write instructions, room number, or due date..."
                placeholderTextColor={FACULTY_COLORS.inkMuted}
                multiline
                numberOfLines={3}
                style={[styles.input, { minHeight: 80, textAlignVertical: 'top' }]}
              />
              <Pressable
                disabled={savingNotice || !isOnline}
                onPress={() => void handlePublish()}
                style={[styles.primaryBtn, (savingNotice || !isOnline) && { opacity: 0.5 }]}
              >
                <Text style={styles.primaryBtnText}>
                  {savingNotice ? 'Publishing...' : 'Publish Notice to Students'}
                </Text>
              </Pressable>
            </View>

            {classNotices.map((n) => (
              <View key={n.id} style={styles.card}>
                <View style={styles.rowBetween}>
                  <Text style={styles.errataRef}>
                    {n.category.toUpperCase()} • {n.targetBatch === 'ALL' ? 'ALL DIV A' : `BATCH ${n.targetBatch}`}
                  </Text>
                  <Pressable onPress={() => void onDeleteNotice(n.id)}>
                    <Ionicons name="trash-outline" size={16} color={FACULTY_COLORS.clay} />
                  </Pressable>
                </View>
                <Text style={styles.cardTitle}>{n.title}</Text>
                <Text style={styles.errataBody}>{n.body}</Text>
              </View>
            ))}
          </>
        )}

        {tab === 'more' && (
          <View style={styles.card}>
            <Text style={styles.cardTitle}>{roleGrant?.displayName || authUser.displayName}</Text>
            <Text style={styles.muted}>{authUser.email}</Text>
            <Text style={styles.statsLine}>
              Department: {roleGrant?.department || 'Computer Science'}
            </Text>
            {isAdminPreview && onExitFacultyPreview && (
              <Pressable onPress={onExitFacultyPreview} style={styles.primaryBtn}>
                <Text style={styles.primaryBtnText}>Return to Student Mode</Text>
              </Pressable>
            )}
            <Pressable
              onPress={() => void onSignOut()}
              style={[styles.primaryBtn, { backgroundColor: FACULTY_COLORS.claySoft }]}
            >
              <Text style={[styles.primaryBtnText, { color: FACULTY_COLORS.clay }]}>Sign Out</Text>
            </Pressable>
          </View>
        )}
      </ScrollView>

      {/* 5-Tab Faculty Bottom Navigation Bar */}
      <View style={[styles.tabBar, { paddingBottom: Math.max(insets.bottom, 8) }]}>
        {TABS.map((t) => {
          const active = tab === t.id;
          return (
            <Pressable
              key={t.id}
              onPress={() => {
                hapticLight();
                setTab(t.id);
              }}
              style={styles.tabItem}
            >
              <Ionicons
                name={t.icon}
                size={19}
                color={active ? FACULTY_COLORS.slate : FACULTY_COLORS.inkMuted}
              />
              <Text style={[styles.tabLabel, active && styles.tabLabelActive]}>{t.label}</Text>
            </Pressable>
          );
        })}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, backgroundColor: FACULTY_COLORS.ivory },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    backgroundColor: FACULTY_COLORS.slate,
    paddingHorizontal: 16,
    paddingVertical: 12,
  },
  brandRow: { flex: 1, flexDirection: 'row', alignItems: 'center', gap: 10 },
  logoWrap: {
    width: 36,
    height: 36,
    borderRadius: 10,
    backgroundColor: '#FFFFFF',
    padding: 5,
  },
  logo: { width: '100%', height: '100%' },
  brandTitle: { fontSize: 15, fontWeight: '800', color: '#FFFFFF' },
  facultyBadge: {
    backgroundColor: FACULTY_COLORS.brass,
    borderRadius: 4,
    paddingHorizontal: 6,
    paddingVertical: 2,
  },
  facultyBadgeText: { fontSize: 9, fontWeight: '800', color: '#FFFFFF', letterSpacing: 0.6 },
  brandSub: { fontSize: 11, color: '#B7CBD8', marginTop: 1 },
  refreshBtn: {
    width: 36,
    height: 36,
    borderRadius: 10,
    backgroundColor: 'rgba(255,255,255,0.14)',
    alignItems: 'center',
    justifyContent: 'center',
  },
  scrollContent: { padding: 16, gap: 12, paddingBottom: 32 },
  kpiGrid: { flexDirection: 'row', flexWrap: 'wrap', gap: 10 },
  kpiCard: {
    width: '48%',
    flexGrow: 1,
    backgroundColor: '#FFFFFF',
    borderRadius: RADIUS.md,
    borderWidth: 1,
    borderColor: FACULTY_COLORS.border,
    padding: 14,
  },
  kpiLabel: { fontSize: 10, fontWeight: '700', color: FACULTY_COLORS.inkMuted },
  kpiVal: {
    marginTop: 6,
    fontSize: 22,
    fontWeight: '800',
    color: FACULTY_COLORS.slate,
    ...TABULAR_NUMS,
  },
  kpiSub: { marginTop: 2, fontSize: 11, color: FACULTY_COLORS.inkMuted },
  card: {
    backgroundColor: '#FFFFFF',
    borderRadius: RADIUS.md,
    borderWidth: 1,
    borderColor: FACULTY_COLORS.border,
    padding: 14,
    gap: 8,
  },
  cardTitle: { fontSize: 14, fontWeight: '700', color: FACULTY_COLORS.ink },
  muted: { fontSize: 12, color: FACULTY_COLORS.inkMuted },
  radarRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    paddingVertical: 6,
    borderBottomWidth: 1,
    borderBottomColor: '#F2EFE9',
  },
  radarName: { fontSize: 13, fontWeight: '600', color: FACULTY_COLORS.ink, flex: 1 },
  radarPct: { fontSize: 13, fontWeight: '700', color: FACULTY_COLORS.slate, ...TABULAR_NUMS },
  chip: {
    paddingHorizontal: 11,
    paddingVertical: 6,
    borderRadius: RADIUS.pill,
    borderWidth: 1,
    borderColor: FACULTY_COLORS.border,
    backgroundColor: '#FFFFFF',
  },
  chipActive: { backgroundColor: FACULTY_COLORS.slate, borderColor: FACULTY_COLORS.slate },
  chipText: { fontSize: 11, fontWeight: '700', color: FACULTY_COLORS.inkMuted },
  chipTextActive: { color: '#FFFFFF' },
  input: {
    borderWidth: 1,
    borderColor: FACULTY_COLORS.border,
    borderRadius: RADIUS.sm,
    backgroundColor: '#FFFFFF',
    paddingHorizontal: 12,
    paddingVertical: 10,
    fontSize: 13,
    color: FACULTY_COLORS.ink,
  },
  rowBetween: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', gap: 8 },
  sgpaPill: {
    backgroundColor: FACULTY_COLORS.brassSoft,
    color: FACULTY_COLORS.brass,
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 6,
    fontSize: 12,
    fontWeight: '800',
    ...TABULAR_NUMS,
  },
  statsLine: { fontSize: 11, color: FACULTY_COLORS.inkMuted, ...TABULAR_NUMS },
  detailBox: {
    marginTop: 6,
    paddingTop: 8,
    borderTopWidth: 1,
    borderTopColor: '#EFECE4',
    gap: 4,
  },
  detailHeader: { fontSize: 11, fontWeight: '700', color: FACULTY_COLORS.slate },
  detailRow: { fontSize: 11, color: FACULTY_COLORS.ink },
  errataItem: {
    backgroundColor: '#FFFFFF',
    borderRadius: RADIUS.sm,
    padding: 10,
    borderWidth: 1,
    borderColor: '#E5D3A6',
    gap: 3,
  },
  errataRef: { fontSize: 11, fontWeight: '700', color: FACULTY_COLORS.slate },
  errataBody: { fontSize: 12, color: FACULTY_COLORS.ink, lineHeight: 17 },
  errataFix: { fontSize: 11, fontWeight: '600', color: FACULTY_COLORS.moss },
  primaryBtn: {
    backgroundColor: FACULTY_COLORS.slate,
    borderRadius: RADIUS.sm,
    paddingVertical: 11,
    alignItems: 'center',
  },
  primaryBtnText: { fontSize: 13, fontWeight: '700', color: '#FFFFFF' },
  tabBar: {
    flexDirection: 'row',
    backgroundColor: '#FFFFFF',
    borderTopWidth: 1,
    borderTopColor: FACULTY_COLORS.border,
    paddingTop: 8,
  },
  tabItem: { flex: 1, alignItems: 'center', justifyContent: 'center', gap: 3, minHeight: 44 },
  tabLabel: { fontSize: 10, fontWeight: '600', color: FACULTY_COLORS.inkMuted },
  tabLabelActive: { color: FACULTY_COLORS.slate, fontWeight: '800' },
});
