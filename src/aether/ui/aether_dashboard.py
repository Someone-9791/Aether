"""
Aether Dashboard - Mission Control Interface
Intent-driven system control surface with clear hierarchy
Hero element: System State | Deferred: Secondary metrics
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
    QFrame, QScrollArea, QPushButton, QProgressBar, QSizePolicy,
    QGraphicsDropShadowEffect, QApplication
)
from PySide6.QtCore import Qt, Signal, QTimer, QPointF, QMargins, QRectF, Property, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import (
    QFont, QPainter, QColor, QPen, QLinearGradient, QBrush,
    QRadialGradient, QPainterPath, QConicalGradient
)
from PySide6.QtCharts import (
    QChart, QChartView, QLineSeries, QAreaSeries, QValueAxis,
    QBarSeries, QBarSet, QBarCategoryAxis
)

from .aether_theme import AetherTheme
from .controller_navigation import ControllerNavigationMixin
import os
import tempfile
import math
import re


def create_transparent_label(text, style=""):
    """Create a label with transparent background"""
    label = QLabel(text)
    label.setStyleSheet(f"background: transparent; {style}")
    return label


# ═══════════════════════════════════════════════════════════════════════════════
# HERO SYSTEM STATE - The Visual Anchor
# ═══════════════════════════════════════════════════════════════════════════════

class HeroSystemState(QFrame):
    """
    THE dominant visual element on the dashboard.
    Answers: "Is my system okay?" at a glance.
    Everything else defers to this.
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self._health_value = 0  # Will be computed dynamically
        self._state = "stable"  # stable, optimizing, attention
        self._glow_opacity = 0.0
        
        self.setObjectName("HeroState")
        self.setFixedHeight(180)
        
        # Pulse animation for state emphasis
        self._pulse_anim = QPropertyAnimation(self, b"glowOpacity")
        self._pulse_anim.setDuration(2000)
        self._pulse_anim.setEasingCurve(QEasingCurve.InOutSine)
        
        self._init_ui()
    
    def get_glow_opacity(self):
        return self._glow_opacity
    
    def set_glow_opacity(self, val):
        self._glow_opacity = val
        self.update()
    
    glowOpacity = Property(float, get_glow_opacity, set_glow_opacity)
    
    def _init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(40, 32, 40, 32)
        layout.setSpacing(40)
        
        # ─────────────────────────────────────────────────────────
        # LEFT: State indicator (large, dominant)
        # ─────────────────────────────────────────────────────────
        
        state_section = QVBoxLayout()
        state_section.setSpacing(8)
        
        # Small label above
        state_label = QLabel("SYSTEM STATE")
        state_label.setStyleSheet(f"""
            color: rgba(255, 255, 255, 0.4);
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 2px;
            background: transparent;
        """)
        state_section.addWidget(state_label)
        
        # THE hero text - largest thing on screen
        self.state_text = QLabel("Stable")
        self.state_text.setStyleSheet(f"""
            color: {AetherTheme.ACCENT_TEAL};
            font-size: 42px;
            font-weight: 700;
            letter-spacing: -1px;
            background: transparent;
        """)
        state_section.addWidget(self.state_text)
        
        # Contextual insight - the "why it matters" layer
        self.insight_text = QLabel("All systems operating normally")
        self.insight_text.setStyleSheet(f"""
            color: {AetherTheme.TEXT_MUTED};
            font-size: 13px;
            background: transparent;
        """)
        state_section.addWidget(self.insight_text)
        
        layout.addLayout(state_section)
        layout.addStretch()
        
        # ─────────────────────────────────────────────────────────
        # RIGHT: Health score (secondary, supporting)
        # ─────────────────────────────────────────────────────────
        
        health_section = QVBoxLayout()
        health_section.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        health_section.setSpacing(4)
        
        health_label = QLabel("HEALTH SCORE")
        health_label.setStyleSheet(f"""
            color: rgba(255, 255, 255, 0.35);
            font-size: 10px;
            font-weight: 600;
            letter-spacing: 1.5px;
            background: transparent;
        """)
        health_label.setAlignment(Qt.AlignRight)
        health_section.addWidget(health_label)
        
        self.health_value = QLabel("—%")
        self.health_value.setStyleSheet(f"""
            color: {AetherTheme.TEXT_PRIMARY};
            font-size: 48px;
            font-weight: 300;
            background: transparent;
        """)
        self.health_value.setAlignment(Qt.AlignRight)
        health_section.addWidget(self.health_value)
        
        layout.addLayout(health_section)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect()
        
        # ─────────────────────────────────────────────────────────
        # BACKGROUND - Elevated control surface (Layer 3)
        # Subtle gradient for depth, distinct from background
        # ─────────────────────────────────────────────────────────
        bg_gradient = QLinearGradient(0, 0, rect.width(), 0)
        bg_gradient.setColorAt(0, QColor(14, 20, 28))
        bg_gradient.setColorAt(1, QColor(10, 14, 20))
        
        path = QPainterPath()
        path.addRoundedRect(QRectF(rect), 24, 24)
        
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(bg_gradient))
        painter.drawPath(path)
        
        # ─────────────────────────────────────────────────────────
        # STATE ACCENT - Left edge glow based on state
        # This is the ONLY place primary accent is used for STATE
        # ─────────────────────────────────────────────────────────
        if self._state == "stable":
            accent = QColor(AetherTheme.ACCENT_TEAL)
        elif self._state == "optimizing":
            accent = QColor(AetherTheme.AETHER_BLUE)
        else:  # attention
            accent = QColor(AetherTheme.ACCENT_YELLOW)
        
        # Vertical accent bar (4px)
        painter.setBrush(QBrush(accent))
        painter.drawRoundedRect(QRectF(0, 16, 4, rect.height() - 32), 2, 2)
        
        # Soft glow emanating from left
        glow_gradient = QLinearGradient(0, 0, 80, 0)
        accent_glow = QColor(accent)
        accent_glow.setAlpha(int(25 + self._glow_opacity * 20))
        glow_gradient.setColorAt(0, accent_glow)
        glow_gradient.setColorAt(1, QColor(0, 0, 0, 0))
        
        painter.setBrush(QBrush(glow_gradient))
        painter.drawRoundedRect(QRectF(0, 0, 100, rect.height()), 24, 24)
        
        # Border - subtle
        painter.setPen(QPen(QColor(255, 255, 255, 8), 1))
        painter.setBrush(Qt.NoBrush)
        painter.drawRoundedRect(QRectF(rect).adjusted(0.5, 0.5, -0.5, -0.5), 24, 24)
        
        painter.end()
    
    def set_state(self, state: str, health: int, insight: str):
        """Update the system state display"""
        self._state = state
        self._health_value = health
        
        # Update text
        state_display = {
            "stable": ("Stable", AetherTheme.ACCENT_TEAL),
            "optimizing": ("Optimizing", AetherTheme.AETHER_BLUE),
            "attention": ("Needs Attention", AetherTheme.ACCENT_YELLOW)
        }
        
        text, color = state_display.get(state, ("Stable", AetherTheme.ACCENT_TEAL))
        self.state_text.setText(text)
        self.state_text.setStyleSheet(f"""
            color: {color};
            font-size: 42px;
            font-weight: 700;
            letter-spacing: -1px;
            background: transparent;
        """)
        
        self.health_value.setText(f"{health}%")
        self.insight_text.setText(insight)
        
        self.update()


# ═══════════════════════════════════════════════════════════════════════════════
# SECONDARY METRIC - Deferred, muted, supporting
# ═══════════════════════════════════════════════════════════════════════════════

class SecondaryMetric(QWidget):
    """
    Subdued metric display - NOT competing with hero.
    Lower contrast, thinner strokes, smaller text.
    """
    
    clicked = Signal()
    action_clicked = Signal()  # New signal for action button
    
    def __init__(self, label: str, icon: str, color: str, parent=None):
        super().__init__(parent)
        
        self._label = label
        self._icon = icon
        self._color = QColor(color)
        self._value = 0
        self._subtitle = ""
        self._hovered = False
        self._action_btn = None  # Optional action button
        self._action_icon = ""
        self._action_hovered = False
        
        self.setFixedHeight(72)
        self.setCursor(Qt.PointingHandCursor)
        self.setAttribute(Qt.WA_Hover, True)
        self.setMouseTracking(True)  # Enable mouse tracking for action button hover
    
    def update_value(self, value: int, subtitle: str = ""):
        self._value = value
        self._subtitle = subtitle
        self.update()
    
    def set_action_button(self, icon: str):
        """Add an action button with icon (e.g., '↻' for refresh)"""
        self._action_icon = icon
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
        if event.button() == Qt.LeftButton:
            # Check if click is on action button
            if self._action_icon and self._get_action_button_rect().contains(event.pos()):
                self.action_clicked.emit()
            else:
                self.clicked.emit()
        super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event):
        """Track if mouse is over action button"""
        if self._action_icon:
            was_hovered = self._action_hovered
            self._action_hovered = self._get_action_button_rect().contains(event.pos())
            if was_hovered != self._action_hovered:
                self.update()
        super().mouseMoveEvent(event)
    
    def _get_action_button_rect(self):
        """Get the rect for the action button area"""
        rect = self.rect()
        btn_size = 32
        return QRectF(rect.width() - btn_size - 12, rect.height() // 2 - btn_size // 2, btn_size, btn_size)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect()
        
        # ─────────────────────────────────────────────────────────
        # BACKGROUND - Subtle, NOT floating (Layer 2)
        # ─────────────────────────────────────────────────────────
        bg_color = QColor(18, 24, 32) if self._hovered else QColor(12, 16, 22)
        bg_color.setAlpha(180)
        
        path = QPainterPath()
        path.addRoundedRect(QRectF(rect), 16, 16)
        
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(bg_color))
        painter.drawPath(path)
        
        # Border on hover only
        if self._hovered:
            painter.setPen(QPen(QColor(255, 255, 255, 12), 1))
            painter.setBrush(Qt.NoBrush)
            painter.drawPath(path)
        
        # ─────────────────────────────────────────────────────────
        # MINI PROGRESS ARC - Thin, subtle (not bold)
        # ─────────────────────────────────────────────────────────
        arc_rect = QRectF(16, 12, 48, 48)
        arc_color = QColor(self._color)
        arc_color.setAlpha(140)  # Muted, not full
        
        # Background arc
        painter.setPen(QPen(QColor(255, 255, 255, 20), 3, Qt.SolidLine, Qt.RoundCap))
        painter.drawArc(arc_rect, 90 * 16, -360 * 16)
        
        # Value arc - thin stroke
        if self._value > 0:
            painter.setPen(QPen(arc_color, 3, Qt.SolidLine, Qt.RoundCap))
            span = int((self._value / 100) * 360 * 16)
            painter.drawArc(arc_rect, 90 * 16, -span)
        
        # Value inside arc - smaller than hero
        painter.setPen(QColor(AetherTheme.TEXT_PRIMARY))
        value_font = QFont("Segoe UI", 11, QFont.DemiBold)
        painter.setFont(value_font)
        painter.drawText(arc_rect, Qt.AlignCenter, f"{self._value}%")
        # ─────────────────────────────────────────────────────────
        # ACTION BUTTON (if enabled)
        # ─────────────────────────────────────────────────────────
        if self._action_icon:
            btn_rect = self._get_action_button_rect()
            
            # Button background
            btn_color = QColor(self._color)
            if self._action_hovered:
                btn_color.setAlpha(100)
            else:
                btn_color.setAlpha(50)
            
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(btn_color))
            painter.drawRoundedRect(btn_rect, 8, 8)
            
            # Button icon
            icon_color = QColor(self._color) if self._action_hovered else QColor(255, 255, 255, 200)
            painter.setPen(icon_color)
            icon_font = QFont("Segoe UI", 14, QFont.Bold)
            painter.setFont(icon_font)
            painter.drawText(btn_rect, Qt.AlignCenter, self._action_icon)
        
        
        # ─────────────────────────────────────────────────────────
        # LABEL & SUBTITLE - Right side, muted
        # ─────────────────────────────────────────────────────────
        text_x = 76
        
        # Icon + Label (muted)
        painter.setPen(QColor(AetherTheme.TEXT_MUTED))
        label_font = QFont("Segoe UI", 11)
        painter.setFont(label_font)
        painter.drawText(text_x, 30, f"{self._icon}  {self._label}")
        
        # Subtitle (very muted)
        if self._subtitle:
            painter.setPen(QColor(255, 255, 255, 80))
            sub_font = QFont("Segoe UI", 9)
            painter.setFont(sub_font)
            painter.drawText(text_x, 48, self._subtitle)
        
        painter.end()


