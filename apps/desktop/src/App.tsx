import { useEffect, useState } from 'react';
import {
  Award,
  BookOpen,
  FileText,
  FlaskConical,
  LayoutDashboard,
  RefreshCw,
  Search,
  Timer,
  UserCircle2,
} from 'lucide-react';
import { useAppStore } from './store/useAppStore';
import { DashboardView } from './components/DashboardView';
import { SyllabusView } from './components/SyllabusView';
import { LabsVivaView } from './components/LabsVivaView';
import { CetArenaView } from './components/CetArenaView';
import { NotesView } from './components/NotesView';
import { MarksSgpaView } from './components/MarksSgpaView';
import { SyncCenterView } from './components/SyncCenterView';
import { CommandPalette } from './components/ui/CommandPalette';
import { LaunchSplash } from './components/LaunchSplash';
import { AuthGate } from './components/AuthGate';
import { FacultyAppShell } from './components/faculty/FacultyAppShell';

const NAV_GROUPS = [
  {
    heading: 'Study Workspace',
    items: [
      { id: 'dashboard', label: 'Overview', icon: LayoutDashboard },
      { id: 'syllabus', label: 'Syllabus & Topics', icon: BookOpen },
      { id: 'labs', label: 'Lab Workbooks', icon: FlaskConical },
      { id: 'notes', label: 'Notes Library', icon: FileText },
    ],
  },
  {
    heading: 'Practice & Grades',
    items: [
      { id: 'cet', label: '4-Option Questions', icon: Timer },
      { id: 'marks', label: 'Marks & SGPA', icon: Award },
    ],
  },
  {
    heading: 'Account & Profile',
    items: [{ id: 'sync', label: 'Profile & Sync', icon: UserCircle2 }],
  },
];

const ALL_NAV = NAV_GROUPS.flatMap((g) => g.items);

