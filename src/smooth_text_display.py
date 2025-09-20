"""
Smooth Text Display with Streaming Effect
Like LLM streaming - smooth, continuous, no blinking
"""

from PyQt6.QtWidgets import QLabel, QWidget, QVBoxLayout
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, pyqtSignal
from PyQt6.QtGui import QFont, QFontMetrics
import time
from collections import deque


class SmoothStreamingDisplay(QLabel):
    """Smooth streaming text display like LLM output - no blinking or flashing"""

    def __init__(self):
        super().__init__()
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setWordWrap(True)
        self.setMinimumHeight(400)

        # Set up large font
        font = QFont("Segoe UI", 68, QFont.Weight.ExtraLight)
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

        # Streaming state
        self.word_buffer = deque(maxlen=50)  # Keep last 50 words
        self.display_text = ""
        self.target_text = ""
        self.current_word_index = 0

        # Smooth streaming timer (simplified - no need for complex streaming)
        self.stream_timer = QTimer()
        self.stream_timer.setSingleShot(False)

        # State management
        self.is_streaming = False
        self.pending_words = []
        self.last_update_time = time.time()

        # Display settings
        self.max_display_words = 10  # Show up to 10 words for better context
        self.stream_speed = 150  # ms between words (smooth but not too fast)

        # LLM-style typing
        self.typing_timer = QTimer()
        self.typing_timer.timeout.connect(self._type_next_character)
        self.is_typing = False
        self.current_text = ""
        self.target_text = ""
        self.typing_position = 0

    def start_streaming(self):
        """Start the streaming mode"""
        self.is_streaming = True
        self.setText("Listening...")

    def stop_streaming(self):
        """Stop streaming and show final state"""
        self.is_streaming = False
        self.stream_timer.stop()
        self.typing_timer.stop()
        self.is_typing = False

    def add_words_smooth(self, new_words):
        """Add new words with smooth LLM-style typing effect"""
        if not self.is_streaming:
            return

        if isinstance(new_words, str):
            new_words = new_words.strip().split()

        if not new_words:
            return

        # Enhanced duplicate prevention for chunked transcription
        words_to_add = []
        for word in new_words:
            clean_word = word.strip()
            if clean_word:
                words_to_add.append(clean_word)

        # Smart overlap detection: Only remove overlaps that are clearly from chunking
        if words_to_add and self.word_buffer and len(words_to_add) >= 2:
            # Look for exact sequence matches at the boundary
            buffer_tail = list(self.word_buffer)[-min(3, len(self.word_buffer)):]

            # Only remove if we have an exact match of 2+ consecutive words
            # at the exact boundary (end of buffer = start of new words)
            for overlap_len in range(min(len(buffer_tail), len(words_to_add)), 1, -1):
                if (overlap_len >= 2 and
                    buffer_tail[-overlap_len:] == words_to_add[:overlap_len]):
                    # This looks like chunking overlap, remove it
                    words_to_add = words_to_add[overlap_len:]
                    break

        # Add words with smart duplicate prevention
        for clean_word in words_to_add:
            # Only prevent consecutive duplicates that are exactly the same as the last word
            # This allows legitimate repetition while preventing transcription errors
            if not self.word_buffer or self.word_buffer[-1] != clean_word:
                self.word_buffer.append(clean_word)
            # If it's a duplicate of the last word, skip it (likely transcription error)

        # Start LLM-style typing animation
        self._start_llm_typing()

    def _start_llm_typing(self):
        """Start LLM-style character-by-character typing"""
        if not self.word_buffer:
            return

        # Get words to display - ensure clean separation
        words_to_show = list(self.word_buffer)[-self.max_display_words:]
        new_target_text = " ".join(words_to_show)

        # Only start typing if text actually changed
        if new_target_text != self.target_text:
            self.target_text = new_target_text

            # Check if we can smoothly extend existing text
            can_extend = (self.current_text and
                         self.target_text.startswith(self.current_text) and
                         len(self.target_text) > len(self.current_text))

            if can_extend:
                # Continue from where we left off
                self.typing_position = len(self.current_text)

                # Ensure proper spacing between words
                if (self.typing_position > 0 and
                    self.typing_position < len(self.target_text) and
                    self.current_text[-1] != ' ' and
                    self.target_text[self.typing_position] != ' '):
                    # Add a space for word separation
                    self.current_text += " "
                    self.typing_position += 1
            else:
                # Fresh start - completely new text or words changed
                self.typing_position = 0
                self.current_text = ""

            # Start typing animation if not already running
            if not self.is_typing:
                self.is_typing = True
                self.typing_timer.start(25)  # Fast LLM-like typing (25ms per character)

    def _type_next_character(self):
        """Type next character LLM-style"""
        if self.typing_position >= len(self.target_text):
            # Finished typing
            self.typing_timer.stop()
            self.is_typing = False
            self.current_text = self.target_text
            self.setText(self.current_text)
            return

        # Add next character
        self.typing_position += 1
        self.current_text = self.target_text[:self.typing_position]

        # Show text without cursor (clean typing effect)
        self.setText(self.current_text)

    def _update_display_smooth(self):
        """Update display with smooth streaming effect (fallback)"""
        if not self.word_buffer:
            return

        # Get last N words to display
        words_to_show = list(self.word_buffer)[-self.max_display_words:]
        new_text = " ".join(words_to_show)

        if new_text != self.display_text:
            self.display_text = new_text
            self.setText(self.display_text)

    def set_state_text(self, text):
        """Set state text immediately without animation"""
        self.stop_streaming()
        self.setText(text)
        self.display_text = text

    def clear_display(self):
        """Clear the display"""
        self.word_buffer.clear()
        self.display_text = ""
        self.setText("")


