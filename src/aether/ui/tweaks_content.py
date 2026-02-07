"""
Modern Tweaks Page - Replicates Sparkle's UI/UX
4-column grid layout with iOS-style toggles and modern cards
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QScrollArea, QGridLayout, QPushButton, QFrame, QProgressDialog, QMessageBox
)
from PySide6.QtCore import Qt, Signal, QThread
from PySide6.QtGui import QFont

from .theme import ModernTheme
from .ios_toggle import IOSToggle
from .search import ModernSearchBar
from .button import PillButton
from .controller_navigation import ControllerNavigationMixin
from core.enhanced_tweak_engine import EnhancedTweakEngine, TweakStatus


def create_transparent_label(text, style_sheet):
    """Create a label with proper transparent background"""
    label = QLabel(text)
    label.setStyleSheet(style_sheet)
    label.setAttribute(Qt.WA_TranslucentBackground, True)
    label.setAutoFillBackground(False)
    return label


class TweakCard(QFrame):
    """Individual tweak card with iOS toggle"""
    toggled = Signal(str, bool)  # tweak_id, enabled
    
    def __init__(self, tweak_data, parent=None):
        super().__init__(parent)
        self.tweak_data = tweak_data
        self.tweak_id = tweak_data.get('id', '')
        self.init_ui()
        
    def init_ui(self):
        """Initialize the tweak card UI"""
        self.setStyleSheet(f"""
            TweakCard {{
                background-color: {ModernTheme.BG_TERTIARY};
                border-radius: {ModernTheme.RADIUS_LG}px;
                border: 1px solid {ModernTheme.BORDER_COLOR};
            }}
            TweakCard:hover {{
                background-color: {ModernTheme.SURFACE_HOVER};
                border-color: {ModernTheme.ACCENT_BLUE};
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)
        
        # Header with toggle
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)
        
        # Tweak title
        title = create_transparent_label(self.tweak_data.get('name', 'Unknown Tweak'), f"color: {ModernTheme.TEXT_PRIMARY};")
        title.setFont(QFont(ModernTheme.FONT_FAMILY, ModernTheme.FONT_SIZE_MD, QFont.Weight.Bold))
        title.setWordWrap(True)
        header_layout.addWidget(title, 1)
        
        # iOS Toggle
        self.toggle = IOSToggle()
        self.toggle.setChecked(self.tweak_data.get('enabled', False))
        self.toggle.toggled.connect(self._on_toggle_changed)
        header_layout.addWidget(self.toggle)
        
        layout.addLayout(header_layout)
        
        # Description
        description = create_transparent_label(self.tweak_data.get('description', 'No description available'), f"color: {ModernTheme.TEXT_SECONDARY};")
        description.setFont(QFont(ModernTheme.FONT_FAMILY, ModernTheme.FONT_SIZE_SM))
        description.setWordWrap(True)
        description.setMaximumHeight(60)
        layout.addWidget(description)
        
        # Category badge
        category = self.tweak_data.get('category', 'General')
        category_badge = create_transparent_label(category, f"""
            background-color: {ModernTheme.BG_SECONDARY};
            color: {ModernTheme.TEXT_MUTED};
            padding: 4px 12px;
            border-radius: {ModernTheme.RADIUS_FULL}px;
        """)
        category_badge.setFont(QFont(ModernTheme.FONT_FAMILY, ModernTheme.FONT_SIZE_XS, QFont.Weight.Medium))
        category_badge.setAlignment(Qt.AlignLeft)
        layout.addWidget(category_badge)
        
    def _on_toggle_changed(self, checked):
        """Handle toggle state change"""
        self.toggled.emit(self.tweak_id, checked)


