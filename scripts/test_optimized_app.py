#!/usr/bin/env python3
"""
Test script for optimized Thought Lume application
Tests resource monitoring, model management, and UI components
"""

import sys
import os
import logging
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_resource_monitoring():
    """Test resource monitoring components"""
    try:
        from src.resource_monitor import ResourceMonitor, ResourceWidget
        print("[OK] Resource monitoring imports successful")

        resource_monitor = ResourceMonitor()
        print(f"[OK] Resource monitor created - CUDA: {resource_monitor.cuda_available}")

        # Test memory stats
        stats = resource_monitor.get_memory_stats()
        print(f"[OK] Memory stats: CPU: {stats['cpu_percent']:.1f}%, VRAM: {stats['vram_used_gb']:.1f}GB")

        return True
    except Exception as e:
        print(f"[FAIL] Resource monitoring test failed: {e}")
        return False

def test_model_manager():
    """Test smart model manager"""
    try:
        from src.model_manager_enhanced import SmartModelManager, OperationMode
        print("[OK] Smart model manager imports successful")

        smart_manager = SmartModelManager()
        print(f"[OK] Smart manager created - CUDA: {smart_manager.cuda_available}")

        # Test mode switching
        smart_manager.switch_mode(OperationMode.TRANSCRIBING)
        print("[OK] Switched to transcription mode")

        smart_manager.switch_mode(OperationMode.SUMMARIZING)
        print("[OK] Switched to summarization mode")

        return True
    except Exception as e:
        print(f"[FAIL] Model manager test failed: {e}")
        return False

def test_loading_components():
    """Test loading overlay and status components"""
    try:
        from src.loading_overlay import LoadingOverlay, ModelSwitchingStates, StatusIndicator
        print("[OK] Loading components imports successful")

        # Test predefined states
        states = [
            ModelSwitchingStates.switching_to_transcription(),
            ModelSwitchingStates.switching_to_summarization(),
            ModelSwitchingStates.generating_summary(),
        ]
        print(f"[OK] Generated {len(states)} predefined loading states")

        return True
    except Exception as e:
        print(f"[FAIL] Loading components test failed: {e}")
        return False

def test_enhanced_workers():
    """Test enhanced transcription and summarization workers"""
    try:
        from src.transcription import TranscriptionWorker
        from src.summarizer import SummarizationWorker
        from src.model_manager_enhanced import SmartModelManager
        print("[OK] Enhanced worker imports successful")

        smart_manager = SmartModelManager()

        # Test worker creation with smart manager
        transcription_worker = TranscriptionWorker(smart_manager=smart_manager)
        summarization_worker = SummarizationWorker(smart_manager=smart_manager)
        print("[OK] Enhanced workers created with smart manager")

        return True
    except Exception as e:
        print(f"[FAIL] Enhanced workers test failed: {e}")
        return False

def test_ui_integration():
    """Test UI integration with QApplication"""
    try:
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)

        from src.resource_monitor import ResourceWidget, ResourceMonitor
        from src.loading_overlay import LoadingOverlay, StatusIndicator
        print("[OK] UI components imports successful")

        # Test widget creation
        resource_monitor = ResourceMonitor()
        resource_widget = ResourceWidget(resource_monitor)
        loading_overlay = LoadingOverlay()
        status_indicator = StatusIndicator()

        print("[OK] UI widgets created successfully")

        # Test basic functionality
        resource_widget.update_gpu_usage(65.0)
        resource_widget.update_vram_usage(4.2, 15.0)
        resource_widget.update_cpu_usage(45.0)

        status_indicator.set_transcribing()
        status_indicator.set_ready()

        print("[OK] UI widget methods work correctly")

        return True
    except Exception as e:
        print(f"[FAIL] UI integration test failed: {e}")
        return False

def main():
    """Run all optimization tests"""
    print("Testing Optimized Thought Lume Components")
    print("=" * 50)

    tests = [
        ("Resource Monitoring", test_resource_monitoring),
        ("Smart Model Manager", test_model_manager),
        ("Loading Components", test_loading_components),
        ("Enhanced Workers", test_enhanced_workers),
        ("UI Integration", test_ui_integration),
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        print(f"\nTesting Testing {test_name}...")
        try:
            if test_func():
                passed += 1
                print(f"[OK] {test_name} - PASSED")
            else:
                print(f"[FAIL] {test_name} - FAILED")
        except Exception as e:
            print(f"[FAIL] {test_name} - ERROR: {e}")

    print("\n" + "=" * 50)
    print(f"Results: Test Results: {passed}/{total} passed")

    if passed == total:
        print("SUCCESS: All optimization tests passed! Ready to run the optimized application.")
    else:
        print(f"WARNING:  {total - passed} tests failed. Please check the errors above.")

    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)