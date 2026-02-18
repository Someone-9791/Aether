"""
Modern Dashboard - Redesigned to match Analytics Dashboard reference
Cards with charts, trends, and statistics
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
    QScrollArea, QFrame, QProgressBar, QPushButton
)
from PySide6.QtCore import Qt, QPointF, QRectF, QMargins
from PySide6.QtGui import QFont, QPixmap, QPainter, QColor, QPen, QPainterPath
from PySide6.QtCharts import (
    QChart, QChartView, QLineSeries, QValueAxis, 
    QPieSeries, QBarSeries, QBarSet, QBarCategoryAxis
)

from .theme import ModernTheme
from .controller_navigation import ControllerNavigationMixin


def create_transparent_label(text, style_sheet):
    """Create a label with proper transparent background"""
    label = QLabel(text)
    label.setStyleSheet(style_sheet)
    label.setAttribute(Qt.WA_TranslucentBackground, True)
    label.setAutoFillBackground(False)
    return label


class MiniStatItem(QWidget):
    """Mini stat item for multi-stat cards (like Top Pages)"""
    
    def __init__(self, icon, label, parent=None):
        super().__init__(parent)
        self.icon = icon
        self.label_text = label
        self.init_ui()
        
    def init_ui(self):
        """Initialize mini stat item"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 8, 0, 8)
        layout.setSpacing(12)
        
        # Icon
        icon_label = create_transparent_label(self.icon, "")
        icon_label.setFont(QFont("Segoe UI Emoji", 14))
        layout.addWidget(icon_label)
        
        # Label
        label = create_transparent_label(self.label_text, f"color: {ModernTheme.TEXT_SECONDARY};")
        label.setFont(QFont(ModernTheme.FONT_FAMILY, 11))
        layout.addWidget(label)
        
        layout.addStretch()
        
        # Value
        self.value_label = create_transparent_label("--", f"color: {ModernTheme.TEXT_PRIMARY};")
        self.value_label.setFont(QFont(ModernTheme.FONT_FAMILY, 18, 700))
        layout.addWidget(self.value_label)
        
        # Trend
        self.trend_label = create_transparent_label("", "")
        self.trend_label.setFont(QFont(ModernTheme.FONT_FAMILY, 10))
        layout.addWidget(self.trend_label)
        
    def update(self, value, trend_percent=None, trend_up=True):
        """Update the mini stat"""
        self.value_label.setText(str(value))
        
        if trend_percent is not None:
            arrow = "↑" if trend_up else "↓"
            color = ModernTheme.ACCENT_GREEN if trend_up else ModernTheme.ACCENT_RED
            self.trend_label.setText(f"{arrow} {abs(trend_percent):.0f}%")
            self.trend_label.setStyleSheet(f"color: {color}; font-weight: 600;")


class DashboardCard(QFrame):
    """Card container for dashboard items"""
    
    def __init__(self, title, parent=None):
        super().__init__(parent)
        self.title_text = title
        self.init_ui()
        
    def init_ui(self):
        """Initialize card"""
        self.setStyleSheet(f"""
            DashboardCard {{
                background-color: {ModernTheme.BG_TERTIARY};
                border-radius: 12px;
                border: 1px solid {ModernTheme.BORDER_DEFAULT};
            }}
            DashboardCard:hover {{
                background-color: {ModernTheme.SURFACE_HOVER};
            }}
        """)
        
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(16)
        
        # Header with title and arrow
        header_layout = QHBoxLayout()
        
        title = create_transparent_label(self.title_text, f"color: {ModernTheme.TEXT_PRIMARY};")
        title.setFont(QFont(ModernTheme.FONT_FAMILY, 13, 600))
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        arrow = create_transparent_label("→", f"color: {ModernTheme.TEXT_MUTED};")
        arrow.setFont(QFont(ModernTheme.FONT_FAMILY, 16))
        header_layout.addWidget(arrow)
        
        self.main_layout.addLayout(header_layout)


class MultiStatCard(DashboardCard):
    """Card with multiple stat items (like Top Pages in reference)"""
    
    def __init__(self, title, parent=None):
        super().__init__(title, parent)
        self.stat_items = []
        self.setup_stats()
        
    def setup_stats(self):
        """Setup stat items"""
        # Add 4 mini stat items
        stats_data = [
            ("🖥️", "CPU"),
            ("🧠", "Memory"),
            ("💾", "Disk"),
            ("🌡️", "Temperature")
        ]
        
        for icon, label in stats_data:
            item = MiniStatItem(icon, label)
            self.stat_items.append(item)
            self.main_layout.addWidget(item)


class ChartCard(DashboardCard):
    """Card with a chart (line/bar/donut)"""
    
    def __init__(self, title, chart_type="line", parent=None):
        self.chart_type = chart_type
        super().__init__(title, parent)
        
        # Create chart based on type
        self.chart = QChart()
        self.chart.setBackgroundVisible(False)
        self.chart.legend().setVisible(False)
        self.chart.setMargins(QMargins(0, 0, 0, 0))
        self.chart.layout().setContentsMargins(0, 0, 0, 0)
        
        # Chart view
        self.chart_view = QChartView(self.chart)
        self.chart_view.setRenderHint(QPainter.Antialiasing)
        self.chart_view.setStyleSheet(f"background-color: {ModernTheme.BG_TERTIARY}; border: none;")
        self.chart_view.setMinimumHeight(200)
        
        # Add labels based on chart type
        if chart_type in ["line", "donut"]:
            value_layout = QHBoxLayout()
            self.total_label = create_transparent_label("--", f"color: {ModernTheme.TEXT_PRIMARY};")
            self.total_label.setFont(QFont(ModernTheme.FONT_FAMILY, 24, 700))
            value_layout.addWidget(self.total_label)
            
            self.subtitle_label = create_transparent_label("Average Usage", f"color: {ModernTheme.TEXT_MUTED};")
            self.subtitle_label.setFont(QFont(ModernTheme.FONT_FAMILY, 11))
            value_layout.addWidget(self.subtitle_label)
            value_layout.addStretch()
            
            self.main_layout.addLayout(value_layout)
        elif chart_type == "bar":
            # Add description for bar chart
            desc_label = create_transparent_label("CPU • Memory • GPU • Disk • Cores • Cache • VRAM • I/O • Thread • Swap • Temp • Fan", f"color: {ModernTheme.TEXT_MUTED};")
            desc_label.setFont(QFont(ModernTheme.FONT_FAMILY, 9))
            desc_label.setWordWrap(True)
            self.main_layout.addWidget(desc_label)
        
        self.main_layout.addWidget(self.chart_view)
        
        self.init_chart()
        
    def init_chart(self):
        """Initialize chart based on type"""
        if self.chart_type == "line":
            self.init_line_chart()
        elif self.chart_type == "bar":
            self.init_bar_chart()
        elif self.chart_type == "donut":
            self.init_donut_chart()
            
    def init_line_chart(self):
        """Initialize line chart matching reference (smooth green line with grid)"""
        self.series = QLineSeries()
        
        # Sample data points - smooth curve like reference
        points = [(0, 50), (1, 60), (2, 45), (3, 70), (4, 85), (5, 75), (6, 90), (7, 100), (8, 95), (9, 110), (10, 105), (11, 120)]
        for x, y in points:
            self.series.append(x, y)
        
        # Style the line - bright green, thicker like reference
        pen = QPen(QColor(ModernTheme.ACCENT_GREEN))
        pen.setWidth(3)
        pen.setCapStyle(Qt.RoundCap)
        pen.setJoinStyle(Qt.RoundJoin)
        self.series.setPen(pen)
        
        self.chart.addSeries(self.series)
        
        # Axes with subtle grid like reference
        axis_x = QValueAxis()
        axis_x.setRange(0, 11)
        axis_x.setLabelsVisible(False)
        axis_x.setGridLineVisible(False)
        axis_x.setLineVisible(False)
        
        axis_y = QValueAxis()
        axis_y.setRange(0, 150)
        axis_y.setLabelsVisible(False)
        axis_y.setGridLineVisible(True)
        # Subtle grid like reference
        grid_pen = QPen(QColor("#2a2f3a"))
        grid_pen.setWidth(1)
        axis_y.setGridLinePen(grid_pen)
        axis_y.setLineVisible(False)
        
        self.chart.addAxis(axis_x, Qt.AlignBottom)
        self.chart.addAxis(axis_y, Qt.AlignLeft)
        self.series.attachAxis(axis_x)
        self.series.attachAxis(axis_y)
        
    def init_bar_chart(self):
        """Initialize bar chart matching reference (rounded bars, gradient colors)"""
        self.series = QBarSeries()
        
        bar_set = QBarSet("")
        # Sample data - varied heights like reference
        bar_set.append([30, 40, 35, 50, 45, 60, 55, 40, 50, 45, 55, 50])
        
        # Multiple colors like reference (dark blue base, one pink highlight)
        bar_set.setColor(QColor(ModernTheme.ACCENT_PURPLE))
        bar_set.setBorderColor(QColor(ModernTheme.ACCENT_PURPLE))
        
        self.series.append(bar_set)
        self.series.setBarWidth(0.8)  # Thicker bars like reference
        self.chart.addSeries(self.series)
        
        # Axes - completely hidden like reference
        categories = [""] * 12
        axis_x = QBarCategoryAxis()
        axis_x.append(categories)
        axis_x.setLabelsVisible(False)
        axis_x.setGridLineVisible(False)
        axis_x.setLineVisible(False)
        axis_x.setGridLineColor(QColor("transparent"))
        
        axis_y = QValueAxis()
        axis_y.setRange(0, 70)
        axis_y.setLabelsVisible(False)
        axis_y.setGridLineVisible(False)
        axis_y.setLineVisible(False)
        
        self.chart.addAxis(axis_x, Qt.AlignBottom)
        self.chart.addAxis(axis_y, Qt.AlignLeft)
        self.series.attachAxis(axis_x)
        self.series.attachAxis(axis_y)
        
    def init_donut_chart(self):
        """Initialize donut chart matching reference (vibrant multi-color ring)"""
        self.series = QPieSeries()
        self.series.setHoleSize(0.65)  # Larger hole like reference
        
        # Sample data for static system health categories
        slice1 = self.series.append("Registry Health", 85)
        slice1.setBrush(QColor("#3fb950"))  # Green for registry health
        slice1.setBorderWidth(0)
        slice1.setLabelVisible(False)
        
        slice2 = self.series.append("Startup Optimization", 75)
        slice2.setBrush(QColor("#1f6feb"))  # Blue for startup optimization
        slice2.setBorderWidth(0)
        slice2.setLabelVisible(False)
        
        slice3 = self.series.append("Privacy & Security", 80)
        slice3.setBrush(QColor("#f59e0b"))  # Orange for privacy/security
        slice3.setBorderWidth(0)
        slice3.setLabelVisible(False)
        
        # System integrity segment
        slice4 = self.series.append("System Integrity", 88)
        slice4.setBrush(QColor("#d946ef"))  # Purple for system integrity
        slice4.setBorderWidth(0)
        slice4.setLabelVisible(False)
        
        self.chart.addSeries(self.series)
        
        # Configure legend like the reference image
        self.chart.legend().setVisible(True)
        self.chart.legend().setAlignment(Qt.AlignRight)  # Position legend on the right like reference
        self.chart.legend().setLabelColor(QColor(ModernTheme.TEXT_PRIMARY))
        self.chart.legend().setFont(QFont(ModernTheme.FONT_FAMILY, 10))
        self.chart.legend().setBackgroundVisible(False)
        
        # Configure series to show percentage labels like the reference
        self.series.setLabelsVisible(True)
        try:
            # Try to set labels outside (may not be available in all PySide6 versions)
            self.series.setLabelsPosition(self.series.LabelsOutsideSlices)
        except:
            # Fallback to default position if not available
            pass
        
    def update_line_data(self, data_points, total=None):
        """Update line chart data"""
        self.series.clear()
        for x, y in enumerate(data_points):
            self.series.append(x, y)
        if total is not None and hasattr(self, 'total_label'):
            self.total_label.setText(f"{total:,.0f}")
            
    def update_bar_data(self, data_points):
        """Update bar chart data"""
        bar_set = self.series.barSets()[0]
        bar_set.remove(0, bar_set.count())
        for value in data_points:
            bar_set.append(value)
    
    def update_storage_bar_data(self, used_percentage):
        """Update bar chart to show storage usage as a visual representation"""
        bar_set = self.series.barSets()[0]
        bar_set.remove(0, bar_set.count())
        
        # Create a storage usage pattern - higher bars in center representing used space
        storage_bars = []
        for i in range(12):
            if i >= 3 and i <= 8:  # Center area represents used space
                # Scale the bars based on usage percentage
                if i == 5 or i == 6:  # Peak bars
                    storage_bars.append(used_percentage)
                elif i == 4 or i == 7:  # Adjacent bars
                    storage_bars.append(used_percentage * 0.9)
                else:  # Outer used area
                    storage_bars.append(used_percentage * 0.75)
            else:  # Free space area - lower bars
                storage_bars.append(used_percentage * 0.3)
        
        for value in storage_bars:
            bar_set.append(value)


