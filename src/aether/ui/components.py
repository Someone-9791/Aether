"""
Modern UI Components for Aether
"""

from PySide6.QtWidgets import (
    QWidget, QLabel, QProgressBar, QVBoxLayout, QHBoxLayout,
    QPushButton, QFrame, QGroupBox
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QColor


class SystemInfoCard(QWidget):
    """A comprehensive system information card displaying multiple OS and hardware details."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.system_info = {}
        
        # Import modern theme
        try:
            from .theme import ModernTheme
            self.theme = ModernTheme
        except:
            self.theme = None
            
        self.init_ui()

    def init_ui(self):
        """Initialize the system info card UI."""
        self.setMinimumSize(400, 300)
        self.setMaximumSize(600, 400)

        # Main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(10)

        # Header with icon and title
        header_layout = QHBoxLayout()
        header_layout.setSpacing(10)

        # Icon
        icon_label = QLabel("💻")
        icon_label.setFont(QFont("Segoe UI Emoji", 28))
        icon_label.setFixedSize(40, 40)
        header_layout.addWidget(icon_label)

        # Title
        title_layout = QVBoxLayout()
        title_layout.setSpacing(2)

        title_label = QLabel("System Information")
        title_label.setFont(QFont("Segoe UI", 14, QFont.Bold))
        if self.theme:
            title_label.setStyleSheet(f"color: {self.theme.TEXT_PRIMARY};")
        else:
            title_label.setStyleSheet("color: #f0f6fc;")
        title_layout.addWidget(title_label)

        self.computer_name_label = QLabel("Loading...")
        self.computer_name_label.setFont(QFont("Segoe UI", 11))
        if self.theme:
            self.computer_name_label.setStyleSheet(f"color: {self.theme.TEXT_SECONDARY};")
        else:
            self.computer_name_label.setStyleSheet("color: #8d96a0;")
        title_layout.addWidget(self.computer_name_label)

        header_layout.addLayout(title_layout)
        header_layout.addStretch()

        layout.addLayout(header_layout)

        # System details in a grid layout
        self.details_widget = QWidget()
        self.details_layout = QVBoxLayout(self.details_widget)
        self.details_layout.setSpacing(8)

        # Create detail rows
        self.create_detail_row("Operating System", "os_name")
        self.create_detail_row("OS Version", "os_version")
        self.create_detail_row("Architecture", "os_architecture")
        self.create_detail_row("Uptime", "uptime_formatted")
        self.create_detail_row("Boot Time", "boot_time")
        self.create_detail_row("Computer Model", "model")
        self.create_detail_row("Manufacturer", "manufacturer")
        self.create_detail_row("BIOS Version", "bios_version")
        self.create_detail_row("Total Memory", "total_memory_formatted")
        self.create_detail_row("Processor", "processor_name")

        layout.addWidget(self.details_widget)

        # Apply modern card styling with VERY VISIBLE styling
        if self.theme:
            self.setStyleSheet(f"""
                SystemInfoCard {{
                    background-color: {self.theme.BG_TERTIARY};
                    border: 3px solid {self.theme.ACCENT_GREEN};
                    border-radius: {self.theme.RADIUS_LG}px;
                }}
                SystemInfoCard:hover {{
                    border: 3px solid {self.theme.ACCENT_ORANGE};
                    background-color: {self.theme.BG_CARD_HOVER};
                }}
            """)
        else:
            self.setStyleSheet("""
                SystemInfoCard {
                    background-color: #2d3348;
                    border: 3px solid #3fb950;
                    border-radius: 12px;
                }
                SystemInfoCard:hover {
                    border: 1px solid #444c56;
                    background-color: #22272e;
                }
            """)

    def create_detail_row(self, label_text, key):
        """Create a detail row with label and value."""
        row_layout = QHBoxLayout()
        row_layout.setSpacing(12)

        # Label with modern styling
        label = QLabel(f"{label_text}:")
        label.setFont(QFont("Segoe UI", 10))
        if self.theme:
            label.setStyleSheet(f"color: {self.theme.TEXT_TERTIARY};")
        else:
            label.setStyleSheet("color: #6e7681;")
        label.setFixedWidth(130)
        row_layout.addWidget(label)

        # Value with modern styling
        value_label = QLabel("Loading...")
        value_label.setFont(QFont("Segoe UI", 11))
        if self.theme:
            value_label.setStyleSheet(f"color: {self.theme.TEXT_SECONDARY};")
        else:
            value_label.setStyleSheet("color: #8d96a0;")
        value_label.setWordWrap(True)
        row_layout.addWidget(value_label)

        # Store reference for updates
        setattr(self, f"{key}_label", value_label)

        self.details_layout.addLayout(row_layout)

    def update_system_info(self, system_data):
        """Update the system information display."""
        try:
            # Handle both dict and string inputs for backward compatibility
            if isinstance(system_data, str):
                # If string is passed, it's the uptime - just update uptime field
                self.update_detail_field("uptime_formatted", self.format_uptime(0))  # Default to 0 since we don't have the data
                return
            
            # Update computer name in header
            computer_name = system_data.get('computer_name', 'Unknown')
            self.computer_name_label.setText(computer_name)

            # Update all detail fields
            self.update_detail_field("os_name", system_data.get('os_name', 'Unknown'))
            self.update_detail_field("os_version", f"{system_data.get('os_version', 'Unknown')} (Build {system_data.get('os_build', 'Unknown')})")
            self.update_detail_field("os_architecture", system_data.get('os_architecture', 'Unknown'))
            self.update_detail_field("uptime_formatted", self.format_uptime(system_data.get('uptime_hours', 0)))
            self.update_detail_field("boot_time", system_data.get('boot_time', 'Unknown'))
            self.update_detail_field("model", system_data.get('model', 'Unknown'))
            self.update_detail_field("manufacturer", system_data.get('manufacturer', 'Unknown'))
            self.update_detail_field("bios_version", system_data.get('bios_version', 'Unknown'))
            self.update_detail_field("total_memory_formatted", f"{system_data.get('total_physical_memory', 0):.2f} GB")
            self.update_detail_field("processor_name", system_data.get('processor_name', 'Unknown').strip())

        except Exception as e:
            print(f"Error updating system info: {e}")

    def update_detail_field(self, key, value):
        """Update a specific detail field."""
        label = getattr(self, f"{key}_label", None)
        if label:
            label.setText(str(value))

    def format_uptime(self, uptime_hours):
        """Format uptime hours into a readable string."""
        try:
            hours = int(uptime_hours)
            minutes = int((uptime_hours % 1) * 60)
            seconds = int(((uptime_hours % 1) * 60 % 1) * 60)
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        except:
            return "Unknown"


class HardwareCard(QWidget):
    """An enhanced card component for displaying detailed hardware information."""

    def __init__(self, title, icon, show_temperature=True, show_ram=True, usage_unit="%", parent=None):
        super().__init__(parent)
        self.title = title
        self.icon = icon
        self.hardware_name = "Loading..."
        self.temperature = "N/A"
        self.ram_usage = None
        self.ram_total = None
        self.show_temperature = show_temperature
        self.show_ram = show_ram
        self.usage_unit = usage_unit
        
        # Import modern theme
        try:
            from .theme import ModernTheme
            self.theme = ModernTheme
        except:
            self.theme = None

        self.init_ui()

    def init_ui(self):
        """Initialize the card UI."""
        self.setMinimumSize(350, 200)
        self.setMaximumSize(500, 250)

        # Main layout with modern spacing
        layout = QVBoxLayout(self)
        if self.theme:
            layout.setContentsMargins(self.theme.SPACE_LG, self.theme.SPACE_LG, 
                                     self.theme.SPACE_LG, self.theme.SPACE_LG)
            layout.setSpacing(self.theme.SPACE_MD)
        else:
            layout.setContentsMargins(16, 16, 16, 16)
            layout.setSpacing(12)

        # Header with icon and title
        header_layout = QHBoxLayout()
        header_layout.setSpacing(10)

        # Icon
        icon_label = QLabel(self.icon)
        icon_label.setFont(QFont("Segoe UI Emoji", 28))
        icon_label.setFixedSize(40, 40)
        header_layout.addWidget(icon_label)

        # Title and hardware name
        title_layout = QVBoxLayout()
        title_layout.setSpacing(2)

        title_label = QLabel(self.title)
        title_label.setFont(QFont("Segoe UI", 14, QFont.Bold))
        if self.theme:
            title_label.setStyleSheet(f"color: {self.theme.TEXT_PRIMARY};")
        else:
            title_label.setStyleSheet("color: #f0f6fc;")
        title_layout.addWidget(title_label)

        self.hardware_name_label = QLabel(self.hardware_name)
        self.hardware_name_label.setFont(QFont("Segoe UI", 11))
        if self.theme:
            self.hardware_name_label.setStyleSheet(f"color: {self.theme.TEXT_SECONDARY};")
        else:
            self.hardware_name_label.setStyleSheet("color: #8d96a0;")
        self.hardware_name_label.setWordWrap(True)
        title_layout.addWidget(self.hardware_name_label)

        header_layout.addLayout(title_layout)
        header_layout.addStretch()

        layout.addLayout(header_layout)

        # Usage section
        usage_layout = QVBoxLayout()
        usage_layout.setSpacing(5)

        # Usage label and value
        usage_header = QHBoxLayout()
        usage_label = QLabel("Usage:")
        usage_label.setFont(QFont("Segoe UI", 11))
        if self.theme:
            usage_label.setStyleSheet(f"color: {self.theme.TEXT_SECONDARY};")
        else:
            usage_label.setStyleSheet("color: #8d96a0;")
        usage_header.addWidget(usage_label)

        self.usage_value_label = QLabel("0%")
        self.usage_value_label.setFont(QFont("Segoe UI", 18, QFont.Bold))
        if self.theme:
            self.usage_value_label.setStyleSheet(f"color: {self.theme.ACCENT_GREEN};")
        else:
            self.usage_value_label.setStyleSheet("color: #3fb950;")
        usage_header.addWidget(self.usage_value_label)
        usage_header.addStretch()

        usage_layout.addLayout(usage_header)

        # Modern progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(8)
        if self.theme:
            self.progress_bar.setStyleSheet(f"""
                QProgressBar {{
                    background-color: {self.theme.BG_INPUT};
                    border: none;
                    border-radius: {self.theme.RADIUS_FULL}px;
                    text-align: center;
                }}
                QProgressBar::chunk {{
                    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 {self.theme.ACCENT_GREEN}, 
                        stop:0.5 {self.theme.ACCENT_BLUE}, 
                        stop:1 {self.theme.ACCENT_ORANGE});
                    border-radius: {self.theme.RADIUS_FULL}px;
                }}
            """)
        else:
            self.progress_bar.setStyleSheet("""
                QProgressBar {
                    background-color: #161b22;
                    border: none;
                    border-radius: 999px;
                    text-align: center;
                }
                QProgressBar::chunk {
                    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #3fb950, stop:0.5 #1f6feb, stop:1 #f0883e);
                    border-radius: 999px;
                }
            """)
        usage_layout.addWidget(self.progress_bar)

        layout.addLayout(usage_layout)

        # Details section
        details_layout = QHBoxLayout()
        details_layout.setSpacing(15)

        # Temperature (if enabled)
        if self.show_temperature:
            temp_layout = QVBoxLayout()
            temp_layout.setSpacing(4)
            temp_label = QLabel("Temperature")
            temp_label.setFont(QFont("Segoe UI", 10))
            if self.theme:
                temp_label.setStyleSheet(f"color: {self.theme.TEXT_TERTIARY};")
            else:
                temp_label.setStyleSheet("color: #6e7681;")
            temp_layout.addWidget(temp_label)

            self.temp_value_label = QLabel(self.temperature)
            self.temp_value_label.setFont(QFont("Segoe UI", 13, QFont.Bold))
            if self.theme:
                self.temp_value_label.setStyleSheet(f"color: {self.theme.ACCENT_ORANGE};")
            else:
                self.temp_value_label.setStyleSheet("color: #f0883e;")
            temp_layout.addWidget(self.temp_value_label)

            details_layout.addLayout(temp_layout)

        # RAM (if enabled)
        if self.show_ram:
            ram_layout = QVBoxLayout()
            ram_layout.setSpacing(4)
            ram_label = QLabel("Memory")
            ram_label.setFont(QFont("Segoe UI", 10))
            if self.theme:
                ram_label.setStyleSheet(f"color: {self.theme.TEXT_TERTIARY};")
            else:
                ram_label.setStyleSheet("color: #6e7681;")
            ram_layout.addWidget(ram_label)

            self.ram_value_label = QLabel("N/A")
            self.ram_value_label.setFont(QFont("Segoe UI", 13, QFont.Bold))
            if self.theme:
                self.ram_value_label.setStyleSheet(f"color: {self.theme.ACCENT_BLUE};")
            else:
                self.ram_value_label.setStyleSheet("color: #1f6feb;")
            ram_layout.addWidget(self.ram_value_label)

            details_layout.addLayout(ram_layout)

        # Status info
        info_layout = QVBoxLayout()
        info_layout.setSpacing(4)
        info_label = QLabel("Status")
        info_label.setFont(QFont("Segoe UI", 10))
        if self.theme:
            info_label.setStyleSheet(f"color: {self.theme.TEXT_TERTIARY};")
        else:
            info_label.setStyleSheet("color: #6e7681;")
        info_layout.addWidget(info_label)

        self.status_label = QLabel("Active")
        self.status_label.setFont(QFont("Segoe UI", 11))
        if self.theme:
            self.status_label.setStyleSheet(f"color: {self.theme.TEXT_SECONDARY};")
        else:
            self.status_label.setStyleSheet("color: #8d96a0;")
        info_layout.addWidget(self.status_label)

        details_layout.addLayout(info_layout)
        details_layout.addStretch()

        layout.addLayout(details_layout)
        layout.addStretch()

        # Apply modern card styling with VERY VISIBLE borders
        if self.theme:
            self.setStyleSheet(f"""
                HardwareCard {{
                    background-color: {self.theme.BG_TERTIARY};
                    border: 3px solid {self.theme.ACCENT_BLUE};
                    border-radius: {self.theme.RADIUS_LG}px;
                }}
                HardwareCard:hover {{
                    border: 3px solid {self.theme.ACCENT_PURPLE};
                    background-color: {self.theme.BG_CARD_HOVER};
                }}
            """)
        else:
            self.setStyleSheet("""
                HardwareCard {
                    background-color: #2d3348;
                    border: 3px solid #1f6feb;
                    border-radius: 12px;
                }
                HardwareCard:hover {
                    border: 3px solid #7c3aed;
                    background-color: #3a4158;
                }
            """)

    def update_hardware_info(self, usage_percent, hardware_name=None, temperature=None,
                           ram_used=None, ram_total=None, status="Active"):
        """Update the hardware information display."""
        try:
            # Update usage
            self.usage_value_label.setText(f"{usage_percent:.1f}{self.usage_unit}")
            self.progress_bar.setValue(int(usage_percent))

            # Modern color coding based on usage
            if self.theme:
                if usage_percent < 50:
                    color = self.theme.ACCENT_GREEN  # Green
                elif usage_percent < 80:
                    color = self.theme.ACCENT_BLUE  # Blue
                else:
                    color = self.theme.ACCENT_ORANGE  # Orange/Red
            else:
                if usage_percent < 50:
                    color = "#3fb950"  # Green
                elif usage_percent < 80:
                    color = "#1f6feb"  # Blue
                else:
                    color = "#f0883e"  # Orange

            self.usage_value_label.setStyleSheet(f"color: {color};")

            # Update hardware name
            if hardware_name:
                self.hardware_name = hardware_name
                self.hardware_name_label.setText(hardware_name)

            # Update temperature
            if self.show_temperature and hasattr(self, 'temp_value_label'):
                if temperature is not None:
                    if isinstance(temperature, (int, float)):
                        self.temp_value_label.setText(f"{temperature:.1f}°C")
                    else:
                        self.temp_value_label.setText(str(temperature))
                else:
                    self.temp_value_label.setText("N/A")

            # Update RAM info
            if self.show_ram and hasattr(self, 'ram_value_label'):
                if ram_used is not None and ram_total is not None:
                    used_gb = ram_used / (1024**3)
                    total_gb = ram_total / (1024**3)
                    self.ram_value_label.setText(f"{used_gb:.1f}/{total_gb:.1f} GB")
                else:
                    self.ram_value_label.setText("N/A")

            # Update status
            self.status_label.setText(status)

        except (ValueError, TypeError, AttributeError) as e:
            print(f"Error updating hardware card {self.title}: {e}")
            self.usage_value_label.setText("--%")
            self.progress_bar.setValue(0)


class TemperatureSummaryCard(QWidget):
    """A card that summarizes temperatures from all system components."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.temperature_data = {}
        self.session_min_max = {}
        self.init_ui()

    def init_ui(self):
        """Initialize the temperature summary card UI."""
        self.setMinimumSize(400, 350)
        self.setMaximumSize(500, 400)

        # Main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(10)

        # Header with icon and title
        header_layout = QHBoxLayout()
        header_layout.setSpacing(10)

        # Icon
        icon_label = QLabel("🌡️")
        icon_label.setFont(QFont("Segoe UI Emoji", 28))
        icon_label.setFixedSize(40, 40)
        header_layout.addWidget(icon_label)

        # Title
        title_layout = QVBoxLayout()
        title_layout.setSpacing(2)

        title_label = QLabel("Temperature Summary")
        title_label.setFont(QFont("Montserrat SemiBold", 14))
        title_label.setStyleSheet("color: #ffffff;")
        title_layout.addWidget(title_label)

        self.status_label = QLabel("All temperatures normal")
        self.status_label.setFont(QFont("Montserrat", 10))
        self.status_label.setStyleSheet("color: #00ff00;")
        title_layout.addWidget(self.status_label)

        header_layout.addLayout(title_layout)
        header_layout.addStretch()

        layout.addLayout(header_layout)

        # Temperature components grid
        self.temp_grid = QWidget()
        grid_layout = QVBoxLayout(self.temp_grid)
        grid_layout.setSpacing(8)

        # Component temperature rows
        self.temp_components = {
            "cpu": {"name": "CPU", "icon": "🖥️", "current": 0, "min": 999, "max": 0},
            "gpu": {"name": "GPU", "icon": "🎮", "current": 0, "min": 999, "max": 0},
            "ram": {"name": "RAM", "icon": "🧠", "current": 0, "min": 999, "max": 0},
            "chipset": {"name": "PCH", "icon": "🔧", "current": 0, "min": 999, "max": 0},
            "battery": {"name": "Battery", "icon": "🔋", "current": 0, "min": 999, "max": 0}
        }

        for key, component in self.temp_components.items():
            self.create_temp_row(key, component)

        layout.addWidget(self.temp_grid)

        # Overall temperature indicator
        overall_layout = QHBoxLayout()
        overall_layout.setSpacing(10)

        overall_label = QLabel("Overall Status:")
        overall_label.setFont(QFont("Montserrat Medium", 11))
        overall_label.setStyleSheet("color: #cccccc;")
        overall_layout.addWidget(overall_label)

        self.overall_indicator = QLabel("NORMAL")
        self.overall_indicator.setFont(QFont("Montserrat Medium", 12))
        self.overall_indicator.setStyleSheet("color: #00ff00;")
        overall_layout.addWidget(self.overall_indicator)

        overall_layout.addStretch()
        layout.addLayout(overall_layout)

        # Apply card styling
        self.setStyleSheet("""
            TemperatureSummaryCard {
                background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2d2d2d, stop:1 #1a1a1a);
                border: 1px solid #444444;
                border-radius: 15px;
            }
            TemperatureSummaryCard:hover {
                border: 1px solid #666666;
                background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #333333, stop:1 #202020);
            }
        """)

    def create_temp_row(self, key, component):
        """Create a temperature row for a component."""
        row_layout = QHBoxLayout()
        row_layout.setSpacing(10)

        # Icon
        icon_label = QLabel(component["icon"])
        icon_label.setFont(QFont("Segoe UI Emoji", 16))
        icon_label.setFixedSize(24, 24)
        row_layout.addWidget(icon_label)

        # Component name
        name_label = QLabel(component["name"])
        name_label.setFont(QFont("Montserrat Medium", 10))
        name_label.setStyleSheet("color: #ffffff;")
        name_label.setFixedWidth(60)
        row_layout.addWidget(name_label)

        # Current temperature
        current_label = QLabel("--°C")
        current_label.setFont(QFont("Montserrat", 11))
        current_label.setStyleSheet("color: #00aaff;")
        current_label.setFixedWidth(50)
        row_layout.addWidget(current_label)

        # Min/Max temperatures
        min_max_label = QLabel("Min: --°C | Max: --°C")
        min_max_label.setFont(QFont("Montserrat", 9))
        min_max_label.setStyleSheet("color: #888888;")
        row_layout.addWidget(min_max_label)

        # Status indicator
        status_label = QLabel("●")
        status_label.setFont(QFont("Montserrat", 14))
        status_label.setStyleSheet("color: #00ff00;")
        row_layout.addWidget(status_label)

        row_layout.addStretch()

        # Store references
        setattr(self, f"{key}_current_label", current_label)
        setattr(self, f"{key}_minmax_label", min_max_label)
        setattr(self, f"{key}_status_label", status_label)

        self.temp_grid.layout().addLayout(row_layout)

    def update_temperatures(self, metrics):
        """Update temperature data from metrics."""
        try:
            # Extract temperatures from metrics
            cpu_temp = self._get_cpu_temperature(metrics)
            gpu_temp = self._get_gpu_temperature(metrics)
            ram_temp = self._get_ram_temperature(metrics)
            chipset_temp = self._get_chipset_temperature(metrics)
            battery_temp = self._get_battery_temperature(metrics)

            temperatures = {
                "cpu": cpu_temp,
                "gpu": gpu_temp,
                "ram": ram_temp,
                "chipset": chipset_temp,
                "battery": battery_temp
            }

            # Update each component
            has_warning = False
            has_critical = False

            for key, temp in temperatures.items():
                if temp is not None:
                    self.update_component_temperature(key, temp)

                    # Check for warnings/criticals
                    if temp >= 85:  # Critical threshold
                        has_critical = True
                        getattr(self, f"{key}_status_label").setStyleSheet("color: #ff0000;")
                    elif temp >= 70:  # Warning threshold
                        has_warning = True
                        getattr(self, f"{key}_status_label").setStyleSheet("color: #ffaa00;")
                    else:
                        getattr(self, f"{key}_status_label").setStyleSheet("color: #00ff00;")
                else:
                    # No temperature data
                    getattr(self, f"{key}_current_label").setText("N/A")
                    getattr(self, f"{key}_status_label").setStyleSheet("color: #666666;")

            # Update overall status
            if has_critical:
                self.overall_indicator.setText("CRITICAL")
                self.overall_indicator.setStyleSheet("color: #ff0000;")
                self.status_label.setText("Critical temperatures detected!")
                self.status_label.setStyleSheet("color: #ff0000;")
            elif has_warning:
                self.overall_indicator.setText("WARNING")
                self.overall_indicator.setStyleSheet("color: #ffaa00;")
                self.status_label.setText("High temperatures detected")
                self.status_label.setStyleSheet("color: #ffaa00;")
            else:
                self.overall_indicator.setText("NORMAL")
                self.overall_indicator.setStyleSheet("color: #00ff00;")
                self.status_label.setText("All temperatures normal")
                self.status_label.setStyleSheet("color: #00ff00;")

        except Exception as e:
            print(f"Error updating temperature summary: {e}")

    def update_component_temperature(self, key, temperature):
        """Update a specific component's temperature display."""
        try:
            component = self.temp_components[key]

            # Update current temperature
            current_label = getattr(self, f"{key}_current_label")
            current_label.setText(f"{temperature:.1f}°C")

            # Update min/max tracking
            if temperature < component["min"]:
                component["min"] = temperature
            if temperature > component["max"]:
                component["max"] = temperature

            minmax_label = getattr(self, f"{key}_minmax_label")
            minmax_label.setText(f"Min: {component['min']:.1f}°C | Max: {component['max']:.1f}°C")

        except Exception as e:
            print(f"Error updating component {key}: {e}")

    def _get_cpu_temperature(self, metrics):
        """Extract CPU temperature from metrics."""
        cpu_data = metrics.get('cpu', {})
        return cpu_data.get('temperature')

    def _get_gpu_temperature(self, metrics):
        """Extract GPU temperature from metrics."""
        gpus = metrics.get('gpu', [])
        if gpus and isinstance(gpus, list):
            return gpus[0].get('temperature_c')
        return None

    def _get_ram_temperature(self, metrics):
        """Extract RAM temperature from metrics."""
        # RAM temperature is not commonly available via standard APIs
        # This would require specialized hardware monitoring
        return None

    def _get_chipset_temperature(self, metrics):
        """Extract chipset temperature from metrics."""
        chipset_data = metrics.get('chipset', {})
        return chipset_data.get('temperature')

    def _get_battery_temperature(self, metrics):
        """Extract battery temperature from metrics."""
        battery_data = metrics.get('battery', {})
        return battery_data.get('temperature')


