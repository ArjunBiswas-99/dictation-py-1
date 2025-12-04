# Voice to Text Dictation Application

A professional Windows GUI application built with Python that converts speech to text in real-time, supporting multiple languages including English, Hindi, Bengali, and other Indian languages. The application follows SOLID principles and features a modern, intuitive user interface.

## 🎯 Features

- **Multi-language Support**: Supports 12+ languages including:
  - English
  - Hindi (हिंदी)
  - Bengali (বাংলা)
  - Tamil (தமிழ்)
  - Telugu (తెలుగు)
  - Marathi (मराठी)
  - Gujarati (ગુજરાતી)
  - Kannada (ಕನ್ನಡ)
  - Malayalam (മലയാളം)
  - Punjabi (ਪੰਜਾਬੀ)
  - Urdu (اردو)
  - Oriya (ଓଡ଼ିଆ)

- **Real-time Transcription**: Continuous voice recognition with live text output
- **Modern UI**: Professional, polished interface with dark theme and vibrant colors
- **SOLID Principles**: Well-structured code following software engineering best practices
- **Error Handling**: Comprehensive error handling with user-friendly messages
- **Thread-safe**: Non-blocking GUI with background recording thread

## 📋 Requirements

- **Python**: 3.7 or higher
- **Operating System**: Windows 10/11
- **Hardware**: Microphone
- **Internet**: Required for Google Speech Recognition API

## 🚀 Installation

### Step 1: Clone or Download the Project

Navigate to the project directory:
```bash
cd dictation-py-1
```

### Step 2: Install Python Dependencies

Install required packages using pip:
```bash
pip install -r requirements.txt
```

### Step 3: Install PyAudio (Windows)

PyAudio can be tricky on Windows. Use one of these methods:

**Option A: Using pip (if available)**
```bash
pip install pyaudio
```

**Option B: Using conda (Recommended)**
```bash
conda install pyaudio
```

**Option C: Download Pre-built Wheel**
1. Visit [Unofficial Windows Binaries for Python](https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio)
2. Download the wheel file matching your Python version (e.g., `PyAudio-0.2.14-cp39-cp39-win_amd64.whl`)
3. Install using:
```bash
pip install PyAudio-0.2.14-cp39-cp39-win_amd64.whl
```

### Step 4: Verify Installation

Check if all dependencies are installed:
```bash
python -c "import speech_recognition; import pyaudio; print('All dependencies installed successfully!')"
```

## 🎮 Usage

### Starting the Application

Run the application from the project root directory:
```bash
python main.py
```

### Using the Application

<img width="901" height="731" alt="image" src="https://github.com/user-attachments/assets/f412d770-4893-43db-8b20-e5d0296a99fd" />


1. **Select Language**: Choose your preferred language from the dropdown menu at the top
2. **Start Recording**: Click the "▶ Start Recording" button
3. **Speak**: Speak clearly into your microphone. The application will:
   - Show "Listening..." status while waiting for speech
   - Show "Processing..." status while recognizing speech
   - Display transcribed text in the text area in real-time
4. **Stop Recording**: Click the "⏹ Stop Recording" button when finished
5. **Clear Text**: Use the "🗑️ Clear Text" button to clear the transcribed text

### Tips for Best Results

- **Speak Clearly**: Enunciate your words clearly
- **Reduce Background Noise**: Use the application in a quiet environment
- **Check Microphone**: Ensure your microphone is working and not muted
- **Internet Connection**: Keep a stable internet connection for recognition
- **Microphone Position**: Position the microphone appropriately for optimal audio capture

## 📁 Project Structure

```
dictation-py-1/
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
├── README.md              # This file
└── src/
    ├── __init__.py
    ├── app.py                 # Main application coordinator
    ├── gui.py                 # GUI components and layout
    ├── audio_recorder.py      # Audio recording functionality
    ├── speech_recognizer.py   # Speech recognition interface and implementation
    └── language_manager.py    # Language management and codes
```

## 🏗️ Architecture & Module Documentation

### Module Overview

The application follows SOLID principles with clear separation of concerns:

#### 1. `main.py` - Application Entry Point
**Responsibility**: Application bootstrap and error handling

**What it does**:
- Sets up the Python environment
- Creates the Tkinter root window
- Initializes the application
- Handles fatal errors and user interruptions

**Key Functions**:
- `main()`: Main entry point that initializes and runs the application
- `_setup_environment()`: Configures Python path for imports
- `_handle_application_error()`: Handles fatal errors gracefully

---

#### 2. `src/app.py` - Application Coordinator
**Responsibility**: Application orchestration and component coordination

**What it does**:
- Coordinates between GUI, audio recorder, and speech recognizer
- Manages application state (recording, language selection)
- Handles recording lifecycle (start, stop, loop)
- Processes audio and updates GUI with recognized text

**Key Classes**:
- `DictationApp`: Main application coordinator class

