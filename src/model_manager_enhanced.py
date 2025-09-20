#!/usr/bin/env python3
"""
Enhanced Model Manager - Smart GPU memory management and model offloading
Handles dynamic model loading/unloading based on current operation mode
"""

import logging
import torch
import gc
from PyQt6.QtCore import QObject, pyqtSignal
from typing import Optional, Dict, Any
from enum import Enum


class ModelState(Enum):
    """Model loading states"""
    UNLOADED = "unloaded"
    LOADING = "loading"
    LOADED_GPU = "loaded_gpu"
    LOADED_CPU = "loaded_cpu"
    OFFLOADING = "offloading"
    ERROR = "error"


class OperationMode(Enum):
    """Application operation modes"""
    IDLE = "idle"
    TRANSCRIBING = "transcribing"
    SUMMARIZING = "summarizing"
    SWITCHING = "switching"


class SmartModelManager(QObject):
    """Manages model loading/offloading based on VRAM usage and operation mode"""

    # Signals for UI updates
    model_loading_started = pyqtSignal(str, str)  # model_name, operation
    model_loading_progress = pyqtSignal(str, int)  # model_name, percentage
    model_loading_completed = pyqtSignal(str, str)  # model_name, device
    model_offloading_started = pyqtSignal(str)  # model_name
    model_offloading_completed = pyqtSignal(str)  # model_name
    mode_changed = pyqtSignal(str)  # new_mode
    memory_warning = pyqtSignal(str)  # warning_message

    def __init__(self, vram_threshold_gb=2.0):
        super().__init__()
        self.vram_threshold_gb = vram_threshold_gb
        self.current_mode = OperationMode.IDLE

        # Model states tracking
        self.model_states: Dict[str, ModelState] = {
            'whisper': ModelState.UNLOADED,
            'summarizer': ModelState.UNLOADED
        }

        # Model references
        self.models: Dict[str, Any] = {
            'whisper': None,
            'summarizer': None
        }

        # Device assignments for current mode
        self.device_assignments: Dict[str, str] = {
            'whisper': 'cuda',
            'summarizer': 'cuda'
        }

        # CUDA availability
        self.cuda_available = torch.cuda.is_available()
        if self.cuda_available:
            self.total_vram_gb = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            logging.info(f"CUDA available. Total VRAM: {self.total_vram_gb:.1f} GB")
        else:
            self.total_vram_gb = 0
            logging.warning("CUDA not available - using CPU only")

    def get_current_vram_usage(self) -> float:
        """Get current VRAM usage in GB"""
        if not self.cuda_available:
            return 0.0
        try:
            return torch.cuda.memory_allocated(0) / (1024**3)
        except Exception as e:
            logging.error(f"Failed to get VRAM usage: {e}")
            return 0.0

    def can_load_on_gpu(self, estimated_size_gb: float) -> bool:
        """Check if we can load a model on GPU given its estimated size"""
        if not self.cuda_available:
            return False

        current_usage = self.get_current_vram_usage()
        available_vram = self.total_vram_gb - current_usage

        # Reserve some memory for operations
        safety_margin = 0.5  # GB
        return (available_vram - safety_margin) >= estimated_size_gb

    def switch_mode(self, new_mode: OperationMode):
        """Switch operation mode and manage model loading accordingly"""
        if self.current_mode == new_mode:
            return

        old_mode = self.current_mode
        self.current_mode = new_mode
        self.mode_changed.emit(new_mode.value)

        logging.info(f"Switching mode: {old_mode.value} -> {new_mode.value}")

        # Define optimal device assignments for each mode
        if new_mode == OperationMode.TRANSCRIBING:
            # Prioritize Whisper on GPU, move Summarizer to CPU if needed
            self._setup_transcription_mode()
        elif new_mode == OperationMode.SUMMARIZING:
            # Prioritize Summarizer on GPU, move Whisper to CPU
            self._setup_summarization_mode()
        elif new_mode == OperationMode.IDLE:
            # Move both to CPU to free VRAM
            self._setup_idle_mode()

    def _setup_transcription_mode(self):
        """Configure models for transcription priority"""
        logging.info("Setting up transcription mode")

        # Check if we need to offload summarizer
        whisper_size_gb = 6.0  # Estimated Whisper Turbo size

        if not self.can_load_on_gpu(whisper_size_gb):
            # Offload summarizer first
            self._offload_model_to_cpu('summarizer')

        # Ensure Whisper is on GPU
        self.device_assignments['whisper'] = 'cuda' if self.can_load_on_gpu(whisper_size_gb) else 'cpu'
        self.device_assignments['summarizer'] = 'cpu'

    def _setup_summarization_mode(self):
        """Configure models for summarization priority"""
        logging.info("Setting up summarization mode")

        # Move Whisper to CPU to free VRAM for Summarizer
        self._offload_model_to_cpu('whisper')

        # Summarizer size with 4-bit quantization
        summarizer_size_gb = 1.0  # Estimated Gemma-3-1B with 4-bit quant

        self.device_assignments['whisper'] = 'cpu'
        self.device_assignments['summarizer'] = 'cuda' if self.can_load_on_gpu(summarizer_size_gb) else 'cpu'

    def _setup_idle_mode(self):
        """Configure models for idle state (minimal VRAM usage)"""
        logging.info("Setting up idle mode")

        # Move both models to CPU or unload
        self.device_assignments['whisper'] = 'cpu'
        self.device_assignments['summarizer'] = 'cpu'

    def _offload_model_to_cpu(self, model_name: str):
        """Offload a specific model to CPU"""
        if model_name not in self.models or self.models[model_name] is None:
            return

        if self.model_states[model_name] == ModelState.LOADED_GPU:
            self.model_offloading_started.emit(model_name)

            try:
                # Move model to CPU
                if hasattr(self.models[model_name], 'cpu'):
                    self.models[model_name] = self.models[model_name].cpu()
                elif hasattr(self.models[model_name], 'model') and hasattr(self.models[model_name].model, 'cpu'):
                    self.models[model_name].model = self.models[model_name].model.cpu()

                self.model_states[model_name] = ModelState.LOADED_CPU
                self.device_assignments[model_name] = 'cpu'

                # Force GPU cleanup
                self._force_gpu_cleanup()

                self.model_offloading_completed.emit(model_name)
                logging.info(f"Successfully offloaded {model_name} to CPU")

            except Exception as e:
                logging.error(f"Failed to offload {model_name}: {e}")
                self.model_states[model_name] = ModelState.ERROR

    def load_model_with_management(self, model_name: str, model_loader_func, estimated_size_gb: float):
        """Load a model with intelligent GPU memory management"""
        if self.model_states[model_name] == ModelState.LOADING:
            logging.warning(f"Model {model_name} is already loading")
            return None

        self.model_states[model_name] = ModelState.LOADING
        self.model_loading_started.emit(model_name, "Loading")

        try:
            # Determine target device
            target_device = self.device_assignments.get(model_name, 'cuda')

            # Check if we need to free VRAM
            if target_device == 'cuda' and not self.can_load_on_gpu(estimated_size_gb):
                logging.warning(f"Insufficient VRAM for {model_name} on GPU, falling back to CPU")
                target_device = 'cpu'
                self.device_assignments[model_name] = 'cpu'

            # Load the model
            self.model_loading_progress.emit(model_name, 50)
            model = model_loader_func(target_device)

            if model is not None:
                self.models[model_name] = model
                self.model_states[model_name] = ModelState.LOADED_GPU if target_device == 'cuda' else ModelState.LOADED_CPU
                self.model_loading_completed.emit(model_name, target_device)
                logging.info(f"Successfully loaded {model_name} on {target_device}")
                return model
            else:
                raise Exception("Model loader returned None")

        except Exception as e:
            logging.error(f"Failed to load {model_name}: {e}")
            self.model_states[model_name] = ModelState.ERROR

            # Try CPU fallback if GPU failed
            if self.device_assignments[model_name] == 'cuda':
                logging.info(f"Trying CPU fallback for {model_name}")
                try:
                    model = model_loader_func('cpu')
                    if model is not None:
                        self.models[model_name] = model
                        self.model_states[model_name] = ModelState.LOADED_CPU
                        self.device_assignments[model_name] = 'cpu'
                        self.model_loading_completed.emit(model_name, 'cpu')
                        return model
                except Exception as cpu_error:
                    logging.error(f"CPU fallback also failed for {model_name}: {cpu_error}")

            return None

    def unload_model(self, model_name: str):
        """Completely unload a model from memory"""
        if model_name in self.models and self.models[model_name] is not None:
            try:
                del self.models[model_name]
                self.models[model_name] = None
                self.model_states[model_name] = ModelState.UNLOADED

                self._force_gpu_cleanup()
                logging.info(f"Unloaded {model_name}")

            except Exception as e:
                logging.error(f"Error unloading {model_name}: {e}")

    def _force_gpu_cleanup(self):
        """Force GPU memory cleanup"""
        if self.cuda_available:
            try:
                torch.cuda.empty_cache()
                torch.cuda.synchronize()
                gc.collect()
            except Exception as e:
                logging.error(f"GPU cleanup failed: {e}")

    def get_model_info(self) -> Dict[str, Dict[str, Any]]:
        """Get current model information"""
        info = {}
        for model_name in self.models:
            info[model_name] = {
                'state': self.model_states[model_name].value,
                'device': self.device_assignments.get(model_name, 'unknown'),
                'loaded': self.models[model_name] is not None
            }
        return info

    def emergency_cleanup(self):
        """Emergency cleanup when VRAM is critically low"""
        logging.warning("Emergency cleanup triggered")

        # Unload non-essential models based on current mode
        if self.current_mode == OperationMode.TRANSCRIBING:
            self._offload_model_to_cpu('summarizer')
        elif self.current_mode == OperationMode.SUMMARIZING:
            self._offload_model_to_cpu('whisper')
        else:
            # Idle mode - offload everything
            self._offload_model_to_cpu('whisper')
            self._offload_model_to_cpu('summarizer')

        self._force_gpu_cleanup()

    def get_recommended_device(self, model_name: str, estimated_size_gb: float) -> str:
        """Get recommended device for a model based on current state"""
        if not self.cuda_available:
            return 'cpu'

        # Check current mode requirements
        target_device = self.device_assignments.get(model_name, 'cuda')

        if target_device == 'cuda':
            if self.can_load_on_gpu(estimated_size_gb):
                return 'cuda'
            else:
                logging.warning(f"Cannot fit {model_name} on GPU, recommending CPU")
                return 'cpu'

        return target_device