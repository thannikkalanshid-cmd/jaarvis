# Jarvis Desktop Assistant

Jarvis is a modular Windows desktop-assistant foundation. Milestone 1 provides typed configuration, production-oriented logging, and a minimal FastAPI service. AI, voice, automation, and browser-control capabilities are intentionally deferred.

## Architecture

`main.py` is the composition root. It loads `core.config.Settings`, configures logging through `core.logging`, and injects settings into the FastAPI application produced by `app.factory`. The application registers HTTP routes from `api.routes`; currently this is only `GET /health`.

The feature packages (`brain`, `voice`, `skills`, `memory`, and `automation`) are deliberately empty package boundaries. Future milestones can add components without mixing feature logic into API or infrastructure code.

## Prerequisites

- Windows 10 or Windows 11
- Python 3.12 or later: `py --version`
- Visual Studio Code (recommended)

## Setup

Open PowerShell in the project directory and run:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

If PowerShell blocks activation, run this once for your user account, restart PowerShell, and activate again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## Configuration

Copy `.env.example` to `.env` and adjust settings as needed. All settings use the `JARVIS_` prefix. The `.env` file is ignored by Git and must never contain committed secrets.

| Variable | Default | Purpose |
| --- | --- | --- |
| `JARVIS_ENVIRONMENT` | `development` | Runtime mode: `development`, `test`, or `production` |
| `JARVIS_DEBUG` | `false` | Enables FastAPI debug behavior |
| `JARVIS_HOST` | `127.0.0.1` | Interface on which the API listens |
| `JARVIS_PORT` | `8000` | API port |
| `JARVIS_LOG_LEVEL` | `INFO` | Minimum level written to logs |
| `JARVIS_LOG_DIR` | `logs` | Directory for rotating log files |

## Run

With the virtual environment active:

```powershell
python main.py
```

Expected startup output includes a line similar to:

```text
INFO | __main__ | Starting Jarvis Desktop Assistant in development mode
```

Then verify the service in a second PowerShell window:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

Expected response:

```text
status
------
ok
```

Interactive API documentation is available at `http://127.0.0.1:8000/docs` while the service is running.

## Test

Run the foundational test suite:

```powershell
pytest
```

Expected result:

```text
1 passed
```

## Common errors

- **`py` is not recognized:** install Python 3.12+ from python.org and select the option to add Python to PATH.
- **PowerShell refuses activation:** use the `Set-ExecutionPolicy` command from the setup section, then open a new PowerShell window.
- **`ModuleNotFoundError`:** confirm `(.venv)` appears in the prompt and rerun `pip install -r requirements.txt`.
- **Address already in use:** change `JARVIS_PORT` in `.env`, for example to `8001`.
- **Settings validation error:** compare `.env` values with `.env.example`; ports must be whole numbers from 1 through 65535.

## Voice Layer (Milestone 2)

The voice layer is intentionally independent of FastAPI and AI providers. `voice.contracts` defines swappable recognition and synthesis interfaces plus domain exceptions. `voice.listen.SpeechRecognizer` records one microphone utterance with `sounddevice`, stops after sustained silence or a timeout, and transcribes it locally with `faster-whisper`. `voice.speak.SpeechSynthesizer` asynchronously requests Edge TTS, plays a temporary MP3 in a worker thread, and always removes that file.

The manual demo in `voice.demo` composes both services. It speaks the greeting, listens once, prints the recognized text, and repeats it.

### Install voice dependencies

With the virtual environment active, install all project dependencies (including voice packages):

```powershell
pip install -r requirements.txt
```

`faster-whisper` downloads the selected Whisper model on first transcription. The default `base` model needs an internet connection for that first download and then runs locally.

### Run the voice demo

```powershell
python -m voice.demo
```

Expected interaction:

```text
Jarvis: Hello, I am Jarvis.
Recognized text: Hello Jarvis
Jarvis: Hello Jarvis
```

### Test the voice layer manually

1. Confirm that Windows has a working default microphone and speaker in **Settings > System > Sound**.
2. Run `python -m voice.demo`.
3. Speak after the greeting and pause for approximately one second when finished.
4. Confirm that the console text matches your speech and that Jarvis repeats it.

### Voice troubleshooting

- **No speech detected:** speak louder, reduce background noise, or lower `RecognitionConfig.silence_threshold`.
- **Microphone capture failed:** allow desktop apps to access the microphone in Windows Privacy settings and verify the default input device.
- **First transcription is slow:** faster-whisper is downloading and loading the model; later runs reuse the cached model.
- **Synthesis failed:** Edge TTS needs an active internet connection; confirm that your firewall or proxy permits outbound HTTPS/WebSocket traffic.
- **No playback:** verify the default Windows output device and reinstall dependencies with `pip install -r requirements.txt`.

