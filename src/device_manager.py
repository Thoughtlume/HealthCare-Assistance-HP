import logging
import sounddevice as sd
try:
    import comtypes
    comtypes.CoInitialize()
    from pycaw.pycaw import AudioUtilities
    from comtypes import CLSCTX_ALL, CoInitialize, CoUninitialize
    PYCAW_AVAILABLE = True
    logging.info("PyCaw available for enhanced audio device detection")
except (ImportError, Exception) as e:
    logging.warning(f"PyCaw not available: {e}. Falling back to basic device detection.")
    PYCAW_AVAILABLE = False

def detect_active_audio_sessions():
    """
    Detect which audio devices currently have active audio sessions.
    Returns a list of device names with active audio.
    """
    active_devices = []
    if not PYCAW_AVAILABLE:
        return active_devices

    try:
        CoInitialize()
        sessions = AudioUtilities.GetAllSessions()

        for session in sessions:
            if session.State == 1:  # Active audio session
                try:
                    # Get the device associated with this session
                    if session.Process and session.Process.name():
                        active_devices.append(session.Process.name())
                except:
                    continue

    except Exception as e:
        logging.error(f"Error detecting active audio sessions: {e}")
    finally:
        try:
            CoUninitialize()
        except:
            pass

    return active_devices

def get_enhanced_audio_devices():
    """
    Gets an enhanced list of audio devices with active audio detection,
    prioritizing WASAPI devices and marking active ones.
    """
    devices_info = {}

    try:
        host_apis = sd.query_hostapis()
        devices = sd.query_devices()
        active_sessions = detect_active_audio_sessions()

        for i, device in enumerate(devices):
            if device['max_input_channels'] > 0:
                api_index = device['hostapi']
                api_name = host_apis[api_index]['name']
                device_name = device['name']

                # Prioritize WASAPI devices
                priority = 0
                if "WASAPI" in api_name:
                    priority = 2
                elif "DirectSound" in api_name:
                    priority = 1
                # MME gets priority 0

                # Check if device might have active audio
                is_active = any(session in device_name.lower() for session in
                              [s.lower() for s in active_sessions])

                devices_info[device_name] = {
                    'index': i,
                    'api': api_name,
                    'priority': priority,
                    'is_active': is_active,
                    'channels': device['max_input_channels']
                }

    except Exception as e:
        logging.error(f"Could not query audio devices: {e}")

    return devices_info

def get_filtered_input_devices():
    """
    Gets a filtered list of audio devices, excluding older MME devices
    to prioritize modern WASAPI devices like Stereo Mix.
    Enhanced with active audio detection when PyCaw is available.
    """
    if PYCAW_AVAILABLE:
        # Use enhanced detection with PyCaw
        devices_info = get_enhanced_audio_devices()

        # Sort devices by priority (WASAPI first) and active status
        sorted_devices = sorted(
            devices_info.items(),
            key=lambda x: (x[1]['priority'], x[1]['is_active']),
            reverse=True
        )

        # Filter out MME devices unless no WASAPI devices are available
        wasapi_devices = {name: info['index'] for name, info in sorted_devices
                         if 'WASAPI' in info['api']}

        if wasapi_devices:
            # Mark active devices in the name
            result = {}
            for name, info in sorted_devices:
                if 'WASAPI' in info['api']:
                    display_name = f"🔊 {name}" if info['is_active'] else name
                    result[display_name] = info['index']
            return result
        else:
            # Fall back to all devices if no WASAPI found
            return {name: info['index'] for name, info in sorted_devices}

    else:
        # Original fallback method without PyCaw
        filtered_devices = {}
        try:
            host_apis = sd.query_hostapis()
            devices = sd.query_devices()
            for i, device in enumerate(devices):
                if device['max_input_channels'] > 0:
                    api_index = device['hostapi']
                    api_name = host_apis[api_index]['name']
                    # Exclude the older MME API to filter out basic microphones
                    if "MME" not in api_name:
                        filtered_devices[device['name']] = i
        except Exception as e:
            logging.error(f"Could not query audio devices: {e}")

        # If filtering removed everything, fall back to showing all devices
        if not filtered_devices:
            logging.warning("API filtering removed all devices. Falling back to showing all input devices.")
            try:
                for i, device in enumerate(sd.query_devices()):
                    if device['max_input_channels'] > 0:
                        filtered_devices[device['name']] = i
            except Exception as e:
                    logging.error(f"Could not query audio devices on fallback: {e}")

        return filtered_devices
