# Technology Stack

## Core Technologies

| Technology | Version | Purpose |
|------------|---------|---------|
| **Python** | 3.11+ | Core runtime language |
| **tkinter** | Built-in | GUI framework |
| **PyInstaller** | Latest | Executable packaging |

## Dependencies

### Required
```
# See requirements.txt for full list
requests>=2.28.0
```

### Optional (CSM Integration)
```
# See requirements_csm.txt
csm-core>=1.0.0
```

## Development Tools

| Tool | Purpose |
|------|---------|
| **pytest** | Testing framework |
| **pytest-cov** | Code coverage |
| **black** | Code formatting |
| **pylint** | Linting |

## Build Tools

| Tool | Platform | Purpose |
|------|----------|---------|
| **PyInstaller** | Cross-platform | Create standalone executables |
| **Shell scripts** | Linux/macOS | Build automation |
| **Batch scripts** | Windows | Build automation |

## Architecture Patterns

- **Event-driven**: tkinter event loop for UI interactions
- **Modular design**: Separate modules for different concerns
- **Session management**: CSM integration for persistent sessions

## Supported Platforms

| Platform | Status | Notes |
|----------|--------|-------|
| Linux (Ubuntu 22.04+) | ✅ Fully Supported | Native tkinter support |
| macOS (12+) | ✅ Fully Supported | Native tkinter support |
| Windows (10/11) | ✅ Fully Supported | Native tkinter support |

## Why This Stack?

- **Python + tkinter**: Cross-platform GUI without external dependencies
- **PyInstaller**: Single-file distribution for easy deployment
- **CSM**: Enhanced session management for better user experience
- **Shell scripts**: Simple, portable build automation

---

*Last Updated: 2026-02-07*
