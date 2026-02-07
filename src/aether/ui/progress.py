"""
Modern Progress Components
Enhanced progress bars and circular progress with gradients
"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel
from PySide6.QtCore import Qt, QRect, QRectF, QPropertyAnimation, Property, QEasingCurve
from PySide6.QtGui import QPainter, QColor, QPen, QLinearGradient, QConicalGradient, QPainterPath
from .theme import ModernTheme


class ModernProgressBar(QWidget):
    """Modern progress bar with gradient fill"""
    
    def __init__(self, value=0, max_value=100, color=None, 
                 show_text=True, text_format="{value}%", parent=None):
        super().__init__(parent)
        self._value = value
        self._max_value = max_value
        self._color = color or ModernTheme.ACCENT_BLUE
        self._show_text = show_text
        self._text_format = text_format
        
        self.setMinimumHeight(28)
        self.setMaximumHeight(28)
    
    def paintEvent(self, event):
        """Custom paint"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect()
        
        # Background
        bg_path = QPainterPath()
        bg_path.addRoundedRect(QRectF(rect), ModernTheme.RADIUS_FULL, ModernTheme.RADIUS_FULL)
        painter.fillPath(bg_path, QColor(ModernTheme.BG_INPUT))
        
        # Progress fill
        if self._value > 0 and self._max_value > 0:
            progress_width = (rect.width() - 4) * (self._value / self._max_value)
            progress_rect = QRectF(2, 2, progress_width, rect.height() - 4)
            
            # Gradient fill
            gradient = QLinearGradient(progress_rect.topLeft(), progress_rect.topRight())
            
            # Color based on value
            base_color = QColor(self._color)
            
            if self._value < 50:
                gradient.setColorAt(0, QColor(ModernTheme.ACCENT_GREEN))
                gradient.setColorAt(1, QColor(ModernTheme.ACCENT_BLUE))
            elif self._value < 80:
                gradient.setColorAt(0, QColor(ModernTheme.ACCENT_BLUE))
                gradient.setColorAt(1, QColor(ModernTheme.ACCENT_YELLOW))
            else:
                gradient.setColorAt(0, QColor(ModernTheme.ACCENT_YELLOW))
                gradient.setColorAt(1, QColor(ModernTheme.ACCENT_ORANGE))
            
            progress_path = QPainterPath()
            progress_path.addRoundedRect(progress_rect, ModernTheme.RADIUS_FULL - 2, 
                                         ModernTheme.RADIUS_FULL - 2)
            painter.fillPath(progress_path, gradient)
        
        # Text
        if self._show_text:
            text = self._text_format.format(value=int(self._value), 
                                           max=int(self._max_value))
            painter.setPen(QColor(ModernTheme.TEXT_PRIMARY))
            painter.drawText(rect, Qt.AlignCenter, text)
    
    def setValue(self, value):
        """Set progress value"""
        self._value = max(0, min(value, self._max_value))
        self.update()
    
    def value(self):
        """Get current value"""
        return self._value
    
    def setMaximum(self, value):
        """Set maximum value"""
        self._max_value = value
        self.update()
    
    def setColor(self, color):
        """Set bar color"""
        self._color = color
        self.update()
    
    def setTextFormat(self, format_str):
        """Set text format string"""
        self._text_format = format_str
        self.update()


class CircularProgress(QWidget):
    """Circular progress indicator (for health score)"""
    
    def __init__(self, value=0, max_value=100, size=120, parent=None):
        super().__init__(parent)
        self._value = value
        self._max_value = max_value
        self._size = size
        
        self.setFixedSize(size, size)
    
    def paintEvent(self, event):
        """Custom paint"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Calculate dimensions
        rect = self.rect()
        center = rect.center()
        radius = min(rect.width(), rect.height()) // 2 - 10
        
        # Background circle
        painter.setPen(QPen(QColor(ModernTheme.BG_INPUT), 8))
        painter.drawArc(center.x() - radius, center.y() - radius,
                       radius * 2, radius * 2, 0, 360 * 16)
        
        # Progress arc
        if self._value > 0 and self._max_value > 0:
            span_angle = int(360 * 16 * (self._value / self._max_value))
            
            # Gradient based on value
            color = self.get_color_for_value(self._value)
            
            painter.setPen(QPen(QColor(color), 8, Qt.SolidLine, Qt.RoundCap))
            painter.drawArc(center.x() - radius, center.y() - radius,
                           radius * 2, radius * 2, 90 * 16, -span_angle)
        
        # Center text
        painter.setPen(QColor(ModernTheme.TEXT_PRIMARY))
        
        # Value
        font = painter.font()
        font.setPointSize(24)
        font.setBold(True)
        painter.setFont(font)
        
        value_text = f"{int(self._value)}"
        text_rect = QRect(center.x() - 50, center.y() - 20, 100, 30)
        painter.drawText(text_rect, Qt.AlignCenter, value_text)
        
        # Label
        font.setPointSize(10)
        font.setBold(False)
        painter.setFont(font)
        painter.setPen(QColor(ModernTheme.TEXT_SECONDARY))
        
        label_rect = QRect(center.x() - 50, center.y() + 10, 100, 20)
        painter.drawText(label_rect, Qt.AlignCenter, "Health Score")
    
    def get_color_for_value(self, value):
        """Get color based on value"""
        if value >= 80:
            return ModernTheme.ACCENT_GREEN
        elif value >= 60:
            return ModernTheme.ACCENT_BLUE
        elif value >= 40:
            return ModernTheme.ACCENT_YELLOW
        else:
            return ModernTheme.ACCENT_ORANGE
    
    def setValue(self, value):
        """Set progress value"""
        self._value = max(0, min(value, self._max_value))
        self.update()
    
    def value(self):
        """Get current value"""
        return self._value


class ProgressWithLabel(QWidget):
    """Progress bar with label and value"""
    
    def __init__(self, label="", value=0, max_value=100, 
                 color=None, unit="", parent=None):
        super().__init__(parent)
        
        self.label_text = label
        self.unit = unit
        
        # Layout
        layout = QVBoxLayout(self)
        layout.setSpacing(ModernTheme.SPACE_XS)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Top row: label + value
        top_layout = QHBoxLayout()
        top_layout.setSpacing(0)
        
        # Label
        self.label = QLabel(label)
        self.label.setStyleSheet(f"""
            color: {ModernTheme.TEXT_SECONDARY};
            font-size: {ModernTheme.TEXT_SM}px;
        """)
        top_layout.addWidget(self.label)
        
        top_layout.addStretch()
        
        # Value
        self.value_label = QLabel(f"{value}{unit}")
        self.value_label.setStyleSheet(f"""
            color: {ModernTheme.TEXT_PRIMARY};
            font-size: {ModernTheme.TEXT_SM}px;
            font-weight: {ModernTheme.WEIGHT_SEMIBOLD};
        """)
        top_layout.addWidget(self.value_label)
        
        layout.addLayout(top_layout)
        
        # Progress bar
        self.progress_bar = ModernProgressBar(value, max_value, color, show_text=False)
        layout.addWidget(self.progress_bar)
    
    def setValue(self, value):
        """Set progress value"""
        self.progress_bar.setValue(value)
        self.value_label.setText(f"{int(value)}{self.unit}")
    
    def value(self):
        """Get current value"""
        return self.progress_bar.value()
    
    def setColor(self, color):
        """Set bar color"""
        self.progress_bar.setColor(color)
