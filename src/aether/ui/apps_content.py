"""
Apps Content Page for Aether
Enhanced Applications Monitor with card-based UI and AetherTheme styling
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QProgressBar, QTextEdit, QFrame, QScrollArea,
    QListWidget, QListWidgetItem, QGridLayout,
    QButtonGroup, QSizePolicy, QCheckBox, QTableWidget, 
    QTableWidgetItem, QHeaderView, QMessageBox, QLineEdit,
    QTabWidget, QGroupBox, QTreeWidget, QTreeWidgetItem,
    QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt, QTimer, QThread, Signal
from PySide6.QtGui import QFont, QColor
from .aether_theme import AetherTheme
from core.enhanced_tweak_engine import EnhancedTweakEngine, TweakStatus
from core.tweak_executor import is_admin
from .controller_navigation import ControllerNavigationMixin
import winreg
import subprocess
import threading
import os
import json
import time
import shlex
import logging

logger = logging.getLogger("aether.apps_content")


class AppCard(QFrame):
    """Individual application management card widget with Aether styling."""
    action_triggered = Signal(str, dict)
    
    def __init__(self, data):
        super().__init__()
        self.data = data
        self.init_ui()
        
    def init_ui(self):
        """Initialize the card UI."""
        self.setFixedHeight(160)
        self.setStyleSheet(f"""
            AppCard {{
                background-color: {AetherTheme.SURFACE_DEFAULT};
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
                border-radius: {AetherTheme.RADIUS_LG}px;
                margin: 4px;
            }}
            AppCard:hover {{
                background-color: {AetherTheme.SURFACE_HOVER};
                border-color: {AetherTheme.BORDER_ACCENT};
            }}
        """)
        
        # Add shadow effect
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(12)
        shadow.setColor(QColor(0, 0, 0, 30))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(8)
        
        # Header with icon and title
        header = QHBoxLayout()
        header.setSpacing(12)
        
        title = QLabel(f"{self.data['icon']} {self.data['name']}")
        title.setStyleSheet(f"""
            color: {AetherTheme.TEXT_PRIMARY}; 
            font-weight: {AetherTheme.WEIGHT_BOLD}; 
            font-size: {AetherTheme.FONT_SIZE_BODY}px;
        """)
        title.setWordWrap(True)
        header.addWidget(title, 1)
        
        # Status indicator
        if 'status' in self.data:
            status = QLabel(self.data['status'])
            status_colors = {
                'Available': AetherTheme.ACCENT_TEAL, 
                'Installed': AetherTheme.AETHER_BLUE, 
                'Running': AetherTheme.ACCENT_AMBER, 
                'Disabled': AetherTheme.TEXT_TERTIARY
            }
            color = status_colors.get(self.data['status'], AetherTheme.TEXT_TERTIARY)
            status.setStyleSheet(f"""
                background-color: {color};
                color: {AetherTheme.BG_PRIMARY}; 
                padding: 4px 10px; 
                border-radius: 10px;
                font-size: {AetherTheme.FONT_SIZE_CAPTION}px; 
                font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
            """)
            status.setMaximumWidth(80)
            status.setAlignment(Qt.AlignmentFlag.AlignCenter)
            header.addWidget(status)
        
        layout.addLayout(header)
        
        # Description
        desc = QLabel(self.data['description'])
        desc.setStyleSheet(f"""
            color: {AetherTheme.TEXT_TERTIARY}; 
            font-size: {AetherTheme.FONT_SIZE_SMALL}px;
        """)
        desc.setWordWrap(True)
        desc.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout.addWidget(desc)
        
        # Action buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(8)
        
        if 'primary_action' in self.data:
            primary_btn = QPushButton(self.data['primary_action'])
            primary_btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {AetherTheme.AETHER_BLUE}; 
                    color: #ffffff; 
                    border: none;
                    padding: 6px 14px; 
                    border-radius: {AetherTheme.RADIUS_SM}px; 
                    font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
                    font-size: {AetherTheme.FONT_SIZE_SMALL}px;
                }}
                QPushButton:hover {{ 
                    background-color: #4ea7ff;  /* +6% explicit */
                }}
                QPushButton:pressed {{ 
                    background-color: #2a7fd9;  /* -6% explicit */
                }}
            """)
            primary_btn.clicked.connect(lambda: self.action_triggered.emit('primary', self.data))
            button_layout.addWidget(primary_btn)
        
        if 'secondary_action' in self.data:
            secondary_btn = QPushButton(self.data['secondary_action'])
            secondary_btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {AetherTheme.SURFACE_DEFAULT}; 
                    color: {AetherTheme.TEXT_SECONDARY}; 
                    border: 1px solid {AetherTheme.BORDER_DEFAULT};
                    padding: 6px 12px; 
                    border-radius: {AetherTheme.RADIUS_SM}px; 
                    font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
                    font-size: {AetherTheme.FONT_SIZE_SMALL}px;
                }}
                QPushButton:hover {{ 
                    background-color: {AetherTheme.SURFACE_DEFAULT};  /* SAME - no darkening */
                    color: {AetherTheme.TEXT_PRIMARY};
                    border: 1px solid {AetherTheme.BORDER_ACCENT};
                }}
                QPushButton:pressed {{ 
                    background-color: #30353e;  /* Slightly darker */
                }}
            """)
            secondary_btn.clicked.connect(lambda: self.action_triggered.emit('secondary', self.data))
            button_layout.addWidget(secondary_btn)
        
        layout.addLayout(button_layout)


class AppsContent(QWidget, ControllerNavigationMixin):
    """Enhanced Applications monitoring content page with card-based UI."""

    # Signals for thread-safe UI updates
    update_installed_apps_signal = Signal(list)
    update_search_results_signal = Signal(list, list)
    show_error_signal = Signal(str)
    update_status_signal = Signal(str)
    update_progress_signal = Signal(bool)
    finish_expanded_load_signal = Signal(int)
    finish_install_signal = Signal(str, bool)
    install_log_signal = Signal(str)
    progress_bar_signal = Signal(bool)
    button_state_signal = Signal(str, bool)

    def __init__(self):
        super().__init__()
        self.init_controller_navigation()  # Initialize controller navigation
        self.installed_apps_thread = None
        self.uninstall_thread = None
        self.install_thread = None
        self.search_thread = None
        self.load_thread = None
        self.winget_packages = []  # Cache for autocomplete (display names)
        self.package_mapping = {}  # Mapping from display name to package ID
        self.app_cards = {}
        self.current_category = "all"
        
        # Initialize tweak engine for app tweaks
        self.tweak_engine = EnhancedTweakEngine()
        self.app_tweaks = []
        self.app_tweak_execution_worker = None

        # Connect signals
        self.update_installed_apps_signal.connect(self._update_installed_apps_table)
        self.update_search_results_signal.connect(self._update_search_results)
        self.show_error_signal.connect(self._show_error)
        self.update_status_signal.connect(self._update_status)
        self.update_progress_signal.connect(self._update_progress)
        self.finish_expanded_load_signal.connect(self._finish_expanded_load)
        self.finish_install_signal.connect(self._finish_install)
        self.install_log_signal.connect(self._append_install_log)
        self.progress_bar_signal.connect(self._set_progress_bar)
        self.button_state_signal.connect(self._set_button_state)

        self.init_ui()
        # Don't refresh automatically - wait for page to be shown

    def _update_status(self, message):
        """Update status label."""
        self.status_label.setText(message)

    def _update_progress(self, visible):
        """Update progress bar visibility."""
        self.progress_bar.setVisible(visible)

    def _append_install_log(self, text):
        """Append text to install log (thread-safe)."""
        if hasattr(self, 'install_log'):
            self.install_log.append(text.rstrip())

    def _set_progress_bar(self, visible):
        """Set progress bar visibility (thread-safe)."""
        self.progress_bar.setVisible(visible)

    def _finish_expanded_load(self, count):
        """Finish loading the expanded catalog (stub).

        Kept for backward compatibility after removing autocomplete. Updates
        status text with the number of cached packages if available.
        """
        try:
            total = len(self.winget_packages) if hasattr(self, 'winget_packages') else count
            self.status_label.setText(f"Loaded {total} total packages")
        except Exception:
            # Defensive: don't crash during startup if status_label isn't set yet
            pass

    def _set_button_state(self, button_name, enabled):
        """Set button enabled state (thread-safe)."""
        if hasattr(self, button_name):
            button = getattr(self, button_name)
            button.setEnabled(enabled)

    def init_ui(self):
        """Initialize the tabbed UI with Uninstall and Install tabs."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        # Title
        title = QLabel("📱 Applications Manager")
        title.setFont(QFont(AetherTheme.FONT_FAMILY, AetherTheme.FONT_SIZE_TITLE, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY}; margin-bottom: 8px;")
        layout.addWidget(title)

        # Subtitle
        self.subtitle = QLabel("Manage installed applications and install new software")
        self.subtitle.setStyleSheet(f"color: {AetherTheme.TEXT_SECONDARY}; font-size: {AetherTheme.FONT_SIZE_BODY}px; margin-bottom: 16px;")
        layout.addWidget(self.subtitle)

        # Tab widget
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet(f"""
            QTabWidget::pane {{
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
                background-color: {AetherTheme.BG_SECONDARY};
                border-radius: 4px;
            }}
            QTabBar::tab {{
                background-color: {AetherTheme.BG_TERTIARY};
                color: {AetherTheme.TEXT_SECONDARY};
                padding: 10px 20px;
                margin-right: 2px;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
            }}
            QTabBar::tab:selected {{
                background-color: {AetherTheme.AETHER_BLUE};
                color: {AetherTheme.BG_PRIMARY};
            }}
            QTabBar::tab:hover {{
                background-color: {AetherTheme.BG_ELEVATED};
            }}
        """)
        layout.addWidget(self.tab_widget)

        # Create tabs
        self.setup_uninstall_tab()
        self.setup_install_tab()

        # Progress bar for operations
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setRange(0, 0)  # Indeterminate progress
        self.progress_bar.setStyleSheet(f"""
            QProgressBar {{
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
                border-radius: 4px;
                background-color: {AetherTheme.BG_TERTIARY};
                color: {AetherTheme.TEXT_PRIMARY};
                text-align: center;
                height: 20px;
            }}
            QProgressBar::chunk {{
                background-color: {AetherTheme.AETHER_BLUE};
                border-radius: 3px;
            }}
        """)
        layout.addWidget(self.progress_bar)

        # Status label
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet(f"color: {AetherTheme.TEXT_SECONDARY}; font-size: {AetherTheme.FONT_SIZE_SMALL}px;")
        layout.addWidget(self.status_label)

    def setup_uninstall_tab(self):
        """Setup the uninstall applications tab."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # Search/Filter
        search_layout = QHBoxLayout()
        search_label = QLabel("Filter:")
        search_label.setStyleSheet(f"color: {AetherTheme.TEXT_SECONDARY}; font-weight: {AetherTheme.WEIGHT_SEMIBOLD};")
        search_layout.addWidget(search_label)

        self.installed_search = QLineEdit()
        self.installed_search.setPlaceholderText("Type to filter applications...")
        self.installed_search.setStyleSheet(f"""
            QLineEdit {{
                background-color: {AetherTheme.BG_TERTIARY};
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
                border-radius: {AetherTheme.RADIUS_MD}px;
                padding: 8px;
                color: {AetherTheme.TEXT_PRIMARY};
            }}
            QLineEdit:focus {{
                border-color: {AetherTheme.AETHER_BLUE};
            }}
        """)
        self.installed_search.textChanged.connect(self.filter_installed_apps)
        search_layout.addWidget(self.installed_search)

        layout.addLayout(search_layout)

        # Applications table
        self.installed_table = QTableWidget()
        self.installed_table.setColumnCount(4)
        self.installed_table.setHorizontalHeaderLabels(["Application", "Version", "Publisher", "Install Date"])
        self.installed_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.installed_table.setAlternatingRowColors(False)
        self.installed_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.installed_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.installed_table.setShowGrid(False)
        self.installed_table.setStyleSheet(AetherTheme.get_table_style())
        layout.addWidget(self.installed_table)

        # Control buttons
        button_layout = QHBoxLayout()

        self.refresh_installed_btn = QPushButton("🔄 Refresh List")
        self.refresh_installed_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {AetherTheme.AETHER_BLUE};
                color: #ffffff;
                border: none;
                padding: 10px 20px;
                border-radius: {AetherTheme.RADIUS_MD}px;
                font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
            }}
            QPushButton:hover {{
                background-color: #4ea7ff;  /* +6% explicit */
            }}
            QPushButton:pressed {{
                background-color: #2a7fd9;  /* -6% explicit */
            }}
        """)
        self.refresh_installed_btn.clicked.connect(self.refresh_installed_apps)
        button_layout.addWidget(self.refresh_installed_btn)

        self.uninstall_btn = QPushButton("❌ Uninstall Selected")
        self.uninstall_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #373d47;  /* Lighter dark gray for visibility */
                color: #c97373;  /* Muted red text */
                border: 1px solid rgba(201, 115, 115, 0.35);
                padding: 10px 20px;
                border-radius: {AetherTheme.RADIUS_MD}px;
                font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
            }}
            QPushButton:hover {{
                background-color: #373d47;  /* SAME - NO darkening */
                color: #d68585;  /* Brighter red */
                border: 1px solid rgba(214, 133, 133, 0.55);
            }}
            QPushButton:pressed {{
                background-color: #30353e;  /* Slightly darker */
                color: #d68585;
            }}
            QPushButton:disabled {{
                background-color: {AetherTheme.BG_TERTIARY};
                color: {AetherTheme.TEXT_DISABLED};
                border: 1px solid {AetherTheme.BORDER_SUBTLE};
            }}
        """)
        self.uninstall_btn.clicked.connect(self.uninstall_selected_app)
        self.uninstall_btn.setEnabled(False)
        button_layout.addWidget(self.uninstall_btn)

        button_layout.addStretch()
        layout.addLayout(button_layout)

        self.tab_widget.addTab(tab, "🗑️ Uninstall Applications")

        # Connect selection change
        self.installed_table.itemSelectionChanged.connect(self.on_installed_selection_changed)

    def setup_install_tab(self):
        """Setup the install applications tab using WinGet."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # Search bar
        search_layout = QHBoxLayout()
        self.install_search = QLineEdit()
        self.install_search.setPlaceholderText("Search for applications to install (e.g., Chrome, Firefox, VS Code)...")
        self.install_search.setStyleSheet(f"""
            QLineEdit {{
                background-color: {AetherTheme.BG_TERTIARY};
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
                border-radius: {AetherTheme.RADIUS_MD}px;
                padding: 10px;
                color: {AetherTheme.TEXT_PRIMARY};
                font-size: {AetherTheme.FONT_SIZE_BODY}px;
            }}
            QLineEdit:focus {{
                border-color: {AetherTheme.AETHER_BLUE};
            }}
        """)
        
        # Connect enter key to search
        self.install_search.returnPressed.connect(self.search_winget_packages)
        search_layout.addWidget(self.install_search)

        search_btn = QPushButton("🔍 Search")
        search_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {AetherTheme.AETHER_BLUE};
                color: #ffffff;
                border: none;
                padding: 10px 24px;
                border-radius: {AetherTheme.RADIUS_MD}px;
                font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
            }}
            QPushButton:hover {{
                background-color: #4ea7ff;
            }}
            QPushButton:pressed {{
                background-color: #2a7fd9;
            }}
        """)
        search_btn.clicked.connect(self.search_winget_packages)
        search_layout.addWidget(search_btn)

        layout.addLayout(search_layout)

        # Search results table
        self.search_results_table = QTableWidget()
        self.search_results_table.setColumnCount(3)
        self.search_results_table.setHorizontalHeaderLabels(["Application", "ID", "Version"])
        self.search_results_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.search_results_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.search_results_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.search_results_table.setAlternatingRowColors(False)
        self.search_results_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.search_results_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.search_results_table.setShowGrid(False)
        self.search_results_table.setStyleSheet(AetherTheme.get_table_style())
        layout.addWidget(self.search_results_table)

        # Control buttons
        button_layout = QHBoxLayout()

        self.install_selected_btn = QPushButton("📥 Install Selected")
        self.install_selected_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {AetherTheme.ACCENT_TEAL};
                color: #ffffff;
                border: none;
                padding: 10px 20px;
                border-radius: {AetherTheme.RADIUS_MD}px;
                font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
            }}
            QPushButton:hover {{
                background-color: #5cc4b0;  /* +6% explicit */
            }}
            QPushButton:pressed {{
                background-color: #3a9688;  /* -6% explicit */
            }}
            QPushButton:disabled {{
                background-color: {AetherTheme.BG_TERTIARY};
                color: {AetherTheme.TEXT_DISABLED};
            }}
        """)
        self.install_selected_btn.clicked.connect(self.install_selected_package)
        self.install_selected_btn.setEnabled(False)
        button_layout.addWidget(self.install_selected_btn)

        button_layout.addStretch()

        self.upgrade_all_btn = QPushButton("⬆️ Update All Apps")
        self.upgrade_all_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {AetherTheme.AETHER_BLUE};
                color: #ffffff;
                border: none;
                padding: 10px 20px;
                border-radius: {AetherTheme.RADIUS_MD}px;
                font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
            }}
            QPushButton:hover {{
                background-color: #4ea7ff;
            }}
            QPushButton:pressed {{
                background-color: #2a7fd9;
            }}
        """)
        self.upgrade_all_btn.clicked.connect(self.upgrade_all_packages)
        button_layout.addWidget(self.upgrade_all_btn)

        layout.addLayout(button_layout)

        # Installation log
        log_label = QLabel("Installation Log:")
        log_label.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY}; font-weight: {AetherTheme.WEIGHT_BOLD}; margin-top: 8px;")
        layout.addWidget(log_label)

        self.install_log = QTextEdit()
        self.install_log.setReadOnly(True)
        self.install_log.setMaximumHeight(120)
        self.install_log.setStyleSheet(f"""
            QTextEdit {{
                background-color: {AetherTheme.BG_PRIMARY};
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
                border-radius: {AetherTheme.RADIUS_MD}px;
                color: {AetherTheme.TEXT_SECONDARY};
                padding: 8px;
                font-family: '{AetherTheme.FONT_MONO}', 'Consolas', monospace;
                font-size: {AetherTheme.FONT_SIZE_SMALL}px;
            }}
        """)
        layout.addWidget(self.install_log)

        self.tab_widget.addTab(tab, "📦 Install Applications")

        # Connect selection change
        self.search_results_table.itemSelectionChanged.connect(self.on_search_selection_changed)

    def load_app_features(self):
        """Load application management features as cards."""
        features = [
            {
                'id': 'installed_apps',
                'name': 'Installed Applications',
                'icon': '💾',
                'description': 'View, manage, and uninstall applications currently installed on your system.',
                'category': 'management',
                'status': 'Available',
                'primary_action': 'View List',
                'secondary_action': 'Refresh'
            },
            {
                'id': 'running_processes',
                'name': 'Running Processes',
                'icon': '⚡',
                'description': 'Monitor currently running applications and processes with real-time information.',
                'category': 'monitoring',
                'status': 'Running',
                'primary_action': 'View Processes',
                'secondary_action': 'End Task'
            },
            {
                'id': 'app_installer',
                'name': 'Install Applications',
                'icon': '📦',
                'description': 'Search and install applications using Windows Package Manager (winget).',
                'category': 'install',
                'status': 'Available',
                'primary_action': 'Browse Apps',
                'secondary_action': 'Search'
            },
            {
                'id': 'microsoft_apps',
                'name': 'Microsoft Apps Manager',
                'icon': '🏢',
                'description': 'Remove or manage built-in Microsoft applications and bloatware safely.',
                'category': 'microsoft',
                'status': 'Available',
                'primary_action': 'Manage',
                'secondary_action': 'View List'
            },
            {
                'id': 'startup_manager',
                'name': 'Startup Programs',
                'icon': '🚀',
                'description': 'Control which applications start automatically when Windows boots up.',
                'category': 'management',
                'status': 'Available',
                'primary_action': 'Manage',
                'secondary_action': 'Disable All'
            },
            {
                'id': 'app_tweaks',
                'name': 'Application Tweaks',
                'icon': '⚙️',
                'description': 'Apply performance tweaks and optimizations to specific applications.',
                'category': 'tweaks',
                'status': 'Available',
                'primary_action': 'View Tweaks',
                'secondary_action': 'Apply All'
            },
            {
                'id': 'browser_manager',
                'name': 'Browser Management',
                'icon': '🌐',
                'description': 'Manage web browsers, set defaults, and configure browser-specific settings.',
                'category': 'management',
                'status': 'Available',
                'primary_action': 'Configure',
                'secondary_action': 'Set Default'
            },
            {
                'id': 'game_optimizer',
                'name': 'Game Optimizer',
                'icon': '🎮',
                'description': 'Optimize system settings and processes for better gaming performance.',
                'category': 'tweaks',
                'status': 'Available',
                'primary_action': 'Optimize',
                'secondary_action': 'Game Mode'
            },
            {
                'id': 'app_usage_stats',
                'name': 'Usage Statistics',
                'icon': '📊',
                'description': 'View detailed statistics about application usage and system resource consumption.',
                'category': 'monitoring',
                'status': 'Available',
                'primary_action': 'View Stats',
                'secondary_action': 'Export Data'
            },
            {
                'id': 'software_updater',
                'name': 'Software Updater',
                'icon': '🔄',
                'description': 'Check for and install updates for your installed applications automatically.',
                'category': 'management',
                'status': 'Available',
                'primary_action': 'Check Updates',
                'secondary_action': 'Update All'
            },
            {
                'id': 'portable_apps',
                'name': 'Portable Apps',
                'icon': '💼',
                'description': 'Manage and run portable applications that don\'t require installation.',
                'category': 'install',
                'status': 'Available',
                'primary_action': 'Browse',
                'secondary_action': 'Add Folder'
            },
            {
                'id': 'dependency_manager',
                'name': 'Dependencies',
                'icon': '🔗',
                'description': 'View and manage application dependencies, runtime libraries, and frameworks.',
                'category': 'management',
                'status': 'Available',
                'primary_action': 'View Deps',
                'secondary_action': 'Check Issues'
            }
        ]
        
        # Create cards
        row, col = 0, 0
        for feature in features:
            card = AppCard(feature)
            card.action_triggered.connect(self.handle_card_action)
            self.app_cards[feature['id']] = card
            
            self.cards_layout.addWidget(card, row, col)
            col += 1
            if col >= 3:  # 3 cards per row
                col = 0
                row += 1
        
        # Update subtitle with count
        self.subtitle.setText(f"Comprehensive application management • {len(features)} app tools")
        
        # Update category button labels with counts
        self.update_category_counts()
        
        # Update stats (placeholder values)
        self.stats_labels["installed_apps"].setText("156")
        self.stats_labels["running_processes"].setText("47")
        self.stats_labels["available_installs"].setText("5000+")
        self.stats_labels["microsoft_apps"].setText("23")

    def update_category_counts(self):
        """Update category button labels with feature counts."""
        categories = {
            "all": ("All", len(self.app_cards)),
            "management": ("Management", sum(1 for card in self.app_cards.values() if card.data['category'] == 'management')),
            "install": ("Install", sum(1 for card in self.app_cards.values() if card.data['category'] == 'install')),
            "microsoft": ("Microsoft", sum(1 for card in self.app_cards.values() if card.data['category'] == 'microsoft')),
            "monitoring": ("Monitoring", sum(1 for card in self.app_cards.values() if card.data['category'] == 'monitoring')),
            "tweaks": ("Tweaks", sum(1 for card in self.app_cards.values() if card.data['category'] == 'tweaks'))
        }
        
        for i, button in enumerate(self.category_buttons.buttons()):
            category_id = ["all", "management", "install", "microsoft", "monitoring", "tweaks"][i]
            name, count = categories[category_id]
            button.setText(f"{name} ({count})")

    def filter_category(self, category):
        """Filter cards by category with proper grid rearrangement."""
        self.current_category = category
        
        # Remove all cards from the layout
        for i in reversed(range(self.cards_layout.count())):
            child = self.cards_layout.itemAt(i).widget()
            if child:
                self.cards_layout.removeWidget(child)
                child.setParent(None)
        
        # Filter and re-add cards in proper grid arrangement
        filtered_cards = []
        for card_id, card in self.app_cards.items():
            if category == "all" or card.data['category'] == category:
                filtered_cards.append(card)
        
        # Re-arrange cards in a proper grid (3 columns)
        row, col = 0, 0
        for card in filtered_cards:
            self.cards_layout.addWidget(card, row, col)
            col += 1
            if col >= 3:  # 3 cards per row
                col = 0
                row += 1
        
        # Update subtitle with filtered count
        if category == "all":
            self.subtitle.setText(f"Comprehensive application management • {len(self.app_cards)} app tools")
        else:
            self.subtitle.setText(f"Comprehensive application management • {len(filtered_cards)} {category} tools")

    def handle_card_action(self, action_type, card_data):
        """Handle card action button clicks."""
        card_id = card_data['id']
        
        if card_id == 'installed_apps':
            if action_type == 'primary':
                self.show_installed_apps()
            else:
                self.refresh_installed_apps()
        elif card_id == 'running_processes':
            if action_type == 'primary':
                self.show_running_processes()
            else:
                self.end_selected_task()
        elif card_id == 'app_installer':
            if action_type == 'primary':
                self.show_app_installer()
            else:
                self.search_apps()
        elif card_id == 'microsoft_apps':
            if action_type == 'primary':
                self.show_microsoft_apps()
            else:
                self.refresh_microsoft_apps()
        elif card_id == 'startup_manager':
            if action_type == 'primary':
                self.show_startup_manager()
            else:
                self.disable_all_startup()
        elif card_id == 'app_tweaks':
            if action_type == 'primary':
                self.show_app_tweaks()
            else:
                self.apply_all_tweaks()
        else:
            # Default action - show info
            self.show_feature_info(card_data)

    def show_installed_apps(self):
        """Show installed applications dialog/window."""
        self._update_status("Loading installed applications...")

    def show_running_processes(self):
        """Show running processes monitor."""
        self._update_status("Loading running processes...")

    def show_app_installer(self):
        """Show application installer interface."""
        self._update_status("Loading application store...")

    def show_microsoft_apps(self):
        """Show Microsoft apps management."""
        self._update_status("Loading Microsoft applications...")

    def show_startup_manager(self):
        """Show startup programs manager."""
        self._update_status("Loading startup programs...")

    def show_app_tweaks(self):
        """Show application tweaks interface."""
        self._update_status("Loading application tweaks...")

    def show_feature_info(self, card_data):
        """Show information about an app feature."""
        self._update_status(f"Selected: {card_data['name']}")

    def search_apps(self):
        """Open app search interface."""
        self._update_status("Opening application search...")

    def end_selected_task(self):
        """End selected running task."""
        self._update_status("Ending selected process...")

    def refresh_microsoft_apps(self):
        """Refresh Microsoft apps list."""
        self._update_status("Refreshing Microsoft applications...")

    def disable_all_startup(self):
        """Disable all startup programs."""
        self._update_status("Disabling startup programs...")

    def apply_all_tweaks(self):
        """Apply all application tweaks."""
        self._update_status("Applying application tweaks...")

    def showEvent(self, event):
        """Called when the page becomes visible."""
        super().showEvent(event)
        
        # Rebuild controller navigation list
        self.rebuild_focusable_list()
        
        # Refresh installed apps if we have the button
        if hasattr(self, 'refresh_installed_btn'):
            self.refresh_installed_apps()
        
        # Refresh running apps if using old UI
        if hasattr(self, 'refresh_running_btn'):
            self.refresh_running_apps()

    def refresh_installed_apps(self):
        """Refresh the list of installed applications."""
        if self.installed_apps_thread and self.installed_apps_thread.is_alive():
            return

        if hasattr(self, 'status_label'):
            self.status_label.setText("Loading installed applications...")
        if hasattr(self, 'progress_bar'):
            self.progress_bar.setVisible(True)
        if hasattr(self, 'refresh_installed_btn'):
            self.refresh_installed_btn.setEnabled(False)

        # Start loading with timeout
        self.installed_apps_thread = threading.Thread(target=self._load_installed_apps)
        self.installed_apps_thread.daemon = True
        self.installed_apps_thread.start()

        # Set up a timeout to cancel the operation if it takes too long
        self.load_timeout_timer = QTimer()
        self.load_timeout_timer.setSingleShot(True)
        self.load_timeout_timer.timeout.connect(self._on_load_timeout)
        self.load_timeout_timer.start(15000)  # 15 second timeout

    def _on_load_timeout(self):
        """Handle load timeout."""
        if self.installed_apps_thread and self.installed_apps_thread.is_alive():
            # Thread is still running, show timeout message
            self._show_error("Loading installed applications timed out. Please try again.")
            if hasattr(self, 'progress_bar'):
                self.progress_bar.setVisible(False)
            if hasattr(self, 'refresh_installed_btn'):
                self.refresh_installed_btn.setEnabled(True)
            if hasattr(self, 'status_label'):
                self.status_label.setText("Loading timed out")

    def _load_installed_apps(self):
        """Load installed applications in background thread."""
        try:
            apps = self.get_installed_applications()

            # Cancel timeout timer
            if hasattr(self, 'load_timeout_timer'):
                self.load_timeout_timer.stop()

            # Update UI on main thread
            self.update_installed_apps_signal.emit(apps)

        except Exception as e:
            # Cancel timeout timer
            if hasattr(self, 'load_timeout_timer'):
                self.load_timeout_timer.stop()
            self.show_error_signal.emit(f"Error loading installed apps: {e}")

    def _update_installed_apps_table(self, apps):
        """Update the installed apps table (main thread)."""
        if not hasattr(self, 'installed_table'):
            return
        
        # Store app data for later use (e.g., uninstall)
        self.installed_apps = apps
            
        self.installed_table.setRowCount(0)

        for app in apps:
            row = self.installed_table.rowCount()
            self.installed_table.insertRow(row)

            self.installed_table.setItem(row, 0, QTableWidgetItem(app.get('name', 'Unknown')))
            self.installed_table.setItem(row, 1, QTableWidgetItem(app.get('version', 'Unknown')))
            self.installed_table.setItem(row, 2, QTableWidgetItem(app.get('publisher', 'Unknown')))
            self.installed_table.setItem(row, 3, QTableWidgetItem(app.get('size', 'Unknown')))

        if hasattr(self, 'progress_bar'):
            self.progress_bar.setVisible(False)
        if hasattr(self, 'refresh_installed_btn'):
            self.refresh_installed_btn.setEnabled(True)
        if hasattr(self, 'status_label'):
            self.status_label.setText(f"Found {len(apps)} installed applications")

    def get_installed_applications(self):
        """Get list of installed applications from Windows registry."""
        apps = []
        processed_keys = set()  # Track processed keys to avoid duplicates

        # Registry paths for installed applications
        registry_paths = [
            r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
            r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"
        ]

        for reg_path in registry_paths:
            try:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, reg_path) as key:
                    i = 0
                    while True:  # No limit - scan all registry entries
                        try:
                            subkey = winreg.EnumKey(key, i)

                            # Skip if we've already processed this key
                            if subkey in processed_keys:
                                i += 1
                                continue

                            processed_keys.add(subkey)

                            with winreg.OpenKey(key, subkey) as app_key:
                                try:
                                    # Quick check - skip if no display name (system entries)
                                    try:
                                        name = winreg.QueryValueEx(app_key, "DisplayName")[0]
                                        if not name or not isinstance(name, str):
                                            i += 1
                                            continue
                                    except FileNotFoundError:
                                        i += 1
                                        continue

                                    # Get other app info with fallbacks
                                    version = ""
                                    publisher = ""
                                    size = 0

                                    try:
                                        version = str(winreg.QueryValueEx(app_key, "DisplayVersion")[0] or "")
                                    except (FileNotFoundError, TypeError):
                                        pass

                                    try:
                                        publisher = str(winreg.QueryValueEx(app_key, "Publisher")[0] or "")
                                    except (FileNotFoundError, TypeError):
                                        pass

                                    try:
                                        size_val = winreg.QueryValueEx(app_key, "EstimatedSize")[0]
                                        size = int(size_val) if size_val else 0
                                    except (FileNotFoundError, TypeError, ValueError):
                                        pass

                                    try:
                                        uninstall_string = winreg.QueryValueEx(app_key, "UninstallString")[0]
                                    except FileNotFoundError:
                                        uninstall_string = None

                                    # Filter out system updates and patches
                                    if (name and
                                        not name.startswith("KB") and
                                        "Hotfix" not in name and
                                        "Update" not in name and
                                        "Security" not in name and
                                        len(name.strip()) > 0):

                                        apps.append({
                                            'name': name.strip(),
                                            'version': version.strip() or "Unknown",
                                            'publisher': publisher.strip() or "Unknown",
                                            'size': f"{size // 1024} MB" if size else "Unknown",
                                            'uninstall_string': uninstall_string
                                        })

                                        # Update progress every 10 apps
                                        if len(apps) % 10 == 0:
                                            self.update_status_signal.emit(f"Loading installed applications... ({len(apps)} found)")

                                except (FileNotFoundError, OSError, TypeError):
                                    pass

                            i += 1

                        except OSError:
                            break  # No more subkeys

            except Exception as e:
                print(f"Error reading registry path {reg_path}: {e}")
                continue

        # Sort by name and limit results
        apps.sort(key=lambda x: x['name'].lower())
        return apps[:100]  # Further reduced limit for better performance

    def filter_installed_apps(self):
        """Filter the installed apps table based on search text."""
        search_text = self.installed_search.text().lower()

        for row in range(self.installed_table.rowCount()):
            show_row = False
            for col in range(self.installed_table.columnCount()):
                item = self.installed_table.item(row, col)
                if item and search_text in item.text().lower():
                    show_row = True
                    break

            self.installed_table.setRowHidden(row, not show_row)

    def on_installed_selection_changed(self):
        """Handle selection change in installed apps table."""
        selected_rows = set()
        for item in self.installed_table.selectedItems():
            selected_rows.add(item.row())

        self.uninstall_btn.setEnabled(len(selected_rows) == 1)

    def uninstall_selected_app(self):
        """Uninstall the selected application."""
        current_row = self.installed_table.currentRow()
        if current_row < 0:
            return

        app_name = self.installed_table.item(current_row, 0).text()

        # Confirm uninstallation
        reply = QMessageBox.question(
            self, "Confirm Uninstall",
            f"Are you sure you want to uninstall '{app_name}'?\n\nThis action cannot be undone.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.status_label.setText(f"Uninstalling {app_name}...")
            self.progress_bar.setVisible(True)
            self.uninstall_btn.setEnabled(False)

            # Start uninstall in background thread
            self.uninstall_thread = threading.Thread(target=self._perform_uninstall, args=(current_row,))
            self.uninstall_thread.daemon = True
            self.uninstall_thread.start()

    def _perform_uninstall(self, row):
        """Perform the uninstall operation."""
        success = False
        error_msg = ""
        
        try:
            # Get app data from stored list
            if not hasattr(self, 'installed_apps') or row >= len(self.installed_apps):
                raise Exception("App data not found")
            
            app = self.installed_apps[row]
            app_name = app.get('name', 'Unknown')
            uninstall_string = app.get('uninstall_string')
            
            if not uninstall_string:
                raise Exception(f"No uninstall information found for {app_name}")
            
            logger.info(f"Uninstalling {app_name} with: {uninstall_string}")
            
            # Check for admin privileges
            if not is_admin():
                self.show_error_signal.emit(
                    f"Administrator privileges required to uninstall '{app_name}'.\n\n"
                    f"Please restart Aether as administrator and try again."
                )
                return
            
            # Parse the uninstall string
            # Common formats:
            # - "C:\Path\uninstall.exe" /silent
            # - MsiExec.exe /X{GUID}
            # - rundll32.exe ...
            
            # Handle MsiExec specially (add silent flags)
            if 'msiexec' in uninstall_string.lower():
                # Add silent uninstall flags if not present
                if '/quiet' not in uninstall_string.lower() and '/qn' not in uninstall_string.lower():
                    uninstall_string += ' /qn /norestart'
            
            # Execute the uninstall command
            # Use shell=True since uninstall strings often contain special paths
            result = subprocess.run(
                uninstall_string,
                shell=True,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            # Check if uninstall succeeded
            if result.returncode == 0:
                success = True
                logger.info(f"Successfully uninstalled {app_name}")
            else:
                # Some uninstallers return non-zero even on success
                # Check common success codes
                if result.returncode in [3010]:  # Reboot required but success
                    success = True
                    error_msg = f"Uninstall completed but may require a reboot."
                else:
                    error_msg = f"Uninstaller returned code {result.returncode}"
                    if result.stderr:
                        error_msg += f": {result.stderr[:200]}"
            
        except subprocess.TimeoutExpired:
            error_msg = f"Uninstall operation timed out after 5 minutes"
            logger.error(f"Timeout uninstalling {app_name}")
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Error uninstalling {app_name}: {e}")
        
        finally:
            # Emit result signal on main thread
            if success:
                self.update_status_signal.emit(f"Successfully uninstalled {app_name}")
                # Refresh the app list after successful uninstall
                QTimer.singleShot(1000, self.refresh_installed_apps)
            else:
                self.show_error_signal.emit(f"Failed to uninstall '{app_name}': {error_msg}")
            
            self._finish_uninstall()

    def _finish_uninstall(self):
        """Finish the uninstall operation."""
        self.progress_bar.setVisible(False)
        self.uninstall_btn.setEnabled(True)
        self.status_label.setText("Uninstall completed")

    def refresh_running_apps(self):
        """Refresh the list of running applications."""
        try:
            import psutil

            self.running_list.clear()

            # Get all processes
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    # Filter to show only visible applications (not system processes)
                    if proc.info['name'] and not proc.info['name'].startswith(('System', 'svchost', 'csrss', 'smss')):
                        cpu = proc.info['cpu_percent'] or 0
                        memory = proc.info['memory_percent'] or 0

                        display_text = f"{proc.info['name']} (PID: {proc.info['pid']}) - CPU: {cpu:.1f}%, RAM: {memory:.1f}%"

                        item = QListWidgetItem(display_text)
                        item.setData(Qt.UserRole, proc.info['pid'])
                        self.running_list.addItem(item)

                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

        except Exception as e:
            self.running_list.addItem(f"Error loading processes: {e}")

    def show_process_details(self):
        """Show details of the selected process."""
        current_item = self.running_list.currentItem()
        if not current_item:
            self.process_details.clear()
            return

        try:
            pid = current_item.data(Qt.UserRole)
            import psutil

            proc = psutil.Process(pid)

            details = f"Process ID: {pid}\n"
            details += f"Name: {proc.name()}\n"
            details += f"Executable: {proc.exe()}\n"
            details += f"CPU Usage: {proc.cpu_percent():.1f}%\n"
            details += f"Memory Usage: {proc.memory_percent():.1f}%\n"
            details += f"Status: {proc.status()}\n"

            # Get memory info
            mem_info = proc.memory_info()
            details += f"RSS Memory: {mem_info.rss / 1024 / 1024:.1f} MB\n"
            details += f"VMS Memory: {mem_info.vms / 1024 / 1024:.1f} MB\n"

            self.process_details.setText(details)

        except Exception as e:
            self.process_details.setText(f"Error getting process details: {e}")

    def end_selected_task(self):
        """End the selected task."""
        current_item = self.running_list.currentItem()
        if not current_item:
            return

        try:
            pid = current_item.data(Qt.UserRole)
            import psutil

            proc = psutil.Process(pid)
            # Check if process still exists before terminating
            if proc.is_running():
                proc.terminate()
                # Wait up to 3 seconds for graceful termination
                try:
                    proc.wait(timeout=3)
                except psutil.TimeoutExpired:
                    # Force kill if still running
                    proc.kill()

            # Refresh the list after a short delay
            QTimer.singleShot(1000, self.refresh_running_apps)

        except psutil.NoSuchProcess:
            # Process already terminated
            QTimer.singleShot(1000, self.refresh_running_apps)
        except Exception as e:
            print(f"Error terminating process: {e}")

    def on_ms_app_selection_changed(self):
        """Handle selection change in Microsoft apps list."""
        self.remove_ms_app_btn.setEnabled(len(self.ms_apps_list.selectedItems()) > 0)

    def remove_microsoft_app(self):
        """Remove the selected Microsoft application using tweaks."""
        current_item = self.ms_apps_list.currentItem()
        if not current_item:
            return

        app_name = current_item.data(Qt.UserRole)

        # Confirm removal
        reply = QMessageBox.question(
            self, "Confirm Removal",
            f"Are you sure you want to remove '{app_name}'?\n\nThis will use system tweaks to remove the application. Some Microsoft apps cannot be easily reinstalled.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.status_label.setText(f"Removing {app_name}...")
            self.progress_bar.setVisible(True)
            self.remove_ms_app_btn.setEnabled(False)

            # Map app names to tweak IDs
            app_tweak_map = {
                "Microsoft Edge": "win11_removeapps",  # Uses the RemoveApps function
                "Microsoft OneDrive": "win11_removeapps",
                "Microsoft Teams": "win11_removeapps",
                "Microsoft Xbox Apps": "win11_removeapps",
                "Microsoft Store": "win11_removeapps",
                "Microsoft Photos": "win11_removeapps",
                "Microsoft Mail/Calendar": "win11_removeapps",
                "Microsoft Movies & TV": "win11_removeapps",
                "Microsoft Weather": "win11_removeapps",
                "Microsoft News": "win11_removeapps"
            }

            tweak_id = app_tweak_map.get(app_name)
            if tweak_id:
                # Import and run the tweak
                try:
                    from core.enhanced_tweak_engine import EnhancedTweakEngine

                    engine = EnhancedTweakEngine()
                    result = engine.execute_tweak(tweak_id, {"app_name": app_name})

                    self.ms_results_text.append(f"Removal result for {app_name}:\n{result}\n")

                except Exception as e:
                    self.ms_results_text.append(f"Error removing {app_name}: {e}\n")
            else:
                self.ms_results_text.append(f"No removal method available for {app_name}\n")

            self.progress_bar.setVisible(False)
            self.remove_ms_app_btn.setEnabled(True)
            self.status_label.setText("Removal operation completed")

    def _show_error(self, message):
        """Show an error message."""
        self.status_label.setText(message)
        self.progress_bar.setVisible(False)
        self.refresh_installed_btn.setEnabled(True)

    def load_winget_autocomplete(self):
        """Autocomplete removed - searches are performed on explicit user action.

        This stub remains for backward compatibility; no background loading or
        completer updates are performed. Use `search_winget_packages` to run
        a search when the user presses Enter or clicks the Search button.
        """
        return

    def search_winget_packages(self):
        """Search for packages in Winget repository."""
        query = self.install_search.text().strip()
        if not query:
            QMessageBox.warning(self, "Search Error", "Please enter a search term.")
            return

        self.status_label.setText(f"Searching for '{query}'...")
        self.progress_bar.setVisible(True)
        
        # Clear the appropriate widget based on UI type
        if hasattr(self, 'search_results_table'):
            self.search_results_table.setRowCount(0)
        elif hasattr(self, 'search_results_list'):
            self.search_results_list.clear()

        # Start search in background thread
        self.search_thread = threading.Thread(target=self._perform_winget_search, args=(query,))
        self.search_thread.daemon = True
        self.search_thread.start()

    def _perform_winget_search(self, query):
        """Perform Winget search in background thread."""
        try:
            # First check if the query matches a known display name
            if query in self.package_mapping:
                package_id = self.package_mapping[query]
                # Show the known package
                self.update_search_results_signal.emit([package_id], [query])
                return

            # Otherwise, perform actual Winget search
            cmd = ['winget', 'search', query, '--accept-source-agreements']
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', timeout=30)

            if result.returncode == 0:
                # Parse the output
                lines = result.stdout.strip().split('\n')
                package_map = {}  # package_id -> list of display names

                # Skip header lines
                for line in lines[2:]:  # Skip first 2 lines (header)
                    if line.strip() and not line.startswith('-') and 'winget' in line.lower():
                        parts = line.split()
                        if len(parts) >= 5:  # Need at least Name, Id, Version, Match, Source
                            # Find the package ID (contains dots)
                            package_id = None
                            name_end_index = -1

                            for i, part in enumerate(parts):
                                if '.' in part and len(part.split('.')) >= 2:
                                    package_id = part
                                    name_end_index = i
                                    break

                            if package_id and name_end_index > 0:
                                # Extract readable name (everything before package ID)
                                readable_name = ' '.join(parts[:name_end_index]).strip()
                                if readable_name:
                                    if package_id not in package_map:
                                        package_map[package_id] = []
                                    package_map[package_id].append(readable_name)

                # Select the best display name for each package
                packages = []
                display_names_found = []

                for package_id, names in package_map.items():
                    packages.append(package_id)
                    # Choose the best display name (prefer longer, more descriptive names)
                    best_name = max(names, key=lambda x: (len(x), x.lower()))
                    display_names_found.append(best_name)

                # Update UI on main thread
                self.update_search_results_signal.emit(packages[:20], display_names_found[:20])

            else:
                self.show_error_signal.emit(f"Winget search failed: {result.stderr}")

        except subprocess.TimeoutExpired:
            self.show_error_signal.emit("Search timed out")
        except Exception as e:
            self.show_error_signal.emit(f"Search error: {e}")

    def _update_search_results(self, packages, display_names=None):
        """Update search results table."""
        # Check if we're using the new table-based UI
        if hasattr(self, 'search_results_table'):
            self.search_results_table.setRowCount(0)

            for i, package in enumerate(packages):
                row = self.search_results_table.rowCount()
                self.search_results_table.insertRow(row)

                # Use display name if available, otherwise use package ID
                display_text = display_names[i] if display_names and i < len(display_names) else package

                self.search_results_table.setItem(row, 0, QTableWidgetItem(display_text))
                self.search_results_table.setItem(row, 1, QTableWidgetItem(package))
                self.search_results_table.setItem(row, 2, QTableWidgetItem("Latest"))

            self.progress_bar.setVisible(False)
            self.status_label.setText(f"Found {len(packages)} packages")
        
        # Fallback to old list-based UI if it exists
        elif hasattr(self, 'search_results_list'):
            self.search_results_list.clear()

            for i, package in enumerate(packages):
                # Use display name if available, otherwise use package ID
                display_text = display_names[i] if display_names and i < len(display_names) else package
                item = QListWidgetItem(display_text)
                item.setData(Qt.UserRole, package)  # Store package ID in user data
                self.search_results_list.addItem(item)

            if hasattr(self, 'progress_bar'):
                self.progress_bar.setVisible(False)
            if hasattr(self, 'status_label'):
                self.status_label.setText(f"Found {len(packages)} packages")
        """Show search error."""
        if hasattr(self, 'search_results_table'):
            self.search_results_table.setRowCount(0)
            # Add error message as a single row
            self.search_results_table.insertRow(0)
            error_item = QTableWidgetItem(f"Error: {message}")
            error_item.setForeground(Qt.GlobalColor.red)
            self.search_results_table.setItem(0, 0, error_item)
            self.search_results_table.setSpan(0, 0, 1, 3)  # Span across all columns
        elif hasattr(self, 'search_results_list'):
            self.search_results_list.clear()
            self.search_results_list.addItem(f"Error: {message}")
        
        self.progress_bar.setVisible(False)
        self.status_label.setText("Search failed")

    def install_popular_app(self, button):
        """Install a popular app."""
        winget_id = button.property("winget_id")
        app_name = button.property("app_name")

        reply = QMessageBox.question(
            self, "Confirm Installation",
            f"Are you sure you want to install '{app_name}'?\n\nThis will use Winget to download and install the application.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.install_app(winget_id, app_name)

    def install_from_search(self):
        """Install app selected from search results."""
        current_item = self.search_results_list.currentItem()
        if not current_item:
            return

        winget_id = current_item.data(Qt.UserRole)
        app_name = current_item.text()  # Use the display name

        reply = QMessageBox.question(
            self, "Confirm Installation",
            f"Are you sure you want to install '{app_name}'?\n\nThis will use Winget to download and install the application.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.install_app(winget_id, app_name)

    def install_app(self, winget_id, app_name):
        """Install an application using Winget."""
        if self.install_thread and self.install_thread.is_alive():
            return

        self.status_label.setText(f"Installing {app_name}...")
        self.progress_bar.setVisible(True)

        # Disable all install buttons
        for btn in self.popular_apps_buttons:
            btn.setEnabled(False)

        # Start installation in background thread
        self.install_thread = threading.Thread(target=self._perform_install, args=(winget_id, app_name))
        self.install_thread.daemon = True
        self.install_thread.start()

    def _perform_install(self, winget_id, app_name):
        """Perform the installation in background thread."""
        try:
            # Run winget install command
            cmd = ['winget', 'install', '--id', winget_id, '--accept-source-agreements', '--accept-package-agreements']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)  # 5 minute timeout

            # Log the result
            log_message = f"Installation of {app_name} ({winget_id}):\n"
            if result.returncode == 0:
                log_message += "✓ Successfully installed\n"
                log_message += result.stdout
            else:
                log_message += f"✗ Failed to install\nError: {result.stderr}\nOutput: {result.stdout}"

            # Update UI on main thread
            self.finish_install_signal.emit(log_message, result.returncode == 0)

        except subprocess.TimeoutExpired:
            self.finish_install_signal.emit(f"Installation of {app_name} timed out", False)
        except Exception as e:
            self.finish_install_signal.emit(f"Installation error for {app_name}: {e}", False)

    def _finish_install(self, log_message, success):
        """Finish the installation process."""
        self.install_log.append(log_message + "\n" + "="*50 + "\n")

        self.progress_bar.setVisible(False)

        # Re-enable all install buttons
        for btn in self.popular_apps_buttons:
            btn.setEnabled(True)

        if success:
            self.status_label.setText("Installation completed successfully")
        else:
            self.status_label.setText("Installation failed - check log for details")

    def setup_app_tweaks_tab(self):
        """Setup the app tweaks tab."""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Header
        header = QLabel("Application Tweaks")
        header.setFont(QFont(AetherTheme.FONT_FAMILY, AetherTheme.FONT_SIZE_SUBHEADING, QFont.Weight.Medium))
        header.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY}; margin-bottom: 10px;")
        layout.addWidget(header)

        # Description
        desc = QLabel("Optimize Windows applications and services")
        desc.setFont(QFont(AetherTheme.FONT_FAMILY, AetherTheme.FONT_SIZE_BODY))
        desc.setStyleSheet(f"color: {AetherTheme.TEXT_SECONDARY}; margin-bottom: 15px;")
        layout.addWidget(desc)

        # Tweaks tree
        self.app_tweaks_tree = QTreeWidget()
        self.app_tweaks_tree.setHeaderLabel("App Tweaks (Select to apply)")
        self.app_tweaks_tree.setAlternatingRowColors(False)
        self.app_tweaks_tree.setStyleSheet(AetherTheme.get_tree_style())
        self.app_tweaks_tree.itemChanged.connect(self.on_app_tweak_selection_changed)
        layout.addWidget(self.app_tweaks_tree)

        # Apply button
        self.apply_app_tweaks_btn = QPushButton("Apply Selected App Tweaks")
        self.apply_app_tweaks_btn.setStyleSheet(AetherTheme.get_button_style("primary"))
        self.apply_app_tweaks_btn.setMinimumHeight(44)
        self.apply_app_tweaks_btn.clicked.connect(self.apply_selected_app_tweaks)
        self.apply_app_tweaks_btn.setEnabled(False)
        layout.addWidget(self.apply_app_tweaks_btn)

        self.tab_widget.addTab(tab, "App Tweaks")

        # Load app tweaks
        self.load_app_tweaks()

    def load_app_tweaks(self):
        """Load app-related tweaks from the database."""
        try:
            from pathlib import Path
            database_path = Path("core/enhanced_tweak_database_v3_clean.json")
            all_tweaks = self.tweak_engine.load_tweaks_from_database(str(database_path))

            # Filter for app-related tweaks
            self.app_tweaks = []
            for tweak in all_tweaks:
                if tweak.get('category') == 'apps':
                    self.app_tweaks.append(tweak)

            self.populate_app_tweaks_tree()

        except Exception as e:
            print(f"Error loading app tweaks: {e}")

    def populate_app_tweaks_tree(self):
        """Populate the app tweaks tree."""
        self.app_tweaks_tree.clear()

        for tweak in self.app_tweaks:
            item = QTreeWidgetItem(self.app_tweaks_tree)
            item.setText(0, tweak.get('name', 'Unknown'))
            item.setCheckState(0, Qt.Unchecked)
            # Store tweak data in the item
            item.setData(0, Qt.UserRole, tweak)

    def on_app_tweak_selection_changed(self, item, column):
        """Handle app tweak selection changes."""
        checked_items = []
        root = self.app_tweaks_tree.invisibleRootItem()
        for i in range(root.childCount()):
            child = root.child(i)
            if child.checkState(0) == Qt.Checked:
                checked_items.append(child)

        self.apply_app_tweaks_btn.setEnabled(len(checked_items) > 0)

    def apply_selected_app_tweaks(self):
        """Apply the selected app tweaks."""
        selected_tweaks = []
        root = self.app_tweaks_tree.invisibleRootItem()
        
        for i in range(root.childCount()):
            child = root.child(i)
            if child.checkState(0) == Qt.Checked:
                tweak_data = child.data(0, Qt.UserRole)
                if tweak_data:
                    selected_tweaks.append(tweak_data)

        if not selected_tweaks:
            return

        # Disable button during execution
        self.apply_app_tweaks_btn.setEnabled(False)
        self.apply_app_tweaks_btn.setText("Applying...")

        # Create and start execution worker
        self.app_tweak_execution_worker = AppTweakExecutionWorker(selected_tweaks, self.tweak_engine)
        self.app_tweak_execution_worker.progress_updated.connect(self.update_app_tweak_progress)
        self.app_tweak_execution_worker.tweak_completed.connect(self.on_app_tweak_completed)
        self.app_tweak_execution_worker.execution_finished.connect(self.on_app_tweaks_execution_finished)
        self.app_tweak_execution_worker.start()

    def update_app_tweak_progress(self, message, percentage):
        """Update app tweak execution progress."""
        self.status_label.setText(f"App tweak: {message}")

    def on_app_tweak_completed(self, tweak_name, status, result):
        """Handle completion of individual app tweak."""
        status_color = "#00ff00" if status == "SUCCESS" else "#ff0000"
        self.status_label.setText(f"App tweak '{tweak_name}': <span style='color:{status_color}'>{status}</span>")
        if result and result.strip():
            print(f"App tweak result: {result}")

    def on_app_tweaks_execution_finished(self):
        """Handle completion of all app tweaks execution."""
        self.apply_app_tweaks_btn.setEnabled(True)
        self.apply_app_tweaks_btn.setText("Apply Selected App Tweaks")
        self.status_label.setText("App tweaks execution completed.")
        self.app_tweak_execution_worker = None

    def on_search_selection_changed(self):
        """Handle selection change in search results table."""
        selected_rows = set()
        for item in self.search_results_table.selectedItems():
            selected_rows.add(item.row())

        self.install_selected_btn.setEnabled(len(selected_rows) == 1)

    def install_selected_package(self):
        """Install the selected package from search results."""
        current_row = self.search_results_table.currentRow()
        if current_row < 0:
            return

        app_name = self.search_results_table.item(current_row, 0).text()
        package_id = self.search_results_table.item(current_row, 1).text()

        # Confirm installation
        reply = QMessageBox.question(
            self, "Confirm Installation",
            f"Are you sure you want to install '{app_name}'?\n\nPackage ID: {package_id}\n\nThis will use WinGet to download and install the application.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.status_label.setText(f"Installing {app_name}...")
            self.progress_bar.setVisible(True)
            self.install_selected_btn.setEnabled(False)

            # Start installation in background thread
            install_thread = threading.Thread(target=self._perform_install, args=(package_id, app_name))
            install_thread.daemon = True
            install_thread.start()

    def _perform_install(self, package_id, app_name):
        """Perform WinGet installation in background thread."""
        try:
            self.install_log_signal.emit(f"Installing {app_name} ({package_id})...\n")

            cmd = ['winget', 'install', '--id', package_id, '--accept-source-agreements', '--accept-package-agreements']
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8')

            # Read output in real-time
            while True:
                output = process.stdout.readline()
                if output == '' and process.poll() is not None:
                    break
                if output:
                    self.install_log_signal.emit(output)

            returncode = process.poll()

            if returncode == 0:
                self.install_log_signal.emit(f"\n✓ Successfully installed {app_name}\n")
                self.update_status_signal.emit(f"Successfully installed {app_name}")
            else:
                stderr = process.stderr.read()
                self.install_log_signal.emit(f"\n✗ Failed to install {app_name}\n{stderr}\n")
                self.show_error_signal.emit(f"Failed to install {app_name}")

        except Exception as e:
            self.install_log_signal.emit(f"\n✗ Error installing {app_name}: {e}\n")
            self.show_error_signal.emit(f"Error installing {app_name}: {e}")
        finally:
            self.progress_bar_signal.emit(False)
            self.button_state_signal.emit("install_selected_btn", True)

    def upgrade_all_packages(self):
        """Upgrade all installed packages using WinGet."""
        reply = QMessageBox.question(
            self, "Confirm Update",
            "Are you sure you want to update all installed applications?\n\nThis may take several minutes depending on the number of updates available.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.status_label.setText("Updating all applications...")
            self.progress_bar.setVisible(True)
            self.upgrade_all_btn.setEnabled(False)

            # Start upgrade in background thread
            upgrade_thread = threading.Thread(target=self._perform_upgrade_all)
            upgrade_thread.daemon = True
            upgrade_thread.start()

    def _perform_upgrade_all(self):
        """Perform WinGet upgrade all in background thread."""
        try:
            self.install_log_signal.emit("Checking for application updates...\n")

            cmd = ['winget', 'upgrade', '--all', '--accept-source-agreements', '--accept-package-agreements']
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8')

            # Read output in real-time
            while True:
                output = process.stdout.readline()
                if output == '' and process.poll() is not None:
                    break
                if output:
                    self.install_log_signal.emit(output)

            returncode = process.poll()

            if returncode == 0:
                self.install_log_signal.emit("\n✓ Successfully updated all applications\n")
                self.update_status_signal.emit("Successfully updated all applications")
            else:
                stderr = process.stderr.read()
                self.install_log_signal.emit(f"\n✗ Failed to update applications\n{stderr}\n")
                self.show_error_signal.emit("Failed to update applications")

        except Exception as e:
            self.install_log_signal.emit(f"\n✗ Error updating applications: {e}\n")
            self.show_error_signal.emit(f"Error updating applications: {e}")
        finally:
            self.progress_bar_signal.emit(False)
            self.button_state_signal.emit("upgrade_all_btn", True)

    # ========== XBOX CONTROLLER SUPPORT ==========
    # Using ControllerNavigationMixin for universal navigation
    # All controller methods (navigate_up/down/left/right, controller_confirm/cancel) 
    # are inherited from the mixin and work automatically with ALL UI elements


class AppTweakExecutionWorker(QThread):
    """Worker thread for executing app tweaks."""

    progress_updated = Signal(str, int)
    tweak_completed = Signal(str, str, str)
    execution_finished = Signal()

    def __init__(self, tweaks_to_execute, engine):
        super().__init__()
        self.tweaks_to_execute = tweaks_to_execute
        self.engine = engine

    def run(self):
        """Execute the app tweaks."""
        total_tweaks = len(self.tweaks_to_execute)

        for i, tweak_data in enumerate(self.tweaks_to_execute):
            tweak_name = tweak_data.get('name', 'Unknown')

            self.progress_updated.emit(f"Executing: {tweak_name}", int((i / total_tweaks) * 100))

            try:
                result = self.engine.execute_tweak(tweak_data)

                if result.status == TweakStatus.SUCCESS:
                    status = "SUCCESS"
                    result_text = result.output.strip() if result.output else "Completed successfully"
                elif result.status == TweakStatus.FAILED:
                    status = "FAILED"
                    result_text = result.error.strip() if result.error else "Unknown error"
                else:
                    status = "SKIPPED"
                    result_text = "Skipped"

                self.tweak_completed.emit(tweak_name, status, result_text)

            except Exception as e:
                self.tweak_completed.emit(tweak_name, "ERROR", str(e))

        self.progress_updated.emit("All app tweaks completed", 100)
        self.execution_finished.emit()