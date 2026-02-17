"""
Aether System Monitor - Main Window
Modern, minimalist UI with real-time hardware monitoring and optimization tools

Design Philosophy:
- Dark mode with deep charcoal backgrounds
- Subtle glassmorphism effects
- Aether Blue (cyan) as primary accent
- Card-based dashboard layout
- Calm, precise, high-tech aesthetic
"""

import os
import logging
import threading
from typing import Dict, Any

logger = logging.getLogger("aether.main_window")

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

# Import content pages - NOW LAZY LOADED
# from .cleanup_content import CleanupContent
# from .network_content import NetworkContent
# from .apps_content import AppsContent
# from .settings_content import SettingsContent
# from .reports_content import ReportsContent
# from .tweaks_content import ModernTweaksContent
from .toast_notification import ToastNotification

# Import new Aether design system
from .aether_theme import AetherTheme
from .aether_sidebar import AetherSidebar, AetherSidebarExpanded
from .aether_dashboard import AetherDashboard

# Legacy imports for compatibility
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
        self.update_interval = 1000  # Default 1 second (in milliseconds)
        self.cached_metrics = {
            'storage': {'drives': []},
            'network': {'interfaces': []},
            'battery': {'no_battery': True},
            'system': {'uptime': '0:00:00'},
            'chipset': {'chipset_name': 'Loading...', 'temperature': None}
        }
        self.slow_update_thread = None
        self.start_background_updates()

    def set_update_interval(self, interval_seconds):
        """Set the update interval dynamically (in seconds)."""
        self.update_interval = int(interval_seconds * 1000)  # Convert to milliseconds
        print(f"MetricsWorker: Update interval set to {interval_seconds}s")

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
            self.msleep(self.update_interval)  # Use configurable interval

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
        self.init_tweak_updater()  # Initialize tweak update system
        self.apply_theme()

        # Connect signals
        self.connect_signals()

    def init_ui(self):
        """Initialize the modern Aether UI."""
        self.setWindowTitle("Aether")
        self.setMinimumSize(1200, 800)
        self.resize(1440, 900)

        # Set window icon
        try:
            icon_path = os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "images", "Aether_logo.png")
            if os.path.exists(icon_path):
                self.setWindowIcon(QIcon(icon_path))
        except Exception as e:
            print(f"Warning: Could not load window icon: {e}")

        # Create central widget with Aether dark background
        central_widget = QWidget()
        central_widget.setStyleSheet(f"background-color: {AetherTheme.BG_PRIMARY};")
        self.setCentralWidget(central_widget)

        # Main layout - horizontal split (sidebar + content)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Create new Aether sidebar (compact icon-based)
        self.aether_sidebar = AetherSidebarExpanded()
        self.aether_sidebar.page_changed.connect(self._on_sidebar_nav)
        main_layout.addWidget(self.aether_sidebar, 0)
        
        # Keep reference to old sidebar creation for compatibility
        self.sidebar = self.aether_sidebar
        self.nav_buttons = self.aether_sidebar.nav_buttons

        # Create content area
        self.content_area = QStackedWidget()
        self.content_area.setStyleSheet(f"""
            QStackedWidget {{
                background-color: {AetherTheme.BG_PRIMARY};
                border: none;
            }}
        """)
        main_layout.addWidget(self.content_area, 1)

        # Create menu bar (hidden but functional)
        self.main_menu = MainMenu(self)
        self.setMenuBar(self.main_menu)
        self.menuBar().setVisible(False)  # Hide menu bar for cleaner look

        # Create pages dictionary - LAZY LOADED
        self.pages = {}
        self._page_cache = {}  # Cache for lazy-loaded pages

        # Dashboard - ONLY page loaded at startup (critical for initial view)
        self.pages['dashboard'] = AetherDashboard(self.hardware_monitor)
        self.pages['dashboard'].navigate_to.connect(self._on_sidebar_nav)
        self.content_area.addWidget(self.pages['dashboard'])
        
        # Monitor page (alias to dashboard for now)
        self.pages['monitor'] = self.pages['dashboard']

        # Other pages loaded on demand (lazy)
        # Index mapping for stacked widget (including placeholders)
        self._page_indices = {
            'dashboard': 0,
            'monitor': 0,
            'tweaks': 1,
            'cleanup': 2,
            'apps': 3,
            'network': 4,
            'reports': 5,
            'settings': 6,
        }

        # Status bar with Aether styling
        self.status_bar = StatusBar(self)
        self.status_bar.setStyleSheet(f"""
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
        """)
        self.setStatusBar(self.status_bar)

        # Apply Aether theme globally
        self.setStyleSheet(AetherTheme.get_global_stylesheet())
        
        # Apply additional window styling
        self.apply_main_window_style()
    
    def _on_sidebar_nav(self, page_key: str):
        """Handle sidebar navigation."""
        self.switch_page(page_key)
    
    def _ensure_page_loaded(self, page_key: str):
        """Lazy-load a page if not already loaded."""
        # Dashboard and monitor are always loaded
        if page_key in ['dashboard', 'monitor']:
            return
        
        # Check if page is already loaded
        if page_key in self._page_cache:
            return
        
        # Lazy import and create page
        page_widget = None
        
        if page_key == 'tweaks':
            from .tweaks_content import ModernTweaksContent
            page_widget = ModernTweaksContent()
        elif page_key == 'cleanup':
            from .cleanup_content import CleanupContent
            page_widget = CleanupContent()
        elif page_key == 'apps':
            from .apps_content import AppsContent
            page_widget = AppsContent()
        elif page_key == 'network':
            from .network_content import NetworkContent
            page_widget = NetworkContent()
        elif page_key == 'reports':
            from .reports_content import ReportsContent
            page_widget = ReportsContent()
        elif page_key == 'settings':
            from .settings_content import SettingsContent
            page_widget = SettingsContent()
            page_widget.settings_saved.connect(self._on_settings_saved)
            # Connect updater if available
            if hasattr(self, '_tweak_updater') and self._tweak_updater and hasattr(page_widget, 'updates_panel'):
                page_widget.updates_panel._updater = self._tweak_updater
                page_widget.updates_panel.tweaks_need_reload.connect(self._on_tweaks_reloaded)
                page_widget.updates_panel.navigate_to_tweaks.connect(lambda: self.switch_page('tweaks'))
        
        if page_widget:
            self.pages[page_key] = page_widget
            self.content_area.addWidget(page_widget)
            self._page_cache[page_key] = True
            logger.info(f"[Performance] Lazy-loaded page: {page_key}")

    def switch_page(self, page_key):
        """Switch to a different page in the content area."""
        # Handle 'monitor' as alias for 'dashboard'
        if page_key == 'monitor':
            page_key = 'dashboard'
        
        # Ensure page is loaded before switching
        self._ensure_page_loaded(page_key)
        
        # Update sidebar state
        if hasattr(self, 'aether_sidebar'):
            self.aether_sidebar.set_active_page(page_key)

        # Control metrics updates based on current page
        old_page = self.current_page
        self.current_page = page_key
        
        # Pause/resume metrics worker based on dashboard visibility
        if self.metrics_worker:
            dashboard_pages = ['dashboard', 'monitor']
            was_on_dashboard = old_page in dashboard_pages
            going_to_dashboard = page_key in dashboard_pages
            
            if was_on_dashboard and not going_to_dashboard:
                self.metrics_worker.pause()
            elif not was_on_dashboard and going_to_dashboard:
                self.metrics_worker.resume()

        # Switch content
        if page_key in self._page_indices:
            target_index = self._page_indices[page_key]
            # Adjust index for lazy-loaded pages
            if page_key in self.pages:
                actual_widget = self.pages[page_key]
                actual_index = self.content_area.indexOf(actual_widget)
                if actual_index >= 0:
                    self.content_area.setCurrentIndex(actual_index)

    def init_metrics_worker(self):
        """Initialize the background metrics worker (starts paused for faster startup)."""
        self.metrics_worker = MetricsWorker(self.hardware_monitor)
        from PySide6.QtCore import Qt
        self.metrics_worker.metrics_updated.connect(self.update_metrics, Qt.QueuedConnection)
        self.metrics_worker.start()
        
        # Start paused to reduce startup load - will resume when dashboard is shown
        self.metrics_worker.pause()
        
        # Resume metrics after UI is fully rendered (500ms delay)
        QTimer.singleShot(500, self._resume_metrics_after_startup)
    
    def _resume_metrics_after_startup(self):
        """Resume metrics collection after startup completes."""
        if self.metrics_worker and self.current_page in ['dashboard', 'monitor']:
            self.metrics_worker.resume()
            logger.info("[Performance] Metrics worker resumed after startup")

    def init_tray_icon(self):
        """Initialize system tray icon."""
        try:
            self.tray_icon = TrayIcon(self)
        except Exception as e:
            print(f"Warning: Could not initialize tray icon: {e}")

    def init_controller(self):
        """Initialize Xbox controller support (lazy - only if controller detected)."""
        if not self.controller_enabled:
            return
        
        # Defer controller check to avoid pygame import overhead at startup
        QTimer.singleShot(2000, self._lazy_init_controller)
    
    def _lazy_init_controller(self):
        """Lazy initialization of controller - checks for presence first."""
        try:
            # Quick check: Is pygame available and are there any joysticks?
            import pygame
            pygame.init()
            pygame.joystick.init()
            
            if pygame.joystick.get_count() == 0:
                # No controllers detected - skip initialization
                pygame.joystick.quit()
                pygame.quit()
                logger.info("[Controller] No controllers detected - initialization skipped")
                return
            
            # Controller detected - full initialization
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
            
            logger.info("[Controller] Xbox controller support initialized")
        except Exception as e:
            logger.error(f"[Controller] Failed to initialize: {e}")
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
        logger.debug(f"[Controller] Navigate UP - Mode: {self.controller_mode}")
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
            logger.debug(f"[Controller] Delegating to page: {self.current_page}")
            self._delegate_to_page('navigate_up')

    def _controller_navigate_down(self):
        """Handle controller navigate down"""
        logger.debug(f"[Controller] Navigate DOWN - Mode: {self.controller_mode}")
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
            logger.debug(f"[Controller] Delegating to page: {self.current_page}")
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
                    logger.debug(f"[Controller] Error calling {method_name} on page: {e}")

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

        # Connect updater reload signal to tweaks page (when loaded)
        if hasattr(self, '_tweak_updater') and self._tweak_updater:
            self._tweak_updater.signals.tweaks_reloaded.connect(self._on_tweaks_reloaded)

        # Settings page signals will be connected when page is lazy-loaded

    # ══════════════════════════════════════════════════════════════
    # Tweak Updater System
    # ══════════════════════════════════════════════════════════════

    def init_tweak_updater(self):
        """Initialize the tweak update system and schedule a startup check."""
        self._tweak_updater = None
        self._startup_check_worker = None

        try:
            from core.tweak_updater import TweakUpdater
            self._tweak_updater = TweakUpdater()

            # Settings page will be linked when first loaded (lazy)
            # No need to connect here since settings page doesn't exist yet

            # Schedule a non-blocking background check 5 seconds after startup
            QTimer.singleShot(5000, self._run_startup_update_check)

        except Exception as exc:
            print(f"Warning: Could not initialize tweak updater: {exc}")

    def _run_startup_update_check(self):
        """Run a background update check on startup (non-blocking)."""
        if not self._tweak_updater:
            return

        from .updates_panel import UpdateCheckWorker

        self._startup_check_worker = UpdateCheckWorker(self._tweak_updater, self)
        self._startup_check_worker.finished.connect(self._on_startup_check_complete)
        self._startup_check_worker.start()

    def _on_startup_check_complete(self, summary):
        """Handle startup update check result — show toast if updates available."""
        if summary and summary.has_updates:
            self._show_update_toast(summary)

        # Clean up worker
        if self._startup_check_worker:
            self._startup_check_worker.deleteLater()
            self._startup_check_worker = None

    def _show_update_toast(self, summary):
        """Show a themed toast notification for available updates."""
        def go_to_updates():
            self.switch_page('settings')
            settings_page = self.pages.get('settings')
            if settings_page and hasattr(settings_page, 'tab_widget'):
                # Switch to the Updates tab
                for i in range(settings_page.tab_widget.count()):
                    if settings_page.tab_widget.tabText(i) == "Updates":
                        settings_page.tab_widget.setCurrentIndex(i)
                        break

        toast = ToastNotification(
            parent=self.content_area,
            message=summary.summary_text,
            action_text="View Updates",
            on_action=go_to_updates,
        )
        toast.show_toast()

    def _on_tweaks_reloaded(self):
        """Hot-reload the tweaks page after updates are applied."""
        tweaks_page = self.pages.get('tweaks')
        if tweaks_page and hasattr(tweaks_page, '_load_tweaks_and_detect'):
            tweaks_page._load_tweaks_and_detect()

    def update_metrics(self, metrics):
        """Update all hardware monitoring displays with new metrics."""
        try:
            # Update the active Aether dashboard
            if hasattr(self.pages.get('dashboard'), 'update_metrics'):
                self.pages['dashboard'].update_metrics(metrics)

            # Update status bar
            if hasattr(self.status_bar, 'update_metrics'):
                self.status_bar.update_metrics(metrics)

        except Exception as e:
            print(f"Error updating metrics: {e}")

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
            
            # Force UI refresh by recreating style for all widgets
            # This ensures all widgets pick up the new AetherTheme colors
            from PySide6.QtWidgets import QApplication
            app = QApplication.instance()
            if app:
                # Force all widgets to repaint with new colors
                app.setStyleSheet("")  # Clear
                app.setStyleSheet(style)  # Reapply
                
                # Update all child widgets
                for widget in self.findChildren(QWidget):
                    widget.style().unpolish(widget)
                    widget.style().polish(widget)
                    widget.update()
                
                # Update main window
                self.style().unpolish(self)
                self.style().polish(self)
                self.update()
                
        except Exception as e:
            print(f"Warning: Could not apply theme: {e}")

    def _on_settings_saved(self, settings):
        """Handle settings save event - update monitoring intervals."""
        try:
            # Update metrics worker interval (use CPU interval as main interval)
            cpu_interval = settings.get('cpu_interval', 1)
            if self.metrics_worker and cpu_interval > 0:
                self.metrics_worker.set_update_interval(cpu_interval)
                print(f"MainWindow: Updated monitoring interval to {cpu_interval}s")
        except Exception as e:
            print(f"Error updating monitoring intervals: {e}")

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
                logger.warning(f"Error stopping controller: {e}")
        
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