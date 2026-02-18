"""
Network Content Page for Aether
Modern design with AetherTheme styling
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QProgressBar, QTextEdit, QFrame, QScrollArea,
    QListWidget, QListWidgetItem, QGridLayout,
    QButtonGroup, QSizePolicy, QCheckBox, QTableWidget, 
    QTableWidgetItem, QHeaderView, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt, QTimer, QThread, Signal
from PySide6.QtGui import QFont, QColor
from .aether_theme import AetherTheme
from .controller_navigation import ControllerNavigationMixin
from core.enhanced_tweak_engine import EnhancedTweakEngine, TweakStatus
import subprocess
import platform
import time
import requests
import threading
import psutil


class NetworkCard(QFrame):
    """Individual network feature card widget with Aether styling."""
    action_triggered = Signal(str, dict)
    
    def __init__(self, data):
        super().__init__()
        self.data = data
        self.init_ui()
        
    def init_ui(self):
        """Initialize the card UI - passive, no hover effects."""
        self.setFixedHeight(140)
        # Cards are passive containers - calm and restrained
        self.setStyleSheet(f"""
            NetworkCard {{
                background-color: {AetherTheme.SURFACE_DEFAULT};
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
                border-radius: {AetherTheme.RADIUS_LG}px;
                margin: 4px;
            }}
        """)
        
        # Subtle material elevation shadow (no glow)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(8)
        shadow.setColor(QColor(0, 0, 0, 25))
        shadow.setOffset(0, 2)
        self.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)
        
        # Header with icon and title
        header = QHBoxLayout()
        header.setSpacing(12)
        
        title = QLabel(f"{self.data['icon']} {self.data['name']}")
        title.setStyleSheet(f"background: transparent; border: none; padding: 0px; color: {AetherTheme.TEXT_PRIMARY}; font-weight: {AetherTheme.WEIGHT_BOLD}; font-size: {AetherTheme.FONT_SIZE_LG}px; letter-spacing: -0.3px;")
        title.setWordWrap(True)
        header.addWidget(title, 1)
        
        # Status badge - muted, informational only
        if 'status' in self.data:
            status = QLabel(self.data['status'])
            # Muted colors that don't compete with primary actions
            status_colors = {
                'Active': 'rgba(77, 184, 168, 0.15)',  # Muted teal background
                'Inactive': 'rgba(107, 114, 128, 0.12)',  # Neutral grey
                'Monitoring': 'rgba(232, 160, 72, 0.15)'  # Muted amber
            }
            text_colors = {
                'Active': '#6fb8a8',
                'Inactive': AetherTheme.TEXT_TERTIARY,
                'Monitoring': '#d4a366'
            }
            bg_color = status_colors.get(self.data['status'], 'rgba(107, 114, 128, 0.12)')
            text_color = text_colors.get(self.data['status'], AetherTheme.TEXT_TERTIARY)
            status.setStyleSheet(f"""
                background-color: {bg_color};
                color: {text_color}; 
                border: none;
                padding: 3px 10px; 
                border-radius: {AetherTheme.RADIUS_FULL}px;
                font-size: 11px; 
                font-weight: {AetherTheme.WEIGHT_MEDIUM};
                letter-spacing: 0.3px;
            """)
            status.setMaximumWidth(90)
            status.setAlignment(Qt.AlignmentFlag.AlignCenter)
            header.addWidget(status)
        
        layout.addLayout(header)
        
        # Description - subdued, lighter weight
        desc = QLabel(self.data['description'])
        desc.setStyleSheet(f"""
            background: transparent;
            border: none;
            padding: 0px;
            color: {AetherTheme.TEXT_SECONDARY}; 
            font-size: {AetherTheme.FONT_SIZE_SMALL}px;
            font-weight: {AetherTheme.WEIGHT_NORMAL};
            line-height: 1.6;
        """)
        desc.setWordWrap(True)
        desc.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout.addWidget(desc)
        
        # Primary action - ONE per card, accent color reserved for this
        if 'action' in self.data:
            action_btn = QPushButton(self.data['action'])
            action_btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {AetherTheme.AETHER_BLUE}; 
                    color: {AetherTheme.TEXT_INVERSE}; 
                    border: none;
                    padding: 8px 16px; 
                    border-radius: {AetherTheme.RADIUS_MD}px; 
                    font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
                    font-size: {AetherTheme.FONT_SIZE_SMALL}px;
                }}
                QPushButton:hover {{ 
                    background-color: {AetherTheme.AETHER_BLUE_LIGHT};
                }}
                QPushButton:pressed {{ 
                    background-color: {AetherTheme.AETHER_BLUE_DARK};
                }}
            """)
            action_btn.clicked.connect(lambda: self.action_triggered.emit(self.data['id'], self.data))
            layout.addWidget(action_btn)


