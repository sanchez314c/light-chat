# LightCHAT — AI Assistant Context

## What this project is

LightCHAT is a desktop AI chat app built with Python and CustomTkinter. Single file app (~4800 lines in `src/main.py`). No Electron, no Node.js. Connects to 10+ AI providers, stores history in SQLite locally.

## Tech stack

- Python 3.11+
- CustomTkinter 5.2+ (dark mode, blue theme)
- SQLite via `sqlite3` stdlib — DB at `~/.lightchat_ultimate/conversations.db`
- Config JSON at `~/.lightchat_config.json`
- openai, anthropic, google-generativeai, groq (optional imports, gracefully handled)
- tiktoken for token counting, Pygments for code highlighting, markdown for rendering
- pygame for TTS audio playback, Pillow for image handling
- Optional: CSM (Conversational Speech Model) for voice with emotion detection

## Project structure

```
src/main.py                 # Entire application — single file by design
src/csm_integration.py      # Optional CSM voice module (CSMProcessor, MPSAudioRecorder)
src/csm_patch.py            # Utility to patch main.py with CSM hooks
assets/                     # Icons and background images
scripts/build-linux.sh      # PyInstaller Linux build
tests/unit/                 # pytest test suite
legacy/                     # Archived versions v0.0.0 through v0.3.0
```

## Key classes in main.py

- `LightChat(ctk.CTk)` — main app window, all UI, all orchestration (line ~723)
- `APIProvider` — abstract base class for all providers (line ~285)
- `OpenAIProvider` — handles OpenAI, Mistral, Perplexity, xAI, DeepSeek via OpenAI-compatible API
- `AnthropicProvider`, `GeminiProvider`, `GroqProvider`, `LocalProvider`, `OpenRouterProvider`, `MetaAIProvider`
- `PROVIDER_CLASSES` dict maps display names to provider classes

## Key global functions

- `load_config()` / `save_config()` — JSON config at `~/.lightchat_config.json`
- `init_database()` — creates/migrates SQLite DB (safe to run repeatedly, uses `ALTER TABLE ... ADD COLUMN` in try/except)
- `API_COSTS` dict — per-1K-token pricing for all known models

## Database schema

Tables: `conversations`, `messages`, `drafts`, `templates`, `folders`, `attachments`

Important: `init_database()` uses try/except ALTER TABLE for migrations — no migration framework. New columns added inline.

## Build commands

```bash
# Run from source (Linux)
./run-source-linux.sh          # creates venv, installs deps, runs src/main.py

# Run directly
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python src/main.py

# Build standalone binary (Linux)
./scripts/build-linux.sh       # outputs to dist/lightchat
```

## API key config

Keys loaded from env vars first, then `~/.lightchat_config.json`. Set via Help > API Keys in the app.

Env vars: `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, `GROQ_API_KEY`, `OPENROUTER_API_KEY`, `XAI_API_KEY`, `DEEPSEEK_API_KEY`, `MISTRAL_API_KEY`, `PERPLEXITY_API_KEY`

## Gotchas

1. **Single file is intentional.** Do not refactor into modules without a strong reason. The `src/components/`, `src/core/`, etc. directories exist but are empty — leftovers from an earlier modular attempt that was abandoned.
2. **Perplexity requires alternating user/assistant messages.** The app handles this by merging consecutive same-role messages. If you add provider logic, account for this.
3. **xAI (Grok) does not support `presence_penalty` or `frequency_penalty`.** These are stripped before the API call.
4. **Gemini has no system role.** System prompt is prepended to the first user message.
5. **Anthropic does not support `presence_penalty`, `frequency_penalty`, or `top_p`** — these are stripped.
6. **Together.ai and Meta AI providers are commented out** — they were not working reliably.
7. **macOS TTS requires AppKit** (`from AppKit import NSSpeechSynthesizer`) — not available on Linux/Windows, handled with try/except.
8. **CSM voice module requires separate `requirements_csm.txt`** — do not install by default.
9. **`pygame.mixer.init()` runs at module level** — audio init happens on import.
10. **Model list loading is async** (threading + `self.after()`). UI never blocks on API calls.
