# Troubleshooting

## Common Issues and Solutions

### Application Won't Start

**Issue**: Double-clicking the executable does nothing

**Solutions**:
- **Linux**: Run from terminal: `./LightCHAT`
- **Windows**: Run as Administrator
- **macOS**: Allow app in System Preferences > Security & Privacy

### "Python not found" Error

**Issue**: `python: command not found`

**Solution**:
```bash
# Install Python 3.11+
# Linux
sudo apt-get install python3.11

# macOS (with Homebrew)
brew install python@3.11

# Windows
# Download from python.org
```

### Missing tkinter Error

**Issue**: `No module named 'tkinter'`

**Solution**:
```bash
# Linux
sudo apt-get install python3-tk

# macOS
# tkinter is included with Python

# Windows
# Reinstall Python with "tcl/tk" checkbox selected
```

### Import Errors

**Issue**: `ModuleNotFoundError: No module named 'requests'`

**Solution**:
```bash
pip install -r requirements.txt
```

### Virtual Environment Issues

**Issue**: Activation fails or packages not found

**Solution**:
```bash
# Delete and recreate venv
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Build Fails

**Issue**: PyInstaller build errors

**Solutions**:
- Update PyInstaller: `pip install --upgrade pyinstaller`
- Check spec file paths are correct
- Try building on target platform

## Getting More Help

If you're still experiencing issues:

1. Check existing [GitHub Issues](https://github.com/sanchez314c/light-chat/issues)
2. Search for your error message
3. Create a new issue with:
   - Operating system and version
   - Python version (`python --version`)
   - Full error message
   - Steps to reproduce

## Debug Mode

Enable debug logging:
```bash
export DEBUG=1
python src/main.py
```

This will output additional information to help diagnose issues.
