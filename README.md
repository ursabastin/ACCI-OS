# ACCI OS

**ACCI OS** is an offline-first academic operating system for **Windows** and **Android**, built for the **3-Year B.C.A. (Science)** degree (MES Abasaheb Garware College, Pune — Semesters 1–6).

---

## Key Features (`v1.2.0`)

- **Warm-Ground Editorial UI:** Distraction-free light linen (`#F6F4EF`), parchment (`#EFECE4`), and Deep Forest Moss (`#2D4F38`) aesthetic across Desktop and Mobile.
- **Complete Semester I Study Library (28 Notes across All 8 Subjects):** Unit notes for C Programming, Web Designing, Digital Electronics, Graph Theory & Neo4j, Indian Knowledge System, English (*Literary Gleam* & Grammar), all 302 EVS slides, and Wednesday P.T. rules — with **Warm Paper / Sepia** eye-comfort modes, `A-/A+` sizing, and Jump Outlines.
- **Lab Workbooks & 2-Minute Viva Prep (35 Practicals):** Tracks C Programming (10), Web Designing (8), Digital Electronics (8), and Graph Theory (9) with inline `0–5` grading, offline photo proof, and viva flashcards.
- **50 Curated 4-Option Mock Tests (1,040 Verified Questions):** 35 Unit Mastery Mocks, 5 Full Subject Papers, and 10 Full-Syllabus 100-Mark Grand Mocks — with C/JS snippets empirically compiled and verified.
- **Private Cross-Device Cloud Sync (Firebase Spark Free Tier):** Clean Email Sign-In / Create Account UI with zero exposed API or developer fields. Powered by **Firebase Auth** + **Cloud Firestore** owner-only security rules (`firestore.rules`) and compressed offline-first photo sync.
- **Pluggable Semester Packs (Semesters 1–6):** Ready to import Semester 2–6 JSON packs without touching prior semester records.

---

## Architecture

| Package / App | Stack | Purpose |
| --- | --- | --- |
| `packages/core` | TypeScript, Vitest, Firebase SDK | Shared types, SGPA/exam calculators, offline delta-sync engine, Firestore transport, Semester 1 seed pack (`sem1_fy.json`) |
| `apps/desktop` | Electron 35, React 19, Vite, Tailwind CSS 4 | Windows Setup (`.exe`) & Portable desktop studio |
| `apps/mobile` | React Native 0.76, Expo SDK 52, Hermes | Standalone Android `.apk` with virtualized 60 FPS reader |
| `scripts/` | Python 3 | Deterministic Semester 1 content & verified MCQ pack builder |

---

## Local Development

### 1. Configure Firebase Environment Variables
Copy `.env.example` into two gitignored files with your Firebase Web App credentials:
- `apps/desktop/.env` (`VITE_FIREBASE_*`)
- `apps/mobile/.env` (`EXPO_PUBLIC_FIREBASE_*`)

Deploy `firestore.rules` to your Firebase project's Cloud Firestore rules.

### 2. Run Tests & Desktop Dev Server
```powershell
npm install
npm test                  # Runs @bca/core unit tests
npm run dev:desktop       # Launches Desktop dev server
```

### 3. Build Windows Installers (`.exe`)
```powershell
npm run dist:win --workspace=@bca/desktop
```

### 4. Build Android Release APK (`.apk`)
```powershell
cd apps\mobile\android
.\gradlew.bat assembleRelease "-PreactNativeArchitectures=armeabi-v7a,arm64-v8a" --no-daemon
```
> On Windows with deep folder paths, map the repo root to a short drive letter (`subst B: "<repo-path>"`) before running Gradle to avoid CMake `MAX_PATH` limits.

---

## Roadmap
- **`v1.2.0` (Current):** Live Firebase Auth + Spark-free Firestore delta sync, cropped `#2D4F38` 5-petal logo, zero-API commercial UI.
- **`v1.3.0` (Planned):** Full In-App Visuals & Visual Atlas across all 8 subjects + full **ACCI OS** UI/installer branding — see [docs/v1.3-in-app-visuals-plan.md](docs/v1.3-in-app-visuals-plan.md).
- **`v1.4.0+` (Planned):** Ground-up Attendance tracking redesign.
