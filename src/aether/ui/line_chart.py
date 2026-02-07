"""
Modern Chart Components
Line charts and graphs for dashboard visualization
"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel
from PySide6.QtCore import Qt, QPoint, QPointF, QTimer
from PySide6.QtGui import QPainter, QColor, QPen, QPainterPath, QLinearGradient
from .theme import ModernTheme
from collections import deque


class LineChart(QWidget):
    """Real-time line chart for monitoring"""
    
    def __init__(self, title="", max_points=60, min_value=0, max_value=100,
                 color=None, show_grid=True, unit="", parent=None):
        super().__init__(parent)
        
        self.title = title
        self.max_points = max_points
        self.min_value = min_value
        self.max_value = max_value
        self.color = color or ModernTheme.ACCENT_BLUE
        self.show_grid = show_grid
        self.unit = unit
        
        # Data storage
        self.data_points = deque(maxlen=max_points)
        
        # Initialize with zeros
        for _ in range(max_points):
            self.data_points.append(0)
        
        self.setMinimumHeight(200)
    
    def add_data_point(self, value):
        """Add a new data point"""
        self.data_points.append(value)
        self.update()
    
    def set_data(self, data_list):
        """Set all data points at once"""
        self.data_points.clear()
        for value in data_list[-self.max_points:]:
            self.data_points.append(value)
        
        # Pad with zeros if needed
        while len(self.data_points) < self.max_points:
            self.data_points.appendleft(0)
        
        self.update()
    
    def paintEvent(self, event):
        """Custom paint"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect()
        
        # Margins for axes
        margin_left = 40
        margin_right = 20
        margin_top = 40
        margin_bottom = 30
        
        chart_rect = rect.adjusted(margin_left, margin_top, -margin_right, -margin_bottom)
        
        # Draw title
        painter.setPen(QColor(ModernTheme.TEXT_PRIMARY))
        title_font = painter.font()
        title_font.setPointSize(12)
        title_font.setBold(True)
        painter.setFont(title_font)
        painter.drawText(rect.adjusted(margin_left, 0, 0, 0), Qt.AlignTop | Qt.AlignLeft, self.title)
        
        # Draw grid
        if self.show_grid:
            painter.setPen(QPen(QColor(ModernTheme.BORDER_MUTED), 1, Qt.DotLine))
            
            # Horizontal grid lines (5 lines)
            for i in range(5):
                y = chart_rect.top() + (chart_rect.height() * i / 4)
                painter.drawLine(chart_rect.left(), int(y), chart_rect.right(), int(y))
                
                # Y-axis labels
                value = self.max_value - (self.max_value - self.min_value) * i / 4
                painter.setPen(QColor(ModernTheme.TEXT_TERTIARY))
                label_font = painter.font()
                label_font.setPointSize(9)
                painter.setFont(label_font)
                painter.drawText(0, int(y) - 5, margin_left - 5, 10, 
                               Qt.AlignRight | Qt.AlignVCenter, 
                               f"{int(value)}{self.unit}")
                painter.setPen(QPen(QColor(ModernTheme.BORDER_MUTED), 1, Qt.DotLine))
        
        # Draw chart line
        if len(self.data_points) > 1:
            # Create path
            path = QPainterPath()
            
            # Calculate points
            points = []
            for i, value in enumerate(self.data_points):
                x = chart_rect.left() + (chart_rect.width() * i / (self.max_points - 1))
                
                # Normalize value to chart height
                normalized = (value - self.min_value) / (self.max_value - self.min_value)
                y = chart_rect.bottom() - (chart_rect.height() * normalized)
                
                points.append(QPointF(x, y))
            
            # Draw gradient fill under line
            if points:
                fill_path = QPainterPath()
                fill_path.moveTo(points[0].x(), chart_rect.bottom())
                
                for point in points:
                    fill_path.lineTo(point)
                
                fill_path.lineTo(points[-1].x(), chart_rect.bottom())
                fill_path.closeSubpath()
            
            # Gradient
            gradient = QLinearGradient(0, chart_rect.top(), 0, chart_rect.bottom())
            color = QColor(self.color)
            color.setAlpha(80)
            gradient.setColorAt(0, color)
            color.setAlpha(0)
            gradient.setColorAt(1, color)
            
            painter.fillPath(fill_path, gradient)
            
            # Draw line
            if points:
                line_path = QPainterPath()
                line_path.moveTo(points[0])
                
                for point in points[1:]:
                    line_path.lineTo(point)
            
            painter.setPen(QPen(QColor(self.color), 2))
            painter.drawPath(line_path)
            
            # Draw current value indicator
            if points:
                last_point = points[-1]
                
                # Circle
                painter.setBrush(QColor(self.color))
                painter.setPen(QPen(QColor(ModernTheme.BG_PRIMARY), 2))
                painter.drawEllipse(last_point, 4, 4)
                
                # Value label
                current_value = self.data_points[-1]
                painter.setPen(QColor(ModernTheme.TEXT_PRIMARY))
                value_font = painter.font()
                value_font.setPointSize(11)
                value_font.setBold(True)
                painter.setFont(value_font)
                
                value_text = f"{int(current_value)}{self.unit}"
                text_width = painter.fontMetrics().horizontalAdvance(value_text)
                text_rect = rect.adjusted(0, 0, -margin_right - 10, 0)
                painter.drawText(text_rect, Qt.AlignTop | Qt.AlignRight, value_text)
    
    def clear(self):
        """Clear all data"""
        self.data_points.clear()
        for _ in range(self.max_points):
            self.data_points.append(0)
        self.update()


