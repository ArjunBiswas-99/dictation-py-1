"""
Speech Recognizer Module.

This module defines the interface and implementation for speech recognition.
It follows Dependency Inversion and Interface Segregation principles.

SOLID Principles:
- Single Responsibility: Speech recognition only
- Open/Closed: New recognizers can be added by implementing ISpeechRecognizer
- Liskov Substitution: Any ISpeechRecognizer implementation can be substituted
- Interface Segregation: Small, focused interface
- Dependency Inversion: High-level modules depend on ISpeechRecognizer abstraction
"""
from abc import ABC, abstractmethod
from typing import Optional
import speech_recognition as sr


class ISpeechRecognizer(ABC):
    """
    Abstract interface for speech recognition services.
    
    Interface Segregation Principle: Small, focused interface with only
    essential methods for speech recognition.
    
    Dependency Inversion Principle: High-level modules depend on this
    abstraction rather than concrete implementations.
    
    This interface ensures that any speech recognition service can be
    integrated by implementing these two methods.
    """
    
    @abstractmethod
    def recognize(self, audio_data: sr.AudioData, language_code: str) -> Optional[str]:
        """
        Recognize speech from audio data.
        
        Single Responsibility: Speech recognition only.
        
        Args:
            audio_data: Audio data object containing recorded speech.
            language_code: Language code for recognition (e.g., 'en-US', 'hi-IN').
            
        Returns:
            Recognized text as a string, or None if recognition fails
            (e.g., unintelligible speech, no speech detected).
            
        Raises:
            ConnectionError: If the recognition service is unavailable.
            RuntimeError: If recognition fails due to other errors.
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """
        Check if the speech recognition service is available.
        
        Single Responsibility: Availability check only.
        
        Returns:
            True if the service is available and ready to use,
            False otherwise.
            
        Note:
            This method should check service availability without
            performing actual recognition.
        """
        pass


class GoogleSpeechRecognizer(ISpeechRecognizer):
    """
    Google Speech Recognition API implementation.
    
    Single Responsibility: Google Speech Recognition API integration only.
    
    Dependency Inversion: Implements ISpeechRecognizer interface, allowing
    it to be substituted for any other recognizer implementation.
    
    Liskov Substitution: Can be used anywhere ISpeechRecognizer is expected.
    
    This class handles all interactions with Google's Speech Recognition API
    and does not handle audio recording, GUI updates, or error display.
    """
    
    # Recognizer configuration constants
    ENERGY_THRESHOLD = 4000
    DYNAMIC_ENERGY_THRESHOLD = True
    PAUSE_THRESHOLD = 0.8
    
    def __init__(self) -> None:
        """
        Initialize the Google Speech Recognizer.
        
        Single Responsibility: Recognizer initialization only.
        
        Sets up the internal speech_recognition Recognizer with optimal
        settings for voice recognition.
        """
        self._recognizer = sr.Recognizer()
        self._recognizer.energy_threshold = self.ENERGY_THRESHOLD
        self._recognizer.dynamic_energy_threshold = self.DYNAMIC_ENERGY_THRESHOLD
        self._recognizer.pause_threshold = self.PAUSE_THRESHOLD
    
    def recognize(self, audio_data: sr.AudioData, language_code: str) -> Optional[str]:
        """
        Recognize speech using Google Speech Recognition API.
        
        Single Responsibility: Speech recognition only.
        
        Args:
            audio_data: Audio data from microphone containing speech.
            language_code: Language code for recognition (e.g., 'en-US').
            
        Returns:
            Recognized text as a string, or None if speech was unintelligible
            or no speech was detected.
            
        Raises:
            ConnectionError: If Google Speech Recognition API is unreachable
                or unresponsive (network issues, API errors).
            RuntimeError: If recognition fails due to unexpected errors.
            
        Note:
            This method requires an active internet connection as it uses
            Google's cloud-based speech recognition service.
        """
        try:
            # Call Google Speech Recognition API
            # show_all=False returns only the best recognition result
            text = self._recognizer.recognize_google(
                audio_data,
                language=language_code,
                show_all=False
            )
            return text
            
        except sr.UnknownValueError:
            # Speech was unintelligible or no speech detected
            # This is not an error - just return None
            print(f"UnknownValueError: Could not understand audio for language {language_code}")
            return None
            
        except sr.RequestError as e:
            # API was unreachable or unresponsive
            # Convert to ConnectionError for consistent error handling
            error_msg = str(e)
            print(f"RequestError: {error_msg}")
            raise ConnectionError(f"Speech recognition service error: {error_msg}")
            
        except Exception as e:
            # Unexpected error during recognition
            error_msg = str(e)
            print(f"Recognition exception: {type(e).__name__}: {error_msg}")
            raise RuntimeError(f"Recognition error: {error_msg}")
    
    def is_available(self) -> bool:
        """
        Check if Google Speech Recognition is available.
        
        Single Responsibility: Availability check only.
        
        Returns:
            True if available. Note: This implementation assumes availability
            if the recognizer is initialized. In a production environment,
            you might want to add connectivity checks.
            
        Note:
            Google Speech Recognition requires an internet connection.
            This method does not verify connectivity - it only checks if
            the recognizer object is properly initialized.
        """
        # Google Speech Recognition requires internet
        # In a production app, you might want to check connectivity here
        return True
    
    def adjust_for_ambient_noise(self, source: sr.Microphone, duration: float = 1.0) -> None:
        """
        Adjust recognizer sensitivity for ambient noise.
        
        Single Responsibility: Noise calibration only.
        
        This method is optional and not part of the ISpeechRecognizer interface.
        It provides a way to calibrate the recognizer for the current
        environment's noise level.
        
        Args:
            source: Microphone source to use for calibration.
            duration: Duration in seconds to listen for ambient noise.
            
        Note:
            If calibration fails, the method silently continues with
            default settings. This ensures the application can still
            function even if calibration is not possible.
        """
        try:
            self._recognizer.adjust_for_ambient_noise(source, duration=duration)
        except Exception:
            # If adjustment fails, continue with default settings
            # This is not critical - recognition can still work
            pass
