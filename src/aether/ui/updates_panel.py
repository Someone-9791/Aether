"""
Updates Settings Panel — UI for the tweak updater system.

Provides:
  • "Check for Updates" button with last-checked timestamp
  • "Apply Updates" button (only enabled when updates are staged)
  • List of tracked repository sources with status indicators
  • Enable/disable individual sources
  • Update progress and status display

This is a standalone QWidget meant to be added as a tab in SettingsContent.
It communicates with the core TweakUpdater exclusively through signals.
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Optional

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QScrollArea, QSizePolicy,
)
from PySide6.QtCore import Qt, Signal, Slot, QThread
from PySide6.QtGui import QFont

from .aether_theme import AetherTheme

from core.tweak_updater import TweakUpdater, UpdateSummary
from core.tweak_repo_manager import RepoSource

logger = logging.getLogger("aether.updates_panel")


# ═══════════════════════════════════════════════════════════════════════
# Background workers
# ═══════════════════════════════════════════════════════════════════════

class UpdateCheckWorker(QThread):
    """Run update check in background."""
    finished = Signal(object)  # UpdateSummary

    def __init__(self, updater: TweakUpdater, parent=None):
        super().__init__(parent)
        self._updater = updater

    def run(self):
        summary = self._updater.check_for_updates()
        self.finished.emit(summary)


class UpdateApplyWorker(QThread):
    """Apply staged updates in background."""
    finished = Signal(object)  # UpdateSummary

    def __init__(self, updater: TweakUpdater, parent=None):
        super().__init__(parent)
        self._updater = updater

    def run(self):
        summary = self._updater.apply_updates()
        self.finished.emit(summary)


# ═══════════════════════════════════════════════════════════════════════
# Source card — one row per tracked repo
# ═══════════════════════════════════════════════════════════════════════

class SourceCard(QFrame):
    """Display card for one tracked repository source."""

    toggled = Signal(str, bool)  # source_id, enabled

    def __init__(self, source: RepoSource, parent=None):
        super().__init__(parent)
        self.source = source
        self._build_ui()

    def _build_ui(self):
        self.setStyleSheet(f"""
            SourceCard {{
                background-color: {AetherTheme.BG_TERTIARY};
                border-radius: {AetherTheme.RADIUS_MD}px;
                border: 1px solid {AetherTheme.BORDER_MUTED};
            }}
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)

        # Status indicator
        status_color = self._status_color()
        self._status_dot = QLabel("●")
        self._status_dot.setStyleSheet(f"color: {status_color}; background: transparent; border: none; font-size: 12px;")
        layout.addWidget(self._status_dot)

        # Name + URL
        info_layout = QVBoxLayout()
        info_layout.setSpacing(2)

        name_label = QLabel(self.source.display_name)
        name_label.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY}; background: transparent; border: none;")
        name_label.setFont(QFont(AetherTheme.FONT_FAMILY, AetherTheme.FONT_SIZE_BODY, QFont.Weight.Bold))
        info_layout.addWidget(name_label)

        detail_parts = []
        if self.source.tweak_count:
            detail_parts.append(f"{self.source.tweak_count} tweaks")
        if self.source.last_check_time:
            detail_parts.append(f"Checked: {self._format_time(self.source.last_check_time)}")
        else:
            detail_parts.append("Never checked")

        detail = QLabel(" · ".join(detail_parts))
        detail.setStyleSheet(f"color: {AetherTheme.TEXT_MUTED}; background: transparent; border: none; font-size: {AetherTheme.FONT_SIZE_XS}px;")
        info_layout.addWidget(detail)

        layout.addLayout(info_layout, 1)

        # Status badge
        status_text = self._status_text()
        self._status_badge = QLabel(status_text)
        badge_color = status_color
        self._status_badge.setStyleSheet(f"""
            background: transparent;
            border: none;
            color: {badge_color};
            font-size: {AetherTheme.FONT_SIZE_XS}px;
            font-weight: 600;
            padding: 4px 8px;
        """)
        layout.addWidget(self._status_badge)

        # Enable/disable (only for non-builtin sources)
        if self.source.repo_url != "local://builtin":
            enable_btn = QPushButton("Enabled" if self.source.enabled else "Disabled")
            enable_btn.setCheckable(True)
            enable_btn.setChecked(self.source.enabled)
            enable_btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {AetherTheme.SURFACE_DEFAULT};
                    color: {AetherTheme.TEXT_SECONDARY};
                    border: 1px solid {AetherTheme.BORDER_MUTED};
                    border-radius: {AetherTheme.RADIUS_SM}px;
                    padding: 4px 12px;
                    font-size: {AetherTheme.FONT_SIZE_XS}px;
                }}
                QPushButton:checked {{
                    background-color: {AetherTheme.AETHER_BLUE_SUBTLE};
                    color: {AetherTheme.AETHER_BLUE};
                    border-color: {AetherTheme.AETHER_BLUE_MUTED};
                }}
            """)
            enable_btn.clicked.connect(
                lambda checked: self.toggled.emit(self.source.id, checked)
            )
            layout.addWidget(enable_btn)

    def _status_color(self) -> str:
        status_map = {
            "up_to_date": AetherTheme.ACCENT_TEAL,
            "update_available": AetherTheme.AETHER_BLUE,
            "error": AetherTheme.ACCENT_ROSE,
            "never_checked": AetherTheme.TEXT_MUTED,
        }
        return status_map.get(self.source.status, AetherTheme.TEXT_MUTED)

    def _status_text(self) -> str:
        status_map = {
            "up_to_date": "Up to date",
            "update_available": "Update available",
            "error": "Error",
            "never_checked": "Not checked",
        }
        return status_map.get(self.source.status, self.source.status)

    @staticmethod
    def _format_time(iso_str: str) -> str:
        """Format an ISO timestamp to a human-readable string."""
        try:
            dt = datetime.fromisoformat(iso_str.rstrip("Z"))
            return dt.strftime("%b %d, %H:%M")
        except (ValueError, AttributeError):
            return iso_str


# ═══════════════════════════════════════════════════════════════════════
# Main panel
# ═══════════════════════════════════════════════════════════════════════

class UpdatesPanel(QWidget):
    """
    Settings tab for managing tweak updates.
    """

    # Signal emitted when user wants to navigate to the tweaks page
    navigate_to_tweaks = Signal()
    # Signal emitted when updates are applied (tweaks should reload)
    tweaks_need_reload = Signal()

    def __init__(self, updater: Optional[TweakUpdater] = None, parent=None):
        super().__init__(parent)
        self._updater = updater or TweakUpdater()
        self._check_worker: Optional[UpdateCheckWorker] = None
        self._apply_worker: Optional[UpdateApplyWorker] = None
        self._build_ui()
        self._refresh_sources()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(0, 0, 0, 0)

        # Header
        header = QLabel("Tweak Updates")
        header.setFont(QFont(AetherTheme.FONT_FAMILY, AetherTheme.FONT_SIZE_SUBHEADING, QFont.Weight.Medium))
        header.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY};")
        layout.addWidget(header)

        desc = QLabel(
            "Automatically check upstream repositories for new and updated system tweaks. "
            "Updates are validated and staged before applying."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet(f"color: {AetherTheme.TEXT_SECONDARY}; font-size: {AetherTheme.FONT_SIZE_BODY}px;")
        layout.addWidget(desc)

        # Action buttons row
        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        self._check_btn = QPushButton("Check for Updates")
        self._check_btn.setStyleSheet(AetherTheme.get_button_style("primary"))
        self._check_btn.setMinimumHeight(40)
        self._check_btn.clicked.connect(self._on_check_clicked)
        btn_row.addWidget(self._check_btn)

        self._apply_btn = QPushButton("Apply Updates")
        self._apply_btn.setStyleSheet(AetherTheme.get_button_style("secondary"))
        self._apply_btn.setMinimumHeight(40)
        self._apply_btn.setEnabled(False)
        self._apply_btn.clicked.connect(self._on_apply_clicked)
        btn_row.addWidget(self._apply_btn)

        btn_row.addStretch()
        layout.addLayout(btn_row)

        # Status area
        self._status_frame = QFrame()
        self._status_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {AetherTheme.SURFACE_DEFAULT};
                border: 1px solid {AetherTheme.BORDER_DEFAULT};
                border-radius: {AetherTheme.RADIUS_MD}px;
                padding: 16px;
            }}
        """)
        status_layout = QVBoxLayout(self._status_frame)
        status_layout.setSpacing(8)

        self._status_label = QLabel("Click 'Check for Updates' to scan for new tweaks.")
        self._status_label.setWordWrap(True)
        self._status_label.setStyleSheet(f"color: {AetherTheme.TEXT_SECONDARY}; font-size: {AetherTheme.FONT_SIZE_BODY}px; background: transparent; border: none;")
        status_layout.addWidget(self._status_label)

        self._detail_label = QLabel("")
        self._detail_label.setWordWrap(True)
        self._detail_label.setStyleSheet(f"color: {AetherTheme.TEXT_MUTED}; font-size: {AetherTheme.FONT_SIZE_SM}px; background: transparent; border: none;")
        self._detail_label.hide()
        status_layout.addWidget(self._detail_label)

        layout.addWidget(self._status_frame)

        # Tracked sources section
        sources_label = QLabel("Tracked Sources")
        sources_label.setStyleSheet(f"color: {AetherTheme.TEXT_PRIMARY}; font-weight: {AetherTheme.WEIGHT_BOLD}; font-size: {AetherTheme.FONT_SIZE_BODY}px; margin-top: 8px;")
        layout.addWidget(sources_label)

        # Source cards container
        self._sources_layout = QVBoxLayout()
        self._sources_layout.setSpacing(8)
        layout.addLayout(self._sources_layout)

        layout.addStretch()

    # ── Source list ────────────────────────────────────────────────

    def _refresh_sources(self):
        """Rebuild the source cards from repo manager."""
        # Clear existing cards
        while self._sources_layout.count():
            item = self._sources_layout.takeAt(0)
            widget = item.widget() if item else None
            if widget:
                widget.deleteLater()

        for source in self._updater.repo_manager.sources:
            card = SourceCard(source, self)
            card.toggled.connect(self._on_source_toggled)
            self._sources_layout.addWidget(card)

    # ── Button handlers ───────────────────────────────────────────

    def _on_check_clicked(self):
        """Start background update check."""
        if self._check_worker and self._check_worker.isRunning():
            return

        self._check_btn.setEnabled(False)
        self._check_btn.setText("Checking…")
        self._status_label.setText("Checking upstream repositories for updates…")
        self._detail_label.hide()

        self._check_worker = UpdateCheckWorker(self._updater, self)
        self._check_worker.finished.connect(self._on_check_finished)
        self._check_worker.start()

    @Slot(object)
    def _on_check_finished(self, summary: UpdateSummary):
        """Handle check completion."""
        self._check_btn.setEnabled(True)
        self._check_btn.setText("Check for Updates")

        if summary.has_updates:
            self._status_label.setText(summary.summary_text)
            self._status_label.setStyleSheet(f"color: {AetherTheme.AETHER_BLUE}; font-size: {AetherTheme.FONT_SIZE_BODY}px; background: transparent; border: none;")
            self._apply_btn.setEnabled(True)
        else:
            self._status_label.setText("All tweak sources are up to date.")
            self._status_label.setStyleSheet(f"color: {AetherTheme.ACCENT_TEAL}; font-size: {AetherTheme.FONT_SIZE_BODY}px; background: transparent; border: none;")
            self._apply_btn.setEnabled(False)

        # Show errors if any
        if summary.errors:
            self._detail_label.setText("Errors: " + "; ".join(summary.errors))
            self._detail_label.show()
        else:
            self._detail_label.hide()

        self._refresh_sources()

        if self._check_worker:
            self._check_worker.deleteLater()
            self._check_worker = None

    def _on_apply_clicked(self):
        """Start background update application."""
        if self._apply_worker and self._apply_worker.isRunning():
            return

        self._apply_btn.setEnabled(False)
        self._apply_btn.setText("Applying…")
        self._status_label.setText("Applying staged updates…")

        self._apply_worker = UpdateApplyWorker(self._updater, self)
        self._apply_worker.finished.connect(self._on_apply_finished)
        self._apply_worker.start()

    @Slot(object)
    def _on_apply_finished(self, summary: UpdateSummary):
        """Handle apply completion."""
        self._apply_btn.setEnabled(False)
        self._apply_btn.setText("Apply Updates")

        if summary.errors:
            self._status_label.setText("Updates applied with some errors.")
            self._status_label.setStyleSheet(f"color: {AetherTheme.ACCENT_AMBER}; font-size: {AetherTheme.FONT_SIZE_BODY}px; background: transparent; border: none;")
            self._detail_label.setText("Errors: " + "; ".join(summary.errors))
            self._detail_label.show()
        else:
            self._status_label.setText("Updates applied successfully! Tweaks have been reloaded.")
            self._status_label.setStyleSheet(f"color: {AetherTheme.ACCENT_TEAL}; font-size: {AetherTheme.FONT_SIZE_BODY}px; background: transparent; border: none;")
            self._detail_label.hide()

        self._refresh_sources()
        self.tweaks_need_reload.emit()

        if self._apply_worker:
            self._apply_worker.deleteLater()
            self._apply_worker = None

    def _on_source_toggled(self, source_id: str, enabled: bool):
        """Handle source enable/disable toggle."""
        self._updater.repo_manager.set_source_enabled(source_id, enabled)
        logger.info("Source %s %s", source_id, "enabled" if enabled else "disabled")
