"""
Cleanup Content Page for Aether
Modern redesign with AetherTheme styling
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QProgressBar, QTextEdit, QCheckBox, QScrollArea,
    QListWidget, QListWidgetItem, QFrame, QGridLayout,
    QButtonGroup, QSizePolicy, QGraphicsDropShadowEffect, QMessageBox
)
from PySide6.QtCore import Qt, QThread, Signal, QTimer
from PySide6.QtGui import QFont, QColor
from .aether_theme import AetherTheme
from .controller_navigation import ControllerNavigationMixin
from core.cleanup_engine import CleanupEngine
from core.tweak_executor import is_admin
import logging

logger = logging.getLogger("aether.cleanup_content")


class CleanupWorker(QThread):
    """Background worker for cleanup operations."""
    progress_updated = Signal(int, str)
    cleanup_finished = Signal(dict)

    def __init__(self):
        super().__init__()
        self.cleanup_types = []

    def set_cleanup_types(self, types):
        """Set which types of cleanup to perform."""
        self.cleanup_types = types

    def run(self):
        """Run the cleanup process."""
        try:
            from core.cleanup_engine import CleanupEngine
            engine = CleanupEngine()

            total_cleaned = 0
            total_failed = 0
            results = {}

            # Simulate progress for different cleanup types
            for i, cleanup_type in enumerate(self.cleanup_types):
                self.progress_updated.emit(
                    int((i / len(self.cleanup_types)) * 100),
                    f"Cleaning {cleanup_type}..."
                )

                # Run specific cleanup based on type
                if cleanup_type == "temp_files":
                    result = engine.cleanup_temp_files()
                elif cleanup_type == "system_cache":
                    result = engine.cleanup_cache()
                elif cleanup_type == "log_files":
                    result = engine.cleanup_logs()
                elif cleanup_type == "recycle_bin":
                    result = engine.empty_recycle_bin()
                elif cleanup_type == "browser_cache":
                    result = engine.cleanup_browser_cache()
                elif cleanup_type == "browser_cookies":
                    result = engine.cleanup_browser_cookies()
                elif cleanup_type == "browser_history":
                    result = engine.cleanup_browser_history()
                elif cleanup_type == "recent_docs":
                    result = engine.cleanup_recent_docs()
                elif cleanup_type == "run_history":
                    result = engine.cleanup_run_history()
                elif cleanup_type == "dns_cache":
                    result = engine.flush_dns_cache()
                elif cleanup_type == "thumbnail_cache":
                    result = engine.cleanup_thumbnail_cache()
                elif cleanup_type == "memory_dumps":
                    result = engine.cleanup_memory_dumps()
                else:
                    # Not yet implemented
                    result = {'cleaned': 0, 'failed': 0}

                results[cleanup_type] = result
                # Handle both old int format and new dict format
                if isinstance(result, dict):
                    total_cleaned += result.get('cleaned', 0)
                    total_failed += result.get('failed', 0)
                else:
                    total_cleaned += result

            self.progress_updated.emit(100, "Cleanup completed!")
            # Emit both total cleaned and total failed
            self.cleanup_finished.emit({'total_cleaned': total_cleaned, 'total_failed': total_failed, 'details': results})

        except Exception as e:
            self.progress_updated.emit(0, f"Error: {str(e)}")


class CleanupCard(QFrame):
    """Individual cleanup option card widget with Aether styling."""
    toggled = Signal(str, bool)
    
    def __init__(self, data):
        super().__init__()
        self.data = data
        self.init_ui()
        
    def init_ui(self):
        """Initialize the card UI."""
        self.setFixedHeight(130)
        self.setStyleSheet(f"""
            CleanupCard {{
                background-color: {AetherTheme.SURFACE_DEFAULT};
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
                border-radius: {AetherTheme.RADIUS_LG}px;
                margin: 4px;
            }}
            CleanupCard:hover {{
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
        
        # Header with checkbox and title
        header = QHBoxLayout()
        header.setSpacing(12)
        
        self.checkbox = QCheckBox()
        self.checkbox.setChecked(self.data.get('enabled', True))
        self.checkbox.toggled.connect(lambda checked: self.toggled.emit(self.data['id'], checked))
        self.checkbox.setStyleSheet(f"""
            QCheckBox::indicator {{
                width: 20px; height: 20px;
                border-radius: 4px;
            }}
            QCheckBox::indicator:unchecked {{
                background-color: {AetherTheme.BG_TERTIARY};
                border: 2px solid {AetherTheme.BORDER_DEFAULT};
            }}
            QCheckBox::indicator:unchecked:hover {{
                border-color: {AetherTheme.AETHER_BLUE};
            }}
            QCheckBox::indicator:checked {{
                background-color: {AetherTheme.AETHER_BLUE};
                border: 2px solid {AetherTheme.AETHER_BLUE};
            }}
        """)
        header.addWidget(self.checkbox)
        
        title = QLabel(f"{self.data['icon']} {self.data['name']}")
        title.setStyleSheet(f"""
            color: {AetherTheme.TEXT_PRIMARY}; 
            font-weight: {AetherTheme.WEIGHT_SEMIBOLD}; 
            font-size: {AetherTheme.FONT_SIZE_BODY}px;
        """)
        title.setWordWrap(True)
        header.addWidget(title, 1)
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
        
        # Risk badge
        risk_colors = {
            'safe': AetherTheme.ACCENT_TEAL, 
            'caution': AetherTheme.ACCENT_AMBER, 
            'advanced': AetherTheme.ACCENT_ROSE
        }
        risk_badge = QLabel(self.data['risk_level'].title())
        risk_badge.setStyleSheet(f"""
            background-color: {risk_colors[self.data['risk_level']]};
            color: {AetherTheme.BG_PRIMARY}; 
            padding: 3px 10px; 
            border-radius: 10px;
            font-size: {AetherTheme.FONT_SIZE_CAPTION}px; 
            font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
        """)
        risk_badge.setMaximumWidth(80)
        risk_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(risk_badge)
        
    def is_checked(self):
        return self.checkbox.isChecked()
        
    def set_checked(self, checked):
        self.checkbox.setChecked(checked)


class CleanupContent(QWidget, ControllerNavigationMixin):
    """Cleanup content page widget."""

    def __init__(self):
        super().__init__()
        self.init_controller_navigation()
        self.cleanup_worker = None
        self.cleanup_cards = {}
        self.current_category = "all"
        self.init_ui()
        self.load_cleanup_options()

    def init_ui(self):
        """Initialize the comprehensive card-based UI with Aether styling."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)

        # Title section
        title_section = QVBoxLayout()
        title_section.setSpacing(8)
        
        title = QLabel("System Cleanup")
        title.setFont(QFont(AetherTheme.FONT_FAMILY, AetherTheme.FONT_SIZE_TITLE, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY};")
        title_section.addWidget(title)

        # Subtitle with dynamic count
        self.subtitle = QLabel("Remove temporary files, caches, and free up disk space")
        self.subtitle.setStyleSheet(f"""
            color: {AetherTheme.TEXT_SECONDARY}; 
            font-size: {AetherTheme.FONT_SIZE_BODY}px;
        """)
        title_section.addWidget(self.subtitle)
        layout.addLayout(title_section)

        # Category filter buttons
        cat_layout = QHBoxLayout()
        cat_layout.setSpacing(8)
        
        self.category_buttons = QButtonGroup()
        categories = [("All", "all"), ("System", "system"), ("Browser", "browser"), 
                     ("Privacy", "privacy"), ("Performance", "performance"), ("Advanced", "advanced")]
        
        for i, (name, cat_id) in enumerate(categories):
            btn = QPushButton(name)
            btn.setCheckable(True)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {AetherTheme.BG_TERTIARY}; 
                    color: {AetherTheme.TEXT_SECONDARY}; 
                    border: 1px solid {AetherTheme.BORDER_DEFAULT};
                    padding: 10px 20px; 
                    border-radius: {AetherTheme.RADIUS_FULL}px; 
                    font-size: {AetherTheme.FONT_SIZE_SMALL}px; 
                    font-weight: {AetherTheme.WEIGHT_MEDIUM};
                    min-width: 80px;
                }}
                QPushButton:checked {{ 
                    background-color: {AetherTheme.AETHER_BLUE}; 
                    border-color: {AetherTheme.AETHER_BLUE};
                    color: {AetherTheme.BG_PRIMARY};
                }}
                QPushButton:hover {{ 
                    background-color: {AetherTheme.SURFACE_HOVER};
                    color: {AetherTheme.TEXT_PRIMARY};
                    border-color: {AetherTheme.BORDER_ACCENT}; 
                }}
                QPushButton:checked:hover {{ 
                    background-color: {AetherTheme.AETHER_BLUE_LIGHT};
                    color: {AetherTheme.BG_PRIMARY};
                }}
            """)
            if cat_id == "all":
                btn.setChecked(True)
            btn.clicked.connect(lambda checked, c=cat_id: self.set_category(c))
            self.category_buttons.addButton(btn)
            cat_layout.addWidget(btn)
        
        cat_layout.addStretch()
        layout.addLayout(cat_layout)

        # Control buttons
        controls = QHBoxLayout()
        controls.setSpacing(12)
        
        select_all = QPushButton("✓ Select All")
        select_all.setStyleSheet(f"""
            QPushButton {{ 
                background-color: transparent; 
                color: {AetherTheme.TEXT_SECONDARY}; 
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
                padding: 10px 16px; 
                border-radius: {AetherTheme.RADIUS_MD}px; 
                font-weight: {AetherTheme.WEIGHT_MEDIUM};
            }}
            QPushButton:hover {{ 
                background-color: {AetherTheme.SURFACE_HOVER};
                color: {AetherTheme.TEXT_PRIMARY};
                border-color: {AetherTheme.BORDER_ACCENT};
            }}
        """)
        select_all.clicked.connect(self.select_all)
        controls.addWidget(select_all)
        
        select_none = QPushButton("✕ Clear All")
        select_none.setStyleSheet(f"""
            QPushButton {{ 
                background-color: transparent; 
                color: {AetherTheme.TEXT_SECONDARY}; 
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
                padding: 10px 16px; 
                border-radius: {AetherTheme.RADIUS_MD}px; 
                font-weight: {AetherTheme.WEIGHT_MEDIUM};
            }}
            QPushButton:hover {{ 
                background-color: {AetherTheme.SURFACE_HOVER};
                color: {AetherTheme.TEXT_PRIMARY};
                border-color: {AetherTheme.BORDER_ACCENT};
            }}
        """)
        select_none.clicked.connect(self.select_none)
        controls.addWidget(select_none)
        
        controls.addStretch()
        
        self.start_btn = QPushButton("Start Cleanup")
        self.start_btn.setStyleSheet(AetherTheme.get_button_style("primary"))
        self.start_btn.setMinimumWidth(160)
        self.start_btn.setMinimumHeight(44)
        self.start_btn.clicked.connect(self.start_cleanup)
        controls.addWidget(self.start_btn)
        layout.addLayout(controls)

        # Progress section (hidden initially)
        self.progress_widget = QFrame()
        self.progress_widget.setStyleSheet(f"""
            QFrame {{
                background-color: {AetherTheme.SURFACE_DEFAULT};
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
                border-radius: {AetherTheme.RADIUS_LG}px;
                padding: 16px;
            }}
        """)
        prog_layout = QVBoxLayout(self.progress_widget)
        prog_layout.setContentsMargins(16, 16, 16, 16)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setStyleSheet(AetherTheme.get_progress_style())
        prog_layout.addWidget(self.progress_bar)
        
        self.progress_label = QLabel("Ready to clean...")
        self.progress_label.setStyleSheet(f"""
            color: {AetherTheme.TEXT_SECONDARY}; 
            font-size: {AetherTheme.FONT_SIZE_BODY}px; 
            margin-top: 8px;
        """)
        self.progress_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        prog_layout.addWidget(self.progress_label)
        
        self.progress_widget.hide()
        layout.addWidget(self.progress_widget)

        # Cards grid in scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(f"""
            QScrollArea {{ 
                border: none; 
                background: transparent; 
            }}
            QScrollBar:vertical {{
                background: {AetherTheme.BG_SECONDARY};
                width: 8px;
                border-radius: 4px;
                margin: 4px 2px;
            }}
            QScrollBar::handle:vertical {{
                background: {AetherTheme.BORDER_DEFAULT};
                border-radius: 4px;
                min-height: 30px;
            }}
            QScrollBar::handle:vertical:hover {{
                background: {AetherTheme.TEXT_TERTIARY};
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """)
        
        self.grid_widget = QWidget()
        self.grid_widget.setStyleSheet("background: transparent;")
        self.grid_layout = QGridLayout(self.grid_widget)
        self.grid_layout.setSpacing(16)
        self.grid_layout.setContentsMargins(0, 0, 0, 0)
        # Alias for compatibility with filter_cards() method
        self.cards_layout = self.grid_layout
        scroll.setWidget(self.grid_widget)
        layout.addWidget(scroll)

        # Results section (hidden initially)
        self.results_widget = QFrame()
        self.results_widget.setStyleSheet(f"""
            QFrame {{
                background-color: {AetherTheme.SURFACE_DEFAULT};
                border: 1px solid {AetherTheme.ACCENT_TEAL};
                border-radius: {AetherTheme.RADIUS_LG}px;
            }}
        """)
        res_layout = QVBoxLayout(self.results_widget)
        res_layout.setContentsMargins(20, 20, 20, 20)
        
        res_title = QLabel("✓ Cleanup Complete")
        res_title.setStyleSheet(f"""
            color: {AetherTheme.ACCENT_TEAL}; 
            font-weight: {AetherTheme.WEIGHT_SEMIBOLD}; 
            font-size: {AetherTheme.FONT_SIZE_SUBHEADING}px;
        """)
        res_layout.addWidget(res_title)
        
        self.results_text = QTextEdit()
        self.results_text.setReadOnly(True)
        self.results_text.setMaximumHeight(120)
        self.results_text.setStyleSheet(f"""
            QTextEdit {{
                background-color: transparent;
                border: none;
                color: {AetherTheme.TEXT_SECONDARY};
                padding: 8px 0;
                font-size: {AetherTheme.FONT_SIZE_BODY}px;
            }}
        """)
        res_layout.addWidget(self.results_text)
        
        self.results_widget.hide()
        layout.addWidget(self.results_widget)

    def showEvent(self, event):
        """Rebuild focusable widget list when page is shown"""
        super().showEvent(event)
        self.rebuild_focusable_list()

    def load_cleanup_options(self):
        """Load comprehensive cleanup options with card-based UI."""
        options = [
            {'id': 'temp_files', 'name': 'Temporary Files', 'description': 'Remove Windows temp files, app cache, and temporary folders', 'icon': '📁', 'category': 'system', 'risk_level': 'safe', 'enabled': True},
            {'id': 'system_cache', 'name': 'System Cache', 'description': 'Clear Windows system cache, icon cache, and thumbnail cache', 'icon': '💾', 'category': 'system', 'risk_level': 'safe', 'enabled': True},
            {'id': 'log_files', 'name': 'Log Files', 'description': 'Remove old system and application log files to free space', 'icon': '📋', 'category': 'system', 'risk_level': 'safe', 'enabled': True},
            {'id': 'recycle_bin', 'name': 'Recycle Bin', 'description': 'Empty recycle bin permanently to recover disk space', 'icon': '🗑️', 'category': 'system', 'risk_level': 'safe', 'enabled': True},
            {'id': 'browser_cache', 'name': 'Browser Cache', 'description': 'Clear cache files from Chrome, Edge, Firefox, and other browsers', 'icon': '🌐', 'category': 'browser', 'risk_level': 'safe', 'enabled': True},
            {'id': 'browser_cookies', 'name': 'Browser Cookies', 'description': 'Remove cookies and site data (may require re-login to sites)', 'icon': '🍪', 'category': 'browser', 'risk_level': 'caution', 'enabled': False},
            {'id': 'browser_history', 'name': 'Browser History', 'description': 'Clear browsing history and download history from all browsers', 'icon': '📚', 'category': 'browser', 'risk_level': 'caution', 'enabled': False},
            {'id': 'recent_docs', 'name': 'Recent Documents', 'description': 'Clear recent documents list and jump lists', 'icon': '📄', 'category': 'privacy', 'risk_level': 'safe', 'enabled': True},
            {'id': 'run_history', 'name': 'Run History', 'description': 'Clear Windows Run dialog and search history', 'icon': '▶️', 'category': 'privacy', 'risk_level': 'safe', 'enabled': True},
            {'id': 'dns_cache', 'name': 'DNS Cache', 'description': 'Flush DNS resolver cache to fix network issues', 'icon': '🌐', 'category': 'performance', 'risk_level': 'safe', 'enabled': True},
            {'id': 'thumbnail_cache', 'name': 'Thumbnail Cache', 'description': 'Clear thumbnail cache to free space and fix display issues', 'icon': '🖼️', 'category': 'performance', 'risk_level': 'safe', 'enabled': True},
            {'id': 'memory_dumps', 'name': 'Memory Dumps', 'description': 'Remove crash dump files and memory diagnostic files', 'icon': '💭', 'category': 'advanced', 'risk_level': 'advanced', 'enabled': False},
        ]
        
        self.cleanup_cards.clear()
        
        # Clear existing cards from grid
        for i in reversed(range(self.grid_layout.count())): 
            self.grid_layout.itemAt(i).widget().setParent(None)
        
        row = col = 0
        for option in options:
            card = CleanupCard(option)
            card.toggled.connect(self.update_subtitle)
            self.cleanup_cards[option['id']] = card
            self.grid_layout.addWidget(card, row, col)
            col += 1
            if col >= 3:  # 3 cards per row
                col = 0
                row += 1
                
        self.filter_cards()
        self.update_subtitle()
        
    def set_category(self, category):
        """Set the current category filter."""
        self.current_category = category
        self.filter_cards()
        
    def filter_cards(self):
        """Filter cards by category with proper grid rearrangement."""
        # Remove all cards from the layout
        for i in reversed(range(self.cards_layout.count())):
            child = self.cards_layout.itemAt(i).widget()
            if child:
                self.cards_layout.removeWidget(child)
                child.setParent(None)
        
        # Filter and re-add cards in proper grid arrangement
        filtered_cards = []
        for card_id, card in self.cleanup_cards.items():
            if self.current_category == "all" or card.data['category'] == self.current_category:
                filtered_cards.append(card)
        
        # Re-arrange cards in a proper grid (3 columns)
        row, col = 0, 0
        for card in filtered_cards:
            self.cards_layout.addWidget(card, row, col)
            col += 1
            if col >= 3:  # 3 cards per row
                col = 0
                row += 1
        
        self.update_subtitle()
        
    def update_subtitle(self):
        """Update subtitle with current selection count."""
        visible = sum(1 for card in self.cleanup_cards.values() if card.isVisible())
        selected = sum(1 for card in self.cleanup_cards.values() if card.isVisible() and card.is_checked())
        category_text = self.current_category.title() if self.current_category != "all" else "All"
        self.subtitle.setText(f"🧹 {category_text} cleanup options • {selected}/{visible} selected")
        
    def select_all(self):
        """Select all visible cards."""
        for card in self.cleanup_cards.values():
            if card.isVisible():
                card.set_checked(True)
        self.update_subtitle()
        
    def select_none(self):
        """Deselect all cards."""
        for card in self.cleanup_cards.values():
            card.set_checked(False)
        self.update_subtitle()

    def start_cleanup(self):
        """Start the comprehensive cleanup process."""
        # Get selected cleanup types from cards
        selected_types = [card.data['id'] for card in self.cleanup_cards.values() 
                         if card.isVisible() and card.is_checked()]

        if not selected_types:
            self.progress_label.setText("⚠️ Please select at least one cleanup option")
            self.progress_widget.show()
            QTimer.singleShot(3000, self.progress_widget.hide)
            return
        
        # Show confirmation dialog
        selected_count = len(selected_types)
        selected_names = [self.cleanup_cards[card_id].data['name'] for card_id in selected_types]
        
        reply = QMessageBox.question(
            self,
            "Confirm Cleanup",
            f"Delete {selected_count} selected items?\n\n"
            f"Selected: {', '.join(selected_names[:3])}{'...' if selected_count > 3 else ''}\n\n"
            f"⚠️ This action cannot be undone.\n\n"
            f"{'⚠️ Some operations may require administrator privileges.' if not is_admin() else ''}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply != QMessageBox.StandardButton.Yes:
            return

        # Show progress and disable start button
        self.progress_widget.show()
        self.results_widget.hide()
        self.start_btn.setEnabled(False)
        self.progress_bar.setValue(0)
        self.progress_label.setText("Initializing cleanup...")

        # Start cleanup worker
        self.cleanup_worker = CleanupWorker()
        self.cleanup_worker.set_cleanup_types(selected_types)
        self.cleanup_worker.progress_updated.connect(self.update_progress)
        self.cleanup_worker.cleanup_finished.connect(self.cleanup_done)
        self.cleanup_worker.start()

    def stop_cleanup(self):
        """Stop the cleanup process."""
        if self.cleanup_worker and self.cleanup_worker.isRunning():
            self.cleanup_worker.terminate()
            self.cleanup_worker.wait()

        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.status_label.setText("Cleanup stopped")

    def update_progress(self, value, message):
        """Update progress display."""
        self.progress_bar.setValue(value)
        self.progress_label.setText(message)

    def cleanup_done(self, results):
        """Handle cleanup completion."""
        self.start_btn.setEnabled(True)

        # Extract totals and details from new format
        total_cleaned = results.get('total_cleaned', 0)
        total_failed = results.get('total_failed', 0)
        details = results.get('details', {})
        
        result_text = "🎉 Cleanup Complete!\n\n"
        for cleanup_id, count in details.items():
            if cleanup_id in self.cleanup_cards:
                name = self.cleanup_cards[cleanup_id].data['name']
                icon = self.cleanup_cards[cleanup_id].data['icon']
                # Handle both old int format and new dict format
                if isinstance(count, dict):
                    cleaned = count.get('cleaned', 0)
                    failed = count.get('failed', 0)
                    result_text += f"{icon} {name}: {cleaned} cleaned"
                    if failed > 0:
                        result_text += f" ({failed} failed)"
                    result_text += "\n"
                else:
                    result_text += f"{icon} {name}: {count} items\n"
        
        result_text += f"\n✅ Total: {total_cleaned} items cleaned"
        if total_failed > 0:
            result_text += f"\n⚠️ Failed: {total_failed} items (locked or in use)"
        result_text += f"\n💾 Estimated space freed: {total_cleaned * 1.2:.1f} MB"
        
        self.results_text.setText(result_text)
        self.results_widget.show()
        
        # Hide progress after a delay
        QTimer.singleShot(2000, self.progress_widget.hide)

        self.results_text.setText(result_text)
        self.status_label.setText(f"Cleanup completed! {total_cleaned} items removed")