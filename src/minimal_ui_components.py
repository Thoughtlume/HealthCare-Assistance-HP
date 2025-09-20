"""
Minimal UI Components for Thought Lume
Clean, elegant components with black and white design
"""

from PyQt6.QtWidgets import (QWidget, QLabel, QComboBox, QPushButton, QVBoxLayout,
                            QHBoxLayout, QGraphicsOpacityEffect, QScrollArea)
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QRect, pyqtProperty
from PyQt6.QtGui import QFont, QPalette, QColor, QPainter, QPen, QBrush
import math


class AnimatedLabel(QLabel):
    """Label with smooth animations"""

    def __init__(self, text=""):
        super().__init__(text)
        self.opacity_effect = QGraphicsOpacityEffect()
        self.setGraphicsEffect(self.opacity_effect)

        self.fade_animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_animation.setDuration(400)
        self.fade_animation.setEasingCurve(QEasingCurve.Type.OutCubic)

    def fade_in(self):
        """Fade in animation"""
        self.fade_animation.setStartValue(0.0)
        self.fade_animation.setEndValue(1.0)
        self.fade_animation.start()

    def fade_out(self):
        """Fade out animation"""
        self.fade_animation.setStartValue(1.0)
        self.fade_animation.setEndValue(0.0)
        self.fade_animation.start()

    def fade_to_text(self, new_text):
        """Fade out, change text, fade in"""
        try:
            self.fade_animation.finished.disconnect()
        except TypeError:
            pass  # No connections to disconnect
        self.fade_animation.setStartValue(1.0)
        self.fade_animation.setEndValue(0.0)
        self.fade_animation.finished.connect(lambda: self._change_and_fade_in(new_text))
        self.fade_animation.start()

    def _change_and_fade_in(self, text):
        """Internal method to change text and fade back in"""
        self.setText(text)
        self.fade_animation.setStartValue(0.0)
        self.fade_animation.setEndValue(1.0)
        self.fade_animation.start()


class MinimalDropdown(QComboBox):
    """Ultra-minimal dropdown for device selection"""

    def __init__(self):
        super().__init__()
        self.setFixedSize(220, 40)
        self.setStyleSheet("""
            QComboBox {
                background: transparent;
                border: 1px solid #333333;
                border-radius: 20px;
                padding: 8px 15px;
                font-family: 'Segoe UI', 'SF Pro Display', 'Helvetica Neue', Arial, sans-serif;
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
            }
            QComboBox QAbstractItemView::item {
                height: 32px;
                padding: 8px 12px;
                border: none;
            }
            QComboBox QAbstractItemView::item:hover {
                background-color: #f0f0f0;
            }
        """)


class LargeTextDisplay(AnimatedLabel):
    """Large text display for 3-word transcription with animations"""

    def __init__(self):
        super().__init__()
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setWordWrap(True)
        self.current_words = []
        self.setMinimumHeight(400)

        # Set up large font
        font = QFont("Segoe UI", 72, QFont.Weight.ExtraLight)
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

    def update_text_animated(self, words):
        """Update display with new words (max 3) with animation"""
        if len(words) > 3:
            words = words[-3:]  # Keep only last 3 words

        self.current_words = words
        display_text = " ".join(words)

        if display_text != self.text():
            self.fade_to_text(display_text)

    def set_state_text(self, text, animated=True):
        """Set state text (Ready, Listening, etc.)"""
        if animated:
            self.fade_to_text(text)
        else:
            self.setText(text)


