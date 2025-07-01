# Deployment

## Distribution formats

LightCHAT ships as either:
1. Source distribution — users clone and run the shell scripts
2. Standalone binary — built with PyInstaller, single executable, no Python required

## Building the Linux binary

```bash
./scripts/build-linux.sh
```

This script:
1. Detects conda or system python3
2. Installs/upgrades PyInstaller
3. Installs `requirements.txt` (and `requirements_csm.txt` if present)
4. Runs PyInstaller with `--onefile --windowed`
5. Outputs to `dist/lightchat`

PyInstaller command (from `scripts/build-linux.sh`):
```bash
python -m PyInstaller \
    --name lightchat \
    --onefile \
    --windowed \
    --add-data "assets:assets" \
    --hidden-import tkinter \
    --hidden-import customtkinter \
    --hidden-import openai \
    --hidden-import requests \
    --hidden-import PIL \
    --hidden-import markdown \
    --hidden-import pygments \
    --clean \
    src/main.py
```

## Building for other platforms

macOS and Windows builds follow the same pattern. See `docs/BUILD_COMPILE.md` for platform-specific PyInstaller flags and packaging steps (`.dmg` for macOS, NSIS installer for Windows).

## Run-from-source scripts

The shell scripts handle everything — venv creation, dep install, and launch. They are the recommended distribution method for developers and advanced users.

| Script | Platform |
|--------|----------|
| `run-source-linux.sh` | Linux |
| `run-source-mac.sh` | macOS |
| `run-source-windows.bat` | Windows |

Each script checks for an existing `venv/`, creates one if absent, installs deps if `venv/.installed` does not exist (sentinel file), then runs `python src/main.py`.

## Release process

1. Update version string in `scripts/build-linux.sh` (`APP_VERSION`)
2. Update `CHANGELOG.md` with date and changes
3. Build binaries for each target platform
4. Tag the release: `git tag v<version>`
5. Push tag and create GitHub Release
6. Attach platform binaries: `lightchat-linux.tar.gz`, `LightCHAT-mac.dmg`, `LightCHAT-win-setup.exe`

## Config and data persistence

The app writes two things to the user's home directory:
- `~/.lightchat_config.json` — API keys, preferences
- `~/.lightchat_ultimate/conversations.db` — all conversation history

These are never touched by the build or release process. Users keep their data across upgrades.

## No server component

LightCHAT is fully local. No backend to deploy. All API calls go directly from the desktop app to the AI provider endpoints.
