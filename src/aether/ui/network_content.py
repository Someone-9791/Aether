"""
Network Content Page for Aether
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QProgressBar, QTextEdit, QFrame, QScrollArea,
    QListWidget, QListWidgetItem, QGridLayout,
    QButtonGroup, QSizePolicy, QCheckBox, QTableWidget, 
    QTableWidgetItem, QHeaderView
)
from PySide6.QtCore import Qt, QTimer, QThread, Signal
from PySide6.QtGui import QFont
from .theme import AetherStyle
from .controller_navigation import ControllerNavigationMixin
from core.enhanced_tweak_engine import EnhancedTweakEngine, TweakStatus
import subprocess
import platform
import time
import requests
import threading
import psutil


class NetworkCard(QFrame):
    """Individual network feature card widget."""
    action_triggered = Signal(str, dict)
    
    def __init__(self, data):
        super().__init__()
        self.data = data
        self.init_ui()
        
    def init_ui(self):
        """Initialize the card UI."""
        self.setFixedHeight(140)
        self.setStyleSheet("""
            NetworkCard {
                background-color: #2b2b2b;
                border: 1px solid #3c3c3c;
                border-radius: 8px;
                margin: 4px;
            }
            NetworkCard:hover {
                background-color: #353535;
                border-color: #0078d4;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)
        
        # Header with icon and title
        header = QHBoxLayout()
        header.setSpacing(12)
        
        title = QLabel(f"{self.data['icon']} {self.data['name']}")
        title.setStyleSheet("color: white; font-weight: bold; font-size: 14px;")
        title.setWordWrap(True)
        header.addWidget(title, 1)
        
        # Status indicator
        if 'status' in self.data:
            status = QLabel(self.data['status'])
            status_colors = {'Active': '#00aa00', 'Inactive': '#666666', 'Monitoring': '#ffaa00'}
            color = status_colors.get(self.data['status'], '#666666')
            status.setStyleSheet(f"""
                background-color: {color};
                color: white; padding: 4px 8px; border-radius: 10px;
                font-size: 9px; font-weight: bold;
            """)
            status.setMaximumWidth(80)
            status.setAlignment(Qt.AlignmentFlag.AlignCenter)
            header.addWidget(status)
        
        layout.addLayout(header)
        
        # Description
        desc = QLabel(self.data['description'])
        desc.setStyleSheet("color: #cccccc; font-size: 11px;")
        desc.setWordWrap(True)
        desc.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout.addWidget(desc)
        
        # Action button
        if 'action' in self.data:
            action_btn = QPushButton(self.data['action'])
            action_btn.setStyleSheet("""
                QPushButton {
                    background-color: #0078d4; color: white; border: none;
                    padding: 6px 12px; border-radius: 4px; font-weight: bold;
                    font-size: 11px;
                }
                QPushButton:hover { background-color: #106ebe; }
                QPushButton:pressed { background-color: #005a9e; }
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

        # Title
        title = QLabel("🌐 Network Monitor")
        title.setFont(QFont("Segoe UI", 28, QFont.Weight.Bold))
        title.setStyleSheet("color: white; margin-bottom: 8px;")
        layout.addWidget(title)

        # Subtitle with dynamic info
        self.subtitle = QLabel("Real-time network monitoring and optimization • Card-based interface")
        self.subtitle.setStyleSheet("color: #00ff00; font-size: 16px; font-weight: bold; margin-bottom: 16px;")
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
                    background-color: #505050; 
                }
            """)
            btn.clicked.connect(lambda checked, cid=cat_id: self.filter_category(cid))
            self.category_buttons.addButton(btn, i)
            cat_layout.addWidget(btn)
            
            if cat_id == "all":
                btn.setChecked(True)
        
        cat_layout.addStretch()
        layout.addLayout(cat_layout)

        # Quick stats bar
        stats_frame = QFrame()
        stats_frame.setStyleSheet("""
            QFrame {
                background-color: #1e1e1e; 
                border: 1px solid #3c3c3c; 
                border-radius: 8px; 
                padding: 12px;
            }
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
            stat_layout = QVBoxLayout(stat_widget)
            stat_layout.setContentsMargins(0, 0, 0, 0)
            stat_layout.setSpacing(4)
            
            icon_label = QLabel(f"{icon} {label}")
            icon_label.setStyleSheet("color: #888888; font-size: 11px;")
            
            value_label = QLabel("...")
            value_label.setStyleSheet("color: white; font-size: 16px; font-weight: bold;")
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
        scroll.setStyleSheet("""
            QScrollArea { 
                border: none; 
                background-color: transparent; 
            }
            QScrollBar:vertical {
                background-color: #2b2b2b; width: 12px; border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background-color: #555555; border-radius: 6px; min-height: 20px;
            }
            QScrollBar::handle:vertical:hover { background-color: #666666; }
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
            
            # Active connections
            try:
                connections = len(psutil.net_connections())
                self.stats_labels["active_connections"].setText(str(connections))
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

    def show_interface_details(self):
        """Show detailed interface information."""
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.information(
            self, 
            "Feature Coming Soon", 
            "Interface Details view is coming in a future update.\n\n"
            "This will show detailed information about network adapters including:\n"
            "• IP addresses and MAC addresses\n"
            "• Connection speed and status\n"
            "• Adapter configuration\n"
            "• Network statistics"
        )

    def show_bandwidth_graph(self):
        """Show bandwidth usage graph."""
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.information(
            self, 
            "Feature Coming Soon", 
            "Bandwidth Graph is coming in a future update.\n\n"
            "This will display:\n"
            "• Real-time bandwidth usage chart\n"
            "• Upload/Download trends\n"
            "• Historical data analysis\n"
            "• Peak usage identification"
        )

    def run_speed_test(self):
        """Run internet speed test."""
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.information(
            self, 
            "Feature Coming Soon", 
            "Internet Speed Test is coming in a future update.\n\n"
            "This will measure:\n"
            "• Download speed\n"
            "• Upload speed\n"
            "• Ping/Latency\n"
            "• Connection quality\n\n"
            "Suggestion: Use speedtest.net or fast.com in your browser for now."
        )

    def analyze_connections(self):
        """Analyze active network connections."""
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.information(
            self, 
            "Feature Coming Soon", 
            "Connection Analyzer is coming in a future update.\n\n"
            "This will show:\n"
            "• Active network connections\n"
            "• Process names and PIDs\n"
            "• Remote addresses and ports\n"
            "• Connection states\n\n"
            "Suggestion: Use 'netstat -ano' in Command Prompt for now."
        )

    def configure_dns(self):
        """Configure DNS settings."""
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.information(
            self, 
            "Feature Coming Soon", 
            "DNS Configuration is coming in a future update.\n\n"
            "This will allow you to:\n"
            "• Change DNS servers (Cloudflare 1.1.1.1, Google 8.8.8.8, etc.)\n"
            "• Test DNS response times\n"
            "• Flush DNS cache\n"
            "• View current DNS settings\n\n"
            "Suggestion: Use 'ncpa.cpl' to manually configure DNS for now."
        )

    def check_firewall_status(self):
        """Check Windows Firewall status."""
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.information(
            self, 
            "Feature Coming Soon", 
            "Firewall Status Check is coming in a future update.\n\n"
            "This will display:\n"
            "• Windows Firewall status\n"
            "• Active firewall rules\n"
            "• Blocked connections\n"
            "• Security recommendations\n\n"
            "Suggestion: Type 'firewall.cpl' in Run dialog to open Windows Firewall."
        )

    def scan_wifi_networks(self):
        """Scan for WiFi networks."""
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.information(
            self, 
            "Feature Coming Soon", 
            "WiFi Network Scanner is coming in a future update.\n\n"
            "This will show:\n"
            "• Available wireless networks\n"
            "• Signal strength (RSSI)\n"
            "• Security types\n"
            "• Channel information\n\n"
            "Suggestion: Use 'netsh wlan show networks mode=bssid' in Command Prompt."
        )

    def run_network_diagnostics(self):
        """Run network diagnostics."""
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.information(
            self, 
            "Feature Coming Soon", 
            "Network Diagnostics is coming in a future update.\n\n"
            "This will run:\n"
            "• Ping tests to common servers\n"
            "• DNS resolution checks\n"
            "• Traceroute analysis\n"
            "• Connection quality assessment\n\n"
            "Suggestion: Use 'ping google.com' and 'tracert google.com' in Command Prompt."
        )

    def show_feature_info(self, card_data):
        """Show information about a network feature."""
        pass  # Feature info display - could be implemented in future

    def refresh_data(self):
        """Manually refresh network data."""
        self.update_stats()

