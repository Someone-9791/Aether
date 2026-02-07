@echo off
REM Aether - Hardware Monitoring Application Launcher

REM Store current directory and script location
set "CURRENT_DIR=%CD%"
set "SCRIPT_DIR=%~dp0"

REM Navigate to the project root (tools folder is in project root)
cd /d "%SCRIPT_DIR%.."

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not available in PATH
    echo Please install Python and add it to your system PATH
    pause
    goto :end
)

REM Check if the main application file exists
if not exist "src\aether\main.py" (
    echo Error: Aether application not found at src\aether\main.py
    echo Current directory: %CD%
    pause
    goto :end
)

REM Navigate to the source directory and run the application
cd src\aether
echo Launching Aether...
python main.py

REM If error occurred, show message
if errorlevel 1 (
    echo.
    echo Aether exited with an error.
    pause
)

REM Return to original directory
:end
cd /d "%CURRENT_DIR%"