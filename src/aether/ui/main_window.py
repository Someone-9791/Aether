"""
Aether System Monitor - Main Window
Modern Analytics Dashboard UI with real-time hardware monitoring and optimization tools
"""

import os
import threading
from typing import Dict, Any

# Import PySide6 components
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFrame, QScrollArea, QProgressBar, QSizePolicy, QPushButton,
    QStackedWidget, QStatusBar, QMenuBar, QGridLayout
)
from PySide6.QtCore import (
    QThread, Signal, Qt, QTimer
)
from PySide6.QtGui import (
    QFont, QIcon, QPixmap
)

import functools

# Import theme manager
try:
    from core.theme_manager import theme_manager
except ImportError:
    # Fallback theme manager
    class ThemeManager:
        def get_main_window_style(self): return ""
        def set_theme(self, theme): pass
        def get_current_theme(self): return {'name': 'dark'}
        theme_changed = None
    theme_manager = ThemeManager()

# Import content pages
from .cleanup_content import CleanupContent
from .network_content import NetworkContent
from .apps_content import AppsContent
from .settings_content import SettingsContent
from .reports_content import ReportsContent
from .tweaks_content import ModernTweaksContent

# Import modern components
from .components import HardwareCard, SystemInfoCard, HealthScoreCard, RecommendationsCard, QuickActionsCard
from .hardware_cards import EnhancedCPUCard, EnhancedMemoryCard, EnhancedGPUCard, EnhancedStorageCard, EnhancedNetworkCard
from .dashboard import ModernDashboardPage
from .theme import ModernTheme
from .tray_icon import TrayIcon
from .status_bar import StatusBar
from .main_menu import MainMenu

class MetricsWorker(QThread):
    """Background worker for collecting hardware metrics without blocking UI."""
    metrics_updated = Signal(dict)

    def __init__(self, hardware_monitor):
        super().__init__()
        self.hardware_monitor = hardware_monitor
        self.running = True
        self.paused = False
        self.cached_metrics = {
            'storage': {'drives': []},
            'network': {'interfaces': []},
            'battery': {'no_battery': True},
            'system': {'uptime': '0:00:00'},
            'chipset': {'chipset_name': 'Loading...', 'temperature': None}
        }
        self.slow_update_thread = None
        self.start_background_updates()

    def start_background_updates(self):
        def update_slow_metrics():
            import threading
            import time
            counter = 0
            while self.running:
                counter += 1
                try:
                    if counter == 1 or counter % 5 == 0:
                        storage = self.hardware_monitor._get_storage_metrics_safe()
                        network = self.hardware_monitor._get_network_metrics_safe()
                        battery = self.hardware_monitor._get_battery_metrics_safe()
                        system = self.hardware_monitor._get_system_metrics_safe()
                        
                        # Storage metrics collected successfully
                        
                        self.cached_metrics.update({
                            'storage': storage,
                            'network': network,
                            'battery': battery,
                            'system': system
                        })
                    if counter == 1 or counter % 15 == 0:
                        chipset = self.hardware_monitor._get_chipset_metrics_safe()
                        self.cached_metrics['chipset'] = chipset
                except Exception as e:
                    pass
                time.sleep(1)

        self.slow_update_thread = threading.Thread(target=update_slow_metrics, daemon=True)
        self.slow_update_thread.start()

    def run(self):
        while self.running:
            if not self.paused:
                try:
                    gpu_data = self.hardware_monitor._get_gpu_fast_metrics_safe()
                    # Handle both list and dict formats for GPU data
                    if isinstance(gpu_data, list):
                        gpu_list = gpu_data
                    else:
                        gpu_list = gpu_data.get('gpus', [])
                    
                    fast_metrics = {
                        'cpu': self.hardware_monitor._get_cpu_fast_metrics_safe(),
                        'memory': self.hardware_monitor._get_memory_fast_metrics_safe(),
                        'gpu': gpu_list
                    }
                    metrics = self.cached_metrics.copy()
                    metrics.update(fast_metrics)
                    self.metrics_updated.emit(metrics)
                except Exception as e:
                    print(f"MetricsWorker error: {e}")
            self.msleep(1000)

    def pause(self):
        """Pause metrics collection."""
        self.paused = True

    def resume(self):
        """Resume metrics collection."""
        self.paused = False

    def stop(self):
        self.running = False
        if self.slow_update_thread and self.slow_update_thread.is_alive():
            self.slow_update_thread.join(timeout=2)
        if self.isRunning():
            if not self.wait(3000):
                self.terminate()
                self.wait(1000)


