import React, { useState } from 'react';
import { Image, Pressable, StyleSheet, Text, View } from 'react-native';
import { SafeAreaProvider, useSafeAreaInsets } from 'react-native-safe-area-context';
import { StatusBar } from 'expo-status-bar';
import { Ionicons } from '@expo/vector-icons';
import { useMobileStore } from './src/store/useMobileStore';
import { HomeScreen } from './src/screens/HomeScreen';
import { SyllabusScreen } from './src/screens/SyllabusScreen';
import { CetArenaScreen } from './src/screens/CetArenaScreen';
import { LabsScreen } from './src/screens/LabsScreen';
import { NotesSyncScreen } from './src/screens/NotesSyncScreen';
import { LaunchSplash } from './src/components/LaunchSplash';
import { AuthGate } from './src/components/AuthGate';
import { FacultyAppShell } from './src/components/faculty/FacultyAppShell';
import { COLORS, RADIUS, TABULAR_NUMS } from './src/theme/tokens';
import { hapticLight } from './src/utils/haptics';

type TabKey = 'home' | 'syllabus' | 'cet' | 'labs' | 'notes';

const TABS: {
  id: TabKey;
  label: string;
  icon: keyof typeof Ionicons.glyphMap;
  activeIcon: keyof typeof Ionicons.glyphMap;
}[] = [
  { id: 'home', label: 'Home', icon: 'grid-outline', activeIcon: 'grid' },
  { id: 'syllabus', label: 'Syllabus', icon: 'book-outline', activeIcon: 'book' },
  { id: 'cet', label: '4-Option', icon: 'checkbox-outline', activeIcon: 'checkbox' },
  { id: 'labs', label: 'Labs', icon: 'flask-outline', activeIcon: 'flask' },
  { id: 'notes', label: 'Notes', icon: 'document-text-outline', activeIcon: 'document-text' },
];

