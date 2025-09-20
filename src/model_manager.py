import os
import logging
import shutil
from pathlib import Path
from PyQt6.QtCore import QObject, pyqtSignal, QThread
import requests
from transformers import AutoModelForCausalLM, AutoTokenizer
from faster_whisper import WhisperModel


class ModelDownloader(QObject):
    """Handles downloading and caching of AI models"""
    download_progress = pyqtSignal(str, int)  # model_name, percentage
    download_complete = pyqtSignal(str)  # model_name
    download_error = pyqtSignal(str, str)  # model_name, error_message

    def __init__(self):
        super().__init__()
        self.models_dir = Path.home() / ".thought_lume" / "models"
        self.models_dir.mkdir(parents=True, exist_ok=True)

    def check_model_exists(self, model_name):
        """Check if model is already cached locally"""
        model_path = self.models_dir / model_name.replace("/", "_")
        return model_path.exists() and any(model_path.iterdir())

    def get_model_path(self, model_name):
        """Get the local path for a model"""
        return self.models_dir / model_name.replace("/", "_")

    def download_whisper_model(self, model_size="turbo"):
        """Download Whisper model if not already cached"""
        try:
            if self.check_model_exists(f"whisper_{model_size}"):
                logging.info(f"Whisper {model_size} model already cached")
                self.download_complete.emit(f"whisper_{model_size}")
                return

            self.download_progress.emit(f"whisper_{model_size}", 10)
            logging.info(f"Downloading Whisper {model_size} model...")

            # Create model instance - this will download if needed
            model_path = self.get_model_path(f"whisper_{model_size}")
            model = WhisperModel(
                model_size,
                device="cpu",  # Download on CPU to avoid VRAM issues
                compute_type="int8",
                download_root=str(self.models_dir)
            )

            self.download_progress.emit(f"whisper_{model_size}", 100)
            self.download_complete.emit(f"whisper_{model_size}")
            logging.info(f"Whisper {model_size} model downloaded successfully")

        except Exception as e:
            error_msg = f"Failed to download Whisper {model_size} model: {str(e)}"
            logging.error(error_msg)
            self.download_error.emit(f"whisper_{model_size}", error_msg)

    def download_gemma_model(self, model_name="google/gemma-2-2b-it"):
        """Download Gemma model if not already cached"""
        try:
            model_key = model_name.replace("/", "_")

            if self.check_model_exists(model_key):
                logging.info(f"Gemma model {model_name} already cached")
                self.download_complete.emit(model_key)
                return

            self.download_progress.emit(model_key, 10)
            logging.info(f"Downloading Gemma model {model_name}...")

            # Download tokenizer and model
            model_path = self.get_model_path(model_key)

            self.download_progress.emit(model_key, 30)
            tokenizer = AutoTokenizer.from_pretrained(
                model_name,
                cache_dir=str(model_path)
            )

            self.download_progress.emit(model_key, 70)
            model = AutoModelForCausalLM.from_pretrained(
                model_name,
                cache_dir=str(model_path),
                torch_dtype="auto"  # Let transformers decide
            )

            self.download_progress.emit(model_key, 100)
            self.download_complete.emit(model_key)
            logging.info(f"Gemma model {model_name} downloaded successfully")

        except Exception as e:
            error_msg = f"Failed to download Gemma model {model_name}: {str(e)}"
            logging.error(error_msg)
            self.download_error.emit(model_key, error_msg)

    def get_cache_size(self):
        """Get total size of cached models in MB"""
        total_size = 0
        try:
            for path in self.models_dir.rglob("*"):
                if path.is_file():
                    total_size += path.stat().st_size
            return total_size / (1024 * 1024)  # Convert to MB
        except Exception as e:
            logging.error(f"Error calculating cache size: {e}")
            return 0

    def clear_cache(self):
        """Clear all cached models"""
        try:
            if self.models_dir.exists():
                shutil.rmtree(self.models_dir)
                self.models_dir.mkdir(parents=True, exist_ok=True)
                logging.info("Model cache cleared successfully")
                return True
        except Exception as e:
            logging.error(f"Error clearing cache: {e}")
            return False

    def list_cached_models(self):
        """List all cached models"""
        cached_models = []
        try:
            for model_dir in self.models_dir.iterdir():
                if model_dir.is_dir() and any(model_dir.iterdir()):
                    cached_models.append(model_dir.name)
        except Exception as e:
            logging.error(f"Error listing cached models: {e}")
        return cached_models


class ModelInitializer(QObject):
    """Handles initial model setup and verification"""
    initialization_progress = pyqtSignal(str)  # status message
    initialization_complete = pyqtSignal()
    initialization_error = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.downloader = ModelDownloader()

    def initialize_models(self):
        """Initialize all required models"""
        try:
            self.initialization_progress.emit("Checking Whisper turbo model...")

            # Check and download Whisper model
            if not self.downloader.check_model_exists("whisper_turbo"):
                self.initialization_progress.emit("Downloading Whisper turbo model (this may take a few minutes)...")
                self.downloader.download_whisper_model("turbo")

            self.initialization_progress.emit("Checking Gemma model...")

            # Check and download Gemma model
            if not self.downloader.check_model_exists("google_gemma-2-2b-it"):
                self.initialization_progress.emit("Downloading Gemma model (this may take several minutes)...")
                self.downloader.download_gemma_model("google/gemma-2-2b-it")

            self.initialization_progress.emit("All models ready!")
            self.initialization_complete.emit()

        except Exception as e:
            error_msg = f"Model initialization failed: {str(e)}"
            logging.error(error_msg)
            self.initialization_error.emit(error_msg)


class ModelManagerDialog:
    """Simple dialog for model management (can be expanded to full PyQt dialog)"""

    @staticmethod
    def get_cache_info():
        """Get information about cached models"""
        downloader = ModelDownloader()
        cached_models = downloader.list_cached_models()
        cache_size = downloader.get_cache_size()

        info = {
            'cached_models': cached_models,
            'cache_size_mb': cache_size,
            'cache_path': str(downloader.models_dir)
        }
        return info

    @staticmethod
    def clear_cache():
        """Clear model cache"""
        downloader = ModelDownloader()
        return downloader.clear_cache()