export default function App() {
  const [tab, setTab] = useState('dashboard');
  const [paletteOpen, setPaletteOpen] = useState(false);
  const store = useAppStore();

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        setPaletteOpen((v) => !v);
      } else if (e.key === 'Escape') {
        setPaletteOpen(false);
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, []);

  const activeLabel = ALL_NAV.find((n) => n.id === tab)?.label ?? 'Overview';
  const totalPending = store.pendingCounts.dirtyRows + store.pendingCounts.pendingPhotos;

  // Mandatory Auth Gate for brand-new / signed-out users when Firebase is configured
  if (store.cloudReady && !store.authReady) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#F6F4EF] text-[#1C1917]">
        {store.meta.showLaunchSplash !== false && <LaunchSplash />}
        <div className="text-xs font-medium text-[#78716C]">Preparing ACCI OS workspace...</div>
      </div>
    );
  }

  if (store.cloudReady && store.authReady && !store.authUser) {
    return (
      <>
        {store.meta.showLaunchSplash !== false && <LaunchSplash />}
        <AuthGate
          defaultBatch={store.meta.selectedBatch}
          authBusy={store.authBusy}
          authError={store.authError}
          isOnline={store.isOnline}
          onSignIn={store.signIn}
          onSignUp={store.signUp}
          onSendReset={store.sendReset}
        />
      </>
    );
  }

  // Dedicated Role-Based Teacher Shell (ACCI OS • Faculty Desk)
  if (
    store.authUser &&
    (store.userRole === 'teacher' ||
      (store.userRole === 'admin' && store.viewMode === 'faculty'))
  ) {
    return (
      <>
        {store.meta.showLaunchSplash !== false && <LaunchSplash />}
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
          onSendReset={store.sendReset}
          onSignOut={store.signOut}
        />
      </>
    );
  }

  return (
    <div className="flex h-full overflow-hidden bg-[#F6F4EF] text-[#1C1917]">
      {store.meta.showLaunchSplash !== false && <LaunchSplash />}
      {/* Fixed 248px Warm Parchment Studio Sidebar */}
      <aside className="hidden h-full w-[248px] shrink-0 flex-col border-r border-[#E6E1D6] bg-[#EFECE4] px-3.5 py-5 md:flex">
        <div className="mb-6 flex items-center gap-3 px-2">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-[#E6E1D6] bg-[#FAF8F4] p-1.5">
            <img
              src="./brand-logo.png"
              alt="ACCI OS Logo"
              className="h-full w-full object-contain"
            />
          </div>
          <div className="min-w-0">
            <h1 className="truncate text-sm font-bold tracking-tight text-[#1C1917]">
              ACCI OS
            </h1>
            <p className="truncate text-[11px] text-[#78716C]">
              Garware • {store.meta.division || 'Div A'} • {store.meta.selectedBatch}
            </p>
          </div>
        </div>

        <nav className="flex-1 space-y-5">
          {NAV_GROUPS.map((group) => (
            <div key={group.heading}>
              <div className="mb-1.5 px-2.5 text-[10px] font-semibold uppercase tracking-[0.08em] text-[#8A8279]">
                {group.heading}
              </div>
              <div className="space-y-0.5">
                {group.items.map((item) => {
                  const Icon = item.icon;
                  const active = tab === item.id;
                  return (
                    <button
                      key={item.id}
                      onClick={() => setTab(item.id)}
                      className={`flex w-full items-center gap-2.5 rounded-lg px-2.5 py-2 text-[13px] font-medium transition ${
                        active
                          ? 'bg-white text-[#1C1917] shadow-[0_1px_2px_rgba(28,25,23,0.06)] ring-1 ring-[#E6E1D6]'
                          : 'text-[#57534E] hover:bg-[#E7E3D9] hover:text-[#1C1917]'
                      }`}
                    >
                      <Icon
                        className={`h-4 w-4 ${active ? 'text-[#2D4F38]' : 'text-[#78716C]'}`}
                      />
                      <span>{item.label}</span>
                    </button>
                  );
                })}
              </div>
            </div>
          ))}
        </nav>

        <button
          onClick={() => setTab('sync')}
          className="mt-4 w-full rounded-xl border border-[#E6E1D6] bg-[#FAF8F4] p-3 text-left text-xs transition hover:border-[#C7DBC9]"
        >
          <div className="flex items-center justify-between">
            <span className="truncate font-semibold text-[#1C1917]">
              {store.authUser ? store.authUser.displayName : 'Local Profile'}
            </span>
            <span className="inline-flex shrink-0 items-center gap-1.5 font-semibold text-[#2D4F38]">
              <span
                className={`h-1.5 w-1.5 rounded-full ${
                  store.isOnline ? 'bg-[#2D4F38]' : 'bg-[#B2542D]'
                }`}
              />
              Batch {store.meta.selectedBatch}
            </span>
          </div>
          <p className="mt-1 truncate text-[11px] text-[#78716C] tabular-nums">
            {totalPending === 0
              ? store.authUser
                ? store.authUser.email
                : 'All changes saved locally'
              : `${store.pendingCounts.dirtyRows} edits • ${store.pendingCounts.pendingPhotos} photos queued`}
          </p>
        </button>
      </aside>

      {/* Main Content Area — fixed header + inner scroll frame so Maximized video covers 100% */}
      <div className="flex min-h-0 min-w-0 flex-1 flex-col overflow-hidden">
        {/* Clean 56px Fixed Top Bar */}
        <header className="z-20 flex h-14 shrink-0 items-center justify-between gap-4 border-b border-[#E6E1D6] bg-[#F6F4EF]/95 px-6 backdrop-blur-md">
          <div className="flex items-center gap-2.5">
            <h2 className="text-[15px] font-bold tracking-tight text-[#1C1917]">{activeLabel}</h2>
            <span className="hidden rounded-md border border-[#E6E1D6] bg-white px-2 py-0.5 text-[11px] font-medium text-[#57534E] sm:inline">
              3-Year BCA • Semester I (2026–27)
            </span>
          </div>

          <div className="flex items-center gap-2.5">
            {store.userRole === 'admin' && (
              <button
                onClick={() => {
                  store.setViewMode('faculty');
                  void store.refreshFacultyCohort();
                }}
                className="rounded-lg border border-[#D4DFEA] bg-[#EDF3F7] px-3 py-1.5 text-xs font-semibold text-[#1E3A4C] hover:bg-[#DCE9F1]"
              >
                Faculty Desk
              </button>
            )}
            <button
              onClick={() => setPaletteOpen(true)}
              className="inline-flex items-center gap-2 rounded-lg border border-[#E6E1D6] bg-white px-3 py-1.5 text-xs text-[#78716C] shadow-[0_1px_1px_rgba(28,25,23,0.03)] transition hover:border-[#D6CFC2] hover:text-[#1C1917]"
            >
              <Search className="h-3.5 w-3.5" />
              <span className="hidden sm:inline">Search syllabus, notes, labs...</span>
              <kbd className="rounded border border-[#E6E1D6] bg-[#FAF8F4] px-1.5 py-0.5 font-mono text-[10px] text-[#78716C]">
                Ctrl K
              </kbd>
            </button>

            <button
              disabled={store.isSyncing}
              onClick={() => void store.syncNow()}
              className="inline-flex items-center gap-1.5 rounded-lg bg-[#2D4F38] px-3.5 py-1.5 text-xs font-semibold text-white shadow-[0_1px_2px_rgba(28,25,23,0.08)] transition hover:bg-[#223D2B] disabled:opacity-50"
            >
              <RefreshCw className={`h-3.5 w-3.5 ${store.isSyncing ? 'animate-spin' : ''}`} />
              <span>{store.isSyncing ? 'Syncing' : 'Sync Now'}</span>
            </button>
          </div>
        </header>

        {/* Compact Narrow-Screen Navigation Strip */}
        <div className="flex gap-1 overflow-x-auto border-b border-[#E6E1D6] bg-[#EFECE4] px-4 py-2 md:hidden">
          {ALL_NAV.map((item) => (
            <button
              key={item.id}
              onClick={() => setTab(item.id)}
              className={`shrink-0 rounded-md px-3 py-1.5 text-xs font-medium ${
                tab === item.id ? 'bg-white text-[#1C1917] shadow-sm' : 'text-[#57534E]'
              }`}
            >
              {item.label}
            </button>
          ))}
        </div>

        {/* Inner Scrolling Workspace Canvas */}
        <div className="min-h-0 flex-1 overflow-y-auto">
          <main className="mx-auto w-full max-w-[1320px] px-6 py-6">
          {tab === 'dashboard' && (
            <DashboardView
              db={store.db}
              selectedBatch={store.meta.selectedBatch}
              division={store.meta.division || 'Div A'}
              targetSgpa={store.meta.targetSgpa || 9.0}
              pendingRows={store.pendingCounts.dirtyRows}
              pendingPhotos={store.pendingCounts.pendingPhotos}
              classNotices={store.classNotices}
              onNavigate={setTab}
              onSyncNow={() => void store.syncNow()}
              onUpdatePortal={(id, lessons) => store.updatePortalLessons(id, lessons)}
              onLogAttendance={store.logAttendance}
              onUndoPtAttendance={store.undoLastPtAttendance}
            />
          )}
          {tab === 'syllabus' && (
            <SyllabusView
              db={store.db}
              isOnline={store.isOnline}
              onUpdateTopic={store.updateTopicStatus}
              onSampleVideoProgress={store.recordVideoWatchSample}
              onUpsertNote={store.upsertNote}
            />
          )}
          {tab === 'labs' && (
            <LabsVivaView
              db={store.db}
              onUpdateLab={store.updateLabAssignment}
              onAttachPhoto={store.attachFileOffline}
            />
          )}
          {tab === 'cet' && (
            <CetArenaView
              db={store.db}
              deviceId={store.meta.deviceId}
              onRecordAttempt={store.recordCetAttempt}
              onQuickAnswer={store.recordQuickMcqAnswer}
              onToggleBookmark={store.toggleMcqBookmark}
              onAddCustomMcq={store.addCustomMcq}
            />
          )}
          {tab === 'notes' && (
            <NotesView
              db={store.db}
              defaultPaperMode={store.meta.defaultPaperMode}
              onUpsertNote={store.upsertNote}
              onAttachPhoto={store.attachFileOffline}
            />
          )}
          {tab === 'marks' && (
            <MarksSgpaView db={store.db} onUpdateMarks={store.updateAssessmentMarks} />
          )}
          {tab === 'sync' && (
            <SyncCenterView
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
              onSignIn={store.signIn}
              onSignUp={store.signUp}
              onSendReset={store.sendReset}
              onSignOut={store.signOut}
              onSyncNow={() => void store.syncNow()}
              onImportPack={store.importPackJson}
              onUpdateProfile={store.updateStudentProfile}
            />
          )}
          </main>
        </div>
      </div>

      <CommandPalette
        open={paletteOpen}
        db={store.db}
        onClose={() => setPaletteOpen(false)}
        onJump={(nextTab) => {
          setTab(nextTab);
          setPaletteOpen(false);
        }}
      />
    </div>
  );
}
