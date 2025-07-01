#!/bin/bash

# LightCHAT MOD-CSM Version Development Runner
# Run the current development version from source

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m' # No Color

# Get the script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Configuration
MAIN_SCRIPT="main/main.py"

# Function to print colored output
print_header() {
    echo -e "${BOLD}${BLUE}$1${NC}"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_info() {
    echo -e "${CYAN}ℹ${NC} $1"
}

# Function to display banner
show_banner() {
    echo ""
    echo -e "${BOLD}${BLUE}╔══════════════════════════════════════════════════╗${NC}"
    echo -e "${BOLD}${BLUE}║           ${GREEN}LightCHAT MOD-CSM Development Runner${BLUE}    ║${NC}"
    echo -e "${BOLD}${BLUE}║                                                  ║${NC}"
    echo -e "${BOLD}${BLUE}║   ${CYAN}🐍 Running from source code${BLUE}                ║${NC}"
    echo -e "${BOLD}${BLUE}╚══════════════════════════════════════════════════╝${NC}"
    echo ""
}

# Main execution
show_banner

# Check for Python
if ! command -v python3 >/dev/null 2>&1; then
    print_error "Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check if main script exists
if [ ! -f "$MAIN_SCRIPT" ]; then
    print_error "Main script not found: $MAIN_SCRIPT"
    exit 1
fi

print_info "Python version: $(python3 --version)"

# Setup virtual environment if needed
if [ ! -d "venv" ]; then
    print_info "Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        print_error "Failed to create virtual environment"
        exit 1
    fi
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies if needed
if [ -f "requirements.txt" ] && [ ! -f "venv/deps.installed" ]; then
    print_info "Installing dependencies..."
    pip install -r requirements.txt
    if [ $? -eq 0 ]; then
        touch venv/deps.installed
        print_success "Dependencies installed"
    else
        print_warning "Failed to install some dependencies - continuing anyway"
    fi
fi

# Create config directories
mkdir -p ~/.lightchat/conversations ~/.lightchat/themes ~/.lightchat/logs 2>/dev/null

print_success "🚀 Starting LightCHAT MOD-CSM from source..."
print_info "Main script: $MAIN_SCRIPT"
print_info "Press Ctrl+C to stop"
echo ""

# Run the application
python3 "$MAIN_SCRIPT" "$@"

exit_code=$?
echo ""

if [ $exit_code -eq 0 ]; then
    print_success "LightCHAT MOD-CSM terminated successfully"
elif [ $exit_code -eq 130 ]; then
    print_info "LightCHAT MOD-CSM interrupted by user (Ctrl+C)"
else
    print_error "LightCHAT MOD-CSM terminated with error code: $exit_code"
fi

# Deactivate virtual environment
if [ -n "$VIRTUAL_ENV" ]; then
    deactivate
fi

exit $exit_code