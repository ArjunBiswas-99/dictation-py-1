"""
Speech Recognizer - Abstract interface and implementation.
Follows Dependency Inversion and Interface Segregation Principles.
"""
from abc import ABC, abstractmethod
from typing import Optional
import speech_recognition as sr


class ISpeechRecognizer(ABC):
    """
    Interface for speech recognition.
    Interface Segregation: Small, focused interface.
    """
    
    @abstractmethod
    def recognize(self, audio_data, language_code: str) -> Optional[str]:
        """
        Recognize speech from audio data.
        
        Args:
            audio_data: Audio data to recognize
            language_code: Language code for recognition (e.g., 'en-US')
            
        Returns:
            Recognized text or None if recognition fails
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """
        Check if the recognizer is available.
        
        Returns:
            True if available, False otherwise
        """
        pass


class GoogleSpeechRecognizer(ISpeechRecognizer):
    """
    Google Speech Recognition implementation.
    Single Responsibility: Speech recognition only.
    Dependency Inversion: Implements ISpeechRecognizer interface.
    """
    
    def __init__(self):
        """Initialize the recognizer."""
        self._recognizer = sr.Recognizer()
        self._recognizer.energy_threshold = 4000
        self._recognizer.dynamic_energy_threshold = True
        self._recognizer.pause_threshold = 0.8
    
    def recognize(self, audio_data, language_code: str) -> Optional[str]:
        """
        Recognize speech using Google Speech Recognition API.
        
        Args:
            audio_data: Audio data from microphone
            language_code: Language code for recognition
            
        Returns:
            Recognized text or None if recognition fails
        """
        try:
            # Add show_all=False to get only the best result
            text = self._recognizer.recognize_google(
                audio_data,
                language=language_code,
                show_all=False
            )
            return text
        except sr.UnknownValueError:
            # Speech was unintelligible or no speech detected
            print(f"UnknownValueError: Could not understand audio for language {language_code}")
            return None
        except sr.RequestError as e:
            # API was unreachable or unresponsive
            error_msg = str(e)
            print(f"RequestError: {error_msg}")
            raise ConnectionError(f"Speech recognition service error: {error_msg}")
        except Exception as e:
            error_msg = str(e)
            print(f"Recognition exception: {type(e).__name__}: {error_msg}")
            raise RuntimeError(f"Recognition error: {error_msg}")
    
    def is_available(self) -> bool:
        """
        Check if Google Speech Recognition is available.
        
        Returns:
            True if available (requires internet connection)
        """
        # Google Speech Recognition requires internet
        # In a production app, you might want to check connectivity
        return True
    
    def adjust_for_ambient_noise(self, source, duration: float = 1.0):
        """
        Adjust recognizer sensitivity for ambient noise.
        
        Args:
            source: Audio source
            duration: Duration to listen for ambient noise
        """
        try:
            self._recognizer.adjust_for_ambient_noise(source, duration=duration)
        except Exception:
            # If adjustment fails, continue with default settings
            pass

