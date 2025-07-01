# Dev Workflow

## Environment setup

```bash
git clone https://github.com/sanchez314c/light-chat.git
cd light-chat

python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt

# Optional: CSM voice features
pip install -r requirements_csm.txt
```

## Daily development

Use the platform run scripts — they handle venv activation automatically:

```bash
./run-source-linux.sh
```

Or run directly when the venv is already active:

```bash
python src/main.py
```

No build step needed for development. Changes to `src/main.py` take effect on next launch.

## Testing

```bash
pytest tests/
pytest --cov=src tests/
pytest tests/unit/test_csm_integration.py    # specific file
```

Run tests before opening a PR.

## Branching strategy

- `main` — stable, releasable
- `feature/<name>` — new features
- `fix/<name>` — bug fixes
- `chore/<name>` — maintenance, deps, docs

Branch from `main`, PR back to `main`. No `develop` branch — keep it simple.

## Commit style

Short imperative subject line. Examples:
```
add DeepSeek provider support
fix Perplexity alternating message handling
update tiktoken to 0.7.0
```

No ticket numbers required unless referencing a GitHub issue: `fix token counter (#42)`.

## Pull request checklist

- [ ] Tested on target platform
- [ ] Tests pass (`pytest tests/`)
- [ ] If UI changed: tested at 1280x800 and 1920x1080
- [ ] If provider logic changed: tested against at least one live API
- [ ] CHANGELOG.md updated
- [ ] No hardcoded API keys

## Code standards

- PEP 8, max line length 100 chars
- Type hints on all new functions and methods
- Docstrings on all public functions and classes
- `os.getenv()` or config file for secrets — never hardcode keys
- Parameterized queries for all SQLite operations (use `?` placeholders — match existing pattern)
- Catch specific exceptions where possible; avoid broad bare `except:`

## The single-file rule

`src/main.py` is deliberately one file. Do not split it without a strong reason. The empty `src/components/`, `src/core/`, `src/services/` etc. directories are leftovers from an abandoned modular attempt — ignore them.

## Building a release binary

```bash
./scripts/build-linux.sh
# Output: dist/lightchat
```

Only needed for distribution, not during development.
