#!/usr/bin/env python3
"""
Quick test of Gemma-3-1B tokenizer to verify pad token fix
"""

import sys
import os
import torch
from transformers import AutoTokenizer
from huggingface_hub import login

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

def test_gemma_1b_tokenizer():
    try:
        # HuggingFace auth
        hf_token = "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"
        login(token=hf_token, add_to_git_credential=True)

        print("Testing Gemma-3-1B tokenizer...")
        tokenizer = AutoTokenizer.from_pretrained("google/gemma-3-1b-it")

        print(f"Original pad token: {tokenizer.pad_token} (ID: {tokenizer.pad_token_id})")
        print(f"EOS token: {tokenizer.eos_token} (ID: {tokenizer.eos_token_id})")

        # Apply our fix
        if tokenizer.pad_token is None or tokenizer.pad_token_id == 0:
            tokenizer.pad_token = tokenizer.eos_token
            print(f"Fixed pad token to: {tokenizer.pad_token} (ID: {tokenizer.pad_token_id})")

        # Test simple tokenization
        test_text = "Summarize this meeting: Hello world. Meeting minutes:"

        # Test without padding
        tokens = tokenizer(test_text, return_tensors="pt", padding=False)
        print(f"Token IDs: {tokens['input_ids']}")
        print(f"Min/Max: {tokens['input_ids'].min()}/{tokens['input_ids'].max()}")
        print(f"Contains zeros: {torch.any(tokens['input_ids'] == 0)}")

        # Test with manual verification
        if torch.any(tokens['input_ids'] == 0):
            print("❌ Still contains zeros - CUDA assertion will fail")
        else:
            print("✅ No zeros detected - should work with CUDA")

        return tokenizer

    except Exception as e:
        print(f"Error: {e}")
        return None

if __name__ == "__main__":
    test_gemma_1b_tokenizer()