class MainWindow(QMainWindow):
    def __init__(self, hardware_monitor):
        super().__init__()
        self.hardware_monitor = hardware_monitor
        self.metrics_worker = None
        self.tray_icon = None
        self.current_page = 'dashboard'  # Track current page
        self.controller_manager = None  # Xbox controller manager
        self.controller_enabled = True  # Controller support enabled by default
        self.controller_mode = 'content'  # 'sidebar' or 'content' - what D-pad controls
        
        # Initialize card collections
        self.storage_cards = []
        self.gpu_cards = []

        # Initialize UI
        self.init_ui()
        self.init_metrics_worker()
        self.init_tray_icon()
        self.init_controller()  # Initialize controller support
        self.apply_theme()

        # Connect signals
        self.connect_signals()

    def init_ui(self):
        """Initialize the modern analytics dashboard UI."""
        self.setWindowTitle("Aether - Advanced System Monitor")
        self.setMinimumSize(1400, 900)
        self.resize(1600, 1000)

        # Set window icon
        try:
            icon_path = os.path.join(os.path.dirname(__file__), "..", "logo", "Aether_logo.png")
            if os.path.exists(icon_path):
                self.setWindowIcon(QIcon(icon_path))
        except Exception as e:
            print(f"Warning: Could not load window icon: {e}")

        # Create central widget with modern background
        central_widget = QWidget()
        central_widget.setStyleSheet(f"background-color: {ModernTheme.BG_PRIMARY};")  # Modern blue-gray
        self.setCentralWidget(central_widget)

        # Main layout - horizontal split
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Create sidebar navigation
        self.sidebar = self.create_sidebar()
        main_layout.addWidget(self.sidebar, 0)  # Fixed width

        # Create content area
        self.content_area = QStackedWidget()
        self.content_area.setStyleSheet(f"""
            QStackedWidget {{
                background-color: {ModernTheme.BG_PRIMARY};
                border-left: 1px solid {ModernTheme.BORDER_COLOR};
            }}
        """)
        main_layout.addWidget(self.content_area, 1)  # Take remaining space

        # Create menu bar (hidden but functional)
        self.main_menu = MainMenu(self)
        self.setMenuBar(self.main_menu)

        # Create pages
        self.pages = {}

        # Dashboard (main monitoring page) - NEW MODERN DESIGN
        self.pages['dashboard'] = ModernDashboardPage(self.hardware_monitor)
        self.content_area.addWidget(self.pages['dashboard'])

        # Other pages
        self.pages['cleanup'] = CleanupContent()
        self.content_area.addWidget(self.pages['cleanup'])

        self.pages['network'] = NetworkContent()
        self.content_area.addWidget(self.pages['network'])

        self.pages['apps'] = AppsContent()
        self.content_area.addWidget(self.pages['apps'])

        self.pages['tweaks'] = ModernTweaksContent()
        self.content_area.addWidget(self.pages['tweaks'])

        self.pages['reports'] = ReportsContent()
        self.content_area.addWidget(self.pages['reports'])

        self.pages['settings'] = SettingsContent()
        self.content_area.addWidget(self.pages['settings'])

        # Status bar
        self.status_bar = StatusBar(self)
        self.setStatusBar(self.status_bar)

        # Apply modern styling
        self.apply_main_window_style()
        
        # Apply modern theme globally
        self.setStyleSheet(ModernTheme.get_global_stylesheet())





    def create_sidebar(self):
        """Create the sidebar navigation."""
        sidebar = QWidget()
        sidebar.setFixedWidth(200)
        sidebar.setStyleSheet(f"""
            QWidget {{
                background-color: {ModernTheme.BG_SECONDARY};
                border-right: 1px solid {ModernTheme.BORDER_COLOR};
            }}
        """)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 20, 0, 20)
        layout.setSpacing(5)

        # Title
        from ui.dashboard import create_transparent_label
        title = create_transparent_label("Aether", f"color: {ModernTheme.ACCENT_BLUE}; margin-bottom: 10px;")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Logo
        try:
            logo_path = os.path.join(os.path.dirname(__file__), "..", "logo", "Aether_logo.png")
            if os.path.exists(logo_path):
                logo_label = create_transparent_label("", "margin-bottom: 20px;")
                pixmap = QPixmap(logo_path)
                scaled_pixmap = pixmap.scaled(120, 80, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                logo_label.setPixmap(scaled_pixmap)
                logo_label.setAlignment(Qt.AlignCenter)
                layout.addWidget(logo_label)
        except Exception:
            pass  # Logo not critical

        # Navigation buttons
        self.nav_buttons = {}

        nav_items = [
            ("Dashboard", "🏠", "dashboard"),
            ("Cleanup", "🧹", "cleanup"),
            ("Network", "🌐", "network"),
            ("Apps", "📱", "apps"),
            ("Tweaks", "⚙️", "tweaks"),
            ("Reports", "📊", "reports"),
            ("Settings", "🔧", "settings"),
        ]

        for name, icon, key in nav_items:
            button = QPushButton(f"{icon} {name}")
            button.setStyleSheet(f"""
                QPushButton {{
                    background-color: transparent;
                    color: {ModernTheme.TEXT_SECONDARY};
                    border: none;
                    border-radius: {ModernTheme.RADIUS_MD}px;
                    padding: 12px 16px;
                    text-align: left;
                    font-size: {ModernTheme.FONT_SIZE_SM}px;
                    font-family: '{ModernTheme.FONT_FAMILY}';
                    font-weight: 600;
                }}
                QPushButton:hover {{
                    background-color: {ModernTheme.BG_TERTIARY};
                    color: {ModernTheme.TEXT_PRIMARY};
                }}
                QPushButton:checked {{
                    background-color: {ModernTheme.ACCENT_BLUE};
                    color: {ModernTheme.TEXT_PRIMARY};
                }}
            """)
            button.setCheckable(True)
            button.clicked.connect(functools.partial(self._on_nav_button_clicked, key))
            layout.addWidget(button)
            self.nav_buttons[key] = button

        # Set dashboard as default
        self.nav_buttons['dashboard'].setChecked(True)

        layout.addStretch()
        return sidebar

    def _on_nav_button_clicked(self, key):
        self.switch_page(key)

    def switch_page(self, page_key):
        # Update button states
        for key, button in self.nav_buttons.items():
            button.setChecked(key == page_key)

        # Control metrics updates based on current page
        old_page = self.current_page
        self.current_page = page_key
        
        # Pause/resume metrics worker based on dashboard visibility
        if self.metrics_worker:
            if old_page == 'dashboard' and page_key != 'dashboard':
                # Leaving dashboard - pause metrics
                self.metrics_worker.pause()
            elif old_page != 'dashboard' and page_key == 'dashboard':
                # Entering dashboard - resume metrics
                self.metrics_worker.resume()

        # Switch content
        page_indices = {
            'dashboard': 0,
            'cleanup': 1,
            'network': 2,
            'apps': 3,
            'tweaks': 4,
            'reports': 5,
            'settings': 6,
        }

        if page_key in page_indices:
            self.content_area.setCurrentIndex(page_indices[page_key])

    def create_content_area(self):
        """Create the main content area with stacked pages."""
        # Removed - using tabs instead
        pass

    def create_dashboard_page(self):
        """Create the main dashboard with comprehensive hardware monitoring cards."""
        dashboard = QWidget()
        layout = QVBoxLayout(dashboard)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Scroll area for dashboard content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet(f"""
            QScrollArea {{
                background-color: {ModernTheme.BG_PRIMARY};
                border: none;
            }}
            QScrollBar:vertical {{
                background-color: {ModernTheme.BG_SECONDARY};
                width: 10px;
                border-radius: 5px;
            }}
            QScrollBar::handle:vertical {{
                background-color: {ModernTheme.BORDER_DEFAULT};
                border-radius: 5px;
                min-height: 20px;
            }}
            QScrollBar::handle:vertical:hover {{
                background-color: {ModernTheme.TEXT_TERTIARY};
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                border: none;
                background: none;
            }}
        """)

        dashboard_content = QWidget()
        dashboard_content.setStyleSheet(f"""
            QWidget {{
                background-color: {ModernTheme.BG_PRIMARY};
            }}
        """)
        self.dashboard_layout = QGridLayout(dashboard_content)
        self.dashboard_layout.setSpacing(16)
        self.dashboard_layout.setContentsMargins(24, 24, 24, 24)

        # Create enhanced hardware monitoring cards with charts
        self.hardware_cards = {}

        # CPU Card - spans 2 columns for prominence
        self.cpu_card = EnhancedCPUCard()
        self.dashboard_layout.addWidget(self.cpu_card, 0, 0, 1, 2)

        # Memory Card
        self.memory_card = EnhancedMemoryCard()
        self.dashboard_layout.addWidget(self.memory_card, 1, 0, 1, 1)

        # Network Card
        self.network_card = EnhancedNetworkCard()
        self.dashboard_layout.addWidget(self.network_card, 1, 1, 1, 1)

        # Storage Card
        self.storage_card = EnhancedStorageCard()
        self.dashboard_layout.addWidget(self.storage_card, 2, 0, 1, 1)

        # GPU Cards will be added dynamically
        self.gpu_cards = []

        # Chipset/Thermal Card
        self.chipset_card = HardwareCard("Chipset", "🔧", show_temperature=True, show_ram=False)
        self.dashboard_layout.addWidget(self.chipset_card, 2, 1, 1, 1)

        # Battery Card (if available)
        self.battery_card = HardwareCard("Battery", "🔋", show_temperature=False, show_ram=False)
        self.dashboard_layout.addWidget(self.battery_card, 3, 0, 1, 1)

        # System Information Card
        self.system_info_card = SystemInfoCard()
        self.dashboard_layout.addWidget(self.system_info_card, 3, 1, 1, 1)

        # Health Score Card
        self.health_card = HealthScoreCard()
        self.dashboard_layout.addWidget(self.health_card, 4, 0, 1, 1)

        # Recommendations Card
        self.recommendations_card = RecommendationsCard()
        self.dashboard_layout.addWidget(self.recommendations_card, 4, 1, 1, 1)

        # Quick Actions Card
        self.quick_actions_card = QuickActionsCard()
        self.dashboard_layout.addWidget(self.quick_actions_card, 5, 0, 1, 2)

        # FORCE modern styling on all cards after creation
        self._apply_modern_card_styling()

        scroll.setWidget(dashboard_content)
        layout.addWidget(scroll)

        return dashboard
    
    def _apply_modern_card_styling(self):
        """Force modern styling on all dashboard cards"""
        # Style for hardware cards (blue borders)
        hardware_card_style = f"""
            QWidget {{
                background-color: {ModernTheme.BG_TERTIARY};
                border: 3px solid {ModernTheme.ACCENT_BLUE};
                border-radius: {ModernTheme.RADIUS_LG}px;
            }}
        """
        
        # Apply to all hardware cards
        for card in [self.cpu_card, self.memory_card, self.network_card, 
                     self.chipset_card, self.battery_card]:
            if card:
                card.setStyleSheet(hardware_card_style)
        
        # Green border for system info
        if self.system_info_card:
            self.system_info_card.setStyleSheet(f"""
                QWidget {{
                    background-color: {ModernTheme.BG_TERTIARY};
                    border: 3px solid {ModernTheme.ACCENT_GREEN};
                    border-radius: {ModernTheme.RADIUS_LG}px;
                }}
            """)
        
        # Orange border for health card
        if self.health_card:
            self.health_card.setStyleSheet(f"""
                QWidget {{
                    background-color: {ModernTheme.BG_TERTIARY};
                    border: 3px solid {ModernTheme.ACCENT_ORANGE};
                    border-radius: {ModernTheme.RADIUS_LG}px;
                }}
            """)
        
        # Purple border for recommendations
        if self.recommendations_card:
            self.recommendations_card.setStyleSheet(f"""
                QWidget {{
                    background-color: {ModernTheme.BG_TERTIARY};
                    border: 3px solid {ModernTheme.ACCENT_PURPLE};
                    border-radius: {ModernTheme.RADIUS_LG}px;
                }}
            """)
        
        # Yellow border for quick actions
        if self.quick_actions_card:
            self.quick_actions_card.setStyleSheet(f"""
                QWidget {{
                    background-color: {ModernTheme.BG_TERTIARY};
                    border: 3px solid {ModernTheme.ACCENT_YELLOW};
                    border-radius: {ModernTheme.RADIUS_LG}px;
                }}
            """)















    def init_metrics_worker(self):
        """Initialize the background metrics worker."""
        self.metrics_worker = MetricsWorker(self.hardware_monitor)
        from PySide6.QtCore import Qt
        self.metrics_worker.metrics_updated.connect(self.update_metrics, Qt.QueuedConnection)
        self.metrics_worker.start()

    def init_tray_icon(self):
        """Initialize system tray icon."""
        try:
            self.tray_icon = TrayIcon(self)
        except Exception as e:
            print(f"Warning: Could not initialize tray icon: {e}")

    def init_controller(self):
        """Initialize Xbox controller support."""
        if not self.controller_enabled:
            return
        
        try:
            from core.controller_manager import ControllerManager
            
            self.controller_manager = ControllerManager()
            
            # Connect navigation signals (D-pad and left stick)
            self.controller_manager.navigate_up.connect(self._controller_navigate_up)
            self.controller_manager.navigate_down.connect(self._controller_navigate_down)
            self.controller_manager.navigate_left.connect(self._controller_navigate_left)
            self.controller_manager.navigate_right.connect(self._controller_navigate_right)
            
            # Connect action signals
            self.controller_manager.action_confirm.connect(self._controller_confirm)
            self.controller_manager.action_cancel.connect(self._controller_cancel)
            self.controller_manager.action_menu.connect(self._controller_menu)
            
            # Connect button press for shoulder buttons (LB/RB for tab switching)
            self.controller_manager.button_pressed.connect(self._controller_button_pressed)
            
            # Connect trigger signals (for scrolling)
            self.controller_manager.trigger_moved.connect(self._controller_trigger_scroll)
            
            # Start polling
            self.controller_manager.start_polling()
            
            # Show controller status in status bar
            QTimer.singleShot(2000, self._check_controller_status)
            
            print("[Controller] Xbox controller support initialized")
        except Exception as e:
            print(f"[Controller] Failed to initialize: {e}")
            self.controller_manager = None

    def _check_controller_status(self):
        """Check and display controller connection status."""
        if self.controller_manager and self.controller_manager.is_connected():
            controller_name = self.controller_manager.get_controller_name()
            mode_text = "CONTENT" if self.controller_mode == 'content' else "SIDEBAR"
            self.status_bar.showMessage(
                f"🎮 {controller_name} | Mode: {mode_text} | "
                f"D-Pad: Navigate | A: Confirm | B: Cancel | LB/RB: Switch Page | Back: Toggle Mode", 
                10000
            )
        elif self.controller_manager:
            self.status_bar.showMessage("🎮 No controller detected - plug in an Xbox controller", 3000)

    def _controller_button_pressed(self, button_idx):
        """Handle raw button presses for shoulder buttons"""
        from core.controller_manager import ControllerButton
        
        # LB (4) = Previous page
        if button_idx == ControllerButton.LB.value:
            page_order = ['dashboard', 'cleanup', 'network', 'apps', 'tweaks', 'reports', 'settings']
            try:
                current_idx = page_order.index(self.current_page)
                if current_idx > 0:
                    prev_page = page_order[current_idx - 1]
                    self.switch_page(prev_page)
                    if self.controller_manager:
                        self.controller_manager.vibrate(0.15, 0.0, 60)
            except (ValueError, AttributeError):
                pass
        
        # RB (5) = Next page  
        elif button_idx == ControllerButton.RB.value:
            page_order = ['dashboard', 'cleanup', 'network', 'apps', 'tweaks', 'reports', 'settings']
            try:
                current_idx = page_order.index(self.current_page)
                if current_idx < len(page_order) - 1:
                    next_page = page_order[current_idx + 1]
                    self.switch_page(next_page)
                    if self.controller_manager:
                        self.controller_manager.vibrate(0.0, 0.15, 60)
            except (ValueError, AttributeError):
                pass
        
        # Back button (6) = Toggle controller mode
        elif button_idx == ControllerButton.BACK.value:
            self.controller_mode = 'content' if self.controller_mode == 'sidebar' else 'sidebar'
            mode_name = "PAGE CONTENT" if self.controller_mode == 'content' else "SIDEBAR"
            self.status_bar.showMessage(f"🎮 Controller Mode: {mode_name}", 2000)
            if self.controller_manager:
                self.controller_manager.vibrate(0.2, 0.2, 150)

    def _controller_navigate_up(self):
        """Handle controller navigate up"""
        print(f"[Controller] Navigate UP - Mode: {self.controller_mode}")
        if self.controller_mode == 'sidebar':
            # Navigate to previous sidebar page
            page_order = ['dashboard', 'cleanup', 'network', 'apps', 'tweaks', 'reports', 'settings']
            try:
                current_idx = page_order.index(self.current_page)
                if current_idx > 0:
                    prev_page = page_order[current_idx - 1]
                    self.switch_page(prev_page)
                    if self.controller_manager:
                        self.controller_manager.vibrate(0.1, 0.0, 50)
            except (ValueError, AttributeError):
                pass
        else:
            # Delegate to current page content
            print(f"[Controller] Delegating to page: {self.current_page}")
            self._delegate_to_page('navigate_up')

    def _controller_navigate_down(self):
        """Handle controller navigate down"""
        print(f"[Controller] Navigate DOWN - Mode: {self.controller_mode}")
        if self.controller_mode == 'sidebar':
            # Navigate to next sidebar page
            page_order = ['dashboard', 'cleanup', 'network', 'apps', 'tweaks', 'reports', 'settings']
            try:
                current_idx = page_order.index(self.current_page)
                if current_idx < len(page_order) - 1:
                    next_page = page_order[current_idx + 1]
                    self.switch_page(next_page)
                    if self.controller_manager:
                        self.controller_manager.vibrate(0.1, 0.0, 50)
            except (ValueError, AttributeError):
                pass
        else:
            # Delegate to current page content
            print(f"[Controller] Delegating to page: {self.current_page}")
            self._delegate_to_page('navigate_down')

    def _controller_navigate_left(self):
        """Handle controller navigate left"""
        if self.controller_mode == 'content':
            # Delegate to current page (e.g., switch tabs within page)
            self._delegate_to_page('navigate_left')

    def _controller_navigate_right(self):
        """Handle controller navigate right"""
        if self.controller_mode == 'content':
            # Delegate to current page (e.g., switch tabs within page)
            self._delegate_to_page('navigate_right')

    def _controller_confirm(self):
        """Handle controller A button (confirm)"""
        # Delegate to current page for page-specific action
        self._delegate_to_page('controller_confirm')
        # Provide haptic feedback
        if self.controller_manager:
            self.controller_manager.vibrate(0.2, 0.2, 100)

    def _controller_cancel(self):
        """Handle controller B button (cancel)"""
        # Delegate to current page
        self._delegate_to_page('controller_cancel')

    def _delegate_to_page(self, method_name):
        """Delegate controller action to current page if it supports it"""
        current_widget = self.content_area.currentWidget()
        if current_widget and hasattr(current_widget, method_name):
            method = getattr(current_widget, method_name)
            if callable(method):
                try:
                    method()
                except Exception as e:
                    print(f"[Controller] Error calling {method_name} on page: {e}")

    def _controller_menu(self):
        """Handle controller Start button (menu)"""
        # Toggle menu or settings
        self.switch_page('settings')
        if self.controller_manager:
            self.controller_manager.vibrate(0.15, 0.15, 80)

    def _controller_trigger_scroll(self, left_trigger, right_trigger):
        """Handle controller triggers for scrolling"""
        # Use triggers to scroll current page
        if left_trigger > 0.3 or right_trigger > 0.3:
            # Get current page widget
            current_widget = self.content_area.currentWidget()
            if current_widget:
                # Find scroll area in current widget
                scroll_area = current_widget.findChild(QScrollArea)
                if scroll_area:
                    scrollbar = scroll_area.verticalScrollBar()
                    if scrollbar:
                        # Scroll up with left trigger, down with right trigger
                        delta = int((right_trigger - left_trigger) * 20)
                        scrollbar.setValue(scrollbar.value() + delta)

    def connect_signals(self):
        """Connect all necessary signals."""
        # Theme changes
        if hasattr(theme_manager, 'theme_changed') and theme_manager.theme_changed:
            theme_manager.theme_changed.connect(self.apply_theme)

    def update_metrics(self, metrics):
        """Update all hardware monitoring displays with new metrics."""
        try:
            memory_data = metrics.get('memory', {})
            memory_percent = memory_data.get('percent') or memory_data.get('used_percent') or memory_data.get('usage_percent')
            # Debug: Metrics are being received correctly
            
            # Update the new modern dashboard
            if hasattr(self.pages.get('dashboard'), 'update_metrics'):
                self.pages['dashboard'].update_metrics(metrics)
            
            # Update enhanced CPU card
            if hasattr(self, 'cpu_card') and hasattr(self.cpu_card, 'update_cpu_data'):
                cpu_data = metrics.get('cpu', {})
                self.cpu_card.update_cpu_data(cpu_data)

            # Update enhanced Memory card
            if hasattr(self, 'memory_card') and hasattr(self.memory_card, 'update_memory_data'):
                memory_data = metrics.get('memory', {})
                self.memory_card.update_memory_data(memory_data)

            # Update enhanced Network card
            if hasattr(self, 'network_card') and hasattr(self.network_card, 'update_network_data'):
                network_data = metrics.get('network', {})
                self.network_card.update_network_data(network_data)

            # Update enhanced Storage card
            if hasattr(self, 'storage_card') and hasattr(self.storage_card, 'update_storage_data'):
                storage_data = metrics.get('storage', {})
                self.storage_card.update_storage_data(storage_data)

            # Update chipset card (keeping old style for now)
            if hasattr(self, 'chipset_card') and hasattr(self.chipset_card, 'update_hardware_info'):
                chipset_data = metrics.get('chipset', {})
                chipset_name = chipset_data.get('chipset_name', 'Unknown')
                chipset_temp = chipset_data.get('temperature', None)

                # Calculate chipset usage based on temperature (30°C = 0%, 90°C = 100%)
                chipset_usage = 0
                if chipset_temp is not None:
                    # Map temperature to usage percentage: 30°C = 0%, 90°C = 100%
                    chipset_usage = max(0, min(100, ((chipset_temp - 30) / (90 - 30)) * 100))

                self.chipset_card.update_hardware_info(
                    usage_percent=chipset_usage,
                    hardware_name=chipset_name,
                    temperature=chipset_temp,
                    status="Active"
                )

            # Update battery card (keeping old style for now)
            if hasattr(self, 'battery_card') and hasattr(self.battery_card, 'update_hardware_info'):
                battery_data = metrics.get('battery', {})
                # Check if we have actual battery data (not just 'no_battery' flag)
                if 'percent' in battery_data and battery_data.get('percent') is not None:
                    battery_percent = battery_data.get('percent', 0)
                    battery_status = 'Charging' if battery_data.get('power_plugged', False) else 'Discharging'
                    self.battery_card.update_hardware_info(
                        usage_percent=battery_percent,
                        hardware_name=f"Battery ({battery_status})",
                        temperature=None,
                        status=battery_status
                    )
                else:
                    # No battery detected - show appropriate message
                    self.battery_card.update_hardware_info(
                        usage_percent=0,
                        hardware_name="No Battery Detected",
                        temperature=None,
                        status="N/A"
                    )

            # GPU cards are now handled by ModernDashboardPage.update_metrics()
            # No separate GPU card update needed

            # Update system info card
            if hasattr(self, 'system_info_card'):
                system_data = metrics.get('system', {})
                self.system_info_card.update_system_info(system_data)

            # Update system info card
            if hasattr(self, 'system_info_card') and self.system_info_card:
                system_data = metrics.get('system', {})
                self.system_info_card.update_system_info(system_data)

            # Update health score
            if hasattr(self, 'health_card') and self.health_card:
                self.health_card.update_health_score(metrics)

            # Update recommendations
            if hasattr(self, 'recommendations_card') and self.recommendations_card:
                self.recommendations_card.update_recommendations(metrics)

            # Update quick actions
            if hasattr(self, 'quick_actions_card') and self.quick_actions_card:
                self.quick_actions_card.update_quick_actions()

            # Update status bar
            if hasattr(self.status_bar, 'update_metrics'):
                self.status_bar.update_metrics(metrics)

        except Exception as e:
            print(f"Error updating metrics: {e}")

    def _update_storage_cards(self, drives):
        """Update storage cards dynamically in the grid layout."""
        # Skip if using modern dashboard (no dashboard_layout)
        if not hasattr(self, 'dashboard_layout'):
            return
            
        # Remove existing storage cards from the grid
        for card in self.storage_cards:
            if card is not None and card.parent() is not None:
                card.setParent(None)
                card.deleteLater()
        self.storage_cards.clear()

        # Add storage cards to the grid starting from row 4
        for i, drive in enumerate(drives[:4]):  # Limit to 4 drives to fit the grid
            drive_letter = drive.get('device', f'Drive {i+1}')
            usage_percent = drive.get('usage_percent', 0)
            used_bytes = drive.get('used_bytes', 0)
            total_bytes = drive.get('total_bytes', 0)

            # Create storage card
            card = HardwareCard(f"Storage {drive_letter}", "💾", show_temperature=False, show_ram=False)
            card.update_hardware_info(
                usage_percent=usage_percent,
                hardware_name=f"Drive {drive_letter}",
                temperature=None,
                status="Active"
            )

            # Add to grid layout (row 6+i, columns 0-1 spanning 2 columns for storage drives)
            row = 6 + (i // 2)  # Start from row 6, 2 drives per row
            col = (i % 2) * 2   # Column 0 or 2
            self.dashboard_layout.addWidget(card, row, col, 1, 2)

            self.storage_cards.append(card)

    def _update_gpu_cards(self, gpus):
        """Update GPU cards dynamically in the grid layout."""
        # Skip if using modern dashboard (no dashboard_layout)
        if not hasattr(self, 'dashboard_layout'):
            return
            
        # Remove existing GPU cards from the grid
        for card in self.gpu_cards:
            if card is not None and card.parent() is not None:
                card.setParent(None)
                card.deleteLater()
        self.gpu_cards.clear()

        # Add GPU cards to the grid starting from row 1, column 1
        for i, gpu in enumerate(gpus[:4]):  # Limit to 4 GPUs to fit the grid
            gpu_percent = gpu.get('usage_percent', 0)
            gpu_name = gpu.get('name', f'GPU {i+1}')
            gpu_temp = gpu.get('temperature_c', None)
            gpu_memory_used = gpu.get('memory_used_mb', 0) * 1024 * 1024  # Convert MB to bytes
            gpu_memory_total = gpu.get('memory_total_mb', 0) * 1024 * 1024  # Convert MB to bytes

            # Create GPU card
            card = HardwareCard(f"GPU {i+1}", "🎮", show_temperature=True, show_ram=True)
            card.update_hardware_info(
                usage_percent=gpu_percent,
                hardware_name=gpu_name,
                temperature=gpu_temp,
                ram_used=gpu_memory_used,
                ram_total=gpu_memory_total,
                status="Active"
            )

            # Add to grid layout (row 1, columns 1, 3, 5, etc. for multiple GPUs)
            row = 1
            col = 1 + (i * 2)  # Start from column 1, then 3, 5, etc.
            self.dashboard_layout.addWidget(card, row, col, 1, 1)

            self.gpu_cards.append(card)

    def _update_enhanced_gpu_cards(self, gpu_data):
        """Update enhanced GPU cards - handled by ModernDashboardPage."""
        # This method is no longer needed since ModernDashboardPage handles GPU card updates
        # in its update_metrics method. Keeping this stub to avoid breaking existing calls.
        pass

    def quick_clear_ram(self):
        """Quick RAM clearing action."""
        try:
            from core.memory_manager import memory_manager
            result = memory_manager.clear_ram_comprehensive()
            self.status_bar.showMessage(f"RAM cleared: {result.get('processes_cleared', 0)} processes optimized", 3000)
        except Exception as e:
            self.status_bar.showMessage(f"RAM clear failed: {e}", 3000)

    def quick_cleanup(self):
        """Quick cleanup action."""
        try:
            from core.cleanup_engine import CleanupEngine
            engine = CleanupEngine()
            result = engine.run_cleanup()
            self.status_bar.showMessage(f"Cleanup completed: {result} files removed", 3000)
        except Exception as e:
            self.status_bar.showMessage(f"Cleanup failed: {e}", 3000)

    def apply_theme(self):
        """Apply the current theme to the main window."""
        try:
            style = theme_manager.get_main_window_style()
            if style:
                self.setStyleSheet(style)
        except Exception as e:
            print(f"Warning: Could not apply theme: {e}")

    def apply_main_window_style(self):
        """Apply modern styling - now handled by ModernTheme.get_global_stylesheet()"""
        pass

    def closeEvent(self, event):
        """Handle application close event."""
        # Stop controller polling
        if self.controller_manager:
            try:
                self.controller_manager.stop_polling()
            except Exception as e:
                print(f"Warning: Error stopping controller: {e}")
        
        # Stop metrics worker
        if self.metrics_worker:
            self.metrics_worker.stop()

        # Hide tray icon if it exists
        if self.tray_icon:
            self.tray_icon.hide()

        # Cleanup hardware monitor
        try:
            if hasattr(self.hardware_monitor, 'cleanup'):
                self.hardware_monitor.cleanup()
        except Exception as e:
            print(f"Warning: Error cleaning up hardware monitor: {e}")

        event.accept()