#!/usr/bin/env python3

# Test macOS voices

try:
    from AppKit import NSSpeechSynthesizer
    print("✅ AppKit imported successfully")
    
    voices = NSSpeechSynthesizer.availableVoices()
    print(f"\n📢 Found {len(voices)} voices\n")
    
    for i, voice in enumerate(voices):
        attributes = NSSpeechSynthesizer.attributesForVoice_(voice)
        if attributes:
            name = attributes.get("VoiceName", voice.split(".")[-1])
            language = attributes.get("VoiceLanguage", "Unknown")
            print(f"{i+1:3}. {name:20} - {language} - {voice}")
        else:
            print(f"{i+1:3}. {voice.split('.')[-1]:20} - No attributes - {voice}")
    
except ImportError as e:
    print(f"❌ Failed to import AppKit: {e}")
except Exception as e:
    print(f"❌ Error: {e}")