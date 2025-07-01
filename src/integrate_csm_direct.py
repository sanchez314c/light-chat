#!/usr/bin/env python3
"""
Direct CSM Integration for LightCHAT
This script directly modifies lightchat.py with proper CSM support
"""

import os
import shutil
from datetime import datetime
import re

def backup_original():
    """Backup original main.py"""
    src = "main/main.py"
    if not os.path.exists(src):
        print(f"❌ Error: {src} not found!")
        return None
        
    backup = f"main/main_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.py"
    shutil.copy(src, backup)
    print(f"✅ Backed up to {backup}")
    return backup

def integrate_csm_into_lightchat():
    """Directly integrate CSM into main.py"""
    
    # Read the original file
    with open("main/main.py", "r") as f:
        content = f.read()
    
    # Define all modifications
    modifications = []
    
    # 1. Add CSM imports after the anthropic import block
    csm_import_code = '''
# CSM Integration
try:
    from csm_integration import CSMProcessor, MPSAudioRecorder, CSMResult
    CSM_AVAILABLE = True
except ImportError:
    CSM_AVAILABLE = False
    print("CSM not available - voice input will use Whisper")
'''
    
    # Find the position after anthropic import
    import_pattern = r'(except ImportError:\s*\n\s*anthropic = None)'
    import_replacement = r'\1\n' + csm_import_code
    modifications.append((import_pattern, import_replacement))
    
    # 2. Add CSM variables to setup_variables
    csm_vars_code = '''
        # CSM settings
        self.voice_model = tk.StringVar(value=self.config.get("voice_model", "whisper"))
        self.csm_model_size = tk.StringVar(value=self.config.get("csm_model_size", "base"))
        self.use_mps_voice = tk.BooleanVar(value=self.config.get("use_mps_voice", True))
        self.enable_emotion_detection = tk.BooleanVar(value=self.config.get("enable_emotion_detection", True))
        self.csm_processor = None
        self.current_emotion = None'''
    
    # Find position after self.whisper = None
    vars_pattern = r'(self\.whisper = None)'
    vars_replacement = r'\1' + csm_vars_code
    modifications.append((vars_pattern, vars_replacement))
    
    # 3. Add DB_DIR constant if not exists
    if 'DB_DIR' not in content:
        db_dir_code = '\n# Database directory for config\nDB_DIR = os.path.join(Path.home(), ".lightchat")\n'
        db_pattern = r'(# Font settings.*?\n)'
        db_replacement = r'\1' + db_dir_code
        modifications.append((db_pattern, db_replacement))
    
    # Apply all modifications
    for pattern, replacement in modifications:
        content = re.sub(pattern, replacement, content, flags=re.MULTILINE | re.DOTALL)
    
    # Save the integrated version
    with open("main/main_csm_integrated.py", "w") as f:
        f.write(content)
    
    print("✅ Created main/main_csm_integrated.py with CSM imports and variables")
    
    # Now add the methods
    add_csm_methods()

