# Development Guide

## Setting Up Development Environment

### Prerequisites
- Python 3.11 or higher
- Git
- Virtual environment (recommended)

### Clone and Setup

```bash
# Clone the repository
git clone https://github.com/sanchez314c/light-chat.git
cd light-chat

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
pip install -r requirements_csm.txt  # For CSM features
```

## Development Workflow

### Running the Application

```bash
# From source (development mode)
./run-source-linux.sh

# Or directly with Python
python src/main.py
```

### Code Structure

- **`src/`**: Main source code
  - `main.py`: Application entry point
  - `csm_integration.py`: Session management
- **`config/`**: Configuration files
- **`tests/`**: Test suite

### Testing

```bash
# Run all tests
pytest tests/

# Run specific test
pytest tests/test_module.py

# With coverage
pytest --cov=src tests/
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Code Style

- Follow PEP 8 for Python code
- Use 4 spaces for indentation
- Maximum line length: 100 characters
- Add docstrings to all functions and classes

## Debugging

Enable debug mode by setting environment variable:
```bash
export DEBUG=1
python src/main.py
```
