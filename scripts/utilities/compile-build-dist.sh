#!/bin/bash

# Python Application Compile-Build-Dist Script
# One-command solution for complete multi-platform build process

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
MAGENTA='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Configuration
APP_NAME="LightCHAT-MOD-CSM"      # App name for builds
APP_VERSION="2.1.0"          # Version
MAIN_SCRIPT="main/main.py"  # Entry point
ICON_PATH="assets/lightchat"     # Path to icon files (without extension)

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

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to display help
show_help() {
    echo "LightCHAT MOD-CSM Complete Build Script"
    echo ""
    echo "Usage: ./compile-build-dist.sh [options]"
    echo ""
    echo "Options:"
    echo "  --no-clean         Skip cleaning build artifacts"
    echo "  --platform PLAT    Build only for specific platform (macos-intel|macos-arm64|windows|linux|all)"
    echo "  --no-venv          Skip virtual environment creation"
    echo "  --debug            Build with debug mode enabled"
    echo "  --help             Display this help message"
    echo ""
    echo "Examples:"
    echo "  ./compile-build-dist.sh                           # Full build for all platforms"
    echo "  ./compile-build-dist.sh --platform macos-intel    # Build only for macOS Intel"
    echo "  ./compile-build-dist.sh --no-clean                # Build without cleaning first"
}

# Parse command line arguments
NO_CLEAN=false
NO_VENV=false
DEBUG_MODE=false
BUILD_PLATFORM="all"

while [[ $# -gt 0 ]]; do
    case $1 in
        --no-clean)
            NO_CLEAN=true
            shift
            ;;
        --no-venv)
            NO_VENV=true
            shift
            ;;
        --debug)
            DEBUG_MODE=true
            shift
            ;;
        --platform)
            BUILD_PLATFORM="$2"
            shift 2
            ;;
        --help)
            show_help
            exit 0
            ;;
        *)
            print_error "Unknown option: $1"
            show_help
            exit 1
            ;;
    esac
done

# Check for required tools
print_status "🔍 Checking requirements..."

if ! command_exists python3; then
    print_error "Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Get Python version
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
print_info "Python version: $PYTHON_VERSION"

# Check for pip
if ! command_exists pip3; then
    print_error "pip3 is not installed. Please install pip3."
    exit 1
fi

print_success "Base requirements met"

# Step 1: Clean everything if not skipped
if [ "$NO_CLEAN" = false ]; then
    print_status "🧹 Purging all existing builds..."
    rm -rf dist/
    rm -rf build/
    rm -rf __pycache__/
    rm -rf *.spec
    find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    print_success "All build artifacts purged"
fi

# Step 2: Setup virtual environment if not skipped
if [ "$NO_VENV" = false ]; then
    print_status "🐍 Setting up virtual environment..."
    
    if [ ! -d "venv" ]; then
        python3 -m venv venv
        print_success "Virtual environment created"
    else
        print_info "Virtual environment already exists"
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    print_success "Virtual environment activated"
else
    print_info "Skipping virtual environment setup"
fi

# Step 3: Install/update dependencies
print_status "📦 Installing/updating dependencies..."

# Install PyInstaller and other build tools
pip3 install --upgrade pip
pip3 install --upgrade pyinstaller
pip3 install --upgrade wheel setuptools

# Install project dependencies if requirements.txt exists
if [ -f "requirements.txt" ]; then
    # Fix pathlib dependency issue if it exists
    if grep -q "pathlib" requirements.txt; then
        print_info "Fixing pathlib dependency..."
        pip3 uninstall pathlib -y 2>/dev/null || true
    fi
    
    pip3 install -r requirements.txt
    if [ $? -ne 0 ]; then
        print_error "Failed to install project dependencies"
        exit 1
    fi
    print_success "Project dependencies installed"
else
    print_warning "No requirements.txt found, skipping project dependencies"
fi

# Additional build tools for creating installers
if [ "$(uname)" = "Darwin" ]; then
    # macOS specific tools
    if ! command_exists create-dmg; then
        print_info "Installing create-dmg for macOS installer creation..."
        if command_exists brew; then
            brew install create-dmg
        else
            print_warning "Homebrew not found. DMG creation will be skipped."
        fi
    fi
