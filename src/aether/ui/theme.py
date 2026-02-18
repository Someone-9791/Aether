"""
Modern Theme System for Aether
Based on Sparkle and modern dashboard design references
"""

class ModernTheme:
    """Modern color palette and design tokens"""
    
    # Base Colors (GitHub/Sparkle inspired)
    BG_PRIMARY = "#1a1f2e"          # Dark blue-purple (MORE VISIBLE)
    BG_SECONDARY = "#242938"        # Lighter blue-gray
    BG_TERTIARY = "#2d3348"         # Card background (lighter)
    BG_CARD = "#21262d"             # Elevated card
    BG_CARD_HOVER = "#2d333b"       # Card hover state
    SURFACE_HOVER = "#22272e"       # Surface hover state (alias)
    BG_INPUT = "#0d1117"            # Input fields
    
    # Accent Colors
    ACCENT_BLUE = "#1f6feb"         # Primary actions (BRIGHT BLUE)
    ACCENT_BLUE_HOVER = "#1a5cd7"   # Blue hover
    ACCENT_PURPLE = "#7c3aed"       # Secondary accent (PURPLE)
    ACCENT_GREEN = "#3fb950"        # Success states (GREEN)
    ACCENT_YELLOW = "#f0c419"       # Warning states (BRIGHT YELLOW)
    ACCENT_ORANGE = "#ff9500"       # Orange accent (ORANGE)
    ACCENT_RED = "#da3633"          # Error states (RED)
    
    # Text Colors
    TEXT_PRIMARY = "#f0f6fc"        # Main text
    TEXT_SECONDARY = "#8d96a0"      # Secondary text
    TEXT_TERTIARY = "#6e7681"       # Muted text
    TEXT_MUTED = "#6e7681"          # Alias for TEXT_TERTIARY
    TEXT_DISABLED = "#484f58"       # Disabled text
    
    # Border Colors
    BORDER_DEFAULT = "#30363d"      # Default borders
    BORDER_COLOR = "#30363d"        # Alias for BORDER_DEFAULT
    BORDER_MUTED = "#21262d"        # Subtle borders
    BORDER_SUBTLE = "rgba(51, 65, 85, 0.1)"  # Very subtle borders for modern lists
    BORDER_FOCUS = "#1f6feb"        # Focus state
    
    # Status Colors
    STATUS_SUCCESS = "#3fb950"
    STATUS_WARNING = "#d29922"
    STATUS_ERROR = "#da3633"
    STATUS_INFO = "#1f6feb"
    
    # Graph Colors
    GRAPH_LINE_1 = "#1f6feb"        # Blue
    GRAPH_LINE_2 = "#7c3aed"        # Purple
    GRAPH_LINE_3 = "#3fb950"        # Green
    GRAPH_LINE_4 = "#d29922"        # Yellow
    GRAPH_LINE_5 = "#ff9500"        # Orange
    
    # Typography
    FONT_FAMILY = '-apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif'
    
    # Font Sizes
    TEXT_XL = 24
    TEXT_LG = 18
    TEXT_MD = 14
    TEXT_SM = 12
    TEXT_XS = 11
    # Font size aliases
    FONT_SIZE_XL = 24
    FONT_SIZE_LG = 18
    FONT_SIZE_MD = 14
    FONT_SIZE_SM = 12
    FONT_SIZE_XS = 11
    
    # Font Weights
    WEIGHT_BOLD = 700
    WEIGHT_SEMIBOLD = 600
    WEIGHT_MEDIUM = 500
    WEIGHT_NORMAL = 400
    
    # Spacing
    SPACE_XS = 4
    SPACE_SM = 8
    SPACE_MD = 12
    SPACE_LG = 16
    SPACE_XL = 24
    SPACE_2XL = 32
    SPACE_3XL = 48
    
    # Border Radius
    RADIUS_SM = 6
    RADIUS_MD = 8
    RADIUS_LG = 12
    RADIUS_XL = 16
    RADIUS_2XL = 20
    RADIUS_FULL = 9999
    
    # Shadows
    SHADOW_SM = "0 1px 3px rgba(0, 0, 0, 0.3)"
    SHADOW_MD = "0 4px 6px rgba(0, 0, 0, 0.4)"
    SHADOW_LG = "0 10px 15px rgba(0, 0, 0, 0.5)"
    
    @staticmethod
    def get_global_stylesheet():
        """Get the global stylesheet for the application"""
        return f"""
        QWidget {{
            background-color: {ModernTheme.BG_PRIMARY};
            color: {ModernTheme.TEXT_PRIMARY};
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif;
            font-size: {ModernTheme.TEXT_SM}px;
        }}
        
        /* Scrollbars */
        QScrollBar:vertical {{
            background: {ModernTheme.BG_PRIMARY};
            width: 12px;
            border-radius: 6px;
        }}
        
        QScrollBar::handle:vertical {{
            background: {ModernTheme.BG_CARD};
            border-radius: 6px;
            min-height: 30px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background: {ModernTheme.BG_CARD_HOVER};
        }}
        
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
        
        QScrollBar:horizontal {{
            background: {ModernTheme.BG_PRIMARY};
            height: 12px;
            border-radius: 6px;
        }}
        
        QScrollBar::handle:horizontal {{
            background: {ModernTheme.BG_CARD};
            border-radius: 6px;
            min-width: 30px;
        }}
        
        QScrollBar::handle:horizontal:hover {{
            background: {ModernTheme.BG_CARD_HOVER};
        }}
        
        QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
            width: 0px;
        }}
        
        /* Tooltips */
        QToolTip {{
            background-color: {ModernTheme.BG_CARD};
            color: {ModernTheme.TEXT_PRIMARY};
            border: 1px solid {ModernTheme.BORDER_DEFAULT};
            border-radius: {ModernTheme.RADIUS_SM}px;
            padding: 6px 10px;
        }}
        
        /* Menu Bar */
        QMenuBar {{
            background-color: {ModernTheme.BG_SECONDARY};
            color: {ModernTheme.TEXT_PRIMARY};
            border-bottom: 1px solid {ModernTheme.BORDER_DEFAULT};
            padding: 4px;
        }}
        
        QMenuBar::item {{
            background-color: transparent;
            padding: 6px 12px;
            border-radius: {ModernTheme.RADIUS_SM}px;
        }}
        
        QMenuBar::item:selected {{
            background-color: {ModernTheme.BG_CARD_HOVER};
        }}
        
        QMenu {{
            background-color: {ModernTheme.BG_CARD};
            border: 1px solid {ModernTheme.BORDER_DEFAULT};
            border-radius: {ModernTheme.RADIUS_MD}px;
            padding: 4px;
        }}
        
        QMenu::item {{
            padding: 8px 24px 8px 12px;
            border-radius: {ModernTheme.RADIUS_SM}px;
        }}
        
        QMenu::item:selected {{
            background-color: {ModernTheme.BG_CARD_HOVER};
        }}
        
        /* Status Bar */
        QStatusBar {{
            background-color: {ModernTheme.BG_SECONDARY};
            color: {ModernTheme.TEXT_SECONDARY};
            border-top: 1px solid {ModernTheme.BORDER_DEFAULT};
        }}
        """
    
    @staticmethod
    def get_button_style(variant="primary"):
        """Get button stylesheet for different variants with proper text color preservation"""
        if variant == "primary":
            bg = ModernTheme.ACCENT_BLUE
            bg_hover = ModernTheme.ACCENT_BLUE_HOVER
            bg_pressed = ModernTheme.ACCENT_BLUE_HOVER
            text = "#ffffff"
            text_hover = "#ffffff"
        elif variant == "secondary":
            bg = ModernTheme.BG_CARD
            bg_hover = ModernTheme.BG_CARD_HOVER
            bg_pressed = ModernTheme.BG_CARD_HOVER
            text = ModernTheme.TEXT_PRIMARY
            text_hover = ModernTheme.TEXT_PRIMARY
        elif variant == "danger":
            bg = ModernTheme.ACCENT_RED
            bg_hover = "#c42b28"
            bg_pressed = "#a82725"
            text = "#ffffff"
            text_hover = "#ffffff"
        elif variant == "success":
            bg = ModernTheme.ACCENT_GREEN
            bg_hover = "#36a348"
            bg_pressed = "#2d8a3c"
            text = "#ffffff"
            text_hover = "#ffffff"
        else:
            bg = ModernTheme.BG_CARD
            bg_hover = ModernTheme.BG_CARD_HOVER
            bg_pressed = ModernTheme.BG_CARD_HOVER
            text = ModernTheme.TEXT_PRIMARY
            text_hover = ModernTheme.TEXT_PRIMARY
        
        return f"""
        QPushButton {{
            background-color: {bg};
            color: {text};
            border: none;
            border-radius: {ModernTheme.RADIUS_SM}px;
            padding: 8px 16px;
            font-weight: {ModernTheme.WEIGHT_SEMIBOLD};
            font-size: {ModernTheme.TEXT_SM}px;
        }}
        
        QPushButton:hover {{
            background-color: {bg_hover};
            color: {text_hover};
        }}
        
        QPushButton:pressed {{
            background-color: {bg_pressed};
            color: {text_hover};
            padding: 9px 15px 7px 17px;
        }}
        
        QPushButton:disabled {{
            background-color: {ModernTheme.BG_CARD};
            color: {ModernTheme.TEXT_DISABLED};
        }}
        """
    
    @staticmethod
    def get_input_style():
        """Get input field stylesheet"""
        return f"""
        QLineEdit {{
            background-color: {ModernTheme.BG_INPUT};
            border: 1px solid {ModernTheme.BORDER_DEFAULT};
            border-radius: {ModernTheme.RADIUS_MD}px;
            padding: 10px 12px;
            color: {ModernTheme.TEXT_PRIMARY};
            font-size: {ModernTheme.TEXT_SM}px;
            selection-background-color: {ModernTheme.ACCENT_BLUE};
        }}
        
        QLineEdit:focus {{
            border: 1px solid {ModernTheme.BORDER_FOCUS};
            background-color: {ModernTheme.BG_SECONDARY};
        }}
        
        QLineEdit:disabled {{
            background-color: {ModernTheme.BG_SECONDARY};
            color: {ModernTheme.TEXT_DISABLED};
        }}
        
        QLineEdit::placeholder {{
            color: {ModernTheme.TEXT_TERTIARY};
        }}
        """
    
    @staticmethod
    def get_card_style(hover=True):
        """Get card stylesheet"""
        hover_style = f"""
        QWidget:hover {{
            background-color: {ModernTheme.BG_CARD_HOVER};
            border: 1px solid {ModernTheme.BORDER_DEFAULT};
        }}
        """ if hover else ""
        
        return f"""
        QWidget {{
            background-color: {ModernTheme.BG_TERTIARY};
            border: 1px solid {ModernTheme.BORDER_MUTED};
            border-radius: {ModernTheme.RADIUS_LG}px;
            padding: {ModernTheme.SPACE_LG}px;
        }}
        {hover_style}
        """
    
    @staticmethod
    def get_sidebar_style():
        """Get sidebar stylesheet"""
        return f"""
        QWidget {{
            background-color: {ModernTheme.BG_SECONDARY};
            border-right: 1px solid {ModernTheme.BORDER_DEFAULT};
        }}
        
        QPushButton {{
            background-color: transparent;
            color: {ModernTheme.TEXT_SECONDARY};
            border: none;
            border-radius: {ModernTheme.RADIUS_MD}px;
            padding: 12px;
            text-align: center;
            font-size: {ModernTheme.TEXT_MD}px;
        }}
        
        QPushButton:hover {{
            background-color: {ModernTheme.BG_CARD};
            color: {ModernTheme.TEXT_PRIMARY};
        }}
        
        QPushButton:checked {{
            background-color: {ModernTheme.ACCENT_BLUE};
            color: #ffffff;
        }}
        """
    
    @staticmethod
    def get_progress_style(color=None):
        """Get progress bar stylesheet"""
        if color is None:
            color = ModernTheme.ACCENT_BLUE
        
        return f"""
        QProgressBar {{
            background-color: {ModernTheme.BG_CARD};
            border: none;
            border-radius: 4px;
            height: 8px;
            text-align: center;
        }}
        
        QProgressBar::chunk {{
            background-color: {color};
            border-radius: 4px;
        }}
        """