class PulseLoader(QWidget):
    """Elegant pulsing loader animation"""

    def __init__(self, size=80):
        super().__init__()
        self.setFixedSize(size, size)
        self.size = size
        self.pulse_value = 0
        self.timer = QTimer()
        self.timer.timeout.connect(self.animate_pulse)

    def start_animation(self):
        """Start the pulsing animation"""
        self.timer.start(50)  # 20 FPS
        self.show()

    def stop_animation(self):
        """Stop the pulsing animation"""
        self.timer.stop()
        self.hide()

    def animate_pulse(self):
        """Animate the pulse effect"""
        self.pulse_value += 0.15
        if self.pulse_value >= 2 * math.pi:
            self.pulse_value = 0
        self.update()

    def paintEvent(self, event):
        """Custom paint for pulsing circle"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        center = self.size // 2
        # Create pulsing effect
        radius = 8 + 4 * math.sin(self.pulse_value)
        opacity = 0.3 + 0.4 * math.sin(self.pulse_value)

        # Draw main dot - convert to integers
        brush = QBrush(QColor(0, 0, 0, int(255 * opacity)))
        painter.setBrush(brush)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(int(center - radius), int(center - radius),
                          int(radius * 2), int(radius * 2))

        # Draw outer ring - convert to integers
        pen = QPen(QColor(0, 0, 0, int(255 * opacity * 0.5)), 2)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        outer_radius = 15 + 8 * math.sin(self.pulse_value + math.pi/4)
        painter.drawEllipse(int(center - outer_radius), int(center - outer_radius),
                          int(outer_radius * 2), int(outer_radius * 2))


class SummaryOverlay(QWidget):
    """Overlay for displaying summary with elegant animation"""

    def __init__(self, parent):
        super().__init__(parent)
        # Leave space at the top for the Start Over button and dropdown (80px)
        parent_rect = parent.rect()
        adjusted_rect = parent_rect.adjusted(0, 80, 0, 0)  # Move down 80px from top
        self.setGeometry(adjusted_rect)

        self.setStyleSheet("""
            QWidget {
                background: rgba(255, 255, 255, 0.99);
                border: none;
                border-radius: 10px;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(60, 40, 60, 60)  # Reduced top margin since we moved the widget down
        layout.setSpacing(40)

        # Loading animation container
        loading_container = QWidget()
        loading_layout = QHBoxLayout(loading_container)
        loading_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.loading_animation = PulseLoader(100)
        loading_layout.addWidget(self.loading_animation)

        layout.addWidget(loading_container)

        # Status text (for loading state) - use simple QLabel to avoid conflicts
        self.status_text = QLabel()
        self.status_text.setAlignment(Qt.AlignmentFlag.AlignCenter)

        status_font = QFont("Segoe UI", 18, QFont.Weight.Light)
        status_font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 1)
        self.status_text.setFont(status_font)

        self.status_text.setStyleSheet("""
            QLabel {
                color: #666666;
                background: transparent;
            }
        """)

        layout.addWidget(self.status_text)

        # Scrollable summary text container
        self.summary_scroll = QScrollArea()
        self.summary_scroll.setWidgetResizable(True)
        self.summary_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.summary_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        # Summary text - use simple QLabel to avoid animation conflicts
        self.summary_text = QLabel()
        self.summary_text.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.summary_text.setWordWrap(True)
        self.summary_text.setMargin(20)

        summary_font = QFont("Segoe UI", 16, QFont.Weight.Normal)
        summary_font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 0.5)
        self.summary_text.setFont(summary_font)

        self.summary_text.setStyleSheet("""
            QLabel {
                color: #000000;
                background: transparent;
                line-height: 1.6;
                padding: 20px;
            }
        """)

        # Set the label as the scroll area's widget
        self.summary_scroll.setWidget(self.summary_text)

        # Style the scroll area
        self.summary_scroll.setStyleSheet("""
            QScrollArea {
                border: 1px solid #e0e0e0;
                border-radius: 10px;
                background: rgba(250, 250, 250, 0.8);
            }
            QScrollBar:vertical {
                background: #f0f0f0;
                width: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background: #c0c0c0;
                border-radius: 6px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background: #a0a0a0;
            }
        """)

        layout.addWidget(self.summary_scroll)

        # No Close button - only Start Over button in top section

        # Initially hidden
        self.hide()

        # Overlay animations
        self.opacity_effect = QGraphicsOpacityEffect()
        self.setGraphicsEffect(self.opacity_effect)

        self.show_animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.show_animation.setDuration(500)
        self.show_animation.setEasingCurve(QEasingCurve.Type.OutCubic)

    def show_loading(self):
        """Show loading state with animation"""
        self.summary_text.setText("")
        self.summary_scroll.hide()  # Hide summary scroll area during loading
        self.status_text.setText("Generating summary...")
        self.status_text.show()
        self.loading_animation.start_animation()

        # Animate in
        self.show()
        self.raise_()
        self.show_animation.setStartValue(0.0)
        self.show_animation.setEndValue(1.0)
        self.show_animation.start()

    def show_summary(self, summary_text):
        """Show the generated summary with animation"""
        self.loading_animation.stop_animation()
        self.status_text.hide()

        # Show summary immediately without fade animation to avoid QPainter conflicts
        self.summary_text.setText(summary_text)
        self.summary_scroll.show()  # Show the scroll area instead of just the label

    def hide_with_animation(self):
        """Hide overlay with animation"""
        try:
            self.show_animation.finished.disconnect()
        except TypeError:
            pass
        self.show_animation.setStartValue(1.0)
        self.show_animation.setEndValue(0.0)
        self.show_animation.finished.connect(self.hide)
        self.show_animation.start()

    def resizeEvent(self, event):
        """Handle parent resize"""
        if self.parent():
            # Maintain space at the top for Start Over button and dropdown
            parent_rect = self.parent().rect()
            adjusted_rect = parent_rect.adjusted(0, 80, 0, 0)  # Move down 80px from top
            self.setGeometry(adjusted_rect)
        super().resizeEvent(event)


