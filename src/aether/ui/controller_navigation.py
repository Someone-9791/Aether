"""
Universal Controller Navigation System
Allows any Qt widget to be fully navigable with Xbox controller
"""

import logging
from PySide6.QtWidgets import QWidget, QPushButton, QLineEdit, QCheckBox, QComboBox, QRadioButton, QSpinBox, QSlider, QTableWidget, QTextEdit, QPlainTextEdit
from PySide6.QtCore import Qt

logger = logging.getLogger("aether.controller_navigation")


class ControllerNavigationMixin:
    """
    Mixin to add universal controller navigation to any QWidget.
    Allows D-pad to navigate through ALL focusable widgets.
    """
    
    def init_controller_navigation(self):
        """Initialize controller navigation for this widget"""
        self._controller_focusable_widgets = []
        self._controller_current_focus_index = -1
        self._controller_last_focused_widget = None
        
    def rebuild_focusable_list(self):
        """Rebuild list of focusable widgets in tab order"""
        self._controller_focusable_widgets = []
        self._find_focusable_widgets(self)
        
        # Filter to only enabled and visible widgets
        self._controller_focusable_widgets = [
            w for w in self._controller_focusable_widgets 
            if w.isEnabled() and w.isVisible()
        ]
        
        # Sort by tab order (vertical then horizontal position)
        self._controller_focusable_widgets.sort(key=lambda w: (w.y(), w.x()))
        
        logger.debug(f"[ControllerNav] Found {len(self._controller_focusable_widgets)} focusable widgets")
        
    def _find_focusable_widgets(self, widget):
        """Recursively find all focusable widgets"""
        # Check if this widget accepts focus
        if self._is_focusable(widget):
            self._controller_focusable_widgets.append(widget)
        
        # Recurse into children
        for child in widget.findChildren(QWidget):
            # Don't recurse into children if they're already in the list
            if child not in self._controller_focusable_widgets:
                if self._is_focusable(child):
                    self._controller_focusable_widgets.append(child)
    
    def _is_focusable(self, widget):
        """Check if a widget should be focusable by controller"""
        # Exclude ourselves and non-interactive widgets
        if widget == self:
            return False
            
        # Include interactive widgets that normally accept focus
        focusable_types = (
            QPushButton, QLineEdit, QCheckBox, QComboBox, 
            QRadioButton, QSpinBox, QSlider, QTableWidget,
            QTextEdit, QPlainTextEdit
        )
        
        if isinstance(widget, focusable_types):
            # Check if widget has focus policy set
            return widget.focusPolicy() != Qt.NoFocus
        
        return False
    
    def navigate_up(self):
        """Navigate to previous focusable widget (controller)"""
        if not hasattr(self, '_controller_focusable_widgets'):
            self.init_controller_navigation()
            self.rebuild_focusable_list()
        
        if not self._controller_focusable_widgets:
            logger.debug("[ControllerNav] No focusable widgets")
            return
        
        # Move to previous widget
        if self._controller_current_focus_index <= 0:
            self._controller_current_focus_index = len(self._controller_focusable_widgets) - 1
        else:
            self._controller_current_focus_index -= 1
        
        self._focus_current_widget()
    
    def navigate_down(self):
        """Navigate to next focusable widget (controller)"""
        if not hasattr(self, '_controller_focusable_widgets'):
            self.init_controller_navigation()
            self.rebuild_focusable_list()
        
        if not self._controller_focusable_widgets:
            logger.debug("[ControllerNav] No focusable widgets")
            return
        
        # Move to next widget
        if self._controller_current_focus_index >= len(self._controller_focusable_widgets) - 1:
            self._controller_current_focus_index = 0
        else:
            self._controller_current_focus_index += 1
        
        self._focus_current_widget()
    
    def navigate_left(self):
        """Navigate left (find widget to the left)"""
        if not hasattr(self, '_controller_focusable_widgets'):
            self.init_controller_navigation()
            self.rebuild_focusable_list()
        
        if not self._controller_focusable_widgets:
            return
        
        current_widget = self._get_current_focused_widget()
        if not current_widget:
            self.navigate_up()
            return
        
        # Find widgets to the left (lower x, similar y)
        current_y = current_widget.y()
        current_x = current_widget.x()
        
        candidates = [
            (i, w) for i, w in enumerate(self._controller_focusable_widgets)
            if w.x() < current_x and abs(w.y() - current_y) < 50  # Within 50px vertically
        ]
        
        if candidates:
            # Get the closest one to the left
            candidates.sort(key=lambda item: current_x - item[1].x())
            self._controller_current_focus_index = candidates[0][0]
            self._focus_current_widget()
        else:
            # No widget to the left, go to previous in list
            self.navigate_up()
    
    def navigate_right(self):
        """Navigate right (find widget to the right)"""
        if not hasattr(self, '_controller_focusable_widgets'):
            self.init_controller_navigation()
            self.rebuild_focusable_list()
        
        if not self._controller_focusable_widgets:
            return
        
        current_widget = self._get_current_focused_widget()
        if not current_widget:
            self.navigate_down()
            return
        
        # Find widgets to the right (higher x, similar y)
        current_y = current_widget.y()
        current_x = current_widget.x()
        
        candidates = [
            (i, w) for i, w in enumerate(self._controller_focusable_widgets)
            if w.x() > current_x and abs(w.y() - current_y) < 50  # Within 50px vertically
        ]
        
        if candidates:
            # Get the closest one to the right
            candidates.sort(key=lambda item: item[1].x() - current_x)
            self._controller_current_focus_index = candidates[0][0]
            self._focus_current_widget()
        else:
            # No widget to the right, go to next in list
            self.navigate_down()
    
    def controller_confirm(self):
        """Activate currently focused widget (A button)"""
        current_widget = self._get_current_focused_widget()
        
        if not current_widget:
            logger.debug("[ControllerNav] No widget focused")
            return
        
        logger.debug(f"[ControllerNav] Activating: {current_widget.__class__.__name__}")
        
        # Trigger the widget based on its type
        if isinstance(current_widget, QPushButton):
            current_widget.click()
        elif isinstance(current_widget, QCheckBox):
            current_widget.toggle()
        elif isinstance(current_widget, QRadioButton):
            current_widget.setChecked(True)
        elif isinstance(current_widget, QComboBox):
            current_widget.showPopup()
        elif isinstance(current_widget, QTableWidget):
            # Enter key on table - could trigger row action
            current_row = current_widget.currentRow()
            if current_row >= 0:
                # Trigger the row's default action
                current_widget.itemDoubleClicked.emit(current_widget.item(current_row, 0))
        elif isinstance(current_widget, (QLineEdit, QTextEdit, QPlainTextEdit)):
            # Text fields - already focused, user can type
            pass
    
    def controller_cancel(self):
        """Cancel/go back (B button)"""
        # Clear focus or close popups
        current_widget = self._get_current_focused_widget()
        
        if isinstance(current_widget, QComboBox) and current_widget.view().isVisible():
            current_widget.hidePopup()
        else:
            # Clear selection or unfocus
            if hasattr(self, 'clearFocus'):
                self.clearFocus()
            logger.debug("[ControllerNav] Cancel/Back")
    
    def _focus_current_widget(self):
        """Focus the currently selected widget"""
        if not self._controller_focusable_widgets:
            return
        
        if 0 <= self._controller_current_focus_index < len(self._controller_focusable_widgets):
            widget = self._controller_focusable_widgets[self._controller_current_focus_index]
            widget.setFocus()
            self._controller_last_focused_widget = widget
            
            # Scroll to make it visible if in scroll area
            self._scroll_to_widget(widget)
            
            # Add visual feedback
            self._highlight_widget(widget)
            
            logger.debug(f"[ControllerNav] Focused: {widget.__class__.__name__} ({self._controller_current_focus_index + 1}/{len(self._controller_focusable_widgets)})")
    
    def _get_current_focused_widget(self):
        """Get the currently focused widget"""
        if not self._controller_focusable_widgets:
            return None
        
        if 0 <= self._controller_current_focus_index < len(self._controller_focusable_widgets):
            return self._controller_focusable_widgets[self._controller_current_focus_index]
        
        return None
    
    def _scroll_to_widget(self, widget):
        """Scroll to make widget visible"""
        # Find parent scroll area and scroll to widget
        from PySide6.QtWidgets import QScrollArea
        parent = widget.parent()
        while parent:
            if isinstance(parent, QScrollArea):
                parent.ensureWidgetVisible(widget, 50, 50)
                break
            parent = parent.parent()
    
    def _highlight_widget(self, widget):
        """Add visual highlight to focused widget"""
        # Store original stylesheet
        if not hasattr(widget, '_controller_original_style'):
            widget._controller_original_style = widget.styleSheet()
        
        # Remove highlight from previously focused widget
        if self._controller_last_focused_widget and self._controller_last_focused_widget != widget:
            if hasattr(self._controller_last_focused_widget, '_controller_original_style'):
                self._controller_last_focused_widget.setStyleSheet(
                    self._controller_last_focused_widget._controller_original_style
                )
        
        # Add highlight border to current widget
        current_style = widget.styleSheet()
        if "border: 3px solid #00ff00" not in current_style:
            widget.setStyleSheet(current_style + "\n" + """
                QWidget {
                    border: 3px solid #00ff00;
                    border-radius: 4px;
                }
            """)
