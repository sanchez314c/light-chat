"""
CSM Integration Patch for LightCHAT
This script patches the existing lightchat.py to add CSM support
"""

import os
import shutil
from datetime import datetime

def backup_original():
    """Backup original main.py"""
    src = "main/main.py"
    backup = f"main/main_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.py"
    shutil.copy(src, backup)
    print(f"✅ Backed up to {backup}")
    return backup

def apply_csm_patches():
    """Apply CSM patches to main.py"""
    
    # Read the original file
    with open("main/main.py", "r") as f:
        content = f.read()
    
    # Patch 1: Add CSM imports after line 85
    csm_imports = '''
# Add after other imports
try:
    from csm_integration import CSMProcessor, MPSAudioRecorder, CSMResult
    CSM_AVAILABLE = True
except ImportError:
    CSM_AVAILABLE = False
    print("CSM not available - voice input will use Whisper")
'''
    
    # Find position after line 85 (after API_COSTS definition)
    lines = content.split('\n')
    insert_pos = 0
    for i, line in enumerate(lines):
        if 'except ImportError:' in line and 'anthropic = None' in lines[i+1]:
            insert_pos = i + 2
            break
    
    if insert_pos:
        lines.insert(insert_pos, csm_imports)
    
    # Patch 2: Add CSM variables to setup_variables method
    csm_vars = '''        # CSM settings
        self.voice_model = tk.StringVar(value=self.config.get("voice_model", "whisper"))
        self.csm_model_size = tk.StringVar(value=self.config.get("csm_model_size", "base"))
        self.use_mps_voice = tk.BooleanVar(value=self.config.get("use_mps_voice", True))
        self.enable_emotion_detection = tk.BooleanVar(value=self.config.get("enable_emotion_detection", True))
        self.csm_processor = None
        self.current_emotion = None
'''
    
    # Find position after whisper settings
    for i, line in enumerate(lines):
        if 'self.whisper = None' in line:
            lines.insert(i + 1, csm_vars)
            break
    
    # Patch 3: Replace init_whisper with init_voice_model
    # Find init_whisper method
    init_whisper_start = 0
    for i, line in enumerate(lines):
        if 'def init_whisper(self):' in line:
            init_whisper_start = i
            break
    
    # Replace method name and add new init_voice_model
    if init_whisper_start:
        lines[init_whisper_start] = '''    def init_voice_model(self):
        """Initialize voice model (Whisper or CSM)"""
        if self.voice_model.get() == "csm" and CSM_AVAILABLE:
            return self.init_csm()
        else:
            return self.init_whisper()

    def init_csm(self):
        """Initialize CSM for voice input"""
        try:
            self.update_status("Loading CSM model with MPS acceleration...")
            
            # Initialize CSM processor
            self.csm_processor = CSMProcessor(
                model_size=self.csm_model_size.get(),
                use_mps=self.use_mps_voice.get(),
                cache_dir=os.path.join(DB_DIR, "csm_models")
            )
            
            # Initialize in thread to avoid blocking UI
            def init_thread():
                success = self.csm_processor.initialize()
                if success:
                    self.after(0, lambda: self.update_status("✅ CSM ready with MPS acceleration"))
                else:
                    self.after(0, lambda: self.update_status("❌ CSM initialization failed"))
                    self.after(0, lambda: self.init_whisper())  # Fallback to Whisper
            
            thread = threading.Thread(target=init_thread, daemon=True)
            thread.start()
            return True
            
        except Exception as e:
            messagebox.showerror("CSM Error", f"Failed to initialize CSM: {str(e)}")
            self.enable_voice_input.set(False)
            return False

    def init_whisper(self):'''
    
    # Update all calls to init_whisper to init_voice_model
    content = '\n'.join(lines)
    content = content.replace('self.init_whisper()', 'self.init_voice_model()')
    
    # Write the patched content
    with open("main/main_csm.py", "w") as f:
        f.write(content)
    
    print("✅ CSM patches applied to main/main_csm.py")

