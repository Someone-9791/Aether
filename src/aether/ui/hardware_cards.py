"""
Enhanced Hardware Cards with Charts
Modern cards featuring real-time line charts and bar graphs for comprehensive hardware monitoring
"""

from PySide6.QtWidgets import (
    QWidget, QLabel, QProgressBar, QVBoxLayout, QHBoxLayout,
    QPushButton, QFrame, QGroupBox, QGridLayout
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QColor, QPainter, QPen, QBrush, QPainterPath, QLinearGradient
from .theme import ModernTheme
from .line_chart import LineChart, MultiLineChart
from collections import deque


class BarGraph(QWidget):
    """Simple horizontal/vertical bar graph widget"""
    
    def __init__(self, title="", orientation=Qt.Horizontal, max_value=100, unit="", parent=None):
        super().__init__(parent)
        self.title = title
        self.orientation = orientation
        self.max_value = max_value
        self.unit = unit
        self.values = []  # List of {"label": str, "value": float, "color": str}
        
        if orientation == Qt.Horizontal:
            self.setMinimumHeight(150)
        else:
            self.setMinimumWidth(200)
            self.setMinimumHeight(200)
    
    def set_data(self, values):
        """Set bar data: [{"label": "Core 1", "value": 45.2, "color": "#1f6feb"}, ...]"""
        self.values = values
        self.update()
    
    def add_bar(self, label, value, color=None):
        """Add a single bar"""
        color = color or ModernTheme.ACCENT_BLUE
        self.values.append({"label": label, "value": value, "color": color})
        self.update()
    
    def clear(self):
        """Clear all bars"""
        self.values.clear()
        self.update()
    
    def paintEvent(self, event):
        """Custom paint for bar graph"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect()
        
        if not self.values:
            return
        
        # Margins
        margin = 20
        label_space = 80 if self.orientation == Qt.Horizontal else 30
        
        if self.orientation == Qt.Horizontal:
            # Horizontal bars
            chart_rect = rect.adjusted(label_space, margin, -margin, -margin)
            
            if not self.values:
                return  # Nothing to draw
            
            bar_height = chart_rect.height() / len(self.values)
            bar_spacing = bar_height * 0.1
            actual_bar_height = bar_height - bar_spacing
            
            for i, bar_data in enumerate(self.values):
                y = chart_rect.top() + (i * bar_height) + (bar_spacing / 2)
                
                # Calculate bar width based on value
                bar_width = (bar_data["value"] / self.max_value) * chart_rect.width()
                
                # Draw bar background
                bg_rect = rect.adjusted(label_space, int(y), -margin, int(y + actual_bar_height))
                painter.fillRect(bg_rect, QColor(ModernTheme.BG_INPUT))
                
                # Draw bar
                if bar_width > 0:
                    bar_rect = rect.adjusted(label_space, int(y), 
                                           int(label_space + bar_width - chart_rect.width()), 
                                           int(y + actual_bar_height))
                    
                    # Gradient
                    gradient = QLinearGradient(bar_rect.left(), 0, bar_rect.right(), 0)
                    color = QColor(bar_data["color"])
                    gradient.setColorAt(0, color)
                    color.setAlpha(180)
                    gradient.setColorAt(1, color)
                    
                    painter.fillRect(bar_rect, gradient)
                
                # Draw label
                painter.setPen(QColor(ModernTheme.TEXT_SECONDARY))
                label_font = painter.font()
                label_font.setPointSize(9)
                painter.setFont(label_font)
                
                label_rect = rect.adjusted(5, int(y), label_space - 10, int(y + actual_bar_height))
                painter.drawText(label_rect, Qt.AlignRight | Qt.AlignVCenter, bar_data["label"])
                
                # Draw value
                painter.setPen(QColor(ModernTheme.TEXT_PRIMARY))
                value_font = painter.font()
                value_font.setPointSize(8)
                value_font.setBold(True)
                painter.setFont(value_font)
                
                value_text = f"{bar_data['value']:.1f}{self.unit}"
                value_rect = rect.adjusted(int(label_space + bar_width + 5), int(y), 
                                         -margin, int(y + actual_bar_height))
                painter.drawText(value_rect, Qt.AlignLeft | Qt.AlignVCenter, value_text)


class EnhancedCPUCard(QFrame):
    """Enhanced CPU monitoring card with line chart and core usage bars"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.cpu_data_history = deque(maxlen=60)  # 1 minute of history
        self.core_data = []
        
        self.init_ui()
        self.apply_styling()
    
    def init_ui(self):
        """Initialize the UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)
        
        # Header
        header_layout = QHBoxLayout()
        
        # Icon and title
        icon_label = QLabel("🖥️")
        icon_label.setFont(QFont("Segoe UI Emoji", 28))
        icon_label.setFixedSize(40, 40)
        header_layout.addWidget(icon_label)
        
        title_layout = QVBoxLayout()
        title_layout.setSpacing(2)
        
        self.title_label = QLabel("CPU")
        self.title_label.setFont(QFont(ModernTheme.FONT_FAMILY, 16, QFont.Weight.Bold))
        self.title_label.setStyleSheet(f"color: {ModernTheme.TEXT_PRIMARY};")
        title_layout.addWidget(self.title_label)
        
        self.cpu_name_label = QLabel("Loading...")
        self.cpu_name_label.setFont(QFont(ModernTheme.FONT_FAMILY, 11))
        self.cpu_name_label.setStyleSheet(f"color: {ModernTheme.TEXT_SECONDARY};")
        self.cpu_name_label.setWordWrap(True)
        title_layout.addWidget(self.cpu_name_label)
        
        header_layout.addLayout(title_layout)
        header_layout.addStretch()
        
        # Current stats
        stats_layout = QVBoxLayout()
        
        self.usage_label = QLabel("0%")
        self.usage_label.setFont(QFont(ModernTheme.FONT_FAMILY, 24, QFont.Weight.Bold))
        self.usage_label.setStyleSheet(f"color: {ModernTheme.ACCENT_GREEN};")
        self.usage_label.setAlignment(Qt.AlignRight)
        stats_layout.addWidget(self.usage_label)
        
        self.temp_label = QLabel("-- °C")
        self.temp_label.setFont(QFont(ModernTheme.FONT_FAMILY, 14))
        self.temp_label.setStyleSheet(f"color: {ModernTheme.ACCENT_ORANGE};")
        self.temp_label.setAlignment(Qt.AlignRight)
        stats_layout.addWidget(self.temp_label)
        
        header_layout.addLayout(stats_layout)
        
        layout.addLayout(header_layout)
        
        # Content area with charts
        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)
        
        # Left: CPU usage line chart
        chart_container = QVBoxLayout()
        
        chart_label = QLabel("Usage History")
        chart_label.setFont(QFont(ModernTheme.FONT_FAMILY, 12, QFont.Weight.Medium))
        chart_label.setStyleSheet(f"color: {ModernTheme.TEXT_SECONDARY};")
        chart_container.addWidget(chart_label)
        
        self.usage_chart = LineChart(
            title="", 
            max_points=60, 
            min_value=0, 
            max_value=100,
            color=ModernTheme.ACCENT_BLUE,
            unit="%"
        )
        self.usage_chart.setFixedHeight(120)
        chart_container.addWidget(self.usage_chart)
        
        content_layout.addLayout(chart_container, 2)
        
        # Right: Core usage bars
        cores_container = QVBoxLayout()
        
        cores_label = QLabel("Per-Core Usage")
        cores_label.setFont(QFont(ModernTheme.FONT_FAMILY, 12, QFont.Weight.Medium))
        cores_label.setStyleSheet(f"color: {ModernTheme.TEXT_SECONDARY};")
        cores_container.addWidget(cores_label)
        
        self.cores_bar_graph = BarGraph(
            title="",
            orientation=Qt.Horizontal,
            max_value=100,
            unit="%"
        )
        self.cores_bar_graph.setFixedHeight(120)
        cores_container.addWidget(self.cores_bar_graph)
        
        content_layout.addLayout(cores_container, 1)
        
        layout.addLayout(content_layout)
    
    def apply_styling(self):
        """Apply modern card styling"""
        self.setStyleSheet(f"""
            EnhancedCPUCard {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {ModernTheme.BG_TERTIARY}, 
                    stop:1 {ModernTheme.BG_SECONDARY});
                border: 1px solid {ModernTheme.BORDER_DEFAULT};
                border-radius: {ModernTheme.RADIUS_LG}px;
            }}
            EnhancedCPUCard:hover {{
                border-color: {ModernTheme.ACCENT_BLUE};
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {ModernTheme.SURFACE_HOVER}, 
                    stop:1 {ModernTheme.BG_TERTIARY});
            }}
        """)
    
    def update_cpu_data(self, cpu_data):
        """Update CPU card with new data"""
        try:
            # Update CPU name
            if 'name' in cpu_data:
                self.cpu_name_label.setText(cpu_data['name'][:50] + "..." if len(cpu_data['name']) > 50 else cpu_data['name'])
            
            # Update current usage
            usage = cpu_data.get('usage_percent', 0)
            self.usage_label.setText(f"{usage:.1f}%")
            
            # Update color based on usage
            if usage < 50:
                color = ModernTheme.ACCENT_GREEN
            elif usage < 80:
                color = ModernTheme.ACCENT_YELLOW
            else:
                color = ModernTheme.ACCENT_RED
            self.usage_label.setStyleSheet(f"color: {color};")
            
            # Update temperature
            temp = cpu_data.get('temperature')
            if temp and temp > 0:
                self.temp_label.setText(f"{temp:.1f}°C")
                
                # Temperature color coding
                if temp < 60:
                    temp_color = ModernTheme.ACCENT_GREEN
                elif temp < 80:
                    temp_color = ModernTheme.ACCENT_YELLOW
                else:
                    temp_color = ModernTheme.ACCENT_RED
                self.temp_label.setStyleSheet(f"color: {temp_color};")
            else:
                self.temp_label.setText("-- °C")
                self.temp_label.setStyleSheet(f"color: {ModernTheme.TEXT_TERTIARY};")
            
            # Update usage chart
            self.usage_chart.add_data_point(usage)
            
            # Update per-core usage
            if 'per_core_usage' in cpu_data:
                core_bars = []
                cores = cpu_data['per_core_usage']
                colors = [ModernTheme.ACCENT_BLUE, ModernTheme.ACCENT_GREEN, 
                         ModernTheme.ACCENT_PURPLE, ModernTheme.ACCENT_ORANGE]
                
                for i, core_usage in enumerate(cores[:8]):  # Show max 8 cores
                    color = colors[i % len(colors)]
                    core_bars.append({
                        "label": f"Core {i+1}",
                        "value": core_usage,
                        "color": color
                    })
                
                self.cores_bar_graph.set_data(core_bars)
            
        except Exception as e:
            print(f"Error updating CPU card: {e}")


class EnhancedMemoryCard(QFrame):
    """Enhanced Memory monitoring card with usage chart and breakdown"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        self.apply_styling()
    
    def init_ui(self):
        """Initialize the UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)
        
        # Header
        header_layout = QHBoxLayout()
        
        # Icon and title
        icon_label = QLabel("🧠")
        icon_label.setFont(QFont("Segoe UI Emoji", 28))
        icon_label.setFixedSize(40, 40)
        header_layout.addWidget(icon_label)
        
        title_layout = QVBoxLayout()
        title_layout.setSpacing(2)
        
        self.title_label = QLabel("Memory")
        self.title_label.setFont(QFont(ModernTheme.FONT_FAMILY, 16, QFont.Weight.Bold))
        self.title_label.setStyleSheet(f"color: {ModernTheme.TEXT_PRIMARY};")
        title_layout.addWidget(self.title_label)
        
        self.memory_info_label = QLabel("Loading...")
        self.memory_info_label.setFont(QFont(ModernTheme.FONT_FAMILY, 11))
        self.memory_info_label.setStyleSheet(f"color: {ModernTheme.TEXT_SECONDARY};")
        title_layout.addWidget(self.memory_info_label)
        
        header_layout.addLayout(title_layout)
        header_layout.addStretch()
        
        # Current stats
        stats_layout = QVBoxLayout()
        
        self.usage_label = QLabel("0%")
        self.usage_label.setFont(QFont(ModernTheme.FONT_FAMILY, 24, QFont.Weight.Bold))
        self.usage_label.setStyleSheet(f"color: {ModernTheme.ACCENT_BLUE};")
        self.usage_label.setAlignment(Qt.AlignRight)
        stats_layout.addWidget(self.usage_label)
        
        self.used_label = QLabel("0 / 0 GB")
        self.used_label.setFont(QFont(ModernTheme.FONT_FAMILY, 12))
        self.used_label.setStyleSheet(f"color: {ModernTheme.TEXT_SECONDARY};")
        self.used_label.setAlignment(Qt.AlignRight)
        stats_layout.addWidget(self.used_label)
        
        header_layout.addLayout(stats_layout)
        
        layout.addLayout(header_layout)
        
        # Memory usage chart
        chart_label = QLabel("Usage History")
        chart_label.setFont(QFont(ModernTheme.FONT_FAMILY, 12, QFont.Weight.Medium))
        chart_label.setStyleSheet(f"color: {ModernTheme.TEXT_SECONDARY};")
        layout.addWidget(chart_label)
        
        self.memory_chart = LineChart(
            title="",
            max_points=60,
            min_value=0,
            max_value=100,
            color=ModernTheme.ACCENT_BLUE,
            unit="%"
        )
        self.memory_chart.setFixedHeight(100)
        layout.addWidget(self.memory_chart)
    
    def apply_styling(self):
        """Apply modern card styling"""
        self.setStyleSheet(f"""
            EnhancedMemoryCard {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {ModernTheme.BG_TERTIARY}, 
                    stop:1 {ModernTheme.BG_SECONDARY});
                border: 1px solid {ModernTheme.BORDER_DEFAULT};
                border-radius: {ModernTheme.RADIUS_LG}px;
            }}
            EnhancedMemoryCard:hover {{
                border-color: {ModernTheme.ACCENT_BLUE};
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {ModernTheme.SURFACE_HOVER}, 
                    stop:1 {ModernTheme.BG_TERTIARY});
            }}
        """)
    
    def update_memory_data(self, memory_data):
        """Update Memory card with new data"""
        try:
            usage_percent = memory_data.get('usage_percent', 0)
            used_gb = memory_data.get('used_gb', 0)
            total_gb = memory_data.get('total_gb', 0)
            
            # Update labels
            self.usage_label.setText(f"{usage_percent:.1f}%")
            self.used_label.setText(f"{used_gb:.1f} / {total_gb:.1f} GB")
            
            # Update color based on usage
            if usage_percent < 70:
                color = ModernTheme.ACCENT_GREEN
            elif usage_percent < 85:
                color = ModernTheme.ACCENT_YELLOW
            else:
                color = ModernTheme.ACCENT_RED
            self.usage_label.setStyleSheet(f"color: {color};")
            
            # Update chart
            self.memory_chart.add_data_point(usage_percent)
            
        except Exception as e:
            print(f"Error updating memory card: {e}")


class EnhancedGPUCard(QFrame):
    """Enhanced GPU monitoring card with usage and memory charts"""
    
    def __init__(self, gpu_index=0, parent=None):
        super().__init__(parent)
        self.gpu_index = gpu_index
        self.init_ui()
        self.apply_styling()
    
    def init_ui(self):
        """Initialize the UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)
        
        # Header
        header_layout = QHBoxLayout()
        
        # Icon and title
        icon_label = QLabel("🎮")
        icon_label.setFont(QFont("Segoe UI Emoji", 28))
        icon_label.setFixedSize(40, 40)
        header_layout.addWidget(icon_label)
        
        title_layout = QVBoxLayout()
        title_layout.setSpacing(2)
        
        self.title_label = QLabel(f"GPU {self.gpu_index + 1}")
        self.title_label.setFont(QFont(ModernTheme.FONT_FAMILY, 16, QFont.Weight.Bold))
        self.title_label.setStyleSheet(f"color: {ModernTheme.TEXT_PRIMARY};")
        title_layout.addWidget(self.title_label)
        
        self.gpu_name_label = QLabel("Loading...")
        self.gpu_name_label.setFont(QFont(ModernTheme.FONT_FAMILY, 11))
        self.gpu_name_label.setStyleSheet(f"color: {ModernTheme.TEXT_SECONDARY};")
        self.gpu_name_label.setWordWrap(True)
        title_layout.addWidget(self.gpu_name_label)
        
        header_layout.addLayout(title_layout)
        header_layout.addStretch()
        
        # Current stats
        stats_layout = QVBoxLayout()
        
        self.usage_label = QLabel("0%")
        self.usage_label.setFont(QFont(ModernTheme.FONT_FAMILY, 20, QFont.Weight.Bold))
        self.usage_label.setStyleSheet(f"color: {ModernTheme.ACCENT_PURPLE};")
        self.usage_label.setAlignment(Qt.AlignRight)
        stats_layout.addWidget(self.usage_label)
        
        self.temp_label = QLabel("-- °C")
        self.temp_label.setFont(QFont(ModernTheme.FONT_FAMILY, 12))
        self.temp_label.setStyleSheet(f"color: {ModernTheme.ACCENT_ORANGE};")
        self.temp_label.setAlignment(Qt.AlignRight)
        stats_layout.addWidget(self.temp_label)
        
        self.memory_label = QLabel("0 / 0 GB")
        self.memory_label.setFont(QFont(ModernTheme.FONT_FAMILY, 10))
        self.memory_label.setStyleSheet(f"color: {ModernTheme.TEXT_SECONDARY};")
        self.memory_label.setAlignment(Qt.AlignRight)
        stats_layout.addWidget(self.memory_label)
        
        header_layout.addLayout(stats_layout)
        
        layout.addLayout(header_layout)
        
        # Dual chart layout
        charts_layout = QHBoxLayout()
        charts_layout.setSpacing(10)
        
        # GPU usage chart
        usage_container = QVBoxLayout()
        usage_chart_label = QLabel("Usage")
        usage_chart_label.setFont(QFont(ModernTheme.FONT_FAMILY, 10))
        usage_chart_label.setStyleSheet(f"color: {ModernTheme.TEXT_TERTIARY};")
        usage_container.addWidget(usage_chart_label)
        
        self.usage_chart = LineChart(
            title="",
            max_points=30,
            min_value=0,
            max_value=100,
            color=ModernTheme.ACCENT_PURPLE,
            unit="%"
        )
        self.usage_chart.setFixedHeight(80)
        usage_container.addWidget(self.usage_chart)
        
        charts_layout.addLayout(usage_container)
        
        # Memory usage chart
        memory_container = QVBoxLayout()
        memory_chart_label = QLabel("Memory")
        memory_chart_label.setFont(QFont(ModernTheme.FONT_FAMILY, 10))
        memory_chart_label.setStyleSheet(f"color: {ModernTheme.TEXT_TERTIARY};")
        memory_container.addWidget(memory_chart_label)
        
        self.memory_chart = LineChart(
            title="",
            max_points=30,
            min_value=0,
            max_value=100,
            color=ModernTheme.ACCENT_GREEN,
            unit="%"
        )
        self.memory_chart.setFixedHeight(80)
        memory_container.addWidget(self.memory_chart)
        
        charts_layout.addLayout(memory_container)
        
        layout.addLayout(charts_layout)
    
    def apply_styling(self):
        """Apply modern card styling"""
        self.setStyleSheet(f"""
            EnhancedGPUCard {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {ModernTheme.BG_TERTIARY}, 
                    stop:1 {ModernTheme.BG_SECONDARY});
                border: 1px solid {ModernTheme.BORDER_DEFAULT};
                border-radius: {ModernTheme.RADIUS_LG}px;
            }}
            EnhancedGPUCard:hover {{
                border-color: {ModernTheme.ACCENT_PURPLE};
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {ModernTheme.SURFACE_HOVER}, 
                    stop:1 {ModernTheme.BG_TERTIARY});
            }}
        """)
    
    def update_gpu_data(self, gpu_data):
        """Update GPU card with new data"""
        try:
            # Update GPU name
            if 'name' in gpu_data:
                name = gpu_data['name']
                # Truncate long GPU names
                if len(name) > 25:
                    name = name[:25] + "..."
                self.gpu_name_label.setText(name)
            
            # Update usage
            usage = gpu_data.get('usage_percent', 0)
            self.usage_label.setText(f"{usage:.1f}%")
            
            # Update temperature
            temp = gpu_data.get('temperature')
            if temp and temp > 0:
                self.temp_label.setText(f"{temp:.1f}°C")
                
                # Temperature color coding
                if temp < 70:
                    temp_color = ModernTheme.ACCENT_GREEN
                elif temp < 85:
                    temp_color = ModernTheme.ACCENT_YELLOW
                else:
                    temp_color = ModernTheme.ACCENT_RED
                self.temp_label.setStyleSheet(f"color: {temp_color};")
            else:
                self.temp_label.setText("-- °C")
                self.temp_label.setStyleSheet(f"color: {ModernTheme.TEXT_TERTIARY};")
            
            # Update memory
            memory_used = gpu_data.get('memory_used_gb', 0)
            memory_total = gpu_data.get('memory_total_gb', 0)
            if memory_total > 0:
                self.memory_label.setText(f"{memory_used:.1f} / {memory_total:.1f} GB")
                memory_percent = (memory_used / memory_total) * 100
            else:
                memory_percent = 0
                self.memory_label.setText("-- / -- GB")
            
            # Update charts
            self.usage_chart.add_data_point(usage)
            self.memory_chart.add_data_point(memory_percent)
            
        except Exception as e:
            print(f"Error updating GPU card: {e}")