class NonBlockingLoader(QWidget):
    """Non-blocking loader that doesn't freeze the UI"""

    finished = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setGeometry(parent.rect() if parent else self.rect())

        # Semi-transparent background
        self.setStyleSheet("""
            QWidget {
                background: rgba(255, 255, 255, 0.95);
                border: none;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(40)

        # Loading text
        self.loading_label = QLabel("Generating summary...")
        self.loading_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        font = QFont("Segoe UI", 18, QFont.Weight.Light)
        font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 1)
        self.loading_label.setFont(font)

        self.loading_label.setStyleSheet("""
            QLabel {
                color: #666666;
                background: transparent;
            }
        """)

        layout.addWidget(self.loading_label)

        # Animated dots
        self.dots_label = QLabel("●")
        self.dots_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        dots_font = QFont("Segoe UI", 24, QFont.Weight.Light)
        self.dots_label.setFont(dots_font)
        self.dots_label.setStyleSheet("""
            QLabel {
                color: #333333;
                background: transparent;
            }
        """)

        layout.addWidget(self.dots_label)

        # Animation timer for dots
        self.dots_timer = QTimer()
        self.dots_timer.timeout.connect(self._animate_dots)
        self.dots_count = 1

        # Progress timer
        self.progress_timer = QTimer()
        self.progress_timer.timeout.connect(self._update_progress)
        self.progress_steps = [
            "Analyzing transcript...",
            "Extracting key points...",
            "Generating summary...",
            "Finalizing content..."
        ]
        self.current_step = 0

        self.hide()

    def show_loading(self):
        """Show the non-blocking loader"""
        self.current_step = 0
        self.dots_count = 1
        self.loading_label.setText(self.progress_steps[0])
        self.dots_label.setText("●")

        # Start animations
        self.dots_timer.start(500)  # Dots every 500ms
        self.progress_timer.start(2000)  # Step every 2 seconds

        self.show()
        self.raise_()

    def hide_loading(self):
        """Hide the loader"""
        self.dots_timer.stop()
        self.progress_timer.stop()
        self.hide()

    def _animate_dots(self):
        """Animate the loading dots"""
        dots = "●" * self.dots_count
        self.dots_label.setText(dots)

        self.dots_count += 1
        if self.dots_count > 3:
            self.dots_count = 1

    def _update_progress(self):
        """Update progress text"""
        self.current_step += 1
        if self.current_step < len(self.progress_steps):
            self.loading_label.setText(self.progress_steps[self.current_step])
        else:
            # Cycle back to first step
            self.current_step = 0
            self.loading_label.setText(self.progress_steps[0])

    def resizeEvent(self, event):
        """Handle parent resize"""
        if self.parent():
            self.setGeometry(self.parent().rect())
        super().resizeEvent(event)


class ImprovedDropdown(QWidget):
    """Improved dropdown with proper width and cleaned device names"""

    currentTextChanged = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.setFixedSize(280, 40)  # Wider to fit device names

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        from PyQt6.QtWidgets import QComboBox
        self.combo = QComboBox()
        self.combo.setFixedSize(280, 40)

        self.combo.setStyleSheet("""
            QComboBox {
                background: transparent;
                border: 1px solid #333333;
                border-radius: 20px;
                padding: 8px 15px;
                font-family: 'Segoe UI';
                font-size: 12px;
                font-weight: 300;
                color: #000000;
            }
            QComboBox:hover {
                border: 1px solid #666666;
            }
            QComboBox:focus {
                border: 1px solid #000000;
                outline: none;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
            QComboBox::down-arrow {
                width: 0;
                height: 0;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 4px solid #333333;
                margin-right: 15px;
            }
            QComboBox QAbstractItemView {
                background: white;
                border: 1px solid #333333;
                border-radius: 10px;
                padding: 8px;
                font-size: 12px;
                selection-background-color: #f5f5f5;
                selection-color: #000000;
                outline: none;
                min-width: 300px;
            }
            QComboBox QAbstractItemView::item {
                height: 32px;
                padding: 8px 12px;
                border: none;
                border-radius: 6px; /* Added for smoother hover effect */
            }
            QComboBox QAbstractItemView::item:hover {
                background-color: #f0f0f0;
            }
        """)

        layout.addWidget(self.combo)

        # Connect signals
        self.combo.currentTextChanged.connect(self.currentTextChanged.emit)

    def addItems(self, items):
        """Add items with cleaned names"""
        cleaned_items = []
        for item in items:
            # Remove [mic], [array], and other prefixes
            cleaned = item
            prefixes_to_remove = ['[mic]', '[array]', '[Mic]', '[Array]', '[MIC]', '[ARRAY]']
            for prefix in prefixes_to_remove:
                if cleaned.startswith(prefix):
                    cleaned = cleaned[len(prefix):].strip()

            # Also remove parenthetical device type indicators at the start
            if cleaned.startswith('(') and ')' in cleaned:
                paren_end = cleaned.find(')')
                if paren_end < 20:  # Only if it's likely a device type
                    cleaned = cleaned[paren_end + 1:].strip()

            cleaned_items.append(cleaned)

        self.combo.addItems(cleaned_items)

    def addItem(self, item):
        """Add single item with cleaned name"""
        self.addItems([item])

    def currentText(self):
        """Get current text"""
        return self.combo.currentText()

    def setCurrentIndex(self, index):
        """Set current index"""
        self.combo.setCurrentIndex(index)

    def setEnabled(self, enabled):
        """Set enabled state"""
        self.combo.setEnabled(enabled)
        super().setEnabled(enabled)