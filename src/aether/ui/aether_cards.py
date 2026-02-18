"""
Aether Card Components
Reusable card components for the modern UI
"""

from typing import Optional

from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QGraphicsDropShadowEffect, QWidget, QSizePolicy
)
from PySide6.QtCore import Qt, Signal, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QColor, QFont

from .aether_theme import AetherTheme

# Qt6 enum shortcuts
PointingHandCursor = Qt.CursorShape.PointingHandCursor


class AetherCard(QFrame):
    """
    Base card component with glassmorphism styling
    Used as a container for grouped information
    """
    
    clicked = Signal()
    
    def __init__(self, 
                 title: str = "",
                 subtitle: str = "",
                 icon: str = "",
                 clickable: bool = False,
                 parent=None):
        super().__init__(parent)
        
        self._title = title
        self._subtitle = subtitle
        self._icon = icon
        self._clickable = clickable
        
        self.init_ui()
        self.apply_style()
    
    def init_ui(self):
        """Initialize card UI structure"""
        self.setObjectName("aetherCard")
        
        if self._clickable:
            self.setCursor(PointingHandCursor)
        
        # Main layout
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(12)
        
        # Header (if title provided)
        if self._title or self._icon:
            self.header = QHBoxLayout()
            self.header.setSpacing(10)
            
            # Icon
            if self._icon:
                self.icon_label = QLabel(self._icon)
                self.icon_label.setStyleSheet(f"""
                    font-size: 18px;
                    color: {AetherTheme.AETHER_BLUE};
                """)
                self.header.addWidget(self.icon_label)
            
            # Title section
            title_section = QVBoxLayout()
            title_section.setSpacing(2)
            
            if self._title:
                self.title_label = QLabel(self._title)
                self.title_label.setStyleSheet(f"""
                    color: {AetherTheme.TEXT_PRIMARY};
                    font-size: {AetherTheme.FONT_SIZE_SUBHEADING}px;
                    font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
                """)
                title_section.addWidget(self.title_label)
            
            if self._subtitle:
                self.subtitle_label = QLabel(self._subtitle)
                self.subtitle_label.setStyleSheet(f"""
                    color: {AetherTheme.TEXT_TERTIARY};
                    font-size: {AetherTheme.FONT_SIZE_SMALL}px;
                """)
                title_section.addWidget(self.subtitle_label)
            
            self.header.addLayout(title_section)
            self.header.addStretch()
            
            self.main_layout.addLayout(self.header)
        
        # Content area (for subclasses to add content)
        self.content_area = QVBoxLayout()
        self.content_area.setSpacing(8)
        self.main_layout.addLayout(self.content_area)
    
    def apply_style(self):
        """Apply card styling - one property change on hover only"""
        # Cards only change background on hover (if clickable)
        # No border changes, no multi-property reactions
        hover_style = ""
        if self._clickable:
            hover_style = f"""
            QFrame#aetherCard:hover {{
                background-color: rgba(46, 50, 57, 1);  /* +4% brightness only */
            }}
            """
        
        self.setStyleSheet(f"""
            QFrame#aetherCard {{
                background-color: {AetherTheme.SURFACE_DEFAULT};
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
                border-radius: {AetherTheme.RADIUS_XL}px;
            }}
            {hover_style}
        """)
        
        # Add subtle shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(16)
        shadow.setColor(QColor(0, 0, 0, 30))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)
    
    def add_widget(self, widget):
        """Add a widget to the card's content area"""
        self.content_area.addWidget(widget)
    
    def add_layout(self, layout):
        """Add a layout to the card's content area"""
        self.content_area.addLayout(layout)
    
    def mousePressEvent(self, event):
        if self._clickable:
            self.clicked.emit()
        super().mousePressEvent(event)