class EnhancedStorageCard(QFrame):
    """Enhanced Storage monitoring card with drive usage bars"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        self.apply_styling()
    
    def init_ui(self):
        """Initialize the UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)
        
        # Header
        header_layout = QHBoxLayout()
        
        # Icon and title
        icon_label = QLabel("💾")
        icon_label.setFont(QFont("Segoe UI Emoji", 28))
        icon_label.setFixedSize(40, 40)
        header_layout.addWidget(icon_label)
        
        title_layout = QVBoxLayout()
        title_layout.setSpacing(2)
        
        self.title_label = QLabel("Storage")
        self.title_label.setFont(QFont(ModernTheme.FONT_FAMILY, 16, QFont.Weight.Bold))
        self.title_label.setStyleSheet(f"color: {ModernTheme.TEXT_PRIMARY};")
        title_layout.addWidget(self.title_label)
        
        self.drives_count_label = QLabel("Loading...")
        self.drives_count_label.setFont(QFont(ModernTheme.FONT_FAMILY, 11))
        self.drives_count_label.setStyleSheet(f"color: {ModernTheme.TEXT_SECONDARY};")
        title_layout.addWidget(self.drives_count_label)
        
        header_layout.addLayout(title_layout)
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        
        # Drive usage bars
        drives_label = QLabel("Drive Usage")
        drives_label.setFont(QFont(ModernTheme.FONT_FAMILY, 12, QFont.Weight.Medium))
        drives_label.setStyleSheet(f"color: {ModernTheme.TEXT_SECONDARY};")
        layout.addWidget(drives_label)
        
        self.drives_bar_graph = BarGraph(
            title="",
            orientation=Qt.Horizontal,
            max_value=100,
            unit="%"
        )
        self.drives_bar_graph.setFixedHeight(160)
        layout.addWidget(self.drives_bar_graph)
    
    def apply_styling(self):
        """Apply modern card styling"""
        self.setStyleSheet(f"""
            EnhancedStorageCard {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {ModernTheme.BG_TERTIARY}, 
                    stop:1 {ModernTheme.BG_SECONDARY});
                border: 1px solid {ModernTheme.BORDER_DEFAULT};
                border-radius: {ModernTheme.RADIUS_LG}px;
            }}
            EnhancedStorageCard:hover {{
                border-color: {ModernTheme.ACCENT_GREEN};
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {ModernTheme.SURFACE_HOVER}, 
                    stop:1 {ModernTheme.BG_TERTIARY});
            }}
        """)
    
    def update_storage_data(self, storage_data):
        """Update Storage card with new data"""
        try:
            drives = storage_data.get('drives', [])
            
            if drives:
                self.drives_count_label.setText(f"{len(drives)} drive(s)")
                
                # Create bars for each drive
                drive_bars = []
                colors = [ModernTheme.ACCENT_GREEN, ModernTheme.ACCENT_BLUE, 
                         ModernTheme.ACCENT_PURPLE, ModernTheme.ACCENT_ORANGE,
                         ModernTheme.ACCENT_YELLOW]
                
                for i, drive in enumerate(drives[:5]):  # Show max 5 drives
                    usage_percent = drive.get('usage_percent', 0)
                    drive_letter = drive.get('device', 'Unknown')
                    
                    # Color based on usage
                    if usage_percent < 70:
                        color = ModernTheme.ACCENT_GREEN
                    elif usage_percent < 90:
                        color = ModernTheme.ACCENT_YELLOW
                    else:
                        color = ModernTheme.ACCENT_RED
                    
                    drive_bars.append({
                        "label": f"Drive {drive_letter}",
                        "value": usage_percent,
                        "color": color
                    })
                
                self.drives_bar_graph.set_data(drive_bars)
            else:
                self.drives_count_label.setText("No drives detected")
                self.drives_bar_graph.clear()
            
        except Exception as e:
            print(f"Error updating storage card: {e}")