class HealthScoreCard(QWidget):
    """A card that displays the overall system health score with ethereal styling."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.health_score = 0
        self.score_factors = {}
        self.init_ui()

    def init_ui(self):
        """Initialize the health score card UI."""
        self.setMinimumSize(300, 250)
        self.setMaximumSize(400, 300)

        # Main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(12)

        # Header with icon and title
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)

        # Icon container with glow
        icon_container = QWidget()
        icon_container.setFixedSize(48, 48)
        icon_container.setStyleSheet(f"""
            background-color: {AetherTheme.ACCENT_RED}15;
            border-radius: 14px;
        """)
        icon_layout = QVBoxLayout(icon_container)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        
        icon_label = QLabel("❤️")
        icon_label.setFont(QFont("Segoe UI Emoji", 22))
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("background: transparent;")
        icon_layout.addWidget(icon_label)
        header_layout.addWidget(icon_container)

        # Title
        title_layout = QVBoxLayout()
        title_layout.setSpacing(4)

        title_label = QLabel("System Health")
        title_label.setFont(QFont(AetherTheme.FONT_FAMILY, 16, QFont.Bold))
        title_label.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY}; background: transparent;")
        title_layout.addWidget(title_label)

        self.health_status_label = QLabel("Calculating...")
        self.health_status_label.setFont(QFont(AetherTheme.FONT_FAMILY, 11))
        self.health_status_label.setStyleSheet(f"color: {AetherTheme.TEXT_MUTED}; background: transparent;")
        title_layout.addWidget(self.health_status_label)

        header_layout.addLayout(title_layout)
        header_layout.addStretch()

        layout.addLayout(header_layout)

        # Circular progress indicator with ethereal styling
        self.score_display = QLabel("0")
        self.score_display.setFont(QFont(AetherTheme.FONT_FAMILY, 44, QFont.Bold))
        self.score_display.setAlignment(Qt.AlignCenter)
        self.score_display.setStyleSheet(f"""
            QLabel {{
                color: {AetherTheme.ACCENT_TEAL};
                background-color: {AetherTheme.BG_ELEVATED};
                border: 2px solid {AetherTheme.BORDER_SUBTLE};
                border-radius: 70px;
                min-width: 140px;
                min-height: 140px;
                max-width: 140px;
                max-height: 140px;
            }}
        """)
        layout.addWidget(self.score_display, alignment=Qt.AlignCenter)

        # Score description
        self.score_description = QLabel("Analyzing system health...")
        self.score_description.setFont(QFont(AetherTheme.FONT_FAMILY, 11))
        self.score_description.setStyleSheet(f"color: {AetherTheme.TEXT_MUTED}; background: transparent;")
        self.score_description.setAlignment(Qt.AlignCenter)
        self.score_description.setWordWrap(True)
        layout.addWidget(self.score_description)

        # Factors breakdown
        self.factors_widget = QWidget()
        factors_layout = QVBoxLayout(self.factors_widget)
        factors_layout.setSpacing(6)

        # Create factor indicators
        self.factor_indicators = {}
        factors = [
            ("cpu_load", "CPU Load < 80%"),
            ("gpu_load", "GPU Load < 80%"),
            ("ram_usage", "RAM Usage < 80%"),
            ("temperatures", "Temperatures Safe"),
            ("disk_space", "Disk Space > 20%")
        ]

        for factor_key, factor_name in factors:
            factor_layout = QHBoxLayout()
            factor_layout.setSpacing(10)

            indicator = QLabel("●")
            indicator.setFont(QFont(AetherTheme.FONT_FAMILY, 10))
            indicator.setStyleSheet(f"color: {AetherTheme.TEXT_MUTED}; background: transparent;")
            factor_layout.addWidget(indicator)

            factor_label = QLabel(factor_name)
            factor_label.setFont(QFont(AetherTheme.FONT_FAMILY, 10))
            factor_label.setStyleSheet(f"color: {AetherTheme.TEXT_SECONDARY}; background: transparent;")
            factor_layout.addWidget(factor_label)

            factor_layout.addStretch()
            factors_layout.addLayout(factor_layout)

            self.factor_indicators[factor_key] = indicator

        layout.addWidget(self.factors_widget)

        # Apply ethereal card styling
        self.setStyleSheet(f"""
            HealthScoreCard {{
                background-color: {AetherTheme.BG_CARD};
                border: 1px solid {AetherTheme.BORDER_SUBTLE};
                border-radius: 20px;
            }}
            HealthScoreCard:hover {{
                border: 1px solid {AetherTheme.BORDER_GLOW};
                background-color: {AetherTheme.BG_CARD_HOVER};
            }}
        """)

    def update_health_score(self, metrics):
        """Calculate and update the health score based on system metrics."""
        try:
            score = 100  # Start with perfect score
            factors_status = {}

            # CPU Load factor
            cpu_data = metrics.get('cpu', {})
            cpu_usage = cpu_data.get('usage_percent', 0)
            if cpu_usage < 80:
                factors_status['cpu_load'] = True
            else:
                factors_status['cpu_load'] = False
                score -= 20

            # GPU Load factor
            gpus = metrics.get('gpu', [])
            gpu_usage = 0
            if gpus and isinstance(gpus, list):
                gpu_usage = gpus[0].get('usage_percent', 0)
            if gpu_usage < 80:
                factors_status['gpu_load'] = True
            else:
                factors_status['gpu_load'] = False
                score -= 20

            # RAM Usage factor
            memory_data = metrics.get('memory', {})
            ram_usage = memory_data.get('usage_percent', 0)
            if ram_usage < 80:
                factors_status['ram_usage'] = True
            else:
                factors_status['ram_usage'] = False
                score -= 20

            # Temperatures factor
            temp_ok = self._check_temperatures_safe(metrics)
            factors_status['temperatures'] = temp_ok
            if not temp_ok:
                score -= 20

            # Disk Space factor
            storage_data = metrics.get('storage', {})
            drives = storage_data.get('drives', [])
            disk_space_ok = True
            for drive in drives:
                free_percent = drive.get('free_percent', 100)
                if free_percent < 20:
                    disk_space_ok = False
                    break
            factors_status['disk_space'] = disk_space_ok
            if not disk_space_ok:
                score -= 20

            # Ensure score doesn't go below 0
            score = max(0, score)

            # Update display
            self.health_score = score
            self.score_display.setText(str(score))

            # Update score color and description
            if score >= 80:
                color = "#00ff00"
                status = "Excellent"
                description = "Your system is in excellent health!"
            elif score >= 60:
                color = "#ffff00"
                status = "Good"
                description = "Your system is performing well"
            else:
                color = "#ff0000"
                status = "Needs Attention"
                description = "Consider optimizing your system"

            self.score_display.setStyleSheet(f"""
                QLabel {{
                    color: {color};
                    background-color: qradialgradient(cx:0.5, cy:0.5, radius:0.5,
                        fx:0.5, fy:0.5, stop:0 #444444, stop:1 #333333);
                    border-radius: 75px;
                    min-width: 150px;
                    min-height: 150px;
                    max-width: 150px;
                    max-height: 150px;
                }}
            """)

            self.health_status_label.setText(status)
            self.health_status_label.setStyleSheet(f"color: {color};")
            self.score_description.setText(description)

            # Update factor indicators
            for factor_key, is_good in factors_status.items():
                indicator = self.factor_indicators[factor_key]
                if is_good:
                    indicator.setStyleSheet("color: #00ff00;")
                else:
                    indicator.setStyleSheet("color: #ff0000;")

        except Exception as e:
            print(f"Error updating health score: {e}")
            self.score_display.setText("--")
            self.score_description.setText("Error calculating health score")

    def _check_temperatures_safe(self, metrics):
        """Check if all temperatures are within safe ranges."""
        try:
            # CPU temperature
            cpu_data = metrics.get('cpu', {})
            cpu_temp = cpu_data.get('temperature')
            if cpu_temp and cpu_temp >= 85:
                return False

            # GPU temperature
            gpus = metrics.get('gpu', [])
            if gpus and isinstance(gpus, list):
                gpu_temp = gpus[0].get('temperature_c')
                if gpu_temp and gpu_temp >= 85:
                    return False

            # Chipset temperature
            chipset_data = metrics.get('chipset', {})
            chipset_temp = chipset_data.get('temperature')
            if chipset_temp and chipset_temp >= 85:
                return False

            return True

        except Exception:
            return True  # Assume safe if we can't check


class RecommendationsCard(QWidget):
    """A card that displays optimization recommendations with ethereal styling."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.recommendations = []
        self.init_ui()

    def init_ui(self):
        """Initialize the recommendations card UI."""
        self.setMinimumSize(400, 350)
        self.setMaximumSize(500, 400)

        # Main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(12)

        # Header with icon and title
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)

        # Icon container with glow
        icon_container = QWidget()
        icon_container.setFixedSize(48, 48)
        icon_container.setStyleSheet(f"""
            background-color: {AetherTheme.ACCENT_PURPLE}15;
            border-radius: 14px;
        """)
        icon_layout = QVBoxLayout(icon_container)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        
        icon_label = QLabel("💡")
        icon_label.setFont(QFont("Segoe UI Emoji", 22))
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("background: transparent;")
        icon_layout.addWidget(icon_label)
        header_layout.addWidget(icon_container)

        # Title
        title_layout = QVBoxLayout()
        title_layout.setSpacing(4)

        title_label = QLabel("Recommendations")
        title_label.setFont(QFont(AetherTheme.FONT_FAMILY, 16, QFont.Bold))
        title_label.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY}; background: transparent;")
        title_layout.addWidget(title_label)

        self.recommendation_count_label = QLabel("Analyzing system...")
        self.recommendation_count_label.setFont(QFont(AetherTheme.FONT_FAMILY, 11))
        self.recommendation_count_label.setStyleSheet(f"color: {AetherTheme.TEXT_MUTED}; background: transparent;")
        title_layout.addWidget(self.recommendation_count_label)

        header_layout.addLayout(title_layout)
        header_layout.addStretch()

        layout.addLayout(header_layout)

        # Recommendations list
        self.recommendations_widget = QWidget()
        recommendations_layout = QVBoxLayout(self.recommendations_widget)
        recommendations_layout.setSpacing(10)

        # Create initial recommendation items (will be updated dynamically)
        self.recommendation_items = []
        for i in range(5):  # Show up to 5 recommendations
            item = self.create_recommendation_item()
            self.recommendation_items.append(item)
            recommendations_layout.addWidget(item)

        layout.addWidget(self.recommendations_widget)

        # Priority indicator
        priority_layout = QHBoxLayout()
        priority_layout.setSpacing(10)

        priority_label = QLabel("Priority:")
        priority_label.setFont(QFont(AetherTheme.FONT_FAMILY, 12, QFont.Bold))
        priority_label.setStyleSheet(f"color: {AetherTheme.TEXT_SECONDARY}; background: transparent;")
        priority_layout.addWidget(priority_label)

        self.priority_indicator = QLabel("LOW")
        self.priority_indicator.setFont(QFont(AetherTheme.FONT_FAMILY, 12, QFont.Bold))
        self.priority_indicator.setStyleSheet(f"color: {AetherTheme.ACCENT_TEAL}; background: transparent;")
        priority_layout.addWidget(self.priority_indicator)

        priority_layout.addStretch()
        layout.addLayout(priority_layout)

        # Apply ethereal card styling
        self.setStyleSheet(f"""
            RecommendationsCard {{
                background-color: {AetherTheme.BG_CARD};
                border: 1px solid {AetherTheme.BORDER_SUBTLE};
                border-radius: 20px;
            }}
            RecommendationsCard:hover {{
                border: 1px solid {AetherTheme.BORDER_GLOW};
                background-color: {AetherTheme.BG_CARD_HOVER};
            }}
        """)

    def create_recommendation_item(self):
        """Create a single recommendation item widget with ethereal styling."""
        item_widget = QWidget()
        item_layout = QHBoxLayout(item_widget)
        item_layout.setContentsMargins(0, 0, 0, 0)
        item_layout.setSpacing(10)

        # Priority indicator
        priority_dot = QLabel("●")
        priority_dot.setFont(QFont(AetherTheme.FONT_FAMILY, 12))
        priority_dot.setStyleSheet(f"color: {AetherTheme.TEXT_MUTED}; background: transparent;")
        priority_dot.setFixedSize(16, 16)
        item_layout.addWidget(priority_dot)

        # Recommendation text
        text_label = QLabel("No recommendations available")
        text_label.setFont(QFont(AetherTheme.FONT_FAMILY, 11))
        text_label.setStyleSheet(f"color: {AetherTheme.TEXT_SECONDARY}; background: transparent;")
        text_label.setWordWrap(True)
        item_layout.addWidget(text_label)

        # Store references
        item_widget.priority_dot = priority_dot
        item_widget.text_label = text_label

        return item_widget

    def update_recommendations(self, metrics):
        """Generate and update recommendations based on system metrics."""
        try:
            recommendations = self._generate_recommendations(metrics)

            # Update recommendation count
            rec_count = len([r for r in recommendations if r['priority'] != 'none'])
            if rec_count == 0:
                self.recommendation_count_label.setText("System optimized")
                self.recommendation_count_label.setStyleSheet(f"color: {AetherTheme.ACCENT_TEAL}; background: transparent;")
            elif rec_count == 1:
                self.recommendation_count_label.setText("1 recommendation")
                self.recommendation_count_label.setStyleSheet(f"color: {AetherTheme.ACCENT_YELLOW}; background: transparent;")
            else:
                self.recommendation_count_label.setText(f"{rec_count} recommendations")
                self.recommendation_count_label.setStyleSheet(f"color: {AetherTheme.ACCENT_YELLOW}; background: transparent;")

            # Update priority indicator
            high_priority = any(r['priority'] == 'high' for r in recommendations)
            medium_priority = any(r['priority'] == 'medium' for r in recommendations)

            if high_priority:
                self.priority_indicator.setText("HIGH")
                self.priority_indicator.setStyleSheet(f"color: {AetherTheme.ACCENT_RED}; background: transparent;")
            elif medium_priority:
                self.priority_indicator.setText("MEDIUM")
                self.priority_indicator.setStyleSheet(f"color: {AetherTheme.ACCENT_AMBER}; background: transparent;")
            else:
                self.priority_indicator.setText("LOW")
                self.priority_indicator.setStyleSheet(f"color: {AetherTheme.ACCENT_TEAL}; background: transparent;")

            # Update recommendation items
            for i, item in enumerate(self.recommendation_items):
                if i < len(recommendations):
                    rec = recommendations[i]
                    item.text_label.setText(rec['text'])

                    # Set priority color
                    if rec['priority'] == 'high':
                        item.priority_dot.setStyleSheet("color: #ff0000;")
                        item.text_label.setStyleSheet("color: #ffaaaa;")
                    elif rec['priority'] == 'medium':
                        item.priority_dot.setStyleSheet("color: #ffaa00;")
                        item.text_label.setStyleSheet("color: #ffffaa;")
                    elif rec['priority'] == 'low':
                        item.priority_dot.setStyleSheet("color: #00ff00;")
                        item.text_label.setStyleSheet("color: #aaffaa;")
                    else:
                        item.priority_dot.setStyleSheet("color: #666666;")
                        item.text_label.setStyleSheet("color: #cccccc;")
                else:
                    # Hide unused items
                    item.text_label.setText("")
                    item.priority_dot.setStyleSheet("color: #666666;")

        except Exception as e:
            print(f"Error updating recommendations: {e}")
            self.recommendation_count_label.setText("Error analyzing system")
            self.recommendation_count_label.setStyleSheet("color: #ff0000;")

    def _generate_recommendations(self, metrics):
        """Generate a list of recommendations based on system metrics."""
        recommendations = []

        try:
            # CPU usage recommendation
            cpu_data = metrics.get('cpu', {})
            cpu_usage = cpu_data.get('usage_percent', 0)
            if cpu_usage > 90:
                recommendations.append({
                    'text': "CPU usage is very high. Close unnecessary applications.",
                    'priority': 'high'
                })
            elif cpu_usage > 80:
                recommendations.append({
                    'text': "CPU usage is high. Consider closing background applications.",
                    'priority': 'medium'
                })

            # Memory usage recommendation
            memory_data = metrics.get('memory', {})
            memory_usage = memory_data.get('usage_percent', 0)
            if memory_usage > 90:
                recommendations.append({
                    'text': "Memory usage is critical. Close memory-intensive applications.",
                    'priority': 'high'
                })
            elif memory_usage > 80:
                recommendations.append({
                    'text': "Memory usage is high. Consider freeing up RAM.",
                    'priority': 'medium'
                })

            # GPU usage recommendation
            gpus = metrics.get('gpu', [])
            if gpus and isinstance(gpus, list):
                gpu_usage = gpus[0].get('usage_percent', 0)
                if gpu_usage > 90:
                    recommendations.append({
                        'text': "GPU usage is very high. Close GPU-intensive applications.",
                        'priority': 'high'
                    })
                elif gpu_usage > 80:
                    recommendations.append({
                        'text': "GPU usage is elevated. Monitor for overheating.",
                        'priority': 'medium'
                    })

            # Temperature recommendations
            temp_warnings = self._check_temperature_warnings(metrics)
            recommendations.extend(temp_warnings)

            # Storage recommendations
            storage_data = metrics.get('storage', {})
            drives = storage_data.get('drives', [])
            for drive in drives:
                free_percent = drive.get('free_percent', 100)
                drive_letter = drive.get('device', 'Unknown')
                if free_percent < 10:
                    recommendations.append({
                        'text': f"Drive {drive_letter} has very low space ({free_percent:.1f}% free). Delete unnecessary files.",
                        'priority': 'high'
                    })
                elif free_percent < 20:
                    recommendations.append({
                        'text': f"Drive {drive_letter} is running low on space ({free_percent:.1f}% free).",
                        'priority': 'medium'
                    })

            # Network recommendations
            network_data = metrics.get('network', {})
            interfaces = network_data.get('interfaces', [])
            if not interfaces:
                recommendations.append({
                    'text': "No active network connection detected.",
                    'priority': 'medium'
                })

            # Battery recommendations
            battery_data = metrics.get('battery', {})
            if battery_data and 'percent' in battery_data:
                battery_percent = battery_data.get('percent', 100)
                power_plugged = battery_data.get('power_plugged', True)
                if not power_plugged and battery_percent < 20:
                    recommendations.append({
                        'text': f"Battery is critically low ({battery_percent}%). Connect to power source.",
                        'priority': 'high'
                    })
                elif not power_plugged and battery_percent < 30:
                    recommendations.append({
                        'text': f"Battery is low ({battery_percent}%). Consider connecting to power.",
                        'priority': 'medium'
                    })

            # If no recommendations, add a positive message
            if not recommendations:
                recommendations.append({
                    'text': "Your system is running optimally. No action needed.",
                    'priority': 'none'
                })

        except Exception as e:
            print(f"Error generating recommendations: {e}")
            recommendations.append({
                'text': "Unable to analyze system. Please check system status.",
                'priority': 'medium'
            })

        return recommendations

    def _check_temperature_warnings(self, metrics):
        """Check for temperature-related recommendations."""
        warnings = []

        try:
            # CPU temperature
            cpu_data = metrics.get('cpu', {})
            cpu_temp = cpu_data.get('temperature')
            if cpu_temp and cpu_temp > 85:
                warnings.append({
                    'text': f"CPU temperature is high ({cpu_temp:.1f}°C). Ensure proper cooling.",
                    'priority': 'high'
                })
            elif cpu_temp and cpu_temp > 75:
                warnings.append({
                    'text': f"CPU temperature elevated ({cpu_temp:.1f}°C). Monitor cooling system.",
                    'priority': 'medium'
                })

            # GPU temperature
            gpus = metrics.get('gpu', [])
            if gpus and isinstance(gpus, list):
                gpu_temp = gpus[0].get('temperature_c')
                if gpu_temp and gpu_temp > 85:
                    warnings.append({
                        'text': f"GPU temperature is high ({gpu_temp:.1f}°C). Ensure proper ventilation.",
                        'priority': 'high'
                    })
                elif gpu_temp and gpu_temp > 75:
                    warnings.append({
                        'text': f"GPU temperature elevated ({gpu_temp:.1f}°C). Check for dust buildup.",
                        'priority': 'medium'
                    })

            # Chipset temperature
            chipset_data = metrics.get('chipset', {})
            chipset_temp = chipset_data.get('temperature')
            if chipset_temp and chipset_temp > 85:
                warnings.append({
                    'text': f"Chipset temperature is high ({chipset_temp:.1f}°C). Improve case airflow.",
                    'priority': 'high'
                })

        except Exception as e:
            print(f"Error checking temperature warnings: {e}")

        return warnings