class StatCard(AetherCard):
    """
    Statistics card for displaying key metrics
    Shows: Main value, label, optional trend indicator
    """
    
    def __init__(self,
                 label: str,
                 value: str = "--",
                 icon: str = "",
                 trend: Optional[str] = None,
                 trend_up: Optional[bool] = None,
                 color: Optional[str] = None,
                 parent=None):
        self._value = value
        self._trend = trend
        self._trend_up = trend_up
        self._color = color or AetherTheme.AETHER_BLUE
        
        super().__init__(title="", subtitle="", icon=icon, clickable=True, parent=parent)
        
        # Override header with stat layout
        self._setup_stat_content(label)
    
    def _setup_stat_content(self, label: str):
        """Setup the stat card content"""
        # Clear default content
        while self.content_area.count():
            item = self.content_area.takeAt(0)
            widget = item.widget() if item else None
            if widget:
                widget.deleteLater()
        
        # Value (large)
        self.value_label = QLabel(self._value)
        self.value_label.setStyleSheet(f"""
            color: {self._color};
            font-size: {AetherTheme.FONT_SIZE_DISPLAY}px;
            font-weight: {AetherTheme.WEIGHT_BOLD};
        """)
        self.content_area.addWidget(self.value_label)
        
        # Bottom row: label and trend
        bottom = QHBoxLayout()
        
        label_widget = QLabel(label)
        label_widget.setStyleSheet(f"""
            color: {AetherTheme.TEXT_SECONDARY};
            font-size: {AetherTheme.FONT_SIZE_SMALL}px;
            text-transform: uppercase;
            letter-spacing: 1px;
        """)
        bottom.addWidget(label_widget)
        
        bottom.addStretch()
        
        if self._trend:
            self.trend_label = QLabel(self._trend)
            trend_color = AetherTheme.ACCENT_TEAL if self._trend_up else AetherTheme.ACCENT_ROSE
            arrow = "↑" if self._trend_up else "↓"
            self.trend_label.setText(f"{arrow} {self._trend}")
            self.trend_label.setStyleSheet(f"""
                color: {trend_color};
                font-size: {AetherTheme.FONT_SIZE_SMALL}px;
                font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
            """)
            bottom.addWidget(self.trend_label)
        
        self.content_area.addLayout(bottom)
    
    def update_value(self, value: str, trend: Optional[str] = None, trend_up: Optional[bool] = None):
        """Update the stat value and trend"""
        self._value = value
        self.value_label.setText(value)
        
        if hasattr(self, 'trend_label') and trend:
            self._trend = trend
            self._trend_up = trend_up
            arrow = "↑" if trend_up else "↓"
            trend_color = AetherTheme.ACCENT_TEAL if trend_up else AetherTheme.ACCENT_ROSE
            self.trend_label.setText(f"{arrow} {trend}")
            self.trend_label.setStyleSheet(f"""
                color: {trend_color};
                font-size: {AetherTheme.FONT_SIZE_SMALL}px;
                font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
            """)


class InfoCard(AetherCard):
    """
    Information card with key-value pairs
    Used for system info, details, etc.
    """
    
    def __init__(self, title: str, icon: str = "ℹ️", parent=None):
        super().__init__(title=title, icon=icon, parent=parent)
        self.info_items = {}
    
    def add_info(self, key: str, value: str, color: Optional[str] = None):
        """Add an info row"""
        row = QHBoxLayout()
        row.setSpacing(16)
        
        key_label = QLabel(key)
        key_label.setStyleSheet(f"""
            color: {AetherTheme.TEXT_TERTIARY};
            font-size: {AetherTheme.FONT_SIZE_SMALL}px;
        """)
        row.addWidget(key_label)
        
        row.addStretch()
        
        value_label = QLabel(value)
        value_color = color or AetherTheme.TEXT_PRIMARY
        value_label.setStyleSheet(f"""
            color: {value_color};
            font-size: {AetherTheme.FONT_SIZE_SMALL}px;
            font-weight: {AetherTheme.WEIGHT_MEDIUM};
        """)
        row.addWidget(value_label)
        
        self.content_area.addLayout(row)
        self.info_items[key] = value_label
    
    def update_info(self, key: str, value: str):
        """Update an existing info value"""
        if key in self.info_items:
            self.info_items[key].setText(value)


class ActionButton(QPushButton):
    """
    Styled action button for the Aether UI
    """
    
    def __init__(self, 
                 text: str,
                 icon: str = "",
                 variant: str = "primary",
                 parent=None):
        super().__init__(parent)
        
        self.setText(f"{icon}  {text}" if icon else text)
        self.setCursor(PointingHandCursor)
        self.setStyleSheet(AetherTheme.get_button_style(variant))
        
        # Minimum size
        self.setMinimumHeight(44)
        self.setMinimumWidth(120)


class SectionHeader(QWidget):
    """
    Section header with title and optional action
    """
    
    def __init__(self, title: str, action_text: Optional[str] = None, parent=None):
        super().__init__(parent)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 16, 0, 8)
        
        title_label = QLabel(title)
        title_label.setStyleSheet(f"""
            color: {AetherTheme.TEXT_SECONDARY};
            font-size: {AetherTheme.FONT_SIZE_SMALL}px;
            font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
            text-transform: uppercase;
            letter-spacing: 1px;
        """)
        layout.addWidget(title_label)
        
        layout.addStretch()
        
        if action_text:
            self.action_btn = QPushButton(action_text)
            self.action_btn.setCursor(PointingHandCursor)
            self.action_btn.setStyleSheet(f"""
                QPushButton {{
                    background: transparent;
                    color: {AetherTheme.AETHER_BLUE};
                    border: none;
                    font-size: {AetherTheme.FONT_SIZE_SMALL}px;
                    font-weight: {AetherTheme.WEIGHT_MEDIUM};
                    padding: 4px 8px;
                }}
                QPushButton:hover {{
                    color: {AetherTheme.AETHER_BLUE_LIGHT};
                }}
            """)
            layout.addWidget(self.action_btn)


class GlassPanel(QFrame):
    """
    Glassmorphism panel with blur effect
    Used for overlays and floating panels
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.setObjectName("glassPanel")
        self.setStyleSheet(f"""
            QFrame#glassPanel {{
                background-color: {AetherTheme.BG_GLASS};
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
                border-radius: {AetherTheme.RADIUS_XL}px;
            }}
        """)
        
        # Shadow for depth
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(24)
        shadow.setColor(QColor(0, 0, 0, 60))
        shadow.setOffset(0, 8)
        self.setGraphicsEffect(shadow)
