"""
System Tray Icon for Aether
"""

from PySide6.QtWidgets import QSystemTrayIcon, QMenu, QApplication
from PySide6.QtGui import QIcon, QAction, QColor, QPixmap
from PySide6.QtCore import Signal, QObject
import os


class TrayIcon(QObject):
    """System tray icon with context menu."""

    show_window_requested = Signal()
    exit_requested = Signal()

    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.tray_icon = None
        self.init_tray_icon()

    def init_tray_icon(self):
        """Initialize the system tray icon."""
        try:
            # Try to load icon
            icon_path = os.path.join(os.path.dirname(__file__), "..", "logo", "Aether_logo.png")
            if os.path.exists(icon_path):
                icon = QIcon(icon_path)
            else:
                # Fallback to default icon - use a standard icon that exists
                try:
                    icon = QApplication.style().standardIcon(QApplication.style().StandardPixmap.SP_MessageBoxInformation)
                except:
                    # If that fails, create a simple icon
                    from PySide6.QtGui import QPixmap
                    pixmap = QPixmap(16, 16)
                    pixmap.fill(QColor(0, 123, 212))  # Blue color
                    icon = QIcon(pixmap)

            self.tray_icon = QSystemTrayIcon(icon, self.main_window)
            self.tray_icon.setToolTip("Aether - System Monitor")

            # Create context menu
            menu = QMenu()

            # Show/Hide action
            show_action = QAction("Show Aether", self)
            show_action.triggered.connect(self.show_window)
            menu.addAction(show_action)

            menu.addSeparator()

            # Exit action
            exit_action = QAction("Exit", self)
            exit_action.triggered.connect(self.exit_app)
            menu.addAction(exit_action)

            self.tray_icon.setContextMenu(menu)
            self.tray_icon.activated.connect(self.on_tray_activated)

            # Show the tray icon
            self.tray_icon.show()

        except Exception as e:
            print(f"Failed to initialize tray icon: {e}")

    def show_window(self):
        """Show the main window."""
        self.main_window.show()
        self.main_window.raise_()
        self.main_window.activateWindow()

    def exit_app(self):
        """Exit the application."""
        self.exit_requested.emit()

    def on_tray_activated(self, reason):
        """Handle tray icon activation."""
        if reason == QSystemTrayIcon.DoubleClick:
            self.show_window()

    def hide(self):
        """Hide the tray icon."""
        if self.tray_icon:
            self.tray_icon.hide()
