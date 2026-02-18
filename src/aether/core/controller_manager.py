"""
Xbox Controller Manager for Aether
Provides DirectInput support for navigation and control using Xbox controllers
"""

# Suppress pygame's pkg_resources deprecation warning (pygame issue, not ours)
import warnings
warnings.filterwarnings("ignore", message=".*pkg_resources.*deprecated.*")

import logging
import pygame
from PySide6.QtCore import QThread, Signal, QTimer
from enum import Enum

logger = logging.getLogger("aether.controller_manager")


class ControllerButton(Enum):
    """Xbox controller button mappings"""
    A = 0           # Confirm/Select
    B = 1           # Back/Cancel
    X = 2           # Alternative action
    Y = 3           # Alternative action
    LB = 4          # Left bumper
    RB = 5          # Right bumper
    BACK = 6        # Back/Select button
    START = 7       # Start/Menu button
    LS_CLICK = 8    # Left stick click
    RS_CLICK = 9    # Right stick click
    DPAD_UP = 11
    DPAD_DOWN = 12
    DPAD_LEFT = 13
    DPAD_RIGHT = 14


class ControllerInput:
    """Represents controller input state"""
    def __init__(self):
        self.left_stick_x = 0.0
        self.left_stick_y = 0.0
        self.right_stick_x = 0.0
        self.right_stick_y = 0.0
        self.left_trigger = 0.0
        self.right_trigger = 0.0
        self.buttons = {}
        self.dpad = (0, 0)  # (x, y)


