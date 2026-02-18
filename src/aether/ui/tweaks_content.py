"""
Modern Tweaks Page — Production-grade Windows optimizations.

Every toggle maps to a real TweakDefinition with check_state / apply / revert.
Toggles reflect LIVE system state at startup.  Toggle changes execute
immediately via a background worker; UI rolls back on failure.

Architecture:
    tweak_definitions → tweak_loader → tweak_state_detector → tweak_executor
    ↑ data only          ↑ validation   ↑ live OS query        ↑ safe mutation
"""

import logging
from typing import Dict, List, Optional

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QScrollArea, QGridLayout, QPushButton, QFrame, QMessageBox,
)
from PySide6.QtCore import Qt, Signal, Slot, QThread
from PySide6.QtGui import QFont

from .aether_theme import AetherTheme
from .ios_toggle import IOSToggle
from .search import ModernSearchBar
from .button import PillButton
from .controller_navigation import ControllerNavigationMixin

from core.tweak_loader import load_all_tweaks
from core.tweak_schema import TweakDefinition, TweakCategory, RiskLevel
from core.tweak_state_detector import detect_all_states, detect_single_state
from core.tweak_executor import apply_tweak, revert_tweak, TweakResult
from core.tweak_state_cache import TweakStateCache

logger = logging.getLogger("aether.tweaks_content")

# ─── Risk level colours ──────────────────────────────────────────────

_RISK_COLORS = {
    RiskLevel.SAFE: "#2ecc71",       # green
    RiskLevel.CAUTION: "#f39c12",    # amber
    RiskLevel.ADVANCED: "#e67e22",   # orange
    RiskLevel.DANGEROUS: "#e74c3c",  # red
}


def create_transparent_label(text: str, style_sheet: str) -> QLabel:
    """Create a label with proper transparent background."""
    label = QLabel(text)
    label.setStyleSheet(style_sheet)
    label.setAttribute(Qt.WA_TranslucentBackground, True)
    label.setAutoFillBackground(False)
    return label


# ═════════════════════════════════════════════════════════════════════
# Background workers — all system calls run off the GUI thread
# ═════════════════════════════════════════════════════════════════════

class StateDetectionWorker(QThread):
    """Detect live tweak states in the background."""
    finished = Signal(dict)  # {tweak_id: bool}

    def __init__(self, tweaks: List[TweakDefinition], parent=None):
        super().__init__(parent)
        self._tweaks = tweaks

    def run(self):
        states = detect_all_states(self._tweaks)
        self.finished.emit(states)


class TweakToggleWorker(QThread):
    """Apply or revert a single tweak in the background."""
    finished = Signal(object)  # TweakResult

    def __init__(self, tweak: TweakDefinition, action: str, parent=None):
        super().__init__(parent)
        self._tweak = tweak
        self._action = action  # "apply" or "revert"

    def run(self):
        if self._action == "apply":
            result = apply_tweak(self._tweak)
        else:
            result = revert_tweak(self._tweak)
        self.finished.emit(result)


# ═════════════════════════════════════════════════════════════════════
# TweakCard — one card per tweak, bound to a TweakDefinition
# ═════════════════════════════════════════════════════════════════════

