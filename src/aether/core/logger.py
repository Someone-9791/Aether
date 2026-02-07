"""
Aether Logging System - Silent operation with optional file logging
"""

import logging
import sys
from pathlib import Path
from datetime import datetime

class AetherLogger:
    def __init__(self):
        self.logger = logging.getLogger('Aether')
        self.logger.setLevel(logging.INFO)

        # Create logs directory if it doesn't exist
        self.logs_dir = Path(__file__).parent.parent / "logs"
        self.logs_dir.mkdir(exist_ok=True)

        # Create formatter
        self.formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

        # Add console handler (silent mode)
        self.console_handler = logging.StreamHandler(sys.stdout)
        self.console_handler.setLevel(logging.INFO)
        self.console_handler.setFormatter(self.formatter)
        self.logger.addHandler(self.console_handler)

        # Add file handler
        self.log_file = self.logs_dir / f"aether_{datetime.now().strftime('%Y%m%d')}.log"
        self.file_handler = logging.FileHandler(self.log_file)
        self.file_handler.setLevel(logging.DEBUG)
        self.file_handler.setFormatter(self.formatter)
        self.logger.addHandler(self.file_handler)

    def log_info(self, message):
        self.logger.info(message)

    def log_warning(self, message):
        self.logger.warning(message)

    def log_error(self, message):
        self.logger.error(message)

    def log_debug(self, message):
        self.logger.debug(message)

# Global logger instance
logger = AetherLogger()

def log_info(message):
    logger.log_info(message)

def log_warning(message):
    logger.log_warning(message)

def log_error(message):
    logger.log_error(message)

def log_debug(message):
    logger.log_debug(message)

def init_silent_mode():
    """Initialize silent mode - hide console output"""
    try:
        if sys.platform == "win32":
            import ctypes
            kernel32 = ctypes.windll.kernel32
            user32 = ctypes.windll.user32

            # Get console window handle
            kernel32.GetConsoleWindow.restype = ctypes.c_void_p
            console_window = kernel32.GetConsoleWindow()

            if console_window:
                # Hide the console window
                user32.ShowWindow(console_window, 0)  # SW_HIDE = 0
    except Exception:
        pass  # Silently fail if we can't hide console