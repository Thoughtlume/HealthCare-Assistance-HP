@echo off
REM Thought Lume AI Transcription Application Launcher (Fixed Version)
REM This script fixes all Python 3.13 compatibility issues

echo ===============================================
echo Thought Lume AI Transcription Application
echo Fixed Version for Python 3.13
echo ===============================================
echo.

REM Change to application directory
cd /d "%~dp0"

REM Set environment variable to disable symlinks warning
set HF_HUB_DISABLE_SYMLINKS_WARNING=1
echo ✓ Disabled HuggingFace symlinks warning

REM Check if virtual environment exists
if not exist "om\Scripts\python.exe" (
    echo ERROR: Virtual environment not found at 'om\Scripts\python.exe'
    echo Please ensure the virtual environment is set up correctly
    pause
    exit /b 1
)

echo Using Python from virtual environment...
"om\Scripts\python.exe" --version

echo.
echo Setting up environment fixes...

REM Run developer mode helper
"om\Scripts\python.exe" enable_developer_mode.py

echo.
echo Testing application dependencies...
"om\Scripts\python.exe" test_fixes.py

if errorlevel 1 (
    echo.
    echo ERROR: Application test failed. Please check the error messages above.
    pause
    exit /b 1
)

echo.
echo ===============================================
echo Starting Thought Lume Application...
echo.
echo NOTE: This version uses:
echo - Microsoft Phi-3.5-mini-instruct for summarization (3.8B params)
echo - Whisper Turbo for transcription (~6GB VRAM)
echo - Fixed all Python 3.13 compatibility issues
echo.
echo First run will download AI models:
echo - Whisper Turbo: ~1.6GB
echo - Phi-3.5-mini: ~7GB
echo ===============================================
echo.

"om\Scripts\python.exe" main.py

if errorlevel 1 (
    echo.
    echo Application encountered an error. Check the messages above.
    echo If you see symlinks errors, please enable Windows Developer Mode.
    pause
)

echo.
echo Application closed.
pause