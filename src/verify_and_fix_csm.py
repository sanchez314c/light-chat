#!/usr/bin/env python3
"""
Verify CSM library structure and fix integration paths
"""

import os
import sys
import subprocess

def check_csm_structure():
    """Check the actual CSM library structure after cloning"""
    print("🔍 Checking CSM library structure...")
    
    csm_path = "libs/csm"
    if not os.path.exists(csm_path):
        print("❌ CSM not found at libs/csm")
        print("   Run: git clone https://github.com/SesameAILabs/csm.git libs/csm")
        return False
    
    # Check for common Python package structures
    possible_structures = {
        "standard": {
            "init": "libs/csm/__init__.py",
            "models": "libs/csm/models.py",
            "import": "from csm import ConversationalSpeechModel"
        },
        "models_submodule": {
            "init": "libs/csm/models/__init__.py",
            "model": "libs/csm/models/speech_model.py",
            "import": "from csm.models import SpeechModel"
        },
        "src_structure": {
            "init": "libs/csm/src/__init__.py",
            "model": "libs/csm/src/model.py",
            "import": "from csm.src import Model"
        }
    }
    
    detected_structure = None
    for name, structure in possible_structures.items():
        if all(os.path.exists(path) for path in structure.values() if path.startswith("libs/")):
            detected_structure = name
            print(f"✅ Detected {name} structure")
            print(f"   Import: {structure['import']}")
            break
    
    if not detected_structure:
        print("⚠️  Non-standard structure detected. Listing contents:")
        for root, dirs, files in os.walk(csm_path):
            level = root.replace(csm_path, '').count(os.sep)
            indent = ' ' * 2 * level
            print(f"{indent}{os.path.basename(root)}/")
            subindent = ' ' * 2 * (level + 1)
            for file in files[:10]:  # Limit to first 10 files
                if file.endswith('.py'):
                    print(f"{subindent}{file}")
    
    return detected_structure

def fix_tensorflow_conflicts():
    """Create a fixed requirements file with proper dependency order"""
    print("\n🔧 Fixing TensorFlow dependency conflicts...")
    
    fixed_requirements = """# CSM Dependencies with Conflict Resolution
# Install in this exact order to avoid conflicts

# Step 1: Core numerical libraries (specific versions)
numpy==1.23.5
scipy==1.10.1
pandas==2.0.3

# Step 2: Protocol buffers (before TensorFlow)
protobuf==3.19.6
grpcio==1.47.0

# Step 3: TensorFlow for macOS (specific versions)
tensorflow-macos==2.14.0
tensorflow-metal==1.1.0

# Step 4: PyTorch (install separately with special index)
# pip install --pre torch torchvision torchaudio --index-url https://download.pytorch.org/whl/nightly/cpu

# Step 5: Audio processing libraries
librosa==0.10.1
soundfile==0.12.1
sounddevice==0.4.6

# Step 6: ML libraries
transformers==4.36.0
accelerate==0.25.0
tokenizers==0.15.0

# Step 7: Additional utilities
tqdm==4.66.1
huggingface-hub==0.20.1
"""
    
    with open("requirements_csm_fixed.txt", "w") as f:
        f.write(fixed_requirements)
    
    print("✅ Created requirements_csm_fixed.txt with proper dependency order")
    return True

def create_csm_wrapper():
    """Create a wrapper that handles different CSM library structures"""
    wrapper_code = '''"""
CSM Wrapper - Handles different CSM library structures
"""

import os
import sys

# Add libs to path
libs_path = os.path.join(os.path.dirname(__file__), 'libs')
if os.path.exists(libs_path):
    sys.path.insert(0, libs_path)

# Try different import patterns
CSM_AVAILABLE = False
ConversationalSpeechModel = None
CSMProcessor = None

# Attempt 1: Standard structure
try:
    from csm import ConversationalSpeechModel
    from csm.processor import CSMProcessor
    CSM_AVAILABLE = True
    print("✅ CSM imported using standard structure")
except ImportError:
    pass

# Attempt 2: Models submodule
if not CSM_AVAILABLE:
    try:
        from csm.models import SpeechModel as ConversationalSpeechModel
        from csm.models.processor import Processor as CSMProcessor
        CSM_AVAILABLE = True
        print("✅ CSM imported using models submodule structure")
    except ImportError:
        pass

# Attempt 3: Src structure
if not CSM_AVAILABLE:
    try:
        from csm.src.model import Model as ConversationalSpeechModel
        from csm.src.processor import Processor as CSMProcessor
        CSM_AVAILABLE = True
        print("✅ CSM imported using src structure")
    except ImportError:
        pass

# Attempt 4: Direct model file
if not CSM_AVAILABLE:
    try:
        from csm.speech_model import SpeechModel as ConversationalSpeechModel
        from csm.speech_processor import SpeechProcessor as CSMProcessor
        CSM_AVAILABLE = True
        print("✅ CSM imported using direct model files")
    except ImportError:
        pass

if not CSM_AVAILABLE:
    print("❌ Could not import CSM with any known structure")
    print("   Please check the CSM library structure and update csm_wrapper.py")

# Export the imported classes
__all__ = ['ConversationalSpeechModel', 'CSMProcessor', 'CSM_AVAILABLE']
'''
    
    with open("csm_wrapper.py", "w") as f:
        f.write(wrapper_code)
    
    print("\n✅ Created csm_wrapper.py to handle different CSM structures")
    return True

