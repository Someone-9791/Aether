"""
Settings Content Page for Aether
Modern design with AetherTheme styling
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QCheckBox, QSpinBox,
    QPushButton, QHBoxLayout, QComboBox,
    QFormLayout, QTabWidget, QTreeWidget, QTreeWidgetItem, QFrame
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont
from .aether_theme import AetherTheme
from .controller_navigation import ControllerNavigationMixin
from .updates_panel import UpdatesPanel
from core.enhanced_tweak_engine import EnhancedTweakEngine, TweakStatus
import os
import json


class SettingsContent(QWidget, ControllerNavigationMixin):
    """Settings content page."""
    
    # Signal emitted when settings are saved (passes cpu_interval value)
    settings_saved = Signal(dict)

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
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)

        # Title section
        title_section = QVBoxLayout()
        title_section.setSpacing(8)
        
        title = QLabel("Settings")
        title.setFont(QFont(AetherTheme.FONT_FAMILY, AetherTheme.FONT_SIZE_TITLE, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY};")
        title_section.addWidget(title)

        subtitle = QLabel("Configure application preferences and behavior")
        subtitle.setStyleSheet(f"color: {AetherTheme.TEXT_SECONDARY}; font-size: {AetherTheme.FONT_SIZE_BODY}px;")
        title_section.addWidget(subtitle)
        layout.addLayout(title_section)

        # Tab widget for different settings categories
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet(AetherTheme.get_tab_style())

        # General settings tab
        self.tab_widget.addTab(self.create_general_tab(), "General")

        # Monitoring settings tab
        self.tab_widget.addTab(self.create_monitoring_tab(), "Monitoring")

        # Appearance settings tab
        self.tab_widget.addTab(self.create_appearance_tab(), "Appearance")

        # System Tweaks tab
        self.tab_widget.addTab(self.create_tweaks_tab(), "System Tweaks")

        # Updates tab (tweak updater system)
        self.updates_panel = UpdatesPanel()
        self.tab_widget.addTab(self.updates_panel, "Updates")

        layout.addWidget(self.tab_widget)

        # Save button
        button_layout = QHBoxLayout()

        self.save_btn = QPushButton("Save Settings")
        self.save_btn.setStyleSheet(AetherTheme.get_button_style("primary"))
        self.save_btn.setMinimumHeight(44)
        self.save_btn.clicked.connect(self.save_settings)
        button_layout.addWidget(self.save_btn)

        button_layout.addStretch()

        layout.addLayout(button_layout)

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

        self.status_text = QLabel("Configure your preferences using the tabs above. Click 'Save Settings' to apply changes.")
        self.status_text.setWordWrap(True)
        self.status_text.setStyleSheet(f"color: {AetherTheme.TEXT_SECONDARY}; font-size: {AetherTheme.FONT_SIZE_BODY}px;")
        status_layout.addWidget(self.status_text)

        layout.addWidget(status_frame)

        layout.addStretch()

    def _create_group(self, title):
        """Create a styled group box"""
        group = QFrame()
        group.setStyleSheet(AetherTheme.get_groupbox_style().replace("QGroupBox", "QFrame"))
        return group

    def create_general_tab(self):
        """Create the general settings tab."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(16)

        # Startup settings
        startup_label = QLabel("Startup")
        startup_label.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY}; font-weight: {AetherTheme.WEIGHT_BOLD}; font-size: {AetherTheme.FONT_SIZE_BODY}px; margin-top: 8px;")
        layout.addWidget(startup_label)

        self.startup_checkbox = QCheckBox("Start Aether automatically with Windows")
        self.startup_checkbox.setStyleSheet(f"color: {AetherTheme.TEXT_SECONDARY};")
        self.minimize_checkbox = QCheckBox("Start minimized to system tray")
        self.minimize_checkbox.setStyleSheet(f"color: {AetherTheme.TEXT_SECONDARY};")

        layout.addWidget(self.startup_checkbox)
        layout.addWidget(self.minimize_checkbox)

        # Update settings
        update_label = QLabel("Updates")
        update_label.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY}; font-weight: {AetherTheme.WEIGHT_BOLD}; font-size: {AetherTheme.FONT_SIZE_BODY}px; margin-top: 16px;")
        layout.addWidget(update_label)

        self.update_checkbox = QCheckBox("Check for updates automatically")
        self.update_checkbox.setStyleSheet(f"color: {AetherTheme.TEXT_SECONDARY};")
        self.beta_checkbox = QCheckBox("Include beta releases")
        self.beta_checkbox.setStyleSheet(f"color: {AetherTheme.TEXT_SECONDARY};")

        layout.addWidget(self.update_checkbox)
        layout.addWidget(self.beta_checkbox)

        layout.addStretch()
        return tab

    def create_monitoring_tab(self):
        """Create the monitoring settings tab."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(16)

        # Update intervals
        intervals_label = QLabel("Update Intervals")
        intervals_label.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY}; font-weight: {AetherTheme.WEIGHT_BOLD}; font-size: {AetherTheme.FONT_SIZE_BODY}px;")
        layout.addWidget(intervals_label)

        intervals_layout = QFormLayout()
        intervals_layout.setSpacing(12)

        self.cpu_interval = QSpinBox()
        self.cpu_interval.setRange(1, 60)
        self.cpu_interval.setSuffix(" seconds")
        self.cpu_interval.setStyleSheet(AetherTheme.get_input_style().replace("QLineEdit", "QSpinBox"))
        intervals_layout.addRow("CPU Update:", self.cpu_interval)

        self.memory_interval = QSpinBox()
        self.memory_interval.setRange(1, 60)
        self.memory_interval.setSuffix(" seconds")
        self.memory_interval.setStyleSheet(AetherTheme.get_input_style().replace("QLineEdit", "QSpinBox"))
        intervals_layout.addRow("Memory Update:", self.memory_interval)

        self.disk_interval = QSpinBox()
        self.disk_interval.setRange(5, 300)
        self.disk_interval.setSuffix(" seconds")
        self.disk_interval.setStyleSheet(AetherTheme.get_input_style().replace("QLineEdit", "QSpinBox"))
        intervals_layout.addRow("Disk Update:", self.disk_interval)

        layout.addLayout(intervals_layout)

        # Alerts
        alerts_label = QLabel("Alerts")
        alerts_label.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY}; font-weight: {AetherTheme.WEIGHT_BOLD}; font-size: {AetherTheme.FONT_SIZE_BODY}px; margin-top: 16px;")
        layout.addWidget(alerts_label)

        self.cpu_alert_checkbox = QCheckBox("Alert when CPU usage exceeds:")
        self.cpu_alert_checkbox.setStyleSheet(f"color: {AetherTheme.TEXT_SECONDARY};")
        self.cpu_alert_value = QSpinBox()
        self.cpu_alert_value.setRange(50, 100)
        self.cpu_alert_value.setSuffix("%")
        self.cpu_alert_value.setEnabled(False)
        self.cpu_alert_value.setStyleSheet(AetherTheme.get_input_style().replace("QLineEdit", "QSpinBox"))

        self.cpu_alert_checkbox.stateChanged.connect(
            lambda: self.cpu_alert_value.setEnabled(self.cpu_alert_checkbox.isChecked())
        )

        alert_layout = QHBoxLayout()
        alert_layout.addWidget(self.cpu_alert_checkbox)
        alert_layout.addWidget(self.cpu_alert_value)
        alert_layout.addStretch()

        layout.addLayout(alert_layout)

        layout.addStretch()
        return tab

    def create_appearance_tab(self):
        """Create the appearance settings tab."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(16)

        # Theme settings
        theme_label = QLabel("Color Theme")
        theme_label.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY}; font-weight: {AetherTheme.WEIGHT_BOLD}; font-size: {AetherTheme.FONT_SIZE_BODY}px;")
        layout.addWidget(theme_label)

        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Dark", "Light", "Auto"])
        self.theme_combo.setStyleSheet(AetherTheme.get_input_style().replace("QLineEdit", "QComboBox"))
        layout.addWidget(self.theme_combo)

        # Interface settings
        interface_label = QLabel("Interface")
        interface_label.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY}; font-weight: {AetherTheme.WEIGHT_BOLD}; font-size: {AetherTheme.FONT_SIZE_BODY}px; margin-top: 16px;")
        layout.addWidget(interface_label)

        self.animations_checkbox = QCheckBox("Enable animations")
        self.animations_checkbox.setChecked(True)
        self.animations_checkbox.setStyleSheet(f"color: {AetherTheme.TEXT_SECONDARY};")
        layout.addWidget(self.animations_checkbox)
        
        self.compact_view_checkbox = QCheckBox("Compact view")
        self.compact_view_checkbox.setStyleSheet(f"color: {AetherTheme.TEXT_SECONDARY};")
        layout.addWidget(self.compact_view_checkbox)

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
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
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
        """Save current settings (preserving all existing settings)."""
        try:
            import json
            # Get absolute path to config file
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
            settings_file = os.path.join(base_dir, 'config', 'aether_settings.json')
            
            # Load existing settings first to preserve all values
            existing_settings = {}
            try:
                with open(settings_file, 'r') as f:
                    existing_settings = json.load(f)
            except (FileNotFoundError, json.JSONDecodeError):
                # If file doesn't exist or is invalid, use empty dict
                pass
            
            # Update only the settings managed by this UI
            existing_settings.update({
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
            })

            # Write back all settings (existing + updated)
            with open(settings_file, 'w') as f:
                json.dump(existing_settings, f, indent=4)

            # Apply auto-start setting
            try:
                self._apply_auto_start(existing_settings['auto_start'])
            except Exception as start_err:
                print(f"Failed to apply auto-start: {start_err}")

            # Apply theme immediately
            try:
                from core.theme_manager import theme_manager
                theme_manager.set_theme(existing_settings['theme'])
            except Exception as theme_err:
                print(f"Failed to apply theme: {theme_err}")

            # Emit signal with saved settings (for metrics worker interval updates, etc.)
            self.settings_saved.emit(existing_settings)

            # Show success message
            self.status_text.setText("✓ Settings saved successfully!")
            from PySide6.QtCore import QTimer
            QTimer.singleShot(3000, lambda: self.status_text.setText("Configure your preferences using the tabs above. Click 'Save Settings' to apply changes."))

        except Exception as e:
            error_msg = f"Failed to save settings: {str(e)}"
            print(error_msg)
            self.status_text.setText(f"❌ {error_msg}")
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.critical(self, "Save Error", error_msg)

    def _apply_auto_start(self, enable):
        """Apply auto-start setting to Windows registry."""
        try:
            import winreg
            import sys
            
            # Registry key for startup programs
            key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
            app_name = "Aether"
            
            # Get the path to the executable
            if getattr(sys, 'frozen', False):
                # Running as compiled executable
                exe_path = sys.executable
            else:
                # Running as script - use python with the script path
                script_path = os.path.abspath(os.path.join(
                    os.path.dirname(__file__), '..', '..', 'main.py'
                ))
                exe_path = f'"{sys.executable}" "{script_path}"'
            
            # Open registry key
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_WRITE) as key:
                if enable:
                    # Add to startup
                    winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, exe_path)
                    print(f"Auto-start enabled: {exe_path}")
                else:
                    # Remove from startup
                    try:
                        winreg.DeleteValue(key, app_name)
                        print("Auto-start disabled")
                    except FileNotFoundError:
                        # Key doesn't exist, nothing to remove
                        pass
                        
        except Exception as e:
            print(f"Error applying auto-start: {e}")
            # Don't raise - auto-start is a non-critical feature


    def create_tweaks_tab(self):
        """Create the system tweaks tab."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(16)

        # Header
        header = QLabel("System Tweaks")
        header.setFont(QFont(AetherTheme.FONT_FAMILY, AetherTheme.FONT_SIZE_SUBHEADING, QFont.Weight.Medium))
        header.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY};")
        layout.addWidget(header)

        # Description
        desc = QLabel("Privacy, security, and system optimization tweaks")
        desc.setStyleSheet(f"color: {AetherTheme.TEXT_SECONDARY}; font-size: {AetherTheme.FONT_SIZE_BODY}px;")
        layout.addWidget(desc)

        # Tweaks tree
        self.settings_tweaks_tree = QTreeWidget()
        self.settings_tweaks_tree.setHeaderLabel("System Tweaks (Select to apply)")
        self.settings_tweaks_tree.setAlternatingRowColors(False)
        self.settings_tweaks_tree.setMaximumHeight(300)
        self.settings_tweaks_tree.setStyleSheet(AetherTheme.get_tree_style())
        self.settings_tweaks_tree.itemChanged.connect(self.on_settings_tweak_selection_changed)
        layout.addWidget(self.settings_tweaks_tree)

        # Apply button
        self.apply_settings_tweaks_btn = QPushButton("Apply Selected System Tweaks")
        self.apply_settings_tweaks_btn.setStyleSheet(AetherTheme.get_button_style("primary"))
        self.apply_settings_tweaks_btn.setMinimumHeight(44)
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