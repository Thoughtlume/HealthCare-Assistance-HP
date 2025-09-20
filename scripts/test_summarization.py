#!/usr/bin/env python3
"""
Unit test script for summarization to reproduce and fix CUDA assertion error
"""

import sys
import os
import logging
import torch

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from src.summarizer import SummarizationWorker
from PyQt6.QtCore import QObject, QTimer, QCoreApplication

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class TestSummarizer(QObject):
    def __init__(self):
        super().__init__()
        self.summarizer = SummarizationWorker(model_name="google/gemma-3-1b-it", device="cuda")
        self.summarizer.summary_ready.connect(self.on_summary_ready)

    def on_summary_ready(self, summary):
        print("\n" + "="*50)
        print("SUMMARY GENERATED:")
        print("="*50)
        print(summary)
        print("="*50)
        QCoreApplication.quit()

    def test_simple_text(self):
        """Test summarization with simple text to reproduce CUDA error"""
        print("Testing summarization with simple text...")

        # Simple test text
        test_text = "Hello everyone. Today we discussed the quarterly budget. The marketing team needs more resources. We decided to increase their budget by 15%. The meeting ended at 3 PM."

        print(f"Input text: {test_text}")
        print(f"Text length: {len(test_text)} characters")

        # Load model first
        print("Loading model...")
        self.summarizer.load_model()

        if self.summarizer.model is None:
            print("ERROR: Model failed to load!")
            return

        print("Model loaded successfully. Starting summarization...")

        # Add text to accumulator
        self.summarizer.accumulate_transcript(test_text)

        print(f"Accumulated transcript: '{self.summarizer.accumulated_transcript}'")

        # Test tokenization first
        if self.summarizer.tokenizer:
            test_prompt = f"""Summarize this meeting transcript into professional meeting minutes:

{test_text}

Meeting Minutes:"""
            print(f"Test prompt length: {len(test_prompt)} characters")

            # Test tokenization
            test_inputs = self.summarizer.tokenizer(test_prompt, return_tensors="pt", padding=False)
            print(f"Token IDs shape: {test_inputs['input_ids'].shape}")
            print(f"Token IDs min/max: {test_inputs['input_ids'].min()}/{test_inputs['input_ids'].max()}")
            print(f"Contains zeros: {torch.any(test_inputs['input_ids'] == 0)}")

        # Generate summary
        self.summarizer.generate_meeting_minutes()

def main():
    """Main test function"""
    app = QCoreApplication(sys.argv)

    print("CUDA Test Environment:")
    print(f"CUDA Available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"CUDA Device: {torch.cuda.get_device_name()}")
        print(f"CUDA Memory: {torch.cuda.get_device_properties(0).total_memory // 1024**3} GB")

    tester = TestSummarizer()

    # Use QTimer to run test after app starts
    QTimer.singleShot(100, tester.test_simple_text)

    # Set timeout for safety
    timeout_timer = QTimer()
    timeout_timer.timeout.connect(lambda: (print("Test timed out"), app.quit()))
    timeout_timer.start(60000)  # 60 second timeout

    sys.exit(app.exec())

if __name__ == "__main__":
    main()