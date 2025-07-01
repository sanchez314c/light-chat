"""
CSM (Conversational Speech Model) integration for LightCHAT
Place this file in the LightCHAT root directory
"""

import os
import sys
import torch
import numpy as np
import soundfile as sf
import tempfile
import threading
import queue
import time
from typing import Dict, List, Optional, Tuple, Callable
from dataclasses import dataclass
import json

# Add libs to path if CSM is installed there
libs_path = os.path.join(os.path.dirname(__file__), 'libs')
if os.path.exists(libs_path):
    sys.path.insert(0, libs_path)

# Check for MPS availability
MPS_AVAILABLE = torch.backends.mps.is_available()
if MPS_AVAILABLE:
    device = torch.device("mps")
    print("✅ MPS acceleration available for AMD RX580")
else:
    device = torch.device("cpu")
    print("⚠️ MPS not available, using CPU")

@dataclass
class CSMResult:
    """Result from CSM processing"""
    text: str
    emotion: Optional[str] = None
    confidence: float = 0.0
    speaker_id: Optional[int] = None
    segments: Optional[List[Dict]] = None
    audio_features: Optional[Dict] = None
    processing_time: float = 0.0
    error: Optional[str] = None

class CSMProcessor:
    """CSM processor for LightCHAT integration"""
    
    def __init__(self, model_size="base", use_mps=True, cache_dir=None):
        self.model_size = model_size
        self.use_mps = use_mps and MPS_AVAILABLE
        self.device = device if self.use_mps else torch.device("cpu")
        self.cache_dir = cache_dir or os.path.join(os.path.expanduser("~"), ".lightchat", "csm_models")
        self.model = None
        self.processor = None
        self.is_initialized = False
        self.processing_queue = queue.Queue()
        self.result_queue = queue.Queue()
        
        # Ensure cache directory exists
        os.makedirs(self.cache_dir, exist_ok=True)
        
    def initialize(self) -> bool:
        """Initialize CSM model"""
        try:
            print(f"Initializing CSM-{self.model_size} model...")
            
            # Import CSM
            try:
                from csm import ConversationalSpeechModel
                from csm.processor import CSMProcessor as CSMProc
            except ImportError:
                # Fallback if CSM structure is different
                try:
                    from libs.csm import ConversationalSpeechModel
                    from libs.csm.processor import CSMProcessor as CSMProc
                except:
                    raise ImportError("CSM not found. Please ensure it's installed in libs/csm")
            
            # Model configurations
            model_configs = {
                "tiny": {"model_id": "sesame-ai/csm-tiny", "memory": 0.5},
                "base": {"model_id": "sesame-ai/csm-base", "memory": 0.6},
                "small": {"model_id": "sesame-ai/csm-small", "memory": 0.7},
                "medium": {"model_id": "sesame-ai/csm-medium", "memory": 0.8},
                "large": {"model_id": "sesame-ai/csm-large", "memory": 0.9}
            }
            
            config = model_configs.get(self.model_size, model_configs["base"])
            
            # Load model with MPS optimization
            print(f"Loading model from {config['model_id']}...")
            self.model = ConversationalSpeechModel.from_pretrained(
                config['model_id'],
                cache_dir=self.cache_dir,
                torch_dtype=torch.float16 if self.use_mps else torch.float32,
                low_cpu_mem_usage=True,
                device_map="auto" if not self.use_mps else None
            )
            
            # Move to device
            if self.use_mps:
                self.model = self.model.to(self.device)
                # Set memory fraction for MPS
                torch.mps.set_per_process_memory_fraction(config['memory'])
                print(f"Model loaded on MPS with {config['memory']*100}% memory allocation")
            else:
                print("Model loaded on CPU")
                
            # Load processor
            self.processor = CSMProc.from_pretrained(
                config['model_id'],
                cache_dir=self.cache_dir
            )
            
            self.model.eval()
            self.is_initialized = True
            
            # Start processing thread
            self.processing_thread = threading.Thread(target=self._process_loop, daemon=True)
            self.processing_thread.start()
            
            print("✅ CSM initialized successfully")
            return True
            
        except Exception as e:
            print(f"❌ Failed to initialize CSM: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def _process_loop(self):
        """Background processing loop"""
        while True:
            try:
                task = self.processing_queue.get()
                if task is None:  # Shutdown signal
                    break
                    
                audio_data, callback, options = task
                start_time = time.time()
                
                result = self._process_audio(audio_data, options)
                result.processing_time = time.time() - start_time
                
                if callback:
                    callback(result)
                else:
                    self.result_queue.put(result)
                    
            except Exception as e:
                print(f"CSM processing error: {e}")
                error_result = CSMResult(text="", error=str(e))
                if callback:
                    callback(error_result)
                else:
                    self.result_queue.put(error_result)
    
    def _process_audio(self, audio_data: np.ndarray, options: Dict) -> CSMResult:
        """Process audio with CSM"""
        try:
            with torch.no_grad():
                # Preprocess audio
                if len(audio_data.shape) > 1:
                    audio_data = audio_data.mean(axis=1)  # Convert to mono
                
                # Ensure float32
                audio_data = audio_data.astype(np.float32)
                
                # Normalize audio
                audio_data = audio_data / (np.max(np.abs(audio_data)) + 1e-6)
                
                # Process with CSM processor
                inputs = self.processor(
                    audio_data,
                    sampling_rate=16000,
                    return_tensors="pt"
                )
                
                # Move to device
                if self.use_mps:
                    inputs = {k: v.to(self.device) for k, v in inputs.items()}
                
                # Run inference
                outputs = self.model.generate(
                    **inputs,
                    return_dict_in_generate=True,
                    output_scores=True,
                    max_new_tokens=options.get('max_tokens', 448),
                    num_beams=options.get('num_beams', 5),
                    temperature=options.get('temperature', 0.8),
                    do_sample=options.get('do_sample', True)
                )
                
                # Decode text
                transcription = self.processor.batch_decode(
                    outputs.sequences,
                    skip_special_tokens=True
                )[0]
                
                # Extract emotion if available
                emotion = None
                confidence = 1.0
                
                if hasattr(outputs, 'emotion_scores'):
                    emotion_scores = outputs.emotion_scores
                    emotion_labels = ['neutral', 'happy', 'sad', 'angry', 'surprised', 'fear', 'disgust']
                    emotion_idx = torch.argmax(emotion_scores).item()
                    emotion = emotion_labels[emotion_idx]
                    confidence = torch.softmax(emotion_scores, dim=-1)[emotion_idx].item()
                
                # Build result
                result = CSMResult(
                    text=transcription,
                    emotion=emotion,
                    confidence=confidence,
                    segments=self._extract_segments(outputs) if hasattr(outputs, 'segments') else None,
                    audio_features={
                        'duration': len(audio_data) / 16000,
                        'sample_rate': 16000,
                        'energy': float(np.sqrt(np.mean(audio_data**2)))
                    }
                )
                
                return result
                
        except Exception as e:
            import traceback
            traceback.print_exc()
            return CSMResult(text="", error=str(e))
    
    def _extract_segments(self, outputs):
        """Extract word-level segments if available"""
        # Implementation depends on CSM output format
        return None
    
    def process_audio_async(self, audio_data: np.ndarray, callback: Callable = None, **options):
        """Process audio asynchronously"""
        self.processing_queue.put((audio_data, callback, options))
    
    def process_audio_sync(self, audio_data: np.ndarray, **options) -> CSMResult:
        """Process audio synchronously"""
        if not self.is_initialized:
            return CSMResult(text="", error="CSM not initialized")
            
        return self._process_audio(audio_data, options)
    
    def transcribe_file(self, audio_file: str, **options) -> CSMResult:
        """Transcribe audio file with emotion detection"""
        try:
            audio_data, sample_rate = sf.read(audio_file)
            
            # Resample if needed (CSM expects 16kHz)
            if sample_rate != 16000:
                import librosa
                audio_data = librosa.resample(
                    audio_data,
                    orig_sr=sample_rate,
                    target_sr=16000
                )
                
            return self.process_audio_sync(audio_data, **options)
        except Exception as e:
            return CSMResult(text="", error=f"Failed to read audio file: {e}")
    
    def shutdown(self):
        """Shutdown CSM processor"""
        self.processing_queue.put(None)
        if hasattr(self, 'processing_thread'):
            self.processing_thread.join()
        
        # Clear model from memory
        if self.model:
            del self.model
        if self.processor:
            del self.processor
        
        if self.use_mps:
            torch.mps.empty_cache()

# MPS-optimized audio recording
class MPSAudioRecorder:
    """MPS-optimized audio recorder for CSM"""
    
    def __init__(self, sample_rate=16000, channels=1, use_mps=True):
        self.sample_rate = sample_rate
        self.channels = channels
        self.use_mps = use_mps and MPS_AVAILABLE
        self.is_recording = False
        self.audio_buffer = []
        self.stream = None
        
    def start_recording(self, noise_reduction=True):
        """Start recording with optional MPS-accelerated preprocessing"""
        import sounddevice as sd
        
        self.is_recording = True
        self.audio_buffer = []
        self.noise_floor = None
        
        def audio_callback(indata, frames, time, status):
            if status:
                print(f"Audio callback status: {status}")
                
            if self.is_recording:
                audio_chunk = indata.copy().flatten()
                
                if noise_reduction and self.use_mps:
                    # Apply MPS-accelerated noise reduction
                    audio_chunk = self._reduce_noise_mps(audio_chunk)
                
                self.audio_buffer.append(audio_chunk)
        
        self.stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=self.channels,
            callback=audio_callback,
            dtype=np.float32
        )
        self.stream.start()
    
    def _reduce_noise_mps(self, audio_chunk):
        """Simple noise reduction using MPS"""
        try:
            audio_tensor = torch.from_numpy(audio_chunk).to(device)
            
            # Simple spectral subtraction
            fft = torch.fft.rfft(audio_tensor)
            magnitude = torch.abs(fft)
            phase = torch.angle(fft)
            
            # Estimate noise floor from first few chunks
            if len(self.audio_buffer) < 5:
                if self.noise_floor is None:
                    self.noise_floor = magnitude.clone()
                else:
                    self.noise_floor = 0.9 * self.noise_floor + 0.1 * magnitude
            
            # Spectral subtraction
            if self.noise_floor is not None:
                magnitude = torch.maximum(magnitude - 0.8 * self.noise_floor, 
                                        torch.zeros_like(magnitude))
            
            # Reconstruct
            fft_clean = magnitude * torch.exp(1j * phase)
            audio_clean = torch.fft.irfft(fft_clean, n=len(audio_chunk))
            
            return audio_clean.cpu().numpy()
        except Exception as e:
            print(f"Noise reduction error: {e}")
            return audio_chunk
    
    def stop_recording(self) -> np.ndarray:
        """Stop recording and return audio data"""
        self.is_recording = False
        
        if self.stream:
            self.stream.stop()
            self.stream.close()
            self.stream = None
        
        if self.audio_buffer:
            # Concatenate all audio chunks
            audio_data = np.concatenate(self.audio_buffer)
            
            # Final noise reduction pass if using MPS
            if self.use_mps and len(audio_data) > 0:
                try:
                    # Apply final denoising
                    audio_tensor = torch.from_numpy(audio_data).to(device)
                    
                    # Simple high-pass filter to remove DC offset
                    audio_tensor = audio_tensor - audio_tensor.mean()
                    
                    audio_data = audio_tensor.cpu().numpy()
                except:
                    pass
            
            return audio_data
        
        return np.array([])
    
    def get_recording_duration(self) -> float:
        """Get current recording duration in seconds"""
        if self.audio_buffer:
            total_samples = sum(len(chunk) for chunk in self.audio_buffer)
            return total_samples / self.sample_rate
        return 0.0