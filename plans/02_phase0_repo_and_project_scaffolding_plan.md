# Phase 0 Plan: Repository Setup & Project Scaffolding

> **Branch:** `chore/initial-project-setup` → PR to `develop`  
> **Parent Plan:** `plans/01_personal_book_reader_master_plan.md`

---

## 1. Goal
Set up the development environment, connect the local workspace to the remote GitHub repository (`https://github.com/aindrila-ghosh/PersonalBookReader`) with `develop` as the default branch, and scaffold the clean foundational structure for both the **Flutter client application (`app/`)** and the **Python Speech & PDF Engine (`engine/`)**.

---

## 2. Environment Findings & Tooling Plan
Inspection of this Apple Silicon Mac (`arm64`, macOS 26.5.2) found:
- **Available:** Homebrew (`/opt/homebrew/bin/brew`), Python 3.13 (`/opt/homebrew/bin/python3.13`), CMake, SQLite, OpenSSL.
- **Missing (to install via Homebrew):**
  - `git` (for version control and GitHub sync)
  - `gh` (GitHub CLI for creating/managing Pull Requests cleanly)
  - `flutter` (Flutter SDK for the cross-platform app)
- **Important Note for Local Native macOS Compilation:** Full **Xcode** is not currently installed in `/Applications`. Flutter can scaffold, analyze, and run all unit/widget tests without Xcode, and **GitHub Actions CI** can also compile Windows/macOS/Android artifacts. Installing Xcode from the Mac App Store will be needed when running or compiling the native macOS desktop build directly on this Mac.

---

## 3. Repository & Branch Strategy
1. Initialize git in `/Users/soumalya/Documents/Aindrila/MyProjects/mybookreader` (or sync with existing remote history if any commits exist on `PersonalBookReader`).
2. Add remote `origin` pointing to `https://github.com/aindrila-ghosh/PersonalBookReader.git`.
3. Establish `develop` as the default branch containing the initial baseline (`ai_assistant_readme.md`, `plans/01_personal_book_reader_master_plan.md`, `.gitignore`, `README.md`).
4. Create branch `chore/initial-project-setup` from `develop` for the full project scaffolding.
5. Push `chore/initial-project-setup` and raise a Pull Request into `develop`. (Once merged, delete the feature branch per `ai_assistant_readme.md`.)

---

## 4. Target Directory Layout

```text
mybookreader/
├── ai_assistant_readme.md          # Project rules and assistant instructions
├── README.md                       # Human-friendly overview & quickstart
├── .gitignore                      # Ignores build artifacts, venvs, local DBs, API keys
├── plans/
│   ├── 01_personal_book_reader_master_plan.md
│   └── 02_phase0_repo_and_project_scaffolding_plan.md
├── app/                            # Flutter cross-platform client (Windows, macOS, Android, iOS)
│   ├── pubspec.yaml
│   ├── lib/
│   │   ├── main.dart               # App entry point with simple English comments
│   │   ├── app.dart                # Theme & root navigation shell
│   │   ├── core/                   # Constants, config, engine client interface
│   │   └── features/               # Feature-first folders (library, reader, voices, bookmarks, settings)
│   └── test/
│       └── widget_test.dart        # Baseline smoke test
└── engine/                         # Python FastAPI Speech, PDF & Voice Cloning engine
    ├── pyproject.toml              # Python project config & dependencies
    ├── requirements.txt            # Pinned core dependencies
    ├── src/
    │   └── bookreader_engine/
    │       ├── __init__.py
    │       ├── main.py             # FastAPI server with /health endpoint
    │       ├── config.py           # Engine settings (host, port, mode: local/cloud)
    │       ├── pdf/                # Placeholder for Phase 1 smart PDF extractor
    │       ├── tts/                # Placeholder for Phase 2 pluggable TTS + prosody
    │       └── voice_cloning/      # Placeholder for Phase 5 Voice Studio pipeline
    └── tests/
        └── test_health.py          # Baseline FastAPI health-check unit test
```

---

## 5. Verification Criteria
- `git status` and `git remote -v` confirm `origin` points to `https://github.com/aindrila-ghosh/PersonalBookReader.git` and `develop` is tracked.
- Python virtual environment (`engine/.venv`) installs cleanly and `pytest` passes `test_health.py`.
- Flutter project (`app/`) passes `flutter analyze` and `flutter test`.
- All code files include clear, simple English comments explaining what each module/function does.
- Pull Request from `chore/initial-project-setup` → `develop` is opened cleanly on GitHub.
