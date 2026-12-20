# Changelog

All notable changes to LightCHAT are documented here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/). Versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.4] - 2026-10-21

### Added
- z.ai endpoint toggle in Settings → Provider: `coding` (Coding Plan subscription) vs `chat` (pay-as-you-go GLM API). Persisted as `zai_endpoint` in `~/.lightchat_config.json`; default `coding`
- `glm-5.3-flashx` added to pricing table and default model list (0-cost, subscription-included)

### Changed
- Default model is now `glm-5.3-flash` (was `gpt-4o`); last-used model persists across restarts (`model` in config)
- Default z.ai models reordered: `glm-5.3-flash`, `glm-5.3-flashx`, `glm-5.3`
- z.ai base URL resolves at provider init via `get_zai_base_url()` (both endpoints OpenAI-compatible; key passed as `ZAI_API_KEY`/`GLM_API_KEY` env)

### Verified
- Coding Plan endpoint live test: HTTP 200, `glm-5.3-flash` replied "online" (61 tok; reasoning model — empty `content` expected at low `max_tokens`)
- Chat (pay-as-you-go) endpoint returns 429/1113 for this key (no balance) — toggle exists for when a PAA key is added
## [1.0.5] - 2026-10-21

### Added
- Advanced generation parameters with Open WebUI v0.12.3 parity: OpenAI schema (temperature, top_p, top_k, min_p, max_tokens, presence_penalty, frequency_penalty, repeat_penalty, seed, stop, reasoning_effort, logit_bias) and Ollama schema (adds num_ctx, num_predict, repeat_last_n, num_keep); auto-swaps with selected provider; rendered in Settings → Parameters → Advanced Parameters
- Provider-native delivery: SDK-unknown extras (top_k, min_p, repeat_penalty) sent via `extra_body` to OpenAI-compatible backends (z.ai, vLLM, OpenRouter); Ollama options mapped natively; Anthropic gains top_p/top_k/stop_sequences; Gemini gains top_k/stop_sequences/seed; Groq gains stop/seed/penalties; strict backends get an automatic classic-set retry
- System prompt is now persisted to the conversation on every send — previously box edits were lost on restart/conversation switch, and re-pasting the persona into the chat input sent it as a user message (looked like a "block")

### Changed
- `max_tokens` default 2048 → unset (0 = API default; same for Ollama `num_predict`). GLM-5.3 is a reasoning model: reasoning tokens consumed the hard cap and replies came back empty/truncated, which presented as refusal-like behavior

### Verified
- 8/8 param-pipeline unit tests pass (parsing, schema routing, zero-omission, garbage tolerance)
- Live E2E through deployed provider code: full advanced payload → z.ai Coding Plan endpoint, glm-5.3-flash streamed correct reply
## [1.1.0] - 2026-10-21

### Changed
- **Bare-payload philosophy (default, no toggle):** the app now sends ONLY explicitly-set values. Every harness default removed from every provider path (OpenAI-compatible, Anthropic, Gemini, Groq, Ollama, Together). Unset slider = field omitted from the request = provider/model default, matching raw API calls and how Hermes/BetterClaw talk to GLM. 0 = "not set" for all sliders; empty entries never sent
- Context limit default "Last 50 Messages" → "All Messages" (full history by default; opt-in trimming only via the dropdown). Stale saved value cleared in existing configs
- One-time advanced-params migration (schema v2): values persisted by older default-injecting builds are treated as stale, not user-set, and reset bare once

### Noted
- Anthropic `max_tokens` keeps a 4096 fallback only because the API requires the field (constraint, not preference)
## [1.0.3] - 2026-03-14

### Security
- API keys no longer written to disk in `~/.lightchat_config.json` — stripped before every save
- HTML export now escapes all content to prevent XSS in exported files
- Replaced `tempfile.mktemp()` (TOCTOU race) with `tempfile.mkstemp()` in all three TTS/audio paths

### Fixed
- Non-streaming mode called `stream_generate` twice, causing double API billing
- `PRAGMA foreign_keys=ON` was only set at DB init, not per connection — ON DELETE CASCADE never fired
- Empty streaming widget left on screen after provider errors
- `_update_streaming_message` opened a DB connection on every streaming chunk (performance)
- `pygame.mixer.init()` crashed app startup on systems with no audio device
- Three duplicate method definitions removed (`highlight_search_results`, `manage_templates`, `apply_template`)
- Duplicate disabled "New Chat" entry removed from File menu
- All bare `except: pass` clauses replaced with typed exception handlers
- Lambda closures in error handlers now capture values, not references
- `save_config` debounced on opacity slider to prevent I/O storm
- `LocalProvider` now shows actionable error when Ollama is not running
- `OpenRouterProvider` no longer accesses private `_client.headers` attribute

### Changed
- Added `get_db_connection()` helper — all 42 DB connections now use WAL + foreign keys
- `gc` moved to module-level imports
- `requirements.txt` updated with missing `anthropic`, `groq`, and optional voice dependencies

---

## [1.0.2] - 2026-03-14

### Changed
- Full compliance audit executed: AGENTS.md synced from CLAUDE.md
- .gitignore updated: added *.backup.*, screenshots/, *.icns patterns
- All empty directories seeded with .gitkeep (28 dirs)
- resources/icons/.gitkeep added
- All .sh scripts verified chmod +x
- VERSION_MAP.md updated to 2026-03-14
- No OS junk files found (clean)
- No Electron stack — port injection step skipped (pure Python/CustomTkinter app)

---

## [1.0.1] - 2026-03-14