class TweakCard(QFrame):
    """Individual tweak card with iOS toggle."""
    toggle_requested = Signal(str, bool)  # tweak_id, target_state

    def __init__(self, tweak: TweakDefinition, is_applied: bool = False, parent=None):
        super().__init__(parent)
        self.tweak = tweak
        self._applied = is_applied
        self._busy = False
        self.init_ui()

    def init_ui(self):
        """Initialize the tweak card UI."""
        self.setMinimumWidth(320)  # Ensure cards don't shrink too small
        self.setMinimumHeight(180)  # Ensure full content is visible
        self.setStyleSheet(f"""
            TweakCard {{
                background-color: {AetherTheme.SURFACE_DEFAULT};
                border-radius: {AetherTheme.RADIUS_LG}px;
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
            }}
            TweakCard:hover {{
                background-color: {AetherTheme.SURFACE_HOVER};
                border-color: {AetherTheme.AETHER_BLUE};
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        # ── Header row: title + toggle ──
        header = QHBoxLayout()
        header.setSpacing(12)

        title = create_transparent_label(
            self.tweak.name,
            f"color: {AetherTheme.TEXT_PRIMARY};",
        )
        title.setFont(QFont(AetherTheme.FONT_FAMILY, AetherTheme.FONT_SIZE_MD, QFont.Weight.Bold))
        title.setWordWrap(True)
        header.addWidget(title, 1)

        self.toggle = IOSToggle(checked=self._applied)
        self.toggle.toggled.connect(self._on_toggle)
        header.addWidget(self.toggle)

        layout.addLayout(header)

        # ── Description ──
        desc = create_transparent_label(
            self.tweak.description or "No description available",
            f"color: {AetherTheme.TEXT_SECONDARY};",
        )
        desc.setFont(QFont(AetherTheme.FONT_FAMILY, AetherTheme.FONT_SIZE_SM))
        desc.setWordWrap(True)
        desc.setMaximumHeight(60)
        layout.addWidget(desc)

        # ── Footer: category + risk badge ──
        footer = QHBoxLayout()
        footer.setSpacing(8)

        cat_label = create_transparent_label(
            self.tweak.category.value.capitalize(),
            f"background-color: {AetherTheme.BG_SECONDARY}; color: {AetherTheme.TEXT_MUTED}; padding: 4px 12px; border-radius: {AetherTheme.RADIUS_FULL}px;",
        )
        cat_label.setFont(QFont(AetherTheme.FONT_FAMILY, AetherTheme.FONT_SIZE_XS, QFont.Weight.Medium))
        footer.addWidget(cat_label)

        risk_color = _RISK_COLORS.get(self.tweak.risk_level, AetherTheme.TEXT_MUTED)
        risk_text = self.tweak.risk_level.value.upper()
        risk_label = create_transparent_label(
            risk_text,
            f"color: {risk_color}; padding: 4px 8px;",
        )
        risk_label.setFont(QFont(AetherTheme.FONT_FAMILY, AetherTheme.FONT_SIZE_XS, QFont.Weight.Bold))
        footer.addWidget(risk_label)

        if self.tweak.requires_reboot:
            reboot_label = create_transparent_label(
                "⟳ Reboot",
                f"color: {AetherTheme.TEXT_MUTED}; padding: 4px 8px;",
            )
            reboot_label.setFont(QFont(AetherTheme.FONT_FAMILY, AetherTheme.FONT_SIZE_XS))
            footer.addWidget(reboot_label)

        if not self.tweak.reversible:
            irrev_label = create_transparent_label(
                "⚠ Irreversible",
                f"color: #e74c3c; padding: 4px 8px;",
            )
            irrev_label.setFont(QFont(AetherTheme.FONT_FAMILY, AetherTheme.FONT_SIZE_XS, QFont.Weight.Bold))
            footer.addWidget(irrev_label)

        footer.addStretch()
        layout.addLayout(footer)

        # ── Status label (shown during execution) ──
        self.status_label = create_transparent_label("", f"color: {AetherTheme.TEXT_MUTED};")
        self.status_label.setFont(QFont(AetherTheme.FONT_FAMILY, AetherTheme.FONT_SIZE_XS))
        self.status_label.hide()
        layout.addWidget(self.status_label)

    # ── Toggle handler ──

    def _on_toggle(self, checked: bool):
        """User flipped the toggle — emit a request (don't assume success)."""
        if self._busy:
            # Block re-entrant toggles while a mutation is in flight
            self.toggle.blockSignals(True)
            self.toggle.setChecked(self._applied)
            self.toggle.blockSignals(False)
            return
        self.toggle_requested.emit(self.tweak.id, checked)

    # ── External state setters ──

    def set_busy(self, busy: bool):
        """Show/hide spinner-like feedback."""
        self._busy = busy
        self.toggle.setEnabled(not busy)
        if busy:
            self.status_label.setText("Applying…")
            self.status_label.show()
        else:
            self.status_label.hide()

    def confirm_state(self, applied: bool):
        """Set the toggle to the confirmed state (after execution)."""
        self._applied = applied
        self._busy = False
        self.toggle.setEnabled(True)
        self.toggle.blockSignals(True)
        self.toggle.setChecked(applied)
        self.toggle.blockSignals(False)
        self.status_label.hide()

    def show_error(self, message: str):
        """Show a brief error message under the card."""
        self.status_label.setText(f"✗ {message}")
        self.status_label.setStyleSheet(f"color: #e74c3c;")
        self.status_label.show()


# ═════════════════════════════════════════════════════════════════════
# Main page
# ═════════════════════════════════════════════════════════════════════

class ModernTweaksContent(QWidget, ControllerNavigationMixin):
    """Production-grade tweaks page with live state detection."""

    def __init__(self):
        super().__init__()
        self.init_controller_navigation()

        # Data
        self._tweaks: List[TweakDefinition] = []    # all loaded tweaks
        self._states: Dict[str, bool] = {}           # tweak_id → applied
        self._cards: Dict[str, TweakCard] = {}       # tweak_id → widget
        self._tweak_index: Dict[str, TweakDefinition] = {}
        self._cache = TweakStateCache()
        self._active_workers: Dict[str, TweakToggleWorker] = {}
        self._grid_columns = 4  # Default columns, will adjust dynamically

        self.current_category = "all"
        self.init_ui()
        self._load_tweaks_and_detect()

    # ── UI setup ──

    def init_ui(self):
        """Build the full UI layout."""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(24)

        # Header
        header_layout = QVBoxLayout()
        header_layout.setSpacing(8)

        title_label = create_transparent_label(
            "System Tweaks", f"color: {AetherTheme.TEXT_PRIMARY};",
        )
        title_label.setFont(QFont(AetherTheme.FONT_FAMILY, AetherTheme.FONT_SIZE_TITLE, QFont.Weight.Bold))
        header_layout.addWidget(title_label)

        self.subtitle = create_transparent_label(
            "Detecting system state…", f"color: {AetherTheme.TEXT_SECONDARY};",
        )
        self.subtitle.setFont(QFont(AetherTheme.FONT_FAMILY, AetherTheme.FONT_SIZE_BODY))
        header_layout.addWidget(self.subtitle)

        main_layout.addLayout(header_layout)

        # Search bar
        self.search_bar = ModernSearchBar("Search tweaks...")
        self.search_bar.textChanged.connect(self._filter_and_render)
        main_layout.addWidget(self.search_bar)

        # Category pills
        category_layout = QHBoxLayout()
        category_layout.setSpacing(8)

        categories = [
            ("All", "all"), ("Performance", "performance"), ("Privacy", "privacy"),
            ("Gaming", "gaming"), ("Network", "network"), ("UI", "ui"),
            ("Services", "services"), ("Storage", "storage"),
        ]
        self.category_buttons: Dict[str, PillButton] = {}
        for name, cid in categories:
            btn = PillButton(name)
            btn.setCheckable(True)
            btn.setChecked(cid == "all")
            btn.clicked.connect(lambda _, c=cid: self._set_category(c))
            category_layout.addWidget(btn)
            self.category_buttons[cid] = btn
        category_layout.addStretch()
        main_layout.addLayout(category_layout)

        # Action buttons
        action_layout = QHBoxLayout()
        action_layout.addStretch()

        refresh_btn = QPushButton("Re-detect States")
        refresh_btn.setStyleSheet(AetherTheme.get_button_style("secondary"))
        refresh_btn.clicked.connect(self._run_detection)
        action_layout.addWidget(refresh_btn)

        main_layout.addLayout(action_layout)

        # Scroll area + grid
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet(f"""
            QScrollArea {{ background-color: transparent; border: none; }}
            QScrollBar:vertical {{
                background-color: {AetherTheme.BG_SECONDARY}; width: 10px; border-radius: 5px;
            }}
            QScrollBar::handle:vertical {{
                background-color: {AetherTheme.BORDER_COLOR}; border-radius: 5px; min-height: 30px;
            }}
            QScrollBar::handle:vertical:hover {{ background-color: {AetherTheme.TEXT_MUTED}; }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
        """)

        grid_widget = QWidget()
        self.grid_layout = QGridLayout(grid_widget)
        self.grid_layout.setContentsMargins(0, 0, 0, 0)
        self.grid_layout.setSpacing(16)
        self.grid_layout.setAlignment(Qt.AlignTop)
        scroll.setWidget(grid_widget)
        main_layout.addWidget(scroll, 1)  # Stretch factor 1: take all remaining space

    # ── Data loading ──

    def _load_tweaks_and_detect(self):
        """Load definitions, then kick off background state detection."""
        try:
            self._tweaks = load_all_tweaks()
            self._tweak_index = {t.id: t for t in self._tweaks}
        except Exception as exc:
            logger.error("Failed to load tweak definitions: %s", exc)
            self._tweaks = []
            self._tweak_index = {}

        # Load cached states for an instant first paint
        self._cache.load()
        self._states = {t.id: self._cache.get(t.id) or False for t in self._tweaks}
        self._filter_and_render()

        # Now detect live states in a background thread
        self._run_detection()

    def _run_detection(self):
        """Start background state detection."""
        self.subtitle.setText("Detecting system state…")
        self._detection_worker = StateDetectionWorker(self._tweaks, self)
        self._detection_worker.finished.connect(self._on_detection_complete)
        self._detection_worker.start()

    @Slot(dict)
    def _on_detection_complete(self, live_states: dict):
        """Merge live states and repaint cards."""
        self._states = self._cache.merge_live(live_states)
        self._cache.save()
        self._update_subtitle()
        self._sync_card_states()
        logger.info("Live state detection complete")

    # ── Filtering ──

    def _set_category(self, cid: str):
        self.current_category = cid
        for c, btn in self.category_buttons.items():
            btn.setChecked(c == cid)
        self._filter_and_render()

    def _filtered_tweaks(self) -> List[TweakDefinition]:
        search = self.search_bar.text().lower()
        result = []
        for t in self._tweaks:
            if self.current_category != "all" and t.category.value != self.current_category:
                continue
            if search:
                haystack = f"{t.name} {t.description} {t.category.value} {' '.join(t.tags)}".lower()
                if search not in haystack:
                    continue
            result.append(t)
        return result

    # ── Rendering ──

    def _filter_and_render(self):
        """Rebuild the grid with filtered tweaks."""
        # Clear
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self._cards.clear()

        filtered = self._filtered_tweaks()
        row, col = 0, 0
        for tweak in filtered:
            applied = self._states.get(tweak.id, False)
            card = TweakCard(tweak, is_applied=applied, parent=self)
            card.toggle_requested.connect(self._on_toggle_requested)
            self.grid_layout.addWidget(card, row, col)
            self._cards[tweak.id] = card
            col += 1
            if col >= self._grid_columns:
                col = 0
                row += 1

        self._update_subtitle()

    def _sync_card_states(self):
        """Update existing card toggles without rebuilding the grid."""
        for tweak_id, card in self._cards.items():
            applied = self._states.get(tweak_id, False)
            card.confirm_state(applied)

    def _update_subtitle(self):
        filtered = len(self._filtered_tweaks())
        total = len(self._tweaks)
        applied_count = sum(1 for v in self._states.values() if v)
        if filtered < total:
            self.subtitle.setText(f"Showing {filtered} of {total} tweaks · {applied_count} active")
        else:
            self.subtitle.setText(f"{total} tweaks · {applied_count} active")

    # ── Toggle execution (the core binding) ──

    @Slot(str, bool)
    def _on_toggle_requested(self, tweak_id: str, target_state: bool):
        """
        User wants to flip a toggle.
        1. Mark card as busy
        2. Spawn a worker to apply/revert
        3. On completion: confirm or rollback the UI
        """
        tweak = self._tweak_index.get(tweak_id)
        card = self._cards.get(tweak_id)
        if not tweak or not card:
            return

        # Prevent duplicate workers
        if tweak_id in self._active_workers:
            return

        action = "apply" if target_state else "revert"
        card.set_busy(True)

        worker = TweakToggleWorker(tweak, action, self)
        worker.finished.connect(lambda result, tid=tweak_id: self._on_toggle_finished(tid, result))
        self._active_workers[tweak_id] = worker
        worker.start()

    @Slot(str, object)
    def _on_toggle_finished(self, tweak_id: str, result: TweakResult):
        """Handle worker completion — confirm or rollback."""
        card = self._cards.get(tweak_id)
        worker = self._active_workers.pop(tweak_id, None)

        if result.success:
            # Confirm: live-query the actual state to be safe
            tweak = self._tweak_index.get(tweak_id)
            if tweak:
                actual = detect_single_state(tweak)
                self._states[tweak_id] = actual
                self._cache.set(tweak_id, actual)
                self._cache.save()
                if card:
                    card.confirm_state(actual)
            logger.info("Tweak '%s' %s succeeded", tweak_id, result.action)
        else:
            # Rollback UI to previous state
            previous = self._states.get(tweak_id, False)
            if card:
                card.confirm_state(previous)
                error_msg = result.error_summary or "Unknown error"
                card.show_error(error_msg)
            logger.warning("Tweak '%s' %s failed: %s", tweak_id, result.action, result.error_summary)

        self._update_subtitle()

        # Clean up worker reference
        if worker:
            worker.deleteLater()

    # ── Dynamic Layout ──

    def _calculate_grid_columns(self) -> int:
        """Calculate optimal number of columns based on available width."""
        # Get the scroll area widget width (more accurate than self.width())
        try:
            scroll_area = self.findChild(QScrollArea)
            if scroll_area:
                available_width = scroll_area.viewport().width() - 32
            else:
                available_width = self.width() - 80
        except:
            available_width = self.width() - 80
        
        # Each card needs ~350px minimum width + 16px spacing
        card_min_width = 340
        spacing = 16
        
        # Calculate columns based on available space
        if available_width < card_min_width:
            return 1
        
        columns = (available_width + spacing) // (card_min_width + spacing)
        return max(1, min(columns, 4))  # Between 1-4 columns

    def resizeEvent(self, event):
        """Handle window resize to adjust grid columns dynamically."""
        super().resizeEvent(event)
        
        # Recalculate optimal columns
        new_columns = self._calculate_grid_columns()
        if new_columns != self._grid_columns:
            self._grid_columns = new_columns
            # Re-render grid with new column count
            if self._cards:
                self._filter_and_render()

    # ── Lifecycle ──

    def showEvent(self, event):
        """Rebuild focusable widget list when page is shown."""
        super().showEvent(event)
        # Recalculate columns on first show
        if event.spontaneous() is False:
            new_columns = self._calculate_grid_columns()
            if new_columns != self._grid_columns:
                self._grid_columns = new_columns
                if self._cards:
                    self._filter_and_render()
        self.rebuild_focusable_list()

    # ========== XBOX CONTROLLER SUPPORT ==========
    # Controller navigation handled by ControllerNavigationMixin
    # The mixin provides: navigate_up/down/left/right, controller_confirm/cancel
    # All buttons, toggles, and search fields are automatically navigable
