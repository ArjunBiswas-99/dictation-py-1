"""
Main Entry Point for Voice to Text Dictation Application.

This module serves as the application entry point and handles initialization
and error handling at the top level.

Single Responsibility: Application bootstrap and error handling only.
"""
import tkinter as tk
import sys
import os
from typing import NoReturn


def _setup_environment() -> None:
    """
    Configure the Python environment for the application.
    
    Single Responsibility: Environment configuration only.
    
    Raises:
        SystemExit: If environment setup fails critically.
    """
    # Add project root to Python path to enable absolute imports
    project_root = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, project_root)


def _handle_application_error(error: Exception) -> NoReturn:
    """
    Handle fatal application errors and exit gracefully.
    
    Single Responsibility: Error reporting and cleanup only.
    
    Args:
        error: The exception that caused the fatal error.
        
    Returns:
        NoReturn: This function always exits the application.
    """
    print(f"Fatal error: {error}")
    import traceback
    traceback.print_exc()
    sys.exit(1)


def main() -> None:
    """
    Main entry point for the Voice to Text Dictation Application.
    
    Single Responsibility: Application initialization and main loop execution.
    
    This function:
    1. Sets up the environment
    2. Creates the Tkinter root window
    3. Initializes the application
    4. Starts the main event loop
    5. Handles interruptions and errors
    
    Raises:
        SystemExit: On fatal errors or user interruption.
    """
    try:
        # Configure environment before importing application modules
        _setup_environment()
        
        # Import after environment setup to ensure correct path resolution
        from src.app import DictationApp
        
        # Create root window
        root = tk.Tk()
        
        # Initialize and run application
        app = DictationApp(root)
        app.run()
        
    except KeyboardInterrupt:
        # User requested interruption (Ctrl+C)
        print("\nApplication interrupted by user.")
        sys.exit(0)
    except Exception as e:
        # Fatal error - cannot continue
        _handle_application_error(e)


if __name__ == "__main__":
    main()
