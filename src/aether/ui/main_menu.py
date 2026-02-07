"""
Main Menu for Aether
"""

from PySide6.QtWidgets import QMenuBar, QMenu
from PySide6.QtGui import QAction
from PySide6.QtCore import Signal, QObject


class MainMenu(QMenuBar):
    """Main menu bar with application actions."""

    # Signals
    exit_requested = Signal()
    settings_requested = Signal()
    about_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_menus()

    def init_menus(self):
        """Initialize all menu items."""
        # File menu
        file_menu = self.addMenu("&File")

        exit_action = QAction("&Exit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.exit_requested.emit)
        file_menu.addAction(exit_action)

        # Tools menu
        tools_menu = self.addMenu("&Tools")

        cleanup_action = QAction("&System Cleanup", self)
        cleanup_action.setShortcut("Ctrl+C")
        cleanup_action.triggered.connect(lambda: self.parent().switch_page('cleanup'))
        tools_menu.addAction(cleanup_action)

        ram_action = QAction("Clear &RAM", self)
        ram_action.setShortcut("Ctrl+R")
        ram_action.triggered.connect(self.parent().quick_clear_ram)
        tools_menu.addAction(ram_action)

        # View menu
        view_menu = self.addMenu("&View")

        dashboard_action = QAction("&Dashboard", self)
        dashboard_action.setShortcut("Ctrl+D")
        dashboard_action.triggered.connect(lambda: self.parent().switch_page('dashboard'))
        view_menu.addAction(dashboard_action)

        network_action = QAction("&Network", self)
        network_action.setShortcut("Ctrl+N")
        network_action.triggered.connect(lambda: self.parent().switch_page('network'))
        view_menu.addAction(network_action)

        apps_action = QAction("&Applications", self)
        apps_action.setShortcut("Ctrl+A")
        apps_action.triggered.connect(lambda: self.parent().switch_page('apps'))
        view_menu.addAction(apps_action)

        tweaks_action = QAction("&Tweaks", self)
        tweaks_action.setShortcut("Ctrl+T")
        tweaks_action.triggered.connect(lambda: self.parent().switch_page('tweaks'))
        view_menu.addAction(tweaks_action)

        reports_action = QAction("&Reports", self)
        reports_action.setShortcut("Ctrl+L")
        reports_action.triggered.connect(lambda: self.parent().switch_page('reports'))
        view_menu.addAction(reports_action)

        # Settings menu
        settings_menu = self.addMenu("&Settings")

        preferences_action = QAction("&Preferences", self)
        preferences_action.setShortcut("Ctrl+P")
        preferences_action.triggered.connect(lambda: self.parent().switch_page('settings'))
        settings_menu.addAction(preferences_action)

        # Help menu
        help_menu = self.addMenu("&Help")

        about_action = QAction("&About Aether", self)
        about_action.triggered.connect(self.about_requested.emit)
        help_menu.addAction(about_action)