# ═══════════════════════════════════════════════════════════════════════════════
# BACKGROUNDED CHART - Collapsed by default, atmospheric
# ═══════════════════════════════════════════════════════════════════════════════

class BackgroundedChart(QWidget):
    """
    Chart that feels backgrounded, not demanding attention.
    Data visible but not competing with hero.
    """
    
    def __init__(self, label: str, color: str, parent=None):
        super().__init__(parent)
        
        self._label = label
        self._color = QColor(color)
        self._value = 0
        self._data = [0.0] * 40
        self._hovered = False
        
        self.setMinimumHeight(100)
        self.setAttribute(Qt.WA_Hover, True)
    
    def add_data_point(self, value: float):
        self._value = value
        self._data.append(value)
        if len(self._data) > 40:
            self._data.pop(0)
        self.update()
    
    def enterEvent(self, event):
        self._hovered = True
        self.update()
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        self._hovered = False
        self.update()
        super().leaveEvent(event)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect()
        w, h = rect.width(), rect.height()
        
        # ─────────────────────────────────────────────────────────
        # BACKGROUND - Very subtle, almost invisible (Layer 1)
        # ─────────────────────────────────────────────────────────
        bg_alpha = 120 if self._hovered else 60
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(10, 14, 18, bg_alpha))
        painter.drawRoundedRect(rect, 16, 16)
        
        # ─────────────────────────────────────────────────────────
        # HEADER - Label and value (muted)
        # ─────────────────────────────────────────────────────────
        painter.setPen(QColor(255, 255, 255, 100))
        header_font = QFont("Segoe UI", 10)
        painter.setFont(header_font)
        painter.drawText(20, 26, self._label)
        
        # Current value - right side
        value_color = QColor(self._color)
        value_color.setAlpha(200)
        painter.setPen(value_color)
        value_font = QFont("Segoe UI", 14, QFont.DemiBold)
        painter.setFont(value_font)
        painter.drawText(rect.adjusted(0, 8, -20, 0), Qt.AlignRight, f"{int(self._value)}%")
        
        # ─────────────────────────────────────────────────────────
        # CHART - Thin line, subtle fill, backgrounded
        # ─────────────────────────────────────────────────────────
        padding = 20
        chart_top = 40
        chart_height = h - chart_top - 16
        chart_width = w - padding * 2
        
        if len(self._data) > 1 and chart_height > 10:
            # Build path
            path = QPainterPath()
            area_path = QPainterPath()
            
            for i, val in enumerate(self._data):
                x = padding + (i / (len(self._data) - 1)) * chart_width
                y = chart_top + chart_height - (val / 100) * chart_height
                
                if i == 0:
                    path.moveTo(x, y)
                    area_path.moveTo(x, chart_top + chart_height)
                    area_path.lineTo(x, y)
                else:
                    path.lineTo(x, y)
                    area_path.lineTo(x, y)
            
            # Close area path
            area_path.lineTo(padding + chart_width, chart_top + chart_height)
            area_path.closeSubpath()
            
            # Fill - very subtle gradient
            fill_gradient = QLinearGradient(0, chart_top, 0, chart_top + chart_height)
            fill_color = QColor(self._color)
            fill_color.setAlpha(40 if self._hovered else 20)
            fill_gradient.setColorAt(0, fill_color)
            fill_gradient.setColorAt(1, QColor(0, 0, 0, 0))
            
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(fill_gradient))
            painter.drawPath(area_path)
            
            # Line - thin, muted
            line_color = QColor(self._color)
            line_color.setAlpha(160 if self._hovered else 100)
            painter.setPen(QPen(line_color, 1.5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            painter.setBrush(Qt.NoBrush)
            painter.drawPath(path)
        
        painter.end()


# ═══════════════════════════════════════════════════════════════════════════════
# RECOMMENDATION STRIP - The "Why it matters" layer
# ═══════════════════════════════════════════════════════════════════════════════

class RecommendationStrip(QWidget):
    """
    Single line of actionable insight.
    Adds intelligence - makes UI feel premium.
    """
    
    action_clicked = Signal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self._icon = "💡"
        self._message = "System running optimally"
        self._action = ""
        self._action_key = ""
        self._priority = "low"  # low, medium, high
        
        self.setFixedHeight(52)
    
    def set_recommendation(self, icon: str, message: str, action: str = "", action_key: str = "", priority: str = "low"):
        self._icon = icon
        self._message = message
        self._action = action
        self._action_key = action_key
        self._priority = priority
        self.update()
    
    def mousePressEvent(self, event):
        if self._action_key and event.button() == Qt.LeftButton:
            self.action_clicked.emit(self._action_key)
        super().mousePressEvent(event)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect()
        
        # Background with priority-based accent
        priority_colors = {
            "low": QColor(AetherTheme.ACCENT_TEAL),
            "medium": QColor(AetherTheme.AETHER_BLUE),
            "high": QColor(AetherTheme.ACCENT_YELLOW)
        }
        accent = priority_colors.get(self._priority, priority_colors["low"])
        
        # Subtle tinted background
        bg_color = QColor(accent)
        bg_color.setAlpha(12)
        
        path = QPainterPath()
        path.addRoundedRect(QRectF(rect), 12, 12)
        
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(bg_color))
        painter.drawPath(path)
        
        # Left accent bar (2px)
        accent.setAlpha(180)
        painter.setBrush(QBrush(accent))
        painter.drawRoundedRect(QRectF(0, 8, 2, rect.height() - 16), 1, 1)
        
        # Icon
        painter.setPen(QColor(AetherTheme.TEXT_PRIMARY))
        icon_font = QFont("Segoe UI Emoji", 14)
        painter.setFont(icon_font)
        painter.drawText(20, 32, self._icon)
        
        # Message
        painter.setPen(QColor(AetherTheme.TEXT_SECONDARY))
        msg_font = QFont("Segoe UI", 12)
        painter.setFont(msg_font)
        painter.drawText(48, 32, self._message)
        
        # Action button (if any)
        if self._action:
            action_width = 80
            action_rect = QRectF(rect.width() - action_width - 16, 12, action_width, 28)
            
            action_bg = QColor(accent)
            action_bg.setAlpha(30)
            painter.setBrush(QBrush(action_bg))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(action_rect, 6, 6)
            
            painter.setPen(accent)
            action_font = QFont("Segoe UI", 10, QFont.DemiBold)
            painter.setFont(action_font)
            painter.drawText(action_rect, Qt.AlignCenter, self._action)
            
            self.setCursor(Qt.PointingHandCursor)
        else:
            self.setCursor(Qt.ArrowCursor)
        
        painter.end()


# ═══════════════════════════════════════════════════════════════════════════════
# CIRCULAR PROGRESS WIDGET - Fluid, Organic Feel
# ═══════════════════════════════════════════════════════════════════════════════

class CircularProgress(QWidget):
    """Circular progress indicator with smooth gradient and glow"""
    
    def __init__(self, value=0, max_value=100, size=100, thickness=8, 
                 color=None, show_percentage=True, parent=None):
        super().__init__(parent)
        
        self._value = value
        self._max_value = max_value
        self._size = size
        self._thickness = thickness
        self._color = color or AetherTheme.AETHER_BLUE
        self._show_percentage = show_percentage
        
        self.setFixedSize(size, size)
    
    def setValue(self, value):
        self._value = min(value, self._max_value)
        self.update()
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect().adjusted(
            self._thickness + 2, self._thickness + 2,
            -self._thickness - 2, -self._thickness - 2
        )
        
        # Subtle outer glow
        if self._value > 0:
            glow_color = QColor(self._color)
            glow_color.setAlpha(25)
            glow_pen = QPen(glow_color)
            glow_pen.setWidth(self._thickness + 8)
            glow_pen.setCapStyle(Qt.RoundCap)
            painter.setPen(glow_pen)
            span = int((self._value / self._max_value) * 360 * 16)
            painter.drawArc(rect, 90 * 16, -span)
        
        # Background circle (very subtle)
        bg_color = QColor(AetherTheme.BG_ELEVATED)
        bg_color.setAlpha(100)
        bg_pen = QPen(bg_color)
        bg_pen.setWidth(self._thickness)
        bg_pen.setCapStyle(Qt.RoundCap)
        painter.setPen(bg_pen)
        painter.drawArc(rect, 0, 360 * 16)
        
        # Progress arc with gradient effect
        if self._value > 0:
            progress_pen = QPen(QColor(self._color))
            progress_pen.setWidth(self._thickness)
            progress_pen.setCapStyle(Qt.RoundCap)
            painter.setPen(progress_pen)
            
            span = int((self._value / self._max_value) * 360 * 16)
            painter.drawArc(rect, 90 * 16, -span)
        
        # Center text with refined styling
        if self._show_percentage:
            painter.setPen(QColor(AetherTheme.TEXT_PRIMARY))
            font = QFont(AetherTheme.FONT_FAMILY, self._size // 5)
            font.setWeight(QFont.Bold)
            painter.setFont(font)
            painter.drawText(self.rect(), Qt.AlignCenter, f"{int(self._value)}%")


# ═══════════════════════════════════════════════════════════════════════════════
# BASE CARD WIDGET - Floating Glass Effect
# ═══════════════════════════════════════════════════════════════════════════════

class AetherCard(QFrame):
    """Base card widget with ethereal floating glass styling"""
    
    clicked = Signal()
    
    def __init__(self, title="", subtitle="", parent=None):
        super().__init__(parent)
        
        self.setObjectName("AetherCard")
        self.setStyleSheet(f"""
            #AetherCard {{
                background-color: {AetherTheme.BG_CARD};
                border: 1px solid {AetherTheme.BORDER_SUBTLE};
                border-radius: 20px;
            }}
            #AetherCard:hover {{
                border-color: {AetherTheme.BORDER_GLOW};
                background-color: {AetherTheme.BG_CARD_HOVER};
            }}
        """)
        
        # Add drop shadow for floating effect
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(24)
        shadow.setColor(QColor(0, 0, 0, 80))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)
        
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(24, 20, 24, 20)
        self.main_layout.setSpacing(10)
        
        # Title
        if title:
            self.title_label = QLabel(title)
            self.title_label.setStyleSheet(f"""
                color: {AetherTheme.TEXT_PRIMARY};
                font-size: 15px;
                font-weight: 600;
                background: transparent;
            """)
            self.main_layout.addWidget(self.title_label)
        
        # Subtitle
        self.subtitle_label = QLabel(subtitle)
        self.subtitle_label.setStyleSheet(f"""
            color: {AetherTheme.TEXT_TERTIARY};
            font-size: 12px;
            background: transparent;
        """)
        self.subtitle_label.setVisible(bool(subtitle))
        self.main_layout.addWidget(self.subtitle_label)
    
    def mousePressEvent(self, event):
        self.clicked.emit()
        super().mousePressEvent(event)


class DetailCard(AetherCard):
    """Card for detailed hardware info with optional graph"""
    
    def __init__(self, title="", subtitle="", parent=None):
        super().__init__(title, subtitle, parent)
        self.detail_labels = {}
        self.value_history = []
        self.mini_chart = None


# ═══════════════════════════════════════════════════════════════════════════════
# METRIC CARD - Floating with Radial Glow
# ═══════════════════════════════════════════════════════════════════════════════

class MetricCard(QFrame):
    """Compact metric card with circular progress and floating effect"""
    
    clicked = Signal()
    
    def __init__(self, title="", icon="", color=None, parent=None):
        super().__init__(parent)
        
        self._color = color or AetherTheme.AETHER_BLUE
        
        self.setObjectName("MetricCard")
        self.setStyleSheet(f"""
            #MetricCard {{
                background-color: {AetherTheme.BG_CARD};
                border: 1px solid {AetherTheme.BORDER_SUBTLE};
                border-radius: 20px;
            }}
            #MetricCard:hover {{
                border-color: {self._color}40;
                background-color: {AetherTheme.BG_CARD_HOVER};
            }}
        """)
        
        # Floating shadow effect
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(28)
        shadow.setColor(QColor(0, 0, 0, 70))
        shadow.setOffset(0, 6)
        self.setGraphicsEffect(shadow)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(20)
        
        # Progress circle
        self.progress = CircularProgress(0, 100, 80, 6, self._color)
        layout.addWidget(self.progress)
        
        # Info section
        info_layout = QVBoxLayout()
        info_layout.setSpacing(6)
        
        # Title with icon
        title_layout = QHBoxLayout()
        title_layout.setSpacing(8)
        
        if icon:
            icon_label = QLabel(icon)
            icon_label.setStyleSheet("font-size: 18px; background: transparent;")
            title_layout.addWidget(icon_label)
        
        title_label = QLabel(title)
        title_label.setStyleSheet(f"""
            color: {AetherTheme.TEXT_SECONDARY};
            font-size: 13px;
            font-weight: 500;
            letter-spacing: 0.5px;
            background: transparent;
        """)
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        
        info_layout.addLayout(title_layout)
        
        # Value - Large, bold, anchored
        self.value_label = QLabel("0%")
        self.value_label.setStyleSheet(f"""
            color: {AetherTheme.TEXT_PRIMARY};
            font-size: 28px;
            font-weight: 700;
            background: transparent;
        """)
        info_layout.addWidget(self.value_label)
        
        # Subtitle
        self.subtitle_label = QLabel("")
        self.subtitle_label.setStyleSheet(f"""
            color: {AetherTheme.TEXT_MUTED};
            font-size: 11px;
            background: transparent;
        """)
        info_layout.addWidget(self.subtitle_label)
        
        layout.addLayout(info_layout)
        layout.addStretch()
    
    def update_value(self, value, subtitle=""):
        self.progress.setValue(value)
        self.value_label.setText(f"{int(value)}%")
        if subtitle:
            self.subtitle_label.setText(subtitle)
    
    def mousePressEvent(self, event):
        self.clicked.emit()
        super().mousePressEvent(event)


# ═══════════════════════════════════════════════════════════════════════════════
# ACTION CARD - Ethereal Floating Style
# ═══════════════════════════════════════════════════════════════════════════════

class ActionCard(QFrame):
    """Card for quick action buttons with floating glass effect"""
    
    action_triggered = Signal(str)
    
    def __init__(self, title="", description="", icon="", button_text="",
                 nav_key="", color=None, parent=None):
        super().__init__(parent)
        
        self._color = color or AetherTheme.AETHER_BLUE
        self._nav_key = nav_key
        
        self.setObjectName("ActionCard")
        self.setStyleSheet(f"""
            #ActionCard {{
                background-color: {AetherTheme.BG_CARD};
                border: 1px solid {AetherTheme.BORDER_SUBTLE};
                border-radius: 20px;
            }}
            #ActionCard:hover {{
                border-color: {self._color}50;
                background-color: {AetherTheme.BG_CARD_HOVER};
            }}
        """)
        
        # Floating shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(24)
        shadow.setColor(QColor(0, 0, 0, 70))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)
        
        # Icon with subtle glow background
        icon_container = QWidget()
        icon_container.setFixedSize(56, 56)
        icon_container.setStyleSheet(f"""
            background-color: {self._color}15;
            border-radius: 16px;
        """)
        icon_layout = QVBoxLayout(icon_container)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        
        icon_label = QLabel(icon)
        icon_label.setStyleSheet(f"""
            font-size: 28px;
            background: transparent;
        """)
        icon_label.setAlignment(Qt.AlignCenter)
        icon_layout.addWidget(icon_label)
        
        layout.addWidget(icon_container)
        
        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet(f"""
            color: {AetherTheme.TEXT_PRIMARY};
            font-size: 16px;
            font-weight: 600;
            background: transparent;
        """)
        layout.addWidget(title_label)
        
        # Description
        desc_label = QLabel(description)
        desc_label.setStyleSheet(f"""
            color: {AetherTheme.TEXT_MUTED};
            font-size: 12px;
            line-height: 1.4;
            background: transparent;
        """)
        desc_label.setWordWrap(True)
        layout.addWidget(desc_label)
        
        layout.addStretch()
        
        # Button with refined styling
        btn = QPushButton(button_text)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {self._color}18;
                color: {self._color};
                border: 1px solid {self._color}30;
                border-radius: 10px;
                padding: 12px 24px;
                font-weight: 600;
                font-size: 13px;
            }}
            QPushButton:hover {{
                background-color: {self._color}28;
                border-color: {self._color}60;
            }}
            QPushButton:pressed {{
                background-color: {self._color}35;
            }}
        """)
        btn.clicked.connect(lambda: self.action_triggered.emit(self._nav_key))
        layout.addWidget(btn)


# ═══════════════════════════════════════════════════════════════════════════════
# PERFORMANCE CHART WIDGET - Glowing Lines
# ═══════════════════════════════════════════════════════════════════════════════

class PerformanceChartCanvas(QWidget):
    """Custom painted performance chart with soft glow effect"""
    
    def __init__(self, color=None, max_points=60, parent=None):
        super().__init__(parent)
        self._color = QColor(color or AetherTheme.AETHER_BLUE)
        self.max_points = max_points
        self.data_points = [0.0] * max_points
        self.setMinimumHeight(100)
        self.setAttribute(Qt.WA_OpaquePaintEvent, False)
        self.setStyleSheet("background: transparent;")
        
    def add_data_point(self, value):
        """Add a new data point"""
        self.data_points.append(float(value))
        if len(self.data_points) > self.max_points:
            self.data_points.pop(0)
        self.update()
        
    def paintEvent(self, event):
        """Custom paint the chart with ethereal glow"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        width = self.width()
        height = self.height()
        
        if width < 10 or height < 10:
            return
            
        padding_left = 5
        padding_right = 5
        padding_top = 8
        padding_bottom = 8
        
        chart_width = width - padding_left - padding_right
        chart_height = height - padding_top - padding_bottom
        
        if chart_width < 10 or chart_height < 10:
            return
        
        # Draw subtle grid lines (very faint)
        painter.setPen(QPen(QColor(255, 255, 255, 8), 1))
        for i in range(5):
            y = padding_top + (chart_height * i / 4)
            painter.drawLine(int(padding_left), int(y), int(width - padding_right), int(y))
        
        # Calculate points
        points = []
        num_points = len(self.data_points)
        
        for i, value in enumerate(self.data_points):
            x = padding_left + (i * chart_width / (self.max_points - 1))
            y = padding_top + chart_height - (value / 100.0 * chart_height)
            points.append(QPointF(x, y))
        
        if len(points) < 2:
            return
        
        # Create path for area fill
        area_path = QPainterPath()
        area_path.moveTo(points[0].x(), padding_top + chart_height)  # Start at bottom
        area_path.lineTo(points[0])  # Go to first point
        
        for point in points[1:]:
            area_path.lineTo(point)
            
        area_path.lineTo(points[-1].x(), padding_top + chart_height)  # Go to bottom
        area_path.closeSubpath()
        
        # Draw gradient fill under curve
        gradient = QLinearGradient(0, padding_top, 0, padding_top + chart_height)
        color_top = QColor(self._color)
        color_top.setAlpha(100)
        color_bottom = QColor(self._color)
        color_bottom.setAlpha(10)
        gradient.setColorAt(0, color_top)
        gradient.setColorAt(1, color_bottom)
        
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(gradient))
        painter.drawPath(area_path)
        
        # Draw the line
        line_path = QPainterPath()
        line_path.moveTo(points[0])
        for point in points[1:]:
            line_path.lineTo(point)
        
        pen = QPen(self._color)
        pen.setWidth(2)
        pen.setCapStyle(Qt.RoundCap)
        pen.setJoinStyle(Qt.RoundJoin)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(line_path)
        
        # Draw glow effect on line
        glow_color = QColor(self._color)
        glow_color.setAlpha(50)
        glow_pen = QPen(glow_color)
        glow_pen.setWidth(6)
        glow_pen.setCapStyle(Qt.RoundCap)
        glow_pen.setJoinStyle(Qt.RoundJoin)
        painter.setPen(glow_pen)
        painter.drawPath(line_path)
        
        # Redraw main line on top
        painter.setPen(pen)
        painter.drawPath(line_path)


