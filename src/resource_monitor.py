#!/usr/bin/env python3
"""
Resource Monitor - Real-time GPU/CPU/Memory monitoring for Thought Lume
Provides minimalist system resource tracking with VRAM management
"""

import logging
import psutil
import torch
from PyQt6.QtCore import QObject, QTimer, pyqtSignal
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel
from PyQt6.QtGui import QFont


class ResourceMonitor(QObject):
    """Monitor system resources and GPU memory usage"""

    # Signals for resource updates
    gpu_usage_changed = pyqtSignal(float)  # GPU utilization %
    vram_usage_changed = pyqtSignal(float, float)  # used_gb, total_gb
    cpu_usage_changed = pyqtSignal(float)  # CPU utilization %
    memory_usage_changed = pyqtSignal(float, float)  # used_gb, total_gb
    vram_warning = pyqtSignal(str)  # Warning message

    def __init__(self, update_interval=1000):
        super().__init__()
        self.update_interval = update_interval
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_resources)

        # VRAM thresholds
        self.vram_warning_threshold = 0.85  # 85%
        self.vram_critical_threshold = 0.95  # 95%

        # Cache for GPU info
        self.cuda_available = torch.cuda.is_available()
        self.gpu_count = torch.cuda.device_count() if self.cuda_available else 0
        self.total_vram_gb = 0

        if self.cuda_available:
            try:
                # Get total VRAM for primary GPU
                self.total_vram_gb = torch.cuda.get_device_properties(0).total_memory / (1024**3)
                logging.info(f"GPU detected: {torch.cuda.get_device_name(0)}")
                logging.info(f"Total VRAM: {self.total_vram_gb:.1f} GB")
            except Exception as e:
                logging.warning(f"Could not get GPU properties: {e}")
                self.cuda_available = False

    def start_monitoring(self):
        """Start resource monitoring"""
        self.timer.start(self.update_interval)
        logging.info("Resource monitoring started")

    def stop_monitoring(self):
        """Stop resource monitoring"""
        self.timer.stop()
        logging.info("Resource monitoring stopped")

    def update_resources(self):
        """Update all resource metrics"""
        try:
            # CPU Usage
            cpu_percent = psutil.cpu_percent(interval=None)
            self.cpu_usage_changed.emit(cpu_percent)

            # System Memory
            memory = psutil.virtual_memory()
            memory_used_gb = memory.used / (1024**3)
            memory_total_gb = memory.total / (1024**3)
            self.memory_usage_changed.emit(memory_used_gb, memory_total_gb)

            # GPU Resources
            if self.cuda_available:
                self._update_gpu_resources()

        except Exception as e:
            logging.error(f"Error updating resources: {e}")

    def _update_gpu_resources(self):
        """Update GPU-specific resources"""
        try:
            # VRAM Usage
            vram_used_bytes = torch.cuda.memory_allocated(0)
            vram_used_gb = vram_used_bytes / (1024**3)

            self.vram_usage_changed.emit(vram_used_gb, self.total_vram_gb)

            # Check VRAM thresholds
            vram_usage_ratio = vram_used_gb / self.total_vram_gb if self.total_vram_gb > 0 else 0

            if vram_usage_ratio >= self.vram_critical_threshold:
                self.vram_warning.emit(f"🔴 VRAM Critical: {vram_used_gb:.1f}GB/{self.total_vram_gb:.1f}GB")
            elif vram_usage_ratio >= self.vram_warning_threshold:
                self.vram_warning.emit(f"🟡 VRAM High: {vram_used_gb:.1f}GB/{self.total_vram_gb:.1f}GB")

            # GPU Utilization (estimate based on VRAM usage for now)
            # Note: Getting actual GPU utilization requires nvidia-ml-py
            gpu_util_estimate = min(100.0, vram_usage_ratio * 100)
            self.gpu_usage_changed.emit(gpu_util_estimate)

        except Exception as e:
            logging.error(f"Error updating GPU resources: {e}")

    def get_memory_stats(self):
        """Get detailed memory statistics"""
        stats = {
            'cpu_available': True,
            'gpu_available': self.cuda_available,
            'cpu_percent': 0,
            'memory_used_gb': 0,
            'memory_total_gb': 0,
            'vram_used_gb': 0,
            'vram_total_gb': self.total_vram_gb,
            'gpu_percent': 0
        }

        try:
            # CPU and RAM
            stats['cpu_percent'] = psutil.cpu_percent(interval=None)
            memory = psutil.virtual_memory()
            stats['memory_used_gb'] = memory.used / (1024**3)
            stats['memory_total_gb'] = memory.total / (1024**3)

            # GPU
            if self.cuda_available:
                vram_used_bytes = torch.cuda.memory_allocated(0)
                stats['vram_used_gb'] = vram_used_bytes / (1024**3)
                stats['gpu_percent'] = min(100.0, (stats['vram_used_gb'] / self.total_vram_gb) * 100)

        except Exception as e:
            logging.error(f"Error getting memory stats: {e}")

        return stats

    def force_gpu_cleanup(self):
        """Force GPU memory cleanup"""
        if self.cuda_available:
            try:
                torch.cuda.empty_cache()
                torch.cuda.synchronize()
                logging.info("GPU memory cleanup completed")
            except Exception as e:
                logging.error(f"GPU cleanup failed: {e}")


