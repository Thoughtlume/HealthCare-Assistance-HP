"""
LLM-Style Text Display with Typing Effect
Smooth character-by-character streaming like ChatGPT
"""

from PyQt6.QtWidgets import QLabel, QWidget, QVBoxLayout, QHBoxLayout, QPushButton
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, pyqtSignal
from PyQt6.QtGui import QFont, QFontMetrics
import time
from collections import deque


class LLMTypingDisplay(QLabel):
    """LLM-style typing display with character-by-character streaming"""

    def __init__(self):
        super().__init__()
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setWordWrap(True)
        self.setMinimumHeight(400)

        # Set up large font
        font = QFont("Segoe UI", 64, QFont.Weight.ExtraLight)
        font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 3)
        self.setFont(font)

        self.setStyleSheet("""
            QLabel {
                color: #000000;
                background: transparent;
                border: none;
                line-height: 1.3;
            }
        """)

        # LLM-style streaming state
        self.word_buffer = deque(maxlen=100)  # Keep more words for context
        self.display_text = ""
        self.target_text = ""
        self.typing_position = 0

        # Typing animation timer
        self.typing_timer = QTimer()
        self.typing_timer.timeout.connect(self._type_next_character)
        self.typing_timer.setSingleShot(False)

        # Word queue for smooth additions
        self.word_queue = []
        self.is_typing = False
        self.is_streaming = False

        # Display settings
        self.max_display_words = 12  # Show more words for better context
        self.typing_speed = 30  # ms between characters (fast but visible)
        self.word_delay = 100  # ms delay between words

    def start_streaming(self):
        """Start the LLM-style streaming mode"""
        self.is_streaming = True
        self.setText("Listening...")

    def stop_streaming(self):
        """Stop streaming and show final state"""
        self.is_streaming = False
        self.typing_timer.stop()
        self.is_typing = False

    def add_words_llm_style(self, new_words):
        """Add new words with LLM-style typing effect"""
        if not self.is_streaming:
            return

        if isinstance(new_words, str):
            new_words = new_words.strip().split()

        if not new_words:
            return

        # Add words to buffer
        for word in new_words:
            if word.strip():
                self.word_buffer.append(word.strip())

        # Start typing animation if not already typing
        if not self.is_typing:
            self._start_typing_animation()

    def _start_typing_animation(self):
        """Start the LLM-style typing animation"""
        if not self.word_buffer:
            return

        # Get words to display
        words_to_show = list(self.word_buffer)[-self.max_display_words:]
        self.target_text = " ".join(words_to_show)

        # Start typing if text changed
        if self.target_text != self.display_text:
            self.is_typing = True
            self.typing_position = len(self.display_text)

            # If we're extending existing text, continue from current position
            if self.display_text and self.target_text.startswith(self.display_text):
                # Just add the new part
                pass
            else:
                # Start fresh
                self.typing_position = 0
                self.display_text = ""

            self.typing_timer.start(self.typing_speed)

    def _type_next_character(self):
        """Type the next character LLM-style"""
        if self.typing_position >= len(self.target_text):
            # Finished typing this batch
            self.typing_timer.stop()
            self.is_typing = False
            self.display_text = self.target_text
            return

        # Add next character
        self.typing_position += 1
        self.display_text = self.target_text[:self.typing_position]
        self.setText(self.display_text)

        # Add cursor effect for active typing
        display_with_cursor = self.display_text + "|"
        self.setText(display_with_cursor)

        # Remove cursor when done
        if self.typing_position >= len(self.target_text):
            QTimer.singleShot(200, lambda: self.setText(self.display_text))

    def set_state_text(self, text):
        """Set state text immediately without animation"""
        self.stop_streaming()
        self.setText(text)
        self.display_text = text

    def clear_display(self):
        """Clear the display"""
        self.word_buffer.clear()
        self.display_text = ""
        self.target_text = ""
        self.typing_position = 0
        self.setText("")


