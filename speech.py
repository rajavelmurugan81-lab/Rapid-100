import whisper
import threading
import logging
import os
import torch
import warnings

# Audio processing libraries
import soundfile as sf
import numpy as np
import scipy.signal

from config import Config

# Suppress FP16 warning on CPU
warnings.filterwarnings("ignore", message="FP16 is not supported on CPU; using FP32 instead")

logger = logging.getLogger(__name__)

class SpeechProcessor:
    def __init__(self, model_size=None):
        self.model_size = model_size or Config.WHISPER_MODEL_SIZE
        self.lock = threading.Lock()
        try:
            logger.info(f"Loading Whisper model: {self.model_size}")
            # Load model on CPU or GPU if available
            self.model = whisper.load_model(self.model_size)
            logger.info("Whisper model loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            raise

    def transcribe(self, audio_path):
        """
        Transcribes the audio file and returns the text and detected language.
        Tries to load audio using soundfile/scipy first to avoid ffmpeg dependency for WAV files.
        """
        if not os.path.exists(audio_path):
            logger.error(f"Audio file not found: {audio_path}")
            return None, None

        audio_data = None
        
        # Method 1: Try loading with soundfile (works for WAV/FLAC without ffmpeg)
        try:
            data, samplerate = sf.read(audio_path)
            
            # Convert to mono if stereo
            if len(data.shape) > 1:
                data = data.mean(axis=1)
            
            # Resample to 16000Hz if needed
            if samplerate != 16000:
                number_of_samples = round(len(data) * float(16000) / samplerate)
                data = scipy.signal.resample(data, number_of_samples)
            
            audio_data = data.astype(np.float32)
            logger.info(f"Loaded audio using soundfile/scipy. Shape: {audio_data.shape}")

        except Exception as e:
            logger.warning(f"Could not load audio with soundfile (ffmpeg might be needed for this format): {e}")
            # Fallback to standard loading if soundfile fails (will likely fail if no ffmpeg)
            audio_data = audio_path

        try:
            # transcription
            # If audio_data is a numpy array, whisper uses it directly without ffmpeg
            # If audio_data is a path, whisper uses ffmpeg to load it
            with self.lock:
                result = self.model.transcribe(audio_data)
            text = result['text']
            language = result['language']
            
            logger.info(f"Transcription completed for {audio_path}. Language: {language}")
            return text, language
        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            return None, None
