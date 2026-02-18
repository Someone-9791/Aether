"""
Aether Sidebar Navigation
Premium, minimal, futuristic system control rail
Anchored vertical panel with ethereal glow indicators
"""

import os
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QFrame, QGraphicsDropShadowEffect, QSpacerItem, QSizePolicy
)
from PySide6.QtCore import (
    Qt, Signal, QSize, QPropertyAnimation, QEasingCurve, 
    Property, QPoint, QRect, QTimer
)
from PySide6.QtGui import (
    QFont, QColor, QIcon, QPainter, QPainterPath, 
    QLinearGradient, QRadialGradient, QPixmap, QPen, QBrush
)

from .aether_theme import AetherTheme

# Qt6 enum shortcuts for cleaner code
AlignCenter = Qt.AlignmentFlag.AlignCenter
AlignTop = Qt.AlignmentFlag.AlignTop
AlignBottom = Qt.AlignmentFlag.AlignBottom
AlignLeft = Qt.AlignmentFlag.AlignLeft
AlignRight = Qt.AlignmentFlag.AlignRight
AlignHCenter = Qt.AlignmentFlag.AlignHCenter
AlignVCenter = Qt.AlignmentFlag.AlignVCenter
PointingHandCursor = Qt.CursorShape.PointingHandCursor
LeftButton = Qt.MouseButton.LeftButton
NoPen = Qt.PenStyle.NoPen
KeepAspectRatio = Qt.AspectRatioMode.KeepAspectRatio
SmoothTransformation = Qt.TransformationMode.SmoothTransformation
WA_Hover = Qt.WidgetAttribute.WA_Hover
Antialiasing = QPainter.RenderHint.Antialiasing
OutCubic = QEasingCurve.Type.OutCubic
FontNormal = QFont.Weight.Normal
FontMedium = QFont.Weight.Medium


# Get the logo path
LOGO_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "images", "Aether_logo.png")


class NavItem(QWidget):
    """
    Premium navigation item with icon and label
    Features soft glow indicator for active state
    """
    
    clicked = Signal(str)
    
    def __init__(self, icon: str, label: str, key: str, parent=None):
        super().__init__(parent)
        self.icon_text = icon
        self.label_text = label
        self.nav_key = key
        self._active = False
        self._hovered = False
        self._glow_opacity = 0.0
        
        # Animation for smooth glow transitions
        self._glow_animation = QPropertyAnimation(self, b"glowOpacity")
        self._glow_animation.setDuration(200)
        self._glow_animation.setEasingCurve(OutCubic)
        
        self.setFixedSize(56, 56)
        self.setCursor(PointingHandCursor)
        self.setToolTip(label)
        self.setAttribute(WA_Hover, True)
        
    def get_glow_opacity(self):
        return self._glow_opacity
    
    def set_glow_opacity(self, value):
        self._glow_opacity = value
        self.update()
    
    glowOpacity = Property(float, get_glow_opacity, set_glow_opacity)
    
    def setActive(self, active: bool):
        """Set the active state with animated transition"""
        if self._active != active:
            self._active = active
            self._animate_glow(1.0 if active else 0.0)
            self.update()
    
    def _animate_glow(self, target: float):
        """Animate glow opacity"""
        self._glow_animation.stop()
        self._glow_animation.setStartValue(self._glow_opacity)
        self._glow_animation.setEndValue(target)
        self._glow_animation.start()
    
    def enterEvent(self, event):
        self._hovered = True
        if not self._active:
            self._animate_glow(0.4)
        self.update()
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        self._hovered = False
        if not self._active:
            self._animate_glow(0.0)
        self.update()
        super().leaveEvent(event)
    
    def mousePressEvent(self, event):
        if event.button() == LeftButton:
            self.clicked.emit(self.nav_key)
        super().mousePressEvent(event)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(Antialiasing)
        
        rect = self.rect()
        center_x = rect.width() // 2
        center_y = rect.height() // 2
        
        # ─────────────────────────────────────────────────────────
        # ACTIVE INDICATOR - Thin vertical accent line on left
        # ─────────────────────────────────────────────────────────
        if self._active or self._glow_opacity > 0:
            # Vertical accent line
            line_height = 28
            line_y = (rect.height() - line_height) // 2
            
            # Gradient for the accent line
            accent_color = QColor(AetherTheme.AETHER_BLUE)
            accent_color.setAlphaF(self._glow_opacity * 0.9)
            
            painter.setPen(NoPen)
            painter.setBrush(QBrush(accent_color))
            painter.drawRoundedRect(0, line_y, 3, line_height, 1, 1)
            
            # Soft glow halo behind icon
            if self._glow_opacity > 0.3:
                glow_radius = 22
                glow_gradient = QRadialGradient(center_x, center_y, glow_radius)
                glow_color = QColor(AetherTheme.AETHER_BLUE)
                glow_color.setAlphaF(self._glow_opacity * 0.12)
                glow_gradient.setColorAt(0, glow_color)
                glow_gradient.setColorAt(1, QColor(0, 0, 0, 0))
                
                painter.setBrush(QBrush(glow_gradient))
                painter.drawEllipse(QPoint(center_x, center_y), glow_radius, glow_radius)
        
        # ─────────────────────────────────────────────────────────
        # HOVER BACKGROUND - Minimal reaction (one property only)
        # ─────────────────────────────────────────────────────────
        if self._hovered and not self._active:
            hover_rect = rect.adjusted(6, 6, -6, -6)
            hover_color = QColor(AetherTheme.BG_ELEVATED)
            hover_color.setAlpha(100)  # More subtle
            painter.setBrush(QBrush(hover_color))
            painter.setPen(NoPen)
            painter.drawRoundedRect(hover_rect, 10, 10)
        
        # ─────────────────────────────────────────────────────────
        # ICON - Color only changes for ACTIVE state (not hover)
        # ─────────────────────────────────────────────────────────
        icon_color = QColor(AetherTheme.AETHER_BLUE) if self._active else \
                     QColor(AetherTheme.TEXT_MUTED)  # No color change on hover
        
        painter.setPen(icon_color)
        font = QFont("Segoe UI Emoji", 20)
        painter.setFont(font)
        painter.drawText(rect, AlignCenter, self.icon_text)
        
        painter.end()


