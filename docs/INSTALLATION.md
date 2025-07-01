# Installation Guide

## System Requirements

- **Operating System**: Linux, macOS, or Windows
- **Python**: Version 3.11 or higher
- **Memory**: 512MB minimum, 1GB recommended
- **Disk Space**: 100MB for installation

## Installation Methods

### Method 1: Run from Source (Recommended for Developers)

#### Linux/macOS
```bash
# Clone the repository
git clone https://github.com/sanchez314c/light-chat.git
cd light-chat

# Run the application
./run-source-linux.sh  # Linux
./run-source-mac.sh    # macOS
```

#### Windows
```bash
# Clone the repository
git clone https://github.com/sanchez314c/light-chat.git
cd light-chat

# Run the application
run-source-windows.bat
```

### Method 2: Standalone Executable

Download the appropriate executable for your platform from the [Releases](https://github.com/sanchez314c/light-chat/releases) page.

- **Linux**: `lightchat-linux.tar.gz`
- **macOS**: `LightCHAT-mac.dmg`
- **Windows**: `LightCHAT-win-setup.exe`

Extract and run the executable.

### Method 3: pip Installation (Coming Soon)

```bash
pip install lightchat
```

## Verify Installation

Run the application and verify the UI displays correctly:

```bash
python src/main.py
```

You should see the LightCHAT conversation window appear.

## Troubleshooting

### Python Not Found
Ensure Python 3.11+ is installed:
```bash
python3 --version
```

### Missing tkinter (Linux)
```bash
sudo apt-get install python3-tk
```

### Permission Issues (Linux/macOS)
```bash
chmod +x run-source-*.sh
```

## Uninstallation

### From Source
Simply delete the cloned directory:
```bash
rm -rf light-chat
```

### Standalone Executable
Delete the application bundle and any configuration files in:
- Linux: `~/.config/LightCHAT/`
- macOS: `~/Library/Application Support/LightCHAT/`
- Windows: `%APPDATA%\LightCHAT\`