class PerformanceChart(QFrame):
    """Real-time performance line chart with ethereal styling"""
    
    def __init__(self, title="", color=None, max_points=60, parent=None):
        super().__init__(parent)
        
        self._color = color or AetherTheme.AETHER_BLUE
        self.max_points = max_points
        
        self.setObjectName("PerformanceChart")
        self.setStyleSheet(f"""
            #PerformanceChart {{
                background-color: {AetherTheme.BG_CARD};
                border: 1px solid {AetherTheme.BORDER_SUBTLE};
                border-radius: 20px;
            }}
            #PerformanceChart:hover {{
                border-color: {self._color}30;
            }}
        """)
        self.setMinimumHeight(160)
        
        # Floating shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 60))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(12)
        
        # Header
        header = QHBoxLayout()
        
        title_label = QLabel(title)
        title_label.setStyleSheet(f"""
            color: {AetherTheme.TEXT_SECONDARY};
            font-size: 13px;
            font-weight: 500;
            letter-spacing: 0.3px;
            background: transparent;
        """)
        header.addWidget(title_label)
        
        header.addStretch()
        
        self.value_label = QLabel("0%")
        self.value_label.setStyleSheet(f"""
            color: {self._color};
            font-size: 22px;
            font-weight: 700;
            background: transparent;
        """)
        header.addWidget(self.value_label)
        
        layout.addLayout(header)
        
        # Custom painted chart canvas
        self.chart_canvas = PerformanceChartCanvas(self._color, max_points)
        layout.addWidget(self.chart_canvas, 1)
    
    def add_data_point(self, value):
        """Add a new data point and update the chart"""
        self.chart_canvas.add_data_point(value)
        self.value_label.setText(f"{int(value)}%")