class MinimalButton(QPushButton):
    """Minimal control button with hover animations"""

    def __init__(self, text, primary=False, size="normal"):
        super().__init__(text)

        # Set size
        if size == "large":
            self.setFixedSize(140, 60)
            font_size = 16
        else:
            self.setFixedSize(120, 50)
            font_size = 14

        # Create hover effect
        self.opacity_effect = QGraphicsOpacityEffect()
        self.setGraphicsEffect(self.opacity_effect)

        self.hover_animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.hover_animation.setDuration(200)
        self.hover_animation.setEasingCurve(QEasingCurve.Type.OutCubic)

        if primary:
            self.setStyleSheet(f"""
                QPushButton {{
                    background: #FF4500;
                    color: white;
                    border: 2px solid #FF4500;
                    border-radius: 25px;
                    font-family: 'Segoe UI';
                    font-size: {font_size}px;
                    font-weight: 500;
                    padding: 2px;
                }}
                QPushButton:hover {{
                    background: #FF3300;
                    border: 2px solid #FF3300;
                }}
                QPushButton:pressed {{
                    background: #E63900;
                    border: 2px solid #E63900;
                }}
                QPushButton:disabled {{
                    background: #cccccc;
                    color: #888888;
                    border: 2px solid #cccccc;
                }}
            """)
        else:
            self.setStyleSheet(f"""
                QPushButton {{
                    background: transparent;
                    color: #000000;
                    border: 1px solid #000000;
                    border-radius: 25px;
                    font-family: 'Segoe UI';
                    font-size: {font_size}px;
                    font-weight: 400;
                }}
                QPushButton:disabled {{
                    border-color: #cccccc;
                    color: #888888;
                }}
            """)

    def enterEvent(self, event):
        """Handle mouse enter"""
        self.hover_animation.setStartValue(1.0)
        self.hover_animation.setEndValue(0.8)
        self.hover_animation.start()
        super().enterEvent(event)

    def leaveEvent(self, event):
        """Handle mouse leave"""
        self.hover_animation.setStartValue(0.8)
        self.hover_animation.setEndValue(1.0)
        self.hover_animation.start()
        super().leaveEvent(event)


class StatusDot(QWidget):
    """Minimal status indicator"""

    def __init__(self, size=12):
        super().__init__()
        self.setFixedSize(size + 4, size + 4)
        self.dot_size = size
        self.status = "idle"  # idle, listening, processing

        # Pulse animation for active states
        self.pulse_value = 0
        self.pulse_timer = QTimer()
        self.pulse_timer.timeout.connect(self.animate)

    def set_status(self, status):
        """Set status: idle, listening, processing"""
        self.status = status

        if status in ["listening", "processing"]:
            self.pulse_timer.start(50)
        else:
            self.pulse_timer.stop()

        self.update()

    def animate(self):
        """Animate the status dot"""
        self.pulse_value += 0.2
        if self.pulse_value >= 2 * math.pi:
            self.pulse_value = 0
        self.update()

    def paintEvent(self, event):
        """Paint the status dot"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        center = self.dot_size // 2 + 2
        radius = self.dot_size // 2

        if self.status == "idle":
            color = QColor(200, 200, 200)
            opacity = 1.0
        elif self.status == "listening":
            color = QColor(0, 150, 0)
            opacity = 0.7 + 0.3 * math.sin(self.pulse_value)
        elif self.status == "processing":
            color = QColor(255, 150, 0)
            opacity = 0.7 + 0.3 * math.sin(self.pulse_value)
        else:
            color = QColor(100, 100, 100)
            opacity = 1.0

        brush = QBrush(QColor(color.red(), color.green(), color.blue(), int(255 * opacity)))
        painter.setBrush(brush)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(int(center - radius), int(center - radius),
                          int(radius * 2), int(radius * 2))