class EnhancedNetworkCard(QFrame):
    """Enhanced Network monitoring card with bandwidth chart"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        self.apply_styling()
    
    def init_ui(self):
        """Initialize the UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)
        
        # Header
        header_layout = QHBoxLayout()
        
        # Icon and title
        icon_label = QLabel("🌐")
        icon_label.setFont(QFont("Segoe UI Emoji", 28))
        icon_label.setFixedSize(40, 40)
        header_layout.addWidget(icon_label)
        
        title_layout = QVBoxLayout()
        title_layout.setSpacing(2)
        
        self.title_label = QLabel("Network")
        self.title_label.setFont(QFont(ModernTheme.FONT_FAMILY, 16, QFont.Weight.Bold))
        self.title_label.setStyleSheet(f"color: {ModernTheme.TEXT_PRIMARY};")
        title_layout.addWidget(self.title_label)
        
        self.interface_label = QLabel("Loading...")
        self.interface_label.setFont(QFont(ModernTheme.FONT_FAMILY, 11))
        self.interface_label.setStyleSheet(f"color: {ModernTheme.TEXT_SECONDARY};")
        title_layout.addWidget(self.interface_label)
        
        header_layout.addLayout(title_layout)
        header_layout.addStretch()
        
        # Current stats
        stats_layout = QVBoxLayout()
        
        self.download_label = QLabel("↓ 0 MB/s")
        self.download_label.setFont(QFont(ModernTheme.FONT_FAMILY, 14, QFont.Weight.Bold))
        self.download_label.setStyleSheet(f"color: {ModernTheme.ACCENT_GREEN};")
        self.download_label.setAlignment(Qt.AlignRight)
        stats_layout.addWidget(self.download_label)
        
        self.upload_label = QLabel("↑ 0 MB/s")
        self.upload_label.setFont(QFont(ModernTheme.FONT_FAMILY, 14, QFont.Weight.Bold))
        self.upload_label.setStyleSheet(f"color: {ModernTheme.ACCENT_BLUE};")
        self.upload_label.setAlignment(Qt.AlignRight)
        stats_layout.addWidget(self.upload_label)
        
        header_layout.addLayout(stats_layout)
        
        layout.addLayout(header_layout)
        
        # Bandwidth chart
        chart_label = QLabel("Bandwidth Usage")
        chart_label.setFont(QFont(ModernTheme.FONT_FAMILY, 12, QFont.Weight.Medium))
        chart_label.setStyleSheet(f"color: {ModernTheme.TEXT_SECONDARY};")
        layout.addWidget(chart_label)
        
        # Multi-line chart for upload/download
        self.bandwidth_chart = MultiLineChart(
            title="",
            max_points=60,
            min_value=0,
            max_value=100,  # Will be adjusted dynamically
            series_configs=[
                {"name": "Download", "color": ModernTheme.ACCENT_GREEN, "unit": " MB/s"},
                {"name": "Upload", "color": ModernTheme.ACCENT_BLUE, "unit": " MB/s"}
            ]
        )
        self.bandwidth_chart.setFixedHeight(120)
        layout.addWidget(self.bandwidth_chart)
    
    def apply_styling(self):
        """Apply modern card styling"""
        self.setStyleSheet(f"""
            EnhancedNetworkCard {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {ModernTheme.BG_TERTIARY}, 
                    stop:1 {ModernTheme.BG_SECONDARY});
                border: 1px solid {ModernTheme.BORDER_DEFAULT};
                border-radius: {ModernTheme.RADIUS_LG}px;
            }}
            EnhancedNetworkCard:hover {{
                border-color: {ModernTheme.ACCENT_GREEN};
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {ModernTheme.SURFACE_HOVER}, 
                    stop:1 {ModernTheme.BG_TERTIARY});
            }}
        """)
    
    def update_network_data(self, network_data):
        """Update Network card with new data"""
        try:
            interfaces = network_data.get('interfaces', [])
            
            if interfaces:
                # Use the first active interface
                interface = interfaces[0]
                
                self.interface_label.setText(interface.get('name', 'Unknown'))
                
                # Update current speeds
                download_speed = interface.get('bytes_recv_per_sec', 0) / (1024 * 1024)  # Convert to MB/s
                upload_speed = interface.get('bytes_sent_per_sec', 0) / (1024 * 1024)
                
                self.download_label.setText(f"↓ {download_speed:.1f} MB/s")
                self.upload_label.setText(f"↑ {upload_speed:.1f} MB/s")
                
                # Update chart
                self.bandwidth_chart.add_data_point("Download", download_speed)
                self.bandwidth_chart.add_data_point("Upload", upload_speed)
            else:
                self.interface_label.setText("No active interfaces")
                self.download_label.setText("↓ 0 MB/s")
                self.upload_label.setText("↑ 0 MB/s")
            
        except Exception as e:
            print(f"Error updating network card: {e}")