def create_full_csm_methods():
    """Create a file with all CSM-specific methods to be added"""
    
    csm_methods = '''# CSM-specific methods for LightCHAT

def toggle_voice_recording(self):
    """Toggle voice recording with CSM or Whisper"""
    if self.voice_model.get() == "csm" and CSM_AVAILABLE:
        if not self.csm_processor:
            self.init_csm()
            return
            
        if self.is_recording:
            self.stop_csm_recording()
        else:
            self.start_csm_recording()
    else:
        # Original Whisper logic
        if not self.whisper:
            self.init_whisper()
            if not self.whisper:
                return
        
        if self.is_recording:
            self.stop_voice_recording()
        else:
            self.start_voice_recording()

def start_csm_recording(self):
    """Start voice recording with CSM"""
    self.is_recording = True
    self.mic_btn.configure(text="⏹", fg_color="#FF4444")
    
    # Initialize MPS-optimized recorder
    self.audio_recorder = MPSAudioRecorder(
        sample_rate=16000,
        channels=1,
        use_mps=self.use_mps_voice.get()
    )
    
    # Start recording in thread
    thread = threading.Thread(target=self._record_with_csm, daemon=True)
    thread.start()
    
    # Update status with emotion indicator if enabled
    if self.enable_emotion_detection.get():
        self.update_status("🎤 Recording with emotion detection... Click to stop")
    else:
        self.update_status("🎤 Recording... Click to stop")

def stop_csm_recording(self):
    """Stop CSM recording"""
    self.is_recording = False
    self.mic_btn.configure(text="🎤", fg_color="transparent")
    self.update_status("Processing speech...")

def _record_with_csm(self):
    """Record and process audio with CSM"""
    try:
        # Start recording
        self.audio_recorder.start_recording(noise_reduction=True)
        
        # Monitor recording duration
        start_time = time.time()
        max_duration = 30  # Maximum recording duration in seconds
        
        while self.is_recording and (time.time() - start_time) < max_duration:
            time.sleep(0.1)
            
            # Update UI with recording time
            duration = self.audio_recorder.get_recording_duration()
            self.after(0, lambda d=duration: self.update_status(
                f"🎤 Recording: {d:.1f}s"
            ))
        
        # Stop recording
        audio_data = self.audio_recorder.stop_recording()
        
        if len(audio_data) < 16000 * 0.5:  # Less than 0.5 seconds
            self.after(0, lambda: self.update_status("Recording too short"))
            return
        
        # Process with CSM
        self.after(0, lambda: self.update_status("🧠 Processing speech..."))
        
        def on_csm_result(result: CSMResult):
            """Handle CSM processing result"""
            if result.error:
                self.after(0, lambda: messagebox.showerror("CSM Error", result.error))
                self.after(0, lambda: self.update_status("Ready"))
                return
            
            if result.text:
                # Format text with emotion if detected
                text = result.text.strip()
                emotion_info = ""
                
                if result.emotion and self.enable_emotion_detection.get():
                    # Emoji mapping
                    emotion_emoji = {
                        "happy": "😊", "joy": "😊",
                        "sad": "😢", "sadness": "😢", 
                        "angry": "😠", "anger": "😠",
                        "neutral": "😐",
                        "surprised": "😮", "surprise": "😮",
                        "fear": "😨", "fearful": "😨",
                        "disgust": "🤢", "disgusted": "🤢",
                        "contempt": "😏"
                    }.get(result.emotion.lower(), "🎭")
                    
                    # Store current emotion
                    self.current_emotion = result.emotion
                    
                    # Add emotion to text if user wants
                    if self.config.get("add_emotion_to_text", False):
                        text = f"{text} {emotion_emoji}"
                    
                    # Show emotion in status
                    emotion_info = f" | Emotion: {result.emotion} {emotion_emoji} ({result.confidence:.0%})"
                
                # Insert transcribed text
                self.after(0, lambda t=text: self.insert_voice_text(t))
                
                # Update status with processing info
                proc_time = f" | Processed in {result.processing_time:.1f}s" if result.processing_time else ""
                self.after(0, lambda: self.update_status(
                    f"✅ Transcription complete{emotion_info}{proc_time}"
                ))
            else:
                self.after(0, lambda: self.update_status("No speech detected"))
        
        # Process asynchronously
        self.csm_processor.process_audio_async(
            audio_data,
            callback=on_csm_result,
            max_tokens=500,
            temperature=0.8,
            do_sample=True
        )
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        self.after(0, lambda: messagebox.showerror("Recording Error", str(e)))
    finally:
        self.is_recording = False
        self.after(0, lambda: self.mic_btn.configure(text="🎤", fg_color="transparent"))
'''
    
    with open("csm_methods.py", "w") as f:
        f.write(csm_methods)
    
    print("✅ CSM methods saved to csm_methods.py")

if __name__ == "__main__":
    print("CSM Integration Patcher for LightCHAT")
    print("=" * 50)
    
    # Backup original
    backup_original()
    
    # Apply patches
    apply_csm_patches()
    
    # Create methods file
    create_full_csm_methods()
    
    print("\n✅ Patching complete!")
    print("Next steps:")
    print("1. Review main/main_csm.py")
    print("2. Manually integrate methods from csm_methods.py")
    print("3. Test the integration")