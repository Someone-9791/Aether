
import winreg
from typing import Dict, Any, Tuple

class DirectRegistryTweaker:
    def __init__(self):
        pass

    def apply_registry_tweak(self, tweak_data):
        tweak_id = tweak_data.get('id', '')
        if tweak_id == 'ctt_ah':
            # Disable Activity History
            try:
                key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Policies\Microsoft\Windows\System", 0, winreg.KEY_SET_VALUE)
                winreg.SetValueEx(key, "EnableActivityFeed", 0, winreg.REG_DWORD, 0)
                winreg.CloseKey(key)
                return True
            except Exception:
                return False
        elif tweak_id == 'ctt_hiber':
            # Disable Hibernation
            import subprocess
            try:
                subprocess.run(["powercfg", "/hibernate", "off"], check=True)
                return True
            except Exception:
                return False
        return False

    def revert_registry_tweak(self, tweak_data):
        tweak_id = tweak_data.get('id', '')
        if tweak_id == 'ctt_ah':
            # Enable Activity History
            try:
                key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Policies\Microsoft\Windows\System", 0, winreg.KEY_SET_VALUE)
                winreg.SetValueEx(key, "EnableActivityFeed", 0, winreg.REG_DWORD, 1)
                winreg.CloseKey(key)
                return True
            except Exception:
                return False
        elif tweak_id == 'ctt_hiber':
            # Enable Hibernation
            import subprocess
            try:
                subprocess.run(["powercfg", "/hibernate", "on"], check=True)
                return True
            except Exception:
                return False
        return False

        # Implement registry revert logic here
        try:
            from core.logger import log_info, log_warning, log_error
        except ImportError:
            def log_info(msg): pass
            def log_warning(msg): pass
            def log_error(msg): pass


