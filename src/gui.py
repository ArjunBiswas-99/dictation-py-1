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
        self.root.title("Voice to Text Dictation - Professional Edition")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        # Modern vibrant color scheme
        self.colors = {
            'primary': '#6366f1',       # Vibrant indigo
            'primary_dark': '#4f46e5',  # Darker indigo
            'primary_light': '#818cf8', # Light indigo
            'success': '#22c55e',       # Bright green
            'warning': '#f59e0b',       # Amber
            'danger': '#ef4444',       # Red
            'accent': '#ec4899',       # Pink accent
            'bg_gradient_start': '#0f172a', # Dark slate start
            'bg_gradient_end': '#1e293b',   # Dark slate end
            'bg_card': '#ffffff',      # White card
            'bg_card_hover': '#f8fafc', # Light gray hover
            'text_primary': '#0f172a',  # Dark text
            'text_secondary': '#64748b', # Medium gray text
            'text_light': '#ffffff',    # White text
            'border': '#e2e8f0',       # Light border
            'shadow': '#1e293b',       # Shadow color
        }
        
        # Configure root background with gradient effect
        self.root.configure(bg=self.colors['bg_gradient_start'])
        
        # State
        self.is_recording = False
        self.on_start_callback: Optional[Callable] = None
        self.on_stop_callback: Optional[Callable] = None
        self.on_language_change_callback: Optional[Callable[[str], None]] = None
        
        self._setup_styles()
        self._create_widgets()
        self._layout_widgets()
    
    def _setup_styles(self):
        """Setup professional ttk styles."""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure modern button styles with vibrant colors
        style.configure('Primary.TButton',
                       font=('Segoe UI', 12, 'bold'),
                       padding=(25, 12),
                       background=self.colors['primary'],
                       foreground='white',
                       borderwidth=0,
                       focuscolor='none')
        style.map('Primary.TButton',
                 background=[('active', self.colors['primary_dark']),
                           ('pressed', self.colors['primary_light']),
                           ('disabled', '#94a3b8')])
        
        style.configure('Danger.TButton',
                        font=('Segoe UI', 12, 'bold'),
                        padding=(25, 12),
                        background=self.colors['danger'],
                        foreground='white',
                        borderwidth=0,
                        focuscolor='none')
        style.map('Danger.TButton',
                 background=[('active', '#dc2626'),
                           ('pressed', '#f87171'),
                           ('disabled', '#94a3b8')])
        
        style.configure('Secondary.TButton',
                        font=('Segoe UI', 11),
                        padding=(20, 10),
                        background=self.colors['bg_card'],
                        foreground=self.colors['text_primary'],
                        borderwidth=1,
                        relief='solid')
        style.map('Secondary.TButton',
                 background=[('active', self.colors['bg_card_hover'])])
        
        # Configure combobox style
        style.configure('TCombobox',
                       font=('Segoe UI', 11),
                       padding=10,
                       fieldbackground=self.colors['bg_card'],
                       borderwidth=2,
                       relief='solid')
        style.map('TCombobox',
                 fieldbackground=[('readonly', self.colors['bg_card'])],
                 bordercolor=[('focus', self.colors['primary'])])
    
    def _create_widgets(self):
        """Create all GUI widgets."""
        # Header frame with title
        self.header_frame = tk.Frame(self.root, bg=self.colors['bg_light'], pady=20)
        
        self.title_label = tk.Label(
            self.header_frame,
            text="🎤 Voice to Text Dictation",
            font=('Segoe UI', 24, 'bold'),
            bg=self.colors['bg_light'],
            fg=self.colors['text_primary']
        )
        
        self.subtitle_label = tk.Label(
            self.header_frame,
            text="Professional Speech Recognition for Multiple Languages",
            font=('Segoe UI', 11),
            bg=self.colors['bg_light'],
            fg=self.colors['text_secondary']
        )
        
        # Main content frame with white background
        self.main_frame = tk.Frame(self.root, bg=self.colors['bg_white'], padx=30, pady=25)
        
        # Language selection section
        self.language_section = tk.Frame(self.main_frame, bg=self.colors['bg_white'])
        
        self.language_label = tk.Label(
            self.language_section,
            text="Language:",
            font=('Segoe UI', 11, 'bold'),
            bg=self.colors['bg_white'],
            fg=self.colors['text_primary']
        )
        
        self.language_var = tk.StringVar(value="en-US")
        self.language_combo = ttk.Combobox(
            self.language_section,
            textvariable=self.language_var,
            state="readonly",
            width=35,
            font=('Segoe UI', 10)
        )
        self.language_combo.bind("<<ComboboxSelected>>", self._on_language_change)
        
        # Control buttons section
        self.control_section = tk.Frame(self.main_frame, bg=self.colors['bg_white'], pady=15)
        
        self.start_button = ttk.Button(
            self.control_section,
            text="▶ Start Recording",
            command=self._on_start_clicked,
            style="Primary.TButton"
        )
        
        self.stop_button = ttk.Button(
            self.control_section,
            text="⏹ Stop Recording",
            command=self._on_stop_clicked,
            state="disabled",
            style="Danger.TButton"
        )
        
        self.clear_button = ttk.Button(
            self.control_section,
            text="🗑 Clear",
            command=self._on_clear_clicked,
            style="Secondary.TButton"
        )
        
        # Status indicator section
        self.status_section = tk.Frame(self.main_frame, bg=self.colors['bg_white'], pady=10)
        
        self.status_indicator = tk.Label(
            self.status_section,
            text="●",
            font=('Segoe UI', 16),
            bg=self.colors['bg_white'],
            fg=self.colors['success']
        )
        
        self.status_label = tk.Label(
            self.status_section,
            text="Ready",
            font=('Segoe UI', 11),
            bg=self.colors['bg_white'],
            fg=self.colors['text_secondary']
        )
        
        # Text area section with label
        self.text_section = tk.Frame(self.main_frame, bg=self.colors['bg_white'])
        
        self.text_label = tk.Label(
            self.text_section,
            text="Transcribed Text:",
            font=('Segoe UI', 11, 'bold'),
            bg=self.colors['bg_white'],
            fg=self.colors['text_primary']
        )
        
        self.text_area_frame = tk.Frame(self.text_section, bg=self.colors['border'], padx=2, pady=2)
        
        self.text_area = scrolledtext.ScrolledText(
            self.text_area_frame,
            wrap=tk.WORD,
            font=('Segoe UI', 12),
            height=18,
            width=80,
            state="normal",
            bg=self.colors['bg_white'],
            fg=self.colors['text_primary'],
            relief=tk.FLAT,
            padx=15,
            pady=15,
            borderwidth=0,
            highlightthickness=0
        )
        
        # Instructions footer
        self.footer_frame = tk.Frame(self.root, bg=self.colors['bg_light'], pady=15)
        
        self.instructions_label = tk.Label(
            self.footer_frame,
            text="💡 Tip: Speak clearly into your microphone. The application will transcribe your speech in real-time.",
            font=('Segoe UI', 9),
            bg=self.colors['bg_light'],
            fg=self.colors['text_secondary'],
            wraplength=800
        )
    
    def _layout_widgets(self):
        """Layout all widgets."""
        # Header
        self.header_frame.pack(fill=tk.X)
        self.title_label.pack()
        self.subtitle_label.pack(pady=(5, 0))
        
        # Main content
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Language selection
        self.language_section.pack(fill=tk.X, pady=(0, 15))
        self.language_label.pack(side=tk.LEFT, padx=(0, 10))
        self.language_combo.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Control buttons
        self.control_section.pack(fill=tk.X, pady=(0, 10))
        self.start_button.pack(side=tk.LEFT, padx=(0, 10))
        self.stop_button.pack(side=tk.LEFT, padx=(0, 10))
        self.clear_button.pack(side=tk.LEFT, padx=(0, 20))
        
        # Status indicator
        self.status_section.pack(fill=tk.X, pady=(0, 15))
        self.status_indicator.pack(side=tk.LEFT, padx=(0, 8))
        self.status_label.pack(side=tk.LEFT)
        
        # Text area
        self.text_section.pack(fill=tk.BOTH, expand=True)
        self.text_label.pack(anchor=tk.W, pady=(0, 8))
        self.text_area_frame.pack(fill=tk.BOTH, expand=True)
        self.text_area.pack(fill=tk.BOTH, expand=True)
        
        # Footer
        self.footer_frame.pack(fill=tk.X)
        self.instructions_label.pack()
    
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
            self.status_indicator.config(fg=self.colors['danger'])
            self.status_label.config(text="Recording...", fg=self.colors['danger'])
            self.language_combo.config(state="disabled")
        else:
            self.start_button.config(state="normal")
            self.stop_button.config(state="disabled")
            self.status_indicator.config(fg=self.colors['success'])
            self.status_label.config(text="Ready", fg=self.colors['text_secondary'])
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
    
    def update_status(self, status_text: str, status_color: str = None):
        """
        Update status label with custom text and color.
        
        Args:
            status_text: Status text to display
            status_color: Color for status (optional)
        """
        if status_color:
            self.status_indicator.config(fg=status_color)
            self.status_label.config(text=status_text, fg=status_color)
        else:
            self.status_label.config(text=status_text)
    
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

