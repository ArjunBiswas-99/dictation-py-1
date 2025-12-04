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
        # Don't initialize microphone here - create fresh instances when needed
    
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
            # Create a new recognizer instance for each recording
            recognizer = sr.Recognizer()
            recognizer.energy_threshold = 4000
            recognizer.dynamic_energy_threshold = True
            recognizer.pause_threshold = 0.8
            
            # Check if microphone is available before creating instance
            try:
                mic_list = sr.Microphone.list_microphone_names()
                if not mic_list:
                    raise RuntimeError("No microphones found. Please connect a microphone.")
            except Exception as e:
                raise RuntimeError(f"Cannot access microphone devices: {e}")
            
            # Try to create microphone instance - try without device_index first
            mic = None
            try:
                # First try without device_index (let it auto-detect)
                mic = sr.Microphone(sample_rate=self.sample_rate)
            except Exception as e1:
                try:
                    # If that fails, try with device_index=0
                    mic = sr.Microphone(device_index=0, sample_rate=self.sample_rate)
                except Exception as e2:
                    raise RuntimeError(f"Failed to initialize microphone. Error 1: {e1}. Error 2: {e2}")
            
            # Use the microphone with proper context management
            # Use 'with' statement as required by speech_recognition library
            audio = None
            error_during_exit = None
            
            # Use the microphone with proper context management
            # Wrap in try-except to catch errors during both entry and exit
            try:
                with mic as source:
                    # Verify source is valid
                    if source is None:
                        raise RuntimeError("Microphone source is None - check microphone permissions in Windows Settings > Privacy > Microphone")
                    
                    # Record audio
                    try:
                        if duration:
                            audio = recognizer.record(source, duration=duration)
                        else:
                            audio = recognizer.listen(
                                source,
                                phrase_time_limit=phrase_time_limit,
                                timeout=None
                            )
                    except Exception as listen_err:
                        # If listen fails, provide more specific error
                        error_msg = str(listen_err)
                        if "audio source must be entered" in error_msg.lower():
                            raise RuntimeError("Microphone context error - microphone may be in use by another application")
                        raise RuntimeError(f"Failed to record audio: {error_msg}")
                        
            except AttributeError as attr_err:
                # Catch AttributeErrors during context manager entry/exit
                error_str = str(attr_err)
                if "'NoneType' object has no attribute 'close'" in error_str:
                    # This happens during exit when stream wasn't properly initialized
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
                    # Error during entry
                    raise RuntimeError(
                        "Microphone stream initialization failed.\n\n"
                        "This usually means:\n"
                        "1. Microphone is being used by another application (close Skype, Teams, etc.)\n"
                        "2. PyAudio installation issue - try: pip install --upgrade pyaudio\n"
                        "3. Microphone driver issue - check Device Manager"
                    )
                else:
                    # Different AttributeError
                    raise RuntimeError(f"Microphone error: {error_str}")
            except OSError as os_err:
                # PyAudio/OS level errors
                error_msg = str(os_err)
                if "Invalid input device" in error_msg or "No input device" in error_msg:
                    raise RuntimeError(f"Microphone device not found: {error_msg}\n\nCheck Windows Sound Settings > Input devices.")
                raise RuntimeError(f"Microphone access error: {error_msg}")
            
            # If we got audio despite exit error, that's okay
            if error_during_exit and audio is not None:
                # Log but don't fail
                print(f"Warning: Microphone cleanup error (ignored): {error_during_exit}")
            
            # Ensure audio is not None
            if audio is None:
                return None
                
            return audio
            
        except sr.WaitTimeoutError:
            return None
        except sr.UnknownValueError:
            # Speech was unintelligible
            return None
        except RuntimeError:
            # Re-raise RuntimeError as-is
            raise
        except Exception as e:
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
    
    def test_microphone(self) -> tuple[bool, str]:
        """
        Test if microphone can be opened and used.
        
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            # Check if microphones are listed
            try:
                mic_list = sr.Microphone.list_microphone_names()
                if not mic_list:
                    return False, "No microphones found in system"
            except Exception as e:
                return False, f"Cannot list microphones: {e}"
            
            # Try to create and open a microphone
            try:
                mic = sr.Microphone(sample_rate=self.sample_rate)
            except Exception as e:
                try:
                    mic = sr.Microphone(device_index=0, sample_rate=self.sample_rate)
                except Exception as e2:
                    return False, f"Cannot create microphone: {e} / {e2}"
            
            # Try to enter the context manager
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
                
        except Exception as e:
            return False, f"Unexpected error during microphone test: {e}"

