# Personal Book Reader — Master Architecture & Implementation Plan

> **Project Repository:** `https://github.com/aindrila-ghosh/PersonalBookReader`  
> **Default Branch:** `develop`  
> **Workflow Rule:** Every feature is developed on its own feature branch, merged via Pull Request into `develop`, and the feature branch is deleted after merge. All code will include clear, simple English comments.

---

## 1. Vision & Core Requirements

Build a clean, personal cross-platform Book Reader application that:
1. **Loads PDFs effortlessly** via local file upload or by pasting a direct PDF URL.
2. **Reads aloud line by line** with live visual tracking so the user can follow along.
3. **Sounds natural and expressive**—using proper emotions, pacing, pauses, and intonations instead of a flat, robotic voice, with a choice of built-in voices.
4. **Learns and mimics the user's own voice modulations**—allowing the user to record guided samples of their voice and generate expressive readings in their own voice style.
5. **Saves bookmarks & resumes seamlessly**—automatically remembering the exact stopping point on pause/close, plus supporting manual named bookmarks.
6. **Keeps reading when the screen is turned off**—especially reliable on Windows laptops/tablets like the **Microsoft Surface** (Modern Standby), as well as macOS, Android, and iOS.
7. **Distributes easily**—downloadable, installable compiled packages for Windows and macOS (plus Android/iOS provisioning).

---

## 2. Platform Feasibility Analysis (Windows, macOS, Android, iOS)

| Platform | Feasible from Shared Codebase? | Downloadable Installer? | Key Notes & Caveats |
| :--- | :--- | :--- | :--- |
| **Windows** (including MS Surface) | **Yes (Primary)** | **Yes** (`.exe` / `.msi` installer) | Direct download & install. Full support for keeping audio running while the screen turns off. |
| **macOS** (Apple Silicon & Intel) | **Yes (Primary)** | **Yes** (`.dmg` / `.app`) | Direct download & drag to Applications. Unsigned builds require a one-time macOS Security approval (or Apple notarization later). |
| **Android** | **Yes** | **Yes** (`.apk` file) | Users can download and install the compiled `.apk` directly without needing the Google Play Store. Full background audio support via Foreground Service. |
| **iPhone / iOS** | **Yes (Same UI Code)** | **Restricted by Apple** | Apple blocks unrestricted `.ipa` sideloading. Options: **(1)** Free Apple ID via Xcode (requires re-signing every 7 days), or **(2)** Apple Developer Account (\$99/year) using **TestFlight** (easy over-the-air install for up to 100 devices, lasts 90 days per build, no public App Store needed). |

### Important Note on AI Voice Compute for Mobile & Lightweight Devices
High-quality neural voice cloning requires noticeable CPU/GPU power. While a modern Mac (Apple Silicon) or GPU-equipped Windows PC can run voice cloning locally, an iPhone, Android phone, or low-power MS Surface would experience high battery drain or slow generation if running heavy voice-cloning models directly on-device.

**Solution:** Use a **hybrid, pluggable Voice Engine** supporting:
- **Local / Offline Engine** (free, 100% private—great on Mac/Windows desktop), **and**
- **Cloud Expressive Voice API / Self-Hosted Companion Mode** (instant generation, studio-grade emotions, ultra-low battery usage on MS Surface, iPhone, and Android).

---

## 3. Recommended Technology Stack & Architecture

### Recommended Language & Framework Split

1. **Client Application (UI, PDF Rendering, Audio Player, Bookmarks, OS Power/Media Hooks): Flutter (Dart)**
   - **Why Flutter?**
     - Compiles natively to **Windows, macOS, Android, and iOS** from a **single codebase**.
     - Unlike Electron (desktop-only), Flutter genuinely gives us mobile provisioning later without rewriting the UI.
     - Mature audio ecosystem (`just_audio` + `audio_service`) with built-in OS lock-screen controls and background playback hooks.
     - Direct native OS integration (`dart:ffi` / Platform Channels) for Windows Modern Standby & macOS power assertions.
   - *(Alternative considered: **Tauri (Rust + React/TypeScript)** also targets desktop + mobile with tiny binaries, if web technologies are preferred over Dart/Flutter.)*

