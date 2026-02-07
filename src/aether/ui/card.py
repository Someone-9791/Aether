"""
Modern Card Component
Enhanced card widgets matching Sparkle's design
"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame
from PySide6.QtCore import Qt, Signal, QPropertyAnimation, QEasingCurve, Property
from PySide6.QtGui import QColor, QPainter, QPainterPath
from .theme import ModernTheme


class ModernCard(QFrame):
    """Modern card with hover effects"""
    
    clicked = Signal()
    
    def __init__(self, parent=None, clickable=False, hover_effect=True):
        super().__init__(parent)
        self.clickable = clickable
        self.hover_effect = hover_effect
        self._elevation = 0
        
        # Setup card style
        self.setup_style()
        
        # Setup animations
        if hover_effect:
            self._hover_animation = QPropertyAnimation(self, b"elevation", self)
            self._hover_animation.setEasingCurve(QEasingCurve.OutCubic)
            self._hover_animation.setDuration(200)
        
        if clickable:
            self.setCursor(Qt.PointingHandCursor)
    
    def setup_style(self):
        """Setup card stylesheet"""
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {ModernTheme.BG_TERTIARY};
                border: 1px solid {ModernTheme.BORDER_MUTED};
                border-radius: {ModernTheme.RADIUS_LG}px;
            }}
        """)
        self.setFrameShape(QFrame.NoFrame)
    
    def enterEvent(self, event):
        """Handle mouse enter"""
        if self.hover_effect:
            self.setStyleSheet(f"""
                QFrame {{
                    background-color: {ModernTheme.BG_CARD_HOVER};
                    border: 1px solid {ModernTheme.BORDER_DEFAULT};
                    border-radius: {ModernTheme.RADIUS_LG}px;
                }}
            """)
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """Handle mouse leave"""
        if self.hover_effect:
            self.setup_style()
        super().leaveEvent(event)
    
    def mousePressEvent(self, event):
        """Handle mouse press"""
        if self.clickable and event.button() == Qt.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)
    
    @Property(int)
    def elevation(self):
        return self._elevation
    
    @elevation.setter
    def elevation(self, value):
        self._elevation = value
        self.update()


class TweakCard(ModernCard):
    """Card for tweak/optimization items (Sparkle style)"""
    
    toggled = Signal(bool)
    docs_clicked = Signal()
    
    def __init__(self, title="", description="", category="", 
                 has_docs=True, enabled=False, parent=None):
        super().__init__(parent, clickable=False, hover_effect=True)
        
        self.title = title
        self.description = description
        self.category = category
        self.has_docs = has_docs
        self._enabled = enabled
        
        self.init_ui()
    
    def init_ui(self):
        """Initialize the card UI"""
        # Main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(ModernTheme.SPACE_LG, ModernTheme.SPACE_LG,
                                 ModernTheme.SPACE_LG, ModernTheme.SPACE_LG)
        layout.setSpacing(ModernTheme.SPACE_SM)
        
        # Top row: badges + docs + toggle
        top_row = QHBoxLayout()
        top_row.setSpacing(ModernTheme.SPACE_SM)
        
        # Category badge
        badge = self.create_badge()
        top_row.addWidget(badge)
        
        top_row.addStretch()
        
        # Docs button
        if self.has_docs:
            from .modern_button import LinkButton
            docs_btn = LinkButton("📄 Docs")
            docs_btn.clicked.connect(self.docs_clicked.emit)
            docs_btn.setFixedHeight(24)
            top_row.addWidget(docs_btn)
        
        # Toggle switch
        from .ios_toggle import IOSToggle
        self.toggle = IOSToggle(checked=self._enabled)
        self.toggle.toggled.connect(self.toggled.emit)
        top_row.addWidget(self.toggle)
        
        layout.addLayout(top_row)
        
        # Title
        title_label = QLabel(self.title)
        title_label.setStyleSheet(f"""
            color: {ModernTheme.TEXT_PRIMARY};
            font-size: {ModernTheme.TEXT_MD}px;
            font-weight: {ModernTheme.WEIGHT_SEMIBOLD};
        """)
        title_label.setWordWrap(True)
        layout.addWidget(title_label)
        
        # Description
        desc_label = QLabel(self.description)
        desc_label.setStyleSheet(f"""
            color: {ModernTheme.TEXT_SECONDARY};
            font-size: {ModernTheme.TEXT_SM}px;
        """)
        desc_label.setWordWrap(True)
        desc_label.setMaximumHeight(40)  # 2 lines max
        layout.addWidget(desc_label)
        
        layout.addStretch()
    
    def create_badge(self):
        """Create category badge"""
        badge = QLabel()
        
        # Determine icon based on category
        if "performance" in self.category.lower():
            icon = "⚡"
            color = ModernTheme.ACCENT_YELLOW
        elif "system" in self.category.lower():
            icon = "🔧"
            color = ModernTheme.ACCENT_BLUE
        elif "privacy" in self.category.lower():
            icon = "🔒"
            color = ModernTheme.ACCENT_GREEN
        elif "warning" in self.category.lower():
            icon = "⚠️"
            color = ModernTheme.ACCENT_ORANGE
        else:
            icon = "🔵"
            color = ModernTheme.ACCENT_BLUE
        
        badge.setText(icon)
        badge.setStyleSheet(f"""
            font-size: 16px;
            color: {color};
        """)
        badge.setFixedSize(24, 24)
        
        return badge
    
    def setChecked(self, checked):
        """Set toggle state"""
        self.toggle.setChecked(checked)
    
    def isChecked(self):
        """Get toggle state"""
        return self.toggle.isChecked()


