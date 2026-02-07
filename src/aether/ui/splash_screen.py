"""
Splash Screen for Aether
"""
from PySide6.QtWidgets import QSplashScreen, QApplication
from PySide6.QtCore import Signal, Qt, QRect
from PySide6.QtGui import QPixmap, QPainter, QColor, QFont, QFontMetrics
import os

class AetherSplashScreen(QSplashScreen):
    splash_finished = Signal()

    def __init__(self):
        super().__init__()
        self.setup_splash_screen()

    def setup_splash_screen(self):
        """Setup the splash screen with logo and styling."""
        # Load the transparent logo
        logo_path = os.path.join(os.path.dirname(__file__), "..", "logo", "Aether_logo.png")

        if os.path.exists(logo_path):
            # Load the transparent PNG
            logo_pixmap = QPixmap(logo_path)

            # Create a splash screen pixmap with proper size
            splash_width = 400
            splash_height = 250

            # Create the base pixmap for the splash screen - FULLY TRANSPARENT
            splash_pixmap = QPixmap(splash_width, splash_height)
            splash_pixmap.fill(Qt.transparent)  # Fully transparent background

            # Create painter to draw on the splash pixmap
            painter = QPainter(splash_pixmap)
            painter.setRenderHint(QPainter.Antialiasing)

            # Calculate logo position (centered)
            logo_width = min(350, logo_pixmap.width())
            logo_height = min(200, logo_pixmap.height())
            scaled_logo = logo_pixmap.scaled(logo_width, logo_height, Qt.KeepAspectRatio, Qt.SmoothTransformation)

            logo_x = (splash_width - scaled_logo.width()) // 2
            logo_y = (splash_height - scaled_logo.height()) // 2  # Center vertically

            # Draw the logo
            painter.drawPixmap(logo_x, logo_y, scaled_logo)

            painter.end()

            # Set the splash screen pixmap
            self.setPixmap(splash_pixmap)

            # Set window attributes for transparency
            self.setAttribute(Qt.WA_TranslucentBackground, True)
            self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint | Qt.Tool)
        else:
            # Fallback if logo not found
            fallback_pixmap = QPixmap(400, 200)
            fallback_pixmap.fill(Qt.transparent)
            self.setPixmap(fallback_pixmap)
            self.setAttribute(Qt.WA_TranslucentBackground, True)
            self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint | Qt.Tool)

    def show_splash(self):
        """Show the splash screen centered on the primary screen."""
        # Get the primary screen geometry
        primary_screen = QApplication.primaryScreen()
        screen_geometry = primary_screen.geometry()

        # Calculate center position
        splash_size = self.pixmap().size()
        center_x = screen_geometry.x() + (screen_geometry.width() - splash_size.width()) // 2
        center_y = screen_geometry.y() + (screen_geometry.height() - splash_size.height()) // 2

        # Move splash screen to center
        self.move(center_x, center_y)

        # Show the splash screen
        self.show()

        # Simulate loading and emit finished signal
        from PySide6.QtCore import QTimer
        QTimer.singleShot(3000, self.splash_finished.emit)  # 3 second splash
