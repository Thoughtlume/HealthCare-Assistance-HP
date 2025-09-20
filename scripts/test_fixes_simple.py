#!/usr/bin/env python3
"""
Simplified stress test for overlap prevention
Tests realistic transcription scenarios that caused the original issues
"""

import sys
import os
import time

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from src.smooth_text_display import SmoothStreamingDisplay
from PyQt6.QtWidgets import QApplication


def test_realistic_overlap_scenarios():
    """Test realistic scenarios that would cause overlap"""
    print("Testing realistic overlap scenarios...")

    app = QApplication.instance()
    if app is None:
        app = QApplication([])

    display = SmoothStreamingDisplay()
    display.start_streaming()

    # Scenario 1: Whisper often repeats last few words in next chunk
    print("  Test 1: Whisper-style word repetition...")
    display.add_words_smooth(["hello", "world", "how", "are", "you"])
    display.add_words_smooth(["are", "you", "doing", "today"])  # "are you" repeats

    buffer1 = list(display.word_buffer)
    expected1 = ["hello", "world", "how", "are", "you", "doing", "today"]
    if buffer1 != expected1:
        print(f"    FAIL: Expected {expected1}, got {buffer1}")
        return False

    # Scenario 2: Partial sentence overlap
    display.clear_display()
    display.start_streaming()
    print("  Test 2: Partial sentence overlap...")
    display.add_words_smooth(["the", "quick", "brown", "fox", "jumps"])
    display.add_words_smooth(["fox", "jumps", "over", "the", "lazy", "dog"])

    buffer2 = list(display.word_buffer)
    expected2 = ["the", "quick", "brown", "fox", "jumps", "over", "the", "lazy", "dog"]
    if buffer2 != expected2:
        print(f"    FAIL: Expected {expected2}, got {buffer2}")
        return False

    # Scenario 3: Single word repetition (common in transcription)
    display.clear_display()
    display.start_streaming()
    print("  Test 3: Single word repetition...")
    display.add_words_smooth(["this", "is", "a", "test"])
    display.add_words_smooth(["test", "of", "the", "system"])

    buffer3 = list(display.word_buffer)
    expected3 = ["this", "is", "a", "test", "of", "the", "system"]
    if buffer3 != expected3:
        print(f"    FAIL: Expected {expected3}, got {buffer3}")
        return False

    # Scenario 4: Multiple overlapping words
    display.clear_display()
    display.start_streaming()
    print("  Test 4: Multiple overlapping words...")
    display.add_words_smooth(["we", "need", "to", "go", "to"])
    display.add_words_smooth(["to", "go", "to", "the", "store", "now"])

    buffer4 = list(display.word_buffer)
    expected4 = ["we", "need", "to", "go", "to", "the", "store", "now"]
    if buffer4 != expected4:
        print(f"    FAIL: Expected {expected4}, got {buffer4}")
        return False

    # Scenario 5: Long sequence overlap (worst case)
    display.clear_display()
    display.start_streaming()
    print("  Test 5: Long sequence overlap...")
    display.add_words_smooth(["i", "think", "we", "should", "probably"])
    display.add_words_smooth(["we", "should", "probably", "consider", "this", "option"])

    buffer5 = list(display.word_buffer)
    expected5 = ["i", "think", "we", "should", "probably", "consider", "this", "option"]
    if buffer5 != expected5:
        print(f"    FAIL: Expected {expected5}, got {buffer5}")
        return False

    print("PASS: All realistic overlap scenarios handled correctly")
    return True


def test_no_false_positives():
    """Test that legitimate word repetition across chunks is preserved"""
    print("Testing no false positive overlap detection...")

    app = QApplication.instance()
    if app is None:
        app = QApplication([])

    display = SmoothStreamingDisplay()
    display.start_streaming()

    # Test legitimate repetition across different chunks (this should be preserved)
    display.add_words_smooth(["the", "cat", "in", "the"])
    display.add_words_smooth(["the", "hat", "is", "very"])
    display.add_words_smooth(["very", "cute", "and", "fluffy"])

    buffer = list(display.word_buffer)
    # "the" should appear twice (legitimate), but chunk overlaps should be removed
    expected = ["the", "cat", "in", "the", "hat", "is", "very", "cute", "and", "fluffy"]

    if buffer != expected:
        print(f"FAIL: Cross-chunk repetition not handled correctly. Expected {expected}, got {buffer}")
        return False

    print("PASS: No false positive overlap detection")
    return True


def stress_test_performance():
    """Stress test with many rapid updates"""
    print("Stress testing performance with rapid updates...")

    app = QApplication.instance()
    if app is None:
        app = QApplication([])

    display = SmoothStreamingDisplay()
    display.start_streaming()

    # Simulate rapid transcription updates
    chunks = [
        ["hello", "there"],
        ["there", "how"],
        ["how", "are"],
        ["are", "you"],
        ["you", "doing"],
        ["doing", "today"],
        ["today", "my"],
        ["my", "friend"],
        ["friend", "i"],
        ["i", "hope"],
        ["hope", "you"],
        ["you", "are"],
        ["are", "well"]
    ]

    start_time = time.time()
    for chunk in chunks:
        display.add_words_smooth(chunk)
        time.sleep(0.01)  # Simulate rapid updates

    end_time = time.time()

    # Check final result
    buffer = list(display.word_buffer)
    # Should be: hello there how are you doing today my friend i hope you are well
    expected_unique_words = ["hello", "there", "how", "are", "you", "doing", "today", "my", "friend", "i", "hope", "well"]

    # Check that all expected words are present (order may vary due to overlap handling)
    for word in expected_unique_words:
        if word not in buffer:
            print(f"FAIL: Missing word '{word}' in final buffer: {buffer}")
            return False

    # Check for excessive duplicates (some repetition is expected/legitimate)
    unique_count = len(set(buffer))
    total_count = len(buffer)
    if total_count > unique_count * 1.5:  # Allow some repetition
        print(f"FAIL: Too many duplicates. Unique: {unique_count}, Total: {total_count}")
        return False

    processing_time = end_time - start_time
    print(f"PASS: Stress test completed in {processing_time:.3f}s with {len(buffer)} words")
    return True


def main():
    """Run stress tests"""
    print("Running Overlap Prevention Stress Tests")
    print("=" * 50)

    tests = [
        test_realistic_overlap_scenarios,
        test_no_false_positives,
        stress_test_performance
    ]

    passed = 0
    failed = 0

    for test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"FAIL: {test_func.__name__} threw exception: {e}")
            failed += 1
        print()

    print("=" * 50)
    print(f"Stress Test Results: {passed} passed, {failed} failed")

    if failed == 0:
        print("All stress tests passed! Overlap prevention is robust.")
        return True
    else:
        print("Some stress tests failed. Review the implementation.")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)