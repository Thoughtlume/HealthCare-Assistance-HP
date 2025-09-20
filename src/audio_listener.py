import logging
import sounddevice as sd
import numpy as np
from PyQt6.QtCore import QObject, pyqtSignal

try:
    from scipy import signal as scipy_signal
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False
    logging.warning("SciPy not available - audio resampling will be disabled")

try:
    import pyaudiowpatch as pyaudio
    PYAUDIOWPATCH_AVAILABLE = True
    logging.info("PyAudioWPatch available for enhanced system audio capture")
except ImportError:
    logging.warning("PyAudioWPatch not available. Using sounddevice for audio capture.")
    PYAUDIOWPATCH_AVAILABLE = False

class AudioListener(QObject):
    volume_update = pyqtSignal(float)
    audio_chunk_ready = pyqtSignal(np.ndarray)

    def __init__(self):
        super().__init__()
        self.stream = None
        self.pyaudio_instance = None
        self.use_pyaudiowpatch = False
        self.sample_rate = 16000  # Target sample rate for Whisper
        self.actual_sample_rate = 16000  # Actual capture sample rate

    def start_listening(self, device_index):
        """Start audio capture with enhanced PyAudioWPatch support for system audio"""
        device_name = self._get_device_name(device_index)

        # Check if this is a loopback device (system audio)
        is_loopback_device = any(keyword in device_name.lower()
                               for keyword in ['stereo mix', 'what u hear', 'loopback'])

        if PYAUDIOWPATCH_AVAILABLE and is_loopback_device:
            self._start_pyaudiowpatch_capture(device_index)
        else:
            self._start_sounddevice_capture(device_index)

    def _get_device_name(self, device_index):
        """Get device name from index"""
        try:
            devices = sd.query_devices()
            if device_index < len(devices):
                return devices[device_index]['name']
        except:
            pass
        return "Unknown Device"

    def _start_pyaudiowpatch_capture(self, device_index):
        """Start capture using PyAudioWPatch for better system audio support"""
        try:
            self.use_pyaudiowpatch = True
            self.pyaudio_instance = pyaudio.PyAudio()

            # Get device info
            device_info = self.pyaudio_instance.get_device_info_by_index(device_index)

            # Check if device supports loopback
            is_loopback = device_info.get("isLoopbackDevice", False)
            if is_loopback:
                logging.info(f"Using PyAudioWPatch loopback mode for device: {device_info['name']}")

            self.stream = self.pyaudio_instance.open(
                format=pyaudio.paFloat32,
                channels=1,
                rate=16000,
                input=True,
                input_device_index=device_index,
                stream_callback=self.pyaudio_callback,
                frames_per_buffer=1024,
                as_loopback=is_loopback
            )

            self.stream.start_stream()
            logging.info("PyAudioWPatch stream started successfully")

        except Exception as e:
            logging.error(f"Failed to start PyAudioWPatch stream: {e}")
            # Fallback to sounddevice
            self._start_sounddevice_capture(device_index)

    def _start_sounddevice_capture(self, device_index):
        """Start capture using sounddevice (fallback method)"""
        # First, query device to get supported sample rates
        try:
            device_info = sd.query_devices(device_index)
            logging.info(f"Audio device: {device_info['name']}")
            logging.info(f"Max input channels: {device_info['max_input_channels']}")
            logging.info(f"Default sample rate: {device_info['default_samplerate']}")
        except Exception as e:
            logging.warning(f"Could not query device info: {e}")

        # Try different sample rates in order of preference, including device default
        device_default = None
        try:
            device_default = int(sd.query_devices(device_index)['default_samplerate'])
        except:
            pass

        sample_rates = [16000, 44100, 48000, 22050, 8000, 11025, 32000]
        if device_default and device_default not in sample_rates:
            sample_rates.insert(0, device_default)

        for sample_rate in sample_rates:
            try:
                # Test if sample rate is supported
                sd.check_input_settings(device=device_index, channels=1, samplerate=sample_rate)

                self.use_pyaudiowpatch = False
                self.stream = sd.InputStream(
                    device=device_index,
                    channels=1,
                    samplerate=sample_rate,
                    callback=self.sounddevice_callback,
                    dtype='float32',
                    blocksize=1024
                )
                self.stream.start()
                logging.info(f"Sounddevice stream started successfully at {sample_rate}Hz")
                self.actual_sample_rate = sample_rate
                return
            except Exception as e:
                logging.warning(f"Failed to start stream at {sample_rate}Hz: {e}")

        # If all else fails, try default device with no specific parameters
        try:
            logging.info("Trying default device settings as last resort...")
            self.use_pyaudiowpatch = False
            self.stream = sd.InputStream(
                callback=self.sounddevice_callback,
                dtype='float32'
            )
            self.stream.start()
            logging.info("Sounddevice stream started with default settings")
            self.actual_sample_rate = sd.default.samplerate or 44100
            return
        except Exception as e:
            logging.error(f"Failed with default settings: {e}")

        logging.error("Failed to open sounddevice stream with any configuration")

    def _resample_audio(self, audio_data):
        """Resample audio to target sample rate (16kHz) if needed"""
        if self.actual_sample_rate == self.sample_rate:
            return audio_data

        if not SCIPY_AVAILABLE:
            logging.warning(f"Cannot resample from {self.actual_sample_rate}Hz to {self.sample_rate}Hz - SciPy not available")
            return audio_data

        try:
            # Calculate number of samples for resampled data
            num_samples = int(len(audio_data) * self.sample_rate / self.actual_sample_rate)
            resampled = scipy_signal.resample(audio_data, num_samples)
            return resampled.astype(np.float32)
        except Exception as e:
            logging.error(f"Failed to resample audio: {e}")
            return audio_data

    def pyaudio_callback(self, in_data, frame_count, time_info, status):
        """Callback for PyAudioWPatch streams - must be non-blocking"""
        if status:
            logging.warning(f"PyAudio status: {status}")

        try:
            # Convert bytes to numpy array with error handling
            if in_data is None or len(in_data) == 0:
                return (None, pyaudio.paContinue)

            audio_data = np.frombuffer(in_data, dtype=np.float32)

            # Quick validation
            if len(audio_data) == 0:
                return (None, pyaudio.paContinue)

            # Emit volume for the loudness meter (non-blocking)
            try:
                volume_norm = min(100.0, np.linalg.norm(audio_data) * 10)
                self.volume_update.emit(volume_norm)
            except:
                pass  # Don't let volume calculation break audio

            # Resample if needed and emit for transcriber (non-blocking)
            try:
                resampled_audio = self._resample_audio(audio_data)
                if resampled_audio is not None and len(resampled_audio) > 0:
                    self.audio_chunk_ready.emit(resampled_audio)
            except Exception as resample_error:
                logging.debug(f"Resampling error (non-fatal): {resample_error}")
                # Emit original audio as fallback
                self.audio_chunk_ready.emit(audio_data)

        except Exception as e:
            logging.error(f"Error in PyAudio callback: {e}")
            # Continue processing to avoid freezing

        return (None, pyaudio.paContinue)

    def sounddevice_callback(self, indata, frames, time, status):
        """Callback for sounddevice streams - must be non-blocking"""
        if status:
            logging.warning(f"Sounddevice status: {status}")

        try:
            # Validate input data
            if indata is None or indata.size == 0:
                return

            # Flatten audio data with error handling
            audio_data = indata.flatten()

            if len(audio_data) == 0:
                return

            # Emit volume for the loudness meter (non-blocking)
            try:
                volume_norm = min(100.0, np.linalg.norm(audio_data) * 10)
                self.volume_update.emit(volume_norm)
            except:
                pass  # Don't let volume calculation break audio

            # Resample if needed and emit for transcriber (non-blocking)
            try:
                resampled_audio = self._resample_audio(audio_data)
                if resampled_audio is not None and len(resampled_audio) > 0:
                    self.audio_chunk_ready.emit(resampled_audio)
            except Exception as resample_error:
                logging.debug(f"Resampling error (non-fatal): {resample_error}")
                # Emit original audio as fallback
                self.audio_chunk_ready.emit(audio_data)

        except Exception as e:
            logging.error(f"Error in sounddevice callback: {e}")
            # Continue processing to avoid freezing

    def stop_listening(self):
        """Stop audio capture and clean up resources"""
        if self.stream:
            try:
                if self.use_pyaudiowpatch:
                    if self.stream.is_active():
                        self.stream.stop_stream()
                    self.stream.close()
                    if self.pyaudio_instance:
                        self.pyaudio_instance.terminate()
                        self.pyaudio_instance = None
                else:
                    self.stream.stop()
                    self.stream.close()

                self.stream = None
                logging.info("Audio stream stopped and cleaned up")

            except Exception as e:
                logging.error(f"Error stopping audio stream: {e}")

        self.use_pyaudiowpatch = False
