# FAQ

## Setup

**Q: What's the fastest way to get running?**

On Linux:
```bash
git clone https://github.com/sanchez314c/light-chat.git
cd light-chat
./run-source-linux.sh
```

The script handles venv creation and dependency install automatically.

**Q: Do I need all the API keys?**

No. You only need a key for the providers you want to use. The app starts with OpenAI selected — if you don't have an OpenAI key, switch providers in the right panel.

**Q: Where does the app store my data?**

- Conversations: `~/.lightchat_ultimate/conversations.db` (SQLite)
- API keys and settings: `~/.lightchat_config.json`

Nothing leaves your machine except the API calls you make to AI providers.

**Q: I'm on Linux and get `No module named 'tkinter'`**

```bash
sudo apt-get install python3-tk
```

---

## Providers

**Q: How do I use a local Ollama instance?**

Select "Local (Ollama)" in the provider dropdown. The default URL is `http://localhost:11434`. You can change it in the right panel settings. Ollama must be running and have models pulled (`ollama pull llama3.2`).

**Q: Perplexity gives me errors about message alternation**

Start a new conversation. Perplexity requires strict user/assistant alternation. The app handles this automatically, but imported or manually edited conversations may have consecutive same-role messages that cause issues.

**Q: xAI (Grok) errors about presencePenalty**

Set presence_penalty to 0 in Advanced Settings. xAI does not support this parameter. The app strips it before API calls but older conversation sessions may have it cached in settings.

**Q: OpenRouter shows no models even with a valid key**

OpenRouter's model list can be slow to respond. Reload models by switching providers and switching back, or restart the app.

**Q: Together.ai and Meta AI are missing from the provider list**

These providers are commented out in `PROVIDER_CLASSES` (line ~707 of `src/main.py`). They were not working reliably. Meta models can be accessed through OpenRouter instead.

---

## Features

**Q: How do I export a conversation?**

Three ways:
- Menu: Conversation > Export > (Markdown / HTML / JSON)
- Right-click a conversation in the sidebar
- Keyboard: no default shortcut, use the menu

**Q: Can I import from ChatGPT?**

Yes: File > Import > From ChatGPT Export. Supports the standard ChatGPT JSON export format.

**Q: How does cost tracking work?**

The app uses `tiktoken` to count tokens before sending, and updates `messages.cost` and `conversations.total_cost` in the DB after each response. Per-1K-token rates are in the `API_COSTS` dict in `src/main.py`. Unknown models fall back to `"default": {"input": 0.002, "output": 0.002}`.

**Q: What TTS options are available?**

- macOS native (via AppKit's NSSpeechSynthesizer) — macOS only
- OpenAI TTS (`tts-1` model, voices: alloy, echo, fable, onyx, nova, shimmer)
- ElevenLabs (requires ElevenLabs API key)
- None (disable TTS)

Configure via Help > TTS Settings.

**Q: What is the CSM integration?**

CSM (Conversational Speech Model) is an optional voice module that adds:
- Speech-to-text via Whisper with emotion detection
- Emotion labels: happy, sad, angry, neutral, surprised, fear, disgust, contempt
- MPS acceleration (Apple Silicon)

It requires `requirements_csm.txt` and a CSM model install. It's off by default and not needed for standard use.

---

## Development

**Q: Why is everything in one file?**

Intentional design. A single `src/main.py` is easy to navigate, grep, and distribute. The `src/components/`, `src/core/` directories exist but are empty — from a modular attempt that was abandoned. Don't add to those directories without discussion.

**Q: How do I run tests?**

```bash
source venv/bin/activate
pytest tests/
pytest --cov=src tests/      # with coverage
```

**Q: How do I build the binary?**

```bash
./scripts/build-linux.sh
# Binary at dist/lightchat
```
