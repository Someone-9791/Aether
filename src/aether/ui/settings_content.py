"""
Settings Content Page for Aether
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QCheckBox, QSpinBox,
    QPushButton, QHBoxLayout, QComboBox,
    QFormLayout, QTabWidget, QTreeWidget, QTreeWidgetItem
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont
from .theme import AetherStyle
from .controller_navigation import ControllerNavigationMixin
from core.enhanced_tweak_engine import EnhancedTweakEngine, TweakStatus
import os
import json


class SettingsContent(QWidget, ControllerNavigationMixin):
    """Settings content page."""

    def __init__(self):
        super().__init__()
        self.init_controller_navigation()
        
        # Initialize tweak engine for settings tweaks
        self.tweak_engine = EnhancedTweakEngine()
        self.settings_tweaks = []
        self.settings_tweak_execution_worker = None
        
        self.init_ui()
        self.load_settings()

    def init_ui(self):
        """Initialize the UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(AetherStyle.MARGIN_LARGE, AetherStyle.MARGIN_LARGE, AetherStyle.MARGIN_LARGE, AetherStyle.MARGIN_LARGE)
        layout.setSpacing(AetherStyle.MARGIN_MEDIUM)

        # Title
        title = AetherStyle.create_title_label("Settings")
        layout.addWidget(title)

        # Subtitle
        subtitle = AetherStyle.create_subtitle_label("Configure application preferences and behavior")
        layout.addWidget(subtitle)

        # Tab widget for different settings categories
        self.tab_widget = QTabWidget()

        # General settings tab
        self.tab_widget.addTab(self.create_general_tab(), "General")

        # Monitoring settings tab
        self.tab_widget.addTab(self.create_monitoring_tab(), "Monitoring")

        # Appearance settings tab
        self.tab_widget.addTab(self.create_appearance_tab(), "Appearance")

        # System Tweaks tab
        self.tab_widget.addTab(self.create_tweaks_tab(), "System Tweaks")

        layout.addWidget(self.tab_widget)

        # Save button
        button_layout = QHBoxLayout()

        self.save_btn = AetherStyle.create_primary_button("Save Settings")
        self.save_btn.clicked.connect(self.save_settings)
        button_layout.addWidget(self.save_btn)

        button_layout.addStretch()

        layout.addLayout(button_layout)

        # Results area
        results_group = AetherStyle.create_group_box("Status")
        results_layout = QVBoxLayout(results_group)

        from ui.dashboard import create_transparent_label
        self.status_text = create_transparent_label("Configure your preferences using the tabs above. Click 'Save Settings' to apply changes.", f"color: {AetherStyle.SECONDARY_TEXT};")
        self.status_text.setWordWrap(True)
        self.status_text.setFont(AetherStyle.SUBTITLE_FONT)
        results_layout.addWidget(self.status_text)

        layout.addWidget(results_group)

        layout.addStretch()

    def create_general_tab(self):
        """Create the general settings tab."""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Startup settings
        startup_group = AetherStyle.create_group_box("Startup")
        startup_layout = QVBoxLayout(startup_group)

        self.startup_checkbox = QCheckBox("Start Aether automatically with Windows")
        self.minimize_checkbox = QCheckBox("Start minimized to system tray")

        startup_layout.addWidget(self.startup_checkbox)
        startup_layout.addWidget(self.minimize_checkbox)

        layout.addWidget(startup_group)

        # Update settings
        update_group = AetherStyle.create_group_box("Updates")
        update_layout = QVBoxLayout(update_group)

        self.update_checkbox = QCheckBox("Check for updates automatically")
        self.beta_checkbox = QCheckBox("Include beta releases")

        update_layout.addWidget(self.update_checkbox)
        update_layout.addWidget(self.beta_checkbox)

        layout.addWidget(update_group)

        layout.addStretch()
        return tab

    def create_monitoring_tab(self):
        """Create the monitoring settings tab."""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Update intervals
        intervals_group = AetherStyle.create_group_box("Update Intervals")
        intervals_layout = QFormLayout(intervals_group)

        self.cpu_interval = QSpinBox()
        self.cpu_interval.setRange(1, 60)
        self.cpu_interval.setSuffix(" seconds")
        intervals_layout.addRow("CPU Update:", self.cpu_interval)

        self.memory_interval = QSpinBox()
        self.memory_interval.setRange(1, 60)
        self.memory_interval.setSuffix(" seconds")
        intervals_layout.addRow("Memory Update:", self.memory_interval)

        self.disk_interval = QSpinBox()
        self.disk_interval.setRange(5, 300)
        self.disk_interval.setSuffix(" seconds")
        intervals_layout.addRow("Disk Update:", self.disk_interval)

        layout.addWidget(intervals_group)

        # Alerts
        alerts_group = AetherStyle.create_group_box("Alerts")
        alerts_layout = QVBoxLayout(alerts_group)

        self.cpu_alert_checkbox = QCheckBox("Alert when CPU usage exceeds:")
        self.cpu_alert_value = QSpinBox()
        self.cpu_alert_value.setRange(50, 100)
        self.cpu_alert_value.setSuffix("%")
        self.cpu_alert_value.setEnabled(False)

        self.cpu_alert_checkbox.stateChanged.connect(
            lambda: self.cpu_alert_value.setEnabled(self.cpu_alert_checkbox.isChecked())
        )

        alert_layout = QHBoxLayout()
        alert_layout.addWidget(self.cpu_alert_checkbox)
        alert_layout.addWidget(self.cpu_alert_value)
        alert_layout.addStretch()

        alerts_layout.addLayout(alert_layout)

        layout.addWidget(alerts_group)

        layout.addStretch()
        return tab

    def create_appearance_tab(self):
        """Create the appearance settings tab."""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Theme settings
        theme_group = AetherStyle.create_group_box("Theme")
        theme_layout = QVBoxLayout(theme_group)

        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Dark", "Light", "Auto"])
        from ui.dashboard import create_transparent_label
        theme_layout.addWidget(create_transparent_label("Color Theme:", ""))
        theme_layout.addWidget(self.theme_combo)

        layout.addWidget(theme_group)

        # Interface settings
        interface_group = AetherStyle.create_group_box("Interface")
        interface_layout = QVBoxLayout(interface_group)

        self.animations_checkbox = QCheckBox("Enable animations")
        self.animations_checkbox.setChecked(True)

        self.compact_view_checkbox = QCheckBox("Compact view")

        interface_layout.addWidget(self.animations_checkbox)
        interface_layout.addWidget(self.compact_view_checkbox)

        layout.addWidget(interface_group)

        layout.addStretch()
        return tab

    def showEvent(self, event):
        """Rebuild focusable widget list when page is shown"""
        super().showEvent(event)
        self.rebuild_focusable_list()

    def load_settings(self):
        """Load current settings."""
        # Load from settings file or use defaults
        try:
            import json
            # Get absolute path to config file
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            settings_file = os.path.join(base_dir, 'config', 'aether_settings.json')
            if os.path.exists(settings_file):
                with open(settings_file, 'r') as f:
                    settings = json.load(f)

                # Apply loaded settings
                self.startup_checkbox.setChecked(settings.get('auto_start', False))
                self.minimize_checkbox.setChecked(settings.get('start_minimized', False))
                self.update_checkbox.setChecked(settings.get('auto_update', True))
                self.beta_checkbox.setChecked(settings.get('beta_updates', False))

                self.cpu_interval.setValue(settings.get('cpu_interval', 2))
                self.memory_interval.setValue(settings.get('memory_interval', 2))
                self.disk_interval.setValue(settings.get('disk_interval', 10))

                self.cpu_alert_checkbox.setChecked(settings.get('cpu_alert_enabled', False))
                self.cpu_alert_value.setValue(settings.get('cpu_alert_threshold', 80))

                theme_index = self.theme_combo.findText(settings.get('theme', 'Dark'))
                if theme_index >= 0:
                    self.theme_combo.setCurrentIndex(theme_index)

                self.animations_checkbox.setChecked(settings.get('animations', True))
                self.compact_view_checkbox.setChecked(settings.get('compact_view', False))

        except Exception as e:
            print(f"Error loading settings: {e}")
            # Use defaults
            self.cpu_interval.setValue(2)
            self.memory_interval.setValue(2)
            self.disk_interval.setValue(10)
            self.cpu_alert_value.setValue(80)

    def save_settings(self):
        """Save current settings."""
        try:
            settings = {
                'auto_start': self.startup_checkbox.isChecked(),
                'start_minimized': self.minimize_checkbox.isChecked(),
                'auto_update': self.update_checkbox.isChecked(),
                'beta_updates': self.beta_checkbox.isChecked(),
                'cpu_interval': self.cpu_interval.value(),
                'memory_interval': self.memory_interval.value(),
                'disk_interval': self.disk_interval.value(),
                'cpu_alert_enabled': self.cpu_alert_checkbox.isChecked(),
                'cpu_alert_threshold': self.cpu_alert_value.value(),
                'theme': self.theme_combo.currentText(),
                'animations': self.animations_checkbox.isChecked(),
                'compact_view': self.compact_view_checkbox.isChecked()
            }

            import json
            # Get absolute path to config file
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            settings_file = os.path.join(base_dir, 'config', 'aether_settings.json')
            with open(settings_file, 'w') as f:
                json.dump(settings, f, indent=4)

            # Show success message
            self.status_text.setText("Settings saved successfully!")
            from PySide6.QtCore import QTimer
            QTimer.singleShot(3000, lambda: self.status_text.setText("Configure your preferences using the tabs above. Click 'Save Settings' to apply changes."))

        except Exception as e:
            print(f"Error saving settings: {e}")

    def create_tweaks_tab(self):
        """Create the system tweaks tab."""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Header
        from ui.dashboard import create_transparent_label
        header = create_transparent_label("System Tweaks", f"color: {AetherStyle.TEXT_COLOR}; margin-bottom: 10px;")
        header.setFont(AetherStyle.GROUP_FONT)
        layout.addWidget(header)

        # Description
        desc = create_transparent_label("Privacy, security, and system optimization tweaks", f"color: {AetherStyle.SECONDARY_TEXT}; margin-bottom: 15px;")
        desc.setFont(AetherStyle.SUBTITLE_FONT)
        layout.addWidget(desc)

        # Tweaks tree
        self.settings_tweaks_tree = QTreeWidget()
        self.settings_tweaks_tree.setHeaderLabel("System Tweaks (Select to apply)")
        self.settings_tweaks_tree.setAlternatingRowColors(True)
        self.settings_tweaks_tree.setMaximumHeight(300)
        self.settings_tweaks_tree.setStyleSheet(AetherStyle.get_tree_widget_style())
        self.settings_tweaks_tree.itemChanged.connect(self.on_settings_tweak_selection_changed)
        layout.addWidget(self.settings_tweaks_tree)

        # Apply button
        self.apply_settings_tweaks_btn = AetherStyle.create_primary_button("Apply Selected System Tweaks")
        self.apply_settings_tweaks_btn.clicked.connect(self.apply_selected_settings_tweaks)
        self.apply_settings_tweaks_btn.setEnabled(False)
        layout.addWidget(self.apply_settings_tweaks_btn)

        # Load settings tweaks
        self.load_settings_tweaks()

        return tab

    def load_settings_tweaks(self):
        """Load settings/privacy-related tweaks from the database."""
        try:
            from pathlib import Path
            database_path = Path("core/enhanced_tweak_database_v3_clean.json")
            all_tweaks = self.tweak_engine.load_tweaks_from_database(str(database_path))

            # Filter for settings/privacy tweaks
            self.settings_tweaks = []
            for tweak in all_tweaks:
                cat = tweak.get('category', '').lower()
                if cat in ['privacy', 'services', 'ui', 'storage']:
                    self.settings_tweaks.append(tweak)

            self.populate_settings_tweaks_tree()

        except Exception as e:
            print(f"Error loading settings tweaks: {e}")

    def populate_settings_tweaks_tree(self):
        """Populate the settings tweaks tree."""
        self.settings_tweaks_tree.clear()

        # Group by category
        categories = {}
        for tweak in self.settings_tweaks:
            cat = tweak.get('category', 'unknown')
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(tweak)

        for category_name, tweaks in sorted(categories.items()):
            # Create category item
            category_item = QTreeWidgetItem(self.settings_tweaks_tree)
            category_item.setText(0, f"{category_name.title()} Tweaks")
            category_item.setExpanded(True)
            
            for tweak in tweaks:
                item = QTreeWidgetItem(category_item)
                item.setText(0, tweak.get('name', 'Unknown'))
                item.setCheckState(0, Qt.Unchecked)
                # Store tweak data in the item
                item.setData(0, Qt.UserRole, tweak)

    def on_settings_tweak_selection_changed(self, item, column):
        """Handle settings tweak selection changes."""
        checked_items = []
        
        def count_checked_items(parent_item):
            for i in range(parent_item.childCount()):
                child = parent_item.child(i)
                if child.checkState(0) == Qt.Checked:
                    checked_items.append(child)
                count_checked_items(child)
        
        root = self.settings_tweaks_tree.invisibleRootItem()
        count_checked_items(root)

        self.apply_settings_tweaks_btn.setEnabled(len(checked_items) > 0)

    def apply_selected_settings_tweaks(self):
        """Apply the selected settings tweaks."""
        selected_tweaks = []
        
        def collect_selected_tweaks(parent_item):
            for i in range(parent_item.childCount()):
                child = parent_item.child(i)
                if child.checkState(0) == Qt.Checked:
                    tweak_data = child.data(0, Qt.UserRole)
                    if tweak_data:
                        selected_tweaks.append(tweak_data)
                collect_selected_tweaks(child)
        
        root = self.settings_tweaks_tree.invisibleRootItem()
        collect_selected_tweaks(root)

        if not selected_tweaks:
            return

        # Disable button during execution
        self.apply_settings_tweaks_btn.setEnabled(False)
        self.apply_settings_tweaks_btn.setText("Applying...")

        # Create and start execution worker
        self.settings_tweak_execution_worker = SettingsTweakExecutionWorker(selected_tweaks, self.tweak_engine)
        self.settings_tweak_execution_worker.progress_updated.connect(self.update_settings_tweak_progress)
        self.settings_tweak_execution_worker.tweak_completed.connect(self.on_settings_tweak_completed)
        self.settings_tweak_execution_worker.execution_finished.connect(self.on_settings_tweaks_execution_finished)
        self.settings_tweak_execution_worker.start()

    def update_settings_tweak_progress(self, message, percentage):
        """Update settings tweak execution progress."""
        self.status_text.setText(f"System tweak: {message}")

    def on_settings_tweak_completed(self, tweak_name, status, result):
        """Handle completion of individual settings tweak."""
        status_color = "#00ff00" if status == "SUCCESS" else "#ff0000"
        self.status_text.setText(f"System tweak '{tweak_name}': <span style='color:{status_color}'>{status}</span>")
        if result and result.strip():
            print(f"System tweak result: {result}")

    def on_settings_tweaks_execution_finished(self):
        """Handle completion of all settings tweaks execution."""
        self.apply_settings_tweaks_btn.setEnabled(True)
        self.apply_settings_tweaks_btn.setText("Apply Selected System Tweaks")
        self.status_text.setText("System tweaks execution completed.")
        self.settings_tweak_execution_worker = None


