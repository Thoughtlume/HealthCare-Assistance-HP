#!/usr/bin/env python3
"""
Build script for Thought Lume AI Transcription Application
Handles model downloading and PyInstaller packaging
"""

import os
import sys
import shutil
import subprocess
import logging
from pathlib import Path
import argparse

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def check_dependencies():
    """Check if all required dependencies are installed"""
    required_packages = [
        'PyQt6',
        'transformers',
        'faster-whisper',
        'torch',
        'bitsandbytes',
        'pycaw',
        'PyAudioWPatch',
        'pyinstaller'
    ]

    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_').lower())
        except ImportError:
            missing_packages.append(package)

    if missing_packages:
        logging.error(f"Missing required packages: {', '.join(missing_packages)}")
        logging.info("Install missing packages with: pip install " + " ".join(missing_packages))
        return False

    return True

def download_models():
    """Download required AI models"""
    logging.info("Downloading AI models...")

    try:
        from model_manager import ModelInitializer
        initializer = ModelInitializer()

        # This would need to be run in a separate thread in a real implementation
        # For now, we'll just check if models exist
        from model_manager import ModelDownloader
        downloader = ModelDownloader()

        models_needed = []
        if not downloader.check_model_exists("whisper_turbo"):
            models_needed.append("Whisper Turbo")

        if not downloader.check_model_exists("google_gemma-2-2b-it"):
            models_needed.append("Gemma 2B")

        if models_needed:
            logging.warning(f"Models needed: {', '.join(models_needed)}")
            logging.info("Models will be downloaded on first run of the application")
        else:
            logging.info("All models already cached")

    except Exception as e:
        logging.error(f"Error checking models: {e}")

def build_executable(mode='onefile'):
    """Build the executable using PyInstaller"""
    logging.info(f"Building executable in {mode} mode...")

    # Clean previous builds
    build_dirs = ['build', 'dist']
    for build_dir in build_dirs:
        if os.path.exists(build_dir):
            logging.info(f"Cleaning {build_dir} directory...")
            shutil.rmtree(build_dir)

    # Build command
    cmd = ['pyinstaller']

    if mode == 'onefile':
        cmd.append('--onefile')

    cmd.extend([
        '--windowed',  # No console window
        '--name=ThoughtLume',
        '--icon=logo.png',
        'thought_lume.spec'
    ])

    try:
        logging.info(f"Running: {' '.join(cmd)}")
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        logging.info("Build completed successfully!")

        # Show build output location
        if mode == 'onefile':
            exe_path = Path('dist') / 'ThoughtLume.exe'
            if exe_path.exists():
                size_mb = exe_path.stat().st_size / (1024 * 1024)
                logging.info(f"Executable created: {exe_path} ({size_mb:.1f} MB)")
        else:
            dist_dir = Path('dist') / 'ThoughtLume'
            if dist_dir.exists():
                logging.info(f"Application directory created: {dist_dir}")

        return True

    except subprocess.CalledProcessError as e:
        logging.error(f"Build failed: {e}")
        logging.error(f"stdout: {e.stdout}")
        logging.error(f"stderr: {e.stderr}")
        return False

def create_installer():
    """Create a Windows installer (requires additional tools)"""
    logging.info("Creating Windows installer...")

    # This would require NSIS or WiX toolkit to be installed
    # For now, just provide instructions
    logging.info("To create a professional installer:")
    logging.info("1. Install NSIS (https://nsis.sourceforge.io/)")
    logging.info("2. Use the provided installer.nsi script")
    logging.info("3. Or install WiX Toolset for MSI creation")

def main():
    parser = argparse.ArgumentParser(description='Build Thought Lume AI Transcription Application')
    parser.add_argument('--mode', choices=['onefile', 'dir'], default='onefile',
                       help='Build mode: onefile or directory')
    parser.add_argument('--skip-deps', action='store_true',
                       help='Skip dependency checking')
    parser.add_argument('--skip-models', action='store_true',
                       help='Skip model downloading')
    parser.add_argument('--installer', action='store_true',
                       help='Create installer after build')

    args = parser.parse_args()

    logging.info("=== Thought Lume Build Process ===")

    # Check dependencies
    if not args.skip_deps:
        if not check_dependencies():
            sys.exit(1)

    # Download models
    if not args.skip_models:
        download_models()

    # Build executable
    if not build_executable(args.mode):
        sys.exit(1)

    # Create installer
    if args.installer:
        create_installer()

    logging.info("=== Build Complete ===")
    logging.info("Your Thought Lume application is ready!")

    # Show final instructions
    if args.mode == 'onefile':
        logging.info("\nTo distribute:")
        logging.info("1. Copy ThoughtLume.exe from dist/ folder")
        logging.info("2. Models will download automatically on first run")
        logging.info("3. Ensure target systems have CUDA drivers if using GPU")
    else:
        logging.info("\nTo distribute:")
        logging.info("1. Copy entire ThoughtLume folder from dist/")
        logging.info("2. Run ThoughtLume.exe from the folder")
        logging.info("3. Models will download automatically on first run")

if __name__ == '__main__':
    main()