**Key Methods**:
- `start_recording()`: Starts the recording process in a background thread
- `stop_recording_ui()`: Stops recording when user clicks stop button
- `_recording_loop()`: Main loop that continuously records and recognizes speech
- `_process_recording_cycle()`: Processes a single recording cycle
- `_process_audio()`: Handles audio processing and recognition
- `on_language_change()`: Handles language selection changes

**Dependencies**:
- Depends on `ISpeechRecognizer` interface (Dependency Inversion)
- Uses `AudioRecorder` for microphone access
- Uses `DictationGUI` for user interface
- Uses `LanguageManager` for language information

---

#### 3. `src/gui.py` - User Interface
**Responsibility**: GUI presentation and user interaction handling

**What it does**:
- Creates and manages all UI widgets (buttons, labels, text area, dropdowns)
- Handles user interactions (button clicks, language selection)
- Updates UI state based on application state
- Displays messages and status updates to the user

**Key Classes**:
- `DictationGUI`: Main GUI class managing all UI components

**Key Methods**:
- `_create_widgets()`: Creates all UI widgets
- `_layout_widgets()`: Organizes widgets in the window
- `set_recording_state()`: Updates UI based on recording status
- `append_text()`: Adds recognized text to the text area
- `update_status()`: Updates status indicator with custom messages
- `show_error()` / `show_info()`: Display message dialogs

**UI Components**:
- Header: Title and subtitle
- Language Selector: Dropdown for language selection
- Control Buttons: Start, Stop, Clear
- Status Indicator: Visual status with colored dot
- Text Area: Scrollable area for transcribed text
- Footer: Helpful tips and instructions

---

#### 4. `src/audio_recorder.py` - Audio Recording
**Responsibility**: Audio recording and microphone management

**What it does**:
- Checks microphone availability
- Records audio from the microphone
- Handles microphone-related errors
- Tests microphone functionality

**Key Classes**:
- `AudioRecorder`: Handles all microphone and audio operations

**Key Methods**:
- `record_audio()`: Records audio from microphone with error handling
- `is_microphone_available()`: Checks if microphones are detected
- `test_microphone()`: Performs comprehensive microphone test
- `_validate_microphone_availability()`: Validates microphone access
- `_create_microphone_for_recording()`: Creates microphone instance
- `_perform_recording()`: Executes the actual recording process

**Error Handling**:
- Handles microphone initialization errors
- Provides detailed error messages with troubleshooting steps
- Handles PyAudio stream errors gracefully

---

#### 5. `src/speech_recognizer.py` - Speech Recognition
**Responsibility**: Speech recognition service integration

**What it does**:
- Defines interface for speech recognition (Dependency Inversion)
- Implements Google Speech Recognition API integration
- Converts audio data to text
- Handles recognition errors

**Key Classes**:
- `ISpeechRecognizer`: Abstract interface for speech recognition
- `GoogleSpeechRecognizer`: Google Speech Recognition implementation

**Key Methods**:
- `recognize()`: Recognizes speech from audio data
- `is_available()`: Checks if recognition service is available
- `adjust_for_ambient_noise()`: Calibrates for environment noise

**Interface Design**:
- `ISpeechRecognizer` follows Interface Segregation Principle
- Small, focused interface with only essential methods
- Allows easy substitution of recognition engines

---

#### 6. `src/language_manager.py` - Language Management
**Responsibility**: Language codes and display names management

**What it does**:
- Manages supported language codes
- Maps language codes to display names
- Provides language lookup functionality

**Key Classes**:
- `Language`: Enumeration of supported languages
- `LanguageManager`: Static class for language operations

**Key Methods**:
- `get_all_languages()`: Returns all supported languages
- `get_language_name()`: Gets display name for a language code
- `is_supported()`: Checks if a language code is supported

**Extensibility**:
- New languages can be added by extending `Language` enum and `LANGUAGE_NAMES` dictionary
- Follows Open/Closed Principle - open for extension, closed for modification

---

## 🎨 SOLID Principles Implementation

### Responsibility Principle (SRP)
- **LanguageManager**: Manages language codes and names only
- **AudioRecorder**: Handles audio recording only
- **SpeechRecognizer**: Handles speech recognition only
- **DictationGUI**: Handles GUI presentation only
- **DictationApp**: Coordinates application flow only

### Open/Closed Principle (OCP)
- Languages can be added without modifying existing code
- New recognizers can be added by implementing `ISpeechRecognizer`
- UI components can be extended without modifying core classes

### Liskov Substitution Principle (LSP)
- Any `ISpeechRecognizer` implementation can be substituted
- All implementations follow the interface contract

### Interface Segregation Principle (ISP)
- `ISpeechRecognizer` is a small, focused interface
- No unnecessary dependencies or methods

### Dependency Inversion Principle (DIP)
- `DictationApp` depends on `ISpeechRecognizer` abstraction
- High-level modules depend on abstractions, not concrete implementations