### Changed
- Documentation standardized to 27-file standard
- README rewritten with accurate project description and layout
- CONTRIBUTING.md updated with current project structure and commands
- LICENSE updated: copyright holder corrected to Jason Paul Michaels
- New files created: SECURITY.md, CODE_OF_CONDUCT.md, CLAUDE.md, VERSION_MAP.md (updated)
- New docs: docs/API.md, docs/FAQ.md, docs/LEARNINGS.md, docs/PRD.md, docs/TODO.md, docs/WORKFLOW.md, docs/DEPLOYMENT.md
- GitHub issue and PR templates added under .github/
- Superseded docs archived to archive/docs-pre-standardization-20260314/

---

## [1.0.0] - 2026-02-07

### Added
- Production release of LightCHAT multi-provider AI chat application
- CSM (Conversational Speech Model) integration for advanced voice input with emotion detection
- Cross-platform run scripts: run-source-linux.sh, run-source-mac.sh, run-source-windows.bat
- Comprehensive documentation suite in docs/
- Automated build system using PyInstaller (scripts/build-linux.sh)
- Virtual environment support with auto-installation in run scripts
- 10+ AI provider support: OpenAI, Anthropic, Google Gemini, Groq, Mistral, Perplexity, xAI, DeepSeek, OpenRouter, Local Ollama

### Changed
- Project reorganized from multi-version structure to single production version at root
- All legacy versions (v0.0.0 through v0.3.0-mod) moved to legacy/ directory
- Source entry point is now src/main.py

### Fixed
- Cross-platform compatibility issues in run scripts
- Missing UI element references (info_label, input_counter) resolved
- Streaming message widget reference handling corrected
- Rate limiting tracker initialization fixed

---

## [0.3.1-csm] - 2025-11-21

### Added
- CSM integration: csm_integration.py with CSMProcessor and MPSAudioRecorder classes
- MPS acceleration detection for Metal Performance Shaders
- Emotion detection in voice input (happy, sad, angry, neutral, surprised, fear, disgust, contempt)
- CSM model size selection: tiny/base/small/medium/large
- requirements_csm.txt with pinned versions for ML dependencies

### Changed
- UI enhancements and panel refinements
- Source code modularization into src/ directory

---

## [0.3.0-mod] - 2025-11-21

### Changed
- Modular architecture: separate src/core/, src/utils/, ui/ directories
- Provider system abstracted: anthropic_provider.py, google_provider.py, groq_provider.py, openai_provider.py
- Plugin system introduced: memory, shell, web_search plugins
- Database layer separated into src/core/database/

---

## [0.2.0-beta] - 2025-08-21

### Added
- Beta development branch with UI refinements
- CustomTkinter integration replacing raw tkinter
- Advanced settings panel with tabbed interface
- Token counting with tiktoken integration

---

## [0.1.0] - 2025-08-21

### Added
- First full project version with modular architecture
- Build system with PyInstaller and .spec file
- Comprehensive build scripts
- Documentation structure in docs/

---

## [0.0.9] - 2025-06-13

### Added
- Final single-file snapshot (85KB)
- Feature-complete revision including conversation history, cost tracking, TTS

---

## [0.0.0] - 2025-05-09

### Added
- Initial prototype (20KB single Python file)
- Basic AI chat with OpenAI API
- Tkinter UI with conversation list and chat area
- SQLite storage for conversation history

---

[1.0.1]: https://github.com/sanchez314c/light-chat/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/sanchez314c/light-chat/releases/tag/v1.0.0
[0.3.1-csm]: https://github.com/sanchez314c/light-chat/releases/tag/v0.3.1-csm
[0.3.0-mod]: https://github.com/sanchez314c/light-chat/releases/tag/v0.3.0-mod
[0.2.0-beta]: https://github.com/sanchez314c/light-chat/releases/tag/v0.2.0-beta
[0.1.0]: https://github.com/sanchez314c/light-chat/releases/tag/v0.1.0

## 2026-12-13 23:4x - BoltAI archive import + z.ai/vLLM providers on Omarchy

### Added
- `scripts/import_boltai.py`: imports BoltAI chat archives (MacOS-VM sqlite + MacPro
  live sqlite) into `~/.lightchat_ultimate/conversations.db`. Idempotent (dedupe on
  title+created_at, tags `boltai-vm`/`boltai-pro`), files imports under the
  "BoltAI Archive" folder, converts timestamps to ISO, skips function/boltai role
  rows and literal-'None' values. Imported this run: 2,584 conversations /
  73,540 messages (2024-12-25 to 2025-12-24), 0 errors.
- Provider `vLLM (local)`: OpenAI-compatible provider for the local vLLM server
  (http://127.0.0.1:8080/v1, no auth). Wired into PROVIDER_CLASSES,
  get_provider_instance, both api_key maps (no-key exempt), the send-path key
  guard, and the provider dropdown.

### Fixed
- pygame.mixer.init() crashed startup on Linux when the mixer submodule is absent
  (NotImplementedError, not pygame.error). Init is now guarded broadly with a
  MIXER_AVAILABLE flag; both TTS playback functions early-return with a status
  message when audio is unavailable.

### Environment (Omarchy)
- Config `~/.lightchat_config.json` created (zai_api_key, zai_endpoint=coding);
  venv deps installed from requirements.txt; system package `tk` installed
  (Python 3.14 tkinter needed libtk8.6).
- Verified live: z.ai coding endpoint 13 GLM models + chat reply via the key;
  vLLM endpoint serving swift-1.5-qwen3.8-27b-opencode-w4a16-autoround.
