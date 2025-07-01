# TODO

## Known issues

- **Duplicate menu item**: File > New Chat appears twice (second instance is disabled). Likely a copy-paste artifact in `create_menu()`.
- **MPS detection message is wrong**: `csm_integration.py` prints "MPS acceleration available for AMD RX580" but MPS is Apple Silicon only. Should read "Metal Performance Shaders" or be removed.
- **No retry / backoff on rate limits**: `rate_limit_tracker` is initialized but there is no actual retry logic. Rate-limited requests fail with an error message instead of backing off and retrying.
- **Together.ai / Meta AI disabled**: Both providers are commented out in `PROVIDER_CLASSES`. They have working implementations but were disabled for reliability reasons. Should be re-enabled or removed.
- **Undo/Redo disabled in Edit menu**: Both items exist in the menu but are `state="disabled"`. No undo system is implemented.

## Planned features

### High priority

- Unit tests for all provider classes (`OpenAIProvider`, `AnthropicProvider`, etc.)
- Unit tests for DB functions (`init_database`, conversation CRUD)
- Better rate limit handling — exponential backoff with retry
- Accessibility: keyboard navigation through conversation list, screen reader support

### Medium priority

- Additional themes (light mode, additional color options beyond the blue CustomTkinter default)
- Better ChatGPT import (handle newer export formats)
- Claude.ai export format import
- Whisper improvements for non-English languages
- Windows-specific UI polish (scrollbar behavior, font rendering)
- Re-evaluate and re-enable Together.ai and Meta AI providers

### Low priority

- Plugin system for custom tool integrations (web search, code execution, etc.)
- Conversation sharing / export to shareable link
- Mobile-friendly web view mode
- pip package (`pip install lightchat`)
- macOS and Windows automated build scripts (currently only `scripts/build-linux.sh` exists)

## Tech debt

- `src/components/`, `src/core/`, `src/services/`, `src/models/`, `src/utils/` directories exist but are empty — leftovers from the v0.3.0-mod modular attempt. Should be removed to reduce confusion.
- `src/main.py` is ~4800 lines. The single-file design is intentional but some logical groupings could be extracted to reduce cognitive load without breaking the architecture (e.g., the provider classes, the DB functions, the cost table).
- `API_COSTS` dict contains outdated pricing for several models. Needs periodic updates as providers change pricing.
- `csm_patch.py` and `integrate_csm_direct.py` and `verify_and_fix_csm.py` in `src/` are utility scripts from CSM integration work — should be evaluated for removal or consolidation.
- No automated CI. Tests run manually with `pytest`. Should add GitHub Actions.
