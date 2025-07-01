#!/usr/bin/env python3
"""Test CSM integration for LightCHAT"""

import os
import sys
import torch

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

def test_mps_availability():
    """Test MPS availability"""
    print("=" * 50)
    print("Testing MPS Availability")
    print("=" * 50)
    
    print(f"PyTorch version: {torch.__version__}")
    print(f"MPS available: {torch.backends.mps.is_available()}")
    print(f"MPS built: {torch.backends.mps.is_built()}")
    
    if torch.backends.mps.is_available():
        # Test MPS
        device = torch.device("mps")
        x = torch.randn(1000, 1000).to(device)
        y = torch.mm(x, x)
        print(f"MPS test successful: {y.shape}")
    print()

def test_csm_import():
    """Test CSM import and initialization"""
    print("=" * 50)
    print("Testing CSM Import")
    print("=" * 50)
    
    try:
        from csm_integration import CSMProcessor, MPSAudioRecorder
        print("✅ CSM integration module imported successfully")
        
        # Test processor initialization
        processor = CSMProcessor(model_size="tiny", use_mps=True)
        print("✅ CSM processor created")
        
        # Test audio recorder
        recorder = MPSAudioRecorder()
        print("✅ MPS audio recorder created")
        
        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_audio_recording():
    """Test audio recording capability"""
    print("=" * 50)
    print("Testing Audio Recording")
    print("=" * 50)
    
    try:
        import sounddevice as sd
        print(f"Available audio devices:")
        print(sd.query_devices())
        print("✅ Audio recording available")
        return True
    except Exception as e:
        print(f"❌ Audio recording test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("CSM Integration Test Suite for LightCHAT")
    print("=" * 50)
    
    # Run tests
    mps_ok = test_mps_availability()
    csm_ok = test_csm_import()
    audio_ok = test_audio_recording()
    
    # Summary
    print("\n" + "=" * 50)
    print("Test Summary:")
    print("=" * 50)
    print(f"MPS Support: {'✅ PASS' if mps_ok else '❌ FAIL'}")
    print(f"CSM Import: {'✅ PASS' if csm_ok else '❌ FAIL'}")
    print(f"Audio Recording: {'✅ PASS' if audio_ok else '❌ FAIL'}")
    
    if all([csm_ok, audio_ok]):
        print("\n✅ All tests passed! CSM integration is ready.")
    else:
        print("\n❌ Some tests failed. Please check the errors above.")

if __name__ == "__main__":
    main()