class ResourceWidget(QWidget):
    """Minimalist resource display widget"""

    def __init__(self, resource_monitor):
        super().__init__()
        self.resource_monitor = resource_monitor
        self.setup_ui()
        self.connect_signals()

    def setup_ui(self):
        """Setup minimalist resource display"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(5, 2, 5, 2)
        layout.setSpacing(10)

        # Compact font
        font = QFont("Consolas", 9)

        # Status indicator
        self.status_label = QLabel("🟢")
        layout.addWidget(self.status_label)

        # GPU usage
        self.gpu_label = QLabel("GPU: --")
        self.gpu_label.setFont(font)
        layout.addWidget(self.gpu_label)

        # VRAM usage
        self.vram_label = QLabel("VRAM: --")
        self.vram_label.setFont(font)
        layout.addWidget(self.vram_label)

        # CPU usage
        self.cpu_label = QLabel("CPU: --")
        self.cpu_label.setFont(font)
        layout.addWidget(self.cpu_label)

        # Stretch to push everything left
        layout.addStretch()

        # Set style
        self.setStyleSheet("""
            QWidget {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 4px;
            }
            QLabel {
                color: #495057;
                background: transparent;
                border: none;
            }
        """)

    def connect_signals(self):
        """Connect to resource monitor signals"""
        self.resource_monitor.gpu_usage_changed.connect(self.update_gpu_usage)
        self.resource_monitor.vram_usage_changed.connect(self.update_vram_usage)
        self.resource_monitor.cpu_usage_changed.connect(self.update_cpu_usage)
        self.resource_monitor.vram_warning.connect(self.handle_vram_warning)

    def update_gpu_usage(self, usage_percent):
        """Update GPU usage display"""
        if usage_percent >= 80:
            self.gpu_label.setText(f"GPU: {usage_percent:.0f}%")
            self.gpu_label.setStyleSheet("color: #dc3545;")  # Red
        elif usage_percent >= 60:
            self.gpu_label.setText(f"GPU: {usage_percent:.0f}%")
            self.gpu_label.setStyleSheet("color: #fd7e14;")  # Orange
        else:
            self.gpu_label.setText(f"GPU: {usage_percent:.0f}%")
            self.gpu_label.setStyleSheet("color: #28a745;")  # Green

    def update_vram_usage(self, used_gb, total_gb):
        """Update VRAM usage display"""
        usage_percent = (used_gb / total_gb * 100) if total_gb > 0 else 0

        if usage_percent >= 95:
            self.vram_label.setText(f"VRAM: {used_gb:.1f}GB")
            self.vram_label.setStyleSheet("color: #dc3545; font-weight: bold;")  # Red
            self.status_label.setText("🔴")
        elif usage_percent >= 85:
            self.vram_label.setText(f"VRAM: {used_gb:.1f}GB")
            self.vram_label.setStyleSheet("color: #fd7e14;")  # Orange
            self.status_label.setText("🟡")
        else:
            self.vram_label.setText(f"VRAM: {used_gb:.1f}GB")
            self.vram_label.setStyleSheet("color: #28a745;")  # Green
            self.status_label.setText("🟢")

    def update_cpu_usage(self, usage_percent):
        """Update CPU usage display"""
        if usage_percent >= 80:
            self.cpu_label.setText(f"CPU: {usage_percent:.0f}%")
            self.cpu_label.setStyleSheet("color: #dc3545;")  # Red
        elif usage_percent >= 60:
            self.cpu_label.setText(f"CPU: {usage_percent:.0f}%")
            self.cpu_label.setStyleSheet("color: #fd7e14;")  # Orange
        else:
            self.cpu_label.setText(f"CPU: {usage_percent:.0f}%")
            self.cpu_label.setStyleSheet("color: #28a745;")  # Green

    def handle_vram_warning(self, message):
        """Handle VRAM warning messages"""
        logging.warning(message)
        # Could emit signal to main window to show notification

    def set_mode(self, mode):
        """Set the current operating mode"""
        mode_text = {
            'idle': '⚪ Idle',
            'transcribing': '🔴 Transcribing',
            'summarizing': '🟠 Summarizing',
            'loading': '🔄 Loading'
        }.get(mode, '⚪ Unknown')

        # Update tooltip or additional display if needed
        self.setToolTip(f"Mode: {mode_text}")