"""
Quick test script for Xbox controller integration
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src', 'aether'))

try:
    import pygame
    from PySide6.QtWidgets import QApplication, QMainWindow, QLabel, QVBoxLayout, QWidget
    from PySide6.QtCore import QTimer
    from core.controller_manager import ControllerManager
    
    class ControllerTestWindow(QMainWindow):
        def __init__(self):
            super().__init__()
            self.setWindowTitle("Xbox Controller Test")
            self.resize(600, 400)
            
            # Central widget
            central = QWidget()
            self.setCentralWidget(central)
            layout = QVBoxLayout(central)
            
            # Status labels
            self.status_label = QLabel("Checking for controller...")
            self.button_label = QLabel("Buttons: None")
            self.stick_label = QLabel("Left Stick: 0.0, 0.0 | Right Stick: 0.0, 0.0")
            self.trigger_label = QLabel("Triggers: L=0.0 R=0.0")
            self.dpad_label = QLabel("D-Pad: None")
            self.event_log = QLabel("Events will appear here...")
            
            for label in [self.status_label, self.button_label, self.stick_label, 
                         self.trigger_label, self.dpad_label, self.event_log]:
                label.setStyleSheet("font-size: 14px; padding: 5px;")
                layout.addWidget(label)
            
            # Initialize controller
            self.controller = ControllerManager()
            
            # Connect signals
            self.controller.button_pressed.connect(self.on_button)
            self.controller.navigate_up.connect(lambda: self.log_event("Navigate UP"))
            self.controller.navigate_down.connect(lambda: self.log_event("Navigate DOWN"))
            self.controller.navigate_left.connect(lambda: self.log_event("Navigate LEFT"))
            self.controller.navigate_right.connect(lambda: self.log_event("Navigate RIGHT"))
            self.controller.action_confirm.connect(lambda: self.log_event("Action: CONFIRM (A)"))
            self.controller.action_cancel.connect(lambda: self.log_event("Action: CANCEL (B)"))
            self.controller.action_menu.connect(lambda: self.log_event("Action: MENU (Start)"))
            self.controller.left_stick_moved.connect(self.on_left_stick)
            self.controller.right_stick_moved.connect(self.on_right_stick)
            self.controller.trigger_moved.connect(self.on_trigger)
            self.controller.dpad_pressed.connect(self.on_dpad)
            
            # Start polling
            self.controller.start_polling()
            
            # Check status periodically
            QTimer.singleShot(1000, self.check_status)
    
        def check_status(self):
            if self.controller.is_connected():
                name = self.controller.get_controller_name()
                self.status_label.setText(f"✅ Controller Connected: {name}")
                self.status_label.setStyleSheet("color: green; font-size: 16px; font-weight: bold; padding: 5px;")
            else:
                self.status_label.setText("❌ No controller detected - plug in an Xbox controller")
                self.status_label.setStyleSheet("color: red; font-size: 16px; font-weight: bold; padding: 5px;")
                QTimer.singleShot(2000, self.check_status)
        
        def on_button(self, button_name):
            self.button_label.setText(f"Button Pressed: {button_name}")
            # Vibrate on button press
            self.controller.vibrate(0.3, 0.3, 100)
        
        def on_left_stick(self, x, y):
            current = self.stick_label.text()
            parts = current.split('|')
            if len(parts) == 2:
                self.stick_label.setText(f"Left Stick: {x:.2f}, {y:.2f} | {parts[1].strip()}")
            else:
                self.stick_label.setText(f"Left Stick: {x:.2f}, {y:.2f} | Right Stick: 0.0, 0.0")
        
        def on_right_stick(self, x, y):
            current = self.stick_label.text()
            parts = current.split('|')
            if len(parts) == 2:
                self.stick_label.setText(f"{parts[0].strip()} | Right Stick: {x:.2f}, {y:.2f}")
            else:
                self.stick_label.setText(f"Left Stick: 0.0, 0.0 | Right Stick: {x:.2f}, {y:.2f}")
        
        def on_trigger(self, left, right):
            self.trigger_label.setText(f"Triggers: L={left:.2f} R={right:.2f}")
        
        def on_dpad(self, x, y):
            direction = "None"
            if x == -1: direction = "LEFT"
            elif x == 1: direction = "RIGHT"
            elif y == -1: direction = "DOWN"
            elif y == 1: direction = "UP"
            self.dpad_label.setText(f"D-Pad: {direction}")
        
        def log_event(self, msg):
            self.event_log.setText(f"🎮 {msg}")
            print(f"[Test] {msg}")
        
        def closeEvent(self, event):
            self.controller.stop_polling()
            event.accept()
    
    if __name__ == '__main__':
        app = QApplication(sys.argv)
        window = ControllerTestWindow()
        window.show()
        sys.exit(app.exec())

except ImportError as e:
    print(f"Import error: {e}")
    print("\nMake sure pygame is installed:")
    print("  pip install pygame==2.6.1")
    sys.exit(1)