## Next milestone

The next milestone can connect this voice layer to an application command pipeline without introducing an LLM yet.

## AI Brain (Milestone 3)

The AI brain is independent of voice and desktop automation. `brain.llm` defines the common `LLMProvider` interface, concrete OpenAI and Ollama providers, and `AIService`, which adds timeout-aware retry behavior. `brain.prompts` owns the Jarvis system prompt. `brain.router` classifies text into high-level intents only; it does not perform actions. `brain.demo` reads one keyboard message and logs the LLM response.

Provider selection is centralized in one variable:

```dotenv
AI_PROVIDER=ollama
```

Change it to `openai` to use OpenAI. No application code changes are required.

### Configure a provider

Copy the example configuration if needed:

```powershell
Copy-Item .env.example .env
```

For Ollama, ensure the Ollama desktop application is running, then download the configured model once:

```powershell
ollama pull llama3.2
```

Use these `.env` values:

```dotenv
AI_PROVIDER=ollama
MODEL_NAME=llama3.2
OLLAMA_URL=http://127.0.0.1:11434
TEMPERATURE=0.2
```

For OpenAI, set a model available to your account and add your key locally:

```dotenv
AI_PROVIDER=openai
MODEL_NAME=gpt-4.1-mini
OPENAI_API_KEY=your_key_here
TEMPERATURE=0.2
```

Never commit `.env`. `OPENAI_API_KEY` is represented as a masked secret in the configuration layer and is never written to application logs.

### Install and run the AI demo

Install dependencies in the active virtual environment:

```powershell
pip install -r requirements.txt
```

Run the keyboard demo:

```powershell
python -m brain.demo
```

Type a message and press Enter. The console logger displays Jarvis's response. The demo deliberately uses logging rather than `print()` to keep console output consistent with the application logging policy.

### Run AI unit tests

```powershell
pytest tests/test_brain.py -q
```

These tests run entirely offline and do not contact OpenAI or Ollama.

### AI troubleshooting

- **Missing OpenAI key:** set `OPENAI_API_KEY` when `AI_PROVIDER=openai`.
- **OpenAI authentication error:** replace the local key with an active key that has access to the selected model.
- **Ollama network error:** start Ollama and confirm `OLLAMA_URL` matches its local server address.
- **Model unavailable:** run `ollama pull <MODEL_NAME>` or select an OpenAI model available to the configured key.
- **Timeout:** check internet connectivity for OpenAI, local Ollama health, and increase `JARVIS_AI_TIMEOUT_SECONDS` if needed.
- **Configuration validation error:** ensure `AI_PROVIDER` is exactly `openai` or `ollama`, and `TEMPERATURE` is between `0` and `2`.

## Skill System (Milestone 4)

Milestone 4 turns classified requests into local desktop actions. `skills.base` defines the required `BaseSkill` contract and structured `SkillResult`. `skills.registry` automatically imports Python modules in `skills/`, finds concrete `BaseSkill` implementations, and selects the highest-priority matching skill. `intent.executor` measures execution time, logs the selected skill, and returns `success`, `message`, `data`, and `execution_time`.

Available skills are implemented in these files:

- `skills.open_app`: launches only VS Code, Chrome, Notepad, Calculator, and File Explorer.
- `skills.browser`: opens Google, YouTube, GitHub, Google searches, and YouTube searches.
- `skills.terminal`: permits only `python --version`, `git --version`, and `dir`; destructive command patterns are rejected.
- `skills.calculator`: parses numeric arithmetic using a restricted `ast` evaluator, never `eval`.
- `skills.system`: reports CPU, RAM, disk, operating-system, and Python-version information.

To add a skill, create a new Python module under `skills/` with one zero-argument concrete `BaseSkill` subclass. The registry discovers it automatically the next time it is created; no central registration edit is needed.

### Install and run

Install the new system-information dependency with all project packages:

```powershell
pip install -r requirements.txt
```

Run the manual skill demonstration:

```powershell
python -m skills.demo
```

The demo executes these requests: Open VS Code, Open Chrome, Search Django ORM, Calculate `15*8`, Show CPU usage, and Run `python --version`. It will open installed desktop applications and a browser, so run it only when you want those actions.

### Run skill tests

```powershell
pytest tests/test_skills.py -q
```

The unit tests do not launch applications, open browsers, or run terminal commands. They verify calculator safety, terminal command blocking, registry selection, and structured executor results.

### Skill troubleshooting

