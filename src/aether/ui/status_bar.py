"""
Status Bar for Aether
"""

from PySide6.QtWidgets import QStatusBar, QLabel
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont


class StatusBar(QStatusBar):
    """Enhanced status bar with system information display."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        """Initialize the status bar UI."""
        from ui.dashboard import create_transparent_label
        
        # Permanent widgets
        label_style = "color: #ffffff; padding: 0 10px; font-size: 11px;"
        self.cpu_label = create_transparent_label("CPU: --%", label_style)
        self.memory_label = create_transparent_label("RAM: --%", label_style)
        self.disk_label = create_transparent_label("Disk: --%", label_style)

        # Add permanent widgets
        self.addPermanentWidget(self.cpu_label)
        self.addPermanentWidget(self.memory_label)
        self.addPermanentWidget(self.disk_label)

        # Initial message
        self.showMessage("Aether System Monitor - Ready", 0)

    def update_metrics(self, metrics):
        """Update status bar with current metrics."""
        try:
            # Update CPU
            cpu_percent = metrics.get('cpu', {}).get('usage_percent', 0)
            self.cpu_label.setText(f"CPU: {cpu_percent:.1f}%")

            # Update Memory
            memory_percent = metrics.get('memory', {}).get('usage_percent', 0)
            self.memory_label.setText(f"RAM: {memory_percent:.1f}%")

            # Update Disk (primary drive)
            storage_info = metrics.get('storage', {})
            drives = storage_info.get('drives', [])
            if drives:
                primary_drive = drives[0]
                disk_percent = primary_drive.get('usage_percent', 0)
                self.disk_label.setText(f"Disk: {disk_percent:.1f}%")
            else:
                self.disk_label.setText("Disk: --%")

        except Exception as e:
            # Fallback on error
            self.cpu_label.setText("CPU: --%")
            self.memory_label.setText("RAM: --%")
            self.disk_label.setText("Disk: --%")
