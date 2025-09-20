# Thought Lume - Advanced AI Transcription & Meeting Minutes Application

A professional desktop application that provides real-time audio transcription and automated meeting minutes generation using state-of-the-art AI models. Features include live transcription with Whisper Turbo, intelligent summarization with Gemma 2B, and advanced audio capture capabilities.

## ✨ Features

### 🎯 Core Functionality
- **Real-time Audio Transcription** using OpenAI Whisper Turbo model
- **Automated Meeting Minutes Generation** with Google Gemma 2B model
- **Advanced Audio Capture** supporting system audio (Stereo Mix) and microphones
- **Professional UI** with tabbed interface for live transcription and meeting minutes
- **Voice Activity Detection (VAD)** for optimized processing

### 🔧 Technical Highlights
- **GPU Acceleration** with CUDA support (8GB VRAM optimized)
- **4-bit Quantization** for memory-efficient AI model deployment
- **Smart Audio Device Detection** with PyCaw and PyAudioWPatch integration
- **Model Caching System** for offline operation after initial download
- **Professional Threading Architecture** for responsive UI

### 📦 Deployment Options
- **Standalone Executable** (~7GB) with PyInstaller
- **Docker Container** with NVIDIA GPU support
- **Enterprise MSI Installer** ready
- **Portable Installation** with no system modifications required

## 🚀 Quick Start

### Option 1: Pre-built Executable (Recommended)
1. Download `ThoughtLume.exe` from releases
2. Run the application - models download automatically on first use
3. Select your audio device and start transcribing!

### Option 2: Build from Source

#### Prerequisites
- Python 3.8+ with pip
- NVIDIA GPU with 8GB+ VRAM (recommended)
- CUDA Toolkit 12.1+ (for GPU acceleration)
- Windows 10/11 (Linux support via Docker)

#### Quick Build (Windows)
```bash
# Clone and navigate to project
git clone <repository-url>
cd offline-meeting

# Run automated build script
build.bat
```

#### Manual Installation
```bash
# 1. Install PyTorch with CUDA support
pip install torch==2.5.1 torchvision==0.20.1 torchaudio==2.5.1 --index-url https://download.pytorch.org/whl/cu121

# 2. Install remaining dependencies
pip install -r requirements.txt

# 3. Run the application
python main.py
```

#### Building Executable
```bash
# Build standalone executable
python build.py --mode onefile

# Build directory-based distribution
python build.py --mode dir

# Build with installer creation
python build.py --installer
```

## 🎮 Usage Guide

### Basic Operation
1. **Select Audio Device**: Choose your microphone or system audio (Stereo Mix)
2. **Start Transcription**: Click "Start Transcription" to begin real-time transcription
3. **Monitor Live Text**: Watch live transcription in the "Live Transcription" tab
4. **Generate Minutes**: Click "End & Generate Minutes" to create meeting summary

### Audio Device Setup
- **For Microphones**: Select any available microphone device
- **For System Audio**: Enable "Stereo Mix" in Windows sound settings, then select it
- **Active Audio Detection**: Devices with 🔊 icon indicate active audio

### Professional Features
- **Session Management**: Start/stop transcription sessions with professional controls
- **Live Audio Monitoring**: Real-time audio level meter
- **Tabbed Interface**: Separate views for live transcription and meeting minutes
- **Status Indicators**: Clear feedback on application state

## 🏗️ Architecture

### AI Models
- **Transcription**: Whisper Turbo (809M parameters, ~6GB VRAM)
- **Summarization**: Gemma 2B with 4-bit quantization (~200MB VRAM)
- **Total VRAM Usage**: ~6.2GB (well within 8GB limit)

### Audio Processing Pipeline
- **Input**: PyCaw active device detection + PyAudioWPatch system audio capture
- **Processing**: Real-time 3-second chunks with 0.5-second overlap
- **Enhancement**: Voice Activity Detection for optimal transcription
- **Output**: Live text stream + accumulated transcript for summarization

### Threading Architecture
- **Main Thread**: PyQt6 GUI responsiveness
- **Audio Thread**: Continuous audio capture with minimal latency
- **Transcription Thread**: AI model processing with CUDA acceleration
- **Summarization Thread**: Meeting minutes generation on demand

