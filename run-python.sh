#!/bin/bash

# LightCHAT MOD-CSM Production Runner
# Launches the compiled application from dist folder

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m' # No Color

# Configuration
APP_NAME="LightCHAT-MOD-CSM"  # Must match compile-build-dist.sh

# Get the script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Function to print colored output
print_status() {
    echo -e "${BLUE}[$(date +'%H:%M:%S')]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[$(date +'%H:%M:%S')] ✓${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[$(date +'%H:%M:%S')] ⚠${NC} $1"
}

print_error() {
    echo -e "${RED}[$(date +'%H:%M:%S')] ✗${NC} $1"
}

print_info() {
    echo -e "${CYAN}[$(date +'%H:%M:%S')] ℹ${NC} $1"
}

# Function to display banner
show_banner() {
    echo ""
    echo -e "${BOLD}${BLUE}╔══════════════════════════════════════════════════╗${NC}"
    echo -e "${BOLD}${BLUE}║           ${GREEN}LightCHAT Old Production Runner${BLUE}       ║${NC}"
    echo -e "${BOLD}${BLUE}║                                                  ║${NC}"
    echo -e "${BOLD}${BLUE}║   ${CYAN}🚀 Running compiled binary${BLUE}                ║${NC}"
    echo -e "${BOLD}${BLUE}╚══════════════════════════════════════════════════╝${NC}"
    echo ""
}

# Main execution
show_banner

print_status "🔍 Searching for LightCHAT Old binaries..."

# Check if dist directory exists
if [ ! -d "dist" ]; then
    print_error "No dist/ directory found. Please run ./compile-build-dist.sh first."
    exit 1
fi

# Detect current platform
PLATFORM=""
BINARY_PATH=""

if [ "$(uname)" = "Darwin" ]; then
    # macOS - detect architecture
    ARCH=$(uname -m)
    print_info "Detected system: Darwin ($ARCH)"
    
    if [ "$ARCH" = "arm64" ]; then
        PLATFORM="macos-arm64"
    else
        PLATFORM="macos-intel"
    fi
    
    print_info "Auto-detected platform: $PLATFORM"
    
    # Look for app bundle first
    if [ -d "dist/$PLATFORM/$APP_NAME.app" ]; then
        BINARY_PATH="dist/$PLATFORM/$APP_NAME.app"
        print_success "🎯 Found LightCHAT Old app bundle: $APP_NAME.app"
    elif [ -f "dist/$PLATFORM/$APP_NAME" ]; then
        BINARY_PATH="dist/$PLATFORM/$APP_NAME"
        print_success "🎯 Found LightCHAT Old executable: $APP_NAME"
    fi
    
elif [ "$(uname)" = "Linux" ]; then
    # Linux
    PLATFORM="linux"
    print_info "Detected system: Linux"
    
    if [ -f "dist/$PLATFORM/$APP_NAME" ]; then
        BINARY_PATH="dist/$PLATFORM/$APP_NAME"
        print_success "🎯 Found LightCHAT Old Linux executable"
    fi
    
elif [[ "$(uname -s)" =~ MINGW|CYGWIN|MSYS ]]; then
    # Windows (Git Bash, Cygwin, MSYS)
    PLATFORM="windows"
    print_info "Detected system: Windows"
    
    if [ -f "dist/$PLATFORM/$APP_NAME.exe" ]; then
        BINARY_PATH="dist/$PLATFORM/$APP_NAME.exe"
        print_success "🎯 Found LightCHAT Old Windows executable"
    fi
else
    print_error "Unsupported platform: $(uname)"
    exit 1
fi

# If platform-specific binary not found, look for any binary
if [ -z "$BINARY_PATH" ]; then
    print_warning "Platform-specific binary not found for $PLATFORM"
    print_status "🔍 Searching for any available binary..."
    
    # Search for any executable
    for dir in dist/*/; do
        if [ -d "$dir" ]; then
            # Check for app bundle
            if [ -d "$dir$APP_NAME.app" ]; then
                BINARY_PATH="$dir$APP_NAME.app"
                print_success "Found app bundle: $BINARY_PATH"
                break
            # Check for Unix executable
            elif [ -f "$dir$APP_NAME" ] && [ -x "$dir$APP_NAME" ]; then
                BINARY_PATH="$dir$APP_NAME"
                print_success "Found executable: $BINARY_PATH"
                break
            # Check for Windows executable
            elif [ -f "$dir$APP_NAME.exe" ]; then
                BINARY_PATH="$dir$APP_NAME.exe"
                print_success "Found Windows executable: $BINARY_PATH"
                break
            fi
        fi
    done
fi

# Launch the application if found
if [ -n "$BINARY_PATH" ]; then
    print_status "🚀 Launching LightCHAT Old..."
    
    # Launch based on type
    if [[ "$BINARY_PATH" == *.app ]]; then
        # macOS app bundle
        open "$BINARY_PATH"
        print_success "LightCHAT Old launched successfully!"
        print_info "The app should appear in your dock shortly."
        
    elif [[ "$BINARY_PATH" == *.exe ]]; then
        # Windows executable
        if [[ "$(uname -s)" =~ MINGW|CYGWIN|MSYS ]]; then
            # Running on Windows
            "$BINARY_PATH" &
            print_success "LightCHAT Old launched successfully!"
        else
            print_warning "This is a Windows executable. You may need Wine to run it on $(uname)."
            print_info "Attempting to launch with Wine..."
            if command -v wine >/dev/null 2>&1; then
                wine "$BINARY_PATH" &
                print_info "LightCHAT Old launched with Wine"
            else
                print_error "Wine is not installed. Cannot run Windows executable on $(uname)."
                exit 1
            fi
        fi
        
    else
        # Unix executable
        if [ ! -x "$BINARY_PATH" ]; then
            print_status "Making binary executable..."
            chmod +x "$BINARY_PATH"
        fi
        
        # Run the binary
        "$BINARY_PATH"
        EXIT_CODE=$?
        
        if [ $EXIT_CODE -eq 0 ]; then
            print_success "LightCHAT Old terminated successfully"
        else
            print_error "LightCHAT Old terminated with error code: $EXIT_CODE"
        fi
    fi
else
    print_error "Could not find $APP_NAME binary in dist/ directory"
    print_warning "Available files in dist/:"
    
    if [ -d "dist" ]; then
        find dist -type f -name "$APP_NAME*" -o -type d -name "*.app" 2>/dev/null | head -10
    fi
    
    echo ""
    print_info "To build the app first, run:"
    print_info "  ./compile-build-dist.sh"
    print_info ""
    print_info "To run from source instead:"
    print_info "  ./run-python-source.sh"
    print_info ""
    print_info "To run a specific version:"
    print_info "  ./run-versions.sh"
    
    exit 1
fi

print_info ""
print_info "LightCHAT Old session ended. Thanks for using LightCHAT Old! 🌟"