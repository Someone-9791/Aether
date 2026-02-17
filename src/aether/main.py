"""
Aether - Advanced Hardware Monitoring Application
Main entry point for the application.
"""

import sys
import ctypes
from pathlib import Path

# Add the project root to the path for imports
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def is_admin():
    """Check if the current process has administrator privileges."""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False

def run_as_admin():
    """Restart the application with administrator privileges."""
    try:
        # Get the current script path
        script_path = str(Path(sys.argv[0]).resolve())
        python_exe = sys.executable
        
        # Build parameters - just the script path for now
        params = f'"{script_path}"'
        
        # Add any additional command line arguments
        if len(sys.argv) > 1:
            params += ' ' + ' '.join(f'"{arg}"' for arg in sys.argv[1:])
        
        # Request elevation using ShellExecuteW
        # Parameters: hwnd, operation, file, parameters, directory, show_cmd
        ret = ctypes.windll.shell32.ShellExecuteW(
            None,           # hwnd
            "runas",        # operation
            python_exe,     # file to execute
            params,         # parameters
            str(Path(script_path).parent),  # working directory
            1               # show_cmd (SW_SHOWNORMAL)
        )
        
        if ret > 32:  # Success
            sys.exit(0)
        else:
            # User cancelled UAC or elevation failed
            print(f"Elevation failed with code: {ret}")
            sys.exit(1)
            
    except Exception as e:
        print(f"Elevation error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

def main():
    """Main application entry point."""
    # Setup error logging to file so we can debug elevated process
    import logging
    log_file = Path(__file__).parent.parent.parent / "logs" / "aether_startup.log"
    log_file.parent.mkdir(exist_ok=True)
    logging.basicConfig(
        filename=str(log_file),
        level=logging.DEBUG,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    logging.info("=== Aether Starting ===")
    logging.info(f"Admin check: is_admin={is_admin()}")
    logging.info(f"Arguments: {sys.argv}")
    
    # Check for administrator privileges first - skip if launched with --no-admin-check
    if "--no-admin-check" not in sys.argv and not is_admin():
        logging.info("Not admin - requesting elevation")
        run_as_admin()
        return  # This won't be reached if elevation succeeds
    
    logging.info("Proceeding with application launch (admin privileges confirmed or bypassed)")
    
    try:
        logging.info("Starting Qt application")
        # Import Qt
        from PySide6.QtWidgets import QApplication
        from PySide6.QtGui import QIcon, QPixmap
        logging.info("Qt imported successfully")
        
        # Import our modules using correct relative imports
        from core.unified_monitor import UnifiedHardwareMonitor
        from ui.main_window import MainWindow
        from ui.splash_screen import AetherSplashScreen
        # Import logging
        from core.logger import log_info, log_warning, log_error
        logging.info("All modules imported successfully")
        
        # Create the application
        app = QApplication(sys.argv)
        app.setApplicationName("Aether")
        app.setApplicationVersion("1.0.0")
        # Set application icon for taskbar and process
        icon_path = Path(__file__).parent.parent.parent / "assets" / "images" / "Aether_logo.png"
        if icon_path.exists():
            app_icon = QIcon(QPixmap(str(icon_path)))
            app.setWindowIcon(app_icon)
            
        # Create splash screen
        splash = AetherSplashScreen()
        
        # Show splash screen first
        splash.show_splash()
        app.processEvents()  # Process events to ensure splash appears
        
        # Create components (this can happen while splash is showing)
        hardware_monitor = UnifiedHardwareMonitor()
        
        # Create main window but don't show it yet
        main_window = MainWindow(hardware_monitor)
        
        # Start deferred hardware cache initialization in background (non-blocking)
        hardware_monitor.start_deferred_initialization()
        
        # Signal splash that loading is complete
        splash.finish_loading()
        
        # Connect splash finished signal to show main window
        def show_main_window():
            splash.finish(main_window)  # Close splash when showing main window
            main_window.show()
            main_window.raise_()
            main_window.activateWindow()
        
        splash.splash_finished.connect(show_main_window)

        # Start the application event loop
        exit_code = app.exec()

        # Ensure cleanup happens even if app crashes
        try:
            hardware_monitor.cleanup()
        except Exception as e:
            logging.error(f"Error during hardware monitor cleanup: {e}")
        # Clean up other resources if needed
        try:
            main_window.close()
        except Exception as e:
            logging.error(f"Error during window cleanup: {e}")

        return exit_code
    except ImportError as e:
        # Silent error handling - could log to file instead
        print(f"Import Error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    except Exception as e:
        # Silent error handling - could log to file instead
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