# ═══════════════════════════════════════════════════════════════════════════════
# HEALTH STATUS CARD - Floating with Refined Indicators
# ═══════════════════════════════════════════════════════════════════════════════

class HealthStatusCard(QFrame):
    """System health status with ethereal floating design"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.setObjectName("HealthStatusCard")
        self.setStyleSheet(f"""
            #HealthStatusCard {{
                background-color: {AetherTheme.BG_CARD};
                border: 1px solid {AetherTheme.BORDER_SUBTLE};
                border-radius: 20px;
            }}
            #HealthStatusCard:hover {{
                border-color: {AetherTheme.BORDER_GLOW};
            }}
        """)
        
        # Floating shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(24)
        shadow.setColor(QColor(0, 0, 0, 70))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(18)
        
        # Header
        header = QHBoxLayout()
        
        title = QLabel("System Health")
        title.setStyleSheet(f"""
            color: {AetherTheme.TEXT_PRIMARY};
            font-size: 17px;
            font-weight: 600;
            background: transparent;
        """)
        header.addWidget(title)
        
        header.addStretch()
        
        self.overall_label = QLabel("Excellent (85%)")
        self.overall_label.setStyleSheet(f"""
            color: {AetherTheme.ACCENT_TEAL};
            font-size: 14px;
            font-weight: 600;
            background: transparent;
        """)
        header.addWidget(self.overall_label)
        
        layout.addLayout(header)
        
        # Health indicators
        self.indicators = {}
        
        self.indicators['registry'] = self._create_indicator("Registry Health", AetherTheme.ACCENT_TEAL, 85)
        layout.addLayout(self.indicators['registry']['layout'])
        
        self.indicators['startup'] = self._create_indicator("Startup Optimization", AetherTheme.AETHER_BLUE, 75)
        layout.addLayout(self.indicators['startup']['layout'])
        
        self.indicators['privacy'] = self._create_indicator("Privacy & Security", AetherTheme.ACCENT_YELLOW, 80)
        layout.addLayout(self.indicators['privacy']['layout'])
        
        self.indicators['integrity'] = self._create_indicator("System Integrity", AetherTheme.ACCENT_PURPLE, 88)
        layout.addLayout(self.indicators['integrity']['layout'])
    
    def _create_indicator(self, name, color, value):
        container = QVBoxLayout()
        container.setSpacing(6)
        
        # Label row
        label_row = QHBoxLayout()
        
        name_label = QLabel(name)
        name_label.setStyleSheet(f"""
            color: {AetherTheme.TEXT_PRIMARY};
            font-size: 12px;
            background: transparent;
        """)
        label_row.addWidget(name_label)
        
        label_row.addStretch()
        
        status = "Excellent" if value >= 90 else "Good" if value >= 75 else "Fair" if value >= 60 else "Critical"
        status_color = AetherTheme.ACCENT_TEAL if value >= 90 else AetherTheme.AETHER_BLUE if value >= 75 else AetherTheme.ACCENT_YELLOW if value >= 60 else AetherTheme.ACCENT_RED
        
        status_label = QLabel(f"{status} ({value}%)")
        status_label.setStyleSheet(f"""
            color: {status_color};
            font-size: 11px;
            font-weight: 600;
            background: transparent;
        """)
        label_row.addWidget(status_label)
        
        container.addLayout(label_row)
        
        # Progress bar
        progress = QProgressBar()
        progress.setMinimum(0)
        progress.setMaximum(100)
        progress.setValue(value)
        progress.setFixedHeight(8)
        progress.setTextVisible(False)
        progress.setStyleSheet(f"""
            QProgressBar {{
                border: none;
                border-radius: 4px;
                background-color: {AetherTheme.BG_TERTIARY};
            }}
            QProgressBar::chunk {{
                background-color: {color};
                border-radius: 4px;
            }}
        """)
        container.addWidget(progress)
        
        return {
            'layout': container,
            'progress': progress,
            'status_label': status_label
        }
    
    def update_indicator(self, name, value):
        if name in self.indicators:
            indicator = self.indicators[name]
            indicator['progress'].setValue(int(value))
            
            status = "Excellent" if value >= 90 else "Good" if value >= 75 else "Fair" if value >= 60 else "Critical"
            status_color = AetherTheme.ACCENT_TEAL if value >= 90 else AetherTheme.AETHER_BLUE if value >= 75 else AetherTheme.ACCENT_YELLOW if value >= 60 else AetherTheme.ACCENT_RED
            
            indicator['status_label'].setText(f"{status} ({int(value)}%)")
            indicator['status_label'].setStyleSheet(f"""
                color: {status_color};
                font-size: 11px;
                font-weight: 600;
                background: transparent;
            """)


# ═══════════════════════════════════════════════════════════════════════════════
# SYSTEM INFO CARD
# ═══════════════════════════════════════════════════════════════════════════════

class SystemInfoCard(QFrame):
    """System information display card with ethereal styling"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.setObjectName("SystemInfoCard")
        self.setStyleSheet(f"""
            #SystemInfoCard {{
                background-color: {AetherTheme.BG_CARD};
                border: 1px solid {AetherTheme.BORDER_SUBTLE};
                border-radius: 20px;
            }}
            #SystemInfoCard:hover {{
                border-color: {AetherTheme.BORDER_GLOW};
            }}
        """)
        
        # Floating shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(24)
        shadow.setColor(QColor(0, 0, 0, 70))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(14)
        
        # Title
        title = QLabel("System Information")
        title.setStyleSheet(f"""
            color: {AetherTheme.TEXT_PRIMARY};
            font-size: 17px;
            font-weight: 600;
            background: transparent;
        """)
        layout.addWidget(title)
        
        # Info rows
        self.info_labels = {}
        
        self.info_labels['os'] = self._create_info_row("Operating System", "Loading...", "🖥️")
        layout.addLayout(self.info_labels['os']['layout'])
        
        self.info_labels['cpu'] = self._create_info_row("Processor", "Loading...", "⚡")
        layout.addLayout(self.info_labels['cpu']['layout'])
        
        self.info_labels['ram'] = self._create_info_row("Memory", "Loading...", "🧠")
        layout.addLayout(self.info_labels['ram']['layout'])
        
        self.info_labels['mobo'] = self._create_info_row("Motherboard", "Loading...", "🔧")
        layout.addLayout(self.info_labels['mobo']['layout'])
    
    def _create_info_row(self, label, value, icon):
        row = QHBoxLayout()
        row.setSpacing(12)
        
        icon_label = QLabel(icon)
        icon_label.setStyleSheet("font-size: 16px; background: transparent;")
        icon_label.setFixedWidth(22)
        row.addWidget(icon_label)
        
        name_label = QLabel(label)
        name_label.setStyleSheet(f"""
            color: {AetherTheme.TEXT_SECONDARY};
            font-size: 13px;
            background: transparent;
        """)
        row.addWidget(name_label)
        
        row.addStretch()
        
        value_label = QLabel(value)
        value_label.setStyleSheet(f"""
            color: {AetherTheme.TEXT_PRIMARY};
            font-size: 13px;
            font-weight: 500;
            background: transparent;
        """)
        row.addWidget(value_label)
        
        return {'layout': row, 'value': value_label}
    
    def update_info(self, key, value):
        if key in self.info_labels:
            self.info_labels[key]['value'].setText(str(value)[:30])