elif [ "$(uname)" = "Linux" ]; then
    # Linux specific tools
    if ! command_exists appimagetool; then
        print_info "Downloading appimagetool for AppImage creation..."
        wget -q https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-x86_64.AppImage
        chmod +x appimagetool-x86_64.AppImage
        sudo mv appimagetool-x86_64.AppImage /usr/local/bin/appimagetool
    fi
fi

print_success "All dependencies ready"

# Step 4: Configure build options
print_status "📝 Configuring build options..."

# Determine PyInstaller options
PYINSTALLER_OPTS="--name $APP_NAME"
PYINSTALLER_OPTS="$PYINSTALLER_OPTS --onedir"
PYINSTALLER_OPTS="$PYINSTALLER_OPTS --paths=."

if [ "$DEBUG_MODE" = false ]; then
    PYINSTALLER_OPTS="$PYINSTALLER_OPTS --windowed"
    PYINSTALLER_OPTS="$PYINSTALLER_OPTS --noconsole"
else
    PYINSTALLER_OPTS="$PYINSTALLER_OPTS --console"
    PYINSTALLER_OPTS="$PYINSTALLER_OPTS --debug all"
fi

# Add hidden imports for LightCHAT MOD dependencies
PYINSTALLER_OPTS="$PYINSTALLER_OPTS --hidden-import=tkinter"
PYINSTALLER_OPTS="$PYINSTALLER_OPTS --hidden-import=customtkinter"
PYINSTALLER_OPTS="$PYINSTALLER_OPTS --hidden-import=requests"
PYINSTALLER_OPTS="$PYINSTALLER_OPTS --hidden-import=openai"
PYINSTALLER_OPTS="$PYINSTALLER_OPTS --hidden-import=anthropic"
PYINSTALLER_OPTS="$PYINSTALLER_OPTS --hidden-import=google.generativeai"
PYINSTALLER_OPTS="$PYINSTALLER_OPTS --hidden-import=groq"
PYINSTALLER_OPTS="$PYINSTALLER_OPTS --hidden-import=pygame"
PYINSTALLER_OPTS="$PYINSTALLER_OPTS --hidden-import=PIL"
PYINSTALLER_OPTS="$PYINSTALLER_OPTS --hidden-import=tiktoken"
PYINSTALLER_OPTS="$PYINSTALLER_OPTS --hidden-import=keyring"

# Add any CSM-specific files
if [ -f "csm_integration.py" ]; then
    PYINSTALLER_OPTS="$PYINSTALLER_OPTS --add-data=csm_integration.py:."
fi
if [ -f "csm_patch.py" ]; then
    PYINSTALLER_OPTS="$PYINSTALLER_OPTS --add-data=csm_patch.py:."
fi

# Add assets if they exist
if [ -d "assets" ]; then
    PYINSTALLER_OPTS="$PYINSTALLER_OPTS --add-data=assets:assets"
fi

# Add icon if it exists
if [ -f "${ICON_PATH}.icns" ] || [ -f "${ICON_PATH}.ico" ] || [ -f "${ICON_PATH}.png" ]; then
    if [ "$(uname)" = "Darwin" ] && [ -f "${ICON_PATH}.icns" ]; then
        PYINSTALLER_OPTS="$PYINSTALLER_OPTS --icon=${ICON_PATH}.icns"
    elif [ "$(uname)" = "Windows" ] && [ -f "${ICON_PATH}.ico" ]; then
        PYINSTALLER_OPTS="$PYINSTALLER_OPTS --icon=${ICON_PATH}.ico"
    elif [ -f "${ICON_PATH}.png" ]; then
        PYINSTALLER_OPTS="$PYINSTALLER_OPTS --icon=${ICON_PATH}.png"
    fi
fi

print_success "Build configuration ready"

# Step 5: Build for specified platforms
print_status "🏗️  Building for platform(s): $BUILD_PLATFORM"

# Create dist directories
mkdir -p dist/installers

