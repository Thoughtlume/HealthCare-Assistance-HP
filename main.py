#!/usr/bin/env python3
"""
Thought Lume - Advanced AI Transcription & Meeting Minutes Application
Main entry point - Optimized for 8GB VRAM + 16GB RAM with Gemma-3-270M

Author: Claude Code Assistant
License: MIT
"""

import sys
import os
import logging

# Add project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from PyQt6.QtWidgets import QApplication, QMainWindow, QComboBox, QVBoxLayout, QHBoxLayout, QWidget, QProgressBar, QLabel, QTextEdit, QPushButton, QTabWidget, QMessageBox
from PyQt6.QtGui import QIcon, QTextCursor
from PyQt6.QtCore import QThread, QTimer

# Import application modules
from src import (
    get_filtered_input_devices,
    get_system_audio_device,
    AudioListener,
    TranscriptionWorker,
    SummarizationWorker
)
from src.resource_monitor import ResourceMonitor, ResourceWidget
from src.model_manager_enhanced import SmartModelManager, OperationMode
from src.loading_overlay import LoadingOverlay, ModelSwitchingStates, StatusIndicator

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Thought Lume - AI Transcription (Gemma-3-1B)")
        self.setWindowIcon(QIcon("logo.png"))

        self.devices = get_filtered_input_devices()
        self.last_transcription_time = QTimer()
        self.last_transcription_time.setSingleShot(True)
        self.last_transcription_time.timeout.connect(self.show_listening_status)

        # Session state
        self.is_recording = False
        self.session_active = False

        # Initialize smart model manager and resource monitor
        self.smart_manager = SmartModelManager()
        self.resource_monitor = ResourceMonitor()

        # Setup UI
        self.setup_ui()

        # Setup Workers and Threads
        self.setup_threads()

        # Connect resource monitoring signals
        self.setup_resource_monitoring()

        # Start model loading threads
        if self.devices:
            self.transcription_thread.start()
            self.summarization_thread.start()

        # Start resource monitoring
        self.resource_monitor.start_monitoring()

    def setup_ui(self):
        """Setup the user interface"""
        container = QWidget()
        layout = QVBoxLayout(container)

        # Header with memory info
        header_label = QLabel("🎯 Thought Lume - AI Transcription with Gemma-3-1B")
        header_label.setStyleSheet("QLabel { font-size: 16px; font-weight: bold; color: #2E86AB; padding: 10px; }")
        layout.addWidget(header_label)

        memory_label = QLabel("📊 Optimized for 8GB VRAM + 16GB RAM | Whisper Turbo (~6GB) + Gemma-3-1B (~1GB)")
        memory_label.setStyleSheet("QLabel { font-size: 10px; color: #666; padding: 5px; }")
        layout.addWidget(memory_label)

        # Device selection
        device_widget = QWidget()
        device_layout = QHBoxLayout(device_widget)
        device_layout.addWidget(QLabel("Audio Device:"))

        self.device_combo = QComboBox()
        if self.devices:
            self.device_combo.addItems(self.devices.keys())
        else:
            self.device_combo.addItem("No input devices found")
            self.device_combo.setEnabled(False)
        self.device_combo.currentTextChanged.connect(self.change_device)
        device_layout.addWidget(self.device_combo)

        # Auto-detect system audio button
        self.detect_audio_btn = QPushButton("Auto-Detect System Audio")
        self.detect_audio_btn.setStyleSheet("QPushButton { background-color: #2196F3; color: white; padding: 5px; }")
        self.detect_audio_btn.clicked.connect(self.auto_detect_system_audio)
        device_layout.addWidget(self.detect_audio_btn)

        layout.addWidget(device_widget)

        # Control buttons
        controls_widget = QWidget()
        controls_layout = QHBoxLayout(controls_widget)

        self.start_btn = QPushButton("Start Transcription")
        self.start_btn.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; font-weight: bold; padding: 10px; }")
        self.start_btn.clicked.connect(self.start_transcription)

        self.end_btn = QPushButton("End & Generate Minutes")
        self.end_btn.setStyleSheet("QPushButton { background-color: #f44336; color: white; font-weight: bold; padding: 10px; }")
        self.end_btn.clicked.connect(self.end_and_summarize)
        self.end_btn.setEnabled(False)

        controls_layout.addWidget(self.start_btn)
        controls_layout.addWidget(self.end_btn)
        layout.addWidget(controls_widget)

        # Audio level meter
        level_widget = QWidget()
        level_layout = QHBoxLayout(level_widget)
        level_layout.addWidget(QLabel("Audio Level:"))
        self.loudness_meter = QProgressBar()
        self.loudness_meter.setRange(0, 100)
        self.loudness_meter.setTextVisible(True)
        level_layout.addWidget(self.loudness_meter)
        layout.addWidget(level_widget)

        # Tabbed interface
        self.tab_widget = QTabWidget()

        # Live Transcription Tab
        self.transcription_display = QTextEdit()
        self.transcription_display.setReadOnly(True)
        self.transcription_display.setPlaceholderText("Click 'Start Transcription' to begin...")
        self.tab_widget.addTab(self.transcription_display, "Live Transcription")

        # Meeting Minutes Tab
        self.summary_display = QTextEdit()
        self.summary_display.setReadOnly(True)
        self.summary_display.setPlaceholderText("Meeting minutes will appear here after clicking 'End & Generate Minutes'")
        self.tab_widget.addTab(self.summary_display, "Meeting Minutes")

        layout.addWidget(self.tab_widget)

        # Resource monitoring widget
        self.resource_widget = ResourceWidget(self.resource_monitor)
        layout.addWidget(self.resource_widget)

        # Status indicator
        self.status_indicator = StatusIndicator()
        layout.addWidget(self.status_indicator)

        # Status bar (original)
        self.status_label = QLabel("Ready to start transcription with Gemma-3-1B")
        self.status_label.setStyleSheet("QLabel { color: #666; font-style: italic; }")
        layout.addWidget(self.status_label)

        self.setCentralWidget(container)

        # Loading overlay
        self.loading_overlay = LoadingOverlay(self)
        self.loading_overlay.hide()

    def setup_threads(self):
        """Setup worker threads"""
        # Audio Listener Thread
        self.audio_thread = QThread()
        self.audio_listener = AudioListener()
        self.audio_listener.moveToThread(self.audio_thread)
        self.audio_thread.started.connect(self.start_audio_listener)
        self.audio_listener.volume_update.connect(self.update_loudness_meter)

        # Transcription Worker Thread
        self.transcription_thread = QThread()
        self.transcription_worker = TranscriptionWorker(smart_manager=self.smart_manager)
        self.transcription_worker.moveToThread(self.transcription_thread)
        self.transcription_thread.started.connect(self.transcription_worker.load_model)
        self.transcription_worker.transcription_ready.connect(self.update_transcription_display)

        # Summarization Worker Thread
        self.summarization_thread = QThread()
        self.summarization_worker = SummarizationWorker(smart_manager=self.smart_manager)
        self.summarization_worker.moveToThread(self.summarization_thread)
        self.summarization_thread.started.connect(self.summarization_worker.load_model)
        self.summarization_worker.summary_ready.connect(self.update_summary_display)

        # Connect audio to transcription
        self.audio_listener.audio_chunk_ready.connect(self.transcription_worker.process_audio_chunk)

    def setup_resource_monitoring(self):
        """Setup resource monitoring connections"""
        # Connect smart manager signals
        self.smart_manager.model_loading_started.connect(self.on_model_loading_started)
        self.smart_manager.model_loading_completed.connect(self.on_model_loading_completed)
        self.smart_manager.model_offloading_started.connect(self.on_model_offloading_started)
        self.smart_manager.model_offloading_completed.connect(self.on_model_offloading_completed)
        self.smart_manager.mode_changed.connect(self.on_mode_changed)

        # Connect resource monitor warnings
        self.resource_monitor.vram_warning.connect(self.on_vram_warning)

    def on_model_loading_started(self, model_name, operation):
        """Handle model loading start"""
        self.loading_overlay.show_loading(f"Loading {model_name.title()}", f"Operation: {operation}")
        self.status_indicator.set_loading(f"Loading {model_name}")

    def on_model_loading_completed(self, model_name, device):
        """Handle model loading completion"""
        self.loading_overlay.hide_overlay()
        self.status_indicator.set_ready()
        logging.info(f"{model_name} loaded on {device}")

    def on_model_offloading_started(self, model_name):
        """Handle model offloading start"""
        self.loading_overlay.show_loading(f"Optimizing Memory", f"Moving {model_name} to free GPU memory...")

    def on_model_offloading_completed(self, model_name):
        """Handle model offloading completion"""
        self.loading_overlay.hide_overlay()
        logging.info(f"{model_name} offloaded successfully")

    def on_mode_changed(self, mode):
        """Handle operation mode changes"""
        self.resource_widget.set_mode(mode)

        # Update UI based on mode
        if mode == OperationMode.TRANSCRIBING.value:
            self.status_indicator.set_transcribing()
            state = ModelSwitchingStates.switching_to_transcription()
            self.loading_overlay.show_loading(**state, auto_hide_ms=2000)
        elif mode == OperationMode.SUMMARIZING.value:
            self.status_indicator.set_summarizing()
            state = ModelSwitchingStates.switching_to_summarization()
            self.loading_overlay.show_loading(**state, auto_hide_ms=3000)
        else:
            self.status_indicator.set_ready()

    def on_vram_warning(self, message):
        """Handle VRAM warnings"""
        logging.warning(message)
        self.status_label.setText(message)

    def start_transcription(self):
        """Start transcription session"""
        if not self.devices:
            QMessageBox.warning(self, "No Audio Device", "No audio devices found. Please check your audio setup.")
            return

        # Switch to transcription mode
        self.smart_manager.switch_mode(OperationMode.TRANSCRIBING)

        self.is_recording = True
        self.session_active = True

        # Clear previous session
        self.transcription_display.clear()
        self.summary_display.clear()
        self.summarization_worker.clear_transcript()

        # Update UI
        self.start_btn.setEnabled(False)
        self.end_btn.setEnabled(True)
        self.status_label.setText("🔴 Recording and transcribing with Gemma-3-1B...")
        self.tab_widget.setCurrentIndex(0)

        # Start audio capture
        if not self.audio_thread.isRunning():
            self.audio_thread.start()
        else:
            self.start_audio_listener()

    def end_and_summarize(self):
        """End transcription and generate meeting minutes"""
        self.is_recording = False
        self.session_active = False

        # Switch to summarization mode
        self.smart_manager.switch_mode(OperationMode.SUMMARIZING)

        # Stop audio
        if self.audio_thread.isRunning():
            self.audio_listener.stop_listening()
            self.audio_thread.quit()
            self.audio_thread.wait()

        # Update UI
        self.start_btn.setEnabled(True)
        self.end_btn.setEnabled(False)
        self.status_label.setText("⏳ Generating meeting minutes with Gemma-3-1B...")

        # Show loading overlay for summary generation
        state = ModelSwitchingStates.generating_summary()
        self.loading_overlay.show_loading(**state)

        # Generate summary
        self.tab_widget.setCurrentIndex(1)
        self.summarization_worker.generate_meeting_minutes()

    def change_device(self):
        """Handle device change"""
        if self.is_recording:
            if self.audio_thread.isRunning():
                self.audio_listener.stop_listening()
                self.audio_thread.quit()
                self.audio_thread.wait()
            if self.devices:
                self.audio_thread.start()

    def start_audio_listener(self):
        """Start audio listening"""
        device_name = self.device_combo.currentText()
        device_index = self.devices.get(device_name)
        if device_index is not None and self.is_recording:
            self.audio_listener.start_listening(device_index)

    def update_loudness_meter(self, value):
        """Update audio level meter"""
        self.loudness_meter.setValue(int(value))

    def update_transcription_display(self, text):
        """Update transcription display"""
        if self.session_active:
            cursor = self.transcription_display.textCursor()
            cursor.movePosition(QTextCursor.MoveOperation.End)
            self.transcription_display.setTextCursor(cursor)
            self.transcription_display.insertPlainText(text + " ")
            self.summarization_worker.accumulate_transcript(text)
            self.last_transcription_time.start(3000)

    def update_summary_display(self, summary):
        """Update meeting minutes display"""
        self.summary_display.setPlainText(summary)
        self.status_label.setText("✅ Meeting minutes generated successfully with Gemma-3-1B")

        # Hide loading overlay and update status
        self.loading_overlay.hide_overlay()
        self.status_indicator.set_ready()

        # Switch back to idle mode
        self.smart_manager.switch_mode(OperationMode.IDLE)

    def auto_detect_system_audio(self):
        """Auto-detect and select the best system audio device"""
        try:
            system_device_index = get_system_audio_device()

            if system_device_index is not None:
                # Find the device name in our combo box
                target_device = None
                for device_name, device_index in self.devices.items():
                    if device_index == system_device_index:
                        target_device = device_name
                        break

                if target_device:
                    # Select the device in the combo box
                    combo_index = list(self.devices.keys()).index(target_device)
                    self.device_combo.setCurrentIndex(combo_index)

                    QMessageBox.information(
                        self,
                        "System Audio Detected",
                        f"Selected system audio device:\n{target_device}\n\nThis device can capture audio playing from your computer (like video calls, music, etc.)"
                    )
                else:
                    QMessageBox.warning(
                        self,
                        "Device Not Found",
                        "System audio device detected but not available in current device list. Try refreshing the application."
                    )
            else:
                QMessageBox.information(
                    self,
                    "No System Audio Found",
                    "No suitable system audio device found.\n\nTip: Look for devices with 'Stereo Mix' in the name, or enable 'Stereo Mix' in Windows Sound settings."
                )

        except Exception as e:
            logging.error(f"Auto-detect failed: {e}")
            QMessageBox.critical(self, "Detection Error", f"Failed to detect system audio: {str(e)}")

    def show_listening_status(self):
        """Show listening status"""
        if self.is_recording and self.transcription_display.toPlainText():
            self.transcription_display.append("\n\n--- No speech detected for 3 seconds ---")

    def closeEvent(self, event):
        """Clean up on application close"""
        self.audio_listener.stop_listening()

        # Stop resource monitoring
        self.resource_monitor.stop_monitoring()

        # Cleanup models
        if hasattr(self, 'smart_manager'):
            self.smart_manager.unload_model('whisper')
            self.smart_manager.unload_model('summarizer')

        # Stop all threads
        if self.audio_thread.isRunning():
            self.audio_thread.quit()
            self.audio_thread.wait()

        if self.transcription_thread.isRunning():
            self.transcription_thread.quit()
            self.transcription_thread.wait()

        if self.summarization_thread.isRunning():
            self.summarization_worker.unload_model()
            self.summarization_thread.quit()
            self.summarization_thread.wait()

        event.accept()

def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()