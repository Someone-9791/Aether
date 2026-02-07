"""
Aether Setup Script
Used for building standalone executables with cx_Freeze
"""

from cx_Freeze import setup, Executable
import sys
import os

# Dependencies are automatically detected, but we can fine-tune
build_exe_options = {
    "packages": [
        "PySide6",
        "PySide6.QtCore",
        "PySide6.QtGui",
        "PySide6.QtWidgets",
        "psutil",
        "wmi",
        "pynvml",
        "os",
        "sys",
        "platform",
        "threading",
        "functools",
        "typing",
        "pathlib",
        "json",
        "subprocess",
        "ctypes",
    ],
    "excludes": [
        "tkinter",
        "unittest",
        "pdb",
        "pydoc",
        "test",
    ],
    "include_files": [
        ("logo/", "logo/"),
        ("font/", "font/"),
        ("aether_settings.json", "aether_settings.json"),
    ],
    "include_msvcr": True,
    "optimize": 1,
}

# GUI applications require a different base on Windows
base = "Win32GUI" if sys.platform == "win32" else None

# Define executables
executables = [
    Executable(
        "main.py",
        base=base,
        target_name="Aether.exe",
        shortcut_name="Aether",
        shortcut_dir="DesktopFolder",
    )
]

setup(
    name="Aether",
    version="1.0.0",
    description="Advanced Hardware Monitoring Application",
    author="Someone",
    author_email="someone@example.com",
    url="https://github.com/yourusername/aether",
    options={"build_exe": build_exe_options},
    executables=executables,
)