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
            # Don't calibrate here - let each recording session calibrate itself
            # This avoids microphone context manager conflicts
            pass
        except Exception as e:
            print(f"Warning: Could not calibrate microphone: {e}")
    
    def _check_availability(self):
        """Check if required components are available."""
        if not self.audio_recorder.is_microphone_available():
            self.gui.show_error(
                "No microphone found. Please connect a microphone and restart the application."
            )
            return
        
        # Test if microphone can actually be opened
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
            while not self.stop_recording:
                try:
                    # Update status to show we're listening
                    self.root.after(0, lambda: self.gui.status_label.config(
                        text="Status: Listening...", foreground="orange"
                    ))
                    
                    print("Waiting for audio input...")
                    # Record audio - increase timeout to allow longer phrases
                    audio = self.audio_recorder.record_audio(
                        phrase_time_limit=10.0  # Wait up to 10 seconds for speech
                    )
                    
                    print(f"Audio captured: {audio is not None}")
                    
                    if audio and not self.stop_recording:
                        print(f"Audio duration: {len(audio.frame_data) / audio.sample_rate:.2f} seconds")
                        print(f"Audio sample rate: {audio.sample_rate} Hz")
                        
                        # Update status to show we're processing
                        self.root.after(0, lambda: self.gui.status_label.config(
                            text="Status: Processing...", foreground="blue"
                        ))
                        
                        # Recognize speech
                        try:
                            print(f"Recognizing audio with language: {self.current_language}")
                            text = self.recognizer.recognize(audio, self.current_language)
                            
                            print(f"Recognition result: {text}")
                            
                            if text:
                                print(f"Successfully recognized: '{text}' - appending to GUI")
                                # Update GUI in main thread - use a proper closure
                                def append_to_gui(t):
                                    self.gui.append_text(t)
                                    self.gui.status_label.config(
                                        text="Status: Recording...", foreground="red"
                                    )
                                
                                self.root.after(0, lambda t=text: append_to_gui(t))
                            else:
                                # Recognition returned None (unintelligible speech or no speech detected)
                                print("WARNING: Recognition returned None - speech may be unintelligible or too quiet")
                                # Show feedback to user
                                self.root.after(0, lambda: self.gui.status_label.config(
                                    text="Status: No speech detected - try speaking louder", foreground="orange"
                                ))
                                # Wait a bit before continuing
                                import time
                                time.sleep(0.5)
                        except ConnectionError as conn_err:
                            # Network error - show in GUI
                            error_msg = str(conn_err)
                            print(f"Connection error: {error_msg}")
                            self.root.after(0, lambda msg=error_msg: self.gui.show_error(
                                f"Connection error: {msg}\nPlease check your internet connection."
                            ))
                            break
                        except RuntimeError as rec_err:
                            # Recognition error
                            error_msg = str(rec_err)
                            print(f"Recognition error: {error_msg}")
                            # Don't break on recognition errors, just log and continue
                            self.root.after(0, lambda: self.gui.status_label.config(
                                text="Status: Recognition error - try again", foreground="orange"
                            ))
                            import time
                            time.sleep(1)
                            continue
                    elif not audio:
                        # No audio captured (timeout or silence)
                        print("No audio captured - timeout or silence detected")
                        # Just continue listening
                        continue
                    else:
                        # stop_recording is True
                        print("Recording stopped by user")
                        break
                
                except RuntimeError as e:
                    # Recording error (microphone issues)
                    error_msg = str(e)
                    self.root.after(0, lambda msg=error_msg: self.gui.show_error(
                        f"Recording error: {msg}"
                    ))
                    break
                
                except Exception as e:
                    # Other errors - log but continue
                    error_msg = str(e)
                    print(f"Unexpected error in recording loop: {error_msg}")
                    # Don't break, just continue
                    self.root.after(0, lambda: self.gui.status_label.config(
                        text="Status: Recording...", foreground="red"
                    ))
                    continue
        
        finally:
            # Ensure UI is updated when thread exits
            self.root.after(0, lambda: self.gui.set_recording_state(False))
    
    def run(self):
        """Start the application."""
        self.root.mainloop()

