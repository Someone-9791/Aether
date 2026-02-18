"""
Theme Manager for Aether - Handles light/dark mode and visual styling
"""

from PySide6.QtCore import QObject, Signal


class ThemeManager(QObject):
    """Manages application themes and styling."""

    theme_changed = Signal(str)  # Emitted when theme changes

    def __init__(self):
        super().__init__()
        self.current_theme = "dark"

    def get_current_theme(self):
        """Get current theme name."""
        return {"name": self.current_theme}

    def set_theme(self, theme_name):
        """Set the current theme."""
        self.current_theme = theme_name
        
        # Update AetherTheme colors dynamically
        try:
            from ui.aether_theme import AetherTheme
            AetherTheme.apply_theme_mode(theme_name)
        except ImportError:
            pass  # Theme module not available
        
        self.theme_changed.emit(theme_name)

    def get_main_window_style(self):
        """Get CSS style for main window."""
        if self.current_theme == "dark":
            return """
                QMainWindow {
                    background-color: #1a1a1a;
                    color: #ffffff;
                }
                QWidget {
                    background-color: #1a1a1a;
                    color: #ffffff;
                }
                QLabel {
                    color: #ffffff;
                }
                QPushButton {
                    background-color: #333333;
                    color: #ffffff;
                    border: 1px solid #555555;
                    border-radius: 4px;
                    padding: 5px 10px;
                }
                QPushButton:hover {
                    background-color: #444444;
                }
                QTabWidget::pane {
                    border: 1px solid #444444;
                    background-color: #2a2a2a;
                }
                QTabBar::tab {
                    background-color: #333333;
                    color: #ffffff;
                    padding: 10px 20px;
                    border: 1px solid #444444;
                    border-bottom: none;
                    border-radius: 4px 4px 0 0;
                    margin-right: 2px;
                }
                QTabBar::tab:selected {
                    background-color: #0078d4;
                    color: #ffffff;
                }
                QTabBar::tab:hover {
                    background-color: #444444;
                }
                QGroupBox {
                    font-weight: bold;
                    border: 2px solid #444444;
                    border-radius: 5px;
                    margin-top: 1ex;
                    color: #ffffff;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    left: 10px;
                    padding: 0 10px 0 10px;
                }
                QProgressBar {
                    background-color: #333333;
                    border: none;
                    border-radius: 4px;
                    text-align: center;
                }
                QProgressBar::chunk {
                    background-color: #0078d4;
                    border-radius: 4px;
                }
                QTextEdit {
                    background-color: #2a2a2a;
                    color: #ffffff;
                    border: 1px solid #444444;
                    border-radius: 4px;
                }
                QScrollArea {
                    background-color: #1a1a1a;
                    border: none;
                }
                QScrollBar:vertical {
                    background-color: #333333;
                    width: 12px;
                    border-radius: 6px;
                }
                QScrollBar::handle:vertical {
                    background-color: #555555;
                    border-radius: 6px;
                }
                QScrollBar::handle:vertical:hover {
                    background-color: #666666;
                }
            """
        else:
            return """
                QMainWindow {
                    background-color: #f5f5f5;
                    color: #000000;
                }
                QWidget {
                    background-color: #f5f5f5;
                    color: #000000;
                }
                QLabel {
                    color: #000000;
                }
                QPushButton {
                    background-color: #ffffff;
                    color: #000000;
                    border: 1px solid #cccccc;
                    border-radius: 4px;
                    padding: 5px 10px;
                }
                QPushButton:hover {
                    background-color: #e6e6e6;
                }
                QTabWidget::pane {
                    border: 1px solid #cccccc;
                    background-color: #ffffff;
                }
                QTabBar::tab {
                    background-color: #f0f0f0;
                    color: #000000;
                    padding: 10px 20px;
                    border: 1px solid #cccccc;
                    border-bottom: none;
                    border-radius: 4px 4px 0 0;
                    margin-right: 2px;
                }
                QTabBar::tab:selected {
                    background-color: #0078d4;
                    color: #ffffff;
                }
                QTabBar::tab:hover {
                    background-color: #e0e0e0;
                }
                QGroupBox {
                    font-weight: bold;
                    border: 2px solid #cccccc;
                    border-radius: 5px;
                    margin-top: 1ex;
                    color: #000000;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    left: 10px;
                    padding: 0 10px 0 10px;
                }
                QProgressBar {
                    background-color: #e0e0e0;
                    border: none;
                    border-radius: 4px;
                    text-align: center;
                }
                QProgressBar::chunk {
                    background-color: #0078d4;
                    border-radius: 4px;
                }
                QTextEdit {
                    background-color: #ffffff;
                    color: #000000;
                    border: 1px solid #cccccc;
                    border-radius: 4px;
                }
                QScrollArea {
                    background-color: #f5f5f5;
                    border: none;
                }
                QScrollBar:vertical {
                    background-color: #e0e0e0;
                    width: 12px;
                    border-radius: 6px;
                }
                QScrollBar::handle:vertical {
                    background-color: #cccccc;
                    border-radius: 6px;
                }
                QScrollBar::handle:vertical:hover {
                    background-color: #aaaaaa;
                }
            """


# Global theme manager instance
theme_manager = ThemeManager()