"""
Cleanup Content Page for Aether
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QProgressBar, QTextEdit, QCheckBox, QScrollArea,
    QListWidget, QListWidgetItem, QFrame, QGridLayout,
    QButtonGroup, QSizePolicy
)
from PySide6.QtCore import Qt, QThread, Signal, QTimer
from PySide6.QtGui import QFont
from .theme import AetherStyle
from .controller_navigation import ControllerNavigationMixin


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
                elif cleanup_type == "cache":
                    result = engine.cleanup_cache()
                elif cleanup_type == "logs":
                    result = engine.cleanup_logs()
                elif cleanup_type == "recycle_bin":
                    result = engine.empty_recycle_bin()
                else:
                    result = 0

                results[cleanup_type] = result
                total_cleaned += result

            self.progress_updated.emit(100, "Cleanup completed!")
            self.cleanup_finished.emit(results)

        except Exception as e:
            self.progress_updated.emit(0, f"Error: {str(e)}")


class CleanupCard(QFrame):
    """Individual cleanup option card widget."""
    toggled = Signal(str, bool)
    
    def __init__(self, data):
        super().__init__()
        self.data = data
        self.init_ui()
        
    def init_ui(self):
        """Initialize the card UI."""
        self.setFixedHeight(120)
        self.setStyleSheet("""
            CleanupCard {
                background-color: #2b2b2b;
                border: 1px solid #3c3c3c;
                border-radius: 8px;
                margin: 4px;
            }
            CleanupCard:hover {
                background-color: #353535;
                border-color: #0078d4;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)
        
        # Header with checkbox and title
        header = QHBoxLayout()
        header.setSpacing(12)
        
        self.checkbox = QCheckBox()
        self.checkbox.setChecked(self.data.get('enabled', True))
        self.checkbox.toggled.connect(lambda checked: self.toggled.emit(self.data['id'], checked))
        self.checkbox.setStyleSheet("""
            QCheckBox::indicator {
                width: 18px; height: 18px;
            }
            QCheckBox::indicator:unchecked {
                background-color: #404040;
                border: 2px solid #606060;
                border-radius: 3px;
            }
            QCheckBox::indicator:checked {
                background-color: #0078d4;
                border: 2px solid #0078d4;
                border-radius: 3px;
            }
        """)
        header.addWidget(self.checkbox)
        
        title = QLabel(f"{self.data['icon']} {self.data['name']}")
        title.setStyleSheet("color: white; font-weight: bold; font-size: 14px;")
        title.setWordWrap(True)
        header.addWidget(title, 1)
        layout.addLayout(header)
        
        # Description
        desc = QLabel(self.data['description'])
        desc.setStyleSheet("color: #cccccc; font-size: 11px;")
        desc.setWordWrap(True)
        desc.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout.addWidget(desc)
        
        # Risk badge
        risk_colors = {'safe': '#00aa00', 'caution': '#ffaa00', 'advanced': '#ff4444'}
        risk_badge = QLabel(self.data['risk_level'].title())
        risk_badge.setStyleSheet(f"""
            background-color: {risk_colors[self.data['risk_level']]};
            color: white; padding: 2px 8px; border-radius: 8px;
            font-size: 9px; font-weight: bold;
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
        """Initialize the comprehensive card-based UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        # Title
        title = QLabel("🧹 System Cleanup")
        title.setFont(QFont("Segoe UI", 28, QFont.Weight.Bold))
        title.setStyleSheet("color: white; margin-bottom: 8px;")
        layout.addWidget(title)

        # Subtitle with dynamic count
        self.subtitle = QLabel("Comprehensive cleanup with card-based UI • 12 cleanup options")
        self.subtitle.setStyleSheet("color: #00ff00; font-size: 16px; font-weight: bold; margin-bottom: 16px;")
        layout.addWidget(self.subtitle)

        # Category filter buttons
        cat_layout = QHBoxLayout()
        cat_layout.setSpacing(12)
        
        self.category_buttons = QButtonGroup()
        categories = [("All", "all"), ("System", "system"), ("Browser", "browser"), 
                     ("Privacy", "privacy"), ("Performance", "performance"), ("Advanced", "advanced")]
        
        for i, (name, cat_id) in enumerate(categories):
            btn = QPushButton(name)
            btn.setCheckable(True)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #404040; color: white; border: 1px solid #606060;
                    padding: 10px 20px; border-radius: 20px; font-size: 13px; font-weight: bold;
                    min-width: 80px;
                }
                QPushButton:checked { 
                    background-color: #0078d4; border-color: #0078d4; 
                }
                QPushButton:hover { 
                    background-color: #4a4a4a; 
                }
                QPushButton:checked:hover { 
                    background-color: #106ebe; 
                }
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
        
        select_all = QPushButton("✅ Select All")
        select_all.setStyleSheet("""
            QPushButton { 
                background-color: #404040; color: white; border: 1px solid #606060;
                padding: 12px 20px; border-radius: 8px; font-weight: bold;
            }
            QPushButton:hover { background-color: #4a4a4a; }
        """)
        select_all.clicked.connect(self.select_all)
        controls.addWidget(select_all)
        
        select_none = QPushButton("❌ Select None")
        select_none.setStyleSheet("""
            QPushButton { 
                background-color: #404040; color: white; border: 1px solid #606060;
                padding: 12px 20px; border-radius: 8px; font-weight: bold;
            }
            QPushButton:hover { background-color: #4a4a4a; }
        """)
        select_none.clicked.connect(self.select_none)
        controls.addWidget(select_none)
        
        controls.addStretch()
        
        self.start_btn = QPushButton("🧹 Start Cleanup")
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #0078d4; color: white; border: none;
                padding: 15px 30px; border-radius: 10px; font-weight: bold; font-size: 16px;
            }
            QPushButton:hover { background-color: #106ebe; }
            QPushButton:disabled { background-color: #555555; color: #999999; }
        """)
        self.start_btn.clicked.connect(self.start_cleanup)
        controls.addWidget(self.start_btn)
        layout.addLayout(controls)

        # Progress section (hidden initially)
        self.progress_widget = QWidget()
        prog_layout = QVBoxLayout(self.progress_widget)
        prog_layout.setContentsMargins(0, 0, 0, 0)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #404040;
                border-radius: 8px;
                text-align: center;
                background-color: #2b2b2b;
                height: 25px;
            }
            QProgressBar::chunk {
                background-color: #0078d4;
                border-radius: 6px;
            }
        """)
        prog_layout.addWidget(self.progress_bar)
        
        self.progress_label = QLabel("Ready to clean...")
        self.progress_label.setStyleSheet("color: #cccccc; font-size: 14px; margin-top: 8px;")
        self.progress_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        prog_layout.addWidget(self.progress_label)
        
        self.progress_widget.hide()
        layout.addWidget(self.progress_widget)

        # Cards grid in scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("""
            QScrollArea { 
                border: none; 
                background: transparent; 
            }
            QScrollBar:vertical {
                background: #404040;
                width: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background: #606060;
                border-radius: 6px;
            }
        """)
        
        self.grid_widget = QWidget()
        self.grid_layout = QGridLayout(self.grid_widget)
        self.grid_layout.setSpacing(16)
        self.grid_layout.setContentsMargins(0, 0, 0, 0)
        # Alias for compatibility with filter_cards() method
        self.cards_layout = self.grid_layout
        scroll.setWidget(self.grid_widget)
        layout.addWidget(scroll)

        # Results section (hidden initially)
        self.results_widget = QWidget()
        res_layout = QVBoxLayout(self.results_widget)
        res_layout.setContentsMargins(0, 0, 0, 0)
        
        res_title = QLabel("🎉 Cleanup Results")
        res_title.setStyleSheet("color: white; font-weight: bold; font-size: 18px; margin-bottom: 8px;")
        res_layout.addWidget(res_title)
        
        self.results_text = QTextEdit()
        self.results_text.setReadOnly(True)
        self.results_text.setMaximumHeight(120)
        self.results_text.setStyleSheet("""
            QTextEdit {
                background-color: #2b2b2b;
                border: 1px solid #404040;
                border-radius: 8px;
                color: white;
                padding: 12px;
                font-size: 13px;
            }
        """)
        res_layout.addWidget(self.results_text)
        
        self.results_widget.hide()
        layout.addWidget(self.results_widget)

        # Cleanup options
        cleanup_group = AetherStyle.create_group_box("Cleanup Options")
        cleanup_layout = QVBoxLayout(cleanup_group)

        self.cleanup_list = QListWidget()
        self.cleanup_list.setAlternatingRowColors(True)
        self.cleanup_list.setStyleSheet(AetherStyle.get_list_widget_style())
        cleanup_layout.addWidget(self.cleanup_list)

        # Control buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.start_btn = AetherStyle.create_primary_button("Start Cleanup")
        self.start_btn.clicked.connect(self.start_cleanup)
        button_layout.addWidget(self.start_btn)

        self.stop_btn = AetherStyle.create_secondary_button("Stop")
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self.stop_cleanup)
        button_layout.addWidget(self.stop_btn)

        self.refresh_btn = AetherStyle.create_secondary_button("Refresh")
        self.refresh_btn.clicked.connect(self.load_cleanup_options)
        button_layout.addWidget(self.refresh_btn)

        button_layout.addStretch()

        cleanup_layout.addLayout(button_layout)

        layout.addWidget(cleanup_group)

        # Progress area
        progress_group = AetherStyle.create_group_box("Progress")
        progress_layout = QVBoxLayout(progress_group)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setStyleSheet(AetherStyle.get_progress_bar_style())
        progress_layout.addWidget(self.progress_bar)

        self.status_label = QLabel("Ready to start cleanup")
        self.status_label.setFont(AetherStyle.SUBTITLE_FONT)
        self.status_label.setStyleSheet(f"color: {AetherStyle.SECONDARY_TEXT};")
        progress_layout.addWidget(self.status_label)

        layout.addWidget(progress_group)

        # Results area
        results_group = AetherStyle.create_group_box("Results")
        results_layout = QVBoxLayout(results_group)

        self.results_text = QTextEdit()
        self.results_text.setReadOnly(True)
        self.results_text.setMaximumHeight(120)
        self.results_text.setFont(AetherStyle.CODE_FONT)
        self.results_text.setStyleSheet(AetherStyle.get_text_edit_style())
        results_layout.addWidget(self.results_text)

        layout.addWidget(results_group)

        layout.addStretch()

        # Load cleanup options
        self.load_cleanup_options()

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

        # Display results
        total_cleaned = sum(results.values())
        
        result_text = "🎉 Cleanup Complete!\n\n"
        for cleanup_id, count in results.items():
            if cleanup_id in self.cleanup_cards:
                name = self.cleanup_cards[cleanup_id].data['name']
                icon = self.cleanup_cards[cleanup_id].data['icon']
                result_text += f"{icon} {name}: {count} items\n"
        
        result_text += f"\n✅ Total: {total_cleaned} items cleaned!\n"
        result_text += f"💾 Estimated space freed: {total_cleaned * 1.2:.1f} MB"
        
        self.results_text.setText(result_text)
        self.results_widget.show()
        
        # Hide progress after a delay
        QTimer.singleShot(2000, self.progress_widget.hide)

        result_text += f"\nTotal: {total_cleaned} items cleaned"

        self.results_text.setText(result_text)
        self.status_label.setText(f"Cleanup completed! {total_cleaned} items removed")