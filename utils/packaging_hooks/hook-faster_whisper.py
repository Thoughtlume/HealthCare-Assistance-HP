"""
Custom PyInstaller hook for faster-whisper library
Ensures all necessary components are included
"""

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

# Collect all faster-whisper modules
hiddenimports = collect_submodules('faster_whisper')

# Add specific imports that might be missed
hiddenimports += [
    'faster_whisper.transcribe',
    'faster_whisper.audio',
    'faster_whisper.feature_extractor',
    'faster_whisper.tokenizer',
    'faster_whisper.vad',
    'ctranslate2',
]

# Collect data files
datas = collect_data_files('faster_whisper', include_py_files=True)