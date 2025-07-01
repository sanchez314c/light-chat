# LightCHAT Forensic Code Quality Audit

**Date:** 2026-03-14
**Auditor:** Master Control
**File audited:** `src/main.py` (5,978 lines), `requirements.txt`
**Status:** ALL FINDINGS FIXED

---

## Summary

| Severity | Count | Fixed |
|----------|-------|-------|
| CRITICAL | 2 | 2 |
| HIGH | 3 | 3 |
| MEDIUM | 12 | 12 |
| LOW | 11 | 11 |
| **Total** | **28** | **28** |

---

## CRITICAL

### C1 — XSS in HTML export
**File:** `main.py` → `export_conversation(format="html")`
**Issue:** `title`, `msg_content`, `role`, `timestamp`, and attachment names were injected raw into HTML output. Any conversation containing `<script>` tags or HTML entities would produce broken/malicious export files.
**Fix:** Applied `html.escape()` to all values before insertion. Added `<meta charset="utf-8">`.

### C2 — Non-streaming path called `stream_generate` twice
**File:** `main.py` → `_generate_response_thread`
**Issue:** The non-streaming branch called the provider's `stream_generate` twice — once discarding all output, then again trying to capture it. This caused double API billing and was logically broken.
**Fix:** Replaced with a single call using a capturing callback that collects the complete response.

---

## HIGH

### H1 — API keys persisted to plaintext config file on disk
**File:** `main.py` → `save_config()`
**Issue:** Every call to `save_config()` wrote all API keys (OpenAI, Anthropic, etc.) to `~/.lightchat_config.json` in plaintext. Any process or user with filesystem access could read all API credentials.
**Fix:** `save_config()` now strips all `*_api_key` fields before writing. Keys load from env vars at runtime; config stores only non-sensitive settings.

### H2 — `tempfile.mktemp()` race condition (TOCTOU)
**File:** `main.py` → `_record_audio`, `_play_openai_tts`, `_play_elevenlabs_tts`
**Issue:** `mktemp()` returns a path without creating the file, creating a window where another process could create a file at that path (symlink attack or data injection).
**Fix:** Replaced all three with `tempfile.mkstemp()` + `os.close(fd)` and wrapped file usage in `try/finally` to guarantee cleanup.

### H3 — Empty streaming widget stays on screen after generation error
**File:** `main.py` → `_generate_response_thread` exception handler
**Issue:** When a provider error occurred after a streaming widget was already created, the empty widget was left displayed in the chat. The error message was then appended as a separate message, leaving an orphaned blank assistant bubble.
**Fix:** Exception handler now destroys the streaming widget before adding the error message.

---

## MEDIUM

### M1 — `load_config()` bare except swallowed parse errors silently
**Fix:** Narrowed to `except (OSError, json.JSONDecodeError)` with a printed warning.

### M2 — `save_config()` had no error handling on I/O failure
**Fix:** Wrapped in `try/except OSError` with a printed warning.

### M3 — `init_database()` bare except on `ALTER TABLE`
**Fix:** Narrowed to `except sqlite3.OperationalError` (column already exists — expected).

### M4 — `init_database()` lacked proper connection close on exception
**Fix:** Wrapped body in `try/except/finally` with `conn.rollback()` on error and `conn.close()` in finally.

### M5 — Foreign key constraints disabled (ON DELETE CASCADE had no effect)
**Issue:** `FOREIGN KEY` constraints are disabled in SQLite by default per connection. `PRAGMA foreign_keys=ON` was only set during `init_database`, not on every connection, so cascaded deletes of messages/attachments/drafts when deleting a conversation never actually ran.
**Fix:** Added `get_db_connection()` helper that enables `foreign_keys=ON` and `journal_mode=WAL` on every connection. All `sqlite3.connect(DB_PATH)` calls (42 total) replaced with `get_db_connection()`.

