# Architecture

## System Overview

LightCHAT is a two-agent AI conversation system built with Python and tkinter. The system enables two AI agents to converse with each other, providing a framework for studying multi-agent interactions.

## Core Components

### Main Application (`src/main.py`)
The entry point for the application. Initializes the UI and manages the conversation loop.

### CSM Integration (`src/csm_integration.py`)
Custom Session Manager integration for enhanced session handling and persistence.

### Configuration (`config/`)
Application configuration files including:
- Agent settings
- API configuration
- UI preferences

### UI Components
- **tkinter**: Cross-platform GUI framework
- **Custom widgets**: Specialized conversation display components

## Data Flow

```
User Input → Agent A → Processing → Agent B → Response
                ↓                    ↓
            CSM Integration ← Session Storage
```

## Project Structure

```
LightCHAT/
├── src/                    # Source code modules
│   ├── main.py            # Application entry point
│   ├── csm_integration.py # Session manager integration
│   └── ...                # Additional modules
├── config/                # Configuration files
├── assets/                # UI assets and resources
├── data/                  # Runtime data storage
├── docs/                  # Documentation
├── scripts/               # Build and utility scripts
└── tests/                 # Test suite
```

## Dependencies

- **Python 3.11+**: Core runtime
- **tkinter**: GUI framework (included with Python)
- **requests**: HTTP client for API calls
- **CSM libraries**: Custom session management

## Build Process

The application can be built into standalone executables using PyInstaller:

```bash
./scripts/build-linux.sh
```

This creates distributable binaries for the target platform.