function AppShell() {
  const insets = useSafeAreaInsets();
  const store = useMobileStore();
  const [tab, setTab] = useState<TabKey>('home');
  const [cetInitialMode, setCetInitialMode] = useState<'sprint' | 'exam'>('sprint');
  const [notesSubTab, setNotesSubTab] = useState<'notes' | 'marks' | 'sync'>('notes');

  const totalPending = store.pendingCounts.dirtyRows + store.pendingCounts.pendingPhotos;

  const handleNavigate = (nextTab: 'syllabus' | 'cet' | 'labs' | 'notes', sub?: string) => {
    hapticLight();
    if (nextTab === 'cet' && (sub === 'sprint' || sub === 'exam')) {
      setCetInitialMode(sub);
    }
    if (nextTab === 'notes' && (sub === 'notes' || sub === 'marks' || sub === 'sync')) {
      setNotesSubTab(sub);
    }
    setTab(nextTab);
  };

  // Mandatory Auth Gate for brand-new / signed-out users when Firebase is configured
  if (store.cloudReady && !store.authReady) {
    return (
      <View style={[styles.root, { justifyContent: 'center', alignItems: 'center' }]}>
        <StatusBar style="dark" backgroundColor={COLORS.canvas} />
        <Text style={styles.brandSub}>Preparing ACCI OS workspace...</Text>
        {store.meta.showLaunchSplash !== false && <LaunchSplash />}
      </View>
    );
  }

  if (store.cloudReady && store.authReady && !store.authUser) {
    return (
      <View style={styles.root}>
        <StatusBar style="dark" backgroundColor={COLORS.canvas} />
        <AuthGate
          defaultBatch={store.meta.selectedBatch}
          authBusy={store.authBusy}
          authError={store.authError}
          isOnline={store.isOnline}
          onSignIn={store.signIn}
          onSignUp={store.signUp}
          onSendReset={store.sendReset}
        />
        {store.meta.showLaunchSplash !== false && <LaunchSplash />}
      </View>
    );
  }

  if (
    store.authUser &&
    (store.userRole === 'teacher' ||
      (store.userRole === 'admin' && store.viewMode === 'faculty'))
  ) {
    return (
      <View style={styles.root}>
        <FacultyAppShell
          db={store.db}
          authUser={store.authUser}
          roleGrant={store.roleGrant}
          isOnline={store.isOnline}
          isAdminPreview={store.userRole === 'admin'}
          studentCohort={store.studentCohort}
          facultyLoading={store.facultyLoading}
          classNotices={store.classNotices}
          onRefresh={() => {
            void store.refreshFacultyCohort();
            void store.refreshClassNotices();
          }}
          onPublishNotice={store.submitClassNotice}
          onDeleteNotice={store.removeClassNotice}
          onTrackFacultyAction={store.trackFacultyAction}
          onExitFacultyPreview={
            store.userRole === 'admin' ? () => store.setViewMode('student') : undefined
          }
          onSignOut={store.signOut}
        />
        {store.meta.showLaunchSplash !== false && <LaunchSplash />}
      </View>
    );
  }

  return (
    <View style={[styles.root, { paddingTop: insets.top }]}>
      <StatusBar style="dark" backgroundColor={COLORS.rail} />

      {/* Warm Parchment Studio Top Header */}
      <View style={styles.header}>
        <View style={styles.brandRow}>
          <View style={styles.brandBadge}>
            <Image
              source={require('./assets/brand-logo.png')}
              style={styles.brandLogo}
              resizeMode="contain"
            />
          </View>
          <View style={{ flex: 1 }}>
            <Text style={styles.brandTitle} numberOfLines={1}>
              ACCI OS
            </Text>
            <View style={styles.statusRow}>
              <View
                style={[
                  styles.statusDot,
                  { backgroundColor: store.isOnline ? COLORS.moss : COLORS.clay },
                ]}
              />
              <Text style={styles.brandSub} numberOfLines={1}>
                FY Sem I • Batch {store.meta.selectedBatch} • {store.isOnline ? 'Online' : 'Offline'}
                {totalPending > 0 ? ` • ${totalPending} queued` : ''}
              </Text>
            </View>
          </View>
        </View>

        <Pressable
          disabled={store.isSyncing}
          onPress={() => {
            hapticLight();
            void store.syncNow();
          }}
          style={({ pressed }) => [
            styles.syncBtn,
            pressed && { opacity: 0.85 },
            store.isSyncing && { opacity: 0.6 },
          ]}
        >
          <Ionicons name="sync-outline" size={14} color="#FFFFFF" />
          <Text style={styles.syncBtnText}>{store.isSyncing ? 'Syncing' : 'Sync'}</Text>
        </Pressable>
      </View>

      {/* Active Screen Body */}
      <View style={styles.body}>
        {tab === 'home' && (
          <HomeScreen
            db={store.db}
            selectedBatch={store.meta.selectedBatch}
            isSyncing={store.isSyncing}
            pendingRows={store.pendingCounts.dirtyRows}
            pendingPhotos={store.pendingCounts.pendingPhotos}
            classNotices={store.classNotices}
            onRefreshSync={() => void store.syncNow()}
            onLogAttendance={store.logAttendance}
            onUndoPtAttendance={store.undoLastPtAttendance}
            onIncrementIks={store.incrementIks}
            onCapturePhoto={() => {
              const firstNoteId = store.db.notes[0]?.id ?? 'note-general';
              void store.captureOfflinePhoto('note', firstNoteId, 'camera', 'Quick whiteboard capture');
            }}
            onNavigate={handleNavigate}
          />
        )}

        {tab === 'syllabus' && (
          <SyllabusScreen
            db={store.db}
            isOnline={store.isOnline}
            onCycleTopic={store.cycleTopicStatus}
            onSampleVideoProgress={store.recordVideoWatchSample}
            onAddQuickNote={store.addQuickNote}
          />
        )}

        {tab === 'cet' && (
          <CetArenaScreen
            db={store.db}
            deviceId={store.meta.deviceId}
            initialMode={cetInitialMode}
            onRecordQuickMcq={store.recordQuickMcq}
            onRecordCetAttempt={store.recordCetAttempt}
            onToggleBookmark={store.toggleBookmarkMcq}
          />
        )}

        {tab === 'labs' && (
          <LabsScreen
            db={store.db}
            onUpdateLab={store.updateLab}
            onCaptureLabPhoto={(labId) =>
              void store.captureOfflinePhoto('lab_assignment', labId, 'camera', 'Lab workbook proof')
            }
          />
        )}

        {tab === 'notes' && (
          <NotesSyncScreen
            db={store.db}
            meta={store.meta}
            isOnline={store.isOnline}
            isSyncing={store.isSyncing}
            pendingRows={store.pendingCounts.dirtyRows}
            pendingPhotos={store.pendingCounts.pendingPhotos}
            authUser={store.authUser}
            authBusy={store.authBusy}
            authError={store.authError}
            profileSaving={store.profileSaving}
            cloudReady={store.cloudReady}
            initialSubTab={notesSubTab}
            onAddNote={store.addQuickNote}
            onCapturePhoto={(ownerType, ownerId, src) =>
              void store.captureOfflinePhoto(ownerType, ownerId, src)
            }
            onUpdateMarks={store.updateMarks}
            onSignIn={store.signIn}
            onSignUp={store.signUp}
            onSendReset={store.sendReset}
            onSignOut={store.signOut}
            onSyncNow={() => void store.syncNow()}
            onUpdateProfile={store.updateStudentProfile}
          />
        )}
      </View>

      {/* Native 5-Tab Bottom Navigation Bar */}
      <View style={[styles.tabBar, { paddingBottom: Math.max(insets.bottom, 8) }]}>
        {TABS.map((item) => {
          const active = tab === item.id;
          return (
            <Pressable
              key={item.id}
              onPress={() => {
                hapticLight();
                setTab(item.id);
              }}
              style={styles.tabItem}
            >
              <View style={[styles.tabPill, active && styles.tabPillActive]}>
                <Ionicons
                  name={active ? item.activeIcon : item.icon}
                  size={19}
                  color={active ? COLORS.moss : COLORS.inkMuted}
                />
              </View>
              <Text style={[styles.tabLabel, active && styles.tabLabelActive]} numberOfLines={1}>
                {item.label}
              </Text>
            </Pressable>
          );
        })}
      </View>

      {/* Rich Animated ACCI OS Launch Splash Overlay */}
      {store.meta.showLaunchSplash !== false && <LaunchSplash />}
    </View>
  );
}