### M6 — `_update_streaming_message` opened a DB connection on every streaming chunk
**Issue:** Potentially hundreds of DB queries per response, causing UI jank and excessive I/O.
**Fix:** Baseline `total_tokens`/`total_cost` cached on first chunk, cleared when streaming finalizes.

### M7 — `duplicate method: highlight_search_results` (defined twice)
**Fix:** Removed the weaker first definition (lines ~3537–3554). The enhanced version with visual highlighting is retained.

### M8 — `duplicate method: manage_templates` (stub + real)
**Fix:** Removed the stub that showed a `messagebox.showinfo`. The full dialog implementation is retained.

### M9 — `duplicate method: apply_template` (identical bodies)
**Fix:** Removed the second definition.

### M10 — Duplicate "New Chat" menu entry (one disabled, one active)
**Fix:** Removed the disabled duplicate from the File menu.

### M11 — `pygame.mixer.init()` at module level — crashes app on no-audio systems
**Fix:** Wrapped in `try/except pygame.error` with a printed warning. App starts normally on headless systems; TTS simply won't work.

### M12 — `save_config` called on every background opacity slider tick (I/O storm)
**Fix:** Debounced to 500ms using `after()` timer, same pattern as draft auto-save.

---

## LOW

### L1 — `LocalProvider.stream_generate` had no timeout or connection error handling
**Fix:** Added `timeout=120` to the POST request. `ConnectionError` raised with a human-readable "Make sure Ollama is running" message.

### L2 — `LocalProvider.stream_generate` had no JSON decode error handling on stream chunks
**Fix:** Added `try/except json.JSONDecodeError` per chunk with `continue`.

### L3 — `OpenRouterProvider` accessed private `client._client.headers` (brittle)
**Fix:** Replaced with `default_headers` parameter in the `openai.OpenAI()` constructor — the supported public API.

### L4 — Lambda closures in error handler captured variable by reference, not value
**File:** `_generate_response_thread` exception block
**Fix:** Added `msg=error_msg` default argument to freeze the value at lambda creation time.

### L5 — TTS error handler in `_play_macos_tts` had same lambda capture bug
**Fix:** Added `msg=err_str` default argument.

### L6 — `gc.collect()` imported inline inside `load_conversation` hot path
**Fix:** Added `import gc` to module-level imports; removed inline import.

### L7 — `copy_selection` used bare `except: pass`
**Fix:** Narrowed to `except tk.TclError`.

### L8 — `get_elevenlabs_voices` used bare `except: return []`
**Fix:** Narrowed to `except Exception as e` with printed warning.

### L9 — `load_background_image` used bare `except: pass`
**Fix:** Narrowed to `except Exception as e` with printed warning.

### L10 — `requirements.txt` missing `anthropic` and `groq` packages
**Fix:** Added both as optional-but-documented dependencies with version pins.

### L11 — `requirements.txt` missing optional voice input dependencies
**Fix:** Added commented entries for `openai-whisper`, `sounddevice`, `soundfile`, `numpy`.

---

## Architecture Notes (Not Fixed — Informational)

- **Single-file 6000-line monolith**: The entire app lives in `main.py`. Breaking into `providers/`, `ui/`, `db/` modules would improve maintainability but is out of scope for this audit.
- **`show_chat_view` is a stub**: The favorites/archived/inline view filter functions are no-ops. They call `load_conversations()` without applying any filter.
- **`show_emoji_picker` / `edit_message` are stubs**: Show `messagebox.showinfo("coming soon")`.
- **`create_tooltip` is a no-op**: Tooltip infrastructure exists but does nothing.
- **`csm_integration.py` / `csm_patch.py`**: CSM (Sesame AI speech model) integration files exist but are not connected to the main application. They appear to be abandoned experiments.
- **MPS comment bug** in `csm_integration.py`: Prints "MPS acceleration available for AMD RX580" — MPS is Apple Silicon, not AMD. Harmless but incorrect.
