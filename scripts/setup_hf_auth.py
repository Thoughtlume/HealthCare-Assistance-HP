#!/usr/bin/env python3
"""
Setup script to configure HuggingFace authentication
"""

import os
from huggingface_hub import login

def setup_hf_auth():
    """Setup HuggingFace authentication"""
    token = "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"

    try:
        print("Setting up HuggingFace authentication...")
        login(token=token, add_to_git_credential=True)
        print("✓ HuggingFace authentication configured successfully")

        # Verify access to the gated model
        from huggingface_hub import HfApi
        api = HfApi()
        model_info = api.model_info("google/gemma-3-270m-it", token=token)
        print(f"✓ Access verified for model: {model_info.id}")

        return True

    except Exception as e:
        print(f"❌ Error setting up authentication: {e}")
        return False

if __name__ == "__main__":
    setup_hf_auth()