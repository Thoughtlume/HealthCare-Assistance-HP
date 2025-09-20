#!/usr/bin/env python3
"""
Audio Detective - Comprehensive Audio Source Detection and Analysis
Detects all available audio sources including system audio, microphones, and virtual devices
"""

import logging
import sounddevice as sd
import numpy as np
from typing import Dict, List, Tuple, Optional
import time

try:
    import pyaudiowpatch as pyaudio
    PYAUDIOWPATCH_AVAILABLE = True
except ImportError:
    PYAUDIOWPATCH_AVAILABLE = False

try:
    from pycaw.pycaw import AudioUtilities, AudioSession
    PYCAW_AVAILABLE = True
except ImportError:
    PYCAW_AVAILABLE = False

class AudioDetective:
    """Comprehensive audio source detection and analysis"""

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def detect_all_audio_sources(self) -> Dict:
        """
        Detect and analyze all available audio sources
        Returns comprehensive audio source information
        """
        results = {
            'input_devices': [],
            'output_devices': [],
            'system_audio_sources': [],
            'virtual_devices': [],
            'recommended_sources': [],
            'active_sessions': [],
            'device_capabilities': {}
        }

        # 1. Standard input/output devices via sounddevice
        self._detect_standard_devices(results)

        # 2. Enhanced detection via PyAudioWPatch (includes WASAPI loopback)
        if PYAUDIOWPATCH_AVAILABLE:
            self._detect_wasapi_devices(results)

        # 3. Active audio sessions via PyCaw
        if PYCAW_AVAILABLE:
            self._detect_active_sessions(results)

        # 4. Test device capabilities
        self._test_device_capabilities(results)

        # 5. Generate recommendations
        self._generate_recommendations(results)

        return results

    def _detect_standard_devices(self, results: Dict):
        """Detect standard audio devices via sounddevice"""
        try:
            devices = sd.query_devices()
            for i, device in enumerate(devices):
                device_info = {
                    'index': i,
                    'name': device['name'],
                    'type': 'input' if device['max_input_channels'] > 0 else 'output',
                    'channels_in': device['max_input_channels'],
                    'channels_out': device['max_output_channels'],
                    'default_samplerate': device['default_samplerate'],
                    'hostapi': sd.query_hostapis()[device['hostapi']]['name'],
                    'source': 'sounddevice'
                }

                if device['max_input_channels'] > 0:
                    results['input_devices'].append(device_info)
                if device['max_output_channels'] > 0:
                    results['output_devices'].append(device_info)

        except Exception as e:
            self.logger.error(f"Error detecting standard devices: {e}")

    def _detect_wasapi_devices(self, results: Dict):
        """Detect WASAPI devices including loopback via PyAudioWPatch"""
        try:
            p = pyaudio.PyAudio()

            # Check all host APIs
            for host_api_index in range(p.get_host_api_count()):
                host_api = p.get_host_api_info_by_index(host_api_index)

                # Focus on WASAPI for loopback capability
                if 'WASAPI' in host_api['name']:
                    for device_index in range(host_api['deviceCount']):
                        try:
                            device_info = p.get_device_info_by_index(device_index)

                            enhanced_info = {
                                'index': device_index,
                                'name': device_info['name'],
                                'hostapi': host_api['name'],
                                'channels_in': device_info['maxInputChannels'],
                                'channels_out': device_info['maxOutputChannels'],
                                'default_samplerate': device_info['defaultSampleRate'],
                                'source': 'pyaudiowpatch_wasapi',
                                'is_loopback': 'loopback' in device_info['name'].lower(),
                                'is_system_audio': any(keyword in device_info['name'].lower()
                                                     for keyword in ['speakers', 'headphones', 'output'])
                            }

                            # Categorize device
                            if enhanced_info['is_loopback'] or enhanced_info['is_system_audio']:
                                results['system_audio_sources'].append(enhanced_info)
                            elif 'virtual' in device_info['name'].lower():
                                results['virtual_devices'].append(enhanced_info)
                            elif device_info['maxInputChannels'] > 0:
                                results['input_devices'].append(enhanced_info)

                        except Exception as e:
                            self.logger.debug(f"Could not query device {device_index}: {e}")

            p.terminate()

        except Exception as e:
            self.logger.error(f"Error detecting WASAPI devices: {e}")

    def _detect_active_sessions(self, results: Dict):
        """Detect active audio sessions via PyCaw"""
        if not PYCAW_AVAILABLE:
            return

        try:
            # Ensure COM is initialized
            import comtypes
            try:
                comtypes.CoInitialize()
            except:
                pass  # Already initialized

            sessions = AudioUtilities.GetAllSessions()
            for session in sessions:
                if session.Process and session.Process.name():
                    session_info = {
                        'process_name': session.Process.name(),
                        'process_id': session.Process.pid,
                        'volume': session.SimpleAudioVolume.GetMasterVolume(),
                        'is_muted': session.SimpleAudioVolume.GetMute(),
                        'session_id': str(session.GroupingParam) if hasattr(session, 'GroupingParam') else 'unknown'
                    }
                    results['active_sessions'].append(session_info)

        except Exception as e:
            self.logger.error(f"Error detecting active sessions: {e}")
        finally:
            try:
                comtypes.CoUninitialize()
            except:
                pass

    def _test_device_capabilities(self, results: Dict):
        """Test actual capabilities of detected devices"""
        sample_rates = [8000, 11025, 16000, 22050, 32000, 44100, 48000, 96000]

        for device_list in [results['input_devices'], results['system_audio_sources']]:
            for device in device_list:
                device_index = device['index']
                capabilities = {
                    'supported_sample_rates': [],
                    'preferred_sample_rate': None,
                    'test_successful': False,
                    'error_messages': []
                }

                # Test sample rates
                for rate in sample_rates:
                    try:
                        if device['source'] == 'sounddevice':
                            sd.check_input_settings(
                                device=device_index,
                                channels=1,
                                samplerate=rate
                            )
                            capabilities['supported_sample_rates'].append(rate)
                        elif device['source'].startswith('pyaudiowpatch'):
                            # Test PyAudioWPatch device
                            p = pyaudio.PyAudio()
                            try:
                                stream = p.open(
                                    format=pyaudio.paFloat32,
                                    channels=1,
                                    rate=int(rate),
                                    input=True,
                                    input_device_index=device_index,
                                    frames_per_buffer=1024
                                )
                                stream.close()
                                capabilities['supported_sample_rates'].append(rate)
                            except:
                                pass
                            finally:
                                p.terminate()

                    except Exception as e:
                        capabilities['error_messages'].append(f"{rate}Hz: {str(e)}")

                # Determine preferred rate
                if capabilities['supported_sample_rates']:
                    capabilities['test_successful'] = True
                    # Prefer 16kHz for Whisper, fallback to highest supported
                    if 16000 in capabilities['supported_sample_rates']:
                        capabilities['preferred_sample_rate'] = 16000
                    else:
                        capabilities['preferred_sample_rate'] = max(capabilities['supported_sample_rates'])

                results['device_capabilities'][device_index] = capabilities

    def _generate_recommendations(self, results: Dict):
        """Generate recommended audio sources based on detection results"""
        recommendations = []

        # 1. System audio sources (highest priority for capturing computer audio)
        for device in results['system_audio_sources']:
            if results['device_capabilities'].get(device['index'], {}).get('test_successful'):
                recommendations.append({
                    'device': device,
                    'priority': 1,
                    'reason': 'System audio capture (speakers/headphones output)',
                    'use_case': 'Capturing computer audio, video calls, music'
                })

        # 2. Virtual audio devices
        for device in results['virtual_devices']:
            if results['device_capabilities'].get(device['index'], {}).get('test_successful'):
                recommendations.append({
                    'device': device,
                    'priority': 2,
                    'reason': 'Virtual audio device',
                    'use_case': 'Software-based audio routing'
                })

        # 3. Physical microphones
        for device in results['input_devices']:
            if (results['device_capabilities'].get(device['index'], {}).get('test_successful') and
                not any(keyword in device['name'].lower() for keyword in ['array', 'webcam'])):
                recommendations.append({
                    'device': device,
                    'priority': 3,
                    'reason': 'Physical microphone',
                    'use_case': 'Recording voice, ambient audio'
                })

        # 4. Microphone arrays (lower priority due to potential issues)
        for device in results['input_devices']:
            if (results['device_capabilities'].get(device['index'], {}).get('test_successful') and
                any(keyword in device['name'].lower() for keyword in ['array', 'webcam'])):
                recommendations.append({
                    'device': device,
                    'priority': 4,
                    'reason': 'Microphone array or webcam audio',
                    'use_case': 'Built-in laptop microphone'
                })

        results['recommended_sources'] = sorted(recommendations, key=lambda x: x['priority'])

    def test_audio_capture(self, device_index: int, duration: float = 2.0) -> Dict:
        """
        Test actual audio capture from a device
        Returns audio level analysis and success status
        """
        result = {
            'success': False,
            'avg_level': 0.0,
            'max_level': 0.0,
            'sample_rate_used': None,
            'audio_detected': False,
            'error': None
        }

        try:
            # Get device capabilities
            capabilities = self.detect_all_audio_sources()['device_capabilities'].get(device_index)
            if not capabilities or not capabilities['test_successful']:
                result['error'] = "Device capabilities test failed"
                return result

            sample_rate = capabilities['preferred_sample_rate']
            result['sample_rate_used'] = sample_rate

            # Capture audio
            recorded_audio = []

            def audio_callback(indata, frames, time, status):
                if status:
                    self.logger.warning(f"Audio callback status: {status}")
                recorded_audio.append(indata.copy())

            with sd.InputStream(
                device=device_index,
                channels=1,
                samplerate=sample_rate,
                callback=audio_callback,
                dtype='float32'
            ):
                sd.sleep(int(duration * 1000))

            if recorded_audio:
                # Analyze captured audio
                audio_data = np.concatenate(recorded_audio, axis=0)
                result['avg_level'] = float(np.mean(np.abs(audio_data)))
                result['max_level'] = float(np.max(np.abs(audio_data)))
                result['audio_detected'] = result['max_level'] > 0.001  # Threshold for audio detection
                result['success'] = True

        except Exception as e:
            result['error'] = str(e)
            self.logger.error(f"Audio capture test failed: {e}")

        return result

    def get_system_audio_device(self) -> Optional[int]:
        """
        Get the best system audio device for capturing computer output
        Returns device index or None if not found
        """
        sources = self.detect_all_audio_sources()

        # Look for system audio sources first
        for rec in sources['recommended_sources']:
            if rec['priority'] <= 2 and rec['device']['type'] != 'output':
                device_index = rec['device']['index']

                # Test the device
                test_result = self.test_audio_capture(device_index, 1.0)
                if test_result['success']:
                    self.logger.info(f"Found working system audio device: {rec['device']['name']}")
                    return device_index

        return None

    def print_audio_report(self):
        """Print comprehensive audio system report"""
        sources = self.detect_all_audio_sources()

        print("\n" + "="*60)
        print("AUDIO DETECTIVE REPORT")
        print("="*60)

        print(f"\nInput Devices Found: {len(sources['input_devices'])}")
        for device in sources['input_devices'][:5]:  # Show first 5
            caps = sources['device_capabilities'].get(device['index'], {})
            status = "OK" if caps.get('test_successful') else "FAIL"
            print(f"  {status} {device['name']} ({device['hostapi']})")
            if caps.get('preferred_sample_rate'):
                print(f"     Preferred rate: {caps['preferred_sample_rate']}Hz")

        print(f"\n🔊 System Audio Sources: {len(sources['system_audio_sources'])}")
        for device in sources['system_audio_sources']:
            caps = sources['device_capabilities'].get(device['index'], {})
            status = "✅" if caps.get('test_successful') else "❌"
            print(f"  {status} {device['name']}")
            print(f"     Type: {'Loopback' if device.get('is_loopback') else 'System Audio'}")

        print(f"\n🎯 Recommended Sources (Priority Order):")
        for i, rec in enumerate(sources['recommended_sources'][:3], 1):
            device = rec['device']
            print(f"  {i}. {device['name']}")
            print(f"     Use: {rec['use_case']}")
            print(f"     Reason: {rec['reason']}")

        print(f"\n🎮 Active Audio Sessions: {len(sources['active_sessions'])}")
        for session in sources['active_sessions'][:5]:
            mute_status = "🔇" if session['is_muted'] else "🔊"
            print(f"  {mute_status} {session['process_name']} (Vol: {session['volume']:.0%})")


def main():
    """Demo/test function"""
    logging.basicConfig(level=logging.INFO)

    detective = AudioDetective()
    detective.print_audio_report()

    # Test system audio detection
    system_device = detective.get_system_audio_device()
    if system_device is not None:
        print(f"\n🎯 Best system audio device: {system_device}")
        test_result = detective.test_audio_capture(system_device, 3.0)
        print(f"Test result: {test_result}")
    else:
        print("\n❌ No working system audio device found")


if __name__ == '__main__':
    main()