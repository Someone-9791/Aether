"""
Aether Design System - Modern Graphite Material
Premium, professional system control interface

Visual Direction:
- Graphite grey material system for depth and readability
- Layered surfaces with subtle shadows instead of glows
- Optimized for both IPS and OLED displays
- Restrained accent usage - only for key actions
- Calm, modern, professional aesthetic
- Now with dynamic light/dark mode support
"""

from PySide6.QtGui import QColor, QLinearGradient, QRadialGradient


class AetherTheme:
    """
    Aether Design Tokens - Modern Graphite Material System
    Premium, professional system interface
    Now with dynamic light/dark mode support
    """
    
    # ══════════════════════════════════════════════════════════════
    # COLOR PALETTE - Dynamic (Light/Dark)
    # Access via AetherTheme.get_colors() for current theme
    # ══════════════════════════════════════════════════════════════
    
    # Initialize with dark mode colors (will be updated dynamically)
    BG_PRIMARY = "#262b33"
    BG_SECONDARY = "#2b3139"
    BG_TERTIARY = "#30353e"
    BG_ELEVATED = "#373d47"
    BG_SIDEBAR = "#1e2329"
    BG_CARD = "#30353e"
    BG_CARD_HOVER = "#373d47"
    BG_CARD_SOLID = "#30353e"
    BG_GLASS = "#30353e"
    BG_GLASS_HOVER = "#373d47"
    SURFACE_DEFAULT = "#373d47"
    SURFACE_HOVER = "#3d434d"
    SURFACE_ACTIVE = "#444a54"
    SURFACE_INPUT = "#2b3139"
    SURFACE_GLASS = "#30353e"
    TEXT_PRIMARY = "#f4f6f8"
    TEXT_SECONDARY = "#bdc3ca"
    TEXT_TERTIARY = "#959ba3"
    TEXT_MUTED = "#75797f"
    TEXT_DISABLED = "#555a63"
    TEXT_INVERSE = "#262b33"
    BORDER_DEFAULT = "rgba(80, 86, 96, 0.5)"
    BORDER_MUTED = "rgba(80, 86, 96, 0.3)"
    BORDER_ACCENT = "rgba(59, 158, 255, 0.4)"
    BORDER_FOCUS = "rgba(59, 158, 255, 0.7)"
    BORDER_COLOR = "rgba(80, 86, 96, 0.5)"
    BORDER_SUBTLE = "rgba(80, 86, 96, 0.2)"
    BORDER_GLOW = "rgba(59, 158, 255, 0.35)"
    
    @classmethod
    def apply_theme_mode(cls, mode="dark"):
        """Apply light or dark theme colors"""
        if mode.lower() == "light":
            # Light mode colors
            cls.BG_PRIMARY = "#f5f7fa"
            cls.BG_SECONDARY = "#ffffff"
            cls.BG_TERTIARY = "#f0f2f5"
            cls.BG_ELEVATED = "#ffffff"
            cls.BG_SIDEBAR = "#ffffff"
            cls.BG_CARD = "#ffffff"
            cls.BG_CARD_HOVER = "#f5f7fa"
            cls.BG_CARD_SOLID = "#ffffff"
            cls.BG_GLASS = "#ffffff"
            cls.BG_GLASS_HOVER = "#f5f7fa"
            cls.SURFACE_DEFAULT = "#f0f2f5"
            cls.SURFACE_HOVER = "#e8eaed"
            cls.SURFACE_ACTIVE = "#dfe1e4"
            cls.SURFACE_INPUT = "#ffffff"
            cls.SURFACE_GLASS = "#ffffff"
            cls.TEXT_PRIMARY = "#1a1d23"
            cls.TEXT_SECONDARY = "#4a4d55"
            cls.TEXT_TERTIARY = "#6c6f77"
            cls.TEXT_MUTED = "#8e9199"
            cls.TEXT_DISABLED = "#b0b3bb"
            cls.TEXT_INVERSE = "#ffffff"
            cls.BORDER_DEFAULT = "rgba(200, 204, 210, 0.6)"
            cls.BORDER_MUTED = "rgba(200, 204, 210, 0.4)"
            cls.BORDER_ACCENT = "rgba(59, 158, 255, 0.5)"
            cls.BORDER_FOCUS = "rgba(59, 158, 255, 0.8)"
            cls.BORDER_COLOR = "rgba(200, 204, 210, 0.6)"
            cls.BORDER_SUBTLE = "rgba(200, 204, 210, 0.3)"
            cls.BORDER_GLOW = "rgba(59, 158, 255, 0.4)"
        else:
            # Dark mode colors (default)
            cls.BG_PRIMARY = "#262b33"
            cls.BG_SECONDARY = "#2b3139"
            cls.BG_TERTIARY = "#30353e"
            cls.BG_ELEVATED = "#373d47"
            cls.BG_SIDEBAR = "#1e2329"
            cls.BG_CARD = "#30353e"
            cls.BG_CARD_HOVER = "#373d47"
            cls.BG_CARD_SOLID = "#30353e"
            cls.BG_GLASS = "#30353e"
            cls.BG_GLASS_HOVER = "#373d47"
            cls.SURFACE_DEFAULT = "#373d47"
            cls.SURFACE_HOVER = "#3d434d"
            cls.SURFACE_ACTIVE = "#444a54"
            cls.SURFACE_INPUT = "#2b3139"
            cls.SURFACE_GLASS = "#30353e"
            cls.TEXT_PRIMARY = "#f4f6f8"
            cls.TEXT_SECONDARY = "#bdc3ca"
            cls.TEXT_TERTIARY = "#959ba3"
            cls.TEXT_MUTED = "#75797f"
            cls.TEXT_DISABLED = "#555a63"
            cls.TEXT_INVERSE = "#262b33"
            cls.BORDER_DEFAULT = "rgba(80, 86, 96, 0.5)"
            cls.BORDER_MUTED = "rgba(80, 86, 96, 0.3)"
            cls.BORDER_ACCENT = "rgba(59, 158, 255, 0.4)"
            cls.BORDER_FOCUS = "rgba(59, 158, 255, 0.7)"
            cls.BORDER_COLOR = "rgba(80, 86, 96, 0.5)"
            cls.BORDER_SUBTLE = "rgba(80, 86, 96, 0.2)"
            cls.BORDER_GLOW = "rgba(59, 158, 255, 0.35)"
    
    # ══════════════════════════════════════════════════════════════
    # ACCENT COLORS (Same in both themes - Blue is primary brand)
    # ══════════════════════════════════════════════════════════════
    AETHER_BLUE = "#3b9eff"         # Primary accent - vibrant blue
    AETHER_BLUE_LIGHT = "#5db0ff"   # Lighter blue variant
    AETHER_BLUE_DARK = "#2a7fd9"    # Darker blue variant
    AETHER_BLUE_MUTED = "#3d8ac7"   # Muted blue
    AETHER_BLUE_SUBTLE = "#336699"  # Subtle blue
    AETHER_BLUE_GLOW = "rgba(59, 158, 255, 0.08)"  # Subtle glow effect
    AETHER_BLUE_INTENSE = "rgba(59, 158, 255, 0.12)"  # Stronger glow
    
    # Secondary Accent Colors (refined and muted)
    ACCENT_PURPLE = "#8b7fc6"       # Softer purple
    ACCENT_TEAL = "#4db8a8"         # Success/positive
    ACCENT_AMBER = "#e8a048"        # Warnings
    ACCENT_ROSE = "#d66363"         # Errors
    
    # Color aliases
    ACCENT_YELLOW = "#e8a048"
    ACCENT_RED = "#d66363"
    ACCENT_GREEN = "#4db8a8"
    
    # Gradient Colors (subtle, for depth only)
    GRADIENT_BLUE_START = "#3b9eff"
    GRADIENT_BLUE_MID = "#2a7fd9"
    GRADIENT_BLUE_END = "#1e5fb3"
    GRADIENT_PURPLE_START = "#8b7fc6"
    GRADIENT_PURPLE_END = "#7366b3"
    GRADIENT_TEAL_START = "#4db8a8"
    GRADIENT_TEAL_END = "#3a9688"
    
    # ══════════════════════════════════════════════════════════════
    # STATUS & SEMANTIC COLORS (Same in both themes)
    # ══════════════════════════════════════════════════════════════
    
    # Status Colors (muted for reduced visual noise)
    STATUS_SUCCESS = "#4db8a8"
    STATUS_WARNING = "#e8a048"
    STATUS_ERROR = "#d66363"
    STATUS_INFO = "#3b9eff"
    
    # Chart/Graph Colors (optimized for visibility)
    GRAPH_CPU = "#8aacd6"          # Brighter muted blue
    GRAPH_GPU = "#a89ad3"          # Brighter muted purple
    GRAPH_RAM = "#7dc4b5"          # Brighter muted teal
    GRAPH_STORAGE = "#e0b078"      # Brighter muted amber
    GRAPH_NETWORK = "#9baad6"      # Brighter muted blue-grey
    GRAPH_TEMP = "#d68585"         # Brighter muted red
    
    # ══════════════════════════════════════════════════════════════
    # TYPOGRAPHY
    # ══════════════════════════════════════════════════════════════
    
    # Font Family (Modern sans-serif)
    FONT_FAMILY = '"Segoe UI Variable", "Segoe UI", Inter, -apple-system, BlinkMacSystemFont, sans-serif'
    FONT_MONO = '"Cascadia Code", "JetBrains Mono", "Fira Code", Consolas, monospace'
    
    # Font Sizes
    FONT_SIZE_DISPLAY = 48          # Hero numbers
    FONT_SIZE_TITLE = 24            # Page titles
    FONT_SIZE_HEADING = 18          # Section headings
    FONT_SIZE_SUBHEADING = 16       # Card titles
    FONT_SIZE_BODY = 14             # Body text
    FONT_SIZE_SMALL = 12            # Small text
    FONT_SIZE_CAPTION = 11          # Captions/labels
    FONT_SIZE_TINY = 10             # Very small text
    
    # Font Size Aliases (ModernTheme compatibility)
    FONT_SIZE_XL = 24
    FONT_SIZE_LG = 18
    FONT_SIZE_MD = 14
    FONT_SIZE_SM = 12
    FONT_SIZE_XS = 11
    
    # Font Weights
    WEIGHT_THIN = 100
    WEIGHT_LIGHT = 300
    WEIGHT_NORMAL = 400
    WEIGHT_MEDIUM = 500
    WEIGHT_SEMIBOLD = 600
    WEIGHT_BOLD = 700
    WEIGHT_BLACK = 900
    
    # Line Heights
    LINE_HEIGHT_TIGHT = 1.2
    LINE_HEIGHT_NORMAL = 1.5
    LINE_HEIGHT_RELAXED = 1.75
    
    # ══════════════════════════════════════════════════════════════
    # SPACING & LAYOUT
    # ══════════════════════════════════════════════════════════════
    
    # Spacing Scale (8px base)
    SPACE_NONE = 0
    SPACE_XXS = 2
    SPACE_XS = 4
    SPACE_SM = 8
    SPACE_MD = 12
    SPACE_LG = 16
    SPACE_XL = 24
    SPACE_2XL = 32
    SPACE_3XL = 48
    SPACE_4XL = 64
    
    # Layout
    SIDEBAR_WIDTH = 72              # Compact icon-based sidebar
    SIDEBAR_WIDTH_EXPANDED = 240    # Expanded sidebar
    CONTENT_MAX_WIDTH = 1400        # Max content width
    CARD_MIN_WIDTH = 280            # Minimum card width
    
    # Grid
    GRID_GAP = 24                   # Gap between cards
    GRID_COLUMNS = 4                # Default grid columns
    
    # ══════════════════════════════════════════════════════════════
    # BORDER RADIUS
    # ══════════════════════════════════════════════════════════════
    
    RADIUS_NONE = 0
    RADIUS_SM = 6
    RADIUS_MD = 8
    RADIUS_LG = 12
    RADIUS_XL = 16
    RADIUS_2XL = 20
    RADIUS_3XL = 24
    RADIUS_FULL = 9999              # Fully rounded (pills)
    
    # ══════════════════════════════════════════════════════════════
    # SHADOWS & EFFECTS - Material Elevation
    # ══════════════════════════════════════════════════════════════
    
    # Material Shadows (Subtle elevation, no glows)
    SHADOW_NONE = "none"
    SHADOW_SM = "0 1px 3px rgba(0, 0, 0, 0.3), 0 1px 2px rgba(0, 0, 0, 0.24)"  # Subtle depth
    SHADOW_MD = "0 3px 6px rgba(0, 0, 0, 0.4), 0 2px 4px rgba(0, 0, 0, 0.32)"  # Standard elevation
    SHADOW_LG = "0 6px 12px rgba(0, 0, 0, 0.5), 0 4px 8px rgba(0, 0, 0, 0.4)"   # High elevation
    SHADOW_XL = "0 12px 24px rgba(0, 0, 0, 0.6), 0 8px 16px rgba(0, 0, 0, 0.48)" # Maximum elevation
    SHADOW_FLOAT = "0 8px 20px rgba(0, 0, 0, 0.45), 0 4px 10px rgba(0, 0, 0, 0.35)" # Floating cards
    
    # Glow Effects - Minimal accent use only for key actions
    GLOW_BLUE = "0 0 12px rgba(59, 158, 255, 0.15)"  # Muted blue glow
    GLOW_BLUE_INTENSE = "0 0 16px rgba(59, 158, 255, 0.25)"  # Slightly stronger
    GLOW_BLUE_SUBTLE = "0 0 8px rgba(59, 158, 255, 0.1)"  # Very subtle
    GLOW_PURPLE = "0 0 12px rgba(139, 92, 246, 0.15)"  # Muted purple
    GLOW_TEAL = "0 0 12px rgba(45, 212, 191, 0.15)"  # Muted teal
    GLOW_AMBIENT = "0 0 24px rgba(59, 158, 255, 0.05)"  # Barely visible ambient
    
    # Card-specific shadows (clean material elevation)
    CARD_SHADOW = "0 2px 8px rgba(0, 0, 0, 0.35), 0 1px 4px rgba(0, 0, 0, 0.28)"
    CARD_SHADOW_HOVER = "0 4px 12px rgba(0, 0, 0, 0.42), 0 2px 6px rgba(0, 0, 0, 0.34)"  # No cyan glow
    CARD_SHADOW_ACTIVE = "0 1px 4px rgba(0, 0, 0, 0.28)"
    
    # Blur (Reduced - only for modals/overlays)
    BLUR_SM = "blur(8px)"
    BLUR_MD = "blur(16px)"
    BLUR_LG = "blur(24px)"
    BLUR_XL = "blur(32px)"  # For background effects
    
    # Inner shadow for depth (not glow)
    INNER_SHADOW = "inset 0 1px 3px rgba(0, 0, 0, 0.25)"
    INNER_GLOW_SUBTLE = "inset 0 1px 0 rgba(255, 255, 255, 0.04)"  # Subtle highlight
    
    # ══════════════════════════════════════════════════════════════
    # ANIMATION & TRANSITIONS - Strict Discipline
    # ══════════════════════════════════════════════════════════════
    
    # Single universal timing for all interactions
    DURATION_INSTANT = "0ms"
    DURATION_STANDARD = "220ms"     # Universal interaction timing
    DURATION_FADE = "300ms"         # Only for fade-in on load
    
    # Legacy aliases (mapped to standard)
    DURATION_FAST = "220ms"
    DURATION_NORMAL = "220ms"
    DURATION_SLOW = "220ms"
    DURATION_SLOWER = "220ms"
    DURATION_SLOWEST = "220ms"
    
    # Single easing - ease-out only
    EASING_DEFAULT = "ease-out"
    EASING_SMOOTH = "ease-out"      # No complex curves
    EASING_SPRING = "ease-out"      # No spring effects
    EASING_GENTLE = "ease-out"      # Consistency
    
    # ══════════════════════════════════════════════════════════════
    # STYLESHEETS
    # ══════════════════════════════════════════════════════════════
    
    @staticmethod
    def get_global_stylesheet():
        """Global application stylesheet with framework overrides"""
        return f"""
        /* ═══════════════════════════════════════════════════════════
           FRAMEWORK OVERRIDE - Disable ALL default interactions
           ═══════════════════════════════════════════════════════════ */
        
        * {{
            outline: none;
            font-family: {AetherTheme.FONT_FAMILY};
        }}
        
        /* Disable default focus rectangles globally */
        *:focus {{
            outline: none;
            border: none;
        }}
        
        /* Disable default hover effects */
        QPushButton, QToolButton, QTabBar::tab, QListWidget::item, QTreeWidget::item, QTableWidget::item {{
            outline: none;
        }}
        
        /* ═══════════════════════════════════════════════════════════
           GLOBAL STYLES
           ═══════════════════════════════════════════════════════════ */
        
        * {{
            font-family: {AetherTheme.FONT_FAMILY};
        }}
        
        QWidget {{
            background-color: {AetherTheme.BG_PRIMARY};
            color: {AetherTheme.TEXT_PRIMARY};
            font-size: {AetherTheme.FONT_SIZE_BODY}px;
            selection-background-color: {AetherTheme.AETHER_BLUE};
            selection-color: {AetherTheme.TEXT_INVERSE};
        }}
        
        QMainWindow {{
            background-color: {AetherTheme.BG_PRIMARY};
        }}
        
        /* ═══════════════════════════════════════════════════════════
           SCROLLBARS - Minimal and elegant
           ═══════════════════════════════════════════════════════════ */
        
        QScrollBar:vertical {{
            background: transparent;
            width: 8px;
            margin: 4px 2px 4px 2px;
        }}
        
        QScrollBar::handle:vertical {{
            background: {AetherTheme.BORDER_DEFAULT};
            border-radius: 4px;
            min-height: 40px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background: {AetherTheme.TEXT_MUTED};
        }}
        
        QScrollBar::add-line:vertical,
        QScrollBar::sub-line:vertical,
        QScrollBar::add-page:vertical,
        QScrollBar::sub-page:vertical {{
            background: transparent;
            height: 0px;
        }}
        
        QScrollBar:horizontal {{
            background: transparent;
            height: 8px;
            margin: 2px 4px 2px 4px;
        }}
        
        QScrollBar::handle:horizontal {{
            background: {AetherTheme.BORDER_DEFAULT};
            border-radius: 4px;
            min-width: 40px;
        }}
        
        QScrollBar::handle:horizontal:hover {{
            background: {AetherTheme.TEXT_MUTED};
        }}
        
        QScrollBar::add-line:horizontal,
        QScrollBar::sub-line:horizontal,
        QScrollBar::add-page:horizontal,
        QScrollBar::sub-page:horizontal {{
            background: transparent;
            width: 0px;
        }}
        
        /* ═══════════════════════════════════════════════════════════
           TOOLTIPS
           ═══════════════════════════════════════════════════════════ */
        
        QToolTip {{
            background-color: {AetherTheme.BG_ELEVATED};
            color: {AetherTheme.TEXT_PRIMARY};
            border: 1px solid {AetherTheme.BORDER_DEFAULT};
            border-radius: {AetherTheme.RADIUS_SM}px;
            padding: 8px 12px;
            font-size: {AetherTheme.FONT_SIZE_SMALL}px;
        }}
        
        /* ═══════════════════════════════════════════════════════════
           LABELS
           ═══════════════════════════════════════════════════════════ */
        
        QLabel {{
            background: transparent;
            color: {AetherTheme.TEXT_PRIMARY};
            border: none;
            padding: 0px;
        }}
        
        /* ═══════════════════════════════════════════════════════════
           FRAMES
           ═══════════════════════════════════════════════════════════ */
        
        QFrame {{
            background-color: transparent;
            border: none;
        }}
        
        /* ═══════════════════════════════════════════════════════════
           SCROLL AREA
           ═══════════════════════════════════════════════════════════ */
        
        QScrollArea {{
            background-color: transparent;
            border: none;
        }}
        
        QScrollArea > QWidget > QWidget {{
            background-color: transparent;
        }}
        
        /* ═══════════════════════════════════════════════════════════
           STACKED WIDGET
           ═══════════════════════════════════════════════════════════ */
        
        QStackedWidget {{
            background-color: {AetherTheme.BG_PRIMARY};
        }}
        
        /* ═══════════════════════════════════════════════════════════
           MENU BAR - Hidden but functional
           ═══════════════════════════════════════════════════════════ */
        
        QMenuBar {{
            background-color: {AetherTheme.BG_SECONDARY};
            color: {AetherTheme.TEXT_PRIMARY};
            border: none;
            padding: 4px 8px;
        }}
        
        QMenuBar::item {{
            background: transparent;
            padding: 6px 12px;
            border-radius: {AetherTheme.RADIUS_SM}px;
        }}
        
        QMenuBar::item:selected {{
            background-color: {AetherTheme.SURFACE_HOVER};
        }}
        
        QMenu {{
            background-color: {AetherTheme.BG_ELEVATED};
            border: 1px solid {AetherTheme.BORDER_DEFAULT};
            border-radius: {AetherTheme.RADIUS_MD}px;
            padding: 8px;
        }}
        
        QMenu::item {{
            padding: 10px 32px 10px 16px;
            border-radius: {AetherTheme.RADIUS_SM}px;
            color: {AetherTheme.TEXT_PRIMARY};
        }}
        
        QMenu::item:selected {{
            background-color: {AetherTheme.AETHER_BLUE_GLOW};
            color: {AetherTheme.AETHER_BLUE};
        }}
        
        QMenu::separator {{
            height: 1px;
            background: {AetherTheme.BORDER_DEFAULT};
            margin: 6px 8px;
        }}
        
        /* ═══════════════════════════════════════════════════════════
           STATUS BAR
           ═══════════════════════════════════════════════════════════ */
        
        QStatusBar {{
            background-color: {AetherTheme.BG_SECONDARY};
            color: {AetherTheme.TEXT_TERTIARY};
            border-top: 1px solid {AetherTheme.BORDER_MUTED};
            font-size: {AetherTheme.FONT_SIZE_CAPTION}px;
            padding: 4px 16px;
        }}
        
        QStatusBar::item {{
            border: none;
        }}
        
        /* ═══════════════════════════════════════════════════════════
           TAB WIDGET - Minimal interaction, text-only hover
           ═══════════════════════════════════════════════════════════ */
        
        QTabWidget::pane {{
            background-color: {AetherTheme.BG_TERTIARY};
            border: 1px solid {AetherTheme.BORDER_DEFAULT};
            border-radius: {AetherTheme.RADIUS_LG}px;
            padding: 16px;
        }}
        
        QTabBar::tab {{
            background-color: transparent;  /* Inactive: transparent */
            color: {AetherTheme.TEXT_MUTED};  /* Inactive: muted text */
            padding: 10px 20px;
            margin-right: 4px;
            border-radius: {AetherTheme.RADIUS_MD}px;
            font-weight: {AetherTheme.WEIGHT_MEDIUM};
            border: none;
        }}
        
        QTabBar::tab:selected {{
            background-color: {AetherTheme.BG_TERTIARY};  /* Active: soft gray surface */
            color: {AetherTheme.TEXT_PRIMARY};  /* Active: white text */
            border-bottom: 2px solid {AetherTheme.AETHER_BLUE};  /* Subtle indicator */
        }}
        
        QTabBar::tab:hover:!selected {{
            background-color: transparent;  /* NO background fill on hover */
            color: {AetherTheme.TEXT_SECONDARY};  /* Text brightens slightly only */
        }}
        
        /* ═══════════════════════════════════════════════════════════
           GROUP BOX
           ═══════════════════════════════════════════════════════════ */
        
        QGroupBox {{
            background-color: {AetherTheme.SURFACE_DEFAULT};
            border: 1px solid {AetherTheme.BORDER_DEFAULT};
            border-radius: {AetherTheme.RADIUS_LG}px;
            margin-top: 24px;
            padding: 20px 16px 16px 16px;
            font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
        }}
        
        QGroupBox::title {{
            subcontrol-origin: margin;
            subcontrol-position: top left;
            left: 16px;
            padding: 0 8px;
            color: {AetherTheme.TEXT_SECONDARY};
            font-size: {AetherTheme.FONT_SIZE_SMALL}px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        
        /* ═══════════════════════════════════════════════════════════
           CHECK BOX
           ═══════════════════════════════════════════════════════════ */
        
        QCheckBox {{
            color: {AetherTheme.TEXT_PRIMARY};
            spacing: 10px;
        }}
        
        QCheckBox::indicator {{
            width: 20px;
            height: 20px;
            border-radius: 6px;
            border: 2px solid {AetherTheme.BORDER_DEFAULT};
            background-color: {AetherTheme.BG_SECONDARY};
        }}
        
        QCheckBox::indicator:hover {{
            border-color: {AetherTheme.BORDER_MUTED};  /* Neutral hover, no accent */
        }}
        
        QCheckBox::indicator:checked {{
            background-color: {AetherTheme.AETHER_BLUE};  /* Accent for active state */
            border-color: {AetherTheme.AETHER_BLUE};
        }}
        
        /* ═══════════════════════════════════════════════════════════
           COMBO BOX
           ═══════════════════════════════════════════════════════════ */
        
        QComboBox {{
            background-color: {AetherTheme.BG_SECONDARY};
            border: 1px solid {AetherTheme.BORDER_DEFAULT};
            border-radius: {AetherTheme.RADIUS_MD}px;
            padding: 10px 16px;
            color: {AetherTheme.TEXT_PRIMARY};
            min-width: 120px;
        }}
        
        QComboBox:hover {{
            border-color: {AetherTheme.BORDER_MUTED};  /* Neutral hover */
        }}
        
        QComboBox:focus {{
            border-color: {AetherTheme.AETHER_BLUE};  /* Accent only for active state */
        }}
        
        QComboBox::drop-down {{
            border: none;
            padding-right: 12px;
        }}
        
        QComboBox::down-arrow {{
            image: none;
            border-left: 5px solid transparent;
            border-right: 5px solid transparent;
            border-top: 6px solid {AetherTheme.TEXT_SECONDARY};
        }}
        
        QComboBox QAbstractItemView {{
            background-color: {AetherTheme.BG_ELEVATED};
            border: 1px solid {AetherTheme.BORDER_DEFAULT};
            border-radius: {AetherTheme.RADIUS_MD}px;
            padding: 8px;
            selection-background-color: {AetherTheme.AETHER_BLUE_GLOW};
            selection-color: {AetherTheme.AETHER_BLUE};
        }}
        
        /* ═══════════════════════════════════════════════════════════
           SPIN BOX
           ═══════════════════════════════════════════════════════════ */
        
        QSpinBox {{
            background-color: {AetherTheme.BG_SECONDARY};
            border: 1px solid {AetherTheme.BORDER_DEFAULT};
            border-radius: {AetherTheme.RADIUS_MD}px;
            padding: 8px 12px;
            color: {AetherTheme.TEXT_PRIMARY};
        }}
        
        QSpinBox:hover {{
            border-color: {AetherTheme.BORDER_MUTED};  /* Neutral hover */
        }}
        
        QSpinBox:focus {{
            border-color: {AetherTheme.AETHER_BLUE};  /* Accent for active state */
        }}
        
        /* ═══════════════════════════════════════════════════════════
           TREE WIDGET / LIST WIDGET
           ═══════════════════════════════════════════════════════════ */
        
        QTreeWidget, QListWidget {{
            background-color: {AetherTheme.BG_SECONDARY};
            border: 1px solid {AetherTheme.BORDER_DEFAULT};
            border-radius: {AetherTheme.RADIUS_LG}px;
            padding: 8px;
            outline: none;
        }}
        
        QTreeWidget::item, QListWidget::item {{
            padding: 10px 12px;
            border-radius: {AetherTheme.RADIUS_SM}px;
            color: {AetherTheme.TEXT_PRIMARY};
        }}
        
        QTreeWidget::item:hover, QListWidget::item:hover {{
            background-color: {AetherTheme.SURFACE_HOVER};
        }}
        
        QTreeWidget::item:selected, QListWidget::item:selected {{
            background-color: {AetherTheme.AETHER_BLUE_GLOW};
            color: {AetherTheme.AETHER_BLUE};
        }}
        
        QTreeWidget::branch {{
            background: transparent;
        }}
        
        QHeaderView::section {{
            background-color: {AetherTheme.BG_TERTIARY};
            color: {AetherTheme.TEXT_SECONDARY};
            border: none;
            padding: 10px 16px;
            font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
            font-size: {AetherTheme.FONT_SIZE_SMALL}px;
            text-transform: uppercase;
        }}
        
        /* ═══════════════════════════════════════════════════════════
           TABLE WIDGET
           ═══════════════════════════════════════════════════════════ */
        
        QTableWidget {{
            background-color: {AetherTheme.BG_SECONDARY};
            border: 1px solid {AetherTheme.BORDER_DEFAULT};
            border-radius: {AetherTheme.RADIUS_LG}px;
            gridline-color: {AetherTheme.BORDER_MUTED};
        }}
        
        QTableWidget::item {{
            padding: 12px;
            border: none;
        }}
        
        QTableWidget::item:selected {{
            background-color: {AetherTheme.AETHER_BLUE_GLOW};
            color: {AetherTheme.AETHER_BLUE};
        }}
        
        /* ═══════════════════════════════════════════════════════════
           TEXT EDIT
           ═══════════════════════════════════════════════════════════ */
        
        QTextEdit, QPlainTextEdit {{
            background-color: {AetherTheme.BG_SECONDARY};
            border: 1px solid {AetherTheme.BORDER_DEFAULT};
            border-radius: {AetherTheme.RADIUS_LG}px;
            padding: 12px;
            color: {AetherTheme.TEXT_PRIMARY};
            font-family: {AetherTheme.FONT_MONO};
        }}
        
        QTextEdit:focus, QPlainTextEdit:focus {{
            border-color: {AetherTheme.AETHER_BLUE};
        }}
        """
    
    @staticmethod
    def get_sidebar_stylesheet():
        """Sidebar navigation stylesheet"""
        return f"""
        /* Sidebar Container */
        QWidget#sidebar {{
            background-color: {AetherTheme.BG_SECONDARY};
            border-right: 1px solid {AetherTheme.BORDER_MUTED};
        }}
        
        /* Navigation Button */
        QPushButton {{
            background-color: transparent;
            color: {AetherTheme.TEXT_TERTIARY};
            border: none;
            border-radius: {AetherTheme.RADIUS_MD}px;
            padding: 14px;
            margin: 2px 8px;
            font-size: 20px;
            text-align: center;
        }}
        
        QPushButton:hover {{
            background-color: {AetherTheme.SURFACE_HOVER};
            color: {AetherTheme.TEXT_PRIMARY};
        }}
        
        QPushButton:checked {{
            background-color: {AetherTheme.AETHER_BLUE_GLOW};
            color: {AetherTheme.AETHER_BLUE};
        }}
        
        /* Active indicator bar */
        QPushButton:checked::before {{
            content: "";
            position: absolute;
            left: 0;
            top: 25%;
            height: 50%;
            width: 3px;
            background-color: {AetherTheme.AETHER_BLUE};
            border-radius: 2px;
        }}
        """
    
    @staticmethod
    def get_button_style(variant="primary"):
        """Button styles - explicit interaction states, improved visibility"""
        styles = {
            "primary": {  # Blue accent actions
                "bg": AetherTheme.AETHER_BLUE,
                "bg_hover": "#4ea7ff",  # +6% brightness, explicit
                "bg_pressed": "#2a7fd9",  # -6% brightness, explicit
                "text": "#ffffff",
                "border": "none"
            },
            "secondary": {  # Lighter gray for better visibility
                "bg": AetherTheme.SURFACE_DEFAULT,
                "bg_hover": AetherTheme.SURFACE_DEFAULT,  # SAME background
                "bg_pressed": "#2a2f38",  # Slightly darker
                "text": AetherTheme.TEXT_SECONDARY,
                "text_hover": AetherTheme.TEXT_PRIMARY,
                "border": f"1px solid {AetherTheme.BORDER_DEFAULT}",
                "border_hover": f"1px solid {AetherTheme.BORDER_ACCENT}"
            },
            "destructive": {  # Dangerous actions - improved visibility
                "bg": "#373d47",  # Lighter for better visibility
                "bg_hover": "#373d47",  # SAME, no darkening
                "bg_pressed": "#30353e",
                "text": "#c97373",  # Muted red text
                "text_hover": "#d68585",  # Brighter red
                "border": "1px solid rgba(201, 115, 115, 0.35)",
                "border_hover": "1px solid rgba(214, 133, 133, 0.55)"
            },
            "ghost": {
                "bg": "transparent",
                "bg_hover": "rgba(255, 255, 255, 0.04)",
                "bg_pressed": "rgba(255, 255, 255, 0.06)",
                "text": AetherTheme.TEXT_SECONDARY,
                "border": "none"
            }
        }
        
        s = styles.get(variant, styles["primary"])
        
        # Handle secondary/destructive with border/text changes on hover
        if variant in ["secondary", "destructive"]:
            return f"""
            QPushButton {{
                background-color: {s['bg']};
                color: {s['text']};
                border: {s['border']};
                border-radius: {AetherTheme.RADIUS_MD}px;
                padding: 10px 20px;
                font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
                font-size: {AetherTheme.FONT_SIZE_BODY}px;
            }}
            
            QPushButton:hover {{
                background-color: {s['bg_hover']};  /* NO darkening */
                color: {s.get('text_hover', s['text'])};
                border: {s.get('border_hover', s['border'])};
            }}
            
            QPushButton:pressed {{
                background-color: {s['bg_pressed']};
            }}
            
            QPushButton:disabled {{
                background-color: {AetherTheme.BG_TERTIARY};
                color: {AetherTheme.TEXT_DISABLED};
                border: 1px solid {AetherTheme.BORDER_SUBTLE};
            }}
            """
        else:
            return f"""
            QPushButton {{
                background-color: {s['bg']};
                color: {s['text']};
                border: {s['border']};
                border-radius: {AetherTheme.RADIUS_MD}px;
                padding: 10px 20px;
                font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
                font-size: {AetherTheme.FONT_SIZE_BODY}px;
            }}
            
            QPushButton:hover {{
                background-color: {s['bg_hover']};  /* Explicit brightness */
            }}
            
            QPushButton:pressed {{
                background-color: {s['bg_pressed']};
            }}
            
            QPushButton:disabled {{
                background-color: {AetherTheme.BG_TERTIARY};
                color: {AetherTheme.TEXT_DISABLED};
            }}
            """
    
    @staticmethod
    def get_input_style():
        """Input field stylesheet"""
        return f"""
        QLineEdit {{
            background-color: {AetherTheme.BG_SECONDARY};
            border: 1px solid {AetherTheme.BORDER_DEFAULT};
            border-radius: {AetherTheme.RADIUS_MD}px;
            padding: 12px 16px;
            color: {AetherTheme.TEXT_PRIMARY};
            font-size: {AetherTheme.FONT_SIZE_BODY}px;
            selection-background-color: {AetherTheme.AETHER_BLUE};
        }}
        
        QLineEdit:hover {{
            border-color: {AetherTheme.BORDER_MUTED};  /* Neutral, not accent */
        }}
        
        QLineEdit:focus {{
            border-color: {AetherTheme.AETHER_BLUE};  /* Only border changes - accent allowed for active state */
        }}
        
        QLineEdit::placeholder {{
            color: {AetherTheme.TEXT_MUTED};
        }}
        """
    
    @staticmethod
    def get_card_style(glow=False, interactive=False):
        """Card container - completely non-interactive by default, NO hover"""
        # Cards are NOT buttons - absolutely no interaction unless explicitly needed
        # Even if interactive=True, only allow subtle border, NO background change
        hover_style = "" if not interactive else f"""
        QFrame:hover {{
            border-color: {AetherTheme.BORDER_MUTED};  /* Faint border highlight only */
        }}
        """
        
        return f"""
        QFrame {{
            background-color: {AetherTheme.SURFACE_DEFAULT};
            border: 1px solid {AetherTheme.BORDER_DEFAULT};
            border-radius: {AetherTheme.RADIUS_XL}px;
        }}
        {hover_style}
        """
    
    @staticmethod
    def get_progress_style(color=None):
        """Progress bar stylesheet with gradient"""
        if color is None:
            color = AetherTheme.AETHER_BLUE
        
        return f"""
        QProgressBar {{
            background-color: {AetherTheme.BG_ELEVATED};
            border: none;
            border-radius: 4px;
            height: 6px;
            text-align: center;
        }}
        
        QProgressBar::chunk {{
            background-color: {color};
            border-radius: 4px;
        }}
        """
    
    @staticmethod
    def get_tree_style():
        """Tree widget stylesheet - clean modern style without alternating colors"""
        return f"""
        QTreeWidget {{
            background-color: {AetherTheme.BG_SECONDARY};
            border: 1px solid {AetherTheme.BORDER_SUBTLE};
            border-radius: {AetherTheme.RADIUS_LG}px;
            padding: 4px;
            color: {AetherTheme.TEXT_PRIMARY};
            font-size: {AetherTheme.FONT_SIZE_BODY}px;
            outline: none;
        }}
        
        QTreeWidget::item {{
            padding: 10px 12px;
            border: none;
            border-bottom: 1px solid {AetherTheme.BORDER_SUBTLE};
        }}
        
        QTreeWidget::item:last-child {{
            border-bottom: none;
        }}
        
        QTreeWidget::item:hover {{
            background-color: transparent;  /* NO hover effect */
        }}
        
        QTreeWidget::item:selected {{
            background-color: rgba(59, 158, 255, 0.08);  /* Minimal selected state */
            color: {AetherTheme.TEXT_PRIMARY};
            border-left: 2px solid {AetherTheme.AETHER_BLUE};
        }}
        
        QTreeWidget::branch {{
            background: transparent;
        }}
        
        QTreeWidget::branch:has-children:!has-siblings:closed,
        QTreeWidget::branch:closed:has-children:has-siblings {{
            border-image: none;
            image: none;
        }}
        
        QTreeWidget::branch:open:has-children:!has-siblings,
        QTreeWidget::branch:open:has-children:has-siblings {{
            border-image: none;
            image: none;
        }}
        
        QHeaderView::section {{
            background-color: {AetherTheme.BG_TERTIARY};
            color: {AetherTheme.TEXT_MUTED};
            border: none;
            border-bottom: 1px solid {AetherTheme.BORDER_SUBTLE};
            padding: 12px 16px;
            font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
            font-size: {AetherTheme.FONT_SIZE_CAPTION}px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        
        QScrollBar:vertical {{
            background: transparent;
            width: 8px;
            border-radius: 4px;
        }}
        
        QScrollBar::handle:vertical {{
            background: rgba(255, 255, 255, 0.1);
            border-radius: 4px;
            min-height: 40px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background: rgba(255, 255, 255, 0.15);
        }}
        
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
        """
    
    @staticmethod
    def get_table_style():
        """Table widget stylesheet - clean modern style without alternating colors"""
        return f"""
        QTableWidget {{
            background-color: {AetherTheme.BG_SECONDARY};
            border: 1px solid {AetherTheme.BORDER_SUBTLE};
            border-radius: {AetherTheme.RADIUS_LG}px;
            gridline-color: transparent;
            color: {AetherTheme.TEXT_PRIMARY};
            font-size: {AetherTheme.FONT_SIZE_BODY}px;
            outline: none;
        }}
        
        QTableWidget::item {{
            padding: 12px 16px;
            border: none;
            border-bottom: 1px solid {AetherTheme.BORDER_SUBTLE};
        }}
        
        QTableWidget::item:hover {{
            background-color: transparent;  /* NO hover effect */
        }}
        
        QTableWidget::item:selected {{
            background-color: rgba(59, 158, 255, 0.08);
            color: {AetherTheme.TEXT_PRIMARY};
        }}
        
        QHeaderView::section {{
            background-color: {AetherTheme.BG_TERTIARY};
            color: {AetherTheme.TEXT_MUTED};
            border: none;
            border-bottom: 1px solid {AetherTheme.BORDER_SUBTLE};
            padding: 12px 16px;
            font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
            font-size: {AetherTheme.FONT_SIZE_CAPTION}px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        
        QScrollBar:vertical {{
            background: transparent;
            width: 8px;
            border-radius: 4px;
        }}
        
        QScrollBar::handle:vertical {{
            background: rgba(255, 255, 255, 0.1);
            border-radius: 4px;
            min-height: 40px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background: rgba(255, 255, 255, 0.15);
        }}
        
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
        """
    
    @staticmethod
    def get_list_style():
        """List widget stylesheet - clean modern style without alternating colors"""
        return f"""
        QListWidget {{
            background-color: {AetherTheme.BG_SECONDARY};
            border: 1px solid {AetherTheme.BORDER_SUBTLE};
            border-radius: {AetherTheme.RADIUS_LG}px;
            padding: 4px;
            color: {AetherTheme.TEXT_PRIMARY};
            font-size: {AetherTheme.FONT_SIZE_BODY}px;
            outline: none;
        }}
        
        QListWidget::item {{
            padding: 12px 16px;
            border: none;
            border-bottom: 1px solid {AetherTheme.BORDER_SUBTLE};
            border-radius: 0px;
        }}
        
        QListWidget::item:last-child {{
            border-bottom: none;
        }}
        
        QListWidget::item:hover {{
            background-color: transparent;  /* NO hover effect */
        }}
        
        QListWidget::item:selected {{
            background-color: rgba(59, 158, 255, 0.08);
            color: {AetherTheme.TEXT_PRIMARY};
            border-left: 2px solid {AetherTheme.AETHER_BLUE};
        }}
        
        QScrollBar:vertical {{
            background: transparent;
            width: 8px;
            border-radius: 4px;
        }}
        
        QScrollBar::handle:vertical {{
            background: rgba(255, 255, 255, 0.1);
            border-radius: 4px;
            min-height: 40px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background: rgba(255, 255, 255, 0.15);
        }}
        
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
        """
    
    @staticmethod
    def get_tab_style():
        """Tab widget - minimal interaction, text-only hover"""
        return f"""
        QTabWidget::pane {{
            background-color: {AetherTheme.BG_SECONDARY};
            border: 1px solid {AetherTheme.BORDER_DEFAULT};
            border-radius: {AetherTheme.RADIUS_LG}px;
            border-top-left-radius: 0px;
        }}
        
        QTabBar::tab {{
            background-color: transparent;  /* Inactive: transparent */
            color: {AetherTheme.TEXT_MUTED};
            border: none;
            padding: 12px 20px;
            margin-right: 2px;
            border-top-left-radius: {AetherTheme.RADIUS_MD}px;
            border-top-right-radius: {AetherTheme.RADIUS_MD}px;
            font-weight: {AetherTheme.WEIGHT_MEDIUM};
        }}
        
        QTabBar::tab:hover {{
            background-color: transparent;  /* NO background fill */
            color: {AetherTheme.TEXT_SECONDARY};  /* Text brightens slightly */
        }}
        
        QTabBar::tab:selected {{
            background-color: {AetherTheme.BG_TERTIARY};  /* Active: soft gray */
            color: {AetherTheme.TEXT_PRIMARY};  /* White text */
            border-bottom: 2px solid {AetherTheme.AETHER_BLUE};  /* Subtle indicator */
        }}
        """
    
    @staticmethod
    def get_groupbox_style():
        """GroupBox stylesheet"""
        return f"""
        QGroupBox {{
            background-color: {AetherTheme.SURFACE_DEFAULT};
            border: 1px solid {AetherTheme.BORDER_DEFAULT};
            border-radius: {AetherTheme.RADIUS_LG}px;
            margin-top: 24px;
            padding: 16px;
            font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
            font-size: {AetherTheme.FONT_SIZE_BODY}px;
        }}
        
        QGroupBox::title {{
            subcontrol-origin: margin;
            subcontrol-position: top left;
            left: 16px;
            padding: 0 8px;
            color: {AetherTheme.TEXT_PRIMARY};
            background-color: {AetherTheme.BG_PRIMARY};
        }}
        """


# Compatibility alias
ModernTheme = AetherTheme