class QuickActionsCard(QWidget):
    """A card that provides quick optimization actions with ethereal styling."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        """Initialize the quick actions card UI."""
        self.setMinimumSize(400, 350)
        self.setMaximumSize(500, 400)

        # Main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(12)

        # Header with icon and title
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)

        # Icon container with glow
        icon_container = QWidget()
        icon_container.setFixedSize(48, 48)
        icon_container.setStyleSheet(f"""
            background-color: {AetherTheme.ACCENT_AMBER}15;
            border-radius: 14px;
        """)
        icon_layout = QVBoxLayout(icon_container)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        
        icon_label = QLabel("⚡")
        icon_label.setFont(QFont("Segoe UI Emoji", 22))
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet(f"color: {AetherTheme.ACCENT_AMBER}; background: transparent;")
        icon_layout.addWidget(icon_label)
        header_layout.addWidget(icon_container)

        # Title
        title_layout = QVBoxLayout()
        title_layout.setSpacing(4)

        title_label = QLabel("Quick Actions")
        title_label.setFont(QFont(AetherTheme.FONT_FAMILY, 16, QFont.Bold))
        title_label.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY}; background: transparent;")
        title_layout.addWidget(title_label)

        self.action_status_label = QLabel("Ready for optimization")
        self.action_status_label.setFont(QFont(AetherTheme.FONT_FAMILY, 11))
        self.action_status_label.setStyleSheet(f"color: {AetherTheme.ACCENT_TEAL}; background: transparent;")
        title_layout.addWidget(self.action_status_label)

        header_layout.addLayout(title_layout)
        header_layout.addStretch()

        layout.addLayout(header_layout)

        # Action buttons grid
        actions_widget = QWidget()
        actions_layout = QVBoxLayout(actions_widget)
        actions_layout.setSpacing(10)

        # Create action buttons
        self.action_buttons = {}

        # RAM Clear button
        ram_button = self._create_action_button("🧠 Clear RAM", "Free up system memory by clearing unused processes")
        ram_button.clicked.connect(self._clear_ram)
        self.action_buttons['ram'] = ram_button
        actions_layout.addWidget(ram_button)

        # Disk Cleanup button
        cleanup_button = self._create_action_button("🗂️ Quick Cleanup", "Remove temporary files and clear system cache")
        cleanup_button.clicked.connect(self._run_cleanup)
        self.action_buttons['cleanup'] = cleanup_button
        actions_layout.addWidget(cleanup_button)

        # Registry Clean button
        registry_button = self._create_action_button("🔧 Registry Clean", "Clean and optimize Windows registry")
        registry_button.clicked.connect(self._clean_registry)
        self.action_buttons['registry'] = registry_button
        actions_layout.addWidget(registry_button)

        # Network Reset button
        network_button = self._create_action_button("🌐 Reset Network", "Reset network settings and clear DNS cache")
        network_button.clicked.connect(self._reset_network)
        self.action_buttons['network'] = network_button
        actions_layout.addWidget(network_button)

        # System Tune button
        tune_button = self._create_action_button("⚙️ System Tune", "Apply performance optimizations and tweaks")
        tune_button.clicked.connect(self._system_tune)
        self.action_buttons['tune'] = tune_button
        actions_layout.addWidget(tune_button)

        layout.addWidget(actions_widget)

        # Last action status
        self.last_action_label = QLabel("No actions performed yet")
        self.last_action_label.setFont(QFont(AetherTheme.FONT_FAMILY, 11))
        self.last_action_label.setStyleSheet(f"color: {AetherTheme.TEXT_MUTED}; background: transparent;")
        self.last_action_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.last_action_label)

        # Apply ethereal card styling
        self.setStyleSheet(f"""
            QuickActionsCard {{
                background-color: {AetherTheme.BG_CARD};
                border: 1px solid {AetherTheme.BORDER_SUBTLE};
                border-radius: 20px;
            }}
            QuickActionsCard:hover {{
                border: 1px solid {AetherTheme.BORDER_GLOW};
                background-color: {AetherTheme.BG_CARD_HOVER};
            }}
        """)

    def _create_action_button(self, text, tooltip):
        """Create a styled action button with ethereal hover effect."""
        button = QPushButton(text)
        button.setToolTip(tooltip)
        button.setCursor(Qt.PointingHandCursor)
        button.setStyleSheet(f"""
            QPushButton {{
                background-color: {AetherTheme.BG_ELEVATED};
                color: {AetherTheme.TEXT_SECONDARY};
                border: 1px solid {AetherTheme.BORDER_SUBTLE};
                border-radius: 12px;
                padding: 14px 18px;
                font-size: 13px;
                font-weight: 500;
                text-align: left;
            }}
            QPushButton:hover {{
                background-color: {AetherTheme.AETHER_BLUE}12;
                border-color: {AetherTheme.AETHER_BLUE}40;
                color: {AetherTheme.AETHER_BLUE};
            }}
            QPushButton:pressed {{
                background-color: {AetherTheme.AETHER_BLUE}20;
            }}
        """)
        return button

    def update_quick_actions(self):
        """Update quick actions card (no-op for now)."""
        pass

    def _clear_ram(self):
        """Clear system RAM."""
        try:
            self._set_action_status("Clearing RAM...", "#ffff00")
            self._disable_buttons()

            # Import and run memory manager
            from core.memory_manager import memory_manager
            result = memory_manager.clear_ram_comprehensive()

            processes_cleared = result.get('processes_cleared', 0)
            memory_freed = result.get('memory_freed_mb', 0)

            self._set_last_action(f"Cleared {processes_cleared} processes, freed {memory_freed:.1f} MB RAM")
            self._set_action_status("RAM cleared successfully", "#00ff00")

        except Exception as e:
            self._set_last_action(f"RAM clear failed: {str(e)}")
            self._set_action_status("Action failed", "#ff0000")
        finally:
            self._enable_buttons()

    def _run_cleanup(self):
        """Run system cleanup."""
        try:
            self._set_action_status("Running cleanup...", "#ffff00")
            self._disable_buttons()

            # Import and run cleanup engine
            from core.cleanup_engine import CleanupEngine
            engine = CleanupEngine()
            result = engine.run_cleanup()

            self._set_last_action(f"Cleanup completed: {result} files removed")
            self._set_action_status("Cleanup completed", "#00ff00")

        except Exception as e:
            self._set_last_action(f"Cleanup failed: {str(e)}")
            self._set_action_status("Action failed", "#ff0000")
        finally:
            self._enable_buttons()

    def _clean_registry(self):
        """Clean Windows registry using DirectRegistryTweaker."""
        try:
            self._set_action_status("Cleaning registry...", "#ffff00")
            self._disable_buttons()

            from core.registry_tweaks import DirectRegistryTweaker
            tweaker = DirectRegistryTweaker()
            # Run common registry cleanups
            results = []
            for method_name in ('_disable_telemetry', '_disable_activity_history'):
                fn = getattr(tweaker, method_name, None)
                if fn:
                    try:
                        fn()
                        results.append(method_name)
                    except Exception:
                        pass

            self._set_last_action(f"Registry cleaned: {len(results)} entries optimized")
            self._set_action_status("Registry cleaned", "#00ff00")

        except Exception as e:
            self._set_last_action(f"Registry clean failed: {str(e)}")
            self._set_action_status("Action failed", "#ff0000")
        finally:
            self._enable_buttons()

    def _reset_network(self):
        """Reset network settings."""
        try:
            self._set_action_status("Resetting network...", "#ffff00")
            self._disable_buttons()

            # Import and run network content reset
            from ui.network_content import NetworkContent
            network = NetworkContent()
            result = network.reset_network_settings()

            self._set_last_action("Network settings reset successfully")
            self._set_action_status("Network reset", "#00ff00")

        except Exception as e:
            self._set_last_action(f"Network reset failed: {str(e)}")
            self._set_action_status("Action failed", "#ff0000")
        finally:
            self._enable_buttons()

    def _system_tune(self):
        """Apply system performance tweaks."""
        try:
            self._set_action_status("Applying system tune...", "#ffff00")
            self._disable_buttons()

            # Import and run tweak engine
            from core.enhanced_tweak_engine import EnhancedTweakEngine
            tweak_engine = EnhancedTweakEngine()
            engine = tweak_engine
            result = engine.apply_performance_tweaks()

            tweaks_applied = result.get('tweaks_applied', 0)
            self._set_last_action(f"System tuned: {tweaks_applied} optimizations applied")
            self._set_action_status("System tuned", "#00ff00")

        except Exception as e:
            self._set_last_action(f"System tune failed: {str(e)}")
            self._set_action_status("Action failed", "#ff0000")
        finally:
            self._enable_buttons()

    def _set_action_status(self, text, color):
        """Set the action status label."""
        self.action_status_label.setText(text)
        self.action_status_label.setStyleSheet(f"color: {color};")

    def _set_last_action(self, text):
        """Set the last action label."""
        self.last_action_label.setText(text)

    def _disable_buttons(self):
        """Disable all action buttons."""
        for button in self.action_buttons.values():
            button.setEnabled(False)
            button.setStyleSheet("""
                ModernButton {
                    background-color: #333333;
                    color: #666666;
                    border: none;
                    border-radius: 6px;
                    padding: 10px 15px;
                    font-size: 12px;
                    font-weight: bold;
                }
            """)

    def _enable_buttons(self):
        """Enable all action buttons."""
        for button in self.action_buttons.values():
            button.setEnabled(True)
            button.setStyleSheet("""
                ModernButton {
                    background-color: #444444;
                    color: #ffffff;
                    border: none;
                    border-radius: 6px;
                    padding: 10px 15px;
                    font-size: 12px;
                    font-weight: bold;
                }
                ModernButton:hover {
                    background-color: #555555;
                }
                ModernButton:pressed {
                    background-color: #333333;
                }
            """)


class ModernButton(QPushButton):
    """A modern styled button."""

    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.init_style()

    def init_style(self):
        """Apply modern button styling."""
        self.setStyleSheet(f"""
            ModernButton {{
                background-color: {AetherTheme.BG_TERTIARY};
                color: {AetherTheme.TEXT_PRIMARY};
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
                border-radius: {AetherTheme.RADIUS_MD}px;
                padding: 10px 15px;
                font-size: {AetherTheme.FONT_SIZE_BODY}px;
                font-weight: {AetherTheme.WEIGHT_MEDIUM};
            }}
            ModernButton:hover {{
                background-color: {AetherTheme.SURFACE_HOVER};
                border-color: {AetherTheme.AETHER_BLUE};
            }}
            ModernButton:pressed {{
                background-color: {AetherTheme.SURFACE_ACTIVE};
            }}
            ModernButton:checked {{
                background-color: {AetherTheme.AETHER_BLUE};
                color: {AetherTheme.BG_PRIMARY};
            }}
        """)
        self.setCheckable(True)