class SectionSeparator(QWidget):
    """Subtle separator between nav sections"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(1)
        self.setStyleSheet(f"background-color: {AetherTheme.BORDER_MUTED};")


class AetherSidebar(QWidget):
    """
    Premium system control rail
    Solid vertical panel anchored to app frame
    """
    
    page_changed = Signal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.nav_buttons = {}
        self.current_page = "dashboard"
        self._expanded = False
        
        self.init_ui()
    
    def init_ui(self):
        """Initialize the premium sidebar UI"""
        self.setObjectName("AetherSidebar")
        self.setFixedWidth(72)
        
        # Main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # ─────────────────────────────────────────────────────────
        # SIDEBAR PANEL STYLING
        # Solid vertical panel with subtle depth
        # ─────────────────────────────────────────────────────────
        self.setStyleSheet(f"""
            QWidget#AetherSidebar {{
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 {AetherTheme.BG_SECONDARY},
                    stop:1 rgba(8, 11, 18, 0.95)
                );
                border-right: 1px solid rgba(255, 255, 255, 0.03);
            }}
        """)
        
        # Inner shadow effect for depth
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 60))
        shadow.setOffset(2, 0)
        self.setGraphicsEffect(shadow)
        
        # ═══════════════════════════════════════════════════════════
        # LOGO SECTION
        # ═══════════════════════════════════════════════════════════
        
        logo_container = QWidget()
        logo_container.setFixedHeight(72)
        logo_layout = QVBoxLayout(logo_container)
        logo_layout.setContentsMargins(0, 18, 0, 10)
        logo_layout.setAlignment(AlignCenter)
        
        logo_label = QLabel()
        if os.path.exists(LOGO_PATH):
            pixmap = QPixmap(LOGO_PATH)
            scaled_pixmap = pixmap.scaled(32, 32, KeepAspectRatio, SmoothTransformation)
            logo_label.setPixmap(scaled_pixmap)
        else:
            logo_label.setText("◈")
            logo_label.setStyleSheet(f"""
                color: {AetherTheme.AETHER_BLUE};
                font-size: 24px;
                font-weight: bold;
            """)
        logo_label.setAlignment(AlignCenter)
        logo_layout.addWidget(logo_label)
        
        layout.addWidget(logo_container)
        
        # ═══════════════════════════════════════════════════════════
        # PRIMARY NAVIGATION (Home, Tweaks, Clean)
        # ═══════════════════════════════════════════════════════════
        
        primary_nav = QWidget()
        primary_layout = QVBoxLayout(primary_nav)
        primary_layout.setContentsMargins(8, 12, 8, 12)
        primary_layout.setSpacing(6)
        primary_layout.setAlignment(AlignTop)
        
        primary_items = [
            ("⌂", "Home", "dashboard"),       # Clean home icon
            ("⚡", "Tweaks", "tweaks"),      # Lightning for performance
            ("✦", "Clean", "cleanup"),        # Sparkle for cleanup
        ]
        
        for icon, label, key in primary_items:
            btn = NavItem(icon, label, key)
            btn.clicked.connect(self._on_nav_clicked)
            primary_layout.addWidget(btn, alignment=AlignHCenter)
            self.nav_buttons[key] = btn
        
        layout.addWidget(primary_nav)
        
        # ═══════════════════════════════════════════════════════════
        # SECONDARY NAVIGATION (Apps, Network)
        # ═══════════════════════════════════════════════════════════
        
        # Subtle separator
        sep_container = QWidget()
        sep_layout = QHBoxLayout(sep_container)
        sep_layout.setContentsMargins(16, 8, 16, 8)
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background-color: rgba(255, 255, 255, 0.04);")
        sep_layout.addWidget(sep)
        layout.addWidget(sep_container)
        
        secondary_nav = QWidget()
        secondary_layout = QVBoxLayout(secondary_nav)
        secondary_layout.setContentsMargins(8, 8, 8, 12)
        secondary_layout.setSpacing(6)
        secondary_layout.setAlignment(AlignTop)
        
        secondary_items = [
            ("▦", "Apps", "apps"),            # Grid for apps
            ("◎", "Network", "network"),      # Target for network
        ]
        
        for icon, label, key in secondary_items:
            btn = NavItem(icon, label, key)
            btn.clicked.connect(self._on_nav_clicked)
            secondary_layout.addWidget(btn, alignment=AlignHCenter)
            self.nav_buttons[key] = btn
        
        layout.addWidget(secondary_nav)
        
        # Flexible spacer
        layout.addStretch()
        
        # ═══════════════════════════════════════════════════════════
        # UTILITY NAVIGATION (Reports, Settings)
        # ═══════════════════════════════════════════════════════════
        
        # Subtle separator
        sep_container2 = QWidget()
        sep_layout2 = QHBoxLayout(sep_container2)
        sep_layout2.setContentsMargins(16, 8, 16, 8)
        sep2 = QFrame()
        sep2.setFixedHeight(1)
        sep2.setStyleSheet(f"background-color: rgba(255, 255, 255, 0.04);")
        sep_layout2.addWidget(sep2)
        layout.addWidget(sep_container2)
        
        utility_nav = QWidget()
        utility_layout = QVBoxLayout(utility_nav)
        utility_layout.setContentsMargins(8, 8, 8, 20)
        utility_layout.setSpacing(6)
        utility_layout.setAlignment(AlignBottom)
        
        utility_items = [
            ("☰", "Reports", "reports"),      # Lines for reports
            ("⚙", "Settings", "settings"),    # Gear for settings
        ]
        
        for icon, label, key in utility_items:
            btn = NavItem(icon, label, key)
            btn.clicked.connect(self._on_nav_clicked)
            utility_layout.addWidget(btn, alignment=AlignHCenter)
            self.nav_buttons[key] = btn
        
        layout.addWidget(utility_nav)
        
        # Set dashboard as default active
        self.set_active_page("dashboard")
    
    def _on_nav_clicked(self, key: str):
        """Handle navigation button click"""
        if key != self.current_page:
            self.set_active_page(key)
            self.page_changed.emit(key)
    
    def set_active_page(self, key: str):
        """Set the active navigation page"""
        self.current_page = key
        for nav_key, btn in self.nav_buttons.items():
            btn.setActive(nav_key == key)
    
    def get_current_page(self) -> str:
        """Get the currently active page key"""
        return self.current_page


class NavRowExpanded(QWidget):
    """
    Fixed-height navigation row with proper active state
    - 52px fixed height
    - 3px left accent bar when active
    - Elevated background when active
    - Icon dominant, text secondary
    """
    
    clicked = Signal(str)
    
    def __init__(self, icon: str, label: str, key: str, is_primary: bool = True, parent=None):
        super().__init__(parent)
        self.icon_text = icon
        self.label_text = label
        self.nav_key = key
        self.is_primary = is_primary
        self._active = False
        self._hovered = False
        
        self.setFixedHeight(52)
        self.setCursor(PointingHandCursor)
        self.setAttribute(WA_Hover, True)
    
    def setActive(self, active: bool):
        self._active = active
        self.update()
    
    def enterEvent(self, event):
        self._hovered = True
        self.update()
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        self._hovered = False
        self.update()
        super().leaveEvent(event)
    
    def mousePressEvent(self, event):
        if event.button() == LeftButton:
            self.clicked.emit(self.nav_key)
        super().mousePressEvent(event)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(Antialiasing)
        
        rect = self.rect()
        
        # ─────────────────────────────────────────────────────────
        # ACTIVE STATE: Elevated background + left accent bar
        # ─────────────────────────────────────────────────────────
        if self._active:
            # Elevated background - anchored, not floating
            bg_rect = rect.adjusted(0, 0, 0, 0)
            painter.setPen(NoPen)
            painter.setBrush(QColor(0, 212, 255, 18))  # Subtle cyan tint
            painter.drawRect(bg_rect)
            
            # Left accent bar (3px) - MANDATORY
            accent_rect = QRect(0, 0, 3, rect.height())
            painter.setBrush(QColor(AetherTheme.AETHER_BLUE))
            painter.drawRect(accent_rect)
        
        # ─────────────────────────────────────────────────────────
        # HOVER STATE: Background only (one property change)
        # ─────────────────────────────────────────────────────────
        elif self._hovered:
            painter.setPen(NoPen)
            painter.setBrush(QColor(255, 255, 255, 6))  # Even more subtle
            painter.drawRect(rect)
        
        # ─────────────────────────────────────────────────────────
        # ICON - Color changes ONLY for active state (not hover)
        # ─────────────────────────────────────────────────────────
        icon_x = 20
        icon_rect = QRect(icon_x, 0, 28, rect.height())
        
        if self._active:
            icon_color = QColor(AetherTheme.AETHER_BLUE)
        else:
            # No hover color change - calm and predictable
            icon_color = QColor(AetherTheme.TEXT_MUTED)
            if not self.is_primary:
                icon_color.setAlpha(160)
        
        painter.setPen(icon_color)
        icon_font = QFont("Segoe UI Emoji", 16)
        painter.setFont(icon_font)
        painter.drawText(icon_rect, AlignVCenter | AlignLeft, self.icon_text)
        
        # ─────────────────────────────────────────────────────────
        # TEXT - Secondary to icon, lower weight
        # ─────────────────────────────────────────────────────────
        text_x = icon_x + 36
        text_rect = QRect(text_x, 0, rect.width() - text_x - 16, rect.height())
        
        if self._active:
            text_color = QColor(AetherTheme.TEXT_PRIMARY)
        elif self._hovered:
            text_color = QColor(AetherTheme.TEXT_SECONDARY)
        else:
            text_color = QColor(AetherTheme.TEXT_MUTED)
            if not self.is_primary:
                text_color.setAlpha(140)  # Even more subdued for secondary
        
        painter.setPen(text_color)
        text_font = QFont("Segoe UI", 12)
        text_font.setWeight(FontNormal if not self._active else FontMedium)
        painter.setFont(text_font)
        painter.drawText(text_rect, AlignVCenter | AlignLeft, self.label_text)
        
        painter.end()


class AetherSidebarExpanded(QWidget):
    """
    Premium system control rail - NOT a menu list
    
    MANDATORY FEATURES:
    - Distinct panel background (lighter than main content)
    - Inner shadow on right edge for depth
    - Fixed 52px row heights
    - 3px left accent bar on active
    - Section grouping with spacing AND opacity
    """
    
    page_changed = Signal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.nav_buttons = {}
        self.current_page = "dashboard"
        self._expanded = True
        
        self.init_ui()
    
    def init_ui(self):
        """Initialize the system control rail"""
        self.setObjectName("AetherSidebarExpanded")
        self.setFixedWidth(220)  # Fixed width: 200-240px range
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # ─────────────────────────────────────────────────────────
        # PANEL BACKGROUND - MUST be distinct from main content
        # Using slightly lighter shade + vertical gradient
        # ─────────────────────────────────────────────────────────
        self.setStyleSheet(f"""
            QWidget#AetherSidebarExpanded {{
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #0d1117,
                    stop:0.5 #0a0e14,
                    stop:1 #080b10
                );
            }}
        """)
        
        # ═══════════════════════════════════════════════════════════
        # HEADER - Logo and title
        # ═══════════════════════════════════════════════════════════
        
        header = QWidget()
        header.setFixedHeight(64)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(20, 16, 20, 8)
        header_layout.setSpacing(12)
        
        logo = QLabel()
        if os.path.exists(LOGO_PATH):
            pixmap = QPixmap(LOGO_PATH)
            scaled_pixmap = pixmap.scaled(26, 26, KeepAspectRatio, SmoothTransformation)
            logo.setPixmap(scaled_pixmap)
        else:
            logo.setText("◈")
            logo.setStyleSheet(f"color: {AetherTheme.AETHER_BLUE}; font-size: 20px;")
        header_layout.addWidget(logo)
        
        title = QLabel("Aether")
        title.setStyleSheet(f"""
            color: {AetherTheme.TEXT_PRIMARY};
            font-size: 16px;
            font-weight: 600;
            letter-spacing: 0.3px;
        """)
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        layout.addWidget(header)
        
        # ═══════════════════════════════════════════════════════════
        # MAIN SECTION - Primary actions (visually dominant)
        # ═══════════════════════════════════════════════════════════
        
        main_label = QLabel("MAIN")
        main_label.setStyleSheet(f"""
            color: rgba(255, 255, 255, 0.35);
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 1.8px;
            padding: 20px 20px 10px 20px;
        """)
        layout.addWidget(main_label)
        
        primary_items = [
            ("⌂", "Home", "dashboard"),
            ("⚡", "Tweaks", "tweaks"),
            ("✦", "Clean", "cleanup"),
        ]
        
        for icon, label, key in primary_items:
            btn = NavRowExpanded(icon, label, key, is_primary=True)
            btn.clicked.connect(self._on_nav_clicked)
            layout.addWidget(btn)
            self.nav_buttons[key] = btn
        
        # ═══════════════════════════════════════════════════════════
        # TOOLS SECTION - Secondary actions (visually quieter)
        # Separated by SPACING (24px gap) and OPACITY
        # ═══════════════════════════════════════════════════════════
        
        tools_label = QLabel("TOOLS")
        tools_label.setStyleSheet(f"""
            color: rgba(255, 255, 255, 0.25);
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 1.8px;
            padding: 28px 20px 10px 20px;
        """)
        layout.addWidget(tools_label)
        
        secondary_items = [
            ("▦", "Apps", "apps"),
            ("◎", "Network", "network"),
        ]
        
        for icon, label, key in secondary_items:
            btn = NavRowExpanded(icon, label, key, is_primary=False)
            btn.clicked.connect(self._on_nav_clicked)
            layout.addWidget(btn)
            self.nav_buttons[key] = btn
        
        # Flexible spacer
        layout.addStretch()
        
        # ═══════════════════════════════════════════════════════════
        # UTILITY SECTION - Bottom anchored
        # ═══════════════════════════════════════════════════════════
        
        # Horizontal separator line
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet("background-color: rgba(255, 255, 255, 0.06); margin: 0 16px;")
        layout.addWidget(sep)
        
        # Bottom spacing
        layout.addSpacing(12)
        
        utility_items = [
            ("☰", "Reports", "reports"),
            ("⚙", "Settings", "settings"),
        ]
        
        for icon, label, key in utility_items:
            btn = NavRowExpanded(icon, label, key, is_primary=False)
            btn.clicked.connect(self._on_nav_clicked)
            layout.addWidget(btn)
            self.nav_buttons[key] = btn
        
        layout.addSpacing(16)
        
        self.set_active_page("dashboard")
    
    def paintEvent(self, event):
        """Custom paint for inner shadow on right edge"""
        super().paintEvent(event)
        
        painter = QPainter(self)
        painter.setRenderHint(Antialiasing)
        
        rect = self.rect()
        
        # ─────────────────────────────────────────────────────────
        # INNER SHADOW on right edge - Creates depth/separation
        # This is MANDATORY for visual distinction
        # ─────────────────────────────────────────────────────────
        shadow_width = 8
        shadow_gradient = QLinearGradient(
            rect.width() - shadow_width, 0,
            rect.width(), 0
        )
        shadow_gradient.setColorAt(0, QColor(0, 0, 0, 0))
        shadow_gradient.setColorAt(1, QColor(0, 0, 0, 60))
        
        painter.setPen(NoPen)
        painter.setBrush(QBrush(shadow_gradient))
        painter.drawRect(rect.width() - shadow_width, 0, shadow_width, rect.height())
        
        # ─────────────────────────────────────────────────────────
        # THIN DIVIDER LINE between sidebar and content
        # ─────────────────────────────────────────────────────────
        painter.setPen(QPen(QColor(255, 255, 255, 10), 1))
        painter.drawLine(rect.width() - 1, 0, rect.width() - 1, rect.height())
        
        painter.end()
    
    def _on_nav_clicked(self, key: str):
        """Handle navigation button click"""
        if key != self.current_page:
            self.set_active_page(key)
            self.page_changed.emit(key)
    
    def set_active_page(self, key: str):
        """Set the active navigation page"""
        self.current_page = key
        for nav_key, btn in self.nav_buttons.items():
            btn.setActive(nav_key == key)
    
    def get_current_page(self) -> str:
        """Get the currently active page key"""
        return self.current_page
