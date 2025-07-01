# Learnings & Gotchas

## Provider API quirks

### Perplexity requires alternating message roles
Perplexity's API rejects conversations where two user or two assistant messages appear consecutively. The app handles this in `OpenAIProvider.stream_generate()` by merging consecutive same-role messages and folding system prompts into the first user message. Any new code that builds message lists for Perplexity needs to account for this.

### xAI (Grok) does not support presence_penalty or frequency_penalty
Sending these parameters causes an API error with `presencePenalty` in the error string. The app detects `"x.ai"` in the base URL and strips these kwargs before the API call. Keep this stripping logic when adding new xAI models.

### Gemini has no system role
The Google Generative AI API does not accept a `system` role. System prompt content is prepended to the first user message. The role mapping also differs: `assistant` must be sent as `model`.

### Anthropic strips several parameters
Anthropic's Messages API does not accept `presence_penalty`, `frequency_penalty`, or `top_p`. The `AnthropicProvider` explicitly builds a clean kwargs dict with only `max_tokens` and `temperature`.

### Together.ai only accepts a limited param set
Supported: `temperature`, `max_tokens`, `top_p`, `stop`. Everything else must be stripped.

### Ollama uses a different endpoint pattern
`LocalProvider` calls `/api/generate` (not `/api/chat`). It serializes the message list to a role-prefixed prompt string manually. The response format is newline-delimited JSON chunks, not SSE.

---

## Architecture decisions

### Single-file by design
The codebase consolidated from a modular structure (v0.3.0-mod had separate provider files, plugin system, database layer) back to a single `src/main.py`. The modular dirs (`src/components/`, `src/core/`, etc.) are empty and should stay that way unless there's a compelling reason to split.

### DB migration via try/except ALTER TABLE
There is no migration framework. `init_database()` runs `ALTER TABLE ... ADD COLUMN` for each new column inside a try/except block that silently ignores errors. This works fine for additive schema changes. Destructive changes (rename, drop, type change) would need manual migration logic.

### Streaming uses threading + `self.after()`
All API calls run in daemon threads. UI updates happen via `self.after(0, callback)` to marshal back to the main thread. Do not update tkinter widgets directly from threads.

### Model loading deferred 1 second after startup
`self.after(1000, self.load_models)` — model list fetching is delayed to let the UI render first. API calls at startup would freeze the window during initialization.

---

## Platform specifics

### macOS TTS requires AppKit
`from AppKit import NSSpeechSynthesizer` only works on macOS with pyobjc installed. It's wrapped in try/except at module level. The `MACOS_TTS_AVAILABLE` flag gates all calls to it.

### tkinter missing on Linux
Many Linux distros don't include tkinter with their default Python package. `sudo apt-get install python3-tk` is the fix. The run scripts don't check for this — if tkinter is missing, the app fails with a clear import error.

### pygame.mixer.init() at module level
Audio system initialization runs on import. If audio hardware is unavailable, this prints a warning but does not crash. The TTS features will silently fail if the mixer didn't initialize.

---

## CSM integration

### CSM is optional and fragile
The CSM (Conversational Speech Model) integration in `src/csm_integration.py` tries two import paths (`from csm import ...` and `from libs.csm import ...`) and raises `ImportError` with a helpful message if neither works. It requires a separate model download. Don't make it a hard dependency.

### MPS detection is wrong
`csm_integration.py` prints "MPS acceleration available for AMD RX580" but MPS (Metal Performance Shaders) is an Apple Silicon technology. The print message appears to have been copied from a macOS project and not updated. The actual detection `torch.backends.mps.is_available()` is correct for macOS; it will return False on Linux.

---

## Known rough edges

- The duplicate "New Chat" menu item in File menu (one is disabled) — probably a copy-paste artifact
- `self.current_response_widget` and `self.current_response_label` serve slightly overlapping purposes during streaming — both exist for historical reasons
- `rate_limit_tracker` is initialized but rate limiting enforcement is basic; no actual backoff or retry logic
- Together.ai and Meta AI providers are commented out with `# Commented out - not working` — they have functional implementations but were disabled due to reliability issues
