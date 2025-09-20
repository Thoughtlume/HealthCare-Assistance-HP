@echo off
REM Thought Lume AI Transcription Application with Gemma-3-270M
REM Optimized for 8GB VRAM + 16GB RAM

echo ===============================================
echo Thought Lume AI Transcription Application
echo With Gemma-3-270M Model (HF Authenticated)
echo Optimized for 8GB VRAM + 16GB RAM
echo ===============================================
echo.

REM Change to application directory
cd /d "%~dp0"

REM Set environment variables for optimization
set HF_HUB_DISABLE_SYMLINKS_WARNING=1
set PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:512
set CUDA_VISIBLE_DEVICES=0
echo ✓ Environment variables set for memory optimization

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
echo Setting up HuggingFace authentication...
"om\Scripts\python.exe" scripts\setup_hf_auth.py

if errorlevel 1 (
    echo WARNING: HuggingFace authentication setup had issues, but continuing...
)

echo.
echo Testing application dependencies...
"om\Scripts\python.exe" scripts\test_fixes.py

if errorlevel 1 (
    echo ERROR: Application test failed. Please check the error messages above.
    pause
    exit /b 1
)

echo.
echo ===============================================
echo Starting Thought Lume with Gemma-3-270M...
echo.
echo Memory Configuration:
echo - Target: 8GB VRAM + 16GB RAM
echo - Whisper Turbo: ~6GB VRAM
echo - Gemma-3-270M (4-bit): ~250MB VRAM
echo - Total Expected: ~6.25GB VRAM
echo.
echo First run will download models:
echo - Whisper Turbo: ~1.6GB
echo - Gemma-3-270M: ~270MB
echo - Total Download: ~1.9GB
echo ===============================================
echo.

"om\Scripts\python.exe" main_app.py

if errorlevel 1 (
    echo.
    echo Application encountered an error. Check the messages above.
    echo.
    echo Common solutions:
    echo 1. Ensure HuggingFace token has access to Gemma models
    echo 2. Check GPU memory with nvidia-smi
    echo 3. Ensure Windows Developer Mode is enabled for symlinks
    echo 4. Verify internet connection for model downloads
    pause
)

echo.
echo Application closed. Memory cleaned up.
pause