def update_csm_integration():
    """Update csm_integration.py to use the wrapper"""
    print("\n📝 Updating csm_integration.py to use wrapper...")
    
    # Read current integration
    with open("csm_integration.py", "r") as f:
        content = f.read()
    
    # Replace the import section
    old_import = """# Import CSM
            try:
                from csm import ConversationalSpeechModel
                from csm.processor import CSMProcessor as CSMProc
            except ImportError:
                # Fallback if CSM structure is different
                try:
                    from libs.csm import ConversationalSpeechModel
                    from libs.csm.processor import CSMProcessor as CSMProc
                except:
                    raise ImportError("CSM not found. Please ensure it's installed in libs/csm")"""
    
    new_import = """# Import CSM using wrapper
            try:
                from csm_wrapper import ConversationalSpeechModel, CSMProcessor as CSMProc, CSM_AVAILABLE
                if not CSM_AVAILABLE:
                    raise ImportError("CSM not available through wrapper")
            except ImportError:
                raise ImportError("CSM not found. Please ensure it's installed in libs/csm")"""
    
    content = content.replace(old_import, new_import)
    
    # Save updated version
    with open("csm_integration_updated.py", "w") as f:
        f.write(content)
    
    print("✅ Created csm_integration_updated.py with wrapper imports")
    return True

def create_model_download_config():
    """Create configuration for CSM model downloads"""
    config_code = '''"""
CSM Model Download Configuration
"""

import os
from pathlib import Path

# Model download paths
CSM_CACHE_DIR = os.environ.get(
    "CSM_CACHE_DIR", 
    os.path.join(Path.home(), ".lightchat", "csm_models")
)

# Model URLs (hypothetical - adjust based on actual CSM)
CSM_MODEL_URLS = {
    "tiny": "https://huggingface.co/sesame-ai/csm-tiny",
    "base": "https://huggingface.co/sesame-ai/csm-base",
    "small": "https://huggingface.co/sesame-ai/csm-small",
    "medium": "https://huggingface.co/sesame-ai/csm-medium",
    "large": "https://huggingface.co/sesame-ai/csm-large"
}

# Model configurations
CSM_MODEL_CONFIGS = {
    "tiny": {
        "model_id": "sesame-ai/csm-tiny",
        "size_mb": 500,
        "memory_fraction": 0.5,
        "description": "Fastest, basic accuracy"
    },
    "base": {
        "model_id": "sesame-ai/csm-base",
        "size_mb": 1000,
        "memory_fraction": 0.6,
        "description": "Balanced speed and accuracy"
    },
    "small": {
        "model_id": "sesame-ai/csm-small",
        "size_mb": 2000,
        "memory_fraction": 0.7,
        "description": "Better accuracy, slower"
    },
    "medium": {
        "model_id": "sesame-ai/csm-medium",
        "size_mb": 3000,
        "memory_fraction": 0.8,
        "description": "Excellent accuracy"
    },
    "large": {
        "model_id": "sesame-ai/csm-large",
        "size_mb": 5000,
        "memory_fraction": 0.9,
        "description": "State-of-the-art accuracy"
    }
}

def ensure_model_cache():
    """Ensure model cache directory exists"""
    os.makedirs(CSM_CACHE_DIR, exist_ok=True)
    return CSM_CACHE_DIR

def get_model_path(model_size):
    """Get the local path for a model"""
    return os.path.join(CSM_CACHE_DIR, f"csm-{model_size}")

def is_model_downloaded(model_size):
    """Check if a model is already downloaded"""
    model_path = get_model_path(model_size)
    # Check for common model files
    return any(os.path.exists(os.path.join(model_path, f)) 
              for f in ["config.json", "model.bin", "pytorch_model.bin"])
'''
    
    with open("csm_model_config.py", "w") as f:
        f.write(config_code)
    
    print("\n✅ Created csm_model_config.py for model management")
    return True

