"""
Subprocess Patch for Aether
Provides run_hidden and helpers for silent process execution.
"""
import subprocess

def run_hidden(*args, **kwargs):
    # Run subprocess with hidden window (Windows only)
    startupinfo = None
    if hasattr(subprocess, 'STARTF_USESHOWWINDOW'):
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startupinfo.wShowWindow = 0
    return subprocess.Popen(*args, startupinfo=startupinfo, **kwargs)

def get_hidden_subprocess_kwargs(kwargs=None):
    return kwargs or {}