class AppCard(ModernCard):
    """Card for application items (Sparkle style)"""
    
    toggled = Signal(bool)
    
    def __init__(self, app_name="", description="", app_id="",
                 icon="", selected=False, parent=None):
        super().__init__(parent, clickable=True, hover_effect=True)
        
        self.app_name = app_name
        self.description = description
        self.app_id = app_id
        self.icon = icon
        self._selected = selected
        
        self.init_ui()
    
    def init_ui(self):
        """Initialize the card UI"""
        # Main layout
        layout = QHBoxLayout(self)
        layout.setContentsMargins(ModernTheme.SPACE_LG, ModernTheme.SPACE_LG,
                                 ModernTheme.SPACE_LG, ModernTheme.SPACE_LG)
        layout.setSpacing(ModernTheme.SPACE_MD)
        
        # Checkbox
        from PySide6.QtWidgets import QCheckBox
        self.checkbox = QCheckBox()
        self.checkbox.setChecked(self._selected)
        self.checkbox.setStyleSheet(f"""
            QCheckBox::indicator {{
                width: 20px;
                height: 20px;
                border-radius: 4px;
                border: 2px solid {ModernTheme.BORDER_DEFAULT};
                background-color: {ModernTheme.BG_INPUT};
            }}
            QCheckBox::indicator:checked {{
                background-color: {ModernTheme.ACCENT_BLUE};
                border-color: {ModernTheme.ACCENT_BLUE};
                image: url(none);
            }}
        """)
        self.checkbox.toggled.connect(self.toggled.emit)
        layout.addWidget(self.checkbox)
        
        # App icon
        icon_label = QLabel(self.icon if self.icon else "📦")
        icon_label.setStyleSheet("font-size: 32px;")
        icon_label.setFixedSize(48, 48)
        icon_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(icon_label)
        
        # App info
        info_layout = QVBoxLayout()
        info_layout.setSpacing(ModernTheme.SPACE_XS)
        
        # App name
        name_label = QLabel(self.app_name)
        name_label.setStyleSheet(f"""
            color: {ModernTheme.TEXT_PRIMARY};
            font-size: {ModernTheme.TEXT_MD}px;
            font-weight: {ModernTheme.WEIGHT_SEMIBOLD};
        """)
        info_layout.addWidget(name_label)
        
        # Description
        desc_label = QLabel(self.description)
        desc_label.setStyleSheet(f"""
            color: {ModernTheme.TEXT_SECONDARY};
            font-size: {ModernTheme.TEXT_SM}px;
        """)
        desc_label.setWordWrap(True)
        desc_label.setMaximumHeight(36)  # 2 lines
        info_layout.addWidget(desc_label)
        
        # App ID
        id_label = QLabel(f"ID: {self.app_id}")
        id_label.setStyleSheet(f"""
            color: {ModernTheme.TEXT_TERTIARY};
            font-size: {ModernTheme.TEXT_XS}px;
        """)
        info_layout.addWidget(id_label)
        
        layout.addLayout(info_layout, 1)
    
    def setChecked(self, checked):
        """Set checkbox state"""
        self.checkbox.setChecked(checked)
    
    def isChecked(self):
        """Get checkbox state"""
        return self.checkbox.isChecked()