def create_enhanced_setup_script():
    """Create an enhanced setup script with verification"""
    script_content = '''#!/bin/bash
# Enhanced CSM Setup Script with Verification

echo "🚀 Enhanced CSM Setup for LightCHAT"
echo "===================================="

# Check if we're in the right directory
if [ ! -f "src/lightchat.py" ]; then
    echo "❌ Error: Please run this script from the LightCHAT root directory"
    exit 1
fi

# Function to check command success
check_status() {
    if [ $? -eq 0 ]; then
        echo "✅ $1 successful"
    else
        echo "❌ $1 failed"
        exit 1
    fi
}

# Activate venv
echo "1️⃣ Activating virtual environment..."
source venv/bin/activate
check_status "Virtual environment activation"

# Install dependencies in order
echo "2️⃣ Installing dependencies in correct order..."

# Install numpy first
pip install numpy==1.23.5
check_status "NumPy installation"

# Install protocol buffers
pip install protobuf==3.19.6 grpcio==1.47.0
check_status "Protocol buffers installation"

# Install TensorFlow for macOS
echo "3️⃣ Installing TensorFlow Metal..."
pip install tensorflow-macos==2.14.0
check_status "TensorFlow macOS installation"

pip install tensorflow-metal==1.1.0
check_status "TensorFlow Metal installation"

# Install other CSM requirements
echo "4️⃣ Installing remaining CSM dependencies..."
pip install -r requirements_csm_fixed.txt
check_status "CSM requirements installation"

# Install PyTorch with MPS
echo "5️⃣ Installing PyTorch with MPS support..."
pip install --pre torch torchvision torchaudio --index-url https://download.pytorch.org/whl/nightly/cpu
check_status "PyTorch installation"

# Clone CSM if not exists
if [ ! -d "libs/csm" ]; then
    echo "6️⃣ Cloning CSM repository..."
    mkdir -p libs
    cd libs
    git clone https://github.com/SesameAILabs/csm.git
    check_status "CSM clone"
    cd csm
    pip install -e .
    check_status "CSM installation"
    cd ../..
else
    echo "✅ CSM already cloned"
fi

# Run verification
echo "7️⃣ Running verification tests..."
python verify_and_fix_csm.py
check_status "Verification"

# Test imports
echo "8️⃣ Testing imports..."
python test_csm_integration.py
check_status "Import tests"

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Review csm_integration_updated.py if CSM structure was non-standard"
echo "2. Run: python csm_patch.py"
echo "3. Test with: python src/lightchat.py"
'''
    
    with open("setup_csm_enhanced.sh", "w") as f:
        f.write(script_content)
    
    os.chmod("setup_csm_enhanced.sh", 0o755)
    print("\n✅ Created setup_csm_enhanced.sh with verification steps")
    return True

def main():
    print("CSM Integration Verification and Fix Tool")
    print("=" * 50)
    
    # Check CSM structure
    structure = check_csm_structure()
    
    # Fix TensorFlow conflicts
    fix_tensorflow_conflicts()
    
    # Create wrapper
    create_csm_wrapper()
    
    # Update integration
    update_csm_integration()
    
    # Create model config
    create_model_download_config()
    
    # Create enhanced setup
    create_enhanced_setup_script()
    
    print("\n" + "=" * 50)
    print("✅ Verification and fixes complete!")
    print("\nRecommended next steps:")
    print("1. Run: ./setup_csm_enhanced.sh")
    print("2. Check CSM library structure in libs/csm")
    print("3. Use csm_integration_updated.py if needed")
    print("4. Apply patches with: python csm_patch.py")

if __name__ == "__main__":
    main()
'''
    
    with open("verify_and_fix_csm.py", "w") as f:
        f.write(script_content)
    
    os.chmod("verify_and_fix_csm.py", 0o755)
    print("\n✅ Created verification and fix script")
    return True

# Run the creation
if __name__ == "__main__":
    create_enhanced_setup_script()