def add_csm_methods():
    """Add CSM-specific methods to the integrated file"""
    
    # Read the current integrated file
    with open("main/main_csm_integrated.py", "r") as f:
        lines = f.readlines()
    
    # Find where to insert the new methods (after init_whisper)
    init_whisper_line = None
    for i, line in enumerate(lines):
        if 'def init_whisper(self):' in line:
            init_whisper_line = i
            break
    
    if not init_whisper_line:
        print("❌ Could not find init_whisper method")
        return
    
    # Insert the new init_voice_model method before init_whisper
    new_methods = '''    def init_voice_model(self):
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

'''
    
    # Insert the new methods
    lines.insert(init_whisper_line, new_methods)
    
    # Replace toggle_voice_recording method
    new_toggle_recording = '''    def toggle_voice_recording(self):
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

'''
    
    # Find and replace toggle_voice_recording
    for i, line in enumerate(lines):
        if 'def toggle_voice_recording(self):' in line:
            # Find the end of the method
            indent_count = len(line) - len(line.lstrip())
            j = i + 1
            while j < len(lines) and (lines[j].strip() == '' or len(lines[j]) - len(lines[j].lstrip()) > indent_count):
                j += 1
            # Replace the method
            lines[i:j] = [new_toggle_recording]
            break
    
    # Add CSM recording methods after stop_voice_recording
    csm_recording_methods = '''    def start_csm_recording(self):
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
    
    # Find stop_voice_recording and add CSM methods after it
    for i, line in enumerate(lines):
        if 'def stop_voice_recording(self):' in line:
            # Find the end of the method
            indent_count = len(line) - len(line.lstrip())
            j = i + 1
            while j < len(lines) and (lines[j].strip() == '' or len(lines[j]) - len(lines[j].lstrip()) > indent_count):
                j += 1
            # Insert CSM methods after
            lines.insert(j, csm_recording_methods)
            break
    
    # Update all init_whisper calls to init_voice_model
    for i, line in enumerate(lines):
        if 'self.init_whisper()' in line and 'def init_whisper' not in line:
            lines[i] = line.replace('self.init_whisper()', 'self.init_voice_model()')
    
    # Write the final integrated file
    with open("main/main_csm_integrated.py", "w") as f:
        f.writelines(lines)
    
    print("✅ Added all CSM methods to integrated file")
    
    # Update the configure_voice_input method
    update_configure_voice_input()

def update_configure_voice_input():
    """Update the configure_voice_input method for CSM support"""
    
    # This is complex, so we'll create a separate enhanced version
    enhanced_config = '''def configure_voice_input_enhanced(self):
    """Enhanced voice input configuration with CSM support"""
    dialog = ctk.CTkToplevel(self)
    dialog.title("Voice Input Configuration")
    dialog.geometry("600x700")
    dialog.transient(self)
    dialog.grab_set()
    
    # Create scrollable frame
    scroll_frame = ctk.CTkScrollableFrame(dialog)
    scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)
    
    # Title
    ctk.CTkLabel(
        scroll_frame,
        text="Voice Input Configuration",
        font=ctk.CTkFont(size=FONT_SIZES["large"], weight="bold")
    ).pack(pady=(0, 20))
    
    # Enable voice input
    enable_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
    enable_frame.pack(fill="x", pady=10)
    
    ctk.CTkLabel(enable_frame, text="Enable voice input:").pack(side="left")
    ctk.CTkSwitch(enable_frame, variable=self.enable_voice_input).pack(side="right")
    
    # Model selection
    ctk.CTkLabel(
        scroll_frame,
        text="Voice Recognition Model:",
        font=ctk.CTkFont(weight="bold")
    ).pack(anchor="w", pady=(20, 10))
    
    model_frame = ctk.CTkFrame(scroll_frame)
    model_frame.pack(fill="x", pady=10)
    
    # Whisper option
    whisper_radio = ctk.CTkRadioButton(
        model_frame,
        text="Whisper (OpenAI) - Standard transcription",
        variable=self.voice_model,
        value="whisper",
        command=lambda: self._update_voice_settings(scroll_frame)
    )
    whisper_radio.pack(anchor="w", pady=5)
    
    # CSM option
    csm_radio = ctk.CTkRadioButton(
        model_frame,
        text="CSM (Conversational Speech Model) - With emotion detection",
        variable=self.voice_model,
        value="csm",
        command=lambda: self._update_voice_settings(scroll_frame),
        state="normal" if CSM_AVAILABLE else "disabled"
    )
    csm_radio.pack(anchor="w", pady=5)
    
    if not CSM_AVAILABLE:
        ctk.CTkLabel(
            model_frame,
            text="CSM not installed. Run: pip install -e libs/csm",
            font=ctk.CTkFont(size=FONT_SIZES["small"]),
            text_color="#FF4444"
        ).pack(anchor="w", padx=20)
    
    # Model-specific settings frame
    self.voice_settings_frame = ctk.CTkFrame(scroll_frame)
    self.voice_settings_frame.pack(fill="x", pady=20)
    
    # Update settings based on current selection
    self._update_voice_settings(scroll_frame)
    
    # Save button
    def save_voice_settings():
        self.config["enable_voice_input"] = self.enable_voice_input.get()
        self.config["voice_model"] = self.voice_model.get()
        
        if self.voice_model.get() == "whisper":
            self.config["whisper_model"] = self.whisper_model.get()
            self.config["whisper_language"] = self.whisper_language.get()
        else:  # CSM
            self.config["csm_model_size"] = self.csm_model_size.get()
            self.config["use_mps_voice"] = self.use_mps_voice.get()
            self.config["enable_emotion_detection"] = self.enable_emotion_detection.get()
        
        save_config(self.config)
        
        # Initialize selected model
        if self.enable_voice_input.get():
            self.init_voice_model()
        
        dialog.destroy()
        self.update_status("Voice input settings saved")
    
    ctk.CTkButton(
        scroll_frame,
        text="Save Settings",
        command=save_voice_settings,
        corner_radius=8
    ).pack(pady=20)
'''
    
    # Save the enhanced configure method
    with open("configure_voice_enhanced.py", "w") as f:
        f.write(enhanced_config)
    
    print("✅ Created enhanced voice configuration method")
    print("   Note: You'll need to manually replace configure_voice_input in the final file")

def create_final_integration_script():
    """Create a final script that produces a ready-to-use lightchat.py"""
    script = '''#!/usr/bin/env python3
"""
Final CSM Integration Script
Produces a ready-to-use lightchat.py with full CSM support
"""

import os
import shutil
from datetime import datetime

print("🚀 Final CSM Integration")
print("=" * 50)

# Check files exist
if not os.path.exists("main/main_csm_integrated.py"):
    print("❌ Run integrate_csm_direct.py first!")
    exit(1)

# Backup original
backup = f"main/main_original_{datetime.now().strftime('%Y%m%d_%H%M%S')}.py"
if os.path.exists("main/main.py"):
    shutil.copy("main/main.py", backup)
    print(f"✅ Original backed up to {backup}")

# Copy integrated version
shutil.copy("main/main_csm_integrated.py", "main/main.py")
print("✅ CSM integration applied to main/main.py")

print("")
print("✅ Integration complete!")
print("")
print("Next steps:")
print("1. Run: ./setup_csm_enhanced.sh")
print("2. Test: ./run-python-source.sh")
print("3. Configure CSM in Help → Voice Input Settings")
'''
    
    with open("finalize_csm_integration.py", "w") as f:
        f.write(script)
    
    os.chmod("finalize_csm_integration.py", 0o755)
    print("\n✅ Created finalize_csm_integration.py")

def main():
    print("Direct CSM Integration for LightCHAT")
    print("=" * 50)
    
    # Backup original
    backup = backup_original()
    if not backup:
        return
    
    # Integrate CSM
    integrate_csm_into_lightchat()
    
    # Create final integration script
    create_final_integration_script()
    
    print("\n" + "=" * 50)
    print("✅ Integration complete!")
    print("\nFiles created:")
    print("- main/main_csm_integrated.py (review this)")
    print("- configure_voice_enhanced.py (enhanced config method)")
    print("- finalize_csm_integration.py (apply integration)")
    print("\nNext steps:")
    print("1. Review main/main_csm_integrated.py")
    print("2. Run: python finalize_csm_integration.py")
    print("3. Run: ./setup_csm_enhanced.sh")

if __name__ == "__main__":
    main()