class ControllerManager(QThread):
    """
    Manages Xbox controller input and emits signals for UI navigation.
    Runs in a separate thread to poll controller state.
    """
    
    # Signals for controller events
    button_pressed = Signal(int)  # Button index
    button_released = Signal(int)  # Button index
    left_stick_moved = Signal(float, float)  # (x, y)
    right_stick_moved = Signal(float, float)  # (x, y)
    dpad_pressed = Signal(int, int)  # (x, y)
    trigger_moved = Signal(float, float)  # (left, right)
    
    # Navigation signals
    navigate_up = Signal()
    navigate_down = Signal()
    navigate_left = Signal()
    navigate_right = Signal()
    action_confirm = Signal()  # A button
    action_cancel = Signal()   # B button
    action_menu = Signal()     # Start button
    
    def __init__(self):
        super().__init__()
        self.running = False
        self.controller = None
        self.previous_input = ControllerInput()
        self.deadzone = 0.15  # Ignore small stick movements
        
        # Navigation timing
        self.nav_repeat_delay = 300  # ms
        self.nav_repeat_rate = 100   # ms
        self.last_nav_time = 0
        self.nav_timer = QTimer()
        self.nav_timer.timeout.connect(self._check_navigation)
        
    def run(self):
        """Main thread loop - polls controller state"""
        try:
            # Initialize pygame
            pygame.init()
            pygame.joystick.init()
            
            # Wait for controller
            while self.running and not self.controller:
                if pygame.joystick.get_count() > 0:
                    self.controller = pygame.joystick.Joystick(0)
                    self.controller.init()
                    logger.info(f"Controller connected: {self.controller.get_name()}")
                else:
                    self.msleep(500)  # Check every 500ms
            
            # Main polling loop
            while self.running:
                if self.controller:
                    self._poll_controller()
                self.msleep(16)  # ~60 FPS polling rate
                
        except Exception as e:
            logger.error(f"Controller manager error: {e}")
        finally:
            if self.controller:
                self.controller.quit()
            pygame.quit()
    
    def _poll_controller(self):
        """Poll controller state and emit signals for changes"""
        if not self.running:
            return
            
        try:
            pygame.event.pump()  # Process event queue
            
            current_input = ControllerInput()
            
            # Read analog sticks
            if self.controller.get_numaxes() >= 2:
                current_input.left_stick_x = self._apply_deadzone(self.controller.get_axis(0))
                current_input.left_stick_y = self._apply_deadzone(self.controller.get_axis(1))
            
            if self.controller.get_numaxes() >= 4:
                current_input.right_stick_x = self._apply_deadzone(self.controller.get_axis(2))
                current_input.right_stick_y = self._apply_deadzone(self.controller.get_axis(3))
            
            # Read triggers (if available)
            if self.controller.get_numaxes() >= 5:
                current_input.left_trigger = max(0, (self.controller.get_axis(4) + 1) / 2)
            if self.controller.get_numaxes() >= 6:
                current_input.right_trigger = max(0, (self.controller.get_axis(5) + 1) / 2)
            
            # Read buttons
            for i in range(self.controller.get_numbuttons()):
                current_input.buttons[i] = self.controller.get_button(i)
            
            # Read D-pad
            if self.controller.get_numhats() > 0:
                current_input.dpad = self.controller.get_hat(0)
            
            # Emit signals for changes
            self._emit_changes(current_input)
            
            # Update previous state
            self.previous_input = current_input
            
        except Exception as e:
            if self.running:  # Only log error if we're still supposed to be running
                logger.debug(f"Controller polling error: {e}")
    
    def _apply_deadzone(self, value):
        """Apply deadzone to analog stick values"""
        if abs(value) < self.deadzone:
            return 0.0
        # Scale value to full range after deadzone
        sign = 1 if value > 0 else -1
        return sign * ((abs(value) - self.deadzone) / (1.0 - self.deadzone))
    
    def _emit_changes(self, current):
        """Emit signals for input changes"""
        # Left stick movement
        if (current.left_stick_x != self.previous_input.left_stick_x or 
            current.left_stick_y != self.previous_input.left_stick_y):
            self.left_stick_moved.emit(current.left_stick_x, current.left_stick_y)
            
            # Emit navigation signals for stick movement
            if abs(current.left_stick_y) > 0.5:
                if current.left_stick_y < -0.5:
                    self.navigate_up.emit()
                elif current.left_stick_y > 0.5:
                    self.navigate_down.emit()
            
            if abs(current.left_stick_x) > 0.5:
                if current.left_stick_x < -0.5:
                    self.navigate_left.emit()
                elif current.left_stick_x > 0.5:
                    self.navigate_right.emit()
        
        # Right stick movement
        if (current.right_stick_x != self.previous_input.right_stick_x or 
            current.right_stick_y != self.previous_input.right_stick_y):
            self.right_stick_moved.emit(current.right_stick_x, current.right_stick_y)
        
        # Triggers
        if (current.left_trigger != self.previous_input.left_trigger or
            current.right_trigger != self.previous_input.right_trigger):
            self.trigger_moved.emit(current.left_trigger, current.right_trigger)
        
        # D-pad
        if current.dpad != self.previous_input.dpad:
            self.dpad_pressed.emit(current.dpad[0], current.dpad[1])
            
            # Emit navigation signals for D-pad
            if current.dpad[1] == 1:
                self.navigate_up.emit()
            elif current.dpad[1] == -1:
                self.navigate_down.emit()
            
            if current.dpad[0] == -1:
                self.navigate_left.emit()
            elif current.dpad[0] == 1:
                self.navigate_right.emit()
        
        # Buttons
        for button, pressed in current.buttons.items():
            prev_pressed = self.previous_input.buttons.get(button, False)
            
            if pressed and not prev_pressed:
                # Button just pressed
                self.button_pressed.emit(button)
                
                # Emit action signals for specific buttons
                if button == ControllerButton.A.value:
                    self.action_confirm.emit()
                elif button == ControllerButton.B.value:
                    self.action_cancel.emit()
                elif button == ControllerButton.START.value:
                    self.action_menu.emit()
            
            elif not pressed and prev_pressed:
                # Button just released
                self.button_released.emit(button)
    
    def _check_navigation(self):
        """Check for continuous navigation from held stick/dpad"""
        # This can be used for continuous scrolling
        pass
    
    def start_polling(self):
        """Start the controller polling thread"""
        self.running = True
        self.start()
    
    def stop_polling(self):
        """Stop the controller polling thread"""
        self.running = False
        self.nav_timer.stop()
        # Wait up to 5 seconds for thread to finish gracefully
        if not self.wait(5000):
            logger.warning("Controller thread did not stop gracefully, forcing termination")
            self.terminate()
            self.wait(1000)  # Give it 1 more second after terminate
    
    def is_connected(self):
        """Check if a controller is connected"""
        return self.controller is not None
    
    def get_controller_name(self):
        """Get the name of the connected controller"""
        if self.controller:
            return self.controller.get_name()
        return None
    
    def vibrate(self, left_motor=0.0, right_motor=0.0, duration_ms=100):
        """
        Vibrate the controller (if supported)
        left_motor: 0.0 to 1.0
        right_motor: 0.0 to 1.0
        """
        if self.controller:
            try:
                # Note: Not all controllers support rumble
                if hasattr(self.controller, 'rumble'):
                    self.controller.rumble(left_motor, right_motor, duration_ms)
            except:
                pass  # Controller doesn't support vibration
