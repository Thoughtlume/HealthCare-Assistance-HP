# Thought Lume - AI Transcription Application

## 🎯 Quick Start

### Launch the Application
```bash
launch_ui.bat
```

**OR**

```bash
python main_ui.py
```

## ✨ Features

- **Smooth Streaming Transcription**: No blinking, continuous text flow like LLM output
- **Non-Blocking Summary Generation**: UI never freezes, always responsive
- **Clean Minimal Design**: Black and white interface with large typography
- **Professional Device Selection**: Wide dropdown with clean device names
- **8-Word Context Display**: Better readability than single words
- **Real-Time AI Processing**: Whisper Turbo + Gemma AI integration

## 📁 Project Structure

```
Thought Lume/
├── main_ui.py              # 🎯 Main application (smooth UI)
├── launch_ui.bat          # 🚀 Easy launcher
├── main.py                # Original full-featured UI
├── run_cuda.bat           # CUDA environment launcher
├── src/                   # Core application modules
│   ├── smooth_text_display.py    # Smooth streaming components
│   ├── minimal_ui_components.py  # UI components
│   ├── transcription.py          # Whisper integration
│   ├── summarizer.py            # Gemma AI integration
│   └── model_manager*.py        # AI model management
├── docs/                  # Documentation
└── utils/                 # Build and packaging tools
```

## 🎮 Usage

1. **Launch**: Run `launch_ui.bat` or `python main_ui.py`
2. **Select Device**: Choose audio input from dropdown (top-right)
3. **Start Recording**: Click "Start" button
4. **Watch Streaming**: See words flow smoothly (no blinking)
5. **End Session**: Click "End" for instant summary generation
6. **View Results**: Summary appears in overlay

## 🔧 Technical Features

### Smooth Streaming
- **No blinking or flashing** during transcription
- **Continuous text flow** like professional LLM interfaces
- **8-word context** for better readability
- **Direct text updates** for maximum smoothness

### Non-Blocking Processing
- **Background threading** for AI processing
- **Responsive UI** that never freezes
- **Progress indicators** during summary generation
- **Immediate button feedback**

### Clean Device Names
- **Wide dropdown** (280px) fits full device names
- **Automatic cleaning** removes [mic], [array] prefixes
- **Professional appearance** in device selection

## 🎨 Design Philosophy

- **Minimal Black & White**: Clean, distraction-free interface
- **Large Typography**: 68pt Segoe UI Extra Light for maximum readability
- **No Visual Clutter**: Only essential elements visible
- **Smooth Animations**: Natural, professional transitions
- **Content First**: Transcribed text is the main focus

## 🚀 System Requirements

- **OS**: Windows 10/11
- **RAM**: 16GB recommended
- **GPU**: 8GB VRAM for full AI features
- **Audio**: WASAPI-compatible devices

## 📊 Performance

- **Transcription**: Real-time with Whisper Turbo (~6GB VRAM)
- **Summarization**: Background processing with Gemma AI (~1GB VRAM)
- **UI**: Smooth 60fps animations, always responsive
- **Memory**: Optimized for 8GB VRAM systems

---

**Experience smooth, professional AI transcription with a clean minimal interface!** 🎯