class DirectRegistryTweaker:
    """Direct registry manipulation for common tweaks without PowerShell."""
    
    def __init__(self):
        self.applied_tweaks = set()
    
    def apply_registry_tweak(self, tweak_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Apply a tweak using direct registry manipulation."""
        tweak_id = tweak_data.get('id', '')
        
        # Known registry tweaks that can be applied directly
        registry_tweaks = {
            'ctt_ah': self._disable_activity_history,
            'ctt_hiber': self._disable_hibernation,
            'disable_telemetry': self._disable_telemetry,
            'disable_cortana': self._disable_cortana,
        }
        
        if tweak_id in registry_tweaks:
            try:
                success = registry_tweaks[tweak_id]()
                if success:
                    self.applied_tweaks.add(tweak_id)
                    return True, f"✅ {tweak_data.get('title', 'Tweak')} applied successfully (direct registry)"
                else:
                    return False, f"❌ Failed to apply {tweak_data.get('title', 'tweak')}"
            except Exception as e:
                return False, f"❌ Registry error: {str(e)}"
        else:
            return False, f"❌ {tweak_id} not supported by direct registry method"
    
    def revert_registry_tweak(self, tweak_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Revert a tweak using direct registry manipulation."""
        tweak_id = tweak_data.get('id', '')
        
        # Known registry tweak reversions
        revert_tweaks = {
            'ctt_ah': self._enable_activity_history,
            'ctt_hiber': self._enable_hibernation,
            'disable_telemetry': self._enable_telemetry,
            'disable_cortana': self._enable_cortana,
        }
        
        if tweak_id in revert_tweaks:
            try:
                success = revert_tweaks[tweak_id]()
                if success:
                    self.applied_tweaks.discard(tweak_id)
                    return True, f"✅ {tweak_data.get('title', 'Tweak')} reverted successfully (direct registry)"
                else:
                    return False, f"❌ Failed to revert {tweak_data.get('title', 'tweak')}"
            except Exception as e:
                return False, f"❌ Registry error: {str(e)}"
        else:
            return False, f"❌ {tweak_id} revert not supported by direct registry method"
    
    def check_tweak_applied(self, tweak_data: Dict[str, Any]) -> bool:
        """Check if a tweak is currently applied using direct registry reads."""
        tweak_id = tweak_data.get('id', '')
        
        check_functions = {
            'ctt_ah': self._check_activity_history_disabled,
            'ctt_hiber': self._check_hibernation_disabled,
            'disable_telemetry': self._check_telemetry_disabled,
            'disable_cortana': self._check_cortana_disabled,
        }
        
        if tweak_id in check_functions:
            try:
                return check_functions[tweak_id]()
            except Exception:
                return False
        else:
            return tweak_id in self.applied_tweaks
    
    # Registry manipulation functions for specific tweaks
    
    def _disable_activity_history(self) -> bool:
        """Disable Activity History via direct registry."""
        try:
            # HKLM\SOFTWARE\Policies\Microsoft\Windows\System
            with winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, 
                                r"SOFTWARE\Policies\Microsoft\Windows\System") as key:
                winreg.SetValueEx(key, "EnableActivityFeed", 0, winreg.REG_DWORD, 0)
            
            # HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\ActivityFeed\Settings
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, 
                                r"SOFTWARE\Microsoft\Windows\CurrentVersion\ActivityFeed\Settings") as key:
                winreg.SetValueEx(key, "EnableActivityFeed", 0, winreg.REG_DWORD, 0)
            
            return True
        except Exception:
            return False
    
    def _enable_activity_history(self) -> bool:
        """Enable Activity History via direct registry."""
        try:
            # Remove the policy restriction
            try:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                                  r"SOFTWARE\Policies\Microsoft\Windows\System", 
                                  0, winreg.KEY_SET_VALUE) as key:
                    winreg.DeleteValue(key, "EnableActivityFeed")
            except FileNotFoundError:
                pass  # Key doesn't exist, that's fine
            
            # Enable in user settings
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, 
                                r"SOFTWARE\Microsoft\Windows\CurrentVersion\ActivityFeed\Settings") as key:
                winreg.SetValueEx(key, "EnableActivityFeed", 0, winreg.REG_DWORD, 1)
            
            return True
        except Exception:
            return False
    
    def _check_activity_history_disabled(self) -> bool:
        """Check if Activity History is disabled."""
        try:
            # Check HKLM policy
            try:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                                  r"SOFTWARE\Policies\Microsoft\Windows\System") as key:
                    value, _ = winreg.QueryValueEx(key, "EnableActivityFeed")
                    if value == 0:
                        return True
            except FileNotFoundError:
                pass
            
            # Check HKCU setting
            try:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 
                                  r"SOFTWARE\Microsoft\Windows\CurrentVersion\ActivityFeed\Settings") as key:
                    value, _ = winreg.QueryValueEx(key, "EnableActivityFeed")
                    return value == 0
            except FileNotFoundError:
                pass
            
            return False
        except Exception:
            return False
    
    def _disable_hibernation(self) -> bool:
        """Disable hibernation via direct registry."""
        try:
            # Set hibernation-related registry values
            with winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, 
                                r"SYSTEM\CurrentControlSet\Control\Power") as key:
                winreg.SetValueEx(key, "HibernateEnabled", 0, winreg.REG_DWORD, 0)
            
            # Disable fast startup as well (same as hibernation for boot)
            with winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, 
                                r"SYSTEM\CurrentControlSet\Control\Session Manager\Power") as key:
                winreg.SetValueEx(key, "HiberbootEnabled", 0, winreg.REG_DWORD, 0)
            
            return True
        except Exception:
            return False
    
    def _enable_hibernation(self) -> bool:
        """Enable hibernation via direct registry."""
        try:
            with winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, 
                                r"SYSTEM\CurrentControlSet\Control\Power") as key:
                winreg.SetValueEx(key, "HibernateEnabled", 0, winreg.REG_DWORD, 1)
            
            with winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, 
                                r"SYSTEM\CurrentControlSet\Control\Session Manager\Power") as key:
                winreg.SetValueEx(key, "HiberbootEnabled", 0, winreg.REG_DWORD, 1)
            
            return True
        except Exception:
            return False
    
    def _check_hibernation_disabled(self) -> bool:
        """Check if hibernation is disabled."""
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                              r"SYSTEM\CurrentControlSet\Control\Power") as key:
                value, _ = winreg.QueryValueEx(key, "HibernateEnabled")
                return value == 0
        except FileNotFoundError:
            return False
        except Exception:
            return False
    
    def _disable_telemetry(self) -> bool:
        """Disable telemetry via direct registry."""
        try:
            # Set telemetry to minimum
            with winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, 
                                r"SOFTWARE\Policies\Microsoft\Windows\DataCollection") as key:
                winreg.SetValueEx(key, "AllowTelemetry", 0, winreg.REG_DWORD, 0)
            
            return True
        except Exception:
            return False
    
    def _enable_telemetry(self) -> bool:
        """Enable telemetry via direct registry."""
        try:
            with winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, 
                                r"SOFTWARE\Policies\Microsoft\Windows\DataCollection") as key:
                winreg.SetValueEx(key, "AllowTelemetry", 0, winreg.REG_DWORD, 1)
            
            return True
        except Exception:
            return False
    
    def _check_telemetry_disabled(self) -> bool:
        """Check if telemetry is disabled."""
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                              r"SOFTWARE\Policies\Microsoft\Windows\DataCollection") as key:
                value, _ = winreg.QueryValueEx(key, "AllowTelemetry")
                return value == 0
        except FileNotFoundError:
            return False
        except Exception:
            return False
    
    def _disable_cortana(self) -> bool:
        """Disable Cortana via direct registry."""
        try:
            with winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, 
                                r"SOFTWARE\Policies\Microsoft\Windows\Windows Search") as key:
                winreg.SetValueEx(key, "AllowCortana", 0, winreg.REG_DWORD, 0)
            
            return True
        except Exception:
            return False
    
    def _enable_cortana(self) -> bool:
        """Enable Cortana via direct registry."""
        try:
            with winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, 
                                r"SOFTWARE\Policies\Microsoft\Windows\Windows Search") as key:
                winreg.SetValueEx(key, "AllowCortana", 0, winreg.REG_DWORD, 1)
            
            return True
        except Exception:
            return False
    
    def _check_cortana_disabled(self) -> bool:
        """Check if Cortana is disabled."""
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                              r"SOFTWARE\Policies\Microsoft\Windows\Windows Search") as key:
                value, _ = winreg.QueryValueEx(key, "AllowCortana")
                return value == 0
        except FileNotFoundError:
            return False
        except Exception:
            return False