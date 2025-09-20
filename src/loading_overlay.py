#!/usr/bin/env python3
"""
Loading Overlay Widget - Minimalist loading states for model switching
"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QProgressBar
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QPainter, QColor, QFont


class LoadingOverlay(QWidget):
    """Minimalist loading overlay for model operations"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, False)
        self.setVisible(False)

        # Animation properties
        self.opacity = 0.0
        self.fade_animation = QPropertyAnimation(self, b"windowOpacity")
        self.fade_animation.setDuration(200)
        self.fade_animation.setEasingCurve(QEasingCurve.Type.InOutCubic)

        self.setup_ui()

        # Auto-hide timer
        self.auto_hide_timer = QTimer()
        self.auto_hide_timer.setSingleShot(True)
        self.auto_hide_timer.timeout.connect(self.hide_overlay)

    def setup_ui(self):
        """Setup minimalist loading UI"""
        # Main layout
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Container for loading content
        container = QWidget()
        container.setMaximumSize(300, 120)
        container.setStyleSheet("""
            QWidget {
                background-color: rgba(248, 249, 250, 240);
                border: 2px solid #dee2e6;
                border-radius: 8px;
            }
        """)

        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(20, 15, 20, 15)
        container_layout.setSpacing(10)

        # Status message
        self.message_label = QLabel("Loading...")
        self.message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = QFont("Segoe UI", 11)
        font.setWeight(QFont.Weight.Medium)
        self.message_label.setFont(font)
        self.message_label.setStyleSheet("color: #495057; background: transparent;")

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setMaximumHeight(6)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: none;
                background-color: #e9ecef;
                border-radius: 3px;
            }
            QProgressBar::chunk {
                background-color: #007bff;
                border-radius: 3px;
            }
        """)

        # Sub-message (optional details)
        self.sub_message_label = QLabel("")
        self.sub_message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sub_font = QFont("Segoe UI", 9)
        self.sub_message_label.setFont(sub_font)
        self.sub_message_label.setStyleSheet("color: #6c757d; background: transparent;")

        container_layout.addWidget(self.message_label)
        container_layout.addWidget(self.progress_bar)
        container_layout.addWidget(self.sub_message_label)

        layout.addWidget(container)

    def paintEvent(self, event):
        """Custom paint with semi-transparent background"""
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(0, 0, 0, 80))  # Semi-transparent overlay
        super().paintEvent(event)

    def show_loading(self, message="Loading...", sub_message="", progress=None, auto_hide_ms=None):
        """Show loading overlay with message"""
        self.message_label.setText(message)
        self.sub_message_label.setText(sub_message)
        self.sub_message_label.setVisible(bool(sub_message))

        if progress is not None:
            self.progress_bar.setValue(int(progress))
            self.progress_bar.setVisible(True)
        else:
            # Indeterminate progress
            self.progress_bar.setRange(0, 0)
            self.progress_bar.setVisible(True)

        # Position overlay to cover parent
        if self.parent():
            self.setGeometry(self.parent().rect())

        # Show with fade in
        self.setVisible(True)
        self.raise_()

        # Auto-hide if specified
        if auto_hide_ms:
            self.auto_hide_timer.start(auto_hide_ms)

    def update_progress(self, progress, message=None, sub_message=None):
        """Update progress and messages"""
        if message:
            self.message_label.setText(message)

        if sub_message is not None:
            self.sub_message_label.setText(sub_message)
            self.sub_message_label.setVisible(bool(sub_message))

        if progress is not None:
            self.progress_bar.setRange(0, 100)
            self.progress_bar.setValue(int(progress))

    def hide_overlay(self):
        """Hide loading overlay"""
        self.auto_hide_timer.stop()
        self.setVisible(False)

    def resizeEvent(self, event):
        """Handle parent resize"""
        super().resizeEvent(event)
        if self.parent() and self.isVisible():
            self.setGeometry(self.parent().rect())


class ModelSwitchingStates:
    """Predefined loading states for common operations"""

    @staticmethod
    def switching_to_transcription():
        return {
            'message': 'Switching to Transcription Mode',
            'sub_message': 'Optimizing for real-time audio processing...',
            'progress': None
        }

    @staticmethod
    def switching_to_summarization():
        return {
            'message': 'Switching to Summarization Mode',
            'sub_message': 'Loading language model for meeting minutes...',
            'progress': None
        }

    @staticmethod
    def generating_summary(progress=None):
        return {
            'message': 'Generating Meeting Minutes',
            'sub_message': 'Processing transcript and creating summary...',
            'progress': progress
        }

    @staticmethod
    def loading_models():
        return {
            'message': 'Loading AI Models',
            'sub_message': 'This may take a moment on first run...',
            'progress': None
        }

    @staticmethod
    def optimizing_memory():
        return {
            'message': 'Optimizing GPU Memory',
            'sub_message': 'Managing model placement for best performance...',
            'progress': None
        }


class StatusIndicator(QWidget):
    """Compact status indicator for ongoing operations"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMaximumHeight(24)
        self.setup_ui()
        self.hide()

    def setup_ui(self):
        """Setup compact status UI"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(8)

        # Status indicator
        self.status_dot = QLabel("●")
        self.status_dot.setStyleSheet("color: #28a745; font-size: 12px;")

        # Status text
        self.status_text = QLabel("Ready")
        font = QFont("Segoe UI", 9)
        self.status_text.setFont(font)
        self.status_text.setStyleSheet("color: #495057;")

        layout.addWidget(self.status_dot)
        layout.addWidget(self.status_text)
        layout.addStretch()

        # Style the container
        self.setStyleSheet("""
            QWidget {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 4px;
            }
        """)

    def set_status(self, text, color="#28a745"):
        """Set status with color coding"""
        self.status_text.setText(text)
        self.status_dot.setStyleSheet(f"color: {color}; font-size: 12px;")
        self.show()

    def set_transcribing(self):
        """Set transcribing status"""
        self.set_status("Transcribing", "#dc3545")  # Red

    def set_summarizing(self):
        """Set summarizing status"""
        self.set_status("Summarizing", "#fd7e14")  # Orange

    def set_ready(self):
        """Set ready status"""
        self.set_status("Ready", "#28a745")  # Green

    def set_loading(self, operation="Loading"):
        """Set loading status"""
        self.set_status(operation, "#007bff")  # Blue