# ═══════════════════════════════════════════════════════════════════════════════
# QUICK ACTIONS CARD
# ═══════════════════════════════════════════════════════════════════════════════

class QuickActionsCard(QFrame):
    """Quick system actions card with ethereal styling"""
    
    action_triggered = Signal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.setObjectName("QuickActionsCard")
        self.setStyleSheet(f"""
            #QuickActionsCard {{
                background-color: {AetherTheme.BG_CARD};
                border: 1px solid {AetherTheme.BORDER_SUBTLE};
                border-radius: 20px;
            }}
            #QuickActionsCard:hover {{
                border-color: {AetherTheme.BORDER_GLOW};
            }}
        """)
        
        # Floating shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(24)
        shadow.setColor(QColor(0, 0, 0, 70))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(14)
        
        # Title
        title = QLabel("Quick Actions")
        title.setStyleSheet(f"""
            color: {AetherTheme.TEXT_PRIMARY};
            font-size: 17px;
            font-weight: 600;
            background: transparent;
        """)
        layout.addWidget(title)
        
        # Memory action
        mem_row = self._create_action_row("🧠", "Memory Usage", "--", "↻", AetherTheme.AETHER_BLUE)
        self.memory_value = mem_row['value']
        self.clean_ram_btn = mem_row['button']
        layout.addLayout(mem_row['layout'])
        
        # Temp files action
        temp_row = self._create_action_row("🗂️", "Temp Files", "--", "🗑️", AetherTheme.ACCENT_TEAL)
        self.temp_files_label = temp_row['value']
        self.cleanup_btn = temp_row['button']
        layout.addLayout(temp_row['layout'])
        
        # Status
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet(f"""
            color: {AetherTheme.TEXT_MUTED};
            font-size: 11px;
            background: transparent;
        """)
        layout.addWidget(self.status_label)
    
    def _create_action_row(self, icon, label, value, btn_icon, color):
        row = QHBoxLayout()
        row.setSpacing(12)
        
        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet("font-size: 16px; background: transparent;")
        row.addWidget(icon_lbl)
        
        name_lbl = QLabel(label)
        name_lbl.setStyleSheet(f"""
            color: {AetherTheme.TEXT_SECONDARY};
            font-size: 13px;
            background: transparent;
        """)
        row.addWidget(name_lbl)
        
        row.addStretch()
        
        value_lbl = QLabel(value)
        value_lbl.setStyleSheet(f"""
            color: {AetherTheme.TEXT_PRIMARY};
            font-size: 18px;
            font-weight: 700;
            background: transparent;
        """)
        row.addWidget(value_lbl)
        
        btn = QLabel(btn_icon)
        btn.setStyleSheet(f"color: {color}; font-size: 16px; background: transparent;")
        btn.setCursor(Qt.PointingHandCursor)
        row.addWidget(btn)
        
        return {'layout': row, 'value': value_lbl, 'button': btn}


# ═══════════════════════════════════════════════════════════════════════════════
# RECOMMENDATIONS CARD - Ethereal Floating
# ═══════════════════════════════════════════════════════════════════════════════

class RecommendationsCard(QFrame):
    """System status recommendations card with ethereal styling"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.setObjectName("RecommendationsCard")
        self.setStyleSheet(f"""
            #RecommendationsCard {{
                background-color: {AetherTheme.BG_CARD};
                border: 1px solid {AetherTheme.BORDER_SUBTLE};
                border-radius: 20px;
            }}
            #RecommendationsCard:hover {{
                border-color: {AetherTheme.BORDER_GLOW};
            }}
        """)
        
        # Floating shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(24)
        shadow.setColor(QColor(0, 0, 0, 70))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(14)
        
        # Title
        title = QLabel("System Status")
        title.setStyleSheet(f"""
            color: {AetherTheme.TEXT_PRIMARY};
            font-size: 17px;
            font-weight: 600;
            background: transparent;
        """)
        layout.addWidget(title)
        
        # CPU health
        cpu_row = self._create_status_row("🖥️", "CPU Health", "--")
        self.cpu_health_value = cpu_row['value']
        self.cpu_trend = cpu_row['trend']
        layout.addLayout(cpu_row['layout'])
        
        # Memory health
        mem_row = self._create_status_row("🧠", "Memory Health", "--")
        self.memory_health_value = mem_row['value']
        self.memory_trend = mem_row['trend']
        layout.addLayout(mem_row['layout'])
        
        # Overall health
        health_row = self._create_status_row("❤️", "Overall Health", "--")
        self.overall_health_value = health_row['value']
        self.overall_trend = health_row['trend']
        layout.addLayout(health_row['layout'])
    
    def _create_status_row(self, icon, label, value):
        row = QHBoxLayout()
        row.setSpacing(12)
        
        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet("font-size: 16px; background: transparent;")
        row.addWidget(icon_lbl)
        
        name_lbl = QLabel(label)
        name_lbl.setStyleSheet(f"""
            color: {AetherTheme.TEXT_SECONDARY};
            font-size: 13px;
            background: transparent;
        """)
        row.addWidget(name_lbl)
        
        row.addStretch()
        
        value_lbl = QLabel(value)
        value_lbl.setStyleSheet(f"""
            color: {AetherTheme.TEXT_PRIMARY};
            font-size: 18px;
            font-weight: 700;
            background: transparent;
        """)
        row.addWidget(value_lbl)
        
        trend_lbl = QLabel("")
        trend_lbl.setStyleSheet(f"font-size: 12px; background: transparent;")
        row.addWidget(trend_lbl)
        
        return {'layout': row, 'value': value_lbl, 'trend': trend_lbl}


# ═══════════════════════════════════════════════════════════════════════════════
# SYSTEM PERFORMANCE CARD - Ethereal Floating
# ═══════════════════════════════════════════════════════════════════════════════

class SystemPerformanceCard(QFrame):
    """System performance metrics card with ethereal styling"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.setObjectName("SystemPerformanceCard")
        self.setStyleSheet(f"""
            #SystemPerformanceCard {{
                background-color: {AetherTheme.BG_CARD};
                border: 1px solid {AetherTheme.BORDER_SUBTLE};
                border-radius: 20px;
            }}
            #SystemPerformanceCard:hover {{
                border-color: {AetherTheme.BORDER_GLOW};
            }}
        """)
        
        # Floating shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(24)
        shadow.setColor(QColor(0, 0, 0, 70))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(14)
        
        # Title
        title = QLabel("System Performance")
        title.setStyleSheet(f"""
            color: {AetherTheme.TEXT_PRIMARY};
            font-size: 17px;
            font-weight: 600;
            background: transparent;
        """)
        layout.addWidget(title)
        
        # Uptime
        uptime_row = self._create_perf_row("⏱️", "System Uptime", "--")
        self.uptime_value = uptime_row['value']
        layout.addLayout(uptime_row['layout'])
        
        # Processes
        proc_row = self._create_perf_row("⚙️", "Active Processes", "--")
        self.processes_value = proc_row['value']
        layout.addLayout(proc_row['layout'])
        
        # Boot time
        boot_row = self._create_perf_row("🚀", "Boot Status", "--")
        self.boot_time_value = boot_row['value']
        layout.addLayout(boot_row['layout'])
    
    def _create_perf_row(self, icon, label, value):
        row = QHBoxLayout()
        row.setSpacing(12)
        
        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet("font-size: 16px; background: transparent;")
        row.addWidget(icon_lbl)
        
        name_lbl = QLabel(label)
        name_lbl.setStyleSheet(f"""
            color: {AetherTheme.TEXT_SECONDARY};
            font-size: 13px;
            background: transparent;
        """)
        row.addWidget(name_lbl)
        
        row.addStretch()
        
        value_lbl = QLabel(value)
        value_lbl.setStyleSheet(f"""
            color: {AetherTheme.TEXT_PRIMARY};
            font-size: 18px;
            font-weight: 700;
            background: transparent;
        """)
        row.addWidget(value_lbl)
        
        return {'layout': row, 'value': value_lbl}


# ═══════════════════════════════════════════════════════════════════════════════
# HARDWARE DETAIL CARD - Ethereal Floating
# ═══════════════════════════════════════════════════════════════════════════════

