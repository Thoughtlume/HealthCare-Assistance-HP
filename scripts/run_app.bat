@echo off
REM Thought Lume AI Transcription Application Launcher
REM This script ensures the application runs in the correct virtual environment

echo ===============================================
echo Thought Lume AI Transcription Application
echo Starting with Python 3.13 virtual environment
echo ===============================================
echo.

REM Change to application directory
cd /d "%~dp0"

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
echo Testing application dependencies...
"om\Scripts\python.exe" test_fixes.py

if errorlevel 1 (
    echo.
    echo ERROR: Application test failed. Please check the error messages above.
    pause
    exit /b 1
)

echo.
echo Starting Thought Lume Application...
echo Note: First run will download AI models (~7GB)
echo.

"om\Scripts\python.exe" main.py

if errorlevel 1 (
    echo.
    echo Application encountered an error. Check the messages above.
    pause
)

echo.
echo Application closed.
pause