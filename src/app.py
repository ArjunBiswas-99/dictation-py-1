"""
Main Application Module.

This module coordinates all components of the dictation application.
It follows the Dependency Inversion Principle by depending on abstractions.

SOLID Principles:
- Single Responsibility: Application orchestration only
- Dependency Inversion: Depends on ISpeechRecognizer abstraction, not concrete implementations
- Open/Closed: Can be extended with new recognizers without modifying this class
"""
import tkinter as tk
import threading
import time
from typing import Optional
import speech_recognition as sr

from .language_manager import LanguageManager
from .speech_recognizer import ISpeechRecognizer, GoogleSpeechRecognizer
from .audio_recorder import AudioRecorder
from .gui import DictationGUI


class DictationApp:
    """
    Main application coordinator.
    
    Single Responsibility: Application orchestration and component coordination only.
    
    This class is responsible for:
    - Initializing all components
    - Coordinating between GUI, audio recorder, and speech recognizer
    - Managing application state
    - Handling recording lifecycle
    
    It does NOT handle:
    - Direct GUI rendering (handled by DictationGUI)
    - Audio recording (handled by AudioRecorder)
    - Speech recognition (handled by ISpeechRecognizer implementations)
    - Language management (handled by LanguageManager)
    
    Dependency Inversion: Depends on ISpeechRecognizer interface, allowing
    any implementation to be injected.
    """
    
    # Configuration constants
    DEFAULT_LANGUAGE = "en-US"
    RECORDING_PHRASE_TIMEOUT = 10.0  # seconds
    NO_SPEECH_DELAY = 0.5  # seconds
    RECOGNITION_ERROR_DELAY = 1.0  # seconds
    
    def __init__(self, root: tk.Tk, recognizer: Optional[ISpeechRecognizer] = None) -> None:
        """
        Initialize the dictation application.
        
        Single Responsibility: Component initialization only.
        
        Args:
            root: Tkinter root window for the application.
            recognizer: Speech recognizer implementation. If None, uses
                      GoogleSpeechRecognizer as default.
        """
        self.root = root
        self.recognizer = recognizer or GoogleSpeechRecognizer()
        self.audio_recorder = AudioRecorder()
        self.gui = DictationGUI(root)
        
        # Application state
        self.current_language = self.DEFAULT_LANGUAGE
        self.recording_thread: Optional[threading.Thread] = None
        self.stop_recording = False
        
        # Initialize application
        self._setup_gui()
        self._check_availability()
    
    def _setup_gui(self) -> None:
        """
        Setup GUI callbacks and initial state.
        
        Single Responsibility: GUI initialization only.
        
        This method:
        1. Populates language dropdown
        2. Connects GUI callbacks to application methods
        3. Performs initial microphone calibration
        """
        # Set available languages in GUI
        languages = LanguageManager.get_all_languages()
        self.gui.set_languages(languages)
        
        # Connect GUI callbacks to application methods
        self.gui.set_start_callback(self.start_recording)
        self.gui.set_stop_callback(self.stop_recording_ui)
        self.gui.set_language_change_callback(self.on_language_change)
        
        # Perform initial microphone calibration
        self._calibrate_microphone()
    
    def _calibrate_microphone(self) -> None:
        """
        Calibrate microphone for ambient noise.
        
        Single Responsibility: Microphone calibration only.
        
        Note:
            Currently disabled to avoid microphone context manager conflicts.
            Each recording session handles its own calibration.
        """
        # Calibration is handled per-recording session to avoid conflicts
        pass
    
    def _check_availability(self) -> None:
        """
        Check if required components are available.
        
        Single Responsibility: Component availability checking only.
        
        This method:
        1. Checks microphone availability
        2. Tests microphone functionality
        3. Checks speech recognition service availability
        
        Displays error messages to user if components are unavailable.
        """
        # Check microphone hardware availability
        if not self.audio_recorder.is_microphone_available():
            self.gui.show_error(
                "No microphone found. Please connect a microphone and restart the application."
            )
            return
        
        # Test microphone functionality
        success, message = self.audio_recorder.test_microphone()
        if not success:
            self.gui.show_error(
                f"Microphone test failed: {message}\n\n"
                "Troubleshooting steps:\n"
                "1. Close all applications using the microphone (Skype, Teams, Zoom, etc.)\n"
                "2. Check Windows Settings > Privacy > Microphone - ensure access is enabled\n"
                "3. Check Windows Sound Settings > Input - verify microphone is working\n"
                "4. Restart the application"
            )
        
        # Check speech recognition service availability
        if not self.recognizer.is_available():
            self.gui.show_info(
                "Speech recognition service may require an internet connection."
            )
    
    def on_language_change(self, language_code: str) -> None:
        """
        Handle language selection change from GUI.
        
        Single Responsibility: Language change handling only.
        
        Args:
            language_code: New language code selected by user.
        """
        self.current_language = language_code
        language_name = LanguageManager.get_language_name(language_code)
        self.gui.show_info(f"Language changed to: {language_name}")
    
    def start_recording(self) -> None:
        """
        Start voice recording and recognition process.
        
        Single Responsibility: Recording start coordination only.
        
        This method:
        1. Validates that recording is not already in progress
        2. Updates GUI state
        3. Starts recording thread
        
        Note:
            Recording happens in a separate thread to avoid blocking the GUI.
        """
        # Prevent multiple recording threads
        if self.recording_thread and self.recording_thread.is_alive():
            return
        
        # Update application state
        self.gui.set_recording_state(True)
        self.stop_recording = False
        
        # Start recording in background thread
        self.recording_thread = threading.Thread(
            target=self._recording_loop,
            daemon=True
        )
        self.recording_thread.start()
    
    def stop_recording_ui(self) -> None:
        """
        Stop recording process (called from UI).
        
        Single Responsibility: Recording stop coordination only.
        
        This method is called when user clicks the stop button.
        It updates state and lets the recording loop handle cleanup.
        """
        self.stop_recording = True
        self.gui.set_recording_state(False)
    
    def _recording_loop(self) -> None:
        """
        Main recording loop running in separate thread.
        
        Single Responsibility: Recording loop coordination only.
        
        This method continuously:
        1. Records audio from microphone
        2. Recognizes speech from audio
        3. Updates GUI with recognized text
        4. Handles errors gracefully
        
        The loop continues until stop_recording is True or a fatal error occurs.
        """
        try:
            while not self.stop_recording:
                try:
                    # Record and recognize speech
                    self._process_recording_cycle()
                except RuntimeError as e:
                    # Recording error (microphone issues) - fatal
                    self._handle_recording_error(str(e))
                    break
                except Exception as e:
                    # Unexpected error - log and continue
                    self._handle_unexpected_error(str(e))
                    continue
        
        finally:
            # Ensure UI is updated when thread exits
            self._cleanup_recording_state()
    
    def _process_recording_cycle(self) -> None:
        """
        Process a single recording cycle.
        
        Single Responsibility: Single cycle processing only.
        
        A cycle consists of:
        1. Listening for audio
        2. Recording audio
        3. Recognizing speech
        4. Updating GUI
        
        Raises:
            ConnectionError: If speech recognition service is unavailable.
            RuntimeError: If recording fails (microphone issues).
        """
        # Update status to show we're listening
        self._update_status_listening()
        
        # Record audio
        audio = self.audio_recorder.record_audio(
            phrase_time_limit=self.RECORDING_PHRASE_TIMEOUT
        )
        
        # Process audio if captured
        if audio and not self.stop_recording:
            try:
                self._process_audio(audio)
            except ConnectionError as conn_err:
                # Network error - fatal, re-raise to stop recording
                self._handle_connection_error(str(conn_err))
                raise
            except RuntimeError as rec_err:
                # Recognition error - non-fatal, continue
                self._handle_recognition_error(str(rec_err))
        elif not audio:
            # No audio captured - continue listening
            self._handle_no_audio()
        else:
            # Recording stopped by user
            self._handle_recording_stopped()
    
    def _update_status_listening(self) -> None:
        """
        Update GUI status to show listening state.
        
        Single Responsibility: Status update only.
        """
        self.root.after(0, lambda: self.gui.update_status(
            "Listening...",
            self.gui.colors['warning']
        ))
    
    def _process_audio(self, audio: sr.AudioData) -> None:
        """
        Process recorded audio and recognize speech.
        
        Single Responsibility: Audio processing coordination only.
        
        Args:
            audio: AudioData object containing recorded audio.
            
        Raises:
            ConnectionError: If speech recognition service is unavailable.
            RuntimeError: If recognition fails.
        """
        # Log audio information
        print(f"Audio captured: {len(audio.frame_data) / audio.sample_rate:.2f} seconds")
        print(f"Audio sample rate: {audio.sample_rate} Hz")
        
        # Update status to show processing
        self._update_status_processing()
        
        # Recognize speech
        text = self._recognize_speech(audio)
        
        # Handle recognition result
        if text:
            self._handle_successful_recognition(text)
        else:
            self._handle_no_speech_detected()
    
    def _update_status_processing(self) -> None:
        """
        Update GUI status to show processing state.
        
        Single Responsibility: Status update only.
        """
        self.root.after(0, lambda: self.gui.update_status(
            "Processing...",
            self.gui.colors['primary']
        ))
    
    def _recognize_speech(self, audio: sr.AudioData) -> Optional[str]:
        """
        Recognize speech from audio data.
        
        Single Responsibility: Speech recognition coordination only.
        
        Args:
            audio: AudioData object to recognize.
            
        Returns:
            Recognized text or None if recognition fails.
            
        Raises:
            ConnectionError: If speech recognition service is unavailable.
            RuntimeError: If recognition fails.
        """
        print(f"Recognizing audio with language: {self.current_language}")
        text = self.recognizer.recognize(audio, self.current_language)
        print(f"Recognition result: {text}")
        return text
    
    def _handle_successful_recognition(self, text: str) -> None:
        """
        Handle successful speech recognition.
        
        Single Responsibility: Success handling only.
        
        Args:
            text: Recognized text to display.
        """
        print(f"Successfully recognized: '{text}' - appending to GUI")
        
        def append_to_gui(t: str) -> None:
            """Helper function to append text to GUI."""
            self.gui.append_text(t)
            self.gui.update_status("Recording...", self.gui.colors['danger'])
        
        # Update GUI in main thread
        self.root.after(0, lambda t=text: append_to_gui(t))
    
    def _handle_no_speech_detected(self) -> None:
        """
        Handle case when no speech is detected.
        
        Single Responsibility: No-speech handling only.
        """
        print("WARNING: Recognition returned None - speech may be unintelligible or too quiet")
        
        # Show feedback to user
        self.root.after(0, lambda: self.gui.update_status(
            "No speech detected - try speaking louder",
            self.gui.colors['warning']
        ))
        
        # Brief delay before continuing
        time.sleep(self.NO_SPEECH_DELAY)
    
    def _handle_no_audio(self) -> None:
        """
        Handle case when no audio is captured.
        
        Single Responsibility: No-audio handling only.
        """
        print("No audio captured - timeout or silence detected")
        # Continue listening - no action needed
    
    def _handle_recording_stopped(self) -> None:
        """
        Handle case when recording is stopped by user.
        
        Single Responsibility: Stop handling only.
        """
        print("Recording stopped by user")
        # Loop will exit due to stop_recording flag
    
    def _handle_recording_error(self, error_msg: str) -> None:
        """
        Handle recording errors (microphone issues).
        
        Single Responsibility: Error handling only.
        
        Args:
            error_msg: Error message to display.
        """
        self.root.after(0, lambda msg=error_msg: self.gui.show_error(
            f"Recording error: {msg}"
        ))
    
    def _handle_unexpected_error(self, error_msg: str) -> None:
        """
        Handle unexpected errors in recording loop.
        
        Single Responsibility: Error handling only.
        
        Args:
            error_msg: Error message to log.
        """
        print(f"Unexpected error in recording loop: {error_msg}")
        # Update status and continue
        self.root.after(0, lambda: self.gui.update_status(
            "Recording...",
            self.gui.colors['danger']
        ))
    
    def _handle_recognition_error(self, error_msg: str) -> None:
        """
        Handle speech recognition errors.
        
        Single Responsibility: Recognition error handling only.
        
        Args:
            error_msg: Error message to display.
        """
        print(f"Recognition error: {error_msg}")
        self.root.after(0, lambda: self.gui.update_status(
            "Recognition error - try again",
            self.gui.colors['warning']
        ))
        time.sleep(self.RECOGNITION_ERROR_DELAY)
    
    def _handle_connection_error(self, error_msg: str) -> None:
        """
        Handle connection errors (network issues).
        
        Single Responsibility: Connection error handling only.
        
        Args:
            error_msg: Error message to display.
        """
        print(f"Connection error: {error_msg}")
        self.root.after(0, lambda msg=error_msg: self.gui.show_error(
            f"Connection error: {msg}\nPlease check your internet connection."
        ))
    
    def _cleanup_recording_state(self) -> None:
        """
        Cleanup recording state when loop exits.
        
        Single Responsibility: State cleanup only.
        """
        self.root.after(0, lambda: self.gui.set_recording_state(False))
    
    def run(self) -> None:
        """
        Start the application main event loop.
        
        Single Responsibility: Application execution only.
        
        This method starts the Tkinter event loop, which handles all
        GUI events and keeps the application running until the window
        is closed.
        """
        self.root.mainloop()
