"""
Modern Search Bar Component
Full-width search with icon, matching Sparkle's design
"""

from PySide6.QtWidgets import QWidget, QLineEdit, QHBoxLayout, QLabel
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from .theme import ModernTheme


class ModernSearchBar(QWidget):
    """Modern search bar with icon"""
    
    textChanged = Signal(str)
    returnPressed = Signal()
    
    def __init__(self, placeholder="Search...", parent=None):
        super().__init__(parent)
        
        # Main layout
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Container for visual styling
        container = QWidget()
        container.setStyleSheet(f"""
            QWidget {{
                background-color: {ModernTheme.BG_INPUT};
                border: 1px solid {ModernTheme.BORDER_DEFAULT};
                border-radius: {ModernTheme.RADIUS_MD}px;
            }}
            QWidget:focus-within {{
                border: 1px solid {ModernTheme.BORDER_FOCUS};
            }}
        """)
        
        container_layout = QHBoxLayout(container)
        container_layout.setContentsMargins(12, 0, 12, 0)
        container_layout.setSpacing(8)
        
        # Search icon
        from ui.dashboard import create_transparent_label
        icon_label = create_transparent_label("🔍", f"color: {ModernTheme.TEXT_TERTIARY};")
        icon_label.setFont(QFont("Segoe UI Emoji", 14))
        container_layout.addWidget(icon_label)
        
        # Search input
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(placeholder)
        self.search_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: transparent;
                border: none;
                color: {ModernTheme.TEXT_PRIMARY};
                font-size: {ModernTheme.TEXT_MD}px;
                padding: 10px 0px;
            }}
            QLineEdit::placeholder {{
                color: {ModernTheme.TEXT_TERTIARY};
            }}
        """)
        self.search_input.textChanged.connect(self.textChanged.emit)
        self.search_input.returnPressed.connect(self.returnPressed.emit)
        container_layout.addWidget(self.search_input, 1)
        
        layout.addWidget(container)
    
    def text(self):
        """Get current text"""
        return self.search_input.text()
    
    def setText(self, text):
        """Set text"""
        self.search_input.setText(text)
    
    def clear(self):
        """Clear the search bar"""
        self.search_input.clear()
    
    def setPlaceholderText(self, text):
        """Set placeholder text"""
        self.search_input.setPlaceholderText(text)
