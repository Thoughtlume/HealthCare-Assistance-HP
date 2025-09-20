#!/usr/bin/env python3
"""
Comprehensive Audio Component Testing
Tests transcription and summarization components individually to isolate issues
"""

import sys
import os
import logging
import numpy as np
import time
import threading
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.transcription import TranscriptionWorker
from src.summarizer import SummarizationWorker
from src.audio_detective import AudioDetective
import sounddevice as sd

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AudioTester:
    """Comprehensive audio component testing"""

    def __init__(self):
        self.detective = AudioDetective()

    def test_transcription_worker(self):
        """Test transcription worker with synthetic audio"""
        logger.info("=== Testing Transcription Worker ===")

        try:
            # Create transcription worker
            transcription_worker = TranscriptionWorker(model_size="turbo", device="cuda")

            # Load model
            logger.info("Loading Whisper model...")
            transcription_worker.load_model()

            if transcription_worker.model is None:
                logger.error("Failed to load Whisper model")
                return False

            logger.info("✓ Whisper model loaded successfully")

            # Test with synthetic audio (sine wave)
            logger.info("Testing with synthetic audio...")
            sample_rate = 16000
            duration = 3.0
            frequency = 440  # A note

            # Generate sine wave
            t = np.linspace(0, duration, int(sample_rate * duration), False)
            audio_data = np.sin(2 * np.pi * frequency * t).astype(np.float32)

            # Process audio
            logger.info("Processing synthetic audio...")
            transcription_worker.process_audio_chunk(audio_data)

            # Wait a moment for processing
            time.sleep(2)

            logger.info("✓ Synthetic audio processing completed")
            return True

        except Exception as e:
            logger.error(f"Transcription worker test failed: {e}")
            return False

    def test_summarization_worker(self):
        """Test summarization worker with sample text"""
        logger.info("=== Testing Summarization Worker ===")

        try:
            # Create summarization worker
            summarization_worker = SummarizationWorker(device="cuda")

            # Load model
            logger.info("Loading Gemma model...")
            summarization_worker.load_model()

            if summarization_worker.model is None:
                logger.error("Failed to load Gemma model")
                return False

            logger.info("✓ Gemma model loaded successfully")

            # Test with sample transcript
            sample_transcript = """
            Good morning everyone. Today we're discussing the quarterly results.
            Sales have increased by 15% compared to last quarter.
            We need to focus on the new product launch next month.
            Action items: prepare marketing materials and update the website.
            Thank you for your attention.
            """

            logger.info("Testing summarization with sample text...")
            summarization_worker.accumulated_transcript = sample_transcript

            # Set up signal handler for testing
            summary_result = None
            def handle_summary(summary):
                nonlocal summary_result
                summary_result = summary
                logger.info(f"Summary received: {summary[:100]}...")

            summarization_worker.summary_ready.connect(handle_summary)

            # Generate summary
            summarization_worker.generate_meeting_minutes()

            # Wait for result
            timeout = 30
            start_time = time.time()
            while summary_result is None and (time.time() - start_time) < timeout:
                time.sleep(0.1)

            if summary_result:
                logger.info("✓ Summarization completed successfully")
                return True
            else:
                logger.error("Summarization timed out or failed")
                return False

        except Exception as e:
            logger.error(f"Summarization worker test failed: {e}")
            return False

    def test_real_audio_capture(self, device_index=None, duration=5.0):
        """Test real audio capture and transcription"""
        logger.info("=== Testing Real Audio Capture ===")

        try:
            # Get best audio device if not specified
            if device_index is None:
                device_index = self.detective.get_system_audio_device()
                if device_index is None:
                    logger.warning("No system audio device found, using default")
                    device_index = sd.default.device

            logger.info(f"Testing with device index: {device_index}")

            # Test device capabilities
            capabilities = self.detective.test_audio_capture(device_index, 2.0)
            logger.info(f"Device test: {capabilities}")

            if not capabilities['success']:
                logger.error(f"Device test failed: {capabilities['error']}")
                return False

            # Create transcription worker
            transcription_worker = TranscriptionWorker(model_size="turbo", device="cpu")  # Use CPU to avoid CUDA issues
            logger.info("Loading Whisper model on CPU...")
            transcription_worker.load_model()

            if transcription_worker.model is None:
                logger.error("Failed to load Whisper model")
                return False

            # Capture and transcribe real audio
            logger.info(f"Capturing {duration} seconds of real audio...")
            logger.info("Please play some audio (English speech works best)")

            captured_audio = []
            transcription_results = []

            def audio_callback(indata, frames, time, status):
                if status:
                    logger.warning(f"Audio callback status: {status}")
                captured_audio.append(indata.copy())

            def transcription_callback(text):
                logger.info(f"Transcription: {text}")
                transcription_results.append(text)

            transcription_worker.transcription_ready.connect(transcription_callback)

            # Start audio capture
            with sd.InputStream(
                device=device_index,
                channels=1,
                samplerate=int(capabilities['sample_rate_used']),
                callback=audio_callback,
                dtype='float32'
            ):
                start_time = time.time()
                while (time.time() - start_time) < duration:
                    if captured_audio:
                        # Process latest audio chunk
                        audio_chunk = captured_audio.pop(0).flatten()
                        transcription_worker.process_audio_chunk(audio_chunk)
                    time.sleep(0.1)

            logger.info(f"Audio capture completed. Got {len(transcription_results)} transcription results")

            if transcription_results:
                logger.info("✓ Real audio transcription successful")
                return True, transcription_results
            else:
                logger.warning("No transcription results received")
                return False, []

        except Exception as e:
            logger.error(f"Real audio capture test failed: {e}")
            return False, []

    def test_integrated_workflow(self):
        """Test complete transcription + summarization workflow"""
        logger.info("=== Testing Integrated Workflow ===")

        try:
            # Test real audio capture first
            success, transcriptions = self.test_real_audio_capture(duration=10.0)

            if not success or not transcriptions:
                logger.error("Audio capture failed, using sample transcript")
                combined_transcript = "This is a test meeting transcript for summarization testing."
            else:
                combined_transcript = " ".join(transcriptions)
                logger.info(f"Combined transcript: {combined_transcript}")

            # Test summarization
            summarization_worker = SummarizationWorker(device="cpu")  # Use CPU to avoid CUDA issues
            logger.info("Loading Gemma model on CPU...")
            summarization_worker.load_model()

            if summarization_worker.model is None:
                logger.error("Failed to load Gemma model")
                return False

            # Generate summary
            summarization_worker.accumulated_transcript = combined_transcript

            summary_result = None
            def handle_summary(summary):
                nonlocal summary_result
                summary_result = summary
                logger.info(f"Final summary: {summary}")

            summarization_worker.summary_ready.connect(handle_summary)
            summarization_worker.generate_meeting_minutes()

            # Wait for result
            timeout = 30
            start_time = time.time()
            while summary_result is None and (time.time() - start_time) < timeout:
                time.sleep(0.1)

            if summary_result:
                logger.info("✓ Integrated workflow completed successfully")
                return True
            else:
                logger.error("Integrated workflow failed")
                return False

        except Exception as e:
            logger.error(f"Integrated workflow test failed: {e}")
            return False