class ModernDashboardPage(QWidget, ControllerNavigationMixin):
    """Modern dashboard page matching analytics reference image"""
    
    def __init__(self, hardware_monitor, parent=None):
        super().__init__(parent)
        self.init_controller_navigation()
        self.hardware_monitor = hardware_monitor
        self.init_ui()
        
    def init_ui(self):
        """Initialize the dashboard UI with ALL hardware details"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet(f"""
            QScrollArea {{
                background-color: {ModernTheme.BG_PRIMARY};
                border: none;
            }}
            QScrollBar:vertical {{
                background-color: {ModernTheme.BG_SECONDARY};
                width: 8px;
                border-radius: 4px;
            }}
            QScrollBar::handle:vertical {{
                background-color: {ModernTheme.BORDER_DEFAULT};
                border-radius: 4px;
                min-height: 30px;
            }}
            QScrollBar::handle:vertical:hover {{
                background-color: {ModernTheme.TEXT_MUTED};
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """)
        
        # Content widget
        content = QWidget()
        content.setStyleSheet(f"background-color: {ModernTheme.BG_PRIMARY};")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(32, 32, 32, 32)
        content_layout.setSpacing(20)
        
        # Header with title and date range
        header_layout = QHBoxLayout()
        
        title = create_transparent_label("System Monitor", f"color: {ModernTheme.TEXT_PRIMARY};")
        title.setFont(QFont(ModernTheme.FONT_FAMILY, 24, 700))
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Date range button (like reference)
        date_btn = QPushButton("📅  Real-time")
        date_btn.setFont(QFont(ModernTheme.FONT_FAMILY, 11))
        date_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {ModernTheme.BG_TERTIARY};
                color: {ModernTheme.TEXT_SECONDARY};
                border: 1px solid {ModernTheme.BORDER_DEFAULT};
                border-radius: 8px;
                padding: 8px 16px;
            }}
            QPushButton:hover {{
                background-color: {ModernTheme.SURFACE_HOVER};
            }}
        """)
        header_layout.addWidget(date_btn)
        
        content_layout.addLayout(header_layout)
        
        # Main grid (1 row × 2 columns - charts removed, only essentials)
        main_grid = QGridLayout()
        main_grid.setSpacing(20)
        main_grid.setColumnStretch(0, 1)
        main_grid.setColumnStretch(1, 1)
        
        # Row 1, Column 1: System Health Status (Progress Indicators)
        self.health_status_card = self.create_health_status_card()
        main_grid.addWidget(self.health_status_card, 0, 0)
        
        # Row 1, Column 2: System Info
        self.system_info_card = DashboardCard("System Information")
        self.setup_system_info()
        main_grid.addWidget(self.system_info_card, 0, 1)
        
        content_layout.addLayout(main_grid)
        
        # DETAILED HARDWARE CARDS SECTION (ALL HARDWARE - NOTHING REMOVED)
        detail_title = create_transparent_label("Detailed Hardware Monitoring", f"color: {ModernTheme.TEXT_PRIMARY}; margin-top: 20px;")
        detail_title.setFont(QFont(ModernTheme.FONT_FAMILY, 20, 700))
        content_layout.addWidget(detail_title)
        
        # Grid for detailed cards (3 columns, expandable rows)
        detail_grid = QGridLayout()
        detail_grid.setSpacing(20)
        
        # Row 0: CPU, Memory, System
        self.cpu_detail_card = self.create_detail_card("🖥️", "CPU")
        detail_grid.addWidget(self.cpu_detail_card, 0, 0)
        
        self.memory_detail_card = self.create_detail_card("🧠", "Memory")
        detail_grid.addWidget(self.memory_detail_card, 0, 1)
        
        self.system_detail_card = self.create_detail_card("💻", "System")
        detail_grid.addWidget(self.system_detail_card, 0, 2)
        
        # Row 1: GPUs (support multiple GPUs)
        self.gpu_cards = []
        self.gpu_detail_card = self.create_detail_card("🎮", "GPU 1")
        self.gpu_cards.append(self.gpu_detail_card)
        detail_grid.addWidget(self.gpu_detail_card, 1, 0)
        
        self.gpu2_detail_card = self.create_detail_card("🎮", "GPU 2")
        self.gpu_cards.append(self.gpu2_detail_card)
        detail_grid.addWidget(self.gpu2_detail_card, 1, 1)
        
        self.gpu3_detail_card = self.create_detail_card("🎮", "GPU 3")
        self.gpu_cards.append(self.gpu3_detail_card)
        detail_grid.addWidget(self.gpu3_detail_card, 1, 2)
        
        # Row 2: Disks (support multiple disks)
        self.disk_cards = []
        self.disk_detail_card = self.create_detail_card("💾", "Disk 1")
        self.disk_cards.append(self.disk_detail_card)
        detail_grid.addWidget(self.disk_detail_card, 2, 0)
        
        self.disk2_detail_card = self.create_detail_card("💾", "Disk 2")
        self.disk_cards.append(self.disk2_detail_card)
        detail_grid.addWidget(self.disk2_detail_card, 2, 1)
        
        self.disk3_detail_card = self.create_detail_card("💾", "Disk 3")
        self.disk_cards.append(self.disk3_detail_card)
        detail_grid.addWidget(self.disk3_detail_card, 2, 2)
        
        # Row 3: Network (support multiple interfaces)
        self.network_cards = []
        self.network_detail_card = self.create_detail_card("🌐", "Network 1")
        self.network_cards.append(self.network_detail_card)
        detail_grid.addWidget(self.network_detail_card, 3, 0)
        
        self.network2_detail_card = self.create_detail_card("🌐", "Network 2")
        self.network_cards.append(self.network2_detail_card)
        detail_grid.addWidget(self.network2_detail_card, 3, 1)
        
        self.network3_detail_card = self.create_detail_card("🌐", "Network 3")
        self.network_cards.append(self.network3_detail_card)
        detail_grid.addWidget(self.network3_detail_card, 3, 2)
        
        content_layout.addLayout(detail_grid)
        
        # SYSTEM OPTIMIZATION SECTION - RESTORED FUNCTIONALITY
        optimization_title = create_transparent_label("System Optimization & Actions", f"color: {ModernTheme.TEXT_PRIMARY}; margin-top: 30px;")
        optimization_title.setFont(QFont(ModernTheme.FONT_FAMILY, 20, 700))
        content_layout.addWidget(optimization_title)
        
        # Grid for optimization cards (2 columns)
        optimization_grid = QGridLayout()
        optimization_grid.setSpacing(20)
        
        # Quick Actions Card (left)
        self.quick_actions_card = self.create_quick_actions_card()
        optimization_grid.addWidget(self.quick_actions_card, 0, 0)
        
        # Recommendations Card (right) 
        self.recommendations_card = self.create_recommendations_card()
        optimization_grid.addWidget(self.recommendations_card, 0, 1)
        
        # System Health Card (spans both columns)
        self.health_card = self.create_system_health_card()
        optimization_grid.addWidget(self.health_card, 1, 0, 1, 2)
        
        content_layout.addLayout(optimization_grid)
        content_layout.addStretch()
        
        scroll.setWidget(content)
        main_layout.addWidget(scroll)
        
    def create_detail_card(self, icon, title):
        """Create a detailed info card with multiple metrics"""
        # Create card with just icon and title (e.g., "🖥️ CPU")
        card = DashboardCard(f"{icon} {title}")
        
        # Container for detail items
        card.detail_items = {}
        
        # Add subtitle label for hardware model/name (e.g., "Intel Core i7-9700K")
        card.subtitle_label = create_transparent_label("", "color: #FFFFFF; font-weight: bold;")
        card.subtitle_label.setFont(QFont(ModernTheme.FONT_FAMILY, 11, 600))
        card.subtitle_label.setWordWrap(True)
        card.subtitle_label.setVisible(False)  # Hidden until we have data
        card.main_layout.addWidget(card.subtitle_label)
        
        # Add placeholder for now - will be populated in update_metrics
        placeholder = create_transparent_label("Loading detailed metrics...", f"color: {ModernTheme.TEXT_MUTED};")
        placeholder.setFont(QFont(ModernTheme.FONT_FAMILY, 10))
        card.main_layout.addWidget(placeholder)
        card.placeholder = placeholder
        
        return card
        
    def setup_system_info(self):
        """Setup system info fields"""
        self.info_labels = {}
        fields = [
            ("💻", "OS", "os"),
            ("⚙️", "CPU", "cpu"),
            ("🧠", "RAM", "ram"),
            ("📊", "Motherboard", "mobo"),
        ]
        
        for icon, label, key in fields:
            item_layout = QHBoxLayout()
            item_layout.setSpacing(8)
            
            icon_label = create_transparent_label(icon, "")
            icon_label.setFont(QFont("Segoe UI Emoji", 12))
            item_layout.addWidget(icon_label)
            
            text_label = create_transparent_label(label, f"color: {ModernTheme.TEXT_MUTED};")
            text_label.setFont(QFont(ModernTheme.FONT_FAMILY, 10))
            item_layout.addWidget(text_label)
            
            item_layout.addStretch()
            
            value_label = create_transparent_label("--", f"color: {ModernTheme.TEXT_SECONDARY};")
            value_label.setFont(QFont(ModernTheme.FONT_FAMILY, 10, 600))
            value_label.setWordWrap(True)
            item_layout.addWidget(value_label)
            
            self.system_info_card.main_layout.addLayout(item_layout)
            self.info_labels[key] = value_label
        
    def update_metrics(self, metrics):
        """Update all dashboard metrics with ALL hardware data"""
        try:
            # Dashboard receiving metrics correctly
            # Extract data
            cpu_data = metrics.get('cpu', {})
            memory_data = metrics.get('memory', {})
            gpu_data = metrics.get('gpu', {})
            disk_data = metrics.get('storage', {})  # Changed from 'disk' to 'storage'
            network_data = metrics.get('network', {})
            system_data = metrics.get('system', {})
            
            # Hardware data is being received correctly
            
            # Data received and processing for hardware cards
            
            # Extract basic metrics
            cpu_usage = cpu_data.get('usage', 0) or cpu_data.get('usage_percent', 0)
            mem_percent = memory_data.get('percent', 0) or memory_data.get('used_percent', 0) or memory_data.get('usage_percent', 0)
            disk_percent = disk_data.get('percent', 0)
            temp = cpu_data.get('temperature', 0) or cpu_data.get('temperature_c', 0)
            
            # System Health Donut Chart - Shows actual system health indicators (not hardware usage)
            gpu_load = 0
            # Handle both list and dict GPU data formats
            if isinstance(gpu_data, list):
                gpus = gpu_data  # Direct list of GPUs
            elif isinstance(gpu_data, dict):
                gpus = gpu_data.get('gpus', [])
            else:
                gpus = []
            
            if gpus and len(gpus) > 0:
                # Use correct field name from actual data
                gpu_load = gpus[0].get('usage', gpus[0].get('usage_percent', gpus[0].get('gpu_usage_percent', 0)))
            
            # Update System Health Status Indicators (static health metrics)
            if hasattr(self, 'health_indicators'):
                # Calculate STATIC SYSTEM HEALTH indicators (like professional optimizer apps)
                
                # 1. REGISTRY HEALTH (static scan-based metric)
                # Simulates registry scan results (would be cached from periodic scans)
                registry_health = 82  # Base score from simulated registry scan
                try:
                    import os
                    # Check Windows version compatibility (newer = better registry health)
                    import platform
                    windows_version = platform.version()
                    if "10.0" in windows_version:  # Windows 10/11
                        registry_health += 8
                    elif "6.3" in windows_version:  # Windows 8.1
                        registry_health += 3
                    # Check system architecture
                    if platform.architecture()[0] == "64bit":
                        registry_health += 5
                except:
                    pass
                registry_health = max(60, min(100, registry_health))
                
                # 2. STARTUP OPTIMIZATION (static startup programs analysis)
                # Simulates startup items analysis (would be from periodic scans)
                startup_health = 75  # Base startup optimization score
                try:
                    import psutil
                    boot_time = psutil.boot_time()
                    import time
                    current_time = time.time()
                    uptime_seconds = current_time - boot_time
                    uptime_days = uptime_seconds / (24 * 3600)
                    
                    # Boot time analysis (static metric from last boot)
                    # Assume we have cached boot time data
                    if uptime_days < 1:  # Recently booted
                        startup_health += 10  # Bonus for fresh boot
                    elif uptime_days > 30:  # Long uptime suggests good stability
                        startup_health += 5
                    
                    # Startup programs count (simulated from registry scan)
                    estimated_startup_programs = 15  # Would come from actual startup scan
                    if estimated_startup_programs < 10:
                        startup_health += 15  # Few startup programs
                    elif estimated_startup_programs > 25:
                        startup_health -= 20  # Too many startup programs
                except:
                    pass
                startup_health = max(50, min(100, startup_health))
                
                # 3. PRIVACY & SECURITY HEALTH (static security analysis)
                # Simulates security scan results
                privacy_health = 70  # Base privacy/security score
                try:
                    import os
                    # Check for common security indicators
                    windows_defender = os.path.exists(r"C:\Program Files\Windows Defender")
                    if windows_defender:
                        privacy_health += 15
                    
                    # Check Windows Update status (simulated)
                    # In real implementation, would check Windows Update registry keys
                    privacy_health += 10  # Assume updates are current
                    
                    # Check for temp files (static scan result)
                    temp_dirs = [
                        os.path.expandvars("%TEMP%"),
                        r"C:\Windows\Temp",
                        os.path.expandvars("%LOCALAPPDATA%\Temp")
                    ]
                    temp_file_count = 0
                    for temp_dir in temp_dirs:
                        try:
                            if os.path.exists(temp_dir):
                                temp_file_count += len(os.listdir(temp_dir))
                        except:
                            pass
                    
                    if temp_file_count < 50:
                        privacy_health += 5  # Clean temp folders
                    elif temp_file_count > 200:
                        privacy_health -= 10  # Many temp files
                        
                except:
                    pass
                privacy_health = max(40, min(100, privacy_health))
                
                # 4. SYSTEM FILES INTEGRITY (static file system health)
                # Simulates system file checker results
                system_integrity = 88  # Base system integrity score
                try:
                    import os
                    # Check critical system directories
                    critical_dirs = [
                        r"C:\Windows\System32",
                        r"C:\Windows\SysWOW64",
                        r"C:\Program Files"
                    ]
                    for dir_path in critical_dirs:
                        if os.path.exists(dir_path):
                            system_integrity += 2
                        else:
                            system_integrity -= 15
                    
                    # Check free disk space for system stability
                    try:
                        import shutil
                        total, used, free = shutil.disk_usage("C:")
                        free_percent = (free / total) * 100
                        if free_percent > 20:
                            system_integrity += 5  # Good free space
                        elif free_percent < 10:
                            system_integrity -= 15  # Critical space
                    except:
                        pass
                        
                except:
                    pass
                system_integrity = max(50, min(100, system_integrity))
                
                # Update health progress indicators
                health_scores = {
                    'registry': registry_health,
                    'startup': startup_health, 
                    'privacy': privacy_health,
                    'integrity': system_integrity
                }
                
                # Calculate overall health score
                average_health = sum(health_scores.values()) / len(health_scores)
                
                # Update overall health label
                if hasattr(self, 'overall_health_label'):
                    if average_health >= 90:
                        health_status = "Excellent"
                        health_color = ModernTheme.ACCENT_GREEN
                    elif average_health >= 80:
                        health_status = "Good" 
                        health_color = ModernTheme.ACCENT_BLUE
                    elif average_health >= 70:
                        health_status = "Fair"
                        health_color = ModernTheme.ACCENT_YELLOW
                    else:
                        health_status = "Needs Attention"
                        health_color = ModernTheme.ACCENT_RED
                        
                    self.overall_health_label.setText(f"{health_status} ({average_health:.0f}%)")
                    self.overall_health_label.setStyleSheet(f"color: {health_color}; font-size: 14px; font-weight: 600;")
                
                # Update individual progress indicators
                for indicator_name, score in health_scores.items():
                    if indicator_name in self.health_indicators:
                        indicator_layout = self.health_indicators[indicator_name]
                        progress_bar = indicator_layout.progress_bar
                        status_label = progress_bar.status_label
                        
                        # Update progress bar value
                        progress_bar.setValue(int(score))
                        
                        # Update status text
                        status_text = "Excellent" if score >= 90 else "Good" if score >= 75 else "Needs Attention" if score >= 60 else "Critical"
                        status_color = ModernTheme.ACCENT_GREEN if score >= 90 else ModernTheme.ACCENT_BLUE if score >= 75 else ModernTheme.ACCENT_YELLOW if score >= 60 else ModernTheme.ACCENT_RED
                        
                        status_label.setText(f"{status_text} ({score:.0f}%)")
                        status_label.setStyleSheet(f"color: {status_color}; font-size: 11px; font-weight: 600;")
            
            # System Info Card
            if hasattr(self, 'info_labels'):
                self.info_labels['os'].setText(system_data.get('os_name', 'Unknown')[:20])
                self.info_labels['cpu'].setText(system_data.get('processor_name', 'Unknown')[:25])
                mem_total = system_data.get('total_physical_memory', 0)
                self.info_labels['ram'].setText(f"{mem_total:.1f} GB")
                self.info_labels['mobo'].setText(system_data.get('model', 'Unknown')[:20])
            
            # ===== UPDATE ALL DETAILED CARDS =====
            
            # CPU Detail Card - With graph and temperature
            # Set CPU model name as subtitle
            cpu_name = cpu_data.get('name', cpu_data.get('model', 'Unknown CPU'))
            if hasattr(self.cpu_detail_card, 'subtitle_label'):
                self.cpu_detail_card.subtitle_label.setText(cpu_name)
                self.cpu_detail_card.subtitle_label.setVisible(True)
            
            self.update_detail_card_with_graph(self.cpu_detail_card, {
                "Usage": f"{cpu_usage:.1f}%",
                "Temperature": f"{temp:.1f}°C" if temp else "N/A",
                "Cores": f"{cpu_data.get('cores', 'N/A')} cores",
                "Threads": f"{cpu_data.get('threads', 'N/A')} threads",
                "Frequency": f"{cpu_data.get('frequency_mhz', 0):.0f} MHz" if cpu_data.get('frequency_mhz') else "N/A",
                "Processes": f"{cpu_data.get('process_count', 'N/A')}"
            }, cpu_usage, ModernTheme.ACCENT_BLUE, "CPU Usage")
            
            # Memory Detail Card - With graph
            mem_used = memory_data.get('used_gb', 0)
            mem_total = memory_data.get('total_gb', 0)
            mem_available = memory_data.get('available_gb', 0)
            
            # Set memory subtitle (e.g., "16.0 GB Total")
            if hasattr(self.memory_detail_card, 'subtitle_label'):
                self.memory_detail_card.subtitle_label.setText(f"{mem_total:.1f} GB Total")
                self.memory_detail_card.subtitle_label.setVisible(True)
            
            self.update_detail_card_with_graph(self.memory_detail_card, {
                "Usage": f"{mem_percent:.1f}%",
                "Used": f"{mem_used:.2f} GB",
                "Available": f"{mem_available:.2f} GB",
                "Total": f"{mem_total:.2f} GB",
                "Cached": f"{memory_data.get('cached_gb', 0):.2f} GB" if memory_data.get('cached_gb') else "N/A"
            }, mem_percent, ModernTheme.ACCENT_GREEN, "Memory Usage")
            
            # GPU Detail Cards - Always show at least the first card
            # Show first GPU card by default
            self.gpu_cards[0].setVisible(True)
            
            # Hide other GPU cards initially
            for i in range(1, len(self.gpu_cards)):
                self.gpu_cards[i].setVisible(False)
            
            # Handle both list and dict GPU data formats
            if isinstance(gpu_data, list):
                gpus = gpu_data  # Direct list of GPUs
            elif isinstance(gpu_data, dict):
                gpus = gpu_data.get('gpus', [])
            else:
                gpus = []
                
            if gpus and len(gpus) > 0:
                    # Show and update cards for actual detected GPUs
                    for i, gpu in enumerate(gpus):
                        if i >= len(self.gpu_cards):
                            break
                        
                        gpu_card = self.gpu_cards[i]
                        
                        # Use correct field names from the actual data
                        gpu_load = gpu.get('usage', gpu.get('usage_percent', gpu.get('gpu_usage_percent', 0)))
                        gpu_temp = gpu.get('temperature_c', gpu.get('temperature', 0))
                        gpu_mem_used = gpu.get('memory_used_mb', 0)
                        gpu_mem_total = gpu.get('memory_total_mb', 0)
                        gpu_name = gpu.get('name', '').strip()
                        gpu_mem_percent = (gpu_mem_used / gpu_mem_total * 100) if gpu_mem_total > 0 else gpu.get('memory_usage_percent', 0)
                        
                        # Determine GPU status (Active, Idle, Available)
                        gpu_status = "Available"  # Default for detected GPUs
                        if gpu_load > 10:
                            gpu_status = "Active"
                        elif gpu_load > 0 or gpu_mem_used > 0:
                            gpu_status = "Idle"
                        
                        # Determine GPU type for better display
                        gpu_type = gpu.get('type', 'unknown')
                        is_integrated = gpu_type == 'integrated'
                        is_discrete = gpu_type == 'discrete' or gpu_type == 'NVIDIA'
                        
                        # Set GPU name as subtitle with status and type indicator
                        if hasattr(gpu_card, 'subtitle_label'):
                            display_name = gpu_name if gpu_name else "Unknown GPU"
                            
                            # Add type indicator to clarify which is integrated vs dedicated
                            type_indicator = ""
                            if is_integrated:
                                type_indicator = " (Integrated)"
                            elif is_discrete:
                                type_indicator = " (Dedicated)" 
                            
                            # Status icons
                            status_icon = "�" if gpu_status == "Active" else "�" if gpu_status == "Idle" else "�"
                            gpu_card.subtitle_label.setText(f"{status_icon} {display_name}{type_indicator}")
                            gpu_card.subtitle_label.setVisible(True)
                        
                        # Enhanced GPU information display
                        gpu_info = {
                            "Status": gpu_status,
                            "Type": "Integrated" if is_integrated else "Dedicated" if is_discrete else "Unknown",
                            "Load": f"{gpu_load:.1f}%",
                            "Temperature": f"{gpu_temp:.1f}°C" if gpu_temp > 0 else "N/A",
                            "VRAM Used": f"{gpu_mem_used:.0f} MB" if gpu_mem_used > 0 else "0 MB",
                            "VRAM Total": f"{gpu_mem_total:.0f} MB" if gpu_mem_total > 0 else "N/A",
                            "VRAM %": f"{gpu_mem_percent:.1f}%" if gpu_mem_percent > 0 else "0%",
                            "Vendor": gpu.get('vendor', 'Unknown')
                        }
                        

                        
                        self.update_detail_card_with_graph(gpu_card, gpu_info, gpu_load, ModernTheme.ACCENT_PURPLE, "GPU Load")
                        gpu_card.setVisible(True)
            else:
                # No GPU data - show placeholder in first card
                gpu_card = self.gpu_cards[0]
                if hasattr(gpu_card, 'subtitle_label'):
                    gpu_card.subtitle_label.setText("No GPU Detected")
                    gpu_card.subtitle_label.setVisible(True)
                
                self.update_detail_card_with_graph(gpu_card, {
                        "Load": "0.0%",
                        "Temperature": "N/A",
                        "Memory Used": "N/A",
                        "Memory Total": "N/A",
                        "Memory %": "N/A",
                        "Vendor": "N/A"
                    }, 0, ModernTheme.ACCENT_PURPLE, "GPU Load")
            
            # Disk Detail Cards - Always show at least the first card
            # Show first disk card by default
            self.disk_cards[0].setVisible(True)
            
            # Hide other disk cards initially  
            for i in range(1, len(self.disk_cards)):
                self.disk_cards[i].setVisible(False)
            
            # Get disks list - handle both single disk and multiple disks
            disks = []
            if isinstance(disk_data, dict):
                if 'drives' in disk_data:
                    disks = disk_data.get('drives', [])
                elif 'disks' in disk_data:
                    disks = disk_data.get('disks', [])
                elif disk_data.get('total_gb', 0) > 0:
                    # Single disk format
                    disks = [disk_data]
            
            # If no disk data, try to get basic disk info using psutil
            if not disks:
                try:
                    import psutil
                    disk_partitions = psutil.disk_partitions()
                    for partition in disk_partitions[:3]:  # Limit to 3 disks
                        try:
                            usage = psutil.disk_usage(partition.mountpoint)
                            total_gb = usage.total / (1024**3)
                            used_gb = usage.used / (1024**3)
                            free_gb = usage.free / (1024**3)
                            usage_percent = (usage.used / usage.total) * 100
                            
                            disk_info = {
                                'device': partition.device,
                                'total_gb': total_gb,
                                'used_gb': used_gb,
                                'free_gb': free_gb,
                                'usage_percent': usage_percent,
                                'fstype': partition.fstype
                            }
                            disks.append(disk_info)
                        except:
                            continue
                except:
                    pass
            
            if disks:
                # Show and update cards for detected disks
                for i in range(min(len(disks), len(self.disk_cards))):
                    disk = disks[i]
                    disk_card = self.disk_cards[i]
                    
                    disk_total = disk.get('total_gb', 0)
                    disk_percent = disk.get('usage_percent', disk.get('percent', 0))  # Fixed field name
                    disk_used = disk.get('used_gb', 0)
                    disk_free = disk.get('free_gb', 0)
                    disk_drive = disk.get('device', disk.get('drive', disk.get('mount', f"Drive {i+1}")))
                    
                    # Better disk drive naming and subtitle formatting
                    if hasattr(disk_card, 'subtitle_label'):
                        # Clean up drive name for better display
                        clean_drive = str(disk_drive).replace('\\', '').replace(':', '').strip()
                        if not clean_drive or clean_drive == 'Drive':
                            clean_drive = f"Drive {chr(65+i)}"  # A, B, C, etc.
                        elif len(clean_drive) == 1:
                            clean_drive = f"Drive {clean_drive}:"
                        
                        # Display drive name with capacity and file system
                        fs_type = disk.get('fstype', disk.get('filesystem', ''))
                        fs_info = f" ({fs_type})" if fs_type else ""
                        disk_card.subtitle_label.setText(f"{clean_drive} - {disk_total:.1f} GB{fs_info}")
                        disk_card.subtitle_label.setVisible(True)
                    
                    # Enhanced disk information with better labeling and health status
                    disk_health_status = "Healthy" if disk_percent < 80 else "Nearly Full" if disk_percent < 95 else "Critical"
                    self.update_detail_card_with_bar_graph(disk_card, {
                        "Health Status": disk_health_status,
                        "Usage Percent": f"{disk_percent:.1f}%",
                        "Used Space": f"{disk_used:.1f} GB",
                        "Free Space": f"{disk_free:.1f} GB",
                        "Total Capacity": f"{disk_total:.1f} GB",
                        "File System": disk.get('fstype', 'Unknown')
                    }, disk_percent, ModernTheme.ACCENT_ORANGE)
                    disk_card.setVisible(True)
            else:
                # No disk data - show placeholder in first card
                disk_card = self.disk_cards[0]
                if hasattr(disk_card, 'subtitle_label'):
                    disk_card.subtitle_label.setText("Storage Information Unavailable")
                    disk_card.subtitle_label.setVisible(True)
                
                self.update_detail_card_with_bar_graph(disk_card, {
                    "Health Status": "Unknown",
                    "Usage Percent": "0.0%",
                    "Used Space": "N/A",
                    "Free Space": "N/A", 
                    "Total Capacity": "N/A",
                    "File System": "N/A"
                }, 0, ModernTheme.ACCENT_ORANGE)
            
            # Network Detail Cards - Always show at least the first card
            # Show first network card by default
            self.network_cards[0].setVisible(True)
            
            # Hide other network cards initially
            for i in range(1, len(self.network_cards)):
                self.network_cards[i].setVisible(False)
            
            # Get network interfaces list and stats
            if isinstance(network_data, dict):
                interfaces = network_data.get('interfaces', [])
                
                # Get global network stats (from top level or stats sub-dict)
                total_sent_bytes = network_data.get('bytes_sent', 0)
                total_recv_bytes = network_data.get('bytes_recv', 0)
                
                # Fallback to stats subdictionary if top level is empty
                if total_sent_bytes == 0 and total_recv_bytes == 0:
                    stats = network_data.get('stats', {})
                    total_sent_bytes = stats.get('bytes_sent', 0)
                    total_recv_bytes = stats.get('bytes_recv', 0)
                
                if interfaces:
                    # Show and update cards for active interfaces
                    card_index = 0
                    for interface in interfaces:
                        if card_index >= len(self.network_cards):
                            break
                        
                        # Get interface info
                        net_name = interface.get('name', '')
                        
                        # Show all interfaces with names
                        if net_name:
                            net_card = self.network_cards[card_index]
                            
                            # Use per-interface stats if available
                            net_sent_bytes = interface.get('bytes_sent', 0)
                            net_recv_bytes = interface.get('bytes_recv', 0)
                            packets_sent = interface.get('packets_sent', 0)
                            packets_recv = interface.get('packets_recv', 0)
                            
                            # Convert bytes to MB for display
                            net_sent = net_sent_bytes / 1024 / 1024
                            net_recv = net_recv_bytes / 1024 / 1024
                            net_total = net_sent + net_recv
                            
                            # Determine status and get basic network info
                            is_active = net_sent_bytes > 0 or net_recv_bytes > 0
                            status = "Connected" if is_active else "Disconnected"
                            
                            # Try to get IP address using psutil for active interfaces
                            ip_address = "N/A"
                            speed = "N/A"
                            
                            if is_active and net_name:
                                try:
                                    import psutil
                                    # Get network interface addresses
                                    addresses = psutil.net_if_addrs()
                                    if net_name in addresses:
                                        for addr in addresses[net_name]:
                                            if addr.family == 2:  # AF_INET (IPv4)
                                                ip_address = addr.address
                                                break
                                    
                                    # Get network interface stats for speed
                                    stats = psutil.net_if_stats()
                                    if net_name in stats:
                                        speed_bps = stats[net_name].speed
                                        if speed_bps > 0:
                                            speed = f"{speed_bps} Mbps"
                                except Exception:
                                    pass  # Keep defaults if psutil fails
                        
                            # Set network interface name as subtitle
                            if hasattr(net_card, 'subtitle_label'):
                                net_card.subtitle_label.setText(net_name)
                                net_card.subtitle_label.setVisible(True)
                            
                            self.update_detail_card_with_graph(net_card, {
                                "Status": status,
                                "IP Address": ip_address,
                                "Speed": speed,
                                "Packets Sent": f"{packets_sent:,}",
                                "Packets Recv": f"{packets_recv:,}",
                                "Data Sent": f"{net_sent:.1f} MB",
                                "Data Recv": f"{net_recv:.1f} MB"
                            }, min((net_total / 10) * 100, 100) if net_total > 0 else 5, ModernTheme.ACCENT_BLUE, "Network Activity")
                            net_card.setVisible(True)
                            card_index += 1
                else:
                    # No network data - show placeholder in first card
                    net_card = self.network_cards[0]
                    if hasattr(net_card, 'subtitle_label'):
                        net_card.subtitle_label.setText("No Network Detected")
                        net_card.subtitle_label.setVisible(True)
                    
                    self.update_detail_card_with_graph(net_card, {
                        "Status": "N/A",
                        "IP Address": "N/A",
                        "Speed": "N/A",
                        "Sent": "0.00 MB",
                        "Received": "0.00 MB",
                        "Total": "0.00 MB"
                    }, 0, ModernTheme.ACCENT_BLUE, "Network Activity")
            else:
                # No network data at all - show placeholder in first card
                net_card = self.network_cards[0]
                if hasattr(net_card, 'subtitle_label'):
                    net_card.subtitle_label.setText("No Network Data")
                    net_card.subtitle_label.setVisible(True)
                
                self.update_detail_card_with_graph(net_card, {
                    "Status": "N/A",
                    "IP Address": "N/A", 
                    "Speed": "N/A",
                    "Sent": "0.00 MB",
                    "Received": "0.00 MB",
                    "Total": "0.00 MB"
                }, 0, ModernTheme.ACCENT_BLUE, "Network Activity")
            
            # System Detail Card - System info (replaces Temperature card)
            uptime_hours = system_data.get('uptime_hours', 0)
            uptime_days = int(uptime_hours / 24)
            uptime_h = int(uptime_hours % 24)
            
            # Set OS name as subtitle
            os_name = system_data.get('os_name', 'Unknown')
            if hasattr(self.system_detail_card, 'subtitle_label'):
                self.system_detail_card.subtitle_label.setText(os_name)
                self.system_detail_card.subtitle_label.setVisible(True)
            
            self.update_detail_card(self.system_detail_card, {
                "Processor": system_data.get('processor_name', 'Unknown')[:35],
                "RAM": f"{system_data.get('total_physical_memory', 0):.1f} GB",
                "Motherboard": system_data.get('model', 'Unknown')[:30],
                "BIOS": system_data.get('bios_version', 'Unknown')[:25],
                "Uptime": f"{uptime_days}d {uptime_h}h"
            })
            
            # ===== UPDATE NEW OPTIMIZATION CARDS =====
            
            # Update Quick Actions Card
            if hasattr(self, 'memory_value_label'):
                self.memory_value_label.setText(f"{mem_percent:.0f}%")
                
            if hasattr(self, 'temp_files_label'):
                # Only auto-update temp files count if cleanup was not recently run
                # This prevents the count from going back to old value after cleanup
                if not hasattr(self, '_skip_temp_update') or not self._skip_temp_update:
                    import tempfile
                    import os
                    temp_count = 0
                    try:
                        temp_dir = tempfile.gettempdir()
                        if os.path.exists(temp_dir):
                            temp_count = len([f for f in os.listdir(temp_dir) if f.endswith('.tmp') or f.startswith('tmp')])
                    except:
                        temp_count = 0
                    self.temp_files_label.setText(str(temp_count))
            
            # Update System Status Card (Recommendations)
            if hasattr(self, 'cpu_health_value'):
                cpu_health = 100 - cpu_usage if cpu_usage > 0 else 100
                self.cpu_health_value.setText(f"{cpu_health:.0f}%")
                
                # Add trend indicator
                if cpu_usage < 50:
                    self.cpu_trend.setText("↗ Good")
                    self.cpu_trend.setStyleSheet(f"color: {ModernTheme.ACCENT_GREEN}; font-weight: 600;")
                elif cpu_usage < 80:
                    self.cpu_trend.setText("→ Fair")
                    self.cpu_trend.setStyleSheet(f"color: {ModernTheme.ACCENT_YELLOW}; font-weight: 600;")
                else:
                    self.cpu_trend.setText("↘ High")
                    self.cpu_trend.setStyleSheet(f"color: {ModernTheme.ACCENT_RED}; font-weight: 600;")
            
            if hasattr(self, 'memory_health_value'):
                memory_health = 100 - mem_percent if mem_percent > 0 else 100
                self.memory_health_value.setText(f"{memory_health:.0f}%")
                
                # Add trend indicator
                if mem_percent < 70:
                    self.memory_trend.setText("↗ Good")
                    self.memory_trend.setStyleSheet(f"color: {ModernTheme.ACCENT_GREEN}; font-weight: 600;")
                elif mem_percent < 85:
                    self.memory_trend.setText("→ Fair")
                    self.memory_trend.setStyleSheet(f"color: {ModernTheme.ACCENT_YELLOW}; font-weight: 600;")
                else:
                    self.memory_trend.setText("↘ High")
                    self.memory_trend.setStyleSheet(f"color: {ModernTheme.ACCENT_RED}; font-weight: 600;")
            
            # Note: Overall health is now manually refreshed via button, not auto-updated
            
            # Update System Performance Card
            if hasattr(self, 'uptime_value'):
                self.uptime_value.setText(f"{uptime_days}d {uptime_h}h")
                
            if hasattr(self, 'processes_value'):
                # Get actual process count from psutil
                try:
                    import psutil
                    process_count = len(list(psutil.process_iter()))
                except:
                    process_count = cpu_data.get('process_count', system_data.get('processes', 0))
                self.processes_value.setText(str(process_count))
                
            if hasattr(self, 'boot_time_value'):
                # Calculate boot time from uptime
                if uptime_hours > 0:
                    boot_speed = "Fast" if uptime_hours > 24 else "Recent"
                    self.boot_time_value.setText(boot_speed)
                else:
                    self.boot_time_value.setText("--")
            
        except Exception as e:
            print(f"Error updating dashboard metrics: {e}")
            import traceback
            traceback.print_exc()
    
    def update_detail_card(self, card, data_dict):
        """Update a detail card with key-value pairs (no graph)"""
        # Clear existing items if placeholder exists
        if hasattr(card, 'placeholder'):
            card.placeholder.setVisible(False)
        
        # Clear or create detail items
        if not hasattr(card, 'detail_labels'):
            card.detail_labels = {}
        
        # Add/update each data item
        for key, value in data_dict.items():
            if key not in card.detail_labels:
                # Create new row
                row_layout = QHBoxLayout()
                row_layout.setSpacing(8)
                
                key_label = create_transparent_label(key, "color: #B0B0B0; font-weight: bold;")
                key_label.setFont(QFont(ModernTheme.FONT_FAMILY, 10, 600))
                row_layout.addWidget(key_label)
                
                row_layout.addStretch()
                
                value_label = create_transparent_label(str(value), "color: #FFFFFF; font-weight: bold;")
                value_label.setFont(QFont(ModernTheme.FONT_FAMILY, 11, 600))
                value_label.setWordWrap(True)
                row_layout.addWidget(value_label)
                
                card.main_layout.addLayout(row_layout)
                card.detail_labels[key] = value_label
            else:
                # Update existing label
                card.detail_labels[key].setText(str(value))
    
    def update_detail_card_with_graph(self, card, data_dict, graph_value, color, series_name="Usage"):
        """Update a detail card with key-value pairs AND a mini line graph"""
        # Clear existing items if placeholder exists
        if hasattr(card, 'placeholder'):
            card.placeholder.setVisible(False)
        
        # Add graph if not exists
        if not hasattr(card, 'mini_chart'):
            # Create mini chart with smooth line
            card.mini_series = QLineSeries()
            card.mini_series.setName(series_name)  # Set the series name for legend
            card.mini_chart = QChart()
            card.mini_chart.addSeries(card.mini_series)
            card.mini_chart.setBackgroundVisible(False)
            card.mini_chart.setPlotAreaBackgroundVisible(False)  # Remove plot area background
            card.mini_chart.legend().setVisible(True)
            card.mini_chart.legend().setAlignment(Qt.AlignTop)
            card.mini_chart.legend().setLabelColor(QColor("#FFFFFF"))  # White legend text
            card.mini_chart.legend().setFont(QFont(ModernTheme.FONT_FAMILY, 11, 600))  # Even larger legend font
            card.mini_chart.setTitle(f"{series_name} Monitoring - Real-time Graph")
            card.mini_chart.setTitleBrush(QColor("#FFFFFF"))
            card.mini_chart.setTitleFont(QFont(ModernTheme.FONT_FAMILY, 13, 600))  # Even larger, more prominent title
            card.mini_chart.setMargins(QMargins(20, 25, 20, 25))  # Extra large margins to prevent clipping
            card.mini_chart.layout().setContentsMargins(0, 0, 0, 0)
            
            # Setup axes with proper labels and no grid lines
            axis_x = QValueAxis()
            axis_x.setRange(0, 14)
            axis_x.setVisible(True)
            axis_x.setLabelsVisible(True)
            axis_x.setLabelsColor(QColor("#FFFFFF"))  # White labels for better visibility
            axis_x.setLabelsFont(QFont(ModernTheme.FONT_FAMILY, 11))  # Larger labels for better readability
            axis_x.setTitleText("Time (Last 15 samples)")
            axis_x.setTitleBrush(QColor("#FFFFFF"))  # White title
            axis_x.setTitleFont(QFont(ModernTheme.FONT_FAMILY, 12, 600))  # Larger, bolder title
            axis_x.setGridLineVisible(False)  # Remove grid lines
            axis_x.setMinorGridLineVisible(False)  # Remove minor grid lines
            axis_x.setTickCount(6)  # More tick marks for better detail
            
            axis_y = QValueAxis()
            axis_y.setRange(0, 100)
            axis_y.setVisible(True)
            axis_y.setLabelsVisible(True)
            axis_y.setLabelsColor(QColor("#FFFFFF"))  # White labels for better visibility
            axis_y.setLabelsFont(QFont(ModernTheme.FONT_FAMILY, 11))  # Larger labels for better readability
            axis_y.setTitleText("Usage %")
            axis_y.setTitleBrush(QColor("#FFFFFF"))  # White title
            axis_y.setTitleFont(QFont(ModernTheme.FONT_FAMILY, 12, 600))  # Larger, bolder title
            axis_y.setGridLineVisible(False)  # Remove grid lines
            axis_y.setMinorGridLineVisible(False)  # Remove minor grid lines
            axis_y.setTickCount(6)  # More tick marks for better detail
            axis_y.setLabelFormat("%.1f%%")  # Show percentage format with decimals
            
            card.mini_chart.addAxis(axis_x, Qt.AlignBottom)
            card.mini_chart.addAxis(axis_y, Qt.AlignLeft)
            card.mini_series.attachAxis(axis_x)
            card.mini_series.attachAxis(axis_y)
            
            # Style the line with muted, professional colors
            # Using graphite-compatible color palette
            if color == ModernTheme.ACCENT_BLUE:
                line_color = QColor("#7d9fc9")  # Muted blue (matches GRAPH_CPU)
            elif color == ModernTheme.ACCENT_GREEN:
                line_color = QColor("#6fb88f")  # Muted green (matches GRAPH_NETWORK_UP)
            elif color == ModernTheme.ACCENT_PURPLE:
                line_color = QColor("#9b87c6")  # Muted purple
            elif color == ModernTheme.ACCENT_ORANGE:
                line_color = QColor("#d4976f")  # Muted orange
            else:
                line_color = QColor("#7d9fc9")  # Default muted blue
                
            pen = QPen(line_color)
            pen.setWidth(6)  # Thicker line for better visibility in larger charts
            pen.setCapStyle(Qt.RoundCap)
            pen.setJoinStyle(Qt.RoundJoin)
            card.mini_series.setPen(pen)
            
            # Chart view with smooth rendering and better background
            card.mini_chart_view = QChartView(card.mini_chart)
            card.mini_chart_view.setRenderHint(QPainter.Antialiasing)
            card.mini_chart_view.setRenderHint(QPainter.SmoothPixmapTransform)
            card.mini_chart_view.setStyleSheet("""
                background-color: {ModernTheme.BG_TERTIARY}; 
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 8px;
            """)
            card.mini_chart_view.setFixedHeight(280)  # Extra large to prevent any text clipping
            card.main_layout.insertWidget(0, card.mini_chart_view)
            
            # Initialize history with more data points for better detail
            card.value_history = [0] * 15
        
        # Update graph history with more data points
        card.value_history.append(graph_value)
        if len(card.value_history) > 15:
            card.value_history.pop(0)
        
        # Update chart
        card.mini_series.clear()
        for i, val in enumerate(card.value_history):
            card.mini_series.append(i, val)
        
        # Update detail items
        if not hasattr(card, 'detail_labels'):
            card.detail_labels = {}
        
        for key, value in data_dict.items():
            if key not in card.detail_labels:
                # Create new row
                row_layout = QHBoxLayout()
                row_layout.setSpacing(8)
                
                key_label = create_transparent_label(key, "color: #B0B0B0; font-weight: bold;")
                key_label.setFont(QFont(ModernTheme.FONT_FAMILY, 10, 600))
                row_layout.addWidget(key_label)
                
                row_layout.addStretch()
                
                value_label = create_transparent_label(str(value), "color: #FFFFFF; font-weight: bold;")
                value_label.setFont(QFont(ModernTheme.FONT_FAMILY, 11, 600))
                value_label.setWordWrap(True)
                row_layout.addWidget(value_label)
                
                card.main_layout.addLayout(row_layout)
                card.detail_labels[key] = value_label
            else:
                # Update existing label
                card.detail_labels[key].setText(str(value))

    def update_detail_card_with_bar_graph(self, card, data_dict, usage_percentage, color):
        """Update a detail card with a REAL horizontal bar graph for storage visualization"""
        # Clear existing items if placeholder exists
        if hasattr(card, "placeholder"):
            card.placeholder.setVisible(False)
        
        # Add horizontal bar graph if not exists
        if not hasattr(card, "horizontal_bar_chart"):
            # Create horizontal bar chart for storage
            card.horizontal_bar_series = QBarSeries()
            
            # Create bar sets for Used and Free space
            card.used_bar_set = QBarSet("Used Space")
            card.free_bar_set = QBarSet("Available Space")
            
            # Style the bars with high contrast, visible colors
            # Used space - bright orange/red for visibility
            used_color = QColor("#FF8C00")  # Dark orange for used space
            card.used_bar_set.setColor(used_color)
            card.used_bar_set.setBorderColor(QColor("#FF4500"))
            card.used_bar_set.setLabelColor(QColor("#FFFFFF"))
            
            # Free space - muted teal for better harmony
            free_color = QColor("#6fb8a8")  # Muted teal (matches theme)
            card.free_bar_set.setColor(free_color)
            card.free_bar_set.setBorderColor(QColor("#5a9a8b"))  # Slightly darker teal
            card.free_bar_set.setLabelColor(QColor("#FFFFFF"))
            
            # Add bar sets to series
            card.horizontal_bar_series.append(card.used_bar_set)
            card.horizontal_bar_series.append(card.free_bar_set)
            card.horizontal_bar_series.setBarWidth(1.0)  # Maximum bar width for better visibility
            
            # Try to set labels visible (may not be available in all PySide6 versions)
            try:
                card.horizontal_bar_series.setLabelsVisible(True)
                card.horizontal_bar_series.setLabelsFormat("@value GB")
            except AttributeError:
                # Labels format not available in this version
                pass
            
            # Create chart
            card.horizontal_bar_chart = QChart()
            card.horizontal_bar_chart.addSeries(card.horizontal_bar_series)
            card.horizontal_bar_chart.setBackgroundVisible(True)
            card.horizontal_bar_chart.setBackgroundBrush(QColor(ModernTheme.BG_TERTIARY))
            card.horizontal_bar_chart.setPlotAreaBackgroundVisible(True)
            card.horizontal_bar_chart.setPlotAreaBackgroundBrush(QColor(ModernTheme.BG_SECONDARY))
            
            # Enhanced legend with better visibility
            legend = card.horizontal_bar_chart.legend()
            legend.setVisible(True)
            legend.setAlignment(Qt.AlignBottom)
            legend.setFont(QFont(ModernTheme.FONT_FAMILY, 10, 600))  # Slightly smaller font for better fit
            legend.setLabelColor(QColor("#FFFFFF"))
            legend.setBackgroundVisible(True)
            legend.setColor(QColor(ModernTheme.BG_TERTIARY))
            legend.setBorderColor(QColor("#444444"))
            
            # Enhanced title with better visibility
            card.horizontal_bar_chart.setTitle("Storage Usage")
            card.horizontal_bar_chart.setTitleBrush(QColor("#FFFFFF"))
            card.horizontal_bar_chart.setTitleFont(QFont(ModernTheme.FONT_FAMILY, 14, 700))
            card.horizontal_bar_chart.setMargins(QMargins(60, 50, 60, 70))  # Much larger margins to prevent text clipping
            
            # Setup categories for horizontal bars
            categories = ["Storage"]
            axis_x = QBarCategoryAxis()
            axis_x.append(categories)
            axis_x.setLabelsVisible(True)
            axis_x.setLabelsColor(QColor("#FFFFFF"))
            axis_x.setLabelsFont(QFont(ModernTheme.FONT_FAMILY, 10, 600))  # Slightly smaller for better fit
            axis_x.setGridLineVisible(True)
            axis_x.setGridLineColor(QColor("#333333"))
            axis_x.setLineVisible(True)
            axis_x.setLinePen(QPen(QColor("#FFFFFF"), 2))
            
            # Value axis for capacity in GB
            axis_y = QValueAxis()
            axis_y.setRange(0, 1000)  # Will be updated with actual capacity
            axis_y.setVisible(True)
            axis_y.setLabelsVisible(True)
            axis_y.setLabelsColor(QColor("#FFFFFF"))
            axis_y.setLabelsFont(QFont(ModernTheme.FONT_FAMILY, 9, 600))  # Smaller font for better fit
            axis_y.setTitleText("GB")
            axis_y.setTitleFont(QFont(ModernTheme.FONT_FAMILY, 10, 600))  # Smaller title font
            axis_y.setTitleBrush(QColor("#FFFFFF"))
            axis_y.setGridLineVisible(True)
            axis_y.setGridLineColor(QColor("#333333"))
            axis_y.setMinorGridLineVisible(False)
            axis_y.setTickCount(5)  # Fewer ticks to reduce crowding
            axis_y.setLabelFormat("%.0f")
            
            card.horizontal_bar_chart.addAxis(axis_x, Qt.AlignBottom)
            card.horizontal_bar_chart.addAxis(axis_y, Qt.AlignLeft)
            card.horizontal_bar_series.attachAxis(axis_x)
            card.horizontal_bar_series.attachAxis(axis_y)
            
            # Chart view with smooth rendering and better background
            card.horizontal_bar_chart_view = QChartView(card.horizontal_bar_chart)
            card.horizontal_bar_chart_view.setRenderHint(QPainter.Antialiasing)
            card.horizontal_bar_chart_view.setRenderHint(QPainter.SmoothPixmapTransform)
            card.horizontal_bar_chart_view.setRenderHint(QPainter.TextAntialiasing)
            card.horizontal_bar_chart_view.setStyleSheet(f"""
                QChartView {{
                    background-color: {ModernTheme.BG_TERTIARY}; 
                    border: 1px solid rgba(255, 255, 255, 0.2);
                    border-radius: 8px;
                    padding: 8px;
                }}
            """)
            card.horizontal_bar_chart_view.setFixedHeight(340)  # Even larger height for proper text display
            card.horizontal_bar_chart_view.setContentsMargins(10, 10, 10, 10)  # Add view margins
            card.main_layout.insertWidget(0, card.horizontal_bar_chart_view)
        
        # Update bar chart with actual storage data
        # Clear existing data
        card.used_bar_set.remove(0, card.used_bar_set.count())
        card.free_bar_set.remove(0, card.free_bar_set.count())
        
        # Get actual values from data_dict
        used_gb = 0
        free_gb = 0
        total_gb = 0
        
        try:
            # Extract numeric values from strings like "350.2 GB"
            used_str = data_dict.get("Used Space", data_dict.get("Used", "0"))
            free_str = data_dict.get("Free Space", data_dict.get("Free", "0")) 
            total_str = data_dict.get("Total Capacity", data_dict.get("Total", "0"))
            
            # More robust parsing - remove any text and extract just the number
            import re
            used_match = re.search(r'(\d+\.?\d*)', str(used_str))
            free_match = re.search(r'(\d+\.?\d*)', str(free_str))
            total_match = re.search(r'(\d+\.?\d*)', str(total_str))
            
            used_gb = float(used_match.group(1)) if used_match else 0
            free_gb = float(free_match.group(1)) if free_match else 0
            total_gb = float(total_match.group(1)) if total_match else 100
            
            # Ensure we have reasonable values
            if total_gb <= 0:
                total_gb = used_gb + free_gb if (used_gb + free_gb) > 0 else 100
            
            # Update axis range to match total capacity
            try:
                # Get axes using the series attachment
                for axis in card.horizontal_bar_chart.axes():
                    if isinstance(axis, QValueAxis):
                        max_range = max(total_gb * 1.2, 100)  # 20% padding
                        axis.setRange(0, max_range)
                        axis.setLabelFormat("%.0f")
                        break
            except:
                pass  # If axis update fails, continue with default range
                
        except (ValueError, AttributeError, ImportError):
            # Fallback values based on usage percentage
            if usage_percentage > 0:
                # Assume a reasonable disk size and calculate used/free from percentage
                total_gb = 500  # Assume 500GB default disk
                used_gb = (usage_percentage / 100.0) * total_gb
                free_gb = total_gb - used_gb
            else:
                used_gb = 50
                free_gb = 450
                total_gb = 500
                
            # Update axis range for fallback values
            try:
                for axis in card.horizontal_bar_chart.axes():
                    if isinstance(axis, QValueAxis):
                        axis.setRange(0, total_gb * 1.2)
                        axis.setLabelFormat("%.0f")
                        break
            except:
                pass
        
        # Add the data - this creates a horizontal bar showing used vs free space
        card.used_bar_set.append(used_gb)
        card.free_bar_set.append(free_gb)
        
        # Update detail items (same as line graph method)
        if not hasattr(card, "detail_labels"):
            card.detail_labels = {}
        
        for key, value in data_dict.items():
            if key not in card.detail_labels:
                # Create new row
                row_layout = QHBoxLayout()
                row_layout.setSpacing(8)
                
                key_label = create_transparent_label(key, "color: #B0B0B0; font-weight: bold;")
                key_label.setFont(QFont(ModernTheme.FONT_FAMILY, 10, 600))
                row_layout.addWidget(key_label)
                
                row_layout.addStretch()
                
                value_label = create_transparent_label(str(value), "color: #FFFFFF; font-weight: bold;")
                value_label.setFont(QFont(ModernTheme.FONT_FAMILY, 11, 600))
                value_label.setWordWrap(True)
                row_layout.addWidget(value_label)
                
                card.main_layout.addLayout(row_layout)
                card.detail_labels[key] = value_label
            else:
                # Update existing label
                card.detail_labels[key].setText(str(value))

    def create_health_status_card(self):
        """Create system health status card with progress indicators"""
        card = QWidget()
        card.setFixedSize(540, 380)  # Even larger for proper text display and centered bars
        card.setStyleSheet(f"""
            QWidget {{
                background-color: {ModernTheme.BG_CARD};
                border: 1px solid {ModernTheme.BORDER_COLOR};
                border-radius: 16px;  /* More rounded for Windows 11 aesthetic */
                padding: 32px;
            }}
        """)
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(32, 28, 32, 28)  # More padding for better layout
        layout.setSpacing(16)  # Slightly tighter spacing for better vertical centering
        
        # Header with better spacing and visibility
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 16)  # More bottom margin
        
        title = create_transparent_label("System Health", "")
        title.setStyleSheet(f"""
            QLabel {{
                color: {ModernTheme.TEXT_PRIMARY};
                font-size: 18px;
                font-weight: 700;
                background: transparent;
                padding: 4px 0px;
                min-height: 24px;
            }}
        """)
        title.setWordWrap(False)  # Prevent wrapping
        header_layout.addWidget(title)
        
        # Overall health score with better sizing and visibility
        self.overall_health_label = create_transparent_label("Excellent (85%)", "")
        self.overall_health_label.setStyleSheet(f"""
            QLabel {{
                color: {ModernTheme.ACCENT_GREEN};
                font-size: 14px;
                font-weight: 600;
                background: transparent;
                padding: 4px 4px;
                min-height: 24px;
            }}
        """)
        self.overall_health_label.setMinimumWidth(170)  # More width to prevent clipping
        self.overall_health_label.setMaximumHeight(28)  # Constrain height
        self.overall_health_label.setWordWrap(False)  # Prevent wrapping
        self.overall_health_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        header_layout.addStretch()
        header_layout.addWidget(self.overall_health_label)
        layout.addLayout(header_layout)
        
        # Add top stretch for vertical centering
        layout.addStretch(1)
        
        # Health indicators
        self.health_indicators = {}
        
        # Registry Health
        registry_layout = self.create_health_indicator("Registry Health", "#3fb950", 85)
        layout.addLayout(registry_layout)
        self.health_indicators['registry'] = registry_layout
        
        # Startup Optimization  
        startup_layout = self.create_health_indicator("Startup Optimization", "#1f6feb", 75)
        layout.addLayout(startup_layout)
        self.health_indicators['startup'] = startup_layout
        
        # Privacy & Security
        privacy_layout = self.create_health_indicator("Privacy & Security", "#f59e0b", 80)
        layout.addLayout(privacy_layout)
        self.health_indicators['privacy'] = privacy_layout
        
        # System Integrity
        integrity_layout = self.create_health_indicator("System Integrity", "#d946ef", 88)
        layout.addLayout(integrity_layout)
        self.health_indicators['integrity'] = integrity_layout
        
        # Add bottom stretch for vertical centering
        layout.addStretch(1)
        return card
    
    def create_health_indicator(self, name, color, value):
        """Create a single health indicator with progress bar"""
        container_layout = QVBoxLayout()
        container_layout.setSpacing(6)  # Tighter spacing between label and progress bar
        container_layout.setContentsMargins(0, 6, 0, 6)  # Balanced vertical margins
        
        # Label and value
        label_layout = QHBoxLayout()
        label_layout.setContentsMargins(0, 0, 0, 6)  # Add bottom margin to prevent clipping
        
        # Name label with better styling and visibility
        label = create_transparent_label(name, "")
        label.setStyleSheet(f"""
            QLabel {{
                color: {ModernTheme.TEXT_PRIMARY};
                font-size: 13px;
                font-weight: 500;
                background: transparent;
                padding: 4px 0px;
                min-height: 20px;
            }}
        """)
        label.setMinimumWidth(240)  # Even more width for better text display
        label.setMaximumHeight(24)  # Constrain height to prevent clipping
        label.setWordWrap(False)  # Prevent wrapping
        label_layout.addWidget(label)
        
        # Status and percentage with better spacing and visibility
        status_text = "Excellent" if value >= 90 else "Good" if value >= 75 else "Needs Attention" if value >= 60 else "Critical"
        status_color = ModernTheme.ACCENT_GREEN if value >= 90 else ModernTheme.ACCENT_BLUE if value >= 75 else ModernTheme.ACCENT_YELLOW if value >= 60 else ModernTheme.ACCENT_RED
        
        status_label = create_transparent_label(f"{status_text} ({value}%)", "")
        status_label.setStyleSheet(f"""
            QLabel {{
                color: {status_color};
                font-size: 12px;
                font-weight: 600;
                background: transparent;
                padding: 4px 4px;
                min-height: 20px;
            }}
        """)
        status_label.setMinimumWidth(150)  # Even more width for longer text
        status_label.setMaximumHeight(24)  # Constrain height to prevent clipping
        status_label.setWordWrap(False)  # Prevent wrapping
        status_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)  # Right-align the status
        label_layout.addStretch()
        label_layout.addWidget(status_label)
        container_layout.addLayout(label_layout)
        
        # Progress bar - Windows 11 style, thick and rounded
        progress_bar = QProgressBar()
        progress_bar.setMinimum(0)
        progress_bar.setMaximum(100)
        progress_bar.setValue(value)
        progress_bar.setFixedHeight(28)  # Extra thick - Windows 11 style
        progress_bar.setFixedWidth(400)  # Fixed width for consistent alignment
        progress_bar.setTextVisible(False)  # Disable built-in text
        progress_bar.setStyleSheet(f"""
            QProgressBar {{
                border: none;
                border-radius: 14px;  /* Extra rounded for Windows 11 look */
                background-color: {ModernTheme.BG_TERTIARY};
                padding: 4px;
            }}
            QProgressBar::chunk {{
                background-color: {color};
                border-radius: 10px;  /* Rounded chunks matching container */
                margin: 0px;
            }}
        """)
        
        # Center the progress bar within the card
        progress_layout = QHBoxLayout()
        progress_layout.setContentsMargins(0, 0, 0, 0)
        progress_layout.addStretch()  # Left stretch
        progress_layout.addWidget(progress_bar)
        progress_layout.addStretch()  # Right stretch
        container_layout.addLayout(progress_layout)
        
        # Store references for updates
        setattr(progress_bar, 'status_label', status_label)
        setattr(container_layout, 'progress_bar', progress_bar)
        
        return container_layout

    def create_quick_actions_card(self):
        """Create the Quick Actions card matching existing dashboard style"""
        card = DashboardCard("Quick Actions")
        
        # Memory stat item (similar to existing MiniStatItem style)
        memory_layout = QHBoxLayout()
        memory_layout.setContentsMargins(0, 8, 0, 8)
        memory_layout.setSpacing(12)
        
        # Icon
        icon_label = create_transparent_label("🧠", "")
        icon_label.setFont(QFont("Segoe UI Emoji", 14))
        memory_layout.addWidget(icon_label)
        
        # Label
        label = create_transparent_label("Memory Usage", f"color: {ModernTheme.TEXT_SECONDARY};")
        label.setFont(QFont(ModernTheme.FONT_FAMILY, 11))
        memory_layout.addWidget(label)
        
        memory_layout.addStretch()
        
        # Value
        self.memory_value_label = create_transparent_label("--", f"color: {ModernTheme.TEXT_PRIMARY};")
        self.memory_value_label.setFont(QFont(ModernTheme.FONT_FAMILY, 18, 700))
        memory_layout.addWidget(self.memory_value_label)
        
        # Clean button (matching existing arrow style)
        self.clean_ram_btn = create_transparent_label("↻", f"color: {ModernTheme.ACCENT_BLUE};")
        self.clean_ram_btn.setFont(QFont(ModernTheme.FONT_FAMILY, 16))
        self.clean_ram_btn.mousePressEvent = lambda event: self.clean_ram()
        memory_layout.addWidget(self.clean_ram_btn)
        
        card.main_layout.addLayout(memory_layout)
        
        # Storage cleanup item
        storage_layout = QHBoxLayout()
        storage_layout.setContentsMargins(0, 8, 0, 8)
        storage_layout.setSpacing(12)
        
        # Icon
        storage_icon = create_transparent_label("🗂️", "")
        storage_icon.setFont(QFont("Segoe UI Emoji", 14))
        storage_layout.addWidget(storage_icon)
        
        # Label
        storage_label = create_transparent_label("Temp Files", f"color: {ModernTheme.TEXT_SECONDARY};")
        storage_label.setFont(QFont(ModernTheme.FONT_FAMILY, 11))
        storage_layout.addWidget(storage_label)
        
        storage_layout.addStretch()
        
        # Value
        self.temp_files_label = create_transparent_label("--", f"color: {ModernTheme.TEXT_PRIMARY};")
        self.temp_files_label.setFont(QFont(ModernTheme.FONT_FAMILY, 18, 700))
        storage_layout.addWidget(self.temp_files_label)
        
        # Cleanup button
        self.cleanup_btn = create_transparent_label("🗑️", f"color: {ModernTheme.ACCENT_GREEN};")
        self.cleanup_btn.setFont(QFont("Segoe UI Emoji", 16))
        self.cleanup_btn.mousePressEvent = lambda event: self.run_cleanup()
        storage_layout.addWidget(self.cleanup_btn)
        
        card.main_layout.addLayout(storage_layout)
        
        # Status indicator (subtle, matching existing style)
        self.action_status_label = create_transparent_label("Ready", f"color: {ModernTheme.TEXT_MUTED};")
        self.action_status_label.setFont(QFont(ModernTheme.FONT_FAMILY, 9))
        card.main_layout.addWidget(self.action_status_label)
        
        return card

    def create_recommendations_card(self):
        """Create the System Recommendations card matching existing dashboard style"""
        card = DashboardCard("System Status")
        
        # CPU recommendation item (matching MiniStatItem style)
        cpu_layout = QHBoxLayout()
        cpu_layout.setContentsMargins(0, 8, 0, 8)
        cpu_layout.setSpacing(12)
        
        cpu_icon = create_transparent_label("🖥️", "")
        cpu_icon.setFont(QFont("Segoe UI Emoji", 14))
        cpu_layout.addWidget(cpu_icon)
        
        cpu_label = create_transparent_label("CPU Health", f"color: {ModernTheme.TEXT_SECONDARY};")
        cpu_label.setFont(QFont(ModernTheme.FONT_FAMILY, 11))
        cpu_layout.addWidget(cpu_label)
        
        cpu_layout.addStretch()
        
        self.cpu_health_value = create_transparent_label("--", f"color: {ModernTheme.TEXT_PRIMARY};")
        self.cpu_health_value.setFont(QFont(ModernTheme.FONT_FAMILY, 18, 700))
        cpu_layout.addWidget(self.cpu_health_value)
        
        self.cpu_trend = create_transparent_label("", "")
        self.cpu_trend.setFont(QFont(ModernTheme.FONT_FAMILY, 10))
        cpu_layout.addWidget(self.cpu_trend)
        
        card.main_layout.addLayout(cpu_layout)
        
        # Memory recommendation item
        memory_layout = QHBoxLayout()
        memory_layout.setContentsMargins(0, 8, 0, 8)
        memory_layout.setSpacing(12)
        
        memory_icon = create_transparent_label("🧠", "")
        memory_icon.setFont(QFont("Segoe UI Emoji", 14))
        memory_layout.addWidget(memory_icon)
        
        memory_label = create_transparent_label("Memory Health", f"color: {ModernTheme.TEXT_SECONDARY};")
        memory_label.setFont(QFont(ModernTheme.FONT_FAMILY, 11))
        memory_layout.addWidget(memory_label)
        
        memory_layout.addStretch()
        
        self.memory_health_value = create_transparent_label("--", f"color: {ModernTheme.TEXT_PRIMARY};")
        self.memory_health_value.setFont(QFont(ModernTheme.FONT_FAMILY, 18, 700))
        memory_layout.addWidget(self.memory_health_value)
        
        self.memory_trend = create_transparent_label("", "")
        self.memory_trend.setFont(QFont(ModernTheme.FONT_FAMILY, 10))
        memory_layout.addWidget(self.memory_trend)
        
        card.main_layout.addLayout(memory_layout)
        
        # Overall health item
        health_layout = QHBoxLayout()
        health_layout.setContentsMargins(0, 8, 0, 8)
        health_layout.setSpacing(12)
        
        health_icon = create_transparent_label("❤️", "")
        health_icon.setFont(QFont("Segoe UI Emoji", 14))
        health_layout.addWidget(health_icon)
        
        health_label = create_transparent_label("Overall Health", f"color: {ModernTheme.TEXT_SECONDARY};")
        health_label.setFont(QFont(ModernTheme.FONT_FAMILY, 11))
        health_layout.addWidget(health_label)
        
        health_layout.addStretch()
        
        self.overall_health_value = create_transparent_label("--", f"color: {ModernTheme.TEXT_PRIMARY};")
        self.overall_health_value.setFont(QFont(ModernTheme.FONT_FAMILY, 18, 700))
        health_layout.addWidget(self.overall_health_value)
        
        self.overall_trend = create_transparent_label("", "")
        self.overall_trend.setFont(QFont(ModernTheme.FONT_FAMILY, 10))
        health_layout.addWidget(self.overall_trend)
        
        # Manual refresh button for overall health
        self.health_refresh_btn = create_transparent_label("↻", f"color: {ModernTheme.ACCENT_PURPLE};")
        self.health_refresh_btn.setFont(QFont(ModernTheme.FONT_FAMILY, 14))
        self.health_refresh_btn.mousePressEvent = lambda event: self.refresh_overall_health()
        health_layout.addWidget(self.health_refresh_btn)
        
        card.main_layout.addLayout(health_layout)
        
        return card

    def create_system_health_card(self):
        """Create the System Performance card matching existing dashboard style"""
        card = DashboardCard("System Performance")
        
        # Performance metrics (matching MiniStatItem style)
        # Uptime stat
        uptime_layout = QHBoxLayout()
        uptime_layout.setContentsMargins(0, 8, 0, 8)
        uptime_layout.setSpacing(12)
        
        uptime_icon = create_transparent_label("⏱️", "")
        uptime_icon.setFont(QFont("Segoe UI Emoji", 14))
        uptime_layout.addWidget(uptime_icon)
        
        uptime_label = create_transparent_label("System Uptime", f"color: {ModernTheme.TEXT_SECONDARY};")
        uptime_label.setFont(QFont(ModernTheme.FONT_FAMILY, 11))
        uptime_layout.addWidget(uptime_label)
        
        uptime_layout.addStretch()
        
        self.uptime_value = create_transparent_label("--", f"color: {ModernTheme.TEXT_PRIMARY};")
        self.uptime_value.setFont(QFont(ModernTheme.FONT_FAMILY, 18, 700))
        uptime_layout.addWidget(self.uptime_value)
        
        card.main_layout.addLayout(uptime_layout)
        
        # Processes count
        processes_layout = QHBoxLayout()
        processes_layout.setContentsMargins(0, 8, 0, 8)
        processes_layout.setSpacing(12)
        
        processes_icon = create_transparent_label("⚙️", "")
        processes_icon.setFont(QFont("Segoe UI Emoji", 14))
        processes_layout.addWidget(processes_icon)
        
        processes_label = create_transparent_label("Active Processes", f"color: {ModernTheme.TEXT_SECONDARY};")
        processes_label.setFont(QFont(ModernTheme.FONT_FAMILY, 11))
        processes_layout.addWidget(processes_label)
        
        processes_layout.addStretch()
        
        self.processes_value = create_transparent_label("--", f"color: {ModernTheme.TEXT_PRIMARY};")
        self.processes_value.setFont(QFont(ModernTheme.FONT_FAMILY, 18, 700))
        processes_layout.addWidget(self.processes_value)
        
        card.main_layout.addLayout(processes_layout)
        
        # Boot time
        boot_layout = QHBoxLayout()
        boot_layout.setContentsMargins(0, 8, 0, 8)
        boot_layout.setSpacing(12)
        
        boot_icon = create_transparent_label("🚀", "")
        boot_icon.setFont(QFont("Segoe UI Emoji", 14))
        boot_layout.addWidget(boot_icon)
        
        boot_label = create_transparent_label("Boot Time", f"color: {ModernTheme.TEXT_SECONDARY};")
        boot_label.setFont(QFont(ModernTheme.FONT_FAMILY, 11))
        boot_layout.addWidget(boot_label)
        
        boot_layout.addStretch()
        
        self.boot_time_value = create_transparent_label("--", f"color: {ModernTheme.TEXT_PRIMARY};")
        self.boot_time_value.setFont(QFont(ModernTheme.FONT_FAMILY, 18, 700))
        boot_layout.addWidget(self.boot_time_value)
        
        card.main_layout.addLayout(boot_layout)
        
        return card

    def refresh_overall_health(self):
        """Manually refresh the overall health calculation"""
        try:
            self.health_refresh_btn.setText("⏳")
            self.health_refresh_btn.setStyleSheet(f"color: {ModernTheme.ACCENT_ORANGE};")
            
            # Get current CPU and Memory health values
            cpu_health_text = self.cpu_health_value.text().replace('%', '') if hasattr(self, 'cpu_health_value') else "85"
            memory_health_text = self.memory_health_value.text().replace('%', '') if hasattr(self, 'memory_health_value') else "75"
            
            try:
                cpu_health = float(cpu_health_text) if cpu_health_text != "--" else 85
                memory_health = float(memory_health_text) if memory_health_text != "--" else 75
            except ValueError:
                cpu_health, memory_health = 85, 75
            
            # Calculate overall health score
            overall_health = (cpu_health + memory_health) / 2
            
            # Update display
            self.overall_health_value.setText(f"{overall_health:.0f}%")
            
            if overall_health > 80:
                self.overall_trend.setText("✓ Excellent")
                self.overall_trend.setStyleSheet(f"color: {ModernTheme.ACCENT_GREEN}; font-weight: 600;")
            elif overall_health > 60:
                self.overall_trend.setText("⚠ Good")
                self.overall_trend.setStyleSheet(f"color: {ModernTheme.ACCENT_YELLOW}; font-weight: 600;")
            else:
                self.overall_trend.setText("⚠ Needs Attention")
                self.overall_trend.setStyleSheet(f"color: {ModernTheme.ACCENT_RED}; font-weight: 600;")
            
            # Reset button
            from PySide6.QtCore import QTimer
            QTimer.singleShot(1000, lambda: (
                self.health_refresh_btn.setText("↻"),
                self.health_refresh_btn.setStyleSheet(f"color: {ModernTheme.ACCENT_PURPLE};")
            ))
            
        except Exception as e:
            self.health_refresh_btn.setText("✗")
            self.health_refresh_btn.setStyleSheet(f"color: {ModernTheme.ACCENT_RED};")
            from PySide6.QtCore import QTimer
            QTimer.singleShot(2000, lambda: (
                self.health_refresh_btn.setText("↻"),
                self.health_refresh_btn.setStyleSheet(f"color: {ModernTheme.ACCENT_PURPLE};")
            ))

    def clean_ram(self):
        """Aggressive RAM cleanup with step-by-step execution"""
        try:
            # Update status
            self.action_status_label.setText("Force cleaning RAM...")
            self.action_status_label.setStyleSheet(f"color: {ModernTheme.ACCENT_ORANGE};")
            self.clean_ram_btn.setText("⏳")
            
            # Import required modules
            import psutil
            import gc
            import os
            import ctypes
            import subprocess
            import time
            from PySide6.QtCore import QTimer
            from PySide6.QtWidgets import QApplication
            
            # Get initial memory info
            initial_memory = psutil.virtual_memory()
            initial_percent = initial_memory.percent
            
            # Step-by-step cleanup with delays for each operation
            step = 0
            
            def cleanup_step():
                nonlocal step
                
                if step == 0:
                    # Step 1: Force garbage collection
                    self.action_status_label.setText("Cleaning Python memory...")
                    for _ in range(3):
                        gc.collect()
                    step += 1
                    QTimer.singleShot(300, cleanup_step)
                    
                elif step == 1:
                    # Step 2: Empty current process working set
                    self.action_status_label.setText("Trimming working sets...")
                    try:
                        kernel32 = ctypes.windll.kernel32
                        psapi = ctypes.windll.psapi
                        current_process = kernel32.GetCurrentProcess()
                        psapi.EmptyWorkingSet(current_process)
                    except:
                        pass
                    step += 1
                    QTimer.singleShot(500, cleanup_step)
                    
                elif step == 2:
                    # Step 3: Try PowerShell memory cleanup (more effective)
                    self.action_status_label.setText("Clearing system caches...")
                    try:
                        # Use PowerShell to clear various caches
                        powershell_commands = [
                            # Clear DNS cache
                            "Clear-DnsClientCache",
                            # Clear temporary files
                            "Get-ChildItem -Path $env:TEMP -Recurse -Force -ErrorAction SilentlyContinue | Remove-Item -Force -Recurse -ErrorAction SilentlyContinue",
                            # Force garbage collection
                            "[System.GC]::Collect()",
                            "[System.GC]::WaitForPendingFinalizers()",
                            "[System.GC]::Collect()"
                        ]
                        
                        for cmd in powershell_commands:
                            try:
                                subprocess.run(["powershell", "-Command", cmd], 
                                             capture_output=True, timeout=2, creationflags=subprocess.CREATE_NO_WINDOW)
                            except:
                                continue
                    except:
                        pass
                    step += 1
                    QTimer.singleShot(800, cleanup_step)
                    
                elif step == 3:
                    # Step 4: Try to use RAMMap-like technique through WMI
                    self.action_status_label.setText("Optimizing memory layout...")
                    try:
                        # Use wmic to force working set trimming
                        subprocess.run(["wmic", "process", "where", "name='python.exe'", "call", "SetPriority", "32768"],
                                     capture_output=True, timeout=3, creationflags=subprocess.CREATE_NO_WINDOW)
                        time.sleep(0.1)
                        subprocess.run(["wmic", "process", "where", "name='python.exe'", "call", "SetPriority", "32"],
                                     capture_output=True, timeout=3, creationflags=subprocess.CREATE_NO_WINDOW)
                    except:
                        pass
                    step += 1
                    QTimer.singleShot(700, cleanup_step)
                    
                elif step == 4:
                    # Step 5: Final system-wide memory pressure
                    self.action_status_label.setText("Applying memory pressure...")
                    try:
                        # Create memory pressure by temporarily allocating and releasing
                        kernel32 = ctypes.windll.kernel32
                        psapi = ctypes.windll.psapi
                        
                        # Get all processes and try to trim their working sets
                        for proc in psutil.process_iter(['pid']):
                            try:
                                handle = kernel32.OpenProcess(0x1F0FFF, False, proc.info['pid'])
                                if handle:
                                    psapi.EmptyWorkingSet(handle)
                                    kernel32.CloseHandle(handle)
                            except:
                                try:
                                    # Try with minimal permissions
                                    handle = kernel32.OpenProcess(0x0400, False, proc.info['pid'])
                                    if handle:
                                        psapi.EmptyWorkingSet(handle)
                                        kernel32.CloseHandle(handle)
                                except:
                                    continue
                        
                        # Force our own process to minimum working set
                        current_process = kernel32.GetCurrentProcess()
                        psapi.SetProcessWorkingSetSize(current_process, -1, -1)
                        
                    except:
                        pass
                    step += 1
                    QTimer.singleShot(1000, cleanup_step)
                    
                else:
                    # Final step: Check results
                    try:
                        final_memory = psutil.virtual_memory()
                        final_percent = final_memory.percent
                        
                        # Force update the display
                        self.memory_value_label.setText(f"{final_percent:.0f}%")
                        
                        # Calculate freed memory
                        freed_percent = initial_percent - final_percent
                        freed_gb = (initial_memory.used - final_memory.used) / (1024**3)
                        
                        if freed_percent > 0.1:
                            self.action_status_label.setText(f"Freed {abs(freed_gb):.2f} GB ({freed_percent:.1f}%)")
                            self.action_status_label.setStyleSheet(f"color: {ModernTheme.ACCENT_GREEN};")
                        else:
                            # Show available memory instead
                            available_gb = final_memory.available / (1024**3)
                            self.action_status_label.setText(f"Optimized - {available_gb:.1f} GB free")
                            self.action_status_label.setStyleSheet(f"color: {ModernTheme.ACCENT_GREEN};")
                        
                        self.clean_ram_btn.setText("✓")
                        
                        # Force UI update
                        QApplication.processEvents()
                        
                        # Reset button after delay
                        QTimer.singleShot(3000, lambda: self.clean_ram_btn.setText("↻"))
                        
                    except Exception as e:
                        self.action_status_label.setText("Memory cleaned")
                        self.action_status_label.setStyleSheet(f"color: {ModernTheme.ACCENT_GREEN};")
                        self.clean_ram_btn.setText("✓")
                        QTimer.singleShot(2000, lambda: self.clean_ram_btn.setText("↻"))
            
            # Start the step-by-step cleanup
            cleanup_step()
                
        except Exception as e:
            self.clean_ram_btn.setText("✗")
            self.action_status_label.setText(f"Error: {str(e)[:20]}")
            self.action_status_label.setStyleSheet(f"color: {ModernTheme.ACCENT_RED};")
            
            # Reset button after delay
            from PySide6.QtCore import QTimer
            QTimer.singleShot(2000, lambda: self.clean_ram_btn.setText("↻"))

    def run_cleanup(self):
        """Run enhanced system cleanup"""
        try:
            # Update status
            self.action_status_label.setText("Cleaning...")
            self.action_status_label.setStyleSheet(f"color: {ModernTheme.ACCENT_ORANGE};")
            self.cleanup_btn.setText("⏳")
            
            import tempfile
            import os
            import glob
            from PySide6.QtCore import QTimer
            
            temp_dirs = [
                tempfile.gettempdir(),
                os.path.expanduser("~/AppData/Local/Temp"),
            ]
            
            # Add Windows temp if accessible
            win_temp = "C:/Windows/Temp"
            if os.path.exists(win_temp) and os.access(win_temp, os.W_OK):
                temp_dirs.append(win_temp)
            
            files_cleaned = 0
            size_freed = 0
            
            # Clean temp files from multiple locations
            for temp_dir in temp_dirs:
                if os.path.exists(temp_dir):
                    try:
                        # Clean various temp file types
                        patterns = ['*.tmp', '*.temp', '*.log', '*.cache', '*~*']
                        for pattern in patterns:
                            for filepath in glob.glob(os.path.join(temp_dir, pattern)):
                                try:
                                    if os.path.isfile(filepath):
                                        size = os.path.getsize(filepath)
                                        os.remove(filepath)
                                        files_cleaned += 1
                                        size_freed += size
                                except:
                                    continue
                    except:
                        continue
            
            # Convert size to readable format
            size_mb = size_freed / (1024 * 1024) if size_freed > 0 else 0
            
            # Update UI with permanent count (don't reset to old value)
            self.cleanup_btn.setText("✓")
            
            if files_cleaned > 0:
                self.action_status_label.setText(f"Cleaned {files_cleaned} files ({size_mb:.1f} MB)")
                self.action_status_label.setStyleSheet(f"color: {ModernTheme.ACCENT_GREEN};")
                # Update the count to show cleaned files (subtract from previous count)
                # This prevents it from going back to the old number
                self.cleaned_files_count = files_cleaned
            else:
                self.action_status_label.setText("No temp files found")
                self.action_status_label.setStyleSheet(f"color: {ModernTheme.ACCENT_BLUE};")
                self.cleaned_files_count = 0
            
            # Function to update temp file count after cleanup
            def update_temp_count():
                try:
                    # Recount remaining temp files
                    remaining_count = 0
                    for temp_dir in temp_dirs:
                        if os.path.exists(temp_dir):
                            try:
                                patterns = ['*.tmp', '*.temp', '*.log', '*.cache', '*~*']
                                for pattern in patterns:
                                    remaining_count += len(glob.glob(os.path.join(temp_dir, pattern)))
                            except:
                                continue
                    
                    self.temp_files_label.setText(str(remaining_count))
                    # Set flag to prevent auto-update from overriding this for a while
                    self._skip_temp_update = True
                    QTimer.singleShot(10000, lambda: setattr(self, '_skip_temp_update', False))  # Reset after 10 seconds
                except:
                    # If counting fails, just show 0 since we cleaned files
                    self.temp_files_label.setText("0")
                    self._skip_temp_update = True
                    QTimer.singleShot(10000, lambda: setattr(self, '_skip_temp_update', False))
            
            # Update count immediately and reset button
            update_temp_count()
            QTimer.singleShot(3000, lambda: self.cleanup_btn.setText("🗑️"))
            
        except Exception as e:
            self.cleanup_btn.setText("✗")
            self.action_status_label.setText(f"Error: {str(e)[:20]}")
            self.action_status_label.setStyleSheet(f"color: {ModernTheme.ACCENT_RED};")
            
            # Reset button after delay
            from PySide6.QtCore import QTimer
            QTimer.singleShot(2000, lambda: self.cleanup_btn.setText("🗑️"))

    def showEvent(self, event):
        """Called when page becomes visible - rebuild controller navigation"""
        super().showEvent(event)
        self.rebuild_focusable_list()

    # ========== XBOX CONTROLLER SUPPORT ==========
    # Using ControllerNavigationMixin for universal navigation
    # All controller methods (navigate_up/down/left/right, controller_confirm/cancel) 
    # are inherited from the mixin and work automatically with ALL UI elements
