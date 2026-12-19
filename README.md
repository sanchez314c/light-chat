> **IN PROGRESS. USE AT YOUR OWN RISK.**
> This project is unfinished and changes without notice.

# LightCHAT

**A fast, minimal AI chat desktop app built with Python and CustomTkinter.**

No Electron. No Node.js. No 500MB download. Just a single Python entry point, a handful of dependencies, and a native-feel UI that starts in under a second.

[![Python](https://img.shields.io/badge/Python-3.11+-blue)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey)](docs/INSTALLATION.md)

---

## What it does

LightCHAT gives you a full-featured AI chat interface that runs locally, stores conversation history in SQLite, and connects to 10+ AI providers. You own your data — nothing leaves your machine except the API calls you make.

**Supported providers:** OpenAI, Anthropic Claude, Google Gemini, Groq, Mistral, Perplexity, xAI (Grok), DeepSeek, OpenRouter, Local Ollama

**Key features:**
- Multi-provider switching with live model lists fetched from each API
- Full conversation history in a local SQLite database (`~/.lightchat_ultimate/conversations.db`)
- Real-time token counting and cost tracking per message and per session
- Streaming responses with progressive text rendering
- Speech-to-text via Whisper and text-to-speech via macOS native, OpenAI TTS, or ElevenLabs
- Markdown and syntax-highlighted code blocks
- Conversation folders, search, export (Markdown/HTML/JSON), templates
- Optional CSM (Conversational Speech Model) integration for advanced voice with emotion detection

## Quick start

```bash
git clone https://github.com/sanchez314c/light-chat.git
cd light-chat

# Linux
./run-source-linux.sh

# macOS
./run-source-mac.sh

# Windows
run-source-windows.bat
```

The run scripts create a virtualenv, install dependencies, and launch the app automatically.

Or run directly:

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python src/main.py
```

## Installation

See [docs/INSTALLATION.md](docs/INSTALLATION.md) for full setup instructions including platform-specific notes and standalone binary builds.

## Configuration

API keys are stored in `~/.lightchat_config.json`. You can set them via the app's **Help → API Keys** dialog, or set environment variables:

```
OPENAI_API_KEY
ANTHROPIC_API_KEY
GEMINI_API_KEY
GROQ_API_KEY
OPENROUTER_API_KEY
XAI_API_KEY
DEEPSEEK_API_KEY
MISTRAL_API_KEY
PERPLEXITY_API_KEY
```

## Project layout

```
light-chat/
├── src/
│   ├── main.py              # Full application (~4800 lines)
│   ├── csm_integration.py   # Optional CSM voice module
│   ├── csm_patch.py         # CSM patcher utility
│   └── integrate_csm_direct.py
├── assets/                  # Icons and background images
├── scripts/
│   ├── build-linux.sh       # PyInstaller Linux build
│   └── utilities/           # Logo resize and other tools
├── tests/
│   └── unit/                # pytest test suite
├── docs/                    # Full documentation
├── legacy/                  # Archived versions v0.0.0 through v0.3.0
├── archive/                 # Timestamped backups
├── requirements.txt         # Core dependencies
└── requirements_csm.txt     # Optional CSM dependencies
```

## Building a standalone binary

```bash
./scripts/build-linux.sh
# Binary outputs to dist/lightchat
```

See [docs/BUILD_COMPILE.md](docs/BUILD_COMPILE.md) for all platforms.

## Documentation

| Doc | Description |
|-----|-------------|
| [docs/QUICK_START.md](docs/QUICK_START.md) | Fastest path to running |
| [docs/INSTALLATION.md](docs/INSTALLATION.md) | Full setup guide |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | How the app is structured |
| [docs/API.md](docs/API.md) | Provider API reference |
| [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) | Common issues |
| [docs/FAQ.md](docs/FAQ.md) | Frequently asked questions |
| [CHANGELOG.md](CHANGELOG.md) | Version history |

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). PRs welcome — the codebase is a single Python file which makes it easy to navigate.

## License

MIT — see [LICENSE](LICENSE).

Copyright (c) 2025 Jason Paul Michaels