# Function to build for macOS
build_macos() {
    local arch=$1
    print_status "Building LightCHAT MOD-CSM for macOS ($arch)..."
    
    local dist_dir="dist/macos-$arch"
    mkdir -p "$dist_dir"
    
    # Build with PyInstaller using spec file
    if [ -f "LightCHAT-MOD-CSM.spec" ]; then
        print_info "Using PyInstaller spec file for better module inclusion"
        pyinstaller --distpath "$dist_dir" "LightCHAT-MOD-CSM.spec"
    else
        # Fallback to command line options
        if [ "$arch" = "intel" ]; then
            pyinstaller $PYINSTALLER_OPTS --distpath "$dist_dir" --target-arch x86_64 "$MAIN_SCRIPT"
        else
            pyinstaller $PYINSTALLER_OPTS --distpath "$dist_dir" --target-arch arm64 "$MAIN_SCRIPT"
        fi
    fi
    
    if [ $? -eq 0 ]; then
        print_success "macOS $arch build completed"
        
        # Create .app bundle
        if [ -f "$dist_dir/$APP_NAME" ]; then
            print_status "Creating macOS app bundle..."
            
            # Create app bundle structure
            APP_BUNDLE="$dist_dir/$APP_NAME.app"
            mkdir -p "$APP_BUNDLE/Contents/MacOS"
            mkdir -p "$APP_BUNDLE/Contents/Resources"
            
            # Move executable
            mv "$dist_dir/$APP_NAME" "$APP_BUNDLE/Contents/MacOS/$APP_NAME"
            
            # Create Info.plist
            cat > "$APP_BUNDLE/Contents/Info.plist" << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>$APP_NAME</string>
    <key>CFBundleIdentifier</key>
    <string>com.lightchat.$APP_NAME</string>
    <key>CFBundleName</key>
    <string>$APP_NAME</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleShortVersionString</key>
    <string>$APP_VERSION</string>
    <key>LSMinimumSystemVersion</key>
    <string>10.13.0</string>
    <key>NSHighResolutionCapable</key>
    <true/>
    <key>CFBundleIconFile</key>
    <string>AppIcon</string>
</dict>
</plist>
EOF
            
            # Copy icon if exists
            if [ -f "assets/lightchat.icns" ]; then
                cp "assets/lightchat.icns" "$APP_BUNDLE/Contents/Resources/AppIcon.icns"
            elif [ -f "${ICON_PATH}.icns" ]; then
                cp "${ICON_PATH}.icns" "$APP_BUNDLE/Contents/Resources/AppIcon.icns"
            fi
            
            print_success "App bundle created: $APP_BUNDLE"
            
            # Create DMG installer if create-dmg is available
            if command_exists create-dmg; then
                print_status "Creating DMG installer..."
                create-dmg \
                    --volname "$APP_NAME" \
                    --window-pos 200 120 \
                    --window-size 800 400 \
                    --icon-size 100 \
                    --app-drop-link 600 185 \
                    --icon "$APP_NAME.app" 200 185 \
                    --hide-extension "$APP_NAME.app" \
                    "dist/installers/${APP_NAME}-${APP_VERSION}-${arch}.dmg" \
                    "$APP_BUNDLE"
                    
                if [ $? -eq 0 ]; then
                    print_success "DMG created: dist/installers/${APP_NAME}-${APP_VERSION}-${arch}.dmg"
                else
                    print_warning "DMG creation failed"
                fi
            fi
        fi
    else
        print_error "macOS $arch build failed"
        return 1
    fi
}

