@echo off
chcp 65001 > nul
echo ====================================
echo stating the Hall Management System
echo ====================================
echo.

REM checking and activating virtual environment
if exist ".venv\Scripts\activate.bat" (
    echo running the virtual environment...
    call .venv\Scripts\activate.bat
) else (
    echo warning: virtual environment not found
    echo using system-installed Python
)

echo starting the program ...
python main_eel.py

if errorlevel 1 (
    echo.
    echo An error occurred while running the program.
    pause
)
