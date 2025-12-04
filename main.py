"""
Main entry point for the Voice to Text Dictation Application.
"""
import tkinter as tk
import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from src.app import DictationApp


def main():
    """Main function to start the application."""
    try:
        root = tk.Tk()
        app = DictationApp(root)
        app.run()
    except KeyboardInterrupt:
        print("\nApplication interrupted by user.")
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

