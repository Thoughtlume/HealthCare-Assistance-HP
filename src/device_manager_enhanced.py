#!/usr/bin/env python3
"""
Enhanced Device Manager using Audio Detective
Provides intelligent audio source detection and management
"""

import logging
from typing import Dict, List, Tuple, Optional

try:
    from .audio_detective import AudioDetective
except ImportError:
    from audio_detective import AudioDetective

class EnhancedDeviceManager:
    """Enhanced device manager with comprehensive audio source detection"""

    def __init__(self):
        self.detective = AudioDetective()
        self.logger = logging.getLogger(__name__)

    def get_filtered_input_devices(self) -> Dict[str, int]:
        """
        Get filtered input devices with intelligent categorization and prioritization
        Returns a dictionary of {display_name: device_index}
        """
        try:
            # Use audio detective to get comprehensive source analysis
            sources = self.detective.detect_all_audio_sources()

            # Build device list with prioritization
            device_list = []

            # 1. Add recommended sources (already prioritized)
            for rec in sources['recommended_sources']:
                device = rec['device']
                priority = rec['priority']
                reason = rec['reason']
                use_case = rec['use_case']

                # Create display name with indicators
                display_name = self._create_display_name(device, reason, priority)

                device_list.append({
                    'display_name': display_name,
                    'index': device['index'],
                    'priority': priority,
                    'device_info': device,
                    'reason': reason,
                    'use_case': use_case
                })

            # Sort by priority and remove duplicates
            unique_devices = {}
            seen_indices = set()

            for item in sorted(device_list, key=lambda x: x['priority']):
                if item['index'] not in seen_indices:
                    unique_devices[item['display_name']] = item['index']
                    seen_indices.add(item['index'])

            # If no devices found, fallback to basic detection
            if not unique_devices:
                self.logger.warning("No devices found via audio detective, using fallback")
                return self._fallback_device_detection()

            self.logger.info(f"Found {len(unique_devices)} audio devices via enhanced detection")
            return unique_devices

        except Exception as e:
            self.logger.error(f"Enhanced device detection failed: {e}")
            return self._fallback_device_detection()

    def _create_display_name(self, device: Dict, reason: str, priority: int) -> str:
        """Create a user-friendly display name for the device"""
        name = device['name']

        # Add priority indicators
        if priority == 1:
            prefix = "[SYSTEM] "  # System audio capture
        elif priority == 2:
            prefix = "[VIRTUAL] "  # Virtual devices
        elif priority == 3:
            prefix = "[MIC] "      # Physical microphones
        else:
            prefix = "[ARRAY] "    # Microphone arrays

        # Add capability indicators
        capabilities = ""
        if device.get('is_loopback'):
            capabilities += " (Loopback)"
        elif device.get('is_system_audio'):
            capabilities += " (System Audio)"

        # Add host API info for clarity
        hostapi = device.get('hostapi', '').replace('Windows WASAPI', 'WASAPI')
        if hostapi and hostapi not in name:
            capabilities += f" [{hostapi}]"

        return f"{prefix}{name}{capabilities}"

    def _fallback_device_detection(self) -> Dict[str, int]:
        """Fallback to basic sounddevice detection if audio detective fails"""
        import sounddevice as sd

        devices = {}
        try:
            for i, device in enumerate(sd.query_devices()):
                if device['max_input_channels'] > 0:
                    devices[f"[BASIC] {device['name']}"] = i
        except Exception as e:
            self.logger.error(f"Fallback device detection failed: {e}")

        return devices

    def get_system_audio_device(self) -> Optional[int]:
        """Get the best system audio device for capturing computer output"""
        return self.detective.get_system_audio_device()

    def test_device_capabilities(self, device_index: int) -> Dict:
        """Test device capabilities and audio levels"""
        return self.detective.test_audio_capture(device_index, duration=2.0)

    def get_device_recommendations(self) -> List[Dict]:
        """Get detailed device recommendations with explanations"""
        sources = self.detective.detect_all_audio_sources()
        return sources['recommended_sources']

    def print_device_report(self):
        """Print detailed device report for debugging"""
        try:
            # Remove unicode emojis for Windows console compatibility
            sources = self.detective.detect_all_audio_sources()

            print("\n" + "="*60)
            print("ENHANCED DEVICE MANAGER REPORT")
            print("="*60)

            print(f"\nAvailable Input Devices: {len(sources['input_devices'])}")
            for device in sources['input_devices'][:5]:
                caps = sources['device_capabilities'].get(device['index'], {})
                status = "OK" if caps.get('test_successful') else "FAIL"
                print(f"  {status} {device['name']}")
                if caps.get('preferred_sample_rate'):
                    print(f"       Rate: {caps['preferred_sample_rate']}Hz")

            print(f"\nSystem Audio Sources: {len(sources['system_audio_sources'])}")
            for device in sources['system_audio_sources']:
                caps = sources['device_capabilities'].get(device['index'], {})
                status = "OK" if caps.get('test_successful') else "FAIL"
                print(f"  {status} {device['name']}")

            print(f"\nTop Recommendations:")
            for i, rec in enumerate(sources['recommended_sources'][:3], 1):
                print(f"  {i}. {rec['device']['name']}")
                print(f"     Use: {rec['use_case']}")

        except Exception as e:
            self.logger.error(f"Error printing device report: {e}")


def get_filtered_input_devices() -> Dict[str, int]:
    """
    Main function for compatibility with existing code
    Returns filtered input devices using enhanced detection
    """
    manager = EnhancedDeviceManager()
    return manager.get_filtered_input_devices()


def get_system_audio_device() -> Optional[int]:
    """Get the best system audio device"""
    manager = EnhancedDeviceManager()
    return manager.get_system_audio_device()


def test_device_capabilities(device_index: int) -> Dict:
    """Test device capabilities"""
    manager = EnhancedDeviceManager()
    return manager.test_device_capabilities(device_index)


# For debugging
if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    manager = EnhancedDeviceManager()
    manager.print_device_report()

    devices = manager.get_filtered_input_devices()
    print(f"\nFiltered devices ({len(devices)}):")
    for name, index in devices.items():
        print(f"  {index}: {name}")

    system_device = manager.get_system_audio_device()
    if system_device:
        print(f"\nBest system audio device: {system_device}")
    else:
        print("\nNo system audio device found")