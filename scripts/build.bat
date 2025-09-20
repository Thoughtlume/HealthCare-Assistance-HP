@echo off
REM Thought Lume AI Transcription Application Build Script
REM This script builds the application into a standalone executable

echo ===============================================
echo Thought Lume AI Transcription Application
echo Build Script for Windows
echo ===============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)

echo Python found. Checking dependencies...
echo.

REM Install/upgrade required packages
echo Installing required packages...
pip install --upgrade PyQt6 transformers faster-whisper torch bitsandbytes accelerate pycaw PyAudioWPatch pyinstaller

if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo Dependencies installed successfully.
echo.

REM Run the build script
echo Starting build process...
python build.py --mode onefile

if errorlevel 1 (
    echo ERROR: Build failed
    pause
    exit /b 1
)

echo.
echo ===============================================
echo Build completed successfully!
echo.
echo Your executable is located in the dist/ folder
echo File: dist\ThoughtLume.exe
echo.
echo The application will download AI models on first run
echo Estimated download size: ~6-7 GB
echo ===============================================
echo.

pause