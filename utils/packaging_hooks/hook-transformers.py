"""
Custom PyInstaller hook for transformers library
Ensures all model files and tokenizers are properly included
"""

import pkgutil
import transformers.models
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

# Collect all transformers model modules
hiddenimports = []

# Add all model modules
hiddenimports += [
    f"transformers.models.{name}"
    for _, name, is_pkg in pkgutil.iter_modules(transformers.models.__path__)
    if is_pkg
]

# Add specific modules that might be missed
hiddenimports += [
    'transformers.modeling_utils',
    'transformers.tokenization_utils',
    'transformers.tokenization_utils_base',
    'transformers.tokenization_utils_fast',
    'transformers.configuration_utils',
    'transformers.file_utils',
    'transformers.generation.utils',
    'transformers.models.auto.modeling_auto',
    'transformers.models.auto.tokenization_auto',
    'transformers.models.auto.configuration_auto',
    'transformers.integrations',
]

# Collect data files
datas = collect_data_files('transformers', include_py_files=True)

# Add tokenizer files
datas += collect_data_files('tokenizers')