# Convenience function to get color based on percentage
def get_usage_color(percentage):
    """Get color based on usage percentage"""
    if percentage < 50:
        return ModernTheme.ACCENT_GREEN
    elif percentage < 75:
        return ModernTheme.ACCENT_YELLOW
    elif percentage < 90:
        return ModernTheme.ACCENT_ORANGE
    else:
        return ModernTheme.ACCENT_RED


def get_temperature_color(temp):
    """Get color based on temperature (Celsius)"""
    if temp < 60:
        return ModernTheme.ACCENT_GREEN
    elif temp < 75:
        return ModernTheme.ACCENT_YELLOW
    elif temp < 85:
        return ModernTheme.ACCENT_ORANGE
    else:
        return ModernTheme.ACCENT_RED


# === LEGACY AETHERTSTYLE COMPATIBILITY ===
# Merged from aether_style.py for backward compatibility

class AetherStyle:
    """Legacy style class - use ModernTheme for new code"""
    
    # Map to ModernTheme values for compatibility
    PRIMARY_COLOR = ModernTheme.ACCENT_BLUE
    PRIMARY_HOVER = ModernTheme.ACCENT_BLUE_HOVER
    SECONDARY_COLOR = ModernTheme.BG_SECONDARY
    SECONDARY_BG = ModernTheme.BG_SECONDARY
    SECONDARY_BORDER = ModernTheme.BORDER_DEFAULT  # Added missing constant
    BACKGROUND_COLOR = ModernTheme.BG_PRIMARY
    TEXT_COLOR = ModernTheme.TEXT_PRIMARY
    SECONDARY_TEXT = ModernTheme.TEXT_SECONDARY
    SECONDARY_TEXT_DISABLED = ModernTheme.TEXT_DISABLED
    SECONDARY_DISABLED_BG = ModernTheme.BG_SECONDARY
    SECONDARY_DISABLED_BORDER = ModernTheme.BORDER_MUTED
    SUCCESS_COLOR = ModernTheme.STATUS_SUCCESS
    WARNING_COLOR = ModernTheme.STATUS_WARNING
    ERROR_COLOR = ModernTheme.STATUS_ERROR
    SECONDARY_HOVER_BORDER = ModernTheme.ACCENT_BLUE  # Added missing constant
    SECONDARY_HOVER_BG = ModernTheme.BG_TERTIARY  # Added missing constant
    
    # Spacing constants
    MARGIN_LARGE = ModernTheme.SPACE_XL
    MARGIN_MEDIUM = ModernTheme.SPACE_LG
    MARGIN_SMALL = ModernTheme.SPACE_MD
    
    # Layout constants
    BORDER_RADIUS = f"{ModernTheme.RADIUS_MD}px"
    PADDING_BUTTON = f"{ModernTheme.SPACE_SM}px {ModernTheme.SPACE_LG}px"
    
    # Fonts (use system defaults)
    from PySide6.QtGui import QFont
    TITLE_FONT = QFont(ModernTheme.FONT_FAMILY, ModernTheme.FONT_SIZE_XL, QFont.Weight.Bold)
    SUBTITLE_FONT = QFont(ModernTheme.FONT_FAMILY, ModernTheme.FONT_SIZE_LG)
    GROUP_FONT = QFont(ModernTheme.FONT_FAMILY, ModernTheme.FONT_SIZE_MD, QFont.Weight.Medium)
    BUTTON_FONT = QFont(ModernTheme.FONT_FAMILY, ModernTheme.FONT_SIZE_MD)
    CODE_FONT = QFont("Consolas, Monaco, monospace", ModernTheme.FONT_SIZE_SM)
    
    @staticmethod
    def create_title_label(text, alignment=None):
        """Create a consistently styled title label."""
        from PySide6.QtWidgets import QLabel
        from PySide6.QtCore import Qt
        if alignment is None:
            alignment = Qt.AlignCenter
        label = QLabel(text)
        label.setFont(AetherStyle.TITLE_FONT)
        label.setAlignment(alignment)
        label.setStyleSheet(f"color: {ModernTheme.TEXT_PRIMARY}; font-weight: bold;")
        return label
    
    @staticmethod
    def create_subtitle_label(text, alignment=None):
        """Create a consistently styled subtitle label."""
        from PySide6.QtWidgets import QLabel
        from PySide6.QtCore import Qt
        if alignment is None:
            alignment = Qt.AlignCenter
        label = QLabel(text)
        label.setFont(AetherStyle.SUBTITLE_FONT)
        label.setAlignment(alignment)
        label.setStyleSheet(f"color: {ModernTheme.TEXT_SECONDARY};")
        return label
    
    @staticmethod
    def create_group_box(title):
        """Create a consistently styled group box."""
        from PySide6.QtWidgets import QGroupBox
        group = QGroupBox(title)
        group.setFont(AetherStyle.GROUP_FONT)
        group.setStyleSheet(f"""
            QGroupBox {{
                color: {ModernTheme.TEXT_PRIMARY};
                background-color: {ModernTheme.BG_TERTIARY};
                border: 1px solid {ModernTheme.BORDER_DEFAULT};
                border-radius: {ModernTheme.RADIUS_MD}px;
                margin-top: 1ex;
                padding-top: 10px;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }}
        """)
        return group
    
    @staticmethod
    def create_primary_button(text):
        """Create a consistently styled primary button."""
        from PySide6.QtWidgets import QPushButton
        button = QPushButton(text)
        button.setFont(AetherStyle.BUTTON_FONT)
        button.setStyleSheet(f"""
            QPushButton {{
                background-color: {ModernTheme.ACCENT_BLUE};
                color: {ModernTheme.TEXT_PRIMARY};
                border: 1px solid {ModernTheme.ACCENT_BLUE};
                border-radius: {ModernTheme.RADIUS_MD}px;
                padding: {ModernTheme.SPACE_SM}px {ModernTheme.SPACE_LG}px;
                min-width: 100px;
                font-weight: 500;
            }}
            QPushButton:hover {{
                background-color: {ModernTheme.ACCENT_BLUE_HOVER};
                border-color: {ModernTheme.ACCENT_BLUE_HOVER};
            }}
            QPushButton:pressed {{
                background-color: {ModernTheme.ACCENT_BLUE_HOVER};
            }}
        """)
        return button
    
    @staticmethod
    def create_secondary_button(text):
        """Create a consistently styled secondary button."""
        from PySide6.QtWidgets import QPushButton
        button = QPushButton(text)
        button.setFont(AetherStyle.BUTTON_FONT)
        button.setStyleSheet(f"""
            QPushButton {{
                background-color: {ModernTheme.BG_SECONDARY};
                color: {ModernTheme.TEXT_PRIMARY};
                border: 1px solid {ModernTheme.BORDER_DEFAULT};
                border-radius: {ModernTheme.RADIUS_MD}px;
                padding: {ModernTheme.SPACE_SM}px {ModernTheme.SPACE_LG}px;
                min-width: 100px;
            }}
            QPushButton:hover {{
                background-color: {ModernTheme.BG_TERTIARY};
                border-color: {ModernTheme.ACCENT_BLUE};
            }}
        """)
        return button
    
    @staticmethod
    def create_danger_button(text):
        """Create a consistently styled danger button."""
        from PySide6.QtWidgets import QPushButton
        button = QPushButton(text)
        button.setFont(AetherStyle.BUTTON_FONT)
        button.setStyleSheet(f"""
            QPushButton {{
                background-color: {ModernTheme.ACCENT_RED};
                color: {ModernTheme.TEXT_PRIMARY};
                border: 1px solid {ModernTheme.ACCENT_RED};
                border-radius: {ModernTheme.RADIUS_MD}px;
                padding: {ModernTheme.SPACE_SM}px {ModernTheme.SPACE_LG}px;
                min-width: 100px;
            }}
            QPushButton:hover {{
                background-color: #c02b2f;
                border-color: #c02b2f;
            }}
        """)
        return button
    
    # Style methods for widgets
    @staticmethod
    def get_list_widget_style():
        return f"""
            QListWidget {{
                background-color: {ModernTheme.BG_SECONDARY};
                border: 1px solid {ModernTheme.BORDER_SUBTLE};
                border-radius: {ModernTheme.RADIUS_MD}px;
                color: {ModernTheme.TEXT_PRIMARY};
                outline: none;
            }}
            QListWidget::item {{
                padding: 12px 16px;
                border: none;
                border-bottom: 1px solid {ModernTheme.BORDER_SUBTLE};
            }}
            QListWidget::item:hover {{
                background-color: rgba(0, 212, 255, 0.05);
            }}
            QListWidget::item:selected {{
                background-color: rgba(0, 212, 255, 0.08);
                color: {ModernTheme.ACCENT_BLUE};
                border-left: 2px solid {ModernTheme.ACCENT_BLUE};
            }}
        """
    
    @staticmethod
    def get_combo_box_style():
        return f"""
            QComboBox {{
                background-color: {ModernTheme.BG_SECONDARY};
                border: 1px solid {ModernTheme.BORDER_DEFAULT};
                border-radius: {ModernTheme.RADIUS_MD}px;
                padding: {ModernTheme.SPACE_SM}px;
                color: {ModernTheme.TEXT_PRIMARY};
                min-width: 100px;
            }}
            QComboBox:hover {{
                border-color: {ModernTheme.ACCENT_BLUE};
            }}
            QComboBox::drop-down {{
                border: none;
                background: transparent;
                width: 20px;
            }}
        """
    
    @staticmethod
    def get_tree_widget_style():
        return f"""
            QTreeWidget {{
                background-color: {ModernTheme.BG_SECONDARY};
                border: 1px solid {ModernTheme.BORDER_SUBTLE};
                border-radius: {ModernTheme.RADIUS_MD}px;
                color: {ModernTheme.TEXT_PRIMARY};
                outline: none;
            }}
            QTreeWidget::item {{
                padding: 12px 16px;
                border: none;
                border-bottom: 1px solid {ModernTheme.BORDER_SUBTLE};
            }}
            QTreeWidget::item:hover {{
                background-color: rgba(0, 212, 255, 0.05);
            }}
            QTreeWidget::item:selected {{
                background-color: rgba(0, 212, 255, 0.08);
                color: {ModernTheme.ACCENT_BLUE};
                border-left: 2px solid {ModernTheme.ACCENT_BLUE};
            }}
            QHeaderView::section {{
                background-color: {ModernTheme.BG_TERTIARY};
                color: {ModernTheme.TEXT_MUTED};
                border: none;
                border-bottom: 1px solid {ModernTheme.BORDER_SUBTLE};
                padding: 12px 16px;
                font-weight: 600;
                font-size: 11px;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }}
        """
    
    @staticmethod
    def get_progress_bar_style():
        return f"""
            QProgressBar {{
                background-color: {ModernTheme.BG_SECONDARY};
                border: 1px solid {ModernTheme.BORDER_DEFAULT};
                border-radius: {ModernTheme.RADIUS_MD}px;
                text-align: center;
                color: {ModernTheme.TEXT_PRIMARY};
                height: 20px;
            }}
            QProgressBar::chunk {{
                background-color: {ModernTheme.ACCENT_BLUE};
                border-radius: {ModernTheme.RADIUS_SM}px;
            }}
        """
    
    @staticmethod
    def get_text_edit_style():
        return f"""
            QTextEdit {{
                background-color: {ModernTheme.BG_SECONDARY};
                border: 1px solid {ModernTheme.BORDER_DEFAULT};
                border-radius: {ModernTheme.RADIUS_MD}px;
                color: {ModernTheme.TEXT_PRIMARY};
                padding: {ModernTheme.SPACE_SM}px;
            }}
        """
    
    @staticmethod
    def get_table_widget_style():
        return f"""
            QTableWidget {{
                background-color: {ModernTheme.BG_SECONDARY};
                border: 1px solid {ModernTheme.BORDER_SUBTLE};
                border-radius: {ModernTheme.RADIUS_MD}px;
                color: {ModernTheme.TEXT_PRIMARY};
                gridline-color: transparent;
                outline: none;
            }}
            QTableWidget::item {{
                padding: 12px 16px;
                border: none;
                border-bottom: 1px solid {ModernTheme.BORDER_SUBTLE};
            }}
            QTableWidget::item:hover {{
                background-color: rgba(0, 212, 255, 0.05);
            }}
            QTableWidget::item:selected {{
                background-color: rgba(0, 212, 255, 0.08);
                color: {ModernTheme.ACCENT_BLUE};
            }}
            QHeaderView::section {{
                background-color: {ModernTheme.BG_TERTIARY};
                color: {ModernTheme.TEXT_MUTED};
                border: none;
                border-bottom: 1px solid {ModernTheme.BORDER_SUBTLE};
                padding: 12px 16px;
                font-weight: 600;
                font-size: 11px;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }}
        """