2. **Speech, Emotion & Voice Cloning Engine: Python (FastAPI) Local Sidecar / Pluggable Cloud Adapters**
   - **Why Python for the AI Voice Engine?**
     - Virtually all state-of-the-art expressive TTS and voice cloning models live in the Python/PyTorch/ONNX ecosystem.
     - On desktop, the Python engine can be bundled (e.g., via PyInstaller / embedded runtime) as a local background service that Flutter communicates with over `localhost`.
     - Using a clean **Voice Provider Interface**, the user can switch seamlessly between **Local Offline Voices**, **Local Cloned Voice**, or **Cloud Expressive Voices** in Settings.

3. **Local Database: SQLite**
   - Stores library metadata, imported PDFs/URLs, reading progress, auto-resume cursors, manual bookmarks, and user voice profiles locally with zero external setup.

### High-Level System Architecture

```text
+-------------------------------------------------------------------+
|               Personal Book Reader App (Flutter)                  |
|                                                                   |
|  [Library & PDF Loader]   [Line-by-Line Reader]   [Voice Studio]  |
|   - File Picker / URL      - Live Highlighting     - Guided Rec   |
|   - Bookmarks & Resume     - Playback Controls     - Preview/Tune |
|                                                                   |
|  [Playback & Prefetch Queue Manager]    [Local SQLite Database]   |
|   - Look-ahead audio buffer (next 3-5 sentences pre-generated)    |
|                                                                   |
|  [OS Background & Media Bridge]                                   |
|   - Windows: WASAPI + SMTC + SetThreadExecutionState              |
|   - macOS:   IOPMAssertion + MPNowPlayingInfoCenter               |
|   - Android: Media3 Foreground Service + PARTIAL_WAKE_LOCK        |
|   - iOS:     AVAudioSession (.playback/.spokenAudio)              |
+---------------------------------+---------------------------------+
                                  |
                      (Local HTTP / REST / Stream)
                                  |
+---------------------------------v---------------------------------+
|                Speech & Prosody Engine (Pluggable)                |
|                                                                   |
|  1. Smart PDF Text Cleaner (layout-aware extraction + line map)   |
|  2. Prosody & Emotion Analyzer (dialogue, mood, punctuation cues) |
|  3. Voice Synthesis Backends:                                     |
|     - Local Fast Expressive TTS (e.g., Kokoro-82M / Orpheus)      |
|     - Local Voice Cloning (e.g., Chatterbox / CosyVoice 2 / F5)   |
|     - Cloud Expressive & Cloning APIs (ElevenLabs / OpenAI / etc.)|
+-------------------------------------------------------------------+
```

---

## 4. Deep-Dive Feature Design