class HardwareDetailCard(QFrame):
    """Detailed hardware info card with mini chart and ethereal styling"""
    
    def __init__(self, title="", color=None, parent=None):
        super().__init__(parent)
        
        self._color = color or AetherTheme.AETHER_BLUE
        self._title = title
        
        self.setObjectName("HardwareDetailCard")
        self.setStyleSheet(f"""
            #HardwareDetailCard {{
                background-color: {AetherTheme.BG_CARD};
                border: 1px solid {AetherTheme.BORDER_SUBTLE};
                border-radius: 20px;
            }}
            #HardwareDetailCard:hover {{
                border-color: {self._color}40;
            }}
        """)
        self.setMinimumHeight(280)
        
        # Floating shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(24)
        shadow.setColor(QColor(0, 0, 0, 70))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)
        
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(24, 20, 24, 20)
        self.main_layout.setSpacing(10)
        
        # Title
        self.title_label = QLabel(title)
        self.title_label.setStyleSheet(f"""
            color: {AetherTheme.TEXT_PRIMARY};
            font-size: 15px;
            font-weight: 600;
            background: transparent;
        """)
        self.main_layout.addWidget(self.title_label)
        
        # Subtitle (hardware name)
        self.subtitle_label = QLabel("")
        self.subtitle_label.setStyleSheet(f"""
            color: {AetherTheme.TEXT_MUTED};
            font-size: 11px;
            background: transparent;
        """)
        self.subtitle_label.setWordWrap(True)
        self.main_layout.addWidget(self.subtitle_label)
        
        # Detail labels storage
        self.detail_labels = {}
        self.value_history = []
        self.mini_chart = None
        self.mini_series = None
        self.mini_chart_view = None
    
    def add_mini_chart(self, series_name="Usage"):
        """Add a mini line chart to this card"""
        if self.mini_chart:
            return
        
        self.mini_series = QLineSeries()
        self.mini_chart = QChart()
        self.mini_chart.addSeries(self.mini_series)
        self.mini_chart.setBackgroundVisible(False)
        self.mini_chart.legend().setVisible(False)
        self.mini_chart.setMargins(QMargins(0, 0, 0, 0))
        
        # Axes
        axis_x = QValueAxis()
        axis_x.setRange(0, 14)
        axis_x.setVisible(False)
        
        axis_y = QValueAxis()
        axis_y.setRange(0, 100)
        axis_y.setVisible(False)
        
        self.mini_chart.addAxis(axis_x, Qt.AlignBottom)
        self.mini_chart.addAxis(axis_y, Qt.AlignLeft)
        self.mini_series.attachAxis(axis_x)
        self.mini_series.attachAxis(axis_y)
        
        # Style line
        pen = QPen(QColor(self._color))
        pen.setWidth(2)
        self.mini_series.setPen(pen)
        
        # Chart view
        self.mini_chart_view = QChartView(self.mini_chart)
        self.mini_chart_view.setRenderHint(QPainter.Antialiasing)
        self.mini_chart_view.setStyleSheet("background: transparent;")
        self.mini_chart_view.setFixedHeight(80)
        
        self.main_layout.insertWidget(2, self.mini_chart_view)
        self.value_history = [0] * 15
    
    def update_chart(self, value):
        """Update the mini chart with a new value"""
        if not self.mini_series:
            self.add_mini_chart()
        
        self.value_history.append(value)
        if len(self.value_history) > 15:
            self.value_history.pop(0)
        
        self.mini_series.clear()
        for i, v in enumerate(self.value_history):
            self.mini_series.append(i, v)
    
    def update_details(self, data_dict):
        """Update the detail key-value pairs"""
        for key, value in data_dict.items():
            if key not in self.detail_labels:
                # Create new row
                row = QHBoxLayout()
                row.setSpacing(8)
                
                key_label = QLabel(key)
                key_label.setStyleSheet(f"""
                    color: {AetherTheme.TEXT_SECONDARY};
                    font-size: 11px;
                    background: transparent;
                """)
                row.addWidget(key_label)
                
                row.addStretch()
                
                value_label = QLabel(str(value))
                value_label.setStyleSheet(f"""
                    color: {AetherTheme.TEXT_PRIMARY};
                    font-size: 11px;
                    font-weight: 500;
                    background: transparent;
                """)
                row.addWidget(value_label)
                
                self.main_layout.addLayout(row)
                self.detail_labels[key] = value_label
            else:
                self.detail_labels[key].setText(str(value))


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN DASHBOARD CLASS - MISSION CONTROL INTERFACE
# ═══════════════════════════════════════════════════════════════════════════════

