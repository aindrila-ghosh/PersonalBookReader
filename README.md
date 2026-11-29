# Personal Book Reader

Personal Book Reader is a Flutter desktop app with a Python companion engine. The Phase 0 scaffold includes an empty library and an engine health endpoint. See the [master plan](plans/01_personal_book_reader_master_plan.md) for PDF import, speech, and the rest of the roadmap.

## Run the engine

From the repository root, create a virtual environment with Python 3.11 or newer.

```sh
cd engine
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[test]"
python -m pytest
bookreader-engine
```

On Windows PowerShell, use `py -3 -m venv .venv` and `.\.venv\Scripts\Activate.ps1` to create and activate the environment.

Open `http://127.0.0.1:8765/health` to check that the engine is running. The engine defaults to loopback and local mode. Set `BOOKREADER_HOST`, `BOOKREADER_PORT`, or `BOOKREADER_MODE` to override them. The mode is reported by the health endpoint for now.

## Run the Flutter app

Install the Flutter stable SDK. From the repository root, generate the native runner for your platform.

```sh
cd app
flutter create --no-pub --project-name personal_book_reader --platforms=macos .
flutter pub get
flutter analyze
flutter test
flutter run -d macos
```

Use `windows` in place of `macos` on Windows. Building the native app requires Xcode on macOS or Visual Studio with Desktop development with C++ on Windows. CI generates the runners and builds on both platforms. The library screen can launch independently of the engine in Phase 0.