export default function App() {
  return (
    <SafeAreaProvider>
      <AppShell />
    </SafeAreaProvider>
  );
}

const styles = StyleSheet.create({
  root: {
    flex: 1,
    backgroundColor: COLORS.canvas,
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: 12,
    paddingHorizontal: 16,
    paddingVertical: 12,
    backgroundColor: COLORS.rail,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.border,
  },
  brandRow: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    gap: 10,
  },
  brandBadge: {
    width: 36,
    height: 36,
    borderRadius: 10,
    backgroundColor: COLORS.subtleSurface,
    borderWidth: 1,
    borderColor: COLORS.border,
    padding: 5,
    alignItems: 'center',
    justifyContent: 'center',
  },
  brandLogo: {
    width: '100%',
    height: '100%',
  },
  brandTitle: {
    fontSize: 15,
    fontWeight: '700',
    color: COLORS.ink,
  },
  statusRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 5,
    marginTop: 1,
  },
  statusDot: {
    width: 6,
    height: 6,
    borderRadius: 3,
  },
  brandSub: {
    fontSize: 11,
    color: COLORS.inkMuted,
    ...TABULAR_NUMS,
  },
  syncBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 5,
    paddingHorizontal: 12,
    height: 36,
    borderRadius: RADIUS.sm,
    backgroundColor: COLORS.moss,
  },
  syncBtnText: {
    fontSize: 12,
    fontWeight: '700',
    color: '#FFFFFF',
  },
  body: {
    flex: 1,
  },
  tabBar: {
    flexDirection: 'row',
    backgroundColor: COLORS.subtleSurface,
    borderTopWidth: 1,
    borderTopColor: COLORS.border,
    paddingTop: 6,
    paddingHorizontal: 6,
  },
  tabItem: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    gap: 3,
    minHeight: 48,
  },
  tabPill: {
    paddingHorizontal: 14,
    paddingVertical: 4,
    borderRadius: RADIUS.pill,
  },
  tabPillActive: {
    backgroundColor: COLORS.mossBg,
  },
  tabLabel: {
    fontSize: 10,
    fontWeight: '600',
    color: COLORS.inkMuted,
  },
  tabLabelActive: {
    color: COLORS.moss,
    fontWeight: '700',
  },
});
