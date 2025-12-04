"""
Audio Recorder - Handles microphone input.
Follows Single Responsibility Principle.
"""
from typing import Optional
import speech_recognition as sr
import threading
import queue


class AudioRecorder:
    """
    Handles audio recording from microphone.
    Single Responsibility: Audio recording only.
    """
    
    def __init__(self, sample_rate: int = 16000, chunk_size: int = 1024):
        """
        Initialize audio recorder.
        
        Args:
            sample_rate: Audio sample rate in Hz
            chunk_size: Chunk size for audio processing
        """
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        self.microphone = None
        self._initialize_microphone()
    
    def _initialize_microphone(self):
        """Initialize microphone source."""
        try:
            self.microphone = sr.Microphone(sample_rate=self.sample_rate)
        except Exception as e:
            raise RuntimeError(f"Failed to initialize microphone: {e}")
    
    def get_microphone(self) -> sr.Microphone:
        """
        Get microphone source.
        
        Returns:
            Microphone source object
        """
        if self.microphone is None:
            self._initialize_microphone()
        return self.microphone
    
    def record_audio(self, duration: float = None, phrase_time_limit: float = None) -> Optional[sr.AudioData]:
        """
        Record audio from microphone.
        
        Args:
            duration: Maximum duration to record (None for continuous)
            phrase_time_limit: Maximum time to wait for a phrase
            
        Returns:
            AudioData object or None if recording fails
        """
        try:
            mic = self.get_microphone()
            recognizer = sr.Recognizer()
            
            with mic as source:
                if duration:
                    audio = recognizer.record(source, duration=duration)
                else:
                    audio = recognizer.listen(
                        source,
                        phrase_time_limit=phrase_time_limit,
                        timeout=None
                    )
            return audio
        except sr.WaitTimeoutError:
            return None
        except Exception as e:
            raise RuntimeError(f"Recording error: {e}")
    
    def is_microphone_available(self) -> bool:
        """
        Check if microphone is available.
        
        Returns:
            True if microphone is available, False otherwise
        """
        try:
            mic_list = sr.Microphone.list_microphone_names()
            return len(mic_list) > 0
        except Exception:
            return False

