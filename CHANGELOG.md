# Changelog

All notable changes to LightCHAT are documented here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/). Versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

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
