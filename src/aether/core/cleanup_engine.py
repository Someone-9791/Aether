"""
Cleanup Engine for Aether
Handles system cleanup operations (temp files, cache, etc.)
"""

import os
import tempfile
import time

try:
    import winshell
    WINSHELL_AVAILABLE = True
except ImportError:
    WINSHELL_AVAILABLE = False

class CleanupEngine:
    def __init__(self):
        self.temp_dirs = [tempfile.gettempdir(), os.path.expanduser('~\\AppData\\Local\\Temp')]

    def run_cleanup(self):
        """Run general cleanup (temp files)."""
        return self.cleanup_temp_files()

    def cleanup_temp_files(self):
        """Clean temporary files."""
        cleaned_files = 0
        for temp_dir in self.temp_dirs:
            if os.path.exists(temp_dir):
                for root, dirs, files in os.walk(temp_dir):
                    for file in files:
                        try:
                            file_path = os.path.join(root, file)
                            os.remove(file_path)
                            cleaned_files += 1
                        except Exception:
                            pass
        return cleaned_files

    def cleanup_cache(self):
        """Clean system cache files."""
        cleaned_files = 0
        cache_dirs = [
            os.path.expanduser('~\\AppData\\Local\\Microsoft\\Windows\\INetCache'),
            os.path.expanduser('~\\AppData\\Local\\Microsoft\\Windows\\WebCache'),
            os.path.expanduser('~\\AppData\\Local\\Packages'),
        ]

        for cache_dir in cache_dirs:
            if os.path.exists(cache_dir):
                for root, dirs, files in os.walk(cache_dir):
                    for file in files:
                        try:
                            file_path = os.path.join(root, file)
                            # Only clean files older than 7 days
                            if os.path.getmtime(file_path) < time.time() - 7 * 24 * 60 * 60:
                                os.remove(file_path)
                                cleaned_files += 1
                        except Exception:
                            pass
        return cleaned_files

    def cleanup_logs(self):
        """Clean log files."""
        cleaned_files = 0
        log_dirs = [
            os.path.expanduser('~\\AppData\\Local\\Temp'),
            'C:\\Windows\\Logs',
            'C:\\Windows\\System32\\LogFiles',
        ]

        for log_dir in log_dirs:
            if os.path.exists(log_dir):
                for root, dirs, files in os.walk(log_dir):
                    for file in files:
                        if file.endswith(('.log', '.txt', '.old')):
                            try:
                                file_path = os.path.join(root, file)
                                # Only clean files older than 30 days
                                if os.path.getmtime(file_path) < time.time() - 30 * 24 * 60 * 60:
                                    os.remove(file_path)
                                    cleaned_files += 1
                            except Exception:
                                pass
        return cleaned_files

    def empty_recycle_bin(self):
        """Empty the recycle bin."""
        if not WINSHELL_AVAILABLE:
            return 0  # Cannot empty recycle bin without winshell

        try:
            winshell.recycle_bin().empty(confirm=False, show_progress=False, sound=False)
            return 1  # Success
        except Exception:
            return 0