def main():
    """Run comprehensive tests"""
    logger.info("Starting comprehensive audio component testing...")

    tester = AudioTester()
    results = []

    # Test 1: Transcription Worker
    logger.info("\n" + "="*60)
    result1 = tester.test_transcription_worker()
    results.append(("Transcription Worker", result1))

    # Test 2: Summarization Worker
    logger.info("\n" + "="*60)
    result2 = tester.test_summarization_worker()
    results.append(("Summarization Worker", result2))

    # Test 3: Real Audio Capture
    logger.info("\n" + "="*60)
    result3, _ = tester.test_real_audio_capture()
    results.append(("Real Audio Capture", result3))

    # Test 4: Integrated Workflow
    logger.info("\n" + "="*60)
    result4 = tester.test_integrated_workflow()
    results.append(("Integrated Workflow", result4))

    # Print results
    logger.info("\n" + "="*60)
    logger.info("TEST RESULTS SUMMARY")
    logger.info("="*60)

    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        logger.info(f"{test_name:.<40} {status}")

    all_passed = all(result for _, result in results)
    if all_passed:
        logger.info("\n🎉 All tests passed!")
    else:
        logger.error("\n❌ Some tests failed. Check the logs above.")

    return all_passed


if __name__ == '__main__':
    # Import PyQt6 for signal handling
    from PyQt6.QtCore import QCoreApplication
    import sys

    app = QCoreApplication(sys.argv)

    # Run tests in a separate thread
    def run_tests():
        try:
            success = main()
            app.exit(0 if success else 1)
        except Exception as e:
            logger.error(f"Test execution failed: {e}")
            app.exit(1)

    timer = threading.Timer(0.1, run_tests)
    timer.start()

    sys.exit(app.exec())