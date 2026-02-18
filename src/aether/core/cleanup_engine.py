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
        """Clean temporary files (older than 1 day)."""
        cleaned_files = 0
        failed_files = 0
        for temp_dir in self.temp_dirs:
            if os.path.exists(temp_dir):
                for root, dirs, files in os.walk(temp_dir):
                    for file in files:
                        try:
                            file_path = os.path.join(root, file)
                            # Only clean files older than 1 day (safety measure)
                            if os.path.getmtime(file_path) < time.time() - 24 * 60 * 60:
                                os.remove(file_path)
                                cleaned_files += 1
                        except Exception:
                            failed_files += 1
        return {'cleaned': cleaned_files, 'failed': failed_files}

    def cleanup_cache(self):
        """Clean system cache files."""
        cleaned_files = 0
        failed_files = 0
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
                            failed_files += 1
        return {'cleaned': cleaned_files, 'failed': failed_files}

    def cleanup_logs(self):
        """Clean log files."""
        cleaned_files = 0
        failed_files = 0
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
                                failed_files += 1
        return {'cleaned': cleaned_files, 'failed': failed_files}

    def empty_recycle_bin(self):
        """Empty the recycle bin."""
        if not WINSHELL_AVAILABLE:
            return {'cleaned': 0, 'failed': 1}  # Cannot empty recycle bin without winshell

        try:
            winshell.recycle_bin().empty(confirm=False, show_progress=False, sound=False)
            return {'cleaned': 1, 'failed': 0}  # Success
        except Exception:
            return {'cleaned': 0, 'failed': 1}

    def cleanup_browser_cache(self):
        """Clean browser cache files from common browsers."""
        cleaned_files = 0
        failed_files = 0
        
        # Browser cache paths (Chrome, Edge, Firefox)
        browser_cache_paths = [
            os.path.expanduser('~\\AppData\\Local\\Google\\Chrome\\User Data\\Default\\Cache'),
            os.path.expanduser('~\\AppData\\Local\\Google\\Chrome\\User Data\\Default\\Code Cache'),
            os.path.expanduser('~\\AppData\\Local\\Microsoft\\Edge\\User Data\\Default\\Cache'),
            os.path.expanduser('~\\AppData\\Local\\Microsoft\\Edge\\User Data\\Default\\Code Cache'),
            os.path.expanduser('~\\AppData\\Local\\Mozilla\\Firefox\\Profiles'),
        ]
        
        for cache_path in browser_cache_paths:
            if os.path.exists(cache_path):
                for root, dirs, files in os.walk(cache_path):
                    for file in files:
                        try:
                            file_path = os.path.join(root, file)
                            # Clean cache files older than 7 days
                            if os.path.getmtime(file_path) < time.time() - 7 * 24 * 60 * 60:
                                os.remove(file_path)
                                cleaned_files += 1
                        except Exception:
                            failed_files += 1
        
        return {'cleaned': cleaned_files, 'failed': failed_files}

    def cleanup_browser_cookies(self):
        """Clean browser cookies (note: may log out users)."""
        cleaned_files = 0
        failed_files = 0
        
        # Cookie database paths
        cookie_paths = [
            os.path.expanduser('~\\AppData\\Local\\Google\\Chrome\\User Data\\Default\\Cookies'),
            os.path.expanduser('~\\AppData\\Local\\Google\\Chrome\\User Data\\Default\\Cookies-journal'),
            os.path.expanduser('~\\AppData\\Local\\Microsoft\\Edge\\User Data\\Default\\Cookies'),
            os.path.expanduser('~\\AppData\\Local\\Microsoft\\Edge\\User Data\\Default\\Cookies-journal'),
            os.path.expanduser('~\\AppData\\Roaming\\Mozilla\\Firefox\\Profiles'),  # Contains cookies.sqlite
        ]
        
        for cookie_path in cookie_paths:
            if os.path.exists(cookie_path):
                if os.path.isfile(cookie_path):
                    try:
                        os.remove(cookie_path)
                        cleaned_files += 1
                    except Exception:
                        failed_files += 1
                else:
                    # Directory - look for cookie files
                    for root, dirs, files in os.walk(cookie_path):
                        for file in files:
                            if 'cookie' in file.lower():
                                try:
                                    file_path = os.path.join(root, file)
                                    os.remove(file_path)
                                    cleaned_files += 1
                                except Exception:
                                    failed_files += 1
        
        return {'cleaned': cleaned_files, 'failed': failed_files}

    def cleanup_browser_history(self):
        """Clean browser history databases."""
        cleaned_files = 0
        failed_files = 0
        
        # History database paths
        history_paths = [
            os.path.expanduser('~\\AppData\\Local\\Google\\Chrome\\User Data\\Default\\History'),
            os.path.expanduser('~\\AppData\\Local\\Google\\Chrome\\User Data\\Default\\History-journal'),
            os.path.expanduser('~\\AppData\\Local\\Microsoft\\Edge\\User Data\\Default\\History'),
            os.path.expanduser('~\\AppData\\Local\\Microsoft\\Edge\\User Data\\Default\\History-journal'),
            os.path.expanduser('~\\AppData\\Roaming\\Mozilla\\Firefox\\Profiles'),  # Contains places.sqlite
        ]
        
        for history_path in history_paths:
            if os.path.exists(history_path):
                if os.path.isfile(history_path):
                    try:
                        os.remove(history_path)
                        cleaned_files += 1
                    except Exception:
                        failed_files += 1
                else:
                    # Directory - look for history files
                    for root, dirs, files in os.walk(history_path):
                        for file in files:
                            if 'places.sqlite' in file.lower() or 'history' in file.lower():
                                try:
                                    file_path = os.path.join(root, file)
                                    os.remove(file_path)
                                    cleaned_files += 1
                                except Exception:
                                    failed_files += 1
        
        return {'cleaned': cleaned_files, 'failed': failed_files}

    def cleanup_recent_docs(self):
        """Clean Windows recent documents list."""
        cleaned_files = 0
        failed_files = 0
        
        recent_docs_path = os.path.expanduser('~\\AppData\\Roaming\\Microsoft\\Windows\\Recent')
        
        if os.path.exists(recent_docs_path):
            for file in os.listdir(recent_docs_path):
                try:
                    file_path = os.path.join(recent_docs_path, file)
                    if os.path.isfile(file_path):
                        os.remove(file_path)
                        cleaned_files += 1
                except Exception:
                    failed_files += 1
        
        return {'cleaned': cleaned_files, 'failed': failed_files}

    def cleanup_run_history(self):
        """Clean Windows Run dialog history."""
        cleaned_keys = 0
        failed_keys = 0
        
        try:
            import winreg
            # Run history is stored in registry
            key_path = r"Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\RunMRU"
            
            try:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_WRITE) as key:
                    # Try to delete all values
                    i = 0
                    while True:
                        try:
                            value_name = winreg.EnumValue(key, i)[0]
                            if value_name != "MRUList":  # Keep the MRUList key
                                winreg.DeleteValue(key, value_name)
                                cleaned_keys += 1
                            i += 1
                        except OSError:
                            break
            except FileNotFoundError:
                # Key doesn't exist, nothing to clean
                pass
            except Exception:
                failed_keys += 1
                
        except ImportError:
            failed_keys += 1
        
        return {'cleaned': cleaned_keys, 'failed': failed_keys}

    def flush_dns_cache(self):
        """Flush DNS resolver cache."""
        try:
            import subprocess
            result = subprocess.run(
                ['ipconfig', '/flushdns'],
                capture_output=True,
                timeout=10
            )
            if result.returncode == 0:
                return {'cleaned': 1, 'failed': 0}
            else:
                return {'cleaned': 0, 'failed': 1}
        except Exception:
            return {'cleaned': 0, 'failed': 1}

    def cleanup_thumbnail_cache(self):
        """Clean Windows thumbnail cache."""
        cleaned_files = 0
        failed_files = 0
        
        thumbnail_paths = [
            os.path.expanduser('~\\AppData\\Local\\Microsoft\\Windows\\Explorer'),
            os.path.expanduser('~\\AppData\\Local\\Microsoft\\Windows\\INetCache\\IE'),
        ]
        
        for thumb_path in thumbnail_paths:
            if os.path.exists(thumb_path):
                for root, dirs, files in os.walk(thumb_path):
                    for file in files:
                        if file.lower().endswith('.db') or 'thumbcache' in file.lower():
                            try:
                                file_path = os.path.join(root, file)
                                os.remove(file_path)
                                cleaned_files += 1
                            except Exception:
                                failed_files += 1
        
        return {'cleaned': cleaned_files, 'failed': failed_files}

    def cleanup_memory_dumps(self):
        """Clean Windows memory dump files."""
        cleaned_files = 0
        failed_files = 0
        
        dump_paths = [
            'C:\\Windows\\MEMORY.DMP',
            'C:\\Windows\\Minidump',
            os.path.expanduser('~\\AppData\\Local\\CrashDumps'),
        ]
        
        for dump_path in dump_paths:
            if os.path.exists(dump_path):
                if os.path.isfile(dump_path):
                    try:
                        os.remove(dump_path)
                        cleaned_files += 1
                    except Exception:
                        failed_files += 1
                else:
                    # Directory containing dump files
                    for file in os.listdir(dump_path):
                        try:
                            file_path = os.path.join(dump_path, file)
                            if os.path.isfile(file_path) and file.lower().endswith(('.dmp', '.mdmp')):
                                os.remove(file_path)
                                cleaned_files += 1
                        except Exception:
                            failed_files += 1
        
        return {'cleaned': cleaned_files, 'failed': failed_files}

