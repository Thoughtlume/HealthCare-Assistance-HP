#!/usr/bin/env python3
"""
Healthcare AI Agent System - Main Entry Point
HP High-End PC POC with CUDA Support
"""

import sys
import os
import logging
from pathlib import Path

# Add healthcare module to path
healthcare_dir = Path(__file__).parent / "healthcare"
sys.path.insert(0, str(healthcare_dir))

# Import healthcare dashboard
from ui.healthcare_dashboard import main as run_dashboard

def setup_logging():
    """Setup logging for healthcare system"""
    log_dir = Path(__file__).parent / "healthcare" / "logs"
    log_dir.mkdir(exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_dir / "healthcare_system.log"),
            logging.StreamHandler(sys.stdout)
        ]
    )

def check_dependencies():
    """Check if required dependencies are available"""
    required_packages = [
        'PyQt6',
        'cryptography',
        'sqlite3'
    ]

    missing_packages = []
    for package in required_packages:
        try:
            if package == 'sqlite3':
                import sqlite3
            elif package == 'PyQt6':
                import PyQt6
            elif package == 'cryptography':
                import cryptography
        except ImportError:
            missing_packages.append(package)

    if missing_packages:
        print(f"Missing required packages: {', '.join(missing_packages)}")
        print("Please install them using:")
        for package in missing_packages:
            if package == 'PyQt6':
                print(f"  pip install {package}")
            else:
                print(f"  pip install {package}")
        return False

    return True

def main():
    """Main entry point for healthcare system"""
    print("🏥 Healthcare AI Agent System - HP High-End PC POC")
    print("=" * 60)

    # Setup logging
    setup_logging()
    logger = logging.getLogger("HealthcareMain")

    # Check dependencies
    if not check_dependencies():
        logger.error("Missing required dependencies")
        return 1

    logger.info("Starting Healthcare AI Agent System")

    try:
        # Run the healthcare dashboard
        return run_dashboard()

    except Exception as e:
        logger.error(f"Failed to start healthcare system: {e}")
        print(f"Error: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())