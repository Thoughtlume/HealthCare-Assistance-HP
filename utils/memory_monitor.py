#!/usr/bin/env python3
"""
Memory monitoring utilities for 8GB VRAM constraint optimization
"""

import torch
import psutil
import logging
import gc
from typing import Dict, Optional

class MemoryMonitor:
    """Monitor and optimize memory usage for 8GB VRAM constraint"""

    def __init__(self):
        self.vram_limit_gb = 8.0
        self.ram_limit_gb = 16.0

    def get_gpu_memory_info(self) -> Dict[str, float]:
        """Get current GPU memory usage"""
        if not torch.cuda.is_available():
            return {"total": 0, "used": 0, "free": 0, "percentage": 0}

        try:
            # Get GPU memory info
            gpu_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)  # GB
            allocated = torch.cuda.memory_allocated(0) / (1024**3)  # GB
            cached = torch.cuda.memory_reserved(0) / (1024**3)  # GB
            free = gpu_memory - cached

            return {
                "total": gpu_memory,
                "allocated": allocated,
                "cached": cached,
                "free": free,
                "percentage": (cached / gpu_memory) * 100
            }
        except Exception as e:
            logging.error(f"Error getting GPU memory info: {e}")
            return {"total": 0, "used": 0, "free": 0, "percentage": 0}

    def get_ram_memory_info(self) -> Dict[str, float]:
        """Get current RAM memory usage"""
        try:
            memory = psutil.virtual_memory()
            return {
                "total": memory.total / (1024**3),  # GB
                "used": memory.used / (1024**3),    # GB
                "free": memory.available / (1024**3),  # GB
                "percentage": memory.percent
            }
        except Exception as e:
            logging.error(f"Error getting RAM memory info: {e}")
            return {"total": 0, "used": 0, "free": 0, "percentage": 0}

    def optimize_memory(self) -> bool:
        """Optimize memory usage"""
        try:
            # Force garbage collection
            gc.collect()

            # Clear GPU cache if available
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
                torch.cuda.synchronize()

            logging.info("Memory optimization completed")
            return True
        except Exception as e:
            logging.error(f"Error optimizing memory: {e}")
            return False

    def check_memory_constraints(self) -> Dict[str, bool]:
        """Check if memory usage is within constraints"""
        gpu_info = self.get_gpu_memory_info()
        ram_info = self.get_ram_memory_info()

        return {
            "vram_ok": gpu_info["percentage"] < 95,  # Allow 95% usage
            "ram_ok": ram_info["percentage"] < 90,   # Allow 90% usage
            "vram_available": gpu_info["free"] > 0.5,  # At least 500MB free
            "ram_available": ram_info["free"] > 2.0    # At least 2GB free
        }

    def log_memory_status(self, context: str = ""):
        """Log current memory status"""
        gpu_info = self.get_gpu_memory_info()
        ram_info = self.get_ram_memory_info()

        logging.info(f"Memory Status {context}:")
        logging.info(f"  GPU: {gpu_info['cached']:.2f}GB / {gpu_info['total']:.2f}GB ({gpu_info['percentage']:.1f}%)")
        logging.info(f"  RAM: {ram_info['used']:.2f}GB / {ram_info['total']:.2f}GB ({ram_info['percentage']:.1f}%)")

    def suggest_optimization(self) -> Optional[str]:
        """Suggest memory optimization strategies"""
        constraints = self.check_memory_constraints()
        suggestions = []

        if not constraints["vram_ok"]:
            suggestions.append("VRAM usage high - consider using CPU inference for summarization")

        if not constraints["ram_ok"]:
            suggestions.append("RAM usage high - close other applications")

        if not constraints["vram_available"]:
            suggestions.append("Low VRAM available - enable model unloading between tasks")

        if not constraints["ram_available"]:
            suggestions.append("Low RAM available - reduce audio buffer size")

        return "; ".join(suggestions) if suggestions else None

# Global memory monitor instance
memory_monitor = MemoryMonitor()

def log_memory_usage(context: str = ""):
    """Convenience function to log memory usage"""
    memory_monitor.log_memory_status(context)

def optimize_memory():
    """Convenience function to optimize memory"""
    return memory_monitor.optimize_memory()

def check_memory_ok() -> bool:
    """Check if memory usage is within acceptable limits"""
    constraints = memory_monitor.check_memory_constraints()
    return all(constraints.values())