# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for Thought Lume AI Transcription Application
This creates a professional packaged executable with all required AI libraries
"""

import sys
import os
from PyInstaller.utils.hooks import collect_data_files, collect_submodules, collect_dynamic_libs
from pathlib import Path

# Collect transformers and related data
transformers_datas = collect_data_files('transformers', include_py_files=True)
transformers_hiddenimports = collect_submodules('transformers')

# Collect tokenizers data
tokenizers_datas = collect_data_files('tokenizers', include_py_files=True)
tokenizers_hiddenimports = collect_submodules('tokenizers')

# Collect faster-whisper data
faster_whisper_datas = collect_data_files('faster_whisper', include_py_files=True)

# Collect PyQt6 data
pyqt6_datas = collect_data_files('PyQt6')

# Collect CUDA libraries if available
cuda_libs = []
try:
    cuda_libs = collect_dynamic_libs('torch')
except:
    pass

# All data files
datas = []
datas.extend(transformers_datas)
datas.extend(tokenizers_datas)
datas.extend(faster_whisper_datas)
datas.extend(pyqt6_datas)

# Add logo
if os.path.exists('logo.png'):
    datas.append(('logo.png', '.'))

# All hidden imports
hiddenimports = [
    # Core AI libraries
    'faster_whisper',
    'transformers',
    'transformers.models.whisper',
    'transformers.models.gemma',
    'transformers.models.gemma2',
    'torch',
    'torch.nn.functional',
    'torchaudio',
    'torchvision',

    # Quantization
    'bitsandbytes',
    'accelerate',

    # Audio processing
    'sounddevice',
    'numpy',
    'PyAudioWPatch',
    'pyaudiowpatch',

    # Windows audio
    'pycaw',
    'pycaw.pycaw',
    'comtypes',

    # PyQt6
    'PyQt6',
    'PyQt6.QtWidgets',
    'PyQt6.QtCore',
    'PyQt6.QtGui',

    # Additional dependencies
    'huggingface_hub',
    'requests',
    'regex',
    'sentencepiece',
    'safetensors',

    # Model specific
    'ctranslate2',
]

# Add collected hidden imports
hiddenimports.extend(transformers_hiddenimports)
hiddenimports.extend(tokenizers_hiddenimports)

# Binary files to include
binaries = []
binaries.extend(cuda_libs)

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=['packaging_hooks'],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Exclude unnecessary packages to reduce size
        'matplotlib',
        'scipy',
        'pandas',
        'jupyter',
        'notebook',
        'IPython',
        'tkinter',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=None)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='ThoughtLume',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # Windowed application
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='logo.png' if os.path.exists('logo.png') else None,
)

# Optional: Create a directory-based distribution instead of single file
# This can be faster to load and easier to debug
# Uncomment the following to create a directory distribution:

# coll = COLLECT(
#     exe,
#     a.binaries,
#     a.zipfiles,
#     a.datas,
#     strip=False,
#     upx=True,
#     upx_exclude=[],
#     name='ThoughtLume'
# )