"""Build script for creating a single .exe file using PyInstaller."""
import subprocess
import sys
import os


def ensure_icon(script_dir):
    """Convert app-icon.png to app-icon.ico if needed."""
    png_path = os.path.join(script_dir, 'app-icon.png')
    ico_path = os.path.join(script_dir, 'app-icon.ico')
    if os.path.exists(png_path):
        try:
            from PIL import Image
            img = Image.open(png_path).convert('RGBA')
            img.save(ico_path, format='ICO',
                     sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
            print(f"✅ Icon converted: {ico_path}")
        except Exception as e:
            print(f"⚠️  Could not convert icon: {e}")
            ico_path = None
    else:
        ico_path = None
    return ico_path


def build():
    """Build the Eel application as a single executable."""

    # Get the directory of this script
    script_dir = os.path.dirname(os.path.abspath(__file__))

    # Convert PNG icon to ICO
    ico_path = ensure_icon(script_dir)

    # PyInstaller command
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--name=EmployeeScheduler',
        '--onefile',
        '--windowed',
        '--noconfirm',
        '--clean',
        # Icon
        *(['--icon=' + ico_path] if ico_path else []),

        # Add Eel web folder and app modules
        f'--add-data=web{os.pathsep}web',
        f'--add-data=app{os.pathsep}app',

        # Hidden imports for Eel
        '--hidden-import=eel',
        '--hidden-import=bottle',
        '--hidden-import=bottle_websocket',
        '--hidden-import=gevent',
        '--hidden-import=gevent.socket',
        '--hidden-import=gevent.monkey',
        '--hidden-import=geventwebsocket',
        '--hidden-import=geventwebsocket.handler',
        '--hidden-import=geventwebsocket.websocket',

        # Hidden imports for tkinter (file dialogs)
        '--hidden-import=tkinter',
        '--hidden-import=tkinter.filedialog',

        # Hidden imports for pandas/openpyxl
        '--hidden-import=pandas',
        '--hidden-import=openpyxl',
        '--hidden-import=openpyxl.cell._writer',
        '--hidden-import=openpyxl.styles',

        # Hidden import for backend
        '--hidden-import=backend_api',

        # Collect all submodules
        '--collect-all=eel',
        '--collect-all=bottle',
        '--collect-all=bottle_websocket',
        '--collect-all=gevent',
        '--collect-all=geventwebsocket',

        # Main entry point
        'main_eel.py'
    ]
    
    print("🔨 Building Employee Scheduler...")
    print(f"📂 Working directory: {script_dir}")
    print(f"📝 Command: {' '.join(cmd)}")
    print()
    
    # Run PyInstaller
    result = subprocess.run(cmd, cwd=script_dir)
    
    if result.returncode == 0:
        print()
        print("=" * 50)
        print("✅ Build successful!")
        print(f"📦 Output: {os.path.join(script_dir, 'dist', 'EmployeeScheduler.exe')}")
        print("=" * 50)
    else:
        print()
        print("=" * 50)
        print("❌ Build failed!")
        print("=" * 50)
        sys.exit(1)

if __name__ == '__main__':
    build()