- **Application will not open:** confirm it is installed and available on Windows `PATH`; VS Code must expose the `code` command.
- **Browser did not launch:** configure a default browser in Windows Settings.
- **Terminal command unavailable:** only the documented allowlist is supported; all other commands are intentionally rejected.
- **A destructive command is blocked:** this is expected safety behavior; Milestone 4 never permits deletion, formatting, shutdown, or recursive directory removal.
- **System-information import error:** activate the virtual environment and run `pip install -r requirements.txt`.

## Memory and Planner (Milestone 5)

Milestone 5 adds persistent local memory using SQLite and a planner that proposes steps without executing them. The database is created automatically at `data/jarvis.db` by default; change `JARVIS_MEMORY_DATABASE_PATH` in `.env` to use another location.

New file responsibilities:

- `memory.models`: immutable records for conversations, notes, and preferences.
- `memory.database`: SQLite connection lifecycle and idempotent table creation.
- `memory.repository`: parameterized SQL for the `conversation_history`, `notes`, `preferences`, and `tasks` tables.
- `memory.service`: dependency-injected facade for all memory capabilities and local-memory answers.
- `memory.conversation`, `memory.notes`, and `memory.preferences`: focused CRUD APIs over the repository.
- `memory.demo`: an end-to-end local demonstration of all memory operations.
- `planner.task`: persistent task model and priority enum.
- `planner.planner`: deterministic, non-executing request-to-plan conversion.

The AI demo injects `MemoryService` into `AIService`. Questions such as “What is my name?”, “What notes do I have?”, “What tasks are pending?”, and “What project am I working on?” are answered from local memory before any LLM request. Other questions continue to the configured provider.

The intent router now also classifies `remember`, `note`, `task`, `preference`, and `plan` requests. This milestone does not execute plans or introduce automatic memory-writing skills.

### Run the memory demo

```powershell
python -m memory.demo
```

It saves and retrieves a note, conversation, preference, and task, then creates a Django/VS Code plan. Demo data remains in the configured SQLite database so you can inspect it across runs.

### Run memory and planner tests

```powershell
pytest tests/test_memory.py tests/test_planner.py -q
```

These tests use pytest temporary SQLite databases and do not alter your normal `data/jarvis.db` file.

### Memory troubleshooting

- **Database cannot be opened:** ensure the configured database folder is writable and that no other process has an exclusive lock on the database file.
- **Memory response is unknown:** save the relevant preference or note first; for a name use the `user_name` preference and for a project use `current_project`.
- **Unexpected persistent demo data:** change `JARVIS_MEMORY_DATABASE_PATH` to a separate file or remove the chosen database when Jarvis is stopped.
- **Plan is too generic:** planner behavior is intentionally deterministic at this stage; future milestones can use the LLM to enrich plans while preserving the same plan contract.

## Desktop Automation (Milestone 6)

The automation layer receives explicit requests from skills and does not decide or execute actions autonomously. `automation.desktop` handles application launching, process inspection, graceful close, and explicit process termination while protecting core Windows processes. `automation.keyboard`, `automation.mouse`, and `automation.clipboard` provide focused input services. `automation.screenshots` saves full-screen or selected-monitor PNG captures. `automation.windows` lists and changes explicitly named window state.

Every service logs actions, failures, and timing where the action executes. Safety controls include coordinate validation before mouse input, exact-title window selection, blocked `Ctrl+Alt+Delete`, protected core processes, and no generic shell-command execution.

The existing `OpenApplicationSkill` now calls `DesktopAutomation` instead of launching a subprocess directly. The existing skill allowlist still controls which applications it may request.

### Install automation dependencies

```powershell
pip install -r requirements.txt
```

### Run the automation demo

```powershell
python -m automation.demo
```

The demo opens VS Code, waits briefly, types `Hello Jarvis` into the focused window, captures a screenshot in `screenshots/`, writes and reads clipboard text, reports the active window, and lists running processes. Run it only when you explicitly want those desktop actions.

### Run automation tests

```powershell
pytest tests/test_automation.py -q
```

These tests mock operating-system and GUI calls; they do not move the pointer, launch applications, capture your screen, or alter the clipboard.

### Automation troubleshooting

- **`code` is not recognized:** install VS Code and enable its command-line launcher, or test with another explicitly supported application through the skill layer.
- **PyAutoGUI fails on first use:** grant the application required accessibility/screen permissions and keep an interactive Windows desktop session open.
- **Screenshot capture fails:** update the graphics driver, ensure an active monitor is connected, and verify the `screenshots/` directory is writable.
- **Window title not found:** retrieve titles with `WindowAutomation.list_open_windows()` and use the exact title; ambiguous matches are intentionally rejected.
- **Process termination is blocked:** core Windows process names are protected. This is expected safety behavior.
