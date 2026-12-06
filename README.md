<div align="center">

<img src="apps/desktop/public/brand-logo.png" alt="ACCI OS Logo" width="84" height="84" />

# ACCI OS

**Offline-First Academic Operating System for Windows & Android**  
Built for the **3-Year B.C.A. (Science)** Degree — **MES Abasaheb Garware College, Pune** *(Semesters 1–6)*

[![Version](https://img.shields.io/badge/release-v1.5.1-2D4F38?style=for-the-badge)](https://github.com/ursabastin/ACCI-OS/releases)
[![Platforms](https://img.shields.io/badge/platforms-Windows%20.exe%20%7C%20Android%20.apk-B2542D?style=for-the-badge)](#4-build--packaging)
[![Focus Lectures](https://img.shields.io/badge/focus%20lectures-110%20Verified-1E3A4C?style=for-the-badge)](#v151--hardened-focus-lectures-faculty-desk--acci-os-pulse)
[![Offline Visuals](https://img.shields.io/badge/offline%20visuals-151%20WebP-9A6B16?style=for-the-badge)](#visual-learning-engine-151-offline-visuals)
[![Question Bank](https://img.shields.io/badge/verified%20MCQs-1%2C040%20%2850%20Mocks%29-365369?style=for-the-badge)](#semester-i-complete-curriculum-coverage)
[![Cloud Sync](https://img.shields.io/badge/sync-Firebase%20Spark%20%28%240%2Fmo%29-2D4F38?style=for-the-badge)](#architecture--offline-first-dual-sync)

</div>

---

## Why ACCI OS?

College life happens offline — in classrooms without signal, in afternoon practical labs, and on commutes — yet academic progress gets scattered across PDFs, slides, notebooks, and separate devices.

**ACCI OS** unifies the entire **3-Year B.C.A. (Science)** workflow into one calm, **Warm-Ground Editorial** workspace (`#F6F4EF` linen, `#EFECE4` parchment, `#2D4F38` Deep Forest Moss, `#B2542D` Terracotta):

- **100% Offline-First:** Every note, diagram, photograph, lab workbook, viva Q&A, SGPA simulator, and 4-option mock test works with zero internet.
- **Private Cross-Device Sync (`$0` Firebase Spark):** Sign in once on Windows & Android — notes, compressed whiteboard/workbook photos, marks, P.E. attendance, and your practical batch (`B1`–`B6`) stay identical automatically.
- **Visual-First Memory Architecture:** Built for visual, place-, and emotion-anchored learning — **151 bundled offline WebP diagrams & real-world photographs** embedded directly inside notes, lab workbooks, and questions.

---

## `v1.5.1` — Hardened Focus Lectures, Faculty Desk & ACCI OS Pulse

ACCI OS ships as one unified ecosystem covering **Students**, **Faculty**, and the **Founder/Admin**:

- **110 Verified In-App Focus Video Lectures (`0` broken / `0` server storage):** Every Semester I academic topic across all 7 graded subjects maps to an oEmbed-verified YouTube lecture played directly inside ACCI OS (served on a local loopback HTTP origin in Windows Electron and `https://appassets.androidplatform.net` in Android WebView):
  - **Hard `1×` Playback Lock & `250ms` Anti-Skip Watchdog:** Fast-forwarding ahead of watched time is clamped back with a live toast, `-10s` / `-30s` and rewind-only scrubbing are always allowed, and verified completion unlocks at **`>= 95%`**.
  - **Zero YouTube Distractions:** Non-interactive iframe (`pointer-events: none`) paired with a calm opaque pause veil (`bg-[#141412]/95`) completely hides YouTube's Share bar, watermark, title links, and pause-screen recommendations.
  - **Persistent Window Modes (`Min` / `Expand` / `Max` / Mobile `Rotate`):** Switch between minimized audio/controls, normal, desktop theater, and full-screen focus with **zero video reloads**, plus **Pin Note** timestamp capture, Embed Error (`101`/`150`) inline recovery, Android API 35 safe-area insets + uninterrupted rotation, and a unified **ACCI OS 5-petal Offline Logo Card** when offline.
- **Role-Based `ACCI OS • Faculty Desk` Shell (`#1E3A4C` Deep Academic Slate + `#9A6B16` Brass):** Allowlisted faculty sign into the same Windows/Android app and enter a dedicated 5-module Faculty workspace (**Class Pulse**, **Students & Batches B1–B6**, **Teaching & Labs + Verified Printed Workbook Errata**, **Official Class Notices & Deadlines**, and **Classroom Projector Curriculum Mode**) with zero access to private student notes or photos.
- **Standalone Founder Analytics App (`apps/admin-analytics` — `ACCI OS Pulse`):** Separate Windows-only Electron app locked strictly to `role_grants/{email}.role == 'admin'` with real-time division KPIs, student explorer, teacher activity oversight, 1-click teacher approval/pause/revocation, notice moderation, and CSV/JSON export.

<table>
  <tr>
    <td width="50%">
      <img src="docs/screenshots/v15_desktop_video_online.png" alt="Desktop Focus Video Player with Anti-Skip Toast" />
      <p align="center"><sub><b>In-App Focus Video Player (Desktop)</b> — Hard <code>1×</code> anti-skip guard, opaque pause veil, persistent <code>Min / Expand / Max</code> modes &amp; <code>Pin Note</code>.</sub></p>
    </td>
    <td width="50%">
      <img src="docs/screenshots/v15_admin_pulse_login.png" alt="Standalone ACCI OS Pulse Founder Login" />
      <p align="center"><sub><b>ACCI OS Pulse (Standalone Windows App)</b> — Founder-only analytics, teacher activity logs &amp; role access management console.</sub></p>
    </td>
  </tr>
</table>

---

## Core App Visual Tour

### Windows Desktop Studio (`1440×900`)

<table>
  <tr>
    <td width="50%">
      <img src="docs/screenshots/desktop-auth-gate.png" alt="Mandatory Student Auth Gate" />
      <p align="center"><sub><b>1. Mandatory Student Auth Gate</b> — First-launch registration & Batch (<code>B1</code>–<code>B6</code>) lock so zero data is ever orphaned.</sub></p>
    </td>
    <td width="50%">
      <img src="docs/screenshots/desktop-overview-pe.png" alt="Desktop Overview and Inline P.E. Tracker" />
      <p align="center"><sub><b>2. Overview & Inline P.E. (15/10)</b> — Symmetrical KPI row, interactive Wednesday P.E. tracker, 50 Mocks & IKS portal.</sub></p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="docs/screenshots/desktop-profile-hub.png" alt="Student Profile and Cloud Sync Hub" />
      <p align="center"><sub><b>3. Student Profile & Sync Hub</b> — Monogram avatar accents, cloud-synced Batch, live 4-stat Academic Snapshot & JSON backup.</sub></p>
    </td>
    <td width="50%">
      <img src="docs/screenshots/desktop-evs-visuals.png" alt="Slide-Free EVS Chapters with Real-World Photography" />
      <p align="center"><sub><b>4. Slide-Free EVS Thematic Chapters</b> — Zero <code>Slide N</code> clutter, packed with real-world Indian ecosystem & biodiversity photography.</sub></p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="docs/screenshots/desktop-math-visuals.png" alt="Graph Theory Structural Blueprint" />
      <p align="center"><sub><b>5. C & Graph Theory Structural Blueprints</b> — Concept maps, memory layouts, recursion trees & algorithm dry-run traces.</sub></p>
    </td>
    <td width="50%">
      <img src="docs/screenshots/desktop-lab-lightbox.png" alt="Lab Workbooks and Diagrams Zoom Lightbox" />
      <p align="center"><sub><b>6. Lab Workbooks + Circuit Zoom Lightbox</b> — 35 official assignments with 2-minute viva Q&A, offline photo proofs & pinout diagrams.</sub></p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="docs/screenshots/desktop-visual-atlas.png" alt="Searchable Visual Atlas" />
      <p align="center"><sub><b>7. Searchable Visual Atlas</b> — Browse & full-screen zoom all 151 diagrams and real-world plates across all 8 subjects.</sub></p>
    </td>
    <td width="50%">
      <img src="docs/screenshots/desktop-mcq-practice.png" alt="50 Curated 4-Option Mock Tests" />
      <p align="center"><sub><b>8. 4-Option Practice & 50 Mock Tests</b> — Pinned Quick Sprint queue + timed full-syllabus exams with post-submit answer review.</sub></p>
    </td>
  </tr>
</table>

### Android Mobile App (`390×844` Native Hermes APK)

<table>
  <tr>
    <td width="25%" align="center">
      <img src="docs/screenshots/mobile-home-pe.png" alt="Mobile Home and P.E. 5/15" />
      <br /><sub><b>Home & P.E. 15/10</b><br />Cloud-synced Batch <code>B2</code> & instant P.E. logging</sub>
    </td>
    <td width="25%" align="center">
      <img src="docs/screenshots/mobile-visuals-fixed.png" alt="Mobile Full-Width Visual Cards" />
      <br /><sub><b>Full-Width Visuals</b><br />Edge-to-edge 151 visuals with tap-to-zoom</sub>
    </td>
    <td width="25%" align="center">
      <img src="docs/screenshots/mobile-profile-hub.png" alt="Mobile Student Profile Hub" />
      <br /><sub><b>Student Profile Hub</b><br />Avatar, Batch sync, Target SGPA & paper mode</sub>
    </td>
    <td width="25%" align="center">
      <img src="docs/screenshots/mobile-mcq-sprint.png" alt="Mobile Offline 4-Option Sprint" />
      <br /><sub><b>Offline 4-Option Sprint</b><br />1,040 verified questions & instant explanations</sub>
    </td>
  </tr>
</table>

---

## Visual Learning Engine (`151` Offline Visuals)

All **151 visuals** (`98` custom Warm-Editorial SVG→WebP technical diagrams + `53` curated Wikimedia Commons & editorial photographs, **11.40 MB total**) are compiled directly into the Windows `.exe` and Android `.apk` at build time — **0 KB cloud storage bandwidth, instant offline rendering**.

<table>
  <tr>
    <td width="33%" align="center">
      <img src="apps/desktop/public/visuals/c-compilation-pipeline.webp" alt="C Compilation Pipeline" />
      <br /><sub><b>C Programming (`C-1.2`)</b> — Compilation Pipeline (<code>.c → .i → .s → .o → .exe</code>)</sub>
    </td>
    <td width="33%" align="center">
      <img src="apps/desktop/public/visuals/math-dijkstra-trace.webp" alt="Dijkstra Shortest Path Trace" />
      <br /><sub><b>Graph Theory (`MTH-3.4`)</b> — Dijkstra Relaxation Step Trace</sub>
    </td>
    <td width="33%" align="center">
      <img src="apps/desktop/public/visuals/elec-kmap-4-var-wrap.webp" alt="4-Variable K-Map Wrap-Around" />
      <br /><sub><b>Digital Electronics (`ELC-2.5`)</b> — 4-Variable K-Map Wrap Quads</sub>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center">
      <img src="apps/desktop/public/visuals/evs-western-ghats-hotspot.webp" alt="Western Ghats Biodiversity Hotspot" />
      <br /><sub><b>EVS (`EVS-4.2`)</b> — Western Ghats Biodiversity Hotspot (Real-World Photo)</sub>
    </td>
    <td width="33%" align="center">
      <img src="apps/desktop/public/visuals/eng-engine-trouble-scene.webp" alt="Engine Trouble Editorial Plate" />
      <br /><sub><b>English Literature (`ENG-1.1`)</b> — <i>Engine Trouble</i> Place & Storyboard Visual</sub>
    </td>
    <td width="33%" align="center">
      <img src="apps/desktop/public/visuals/pt-sem1-15-10-roadmap.webp" alt="Semester I P.E. 15/10 Attendance Roadmap" />
      <br /><sub><b>Physical Education (`PT-1.1`)</b> — Sem I 15-Base / 10-Baseline Roadmap</sub>
    </td>
  </tr>
</table>

---

## Semester I Complete Curriculum Coverage

All Semester I data is deterministically generated from official Garware College NEP 2024 syllabi and bundled in [`packages/core/src/seeds/sem1_fy.json`](packages/core/src/seeds/sem1_fy.json) (`packVersion: "1.5.0-sem1"`) alongside [`packages/core/src/seeds/topic_videos.json`](packages/core/src/seeds/topic_videos.json) (`110` oEmbed-verified lectures) and [`packages/core/src/errata.ts`](packages/core/src/errata.ts) (verified printed lab workbook errata):

| Subject | Code | Notes | Visuals | Videos | Labs | 4-Option MCQs | Highlights |
| --- | --- | :---: | :---: | :---: | :---: | :---: | --- |
| **C Programming** | `CA-111-TH` / `CA-112-PR` | 7 | 22 | 28 | 10 | 250 | Unit blueprints, RAM/call-stack traces, pointers, recursion & sorting dry-runs |
| **Web Designing** | `SEC-101-CA` | 4 | 12 | 34 | 8 | 200 | Semantic HTML5, Forms, CSS Box Model, Flexbox, Bootstrap 12-col, DOM & jQuery |
| **Digital Electronics** | `ELC-113-TH` / `ELC-114-PR` | 3 | 20 | 8 | 8 | 180 | Number systems, 2's complement, IEEE gates, 4-var K-Maps, 74xx IC pinouts & 7447 |
| **Graph Theory & Neo4j** | `MTC-111-TH` / `MTC-112-PR` | 7 | 24 | 15 | 9 | 180 | Handshaking lemma, Havel-Hakimi, Trees, BFS/DFS, Kruskal/Prim/Dijkstra & Cypher |
| **English (*Literary Gleam*)** | `AEC-101-ENG` | 2 | 24 | 8 | — | 70 | Place & emotion visual storyboards for all 4 prose/poetry texts + 12-tense/concord grammar |
| **Environmental Science** | `VEC-101-SCI` | 7 | 34 | 13 | — | 100 | Slide-free thematic chapters + 28 real-world ecosystem, resource & biodiversity photos |
| **Indian Knowledge System** | `GEN-100-IKS` | 3 | 12 | 4 | — | 45 | 114-lesson Bharatvidya–BORI tracker, Darshanas, Ayurveda & UNESCO heritage photos |
| **Physical Education (P.E.)** | `PE-FY-PT` | 1 | 3 | — | — | 15 | Strictly in-syllabus Sem I `15`-base / `10`-baseline tracker (`+1 Present / Missed / Undo`) |
| **Total (Semester I)** | **8 Subjects** | **34** | **151** | **110** | **35** | **1,040** | **50 Curated Mock Tests** (35 Unit + 5 Full Subject + 10 100-Mark Grand Mocks) + **113 Topics** |

---

## Architecture & Offline-First Dual Sync

```mermaid
flowchart LR
    subgraph Clients["Offline-First Clients & Admin Console"]
        Win["ACCI OS Windows<br/>Student + Faculty Desk<br/>Electron 35 • React 19 • Local Origin"]
        And["ACCI OS Android (.apk)<br/>Student + Faculty Desk<br/>React Native 0.76 • Expo 52 • Native Bridge"]
        Pulse["ACCI OS Pulse (Windows)<br/>Founder Analytics & RBAC<br/>Admin-Only Electron App"]
    end

    subgraph Core["Shared Domain Engine (@bca/core)"]
        Store["Local Snapshot Store<br/>localStorage / AsyncStorage + 151 WebP Assets"]
        Calc["SGPA (SPPU 80% & Strict 90%),<br/>P.E. 15/10, 50 Mocks & 110 Focus Videos"]
        Sync["Delta Sync + Telemetry<br/>LWW Merge, Video Watch %, Role Resolver"]
    end

    subgraph Cloud["Firebase Spark Free Tier ($0/mo • asia-south1)"]
        Auth["Firebase Email/Password Auth<br/>Mandatory AuthGate + role_grants/{email}"]
        FS["Cloud Firestore (Strict RBAC Rules)<br/>users/{uid}/ (Private Notes, Photos, Marks)<br/>telemetry_summary/ • class_notices/ • activity_feed/"]
    end

    Win --> Store
    And --> Store
    Pulse --> Auth
    Pulse --> FS
    Store <--> Calc
    Store <--> Sync
    Sync <--> Auth
    Sync <--> FS
```

### Monorepo Structure

| Path | Stack | Responsibility |
| --- | --- | --- |
| `packages/core` | TypeScript, Vitest, Firebase SDK | Shared schemas, SGPA & P.E. 15/10 calculators, 4-option exam engine, `1×` video progress & `>= 95%` completion logic, offline delta-sync, RBAC role resolver, workbook errata (`errata.ts`), `sem1_fy.json`, `topic_videos.json` & `visual_manifest.json` |
| `apps/desktop` | Electron 35, React 19, Vite 6, Tailwind CSS 4 | Windows NSIS Setup & Portable `.exe` builds with loopback local origin, hardened `FocusVideoPlayer`, `FacultyAppShell` (Teacher Mode), `Ctrl+K` Command Palette, `AuthGate`, Profile Hub & Lightbox |
| `apps/mobile` | React Native 0.76, Expo SDK 52, Kotlin, Hermes | Standalone Android `.apk` with `AxisAndroidBridge` (API 35 safe-area insets + uninterrupted orientation/immersive toggle), `FocusVideoPlayer`, `FacultyAppShell`, 60 FPS `MarkdownReader`, exact-pixel `MobileVisualCard` & offline camera capture |
| `apps/admin-analytics` | Electron 35, React 19, Vite 6, Tailwind CSS 4 | Standalone Windows Founder Console (`ACCI OS Pulse`) locked to active `admin` grants — Division KPIs, Student Explorer, Teacher Activity Logs, Role Grant Manager, Notice Moderation & CSV/JSON Export |
| `scripts/` | Python 3, Pillow, Node/Chrome rasterizer | Deterministic content builder (`build_sem1_pack.py`), YouTube oEmbed verifier (`build_topic_videos.py`), EVS slide cleaner (`evs_visual_chapters.py`), Wikimedia fetcher (`fetch_wikimedia_visuals.py`), and 98-diagram SVG→WebP compiler (`build_v13_visuals.py`) |
| `firestore.rules` | Firestore Security Rules | Strict role & privacy isolation: `users/{uid}` stays strictly owner-only (zero teacher access to private notes/photos), while `telemetry_summary`, `class_notices`, `activity_feed`, and `role_grants` enforce admin/teacher RBAC |

---

## Release History (`v1.0.0` → `v1.5.1`)

- **`v1.5.1` (Current — Production Freeze):** Hardened in-app **Focus Video Player** across Windows & Android — singleton YouTube IFrame lifecycle (zero remounts on Firestore sync), hard **`1×` speed lock** with `250ms` anti-skip forward guard & **`>= 95%`** verified completion, opaque calm dark pause veil blocking YouTube Share/logo/recommendations, 4 persistent zero-reload window modes (`Min` / `Expand` / `Max` / Mobile `Rotate`), **Pin Note** timestamp capture, Embed Error `101`/`150` inline recovery, Electron local loopback HTTP origin, and Android API 35 safe-area insets + uninterrupted rotation (`AxisAndroidBridge`).
- **`v1.5.0`:** Curated and oEmbed-verified **110/110** Semester I Focus Video Lectures (`0` broken), built dedicated **Teacher-Only Shell (`ACCI OS • Faculty Desk`)** on Desktop & Mobile (Class Pulse, Batches `B1`–`B6`, Teaching/Labs + Verified Printed Workbook Errata, Live Class Notices, Classroom Projector), launched standalone Founder Analytics desktop app (**`ACCI OS Pulse`**), applied 3 verified lab workbook fixes (`packVersion: "1.5.0-sem1"`), and deployed strict RBAC `firestore.rules`.
- **`v1.4.0`:** Mandatory First-Launch `AuthGate` (no orphaned guest sessions), Firestore cloud-synced `profile/main` fixing `B1`/`B2` batch drift, upgraded **Student Profile & Account Hub** (avatar accents, Target SGPA, Roll No, paper mode, splash toggle, JSON backup), Calendar/Timetable removed with inline P.E. `15/10` tracker on Overview & Home, exact-pixel full-width Mobile Visual Cards, slide-free EVS thematic chapters, `+35` real-world Wikimedia Commons EVS & English Literature photos (`151` total visuals), and strictly in-syllabus P.E. visuals.
- **`v1.3.0`:** Official **ACCI OS** branding & 60 FPS animated 5-petal launch splash, fixed Quick Sprint mid-answer question-swap bug + post-submit Answer Key review, Semester I P.E. `15`-base / `10`-baseline tracker (`5/15` seed + sync-safe Undo), `6` new C & Graph Theory deep-dive notes (`28 → 34`), and initial `118` offline visuals + Lab Diagrams Lightbox + Visual Atlas.
- **`v1.2.0`:** Connected live **Firebase Spark** project (`bca-studio-garware`, `asia-south1`), Email/Password Auth, published owner-only `firestore.rules`, cropped Deep Forest Moss 5-petal logo, zero-API commercial UI.
- **`v1.1.0`:** Expanded to **50 curated 4-option mock tests (`1,040` verified MCQs)**, complete 8-subject study notes (`28` notes), and Warm Paper / Book Sepia virtualized eye-comfort reader.
- **`v1.0.0`:** Initial offline-first Desktop + Mobile foundation with Garware 25 CA + 25 SEE SGPA calculator, 35 lab workbooks, and pluggable 3-Year BCA Semester 1–6 pack loader.

---

## Local Development & Build

### 1. Environment Configuration
Copy `.env.example` into three gitignored files with your Firebase Web App credentials:
- `apps/desktop/.env` (`VITE_FIREBASE_*`)
- `apps/mobile/.env` (`EXPO_PUBLIC_FIREBASE_*`)
- `apps/admin-analytics/.env` (`VITE_FIREBASE_*`)

Deploy `firestore.rules` to your Firebase project's Cloud Firestore rules.

### 2. Rebuild Visuals & Semester Pack (Optional)
```powershell
py -u scripts/fetch_wikimedia_visuals.py   # Fetches/caches open-licensed Wikimedia photos
py -u scripts/build_v13_visuals.py         # Compiles 98 SVGs + 53 rasters -> 151 WebP assets
py -u scripts/build_sem1_pack.py           # Generates packages/core/src/seeds/sem1_fy.json
py -u scripts/build_v13_visuals.py --verify
```

### 3. Run Unit Tests & Dev Server
```powershell
npm install
npm test                  # Runs @bca/core Vitest suite (pack integrity, SGPA, P.E., sync)
npm run dev:desktop       # Launches Desktop Vite dev server
```

### 4. Build & Packaging

**Windows Installers (`ACCI OS` & Standalone `ACCI OS Pulse`):**
```powershell
npm run dist:win --workspace=@bca/desktop
npm run dist:admin
```

**Android Release APK (`arm64-v8a` + `armeabi-v7a`):**
```powershell
# Map deep Windows paths to a short drive letter to prevent CMake MAX_PATH errors
subst B: "<absolute-path-to-bca-tracker-app>"
cd B:\apps\mobile\android
.\gradlew.bat assembleRelease "-PreactNativeArchitectures=armeabi-v7a,arm64-v8a" --no-daemon
subst B: /D
```

---

## Roadmap (`v1.6.0+`)
- **Semester 2–6 Official JSON Packs:** Drop-in pluggable packs for FY Sem II through TY Sem VI (strictly 3-Year B.C.A. Science) preserving all previous semesters untouched.
- **Custom Flashcard & Weak-Topic Revision Decks:** Auto-generated spaced-repetition decks from missed 4-option mock questions and low-confidence syllabus topics.
