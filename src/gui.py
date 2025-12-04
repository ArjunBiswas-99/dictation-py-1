"""
GUI Components - Handles user interface.
Follows Single Responsibility Principle.
"""
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from typing import Callable, Optional


class DictationGUI:
    """
    Main GUI for the dictation application.
    Single Responsibility: GUI presentation only.
    """
    
    def __init__(self, root: tk.Tk):
        """
        Initialize GUI components.
        
        Args:
            root: Tkinter root window
        """
        self.root = root
        self.root.title("Voice to Text Dictation")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # State
        self.is_recording = False
        self.on_start_callback: Optional[Callable] = None
        self.on_stop_callback: Optional[Callable] = None
        self.on_language_change_callback: Optional[Callable[[str], None]] = None
        
        self._create_widgets()
        self._layout_widgets()
    
    def _create_widgets(self):
        """Create all GUI widgets."""
        # Language selection frame
        self.language_frame = ttk.Frame(self.root, padding="10")
        
        self.language_label = ttk.Label(
            self.language_frame,
            text="Select Language:",
            font=("Arial", 10, "bold")
        )
        
        self.language_var = tk.StringVar(value="en-US")
        self.language_combo = ttk.Combobox(
            self.language_frame,
            textvariable=self.language_var,
            state="readonly",
            width=30,
            font=("Arial", 10)
        )
        self.language_combo.bind("<<ComboboxSelected>>", self._on_language_change)
        
        # Control buttons frame
        self.control_frame = ttk.Frame(self.root, padding="10")
        
        self.start_button = ttk.Button(
            self.control_frame,
            text="Start Recording",
            command=self._on_start_clicked,
            style="Accent.TButton"
        )
        
        self.stop_button = ttk.Button(
            self.control_frame,
            text="Stop Recording",
            command=self._on_stop_clicked,
            state="disabled"
        )
        
        self.clear_button = ttk.Button(
            self.control_frame,
            text="Clear Text",
            command=self._on_clear_clicked
        )
        
        # Status label
        self.status_label = ttk.Label(
            self.control_frame,
            text="Status: Ready",
            font=("Arial", 9),
            foreground="green"
        )
        
        # Text area frame
        self.text_frame = ttk.Frame(self.root, padding="10")
        
        self.text_area = scrolledtext.ScrolledText(
            self.text_frame,
            wrap=tk.WORD,
            font=("Arial", 12),
            height=20,
            width=70,
            state="normal"
        )
        
        # Instructions label
        self.instructions_label = ttk.Label(
            self.root,
            text="Click 'Start Recording' and speak into your microphone. Click 'Stop Recording' when done.",
            font=("Arial", 9),
            foreground="gray",
            wraplength=700
        )
    
    def _layout_widgets(self):
        """Layout all widgets."""
        # Language selection
        self.language_frame.pack(fill=tk.X, padx=10, pady=5)
        self.language_label.pack(side=tk.LEFT, padx=5)
        self.language_combo.pack(side=tk.LEFT, padx=5)
        
        # Control buttons
        self.control_frame.pack(fill=tk.X, padx=10, pady=5)
        self.start_button.pack(side=tk.LEFT, padx=5)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        self.clear_button.pack(side=tk.LEFT, padx=5)
        self.status_label.pack(side=tk.LEFT, padx=20)
        
        # Text area
        self.text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.text_area.pack(fill=tk.BOTH, expand=True)
        
        # Instructions
        self.instructions_label.pack(padx=10, pady=5)
    
    def set_languages(self, languages: list):
        """
        Set available languages in the combo box.
        
        Args:
            languages: List of (language_code, display_name) tuples
        """
        display_names = [name for _, name in languages]
        self.language_combo['values'] = display_names
        
        # Set mapping for reverse lookup
        self._language_map = {name: code for code, name in languages}
        
        # Set default selection
        if languages:
            default_code, default_name = languages[0]
            self.language_var.set(default_name)
    
    def set_start_callback(self, callback: Callable):
        """Set callback for start button."""
        self.on_start_callback = callback
    
    def set_stop_callback(self, callback: Callable):
        """Set callback for stop button."""
        self.on_stop_callback = callback
    
    def set_language_change_callback(self, callback: Callable[[str], None]):
        """Set callback for language change."""
        self.on_language_change_callback = callback
    
    def _on_start_clicked(self):
        """Handle start button click."""
        if self.on_start_callback:
            self.on_start_callback()
    
    def _on_stop_clicked(self):
        """Handle stop button click."""
        if self.on_stop_callback:
            self.on_stop_callback()
    
    def _on_clear_clicked(self):
        """Handle clear button click."""
        self.text_area.delete(1.0, tk.END)
    
    def _on_language_change(self, event=None):
        """Handle language selection change."""
        if self.on_language_change_callback:
            selected_name = self.language_var.get()
            language_code = self._language_map.get(selected_name, "en-US")
            self.on_language_change_callback(language_code)
    
    def get_selected_language_code(self) -> str:
        """
        Get currently selected language code.
        
        Returns:
            Language code string
        """
        selected_name = self.language_var.get()
        return self._language_map.get(selected_name, "en-US")
    
    def set_recording_state(self, is_recording: bool):
        """
        Update UI state based on recording status.
        
        Args:
            is_recording: True if recording, False otherwise
        """
        self.is_recording = is_recording
        
        if is_recording:
            self.start_button.config(state="disabled")
            self.stop_button.config(state="normal")
            self.status_label.config(text="Status: Recording...", foreground="red")
            self.language_combo.config(state="disabled")
        else:
            self.start_button.config(state="normal")
            self.stop_button.config(state="disabled")
            self.status_label.config(text="Status: Ready", foreground="green")
            self.language_combo.config(state="readonly")
    
    def append_text(self, text: str):
        """
        Append text to the text area.
        
        Args:
            text: Text to append
        """
        self.text_area.insert(tk.END, text + " ")
        self.text_area.see(tk.END)
        self.root.update_idletasks()
    
    def show_error(self, message: str):
        """
        Show error message dialog.
        
        Args:
            message: Error message to display
        """
        messagebox.showerror("Error", message)
    
    def show_info(self, message: str):
        """
        Show info message dialog.
        
        Args:
            message: Info message to display
        """
        messagebox.showinfo("Info", message)

