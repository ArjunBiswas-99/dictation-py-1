"""
GUI Components Module.

This module handles all user interface components for the dictation application.
It follows the Single Responsibility Principle by separating UI concerns.

SOLID Principles:
- Single Responsibility: GUI presentation and user interaction only
- Open/Closed: Can be extended with new UI components without modifying existing code
"""
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from typing import Callable, Optional, List, Tuple


class DictationGUI:
    """
    Main GUI for the dictation application.
    
    Single Responsibility: GUI presentation and user interaction handling only.
    
    This class is responsible for:
    - Creating and managing all UI widgets
    - Handling user interactions (button clicks, language selection)
    - Updating UI state based on application state
    - Displaying messages to the user
    
    It does NOT handle:
    - Application logic (handled by DictationApp)
    - Audio recording (handled by AudioRecorder)
    - Speech recognition (handled by ISpeechRecognizer)
    - Language management (handled by LanguageManager)
    """
    
    # Window configuration constants
    WINDOW_TITLE = "Voice to Text Dictation - Professional Edition"
    WINDOW_SIZE = "900x700"
    
    # Color scheme constants
    COLOR_SCHEME = {
        'primary': '#6366f1',       # Vibrant indigo
        'primary_dark': '#4f46e5',  # Darker indigo
        'primary_light': '#818cf8', # Light indigo
        'success': '#22c55e',       # Bright green
        'warning': '#f59e0b',       # Amber
        'danger': '#ef4444',        # Red
        'accent': '#ec4899',        # Pink accent
        'bg_gradient_start': '#0f172a', # Dark slate start
        'bg_gradient_end': '#1e293b',   # Dark slate end
        'bg_card': '#ffffff',       # White card
        'bg_card_hover': '#f8fafc', # Light gray hover
        'text_primary': '#0f172a',  # Dark text
        'text_secondary': '#64748b', # Medium gray text
        'text_light': '#ffffff',    # White text
        'border': '#e2e8f0',        # Light border
        'shadow': '#1e293b',        # Shadow color
    }
    
    def __init__(self, root: tk.Tk) -> None:
        """
        Initialize GUI components.
        
        Single Responsibility: GUI initialization only.
        
        Args:
            root: Tkinter root window instance.
            
        This method:
        1. Configures the root window
        2. Sets up color scheme
        3. Initializes UI state
        4. Creates all widgets
        5. Lays out widgets
        """
        self.root = root
        self.colors = self.COLOR_SCHEME.copy()
        
        # Initialize window configuration
        self._configure_window()
        
        # Initialize application state
        self.is_recording = False
        self.on_start_callback: Optional[Callable] = None
        self.on_stop_callback: Optional[Callable] = None
        self.on_language_change_callback: Optional[Callable[[str], None]] = None
        self._language_map: dict = {}
        
        # Build UI
        self._setup_styles()
        self._create_widgets()
        self._layout_widgets()
    
    def _configure_window(self) -> None:
        """
        Configure root window properties.
        
        Single Responsibility: Window configuration only.
        """
        self.root.title(self.WINDOW_TITLE)
        self.root.geometry(self.WINDOW_SIZE)
        self.root.resizable(True, True)
        self.root.configure(bg=self.colors['bg_gradient_start'])
    
    def _setup_styles(self) -> None:
        """
        Setup ttk widget styles.
        
        Single Responsibility: Style configuration only.
        
        Configures modern, professional styles for:
        - Primary buttons (Start Recording)
        - Danger buttons (Stop Recording)
        - Secondary buttons (Clear)
        - Combobox (Language selector)
        """
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure button styles
        self._setup_button_styles(style)
        
        # Configure combobox style
        self._setup_combobox_style(style)
    
    def _setup_button_styles(self, style: ttk.Style) -> None:
        """
        Configure button styles.
        
        Single Responsibility: Button style configuration only.
        
        Args:
            style: ttk.Style instance to configure.
        """
        # Primary button style (Start Recording)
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
        
        # Danger button style (Stop Recording)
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
        
        # Secondary button style (Clear)
        style.configure('Secondary.TButton',
                        font=('Segoe UI', 11),
                        padding=(20, 10),
                        background=self.colors['bg_card'],
                        foreground=self.colors['text_primary'],
                        borderwidth=1,
                        relief='solid')
        style.map('Secondary.TButton',
                 background=[('active', self.colors['bg_card_hover'])])
    
    def _setup_combobox_style(self, style: ttk.Style) -> None:
        """
        Configure combobox style.
        
        Single Responsibility: Combobox style configuration only.
        
        Args:
            style: ttk.Style instance to configure.
        """
        style.configure('TCombobox',
                       font=('Segoe UI', 11),
                       padding=10,
                       fieldbackground=self.colors['bg_card'],
                       borderwidth=2,
                       relief='solid')
        style.map('TCombobox',
                 fieldbackground=[('readonly', self.colors['bg_card'])],
                 bordercolor=[('focus', self.colors['primary'])])
    
    def _create_widgets(self) -> None:
        """
        Create all GUI widgets.
        
        Single Responsibility: Widget creation only.
        
        This method creates all UI components but does not lay them out.
        Widgets are organized into logical sections:
        - Header (title and subtitle)
        - Main content (language, buttons, status, text area)
        - Footer (instructions)
        """
        self._create_header_widgets()
        self._create_main_content_widgets()
        self._create_footer_widgets()
    
    def _create_header_widgets(self) -> None:
        """
        Create header section widgets.
        
        Single Responsibility: Header widget creation only.
        """
        self.header_frame = tk.Frame(
            self.root,
            bg=self.colors['bg_gradient_start'],
            pady=30
        )
        
        self.title_container = tk.Frame(
            self.header_frame,
            bg=self.colors['bg_gradient_start']
        )
        
        self.title_label = tk.Label(
            self.title_container,
            text="🎙️ Voice to Text",
            font=('Segoe UI', 32, 'bold'),
            bg=self.colors['bg_gradient_start'],
            fg=self.colors['text_light']
        )
        
        self.subtitle_label = tk.Label(
            self.title_container,
            text="AI-Powered Multi-Language Speech Recognition",
            font=('Segoe UI', 13),
            bg=self.colors['bg_gradient_start'],
            fg='#cbd5e1'
        )
    
    def _create_main_content_widgets(self) -> None:
        """
        Create main content area widgets.
        
        Single Responsibility: Main content widget creation only.
        
        Creates:
        - Shadow frame for card effect
        - Main content frame
        - Language selector
        - Control buttons
        - Status indicator
        - Text area
        """
        # Shadow frame for card effect
        self.shadow_frame = tk.Frame(
            self.root,
            bg=self.colors['bg_gradient_end'],
            padx=2,
            pady=2
        )
        
        # Main content frame
        self.main_frame = tk.Frame(
            self.shadow_frame,
            bg=self.colors['bg_card'],
            padx=40,
            pady=35,
            relief=tk.FLAT,
            bd=0
        )
        
        # Create content sections
        self._create_language_section()
        self._create_control_buttons_section()
        self._create_status_section()
        self._create_text_area_section()
    
    def _create_language_section(self) -> None:
        """
        Create language selection section.
        
        Single Responsibility: Language selector widget creation only.
        """
        self.language_section = tk.Frame(
            self.main_frame,
            bg=self.colors['bg_card'],
            pady=10
        )
        
        self.language_label_frame = tk.Frame(
            self.language_section,
            bg=self.colors['bg_card']
        )
        
        self.language_icon = tk.Label(
            self.language_label_frame,
            text="🌐",
            font=('Segoe UI', 16),
            bg=self.colors['bg_card'],
            fg=self.colors['primary']
        )
        
        self.language_label = tk.Label(
            self.language_label_frame,
            text="Language",
            font=('Segoe UI', 12, 'bold'),
            bg=self.colors['bg_card'],
            fg=self.colors['text_primary']
        )
        
        self.language_var = tk.StringVar(value="en-US")
        self.language_combo = ttk.Combobox(
            self.language_section,
            textvariable=self.language_var,
            state="readonly",
            width=38,
            font=('Segoe UI', 11)
        )
        self.language_combo.bind("<<ComboboxSelected>>", self._on_language_change)
    
    def _create_control_buttons_section(self) -> None:
        """
        Create control buttons section.
        
        Single Responsibility: Control button widget creation only.
        """
        self.control_section = tk.Frame(
            self.main_frame,
            bg=self.colors['bg_card'],
            pady=20
        )
        
        self.button_container = tk.Frame(
            self.control_section,
            bg=self.colors['bg_card']
        )
        
        self.start_button = ttk.Button(
            self.button_container,
            text="▶  Start Recording",
            command=self._on_start_clicked,
            style="Primary.TButton"
        )
        
        self.stop_button = ttk.Button(
            self.button_container,
            text="⏹  Stop Recording",
            command=self._on_stop_clicked,
            state="disabled",
            style="Danger.TButton"
        )
        
        self.clear_button = ttk.Button(
            self.button_container,
            text="🗑️  Clear Text",
            command=self._on_clear_clicked,
            style="Secondary.TButton"
        )
    
    def _create_status_section(self) -> None:
        """
        Create status indicator section.
        
        Single Responsibility: Status widget creation only.
        """
        self.status_section = tk.Frame(
            self.main_frame,
            bg=self.colors['bg_card'],
            pady=15
        )
        
        self.status_container = tk.Frame(
            self.status_section,
            bg=self.colors['bg_card']
        )
        
        self.status_indicator = tk.Label(
            self.status_container,
            text="●",
            font=('Segoe UI', 20, 'bold'),
            bg=self.colors['bg_card'],
            fg=self.colors['success']
        )
        
        self.status_label = tk.Label(
            self.status_container,
            text="Ready to Record",
            font=('Segoe UI', 12, 'bold'),
            bg=self.colors['bg_card'],
            fg=self.colors['text_primary']
        )
    
    def _create_text_area_section(self) -> None:
        """
        Create text area section.
        
        Single Responsibility: Text area widget creation only.
        """
        self.text_section = tk.Frame(
            self.main_frame,
            bg=self.colors['bg_card'],
            pady=10
        )
        
        self.text_header = tk.Frame(
            self.text_section,
            bg=self.colors['bg_card']
        )
        
        self.text_icon = tk.Label(
            self.text_header,
            text="📝",
            font=('Segoe UI', 16),
            bg=self.colors['bg_card'],
            fg=self.colors['primary']
        )
        
        self.text_label = tk.Label(
            self.text_header,
            text="Transcribed Text",
            font=('Segoe UI', 12, 'bold'),
            bg=self.colors['bg_card'],
            fg=self.colors['text_primary']
        )
        
        self.text_area_frame = tk.Frame(
            self.text_section,
            bg=self.colors['border'],
            padx=3,
            pady=3,
            relief=tk.FLAT
        )
        
        self.text_area = scrolledtext.ScrolledText(
            self.text_area_frame,
            wrap=tk.WORD,
            font=('Segoe UI', 13),
            height=16,
            width=85,
            state="normal",
            bg=self.colors['bg_card'],
            fg=self.colors['text_primary'],
            relief=tk.FLAT,
            padx=20,
            pady=20,
            borderwidth=0,
            highlightthickness=0,
            insertbackground=self.colors['primary']
        )
    
    def _create_footer_widgets(self) -> None:
        """
        Create footer section widgets.
        
        Single Responsibility: Footer widget creation only.
        """
        self.footer_frame = tk.Frame(
            self.root,
            bg=self.colors['bg_gradient_start'],
            pady=20
        )
        
        self.instructions_label = tk.Label(
            self.footer_frame,
            text="✨ Tip: Speak clearly and naturally. The AI will transcribe your speech in real-time across multiple languages.",
            font=('Segoe UI', 10),
            bg=self.colors['bg_gradient_start'],
            fg='#cbd5e1',
            wraplength=850
        )
    
    def _layout_widgets(self) -> None:
        """
        Layout all widgets in the window.
        
        Single Responsibility: Widget layout only.
        
        This method organizes widgets into a hierarchical layout:
        - Header at top
        - Main content in middle
        - Footer at bottom
        """
        self._layout_header()
        self._layout_main_content()
        self._layout_footer()
    
    def _layout_header(self) -> None:
        """
        Layout header widgets.
        
        Single Responsibility: Header layout only.
        """
        self.header_frame.pack(fill=tk.X)
        self.title_container.pack()
        self.title_label.pack()
        self.subtitle_label.pack(pady=(8, 0))
    
    def _layout_main_content(self) -> None:
        """
        Layout main content widgets.
        
        Single Responsibility: Main content layout only.
        """
        self.shadow_frame.pack(fill=tk.BOTH, expand=True, padx=25, pady=(0, 20))
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Language section
        self.language_section.pack(fill=tk.X, pady=(0, 20))
        self.language_label_frame.pack(side=tk.LEFT, padx=(0, 15))
        self.language_icon.pack(side=tk.LEFT, padx=(0, 5))
        self.language_label.pack(side=tk.LEFT)
        self.language_combo.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=5)
        
        # Control buttons
        self.control_section.pack(fill=tk.X, pady=(0, 20))
        self.button_container.pack()
        self.start_button.pack(side=tk.LEFT, padx=(0, 12))
        self.stop_button.pack(side=tk.LEFT, padx=(0, 12))
        self.clear_button.pack(side=tk.LEFT)
        
        # Status indicator
        self.status_section.pack(fill=tk.X, pady=(0, 20))
        self.status_container.pack()
        self.status_indicator.pack(side=tk.LEFT, padx=(0, 10))
        self.status_label.pack(side=tk.LEFT)
        
        # Text area
        self.text_section.pack(fill=tk.BOTH, expand=True)
        self.text_header.pack(anchor=tk.W, pady=(0, 12))
        self.text_icon.pack(side=tk.LEFT, padx=(0, 8))
        self.text_label.pack(side=tk.LEFT)
        self.text_area_frame.pack(fill=tk.BOTH, expand=True)
        self.text_area.pack(fill=tk.BOTH, expand=True)
    
    def _layout_footer(self) -> None:
        """
        Layout footer widgets.
        
        Single Responsibility: Footer layout only.
        """
        self.footer_frame.pack(fill=tk.X)
        self.instructions_label.pack()
    
    def set_languages(self, languages: List[Tuple[str, str]]) -> None:
        """
        Set available languages in the language dropdown.
        
        Single Responsibility: Language dropdown population only.
        
        Args:
            languages: List of (language_code, display_name) tuples.
                     Example: [("en-US", "English"), ("hi-IN", "Hindi (हिंदी)")]
        """
        # Extract display names for combobox
        display_names = [name for _, name in languages]
        self.language_combo['values'] = display_names
        
        # Create mapping for reverse lookup (display_name -> language_code)
        self._language_map = {name: code for code, name in languages}
        
        # Set default selection to first language
        if languages:
            default_code, default_name = languages[0]
            self.language_var.set(default_name)
    
    def set_start_callback(self, callback: Callable) -> None:
        """
        Set callback function for start button click.
        
        Single Responsibility: Callback registration only.
        
        Args:
            callback: Function to call when start button is clicked.
        """
        self.on_start_callback = callback
    
    def set_stop_callback(self, callback: Callable) -> None:
        """
        Set callback function for stop button click.
        
        Single Responsibility: Callback registration only.
        
        Args:
            callback: Function to call when stop button is clicked.
        """
        self.on_stop_callback = callback
    
    def set_language_change_callback(self, callback: Callable[[str], None]) -> None:
        """
        Set callback function for language selection change.
        
        Single Responsibility: Callback registration only.
        
        Args:
            callback: Function to call when language is changed.
                    Receives language_code as argument.
        """
        self.on_language_change_callback = callback
    
    def _on_start_clicked(self) -> None:
        """
        Handle start button click event.
        
        Single Responsibility: Event handling only.
        
        Delegates to registered callback if available.
        """
        if self.on_start_callback:
            self.on_start_callback()
    
    def _on_stop_clicked(self) -> None:
        """
        Handle stop button click event.
        
        Single Responsibility: Event handling only.
        
        Delegates to registered callback if available.
        """
        if self.on_stop_callback:
            self.on_stop_callback()
    
    def _on_clear_clicked(self) -> None:
        """
        Handle clear button click event.
        
        Single Responsibility: Text area clearing only.
        
        Clears all text from the text area widget.
        """
        self.text_area.delete(1.0, tk.END)
    
    def _on_language_change(self, event=None) -> None:
        """
        Handle language selection change event.
        
        Single Responsibility: Language change event handling only.
        
        Args:
            event: Tkinter event object (optional, not used).
        """
        if self.on_language_change_callback:
            selected_name = self.language_var.get()
            language_code = self._language_map.get(selected_name, "en-US")
            self.on_language_change_callback(language_code)
    
    def get_selected_language_code(self) -> str:
        """
        Get currently selected language code.
        
        Single Responsibility: Language code retrieval only.
        
        Returns:
            Currently selected language code (e.g., "en-US").
            Returns "en-US" as default if selection is invalid.
        """
        selected_name = self.language_var.get()
        return self._language_map.get(selected_name, "en-US")
    
    def set_recording_state(self, is_recording: bool) -> None:
        """
        Update UI state based on recording status.
        
        Single Responsibility: Recording state UI update only.
        
        This method updates:
        - Button states (enabled/disabled)
        - Status indicator color and text
        - Language selector availability
        
        Args:
            is_recording: True if recording is active, False otherwise.
        """
        self.is_recording = is_recording
        
        if is_recording:
            self._set_recording_ui_state()
        else:
            self._set_ready_ui_state()
    
    def _set_recording_ui_state(self) -> None:
        """
        Set UI state for active recording.
        
        Single Responsibility: Recording state UI configuration only.
        """
        self.start_button.config(state="disabled")
        self.stop_button.config(state="normal")
        self.status_indicator.config(fg=self.colors['danger'], text="●")
        self.status_label.config(
            text="Recording...",
            fg=self.colors['danger'],
            font=('Segoe UI', 12, 'bold')
        )
        self.language_combo.config(state="disabled")
    
    def _set_ready_ui_state(self) -> None:
        """
        Set UI state for ready (not recording).
        
        Single Responsibility: Ready state UI configuration only.
        """
        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")
        self.status_indicator.config(fg=self.colors['success'], text="●")
        self.status_label.config(
            text="Ready to Record",
            fg=self.colors['text_primary'],
            font=('Segoe UI', 12, 'bold')
        )
        self.language_combo.config(state="readonly")
    
    def append_text(self, text: str) -> None:
        """
        Append text to the text area.
        
        Single Responsibility: Text area content update only.
        
        Args:
            text: Text string to append to the text area.
                 A space is automatically added after the text.
        """
        self.text_area.insert(tk.END, text + " ")
        self.text_area.see(tk.END)  # Scroll to bottom
        self.root.update_idletasks()  # Force UI update
    
    def update_status(self, status_text: str, status_color: Optional[str] = None) -> None:
        """
        Update status label with custom text and color.
        
        Single Responsibility: Status display update only.
        
        Args:
            status_text: Text to display in status label.
            status_color: Optional color code for status indicator and text.
                        If None, only text is updated.
        """
        if status_color:
            self.status_indicator.config(fg=status_color, text="●")
            self.status_label.config(
                text=status_text,
                fg=status_color,
                font=('Segoe UI', 12, 'bold')
            )
        else:
            self.status_label.config(text=status_text, font=('Segoe UI', 12, 'bold'))
    
    def show_error(self, message: str) -> None:
        """
        Show error message dialog to user.
        
        Single Responsibility: Error message display only.
        
        Args:
            message: Error message to display in the dialog.
        """
        messagebox.showerror("Error", message)
    
    def show_info(self, message: str) -> None:
        """
        Show information message dialog to user.
        
        Single Responsibility: Info message display only.
        
        Args:
            message: Information message to display in the dialog.
        """
        messagebox.showinfo("Info", message)
