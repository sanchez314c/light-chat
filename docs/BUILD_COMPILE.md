# Build & Compilation

## Prerequisites

- Python 3.11 or higher
- pip (Python package installer)
- PyInstaller: `pip install pyinstaller`

## Building from Source

### Development Build (Run from Source)

```bash
# Linux/macOS
./run-source-linux.sh   # Linux
./run-source-mac.sh     # macOS

# Windows
run-source-windows.bat
```

### Production Build (Standalone Executable)

#### Linux
```bash
./scripts/build-linux.sh
```

#### macOS
```bash
./scripts/build-macos.sh
```

#### Windows
```bash
scripts\build-windows.bat
```

## Build Output

Build artifacts are placed in the `dist/` directory:

```
dist/
├── lightchat-linux/     # Linux executable
├── LightCHAT-mac/       # macOS application bundle
└── LightCHAT-win/       # Windows executable
```

## Build Configuration

The build process uses PyInstaller spec files located in `scripts/`. Modify these files to customize:

- Included dependencies
- Bundle structure
- Icon resources
- Platform-specific settings

## Troubleshooting

### Missing Dependencies
If you encounter import errors during build:
```bash
pip install -r requirements.txt
pip install -r requirements_csm.txt
```

### Platform-Specific Issues
- **Linux**: Ensure tkinter is installed: `sudo apt-get install python3-tk`
- **macOS**: No additional dependencies required
- **Windows**: Install Visual C++ Redistributable if needed