## 🐳 Docker Deployment

### Build Container
```bash
docker build -t thought-lume-app .
```

### Run with GPU Support

#### Windows (WSL2 + X Server)
```bash
docker run --rm -it --gpus all -e DISPLAY=$(cat /etc/resolv.conf | grep nameserver | awk '{print $2; exit;}'):0.0 --device /dev/snd thought-lume-app
```

#### Linux
```bash
docker run --rm -it --gpus all -e DISPLAY=$DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix --device /dev/snd thought-lume-app
```

## 📊 System Requirements

### Minimum Requirements
- **OS**: Windows 10/11, Linux (via Docker)
- **RAM**: 8GB system RAM
- **GPU**: 4GB VRAM (CPU fallback available)
- **Storage**: 10GB for models and application

### Recommended Specifications
- **OS**: Windows 11 with latest audio drivers
- **RAM**: 16GB system RAM
- **GPU**: NVIDIA RTX series with 8GB+ VRAM
- **Storage**: SSD with 15GB available space
- **Audio**: WASAPI-compatible audio devices

## 🔧 Configuration

### Model Management
Models are automatically downloaded to `~/.thought_lume/models/`:
- **Whisper Turbo**: ~2.5GB download
- **Gemma 2B**: ~4.5GB download
- **Total Cache Size**: ~7GB

### Audio Configuration
The application automatically prioritizes:
1. WASAPI devices (modern Windows audio)
2. Active audio devices (marked with 🔊)
3. DirectSound devices (fallback)
4. MME devices (legacy, lowest priority)

## 🏢 Enterprise Deployment

### MSI Installer Creation
```bash
# Install WiX Toolset
# Create MSI installer
python build.py --installer

# Deploy via Group Policy
# Use standard MSI deployment procedures
```

### Corporate Features
- **Silent Installation**: MSI supports `/quiet` parameter
- **Centralized Model Cache**: Network-shared model storage
- **Group Policy Deployment**: Standard Windows enterprise tools
- **No Internet Required**: Offline operation after initial setup

## 🛠️ Development

### Project Structure
```
thought-lume/
├── main.py              # Application entry point
├── transcription.py     # Whisper transcription worker
├── summarizer.py        # Gemma summarization worker
├── audio_listener.py    # Audio capture with PyAudioWPatch
├── device_manager.py    # PyCaw device detection
├── model_manager.py     # Model download and caching
├── thought_lume.spec    # PyInstaller configuration
├── packaging_hooks/     # Custom PyInstaller hooks
├── build.py            # Automated build script
└── requirements.txt    # Python dependencies
```

### Contributing
1. Fork the repository
2. Create feature branch: `git checkout -b feature-name`
3. Test on Windows with various audio devices
4. Submit pull request with detailed description

## 📝 Changelog

### v2.0.0 - Advanced AI Features
- ✅ Upgraded to Whisper Turbo model
- ✅ Added Gemma 2B summarization
- ✅ Professional UI with meeting minutes
- ✅ PyCaw active audio detection
- ✅ PyAudioWPatch system audio capture
- ✅ Model caching and download system
- ✅ PyInstaller packaging with custom hooks

### v1.0.0 - Initial Release
- Basic Whisper base.en transcription
- Simple audio device selection
- Real-time loudness meter
- Basic PyQt6 interface

## 🔍 Troubleshooting

### Common Issues
- **CUDA Out of Memory**: Use CPU fallback or reduce model size
- **Audio Device Not Found**: Check Windows audio settings and enable Stereo Mix
- **Model Download Fails**: Verify internet connection and firewall settings
- **Application Won't Start**: Check Python version and dependencies

### Support
- Check system requirements match your hardware
- Verify CUDA drivers are installed for GPU acceleration
- Ensure Windows audio drivers are up to date
- Review application logs for detailed error information

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **OpenAI** for the Whisper speech recognition model
- **Google** for the Gemma language model
- **Anthropic** for AI development guidance
- **PyQt** team for the excellent GUI framework
- **SYSTRAN** for the faster-whisper implementation