class AetherDashboard(QWidget, ControllerNavigationMixin):
    """
    Mission Control Interface - NOT a statistics dashboard.
    
    Visual Hierarchy:
    1. HERO: System State (dominates)
    2. RECOMMENDATION: Why it matters (intelligence)
    3. SECONDARY: Metrics (deferred, muted)
    4. BACKGROUND: Charts (atmospheric, collapsed)
    
    Intent: Answer "Is my system okay?" and "Do I need to do something?"
    """
    
    navigate_to = Signal(str)
    
    def __init__(self, hardware_monitor=None, parent=None):
        super().__init__(parent)
        
        self.hardware_monitor = hardware_monitor
        self.metric_cards = {}
        self.charts = {}
        self.gpu_cards = []
        self.disk_cards = []
        self.network_cards = []
        
        # For backward compatibility
        self.health_status_card = None
        self.system_info_card = None
        self.cpu_detail_card = None
        self.memory_detail_card = None
        self.system_detail_card = None
        
        self.init_controller_navigation()
        self.init_ui()
    
    def init_ui(self):
        """Initialize the mission control interface"""
        # Main scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet(f"""
            QScrollArea {{
                background-color: {AetherTheme.BG_PRIMARY};
                border: none;
            }}
            QScrollBar:vertical {{
                background-color: transparent;
                width: 6px;
                margin: 4px 2px;
            }}
            QScrollBar::handle:vertical {{
                background-color: rgba(255, 255, 255, 0.15);
                border-radius: 3px;
                min-height: 40px;
            }}
            QScrollBar::handle:vertical:hover {{
                background-color: rgba(255, 255, 255, 0.25);
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """)
        
        # Content widget - Layer 1 (Background/Atmospheric)
        content = QWidget()
        content.setStyleSheet(f"background-color: {AetherTheme.BG_PRIMARY};")
        
        layout = QVBoxLayout(content)
        layout.setContentsMargins(40, 32, 40, 40)
        layout.setSpacing(20)
        
        # ═══════════════════════════════════════════════════════════
        # MINIMAL HEADER - Not competing with hero
        # ═══════════════════════════════════════════════════════════
        
        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 8)
        
        # Date/time context (very muted)
        from datetime import datetime
        time_label = QLabel(datetime.now().strftime("%A, %B %d"))
        time_label.setStyleSheet(f"""
            color: rgba(255, 255, 255, 0.3);
            font-size: 12px;
            background: transparent;
        """)
        header.addWidget(time_label)
        
        header.addStretch()
        
        layout.addLayout(header)
        
        # ═══════════════════════════════════════════════════════════
        # HERO: SYSTEM STATE - The ONE dominant element
        # ═══════════════════════════════════════════════════════════
        
        self.hero_state = HeroSystemState()
        self.hero_state.set_state("stable", 81, "All systems operating normally")
        layout.addWidget(self.hero_state)
        
        # ═══════════════════════════════════════════════════════════
        # RECOMMENDATION STRIP - The "why it matters" layer
        # ═══════════════════════════════════════════════════════════
        
        self.recommendation = RecommendationStrip()
        self.recommendation.set_recommendation(
            "✓", 
            "Memory usage is stable — no action needed",
            "",
            "",
            "low"
        )
        self.recommendation.action_clicked.connect(lambda k: self.navigate_to.emit(k))
        layout.addWidget(self.recommendation)
        
        layout.addSpacing(8)
        
        # ═══════════════════════════════════════════════════════════
        # SECONDARY METRICS - Deferred, not competing
        # Row of 4 subdued metric displays
        # ═══════════════════════════════════════════════════════════
        
        metrics_row = QHBoxLayout()
        metrics_row.setSpacing(12)
        
        # CPU - Secondary
        cpu_metric = SecondaryMetric("CPU", "⚡", AetherTheme.GRAPH_CPU)
        cpu_metric.update_value(0, "Loading...")
        cpu_metric.clicked.connect(lambda: self.navigate_to.emit("monitor"))
        metrics_row.addWidget(cpu_metric)
        self.metric_cards["cpu"] = cpu_metric
        
        # GPU - Secondary
        gpu_metric = SecondaryMetric("GPU", "◈", AetherTheme.GRAPH_GPU)
        gpu_metric.update_value(0, "Loading...")
        gpu_metric.clicked.connect(lambda: self.navigate_to.emit("monitor"))
        metrics_row.addWidget(gpu_metric)
        self.metric_cards["gpu"] = gpu_metric
        
        # RAM - Secondary
        ram_metric = SecondaryMetric("RAM", "▣", AetherTheme.GRAPH_RAM)
        ram_metric.update_value(0, "Loading...")
        ram_metric.set_action_button("↻")  # Add clean RAM button
        ram_metric.clicked.connect(lambda: self.navigate_to.emit("monitor"))
        ram_metric.action_clicked.connect(self._on_clean_ram_clicked)  # Connect to RAM cleaner
        metrics_row.addWidget(ram_metric)
        self.metric_cards["ram"] = ram_metric
        
        # Storage - Secondary
        storage_metric = SecondaryMetric("Storage", "◧", AetherTheme.GRAPH_STORAGE)
        storage_metric.update_value(0, "Loading...")
        storage_metric.clicked.connect(lambda: self.navigate_to.emit("cleanup"))
        metrics_row.addWidget(storage_metric)
        self.metric_cards["storage"] = storage_metric
        
        layout.addLayout(metrics_row)
        
        # ═══════════════════════════════════════════════════════════
        # BACKGROUNDED CHARTS - Atmospheric, not demanding
        # ═══════════════════════════════════════════════════════════
        
        charts_row = QHBoxLayout()
        charts_row.setSpacing(12)
        
        cpu_chart = BackgroundedChart("CPU Usage", AetherTheme.GRAPH_CPU)
        charts_row.addWidget(cpu_chart)
        self.charts["cpu"] = cpu_chart
        
        mem_chart = BackgroundedChart("Memory Usage", AetherTheme.GRAPH_RAM)
        charts_row.addWidget(mem_chart)
        self.charts["memory"] = mem_chart
        
        layout.addLayout(charts_row)
        
        # ═══════════════════════════════════════════════════════════
        # HEALTH BREAKDOWN - Collapsed, detail on demand
        # ═══════════════════════════════════════════════════════════
        
        layout.addSpacing(8)
        
        # Section label (very muted)
        health_label = QLabel("HEALTH BREAKDOWN")
        health_label.setStyleSheet(f"""
            color: rgba(255, 255, 255, 0.25);
            font-size: 10px;
            font-weight: 600;
            letter-spacing: 1.5px;
            background: transparent;
        """)
        layout.addWidget(health_label)
        
        # Health indicators row
        health_row = QHBoxLayout()
        health_row.setSpacing(12)
        
        self.health_indicators = {}
        
        indicators = [
            ("Registry", "registry", 0, AetherTheme.ACCENT_TEAL),
            ("Startup", "startup", 0, AetherTheme.AETHER_BLUE),
            ("Privacy", "privacy", 0, AetherTheme.ACCENT_PURPLE),
            ("Integrity", "integrity", 0, AetherTheme.ACCENT_TEAL),
        ]
        
        for name, key, value, color in indicators:
            indicator = self._create_health_indicator(name, value, color)
            health_row.addWidget(indicator['widget'])
            self.health_indicators[key] = indicator
        
        layout.addLayout(health_row)
        
        # ═══════════════════════════════════════════════════════════
        # SYSTEM INFO - Collapsed section
        # ═══════════════════════════════════════════════════════════
        
        layout.addSpacing(16)
        
        info_label = QLabel("SYSTEM INFORMATION")
        info_label.setStyleSheet(f"""
            color: rgba(255, 255, 255, 0.25);
            font-size: 10px;
            font-weight: 600;
            letter-spacing: 1.5px;
            background: transparent;
        """)
        layout.addWidget(info_label)
        
        # System info in a single subdued row
        self.system_info_row = QWidget()
        self.system_info_row.setFixedHeight(48)
        info_layout = QHBoxLayout(self.system_info_row)
        info_layout.setContentsMargins(0, 8, 0, 8)
        info_layout.setSpacing(32)
        
        self.info_labels = {}
        
        info_items = [
            ("os", "OS", "Loading..."),
            ("cpu", "CPU", "Loading..."),
            ("ram", "RAM", "Loading..."),
            ("mobo", "Board", "Loading..."),
        ]
        
        for key, label, default in info_items:
            item_layout = QHBoxLayout()
            item_layout.setSpacing(8)
            
            name = QLabel(label)
            name.setStyleSheet(f"color: rgba(255, 255, 255, 0.35); font-size: 11px; background: transparent;")
            item_layout.addWidget(name)
            
            value = QLabel(default)
            value.setStyleSheet(f"color: {AetherTheme.TEXT_SECONDARY}; font-size: 11px; background: transparent;")
            item_layout.addWidget(value)
            
            self.info_labels[key] = value
            info_layout.addLayout(item_layout)
        
        info_layout.addStretch()
        layout.addWidget(self.system_info_row)
        
        # ═══════════════════════════════════════════════════════════
        # DETAILED MONITORING - Hidden by default, expandable
        # ═══════════════════════════════════════════════════════════
        
        layout.addSpacing(24)
        
        detail_header = QHBoxLayout()
        
        detail_label = QLabel("DETAILED MONITORING")
        detail_label.setStyleSheet(f"""
            color: rgba(255, 255, 255, 0.25);
            font-size: 10px;
            font-weight: 600;
            letter-spacing: 1.5px;
            background: transparent;
        """)
        detail_header.addWidget(detail_label)
        detail_header.addStretch()
        
        layout.addLayout(detail_header)
        
        # Detail cards in grid - smaller, deferred
        detail_grid = QGridLayout()
        detail_grid.setSpacing(12)
        
        # CPU Detail
        self.cpu_detail_card = HardwareDetailCard("CPU", AetherTheme.GRAPH_CPU)
        detail_grid.addWidget(self.cpu_detail_card, 0, 0)
        
        # Memory Detail
        self.memory_detail_card = HardwareDetailCard("Memory", AetherTheme.GRAPH_RAM)
        detail_grid.addWidget(self.memory_detail_card, 0, 1)
        
        # System Detail
        self.system_detail_card = HardwareDetailCard("System", AetherTheme.AETHER_BLUE)
        detail_grid.addWidget(self.system_detail_card, 0, 2)
        
        layout.addLayout(detail_grid)
        
        # GPU cards
        gpu_row = QHBoxLayout()
        gpu_row.setSpacing(12)
        
        for i in range(3):
            gpu_detail = HardwareDetailCard(f"GPU {i+1}", AetherTheme.GRAPH_GPU)
            if i > 0:
                gpu_detail.setVisible(False)
            gpu_row.addWidget(gpu_detail)
            self.gpu_cards.append(gpu_detail)
        
        layout.addLayout(gpu_row)
        
        # Disk cards
        disk_row = QHBoxLayout()
        disk_row.setSpacing(12)
        
        for i in range(3):
            disk_detail = HardwareDetailCard(f"Disk {i+1}", AetherTheme.GRAPH_STORAGE)
            if i > 0:
                disk_detail.setVisible(False)
            disk_row.addWidget(disk_detail)
            self.disk_cards.append(disk_detail)
        
        layout.addLayout(disk_row)
        
        # Network cards
        network_row = QHBoxLayout()
        network_row.setSpacing(12)
        
        for i in range(3):
            net_detail = HardwareDetailCard(f"Network {i+1}", AetherTheme.AETHER_BLUE)
            if i > 0:
                net_detail.setVisible(False)
            network_row.addWidget(net_detail)
            self.network_cards.append(net_detail)
        
        layout.addLayout(network_row)
        
        # Bottom padding
        layout.addStretch()
        
        # Set up scroll area
        scroll.setWidget(content)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)
        
        # Create HealthStatusCard for compatibility
        self.health_status_card = HealthStatusCard()
        self.system_info_card = SystemInfoCard()
    
    def _create_health_indicator(self, name: str, value: int, color: str) -> dict:
        """Create a compact health indicator"""
        widget = QWidget()
        widget.setFixedHeight(56)
        
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 10, 16, 10)
        layout.setSpacing(6)
        
        # Header row
        header = QHBoxLayout()
        
        name_label = QLabel(name)
        name_label.setStyleSheet(f"color: rgba(255, 255, 255, 0.5); font-size: 11px; background: transparent;")
        header.addWidget(name_label)
        
        header.addStretch()
        
        # Status
        status = "Good" if value >= 75 else "Fair" if value >= 60 else "Low"
        status_color = color if value >= 75 else AetherTheme.ACCENT_YELLOW if value >= 60 else AetherTheme.ACCENT_RED
        
        value_label = QLabel(f"{status} ({value}%)")
        value_label.setStyleSheet(f"color: {status_color}; font-size: 11px; font-weight: 500; background: transparent;")
        header.addWidget(value_label)
        
        layout.addLayout(header)
        
        # Progress bar (thin)
        progress = QProgressBar()
        progress.setMinimum(0)
        progress.setMaximum(100)
        progress.setValue(value)
        progress.setFixedHeight(4)
        progress.setTextVisible(False)
        progress.setStyleSheet(f"""
            QProgressBar {{
                border: none;
                border-radius: 2px;
                background-color: rgba(255, 255, 255, 0.08);
            }}
            QProgressBar::chunk {{
                background-color: {color};
                border-radius: 2px;
            }}
        """)
        layout.addWidget(progress)
        
        return {
            'widget': widget,
            'progress': progress,
            'value_label': value_label,
            'color': color
        }
    
    def update_health_indicator(self, key: str, value: int):
        """Update a health indicator"""
        if key in self.health_indicators:
            ind = self.health_indicators[key]
            ind['progress'].setValue(int(value))
            
            status = "Good" if value >= 75 else "Fair" if value >= 60 else "Low"
            status_color = ind['color'] if value >= 75 else AetherTheme.ACCENT_YELLOW if value >= 60 else AetherTheme.ACCENT_RED
            
            ind['value_label'].setText(f"{status} ({int(value)}%)")
            ind['value_label'].setStyleSheet(f"color: {status_color}; font-size: 11px; font-weight: 500; background: transparent;")
    
    def update_system_state(self, health: int, cpu: int, ram: int, issues: list = None):
        """Update the hero system state based on metrics"""
        # Determine state
        if health >= 80 and cpu < 80 and ram < 85:
            state = "stable"
            insight = "All systems operating normally"
        elif cpu >= 80 or ram >= 85:
            state = "attention"
            if cpu >= 80:
                insight = f"High CPU usage detected ({cpu}%)"
            else:
                insight = f"Memory usage elevated ({ram}%)"
        else:
            state = "optimizing"
            insight = "System optimization in progress"
        
        # Check for issues
        if issues and len(issues) > 0:
            state = "attention"
            insight = issues[0]
        
        self.hero_state.set_state(state, health, insight)
        
        # Update recommendation
        if state == "stable":
            self.recommendation.set_recommendation(
                "✓", "System healthy — no action needed", "", "", "low"
            )
        elif state == "attention":
            self.recommendation.set_recommendation(
                "⚠", insight, "Fix", "tweaks", "high"
            )
        else:
            self.recommendation.set_recommendation(
                "⟳", "Optimization running...", "", "", "medium"
            )
    
    def _on_clean_ram_clicked(self):
        """Handle RAM clean button click"""
        from PySide6.QtWidgets import QMessageBox
        from core.memory_cleaner import optimize_memory, is_admin
        
        # Show working state
        ram_card = self.metric_cards.get("ram")
        if ram_card:
            original_subtitle = ram_card._subtitle
            ram_card.update_value(ram_card._value, "Cleaning...")
        
        # Run memory optimization in background
        try:
            success, message, freed_mb = optimize_memory()
            
            if success:
                # Show success message
                msg_box = QMessageBox(self)
                msg_box.setWindowTitle("Memory Optimized")
                msg_box.setText(message)
                
                if not is_admin():
                    msg_box.setInformativeText(
                        "\nTip: Run Aether as Administrator for deeper cleaning "
                        "(standby lists, modified pages)"
                    )
                
                msg_box.setIcon(QMessageBox.Information)
                msg_box.setStyleSheet(f"""
                    QMessageBox {{
                        background-color: {AetherTheme.BG_SECONDARY};
                    }}
                    QLabel {{
                        color: {AetherTheme.TEXT_PRIMARY};
                    }}
                    QPushButton {{
                        background-color: {AetherTheme.AETHER_BLUE};
                        color: white;
                        border: none;
                        padding: 8px 16px;
                        border-radius: 6px;
                        min-width: 80px;
                    }}
                    QPushButton:hover {{
                        background-color: {AetherTheme.ACCENT_TEAL};
                    }}
                """)
                msg_box.exec()
            else:
                # Show error
                QMessageBox.warning(
                    self,
                    "Memory Optimization Failed",
                    message,
                    QMessageBox.Ok
                )
        
        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"Failed to optimize memory:\n{str(e)}",
                QMessageBox.Ok
            )
        
        finally:
            # Restore original subtitle
            if ram_card:
                ram_card.update_value(ram_card._value, original_subtitle)
    
    def update_metrics(self, metrics: dict):
        """Update dashboard with new metrics data"""
        try:
            # Get data from metrics
            cpu_data = metrics.get("cpu", {})
            gpu_data = metrics.get("gpu", {})
            memory_data = metrics.get("memory", {})
            disk_data = metrics.get("storage", {})
            network_data = metrics.get("network", {})
            system_data = metrics.get("system", {})
            
            # ═══════════════════════════════════════════════════════
            # SECONDARY METRICS (Deferred row)
            # ═══════════════════════════════════════════════════════
            
            # CPU
            cpu_usage = cpu_data.get("usage_percent", cpu_data.get("usage", 0))
            cpu_freq = cpu_data.get("frequency_mhz", cpu_data.get("clock_speed", 0))
            self.metric_cards["cpu"].update_value(int(cpu_usage), f"{cpu_freq:.0f} MHz" if cpu_freq else "")
            
            # Add to backgrounded chart
            if "cpu" in self.charts:
                self.charts["cpu"].add_data_point(cpu_usage)
            
            # GPU
            gpu_usage = 0
            gpu_temp = None
            if isinstance(gpu_data, list) and len(gpu_data) > 0:
                gpu = gpu_data[0]
                gpu_usage = gpu.get("usage_percent", gpu.get("usage", 0))
                gpu_temp = gpu.get("temperature_c")
            elif isinstance(gpu_data, dict):
                gpus = gpu_data.get("gpus", [])
                if gpus:
                    gpu_usage = gpus[0].get("usage_percent", 0)
                    gpu_temp = gpus[0].get("temperature_c")
            
            self.metric_cards["gpu"].update_value(int(gpu_usage), f"{gpu_temp}°C" if gpu_temp else "")
            
            # Memory
            mem_percent = memory_data.get("used_percent", memory_data.get("usage_percent", 0))
            mem_used = memory_data.get("used_gb", 0)
            mem_total = memory_data.get("total_gb", 0)
            self.metric_cards["ram"].update_value(int(mem_percent), f"{mem_used:.1f} / {mem_total:.1f} GB")
            
            if "memory" in self.charts:
                self.charts["memory"].add_data_point(mem_percent)
            
            # Storage
            drives = disk_data.get("drives", [])
            disk_usage = 0
            disk_free = 0
            if drives:
                drive = drives[0]
                disk_usage = drive.get("usage_percent", 0)
                disk_free = drive.get("free_gb", 0)
            self.metric_cards["storage"].update_value(int(disk_usage), f"{disk_free:.1f} GB free" if disk_free else "")
            
            # ═══════════════════════════════════════════════════════
            # HERO SYSTEM STATE - Update based on metrics
            # ═══════════════════════════════════════════════════════
            
            # Calculate overall health
            cpu_health = max(0, 100 - cpu_usage)
            mem_health = max(0, 100 - mem_percent)
            overall_health = int((cpu_health + mem_health) / 2)
            
            # Check for issues
            issues = []
            if cpu_usage >= 85:
                issues.append(f"High CPU usage detected ({int(cpu_usage)}%)")
            if mem_percent >= 90:
                issues.append(f"Memory nearly full ({int(mem_percent)}%)")
            if disk_usage >= 95:
                issues.append(f"Storage critically low ({int(disk_free)} GB free)")
            
            self.update_system_state(overall_health, int(cpu_usage), int(mem_percent), issues)
            
            # ═══════════════════════════════════════════════════════
            # HEALTH INDICATORS
            # ═══════════════════════════════════════════════════════
            
            # Compute health scores dynamically from real system metrics
            # Registry: inversely proportional to number of running services
            try:
                import psutil as _ps
                service_count = len([s for s in _ps.win_service_iter()])
                registry_health = max(50, min(100, 100 - int(service_count * 0.1)))
            except Exception:
                registry_health = max(60, int(100 - cpu_usage * 0.3))
            
            # Startup: based on actual CPU load and boot responsiveness
            startup_health = max(30, int(100 - cpu_usage * 0.6))
            
            # Privacy: high base (no telemetry analysis yet), reduced by network activity
            net_bytes_sent = network_data.get('bytes_sent', 0)
            privacy_health = max(50, int(100 - min(30, (net_bytes_sent / 1_000_000) * 0.001)))
            
            # Integrity: based on memory and disk health
            integrity_health = max(40, int((100 - mem_percent) * 0.4 + (100 - disk_usage) * 0.6))
            
            self.update_health_indicator("registry", registry_health)
            self.update_health_indicator("startup", startup_health)
            self.update_health_indicator("privacy", privacy_health)
            self.update_health_indicator("integrity", integrity_health)
            
            # ═══════════════════════════════════════════════════════
            # SYSTEM INFO ROW
            # ═══════════════════════════════════════════════════════
            
            if 'os' in self.info_labels:
                self.info_labels['os'].setText(system_data.get('os_name', 'Unavailable'))
            if 'cpu' in self.info_labels:
                cpu_name = cpu_data.get('name', cpu_data.get('model', 'Unknown'))
                self.info_labels['cpu'].setText(cpu_name[:25] if len(cpu_name) > 25 else cpu_name)
            if 'ram' in self.info_labels:
                self.info_labels['ram'].setText(f"{mem_total:.1f} GB")
            if 'mobo' in self.info_labels:
                self.info_labels['mobo'].setText(system_data.get('model', 'Unknown')[:20])
            
            # ═══════════════════════════════════════════════════════
            # DETAIL CARDS (for backward compatibility)
            # ═══════════════════════════════════════════════════════
            
            if self.cpu_detail_card:
                cpu_name = cpu_data.get('name', cpu_data.get('model', 'Unknown CPU'))
                self.cpu_detail_card.subtitle_label.setText(cpu_name)
                cpu_temp = cpu_data.get('temperature_c', 0)
                self.cpu_detail_card.update_chart(cpu_usage)
                self.cpu_detail_card.update_details({
                    "Usage": f"{cpu_usage:.1f}%",
                    "Temperature": f"{cpu_temp:.1f}°C" if cpu_temp else "N/A",
                    "Cores": f"{cpu_data.get('cores', 'N/A')}",
                    "Frequency": f"{cpu_freq:.0f} MHz" if cpu_freq else "N/A",
                })
            
            if self.memory_detail_card:
                self.memory_detail_card.subtitle_label.setText(f"{mem_total:.1f} GB Total")
                self.memory_detail_card.update_chart(mem_percent)
                self.memory_detail_card.update_details({
                    "Usage": f"{mem_percent:.1f}%",
                    "Used": f"{mem_used:.2f} GB",
                    "Available": f"{memory_data.get('available_gb', 0):.2f} GB",
                    "Total": f"{mem_total:.2f} GB",
                })
            
            # GPU cards
            gpus = []
            if isinstance(gpu_data, list):
                gpus = gpu_data
            elif isinstance(gpu_data, dict):
                gpus = gpu_data.get('gpus', [])
            
            if gpus and len(self.gpu_cards) > 0:
                for i, gpu in enumerate(gpus[:3]):
                    if i < len(self.gpu_cards):
                        gpu_card = self.gpu_cards[i]
                        gpu_load = gpu.get('usage', gpu.get('usage_percent', 0))
                        gpu_temp = gpu.get('temperature_c', 0)
                        gpu_name = gpu.get('name', 'Unknown GPU')
                        
                        gpu_card.subtitle_label.setText(gpu_name)
                        gpu_card.update_chart(gpu_load)
                        gpu_card.update_details({
                            "Load": f"{gpu_load:.1f}%",
                            "Temperature": f"{gpu_temp:.1f}°C" if gpu_temp > 0 else "N/A",
                            "VRAM": f"{gpu.get('memory_used_mb', 0):.0f} MB",
                        })
                        gpu_card.setVisible(True)
            
            # Disk cards
            if drives and len(self.disk_cards) > 0:
                for i, disk in enumerate(drives[:3]):
                    if i < len(self.disk_cards):
                        disk_card = self.disk_cards[i]
                        disk_card.subtitle_label.setText(f"{disk.get('device', f'Drive {i+1}')}")
                        disk_card.update_details({
                            "Usage": f"{disk.get('usage_percent', 0):.1f}%",
                            "Free": f"{disk.get('free_gb', 0):.1f} GB",
                            "Total": f"{disk.get('total_gb', 0):.1f} GB",
                        })
                        disk_card.setVisible(True)
            
            # Network cards
            interfaces = []
            if isinstance(network_data, dict):
                interfaces = network_data.get('interfaces', [])
            
            if interfaces and len(self.network_cards) > 0:
                card_idx = 0
                for iface in interfaces[:3]:
                    if card_idx < len(self.network_cards):
                        net_card = self.network_cards[card_idx]
                        net_card.subtitle_label.setText(iface.get('name', 'Unknown'))
                        net_sent = iface.get('bytes_sent', 0) / 1024 / 1024
                        net_recv = iface.get('bytes_recv', 0) / 1024 / 1024
                        net_card.update_details({
                            "Sent": f"{net_sent:.1f} MB",
                            "Received": f"{net_recv:.1f} MB",
                        })
                        net_card.setVisible(True)
                        card_idx += 1
            
            # System detail card
            if self.system_detail_card:
                self.system_detail_card.subtitle_label.setText(system_data.get('os_name', 'Windows'))
                uptime_hours = system_data.get('uptime_hours', 0)
                self.system_detail_card.update_details({
                    "CPU": cpu_data.get('name', 'Unknown')[:20],
                    "RAM": f"{mem_total:.1f} GB",
                    "Uptime": f"{int(uptime_hours/24)}d {int(uptime_hours%24)}h",
                })
            
        except Exception as e:
            print(f"Error updating metrics: {e}")
    
    def _update_health_scores(self):
        """Update health score calculations"""
        pass  # Handled in update_metrics now
    
    def get_navigable_elements(self):
        """Get elements for controller navigation"""
        elements = []
        for key, card in self.metric_cards.items():
            elements.append(card)
        return elements


# Compatibility alias
ModernDashboardPage = AetherDashboard
