#!/usr/bin/env python3
"""
Setup script for CUDA environment
This script helps set up the Python 3.11 + CUDA environment for Thought Lume
"""

import sys
import subprocess
import logging
import os

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def run_command(command, description):
    """Run a command and log the results"""
    try:
        logging.info(f"Running: {description}")
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        logging.info(f"✓ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        logging.error(f"✗ {description} failed: {e}")
        if e.stdout:
            logging.error(f"STDOUT: {e.stdout}")
        if e.stderr:
            logging.error(f"STDERR: {e.stderr}")
        return False

def main():
    """Setup CUDA environment step by step"""
    logging.info("=== Thought Lume CUDA Environment Setup ===")

    # Check if we're in the right directory
    if not os.path.exists("main.py"):
        logging.error("Please run this script from the project root directory")
        return False

    # Step 1: Check if om_cuda environment exists
    if not os.path.exists("om_cuda"):
        logging.info("Creating Python 3.11 virtual environment...")
        if not run_command("py -3.11 -m venv om_cuda", "Create Python 3.11 venv"):
            return False
    else:
        logging.info("✓ CUDA virtual environment already exists")

    # Step 2: Install CUDA PyTorch (this takes a while)
    logging.info("Installing CUDA PyTorch (this may take several minutes)...")
    cuda_install_cmd = '"om_cuda\\Scripts\\python.exe" -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121'
    if not run_command(cuda_install_cmd, "Install CUDA PyTorch"):
        logging.warning("CUDA PyTorch installation failed, trying standard PyTorch...")
        fallback_cmd = '"om_cuda\\Scripts\\python.exe" -m pip install torch torchvision torchaudio'
        if not run_command(fallback_cmd, "Install standard PyTorch"):
            return False

    # Step 3: Install other requirements
    logging.info("Installing other dependencies...")
    if not run_command('"om_cuda\\Scripts\\python.exe" -m pip install -r requirements_cuda.txt', "Install dependencies"):
        return False

    # Step 4: Test CUDA availability
    logging.info("Testing CUDA availability...")
    test_cmd = '"om_cuda\\Scripts\\python.exe" -c "import torch; print(f\'CUDA available: {torch.cuda.is_available()}\'); print(f\'Device count: {torch.cuda.device_count()}\')"'
    run_command(test_cmd, "Test CUDA support")

    # Step 5: Test imports
    logging.info("Testing application imports...")
    test_imports_cmd = '"om_cuda\\Scripts\\python.exe" scripts\\test_fixes.py'
    if not run_command(test_imports_cmd, "Test application imports"):
        logging.warning("Some imports failed - check the error messages above")

    logging.info("=== Setup Complete ===")
    logging.info("You can now run the application with: run_cuda.bat")
    logging.info("Or manually: om_cuda\\Scripts\\python.exe main.py")

    return True

if __name__ == '__main__':
    success = main()
    if success:
        logging.info("🎉 CUDA environment setup completed successfully!")
    else:
        logging.error("❌ Setup failed. Please check the errors above.")

    input("Press Enter to exit...")
    sys.exit(0 if success else 1)