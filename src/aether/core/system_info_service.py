"""
SystemInfoService — Single source of truth for static system information.

Queries real hardware/OS data once, caches it, and exposes it cleanly.
No hardcoded fallbacks — if a value cannot be determined, returns "Unavailable".
"""

import platform
import logging
import threading
from typing import Dict, Any, Optional

logger = logging.getLogger("aether")

_UNAVAILABLE = "Unavailable"


class SystemInfoService:
    """
    Collects and caches static system information (things that don't change
    at runtime): OS edition, CPU model, motherboard, BIOS, etc.

    Thread-safe.  Call ``refresh()`` to force re-query (e.g. after a BIOS
    flash — unlikely, but the API supports it).
    """

    _instance: Optional["SystemInfoService"] = None
    _lock = threading.Lock()

    # ── singleton ──────────────────────────────────────────────
    @classmethod
    def get_instance(cls) -> "SystemInfoService":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    def __init__(self) -> None:
        self._data: Dict[str, Any] = {}
        self._initialised = False
        self._query_lock = threading.Lock()

    # ── public API ─────────────────────────────────────────────
    def ensure_initialised(self) -> None:
        """Lazy-init: run the first query if not done yet."""
        if not self._initialised:
            self.refresh()

    def refresh(self) -> None:
        """Re-query all static system info."""
        with self._query_lock:
            self._data = self._collect_all()
            self._initialised = True

    def get(self, key: str, default: str = _UNAVAILABLE) -> Any:
        self.ensure_initialised()
        return self._data.get(key, default)

    def get_all(self) -> Dict[str, Any]:
        self.ensure_initialised()
        return dict(self._data)

    # ── internal collection ────────────────────────────────────
    def _collect_all(self) -> Dict[str, Any]:
        data: Dict[str, Any] = {}
        data.update(self._collect_os())
        data.update(self._collect_cpu())
        data.update(self._collect_motherboard())
        data.update(self._collect_bios())
        data.update(self._collect_ram_info())
        data.update(self._collect_gpu_names())
        return data

    # ── OS info ────────────────────────────────────────────────
    def _collect_os(self) -> Dict[str, str]:
        info: Dict[str, str] = {}
        try:
            info["os_platform"] = platform.system()           # 'Windows'
            info["os_release"] = platform.release()           # '10', '11'
            info["os_version"] = platform.version()           # '10.0.22631'
            info["os_architecture"] = platform.machine()      # 'AMD64'
        except Exception:
            pass

        # Windows-specific: read from registry for accurate edition
        info["os_name"] = self._get_windows_full_name()
        info["os_build"] = self._get_windows_build()
        return {k: v for k, v in info.items() if v}

    @staticmethod
    def _get_windows_full_name() -> str:
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                                r"SOFTWARE\Microsoft\Windows NT\CurrentVersion") as key:
                product = winreg.QueryValueEx(key, "ProductName")[0]
                display = ""
                try:
                    display = winreg.QueryValueEx(key, "DisplayVersion")[0]
                except FileNotFoundError:
                    pass
                return f"{product} {display}".strip()
        except Exception:
            return _UNAVAILABLE

    @staticmethod
    def _get_windows_build() -> str:
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                                r"SOFTWARE\Microsoft\Windows NT\CurrentVersion") as key:
                build = winreg.QueryValueEx(key, "CurrentBuildNumber")[0]
                ubr = ""
                try:
                    ubr = str(winreg.QueryValueEx(key, "UBR")[0])
                except FileNotFoundError:
                    pass
                return f"{build}.{ubr}" if ubr else build
        except Exception:
            return _UNAVAILABLE

    # ── CPU ────────────────────────────────────────────────────
    def _collect_cpu(self) -> Dict[str, Any]:
        info: Dict[str, Any] = {}
        # Try WMI first (most accurate for CPU name)
        try:
            import wmi as _wmi
            c = _wmi.WMI()
            for proc in c.Win32_Processor():
                info["cpu_name"] = (proc.Name or "").strip() or _UNAVAILABLE
                info["cpu_cores"] = proc.NumberOfCores
                info["cpu_threads"] = proc.NumberOfLogicalProcessors
                info["cpu_max_clock_mhz"] = proc.MaxClockSpeed
                break
        except Exception:
            pass

        # Fallback — psutil for core/thread count
        if "cpu_cores" not in info:
            try:
                import psutil
                info.setdefault("cpu_cores", psutil.cpu_count(logical=False))
                info.setdefault("cpu_threads", psutil.cpu_count(logical=True))
            except Exception:
                pass

        # Fallback — registry for CPU name
        if "cpu_name" not in info or info["cpu_name"] == _UNAVAILABLE:
            try:
                import winreg
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                                    r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as key:
                    info["cpu_name"] = winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
            except Exception:
                info.setdefault("cpu_name", _UNAVAILABLE)

        return info

    # ── Motherboard / System ───────────────────────────────────
    def _collect_motherboard(self) -> Dict[str, str]:
        info: Dict[str, str] = {}
        try:
            import wmi as _wmi
            c = _wmi.WMI()
            for bb in c.Win32_BaseBoard():
                info["mobo_manufacturer"] = (bb.Manufacturer or "").strip() or _UNAVAILABLE
                info["mobo_product"] = (bb.Product or "").strip() or _UNAVAILABLE
                break
            for cs in c.Win32_ComputerSystem():
                info["system_manufacturer"] = (cs.Manufacturer or "").strip() or _UNAVAILABLE
                info["system_model"] = (cs.Model or "").strip() or _UNAVAILABLE
                break
        except Exception:
            info.setdefault("mobo_manufacturer", _UNAVAILABLE)
            info.setdefault("mobo_product", _UNAVAILABLE)
            info.setdefault("system_manufacturer", _UNAVAILABLE)
            info.setdefault("system_model", _UNAVAILABLE)
        return info

    # ── BIOS ───────────────────────────────────────────────────
    def _collect_bios(self) -> Dict[str, str]:
        info: Dict[str, str] = {}
        try:
            import wmi as _wmi
            c = _wmi.WMI()
            for bios in c.Win32_BIOS():
                info["bios_manufacturer"] = (bios.Manufacturer or "").strip() or _UNAVAILABLE
                info["bios_version"] = (bios.SMBIOSBIOSVersion or "").strip() or _UNAVAILABLE
                rd = bios.ReleaseDate
                info["bios_date"] = f"{rd[:4]}-{rd[4:6]}-{rd[6:8]}" if rd and len(rd) >= 8 else _UNAVAILABLE
                break
        except Exception:
            info.setdefault("bios_manufacturer", _UNAVAILABLE)
            info.setdefault("bios_version", _UNAVAILABLE)
            info.setdefault("bios_date", _UNAVAILABLE)
        return info

    # ── RAM (static: total, slots, speed) ──────────────────────
    def _collect_ram_info(self) -> Dict[str, Any]:
        info: Dict[str, Any] = {}
        try:
            import psutil
            info["ram_total_gb"] = round(psutil.virtual_memory().total / (1024 ** 3), 1)
        except Exception:
            info["ram_total_gb"] = _UNAVAILABLE

        try:
            import wmi as _wmi
            c = _wmi.WMI()
            sticks = list(c.Win32_PhysicalMemory())
            info["ram_slots_used"] = len(sticks)
            speeds = [s.Speed for s in sticks if s.Speed]
            info["ram_speed_mhz"] = speeds[0] if speeds else _UNAVAILABLE
        except Exception:
            pass
        return info

    # ── GPU names (static) ─────────────────────────────────────
    def _collect_gpu_names(self) -> Dict[str, Any]:
        names: list[str] = []
        try:
            import wmi as _wmi
            c = _wmi.WMI()
            for vc in c.Win32_VideoController():
                if vc.Name:
                    names.append(vc.Name.strip())
        except Exception:
            pass
        return {"gpu_names": names if names else [_UNAVAILABLE]}
