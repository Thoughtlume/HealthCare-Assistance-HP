import logging
import numpy as np
import torch
from PyQt6.QtCore import QObject, pyqtSignal
from faster_whisper import WhisperModel
from .model_manager import ModelDownloader
from .model_manager_enhanced import SmartModelManager, OperationMode


class TranscriptionWorker(QObject):
    transcription_ready = pyqtSignal(str)
    
    def __init__(self, model_size="turbo", device="cuda", smart_manager=None):
        super().__init__()
        self.model_size = model_size
        self.device = device
        self.audio_buffer = np.array([], dtype=np.float32)
        self.model = None
        self.model_downloader = ModelDownloader()
        self.smart_manager = smart_manager
        self.is_loading = False

    def load_model(self):
        """Load Whisper model with smart memory management"""
        if self.is_loading:
            logging.warning("Model is already loading")
            return

        self.is_loading = True

        def _load_whisper(target_device):
            """Internal loader function for smart manager"""
            try:
                # Use model cache directory if available
                download_root = None
                if self.model_downloader.check_model_exists(f"whisper_{self.model_size}"):
                    download_root = str(self.model_downloader.models_dir)

                compute_type = "float16" if target_device == "cuda" else "int8"

                model = WhisperModel(
                    self.model_size,
                    device=target_device,
                    compute_type=compute_type,
                    download_root=download_root
                )

                self.device = target_device
                logging.info(f"Whisper model loaded successfully on {target_device}")
                return model

            except Exception as e:
                logging.error(f"Failed to load Whisper model on {target_device}: {e}")
                return None

        try:
            if self.smart_manager:
                # Use smart manager for optimized loading
                estimated_size_gb = 6.0  # Whisper Turbo estimated size
                self.model = self.smart_manager.load_model_with_management(
                    'whisper', _load_whisper, estimated_size_gb
                )
            else:
                # Fallback to direct loading
                logging.info(f"Loading Whisper model '{self.model_size}' onto device '{self.device}'...")
                self.model = _load_whisper(self.device)

                if self.model is None and self.device == "cuda":
                    # CPU fallback
                    logging.info("Trying CPU fallback for Whisper")
                    self.model = _load_whisper("cpu")

        except Exception as e:
            logging.error(f"Critical error loading Whisper model: {e}")
            self.model = None

        finally:
            self.is_loading = False


    def process_audio_chunk(self, audio_chunk):
        if self.model is None:
            return

        # Validate audio chunk
        if audio_chunk is None or len(audio_chunk) == 0:
            return

        # Ensure audio chunk is valid (not all zeros, no NaN/inf)
        audio_chunk = np.asarray(audio_chunk, dtype=np.float32)
        if np.all(audio_chunk == 0) or np.any(np.isnan(audio_chunk)) or np.any(np.isinf(audio_chunk)):
            logging.debug("Skipping invalid audio chunk (zeros, NaN, or inf)")
            return

        # Normalize audio to prevent overflow
        max_val = np.max(np.abs(audio_chunk))
        if max_val > 1.0:
            audio_chunk = audio_chunk / max_val

        self.audio_buffer = np.concatenate([self.audio_buffer, audio_chunk])

        # Process in 3-second chunks with 0.5-second overlap for better real-time performance
        chunk_size = int(16000 * 3)  # 3 seconds
        overlap_size = int(16000 * 0.5)  # 0.5 seconds

        if len(self.audio_buffer) >= chunk_size:
            try:
                # Extract and validate chunk for transcription
                audio_segment = self.audio_buffer[:chunk_size].copy()

                # Additional validation for transcription
                if np.all(audio_segment == 0):
                    logging.debug("Skipping silent audio segment")
                    self.audio_buffer = self.audio_buffer[chunk_size - overlap_size:]
                    return

                # Ensure audio is in correct range [-1, 1]
                audio_segment = np.clip(audio_segment, -1.0, 1.0)

                # Transcribe with enhanced error handling and CUDA fallback
                segments = None
                try:
                    segments, info = self.model.transcribe(
                        audio_segment,
                        beam_size=1,  # Reduced beam size for stability
                        vad_filter=False,  # Disable VAD to avoid onnxruntime issues
                        temperature=0.0,   # Deterministic output
                        condition_on_previous_text=False  # Avoid context issues
                    )
                except RuntimeError as cuda_error:
                    error_msg = str(cuda_error).lower()
                    if any(keyword in error_msg for keyword in ["device-side assert", "cuda", "out of memory"]):
                        logging.error(f"CUDA error in Whisper: {cuda_error}")

                        # Force GPU cleanup
                        if torch.cuda.is_available():
                            torch.cuda.empty_cache()
                            torch.cuda.synchronize()

                        # Emergency fallback to CPU
                        try:
                            if self.smart_manager:
                                self.smart_manager.emergency_cleanup()
                                # Reload model on CPU
                                self.smart_manager.device_assignments['whisper'] = 'cpu'
                                self.load_model()
                            else:
                                # Direct CPU fallback
                                self.device = "cpu"
                                self.model = None
                                self.load_model()

                            if self.model:
                                segments, info = self.model.transcribe(
                                    audio_segment,
                                    beam_size=1,
                                    vad_filter=False,
                                    temperature=0.0
                                )
                                logging.info("Successfully recovered with CPU transcription")
                            else:
                                logging.error("Failed to recover with CPU - skipping segment")
                                return

                        except Exception as recovery_error:
                            logging.error(f"Recovery failed: {recovery_error}")
                            return
                    else:
                        logging.error(f"Non-CUDA runtime error: {cuda_error}")
                        return
                except Exception as general_error:
                    logging.error(f"Unexpected transcription error: {general_error}")
                    return

                transcribed_text = " ".join([segment.text for segment in segments if segment.text.strip()])
                if transcribed_text.strip():
                    self.transcription_ready.emit(transcribed_text)

            except Exception as e:
                logging.error(f"Transcription failed: {e}")
                # Try to recover by clearing buffer
                self.audio_buffer = np.array([], dtype=np.float32)
                return
            finally:
                # Keep overlap for continuity
                if len(self.audio_buffer) >= chunk_size:
                    self.audio_buffer = self.audio_buffer[chunk_size - overlap_size:]