### 4.1 PDF Upload, URL Loading & Smart Line-by-Line Extraction
- **Input Methods:**
  - Drag-and-drop or file browser to upload any local `.pdf` file (copied/indexed into the app's library folder).
  - Paste any `http://` or `https://` PDF URL; the app validates the link, downloads the PDF with a progress bar, caches it locally for offline playback, and opens it.
- **Solving the "PDF Line Break" Problem:**
  - Raw PDFs break text at visual margins (e.g., mid-sentence or with hyphenated words like `imagina-\ntion`), and include repeating page headers/footers and page numbers. Reading raw visual lines directly makes speech sound choppy.
  - **Our Approach:**
    1. Extract text with bounding-box coordinates (`PyMuPDF` / `pdfium`) so every word knows its exact **page number and visual line number**.
    2. Clean artifacts: de-hyphenate split words, strip repeating headers/footers/page numbers (configurable toggle), and handle multi-column layouts in proper reading order.
    3. Group words into **natural spoken sentences/clauses** for the TTS engine so intonation flows naturally, while mapping timing back to the **visual lines** for crisp line-by-line highlighting and exact line-level bookmarking.
  - *(Note: For scanned image-only PDFs, we will detect missing text layers and notify the user, with optional OCR support planned as an enhancement.)*

### 4.2 Expressive, Non-Robotic Voices (Emotions & Intonations)
- **Built-in Voice Library:** Curated set of expressive male/female/neutral narrator voices with adjustable reading speed (0.75x – 2.0x) and expressiveness level.
- **Prosody & Emotion Pipeline:**
  - Before synthesizing each passage, a lightweight analyzer inspects context and punctuation:
    - **Dialogue detection** (quoted speech vs. narration—subtle shift in pacing/inflection).
    - **Punctuation & cadence** (natural rising pitch on questions `?`, emphasis on `!`, thoughtful pauses on `...` and em-dashes `—`, longer pauses between paragraphs and chapter headings).
    - **Emotional tone tagging** (calm, joyful, suspenseful, sad, surprised, conversational) via lightweight text analysis (or optional LLM-assisted "Director Mode" for novels/fiction).
  - **Audio Continuity:** Sentences are synthesized in overlapping look-ahead batches (prefetched 3–5 sentences ahead) with short crossfades/natural breaths so there is never an awkward lag between lines.

### 4.3 User Voice Recording & Modulation Mimicking ("Voice Studio")
Instead of capturing a single flat voice sample (which produces monotone clones), we will build a **Multi-Modulation Voice Profile**:
1. **Guided Recording Studio:**
   - The app guides the user to record **6–8 short expressive calibration prompts** (~10–20 seconds each) in a quiet room:
     1. *Calm Narration* (steady storytelling tone)
     2. *Warm & Joyful* (smiling, upbeat energy)
     3. *Curious / Questioning* (rising inflections)
     4. *Dramatic / Suspenseful* (slower, lower, tense)
     5. *Soft / Reflective* (gentle, quiet intimacy)
     6. *Emphatic / Excited* (higher dynamic range)
   - Real-time mic level meter and quality check (warns if background noise or clipping is detected).
2. **Audio Cleanup Pipeline:**
   - Automatic noise reduction, silence trimming, and loudness normalization.
3. **Modulation-Aware Cloning:**
   - Stores an **emotion-indexed Modulation Bank** of the user's voice clips/embeddings.
   - During book reading, when the Prosody Analyzer detects a *joyful*, *tense*, or *calm* passage, the Voice Cloning backend (e.g., **Chatterbox** with emotion exaggeration control, **CosyVoice 2 / F5-TTS**, or **ElevenLabs**) uses the matching user reference clip as the style/prosody anchor.
   - Result: The reader doesn't just sound like the user's voice—it mirrors *how the user naturally raises, softens, and modulates their voice*.
4. **Preview & Fine-Tuning:**
   - Instant test playback on sample text, sliders for **Expressiveness**, **Speaking Speed**, and **Stability**, plus the ability to re-record individual mood clips anytime.

### 4.4 Bookmarks & Auto-Resume
- **Automatic Resume (Zero Effort):**
  - Every time the user pauses, stops, switches books, or closes the app (and periodically every few seconds during playback), the exact `(book_id, page_number, line_index, sentence_index, audio_offset_ms)` is persisted to SQLite.
  - Reopening the book or clicking **Resume** picks up seamlessly at the exact line (with an optional 1–2 second "smart rewind" so the user remembers the context).
- **Manual Bookmarks:**
  - One-click **Add Bookmark** button (and keyboard shortcut) saves the current line with an automatic text snippet, timestamp, and optional user note/label.
  - Bookmarks drawer lets the user jump directly to any saved spot or delete old bookmarks.

### 4.5 Screen-Off Background Playback (MS Surface & Cross-Platform)
This is a core requirement, so it is designed natively for every OS:

- **Windows (Specifically MS Surface & Modern Standby / S0 Low Power Idle):**
  1. **System Execution State:** While audio is actively playing, call Win32 `SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)` (or `PowerCreateRequest` with `PowerRequestSystemRequired`). Crucially, we **do NOT** set `ES_DISPLAY_REQUIRED`—this allows the screen to turn off completely to save battery while preventing the CPU from suspending playback. When paused/stopped, we immediately release the assertion so the device sleeps normally.
  2. **WASAPI + System Media Transport Controls (SMTC):** Register as an official Windows Media Player session so Windows prioritizes audio continuity in Display-Off state and displays **Play / Pause / Next / Previous** controls directly on the lock screen.
  3. **Look-Ahead Buffering:** Pre-generate the next 3–5 audio segments into memory/cache before playback reaches them, so even if Windows throttles background CPU frequency while the screen is dark, audio playback never stutters.
  4. **Surface Power Settings Guidance:** Note that if the user manually puts Windows into deep *Sleep* or closes the Surface Type Cover when lid-close is set to "Sleep", Windows enforces sleep at the OS level. Pressing the screen-off shortcut or letting the display time out will keep playback running continuously. We will include a helpful one-click tip/check in Settings for Surface users.
- **macOS:**
  - Acquire `IOPMAssertionCreateWithName(kIOPMAssertionTypePreventUserIdleSystemSleep)` during active playback (allows display sleep, prevents system sleep) and integrate `MPNowPlayingInfoCenter` / `MPRemoteCommandCenter` for lock-screen and media-key controls.
- **Android:**
  - Run playback inside a `MediaSessionService` Foreground Service (`FOREGROUND_SERVICE_MEDIA_PLAYBACK`) with a persistent media notification and `PARTIAL_WAKE_LOCK`.
- **iOS:**
  - Configure `AVAudioSession` with category `.playback` and mode `.spokenAudio`, enable `UIBackgroundModes: audio`, and hook into Control Center / Lock Screen controls.

---

## 5. Simple & Clean User Interface Design

The UI prioritizes simplicity, readability, and one-hand/touch friendliness (great on MS Surface touchscreen and phones):

1. **Home / Library Screen:**
   - Big **"Add PDF"** button (Upload File or Paste URL).
   - **"Continue Reading"** hero card showing the last book, progress %, and a one-tap Play button.
   - Grid/list of saved books with cover thumbnail (rendered from page 1), title, and progress bar.
2. **Reader Screen:**
   - Clean, distraction-free reading pane displaying the PDF text **line by line** (with a toggle between *Clean Reading Mode* and *Original PDF Page View*).
   - Active line highlighted smoothly; tapping any line jumps reading to that line.
   - Bottom floating audio bar: **Rewind 10s / Previous Line / Play-Pause / Next Line / Speed / Bookmark button**.
   - Quick **Voice Switcher** chip and **Bookmarks Drawer**.
3. **Voice Studio Screen:**
   - Choose from built-in expressive voices OR click **"Create My Voice"**.
   - Step-by-step guided microphone recorder for each emotional modulation prompt, waveform visualizer, and instant sample playback.
4. **Settings Screen:**
   - Choose Voice Engine mode (Local Offline vs. Cloud API keys).
   - Screen-Off Playback status & MS Surface power tips.
   - Smart rewind on resume (0s / 2s / 5s) & header/footer skipping toggles.

---

## 6. Phased Implementation Roadmap (Feature Branch Workflow)

Each phase corresponds to a dedicated feature branch off `develop`, reviewed via Pull Request to `develop`, and cleaned up after merge per `ai_assistant_readme.md`.

### Phase 0: Repository & Project Scaffolding
- **Branch:** `chore/initial-project-setup` -> PR to `develop`
- **Deliverables:**
  - Initialize git repository, link remote `https://github.com/aindrila-ghosh/PersonalBookReader`, establish `develop` as the default branch.
  - Set up project folder structure (`app/` for Flutter client, `engine/` for Python Speech & PDF service, `plans/` for feature plans).
  - Add `.gitignore`, README, and baseline CI/build scripts.

### Phase 1: PDF Ingestion & Line-by-Line Reader UI
- **Branch:** `feat/pdf-ingestion-and-reader-ui` -> PR to `develop`
- **Deliverables:**
  - Local PDF upload & URL PDF downloader with validation and local caching.
  - Layout-aware PDF parser extracting pages, lines, and clean sentences with coordinate mapping.
  - Simple Library screen and Line-by-Line Reader UI with tap-to-jump and active line highlighting.

### Phase 2: Expressive TTS Engine & Look-Ahead Audio Player
- **Branch:** `feat/expressive-tts-and-audio-player` -> PR to `develop`
- **Deliverables:**
  - Pluggable Voice Provider architecture (Local offline expressive TTS + optional Cloud API adapter).
  - Prosody & Emotion Analyzer (dialogue, punctuation cadence, paragraph pauses, tone cues).
  - Seamless look-ahead audio queue so line-to-line transitions are gapless.
  - Voice picker UI + speed/expressiveness controls.

### Phase 3: Screen-Off Background Playback & OS Media Controls
- **Branch:** `feat/screen-off-background-playback` -> PR to `develop`
- **Deliverables:**
  - Windows native bridge (`SetThreadExecutionState` + SMTC lock-screen controls) tested for display-off continuity on MS Surface.
  - macOS native bridge (`IOPMAssertion` + Now Playing / media keys).
  - Android Foreground Service & iOS `AVAudioSession` configuration.
  - Settings screen diagnostics for power/background playback.

### Phase 4: Bookmarks, Auto-Resume & Library Persistence
- **Branch:** `feat/bookmarks-and-auto-resume` -> PR to `develop`
- **Deliverables:**
  - SQLite persistence for books, exact playback cursor (page/line/sentence/offset), and reading history.
  - Automatic save on pause, seek, app minimize, and app exit.
  - Manual named bookmarks with notes, snippet previews, and jump-to-bookmark drawer.

### Phase 5: User Voice Recording Studio & Modulation-Aware Cloning
- **Branch:** `feat/user-voice-cloning-studio` -> PR to `develop`
- **Deliverables:**
  - Guided Voice Studio UI with multi-emotion recording prompts and live mic quality feedback.
  - Audio denoising, trimming, and normalization pipeline.
  - Multi-style Modulation Bank wired into the Voice Cloning provider (local model such as Chatterbox/F5-TTS/CosyVoice + optional Cloud Cloning adapter).
  - Voice preview, expressiveness controls, and per-emotion re-recording.

### Phase 6: Compiled Installers & Mobile Provisioning
- **Branch:** `feat/packaging-and-distribution` -> PR to `develop`
- **Deliverables:**
  - Windows installer build (`.exe` / `.msi`) and macOS disk image (`.dmg`) with bundled dependencies.
  - Android `.apk` build for direct sideloading.
  - iOS Xcode project & TestFlight build configuration.
  - End-to-end QA checklist across desktop and mobile targets.

---

## 7. Open Decisions for User Approval

Before we begin Phase 0, please confirm your preferences on these four points:

1. **Tech Stack Approval:** Are you comfortable with **Flutter (Dart)** for the cross-platform app + **Python** for the local AI Speech & Voice Cloning engine?
2. **Voice Engine Preference (Offline vs. Cloud vs. Both):**
   - **Both (Recommended):** Free local/offline expressive voices + local voice cloning out of the box, with an optional toggle in Settings to plug in a Cloud API (like ElevenLabs or OpenAI) for maximum emotional realism and ultra-low battery use on MS Surface / mobile.
   - **100% Local / Offline Only:** No cloud APIs at all (100% private & free, though local voice cloning will be slower on laptops without a dedicated GPU or Apple Silicon).
   - **Cloud-First:** Lightweight app that relies on a cloud TTS/cloning API (fastest, best quality on all devices, requires API key / small usage cost).
3. **Target Priority:** Should we build and polish **Windows + macOS first** (Phases 0–5), and then package **Android + iOS** in Phase 6 (keeping mobile compatibility in mind from Day 1)?
4. **GitHub Setup:** Should I initialize the local git repo and connect it to `https://github.com/aindrila-ghosh/PersonalBookReader` (branch `develop`) as our first step once you approve?
