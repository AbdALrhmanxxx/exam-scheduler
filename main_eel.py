"""نظام إدارة القاعات وجدولة المناوبات - الواجهة الحديثة.

Main entry point for the Eel-based modern web UI application.
This replaces the PySide6 UI with a stunning web interface.
"""
import eel
import os
import sys

# Get the directory where this script is located
if getattr(sys, 'frozen', False):
    # Running as compiled .exe (PyInstaller)
    # Bundled files are extracted to sys._MEIPASS (not next to the exe)
    SCRIPT_DIR = sys._MEIPASS
else:
    # Running as script
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# Add script directory to path
sys.path.insert(0, SCRIPT_DIR)

# Import backend API to register Eel-exposed functions
import backend_api


def start_app():
    """Initialize and start the Eel application."""
    # Initialize Eel with the web folder
    web_folder = os.path.join(SCRIPT_DIR, 'web')
    eel.init(web_folder)
    
    # Application settings
    app_options = {
        'mode': 'chrome',  # Use Chrome/Chromium
        'host': 'localhost',
        'port': 8080,
        'size': (1400, 900),
        'position': (100, 50),
    }
    
    # Try Chrome first, fallback to Edge, then default browser
    try:
        eel.start('index.html', **app_options)
    except EnvironmentError:
        # Chrome not found, try Edge
        try:
            app_options['mode'] = 'edge'
            eel.start('index.html', **app_options)
        except EnvironmentError:
            # Edge not found, use default browser
            app_options['mode'] = None
            eel.start('index.html', **app_options)


if __name__ == '__main__':
    print("🚀 Starting Employee Scheduler...")
    print("📂 Web folder:", os.path.join(SCRIPT_DIR, 'web'))
    start_app()
