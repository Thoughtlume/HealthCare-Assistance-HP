"""
Custom PyInstaller hook for pycaw library
Ensures Windows audio components are properly included
"""

from PyInstaller.utils.hooks import collect_submodules

# Collect all pycaw modules
hiddenimports = collect_submodules('pycaw')

# Add specific imports
hiddenimports += [
    'pycaw.pycaw',
    'pycaw.constants',
    'pycaw.utils',
    'comtypes',
    'comtypes.client',
]