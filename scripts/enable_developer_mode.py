#!/usr/bin/env python3
"""
Script to help enable Windows Developer Mode for symlinks support
"""

import os
import subprocess
import sys

def check_admin():
    """Check if running as administrator"""
    try:
        return os.getuid() == 0
    except AttributeError:
        # Windows
        import ctypes
        return ctypes.windll.shell32.IsUserAnAdmin() != 0

def enable_developer_mode():
    """Provide instructions to enable developer mode"""
    print("=== Windows Developer Mode Setup ===")
    print()
    print("To fix the symlinks issue, you need to enable Windows Developer Mode:")
    print()
    print("Method 1: Through Windows Settings (Recommended)")
    print("1. Open Windows Settings (Win + I)")
    print("2. Go to 'Privacy & security' → 'For developers'")
    print("3. Toggle ON 'Developer Mode'")
    print("4. Restart your computer")
    print()
    print("Method 2: Through Registry (Advanced users)")
    print("1. Press Win + R, type 'regedit'")
    print("2. Navigate to: HKEY_LOCAL_MACHINE\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\AppModelUnlock")
    print("3. Set 'AllowDevelopmentWithoutDevLicense' to 1")
    print("4. Restart your computer")
    print()
    print("Alternative: Set environment variable to disable symlinks warning:")
    print("Run: set HF_HUB_DISABLE_SYMLINKS_WARNING=1")
    print()

def set_env_variable():
    """Set environment variable to disable symlinks warning"""
    try:
        os.environ['HF_HUB_DISABLE_SYMLINKS_WARNING'] = '1'
        print("✓ Environment variable HF_HUB_DISABLE_SYMLINKS_WARNING set to 1")

        # Try to set it permanently
        subprocess.run([
            'setx', 'HF_HUB_DISABLE_SYMLINKS_WARNING', '1'
        ], check=True, capture_output=True)
        print("✓ Environment variable set permanently")

        return True
    except Exception as e:
        print(f"❌ Could not set environment variable: {e}")
        return False

def main():
    print("Checking Windows symlinks configuration...")

    # Set environment variable to disable warning
    if set_env_variable():
        print("✓ Symlinks warning will be disabled")

    # Show developer mode instructions
    enable_developer_mode()

    print("After enabling Developer Mode, restart the application.")

if __name__ == "__main__":
    main()