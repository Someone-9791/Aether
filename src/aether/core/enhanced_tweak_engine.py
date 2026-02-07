"""
Enhanced Tweak Engine for Aether
Supports multiple tweak types from FOSS Windows debloating scripts
"""

import subprocess
import logging
import json
import time
from typing import Dict, Any, List, Optional, Callable
import tempfile
import os
from dataclasses import dataclass
from enum import Enum
import winreg
import ctypes

# Windows-specific imports for hiding console windows
import sys
if sys.platform == "win32":
    import ctypes


class TweakStatus(Enum):
    """Status of tweak execution."""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class TweakResult:
    """Result of tweak execution."""
    status: TweakStatus
    output: str = ""
    error: str = ""
    exit_code: int = 0
    duration: float = 0.0


class EnhancedTweakEngine:
    """
    Enhanced PowerShell and Registry tweak execution engine.
    Supports multiple tweak types from FOSS Windows debloating scripts.
    """

    def __init__(self):
        """Initialize the enhanced tweak engine."""
        self.logger = logging.getLogger(__name__)
        self.is_admin = self._check_admin_privileges()
        self.execution_history = []

        # Registry hive mappings
        self.registry_hives = {
            'HKLM': winreg.HKEY_LOCAL_MACHINE,
            'HKCU': winreg.HKEY_CURRENT_USER,
            'HKU': winreg.HKEY_USERS,
            'HKCR': winreg.HKEY_CLASSES_ROOT,
            'HKCC': winreg.HKEY_CURRENT_CONFIG
        }

    def _check_admin_privileges(self) -> bool:
        """Check if running with administrator privileges."""
        try:
            return ctypes.windll.shell32.IsUserAnAdmin() != 0
        except Exception as e:
            self.logger.warning(f"Could not check admin privileges: {e}")
            return False

    def execute_tweak(self, tweak_data: Dict[str, Any],
                     progress_callback: Optional[Callable] = None) -> TweakResult:
        """
        Execute a tweak based on its type and configuration.

        Args:
            tweak_data: Dictionary containing tweak configuration
            progress_callback: Optional callback for progress updates

        Returns:
            TweakResult with execution details
        """
        tweak_id = tweak_data.get('id', 'unknown')
        tweak_type = tweak_data.get('type', 'powershell_script')

        start_time = time.time()
        result = TweakResult(status=TweakStatus.RUNNING)

        try:
            if progress_callback:
                progress_callback(f"Executing tweak: {tweak_data.get('name', tweak_id)}")

            # Route to appropriate execution method based on type
            if tweak_type == 'registry':
                result = self._execute_registry_tweak(tweak_data)
            elif tweak_type == 'service':
                result = self._execute_service_tweak(tweak_data)
            elif tweak_type == 'powershell_script':
                powershell_code = tweak_data.get('powershell_code', '')
                result = self._execute_powershell_tweak(tweak_id, powershell_code)
            elif tweak_type == 'powershell_function':
                powershell_code = tweak_data.get('powershell_code', '')
                result = self._execute_powershell_tweak(tweak_id, powershell_code)
            elif tweak_type == 'mixed':
                result = self._execute_mixed_tweak(tweak_data)
            else:
                result.status = TweakStatus.FAILED
                result.error = f"Unsupported tweak type: {tweak_type}"

        except Exception as e:
            result.status = TweakStatus.FAILED
            result.error = str(e)
            self.logger.error(f"Error executing tweak {tweak_id}: {e}")

        result.duration = time.time() - start_time

        # Store in execution history
        self.execution_history.append({
            'tweak_id': tweak_id,
            'status': result.status.value,
            'timestamp': start_time,
            'duration': result.duration
        })

        return result

    def _execute_registry_tweak(self, tweak_data: Dict[str, Any]) -> TweakResult:
        """Execute a registry-based tweak."""
        result = TweakResult(status=TweakStatus.RUNNING)
        config = tweak_data.get('config', {})

        try:
            registry_entries = config.get('registry', [])
            if not registry_entries:
                result.status = TweakStatus.SKIPPED
                result.output = "No registry entries to process"
                return result

            success_count = 0
            for entry in registry_entries:
                try:
                    self._set_registry_value(entry)
                    success_count += 1
                except Exception as e:
                    result.error += f"Failed to set {entry.get('Path', 'Unknown')}\\{entry.get('Name', 'Unknown')}: {e}\n"

            if success_count > 0:
                result.status = TweakStatus.SUCCESS
                result.output = f"Successfully set {success_count} registry values"
            else:
                result.status = TweakStatus.FAILED
                result.error = "Failed to set any registry values"

        except Exception as e:
            result.status = TweakStatus.FAILED
            result.error = str(e)

        return result

    def _execute_service_tweak(self, tweak_data: Dict[str, Any]) -> TweakResult:
        """Execute a service-based tweak."""
        result = TweakResult(status=TweakStatus.RUNNING)
        config = tweak_data.get('config', {})

        try:
            service_entries = config.get('service', [])
            if not service_entries:
                result.status = TweakStatus.SKIPPED
                result.output = "No service entries to process"
                return result

            success_count = 0
            for entry in service_entries:
                try:
                    self._set_service_startup(entry)
                    success_count += 1
                except Exception as e:
                    result.error += f"Failed to set service {entry.get('Name', 'Unknown')}: {e}\n"

            if success_count > 0:
                result.status = TweakStatus.SUCCESS
                result.output = f"Successfully configured {success_count} services"
            else:
                result.status = TweakStatus.FAILED
                result.error = "Failed to configure any services"

        except Exception as e:
            result.status = TweakStatus.FAILED
            result.error = str(e)

        return result

    def _execute_mixed_tweak(self, tweak_data: Dict[str, Any]) -> TweakResult:
        """Execute a mixed-type tweak (registry + service + script)."""
        result = TweakResult(status=TweakStatus.RUNNING)
        config = tweak_data.get('config', {})

        try:
            # Execute registry changes first
            if 'registry' in config:
                registry_result = self._execute_registry_tweak({'config': config})
                if registry_result.status == TweakStatus.FAILED:
                    result.error += f"Registry: {registry_result.error}\n"

            # Execute service changes
            if 'service' in config:
                service_result = self._execute_service_tweak({'config': config})
                if service_result.status == TweakStatus.FAILED:
                    result.error += f"Service: {service_result.error}\n"

            # Execute PowerShell scripts
            if 'InvokeScript' in config:
                for script in config['InvokeScript']:
                    script_result = self._execute_powershell_tweak(
                        tweak_data.get('id', 'mixed'),
                        script
                    )
                    if script_result.status == TweakStatus.FAILED:
                        result.error += f"Script: {script_result.error}\n"

            # Determine overall status
            if result.error:
                result.status = TweakStatus.FAILED
            else:
                result.status = TweakStatus.SUCCESS
                result.output = "Mixed tweak executed successfully"

        except Exception as e:
            result.status = TweakStatus.FAILED
            result.error = str(e)

        return result

    def _execute_powershell_tweak(self, tweak_id: str, powershell_code: str) -> TweakResult:
        """
        Execute a PowerShell-based tweak.

        Args:
            tweak_id: Unique identifier for the tweak
            powershell_code: PowerShell code to execute

        Returns:
            TweakResult with execution details
        """
        result = TweakResult(status=TweakStatus.RUNNING)

        try:
            # Create temporary script file with proper UTF-8 encoding
            with tempfile.NamedTemporaryFile(mode='w', suffix='.ps1', delete=False, encoding='utf-8') as temp_file:
                # Add error handling wrapper
                wrapped_code = self._wrap_powershell_code(powershell_code)
                temp_file.write(wrapped_code)
                temp_script = temp_file.name

            try:
                # Execute PowerShell script with maximum hiding
                pwsh_cmd = [
                    'pwsh.exe',
                    '-ExecutionPolicy', 'Bypass',
                    '-NoProfile',
                    '-WindowStyle', 'Hidden',
                    '-NonInteractive',
                    '-NoLogo',
                    '-Command', f'& "{temp_script}"'
                ]

                fallback_cmd = [
                    'powershell.exe',
                    '-ExecutionPolicy', 'Bypass',
                    '-NoProfile',
                    '-WindowStyle', 'Hidden',
                    '-NonInteractive',
                    '-NoLogo',
                    '-Command', f'& "{temp_script}"'
                ]

                if not self.is_admin:
                    self.logger.warning(f"Executing tweak {tweak_id} without admin privileges")

                # Try PowerShell Core first, fallback to Windows PowerShell
                try:
                    process = subprocess.run(
                        pwsh_cmd,
                        capture_output=True,
                        text=True,
                        encoding='utf-8',
                        timeout=300  # 5 minute timeout
                    )
                except (FileNotFoundError, subprocess.SubprocessError):
                    process = subprocess.run(
                        fallback_cmd,
                        capture_output=True,
                        text=True,
                        encoding='utf-8',
                        timeout=300
                    )

                result.exit_code = process.returncode
                result.output = process.stdout
                result.error = process.stderr

                # Parse result
                if result.exit_code == 0:
                    result.status = TweakStatus.SUCCESS
                else:
                    result.status = TweakStatus.FAILED

            finally:
                # Clean up temporary file
                try:
                    os.unlink(temp_script)
                except Exception:
                    pass  # Ignore cleanup errors

        except subprocess.TimeoutExpired:
            result.status = TweakStatus.FAILED
            result.error = "Tweak execution timed out after 5 minutes"
        except Exception as e:
            result.status = TweakStatus.FAILED
            result.error = str(e)

        return result

    def _set_registry_value(self, entry: Dict[str, Any]):
        """Set a registry value."""
        path = entry.get('Path', '')
        name = entry.get('Name', '')
        value_type = entry.get('Type', 'DWord')
        value = entry.get('Value', '')

        # Parse registry path
        if '\\' not in path:
            raise ValueError(f"Invalid registry path: {path}")

        hive_name, key_path = path.split('\\', 1)
        hive = self.registry_hives.get(hive_name.upper())

        if not hive:
            raise ValueError(f"Unknown registry hive: {hive_name}")

        # Convert value type
        if value_type.upper() == 'DWORD':
            value_type_code = winreg.REG_DWORD
            value = int(value)
        elif value_type.upper() == 'STRING':
            value_type_code = winreg.REG_SZ
        elif value_type.upper() == 'QWORD':
            value_type_code = winreg.REG_QWORD
            value = int(value)
        else:
            value_type_code = winreg.REG_SZ

        # Set the registry value
        try:
            with winreg.OpenKey(hive, key_path, 0, winreg.KEY_SET_VALUE) as key:
                winreg.SetValueEx(key, name, 0, value_type_code, value)
        except FileNotFoundError:
            # Key doesn't exist, create it
            with winreg.CreateKey(hive, key_path) as key:
                winreg.SetValueEx(key, name, 0, value_type_code, value)

    def _set_service_startup(self, entry: Dict[str, Any]):
        """Set a service startup type."""
        service_name = entry.get('Name', '')
        startup_type = entry.get('StartupType', '')

        if not service_name or not startup_type:
            raise ValueError(f"Invalid service entry: {entry}")

        # Map startup types to sc.exe parameters
        startup_map = {
            'Automatic': 'auto',
            'AutomaticDelayedStart': 'delayed-auto',
            'Manual': 'demand',
            'Disabled': 'disabled'
        }

        sc_param = startup_map.get(startup_type)
        if not sc_param:
            raise ValueError(f"Unknown startup type: {startup_type}")

        # Use sc.exe to configure the service
        cmd = ['sc.exe', 'config', service_name, f'start= {sc_param}']
        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode != 0:
            raise Exception(f"Failed to configure service {service_name}: {result.stderr}")

    def _wrap_powershell_code(self, code: str) -> str:
        """
        Wrap PowerShell code with error handling and safety checks.
        Includes helper functions from 3rd party tools for compatibility.

        Args:
            code: Raw PowerShell code

        Returns:
            Wrapped PowerShell code with error handling and helper functions
        """
        # Import helper functions
        try:
            from .tweak_helpers import get_powershell_helpers
            helpers = get_powershell_helpers()
        except ImportError:
            helpers = ""
        
        # Clean up Unicode characters that might cause encoding issues
        cleaned_code = code.replace('✅', '[SUCCESS]').replace('❌', '[FAILED]').replace('⚠️', '[WARNING]')
        
        # Remove Import-Module calls that reference external modules (they're now built-in)
        import re
        cleaned_code = re.sub(r'Import-Module\s+-DisableNameChecking\s+\$PSScriptRoot.*?\.psm1', '# Module imported via Aether helpers', cleaned_code)

        wrapper = f'''
# ============================================
# Aether Tweak Execution Wrapper
# ============================================

{helpers}

# Check if running as administrator
$currentPrincipal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
$script:isAdmin = $currentPrincipal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $script:isAdmin) {{
    Write-Warning "Not running as administrator. Some tweaks may not work properly."
}}

try {{
    # Execute the actual tweak code
    {cleaned_code}

    Write-Host "SUCCESS: Tweak executed successfully"
    exit 0

}} catch {{
    Write-Error "FAILED: $($_.Exception.Message)"
    Write-Host "STACK_TRACE: $($_.ScriptStackTrace)"
    exit 1
}}
'''
        return wrapper

    def load_tweaks_from_database(self, database_path: str) -> List[Dict[str, Any]]:
        """Load tweaks from the enhanced database."""
        try:
            with open(database_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return data.get('tweaks', [])
        except Exception as e:
            self.logger.error(f"Failed to load tweak database: {e}")
            return []

    def get_tweaks_by_category(self, category: str) -> List[Dict[str, Any]]:
        """Get all tweaks for a specific category."""
        # This would need the database loaded first
        # For now, return empty list
        return []

    def validate_tweak(self, tweak_data: Dict[str, Any]) -> bool:
        """Validate that a tweak has all required fields."""
        required_fields = ['id', 'name', 'category', 'type']
        return all(field in tweak_data for field in required_fields)