# Function to build for Windows
build_windows() {
    print_status "Building LightCHAT MOD-CSM for Windows..."
    
    local dist_dir="dist/windows"
    mkdir -p "$dist_dir"
    
    # Build with PyInstaller
    pyinstaller $PYINSTALLER_OPTS --distpath "$dist_dir" "$MAIN_SCRIPT"
    
    if [ $? -eq 0 ]; then
        print_success "Windows build completed"
        
        # Create NSIS installer if makensis is available
        if command_exists makensis; then
            print_status "Creating Windows installer..."
            
            # Create NSIS script
            cat > installer.nsi << EOF
!define PRODUCT_NAME "$APP_NAME"
!define PRODUCT_VERSION "$APP_VERSION"
!define PRODUCT_PUBLISHER "LightCHAT"

Name "\${PRODUCT_NAME} \${PRODUCT_VERSION}"
OutFile "dist/installers/\${PRODUCT_NAME}-\${PRODUCT_VERSION}-setup.exe"
InstallDir "\$PROGRAMFILES\\\${PRODUCT_NAME}"
RequestExecutionLevel admin

Section "MainSection" SEC01
    SetOutPath "\$INSTDIR"
    File "dist/windows/\${PRODUCT_NAME}.exe"
    CreateShortcut "\$DESKTOP\\\${PRODUCT_NAME}.lnk" "\$INSTDIR\\\${PRODUCT_NAME}.exe"
    CreateShortcut "\$SMPROGRAMS\\\${PRODUCT_NAME}\\\${PRODUCT_NAME}.lnk" "\$INSTDIR\\\${PRODUCT_NAME}.exe"
SectionEnd

Section "Uninstall"
    Delete "\$INSTDIR\\\${PRODUCT_NAME}.exe"
    Delete "\$DESKTOP\\\${PRODUCT_NAME}.lnk"
    Delete "\$SMPROGRAMS\\\${PRODUCT_NAME}\\\${PRODUCT_NAME}.lnk"
    RMDir "\$INSTDIR"
SectionEnd
EOF
            
            makensis installer.nsi
            rm installer.nsi
            
            if [ $? -eq 0 ]; then
                print_success "Windows installer created"
            else
                print_warning "Windows installer creation failed"
            fi
        else
            print_info "NSIS not found, skipping Windows installer creation"
        fi
    else
        print_error "Windows build failed"
        return 1
    fi
}

# Function to build for Linux
build_linux() {
    print_status "Building LightCHAT MOD-CSM for Linux..."
    
    local dist_dir="dist/linux"
    mkdir -p "$dist_dir"
    
    # Build with PyInstaller
    pyinstaller $PYINSTALLER_OPTS --distpath "$dist_dir" "$MAIN_SCRIPT"
    
    if [ $? -eq 0 ]; then
        print_success "Linux build completed"
        
        # Create AppImage if appimagetool is available
        if command_exists appimagetool; then
            print_status "Creating AppImage..."
            
            # Create AppDir structure
            APPDIR="$dist_dir/$APP_NAME.AppDir"
            mkdir -p "$APPDIR/usr/bin"
            mkdir -p "$APPDIR/usr/share/applications"
            mkdir -p "$APPDIR/usr/share/icons/hicolor/256x256/apps"
            
            # Copy executable
            cp "$dist_dir/$APP_NAME" "$APPDIR/usr/bin/"
            
            # Create desktop file
            cat > "$APPDIR/usr/share/applications/$APP_NAME.desktop" << EOF
[Desktop Entry]
Name=$APP_NAME
Exec=$APP_NAME
Icon=$APP_NAME
Type=Application
Categories=Utility;
EOF
            
            # Copy icon if exists
            if [ -f "${ICON_PATH}.png" ]; then
                cp "${ICON_PATH}.png" "$APPDIR/usr/share/icons/hicolor/256x256/apps/$APP_NAME.png"
            fi
            
            # Create AppRun script
            cat > "$APPDIR/AppRun" << 'EOF'
#!/bin/bash
HERE="$(dirname "$(readlink -f "${0}")")"
exec "$HERE/usr/bin/$APP_NAME" "$@"
EOF
            chmod +x "$APPDIR/AppRun"
            
            # Build AppImage
            appimagetool "$APPDIR" "dist/installers/${APP_NAME}-${APP_VERSION}.AppImage"
            
            if [ $? -eq 0 ]; then
                print_success "AppImage created: dist/installers/${APP_NAME}-${APP_VERSION}.AppImage"
            else
                print_warning "AppImage creation failed"
            fi
            
            # Clean up AppDir
            rm -rf "$APPDIR"
        else
            print_info "appimagetool not found, skipping AppImage creation"
        fi
    else
        print_error "Linux build failed"
        return 1
    fi
}