class ModernTweaksContent(QWidget, ControllerNavigationMixin):
    """Modern tweaks content page matching Sparkle's design"""
    
    def __init__(self):
        super().__init__()
        self.init_controller_navigation()
        self.tweak_engine = EnhancedTweakEngine()
        self.all_tweaks = []
        self.filtered_tweaks = []
        self.current_category = "all"
        self.init_ui()
        self.load_tweaks()
        
    def init_ui(self):
        """Initialize the modern UI"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(24)
        
        # Header section
        header_layout = QVBoxLayout()
        header_layout.setSpacing(8)
        
        # Title
        title_label = create_transparent_label("System Tweaks", f"color: {ModernTheme.TEXT_PRIMARY}; font-size: 24px; font-weight: 600;")
        title_label.setFont(QFont(ModernTheme.FONT_FAMILY, 28, QFont.Weight.Bold))
        header_layout.addWidget(title_label)
        
        # Subtitle with count
        self.subtitle = create_transparent_label("Professional Windows optimizations", f"color: {ModernTheme.TEXT_SECONDARY};")
        self.subtitle.setFont(QFont(ModernTheme.FONT_FAMILY, ModernTheme.FONT_SIZE_MD))
        header_layout.addWidget(self.subtitle)
        
        main_layout.addLayout(header_layout)
        
        # Search bar
        self.search_bar = ModernSearchBar("Search tweaks...")
        self.search_bar.textChanged.connect(self.filter_tweaks)
        main_layout.addWidget(self.search_bar)
        
        # Category filter buttons (pill buttons)
        category_layout = QHBoxLayout()
        category_layout.setSpacing(8)
        
        categories = [
            ("All", "all"),
            ("Performance", "performance"),
            ("Privacy", "privacy"),
            ("Gaming", "gaming"),
            ("Network", "network"),
            ("UI", "ui"),
            ("Services", "services"),
            ("Storage", "storage")
        ]
        
        self.category_buttons = {}
        for name, category_id in categories:
            btn = PillButton(name)
            btn.setCheckable(True)
            if category_id == "all":
                btn.setChecked(True)
            btn.clicked.connect(lambda checked, cid=category_id: self.set_category(cid))
            category_layout.addWidget(btn)
            self.category_buttons[category_id] = btn
            
        category_layout.addStretch()
        main_layout.addLayout(category_layout)
        
        # Action buttons (top right)
        action_layout = QHBoxLayout()
        action_layout.addStretch()
        
        apply_btn = QPushButton("Apply Selected")
        apply_btn.setStyleSheet(ModernTheme.get_button_style("primary"))
        apply_btn.clicked.connect(self.apply_selected_tweaks)
        action_layout.addWidget(apply_btn)
        
        reset_btn = QPushButton("Reset All")
        reset_btn.setStyleSheet(ModernTheme.get_button_style("secondary"))
        reset_btn.clicked.connect(self.reset_all_tweaks)
        action_layout.addWidget(reset_btn)
        
        main_layout.addLayout(action_layout)
        
        # Scrollable tweaks grid (4 columns like Sparkle)
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        scroll_area.setStyleSheet(f"""
            QScrollArea {{
                background-color: transparent;
                border: none;
            }}
            QScrollBar:vertical {{
                background-color: {ModernTheme.BG_SECONDARY};
                width: 10px;
                border-radius: 5px;
            }}
            QScrollBar::handle:vertical {{
                background-color: {ModernTheme.BORDER_COLOR};
                border-radius: 5px;
                min-height: 30px;
            }}
            QScrollBar::handle:vertical:hover {{
                background-color: {ModernTheme.TEXT_MUTED};
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """)
        
        # Grid container
        grid_widget = QWidget()
        self.grid_layout = QGridLayout(grid_widget)
        self.grid_layout.setContentsMargins(0, 0, 0, 0)
        self.grid_layout.setSpacing(16)
        self.grid_layout.setAlignment(Qt.AlignTop)
        
        scroll_area.setWidget(grid_widget)
        main_layout.addWidget(scroll_area)
        
    def load_tweaks(self):
        """Load tweaks from the database"""
        try:
            import os
            from pathlib import Path
            # Load tweaks from the database - find it relative to this file
            current_dir = Path(__file__).parent.parent  # Go up to src/aether
            database_path = current_dir / "core" / "enhanced_tweak_database_v3_clean.json"
            
            if not database_path.exists():
                print(f"Tweak database not found at: {database_path}")
                return
            
            tweaks_list = self.tweak_engine.load_tweaks_from_database(str(database_path))
            
            if not tweaks_list:
                print("No tweaks found in database")
                return
            
            # Convert to our format
            self.all_tweaks = []
            for tweak in tweaks_list:
                tweak_info = {
                    'id': tweak.get('id', ''),
                    'name': tweak.get('name', 'Unknown Tweak'),
                    'description': tweak.get('description', 'No description available'),
                    'category': tweak.get('category', 'general'),
                    'enabled': False,
                    'requires_reboot': tweak.get('requires_reboot', False),
                    'safe_mode': tweak.get('safe_mode', True)
                }
                self.all_tweaks.append(tweak_info)
            
            print(f"Loaded {len(self.all_tweaks)} tweaks from database")
            self.filtered_tweaks = self.all_tweaks.copy()
            self.update_subtitle()
            self.render_tweaks_grid()
            
        except Exception as e:
            print(f"Error loading tweaks: {e}")
            import traceback
            traceback.print_exc()
            import traceback
            traceback.print_exc()
            
    def update_subtitle(self):
        """Update subtitle with tweak count"""
        total = len(self.all_tweaks)
        filtered = len(self.filtered_tweaks)
        if filtered < total:
            self.subtitle.setText(f"Showing {filtered} of {total} tweaks")
        else:
            self.subtitle.setText(f"{total} professional Windows optimizations")
            
    def render_tweaks_grid(self):
        """Render tweaks in a 4-column grid"""
        # Clear existing cards
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
                
        # Add cards in 4-column grid
        row = 0
        col = 0
        for tweak_data in self.filtered_tweaks:
            card = TweakCard(tweak_data)
            card.toggled.connect(self.on_tweak_toggled)
            self.grid_layout.addWidget(card, row, col)
            
            col += 1
            if col >= 4:  # 4 columns like Sparkle
                col = 0
                row += 1
                
    def set_category(self, category_id):
        """Set active category filter"""
        self.current_category = category_id
        
        # Update button states
        for cid, btn in self.category_buttons.items():
            btn.setChecked(cid == category_id)
            
        self.filter_tweaks()
        
    def filter_tweaks(self):
        """Filter tweaks based on search and category"""
        search_text = self.search_bar.text().lower()
        
        self.filtered_tweaks = []
        for tweak in self.all_tweaks:
            # Category filter
            if self.current_category != "all" and tweak['category'] != self.current_category:
                continue
                
            # Search filter
            if search_text:
                if (search_text not in tweak['name'].lower() and 
                    search_text not in tweak['description'].lower() and
                    search_text not in tweak['category'].lower()):
                    continue
                    
            self.filtered_tweaks.append(tweak)
            
        self.update_subtitle()
        self.render_tweaks_grid()
        
    def on_tweak_toggled(self, tweak_id, enabled):
        """Handle tweak toggle"""
        # Update the tweak state
        for tweak in self.all_tweaks:
            if tweak['id'] == tweak_id:
                tweak['enabled'] = enabled
                break
                
    def apply_selected_tweaks(self):
        """Apply all selected tweaks"""
        selected_tweaks = [t for t in self.all_tweaks if t.get('enabled', False)]
        if not selected_tweaks:
            QMessageBox.information(self, "No Tweaks Selected", "Please select at least one tweak to apply.")
            return
            
        # Create progress dialog
        progress = QProgressDialog("Applying tweaks...", "Cancel", 0, len(selected_tweaks), self)
        progress.setWindowTitle("Applying System Tweaks")
        progress.setWindowModality(Qt.WindowModal)
        progress.setMinimumDuration(0)
        progress.setValue(0)
        
        # Create and start worker thread
        self.tweak_worker = TweakExecutionWorker(selected_tweaks, self.tweak_engine)
        self.tweak_worker.progress_updated.connect(lambda msg, val: (progress.setLabelText(msg), progress.setValue(val)))
        self.tweak_worker.execution_finished.connect(lambda: self._on_tweaks_finished(progress))
        self.tweak_worker.start()
        
    def _on_tweaks_finished(self, progress_dialog):
        """Handle completion of tweak execution"""
        progress_dialog.close()
        QMessageBox.information(self, "Tweaks Applied", "Selected tweaks have been applied successfully.")
        # Reset all toggles
        for tweak in self.all_tweaks:
            tweak['enabled'] = False
        self.render_tweaks_grid()
        
    def reset_all_tweaks(self):
        """Reset all tweaks to default state"""
        for tweak in self.all_tweaks:
            tweak['enabled'] = False
        self.render_tweaks_grid()

    def showEvent(self, event):
        """Rebuild focusable widget list when page is shown"""
        super().showEvent(event)
        self.rebuild_focusable_list()

    # ========== XBOX CONTROLLER SUPPORT ==========
    # Controller navigation handled by ControllerNavigationMixin
    # The mixin provides: navigate_up/down/left/right, controller_confirm/cancel
    # All buttons, toggles, and search fields are automatically navigable


class TweakExecutionWorker(QThread):
    """Worker thread for executing system tweaks asynchronously."""
    progress_updated = Signal(str, int)  # message, value
    execution_finished = Signal()
    
    def __init__(self, tweaks_to_execute, engine):
        super().__init__()
        self.tweaks_to_execute = tweaks_to_execute
        self.engine = engine
        
    def run(self):
        """Execute the tweaks."""
        total_tweaks = len(self.tweaks_to_execute)
        
        for i, tweak_data in enumerate(self.tweaks_to_execute):
            tweak_name = tweak_data.get('name', 'Unknown')
            self.progress_updated.emit(f"Applying: {tweak_name}...", i)
            
            try:
                # Execute the tweak
                result = self.engine.execute_tweak(tweak_data)
                
                if result.status == TweakStatus.SUCCESS:
                    self.progress_updated.emit(f"✓ {tweak_name}", i + 1)
                elif result.status == TweakStatus.FAILED:
                    self.progress_updated.emit(f"✗ {tweak_name} (failed)", i + 1)
                else:
                    self.progress_updated.emit(f"⊘ {tweak_name} (skipped)", i + 1)
                    
            except Exception as e:
                self.progress_updated.emit(f"✗ {tweak_name} (error: {str(e)})", i + 1)
        
        self.progress_updated.emit("All tweaks completed", total_tweaks)
        self.execution_finished.emit()
