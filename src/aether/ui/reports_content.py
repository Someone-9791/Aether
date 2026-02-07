"""
Reports Content Page for Aether
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTextEdit, QPushButton,
    QHBoxLayout, QListWidget, QListWidgetItem
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from pathlib import Path
from .theme import AetherStyle
from .controller_navigation import ControllerNavigationMixin


class ReportsContent(QWidget, ControllerNavigationMixin):
    """Reports and logs content page."""

    def __init__(self):
        super().__init__()
        self.init_controller_navigation()
        self.init_ui()
        self.load_reports()

    def init_ui(self):
        """Initialize the UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(AetherStyle.MARGIN_LARGE, AetherStyle.MARGIN_LARGE, AetherStyle.MARGIN_LARGE, AetherStyle.MARGIN_LARGE)
        layout.setSpacing(AetherStyle.MARGIN_MEDIUM)

        # Title
        title = AetherStyle.create_title_label("Reports & Logs")
        layout.addWidget(title)

        # Subtitle
        subtitle = AetherStyle.create_subtitle_label("View system reports, logs, and diagnostic information")
        layout.addWidget(subtitle)

        # Reports list
        reports_group = AetherStyle.create_group_box("Available Reports")
        reports_layout = QVBoxLayout(reports_group)

        self.reports_list = QListWidget()
        self.reports_list.setAlternatingRowColors(True)
        self.reports_list.setStyleSheet(AetherStyle.get_list_widget_style())
        self.reports_list.itemDoubleClicked.connect(self.view_report)
        reports_layout.addWidget(self.reports_list)

        # Control buttons
        button_layout = QHBoxLayout()

        self.view_btn = AetherStyle.create_primary_button("View Selected")
        self.view_btn.clicked.connect(self.view_selected_report)
        button_layout.addWidget(self.view_btn)

        self.refresh_btn = AetherStyle.create_secondary_button("Refresh")
        self.refresh_btn.clicked.connect(self.load_reports)
        button_layout.addWidget(self.refresh_btn)

        reports_layout.addLayout(button_layout)

        layout.addWidget(reports_group)

        # Report content viewer
        content_group = AetherStyle.create_group_box("Report Content")
        content_layout = QVBoxLayout(content_group)

        self.report_viewer = QTextEdit()
        self.report_viewer.setReadOnly(True)
        self.report_viewer.setFont(AetherStyle.CODE_FONT)
        self.report_viewer.setStyleSheet(AetherStyle.get_text_edit_style())
        content_layout.addWidget(self.report_viewer)

        layout.addWidget(content_group)

        # Results area
        results_group = AetherStyle.create_group_box("Status")
        results_layout = QVBoxLayout(results_group)

        from ui.dashboard import create_transparent_label
        self.status_text = create_transparent_label("Double-click a report to view it, or select and click 'View Selected'.", f"color: {AetherStyle.SECONDARY_TEXT};")
        self.status_text.setWordWrap(True)
        self.status_text.setFont(AetherStyle.SUBTITLE_FONT)
        results_layout.addWidget(self.status_text)

        layout.addWidget(results_group)

        layout.addStretch()

    def showEvent(self, event):
        """Rebuild focusable widget list when page is shown"""
        super().showEvent(event)
        self.rebuild_focusable_list()

    def load_reports(self):
        """Load available reports and logs."""
        self.reports_list.clear()

        # Add log files
        logs_dir = Path(__file__).parent.parent / "logs"
        if logs_dir.exists():
            for log_file in logs_dir.glob("*.log"):
                item = QListWidgetItem(f"Log: {log_file.name}")
                item.setData(Qt.UserRole, str(log_file))
                self.reports_list.addItem(item)

        # Add sample reports
        sample_reports = [
            "System Cleanup Report",
            "Performance Analysis",
            "Network Usage Report",
            "Application Usage Report"
        ]

        for report in sample_reports:
            item = QListWidgetItem(f"Report: {report}")
            item.setData(Qt.UserRole, f"sample:{report}")
            self.reports_list.addItem(item)

    def view_selected_report(self):
        """View the selected report."""
        current_item = self.reports_list.currentItem()
        if current_item:
            self.view_report(current_item)

    def view_report(self, item):
        """View a report item."""
        try:
            data = item.data(Qt.UserRole)

            if isinstance(data, str) and data.startswith("sample:"):
                # Sample report
                report_name = data[7:]  # Remove "sample:" prefix
                content = self.generate_sample_report(report_name)
            else:
                # Log file
                with open(data, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()

            self.report_viewer.setText(content)

        except Exception as e:
            self.report_viewer.setText(f"Error loading report: {e}")

    def generate_sample_report(self, report_name):
        """Generate a sample report."""
        if report_name == "System Cleanup Report":
            return """System Cleanup Report
========================

Cleanup Summary:
- Temporary files removed: 1,234
- Cache files cleared: 567
- Log files cleaned: 89
- Recycle bin emptied: 123 items

Total space recovered: 2.3 GB

Cleanup completed successfully on: 2025-01-26
"""

        elif report_name == "Performance Analysis":
            return """Performance Analysis Report
===========================

CPU Performance:
- Average usage: 45%
- Peak usage: 89%
- Idle time: 55%

Memory Performance:
- Average usage: 62%
- Peak usage: 87%
- Available memory: 4.2 GB

Disk Performance:
- Read speed: 120 MB/s
- Write speed: 95 MB/s
- Response time: 12ms

Recommendations:
- Consider upgrading RAM for better performance
- Disk cleanup recommended
"""

        elif report_name == "Network Usage Report":
            return """Network Usage Report
======================

Total Data Transfer:
- Uploaded: 1.2 GB
- Downloaded: 3.4 GB
- Total: 4.6 GB

Active Connections: 12
Network Interfaces: 2

Top Applications by Network Usage:
1. Chrome: 1.8 GB
2. Steam: 1.2 GB
3. VS Code: 0.9 GB
4. Discord: 0.7 GB
"""

        elif report_name == "Application Usage Report":
            return """Application Usage Report
==========================

Most Used Applications:
1. Chrome - 4h 32m
2. VS Code - 3h 15m
3. Discord - 2h 45m
4. Steam - 2h 12m

System Uptime: 12h 34m
Total Applications Launched: 23
"""

        return f"Sample report: {report_name}"