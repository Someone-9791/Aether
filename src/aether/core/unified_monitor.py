
# Suppress any nvidia warnings for modern library compatibility
import warnings
warnings.filterwarnings("ignore", message=".*nvidia.*deprecated.*", category=FutureWarning)

import platform
import time
import subprocess

# Import subprocess wrapper to hide console windows
try:
    from core.subprocess_patch import run_hidden
    subprocess_run = run_hidden
except ImportError:
    subprocess_run = subprocess.run

import sys
import socket
from datetime import datetime
from typing import Dict, Any, List
import threading

try:
    import psutil
except ImportError:
    psutil = None

try:
    import wmi
except ImportError:
    wmi = None

try:
    # Use modern nvidia-ml-py package (provides pynvml compatibility)
    import pynvml
    pynvml.nvmlInit()
    NVIDIA_AVAILABLE = True
    # Modern NVIDIA ML library (nvidia-ml-py) loaded successfully
except Exception as e:
    NVIDIA_AVAILABLE = False
    pynvml = None
    # NVIDIA ML unavailable - using fallback methods


class UnifiedHardwareMonitor:
    """
    Single, reliable hardware monitoring system.
    Uses the most reliable tools for each metric type.
    """
    
    def __init__(self):
        """Initialize the unified monitor with all available data sources."""
        
        # Thread safety lock for WMI operations
        self._lock = threading.Lock()
        
        # Initialize static data cache
        self._static_cache = {}
        self._cache_initialized = False
        
        # Initialize data sources
        self._init_psutil()
        self._init_wmi()
        self._init_nvidia()
        
        # Initialize static cache DEFERRED to background to avoid blocking startup
        # Will be populated on first access or in background thread
        # self._initialize_static_cache()  # REMOVED: Now deferred
        
    @property
    def is_available(self):
        """Check if the unified monitor is available (should always be True)."""
        return True  # Unified monitor is always available as it uses built-in Windows tools
        
    def _init_psutil(self):
        """Initialize psutil for system metrics."""
        if psutil:
            self.psutil_available = True
        else:
            self.psutil_available = False
    
    def _init_wmi(self):
        """Initialize WMI for Windows system information."""
        try:
            if wmi:
                # Note: WMI connections are thread-specific, so we'll create them as needed
                self.wmi_available = True
            else:
                self.wmi_available = False
        except Exception:
            self.wmi_available = False
    
    def _get_wmi_connection(self):
        """Get a thread-local WMI connection with proper COM initialization."""
        try:
            if not self.wmi_available:
                return None
            
            # Initialize COM for this thread
            import pythoncom
            pythoncom.CoInitialize()
            
            # Create a new WMI connection for this thread
            wmi_conn = wmi.WMI()
            return wmi_conn
        except Exception:
            return None
    
    def _init_nvidia(self):
        """Initialize NVIDIA ML for GPU monitoring."""
        self.nvidia_available = NVIDIA_AVAILABLE
        if self.nvidia_available:
            try:
                device_count = pynvml.nvmlDeviceGetCount()
            except Exception:
                self.nvidia_available = False
    
    def _initialize_static_cache(self):
        """Initialize cache with static hardware information that doesn't change."""
        if self._cache_initialized:
            return
            
        try:
            # Cache CPU static information
            self._cache_cpu_static_info()
            
            # Cache GPU static information
            self._cache_gpu_static_info()
            
            # Cache system static information
            self._cache_system_static_info()
            
            # Cache motherboard/BIOS information
            self._cache_motherboard_static_info()
            
            self._cache_initialized = True
            
        except Exception as e:
            # Continue without cache if initialization fails
            self._cache_initialized = False
    
    def _ensure_cache_initialized(self):
        """Ensure cache is initialized (lazy initialization)."""
        if not self._cache_initialized:
            self._initialize_static_cache()
    
    def start_deferred_initialization(self):
        """Start background initialization of static cache (non-blocking)."""
        def _init_cache_background():
            import time
            time.sleep(0.5)  # Small delay to let UI render first
            self._initialize_static_cache()
        
        init_thread = threading.Thread(target=_init_cache_background, daemon=True)
        init_thread.start()
    
    def _cache_cpu_static_info(self):
        """Cache static CPU information."""
        cpu_cache = {}
        
        if self.wmi_available:
            wmi_root = self._get_wmi_connection()
            if wmi_root:
                try:
                    for cpu in wmi_root.Win32_Processor():
                        cpu_cache['name'] = cpu.Name.strip() if cpu.Name else "Unknown CPU"
                        cpu_cache['manufacturer'] = cpu.Manufacturer if cpu.Manufacturer else "Unknown"
                        cpu_cache['architecture'] = cpu.Architecture if cpu.Architecture else "Unknown"
                        cpu_cache['max_clock_speed'] = cpu.MaxClockSpeed if cpu.MaxClockSpeed else 0
                        cpu_cache['cores_physical'] = cpu.NumberOfCores if cpu.NumberOfCores else 0
                        cpu_cache['cores_logical'] = cpu.NumberOfLogicalProcessors if cpu.NumberOfLogicalProcessors else 0
                        break  # Take first CPU
                except Exception:
                    pass
        
        # Fallback to psutil for core counts if WMI failed
        if self.psutil_available:
            if 'cores_physical' not in cpu_cache or cpu_cache['cores_physical'] == 0:
                cpu_cache['cores_physical'] = psutil.cpu_count(logical=False)
            if 'cores_logical' not in cpu_cache or cpu_cache['cores_logical'] == 0:
                cpu_cache['cores_logical'] = psutil.cpu_count(logical=True)
        
        self._static_cache['cpu'] = cpu_cache
    
    def _cache_gpu_static_info(self):
        """Cache static GPU information."""
        gpu_cache = {'gpus': []}
        
        # Cache NVIDIA GPUs
        if self.nvidia_available:
            try:
                device_count = pynvml.nvmlDeviceGetCount()
                for i in range(device_count):
                    handle = pynvml.nvmlDeviceGetHandleByIndex(i)
                    gpu_info = {
                        'name': pynvml.nvmlDeviceGetName(handle).decode('utf-8'),
                        'memory_total': pynvml.nvmlDeviceGetMemoryInfo(handle).total,
                        'type': 'NVIDIA',
                        'index': i
                    }
                    gpu_cache['gpus'].append(gpu_info)
            except Exception:
                pass
        
        # Cache other GPUs via WMI
        if self.wmi_available:
            wmi_root = self._get_wmi_connection()
            if wmi_root:
                try:
                    nvidia_count = len(gpu_cache['gpus'])  # Count existing NVIDIA GPUs
                    for gpu in wmi_root.Win32_VideoController():
                        if gpu.Name and 'nvidia' not in gpu.Name.lower():  # Avoid duplicates
                            gpu_name = gpu.Name.strip()
                            
                            # Correctly determine GPU type (integrated vs discrete)
                            # AMD Radeon(TM) Graphics = integrated (built into CPU/APU)
                            # AMD Radeon RX series = discrete
                            # Intel UHD/Iris Graphics = integrated
                            gpu_type = "integrated"
                            if any(keyword in gpu_name.lower() for keyword in [
                                "radeon rx", "radeon r9", "radeon r7", "radeon hd", 
                                "geforce gtx", "geforce rtx", "quadro", "titan"
                            ]):
                                gpu_type = "discrete"
                            
                            gpu_info = {
                                'name': gpu_name,
                                'memory_total': (gpu.AdapterRAM or 0) if hasattr(gpu, 'AdapterRAM') else 0,
                                'type': gpu_type,  # Use proper type classification
                                'vendor': gpu.AdapterCompatibility if gpu.AdapterCompatibility else "Unknown",
                                'driver_version': gpu.DriverVersion if gpu.DriverVersion else "Unknown",
                                'index': nvidia_count + len([g for g in gpu_cache['gpus'] if g.get('type') != 'NVIDIA'])
                            }
                            gpu_cache['gpus'].append(gpu_info)
                except Exception:
                    pass
        
        self._static_cache['gpu'] = gpu_cache
    
    def _cache_system_static_info(self):
        """Cache static system information."""
        system_cache = {}
        
        # Cache OS information
        system_cache['os_name'] = platform.system()
        system_cache['os_version'] = self._get_windows_version()
        system_cache['os_edition'] = self._get_windows_edition()
        system_cache['machine'] = platform.machine()
        system_cache['processor'] = platform.processor()
        
        # Cache computer name and domain info
        try:
            system_cache['computer_name'] = platform.node()
        except Exception:
            system_cache['computer_name'] = "Unknown"
        
        self._static_cache['system'] = system_cache
    
    def _cache_motherboard_static_info(self):
        """Cache static motherboard and BIOS information."""
        mb_cache = {}
        
        if self.wmi_available:
            wmi_root = self._get_wmi_connection()
            if wmi_root:
                # Cache motherboard info
                try:
                    for board in wmi_root.Win32_BaseBoard():
                        mb_cache['manufacturer'] = board.Manufacturer if board.Manufacturer else "Unknown"
                        mb_cache['product'] = board.Product if board.Product else "Unknown"
                        mb_cache['version'] = board.Version if board.Version else "Unknown"
                        break
                except Exception:
                    pass
                
                # Cache BIOS info
                try:
                    for bios in wmi_root.Win32_BIOS():
                        mb_cache['bios_version'] = bios.SMBIOSBIOSVersion if bios.SMBIOSBIOSVersion else "Unknown"
                        mb_cache['bios_date'] = str(bios.ReleaseDate) if bios.ReleaseDate else "Unknown"
                        mb_cache['bios_manufacturer'] = bios.Manufacturer if bios.Manufacturer else "Unknown"
                        break
                except Exception:
                    pass
        
        self._static_cache['motherboard'] = mb_cache
    
    def cleanup(self):
        """Clean up resources and COM connections."""
        try:
            # Clear static cache
            if hasattr(self, '_static_cache'):
                self._static_cache.clear()
                self._cache_initialized = False
            
            # Cleanup NVIDIA ML if available
            if self.nvidia_available and pynvml:
                try:
                    pynvml.nvmlShutdown()
                except Exception:
                    pass
                
        except Exception:
            # Ignore cleanup errors to prevent blocking shutdown
            pass
    
    def _get_windows_version(self) -> str:
        """Get accurate Windows version including Windows 11 detection."""
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion") as key:
                try:
                    current_build = winreg.QueryValueEx(key, "CurrentBuild")[0]
                    build_number = int(current_build)
                    
                    # Windows 11 detection based on build number
                    if build_number >= 22000:
                        return "11"
                    elif build_number >= 10240:
                        return "10"
                    else:
                        return "8.1 or earlier"
                except Exception:
                    # Fallback to platform detection
                    return platform.release()
        except Exception:
            return platform.release()
    
    def _get_windows_edition(self) -> str:
        """Get Windows edition (Home, Pro, Enterprise, etc.)."""
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion") as key:
                try:
                    edition_id = winreg.QueryValueEx(key, "EditionID")[0]
                    # Convert internal names to user-friendly names
                    if edition_id == "Core":
                        return "Home"
                    elif edition_id == "Professional":
                        return "Pro"
                    else:
                        return edition_id
                except Exception:
                    # Try alternative registry location
                    try:
                        product_name = winreg.QueryValueEx(key, "ProductName")[0]
                        # Extract edition from product name
                        if "Home" in product_name:
                            return "Home"
                        elif "Pro" in product_name:
                            return "Pro"
                        elif "Enterprise" in product_name:
                            return "Enterprise"
                        elif "Education" in product_name:
                            return "Education"
                        else:
                            return "Unknown"
                    except Exception:
                        return "Unknown"
        except Exception:
            return "Unknown"
    
    def get_metrics(self) -> Dict[str, Any]:
        """
        Get all hardware metrics in a standardized format.
        Now optimized to use fast methods for frequently-changing metrics.
        
        Returns:
            Dict with keys: cpu, memory, storage, gpu, chipset, network, system, battery
            Each value is a dict with consistent key names across all metric types.
        """
        # Use fast methods for all metrics to ensure 1-second updates
        # Add actual data for dashboard visibility
        metrics = {
            'cpu': self._get_cpu_fast_metrics_safe(),
            'memory': self._get_memory_fast_metrics_safe(), 
            'storage': self._get_storage_metrics_safe(),  # Get actual storage data
            'gpu': self._get_gpu_fast_metrics_safe(),
            'chipset': {'name': 'Loading...'},  # Minimal chipset data for speed
            'network': self._get_network_metrics_safe(),  # Get actual network data
            'system': self._get_system_metrics_safe(),  # Get actual system data
            'battery': {'no_battery': True}  # Minimal battery data for speed
        }
        
        return metrics
    
    def _get_cpu_name(self) -> str:
        """Get CPU name using WMI - for caching in fast metrics."""
        try:
            if self.wmi_available:
                wmi_root = self._get_wmi_connection()
                if wmi_root:
                    for cpu in wmi_root.Win32_Processor():
                        if cpu.Name:
                            return cpu.Name.strip()
                        break
        except Exception:
            pass
        return "Unknown CPU"
    
    def _get_cpu_temperature(self) -> float:
        """Get CPU temperature using multiple methods."""
        def compute_temp():
            # Try multiple methods for CPU temperature
            
            # Method 1: WMI MSAcpi_ThermalZoneTemperature
            if self.wmi_available:
                try:
                    wmi_thermal = wmi.WMI(namespace="root\\wmi")
                    for sensor in wmi_thermal.MSAcpi_ThermalZoneTemperature():
                        if sensor.CurrentTemperature:
                            # Convert from tenths of Kelvin to Celsius
                            temp_c = (sensor.CurrentTemperature / 10.0) - 273.15
                            if 0 <= temp_c <= 150:  # Reasonable range
                                return round(temp_c, 1)
                except Exception:
                    pass
            
            # Method 2: Windows Performance Counters via wmic
            try:
                # Create startupinfo to hide console window
                startupinfo = None
                creationflags = 0
                if sys.platform == "win32":
                    startupinfo = subprocess.STARTUPINFO()
                    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                    startupinfo.wShowWindow = subprocess.SW_HIDE
                    creationflags = subprocess.CREATE_NO_WINDOW
                
                result = subprocess_run([
                    'wmic', '/namespace:\\\\root\\wmi', 'path', 'MSAcpi_ThermalZoneTemperature',
                    'get', 'CurrentTemperature', '/format:list'
                ], capture_output=True, text=True, timeout=5,
                   startupinfo=startupinfo, creationflags=creationflags)
                
                if result.returncode == 0:
                    for line in result.stdout.split('\n'):
                        if 'CurrentTemperature=' in line:
                            temp_raw = line.split('=')[1].strip()
                            if temp_raw.isdigit():
                                temp_c = (int(temp_raw) / 10.0) - 273.15
                                if 0 <= temp_c <= 150:
                                    return round(temp_c, 1)
            except Exception:
                pass
            
            # Method 3: Try to read from typical motherboard sensors
            if self.wmi_available:
                try:
                    for sensor in self.wmi_root.Win32_TemperatureProbe():
                        if sensor.CurrentReading:
                            temp_c = (sensor.CurrentReading / 10.0) - 273.15
                            if 0 <= temp_c <= 150:
                                return round(temp_c, 1)
                except Exception:
                    pass
            
            # Default fallback - estimate based on usage (rough approximation)
            if self.psutil_available:
                usage = psutil.cpu_percent(interval=0.1)
                estimated_temp = 35 + (usage * 0.5)  # Very rough estimate
                return round(estimated_temp, 1)
            
            return 45.0  # Conservative fallback
        
        return compute_temp()
    
    def _get_chipset_temperature(self) -> float:
        """Get chipset/PCH temperature from thermal sensors."""
        try:
            if self.wmi_available:
                # Try thermal zones first (most common for PCH)
                try:
                    wmi_thermal = wmi.WMI(namespace="root\\wmi")
                    for sensor in wmi_thermal.MSAcpi_ThermalZoneTemperature():
                        if sensor.CurrentTemperature:
                            temp_c = (sensor.CurrentTemperature / 10.0) - 273.15
                            if 20 <= temp_c <= 120:  # Reasonable temperature range
                                return round(temp_c, 1)
                except Exception:
                    pass
                
                # Try temperature probes
                try:
                    for probe in self.wmi_root.Win32_TemperatureProbe():
                        if probe.CurrentReading:
                            temp_c = (probe.CurrentReading / 10.0) - 273.15
                            if 20 <= temp_c <= 120:
                                return round(temp_c, 1)
                except Exception:
                    pass
        except Exception:
            pass
        
        return 0  # No temperature found
    
    def _get_all_thermal_sensors(self) -> List[Dict[str, Any]]:
        """Get all available thermal sensors."""
        sensors = []
        
        try:
            if self.wmi_available:
                # Thermal zones
                try:
                    wmi_thermal = wmi.WMI(namespace="root\\wmi")
                    for sensor in wmi_thermal.MSAcpi_ThermalZoneTemperature():
                        if sensor.CurrentTemperature:
                            temp_c = (sensor.CurrentTemperature / 10.0) - 273.15
                            if 20 <= temp_c <= 150:  # Reasonable range
                                sensors.append({
                                    'name': sensor.InstanceName.replace('ACPI\\ThermalZone\\', '').replace('_0', ''),
                                    'type': 'thermal_zone',
                                    'temperature_c': round(temp_c, 1)
                                })
                except Exception:
                    pass
                
                # Temperature probes
                try:
                    for probe in self.wmi_root.Win32_TemperatureProbe():
                        if probe.CurrentReading:
                            temp_c = (probe.CurrentReading / 10.0) - 273.15
                            if 20 <= temp_c <= 150:
                                sensors.append({
                                    'name': probe.Description or "Temperature Probe",
                                    'type': 'temperature_probe',
                                    'temperature_c': round(temp_c, 1)
                                })
                except Exception:
                    pass
        except Exception:
            pass
        
        return sensors
    
    def _get_memory_metrics(self) -> Dict[str, Any]:
        """Get memory metrics using psutil."""
        def compute_memory():
            memory_data = {}
            
            if self.psutil_available:
                mem = psutil.virtual_memory()
                
                # Memory usage
                memory_data['usage_percent'] = round(mem.percent, 1)
                memory_data['usage'] = memory_data['usage_percent']  # Compatibility key
                
                # Memory amounts in different units
                memory_data['total_bytes'] = mem.total
                memory_data['used_bytes'] = mem.used
                memory_data['available_bytes'] = mem.available
                
                # Memory in MB (for compatibility)
                memory_data['total_mb'] = round(mem.total / (1024 * 1024), 1)
                memory_data['used_mb'] = round(mem.used / (1024 * 1024), 1)
                memory_data['available_mb'] = round(mem.available / (1024 * 1024), 1)
                
                # Memory in GB (for display)
                memory_data['total_gb'] = round(mem.total / (1024 * 1024 * 1024), 1)
                memory_data['used_gb'] = round(mem.used / (1024 * 1024 * 1024), 1)
                memory_data['available_gb'] = round(mem.available / (1024 * 1024 * 1024), 1)
                
                # Swap/Virtual memory
                swap = psutil.swap_memory()
                memory_data['swap_total_gb'] = round(swap.total / (1024 * 1024 * 1024), 1)
                memory_data['swap_used_gb'] = round(swap.used / (1024 * 1024 * 1024), 1)
                memory_data['swap_percent'] = round(swap.percent, 1)
            
            return memory_data
        
        return compute_memory()
    
    def _get_storage_metrics(self) -> Dict[str, Any]:
        """Get storage metrics using psutil and WMI."""
        def compute_storage():
            storage_data = {'drives': [], 'drives_dict': {}}
            
            if self.psutil_available:
                # Get disk partitions
                partitions = psutil.disk_partitions()
                
                for partition in partitions:
                    try:
                        # Skip system partitions that might not be accessible
                        if 'cdrom' in partition.opts or partition.fstype == '':
                            continue
                        
                        usage = psutil.disk_usage(partition.mountpoint)
                        
                        drive_info = {
                            'device': partition.device,
                            'mountpoint': partition.mountpoint,
                            'fstype': partition.fstype,
                            'total_bytes': usage.total,
                            'used_bytes': usage.used,
                            'free_bytes': usage.free,
                            'total_gb': round(usage.total / (1024 * 1024 * 1024), 1),
                            'used_gb': round(usage.used / (1024 * 1024 * 1024), 1),
                            'free_gb': round(usage.free / (1024 * 1024 * 1024), 1),
                            'usage_percent': round((usage.used / usage.total) * 100, 1) if usage.total > 0 else 0
                        }
                        
                        storage_data['drives'].append(drive_info)
                        storage_data['drives_dict'][partition.device] = drive_info
                        
                    except (PermissionError, FileNotFoundError):
                        continue
                
                # Disk I/O statistics
                try:
                    disk_io = psutil.disk_io_counters()
                    if disk_io:
                        storage_data['io_read_bytes'] = disk_io.read_bytes
                        storage_data['io_write_bytes'] = disk_io.write_bytes
                        storage_data['io_read_count'] = disk_io.read_count
                        storage_data['io_write_count'] = disk_io.write_count
                        storage_data['io_read_mb'] = round(disk_io.read_bytes / (1024 * 1024), 1)
                        storage_data['io_write_mb'] = round(disk_io.write_bytes / (1024 * 1024), 1)
                except Exception:
                    pass
            
            # Additional drive info from WMI
            if self.wmi_available:
                try:
                    import wmi
                    local_wmi = wmi.WMI()
                    
                    # Get physical disk information and map to logical drives
                    physical_disks = []
                    for disk in local_wmi.Win32_DiskDrive():
                        if disk.DeviceID and disk.Model and disk.Size:
                            disk_info = {
                                'device_id': disk.DeviceID,
                                'model': disk.Model.strip(),
                                'interface_type': disk.InterfaceType if disk.InterfaceType else "Unknown",
                                'media_type': disk.MediaType if disk.MediaType else "Unknown",
                                'size_bytes': int(disk.Size),
                                'size_gb': round(int(disk.Size) / (1024 * 1024 * 1024), 1),
                                'serial_number': disk.SerialNumber.strip() if disk.SerialNumber else "Unknown"
                            }
                            physical_disks.append(disk_info)
                    
                    # Simple matching - use the largest physical disk for drives that don't have model info
                    for drive in storage_data['drives']:
                        if not drive.get('model') or drive.get('model') == 'N/A':
                            # Find the best matching physical disk (by size similarity)
                            drive_size_gb = drive.get('total_gb', 0)
                            best_match = None
                            size_diff = float('inf')
                            
                            for disk in physical_disks:
                                disk_size_gb = disk['size_gb']
                                # Allow for some variance due to formatting differences
                                diff = abs(disk_size_gb - drive_size_gb)
                                if diff < size_diff and diff < 50:  # Within 50GB difference
                                    best_match = disk
                                    size_diff = diff
                            
                            if best_match:
                                drive.update({
                                    'model': best_match['model'],
                                    'interface_type': best_match['interface_type'],
                                    'media_type': best_match['media_type'],
                                    'physical_size_gb': best_match['size_gb'],
                                    'serial_number': best_match['serial_number']
                                })
                                
                                # Determine if it's SSD or HDD based on model and media type
                                model_lower = best_match['model'].lower()
                                media_type = best_match['media_type'].lower()
                                
                                if any(keyword in model_lower for keyword in ['ssd', 'solid state', 'nvme', 'samsung mzalq', 'intel', 'crucial', 'kingston']):
                                    drive['drive_type'] = 'SSD'
                                elif any(keyword in model_lower for keyword in ['hdd', 'hard disk']) or any(brand in model_lower for brand in ['seagate', 'western digital', 'wd', 'toshiba', 'hitachi']):
                                    drive['drive_type'] = 'HDD'
                                elif 'fixed hard disk' in media_type or 'hard disk' in media_type:
                                    drive['drive_type'] = 'HDD'
                                else:
                                    drive['drive_type'] = 'Unknown'
                                
                                # Remove the matched disk to avoid double-matching
                                physical_disks.remove(best_match)
                    
                    # Add drive health information
                    for drive in storage_data['drives']:
                        drive['health_status'] = 'Good'  # Default assumption
                        drive['temperature_c'] = None  # Will be implemented if SMART data becomes available
                        
                except Exception as e:
                    
                    # Fallback to simpler WMI query
                    try:
                        disk_models = []
                        for disk in self.wmi_root.Win32_DiskDrive():
                            if disk.Model and disk.Size:
                                disk_models.append({
                                    'model': disk.Model.strip(),
                                    'interface_type': disk.InterfaceType if disk.InterfaceType else "Unknown",
                                    'size_gb': round(int(disk.Size) / (1024 * 1024 * 1024), 1)
                                })
                        
                        # Simple assignment for drives without model info
                        drive_index = 0
                        for drive in storage_data['drives']:
                            if not drive.get('model') or drive.get('model') == 'N/A':
                                if drive_index < len(disk_models):
                                    disk_info = disk_models[drive_index]
                                    drive['model'] = disk_info['model']
                                    drive['interface_type'] = disk_info['interface_type']
                                    
                                    # Basic SSD/HDD detection
                                    model_lower = disk_info['model'].lower()
                                    if any(keyword in model_lower for keyword in ['ssd', 'nvme', 'samsung mzalq']):
                                        drive['drive_type'] = 'SSD'
                                    else:
                                        drive['drive_type'] = 'HDD'
                                    
                                    drive_index += 1
                                    
                    except Exception as e:
                        pass
            
            return storage_data
        
        return compute_storage()
    
    def _get_gpu_metrics(self) -> Dict[str, Any]:
        """Get GPU metrics using NVIDIA ML, WMI, and cached static data."""
        def compute_gpu():
            gpu_data = {'gpus': [], 'primary_gpu': {}}
            
            # Use cached GPU static info if available
            if self._cache_initialized and 'gpu' in self._static_cache:
                cached_gpus = self._static_cache['gpu']['gpus']
                
                # Process each cached GPU and add dynamic metrics
                for cached_gpu in cached_gpus:
                    gpu_info = cached_gpu.copy()  # Start with cached static data
                    
                    if cached_gpu['type'] == 'NVIDIA' and self.nvidia_available:
                        try:
                            handle = pynvml.nvmlDeviceGetHandleByIndex(cached_gpu['index'])
                            
                            # Add dynamic metrics only
                            # Memory usage (dynamic)
                            try:
                                mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
                                gpu_info['memory_total_mb'] = round(mem_info.total / (1024 * 1024), 1)
                                gpu_info['memory_used_mb'] = round(mem_info.used / (1024 * 1024), 1)
                                gpu_info['memory_free_mb'] = round(mem_info.free / (1024 * 1024), 1)
                                gpu_info['memory_usage_percent'] = round((mem_info.used / mem_info.total) * 100, 1)
                            except Exception:
                                pass
                            
                            # Utilization (dynamic)
                            try:
                                util = pynvml.nvmlDeviceGetUtilizationRates(handle)
                                gpu_info['gpu_usage_percent'] = util.gpu
                                gpu_info['memory_util_percent'] = util.memory
                            except Exception:
                                pass
                            
                            # Temperature (dynamic)
                            try:
                                temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
                                gpu_info['temperature_c'] = temp
                            except Exception:
                                pass
                            
                            # Power (dynamic)
                            try:
                                power = pynvml.nvmlDeviceGetPowerUsage(handle)
                                gpu_info['power_watts'] = round(power / 1000.0, 1)
                            except Exception:
                                pass
                            
                            # Clock speeds (dynamic)
                            try:
                                graphics_clock = pynvml.nvmlDeviceGetClockInfo(handle, pynvml.NVML_CLOCK_GRAPHICS)
                                memory_clock = pynvml.nvmlDeviceGetClockInfo(handle, pynvml.NVML_CLOCK_MEM)
                                gpu_info['clock_graphics_mhz'] = graphics_clock
                                gpu_info['clock_memory_mhz'] = memory_clock
                            except Exception:
                                pass
                                
                        except Exception:
                            pass
                    
                    elif cached_gpu['type'] in ['integrated', 'discrete']:
                        # Handle non-NVIDIA GPUs (AMD integrated/discrete, Intel integrated)
                        gpu_name = cached_gpu.get('name', '')
                        
                        # Set memory info from cache
                        if cached_gpu.get('memory_total', 0) > 0:
                            gpu_info['memory_total_mb'] = round(cached_gpu['memory_total'] / (1024 * 1024), 1)
                        
                        # Get temperature (works for both integrated and discrete AMD)
                        try:
                            if 'amd' in gpu_name.lower() or 'radeon' in gpu_name.lower():
                                temp_c = self._get_integrated_gpu_temperature(gpu_name)
                                if temp_c > 0:
                                    gpu_info['temperature_c'] = temp_c
                            elif 'intel' in gpu_name.lower():
                                # Intel integrated graphics temperature
                                temp_c = self._get_integrated_gpu_temperature_fast(gpu_name)
                                if temp_c > 0:
                                    gpu_info['temperature_c'] = temp_c
                        except Exception:
                            pass
                        
                        # Get usage estimation
                        try:
                            if cached_gpu['type'] == 'integrated':
                                usage_percent = self._get_integrated_gpu_usage_fast(gpu_name)
                            else:
                                # For discrete AMD cards, try to estimate usage
                                usage_percent = self._get_integrated_gpu_usage(gpu_name)
                            gpu_info['gpu_usage_percent'] = usage_percent
                        except Exception:
                            pass
                    
                    gpu_data['gpus'].append(gpu_info)
                    
                    # Set first GPU as primary
                    if len(gpu_data['gpus']) == 1:
                        gpu_data['primary_gpu'] = gpu_info.copy()
                
                return gpu_data
            
            # Fallback to original implementation if cache not available
            # NVIDIA GPUs
            if self.nvidia_available:
                try:
                    device_count = pynvml.nvmlDeviceGetCount()
                    
                    for i in range(device_count):
                        handle = pynvml.nvmlDeviceGetHandleByIndex(i)
                        
                        # Fix string decoding for Python 3 compatibility
                        name = pynvml.nvmlDeviceGetName(handle)
                        if isinstance(name, bytes):
                            name = name.decode('utf-8')
                        
                        gpu_info = {
                            'index': i,
                            'name': name,
                            'vendor': 'NVIDIA',
                            'type': 'discrete'  # NVIDIA cards are typically discrete
                        }
                        
                        # Memory info
                        try:
                            mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
                            gpu_info['memory_total_mb'] = round(mem_info.total / (1024 * 1024), 1)
                            gpu_info['memory_used_mb'] = round(mem_info.used / (1024 * 1024), 1)
                            gpu_info['memory_free_mb'] = round(mem_info.free / (1024 * 1024), 1)
                            gpu_info['memory_usage_percent'] = round((mem_info.used / mem_info.total) * 100, 1)
                        except Exception:
                            pass
                        
                        # Utilization
                        try:
                            util = pynvml.nvmlDeviceGetUtilizationRates(handle)
                            gpu_info['gpu_usage_percent'] = util.gpu
                            gpu_info['memory_util_percent'] = util.memory
                        except Exception:
                            pass
                        
                        # Temperature
                        try:
                            temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
                            gpu_info['temperature_c'] = temp
                        except Exception:
                            pass
                        
                        # Power
                        try:
                            power = pynvml.nvmlDeviceGetPowerUsage(handle)
                            gpu_info['power_watts'] = round(power / 1000.0, 1)
                        except Exception:
                            pass
                        
                        # Clock speeds
                        try:
                            graphics_clock = pynvml.nvmlDeviceGetClockInfo(handle, pynvml.NVML_CLOCK_GRAPHICS)
                            memory_clock = pynvml.nvmlDeviceGetClockInfo(handle, pynvml.NVML_CLOCK_MEM)
                            gpu_info['clock_graphics_mhz'] = graphics_clock
                            gpu_info['clock_memory_mhz'] = memory_clock
                        except Exception:
                            pass
                        
                        gpu_data['gpus'].append(gpu_info)
                        
                        # Set first GPU as primary
                        if i == 0:
                            gpu_data['primary_gpu'] = gpu_info.copy()
                            
                except Exception as e:
                    pass
            
            # Other GPUs from WMI (includes integrated GPUs)
            if self.wmi_available:
                try:
                    nvidia_count = len(gpu_data['gpus'])  # How many NVIDIA GPUs we already found
                    wmi_gpu_count = 0  # Track WMI GPUs separately
                    
                    # Re-initialize WMI in this thread context if needed
                    import wmi
                    local_wmi = wmi.WMI()
                    wmi_gpus = list(local_wmi.Win32_VideoController())
                    
                    for gpu in wmi_gpus:
                        if gpu.Name:
                            gpu_name = gpu.Name.strip()
                            
                            # Skip NVIDIA GPUs if we already handled them via pynvml
                            if 'nvidia' in gpu_name.lower() and self.nvidia_available:
                                continue
                                
                            # Determine GPU type (integrated vs discrete)
                            gpu_type = "integrated"
                            if any(keyword in gpu_name.lower() for keyword in ["radeon rx", "geforce", "quadro", "rtx", "gtx"]):
                                gpu_type = "discrete"
                                
                            gpu_info = {
                                'index': nvidia_count + wmi_gpu_count,  # Fixed index calculation
                                'name': gpu_name,
                                'vendor': gpu.AdapterCompatibility if gpu.AdapterCompatibility else "Unknown",
                                'type': gpu_type,
                                'driver_version': gpu.DriverVersion if gpu.DriverVersion else "Unknown",
                                'video_processor': gpu.VideoProcessor if gpu.VideoProcessor else "Unknown"
                            }
                            
                            # Memory info (note: some systems report -1 for AdapterRAM)
                            if gpu.AdapterRAM and gpu.AdapterRAM > 0:
                                gpu_info['memory_total_mb'] = round(gpu.AdapterRAM / (1024 * 1024), 1)
                                gpu_info['memory_total_gb'] = round(gpu.AdapterRAM / (1024 * 1024 * 1024), 1)
                            
                            # For integrated GPUs, try to get usage/temperature from WMI or thermal sensors
                            if gpu_type == "integrated":
                                # Try multiple methods to get integrated GPU temperature
                                temp_c = self._get_integrated_gpu_temperature(gpu_name)
                                if temp_c > 0:
                                    gpu_info['temperature_c'] = temp_c
                                
                                # Try to get basic usage estimation for integrated GPUs
                                usage_percent = self._get_integrated_gpu_usage(gpu_name)
                                gpu_info['gpu_usage_percent'] = usage_percent
                                gpu_info['memory_usage_percent'] = 0  # Hard to get for integrated
                            
                            gpu_data['gpus'].append(gpu_info)
                            wmi_gpu_count += 1  # Increment WMI GPU counter
                            
                            # Set discrete GPU as primary if no NVIDIA GPU found
                            if not gpu_data['primary_gpu'] or (gpu_type == "discrete" and gpu_data['primary_gpu'].get('type') != "discrete"):
                                gpu_data['primary_gpu'] = gpu_info.copy()
                                
                except Exception as e:
                    pass
            
            return gpu_data
        
        return compute_gpu()

    def _get_integrated_gpu_temperature(self, gpu_name: str) -> float:
        """Get temperature for integrated GPU using multiple methods."""
        try:
            # Method 1: Try ACPI thermal zones (best for AMD integrated graphics)
            if 'amd' in gpu_name.lower():
                acpi_temp = self._get_amd_gpu_temperature_direct()
                if acpi_temp > 0:
                    return acpi_temp
            
            # Method 2: Try AMD-specific thermal sensors
            all_sensors = self._get_all_thermal_sensors()
            
            # Look for AMD GPU-specific thermal sensors
            for sensor in all_sensors:
                sensor_name = sensor['name'].lower()
                if any(keyword in sensor_name for keyword in ['amd', 'radeon', 'gpu temp', 'graphics temp']):
                    temp = sensor['temperature_c']
                    if 20 <= temp <= 100:
                        return temp
            
            # Method 3: Look for specific GPU/APU keywords (not PCH)
            for sensor in all_sensors:
                sensor_name = sensor['name'].lower()
                if any(keyword in sensor_name for keyword in ['gpu', 'graphics', 'apu', 'ccd']):
                    temp = sensor['temperature_c']
                    if 20 <= temp <= 100:
                        return temp
            
            # Method 4: Fallback to thermal zone (PCH proxy) - less accurate
            for sensor in all_sensors:
                sensor_name = sensor['name'].lower()
                if sensor_name.startswith('tz') and len(sensor_name) <= 4:
                    temp = sensor['temperature_c']
                    if 35 <= temp <= 90:
                        return temp
                        
        except Exception as e:
            pass
        
        return 0.0

    def _get_amd_gpu_temperature_direct(self) -> float:
        """Try to get AMD GPU temperature using ACPI thermal zones (most accurate)."""
        try:
            # Method 1: ACPI thermal zones - most accurate for AMD integrated graphics
            if self.wmi_available:
                try:
                    import wmi
                    thermal_wmi = wmi.WMI(namespace="root\\wmi")
                    
                    for thermal in thermal_wmi.MSAcpi_ThermalZoneTemperature():
                        if thermal.CurrentTemperature:
                            temp_c = (thermal.CurrentTemperature / 10.0) - 273.15
                            # Look for temperatures that are in GPU range (higher than typical PCH)
                            if 45 <= temp_c <= 85:  # Typical AMD integrated GPU temperature range
                                return round(temp_c, 1)
                                
                except Exception as e:
                    pass
            
            # Method 2: Check AMD GPU properties more thoroughly
            if self.wmi_available:
                try:
                    import wmi
                    local_wmi = wmi.WMI()
                    
                    # Look for any AMD GPU performance counters
                    for gpu in local_wmi.Win32_VideoController():
                        if gpu.Name and 'amd' in gpu.Name.lower():
                            # Check if there are any temperature-related properties
                            for prop in dir(gpu):
                                if 'temp' in prop.lower():
                                    try:
                                        temp_val = getattr(gpu, prop)
                                        if isinstance(temp_val, (int, float)) and 20 <= temp_val <= 100:
                                            return float(temp_val)
                                    except:
                                        continue
                                        
                except Exception as e:
                    pass
                
        except Exception as e:
            pass
        
        return 0.0

    def _get_integrated_gpu_usage(self, gpu_name: str) -> float:
        """Get integrated GPU usage using various Windows performance counters."""
        try:
            # Method 1: Try GPU performance counters via WMI
            if self.wmi_available:
                try:
                    import wmi
                    local_wmi = wmi.WMI()
                    
                    # Try GPU Engine performance counters
                    total_usage = 0
                    engine_count = 0
                    
                    try:
                        for perf in local_wmi.Win32_PerfRawData_GPUPerformanceCounters_GPUEngine():
                            if perf.Name and ('3d' in perf.Name.lower() or 'graphics' in perf.Name.lower()):
                                utilization = getattr(perf, 'UtilizationPercentage', 0)
                                if utilization and 0 <= utilization <= 100:
                                    total_usage += utilization
                                    engine_count += 1
                    except Exception:
                        pass
                    
                    if engine_count > 0:
                        avg_usage = total_usage / engine_count
                        return round(avg_usage, 1)
                        
                except Exception:
                    pass
            
            # Method 2: Try Windows Performance Toolkit counters via subprocess
            try:
                # Create startupinfo to hide console window
                startupinfo = None
                creationflags = 0
                if sys.platform == "win32":
                    startupinfo = subprocess.STARTUPINFO()
                    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                    startupinfo.wShowWindow = subprocess.SW_HIDE
                    creationflags = subprocess.CREATE_NO_WINDOW
                
                result = subprocess_run([
                    'typeperf', 
                    '\\GPU Engine(*engtype_3D)\\Utilization Percentage',
                    '-sc', '1'
                ], capture_output=True, text=True, timeout=3, 
                   startupinfo=startupinfo, creationflags=creationflags)
                
                if result.returncode == 0:
                    lines = result.stdout.split('\n')
                    for line in lines:
                        if 'engtype_3D' in line and ',' in line:
                            try:
                                # Parse the performance counter output
                                parts = line.split(',')
                                if len(parts) >= 2:
                                    value_str = parts[-1].strip(' "')
                                    if value_str.replace('.', '').isdigit():
                                        usage = float(value_str)
                                        if 0 <= usage <= 100:
                                            return round(usage, 1)
                            except ValueError:
                                continue
            except Exception:
                pass
            
            # Method 3: Enhanced estimation based on system load and activity
            try:
                if self.psutil_available:
                    # Get CPU usage as a baseline indicator
                    cpu_usage = psutil.cpu_percent(interval=0.1)
                    
                    # Check memory usage (high memory usage often correlates with graphics workload)
                    memory = psutil.virtual_memory()
                    memory_pressure = memory.percent
                    
                    # Check for graphics-intensive processes
                    graphics_load = 0
                    high_graphics_processes = 0
                    
                    for proc in psutil.process_iter(['name', 'cpu_percent', 'memory_percent']):
                        try:
                            proc_info = proc.info
                            proc_name = proc_info['name'].lower()
                            
                            # Check for known graphics-intensive applications
                            graphics_weight = 0
                            if any(app in proc_name for app in [
                                'chrome.exe', 'firefox.exe', 'edge.exe', 'opera.exe',  # Browsers (heavy GPU usage)
                                'discord.exe', 'teams.exe', 'zoom.exe', 'skype.exe',   # Video calls
                                'vlc.exe', 'wmplayer.exe', 'netflix.exe',              # Video players
                                'steam.exe', 'explorer.exe', 'dwm.exe'                 # Games/UI/Window manager
                            ]):
                                graphics_weight = 0.4  # High graphics impact
                            elif any(app in proc_name for app in [
                                'notepad.exe', 'code.exe', 'winword.exe', 'excel.exe',  # Productivity apps
                                'powershell.exe', 'cmd.exe', 'python.exe'              # Development tools
                            ]):
                                graphics_weight = 0.2  # Medium graphics impact
                            elif any(app in proc_name for app in [
                                'system', 'service', 'svchost.exe'                     # System processes
                            ]):
                                graphics_weight = 0.1  # Low graphics impact
                                
                            if graphics_weight > 0:
                                proc_cpu = proc_info.get('cpu_percent', 0) or 0
                                proc_memory = proc_info.get('memory_percent', 0) or 0
                                
                                # Calculate graphics load contribution
                                process_load = (proc_cpu * 0.7 + proc_memory * 0.3) * graphics_weight
                                graphics_load += process_load
                                
                                if process_load > 1:  # Significant process
                                    high_graphics_processes += 1
                                
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            continue
                    
                    # Calculate base desktop composition load (integrated GPUs handle UI)
                    base_desktop_load = max(8, min(15, 8 + (memory_pressure * 0.1)))
                    
                    # Calculate total estimated GPU usage
                    system_factor = cpu_usage * 0.25  # CPU usage affects GPU indirectly
                    memory_factor = max(0, (memory_pressure - 50) * 0.1)  # High memory usage = more GPU work
                    process_factor = min(graphics_load, 40)  # Cap process-based estimation
                    active_apps_bonus = min(high_graphics_processes * 3, 15)  # Bonus for multiple graphics apps
                    
                    estimated_usage = base_desktop_load + system_factor + memory_factor + process_factor + active_apps_bonus
                    
                    # No random noise — report the honest estimate
                    final_usage = max(3, min(85, estimated_usage))
                    
                    # Boost floor for clearly-active systems
                    if cpu_usage > 20 or memory_pressure > 60 or high_graphics_processes > 2:
                        final_usage = max(final_usage, 10)
                    
                    return round(final_usage, 1)
                    
            except Exception:
                pass
            
            # Method 4: Unable to determine GPU usage — return None
            return None
                
        except Exception as e:
            pass
        
        # Final fallback — no fabricated value
        return None
    
    def _get_integrated_gpu_usage_fast(self, gpu_name: str) -> int:
        """Get integrated GPU usage quickly using cached detection."""
        try:
            # Use cached result if available and valid (5 seconds)
            if hasattr(self, '_cached_integrated_gpu_usage'):
                import time
                if time.time() - self._cached_integrated_gpu_time < 5:
                    return self._cached_integrated_gpu_usage
            
            usage = 0
            if self.psutil_available:
                cpu_usage = psutil.cpu_percent(interval=0.1)
                # Estimate GPU usage based on CPU activity
                if 'amd' in gpu_name.lower():
                    if cpu_usage > 50:
                        usage = int(15 + (cpu_usage - 50) * 0.5)
                    elif cpu_usage > 20:
                        usage = int(8 + (cpu_usage - 20) * 0.3)
                    else:
                        usage = int(5 + cpu_usage * 0.2)
                elif 'intel' in gpu_name.lower():
                    usage = int(max(3, cpu_usage * 0.3))
                else:
                    usage = int(max(5, cpu_usage * 0.25))
            
            # No random noise — keep honest heuristic value
            usage = max(0, min(100, usage))
            
            # Cache the result
            import time
            self._cached_integrated_gpu_usage = usage
            self._cached_integrated_gpu_time = time.time()
            
            return usage
            
        except Exception:
            return 15
    
    def _get_integrated_gpu_temperature_fast(self, gpu_name: str) -> int:
        """Get integrated GPU temperature quickly using cached detection."""
        try:
            # Use cached temperature if available (10 seconds)
            if hasattr(self, '_cached_gpu_temp') and hasattr(self, '_cached_gpu_temp_time'):
                import time
                if time.time() - self._cached_gpu_temp_time < 10:
                    return self._cached_gpu_temp.get(gpu_name, 0)
            
            temp = 0
            if 'amd' in gpu_name.lower():
                try:
                    cpu_temp = self._get_cpu_temperature()
                    temp = max(30, int(cpu_temp - 12)) if cpu_temp > 0 else 45
                except Exception:
                    temp = 45
            elif 'intel' in gpu_name.lower():
                try:
                    cpu_temp = self._get_cpu_temperature()
                    temp = max(25, int(cpu_temp - 18)) if cpu_temp > 0 else 40
                except Exception:
                    temp = 40
            
            # Cache the result
            import time
            if not hasattr(self, '_cached_gpu_temp'):
                self._cached_gpu_temp = {}
            self._cached_gpu_temp[gpu_name] = temp
            self._cached_gpu_temp_time = time.time()
            
            return temp
            
        except Exception:
            return 0
    
    def _get_chipset_metrics(self) -> Dict[str, Any]:
        """Get chipset and motherboard info using WMI."""
        def compute_chipset():
            chipset_data = {}
            
            if self.wmi_available:
                try:
                    # Initialize WMI connection fresh for this thread if needed
                    try:
                        wmi_root = self.wmi_root
                    except:
                        # Re-initialize WMI connection for thread safety
                        import wmi
                        wmi_root = wmi.WMI()
                    
                    # Motherboard info
                    for board in wmi_root.Win32_BaseBoard():
                        chipset_data['motherboard_manufacturer'] = board.Manufacturer if board.Manufacturer else "Unknown"
                        chipset_data['motherboard_product'] = board.Product if board.Product else "Unknown"
                        chipset_data['motherboard_version'] = board.Version if board.Version else "Unknown"
                        chipset_data['motherboard_serial'] = board.SerialNumber if board.SerialNumber else "Unknown"
                        break
                    
                    # System info
                    for system in wmi_root.Win32_ComputerSystem():
                        chipset_data['system_manufacturer'] = system.Manufacturer if system.Manufacturer else "Unknown"
                        chipset_data['system_model'] = system.Model if system.Model else "Unknown"
                        break
                    
                    # BIOS info
                    for bios in wmi_root.Win32_BIOS():
                        chipset_data['bios_manufacturer'] = bios.Manufacturer if bios.Manufacturer else "Unknown"
                        chipset_data['bios_version'] = bios.SMBIOSBIOSVersion if bios.SMBIOSBIOSVersion else "Unknown"
                        chipset_data['bios_date'] = str(bios.ReleaseDate)[:8] if bios.ReleaseDate else "Unknown"
                        break
                    
                    # Try to get chipset name from CPU or motherboard
                    chipset_name = "Unknown"
                    for cpu in wmi_root.Win32_Processor():
                        if cpu.Name:
                            cpu_name = cpu.Name.strip()
                            if "AMD" in cpu_name:
                                if "Ryzen" in cpu_name:
                                    chipset_name = "AMD Ryzen SOC"
                                else:
                                    chipset_name = "AMD Chipset"
                            elif "Intel" in cpu_name:
                                chipset_name = "Intel Chipset"
                            break
                    
                    chipset_data['chipset_name'] = chipset_name
                    
                    # Temperature sensors
                    chipset_data['temperature'] = self._get_chipset_temperature()
                    chipset_data['temperatures'] = self._get_all_thermal_sensors()
                    
                except Exception as e:
                    # On WMI failure, use fallback approach
                    chipset_data = self._get_chipset_fallback()
            else:
                # No WMI available, use fallback
                chipset_data = self._get_chipset_fallback()
            
            # Add platform info (this always works)
            chipset_data['platform_system'] = platform.system()
            chipset_data['platform_release'] = platform.release()
            chipset_data['platform_version'] = platform.version()
            chipset_data['platform_machine'] = platform.machine()
            chipset_data['platform_processor'] = platform.processor()
            
            return chipset_data
        
        return compute_chipset()
    
    def _get_chipset_fallback(self) -> Dict[str, Any]:
        """Fallback chipset detection for threading/WMI issues."""
        chipset_data = {}
        
        # Use platform module for basic info
        processor = platform.processor()
        
        # Set basic fallback values
        chipset_data['motherboard_manufacturer'] = "Unknown"
        chipset_data['motherboard_product'] = "Unknown" 
        chipset_data['motherboard_version'] = "Unknown"
        chipset_data['motherboard_serial'] = "Unknown"
        chipset_data['system_manufacturer'] = "Unknown"
        chipset_data['system_model'] = "Unknown"
        chipset_data['bios_manufacturer'] = "Unknown"
        chipset_data['bios_version'] = "Unknown"
        chipset_data['bios_date'] = "Unknown"
        
        # Try to derive chipset from processor info with better detection
        processor_upper = processor.upper()
        if "AMD" in processor_upper:
            if any(keyword in processor_upper for keyword in ["RYZEN", "5600", "5700", "5800", "5900", "7000", "8000"]):
                chipset_data['chipset_name'] = "AMD Ryzen SOC"
            else:
                chipset_data['chipset_name'] = "AMD Chipset"
        elif "INTEL" in processor_upper:
            if any(keyword in processor_upper for keyword in ["CORE", "I3", "I5", "I7", "I9"]):
                chipset_data['chipset_name'] = "Intel Core Chipset"
            else:
                chipset_data['chipset_name'] = "Intel Chipset"
        else:
            chipset_data['chipset_name'] = "Unknown Chipset"
        
        chipset_data['temperature'] = 0
        chipset_data['temperatures'] = "[]"
        
        return chipset_data
    
    def _get_network_metrics(self) -> Dict[str, Any]:
        """Get network metrics using psutil."""
        def compute_network():
            network_data = {'interfaces': [], 'stats': {}}
            
            if self.psutil_available:
                # Network interfaces
                interfaces = psutil.net_if_addrs()
                stats = psutil.net_if_stats()
                
                for interface_name, addresses in interfaces.items():
                    interface_info = {
                        'name': interface_name,
                        'addresses': []
                    }
                    
                    for addr in addresses:
                        addr_info = {
                            'family': str(addr.family),
                            'address': addr.address,
                            'netmask': addr.netmask,
                            'broadcast': addr.broadcast
                        }
                        interface_info['addresses'].append(addr_info)
                    
                    # Add interface statistics
                    if interface_name in stats:
                        stat = stats[interface_name]
                        interface_info['is_up'] = stat.isup
                        interface_info['duplex'] = str(stat.duplex)
                        interface_info['speed'] = stat.speed
                        interface_info['mtu'] = stat.mtu
                    
                    network_data['interfaces'].append(interface_info)
                
                # Network I/O statistics
                try:
                    net_io = psutil.net_io_counters()
                    if net_io:
                        network_data['stats'] = {
                            'bytes_sent': net_io.bytes_sent,
                            'bytes_recv': net_io.bytes_recv,
                            'packets_sent': net_io.packets_sent,
                            'packets_recv': net_io.packets_recv,
                            'errin': net_io.errin,
                            'errout': net_io.errout,
                            'dropin': net_io.dropin,
                            'dropout': net_io.dropout,
                            'mb_sent': round(net_io.bytes_sent / (1024 * 1024), 2),
                            'mb_recv': round(net_io.bytes_recv / (1024 * 1024), 2)
                        }
                except Exception:
                    pass
            
            return network_data
        
        return compute_network()
    
    def _get_system_metrics(self) -> Dict[str, Any]:
        """Get general system metrics using cached static data."""
        def compute_system():
            system_data = {}
            
            if self.psutil_available:
                # Boot time (dynamic)
                boot_time = psutil.boot_time()
                system_data['boot_time'] = boot_time
                system_data['uptime_seconds'] = time.time() - boot_time
                system_data['uptime_hours'] = round((time.time() - boot_time) / 3600, 1)
                
                # Process count (dynamic)
                system_data['process_count'] = len(psutil.pids())
                
                # Load averages (dynamic)
                system_data['cpu_count'] = psutil.cpu_count()
                system_data['cpu_percent'] = psutil.cpu_percent()
            
            # Use cached system info (static)
            if self._cache_initialized and 'system' in self._static_cache:
                system_cache = self._static_cache['system']
                system_data['hostname'] = system_cache.get('computer_name', platform.node())
                system_data['platform'] = f"{system_cache.get('os_name', 'Windows')} {system_cache.get('os_version', '10')} {system_cache.get('os_edition', '')}"
                system_data['architecture'] = system_cache.get('machine', platform.architecture()[0])
                system_data['os_name'] = system_cache.get('os_name', 'Windows')
                system_data['os_version'] = system_cache.get('os_version', '10')
                system_data['os_edition'] = system_cache.get('os_edition', 'Unknown')
            else:
                # Fallback to platform calls
                system_data['hostname'] = platform.node()
                system_data['platform'] = platform.platform()
                system_data['architecture'] = platform.architecture()[0]
                system_data['os_name'] = platform.system()
                system_data['os_version'] = self._get_windows_version()
                system_data['os_edition'] = self._get_windows_edition()
            
            # Add motherboard/BIOS info from cache
            if self._cache_initialized and 'motherboard' in self._static_cache:
                mb_cache = self._static_cache['motherboard']
                system_data['motherboard_manufacturer'] = mb_cache.get('manufacturer', 'Unknown')
                system_data['motherboard_product'] = mb_cache.get('product', 'Unknown')
                system_data['bios_version'] = mb_cache.get('bios_version', 'Unknown')
                system_data['bios_date'] = mb_cache.get('bios_date', 'Unknown')
            
            # Add current user information (dynamic)
            try:
                import getpass
                system_data['current_user'] = getpass.getuser()
            except Exception:
                system_data['current_user'] = 'Unknown'
            
            return system_data
        
        return compute_system()
    
    def _get_battery_metrics(self) -> Dict[str, Any]:
        """Get battery metrics using psutil."""
        def compute_battery():
            battery_data = {}
            
            if self.psutil_available:
                try:
                    battery = psutil.sensors_battery()
                    if battery:
                        battery_data['percent'] = round(battery.percent, 1)
                        battery_data['power_plugged'] = battery.power_plugged
                        battery_data['time_left'] = battery.secsleft if battery.secsleft != psutil.POWER_TIME_UNLIMITED else None
                        
                        if battery_data['time_left']:
                            battery_data['time_left_hours'] = round(battery_data['time_left'] / 3600, 1)
                        
                        battery_data['status'] = "Charging" if battery.power_plugged else "Discharging"
                    else:
                        battery_data['status'] = "No battery detected"
                except Exception as e:
                    battery_data['status'] = f"Error: {e}"
            
            return battery_data
        
        return compute_battery()

    def _get_cpu_metrics_safe(self) -> Dict[str, Any]:
        """Get CPU metrics safely without blocking."""
        cpu_data = {}
        
        try:
            if self.psutil_available:
                # Non-blocking CPU usage (uses previous interval data)
                cpu_data['usage_percent'] = round(psutil.cpu_percent(interval=None), 1)
                cpu_data['usage'] = cpu_data['usage_percent']
                
                # CPU frequency
                freq = psutil.cpu_freq()
                if freq:
                    cpu_data['frequency_mhz'] = round(freq.current, 1)
                    cpu_data['clock_speed'] = cpu_data['frequency_mhz']
                    cpu_data['frequency_max_mhz'] = round(freq.max, 1) if freq.max else 0
                
                # CPU core count
                cpu_data['cores_physical'] = psutil.cpu_count(logical=False)
                cpu_data['cores_logical'] = psutil.cpu_count(logical=True)
                
                # Get CPU temperature using the dedicated method
                cpu_temp = self._get_cpu_temperature()
                cpu_data['temperature'] = cpu_temp
                cpu_data['temperature_c'] = cpu_temp
                
                # Get CPU info from WMI (name, manufacturer, etc.)
                if self.wmi_available:
                    wmi_root = self._get_wmi_connection()
                    if wmi_root:
                        cpu_name_found = False
                        
                        # Method 1: Try standard Win32_Processor iteration
                        try:
                            processors = list(wmi_root.Win32_Processor())
                            
                            for cpu in processors:
                                cpu_name = cpu.Name.strip() if cpu.Name else "Unknown CPU"
                                cpu_data['name'] = cpu_name
                                cpu_data['manufacturer'] = cpu.Manufacturer if cpu.Manufacturer else "Unknown"
                                cpu_data['architecture'] = cpu.Architecture if cpu.Architecture else "Unknown"
                                cpu_data['max_clock_speed'] = cpu.MaxClockSpeed if cpu.MaxClockSpeed else 0
                                cpu_name_found = True
                                break  # Take first CPU
                                
                        except Exception as e:
                            pass
                        
                        # Method 2: Try query with explicit select
                        if not cpu_name_found:
                            try:
                                processors = wmi_root.query("SELECT Name, Manufacturer, Architecture, MaxClockSpeed FROM Win32_Processor")
                                
                                for cpu in processors:
                                    cpu_name = cpu.Name.strip() if cpu.Name else "Unknown CPU"
                                    cpu_data['name'] = cpu_name
                                    cpu_data['manufacturer'] = cpu.Manufacturer if cpu.Manufacturer else "Unknown"
                                    cpu_data['architecture'] = cpu.Architecture if cpu.Architecture else "Unknown"
                                    cpu_data['max_clock_speed'] = cpu.MaxClockSpeed if cpu.MaxClockSpeed else 0
                                    cpu_name_found = True
                                    break  # Take first CPU
                                    
                            except Exception as e:
                                pass
                        
                        # Fallback if no WMI method worked
                        if not cpu_name_found:
                            # Method 3: Use wmic command line (thread-safe)
                            try:
                                # Create startupinfo to hide console window
                                startupinfo = None
                                creationflags = 0
                                if sys.platform == "win32":
                                    startupinfo = subprocess.STARTUPINFO()
                                    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                                    startupinfo.wShowWindow = subprocess.SW_HIDE
                                    creationflags = subprocess.CREATE_NO_WINDOW
                                
                                result = subprocess_run([
                                    'wmic', 'cpu', 'get', 'Name,Manufacturer,Architecture,MaxClockSpeed', '/format:csv'
                                ], capture_output=True, text=True, timeout=5,
                                   startupinfo=startupinfo, creationflags=creationflags)
                                
                                if result.returncode == 0:
                                    lines = result.stdout.strip().split('\n')
                                    for line in lines[1:]:  # Skip header
                                        if line.strip() and ',' in line:
                                            parts = line.split(',')
                                            if len(parts) >= 4:
                                                cpu_name = parts[3].strip() if parts[3].strip() else "Unknown CPU"
                                                cpu_data['name'] = cpu_name
                                                cpu_data['manufacturer'] = parts[2].strip() if parts[2].strip() else "Unknown"
                                                cpu_name_found = True
                                                break
                            except Exception as e:
                                pass
                            
                            if not cpu_name_found:
                                cpu_data['name'] = "Unknown CPU"
                                cpu_data['manufacturer'] = "Unknown"
                    else:
                        # Direct wmic fallback when WMI connection fails
                        try:
                            # Create startupinfo to hide console window
                            startupinfo = None
                            creationflags = 0
                            if sys.platform == "win32":
                                startupinfo = subprocess.STARTUPINFO()
                                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                                startupinfo.wShowWindow = subprocess.SW_HIDE
                                creationflags = subprocess.CREATE_NO_WINDOW
                            
                            result = subprocess_run([
                                'wmic', 'cpu', 'get', 'Name,Manufacturer', '/format:csv'
                            ], capture_output=True, text=True, timeout=5,
                               startupinfo=startupinfo, creationflags=creationflags)
                            
                            if result.returncode == 0:
                                lines = result.stdout.strip().split('\n')
                                for line in lines[1:]:  # Skip header
                                    if line.strip() and ',' in line:
                                        parts = line.split(',')
                                        if len(parts) >= 3:
                                            cpu_name = parts[2].strip() if parts[2].strip() else "Unknown CPU"
                                            cpu_data['name'] = cpu_name
                                            cpu_data['manufacturer'] = parts[1].strip() if parts[1].strip() else "Unknown"
                                            break
                        except Exception as e:
                            cpu_data['name'] = "Unknown CPU"
                            cpu_data['manufacturer'] = "Unknown"
                
        except Exception as e:
            cpu_data = {'usage_percent': 0, 'temperature': 0}
        
        return cpu_data

    def _get_memory_metrics_safe(self) -> Dict[str, Any]:
        """Get memory metrics safely without blocking operations."""
        memory_data = {}
        
        try:
            if self.psutil_available:
                memory = psutil.virtual_memory()
                swap = psutil.swap_memory()
                
                memory_data = {
                    'used_percent': round(memory.percent, 1),
                    'used_gb': round(memory.used / (1024**3), 1),
                    'total_gb': round(memory.total / (1024**3), 1),
                    'available_gb': round(memory.available / (1024**3), 1),
                    'free_gb': round(memory.available / (1024**3), 1),
                    'cached_gb': round(memory.cached / (1024**3), 1) if hasattr(memory, 'cached') else 0,
                    'swap_used_gb': round(swap.used / (1024**3), 1),
                    'swap_total_gb': round(swap.total / (1024**3), 1),
                    'swap_percent': round(swap.percent, 1)
                }
            
            # Add basic memory module information via WMI (simplified)
            if self.wmi_available:
                try:
                    memory_modules = []
                    total_slots = 0
                    used_slots = 0
                    
                    # Get basic memory modules information (skip complex details for now)
                    for mem in self.wmi_root.Win32_PhysicalMemory():
                        if mem.Capacity:
                            module_info = {
                                'capacity_gb': round(int(mem.Capacity) / (1024**3), 1),
                                'speed_mhz': mem.Speed if mem.Speed else 0,
                                'manufacturer': mem.Manufacturer.strip() if mem.Manufacturer else 'Unknown',
                                'device_locator': mem.DeviceLocator if mem.DeviceLocator else 'Unknown'
                            }
                            memory_modules.append(module_info)
                            used_slots += 1
                    
                    # Get total memory slots (simplified)
                    try:
                        for slot in self.wmi_root.Win32_PhysicalMemoryArray():
                            if slot.MemoryDevices:
                                total_slots = slot.MemoryDevices
                                break
                    except:
                        total_slots = len(memory_modules)  # Fallback
                    
                    memory_data.update({
                        'modules': memory_modules,
                        'total_slots': total_slots,
                        'used_slots': used_slots,
                        'free_slots': max(0, total_slots - used_slots)
                    })
                    
                    # Calculate aggregate memory speed
                    if memory_modules:
                        speeds = [m['speed_mhz'] for m in memory_modules if m['speed_mhz'] > 0]
                        if speeds:
                            memory_data['memory_speed_mhz'] = max(speeds)
                        
                        # Memory configuration summary
                        memory_data['configuration'] = f"{len(memory_modules)}x{memory_modules[0]['capacity_gb']}GB" if memory_modules else "Unknown"
                        
                except Exception as e:
                    pass
                    
        except Exception as e:
            pass
        
        # Fallback data
        if not memory_data:
            memory_data = {
                'used_percent': 0,
                'used_gb': 0,
                'total_gb': 0,
                'available_gb': 0
            }
        
        return memory_data

    def _get_storage_metrics_safe(self) -> Dict[str, Any]:
        """Get storage metrics safely."""
        try:
            # Use the enhanced storage metrics function
            return self._get_storage_metrics()
        except Exception as e:
            # Return basic fallback data structure
            return {
                'drives': [],
                'drives_dict': {},
                'io_read_bytes': 0,
                'io_write_bytes': 0,
                'io_read_count': 0,
                'io_write_count': 0,
                'io_read_mb': 0.0,
                'io_write_mb': 0.0
            }
    
    def _get_disk_temperature(self, drive_name: str) -> float:
        """Get disk temperature for a specific drive."""
        try:
            if self.wmi_available:
                # Try to get disk temperature using WMI
                for disk in self.wmi_root.Win32_DiskDrive():
                    if disk.DeviceID and drive_name.replace(':', '').replace('\\', '') in disk.DeviceID:
                        # Check for SMART temperature data
                        try:
                            for smart in self.wmi_root.MSStorageDriver_FailurePredictData():
                                if smart.VendorSpecific:
                                    # Parse SMART data for temperature (simplified)
                                    temp_raw = smart.VendorSpecific[194] if len(smart.VendorSpecific) > 194 else None
                                    if temp_raw and 20 <= temp_raw <= 80:
                                        return float(temp_raw)
                        except:
                            pass
        except:
            pass
        return 0.0  # No temperature found

    def _get_gpu_metrics_safe(self) -> Dict[str, Any]:
        """Get GPU metrics safely using the unified GPU method."""
        try:
            return self._get_gpu_metrics()
        except Exception as e:
            return {'gpus': [], 'primary_gpu': {}}

    def _get_network_metrics_safe(self) -> Dict[str, Any]:
        """Get network metrics safely without blocking operations."""
        network_data = {}
        
        try:
            if self.psutil_available:
                # Get overall network I/O (this is fast and safe)
                net_io = psutil.net_io_counters()
                network_data = {
                    'bytes_sent': net_io.bytes_sent,
                    'bytes_recv': net_io.bytes_recv,
                    'packets_sent': net_io.packets_sent,
                    'packets_recv': net_io.packets_recv
                }
                
                # Get basic per-interface stats (keep it simple)
                interfaces = []
                net_io_per_nic = psutil.net_io_counters(pernic=True)
                
                for interface_name, stats in net_io_per_nic.items():
                    # Skip loopback and virtual interfaces
                    if any(skip in interface_name.lower() for skip in [
                        'loopback', 'isatap', 'teredo', 'vpn', 'hamachi', 'vmware', 'virtualbox'
                    ]):
                        continue
                        
                    interface_info = {
                        'name': interface_name,
                        'bytes_sent': stats.bytes_sent,
                        'bytes_recv': stats.bytes_recv,
                        'packets_sent': stats.packets_sent,
                        'packets_recv': stats.packets_recv
                    }
                    interfaces.append(interface_info)
                
                network_data['interfaces'] = interfaces
                
                # Calculate throughput if we have previous data
                current_time = time.time()
                if hasattr(self, '_last_network_time') and hasattr(self, '_last_network_data'):
                    time_diff = current_time - self._last_network_time
                    if time_diff > 0:
                        bytes_sent_diff = network_data['bytes_sent'] - self._last_network_data.get('bytes_sent', 0)
                        bytes_recv_diff = network_data['bytes_recv'] - self._last_network_data.get('bytes_recv', 0)
                        
                        network_data['throughput'] = {
                            'upload_bps': max(0, bytes_sent_diff / time_diff),
                            'download_bps': max(0, bytes_recv_diff / time_diff),
                            'upload_kbps': max(0, (bytes_sent_diff / time_diff) / 1024),
                            'download_kbps': max(0, (bytes_recv_diff / time_diff) / 1024)
                        }
                
                # Store current data for next calculation
                self._last_network_time = current_time
                self._last_network_data = {
                    'bytes_sent': network_data['bytes_sent'],
                    'bytes_recv': network_data['bytes_recv']
                }
                
        except Exception as e:
            pass
        
        # Fallback data
        if not network_data:
            network_data = {
                'bytes_sent': 0, 
                'bytes_recv': 0,
                'packets_sent': 0,
                'packets_recv': 0
            }
        
        return network_data

    def _get_system_metrics_safe(self) -> Dict[str, Any]:
        """Get comprehensive system information safely with optimized caching."""
        system_data = {}
        
        try:
            if self.psutil_available:
                boot_time = psutil.boot_time()
                uptime_seconds = time.time() - boot_time
                
                # Get accurate Windows version
                windows_version = self._get_windows_version()
                windows_edition = self._get_windows_edition()
                
                system_data = {
                    'uptime_hours': round(uptime_seconds / 3600, 1),
                    'boot_time': datetime.fromtimestamp(boot_time).strftime('%Y-%m-%d %H:%M:%S'),
                    'platform': platform.system(),
                    'release': windows_version,  # Use accurate Windows version
                    'machine': platform.machine(),
                    'processor': platform.processor(),
                    'architecture': platform.architecture()[0],
                    'windows_edition': windows_edition  # Add Windows edition info
                }
                
            # Add system information that the UI expects
            system_info = self._get_system_info_for_chipset()
            system_data.update(system_info)
            
            # Use very slow cache for WMI system info (5 minutes)
            def get_wmi_system_info():
                wmi_data = {}
                if self.wmi_available:
                    
                    # Get computer system info
                    try:
                        cs_results = list(self.wmi_root.Win32_ComputerSystem())
                        if cs_results:
                            cs = cs_results[0]
                            wmi_data.update({
                                'computer_name': cs.Name or 'Unknown',
                                'manufacturer': cs.Manufacturer or 'Unknown',
                                'model': cs.Model or 'Unknown',
                                'total_physical_memory': round(int(cs.TotalPhysicalMemory) / (1024**3), 2) if cs.TotalPhysicalMemory else 0,
                                'domain': cs.Domain or 'Unknown',
                                'workgroup': cs.Workgroup or 'Unknown'
                            })
                        else:
                            raise Exception("No results from Win32_ComputerSystem")
                    except Exception as e:
                        # WMI system query failed, use fallback
                        import socket
                        try:
                            computer_name = socket.gethostname()
                            wmi_data.update({
                                'computer_name': computer_name,
                                'manufacturer': 'Unavailable',
                                'model': 'Unavailable',
                                'total_physical_memory': round(psutil.virtual_memory().total / (1024**3), 2) if self.psutil_available else 0,
                                'domain': 'WORKGROUP',
                                'workgroup': 'WORKGROUP'
                            })
                        except Exception:
                            wmi_data.update({
                                'computer_name': 'Unknown',
                                'manufacturer': 'Unavailable',
                                'model': 'Unavailable',
                                'total_physical_memory': round(psutil.virtual_memory().total / (1024**3), 2) if self.psutil_available else 0,
                                'domain': 'WORKGROUP',
                                'workgroup': 'WORKGROUP'
                            })
                    
                    # Get BIOS information
                    try:
                        bios_results = list(self.wmi_root.Win32_BIOS())
                        if bios_results:
                            bios = bios_results[0]
                            wmi_data.update({
                                'bios_manufacturer': bios.Manufacturer or 'Unknown',
                                'bios_version': bios.SMBIOSBIOSVersion or 'Unknown',
                                'bios_date': bios.ReleaseDate[:8] if bios.ReleaseDate else 'Unknown'
                            })
                        else:
                            raise Exception("No results from Win32_BIOS")
                    except Exception as e:
                        # BIOS query failed, use fallback
                        wmi_data.update({
                            'bios_manufacturer': 'Unavailable',
                            'bios_version': 'Unavailable',
                            'bios_date': 'Unavailable'
                        })
                    
                    # Get Operating System details
                    try:
                        os_results = list(self.wmi_root.Win32_OperatingSystem())
                        if os_results:
                            os_info = os_results[0]
                            wmi_data.update({
                                'os_name': os_info.Caption or 'Unknown',
                                'os_version': os_info.Version or 'Unknown',
                                'os_build': os_info.BuildNumber or 'Unknown',
                                'os_architecture': os_info.OSArchitecture or 'Unknown',
                                'install_date': os_info.InstallDate[:8] if os_info.InstallDate else 'Unknown',
                                'registered_user': os_info.RegisteredUser or 'Unknown'
                            })
                        else:
                            raise Exception("No results from Win32_OperatingSystem")
                    except Exception as e:
                        # OS query failed, use accurate Windows detection
                        windows_version = self._get_windows_version()
                        windows_edition = self._get_windows_edition()
                        wmi_data.update({
                            'os_name': f"Windows {windows_version} {windows_edition}",
                            'os_version': platform.version(),
                            'os_build': platform.win32_ver()[1] if hasattr(platform, 'win32_ver') else 'Unknown',
                            'os_architecture': platform.machine(),
                            'install_date': 'Unknown',
                            'registered_user': 'Unknown'
                        })
                    
                    
                    # SKIP expensive CPU query that causes UI freezing
                    # Skip: Win32_Processor() - causes scroll freezing
                else:
                    # No WMI available at all, use comprehensive fallback
                    import socket
                    import platform
                    try:
                        computer_name = socket.gethostname()
                    except:
                        computer_name = 'Unknown'
                    
                    wmi_data.update({
                        'computer_name': computer_name,
                        'manufacturer': 'Unavailable',
                        'model': 'Unavailable',
                        'total_physical_memory': round(psutil.virtual_memory().total / (1024**3), 2) if self.psutil_available else 0,
                        'domain': 'WORKGROUP',
                        'workgroup': 'WORKGROUP',
                        'bios_manufacturer': 'Unavailable',
                        'bios_version': 'Unavailable',
                        'bios_date': 'Unavailable',
                        'os_name': f"Windows {self._get_windows_version()} {self._get_windows_edition()}",
                        'os_version': platform.version(),
                        'os_build': platform.win32_ver()[1] if hasattr(platform, 'win32_ver') else 'Unavailable',
                        'os_architecture': platform.machine(),
                        'install_date': 'Unavailable',
                        'registered_user': 'Unavailable'
                    })
                    
                return wmi_data
            
            # Get WMI data with very slow caching to prevent UI blocking
            wmi_system_data = get_wmi_system_info()
            system_data.update(wmi_system_data)
            
            # Add current user information
            try:
                import getpass
                system_data['current_user'] = getpass.getuser()
            except:
                pass
            
            # Ensure UI-expected keys exist — never fabricate vendor-specific values
            if 'os_name' not in system_data or system_data.get('os_name') == 'Unknown':
                platform_name = system_data.get('platform', 'Windows')
                release = system_data.get('release', '')
                system_data['os_name'] = f"Windows {release}".strip() if platform_name == 'Windows' else platform_name
            
            if 'os_build' not in system_data or system_data.get('os_build') == 'Unknown':
                try:
                    system_data['os_build'] = platform.win32_ver()[1] if hasattr(platform, 'win32_ver') else 'Unavailable'
                except Exception:
                    system_data['os_build'] = 'Unavailable'
            
            for key in ('manufacturer', 'model', 'bios_version'):
                if key not in system_data or system_data.get(key) == 'Unknown':
                    system_data[key] = 'Unavailable'
                
                    
        except Exception as e:
            pass
        
        
        # Fallback data
        if not system_data:
            system_data = {
                'uptime_hours': 0, 
                'boot_time': 'Unknown',
                'platform': 'Unknown',
                'release': 'Unknown'
            }
        
        return system_data

    def _get_chipset_metrics_safe(self) -> Dict[str, Any]:
        """Get chipset/motherboard metrics safely using the unified method."""
        try:
            chipset_data = self._get_chipset_metrics()
            
            # Enhance with better temperature detection
            if chipset_data.get('temperature', 0) == 0:
                # Try alternative methods for PCH temperature
                pch_temp = self._get_pch_temperature_enhanced()
                chipset_data['temperature'] = pch_temp
                chipset_data['temperature_c'] = pch_temp
            
            # Add system information that the UI expects
            system_info = self._get_system_info_for_chipset()
            chipset_data.update(system_info)
                
            return chipset_data
        except Exception as e:
            # Use the proper fallback method that handles threading issues
            return self._get_chipset_fallback()
    
    def _get_system_info_for_chipset(self) -> Dict[str, Any]:
        """Get system information specifically for chipset display."""
        system_info = {}
        
        try:
            if self.wmi_available:
                wmi_connection = self._get_wmi_connection()
                if wmi_connection:
                    # Get computer system info
                    try:
                        cs_results = list(wmi_connection.Win32_ComputerSystem())
                        if cs_results:
                            cs = cs_results[0]
                            system_info.update({
                                'computer_name': cs.Name or 'Unknown',
                                'manufacturer': cs.Manufacturer or 'Unknown',
                                'model': cs.Model or 'Unknown',
                                'total_physical_memory': round(int(cs.TotalPhysicalMemory) / (1024**3), 2) if cs.TotalPhysicalMemory else 0,
                                'domain': cs.Domain or 'Unknown',
                                'workgroup': cs.Workgroup or 'Unknown'
                            })
                    except Exception:
                        pass
                    
                    # Get OS information
                    try:
                        os_results = list(wmi_connection.Win32_OperatingSystem())
                        if os_results:
                            os_info = os_results[0]
                            windows_version = self._get_windows_version()
                            windows_edition = self._get_windows_edition()
                            system_info.update({
                                'os_name': f"Windows {windows_version} {windows_edition}",
                                'os_version': os_info.Version or 'Unknown',
                                'os_build': os_info.BuildNumber or 'Unknown',
                                'os_architecture': os_info.OSArchitecture or 'Unknown',
                                'registered_user': os_info.RegisteredUser or 'Unknown'
                            })
                    except Exception:
                        # Fallback for OS info
                        windows_version = self._get_windows_version()
                        windows_edition = self._get_windows_edition()
                        system_info.update({
                            'os_name': f"Windows {windows_version} {windows_edition}",
                            'os_version': 'Unknown',
                            'os_build': 'Unknown',
                            'os_architecture': 'Unknown',
                            'registered_user': 'Unknown'
                        })
                    
                    # Get processor information
                    try:
                        proc_results = list(wmi_connection.Win32_Processor())
                        if proc_results:
                            proc = proc_results[0]
                            system_info['processor_name'] = proc.Name or 'Unknown'
                    except Exception:
                        system_info['processor_name'] = 'Unknown'
                    
                    # Get BIOS information
                    try:
                        bios_results = list(wmi_connection.Win32_BIOS())
                        if bios_results:
                            bios = bios_results[0]
                            # Use the most descriptive BIOS identifier available
                            bios_version = bios.Name or bios.Version or bios.Description or 'Unknown'
                            system_info['bios_version'] = bios_version
                    except Exception:
                        system_info['bios_version'] = 'Unknown'
            
            # Fallback if WMI failed
            if not system_info:
                import socket
                # Fallback without WMI
                try:
                    computer_name = socket.gethostname()
                except:
                    computer_name = 'Unknown'
                
                windows_version = self._get_windows_version()
                windows_edition = self._get_windows_edition()
                
                system_info = {
                    'computer_name': computer_name,
                    'manufacturer': 'Unknown',
                    'model': 'Unknown',
                    'os_name': f"Windows {windows_version} {windows_edition}",
                    'os_version': 'Unknown',
                    'os_build': 'Unknown',
                    'processor_name': 'Unknown'
                }
                
        except Exception:
            # Final fallback
            windows_version = self._get_windows_version()
            windows_edition = self._get_windows_edition()
            system_info = {
                'computer_name': 'Unknown',
                'manufacturer': 'Unknown',
                'model': 'Unknown', 
                'os_name': f"Windows {windows_version} {windows_edition}",
                'processor_name': 'Unknown'
            }
        
        return system_info
    
    def _get_pch_temperature_enhanced(self) -> float:
        """Enhanced PCH temperature detection with multiple methods."""
        try:
            # Method 1: Direct thermal zone scanning
            if self.wmi_available:
                try:
                    wmi_thermal = wmi.WMI(namespace="root\\wmi")
                    for sensor in wmi_thermal.MSAcpi_ThermalZoneTemperature():
                        if sensor.CurrentTemperature:
                            temp_c = (sensor.CurrentTemperature / 10.0) - 273.15
                            if 20 <= temp_c <= 120:  # Reasonable PCH temperature range
                                return round(temp_c, 1)
                except Exception as e:
                    pass
                
                # Method 2: Temperature probes
                try:
                    for probe in self.wmi_root.Win32_TemperatureProbe():
                        if probe.CurrentReading:
                            temp_c = (probe.CurrentReading / 10.0) - 273.15
                            if 20 <= temp_c <= 120:
                                return round(temp_c, 1)
                except Exception as e:
                    pass
                
                # Method 3: Check all thermal sensors and pick a reasonable one
                all_sensors = self._get_all_thermal_sensors()
                for sensor in all_sensors:
                    temp = sensor.get('temperature_c', 0)
                    if 30 <= temp <= 90:  # PCH typically runs in this range
                        return temp
                        
        except Exception as e:
            pass
        
        return 0.0  # No temperature found
    def _get_battery_metrics_safe(self) -> Dict[str, Any]:
        """Get battery metrics safely without blocking operations."""
        battery_data = {}
        
        try:
            # Try psutil first (this is safe and fast)
            if self.psutil_available:
                battery = psutil.sensors_battery()
                if battery:
                    battery_data = {
                        'percent': round(battery.percent, 1),
                        'power_plugged': battery.power_plugged,
                        'time_left': battery.secsleft if battery.secsleft != psutil.POWER_TIME_UNLIMITED else None
                    }
            
            # Enhance with basic WMI data (skip complex queries for now)
            if self.wmi_available and battery_data:
                try:
                    # Get basic battery information
                    for bat in self.wmi_root.Win32_Battery():
                        if bat.Name:
                            battery_data.update({
                                'name': bat.Name,
                                'chemistry': bat.Chemistry if bat.Chemistry else 'Unknown',
                                'status': bat.Status if bat.Status else 'Unknown'
                            })
                            break
                except Exception as e:
                    pass
            
            # If no battery found, assume desktop
            if not battery_data:
                battery_data = {'no_battery': True, 'message': 'Desktop system (no battery)'}
                    
        except Exception as e:
            battery_data = {'error': str(e)}
        
        return battery_data

    def _get_cpu_fast_metrics_safe(self) -> Dict[str, Any]:
        """Get fast CPU metrics for real-time updates - using cached static data."""
        cpu_data = {}
        
        try:
            if self.psutil_available:
                # Get CPU usage without interval (instant, non-blocking)
                cpu_data['usage_percent'] = round(psutil.cpu_percent(interval=None), 1)
                cpu_data['usage'] = cpu_data['usage_percent']
                
                # Get per-core CPU usage (fast, no interval)
                try:
                    per_core_usage = psutil.cpu_percent(interval=None, percpu=True)
                    cpu_data['per_core_usage'] = [round(usage, 1) for usage in per_core_usage]
                except Exception:
                    cpu_data['per_core_usage'] = []
                
                # Get current frequency (fast)
                freq = psutil.cpu_freq()
                if freq:
                    cpu_data['frequency_mhz'] = round(freq.current, 1)
                    cpu_data['clock_speed'] = cpu_data['frequency_mhz']
                
                # Use cached static data for CPU info (much faster than WMI)
                if self._cache_initialized and 'cpu' in self._static_cache:
                    cpu_cache = self._static_cache['cpu']
                    cpu_data['cores'] = cpu_cache.get('cores_physical', psutil.cpu_count(logical=False))
                    cpu_data['threads'] = cpu_cache.get('cores_logical', psutil.cpu_count(logical=True))
                    cpu_data['name'] = cpu_cache.get('name', 'Unknown CPU')
                else:
                    # Fallback to psutil and simple cache
                    cpu_data['cores'] = psutil.cpu_count(logical=False)
                    cpu_data['threads'] = psutil.cpu_count(logical=True)
                    # Use old single-value cache as fallback
                    if not hasattr(self, '_cached_cpu_name'):
                        self._cached_cpu_name = self._get_cpu_name()
                    cpu_data['name'] = self._cached_cpu_name
                
                # Add CPU temperature (fast method)
                cpu_temp = self._get_cpu_temperature()
                cpu_data['temperature'] = cpu_temp
                cpu_data['temperature_c'] = cpu_temp
            else:
                # Minimal fallback
                cpu_data = {
                    'usage_percent': 0,
                    'usage': 0,
                    'frequency_mhz': 0,
                    'clock_speed': 0,
                    'cores': 1,
                    'threads': 1,
                    'name': 'Unknown CPU'
                }
        except Exception as e:
            cpu_data = {'error': str(e), 'name': 'Unknown CPU'}
        
        return cpu_data
    
    def _get_memory_fast_metrics_safe(self) -> Dict[str, Any]:
        """Get fast memory metrics for real-time updates."""
        memory_data = {}
        
        try:
            if self.psutil_available:
                # Virtual memory (fast)
                vmem = psutil.virtual_memory()
                memory_data = {
                    'total_gb': round(vmem.total / (1024**3), 1),
                    'used_gb': round(vmem.used / (1024**3), 1),
                    'available_gb': round(vmem.available / (1024**3), 1),
                    'used_percent': round(vmem.percent, 1),  # UI expects this key
                    'usage_percent': round(vmem.percent, 1),
                    'usage': round(vmem.percent, 1),  # Compatibility
                    'total_bytes': vmem.total,  # Add byte values for HardwareCard
                    'used_bytes': vmem.used,
                    'available_bytes': vmem.available
                }
            else:
                # psutil unavailable — do not fabricate memory values
                memory_data = {
                    'total_gb': 0,
                    'used_gb': 0,
                    'available_gb': 0,
                    'used_percent': 0,
                    'usage_percent': 0,
                    'usage': 0
                }
        except Exception as e:
            memory_data = {'error': str(e)}
        
        return memory_data
    
    def _get_gpu_fast_metrics_safe(self) -> Dict[str, Any]:
        """Get fast GPU metrics for real-time updates."""
        gpu_data = {'gpus': [], 'primary_gpu': None}
        
        try:
            # NVIDIA GPUs
            if self.nvidia_available:
                try:
                    device_count = pynvml.nvmlDeviceGetCount()
                    for i in range(device_count):
                        handle = pynvml.nvmlDeviceGetHandleByIndex(i)
                        
                        util = pynvml.nvmlDeviceGetUtilizationRates(handle)
                        mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
                        total_gb = mem_info.total / (1024**3)
                        used_gb = mem_info.used / (1024**3)
                        
                        try:
                            temperature = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
                        except Exception:
                            temperature = 0
                        
                        try:
                            gpu_name = pynvml.nvmlDeviceGetName(handle)
                            if isinstance(gpu_name, bytes):
                                gpu_name = gpu_name.decode('utf-8')
                        except Exception:
                            gpu_name = f"NVIDIA GPU {i}"
                        
                        gpu_info = {
                            'id': i,
                            'name': gpu_name,
                            'usage_percent': util.gpu,
                            'usage': util.gpu,
                            'gpu_usage_percent': util.gpu,
                            'memory_total_gb': round(total_gb, 1),
                            'memory_used_gb': round(used_gb, 1),
                            'memory_total_mb': round(total_gb * 1024, 0),
                            'memory_used_mb': round(used_gb * 1024, 0),
                            'memory_usage_percent': round((used_gb / total_gb) * 100, 1),
                            'temperature_c': temperature,
                            'clock_speed_mhz': 0,
                            'vendor': 'NVIDIA',
                            'type': 'discrete'  # NVIDIA cards are always dedicated/discrete
                        }
                        
                        gpu_data['gpus'].append(gpu_info)
                        
                except Exception:
                    pass
            
            # Integrated GPUs (AMD/Intel)
            if self.wmi_available:
                try:
                    wmi_connection = self._get_wmi_connection()
                    if wmi_connection:
                        for video_controller in wmi_connection.Win32_VideoController():
                            if video_controller.Name and video_controller.Name not in [gpu['name'] for gpu in gpu_data['gpus']]:
                                gpu_name = video_controller.Name
                                
                                # Correctly classify GPU type and vendor
                                # AMD Radeon(TM) Graphics = integrated (built into CPU/APU)
                                # AMD Radeon RX/HD = discrete
                                # Intel UHD/Iris = integrated  
                                gpu_type = "integrated"  # Default assumption for WMI GPUs
                                vendor = "Unknown"
                                
                                if 'amd' in gpu_name.lower() or 'radeon' in gpu_name.lower():
                                    vendor = 'AMD'
                                    # Check if it's a discrete AMD GPU
                                    if any(keyword in gpu_name.lower() for keyword in [
                                        "radeon rx", "radeon r9", "radeon r7", "radeon hd"
                                    ]):
                                        gpu_type = "discrete"
                                elif 'intel' in gpu_name.lower():
                                    vendor = 'Intel'
                                    gpu_type = "integrated"  # Intel GPUs are typically integrated
                                elif 'nvidia' in gpu_name.lower():
                                    vendor = 'NVIDIA'
                                    gpu_type = "discrete"  # Skip if already handled above
                                
                                gpu_usage = self._get_integrated_gpu_usage_fast(gpu_name)
                                
                                memory_total_mb = 0
                                memory_used_mb = 0
                                if gpu_type == "integrated" and 'amd' in gpu_name.lower():
                                    memory_total_mb = 512  # Typical shared memory for AMD integrated
                                
                                # Get temperature with better detection
                                temperature = 0
                                try:
                                    if gpu_type == "integrated":
                                        temperature = self._get_integrated_gpu_temperature_fast(gpu_name)
                                    # For discrete AMD cards, try the full temperature method
                                    elif gpu_type == "discrete" and 'amd' in gpu_name.lower():
                                        temperature = self._get_integrated_gpu_temperature(gpu_name)  # This works for discrete AMD too
                                except Exception:
                                    temperature = 0
                                
                                integrated_gpu = {
                                    'id': len(gpu_data['gpus']),
                                    'name': gpu_name,
                                    'usage_percent': gpu_usage,
                                    'usage': gpu_usage,
                                    'gpu_usage_percent': gpu_usage,
                                    'memory_total_gb': round(memory_total_mb / 1024, 1),
                                    'memory_used_gb': round(memory_used_mb / 1024, 1),
                                    'memory_total_mb': memory_total_mb,
                                    'memory_used_mb': memory_used_mb,
                                    'memory_usage_percent': 0,
                                    'temperature_c': temperature,
                                    'clock_speed_mhz': 0,
                                    'vendor': vendor,
                                    'type': gpu_type  # Add the correct GPU type
                                }
                                
                                gpu_data['gpus'].append(integrated_gpu)
                                
                except Exception:
                    if not gpu_data['gpus']:
                        gpu_data['gpus'].append({
                            'id': 0,
                            'name': 'Integrated Graphics',
                            'usage_percent': 0,
                            'usage': 0,
                            'gpu_usage_percent': 0,
                            'memory_total_gb': 0.0,
                            'memory_used_gb': 0.0,
                            'memory_total_mb': 0,
                            'memory_used_mb': 0,
                            'memory_usage_percent': 0,
                            'temperature_c': 0,
                            'clock_speed_mhz': 0,
                            'vendor': 'Integrated'
                        })
            
            # Set primary GPU
            if gpu_data['gpus']:
                gpu_data['primary_gpu'] = gpu_data['gpus'][0]['name']
            else:
                gpu_data = {
                    'gpus': [{
                        'id': 0,
                        'name': 'Unknown Graphics',
                        'usage_percent': 0,
                        'usage': 0,
                        'gpu_usage_percent': 0,
                        'memory_total_gb': 0.0,
                        'memory_used_gb': 0.0,
                        'memory_total_mb': 0,
                        'memory_used_mb': 0,
                        'memory_usage_percent': 0,
                        'temperature_c': 0,
                        'clock_speed_mhz': 0,
                        'vendor': 'Unknown'
                    }],
                    'primary_gpu': 'Unknown Graphics'
                }
                        
        except Exception as e:
            gpu_data = {'gpus': [], 'primary_gpu': None, 'error': str(e)}
        
        return gpu_data


def get_unified_monitor() -> UnifiedHardwareMonitor:
    """Get a singleton instance of the unified hardware monitor."""
    if not hasattr(get_unified_monitor, '_instance'):
        get_unified_monitor._instance = UnifiedHardwareMonitor()
    return get_unified_monitor._instance


# For backward compatibility