class SummaryOverlayImproved(QWidget):
    """Improved summary overlay with proper loading and Start Over button"""

    start_over = pyqtSignal()

    def __init__(self, parent):
        super().__init__(parent)
        self.setGeometry(parent.rect())
        self.setStyleSheet("""
            QWidget {
                background: rgba(255, 255, 255, 0.98);
                border: none;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(60, 60, 60, 60)
        layout.setSpacing(40)

        # Top section with Start Over button
        top_section = QWidget()
        top_layout = QHBoxLayout(top_section)
        top_layout.setContentsMargins(0, 0, 0, 0)

        # Start Over button (top-left)
        self.start_over_button = QPushButton("Start Over")
        self.start_over_button.setFixedSize(120, 40)
        self.start_over_button.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #000000;
                border: 1px solid #333333;
                border-radius: 20px;
                font-family: 'Segoe UI';
                font-size: 12px;
                font-weight: 400;
            }
            QPushButton:hover {
                background: #f5f5f5;
                border: 1px solid #000000;
            }
        """)
        self.start_over_button.clicked.connect(self.start_over.emit)

        top_layout.addWidget(self.start_over_button)
        top_layout.addStretch()

        layout.addWidget(top_section)

        # Loading section
        loading_container = QWidget()
        loading_layout = QVBoxLayout(loading_container)
        loading_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        loading_layout.setSpacing(20)

        # Loading text
        self.loading_label = QLabel("Generating Summary...")
        self.loading_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        font = QFont("Segoe UI", 20, QFont.Weight.Light)
        font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 1)
        self.loading_label.setFont(font)

        self.loading_label.setStyleSheet("""
            QLabel {
                color: #333333;
                background: transparent;
            }
        """)

        loading_layout.addWidget(self.loading_label)

        # Animated dots
        self.dots_label = QLabel("●●●")
        self.dots_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        dots_font = QFont("Segoe UI", 16, QFont.Weight.Light)
        self.dots_label.setFont(dots_font)
        self.dots_label.setStyleSheet("""
            QLabel {
                color: #666666;
                background: transparent;
            }
        """)

        loading_layout.addWidget(self.dots_label)

        layout.addWidget(loading_container)

        # Summary text
        self.summary_text = QLabel()
        self.summary_text.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.summary_text.setWordWrap(True)

        summary_font = QFont("Segoe UI", 16, QFont.Weight.Normal)
        summary_font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 0.5)
        self.summary_text.setFont(summary_font)

        self.summary_text.setStyleSheet("""
            QLabel {
                color: #000000;
                background: transparent;
                line-height: 1.6;
                padding: 20px;
                border: 1px solid #e0e0e0;
                border-radius: 10px;
                background: rgba(250, 250, 250, 0.8);
            }
        """)

        layout.addWidget(self.summary_text)

        # Animation timers
        self.dots_timer = QTimer()
        self.dots_timer.timeout.connect(self._animate_dots)
        self.dots_count = 1

        # Initially hidden
        self.hide()

    def show_loading(self):
        """Show loading state"""
        self.loading_label.setText("Generating Summary...")
        self.summary_text.setText("")
        self.summary_text.hide()

        # Start dot animation
        self.dots_timer.start(400)

        self.show()
        self.raise_()

    def show_summary(self, summary_text):
        """Show the generated summary"""
        # Stop loading animation
        self.dots_timer.stop()

        # Hide loading, show summary
        self.loading_label.hide()
        self.dots_label.hide()
        self.summary_text.setText(summary_text)
        self.summary_text.show()

    def _animate_dots(self):
        """Animate the loading dots"""
        dots_patterns = ["●", "●●", "●●●", "●●", "●"]
        self.dots_label.setText(dots_patterns[self.dots_count % len(dots_patterns)])
        self.dots_count += 1

    def resizeEvent(self, event):
        """Handle parent resize"""
        if self.parent():
            self.setGeometry(self.parent().rect())
        super().resizeEvent(event)


class ImprovedTopSection(QWidget):
    """Top section with dropdown and Start Over button"""

    start_over_clicked = pyqtSignal()
    device_changed = pyqtSignal(str)

    def __init__(self, devices):
        super().__init__()
        self.devices = devices

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)

        # Start Over button (left)
        self.start_over_button = QPushButton("Start Over")
        self.start_over_button.setFixedSize(100, 35)
        self.start_over_button.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #666666;
                border: 1px solid #cccccc;
                border-radius: 17px;
                font-family: 'Segoe UI';
                font-size: 11px;
                font-weight: 400;
            }
            QPushButton:hover {
                background: #f8f8f8;
                border: 1px solid #999999;
                color: #333333;
            }
        """)
        self.start_over_button.clicked.connect(self.start_over_clicked.emit)
        self.start_over_button.hide()  # Hidden by default

        layout.addWidget(self.start_over_button)

        # Status dot
        from src.minimal_ui_components import StatusDot
        self.status_dot = StatusDot(12)
        layout.addWidget(self.status_dot)

        # Spacer
        layout.addStretch()

        # Device dropdown (right)
        from src.smooth_text_display import ImprovedDropdown
        self.device_dropdown = ImprovedDropdown()
        if self.devices:
            self.device_dropdown.addItems(list(self.devices.keys()))
        else:
            self.device_dropdown.addItem("No devices found")
            self.device_dropdown.setEnabled(False)

        self.device_dropdown.currentTextChanged.connect(self.device_changed.emit)

        layout.addWidget(self.device_dropdown)

    def show_start_over(self):
        """Show the Start Over button"""
        self.start_over_button.show()

    def hide_start_over(self):
        """Hide the Start Over button"""
        self.start_over_button.hide()

    def get_current_device(self):
        """Get currently selected device"""
        return self.device_dropdown.currentText()

    def set_status(self, status):
        """Set status dot"""
        self.status_dot.set_status(status)