class SettingsTweakExecutionWorker(QThread):
    """Worker thread for executing settings tweaks."""

    progress_updated = Signal(str, int)
    tweak_completed = Signal(str, str, str)
    execution_finished = Signal()

    def __init__(self, tweaks_to_execute, engine):
        super().__init__()
        self.tweaks_to_execute = tweaks_to_execute
        self.engine = engine

    def run(self):
        """Execute the settings tweaks."""
        total_tweaks = len(self.tweaks_to_execute)

        for i, tweak_data in enumerate(self.tweaks_to_execute):
            tweak_name = tweak_data.get('name', 'Unknown')

            self.progress_updated.emit(f"Executing: {tweak_name}", int((i / total_tweaks) * 100))

            try:
                result = self.engine.execute_tweak(tweak_data)

                if result.status == TweakStatus.SUCCESS:
                    status = "SUCCESS"
                    result_text = result.output.strip() if result.output else "Completed successfully"
                elif result.status == TweakStatus.FAILED:
                    status = "FAILED"
                    result_text = result.error.strip() if result.error else "Unknown error"
                else:
                    status = "SKIPPED"
                    result_text = "Skipped"

                self.tweak_completed.emit(tweak_name, status, result_text)

            except Exception as e:
                self.tweak_completed.emit(tweak_name, "ERROR", str(e))

        self.progress_updated.emit("All system tweaks completed", 100)
        self.execution_finished.emit()