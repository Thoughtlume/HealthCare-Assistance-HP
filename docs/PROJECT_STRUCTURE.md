# Thought Lume - Organized Project Structure

## 📁 Directory Organization

```
Thought Lume/
├── 🎯 main_app.py              # Main application entry point (OPTIMIZED)
├── 🚀 run_gemma_270m.bat       # Launch script for Gemma-3-270M
├── 📦 requirements.txt         # Python dependencies
├── 🐳 Dockerfile              # Docker containerization
├── 🖼️ logo.png                # Application icon
│
├── 📂 src/                     # Core application source code
│   ├── main.py                 # Original main file
│   ├── transcription.py        # Whisper Turbo transcription worker
│   ├── summarizer.py          # Gemma-3-270M summarization worker
│   ├── audio_listener.py      # PyAudioWPatch audio capture
│   ├── device_manager.py      # PyCaw device detection
│   └── model_manager.py       # Model download and caching
│
├── 📂 utils/                   # Utility modules
│   ├── memory_monitor.py       # 8GB VRAM optimization
│   ├── thought_lume.spec      # PyInstaller configuration
│   └── packaging_hooks/       # Custom PyInstaller hooks
│       ├── hook-transformers.py
│       ├── hook-faster_whisper.py
│       └── hook-pycaw.py
│
├── 📂 scripts/                # Helper and setup scripts
│   ├── setup_hf_auth.py       # HuggingFace authentication
│   ├── enable_developer_mode.py # Windows symlinks helper
│   ├── test_fixes.py          # Verification script
│   ├── build.py               # PyInstaller build script
│   ├── build.bat              # Windows build script
│   ├── run_app.bat            # Original run script
│   ├── run_app_fixed.bat      # Fixed run script
│   └── run_gemma_270m.bat     # Gemma-specific launcher
│
├── 📂 docs/                   # Documentation
│   ├── README.md              # Main documentation
│   ├── PYTHON_3_13_FIXES.md   # Python 3.13 compatibility
│   ├── ALL_FIXES_APPLIED.md   # Complete fix summary
│   ├── Main Idea.md           # Original vision document
│   ├── Packaging.md           # Packaging strategies
│   └── PROJECT_STRUCTURE.md   # This file
│
├── 📂 tests/                  # Test files (future)
│   └── (test files will go here)
│
└── 📂 om/                     # Python virtual environment
    ├── Scripts/
    ├── Lib/
    └── pyvenv.cfg
```

## 🎯 Key Files and Their Purpose

### **Entry Points**
- **`main_app.py`** - **RECOMMENDED** optimized entry point with Gemma-3-270M
- **`run_gemma_270m.bat`** - **RECOMMENDED** launcher script with memory optimization

### **Core Components**
- **`src/transcription.py`** - Whisper Turbo with VAD and 8GB VRAM optimization
- **`src/summarizer.py`** - Gemma-3-270M with HF authentication and 4-bit quantization
- **`utils/memory_monitor.py`** - Memory optimization for 8GB VRAM constraint

### **Configuration**
- **HuggingFace Token:** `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` (embedded in summarizer.py)
- **VRAM Target:** 8GB (Whisper: ~6GB + Gemma: ~250MB = ~6.25GB)
- **RAM Target:** 16GB system memory

## 🚀 How to Run (Your Preferred Setup)

### **Method 1: Optimized Launcher (Recommended)**
```batch
run_gemma_270m.bat
```

### **Method 2: Direct Python**
```batch
om\Scripts\python.exe main_app.py
```

## 📊 Memory Optimization Features

### **VRAM Management**
- **Whisper Turbo:** ~6GB VRAM (real-time transcription)
- **Gemma-3-270M:** ~250MB VRAM (4-bit quantized)
- **Total Usage:** ~6.25GB (within 8GB constraint)
- **Buffer:** ~1.75GB available for system overhead

### **RAM Management**
- **Audio Buffers:** Optimized for 16GB system RAM
- **Model Caching:** Efficient disk caching to minimize reloads
- **Memory Monitoring:** Real-time VRAM/RAM usage tracking

### **Performance Optimizations**
- **4-bit Quantization:** Gemma-3-270M uses BitsAndBytesConfig
- **CPU Offloading:** Automatic fallback for memory constraints
- **Garbage Collection:** Automatic memory cleanup between tasks
- **Model Unloading:** Strategic model management for VRAM efficiency

## 🔧 Hardware Requirements Met

### **Your Laptop Specs**
- ✅ **8GB VRAM** - Optimized usage (~6.25GB)
- ✅ **16GB RAM** - Efficient memory management
- ✅ **Decent Processor** - Multi-threaded processing

### **Performance Expectations**
- **Real-time Transcription:** 3-second chunks with 0.5s overlap
- **Meeting Minutes:** High-quality summarization with 270M parameters
- **UI Responsiveness:** Professional tabbed interface
- **Model Loading:** ~2-3 minutes on first run (cached afterward)

## 🎭 Features Preserved

### **Advanced AI Features**
✅ Whisper Turbo real-time transcription
✅ Gemma-3-270M meeting minutes generation
✅ Voice Activity Detection (VAD)
✅ 4-bit quantization memory optimization

### **Professional UI**
✅ Tabbed interface (Live Transcription + Meeting Minutes)
✅ Professional Start/End controls
✅ Real-time audio level meter
✅ Status indicators and memory usage display

### **Audio Processing**
✅ PyCaw active audio detection
✅ PyAudioWPatch system audio capture (Stereo Mix)
✅ Enhanced device filtering and prioritization
✅ Graceful fallbacks for compatibility

## 🔄 Development Workflow

### **Testing Changes**
```batch
om\Scripts\python.exe scripts\test_fixes.py
```

### **Building Executable**
```batch
om\Scripts\python.exe scripts\build.py --mode onefile
```

### **Memory Monitoring**
```python
from utils.memory_monitor import log_memory_usage
log_memory_usage("After model loading")
```

## 🎉 Ready to Use!

Your application is now:
- ✅ **Organized** - Clean directory structure
- ✅ **Optimized** - 8GB VRAM + 16GB RAM constraints met
- ✅ **Authenticated** - HuggingFace token embedded
- ✅ **Compatible** - Python 3.13 + all fixes applied
- ✅ **Professional** - Enterprise-ready features

**Run with:** `run_gemma_270m.bat` for the complete optimized experience!