# Build based on platform selection
case $BUILD_PLATFORM in
    macos-intel)
        build_macos "intel"
        ;;
    macos-arm64)
        build_macos "arm64"
        ;;
    windows)
        build_windows
        ;;
    linux)
        build_linux
        ;;
    all)
        # Detect current platform and build accordingly
        if [ "$(uname)" = "Darwin" ]; then
            build_macos "intel"
            build_macos "arm64"
            print_info "Cross-compilation for Windows/Linux requires Wine or Docker"
        elif [ "$(uname)" = "Linux" ]; then
            build_linux
            print_info "Cross-compilation for macOS/Windows requires additional setup"
        else
            build_windows
            print_info "Cross-compilation for macOS/Linux requires additional setup"
        fi
        ;;
    *)
        print_error "Invalid platform: $BUILD_PLATFORM"
        exit 1
        ;;
esac

# Step 6: Create build info
print_status "📋 Creating build information..."

cat > dist/build-info.json << EOF
{
    "app_name": "$APP_NAME",
    "version": "$APP_VERSION",
    "build_date": "$(date -u +"%Y-%m-%dT%H:%M:%SZ")",
    "python_version": "$PYTHON_VERSION",
    "platform": "$BUILD_PLATFORM",
    "debug_mode": $DEBUG_MODE
}
EOF

# Step 7: Display build results
print_status "📊 Build Results for LightCHAT MOD-CSM:"
echo ""

if [ -d "dist" ]; then
    print_status "📁 Generated builds:"
    echo ""
    
    # Check macOS builds
    if [ -d "dist/macos-intel" ] || [ -d "dist/macos-arm64" ]; then
        print_success "macOS builds:"
        if [ -d "dist/macos-intel" ]; then
            echo "   ${GREEN}✓${NC} Intel: dist/macos-intel/"
            if [ -d "dist/macos-intel/$APP_NAME.app" ]; then
                echo "     ${CYAN}📱${NC} App Bundle: dist/macos-intel/$APP_NAME.app"
            fi
        fi
        if [ -d "dist/macos-arm64" ]; then
            echo "   ${GREEN}✓${NC} ARM64: dist/macos-arm64/"
            if [ -d "dist/macos-arm64/$APP_NAME.app" ]; then
                echo "     ${CYAN}📱${NC} App Bundle: dist/macos-arm64/$APP_NAME.app"
            fi
        fi
    fi
    
    # Check Windows build
    if [ -d "dist/windows" ]; then
        print_success "Windows build:"
        echo "   ${GREEN}✓${NC} dist/windows/${APP_NAME}.exe"
    fi
    
    # Check Linux build
    if [ -d "dist/linux" ]; then
        print_success "Linux build:"
        echo "   ${GREEN}✓${NC} dist/linux/${APP_NAME}"
    fi
    
    # Check installers
    if [ -d "dist/installers" ] && [ "$(ls -A dist/installers 2>/dev/null)" ]; then
        echo ""
        print_status "📦 Generated installers:"
        for installer in dist/installers/*; do
            if [ -f "$installer" ]; then
                size=$(du -h "$installer" | cut -f1)
                echo "   ${GREEN}✓${NC} $(basename "$installer") ($size)"
            fi
        done
    fi
    
    # Show directory tree
    echo ""
    print_status "📂 Directory structure:"
    if command_exists tree; then
        tree -L 3 dist/
    else
        find dist -type f -o -type d | head -20
    fi
    
    # Show build sizes
    echo ""
    print_status "📏 Build sizes:"
    find dist -name "$APP_NAME*" -exec du -h {} \; | head -10
else
    print_error "No dist directory found. Build may have failed."
fi

# Clean up spec files unless in debug mode
if [ "$DEBUG_MODE" = false ]; then
    rm -f *.spec
fi

echo ""
print_success "🎉 LightCHAT MOD-CSM build process completed!"
print_status "📁 All builds are in: ./dist/"
print_info ""
print_info "Next steps:"
print_info "  • Test your builds: ./run-python.sh"
print_info "  • Run from source: ./run-python-source.sh"
print_info "  • Check logs if issues occur"
print_info "  • Distribute installers from dist/installers/"