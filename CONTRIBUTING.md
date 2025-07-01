# Contributing to LightCHAT

Thanks for your interest. This doc covers how to set up a dev environment, coding standards, and the PR process.

## Prerequisites

- Python 3.11+
- Git
- Basic familiarity with Tkinter or CustomTkinter
- An API key for at least one supported provider (OpenAI, Anthropic, Groq, etc.)

## Dev environment setup

```bash
git clone https://github.com/sanchez314c/light-chat.git
cd light-chat

python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt

# Optional: CSM voice features
pip install -r requirements_csm.txt
```

Run from source:

```bash
python src/main.py

# Or use the platform scripts which handle venv automatically:
./run-source-linux.sh
./run-source-mac.sh
```

## Code standards

- Follow PEP 8. Max line length 100 chars.
- Type hints on all new functions and methods.
- Docstrings on all public functions and classes.
- No hardcoded API keys or secrets. Use `os.getenv()` or the config file at `~/.lightchat_config.json`.
- All user inputs that touch the DB must use parameterized queries (the existing code uses sqlite3 with `?` placeholders — keep that pattern).
- Handle exceptions explicitly. The app has broad `except Exception` in several places for resilience, but new code should catch specific exceptions where possible.

## Project structure

```
src/main.py                 # The entire application (LightChat class + providers + DB)
src/csm_integration.py      # Optional CSM voice module (CSMProcessor, MPSAudioRecorder)
src/csm_patch.py            # Utility to patch main.py with CSM hooks
tests/unit/                 # pytest test suite
scripts/build-linux.sh      # PyInstaller build for Linux
```

The app is deliberately a single large file (`src/main.py`). Don't split it unless there's a strong reason — the "single file" design is intentional.

## Running tests

```bash
pytest tests/

# With coverage
pytest --cov=src tests/

# Specific test file
pytest tests/unit/test_csm_integration.py
```

## Submitting a pull request

1. Fork the repo and create a branch from `main`:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. Make your changes. Keep commits focused and messages descriptive.

3. Test on your platform. If you change UI, test at 1280x800 and 1920x1080.

4. Open a PR against `main`. Include:
   - What the change does and why
   - Screenshots if you changed the UI
   - Which providers you tested against (if relevant)
   - Reference any related issues

## Areas that need work

**High priority:**
- Unit tests for provider classes (OpenAIProvider, AnthropicProvider, etc.)
- Unit tests for DB functions (init_database, conversation CRUD)
- Error handling improvements for rate limit responses
- Accessibility improvements (keyboard navigation, screen reader support)

**Medium priority:**
- Additional themes beyond the current dark mode
- Better import support (Claude.ai export format, ChatGPT export improvements)
- Whisper integration improvements for non-English languages
- Windows-specific UI polish

**Low priority:**
- Plugin system for custom tool integrations
- Conversation sharing / export to shareable formats
- Mobile-friendly web view mode

## Reporting bugs

Open a GitHub issue. Include:
- OS and Python version (`python --version`)
- LightCHAT version
- The full error traceback (check the terminal output)
- Steps to reproduce

For security vulnerabilities, see [SECURITY.md](SECURITY.md).

## Code of conduct

See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