## 🔧 Troubleshooting

### Microphone Not Detected
**Symptoms**: Error message "No microphone found"

**Solutions**:
1. Check Windows Settings > Privacy > Microphone - ensure access is enabled
2. Verify microphone is connected and enabled in Windows Sound Settings
3. Check Device Manager for microphone driver issues
4. Restart the application

### Microphone Initialization Failed
**Symptoms**: Error message "Microphone initialization failed"

**Solutions**:
1. **Close other applications** using the microphone:
   - Skype, Teams, Zoom, Discord, etc.
   - Windows Voice Recorder
   - Any other audio recording software

2. **Check microphone permissions**:
   - Windows Settings > Privacy > Microphone
   - Ensure "Allow apps to access your microphone" is ON
   - Ensure "Allow desktop apps to access your microphone" is ON

3. **Verify microphone in Sound Settings**:
   - Right-click speaker icon > Sound Settings
   - Go to Input section
   - Test your microphone
   - Ensure correct microphone is selected

4. **Restart the application** after closing other apps

### No Speech Recognition
**Symptoms**: Status shows "Listening..." but no text appears

**Solutions**:
1. **Check internet connection** - Google Speech Recognition requires internet
2. **Speak louder and clearer** - Ensure microphone picks up your voice
3. **Check microphone levels** in Windows Sound Settings
4. **Reduce background noise** - Use in a quiet environment
5. **Check console output** for error messages

### PyAudio Installation Issues
**Symptoms**: Import error for pyaudio

**Solutions**:
1. **Use conda** (recommended):
   ```bash
   conda install pyaudio
   ```

2. **Download pre-built wheel**:
   - Visit: https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
   - Download matching version for your Python
   - Install: `pip install PyAudio-*.whl`

3. **Install Visual C++ Build Tools** (if building from source):
   - Required for compiling PyAudio on Windows

### Recognition Errors
**Symptoms**: "Recognition error" messages

**Solutions**:
1. **Check internet connection** - Required for Google Speech Recognition
2. **Verify language selection** matches the language you're speaking
3. **Speak more clearly** and reduce background noise
4. **Check microphone quality** - Use a good quality microphone
5. **Try different language** to test if issue is language-specific

## 🧪 Testing

### Manual Testing Checklist

1. **Microphone Test**:
   - [ ] Application detects microphone on startup
   - [ ] Microphone test passes
   - [ ] Can record audio successfully

2. **Language Selection**:
   - [ ] All languages appear in dropdown
   - [ ] Language change updates correctly
   - [ ] Recognition works for different languages

3. **Recording Functionality**:
   - [ ] Start button enables recording
   - [ ] Stop button stops recording
   - [ ] Status updates correctly during recording
   - [ ] Text appears in text area when speaking

4. **Error Handling**:
   - [ ] Error messages display correctly
   - [ ] Application handles microphone errors gracefully
   - [ ] Application handles network errors gracefully

## 📝 Code Quality

### Documentation
- Comprehensive docstrings for all classes and methods
- Type hints throughout the codebase
- Clear parameter and return value documentation
- Inline comments explaining complex logic

### Code Organization
- Clear module separation following SRP
- Consistent naming conventions
- Proper error handling at each level
- Configuration constants extracted to class level

### Best Practices
- Thread-safe GUI updates using `root.after()`
- Proper resource cleanup
- Graceful error handling
- User-friendly error messages

## 🔄 Future Enhancements

Potential improvements for future versions:

1. **Offline Recognition**: Support for offline speech recognition engines
2. **Export Functionality**: Save transcribed text to file
3. **Audio Playback**: Playback recorded audio
4. **Custom Hotkeys**: Keyboard shortcuts for start/stop
5. **Audio Visualization**: Visual feedback during recording
6. **Multiple Microphone Support**: Select specific microphone device
7. **Language Auto-detection**: Automatically detect spoken language
8. **Punctuation Control**: Add punctuation marks automatically
9. **Text Editing**: Edit transcribed text before finalizing
10. **Cloud Sync**: Sync transcriptions across devices

## 📄 License

This project is provided as-is for educational and personal use.

## 🤝 Contributing

This is a demonstration project following SOLID principles. Feel free to:
- Use it as a learning resource
- Extend it with new features
- Improve the code following SOLID principles
- Report issues or suggest improvements

## 📞 Support

For issues or questions:
1. Check the Troubleshooting section above
2. Review console output for error messages
3. Verify all dependencies are installed correctly
4. Ensure microphone permissions are granted

## 🎓 Learning Resources

This project demonstrates:
- **SOLID Principles** in practice
- **GUI Development** with tkinter
- **Threading** for non-blocking operations
- **API Integration** with Google Speech Recognition
- **Error Handling** best practices
- **Code Documentation** standards

---

**Built with ❤️ following SOLID Principles**
