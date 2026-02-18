"""
HardwareMonitorService — Real-time dynamic hardware metrics.

Wraps psutil / pynvml / WMI for CPU, GPU, RAM, Storage, Network, Battery.
All values come from real system queries.  When a value cannot be obtained
the key is either absent or set to ``None`` — **never** a random number.
"""

import logging
import threading
import time
from typing import Any, Dict, List, Optional

logger = logging.getLogger("aether")

_UNAVAILABLE = "Unavailable"


class HardwareMonitorService:
    """
    Provides **dynamic** hardware telemetry (values that change every second).

    Designed to be called from a worker thread (``MetricsWorker``). Every
    public ``get_*`` method returns a plain dict with consistent keys.
    """

    _instance: Optional["HardwareMonitorService"] = None
    _lock = threading.Lock()

    @classmethod
    def get_instance(cls) -> "HardwareMonitorService":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    def __init__(self) -> None:
        self._psutil = self._try_import_psutil()
        self._pynvml = self._try_import_pynvml()
        self._wmi_conn = None
        self._wmi_lock = threading.Lock()

    # ── dependency helpers ─────────────────────────────────────
    @staticmethod
    def _try_import_psutil():
        try:
            import psutil
            return psutil
        except ImportError:
            return None

    @staticmethod
    def _try_import_pynvml():
        try:
            import pynvml
            pynvml.nvmlInit()
            return pynvml
        except Exception:
            return None

    def _get_wmi(self):
        if self._wmi_conn is None:
            with self._wmi_lock:
                if self._wmi_conn is None:
                    try:
                        import wmi as _wmi
                        self._wmi_conn = _wmi.WMI()
                    except Exception:
                        pass
        return self._wmi_conn

    # ── CPU (dynamic) ──────────────────────────────────────────
    def get_cpu_metrics(self) -> Dict[str, Any]:
        """Non-blocking CPU metrics suitable for 1 Hz polling."""
        data: Dict[str, Any] = {}
        ps = self._psutil
        if not ps:
            return data
        try:
            data["usage_percent"] = round(ps.cpu_percent(interval=None), 1)

            per_core = ps.cpu_percent(interval=None, percpu=True)
            data["per_core_usage"] = [round(v, 1) for v in per_core]

            freq = ps.cpu_freq()
            if freq:
                data["frequency_mhz"] = round(freq.current, 1)
                data["frequency_max_mhz"] = round(freq.max, 1) if freq.max else None

            data["cores"] = ps.cpu_count(logical=False)
            data["threads"] = ps.cpu_count(logical=True)
        except Exception as exc:
            logger.debug("CPU metrics error: %s", exc)
        return data

    # ── Memory (dynamic) ───────────────────────────────────────
    def get_memory_metrics(self) -> Dict[str, Any]:
        ps = self._psutil
        if not ps:
            return {}
        try:
            vm = ps.virtual_memory()
            return {
                "total_gb": round(vm.total / (1024 ** 3), 2),
                "used_gb": round(vm.used / (1024 ** 3), 2),
                "available_gb": round(vm.available / (1024 ** 3), 2),
                "used_percent": round(vm.percent, 1),
            }
        except Exception as exc:
            logger.debug("Memory metrics error: %s", exc)
            return {}

    # ── GPU (dynamic) ──────────────────────────────────────────
    def get_gpu_metrics(self) -> List[Dict[str, Any]]:
        """Return a list of GPU dicts.  NVIDIA uses pynvml; others WMI.
        Integrated GPU usage is obtained from performance counters when
        available; if not, it is reported as ``None``."""
        gpus: List[Dict[str, Any]] = []

        # NVIDIA discrete GPUs — real data via NVML
        if self._pynvml:
            try:
                count = self._pynvml.nvmlDeviceGetCount()
                for i in range(count):
                    h = self._pynvml.nvmlDeviceGetHandleByIndex(i)
                    util = self._pynvml.nvmlDeviceGetUtilizationRates(h)
                    mem = self._pynvml.nvmlDeviceGetMemoryInfo(h)
                    try:
                        temp = self._pynvml.nvmlDeviceGetTemperature(
                            h, self._pynvml.NVML_TEMPERATURE_GPU
                        )
                    except Exception:
                        temp = None
                    name_bytes = self._pynvml.nvmlDeviceGetName(h)
                    name = name_bytes.decode() if isinstance(name_bytes, bytes) else str(name_bytes)
                    gpus.append({
                        "name": name,
                        "vendor": "NVIDIA",
                        "type": "discrete",
                        "usage_percent": util.gpu,
                        "memory_total_mb": round(mem.total / (1024 ** 2)),
                        "memory_used_mb": round(mem.used / (1024 ** 2)),
                        "memory_usage_percent": round(mem.used / mem.total * 100, 1) if mem.total else 0,
                        "temperature_c": temp,
                    })
            except Exception as exc:
                logger.debug("NVML GPU error: %s", exc)

        # Non-NVIDIA / integrated GPUs via WMI
        wmi_conn = self._get_wmi()
        if wmi_conn:
            try:
                existing_names = {g["name"] for g in gpus}
                for vc in wmi_conn.Win32_VideoController():
                    if not vc.Name or vc.Name.strip() in existing_names:
                        continue
                    gpu_name = vc.Name.strip()
                    vendor = self._classify_gpu_vendor(gpu_name)
                    gpu_type = "discrete" if vendor == "NVIDIA" or (
                        vendor == "AMD" and self._is_discrete_amd(gpu_name)
                    ) else "integrated"
                    vram_bytes = int(vc.AdapterRAM) if vc.AdapterRAM else 0

                    # Real usage from perf counters (None if unavailable)
                    usage = self._query_gpu_perf_counter(gpu_name)

                    gpus.append({
                        "name": gpu_name,
                        "vendor": vendor,
                        "type": gpu_type,
                        "usage_percent": usage,
                        "memory_total_mb": round(vram_bytes / (1024 ** 2)) if vram_bytes else None,
                        "memory_used_mb": None,
                        "memory_usage_percent": None,
                        "temperature_c": None,
                    })
            except Exception as exc:
                logger.debug("WMI GPU error: %s", exc)

        return gpus

    # ── Storage (dynamic) ──────────────────────────────────────
    def get_storage_metrics(self) -> Dict[str, Any]:
        ps = self._psutil
        if not ps:
            return {"drives": []}
        drives: list = []
        try:
            for part in ps.disk_partitions(all=False):
                try:
                    usage = ps.disk_usage(part.mountpoint)
                    drives.append({
                        "device": part.device,
                        "mountpoint": part.mountpoint,
                        "fstype": part.fstype,
                        "total_gb": round(usage.total / (1024 ** 3), 2),
                        "used_gb": round(usage.used / (1024 ** 3), 2),
                        "free_gb": round(usage.free / (1024 ** 3), 2),
                        "usage_percent": round(usage.percent, 1),
                    })
                except (PermissionError, OSError):
                    continue
        except Exception as exc:
            logger.debug("Storage metrics error: %s", exc)
        return {"drives": drives}

    # ── Network (dynamic) ──────────────────────────────────────
    def get_network_metrics(self) -> Dict[str, Any]:
        ps = self._psutil
        if not ps:
            return {"interfaces": []}
        interfaces: list = []
        try:
            counters = ps.net_io_counters(pernic=True)
            addrs = ps.net_if_addrs()
            stats = ps.net_if_stats()
            for name, io in counters.items():
                if not stats.get(name, None) or not stats[name].isup:
                    continue
                interfaces.append({
                    "name": name,
                    "bytes_sent": io.bytes_sent,
                    "bytes_recv": io.bytes_recv,
                    "packets_sent": io.packets_sent,
                    "packets_recv": io.packets_recv,
                    "speed_mbps": stats[name].speed if stats.get(name) else None,
                })
        except Exception as exc:
            logger.debug("Network metrics error: %s", exc)
        return {"interfaces": interfaces}

    # ── Battery (dynamic) ──────────────────────────────────────
    def get_battery_metrics(self) -> Dict[str, Any]:
        ps = self._psutil
        if not ps:
            return {"no_battery": True}
        try:
            bat = ps.sensors_battery()
            if bat is None:
                return {"no_battery": True}
            return {
                "percent": bat.percent,
                "power_plugged": bat.power_plugged,
                "secs_left": bat.secsleft if bat.secsleft != ps.POWER_TIME_UNLIMITED else None,
            }
        except Exception:
            return {"no_battery": True}

    # ── System uptime (dynamic) ────────────────────────────────
    def get_system_uptime(self) -> Dict[str, Any]:
        ps = self._psutil
        if not ps:
            return {}
        try:
            boot = ps.boot_time()
            uptime_secs = time.time() - boot
            hours = uptime_secs / 3600
            return {
                "uptime_seconds": int(uptime_secs),
                "uptime_hours": round(hours, 1),
                "uptime_display": f"{int(hours // 24)}d {int(hours % 24)}h {int((uptime_secs % 3600) // 60)}m",
                "boot_time": time.strftime("%Y-%m-%d %H:%M", time.localtime(boot)),
            }
        except Exception:
            return {}

    # ── helpers ────────────────────────────────────────────────
    @staticmethod
    def _classify_gpu_vendor(name: str) -> str:
        nl = name.lower()
        if "nvidia" in nl or "geforce" in nl or "quadro" in nl or "rtx" in nl:
            return "NVIDIA"
        if "amd" in nl or "radeon" in nl:
            return "AMD"
        if "intel" in nl:
            return "Intel"
        return "Unknown"

    @staticmethod
    def _is_discrete_amd(name: str) -> bool:
        nl = name.lower()
        return any(kw in nl for kw in ("radeon rx", "radeon r9", "radeon r7", "radeon hd"))

    @staticmethod
    def _query_gpu_perf_counter(gpu_name: str) -> Optional[int]:
        """Try Windows performance counters for GPU engine utilisation."""
        try:
            import subprocess
            # Use typeperf for a single sample
            result = subprocess.run(
                ["typeperf", r"\GPU Engine(*engtype_3D)\Utilization Percentage",
                 "-sc", "1"],
                capture_output=True, text=True, timeout=3,
                creationflags=0x08000000,  # CREATE_NO_WINDOW
            )
            if result.returncode == 0:
                lines = result.stdout.strip().splitlines()
                if len(lines) >= 3:
                    vals = lines[2].split(",")[1:]
                    total = sum(float(v.strip('" ')) for v in vals if v.strip('" '))
                    return min(100, int(total))
        except Exception:
            pass
        return None
