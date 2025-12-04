"""
Main Application - Coordinates all components.
Follows Dependency Inversion Principle.
"""
import tkinter as tk
import threading
from typing import Optional

from .language_manager import LanguageManager
from .speech_recognizer import ISpeechRecognizer, GoogleSpeechRecognizer
from .audio_recorder import AudioRecorder
from .gui import DictationGUI


class DictationApp:
    """
    Main application coordinator.
    Dependency Inversion: Depends on abstractions (ISpeechRecognizer).
    Single Responsibility: Application orchestration.
    """
    
    def __init__(self, root: tk.Tk, recognizer: Optional[ISpeechRecognizer] = None):
        """
        Initialize the dictation application.
        
        Args:
            root: Tkinter root window
            recognizer: Speech recognizer implementation (defaults to GoogleSpeechRecognizer)
        """
        self.root = root
        self.recognizer = recognizer or GoogleSpeechRecognizer()
        self.audio_recorder = AudioRecorder()
        self.gui = DictationGUI(root)
        
        # State
        self.current_language = "en-US"
        self.recording_thread: Optional[threading.Thread] = None
        self.stop_recording = False
        
        self._setup_gui()
        self._check_availability()
    
    def _setup_gui(self):
        """Setup GUI callbacks and initial state."""
        # Set available languages
        languages = LanguageManager.get_all_languages()
        self.gui.set_languages(languages)
        
        # Set callbacks
        self.gui.set_start_callback(self.start_recording)
        self.gui.set_stop_callback(self.stop_recording_ui)
        self.gui.set_language_change_callback(self.on_language_change)
        
        # Adjust recognizer for ambient noise
        self._calibrate_microphone()
    
    def _calibrate_microphone(self):
        """Calibrate microphone for ambient noise."""
        try:
            mic = self.audio_recorder.get_microphone()
            if isinstance(self.recognizer, GoogleSpeechRecognizer):
                self.recognizer.adjust_for_ambient_noise(mic, duration=1.0)
        except Exception as e:
            print(f"Warning: Could not calibrate microphone: {e}")
    
    def _check_availability(self):
        """Check if required components are available."""
        if not self.audio_recorder.is_microphone_available():
            self.gui.show_error(
                "No microphone found. Please connect a microphone and restart the application."
            )
        
        if not self.recognizer.is_available():
            self.gui.show_info(
                "Speech recognition service may require an internet connection."
            )
    
    def on_language_change(self, language_code: str):
        """
        Handle language change.
        
        Args:
            language_code: New language code
        """
        self.current_language = language_code
        language_name = LanguageManager.get_language_name(language_code)
        self.gui.show_info(f"Language changed to: {language_name}")
    
    def start_recording(self):
        """Start voice recording and recognition."""
        if self.recording_thread and self.recording_thread.is_alive():
            return
        
        self.gui.set_recording_state(True)
        self.stop_recording = False
        
        # Start recording in a separate thread to avoid blocking GUI
        self.recording_thread = threading.Thread(
            target=self._recording_loop,
            daemon=True
        )
        self.recording_thread.start()
    
    def stop_recording_ui(self):
        """Stop recording (called from UI)."""
        self.stop_recording = True
        self.gui.set_recording_state(False)
    
    def _recording_loop(self):
        """
        Main recording loop running in separate thread.
        Continuously records and recognizes speech.
        """
        try:
            mic = self.audio_recorder.get_microphone()
            
            while not self.stop_recording:
                try:
                    # Record audio
                    audio = self.audio_recorder.record_audio(
                        phrase_time_limit=5.0  # Wait up to 5 seconds for speech
                    )
                    
                    if audio and not self.stop_recording:
                        # Recognize speech
                        text = self.recognizer.recognize(audio, self.current_language)
                        
                        if text:
                            # Update GUI in main thread
                            self.root.after(0, lambda t=text: self.gui.append_text(t))
                
                except ConnectionError as e:
                    # Network error - show in GUI
                    self.root.after(0, lambda: self.gui.show_error(
                        f"Connection error: {str(e)}\nPlease check your internet connection."
                    ))
                    break
                
                except RuntimeError as e:
                    # Recording error
                    self.root.after(0, lambda: self.gui.show_error(
                        f"Recording error: {str(e)}"
                    ))
                    break
                
                except Exception as e:
                    # Other errors - log but continue
                    print(f"Recognition error: {e}")
                    continue
        
        finally:
            # Ensure UI is updated when thread exits
            self.root.after(0, lambda: self.gui.set_recording_state(False))
    
    def run(self):
        """Start the application."""
        self.root.mainloop()

