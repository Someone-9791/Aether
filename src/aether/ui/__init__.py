"""
Aether UI Package
Modern, minimalist, dark-themed desktop application UI

Design Philosophy:
- Dark mode with deep charcoal backgrounds
- Subtle glassmorphism effects
- Aether Blue (cyan) as primary accent
- Card-based dashboard layout
- Professional, futuristic, and refined aesthetic
"""

# New Aether Design System
from .aether_theme import AetherTheme
from .aether_sidebar import AetherSidebar, AetherSidebarExpanded
from .aether_dashboard import (
    AetherDashboard, CircularProgress, MetricCard, ActionCard,
    PerformanceChart, HealthStatusCard, SystemInfoCard, QuickActionsCard,
    RecommendationsCard, SystemPerformanceCard, HardwareDetailCard,
    AetherCard, DetailCard, ModernDashboardPage
)
from .aether_cards import (
    AetherCard, StatCard, InfoCard, ActionButton, 
    SectionHeader, GlassPanel
)

# Legacy compatibility
from .theme import ModernTheme
from .dashboard import ModernDashboardPage