class MultiLineChart(QWidget):
    """Chart with multiple data series"""
    
    def __init__(self, title="", max_points=60, min_value=0, max_value=100,
                 series_configs=None, show_grid=True, parent=None):
        super().__init__(parent)
        
        self.title = title
        self.max_points = max_points
        self.min_value = min_value
        self.max_value = max_value
        self.show_grid = show_grid
        
        # Series configurations: [{"name": "CPU", "color": "#1f6feb", "unit": "%"}, ...]
        self.series_configs = series_configs or []
        
        # Data storage for each series
        self.series_data = {}
        for config in self.series_configs:
            name = config["name"]
            self.series_data[name] = deque(maxlen=max_points)
            
            # Initialize with zeros
            for _ in range(max_points):
                self.series_data[name].append(0)
        
        self.setMinimumHeight(250)
    
    def add_data_point(self, series_name, value):
        """Add data point to a specific series"""
        if series_name in self.series_data:
            self.series_data[series_name].append(value)
            self.update()
    
    def paintEvent(self, event):
        """Custom paint - similar to LineChart but with multiple series"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect()
        
        # Margins
        margin_left = 40
        margin_right = 20
        margin_top = 60
        margin_bottom = 30
        
        chart_rect = rect.adjusted(margin_left, margin_top, -margin_right, -margin_bottom)
        
        # Draw title
        painter.setPen(QColor(ModernTheme.TEXT_PRIMARY))
        title_font = painter.font()
        title_font.setPointSize(12)
        title_font.setBold(True)
        painter.setFont(title_font)
        painter.drawText(rect.adjusted(margin_left, 10, 0, 0), Qt.AlignTop | Qt.AlignLeft, self.title)
        
        # Draw legend
        legend_x = margin_left
        legend_y = 35
        
        for config in self.series_configs:
            # Color indicator
            painter.setBrush(QColor(config["color"]))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(legend_x, legend_y, 12, 12, 2, 2)
            
            # Label
            painter.setPen(QColor(ModernTheme.TEXT_SECONDARY))
            label_font = painter.font()
            label_font.setPointSize(10)
            painter.setFont(label_font)
            painter.drawText(legend_x + 18, legend_y, 100, 12, 
                           Qt.AlignLeft | Qt.AlignVCenter, config["name"])
            
            legend_x += 100
        
        # Draw grid
        if self.show_grid:
            painter.setPen(QPen(QColor(ModernTheme.BORDER_MUTED), 1, Qt.DotLine))
            
            for i in range(5):
                y = chart_rect.top() + (chart_rect.height() * i / 4)
                painter.drawLine(chart_rect.left(), int(y), chart_rect.right(), int(y))
        
        # Draw each series
        for config in self.series_configs:
            name = config["name"]
            color = config["color"]
            data = self.series_data[name]
            
            if len(data) > 1:
                # Calculate points
                points = []
                for i, value in enumerate(data):
                    x = chart_rect.left() + (chart_rect.width() * i / (self.max_points - 1))
                    normalized = (value - self.min_value) / (self.max_value - self.min_value)
                    y = chart_rect.bottom() - (chart_rect.height() * normalized)
                    points.append(QPointF(x, y))
                
                # Draw line
                if points:
                    line_path = QPainterPath()
                    line_path.moveTo(points[0])
                    
                    for point in points[1:]:
                        line_path.lineTo(point)
                    
                    painter.setPen(QPen(QColor(color), 2))
                    painter.drawPath(line_path)
