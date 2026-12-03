import React, { useEffect, useMemo, useState } from 'react';
import {
  Modal,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import {
  VISUAL_MANIFEST,
  computePtAttendanceStats,
  computeSemesterSgpa,
  searchVisuals,
  type AppDatabaseSnapshot,
  type CloudAuthUser,
  type GradingSlab,
  type Note,
  type VisualAssetMeta,
} from '@bca/core';
import type { MobileAvatarTone, MobileSyncMeta } from '../store/useMobileStore';
import {
  PrimaryButton,
  SectionTitle,
  SegmentedControl,
  StatusBadge,
  SurfaceCard,
  sharedStyles,
} from '../components/Primitives';
import { MarkdownReader } from '../components/MarkdownReader';
import { MobileVisualCard, VisualZoomModal } from '../components/VisualZoomModal';
import { COLORS, RADIUS, TABULAR_NUMS } from '../theme/tokens';
import { hapticLight, hapticSuccess } from '../utils/haptics';

interface Props {
  db: AppDatabaseSnapshot;
  meta: MobileSyncMeta;
  isOnline: boolean;
  isSyncing: boolean;
  pendingRows: number;
  pendingPhotos: number;
  authUser: CloudAuthUser | null;
  authBusy: boolean;
  authError: string | null;
  profileSaving: boolean;
  cloudReady: boolean;
  initialSubTab?: 'notes' | 'marks' | 'sync';
  onAddNote: (subjectId: string, title: string, body: string) => string;
  onCapturePhoto: (ownerType: 'note', ownerId: string, source: 'camera' | 'gallery') => void;
  onUpdateMarks: (assessmentId: string, marks: number | null) => void;
  onSignIn: (email: string, password: string) => Promise<boolean>;
  onSignUp: (email: string, password: string, displayName: string, batch: string) => Promise<boolean>;
  onSendReset: (email: string) => Promise<boolean>;
  onSignOut: () => Promise<void>;
  onSyncNow: () => void;
  onUpdateProfile: (patch: {
    displayName?: string;
    batch?: string;
    division?: string;
    rollNo?: string;
    targetSgpa?: number;
    avatarTone?: MobileAvatarTone;
    defaultPaperMode?: 'cream' | 'sepia';
    showLaunchSplash?: boolean;
  }) => Promise<boolean>;
}

const BATCHES = ['B1', 'B2', 'B3', 'B4', 'B5', 'B6'];
const TARGET_SGPAS = [8.0, 8.5, 9.0, 9.5, 10.0];
const AVATAR_TONES: Array<{ id: MobileAvatarTone; color: string }> = [
  { id: 'moss', color: COLORS.moss },
  { id: 'clay', color: COLORS.clay },
  { id: 'ochre', color: COLORS.ochre },
  { id: 'slate', color: COLORS.slate },
];

function getInitials(name: string): string {
  const parts = name.trim().split(/\s+/).filter(Boolean);
  if (parts.length === 0) return 'ST';
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
  return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
}

export function NotesSyncScreen({
  db,
  meta,
  isOnline,
  isSyncing,
  pendingRows,
  pendingPhotos,
  authUser,
  authBusy,
  authError,
  profileSaving,
  cloudReady,
  initialSubTab = 'notes',
  onAddNote,
  onCapturePhoto,
  onUpdateMarks,
  onSignIn,
  onSignUp,
  onSendReset,
  onSignOut,
  onSyncNow,
  onUpdateProfile,
}: Props) {
  const [subTab, setSubTab] = useState<'notes' | 'atlas' | 'marks' | 'sync'>(initialSubTab);
  const [subjectFilter, setSubjectFilter] = useState<string>('ALL');
  const [noteSearch, setNoteSearch] = useState('');
  const [atlasSearch, setAtlasSearch] = useState('');
  const [atlasZoomIdx, setAtlasZoomIdx] = useState<number | null>(null);
  const [activeNote, setActiveNote] = useState<Note | null>(null);
  const [composerOpen, setComposerOpen] = useState(false);
  const [composerSubId, setComposerSubId] = useState('sub-c');
  const [newTitle, setNewTitle] = useState('');
  const [newBody, setNewBody] = useState('');
  const [slab, setSlab] = useState<GradingSlab>('SPPU_80_O');

  // Clean Email Auth form state
  const [authMode, setAuthMode] = useState<'signin' | 'signup'>('signin');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [displayName, setDisplayName] = useState('');
  const [batch, setBatch] = useState(meta.selectedBatch || 'B1');
  const [resetSent, setResetSent] = useState(false);

  // Student Profile & Preferences form state
  const [editName, setEditName] = useState(authUser?.displayName || 'BCA Student');
  const [editBatch, setEditBatch] = useState(meta.selectedBatch || 'B1');
  const [editDivision, setEditDivision] = useState(meta.division || 'Div A');
  const [editRollNo, setEditRollNo] = useState(meta.rollNo || '');
  const [editTargetSgpa, setEditTargetSgpa] = useState(meta.targetSgpa || 9.0);
  const [editAvatarTone, setEditAvatarTone] = useState<MobileAvatarTone>(meta.avatarTone || 'moss');
  const [editPaperMode, setEditPaperMode] = useState<'cream' | 'sepia'>(
    meta.defaultPaperMode || 'cream',
  );
  const [editShowSplash, setEditShowSplash] = useState<boolean>(meta.showLaunchSplash !== false);
  const [profileSaved, setProfileSaved] = useState(false);
  const [pwdStatus, setPwdStatus] = useState<string | null>(null);

  useEffect(() => {
    if (authUser?.displayName) setEditName(authUser.displayName);
  }, [authUser?.displayName]);

  useEffect(() => {
    setEditBatch(meta.selectedBatch || 'B1');
    setEditDivision(meta.division || 'Div A');
    setEditRollNo(meta.rollNo || '');
    setEditTargetSgpa(meta.targetSgpa || 9.0);
    setEditAvatarTone(meta.avatarTone || 'moss');
    setEditPaperMode(meta.defaultPaperMode || 'cream');
    setEditShowSplash(meta.showLaunchSplash !== false);
  }, [meta]);

  useEffect(() => {
    setSubTab(initialSubTab);
  }, [initialSubTab]);

  const subMap = useMemo(() => new Map(db.subjects.map((s) => [s.id, s])), [db.subjects]);

  const activeNotes = useMemo(
    () => db.notes.filter((n) => !n.deletedAt),
    [db.notes],
  );

  const filteredNotes = useMemo(() => {
    const q = noteSearch.trim().toLowerCase();
    return activeNotes.filter(
      (n) =>
        (subjectFilter === 'ALL' || n.subjectId === subjectFilter) &&
        (!q || n.title.toLowerCase().includes(q) || n.markdownBody.toLowerCase().includes(q)),
    );
  }, [activeNotes, subjectFilter, noteSearch]);

  const filteredVisuals = useMemo<VisualAssetMeta[]>(
    () => searchVisuals(atlasSearch, subjectFilter),
    [atlasSearch, subjectFilter],
  );

  const sgpaReport = useMemo(
    () => computeSemesterSgpa(db.subjects, db.assessments, db.labAssignments, slab),
    [db.subjects, db.assessments, db.labAssignments, slab],
  );

  const profileStats = useMemo(() => {
    const sppu = computeSemesterSgpa(db.subjects, db.assessments, db.labAssignments, 'SPPU_80_O');
    const signedLabs = db.labAssignments.filter((l) => l.signedStatus === 'signed').length;
    const totalSolved = db.mcqQuestions.reduce((s, q) => s + q.timesSeen, 0);
    const totalCorrect = db.mcqQuestions.reduce((s, q) => s + q.timesCorrect, 0);
    const acc = totalSolved ? Math.round((totalCorrect / totalSolved) * 100) : 0;
    const ptLogs = db.attendanceLogs.filter(
      (l) => !l.deletedAt && l.subjectId === 'sub-pt' && l.status !== 'cancelled' && l.status !== 'holiday',
    );
    const pt = computePtAttendanceStats(
      ptLogs.filter((l) => l.status === 'present').length,
      ptLogs.filter((l) => l.status === 'absent').length,
    );
    return { sppu, signedLabs, totalSolved, acc, pt };
  }, [db]);

  const avatarBg =
    AVATAR_TONES.find((t) => t.id === editAvatarTone)?.color ?? COLORS.moss;

  const activeNotePhotos = useMemo(() => {
    if (!activeNote) return [];
    return db.attachments.filter(
      (a) => !a.deletedAt && a.ownerType === 'note' && a.ownerId === activeNote.id,
    );
  }, [db.attachments, activeNote]);

  const saveQuickNote = () => {
    if (!newTitle.trim()) return;
    hapticSuccess();
    onAddNote(
      composerSubId,
      newTitle.trim(),
      newBody.trim() || '# Classroom Note\n\nCaptured offline.',
    );
    setNewTitle('');
    setNewBody('');
    setComposerOpen(false);
  };

  return (
    <View style={styles.root}>
      <View style={styles.topSwitch}>
        <SegmentedControl
          value={subTab}
          onChange={(v) => {
            hapticLight();
            setSubTab(v);
          }}
          options={[
            { value: 'notes', label: 'Notes' },
            { value: 'atlas', label: `Visuals (${VISUAL_MANIFEST.length})` },
            { value: 'marks', label: 'Marks' },
            { value: 'sync', label: 'Profile' },
          ]}
        />
      </View>

      {/* SUB-TAB 1B: VISUAL ATLAS BROWSER (ALL 8 SUBJECTS) */}
      {subTab === 'atlas' && (
        <View style={styles.root}>
          <View style={styles.railWrap}>
            <ScrollView
              horizontal
              showsHorizontalScrollIndicator={false}
              contentContainerStyle={styles.railContent}
            >
              <Pressable
                onPress={() => {
                  hapticLight();
                  setSubjectFilter('ALL');
                }}
                style={[styles.subChip, subjectFilter === 'ALL' && styles.subChipActive]}
              >
                <Text
                  style={[styles.subChipText, subjectFilter === 'ALL' && styles.subChipTextActive]}
                >
                  All ({VISUAL_MANIFEST.length})
                </Text>
              </Pressable>
              {db.subjects.map((sub) => {
                const count = VISUAL_MANIFEST.filter((v) => v.subjectId === sub.id).length;
                if (count === 0) return null;
                const active = subjectFilter === sub.id;
                return (
                  <Pressable
                    key={sub.id}
                    onPress={() => {
                      hapticLight();
                      setSubjectFilter(sub.id);
                    }}
                    style={[styles.subChip, active && styles.subChipActive]}
                  >
                    <Text style={[styles.subChipText, active && styles.subChipTextActive]}>
                      {sub.shortName} ({count})
                    </Text>
                  </Pressable>
                );
              })}
            </ScrollView>
          </View>

          <ScrollView
            style={styles.root}
            contentContainerStyle={styles.content}
            showsVerticalScrollIndicator={false}
          >
            <View style={styles.searchBox}>
              <Ionicons name="search-outline" size={16} color={COLORS.inkMuted} />
              <TextInput
                value={atlasSearch}
                onChangeText={setAtlasSearch}
                placeholder="Search K-Map, Dijkstra, Recursion, Banyan..."
                placeholderTextColor={COLORS.inkSubtle}
                style={styles.searchInput}
              />
            </View>
            {filteredVisuals.map((v, idx) => (
              <MobileVisualCard
                key={v.id}
                visualId={v.id}
                compact
                onPressZoom={() => setAtlasZoomIdx(idx)}
              />
            ))}
          </ScrollView>

          <VisualZoomModal
            visuals={filteredVisuals}
            activeIndex={atlasZoomIdx}
            onChangeIndex={setAtlasZoomIdx}
            onClose={() => setAtlasZoomIdx(null)}
          />
        </View>
      )}

      {/* SUB-TAB 1: ALL 8 SUBJECTS NOTES & 302 EVS SLIDES */}
      {subTab === 'notes' && (
        <View style={styles.root}>
          {/* Fixed-height Horizontal Subject Filter Rail */}
          <View style={styles.railWrap}>
            <ScrollView
              horizontal
              showsHorizontalScrollIndicator={false}
              contentContainerStyle={styles.railContent}
            >
              <Pressable
                onPress={() => {
                  hapticLight();
                  setSubjectFilter('ALL');
                }}
                style={[styles.subChip, subjectFilter === 'ALL' && styles.subChipActive]}
              >
                <Text
                  style={[styles.subChipText, subjectFilter === 'ALL' && styles.subChipTextActive]}
                >
                  All ({activeNotes.length})
                </Text>
              </Pressable>
              {db.subjects.map((sub) => {
                const count = activeNotes.filter((n) => n.subjectId === sub.id).length;
                const active = subjectFilter === sub.id;
                return (
                  <Pressable
                    key={sub.id}
                    onPress={() => {
                      hapticLight();
                      setSubjectFilter(sub.id);
                    }}
                    style={[styles.subChip, active && styles.subChipActive]}
                  >
                    <Text style={[styles.subChipText, active && styles.subChipTextActive]}>
                      {sub.shortName} ({count})
                    </Text>
                  </Pressable>
                );
              })}
            </ScrollView>
          </View>

          <ScrollView
            style={styles.root}
            contentContainerStyle={styles.content}
            showsVerticalScrollIndicator={false}
          >
            <View style={styles.searchRow}>
              <View style={styles.searchBox}>
                <Ionicons name="search-outline" size={16} color={COLORS.inkMuted} />
                <TextInput
                  value={noteSearch}
                  onChangeText={setNoteSearch}
                  placeholder="Search notes across all 8 subjects..."
                  placeholderTextColor={COLORS.inkSubtle}
                  style={styles.searchInput}
                />
              </View>
              <Pressable
                onPress={() => {
                  hapticLight();
                  setComposerSubId(subjectFilter === 'ALL' ? 'sub-c' : subjectFilter);
                  setComposerOpen(true);
                }}
                style={styles.addBtn}
              >
                <Ionicons name="add" size={18} color="#FFFFFF" />
                <Text style={styles.addBtnText}>New</Text>
              </Pressable>
            </View>

            {filteredNotes.map((note) => {
              const sub = subMap.get(note.subjectId);
              const photoCount = db.attachments.filter(
                (a) => !a.deletedAt && a.ownerType === 'note' && a.ownerId === note.id,
              ).length;
              return (
                <Pressable
                  key={note.id}
                  onPress={() => {
                    hapticLight();
                    setActiveNote(note);
                  }}
                  style={({ pressed }) => [pressed && { opacity: 0.9 }]}
                >
                  <SurfaceCard style={styles.noteCard}>
                    <View style={styles.noteMeta}>
                      <StatusBadge label={sub?.shortName ?? 'General'} tone="moss" />
                      <StatusBadge
                        label={note.sourceType.replace(/_/g, ' ')}
                        tone={note.sourceType === 'generated_companion' ? 'ochre' : 'neutral'}
                      />
                      {photoCount > 0 && <StatusBadge label={`${photoCount} photo`} tone="slate" />}
                    </View>
                    <Text style={styles.noteTitle}>{note.title}</Text>
                    <View style={styles.noteFoot}>
                      <Text style={styles.noteMetaText}>
                        {Math.max(1, Math.round(note.markdownBody.length / 1000))}k chars • Tap to read
                      </Text>
                      <Ionicons name="chevron-forward" size={14} color={COLORS.inkSubtle} />
                    </View>
                  </SurfaceCard>
                </Pressable>
              );
            })}
          </ScrollView>
        </View>
      )}

      {/* SUB-TAB 2: MARKS & SGPA SIMULATOR */}
      {subTab === 'marks' && (
        <ScrollView
          style={styles.root}
          contentContainerStyle={styles.content}
          showsVerticalScrollIndicator={false}
        >
          <SurfaceCard style={{ gap: 12 }}>
            <Text style={sharedStyles.eyebrow}>Garware 25 CA + 25 SEE (40% Separate Passing)</Text>
            <View style={styles.sgpaRow}>
              <Text style={styles.sgpaHero}>{sgpaReport.sgpa.toFixed(2)} SGPA</Text>
              <StatusBadge
                label={`Grade ${sgpaReport.overallGrade.letter} • ${sgpaReport.overallPct}%`}
                tone="moss"
              />
            </View>
            <SegmentedControl
              value={slab}
              onChange={setSlab}
              options={[
                { value: 'SPPU_80_O', label: 'SPPU (80%+ = O)' },
                { value: 'STRICT_90_O', label: 'Strict (90%+ = O)' },
              ]}
            />
          </SurfaceCard>

          {sgpaReport.courses.map((course) => {
            const items = db.assessments.filter(
              (a) => !a.deletedAt && a.subjectId === course.subjectId,
            );
            return (
              <SurfaceCard key={course.subjectId} style={{ gap: 12 }}>
                <View style={styles.courseHead}>
                  <View style={{ flex: 1 }}>
                    <Text style={styles.courseCode}>{course.courseCode}</Text>
                    <Text style={styles.noteTitle}>{course.title}</Text>
                  </View>
                  <View style={{ alignItems: 'flex-end', gap: 4 }}>
                    <StatusBadge
                      label={`Th ${course.theoryTotal}/50 (${course.theoryGrade.letter})`}
                      tone={course.theoryPassed ? 'moss' : 'brick'}
                    />
                    {course.practicalTotal !== null && course.practicalGrade && (
                      <StatusBadge
                        label={`Pr ${course.practicalTotal}/50 (${course.practicalGrade.letter})`}
                        tone={course.practicalPassed ? 'slate' : 'brick'}
                      />
                    )}
                  </View>
                </View>

                {items.map((a) => {
                  const val = a.scoredMarks ?? 0;
                  return (
                    <View key={a.id} style={styles.assessRow}>
                      <View style={{ flex: 1 }}>
                        <Text style={styles.assessTitle}>{a.title}</Text>
                        <Text style={styles.noteMetaText}>
                          {a.isLocked ? 'Official locked' : 'Target simulation'}
                        </Text>
                      </View>
                      <View style={styles.stepper}>
                        <Pressable
                          onPress={() => {
                            hapticLight();
                            onUpdateMarks(a.id, Math.max(0, val - 1));
                          }}
                          style={styles.stepBtn}
                        >
                          <Ionicons name="remove" size={15} color={COLORS.ink} />
                        </Pressable>
                        <Text style={styles.stepVal}>
                          {val}/{a.maxMarks}
                        </Text>
                        <Pressable
                          onPress={() => {
                            hapticLight();
                            onUpdateMarks(a.id, Math.min(a.maxMarks, val + 1));
                          }}
                          style={styles.stepBtn}
                        >
                          <Ionicons name="add" size={15} color={COLORS.ink} />
                        </Pressable>
                      </View>
                    </View>
                  );
                })}
              </SurfaceCard>
            );
          })}
        </ScrollView>
      )}

      {/* SUB-TAB 3: RICH STUDENT PROFILE, CLOUD SYNC & 3-YEAR SEMESTER PACKS */}
      {subTab === 'sync' && (
        <ScrollView
          style={styles.root}
          contentContainerStyle={styles.content}
          showsVerticalScrollIndicator={false}
        >
          {/* Student Profile Hero Card */}
          <SurfaceCard style={{ gap: 14 }}>
            <View style={styles.profileHeroRow}>
              <View style={[styles.avatarCircle, { backgroundColor: avatarBg }]}>
                <Text style={styles.avatarInitials}>
                  {getInitials(authUser?.displayName || editName)}
                </Text>
              </View>
              <View style={{ flex: 1, gap: 2 }}>
                <Text style={styles.profileName} numberOfLines={1}>
                  {authUser?.displayName || editName}
                </Text>
                <Text style={styles.noteMetaText} numberOfLines={1}>
                  {authUser ? authUser.email : 'Offline Preview Profile'}
                </Text>
                <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginTop: 4 }}>
                  <StatusBadge
                    label={`${meta.division || 'Div A'} • Batch ${meta.selectedBatch}`}
                    tone="moss"
                  />
                  {meta.rollNo ? <StatusBadge label={`Roll #${meta.rollNo}`} tone="neutral" /> : null}
                  <StatusBadge
                    label={isOnline ? 'Online' : 'Offline'}
                    tone={isOnline ? 'moss' : 'ochre'}
                  />
                </View>
              </View>
            </View>

            {/* 2x2 Academic Snapshot Grid */}
            <View style={styles.snapGrid}>
              <View style={styles.snapBox}>
                <Text style={sharedStyles.eyebrow}>SGPA Goal</Text>
                <Text style={styles.snapVal}>
                  {profileStats.sppu.sgpa.toFixed(2)} / {meta.targetSgpa.toFixed(1)}
                </Text>
              </View>
              <View style={styles.snapBox}>
                <Text style={sharedStyles.eyebrow}>4-Option Qs</Text>
                <Text style={styles.snapVal}>
                  {profileStats.totalSolved} ({profileStats.acc}%)
                </Text>
              </View>
              <View style={styles.snapBox}>
                <Text style={sharedStyles.eyebrow}>Signed Labs</Text>
                <Text style={styles.snapVal}>
                  {profileStats.signedLabs} / {db.labAssignments.length}
                </Text>
              </View>
              <View style={styles.snapBox}>
                <Text style={sharedStyles.eyebrow}>P.E. (Base 15)</Text>
                <Text style={styles.snapVal}>
                  {profileStats.pt.attended} / {profileStats.pt.totalBase}
                </Text>
              </View>
            </View>

            {/* Sync Now & Sign Out */}
            {authUser && (
              <>
                <Text style={styles.noteMetaText}>
                  Queued locally: {pendingRows} edits • {pendingPhotos} photos
                </Text>
                <View style={{ flexDirection: 'row', gap: 10 }}>
                  <PrimaryButton
                    label={isSyncing ? 'Syncing...' : 'Sync Now'}
                    disabled={isSyncing}
                    variant="moss"
                    icon={<Ionicons name="cloud-done-outline" size={16} color="#FFFFFF" />}
                    onPress={onSyncNow}
                    style={{ flex: 1.3 }}
                  />
                  <PrimaryButton
                    label="Sign Out"
                    variant="outline"
                    icon={<Ionicons name="log-out-outline" size={16} color={COLORS.brick} />}
                    onPress={() => void onSignOut()}
                    style={{ flex: 0.85 }}
                  />
                </View>
              </>
            )}
          </SurfaceCard>

          {/* Editable Profile, Cloud-Synced Batch & Study Preferences */}
          <SurfaceCard style={{ gap: 12 }}>
            <SectionTitle
              title="Edit Profile & Study Preferences"
              subtitle="Name & Batch sync to Firestore so Android & Windows always match"
              right={profileSaved ? <StatusBadge label="Saved" tone="moss" /> : undefined}
            />

            <View style={styles.fieldGroup}>
              <Text style={sharedStyles.eyebrow}>Display Name (Cloud Synced)</Text>
              <TextInput
                value={editName}
                onChangeText={setEditName}
                placeholder="Your full name"
                placeholderTextColor={COLORS.inkSubtle}
                style={sharedStyles.input}
              />
            </View>

            <View style={{ flexDirection: 'row', gap: 10 }}>
              <View style={[styles.fieldGroup, { flex: 1 }]}>
                <Text style={sharedStyles.eyebrow}>Division</Text>
                <TextInput
                  value={editDivision}
                  onChangeText={setEditDivision}
                  placeholder="Div A"
                  placeholderTextColor={COLORS.inkSubtle}
                  style={sharedStyles.input}
                />
              </View>
              <View style={[styles.fieldGroup, { flex: 1 }]}>
                <Text style={sharedStyles.eyebrow}>Roll No</Text>
                <TextInput
                  value={editRollNo}
                  onChangeText={setEditRollNo}
                  placeholder="Optional"
                  placeholderTextColor={COLORS.inkSubtle}
                  style={sharedStyles.input}
                />
              </View>
            </View>

            <View style={styles.fieldGroup}>
              <Text style={sharedStyles.eyebrow}>Practical Batch (Cloud Synced)</Text>
              <View style={{ flexDirection: 'row', gap: 6 }}>
                {BATCHES.map((b) => (
                  <Pressable
                    key={b}
                    onPress={() => {
                      hapticLight();
                      setEditBatch(b);
                    }}
                    style={[
                      styles.batchPill,
                      editBatch === b && { backgroundColor: COLORS.moss, borderColor: COLORS.moss },
                    ]}
                  >
                    <Text
                      style={[
                        styles.batchText,
                        editBatch === b && { color: '#FFFFFF' },
                      ]}
                    >
                      {b}
                    </Text>
                  </Pressable>
                ))}
              </View>
            </View>

            <View style={styles.fieldGroup}>
              <Text style={sharedStyles.eyebrow}>Target SGPA</Text>
              <View style={{ flexDirection: 'row', gap: 6 }}>
                {TARGET_SGPAS.map((g) => (
                  <Pressable
                    key={g}
                    onPress={() => {
                      hapticLight();
                      setEditTargetSgpa(g);
                    }}
                    style={[
                      styles.batchPill,
                      editTargetSgpa === g && {
                        backgroundColor: COLORS.ochreBg,
                        borderColor: COLORS.ochre,
                      },
                    ]}
                  >
                    <Text
                      style={[
                        styles.batchText,
                        editTargetSgpa === g && { color: COLORS.ochre },
                      ]}
                    >
                      {g.toFixed(1)}
                    </Text>
                  </Pressable>
                ))}
              </View>
            </View>

            <View style={styles.fieldGroup}>
              <Text style={sharedStyles.eyebrow}>Avatar Accent Color</Text>
              <View style={{ flexDirection: 'row', gap: 12, paddingVertical: 2 }}>
                {AVATAR_TONES.map((t) => (
                  <Pressable
                    key={t.id}
                    onPress={() => {
                      hapticLight();
                      setEditAvatarTone(t.id);
                    }}
                    style={[
                      styles.colorDot,
                      { backgroundColor: t.color },
                      editAvatarTone === t.id && styles.colorDotActive,
                    ]}
                  />
                ))}
              </View>
            </View>

            <View style={styles.fieldGroup}>
              <Text style={sharedStyles.eyebrow}>Default Reader Paper Mode</Text>
              <SegmentedControl
                value={editPaperMode}
                onChange={(v) => {
                  hapticLight();
                  setEditPaperMode(v);
                }}
                options={[
                  { value: 'cream', label: 'Warm Cream' },
                  { value: 'sepia', label: 'Book Sepia' },
                ]}
              />
            </View>

            <Pressable
              onPress={() => {
                hapticLight();
                setEditShowSplash((v) => !v);
              }}
              style={styles.toggleRow}
            >
              <View style={{ flex: 1 }}>
                <Text style={styles.assessTitle}>ACCI OS Launch Animation</Text>
                <Text style={styles.noteMetaText}>Play branded splash on app startup</Text>
              </View>
              <StatusBadge label={editShowSplash ? 'On' : 'Off'} tone={editShowSplash ? 'moss' : 'neutral'} />
            </Pressable>

            <PrimaryButton
              label={profileSaving ? 'Saving...' : 'Save Profile & Sync Batch'}
              disabled={profileSaving}
              variant="moss"
              icon={<Ionicons name="checkmark-circle-outline" size={16} color="#FFFFFF" />}
              onPress={async () => {
                setProfileSaved(false);
                const ok = await onUpdateProfile({
                  displayName: editName.trim() || authUser?.displayName || 'BCA Student',
                  batch: editBatch,
                  division: editDivision.trim() || 'Div A',
                  rollNo: editRollNo.trim(),
                  targetSgpa: editTargetSgpa,
                  avatarTone: editAvatarTone,
                  defaultPaperMode: editPaperMode,
                  showLaunchSplash: editShowSplash,
                });
                if (ok) {
                  hapticSuccess();
                  setProfileSaved(true);
                }
              }}
            />

            {authUser && (
              <Pressable
                onPress={async () => {
                  setPwdStatus(null);
                  const ok = await onSendReset(authUser.email);
                  setPwdStatus(
                    ok
                      ? `Password reset email sent to ${authUser.email}.`
                      : 'Could not send reset email right now.',
                  );
                }}
                style={styles.resetLinkRow}
              >
                <Ionicons name="key-outline" size={15} color={COLORS.moss} />
                <Text style={{ fontSize: 12, fontWeight: '700', color: COLORS.moss }}>
                  Send Password Reset Email
                </Text>
              </Pressable>
            )}
            {pwdStatus ? (
              <View style={styles.successBox}>
                <Text style={styles.successText}>{pwdStatus}</Text>
              </View>
            ) : null}
          </SurfaceCard>

          {/* Fallback Sign-In Form when Offline Preview Mode is Active */}
          {!authUser && (
            <SurfaceCard style={{ gap: 12 }}>
              <SectionTitle
                title="Sign In to Cloud Sync"
                subtitle="Link your email to sync across Android & Windows"
              />
              <SegmentedControl
                value={authMode}
                onChange={(v) => {
                  hapticLight();
                  setAuthMode(v);
                  setResetSent(false);
                }}
                options={[
                  { value: 'signin', label: 'Sign In' },
                  { value: 'signup', label: 'Create Account' },
                ]}
              />

              {authMode === 'signup' && (
                <>
                  <View style={styles.fieldGroup}>
                    <Text style={sharedStyles.eyebrow}>Full Name</Text>
                    <TextInput
                      value={displayName}
                      onChangeText={setDisplayName}
                      placeholder="Your name"
                      placeholderTextColor={COLORS.inkSubtle}
                      style={sharedStyles.input}
                    />
                  </View>
                  <View style={styles.fieldGroup}>
                    <Text style={sharedStyles.eyebrow}>Practical Batch</Text>
                    <View style={{ flexDirection: 'row', gap: 6 }}>
                      {BATCHES.map((b) => (
                        <Pressable
                          key={b}
                          onPress={() => setBatch(b)}
                          style={[
                            styles.batchPill,
                            batch === b && { backgroundColor: COLORS.moss, borderColor: COLORS.moss },
                          ]}
                        >
                          <Text
                            style={[
                              styles.batchText,
                              batch === b && { color: '#FFFFFF' },
                            ]}
                          >
                            {b}
                          </Text>
                        </Pressable>
                      ))}
                    </View>
                  </View>
                </>
              )}

              <View style={styles.fieldGroup}>
                <Text style={sharedStyles.eyebrow}>Email Address</Text>
                <TextInput
                  value={email}
                  onChangeText={setEmail}
                  placeholder="student@email.com"
                  placeholderTextColor={COLORS.inkSubtle}
                  autoCapitalize="none"
                  keyboardType="email-address"
                  style={sharedStyles.input}
                />
              </View>

              <View style={styles.fieldGroup}>
                <View style={{ flexDirection: 'row', justifyContent: 'space-between' }}>
                  <Text style={sharedStyles.eyebrow}>Password</Text>
                  {authMode === 'signin' && (
                    <Pressable
                      onPress={async () => {
                        if (!email.trim()) return;
                        const ok = await onSendReset(email);
                        if (ok) setResetSent(true);
                      }}
                    >
                      <Text style={{ fontSize: 11, fontWeight: '700', color: COLORS.moss }}>
                        Forgot password?
                      </Text>
                    </Pressable>
                  )}
                </View>
                <TextInput
                  value={password}
                  onChangeText={setPassword}
                  placeholder="Minimum 6 characters"
                  placeholderTextColor={COLORS.inkSubtle}
                  secureTextEntry
                  style={sharedStyles.input}
                />
              </View>

              {authError ? (
                <View style={styles.errorBox}>
                  <Text style={styles.errorText}>{authError}</Text>
                </View>
              ) : null}

              {resetSent ? (
                <View style={styles.successBox}>
                  <Text style={styles.successText}>
                    Password reset email sent to {email}.
                  </Text>
                </View>
              ) : null}

              {!cloudReady ? (
                <View style={styles.warnBox}>
                  <Text style={styles.warnText}>
                    Running in offline-only mode until cloud sync is connected for this release.
                  </Text>
                </View>
              ) : null}

              <PrimaryButton
                label={
                  authBusy
                    ? 'Please wait...'
                    : authMode === 'signin'
                      ? 'Sign In with Email'
                      : 'Create Free Student Account'
                }
                disabled={authBusy || !cloudReady}
                variant="moss"
                icon={<Ionicons name="mail-outline" size={16} color="#FFFFFF" />}
                onPress={async () => {
                  if (!email.trim() || !password) return;
                  setResetSent(false);
                  if (authMode === 'signin') {
                    await onSignIn(email, password);
                  } else {
                    await onSignUp(email, password, displayName, batch);
                  }
                }}
              />
            </SurfaceCard>
          )}

          <SurfaceCard style={{ gap: 12 }}>
            <SectionTitle
              title="3-Year BCA (Science) Semesters 1–6"
              subtitle="Semester I active now; Semesters 2–6 ready to import later"
            />
            <View style={styles.semGrid}>
              {[1, 2, 3, 4, 5, 6].map((num) => {
                const active = num === 1;
                return (
                  <View
                    key={num}
                    style={[
                      styles.semBox,
                      active && { backgroundColor: COLORS.mossBg, borderColor: COLORS.mossBorder },
                    ]}
                  >
                    <Text style={[styles.semTitle, active && { color: COLORS.moss }]}>
                      Sem {num}
                    </Text>
                    <Text style={styles.noteMetaText}>{active ? 'Active' : 'Ready'}</Text>
                  </View>
                );
              })}
            </View>
            <Text style={styles.logText}>{meta.lastLog} • ACCI OS v1.4.0</Text>
          </SurfaceCard>
        </ScrollView>
      )}

      {/* FULL-SCREEN EYE-COMFORT VIRTUALIZED MARKDOWN READER MODAL */}
      <Modal
        visible={Boolean(activeNote)}
        animationType="slide"
        onRequestClose={() => setActiveNote(null)}
      >
        {activeNote && (
          <MarkdownReader
            title={activeNote.title}
            subjectLabel={subMap.get(activeNote.subjectId)?.shortName ?? 'Study Note'}
            markdownBody={activeNote.markdownBody}
            photos={activeNotePhotos}
            initialPaperMode={meta.defaultPaperMode}
            onClose={() => setActiveNote(null)}
            onCapturePhoto={() => onCapturePhoto('note', activeNote.id, 'camera')}
          />
        )}
      </Modal>

      {/* NATIVE MODAL: QUICK OFFLINE NOTE COMPOSER */}
      <Modal
        visible={composerOpen}
        animationType="slide"
        transparent
        onRequestClose={() => setComposerOpen(false)}
      >
        <View style={styles.backdrop}>
          <View style={styles.sheet}>
            <View style={styles.handle} />
            <Text style={styles.modalTitle}>New Offline Classroom Note</Text>
            <ScrollView
              horizontal
              showsHorizontalScrollIndicator={false}
              contentContainerStyle={{ gap: 6 }}
            >
              {db.subjects.map((sub) => {
                const active = composerSubId === sub.id;
                return (
                  <Pressable
                    key={sub.id}
                    onPress={() => setComposerSubId(sub.id)}
                    style={[styles.subChip, active && styles.subChipActive]}
                  >
                    <Text style={[styles.subChipText, active && styles.subChipTextActive]}>
                      {sub.shortName}
                    </Text>
                  </Pressable>
                );
              })}
            </ScrollView>
            <TextInput
              value={newTitle}
              onChangeText={setNewTitle}
              placeholder="Note title (e.g., Digital Electronics K-Map Shortcuts)"
              placeholderTextColor={COLORS.inkSubtle}
              style={sharedStyles.input}
            />
            <TextInput
              value={newBody}
              onChangeText={setNewBody}
              placeholder="Write key formulas, points, or exam questions..."
              placeholderTextColor={COLORS.inkSubtle}
              multiline
              numberOfLines={5}
              style={[sharedStyles.input, { minHeight: 110, textAlignVertical: 'top' }]}
            />
            <View style={{ flexDirection: 'row', gap: 10 }}>
              <PrimaryButton
                label="Cancel"
                variant="outline"
                onPress={() => setComposerOpen(false)}
                style={{ flex: 0.7 }}
              />
              <PrimaryButton
                label="Save Offline"
                variant="moss"
                onPress={saveQuickNote}
                style={{ flex: 1.3 }}
              />
            </View>
          </View>
        </View>
      </Modal>
    </View>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1 },
  topSwitch: { paddingHorizontal: 16, paddingTop: 12, paddingBottom: 8 },
  railWrap: {
    flexShrink: 0,
    height: 50,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.border,
    backgroundColor: COLORS.subtleSurface,
    justifyContent: 'center',
  },
  railContent: { paddingHorizontal: 16, alignItems: 'center', gap: 8 },
  subChip: {
    paddingHorizontal: 12,
    paddingVertical: 7,
    borderRadius: RADIUS.pill,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.surface,
  },
  subChipActive: { backgroundColor: COLORS.moss, borderColor: COLORS.moss },
  subChipText: { fontSize: 12, fontWeight: '700', color: COLORS.inkSecondary },
  subChipTextActive: { color: '#FFFFFF' },
  content: { padding: 16, paddingTop: 12, gap: 12, paddingBottom: 32 },
  searchRow: { flexDirection: 'row', gap: 8 },
  searchBox: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    backgroundColor: COLORS.surface,
    borderRadius: RADIUS.md,
    borderWidth: 1,
    borderColor: COLORS.border,
    paddingHorizontal: 12,
    height: 44,
  },
  searchInput: { flex: 1, fontSize: 13, color: COLORS.ink },
  addBtn: {
    height: 44,
    paddingHorizontal: 14,
    borderRadius: RADIUS.md,
    backgroundColor: COLORS.moss,
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
  },
  addBtnText: { fontSize: 13, fontWeight: '700', color: '#FFFFFF' },
  noteCard: { gap: 6 },
  noteMeta: { flexDirection: 'row', flexWrap: 'wrap', gap: 6 },
  noteTitle: { fontSize: 14, fontWeight: '700', lineHeight: 20, color: COLORS.ink },
  noteFoot: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginTop: 2 },
  noteMetaText: { fontSize: 11, color: COLORS.inkMuted, ...TABULAR_NUMS },
  sgpaRow: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', gap: 8 },
  sgpaHero: { fontSize: 28, fontWeight: '700', color: COLORS.ink, ...TABULAR_NUMS },
  courseHead: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    justifyContent: 'space-between',
    gap: 10,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.borderMuted,
    paddingBottom: 10,
  },
  courseCode: { fontSize: 11, fontWeight: '700', color: COLORS.moss },
  assessRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: 10,
  },
  assessTitle: { fontSize: 13, fontWeight: '600', color: COLORS.inkBody },
  stepper: { flexDirection: 'row', alignItems: 'center', gap: 8 },
  stepBtn: {
    width: 32,
    height: 32,
    borderRadius: RADIUS.sm,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.subtleSurface,
    alignItems: 'center',
    justifyContent: 'center',
  },
  stepVal: { minWidth: 46, textAlign: 'center', fontSize: 12, fontWeight: '700', color: COLORS.ink, ...TABULAR_NUMS },
  fieldGroup: { gap: 5 },
  semGrid: { flexDirection: 'row', flexWrap: 'wrap', gap: 8 },
  semBox: {
    width: '31%',
    flexGrow: 1,
    paddingVertical: 10,
    borderRadius: RADIUS.md,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.subtleSurface,
    alignItems: 'center',
    gap: 2,
  },
  semTitle: { fontSize: 13, fontWeight: '700', color: COLORS.ink },
  logText: { fontSize: 11, color: COLORS.inkMuted, lineHeight: 16 },
  accountBanner: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: 10,
    padding: 12,
    borderRadius: RADIUS.md,
    borderWidth: 1,
    borderColor: COLORS.mossBorder,
    backgroundColor: COLORS.mossBg,
  },
  batchPill: {
    flex: 1,
    height: 34,
    borderRadius: RADIUS.sm,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.subtleSurface,
    alignItems: 'center',
    justifyContent: 'center',
  },
  batchText: { fontSize: 12, fontWeight: '700', color: COLORS.inkSecondary },
  errorBox: {
    padding: 10,
    borderRadius: RADIUS.sm,
    borderWidth: 1,
    borderColor: COLORS.brickBorder,
    backgroundColor: COLORS.brickBg,
  },
  errorText: { fontSize: 12, color: COLORS.brick },
  successBox: {
    padding: 10,
    borderRadius: RADIUS.sm,
    borderWidth: 1,
    borderColor: COLORS.mossBorder,
    backgroundColor: COLORS.mossBg,
  },
  successText: { fontSize: 12, color: COLORS.moss },
  warnBox: {
    padding: 10,
    borderRadius: RADIUS.sm,
    borderWidth: 1,
    borderColor: COLORS.ochreBorder,
    backgroundColor: COLORS.ochreBg,
  },
  warnText: { fontSize: 12, color: COLORS.ochre, lineHeight: 17 },
  modalTitle: { fontSize: 15, fontWeight: '700', color: COLORS.ink },
  profileHeroRow: { flexDirection: 'row', alignItems: 'center', gap: 12 },
  avatarCircle: {
    width: 54,
    height: 54,
    borderRadius: 16,
    alignItems: 'center',
    justifyContent: 'center',
  },
  avatarInitials: { fontSize: 18, fontWeight: '800', color: '#FFFFFF' },
  profileName: { fontSize: 16, fontWeight: '800', color: COLORS.ink },
  snapGrid: { flexDirection: 'row', flexWrap: 'wrap', gap: 8 },
  snapBox: {
    width: '47%',
    flexGrow: 1,
    padding: 10,
    borderRadius: RADIUS.md,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.subtleSurface,
    gap: 3,
  },
  snapVal: { fontSize: 14, fontWeight: '800', color: COLORS.ink, ...TABULAR_NUMS },
  colorDot: {
    width: 28,
    height: 28,
    borderRadius: 14,
    borderWidth: 2,
    borderColor: 'transparent',
  },
  colorDotActive: {
    borderColor: COLORS.ink,
    transform: [{ scale: 1.12 }],
  },
  toggleRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: 10,
    padding: 12,
    borderRadius: RADIUS.md,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.subtleSurface,
  },
  resetLinkRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 6,
    paddingVertical: 8,
  },
  backdrop: { flex: 1, backgroundColor: 'rgba(28, 25, 23, 0.45)', justifyContent: 'flex-end' },
  sheet: {
    backgroundColor: COLORS.surface,
    borderTopLeftRadius: RADIUS.xl,
    borderTopRightRadius: RADIUS.xl,
    padding: 20,
    gap: 12,
  },
  handle: { alignSelf: 'center', width: 40, height: 4, borderRadius: 2, backgroundColor: COLORS.border },
});