class NetworkContent(QWidget, ControllerNavigationMixin):
    """Network monitoring content page."""

    def __init__(self):
        super().__init__()
        self.init_controller_navigation()
        self.update_timer = None
        self.monitoring_active = False
        self.speed_test_thread = None
        self.network_cards = {}
        self.current_category = "all"
        
        # Initialize tweak engine for network tweaks
        self.tweak_engine = EnhancedTweakEngine()
        self.network_tweaks = []
        self.tweak_execution_worker = None

        self.init_ui()
        self.load_network_features()
        self.start_auto_refresh()

    def init_ui(self):
        """Initialize the modern card-based UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        # Title - dominant hierarchy
        title = QLabel("🌐 Network Monitor")
        title.setFont(QFont(AetherTheme.FONT_FAMILY, AetherTheme.FONT_SIZE_TITLE, QFont.Weight.Bold))
        title.setStyleSheet(f"background: transparent; border: none; padding: 0px; color: {AetherTheme.TEXT_PRIMARY}; margin-bottom: 4px; letter-spacing: -0.5px;")
        layout.addWidget(title)

        # Subtitle - subdued, lighter weight
        self.subtitle = QLabel("Real-time network monitoring and optimization • Card-based interface")
        self.subtitle.setStyleSheet(f"background: transparent; border: none; padding: 0px; color: {AetherTheme.TEXT_TERTIARY}; font-size: {AetherTheme.FONT_SIZE_BODY}px; font-weight: {AetherTheme.WEIGHT_NORMAL}; margin-bottom: 20px; line-height: 1.5;")
        layout.addWidget(self.subtitle)

        # Category filter buttons
        cat_layout = QHBoxLayout()
        cat_layout.setSpacing(12)
        
        self.category_buttons = QButtonGroup()
        categories = [("All", "all"), ("Monitoring", "monitoring"), ("Interfaces", "interfaces"), 
                     ("Security", "security"), ("Performance", "performance"), ("Tools", "tools")]
        
        for i, (name, cat_id) in enumerate(categories):
            btn = QPushButton(name)
            btn.setCheckable(True)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {AetherTheme.BG_TERTIARY}; 
                    color: {AetherTheme.TEXT_SECONDARY}; 
                    border: 1px solid {AetherTheme.BORDER_SUBTLE};
                    padding: 9px 18px; 
                    border-radius: {AetherTheme.RADIUS_FULL}px; 
                    font-size: {AetherTheme.FONT_SIZE_SMALL}px; 
                    font-weight: {AetherTheme.WEIGHT_MEDIUM};
                    min-width: 80px;
                }}
                QPushButton:checked {{ 
                    background-color: {AetherTheme.AETHER_BLUE}; 
                    color: {AetherTheme.TEXT_INVERSE};
                    border-color: {AetherTheme.AETHER_BLUE}; 
                }}
                QPushButton:hover {{ 
                    background-color: rgba(46, 50, 57, 1);
                }}
            """)
            btn.clicked.connect(lambda checked, cid=cat_id: self.filter_category(cid))
            self.category_buttons.addButton(btn, i)
            cat_layout.addWidget(btn)
            
            if cat_id == "all":
                btn.setChecked(True)
        
        cat_layout.addStretch()
        layout.addLayout(cat_layout)

        # Quick stats bar - read-only status indicators (no buttons, no hover)
        stats_frame = QFrame()
        stats_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {AetherTheme.BG_SECONDARY}; 
                border: 1px solid {AetherTheme.BORDER_SUBTLE}; 
                border-radius: {AetherTheme.RADIUS_LG}px; 
                padding: 16px;
            }}
        """)
        stats_layout = QHBoxLayout(stats_frame)
        
        self.stats_labels = {}
        stats_items = [
            ("interfaces", "Interfaces", "🔌"),
            ("active_connections", "Active Connections", "🔗"),
            ("data_sent", "Data Sent", "📤"),
            ("data_received", "Data Received", "📥")
        ]
        
        for key, label, icon in stats_items:
            stat_widget = QWidget()
            stat_widget.setStyleSheet("background: transparent; border: none;")
            stat_layout = QVBoxLayout(stat_widget)
            stat_layout.setContentsMargins(0, 0, 0, 0)
            stat_layout.setSpacing(4)
            
            icon_label = QLabel(f"{icon} {label}")
            icon_label.setStyleSheet(f"background: transparent; border: none; padding: 0px; color: {AetherTheme.TEXT_MUTED}; font-size: {AetherTheme.FONT_SIZE_CAPTION}px; font-weight: {AetherTheme.WEIGHT_MEDIUM}; text-transform: uppercase; letter-spacing: 0.5px;")
            
            value_label = QLabel("...")
            value_label.setStyleSheet(f"background: transparent; border: none; padding: 0px; color: {AetherTheme.TEXT_PRIMARY}; font-size: {AetherTheme.FONT_SIZE_XL}px; font-weight: {AetherTheme.WEIGHT_SEMIBOLD}; letter-spacing: -0.5px;")
            self.stats_labels[key] = value_label
            
            stat_layout.addWidget(icon_label)
            stat_layout.addWidget(value_label)
            stats_layout.addWidget(stat_widget)
        
        layout.addWidget(stats_frame)

        # Scrollable cards area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(f"""
            QScrollArea {{ 
                border: none; 
                background-color: transparent; 
            }}
            QScrollBar:vertical {{
                background-color: transparent; width: 10px; border-radius: 5px;
            }}
            QScrollBar::handle:vertical {{
                background-color: rgba(255, 255, 255, 0.08); border-radius: 5px; min-height: 30px;
            }}
            QScrollBar::handle:vertical:hover {{ 
                background-color: rgba(255, 255, 255, 0.12);
            }}
        """)
        
        self.cards_widget = QWidget()
        self.cards_layout = QGridLayout(self.cards_widget)
        self.cards_layout.setSpacing(16)
        self.cards_layout.setContentsMargins(0, 16, 0, 16)
        
        scroll.setWidget(self.cards_widget)
        layout.addWidget(scroll, 1)

    def showEvent(self, event):
        """Rebuild focusable widget list when page is shown"""
        super().showEvent(event)
        self.rebuild_focusable_list()

    def load_network_features(self):
        """Load network monitoring features as cards."""
        features = [
            {
                'id': 'interface_monitor',
                'name': 'Interface Monitor',
                'icon': '🔌',
                'description': 'Monitor all network interfaces, IP addresses, and connection status in real-time.',
                'category': 'interfaces',
                'status': 'Active',
                'action': 'View Details'
            },
            {
                'id': 'bandwidth_monitor',
                'name': 'Bandwidth Usage',
                'icon': '📊',
                'description': 'Track real-time data usage, upload/download speeds, and bandwidth consumption.',
                'category': 'monitoring',
                'status': 'Monitoring',
                'action': 'View Graph'
            },
            {
                'id': 'connection_analyzer',
                'name': 'Active Connections',
                'icon': '🔗',
                'description': 'View all active network connections, processes, and remote endpoints.',
                'category': 'monitoring',
                'status': 'Active',
                'action': 'Analyze'
            },
            {
                'id': 'speed_test',
                'name': 'Speed Test',
                'icon': '⚡',
                'description': 'Test your internet connection speed including ping, download, and upload rates.',
                'category': 'tools',
                'status': 'Inactive',
                'action': 'Run Test'
            },
            {
                'id': 'dns_manager',
                'name': 'DNS Configuration',
                'icon': '🏷️',
                'description': 'Manage DNS settings, flush cache, and optimize DNS resolution performance.',
                'category': 'performance',
                'status': 'Inactive',
                'action': 'Configure'
            },
            {
                'id': 'firewall_status',
                'name': 'Firewall Monitor',
                'icon': '🛡️',
                'description': 'Monitor Windows Firewall status, rules, and network security settings.',
                'category': 'security',
                'status': 'Active',
                'action': 'Check Status'
            },
            {
                'id': 'network_adapter',
                'name': 'Adapter Settings',
                'icon': '⚙️',
                'description': 'Configure network adapter properties, advanced settings, and power management.',
                'category': 'interfaces',
                'status': 'Inactive',
                'action': 'Configure'
            },
            {
                'id': 'wifi_analyzer',
                'name': 'WiFi Analyzer',
                'icon': '📡',
                'description': 'Scan and analyze nearby WiFi networks, signal strength, and channel usage.',
                'category': 'tools',
                'status': 'Inactive',
                'action': 'Scan Networks'
            },
            {
                'id': 'network_troubleshoot',
                'name': 'Network Diagnostics',
                'icon': '🔧',
                'description': 'Run comprehensive network diagnostics and automated troubleshooting tools.',
                'category': 'tools',
                'status': 'Inactive',
                'action': 'Run Diagnostics'
            },
            {
                'id': 'traffic_analyzer',
                'name': 'Traffic Analysis',
                'icon': '📈',
                'description': 'Deep packet inspection and network traffic analysis for security monitoring.',
                'category': 'security',
                'status': 'Inactive',
                'action': 'Start Analysis'
            },
            {
                'id': 'latency_monitor',
                'name': 'Latency Monitor',
                'icon': '⏱️',
                'description': 'Monitor network latency, ping times, and connection quality to key servers.',
                'category': 'performance',
                'status': 'Monitoring',
                'action': 'View Stats'
            },
            {
                'id': 'proxy_settings',
                'name': 'Proxy Configuration',
                'icon': '🔄',
                'description': 'Configure proxy settings, authentication, and routing for enhanced privacy.',
                'category': 'security',
                'status': 'Inactive',
                'action': 'Configure'
            }
        ]
        
        # Create cards
        row, col = 0, 0
        for feature in features:
            card = NetworkCard(feature)
            card.action_triggered.connect(self.handle_card_action)
            self.network_cards[feature['id']] = card
            
            self.cards_layout.addWidget(card, row, col)
            col += 1
            if col >= 3:  # 3 cards per row
                col = 0
                row += 1
        
        # Update subtitle with count
        self.subtitle.setText(f"Real-time network monitoring and optimization • {len(features)} network tools")
        
        # Update category button labels with counts
        self.update_category_counts()

    def update_category_counts(self):
        """Update category button labels with feature counts."""
        categories = {
            "all": ("All", len(self.network_cards)),
            "monitoring": ("Monitoring", sum(1 for card in self.network_cards.values() if card.data['category'] == 'monitoring')),
            "interfaces": ("Interfaces", sum(1 for card in self.network_cards.values() if card.data['category'] == 'interfaces')),
            "security": ("Security", sum(1 for card in self.network_cards.values() if card.data['category'] == 'security')),
            "performance": ("Performance", sum(1 for card in self.network_cards.values() if card.data['category'] == 'performance')),
            "tools": ("Tools", sum(1 for card in self.network_cards.values() if card.data['category'] == 'tools'))
        }
        
        for i, button in enumerate(self.category_buttons.buttons()):
            category_id = ["all", "monitoring", "interfaces", "security", "performance", "tools"][i]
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
        for card_id, card in self.network_cards.items():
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
            self.subtitle.setText(f"Real-time network monitoring and optimization • {len(self.network_cards)} network tools")
        else:
            self.subtitle.setText(f"Real-time network monitoring and optimization • {len(filtered_cards)} {category} tools")

    def handle_card_action(self, card_id, card_data):
        """Handle card action button clicks."""
        if card_id == 'interface_monitor':
            self.show_interface_details()
        elif card_id == 'bandwidth_monitor':
            self.show_bandwidth_graph()
        elif card_id == 'speed_test':
            self.run_speed_test()
        elif card_id == 'connection_analyzer':
            self.analyze_connections()
        elif card_id == 'dns_manager':
            self.configure_dns()
        elif card_id == 'firewall_status':
            self.check_firewall_status()
        elif card_id == 'wifi_analyzer':
            self.scan_wifi_networks()
        elif card_id == 'network_troubleshoot':
            self.run_network_diagnostics()
        else:
            # Default action - show info
            self.show_feature_info(card_data)

    def start_auto_refresh(self):
        """Start automatic data refresh."""
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.update_stats)
        self.refresh_timer.start(5000)  # Update every 5 seconds
        self.update_stats()  # Initial update

    def update_stats(self):
        """Update quick stats display."""
        try:
            # Interface count
            interfaces = psutil.net_if_addrs()
            self.stats_labels["interfaces"].setText(str(len(interfaces)))
            
            # Active connections (requires admin)
            try:
                from core.tweak_executor import is_admin
                if is_admin():
                    connections = len(psutil.net_connections())
                    self.stats_labels["active_connections"].setText(str(connections))
                else:
                    self.stats_labels["active_connections"].setText("N/A (Needs Admin)")
            except:
                self.stats_labels["active_connections"].setText("N/A")
            
            # Data usage
            try:
                net_io = psutil.net_io_counters()
                if net_io:
                    self.stats_labels["data_sent"].setText(f"{net_io.bytes_sent / 1024 / 1024:.1f} MB")
                    self.stats_labels["data_received"].setText(f"{net_io.bytes_recv / 1024 / 1024:.1f} MB")
                else:
                    self.stats_labels["data_sent"].setText("N/A")
                    self.stats_labels["data_received"].setText("N/A")
            except:
                self.stats_labels["data_sent"].setText("N/A")
                self.stats_labels["data_received"].setText("N/A")
                
        except Exception as e:
            print(f"Error updating network stats: {e}")
    
    def _format_bytes(self, bytes_val):
        """Format bytes to human-readable string."""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_val < 1024.0:
                return f"{bytes_val:.2f} {unit}"
            bytes_val /= 1024.0
        return f"{bytes_val:.2f} PB"

    def show_interface_details(self):
        """Show detailed interface information."""
        from PySide6.QtWidgets import QDialog, QTextEdit, QVBoxLayout
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Network Interface Details")
        dialog.resize(700, 500)
        
        layout = QVBoxLayout(dialog)
        text_edit = QTextEdit()
        text_edit.setReadOnly(True)
        text_edit.setStyleSheet(f"""
            QTextEdit {{
                background-color: {AetherTheme.BG_SECONDARY};
                color: {AetherTheme.TEXT_PRIMARY};
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
                border-radius: {AetherTheme.RADIUS_MD}px;
                padding: 12px;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 11px;
            }}
        """)
        
        try:
            interfaces = psutil.net_if_addrs()
            stats = psutil.net_if_stats()
            io_counters = psutil.net_io_counters(pernic=True)
            
            details = []
            for iface_name, addrs in interfaces.items():
                details.append(f"━━━ {iface_name} ━━━")
                
                # IP addresses
                for addr in addrs:
                    if addr.family == 2:  # IPv4
                        details.append(f"  IPv4: {addr.address}")
                        if addr.netmask:
                            details.append(f"  Netmask: {addr.netmask}")
                    elif addr.family == 23:  # IPv6
                        details.append(f"  IPv6: {addr.address}")
                    elif addr.family == -1 or addr.family == 17:  # MAC
                        details.append(f"  MAC Address: {addr.address}")
                
                # Status and speed
                if iface_name in stats:
                    stat = stats[iface_name]
                    status = "Up" if stat.isup else "Down"
                    speed = f"{stat.speed} Mbps" if stat.speed > 0 else "Unknown"
                    details.append(f"  Status: {status}")
                    details.append(f"  Speed: {speed}")
                    details.append(f"  MTU: {stat.mtu}")
                
                # Traffic statistics
                if iface_name in io_counters:
                    io = io_counters[iface_name]
                    details.append(f"  Bytes Sent: {self._format_bytes(io.bytes_sent)}")
                    details.append(f"  Bytes Received: {self._format_bytes(io.bytes_recv)}")
                    details.append(f"  Packets Sent: {io.packets_sent:,}")
                    details.append(f"  Packets Received: {io.packets_recv:,}")
                    if io.errin or io.errout:
                        details.append(f"  Errors In/Out: {io.errin}/{io.errout}")
                    if io.dropin or io.dropout:
                        details.append(f"  Drops In/Out: {io.dropin}/{io.dropout}")
                
                details.append("")  # Blank line
            
            text_edit.setPlainText("\n".join(details))
        except Exception as e:
            text_edit.setPlainText(f"Error retrieving interface details:\n{str(e)}")
        
        layout.addWidget(text_edit)
        dialog.exec()

    def show_bandwidth_graph(self):
        """Show bandwidth usage graph."""
        from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel
        from PySide6.QtCore import QTimer, QThread, Signal
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Bandwidth Monitor")
        dialog.resize(600, 400)
        
        layout = QVBoxLayout(dialog)
        
        # Instructions
        info_label = QLabel(
            "Real-time bandwidth monitoring:\n\n"
            "This dialog shows current upload/download speeds.\n"
            "For graphical visualization, consider using Windows Resource Monitor\n"
            "(perfmon.exe /res) or third-party tools like NetLimiter.\n"
        )
        info_label.setStyleSheet(f"""
            color: {AetherTheme.TEXT_SECONDARY};
            background-color: {AetherTheme.SURFACE_DEFAULT};
            border: 1px solid {AetherTheme.BORDER_DEFAULT};
            border-radius: {AetherTheme.RADIUS_MD}px;
            padding: 16px;
        """)
        info_label.setWordWrap(True)
        layout.addWidget(info_label)
        
        # Real-time stats display
        stats_label = QLabel("Measuring...")
        stats_label.setStyleSheet(f"""
            color: {AetherTheme.TEXT_PRIMARY};
            font-size: {AetherTheme.FONT_SIZE_LG}px;
            font-weight: {AetherTheme.WEIGHT_BOLD};
            background-color: {AetherTheme.BG_TERTIARY};
            border: 1px solid {AetherTheme.BORDER_DEFAULT};
            border-radius: {AetherTheme.RADIUS_MD}px;
            padding: 24px;
        """)
        stats_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(stats_label)
        
        # Background worker for bandwidth measurement
        class BandwidthWorker(QThread):
            result_ready = Signal(str, str)  # upload, download
            
            def __init__(self, parent=None):
                super().__init__(parent)
                self.prev_io = psutil.net_io_counters()
            
            def run(self):
                import time
                time.sleep(1)  # Wait 1 second for accurate measurement
                try:
                    curr_io = psutil.net_io_counters()
                    bytes_sent = curr_io.bytes_sent - self.prev_io.bytes_sent
                    bytes_recv = curr_io.bytes_recv - self.prev_io.bytes_recv
                    
                    upload_speed = self._format_bytes(bytes_sent) + "/s"
                    download_speed = self._format_bytes(bytes_recv) + "/s"
                    self.result_ready.emit(upload_speed, download_speed)
                except Exception as e:
                    self.result_ready.emit("Error", "Error")
            
            def _format_bytes(self, bytes_val):
                for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
                    if bytes_val < 1024.0:
                        return f"{bytes_val:.2f} {unit}"
                    bytes_val /= 1024.0
                return f"{bytes_val:.2f} PB"
        
        def on_result(upload, download):
            stats_label.setText(f"↑ Upload: {upload}\n\n↓ Download: {download}")
        
        worker = BandwidthWorker()
        worker.result_ready.connect(on_result)
        worker.start()
        
        dialog.exec()

    def run_speed_test(self):
        """Run internet speed test."""
        from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QProgressBar
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Internet Speed Test")
        dialog.resize(500, 300)
        
        layout = QVBoxLayout(dialog)
        
        info_label = QLabel(
            "Internet Speed Test\n\n"
            "This performs a basic ping test to measure latency.\n"
            "For comprehensive speed testing (download/upload speeds),\n"
            "please use online tools like speedtest.net or fast.com."
        )
        info_label.setStyleSheet(f"""
            color: {AetherTheme.TEXT_SECONDARY};
            padding: 16px;
        """)
        info_label.setWordWrap(True)
        layout.addWidget(info_label)
        
        result_label = QLabel("Click 'Run Test' to measure ping latency")
        result_label.setStyleSheet(f"""
            color: {AetherTheme.TEXT_PRIMARY};
            font-size: {AetherTheme.FONT_SIZE_LG}px;
            background-color: {AetherTheme.BG_TERTIARY};
            border: 1px solid {AetherTheme.BORDER_DEFAULT};
            border-radius: {AetherTheme.RADIUS_MD}px;
            padding: 24px;
        """)
        result_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        result_label.setWordWrap(True)
        layout.addWidget(result_label)
        
        progress = QProgressBar()
        progress.setStyleSheet(AetherTheme.get_progress_style())
        progress.setVisible(False)
        layout.addWidget(progress)
        
        def run_test():
            progress.setVisible(True)
            progress.setRange(0, 0)  # Indeterminate
            result_label.setText("Testing latency to google.com...")
            test_btn.setEnabled(False)
            
            try:
                result = subprocess.run(
                    ["ping", "-n", "4", "google.com"],
                    capture_output=True, text=True, timeout=10,
                    creationflags=subprocess.CREATE_NO_WINDOW
                )
                
                # Parse ping results
                output = result.stdout
                if "Average =" in output:
                    # Extract average latency
                    avg_line = [line for line in output.split('\n') if 'Average' in line][0]
                    avg_ms = avg_line.split('=')[-1].strip().replace('ms', '')
                    
                    result_label.setText(
                        f"✓ Ping Test Complete\n\n"
                        f"Average Latency: {avg_ms} ms\n\n"
                        f"Connection Quality: {'Excellent' if int(avg_ms) < 50 else 'Good' if int(avg_ms) < 100 else 'Fair'}"
                    )
                else:
                    result_label.setText("Ping test completed\nCheck your internet connection")
            except Exception as e:
                result_label.setText(f"Test failed:\n{str(e)}")
            finally:
                progress.setVisible(False)
                test_btn.setEnabled(True)
        
        test_btn = QPushButton("Run Test")
        test_btn.setStyleSheet(AetherTheme.get_button_style("primary"))
        test_btn.clicked.connect(run_test)
        layout.addWidget(test_btn)
        
        dialog.exec()

    def analyze_connections(self):
        """Analyze active network connections."""
        from PySide6.QtWidgets import QDialog, QVBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView, QLabel
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Active Network Connections")
        dialog.resize(900, 600)
        
        layout = QVBoxLayout(dialog)
        
        info_label = QLabel("Active TCP/UDP connections on this system:")
        info_label.setStyleSheet(f"color: {AetherTheme.TEXT_SECONDARY}; padding: 8px;")
        layout.addWidget(info_label)
        
        table = QTableWidget()
        table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {AetherTheme.BG_SECONDARY};
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
                border-radius: {AetherTheme.RADIUS_MD}px;
                color: {AetherTheme.TEXT_PRIMARY};
            }}
            QHeaderView::section {{
                background-color: {AetherTheme.SURFACE_DEFAULT};
                color: {AetherTheme.TEXT_PRIMARY};
                border: none;
                padding: 8px;
                font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
            }}
        """)
        
        try:
            connections = psutil.net_connections(kind='inet')
            
            table.setColumnCount(6)
            table.setHorizontalHeaderLabels(["Protocol", "Local Address", "Remote Address", "Status", "PID", "Process"])
            table.setRowCount(len(connections))
            
            for row, conn in enumerate(connections):
                # Protocol
                proto = "TCP" if conn.type == 1 else "UDP"
                table.setItem(row, 0, QTableWidgetItem(proto))
                
                # Local address
                local = f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else "N/A"
                table.setItem(row, 1, QTableWidgetItem(local))
                
                # Remote address
                remote = f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "N/A"
                table.setItem(row, 2, QTableWidgetItem(remote))
                
                # Status
                status = conn.status if conn.status else "N/A"
                table.setItem(row, 3, QTableWidgetItem(status))
                
                # PID
                pid = str(conn.pid) if conn.pid else "N/A"
                table.setItem(row, 4, QTableWidgetItem(pid))
                
                # Process name
                try:
                    if conn.pid:
                        proc = psutil.Process(conn.pid)
                        proc_name = proc.name()
                    else:
                        proc_name = "N/A"
                except:
                    proc_name = "N/A"
                table.setItem(row, 5, QTableWidgetItem(proc_name))
            
            # Auto-resize columns
            header = table.horizontalHeader()
            for i in range(6):
                header.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
            
        except Exception as e:
            table.setRowCount(1)
            table.setColumnCount(1)
            table.setItem(0, 0, QTableWidgetItem(f"Error: {str(e)}"))
        
        layout.addWidget(table)
        dialog.exec()

    def configure_dns(self):
        """Configure DNS settings."""
        from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QComboBox, QGroupBox, QFormLayout, QHBoxLayout
        from core.tweak_executor import is_admin
        
        dialog = QDialog(self)
        dialog.setWindowTitle("DNS Configuration")
        dialog.resize(550, 450)
        
        layout = QVBoxLayout(dialog)
        
        # Admin warning
        if not is_admin():
            warning = QLabel("⚠️ Administrator privileges required to change DNS settings")
            warning.setStyleSheet(f"""
                background-color: {AetherTheme.ACCENT_AMBER};
                color: {AetherTheme.BG_PRIMARY};
                padding: 12px;
                border-radius: {AetherTheme.RADIUS_MD}px;
                font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
            """)
            layout.addWidget(warning)
        
        # DNS presets
        preset_group = QGroupBox("Quick DNS Presets")
        preset_group.setStyleSheet(AetherTheme.get_groupbox_style())
        preset_layout = QFormLayout(preset_group)
        
        dns_combo = QComboBox()
        dns_combo.addItem("Cloudflare (1.1.1.1, 1.0.0.1)", ["1.1.1.1", "1.0.0.1"])
        dns_combo.addItem("Google (8.8.8.8, 8.8.4.4)", ["8.8.8.8", "8.8.4.4"])
        dns_combo.addItem("OpenDNS (208.67.222.222, 208.67.220.220)", ["208.67.222.222", "208.67.220.220"])
        dns_combo.addItem("Quad9 (9.9.9.9, 149.112.112.112)", ["9.9.9.9", "149.112.112.112"])
        dns_combo.addItem("Automatic (DHCP)", None)
        dns_combo.setStyleSheet(AetherTheme.get_input_style().replace("QLineEdit", "QComboBox"))
        preset_layout.addRow("DNS Provider:", dns_combo)
        
        layout.addWidget(preset_group)
        
        # Actions
        actions_group = QGroupBox("DNS Actions")
        actions_group.setStyleSheet(AetherTheme.get_groupbox_style())
        actions_layout = QVBoxLayout(actions_group)
        
        flush_btn = QPushButton("Flush DNS Cache")
        flush_btn.setStyleSheet(AetherTheme.get_button_style("secondary"))
        flush_btn.clicked.connect(lambda: self._flush_dns_cache(dialog))
        actions_layout.addWidget(flush_btn)
        
        view_btn = QPushButton("View Current DNS Settings")
        view_btn.setStyleSheet(AetherTheme.get_button_style("secondary"))
        view_btn.clicked.connect(lambda: self._view_dns_settings(dialog))
        actions_layout.addWidget(view_btn)
        
        layout.addWidget(actions_group)
        
        # Info
        info_label = QLabel(
            "Note: Changing DNS servers requires administrator privileges.\n\n"
            "For manual configuration, you can:\n"
            "• Open Network Connections (ncpa.cpl)\n"
            "• Right-click your adapter → Properties\n"
            "• Select IPv4 → Properties → Use the following DNS servers"
        )
        info_label.setStyleSheet(f"color: {AetherTheme.TEXT_TERTIARY}; padding: 12px; font-size: {AetherTheme.FONT_SIZE_SMALL}px;")
        info_label.setWordWrap(True)
        layout.addWidget(info_label)
        
        layout.addStretch()
        dialog.exec()
    
    def _flush_dns_cache(self, parent):
        """Flush DNS cache using ipconfig."""
        from PySide6.QtWidgets import QMessageBox
        try:
            result = subprocess.run(
                ["ipconfig", "/flushdns"],
                capture_output=True, text=True, timeout=5,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            QMessageBox.information(parent, "Success", "DNS cache flushed successfully")
        except Exception as e:
            QMessageBox.warning(parent, "Error", f"Failed to flush DNS cache:\n{str(e)}")
    
    def _view_dns_settings(self, parent):
        """View current DNS configuration."""
        from PySide6.QtWidgets import QMessageBox, QTextEdit
        try:
            result = subprocess.run(
                ["ipconfig", "/all"],
                capture_output=True, text=True, timeout=5,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            
            # Create a dialog to show output
            dialog = QDialog(parent)
            dialog.setWindowTitle("DNS Configuration")
            dialog.resize(700, 500)
            layout = QVBoxLayout(dialog)
            
            text_edit = QTextEdit()
            text_edit.setReadOnly(True)
            text_edit.setPlainText(result.stdout)
            text_edit.setStyleSheet(f"""
                background-color: {AetherTheme.BG_SECONDARY};
                color: {AetherTheme.TEXT_PRIMARY};
                font-family: 'Consolas', monospace;
                font-size: 10px;
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
                border-radius: {AetherTheme.RADIUS_MD}px;
            """)
            layout.addWidget(text_edit)
            dialog.exec()
        except Exception as e:
            QMessageBox.warning(parent, "Error", f"Failed to retrieve DNS settings:\n{str(e)}")

    def check_firewall_status(self):
        """Check Windows Firewall status."""
        from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QTextEdit, QPushButton
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Windows Firewall Status")
        dialog.resize(600, 500)
        
        layout = QVBoxLayout(dialog)
        
        status_label = QLabel("Checking firewall status...")
        status_label.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY}; padding: 12px; font-size: {AetherTheme.FONT_SIZE_LG}px; font-weight: {AetherTheme.WEIGHT_BOLD};")
        layout.addWidget(status_label)
        
        text_edit = QTextEdit()
        text_edit.setReadOnly(True)
        text_edit.setStyleSheet(f"""
            QTextEdit {{
                background-color: {AetherTheme.BG_SECONDARY};
                color: {AetherTheme.TEXT_PRIMARY};
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
                border-radius: {AetherTheme.RADIUS_MD}px;
                padding: 12px;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 11px;
            }}
        """)
        layout.addWidget(text_edit)
        
        try:
            # Check firewall status using netsh
            result = subprocess.run(
                ["netsh", "advfirewall", "show", "allprofiles"],
                capture_output=True, text=True, timeout=5,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            
            if result.returncode == 0:
                output = result.stdout
                # Parse the output for key status
                lines = output.split('\n')
                domain_state = "Unknown"
                private_state = "Unknown"
                public_state = "Unknown"
                
                for i, line in enumerate(lines):
                    if "Domain Profile" in line:
                        for j in range(i, min(i+10, len(lines))):
                            if "State" in lines[j]:
                                domain_state = lines[j].split()[-1]
                                break
                    elif "Private Profile" in line:
                        for j in range(i, min(i+10, len(lines))):
                            if "State" in lines[j]:
                                private_state = lines[j].split()[-1]
                                break
                    elif "Public Profile" in line:
                        for j in range(i, min(i+10, len(lines))):
                            if "State" in lines[j]:
                                public_state = lines[j].split()[-1]
                                break
                
                summary = [
                    "Windows Firewall Status:",
                    "",
                    f"Domain Profile: {domain_state}",
                    f"Private Profile: {private_state}",
                    f"Public Profile: {public_state}",
                    "",
                    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
                    "",
                    "Full Details:",
                    ""
                ]
                text_edit.setPlainText("\n".join(summary) + output)
                
                all_on = domain_state == "ON" and private_state == "ON" and public_state == "ON"
                status_label.setText("✓ Firewall Status Retrieved" if all_on else "⚠️ Some Profiles Disabled")
            else:
                text_edit.setPlainText(f"Error: {result.stderr}")
                status_label.setText("❌ Failed to Check Firewall")
        except Exception as e:
            text_edit.setPlainText(f"Error checking firewall status:\n{str(e)}")
            status_label.setText("❌ Error Occurred")
        
        # Open firewall settings button
        open_btn = QPushButton("Open Windows Firewall Settings")
        open_btn.setStyleSheet(AetherTheme.get_button_style("secondary"))
        open_btn.clicked.connect(lambda: subprocess.Popen(["firewall.cpl"]))
        layout.addWidget(open_btn)
        
        dialog.exec()

    def scan_wifi_networks(self):
        """Scan for WiFi networks."""
        from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QHeaderView, QPushButton, QProgressBar
        
        dialog = QDialog(self)
        dialog.setWindowTitle("WiFi Network Scanner")
        dialog.resize(800, 500)
        
        layout = QVBoxLayout(dialog)
        
        status_label = QLabel("Click 'Scan' to search for available WiFi networks")
        status_label.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY}; padding: 12px; font-size: {AetherTheme.FONT_SIZE_BODY}px;")
        layout.addWidget(status_label)
        
        progress = QProgressBar()
        progress.setStyleSheet(AetherTheme.get_progress_style())
        progress.setVisible(False)
        layout.addWidget(progress)
        
        table = QTableWidget()
        table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {AetherTheme.BG_SECONDARY};
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
                border-radius: {AetherTheme.RADIUS_MD}px;
                color: {AetherTheme.TEXT_PRIMARY};
            }}
            QHeaderView::section {{
                background-color: {AetherTheme.SURFACE_DEFAULT};
                color: {AetherTheme.TEXT_PRIMARY};
                padding: 8px;
                font-weight: {AetherTheme.WEIGHT_SEMIBOLD};
            }}
        """)
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(["SSID", "Signal", "Security", "Channel"])
        layout.addWidget(table)
        
        def scan():
            try:
                progress.setVisible(True)
                progress.setRange(0, 0)
                status_label.setText("Scanning for WiFi networks...")
                scan_btn.setEnabled(False)
                
                result = subprocess.run(
                    ["netsh", "wlan", "show", "networks", "mode=bssid"],
                    capture_output=True, text=True, timeout=10,
                    creationflags=subprocess.CREATE_NO_WINDOW
                )
                
                if result.returncode == 0:
                    lines = result.stdout.split('\n')
                    networks = []
                    current_network = {}
                    
                    for line in lines:
                        line = line.strip()
                        if line.startswith("SSID") and ":" in line:
                            if current_network.get("ssid"):
                                networks.append(current_network)
                            current_network = {"ssid": line.split(":", 1)[1].strip()}
                        elif "Signal" in line and ":" in line:
                            current_network["signal"] = line.split(":", 1)[1].strip()
                        elif "Authentication" in line and ":" in line:
                            current_network["security"] = line.split(":", 1)[1].strip()
                        elif "Channel" in line and ":" in line:
                            current_network["channel"] = line.split(":", 1)[1].strip()
                    
                    if current_network.get("ssid"):
                        networks.append(current_network)
                    
                    # Populate table
                    table.setRowCount(len(networks))
                    for row, net in enumerate(networks):
                        table.setItem(row, 0, QTableWidgetItem(net.get("ssid", "N/A")))
                        table.setItem(row, 1, QTableWidgetItem(net.get("signal", "N/A")))
                        table.setItem(row, 2, QTableWidgetItem(net.get("security", "N/A")))
                        table.setItem(row, 3, QTableWidgetItem(net.get("channel", "N/A")))
                    
                    header = table.horizontalHeader()
                    for i in range(4):
                        header.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch)
                    
                    status_label.setText(f"Found {len(networks)} WiFi networks")
                else:
                    status_label.setText("No WiFi adapter found or scan failed")
                    table.setRowCount(0)
            except Exception as e:
                status_label.setText(f"Error: {str(e)}")
                table.setRowCount(0)
            finally:
                progress.setVisible(False)
                scan_btn.setEnabled(True)
        
        scan_btn = QPushButton("Scan for Networks")
        scan_btn.setStyleSheet(AetherTheme.get_button_style("primary"))
        scan_btn.clicked.connect(scan)
        layout.addWidget(scan_btn)
        
        dialog.exec()

    def run_network_diagnostics(self):
        """Run network diagnostics."""
        from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QTextEdit, QPushButton, QProgressBar
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Network Diagnostics")
        dialog.resize(700, 550)
        
        layout = QVBoxLayout(dialog)
        
        status_label = QLabel("Click 'Run Diagnostics' to test your network connection")
        status_label.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY}; padding: 12px; font-size: {AetherTheme.FONT_SIZE_BODY}px; font-weight: {AetherTheme.WEIGHT_SEMIBOLD};")
        layout.addWidget(status_label)
        
        progress = QProgressBar()
        progress.setStyleSheet(AetherTheme.get_progress_style())
        progress.setVisible(False)
        layout.addWidget(progress)
        
        text_edit = QTextEdit()
        text_edit.setReadOnly(True)
        text_edit.setStyleSheet(f"""
            QTextEdit {{
                background-color: {AetherTheme.BG_SECONDARY};
                color: {AetherTheme.TEXT_PRIMARY};
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
                border-radius: {AetherTheme.RADIUS_MD}px;
                padding: 12px;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 10px;
            }}
        """)
        layout.addWidget(text_edit)
        
        def run_diagnostics():
            try:
                progress.setVisible(True)
                progress.setRange(0, 4)
                progress.setValue(0)
                run_btn.setEnabled(False)
                
                results = []
                results.append("=" * 60)
                results.append("NETWORK DIAGNOSTICS REPORT")
                results.append("=" * 60)
                results.append("")
                
                # Test 1: Ping Google
                status_label.setText("Testing connectivity to google.com...")
                progress.setValue(1)
                results.append("[1/4] Ping Test to google.com")
                try:
                    result = subprocess.run(
                        ["ping", "-n", "4", "google.com"],
                        capture_output=True, text=True, timeout=10,
                        creationflags=subprocess.CREATE_NO_WINDOW
                    )
                    if result.returncode == 0:
                        results.append("✓ SUCCESS - Google is reachable")
                        for line in result.stdout.split('\n'):
                            if 'Average' in line or 'Packets' in line:
                                results.append(f"  {line.strip()}")
                    else:
                        results.append("✗ FAILED - Cannot reach google.com")
                except Exception as e:
                    results.append(f"✗ ERROR - {str(e)}")
                results.append("")
                
                # Test 2: DNS Resolution
                status_label.setText("Testing DNS resolution...")
                progress.setValue(2)
                results.append("[2/4] DNS Resolution Test")
                try:
                    result = subprocess.run(
                        ["nslookup", "google.com"],
                        capture_output=True, text=True, timeout=5,
                        creationflags=subprocess.CREATE_NO_WINDOW
                    )
                    if "Address" in result.stdout:
                        results.append("✓ SUCCESS - DNS resolution working")
                        addresses = [line for line in result.stdout.split('\n') if 'Address' in line]
                        for addr in addresses[:3]:
                            results.append(f"  {addr.strip()}")
                    else:
                        results.append("✗ FAILED - DNS resolution failed")
                except Exception as e:
                    results.append(f"✗ ERROR - {str(e)}")
                results.append("")
                
                # Test 3: Gateway Check
                status_label.setText("Checking default gateway...")
                progress.setValue(3)
                results.append("[3/4] Default Gateway Test")
                try:
                    result = subprocess.run(
                        ["ipconfig"],
                        capture_output=True, text=True, timeout=5,
                        creationflags=subprocess.CREATE_NO_WINDOW
                    )
                    gateways = [line for line in result.stdout.split('\n') if 'Default Gateway' in line]
                    if gateways:
                        results.append("✓ SUCCESS - Gateway configured")
                        for gw in gateways[:2]:
                            results.append(f"  {gw.strip()}")
                    else:
                        results.append("⚠ WARNING - No default gateway found")
                except Exception as e:
                    results.append(f"✗ ERROR - {str(e)}")
                results.append("")
                
                # Test 4: Active Connections
                status_label.setText("Checking active connections...")
                progress.setValue(4)
                results.append("[4/4] Active Connections")
                try:
                    connections = psutil.net_connections(kind='inet')
                    established = [c for c in connections if c.status == 'ESTABLISHED']
                    results.append(f"✓ {len(established)} active connections")
                    results.append(f"  Total connections (all states): {len(connections)}")
                except Exception as e:
                    results.append(f"✗ ERROR - {str(e)}")
                results.append("")
                
                results.append("=" * 60)
                results.append("DIAGNOSTICS COMPLETE")
                results.append("=" * 60)
                
                text_edit.setPlainText("\n".join(results))
                status_label.setText("✓ Diagnostics completed successfully")
            except Exception as e:
                text_edit.setPlainText(f"Error running diagnostics:\n{str(e)}")
                status_label.setText("❌ Diagnostics failed")
            finally:
                progress.setVisible(False)
                run_btn.setEnabled(True)
        
        run_btn = QPushButton("Run Diagnostics")
        run_btn.setStyleSheet(AetherTheme.get_button_style("primary"))
        run_btn.clicked.connect(run_diagnostics)
        layout.addWidget(run_btn)
        
        dialog.exec()

    def show_feature_info(self, card_data):
        """Show information about a network feature."""
        pass  # Feature info display - could be implemented in future

    def refresh_data(self):
        """Manually refresh network data."""
        self.update_stats()

