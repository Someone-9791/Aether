"""
iOS-Style Toggle Switch Component
Modern animated toggle matching Sparkle's design
"""

from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel
from PySide6.QtCore import Qt, Signal, QPropertyAnimation, QEasingCurve, Property, QRectF, QPointF
from PySide6.QtGui import QPainter, QColor, QPainterPath, QPen
from .theme import ModernTheme


class IOSToggle(QWidget):
    """iOS-style animated toggle switch"""
    
    toggled = Signal(bool)
    
    def __init__(self, checked=False, parent=None):
        super().__init__(parent)
        self._checked = checked
        self._circle_position = 1.0 if checked else 0.0
        self._bg_color = QColor(ModernTheme.ACCENT_BLUE if checked else ModernTheme.TEXT_TERTIARY)
        
        # Sizing
        self.setFixedSize(44, 24)
        self.setCursor(Qt.PointingHandCursor)
        
        # Animation
        self._animation = QPropertyAnimation(self, b"circle_position", self)
        self._animation.setEasingCurve(QEasingCurve.InOutCubic)
        self._animation.setDuration(200)
        
        self._color_animation = QPropertyAnimation(self, b"bg_color", self)
        self._color_animation.setEasingCurve(QEasingCurve.InOutCubic)
        self._color_animation.setDuration(200)
    
    def paintEvent(self, event):
        """Paint the toggle switch"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw background track
        track_rect = QRectF(0, 0, self.width(), self.height())
        painter.setPen(Qt.NoPen)
        painter.setBrush(self._bg_color)
        painter.drawRoundedRect(track_rect, self.height() / 2, self.height() / 2)
        
        # Draw circle handle
        circle_x = 2 + (self.width() - self.height()) * self._circle_position
        circle_y = 2
        circle_diameter = self.height() - 4
        
        painter.setBrush(QColor("#ffffff"))
        painter.drawEllipse(QPointF(circle_x + circle_diameter / 2, 
                                    circle_y + circle_diameter / 2), 
                           circle_diameter / 2, 
                           circle_diameter / 2)
    
    def mousePressEvent(self, event):
        """Toggle on click"""
        if event.button() == Qt.LeftButton:
            self.setChecked(not self._checked)
    
    def setChecked(self, checked):
        """Set the checked state with animation"""
        if self._checked == checked:
            return
        
        self._checked = checked
        
        # Animate circle position
        self._animation.stop()
        self._animation.setStartValue(self._circle_position)
        self._animation.setEndValue(1.0 if checked else 0.0)
        self._animation.start()
        
        # Animate background color
        self._color_animation.stop()
        self._color_animation.setStartValue(self._bg_color)
        self._color_animation.setEndValue(
            QColor(ModernTheme.ACCENT_BLUE if checked else ModernTheme.TEXT_TERTIARY)
        )
        self._color_animation.start()
        
        self.toggled.emit(checked)
    
    def isChecked(self):
        """Get the checked state"""
        return self._checked
    
    @Property(float)
    def circle_position(self):
        return self._circle_position
    
    @circle_position.setter
    def circle_position(self, pos):
        self._circle_position = pos
        self.update()
    
    @Property(QColor)
    def bg_color(self):
        return self._bg_color
    
    @bg_color.setter
    def bg_color(self, color):
        self._bg_color = color
        self.update()


class ToggleWithLabel(QWidget):
    """Toggle switch with label"""
    
    toggled = Signal(bool)
    
    def __init__(self, label_text="", checked=False, parent=None):
        super().__init__(parent)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(ModernTheme.SPACE_MD)
        
        # Label
        self.label = QLabel(label_text)
        self.label.setStyleSheet(f"""
            color: {ModernTheme.TEXT_PRIMARY};
            font-size: {ModernTheme.TEXT_SM}px;
            font-weight: {ModernTheme.WEIGHT_MEDIUM};
        """)
        layout.addWidget(self.label)
        
        layout.addStretch()
        
        # Toggle
        self.toggle = IOSToggle(checked)
        self.toggle.toggled.connect(self.toggled.emit)
        layout.addWidget(self.toggle)
    
    def setChecked(self, checked):
        """Set checked state"""
        self.toggle.setChecked(checked)
    
    def isChecked(self):
        """Get checked state"""
        return self.toggle.isChecked()
    
    def setText(self, text):
        """Set label text"""
        self.label.setText(text)
