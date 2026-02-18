"""
Toast Notification — Non-intrusive themed notification overlay.

A slide-in notification that appears at the top-right of the parent widget.
Used by the updater to announce available tweak updates without blocking.

Public API:
    ToastNotification(parent, message, action_text, on_action)
        .show_toast()       show and auto-dismiss after timeout
        .dismiss()          close immediately
"""

from __future__ import annotations

import logging
from typing import Callable, Optional

from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QLabel, QPushButton, QGraphicsOpacityEffect,
)
from PySide6.QtCore import (
    Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint, QSize,
)
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont

from .aether_theme import AetherTheme

logger = logging.getLogger("aether.toast_notification")

_TOAST_HEIGHT = 56
_TOAST_MARGIN = 16
_AUTO_DISMISS_MS = 12000  # 12 seconds
_ANIMATION_MS = 350


class ToastNotification(QWidget):
    """
    Themed toast notification widget.

    Slides in from the top-right, shows a message with an optional
    action button, and auto-dismisses after a timeout.
    """

    def __init__(
        self,
        parent: QWidget,
        message: str = "Tweak updates are available.",
        action_text: str = "View Updates",
        on_action: Optional[Callable] = None,
        auto_dismiss_ms: int = _AUTO_DISMISS_MS,
    ):
        super().__init__(parent)
        self._message = message
        self._action_text = action_text
        self._on_action = on_action
        self._auto_dismiss_ms = auto_dismiss_ms

        self.setFixedHeight(_TOAST_HEIGHT)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, False)

        self._build_ui()
        self._dismissed = False

    def _build_ui(self):
        """Build the toast layout."""
        self.setStyleSheet(f"""
            ToastNotification {{
                background-color: {AetherTheme.SURFACE_DEFAULT};
                border: 1px solid {AetherTheme.AETHER_BLUE_MUTED};
                border-radius: {AetherTheme.RADIUS_LG}px;
            }}
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 0, 12, 0)
        layout.setSpacing(12)

        # Icon
        icon_label = QLabel("🔄")
        icon_label.setStyleSheet("background: transparent; border: none;")
        icon_label.setFont(QFont(AetherTheme.FONT_FAMILY, 16))
        layout.addWidget(icon_label)

        # Message
        msg_label = QLabel(self._message)
        msg_label.setStyleSheet(f"""
            background: transparent;
            border: none;
            color: {AetherTheme.TEXT_PRIMARY};
            font-size: {AetherTheme.FONT_SIZE_BODY}px;
        """)
        msg_label.setFont(QFont(AetherTheme.FONT_FAMILY, AetherTheme.FONT_SIZE_BODY))
        layout.addWidget(msg_label, 1)

        # Action button
        if self._action_text:
            action_btn = QPushButton(self._action_text)
            action_btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {AetherTheme.AETHER_BLUE};
                    color: white;
                    border: none;
                    border-radius: {AetherTheme.RADIUS_SM}px;
                    padding: 6px 16px;
                    font-size: {AetherTheme.FONT_SIZE_SM}px;
                    font-weight: 600;
                }}
                QPushButton:hover {{
                    background-color: {AetherTheme.AETHER_BLUE_LIGHT};
                }}
            """)
            action_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            action_btn.clicked.connect(self._handle_action)
            layout.addWidget(action_btn)

        # Dismiss button
        dismiss_btn = QPushButton("✕")
        dismiss_btn.setFixedSize(28, 28)
        dismiss_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                border: none;
                color: {AetherTheme.TEXT_MUTED};
                font-size: 14px;
                border-radius: 14px;
            }}
            QPushButton:hover {{
                background-color: {AetherTheme.SURFACE_HOVER};
                color: {AetherTheme.TEXT_PRIMARY};
            }}
        """)
        dismiss_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        dismiss_btn.clicked.connect(self.dismiss)
        layout.addWidget(dismiss_btn)

    def show_toast(self):
        """Show the toast with a slide-in animation."""
        if self._dismissed:
            return

        parent = self.parentWidget()
        if not parent:
            return

        # Position: top-right of parent
        toast_width = min(parent.width() - 2 * _TOAST_MARGIN, 500)
        self.setFixedWidth(toast_width)

        x = parent.width() - toast_width - _TOAST_MARGIN
        y_target = _TOAST_MARGIN
        y_start = -_TOAST_HEIGHT  # Start above the parent

        self.move(x, y_start)
        self.show()
        self.raise_()

        # Slide-in animation
        self._slide_anim = QPropertyAnimation(self, b"pos")
        self._slide_anim.setDuration(_ANIMATION_MS)
        self._slide_anim.setStartValue(QPoint(x, y_start))
        self._slide_anim.setEndValue(QPoint(x, y_target))
        self._slide_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._slide_anim.start()

        # Auto-dismiss timer
        if self._auto_dismiss_ms > 0:
            QTimer.singleShot(self._auto_dismiss_ms, self.dismiss)

    def dismiss(self):
        """Dismiss the toast with a slide-out animation."""
        if self._dismissed:
            return
        self._dismissed = True

        parent = self.parentWidget()
        if not parent:
            self.hide()
            self.deleteLater()
            return

        x = self.x()
        y_current = self.y()
        y_target = -_TOAST_HEIGHT

        self._slide_out = QPropertyAnimation(self, b"pos")
        self._slide_out.setDuration(_ANIMATION_MS)
        self._slide_out.setStartValue(QPoint(x, y_current))
        self._slide_out.setEndValue(QPoint(x, y_target))
        self._slide_out.setEasingCurve(QEasingCurve.Type.InCubic)
        self._slide_out.finished.connect(self._cleanup)
        self._slide_out.start()

    def _cleanup(self):
        """Remove the toast widget after animation."""
        self.hide()
        self.deleteLater()

    def _handle_action(self):
        """Handle the action button click."""
        if self._on_action:
            self._on_action()
        self.dismiss()
