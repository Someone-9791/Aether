"""
Reports Content Page for Aether
Modern design with AetherTheme styling
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTextEdit, QPushButton,
    QHBoxLayout, QListWidget, QListWidgetItem, QFrame
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from pathlib import Path
from .aether_theme import AetherTheme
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
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)

        # Title section
        title_section = QVBoxLayout()
        title_section.setSpacing(8)
        
        title = QLabel("Reports & Logs")
        title.setFont(QFont(AetherTheme.FONT_FAMILY, AetherTheme.FONT_SIZE_TITLE, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY};")
        title_section.addWidget(title)

        subtitle = QLabel("View system reports, logs, and diagnostic information")
        subtitle.setStyleSheet(f"color: {AetherTheme.TEXT_SECONDARY}; font-size: {AetherTheme.FONT_SIZE_BODY}px;")
        title_section.addWidget(subtitle)
        layout.addLayout(title_section)

        # Reports list
        reports_label = QLabel("Available Reports")
        reports_label.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY}; font-weight: {AetherTheme.WEIGHT_BOLD}; font-size: {AetherTheme.FONT_SIZE_BODY}px;")
        layout.addWidget(reports_label)

        self.reports_list = QListWidget()
        self.reports_list.setAlternatingRowColors(False)
        self.reports_list.setStyleSheet(AetherTheme.get_list_style())
        self.reports_list.itemDoubleClicked.connect(self.view_report)
        layout.addWidget(self.reports_list)

        # Control buttons
        button_layout = QHBoxLayout()

        self.view_btn = QPushButton("View Selected")
        self.view_btn.setStyleSheet(AetherTheme.get_button_style("primary"))
        self.view_btn.setMinimumHeight(44)
        self.view_btn.clicked.connect(self.view_selected_report)
        button_layout.addWidget(self.view_btn)

        self.refresh_btn = QPushButton("Refresh")
        self.refresh_btn.setStyleSheet(AetherTheme.get_button_style("secondary"))
        self.refresh_btn.setMinimumHeight(44)
        self.refresh_btn.clicked.connect(self.load_reports)
        button_layout.addWidget(self.refresh_btn)

        button_layout.addStretch()
        layout.addLayout(button_layout)

        # Report content viewer
        content_label = QLabel("Report Content")
        content_label.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY}; font-weight: {AetherTheme.WEIGHT_BOLD}; font-size: {AetherTheme.FONT_SIZE_BODY}px; margin-top: 16px;")
        layout.addWidget(content_label)

        self.report_viewer = QTextEdit()
        self.report_viewer.setReadOnly(True)
        self.report_viewer.setFont(QFont(AetherTheme.FONT_MONO, AetherTheme.FONT_SIZE_SMALL))
        self.report_viewer.setStyleSheet(f"""
            QTextEdit {{
                background-color: {AetherTheme.BG_SECONDARY};
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
                border-radius: {AetherTheme.RADIUS_LG}px;
                padding: 12px;
                color: {AetherTheme.TEXT_PRIMARY};
            }}
        """)
        layout.addWidget(self.report_viewer)

        # Status area
        status_frame = QFrame()
        status_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {AetherTheme.SURFACE_DEFAULT};
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
                border-radius: {AetherTheme.RADIUS_LG}px;
                padding: 16px;
            }}
        """)
        status_layout = QVBoxLayout(status_frame)

        self.status_text = QLabel("Double-click a report to view it, or select and click 'View Selected'.")
        self.status_text.setWordWrap(True)
        self.status_text.setStyleSheet(f"color: {AetherTheme.TEXT_SECONDARY}; font-size: {AetherTheme.FONT_SIZE_BODY}px;")
        status_layout.addWidget(self.status_text)

        layout.addWidget(status_frame)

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