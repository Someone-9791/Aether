"""
Modern Button Component
Enhanced buttons matching Sparkle's design system
"""

from PySide6.QtWidgets import QPushButton
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve, Property
from PySide6.QtGui import QColor
from .theme import ModernTheme


class ModernButton(QPushButton):
    """Modern button with animations and variants"""
    
    def __init__(self, text="", variant="primary", icon=None, parent=None):
        super().__init__(text, parent)
        self.variant = variant
        self._bg_color = QColor(ModernTheme.ACCENT_BLUE)
        
        # Set cursor
        self.setCursor(Qt.PointingHandCursor)
        
        # Apply style
        self.apply_style()
        
        # Setup animation
        self._animation = QPropertyAnimation(self, b"bg_color", self)
        self._animation.setEasingCurve(QEasingCurve.InOutCubic)
        self._animation.setDuration(150)
    
    def apply_style(self):
        """Apply button style based on variant"""
        self.setStyleSheet(ModernTheme.get_button_style(self.variant))
    
    def setVariant(self, variant):
        """Change button variant"""
        self.variant = variant
        self.apply_style()
    
    @Property(QColor)
    def bg_color(self):
        return self._bg_color
    
    @bg_color.setter
    def bg_color(self, color):
        self._bg_color = color
        self.update()


class IconButton(QPushButton):
    """Icon-only button for toolbars"""
    
    def __init__(self, icon_text="", tooltip="", parent=None):
        super().__init__(icon_text, parent)
        
        if tooltip:
            self.setToolTip(tooltip)
        
        self.setFixedSize(36, 36)
        self.setCursor(Qt.PointingHandCursor)
        
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {ModernTheme.TEXT_SECONDARY};
                border: none;
                border-radius: {ModernTheme.RADIUS_MD}px;
                font-size: 18px;
                padding: 0px;
            }}
            
            QPushButton:hover {{
                background-color: {ModernTheme.BG_CARD};
                color: {ModernTheme.TEXT_PRIMARY};
            }}
            
            QPushButton:pressed {{
                background-color: {ModernTheme.BG_CARD_HOVER};
            }}
        """)


class PillButton(QPushButton):
    """Pill-shaped button for category filters"""
    
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {ModernTheme.BG_CARD};
                color: {ModernTheme.TEXT_SECONDARY};
                border: none;
                border-radius: {ModernTheme.RADIUS_FULL}px;
                padding: 8px 16px;
                font-size: {ModernTheme.TEXT_SM}px;
                font-weight: {ModernTheme.WEIGHT_MEDIUM};
                min-width: 60px;
            }}
            
            QPushButton:hover {{
                background-color: {ModernTheme.BG_CARD_HOVER};
                color: {ModernTheme.TEXT_PRIMARY};
            }}
            
            QPushButton:checked {{
                background-color: {ModernTheme.ACCENT_BLUE};
                color: #ffffff;
            }}
        """)


class LinkButton(QPushButton):
    """Link-style button"""
    
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        
        self.setCursor(Qt.PointingHandCursor)
        
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {ModernTheme.ACCENT_BLUE};
                border: none;
                text-align: left;
                padding: 4px;
                font-size: {ModernTheme.TEXT_SM}px;
            }}
            
            QPushButton:hover {{
                color: {ModernTheme.ACCENT_BLUE_HOVER};
                text-decoration: underline;
            }}
        """)
