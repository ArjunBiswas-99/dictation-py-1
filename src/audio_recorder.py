"""
Audio Recorder Module.

This module handles audio recording from the microphone.
It encapsulates all microphone-related operations and error handling.

SOLID Principles:
- Single Responsibility: Audio recording and microphone management only
- Open/Closed: Can be extended with new recording methods without modifying existing code
"""
from typing import Optional, Tuple
import speech_recognition as sr


class AudioRecorder:
    """
    Handles audio recording from microphone.
    
    Single Responsibility: Audio recording and microphone management only.
    
    This class is responsible for:
    - Checking microphone availability
    - Recording audio from the microphone
    - Handling microphone-related errors
    - Testing microphone functionality
    
    It does NOT handle:
    - Speech recognition (handled by SpeechRecognizer)
    - GUI updates (handled by GUI)
    - Application state management (handled by DictationApp)
    """
    
    # Configuration constants
    DEFAULT_SAMPLE_RATE = 16000  # Hz - standard for speech recognition
    DEFAULT_CHUNK_SIZE = 1024    # Bytes - standard chunk size
    
    def __init__(self, sample_rate: int = DEFAULT_SAMPLE_RATE, chunk_size: int = DEFAULT_CHUNK_SIZE) -> None:
        """
        Initialize audio recorder with configuration.
        
        Single Responsibility: Initialization only.
        
        Args:
            sample_rate: Audio sample rate in Hz (default: 16000).
            chunk_size: Chunk size for audio processing in bytes (default: 1024).
            
        Note:
            Microphone instances are created fresh for each recording session
            to avoid context manager conflicts.
        """
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
    
    def is_microphone_available(self) -> bool:
        """
        Check if microphone hardware is available on the system.
        
        Single Responsibility: Microphone availability check only.
        
        Returns:
            True if at least one microphone is detected, False otherwise.
            
        Note:
            This method only checks if microphones are listed by the system.
            It does not verify if the microphone can actually be opened or used.
            Use test_microphone() for a more thorough check.
        """
        try:
            mic_list = sr.Microphone.list_microphone_names()
            return len(mic_list) > 0
        except Exception:
            # If listing fails, assume no microphone available
            return False
    
    def test_microphone(self) -> Tuple[bool, str]:
        """
        Test if microphone can be opened and used.
        
        Single Responsibility: Microphone functionality testing only.
        
        This method performs a complete test:
        1. Checks if microphones are listed
        2. Attempts to create a microphone instance
        3. Attempts to open the microphone context
        
        Returns:
            Tuple of (success: bool, message: str).
            - success: True if microphone test passed, False otherwise.
            - message: Descriptive message about the test result.
            
        Example:
            >>> recorder = AudioRecorder()
            >>> success, msg = recorder.test_microphone()
            >>> if not success:
            ...     print(f"Test failed: {msg}")
        """
        try:
            # Step 1: Check if microphones are listed
            mic_list = self._check_microphone_listing()
            if not mic_list:
                return False, "No microphones found in system"
            
            # Step 2: Try to create microphone instance
            mic = self._create_microphone_instance()
            if mic is None:
                return False, "Cannot create microphone instance"
            
            # Step 3: Try to open microphone context
            return self._test_microphone_context(mic)
            
        except Exception as e:
            return False, f"Unexpected error during microphone test: {e}"
    
    def _check_microphone_listing(self) -> bool:
        """
        Check if microphones can be listed.
        
        Single Responsibility: Microphone listing check only.
        
        Returns:
            True if microphones can be listed, False otherwise.
            
        Raises:
            Exception: If listing fails unexpectedly.
        """
        try:
            mic_list = sr.Microphone.list_microphone_names()
            return len(mic_list) > 0
        except Exception as e:
            raise Exception(f"Cannot list microphones: {e}")
    
    def _create_microphone_instance(self) -> Optional[sr.Microphone]:
        """
        Create a microphone instance.
        
        Single Responsibility: Microphone instance creation only.
        
        Tries multiple strategies:
        1. Auto-detect microphone (no device_index)
        2. Use default microphone (device_index=0)
        
        Returns:
            Microphone instance if successful, None otherwise.
        """
        try:
            # Try auto-detection first
            return sr.Microphone(sample_rate=self.sample_rate)
        except Exception:
            try:
                # Fallback to explicit device index
                return sr.Microphone(device_index=0, sample_rate=self.sample_rate)
            except Exception:
                return None
    
    def _test_microphone_context(self, mic: sr.Microphone) -> Tuple[bool, str]:
        """
        Test if microphone context can be opened.
        
        Single Responsibility: Context testing only.
        
        Args:
            mic: Microphone instance to test.
            
        Returns:
            Tuple of (success: bool, message: str).
        """
        try:
            with mic as source:
                if source is None:
                    return False, "Microphone source is None after opening"
                # If we get here, microphone opened successfully
                return True, "Microphone test successful"
        except AttributeError as e:
            error_str = str(e)
            if "'NoneType' object has no attribute 'close'" in error_str:
                return False, "Microphone stream initialization failed - PyAudio issue or microphone in use"
            return False, f"Microphone context error: {error_str}"
        except OSError as e:
            return False, f"Microphone OS error: {e}"
        except Exception as e:
            return False, f"Microphone test failed: {e}"
    
    def record_audio(self, duration: Optional[float] = None, phrase_time_limit: Optional[float] = None) -> Optional[sr.AudioData]:
        """
        Record audio from microphone.
        
        Single Responsibility: Audio recording only.
        
        This method handles the complete recording process:
        1. Validates microphone availability
        2. Creates microphone and recognizer instances
        3. Records audio using appropriate method
        4. Handles errors gracefully
        
        Args:
            duration: Maximum duration to record in seconds (None for continuous).
                     If provided, records for exactly this duration.
            phrase_time_limit: Maximum time to wait for a phrase in seconds.
                              Used when duration is None. Waits up to this time
                              for speech to start.
        
        Returns:
            AudioData object containing recorded audio, or None if:
            - Recording timeout occurred (no speech detected)
            - Speech was unintelligible
            - Recording was interrupted
            
        Raises:
            RuntimeError: If microphone cannot be initialized or accessed.
                         Error messages include troubleshooting steps.
        """
        try:
            # Step 1: Validate microphone availability
            self._validate_microphone_availability()
            
            # Step 2: Create recognizer with optimal settings
            recognizer = self._create_recognizer()
            
            # Step 3: Create microphone instance
            mic = self._create_microphone_for_recording()
            
            # Step 4: Record audio
            return self._perform_recording(recognizer, mic, duration, phrase_time_limit)
            
        except sr.WaitTimeoutError:
            # Timeout waiting for speech - not an error
            return None
        except sr.UnknownValueError:
            # Speech was unintelligible - not an error
            return None
        except RuntimeError:
            # Re-raise RuntimeError as-is (already has proper error message)
            raise
        except Exception as e:
            # Wrap unexpected errors
            error_msg = str(e)
            if "'NoneType' object has no attribute 'close'" in error_msg:
                raise RuntimeError(
                    "Microphone initialization failed. "
                    "Try:\n"
                    "1. Closing other applications using the microphone\n"
                    "2. Checking Windows microphone permissions\n"
                    "3. Restarting the application"
                )
            raise RuntimeError(f"Recording error: {error_msg}")
    
    def _validate_microphone_availability(self) -> None:
        """
        Validate that microphones are available.
        
        Single Responsibility: Availability validation only.
        
        Raises:
            RuntimeError: If no microphones are found or cannot be accessed.
        """
        try:
            mic_list = sr.Microphone.list_microphone_names()
            if not mic_list:
                raise RuntimeError("No microphones found. Please connect a microphone.")
        except Exception as e:
            raise RuntimeError(f"Cannot access microphone devices: {e}")
    
    def _create_recognizer(self) -> sr.Recognizer:
        """
        Create a speech recognizer with optimal settings.
        
        Single Responsibility: Recognizer creation only.
        
        Returns:
            Configured Recognizer instance.
        """
        recognizer = sr.Recognizer()
        recognizer.energy_threshold = 4000
        recognizer.dynamic_energy_threshold = True
        recognizer.pause_threshold = 0.8
        return recognizer
    
    def _create_microphone_for_recording(self) -> sr.Microphone:
        """
        Create microphone instance for recording.
        
        Single Responsibility: Microphone creation only.
        
        Returns:
            Microphone instance.
            
        Raises:
            RuntimeError: If microphone cannot be created.
        """
        try:
            # Try auto-detection first
            return sr.Microphone(sample_rate=self.sample_rate)
        except Exception as e1:
            try:
                # Fallback to explicit device index
                return sr.Microphone(device_index=0, sample_rate=self.sample_rate)
            except Exception as e2:
                raise RuntimeError(f"Failed to initialize microphone. Error 1: {e1}. Error 2: {e2}")
    
    def _perform_recording(
        self,
        recognizer: sr.Recognizer,
        mic: sr.Microphone,
        duration: Optional[float],
        phrase_time_limit: Optional[float]
    ) -> Optional[sr.AudioData]:
        """
        Perform the actual audio recording.
        
        Single Responsibility: Recording execution only.
        
        Args:
            recognizer: Configured Recognizer instance.
            mic: Microphone instance to use.
            duration: Recording duration if specified.
            phrase_time_limit: Phrase time limit if specified.
            
        Returns:
            AudioData object or None if recording fails.
            
        Raises:
            RuntimeError: If recording fails due to microphone issues.
        """
        audio = None
        error_during_exit = None
        
        try:
            with mic as source:
                # Validate source
                if source is None:
                    raise RuntimeError(
                        "Microphone source is None - check microphone permissions "
                        "in Windows Settings > Privacy > Microphone"
                    )
                
                # Record audio using appropriate method
                audio = self._record_audio_data(recognizer, source, duration, phrase_time_limit)
                
        except AttributeError as attr_err:
            # Handle context manager errors
            error_str = str(attr_err)
            if "'NoneType' object has no attribute 'close'" in error_str:
                if audio is None:
                    raise RuntimeError(
                        "Microphone initialization failed.\n\n"
                        "Possible causes:\n"
                        "1. Microphone is being used by another application (close Skype, Teams, Zoom, etc.)\n"
                        "2. PyAudio installation issue - try: pip install --upgrade pyaudio\n"
                        "3. Microphone driver issue - check Device Manager\n\n"
                        "Try:\n"
                        "- Close all applications using the microphone\n"
                        "- Check Windows Settings > Privacy > Microphone\n"
                        "- Restart the application"
                    )
                # If we got audio, ignore the exit error
                error_during_exit = attr_err
            elif "'NoneType'" in error_str:
                raise RuntimeError(
                    "Microphone stream initialization failed.\n\n"
                    "This usually means:\n"
                    "1. Microphone is being used by another application (close Skype, Teams, etc.)\n"
                    "2. PyAudio installation issue - try: pip install --upgrade pyaudio\n"
                    "3. Microphone driver issue - check Device Manager"
                )
            else:
                raise RuntimeError(f"Microphone error: {error_str}")
                
        except OSError as os_err:
            # Handle OS-level errors
            error_msg = str(os_err)
            if "Invalid input device" in error_msg or "No input device" in error_msg:
                raise RuntimeError(
                    f"Microphone device not found: {error_msg}\n\n"
                    "Check Windows Sound Settings > Input devices."
                )
            raise RuntimeError(f"Microphone access error: {error_msg}")
        
        # Log cleanup errors but don't fail if we got audio
        if error_during_exit and audio is not None:
            print(f"Warning: Microphone cleanup error (ignored): {error_during_exit}")
        
        return audio
    
    def _record_audio_data(
        self,
        recognizer: sr.Recognizer,
        source: sr.Microphone,
        duration: Optional[float],
        phrase_time_limit: Optional[float]
    ) -> sr.AudioData:
        """
        Record audio data using the appropriate method.
        
        Single Responsibility: Audio data capture only.
        
        Args:
            recognizer: Recognizer instance to use.
            source: Microphone source.
            duration: Duration for timed recording.
            phrase_time_limit: Time limit for phrase detection.
            
        Returns:
            AudioData object containing recorded audio.
            
        Raises:
            RuntimeError: If recording fails.
        """
        try:
            if duration:
                # Timed recording - record for exactly duration seconds
                return recognizer.record(source, duration=duration)
            else:
                # Phrase-based recording - wait for speech up to phrase_time_limit
                return recognizer.listen(
                    source,
                    phrase_time_limit=phrase_time_limit,
                    timeout=None
                )
        except Exception as listen_err:
            # Provide specific error messages
            error_msg = str(listen_err)
            if "audio source must be entered" in error_msg.lower():
                raise RuntimeError(
                    "Microphone context error - microphone may be in use "
                    "by another application"
                )
            raise RuntimeError(f"Failed to record audio: {error_msg}")
