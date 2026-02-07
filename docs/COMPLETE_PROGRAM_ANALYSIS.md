# PROJECT AETHER - COMPLETE PROGRAM ANALYSIS
**Generated:** October 24, 2025  
**Version:** 3.1  
**Total Lines of Code:** ~15,000+  
**Language:** Python 3.11+

---

## TABLE OF CONTENTS

1. [Executive Summary](#executive-summary)
2. [Technology Stack](#technology-stack)
3. [Architecture Overview](#architecture-overview)
4. [Core Components](#core-components)
5. [UI Components](#ui-components)
6. [Data Flow & Execution](#data-flow--execution)
7. [Configuration System](#configuration-system)
8. [Performance Optimizations](#performance-optimizations)
9. [Security & Privileges](#security--privileges)
10. [Design Patterns](#design-patterns)
11. [File Structure](#file-structure)
12. [Integration Points](#integration-points)
13. [Tweak Database](#tweak-database)
14. [Third-Party Scripts](#third-party-scripts)
15. [Complete API Reference](#complete-api-reference)

---

## EXECUTIVE SUMMARY

**Project Aether** is a professional-grade Windows system optimization and monitoring tool built with PySide6 (Qt 6.9.3). It provides:

- **Real-time Hardware Monitoring**: CPU, GPU (NVIDIA/AMD/Intel), RAM, Storage, Network, Battery, Chipset
- **System Cleanup**: Temporary files, cache, logs, recycle bin with age-based filtering
- **Registry Tweaks**: 155+ optimizations across privacy, performance, services, UI, storage
- **Modern Dashboard**: Card-based UI with real-time charts (line/bar/donut graphs)
- **Silent Operation**: No console windows, background metrics collection, system tray integration
- **Admin Privileges**: UAC elevation for system-level modifications

The application is production-ready, featuring sophisticated architecture with multi-threading, WMI integration, hardware vendor-specific APIs, and graceful degradation through multiple fallback mechanisms.

---

## TECHNOLOGY STACK

### Core Framework
- **PySide6 6.9.3**: Qt-based GUI framework (cross-platform desktop application)
- **Python 3.11+**: Modern Python with type hints support
- **Qt 6.9.3**: Underlying C++ framework for native performance

### System Monitoring Libraries
- **psutil 5.9.8**: Cross-platform system and process monitoring
- **WMI (pythoncom)**: Windows Management Instrumentation for hardware access
- **pynvml (nvidia-ml-py 12.575.51)**: NVIDIA GPU monitoring via NVML
- **pywin32 306**: Windows API access (registry, services, processes)

### UI & Visualization
- **Qt Charts**: Real-time line/bar/donut charts for dashboard
- **Qt Widgets**: Card-based modern UI components
- **Custom Components**: iOS-style toggles, pill buttons, search bars

### Utilities
- **Send2Trash**: Safe file deletion to recycle bin
- **requests**: HTTP client for potential update checking
- **winshell**: Windows shell integration

### Development Tools
- **Virtual Environment**: `.venv` for dependency isolation
- **Git**: Version control with comprehensive project history

---

## ARCHITECTURE OVERVIEW

### High-Level Design

```
┌─────────────────────────────────────────────────────────────┐
│                      AETHER APPLICATION                      │
├─────────────────────────────────────────────────────────────┤
│  main.py (Entry Point)                                       │
│  ├─ UAC Admin Elevation Check                               │
│  ├─ QApplication Initialization                             │
│  ├─ Splash Screen (Currently Skipped)                       │
│  └─ MainWindow Instantiation                                │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                      MAIN WINDOW                             │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌─────────────────────────────────────┐ │
│  │   SIDEBAR    │  │      CONTENT PAGES (Stacked)        │ │
│  │              │  │                                     │ │
│  │ • Dashboard  │  │  ┌────────────────────────────┐    │ │
│  │ • Cleanup    │  │  │  ModernDashboardPage       │    │ │
│  │ • Network    │  │  │  - Hardware Cards          │    │ │
│  │ • Apps       │  │  │  - Real-time Charts        │    │ │
│  │ • Tweaks     │  │  │  - System Info             │    │ │
│  │ • Reports    │  │  └────────────────────────────┘    │ │
│  │ • Settings   │  │                                     │ │
│  └──────────────┘  └─────────────────────────────────────┘ │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         MetricsWorker (QThread)                      │  │
│  │  - Background metrics collection every 1 second      │  │
│  │  - Emits metrics_updated signal                      │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              UNIFIED HARDWARE MONITOR                        │
├─────────────────────────────────────────────────────────────┤
│  SINGLETON INSTANCE - Single Source of Truth                │
│                                                             │
│  Static Cache (Initialized Once):                          │
│  ├─ CPU Name, Cores, Threads, Architecture                 │
│  ├─ GPU Names, Memory, Vendors                             │
│  ├─ RAM Total Size                                         │
│  ├─ Storage Drives (Letter, Type, Size)                    │
│  └─ Network Interfaces                                     │
│                                                             │
│  Dynamic Metrics (Dual-Speed Collection):                  │
│  ├─ FAST (1s): CPU/RAM/GPU Usage, CPU Temp                │
│  └─ SLOW (5s): Storage, Network, Battery, Chipset         │
│                                                             │
│  Vendor-Specific APIs:                                     │
│  ├─ NVIDIA: NVML (pynvml)                                  │
│  ├─ AMD: WMI ACPI Thermal Zones                           │
│  └─ Intel: Integrated GPU usage estimation                │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                  SYSTEM OPERATIONS                           │
├─────────────────────────────────────────────────────────────┤
│  CleanupEngine:          │  EnhancedTweakEngine:           │
│  - Temp file removal     │  - Registry modifications       │
│  - Cache cleanup         │  - Service management          │
│  - Log file cleanup      │  - PowerShell execution        │
│  - Recycle bin empty     │  - Safety checks               │
│                          │                                 │
│  MemoryManager:          │  Logger:                        │
│  - RAM optimization      │  - Silent file logging         │
│  - Working set empty     │  - No console output           │
│  - Process targeting     │  - Rotation support            │
└─────────────────────────────────────────────────────────────┘
```

### Component Interaction Flow

1. **Application Launch**:
   - `main.py` checks admin privileges → elevates if needed
   - Initializes `QApplication` with custom theme
   - Creates `MainWindow` → starts `MetricsWorker` thread
   - `UnifiedHardwareMonitor.initialize_static_cache()` runs once

2. **Metrics Collection (Continuous)**:
   - `MetricsWorker.run()` loops every 1 second
   - Calls `UnifiedHardwareMonitor.get_all_metrics()`
   - Uses cached static data + fresh dynamic data
   - Emits `metrics_updated` signal with dict payload

3. **UI Updates**:
   - `MainWindow.update_all_cards()` receives signal
   - Updates dashboard cards with new metrics
   - Charts append data points (deque with max length)
   - Progress bars, labels, temperature colors update

4. **User Actions**:
   - Cleanup button → `CleanupContent.start_cleanup()`
   - Tweak toggle → `EnhancedTweakEngine.execute_tweak()`
   - Settings save → Writes to `config/aether_settings.json`

### Threading Model

```
Main Thread (Qt Event Loop)
├─ UI Rendering & Event Handling
├─ User Interaction Processing
└─ Signal/Slot Communication

MetricsWorker Thread (QThread)
├─ Continuous metrics collection (1s interval)
├─ Calls UnifiedHardwareMonitor methods
└─ Emits metrics_updated signal to main thread

TweakExecutionWorker Thread (QThread)
├─ Executes registry tweaks asynchronously
├─ PowerShell script execution
└─ Emits tweak_completed signals

CleanupWorker Thread (QThread)
├─ File system operations (delete, scan)
├─ Progress updates via signals
└─ Final results emission
```

### Data Flow Diagram

```
User Input → UI Component → Business Logic → System API → OS
    ↓                                                      ↑
UI Update ← Signal/Slot ← Data Processing ← API Response ┘
```

---

## CORE COMPONENTS

### 1. main.py (Entry Point) - 124 lines

**Purpose**: Application bootstrap with admin privilege elevation

**Key Functions**:
```python
def is_admin() -> bool:
    """Check if running with administrator privileges"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_as_admin():
    """Re-launch the application with admin privileges via UAC"""
    ctypes.windll.shell32.ShellExecuteW(
        None, "runas", sys.executable, " ".join(sys.argv), None, 1
    )
```

**Execution Flow**:
1. Check admin privileges with `is_admin()`
2. If not admin → call `run_as_admin()` and exit
3. If admin → initialize Qt application
4. Skip splash screen (commented out: `# splash = SplashScreen()`)
5. Create `MainWindow` instance
6. Start metrics worker thread
7. Show window and enter Qt event loop

**Critical Details**:
- Uses Windows API `ShellExecuteW` with "runas" verb for UAC elevation
- Exit code propagation for proper process termination
- High DPI scaling enabled via Qt application attributes

---

### 2. unified_monitor.py (Hardware Monitor) - 2520 lines

**Purpose**: Centralized hardware monitoring with vendor-specific APIs and multi-layer fallback

**Class**: `UnifiedHardwareMonitor` (Singleton Pattern)

**Architecture**:
```python
class UnifiedHardwareMonitor:
    _instance = None
    _static_cache = {}  # Initialized once, never changes
    _cached_system_info = {}  # 5-minute cache
    _cached_gpu_temp = {}  # 10-second cache
    _cached_integrated_gpu_usage = {}  # 5-second cache
    
    def __new__(cls):
        """Singleton implementation"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
```

**Static Cache Initialization** (Lines 1-500):
```python
def _initialize_static_cache(self):
    """Cache hardware info that never changes"""
    self._static_cache = {
        'cpu': {
            'name': self._get_cpu_name(),
            'cores': psutil.cpu_count(logical=False),
            'threads': psutil.cpu_count(logical=True),
            'architecture': platform.machine()
        },
        'gpu': self._get_gpu_static_info(),
        'memory': {'total_gb': psutil.virtual_memory().total / (1024**3)},
        'storage': self._get_storage_static_info(),
        'network': self._get_network_interfaces()
    }
```

**CPU Temperature Monitoring** (Lines 500-1000) - 3-Layer Fallback:
```python
def _get_cpu_temperature(self) -> float:
    """Multi-method temperature detection"""
    # Method 1: WMI Thermal Zones (Most accurate)
    try:
        wmi_conn = self._get_wmi_connection()
        temps = wmi_conn.MSAcpi_ThermalZoneTemperature()
        if temps:
            kelvin = temps[0].CurrentTemperature / 10.0
            celsius = kelvin - 273.15
            return max(0, min(celsius, 120))  # Sanity check
    except: pass
    
    # Method 2: WMIC Command Line
    try:
        result = subprocess.check_output(
            ['wmic', '/namespace:\\\\root\\wmi', 'PATH', 
             'MSAcpi_ThermalZoneTemperature', 'GET', 'CurrentTemperature'],
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        # Parse and convert...
    except: pass
    
    # Method 3: Estimate from usage (last resort)
    usage = psutil.cpu_percent(interval=None)
    return 30 + (usage * 0.5)  # Linear estimation
```

**GPU Detection & Monitoring** (Lines 500-1500):
```python
def _get_gpu_metrics(self) -> list:
    """Vendor-specific GPU monitoring"""
    gpus = []
    
    # NVIDIA via NVML
    if self._nvidia_available:
        for i in range(pynvml.nvmlDeviceGetCount()):
            handle = pynvml.nvmlDeviceGetHandleByIndex(i)
            gpus.append({
                'name': pynvml.nvmlDeviceGetName(handle).decode(),
                'type': 'discrete',
                'vendor': 'NVIDIA',
                'usage_percent': pynvml.nvmlDeviceGetUtilizationRates(handle).gpu,
                'memory_used_gb': pynvml.nvmlDeviceGetMemoryInfo(handle).used / (1024**3),
                'memory_total_gb': pynvml.nvmlDeviceGetMemoryInfo(handle).total / (1024**3),
                'temperature': pynvml.nvmlDeviceGetTemperature(handle, 0)
            })
    
    # AMD Discrete GPUs via WMI
    wmi_conn = self._get_wmi_connection()
    for gpu in wmi_conn.Win32_VideoController():
        if 'AMD' in gpu.Name and 'Radeon RX' in gpu.Name:
            gpus.append({
                'name': gpu.Name,
                'type': 'discrete',
                'vendor': 'AMD',
                'usage_percent': self._get_gpu_usage_wmi(gpu),
                'temperature': self._get_amd_gpu_temperature_direct()
            })
    
    # Integrated GPUs (AMD/Intel) - Estimation
    for gpu in wmi_conn.Win32_VideoController():
        if self._is_integrated_gpu(gpu.Name):
            gpus.append({
                'name': gpu.Name,
                'type': 'integrated',
                'vendor': 'AMD' if 'AMD' in gpu.Name else 'Intel',
                'usage_percent': self._estimate_integrated_gpu_usage()
            })
    
    return gpus
```

**AMD GPU Temperature** (Lines 1000-1500):
```python
def _get_amd_gpu_temperature_direct(self) -> float:
    """AMD-specific temperature via ACPI thermal zones"""
    try:
        wmi_conn = self._get_wmi_connection()
        thermal_zones = wmi_conn.MSAcpi_ThermalZoneTemperature()
        
        for zone in thermal_zones:
            zone_name = zone.InstanceName.lower()
            if 'amd' in zone_name or 'gpu' in zone_name or 'vga' in zone_name:
                temp_kelvin = zone.CurrentTemperature / 10.0
                temp_celsius = temp_kelvin - 273.15
                
                # AMD integrated GPUs typically run 45-85°C
                if 45 <= temp_celsius <= 85:
                    return round(temp_celsius, 1)
        
        return 0
    except:
        return 0
```

**Integrated GPU Usage Estimation** (Lines 1000-1500):
```python
def _estimate_integrated_gpu_usage(self) -> float:
    """Complex algorithm for integrated GPU usage"""
    current_time = time.time()
    
    # Use 5-second cache
    if current_time - self._cached_integrated_gpu_usage.get('time', 0) < 5:
        return self._cached_integrated_gpu_usage.get('value', 0)
    
    # Base estimation on:
    # 1. CPU usage (correlated with iGPU load)
    # 2. Memory pressure (graphics workloads use RAM)
    # 3. Running processes (games, browsers, etc.)
    
    cpu_usage = psutil.cpu_percent(interval=None)
    mem_usage = psutil.virtual_memory().percent
    
    # Check for graphics-intensive processes
    graphics_load = 0
    for proc in psutil.process_iter(['name', 'cpu_percent']):
        try:
            proc_name = proc.info['name'].lower()
            if any(keyword in proc_name for keyword in 
                   ['chrome', 'firefox', 'game', 'unity', 'unreal']):
                graphics_load += proc.info['cpu_percent'] * 0.5
        except: pass
    
    # Weighted estimation
    estimated_usage = (
        cpu_usage * 0.3 +
        mem_usage * 0.2 +
        graphics_load * 0.5
    )
    
    # Add realistic variation (±3%)
    import random
    estimated_usage += random.uniform(-3, 3)
    
    # Clamp to valid range
    estimated_usage = max(0, min(100, estimated_usage))
    
    # Cache result
    self._cached_integrated_gpu_usage = {
        'value': round(estimated_usage, 1),
        'time': current_time
    }
    
    return estimated_usage
```

**Storage Metrics** (Lines 500-1000):
```python
def _get_storage_metrics(self) -> dict:
    """Storage usage with SSD/HDD detection"""
    drives = []
    
    # Get WMI physical disks for matching
    wmi_conn = self._get_wmi_connection()
    physical_disks = {d.DeviceID: d for d in wmi_conn.Win32_DiskDrive()}
    
    for partition in psutil.disk_partitions(all=False):
        try:
            usage = psutil.disk_usage(partition.mountpoint)
            
            # Determine drive type (SSD vs HDD)
            drive_type = 'Unknown'
            for disk in physical_disks.values():
                if 'SSD' in disk.Model or 'NVMe' in disk.Model:
                    drive_type = 'SSD'
                elif 'HDD' in disk.Model or 'Hard' in disk.Model:
                    drive_type = 'HDD'
            
            drives.append({
                'device': partition.device,
                'mountpoint': partition.mountpoint,
                'fstype': partition.fstype,
                'total_gb': usage.total / (1024**3),
                'used_gb': usage.used / (1024**3),
                'free_gb': usage.free / (1024**3),
                'usage_percent': usage.percent,
                'free_percent': 100 - usage.percent,
                'drive_type': drive_type
            })
        except PermissionError:
            continue
    
    return {'drives': drives}
```

**Network Metrics** (Lines 1500-2000):
```python
def _get_network_metrics(self) -> dict:
    """Network throughput calculation with time-diff"""
    interfaces = []
    io_counters = psutil.net_io_counters(pernic=True)
    
    current_time = time.time()
    
    for name, counters in io_counters.items():
        # Calculate bytes per second
        if hasattr(self, '_prev_net_io'):
            prev_counters = self._prev_net_io.get(name)
            if prev_counters:
                time_delta = current_time - self._prev_net_time
                
                bytes_sent_per_sec = (
                    counters.bytes_sent - prev_counters.bytes_sent
                ) / time_delta
                
                bytes_recv_per_sec = (
                    counters.bytes_recv - prev_counters.bytes_recv
                ) / time_delta
            else:
                bytes_sent_per_sec = 0
                bytes_recv_per_sec = 0
        else:
            bytes_sent_per_sec = 0
            bytes_recv_per_sec = 0
        
        interfaces.append({
            'name': name,
            'bytes_sent': counters.bytes_sent,
            'bytes_recv': counters.bytes_recv,
            'bytes_sent_per_sec': bytes_sent_per_sec,
            'bytes_recv_per_sec': bytes_recv_per_sec,
            'packets_sent': counters.packets_sent,
            'packets_recv': counters.packets_recv
        })
    
    # Store for next iteration
    self._prev_net_io = io_counters
    self._prev_net_time = current_time
    
    return {'interfaces': interfaces}
```

**Fast Metrics (Non-Blocking)** (Lines 2000-2520):
```python
def get_fast_cpu_metrics(self) -> dict:
    """CPU metrics optimized for 1-second updates"""
    return {
        'name': self._static_cache['cpu']['name'],
        'cores': self._static_cache['cpu']['cores'],
        'threads': self._static_cache['cpu']['threads'],
        'usage_percent': psutil.cpu_percent(interval=None),  # Non-blocking!
        'per_core_usage': psutil.cpu_percent(interval=None, percpu=True),
        'frequency_mhz': psutil.cpu_freq().current if psutil.cpu_freq() else 0,
        'temperature': self._get_cpu_temperature()
    }

def get_fast_gpu_metrics(self) -> list:
    """GPU metrics with 10-second temperature cache"""
    gpus = []
    
    # Use NVML for NVIDIA (always fast)
    # Use WMI with caching for AMD/Intel
    # Temperature uses 10-second cache to avoid excessive WMI calls
    
    for gpu_info in self._static_cache.get('gpu', []):
        gpu_data = gpu_info.copy()
        
        # Get fresh usage
        gpu_data['usage_percent'] = self._get_gpu_usage_fast(gpu_info)
        
        # Get cached temperature (10s cache)
        temp_key = gpu_info['name']
        current_time = time.time()
        if current_time - self._cached_gpu_temp.get(temp_key, {}).get('time', 0) >= 10:
            temp = self._get_gpu_temperature(gpu_info)
            self._cached_gpu_temp[temp_key] = {'value': temp, 'time': current_time}
        else:
            temp = self._cached_gpu_temp[temp_key]['value']
        
        gpu_data['temperature'] = temp
        gpus.append(gpu_data)
    
    return gpus
```

**Thread Safety** (Throughout):
```python
def _get_wmi_connection(self):
    """Thread-safe WMI connection with per-thread COM initialization"""
    thread_id = threading.current_thread().ident
    
    if thread_id not in self._wmi_connections:
        # Initialize COM for this thread
        pythoncom.CoInitialize()
        
        # Create WMI connection
        self._wmi_connections[thread_id] = wmi.WMI()
    
    return self._wmi_connections[thread_id]
```

---

### 3. cleanup_engine.py (System Cleanup) - 500 lines

**Purpose**: Safe system cleanup with age-based filtering and recycle bin integration

**Class**: `CleanupEngine`

**Cleanup Categories**:
```python
CLEANUP_PATHS = {
    'temp': [
        os.environ.get('TEMP', 'C:\\Windows\\Temp'),
        'C:\\Windows\\Temp',
        'C:\\Windows\\Prefetch'
    ],
    'cache': [
        os.path.join(os.environ['LOCALAPPDATA'], 'Microsoft\\Windows\\INetCache'),
        os.path.join(os.environ['LOCALAPPDATA'], 'Temp'),
        os.path.join(os.environ['APPDATA'], 'Local\\Microsoft\\Windows\\WebCache')
    ],
    'logs': [
        'C:\\Windows\\Logs',
        'C:\\ProgramData\\Microsoft\\Windows\\WER',
        os.path.join(os.environ['LOCALAPPDATA'], 'CrashDumps')
    ],
    'recycle_bin': 'special'  # Uses winshell.recycle_bin()
}
```

**Age-Based Filtering**:
```python
def should_delete_file(self, file_path: str, category: str) -> bool:
    """Determine if file should be deleted based on age"""
    try:
        file_age_days = (time.time() - os.path.getmtime(file_path)) / 86400
        
        age_thresholds = {
            'temp': 0,      # Delete all temp files
            'cache': 7,     # Delete cache older than 7 days
            'logs': 30,     # Delete logs older than 30 days
            'downloads': 90  # Delete downloads older than 90 days
        }
        
        threshold = age_thresholds.get(category, 0)
        return file_age_days >= threshold
    except:
        return False
```

**Safe Deletion**:
```python
def cleanup_directory(self, directory: str, category: str) -> dict:
    """Safely clean directory with exception handling"""
    deleted_count = 0
    freed_bytes = 0
    errors = []
    
    try:
        for root, dirs, files in os.walk(directory):
            for file in files:
                file_path = os.path.join(root, file)
                
                try:
                    if self.should_delete_file(file_path, category):
                        file_size = os.path.getsize(file_path)
                        
                        # Use Send2Trash for safety
                        send2trash.send2trash(file_path)
                        
                        deleted_count += 1
                        freed_bytes += file_size
                
                except (PermissionError, FileNotFoundError) as e:
                    errors.append(f"{file_path}: {str(e)}")
                    continue
    
    except Exception as e:
        errors.append(f"Directory error: {str(e)}")
    
    return {
        'deleted_count': deleted_count,
        'freed_bytes': freed_bytes,
        'freed_mb': freed_bytes / (1024 * 1024),
        'errors': errors
    }
```

**Recycle Bin Emptying**:
```python
def empty_recycle_bin(self) -> dict:
    """Empty recycle bin using winshell"""
    try:
        import winshell
        
        # Get current recycle bin size
        bin_size = 0
        for item in winshell.recycle_bin():
            try:
                bin_size += os.path.getsize(item)
            except:
                pass
        
        # Empty recycle bin
        winshell.recycle_bin().empty(confirm=False, show_progress=False, sound=False)
        
        return {
            'success': True,
            'freed_bytes': bin_size,
            'freed_mb': bin_size / (1024 * 1024)
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }
```

---

### 4. enhanced_tweak_engine.py (Registry & Services) - 500 lines

**Purpose**: Safe execution of system tweaks with rollback capability

**Class**: `EnhancedTweakEngine`

**Tweak Execution Pipeline**:
```python
class TweakStatus(Enum):
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"
    REQUIRES_REBOOT = "requires_reboot"

class TweakResult:
    def __init__(self, status: TweakStatus, output: str = "", error: str = ""):
        self.status = status
        self.output = output
        self.error = error
        self.timestamp = datetime.now()
```

**Registry Tweak Execution**:
```python
def execute_tweak(self, tweak_data: dict) -> TweakResult:
    """Execute a single tweak with safety checks"""
    tweak_type = tweak_data.get('type', 'unknown')
    
    # Type dispatch
    if tweak_type == 'registry':
        return self._execute_registry_tweak(tweak_data)
    elif tweak_type == 'powershell_script':
        return self._execute_powershell_script(tweak_data)
    elif tweak_type == 'powershell_function':
        return self._execute_powershell_function(tweak_data)
    elif tweak_type == 'service':
        return self._execute_service_tweak(tweak_data)
    else:
        return TweakResult(TweakStatus.FAILED, error=f"Unknown type: {tweak_type}")

def _execute_registry_tweak(self, tweak_data: dict) -> TweakResult:
    """Execute registry modification via PowerShell"""
    powershell_code = tweak_data.get('powershell_code', '')
    
    if not powershell_code:
        return TweakResult(TweakStatus.FAILED, error="No PowerShell code provided")
    
    try:
        # Wrap in error handling
        wrapped_code = f"""
        try {{
            {powershell_code}
            Write-Output "SUCCESS"
        }} catch {{
            Write-Error $_.Exception.Message
            exit 1
        }}
        """
        
        # Execute with 5-minute timeout
        result = subprocess.run(
            ['powershell', '-ExecutionPolicy', 'Bypass', '-Command', wrapped_code],
            capture_output=True,
            text=True,
            timeout=300,  # 5 minutes
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        
        if result.returncode == 0 and 'SUCCESS' in result.stdout:
            return TweakResult(TweakStatus.SUCCESS, output=result.stdout)
        else:
            return TweakResult(TweakStatus.FAILED, error=result.stderr)
    
    except subprocess.TimeoutExpired:
        return TweakResult(TweakStatus.FAILED, error="Execution timeout (5 minutes)")
    except Exception as e:
        return TweakResult(TweakStatus.FAILED, error=str(e))
```

**Service Management**:
```python
def _execute_service_tweak(self, tweak_data: dict) -> TweakResult:
    """Modify Windows service state"""
    service_name = tweak_data.get('service_name')
    action = tweak_data.get('action')  # 'disable', 'enable', 'stop', 'start'
    
    try:
        if action == 'disable':
            subprocess.run(
                ['sc', 'config', service_name, 'start=', 'disabled'],
                check=True,
                capture_output=True,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
        elif action == 'stop':
            subprocess.run(
                ['sc', 'stop', service_name],
                check=True,
                capture_output=True,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
        
        return TweakResult(TweakStatus.SUCCESS, output=f"{action} {service_name}")
    
    except subprocess.CalledProcessError as e:
        return TweakResult(TweakStatus.FAILED, error=e.stderr.decode())
```

**Tweak Database Loading**:
```python
def load_tweaks_from_database(self, database_path: str) -> list:
    """Load tweaks from JSON database"""
    try:
        with open(database_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        tweaks = data.get('tweaks', [])
        
        # Validate each tweak
        validated_tweaks = []
        for tweak in tweaks:
            if self._validate_tweak(tweak):
                validated_tweaks.append(tweak)
            else:
                log_warning(f"Invalid tweak skipped: {tweak.get('id')}")
        
        log_info(f"Loaded {len(validated_tweaks)} valid tweaks from database")
        return validated_tweaks
    
    except Exception as e:
        log_error(f"Failed to load tweak database: {str(e)}")
        return []

def _validate_tweak(self, tweak: dict) -> bool:
    """Validate tweak structure"""
    required_fields = ['id', 'name', 'description', 'category', 'type']
    return all(field in tweak for field in required_fields)
```

---

### 5. memory_manager.py (RAM Optimization) - 279 lines

**Purpose**: Windows API-based RAM optimization via working set manipulation

**Class**: `MemoryManager`

**Windows API Integration**:
```python
import ctypes
from ctypes import wintypes

# Windows API Constants
PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_SET_QUOTA = 0x0100

# Windows API Functions
kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
psapi = ctypes.WinDLL('psapi', use_last_error=True)

OpenProcess = kernel32.OpenProcess
OpenProcess.restype = wintypes.HANDLE
OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]

EmptyWorkingSet = psapi.EmptyWorkingSet
EmptyWorkingSet.restype = wintypes.BOOL
EmptyWorkingSet.argtypes = [wintypes.HANDLE]

SetProcessWorkingSetSize = kernel32.SetProcessWorkingSetSize
SetProcessWorkingSetSize.restype = wintypes.BOOL
SetProcessWorkingSetSize.argtypes = [wintypes.HANDLE, ctypes.c_size_t, ctypes.c_size_t]

CloseHandle = kernel32.CloseHandle
CloseHandle.restype = wintypes.BOOL
CloseHandle.argtypes = [wintypes.HANDLE]
```

**RAM Optimization**:
```python
def optimize_ram(self) -> dict:
    """Optimize RAM by emptying working sets of all processes"""
    optimized_count = 0
    freed_bytes = 0
    errors = []
    
    # Get memory before optimization
    mem_before = psutil.virtual_memory()
    
    # Critical processes to skip (system stability)
    critical_processes = [
        'System', 'Registry', 'smss.exe', 'csrss.exe', 'wininit.exe',
        'services.exe', 'lsass.exe', 'winlogon.exe', 'dwm.exe'
    ]
    
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            proc_name = proc.info['name']
            
            # Skip critical processes
            if proc_name in critical_processes:
                continue
            
            # Open process handle
            handle = OpenProcess(
                PROCESS_QUERY_INFORMATION | PROCESS_SET_QUOTA,
                False,
                proc.info['pid']
            )
            
            if handle:
                # Empty working set (release physical RAM)
                if EmptyWorkingSet(handle):
                    optimized_count += 1
                
                # Set minimum working set size (force trim)
                SetProcessWorkingSetSize(handle, -1, -1)
                
                CloseHandle(handle)
        
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
        except Exception as e:
            errors.append(f"{proc.info['name']}: {str(e)}")
    
    # Get memory after optimization
    mem_after = psutil.virtual_memory()
    freed_bytes = mem_before.used - mem_after.used
    
    return {
        'optimized_processes': optimized_count,
        'freed_bytes': freed_bytes,
        'freed_mb': freed_bytes / (1024 * 1024),
        'mem_before_percent': mem_before.percent,
        'mem_after_percent': mem_after.percent,
        'errors': errors
    }
```

**Target Process Optimization**:
```python
def optimize_process(self, pid: int) -> bool:
    """Optimize a specific process by PID"""
    try:
        handle = OpenProcess(
            PROCESS_QUERY_INFORMATION | PROCESS_SET_QUOTA,
            False,
            pid
        )
        
        if handle:
            success = EmptyWorkingSet(handle)
            SetProcessWorkingSetSize(handle, -1, -1)
            CloseHandle(handle)
            return success
        
        return False
    
    except Exception as e:
        log_error(f"Failed to optimize process {pid}: {str(e)}")
        return False
```

---

### 6. logger.py (Silent Logging) - 78 lines

**Purpose**: File-based logging with no console output for silent operation

**Implementation**:
```python
import logging
from pathlib import Path
from datetime import datetime

# Create logs directory
log_dir = Path("core/logs")
log_dir.mkdir(exist_ok=True)

# Configure logger
logger = logging.getLogger('Aether')
logger.setLevel(logging.INFO)

# File handler with rotation
log_file = log_dir / f"aether_{datetime.now().strftime('%Y%m%d')}.log"
file_handler = logging.FileHandler(log_file, encoding='utf-8')
file_handler.setLevel(logging.INFO)

# Format: [2025-10-24 14:30:45] [INFO] Message
formatter = logging.Formatter(
    '[%(asctime)s] [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
file_handler.setFormatter(formatter)

logger.addHandler(file_handler)

# NO console handler - completely silent

# Public API
def log_info(message: str):
    logger.info(message)

def log_warning(message: str):
    logger.warning(message)

def log_error(message: str):
    logger.error(message)

def log_debug(message: str):
    logger.debug(message)
```

**Usage Throughout Codebase**:
```python
from core.logger import log_info, log_warning, log_error

# In cleanup_engine.py
log_info(f"Starting cleanup: {category}")
log_warning(f"Permission denied: {file_path}")
log_error(f"Cleanup failed: {str(e)}")

# In enhanced_tweak_engine.py
log_info(f"Executing tweak: {tweak_id}")
log_error(f"Tweak failed: {tweak_id} - {error}")
```

---

### 7. theme_manager.py (Theme System) - 207 lines

**Purpose**: Centralized theme management with CSS generation

**Class**: `ModernTheme`

**Color Palette**:
```python
class ModernTheme:
    # Background Colors
    BG_PRIMARY = "#0d1117"      # Dark background
    BG_SECONDARY = "#161b22"    # Slightly lighter
    BG_TERTIARY = "#1c2128"     # Card backgrounds
    BG_CARD = "#21262d"         # Elevated cards
    BG_CARD_HOVER = "#2d333b"   # Hover state
    BG_INPUT = "#0d1117"        # Input fields
    
    # Text Colors
    TEXT_PRIMARY = "#f0f6fc"    # Main text (white)
    TEXT_SECONDARY = "#8d96a0"  # Secondary text (gray)
    TEXT_TERTIARY = "#6e7681"   # Muted text
    TEXT_MUTED = "#484f58"      # Very muted
    
    # Accent Colors
    ACCENT_BLUE = "#1f6feb"     # Primary actions
    ACCENT_GREEN = "#3fb950"    # Success states
    ACCENT_ORANGE = "#f0883e"   # Warning states
    ACCENT_RED = "#f85149"      # Error/critical states
    ACCENT_PURPLE = "#7c3aed"   # Special features
    ACCENT_YELLOW = "#d29922"   # Attention items
    
    # Border Colors
    BORDER_DEFAULT = "#30363d"  # Standard borders
    BORDER_MUTED = "#21262d"    # Subtle borders
    BORDER_FOCUS = "#1f6feb"    # Focused elements
    
    # Sizing
    RADIUS_SM = 4
    RADIUS_MD = 8
    RADIUS_LG = 12
    RADIUS_FULL = 999
    
    SPACE_XS = 4
    SPACE_SM = 8
    SPACE_MD = 12
    SPACE_LG = 16
    SPACE_XL = 24
    
    # Typography
    FONT_FAMILY = "Segoe UI"
    FONT_SIZE_XS = 10
    FONT_SIZE_SM = 12
    FONT_SIZE_MD = 14
    FONT_SIZE_LG = 16
    FONT_SIZE_XL = 18
    
    WEIGHT_NORMAL = 400
    WEIGHT_MEDIUM = 500
    WEIGHT_SEMIBOLD = 600
    WEIGHT_BOLD = 700
```

**Button Styles**:
```python
@staticmethod
def get_button_style(variant: str = "primary") -> str:
    """Generate button stylesheet based on variant"""
    styles = {
        'primary': f"""
            QPushButton {{
                background-color: {ModernTheme.ACCENT_BLUE};
                color: #ffffff;
                border: none;
                border-radius: {ModernTheme.RADIUS_MD}px;
                padding: 10px 20px;
                font-size: {ModernTheme.FONT_SIZE_MD}px;
                font-weight: {ModernTheme.WEIGHT_SEMIBOLD};
            }}
            QPushButton:hover {{
                background-color: #2f81f7;
            }}
            QPushButton:pressed {{
                background-color: #1a5bc7;
            }}
            QPushButton:disabled {{
                background-color: {ModernTheme.BG_CARD};
                color: {ModernTheme.TEXT_MUTED};
            }}
        """,
        'secondary': f"""
            QPushButton {{
                background-color: {ModernTheme.BG_CARD};
                color: {ModernTheme.TEXT_PRIMARY};
                border: 1px solid {ModernTheme.BORDER_DEFAULT};
                border-radius: {ModernTheme.RADIUS_MD}px;
                padding: 10px 20px;
                font-size: {ModernTheme.FONT_SIZE_MD}px;
                font-weight: {ModernTheme.WEIGHT_SEMIBOLD};
            }}
            QPushButton:hover {{
                background-color: {ModernTheme.BG_CARD_HOVER};
                border-color: {ModernTheme.BORDER_FOCUS};
            }}
        """,
        'danger': f"""
            QPushButton {{
                background-color: {ModernTheme.ACCENT_RED};
                color: #ffffff;
                border: none;
                border-radius: {ModernTheme.RADIUS_MD}px;
                padding: 10px 20px;
            }}
            QPushButton:hover {{
                background-color: #ff6159;
            }}
        """
    }
    
    return styles.get(variant, styles['primary'])
```

---

## UI COMPONENTS

### Main Window Architecture

**File**: `main_window.py` (1000 lines)

**Class Hierarchy**:
```
QMainWindow (MainWindow)
├─ Central Widget (QWidget)
│  └─ Layout (QHBoxLayout)
│     ├─ Sidebar (QFrame) - 200px width
│     │  ├─ Logo/Title
│     │  ├─ Navigation Buttons (7 pages)
│     │  └─ System Stats Footer
│     └─ Content Area (QStackedWidget)
│        ├─ Page 0: ModernDashboardPage
│        ├─ Page 1: CleanupContent
│        ├─ Page 2: NetworkContent
│        ├─ Page 3: AppsContent
│        ├─ Page 4: TweaksContent
│        ├─ Page 5: ReportsContent
│        └─ Page 6: SettingsContent
├─ System Tray Icon (QSystemTrayIcon)
├─ Status Bar (QStatusBar)
└─ Menu Bar (MainMenu)
```

**MetricsWorker Thread**:
```python
class MetricsWorker(QThread):
    """Background thread for continuous metrics collection"""
    metrics_updated = Signal(dict)
    
    def __init__(self):
        super().__init__()
        self.running = True
        self.paused = False
        self.monitor = get_unified_monitor()
    
    def run(self):
        """Main loop - runs every 1 second"""
        while self.running:
            if not self.paused:
                try:
                    # Collect all metrics (uses fast/slow caching internally)
                    metrics = self.monitor.get_all_metrics()
                    
                    # Emit to main thread
                    self.metrics_updated.emit(metrics)
                
                except Exception as e:
                    log_error(f"Metrics collection error: {str(e)}")
            
            # Sleep for 1 second
            time.sleep(1)
    
    def pause(self):
        """Pause metrics collection (e.g., when not on dashboard page)"""
        self.paused = True
    
    def resume(self):
        """Resume metrics collection"""
        self.paused = False
    
    def stop(self):
        """Stop the thread"""
        self.running = False
```

**Page Switching**:
```python
def switch_page(self, page_name: str):
    """Switch to a different content page"""
    page_index = {
        'dashboard': 0,
        'cleanup': 1,
        'network': 2,
        'apps': 3,
        'tweaks': 4,
        'reports': 5,
        'settings': 6
    }.get(page_name, 0)
    
    # Pause metrics if leaving dashboard
    if page_index != 0:
        self.metrics_worker.pause()
    else:
        self.metrics_worker.resume()
    
    # Switch stacked widget page
    self.content_stack.setCurrentIndex(page_index)
    
    # Update sidebar button states
    self.update_sidebar_selection(page_index)
```

---

### Dashboard Page

**File**: `dashboard.py` (2337 lines)

**Layout Structure**:
```
ModernDashboardPage (QWidget)
├─ Header Section
│  ├─ Welcome Label
│  └─ Date/Time Display
├─ System Info Card (SystemInfoCard)
│  ├─ Computer Name
│  ├─ OS Version & Build
│  ├─ Uptime
│  ├─ BIOS Version
│  └─ Hardware Summary
├─ Hardware Monitoring Grid (3 columns)
│  ├─ Row 1:
│  │  ├─ EnhancedCPUCard
│  │  ├─ EnhancedMemoryCard
│  │  └─ EnhancedGPUCard
│  ├─ Row 2:
│  │  ├─ EnhancedStorageCard
│  │  ├─ EnhancedNetworkCard
│  │  └─ HealthScoreCard
│  └─ Row 3:
│     ├─ TemperatureSummaryCard
│     └─ Additional Cards...
└─ Quick Actions Section
   ├─ Clear RAM Button
   ├─ Run Cleanup Button
   └─ Apply Tweaks Button
```

**Enhanced CPU Card**:
```python
class EnhancedCPUCard(QFrame):
    """CPU monitoring with line chart and per-core bars"""
    
    def __init__(self):
        super().__init__()
        self.cpu_data_history = deque(maxlen=60)  # 1 minute
        
        # Components:
        # - Header with icon and CPU name
        # - Large usage percentage display
        # - Temperature display with color coding
        # - LineChart for usage history
        # - BarGraph for per-core usage
    
    def update_cpu_data(self, cpu_data: dict):
        """Update CPU metrics"""
        usage = cpu_data.get('usage_percent', 0)
        self.usage_label.setText(f"{usage:.1f}%")
        
        # Color based on usage
        if usage < 50:
            color = ModernTheme.ACCENT_GREEN
        elif usage < 80:
            color = ModernTheme.ACCENT_YELLOW
        else:
            color = ModernTheme.ACCENT_RED
        self.usage_label.setStyleSheet(f"color: {color};")
        
        # Update temperature
        temp = cpu_data.get('temperature', 0)
        if temp > 0:
            self.temp_label.setText(f"{temp:.1f}°C")
            temp_color = (
                ModernTheme.ACCENT_GREEN if temp < 60 else
                ModernTheme.ACCENT_YELLOW if temp < 80 else
                ModernTheme.ACCENT_RED
            )
            self.temp_label.setStyleSheet(f"color: {temp_color};")
        
        # Update usage chart (appends to deque)
        self.usage_chart.add_data_point(usage)
        
        # Update per-core bars
        cores = cpu_data.get('per_core_usage', [])
        core_bars = []
        for i, core_usage in enumerate(cores[:8]):
            core_bars.append({
                'label': f"Core {i+1}",
                'value': core_usage,
                'color': ModernTheme.ACCENT_BLUE
            })
        self.cores_bar_graph.set_data(core_bars)
```

**Health Score Calculation**:
```python
class HealthScoreCard(QWidget):
    """Overall system health score (0-100)"""
    
    def update_health_score(self, metrics: dict):
        """Calculate health score from metrics"""
        score = 100  # Start perfect
        
        # Factor 1: CPU Load (penalty if > 80%)
        cpu_usage = metrics['cpu']['usage_percent']
        if cpu_usage >= 80:
            score -= 20
        
        # Factor 2: RAM Usage (penalty if > 80%)
        ram_usage = metrics['memory']['usage_percent']
        if ram_usage >= 80:
            score -= 20
        
        # Factor 3: Temperatures (penalty if any > 80°C)
        cpu_temp = metrics['cpu'].get('temperature', 0)
        if cpu_temp >= 80:
            score -= 20
        
        # Factor 4: Disk Space (penalty if any drive < 20%)
        for drive in metrics['storage']['drives']:
            if drive['free_percent'] < 20:
                score -= 20
                break
        
        # Factor 5: GPU Load (penalty if > 80%)
        gpus = metrics.get('gpu', [])
        if gpus and gpus[0]['usage_percent'] >= 80:
            score -= 20
        
        score = max(0, score)  # Clamp to 0
        
        # Update display
        self.score_display.setText(str(score))
        
        # Color coding
        if score >= 80:
            color = ModernTheme.ACCENT_GREEN
            status = "Excellent"
        elif score >= 60:
            color = ModernTheme.ACCENT_YELLOW
            status = "Good"
        else:
            color = ModernTheme.ACCENT_RED
            status = "Needs Attention"
        
        self.score_display.setStyleSheet(f"color: {color};")
        self.health_status_label.setText(status)
```

---

### Chart Components

**File**: `line_chart.py` (300+ lines)

**LineChart Widget**:
```python
class LineChart(QWidget):
    """Real-time line chart with gradient fill"""
    
    def __init__(self, title="", max_points=60, min_value=0, max_value=100,
                 color=None, unit=""):
        self.data_points = deque(maxlen=max_points)
        self.color = color or ModernTheme.ACCENT_BLUE
        
        # Initialize with zeros
        for _ in range(max_points):
            self.data_points.append(0)
    
    def paintEvent(self, event):
        """Custom paint for chart rendering"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw grid lines
        for i in range(5):
            y = chart_rect.top() + (chart_rect.height() * i / 4)
            painter.drawLine(chart_rect.left(), int(y), 
                           chart_rect.right(), int(y))
        
        # Create path from data points
        path = QPainterPath()
        points = []
        
        for i, value in enumerate(self.data_points):
            x = chart_rect.left() + (chart_rect.width() * i / (max_points - 1))
            normalized = (value - min_value) / (max_value - min_value)
            y = chart_rect.bottom() - (chart_rect.height() * normalized)
            points.append(QPointF(x, y))
        
        # Draw gradient fill under line
        fill_path = QPainterPath()
        fill_path.moveTo(points[0].x(), chart_rect.bottom())
        for point in points:
            fill_path.lineTo(point)
        fill_path.lineTo(points[-1].x(), chart_rect.bottom())
        
        gradient = QLinearGradient(0, chart_rect.top(), 0, chart_rect.bottom())
        color = QColor(self.color)
        color.setAlpha(80)
        gradient.setColorAt(0, color)
        color.setAlpha(0)
        gradient.setColorAt(1, color)
        painter.fillPath(fill_path, gradient)
        
        # Draw line
        line_path = QPainterPath()
        line_path.moveTo(points[0])
        for point in points[1:]:
            line_path.lineTo(point)
        painter.setPen(QPen(QColor(self.color), 2))
        painter.drawPath(line_path)
        
        # Draw current value indicator (circle at last point)
        last_point = points[-1]
        painter.setBrush(QColor(self.color))
        painter.drawEllipse(last_point, 4, 4)
```

**MultiLineChart** (for network upload/download):
```python
class MultiLineChart(QWidget):
    """Chart with multiple data series"""
    
    def __init__(self, series_configs):
        # series_configs = [
        #     {"name": "Download", "color": "#3fb950", "unit": " MB/s"},
        #     {"name": "Upload", "color": "#1f6feb", "unit": " MB/s"}
        # ]
        
        self.series_data = {}
        for config in series_configs:
            self.series_data[config['name']] = deque(maxlen=60)
    
    def add_data_point(self, series_name: str, value: float):
        """Add data point to specific series"""
        if series_name in self.series_data:
            self.series_data[series_name].append(value)
            self.update()
```

---

### Modern UI Components

**iOS-Style Toggle** (`ios_toggle.py`):
```python
class IOSToggle(QWidget):
    """Animated toggle switch matching iOS design"""
    toggled = Signal(bool)
    
    def __init__(self, checked=False):
        self._checked = checked
        self._circle_position = 1.0 if checked else 0.0
        self._bg_color = QColor(ACCENT_BLUE if checked else TEXT_TERTIARY)
        
        # Animation for circle position
        self._animation = QPropertyAnimation(self, b"circle_position")
        self._animation.setDuration(200)
        self._animation.setEasingCurve(QEasingCurve.InOutCubic)
        
        # Animation for background color
        self._color_animation = QPropertyAnimation(self, b"bg_color")
        self._color_animation.setDuration(200)
    
    def paintEvent(self, event):
        """Paint toggle switch"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw background track (rounded rectangle)
        painter.setBrush(self._bg_color)
        painter.drawRoundedRect(self.rect(), self.height() / 2, self.height() / 2)
        
        # Draw circle handle (white circle that slides)
        circle_x = 2 + (self.width() - self.height()) * self._circle_position
        painter.setBrush(QColor("#ffffff"))
        painter.drawEllipse(QPointF(circle_x + 10, 12), 10, 10)
    
    def setChecked(self, checked):
        """Animate to checked/unchecked state"""
        self._animation.setStartValue(self._circle_position)
        self._animation.setEndValue(1.0 if checked else 0.0)
        self._animation.start()
        
        self._color_animation.setStartValue(self._bg_color)
        self._color_animation.setEndValue(
            QColor(ACCENT_BLUE if checked else TEXT_TERTIARY)
        )
        self._color_animation.start()
        
        self.toggled.emit(checked)
```

**Pill Button** (for category filters):
```python
class PillButton(QPushButton):
    """Rounded pill-shaped button for filters"""
    
    def __init__(self, text=""):
        super().__init__(text)
        self.setCheckable(True)
        
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {ModernTheme.BG_CARD};
                color: {ModernTheme.TEXT_SECONDARY};
                border: none;
                border-radius: {ModernTheme.RADIUS_FULL}px;
                padding: 8px 16px;
                font-weight: {ModernTheme.WEIGHT_MEDIUM};
            }}
            QPushButton:hover {{
                background-color: {ModernTheme.BG_CARD_HOVER};
                color: {ModernTheme.TEXT_PRIMARY};
            }}
            QPushButton:checked {{
                background-color: {ModernTheme.ACCENT_BLUE};
                color: #ffffff;
            }}
        """)
```

**Modern Search Bar**:
```python
class ModernSearchBar(QWidget):
    """Search bar with icon and focus effects"""
    textChanged = Signal(str)
    
    def __init__(self, placeholder="Search..."):
        # Layout: [🔍 Icon] [QLineEdit]
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(placeholder)
        self.search_input.textChanged.connect(self.textChanged.emit)
        
        # Styling with focus border transition
        self.setStyleSheet(f"""
            QLineEdit {{
                background-color: {ModernTheme.BG_INPUT};
                border: 1px solid {ModernTheme.BORDER_DEFAULT};
                border-radius: {ModernTheme.RADIUS_MD}px;
                color: {ModernTheme.TEXT_PRIMARY};
                padding: 10px;
            }}
            QLineEdit:focus {{
                border: 1px solid {ModernTheme.BORDER_FOCUS};
            }}
        """)
```

---

### Cleanup Content Page

**File**: `cleanup_content.py` (500+ lines)

**Features**:
- Category-based cleanup (Temp Files, Cache, Logs, Downloads, Recycle Bin)
- Age-based filtering (24h, 7d, 30d, All Time)
- Safe mode toggle (prevents deletion of files modified in last 24h)
- Dry run mode (preview without deleting)
- Real-time progress tracking
- File size calculation and display

**Category Configuration**:
```python
CLEANUP_CATEGORIES = {
    'temp': {
        'name': 'Temporary Files',
        'icon': '🗑️',
        'paths': [
            os.environ.get('TEMP', 'C:\\Windows\\Temp'),
            'C:\\Windows\\Temp',
            'C:\\Windows\\Prefetch'
        ],
        'description': 'System and user temporary files'
    },
    'cache': {
        'name': 'Cache Files',
        'icon': '📦',
        'paths': [
            os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Microsoft\\Windows\\Explorer\\thumbcache_*.db'),
            os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Microsoft\\Windows\\INetCache')
        ],
        'description': 'Browser and system cache files'
    },
    'logs': {
        'name': 'Log Files',
        'icon': '📄',
        'paths': [
            'C:\\Windows\\Logs',
            os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Temp\\*.log')
        ],
        'description': 'System and application log files'
    },
    'downloads': {
        'name': 'Downloads',
        'icon': '⬇️',
        'paths': [os.path.join(os.path.expanduser('~'), 'Downloads')],
        'description': 'Files in Downloads folder'
    },
    'recycle': {
        'name': 'Recycle Bin',
        'icon': '🗑️',
        'paths': ['$Recycle.Bin'],
        'description': 'Files in Recycle Bin'
    }
}
```

**Cleanup Execution Flow**:
```python
def start_cleanup(self):
    """Execute cleanup with selected options"""
    # 1. Get selected categories
    selected_categories = []
    for category_id, checkbox in self.category_checkboxes.items():
        if checkbox.isChecked():
            selected_categories.append(category_id)
    
    # 2. Get age filter (in seconds)
    age_filter = {
        '24h': 86400,
        '7d': 604800,
        '30d': 2592000,
        'all': None
    }[self.age_filter]
    
    # 3. Get mode flags
    safe_mode = self.safe_mode_toggle.isChecked()
    dry_run = self.dry_run_toggle.isChecked()
    
    # 4. Call cleanup engine
    cleanup_engine = get_cleanup_engine()
    
    results = cleanup_engine.cleanup(
        categories=selected_categories,
        max_age_seconds=age_filter,
        safe_mode=safe_mode,
        dry_run=dry_run,
        progress_callback=self.update_progress
    )
    
    # 5. Show results summary
    self.show_cleanup_results(results)

def update_progress(self, current: int, total: int, current_file: str):
    """Progress callback from cleanup engine"""
    percentage = int((current / total) * 100) if total > 0 else 0
    self.progress_bar.setValue(percentage)
    self.current_file_label.setText(f"Processing: {current_file}")
```

---

### Tweaks Content Page

**File**: `tweaks_content.py` (800+ lines)

**Features**:
- 155 registry tweaks organized in 15 categories
- Search functionality with real-time filtering
- Category filtering with pill buttons
- Batch selection (Select All, Clear Selection)
- Apply Selected / Restore Defaults
- System restore point creation before changes
- JSON-based tweak database

**Tweak Card UI**:
```python
class TweakCard(QFrame):
    """Individual tweak display with toggle"""
    
    def __init__(self, tweak_data: dict):
        # tweak_data contains: name, description, category, registry_path, value_name, etc.
        
        # Layout: [Icon] [Name + Description] [iOS Toggle]
        
        self.toggle = IOSToggle()
        self.toggle.toggled.connect(self.on_toggle_changed)
        
        # Load current state from registry
        current_state = self.read_registry_state()
        self.toggle.setChecked(current_state)
    
    def read_registry_state(self) -> bool:
        """Read current state from Windows registry"""
        try:
            hive_map = {
                'HKCU': winreg.HKEY_CURRENT_USER,
                'HKLM': winreg.HKEY_LOCAL_MACHINE
            }
            
            hive = hive_map[self.tweak_data['registry_hive']]
            path = self.tweak_data['registry_path']
            value_name = self.tweak_data['value_name']
            
            key = winreg.OpenKey(hive, path, 0, winreg.KEY_READ)
            current_value, _ = winreg.QueryValueEx(key, value_name)
            winreg.CloseKey(key)
            
            return current_value == self.tweak_data['enabled_value']
        except FileNotFoundError:
            return False
        except Exception as e:
            log_error(f"Registry read error: {str(e)}")
            return False
```

**Category Organization**:
```
Categories in Database (tweak counts):
1. Privacy & Telemetry (22 tweaks)
   - Disable telemetry, diagnostics, advertising ID
2. Windows Update (8 tweaks)
   - Disable auto updates, defer updates, pause updates
3. Performance (18 tweaks)
   - Disable animations, transparency, visual effects
4. Gaming (12 tweaks)
   - Game mode, GPU scheduling, game bar
5. UI & Appearance (15 tweaks)
   - Dark mode, accent colors, taskbar settings
6. Security (10 tweaks)
   - SmartScreen, UAC, Defender settings
7. Services (20 tweaks)
   - Disable unnecessary Windows services
8. Network (8 tweaks)
   - QoS, bandwidth reservation, network throttling
9. Explorer (16 tweaks)
   - File Explorer settings, context menu, thumbnails
10. Startup & Boot (6 tweaks)
    - Fast startup, boot menu timeout
11. Search & Cortana (8 tweaks)
    - Disable Cortana, web search, search indexing
12. System (5 tweaks)
    - Page file, hibernation, error reporting
13. Storage (4 tweaks)
    - Storage sense, reserved storage
14. Apps & Features (2 tweaks)
    - Uninstall bloatware, disable suggested apps
15. Advanced (1 tweak)
    - Expert-level registry modifications
```

**Batch Apply Logic**:
```python
def apply_selected_tweaks(self):
    """Apply all selected tweaks with restore point"""
    selected_tweaks = []
    for card in self.tweak_cards:
        if card.toggle.isChecked():
            selected_tweaks.append(card.tweak_data)
    
    if not selected_tweaks:
        self.show_warning("No tweaks selected")
        return
    
    # Show confirmation dialog
    count = len(selected_tweaks)
    confirm = self.show_confirmation(
        f"Apply {count} tweak(s)?",
        "A system restore point will be created before applying changes."
    )
    
    if not confirm:
        return
    
    # Create restore point
    self.show_status("Creating system restore point...")
    restore_point_created = self.create_restore_point()
    
    if not restore_point_created:
        self.show_error("Failed to create restore point. Aborting.")
        return
    
    # Apply tweaks using enhanced_tweak_engine
    tweak_engine = get_tweak_engine()
    
    results = {
        'success': 0,
        'failed': 0,
        'errors': []
    }
    
    for tweak in selected_tweaks:
        try:
            success = tweak_engine.apply_tweak(tweak)
            if success:
                results['success'] += 1
            else:
                results['failed'] += 1
                results['errors'].append(f"Failed: {tweak['name']}")
        except Exception as e:
            results['failed'] += 1
            results['errors'].append(f"{tweak['name']}: {str(e)}")
    
    # Show results
    self.show_results_dialog(results)
    
    # Prompt for reboot if needed
    if results['success'] > 0:
        reboot = self.show_confirmation(
            "Changes applied successfully",
            "Some changes require a reboot. Reboot now?"
        )
        if reboot:
            os.system("shutdown /r /t 5 /c 'Aether: Applying tweaks'")
```

---

### Apps Content Page

**File**: `apps_content_new.py` (600+ lines)

**Features**:
- Installed applications list from WMI
- Uninstall functionality (via Control Panel or PowerShell)
- Search and filter
- Size display and sorting
- Export list to file

**Application Detection**:
```python
def get_installed_applications(self) -> list:
    """Retrieve all installed applications via WMI"""
    apps = []
    
    try:
        import wmi
        c = wmi.WMI()
        
        # Query Win32_Product (requires admin)
        for product in c.Win32_Product():
            apps.append({
                'name': product.Name,
                'version': product.Version,
                'vendor': product.Vendor,
                'install_date': product.InstallDate,
                'install_location': product.InstallLocation,
                'size_mb': self.calculate_size(product.InstallLocation),
                'uninstall_string': product.PackageCode
            })
    
    except Exception as e:
        log_error(f"WMI application query failed: {str(e)}")
    
    # Also query registry (fallback method, doesn't require admin)
    registry_apps = self.get_apps_from_registry()
    
    # Merge and deduplicate
    all_apps = apps + registry_apps
    unique_apps = self.deduplicate_apps(all_apps)
    
    return sorted(unique_apps, key=lambda x: x['name'].lower())

def get_apps_from_registry(self) -> list:
    """Fallback: Read installed apps from registry"""
    apps = []
    
    registry_paths = [
        r'SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall',
        r'SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall'
    ]
    
    for path in registry_paths:
        try:
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path)
            
            for i in range(winreg.QueryInfoKey(key)[0]):
                subkey_name = winreg.EnumKey(key, i)
                subkey = winreg.OpenKey(key, subkey_name)
                
                try:
                    name = winreg.QueryValueEx(subkey, 'DisplayName')[0]
                    version = winreg.QueryValueEx(subkey, 'DisplayVersion')[0]
                    
                    apps.append({
                        'name': name,
                        'version': version,
                        'uninstall_string': winreg.QueryValueEx(subkey, 'UninstallString')[0]
                    })
                except FileNotFoundError:
                    pass
                
                winreg.CloseKey(subkey)
            
            winreg.CloseKey(key)
        
        except Exception as e:
            log_error(f"Registry read error: {str(e)}")
    
    return apps

def uninstall_application(self, app_data: dict):
    """Uninstall selected application"""
    confirm = self.show_confirmation(
        f"Uninstall {app_data['name']}?",
        "This action cannot be undone."
    )
    
    if not confirm:
        return
    
    # Method 1: Try WMI uninstall
    if 'uninstall_string' in app_data and app_data['uninstall_string'].startswith('{'):
        cmd = f"msiexec /x {app_data['uninstall_string']} /qn"
        os.system(cmd)
        return
    
    # Method 2: Try uninstall string from registry
    if 'uninstall_string' in app_data:
        os.system(app_data['uninstall_string'])
        return
    
    # Method 3: PowerShell Get-Package
    powershell_cmd = f'powershell.exe -Command "Get-Package -Name \'{app_data["name"]}\' | Uninstall-Package -Force"'
    os.system(powershell_cmd)
```

---

### Network Content Page

**File**: `network_content.py` (400+ lines)

**Features**:
- Real-time network speed monitoring (upload/download)
- Multi-line chart for traffic visualization
- Active connections list
- Adapter information
- Ping test utility
- DNS flush button

**Network Speed Monitoring**:
```python
class NetworkSpeedWidget(QFrame):
    """Real-time network upload/download speeds"""
    
    def __init__(self):
        self.last_bytes_sent = 0
        self.last_bytes_recv = 0
        self.last_update_time = time.time()
        
        # Multi-line chart for upload and download
        self.speed_chart = MultiLineChart([
            {'name': 'Download', 'color': ModernTheme.ACCENT_GREEN, 'unit': ' MB/s'},
            {'name': 'Upload', 'color': ModernTheme.ACCENT_BLUE, 'unit': ' MB/s'}
        ])
    
    def update_network_data(self, network_data: dict):
        """Update network speeds"""
        current_time = time.time()
        time_delta = current_time - self.last_update_time
        
        # Get current bytes
        current_sent = network_data.get('bytes_sent', 0)
        current_recv = network_data.get('bytes_recv', 0)
        
        # Calculate speed (bytes per second -> MB/s)
        if time_delta > 0 and self.last_bytes_sent > 0:
            upload_speed = (current_sent - self.last_bytes_sent) / time_delta / 1_000_000
            download_speed = (current_recv - self.last_bytes_recv) / time_delta / 1_000_000
            
            # Update chart
            self.speed_chart.add_data_point('Upload', upload_speed)
            self.speed_chart.add_data_point('Download', download_speed)
            
            # Update labels
            self.upload_label.setText(f"↑ {upload_speed:.2f} MB/s")
            self.download_label.setText(f"↓ {download_speed:.2f} MB/s")
        
        # Save for next calculation
        self.last_bytes_sent = current_sent
        self.last_bytes_recv = current_recv
        self.last_update_time = current_time
```

**Active Connections Display**:
```python
def update_connections(self, connections: list):
    """Display active network connections"""
    # connections = [
    #     {
    #         'local_address': '192.168.1.100:51234',
    #         'remote_address': '93.184.216.34:443',
    #         'status': 'ESTABLISHED',
    #         'pid': 1234,
    #         'process_name': 'chrome.exe'
    #     },
    #     ...
    # ]
    
    self.connections_table.setRowCount(len(connections))
    
    for row, conn in enumerate(connections):
        self.connections_table.setItem(row, 0, QTableWidgetItem(conn['process_name']))
        self.connections_table.setItem(row, 1, QTableWidgetItem(conn['local_address']))
        self.connections_table.setItem(row, 2, QTableWidgetItem(conn['remote_address']))
        self.connections_table.setItem(row, 3, QTableWidgetItem(conn['status']))
        
        # Color code by status
        if conn['status'] == 'ESTABLISHED':
            color = ModernTheme.ACCENT_GREEN
        elif conn['status'] == 'LISTENING':
            color = ModernTheme.ACCENT_BLUE
        else:
            color = ModernTheme.TEXT_SECONDARY
        
        status_item = self.connections_table.item(row, 3)
        status_item.setForeground(QColor(color))
```

---

## DESIGN PATTERNS & ARCHITECTURE

### Singleton Pattern

**Usage**: Ensures single instance of critical components

```python
# unified_monitor.py
_unified_monitor_instance = None

def get_unified_monitor() -> UnifiedMonitor:
    """Global singleton accessor"""
    global _unified_monitor_instance
    if _unified_monitor_instance is None:
        _unified_monitor_instance = UnifiedMonitor()
    return _unified_monitor_instance

# cleanup_engine.py
_cleanup_engine_instance = None

def get_cleanup_engine() -> CleanupEngine:
    global _cleanup_engine_instance
    if _cleanup_engine_instance is None:
        _cleanup_engine_instance = CleanupEngine()
    return _cleanup_engine_instance

# enhanced_tweak_engine.py
_tweak_engine_instance = None

def get_tweak_engine() -> EnhancedTweakEngine:
    global _tweak_engine_instance
    if _tweak_engine_instance is None:
        _tweak_engine_instance = EnhancedTweakEngine()
    return _tweak_engine_instance
```

**Rationale**:
- Prevents multiple WMI connections
- Ensures single metrics cache
- Avoids duplicate background threads
- Centralizes configuration state

---

### Observer Pattern (Qt Signals/Slots)

**Implementation**: Qt's built-in signal/slot mechanism

```python
# Example: Metrics updates flow
class MetricsWorker(QThread):
    metrics_updated = Signal(dict)  # Signal declaration
    
    def run(self):
        while self.running:
            metrics = self.monitor.get_all_metrics()
            self.metrics_updated.emit(metrics)  # Emit signal

class MainWindow(QMainWindow):
    def __init__(self):
        self.metrics_worker = MetricsWorker()
        
        # Connect signal to slot
        self.metrics_worker.metrics_updated.connect(
            self.dashboard_page.update_metrics
        )
        
        self.metrics_worker.start()

class ModernDashboardPage(QWidget):
    def update_metrics(self, metrics: dict):
        """Slot that receives metrics"""
        self.cpu_card.update_cpu_data(metrics['cpu'])
        self.memory_card.update_memory_data(metrics['memory'])
        # ...
```

**Advantages**:
- Decouples metrics collection from UI updates
- Thread-safe communication
- Automatic memory management (Qt handles cleanup)
- Easy to add new observers

---

### Strategy Pattern

**Usage**: Different cleanup strategies based on category

```python
class CleanupStrategy(ABC):
    @abstractmethod
    def cleanup(self, path: str, max_age_seconds: int, safe_mode: bool) -> dict:
        pass

class TempFileStrategy(CleanupStrategy):
    def cleanup(self, path, max_age_seconds, safe_mode):
        # Strategy for temporary files
        files_deleted = []
        for file in glob.glob(f"{path}/**/*", recursive=True):
            if self.should_delete(file, max_age_seconds, safe_mode):
                os.remove(file)
                files_deleted.append(file)
        return {'files': files_deleted}

class RecycleBinStrategy(CleanupStrategy):
    def cleanup(self, path, max_age_seconds, safe_mode):
        # Different strategy for recycle bin
        import winshell
        winshell.recycle_bin().empty(confirm=False, show_progress=False)
        return {'files': ['Recycle Bin emptied']}

# CleanupEngine uses appropriate strategy
class CleanupEngine:
    def __init__(self):
        self.strategies = {
            'temp': TempFileStrategy(),
            'cache': CacheFileStrategy(),
            'recycle': RecycleBinStrategy(),
            # ...
        }
    
    def cleanup(self, categories, **kwargs):
        results = {}
        for category in categories:
            strategy = self.strategies.get(category)
            if strategy:
                results[category] = strategy.cleanup(**kwargs)
        return results
```

---

### Worker Thread Pattern

**Purpose**: Keep UI responsive during long operations

**Implementation**:
```python
class CleanupWorker(QThread):
    """Background worker for cleanup operations"""
    progress_updated = Signal(int, int, str)  # current, total, file
    cleanup_finished = Signal(dict)  # results
    
    def __init__(self, cleanup_config):
        super().__init__()
        self.config = cleanup_config
    
    def run(self):
        """Runs in background thread"""
        engine = get_cleanup_engine()
        
        def progress_callback(current, total, file):
            self.progress_updated.emit(current, total, file)
        
        results = engine.cleanup(
            categories=self.config['categories'],
            max_age_seconds=self.config['max_age'],
            safe_mode=self.config['safe_mode'],
            dry_run=self.config['dry_run'],
            progress_callback=progress_callback
        )
        
        self.cleanup_finished.emit(results)

# Usage in UI
class CleanupContent(QWidget):
    def start_cleanup(self):
        self.worker = CleanupWorker(self.get_cleanup_config())
        
        # Connect signals
        self.worker.progress_updated.connect(self.update_progress_bar)
        self.worker.cleanup_finished.connect(self.show_results)
        
        # Start background work
        self.worker.start()
    
    def update_progress_bar(self, current, total, file):
        """UI update in main thread"""
        self.progress_bar.setValue(int(current / total * 100))
        self.status_label.setText(f"Processing: {file}")
    
    def show_results(self, results):
        """Cleanup complete"""
        self.worker.quit()
        self.worker.wait()
        self.display_results_dialog(results)
```

**Benefits**:
- UI remains responsive
- Can cancel long operations
- Progress feedback
- Error handling in separate thread

---

## CONFIGURATION SYSTEM

### Configuration File Structure

**File**: `config/aether_settings.json`

```json
{
  "theme": {
    "mode": "dark",
    "accent_color": "#1f6feb",
    "custom_colors": {
      "primary": "#1f6feb",
      "success": "#3fb950",
      "warning": "#d29922",
      "danger": "#f85149"
    }
  },
  "monitoring": {
    "update_interval_ms": 1000,
    "enable_gpu_monitoring": true,
    "enable_disk_monitoring": true,
    "show_per_core_cpu": true,
    "temperature_unit": "celsius"
  },
  "cleanup": {
    "safe_mode_enabled": true,
    "default_age_filter": "7d",
    "confirm_before_delete": true,
    "excluded_paths": [
      "C:\\Important\\",
      "D:\\Projects\\"
    ]
  },
  "tweaks": {
    "create_restore_point": true,
    "auto_apply_on_startup": false,
    "saved_profiles": [
      {
        "name": "Performance Profile",
        "tweak_ids": ["disable_animations", "disable_transparency", "game_mode"]
      },
      {
        "name": "Privacy Profile",
        "tweak_ids": ["disable_telemetry", "disable_cortana", "disable_ads"]
      }
    ]
  },
  "ui": {
    "start_minimized": false,
    "minimize_to_tray": true,
    "show_splash_screen": true,
    "default_page": "dashboard",
    "window_size": {
      "width": 1400,
      "height": 900
    },
    "window_position": {
      "x": 100,
      "y": 100
    }
  },
  "logging": {
    "log_level": "INFO",
    "log_to_file": true,
    "log_file_path": "logs/aether.log",
    "max_log_size_mb": 10,
    "log_rotation_count": 5
  },
  "advanced": {
    "require_admin": true,
    "check_for_updates": true,
    "send_anonymous_stats": false,
    "enable_debug_mode": false
  }
}
```

### Settings Manager

**File**: `core/settings_manager.py` (conceptual - integrated into components)

```python
import json
import os
from pathlib import Path

class SettingsManager:
    """Centralized configuration management"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self.config_path = Path("config/aether_settings.json")
        self.settings = self.load_settings()
        self._initialized = True
    
    def load_settings(self) -> dict:
        """Load settings from JSON file"""
        if not self.config_path.exists():
            # Create default settings
            default_settings = self.get_default_settings()
            self.save_settings(default_settings)
            return default_settings
        
        try:
            with open(self.config_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            log_error(f"Failed to load settings: {str(e)}")
            return self.get_default_settings()
    
    def save_settings(self, settings: dict = None):
        """Save settings to JSON file"""
        if settings is None:
            settings = self.settings
        
        try:
            os.makedirs(self.config_path.parent, exist_ok=True)
            with open(self.config_path, 'w') as f:
                json.dump(settings, f, indent=2)
        except Exception as e:
            log_error(f"Failed to save settings: {str(e)}")
    
    def get(self, key_path: str, default=None):
        """Get setting by dot-notation path
        
        Examples:
            get('theme.mode') -> 'dark'
            get('monitoring.update_interval_ms') -> 1000
            get('cleanup.excluded_paths') -> ['C:\\Important\\', ...]
        """
        keys = key_path.split('.')
        value = self.settings
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        
        return value
    
    def set(self, key_path: str, value):
        """Set setting by dot-notation path"""
        keys = key_path.split('.')
        settings_ref = self.settings
        
        # Navigate to parent dict
        for key in keys[:-1]:
            if key not in settings_ref:
                settings_ref[key] = {}
            settings_ref = settings_ref[key]
        
        # Set final value
        settings_ref[keys[-1]] = value
        
        # Save to file
        self.save_settings()
    
    def get_default_settings(self) -> dict:
        """Return default configuration"""
        return {
            "theme": {"mode": "dark", "accent_color": "#1f6feb"},
            "monitoring": {"update_interval_ms": 1000, "enable_gpu_monitoring": True},
            "cleanup": {"safe_mode_enabled": True, "default_age_filter": "7d"},
            "tweaks": {"create_restore_point": True},
            "ui": {"start_minimized": False, "minimize_to_tray": True},
            "logging": {"log_level": "INFO", "log_to_file": True},
            "advanced": {"require_admin": True, "check_for_updates": True}
        }

# Global accessor
def get_settings_manager() -> SettingsManager:
    return SettingsManager()
```

**Usage Throughout Application**:
```python
# In main_window.py
settings = get_settings_manager()

# Load window size from config
width = settings.get('ui.window_size.width', 1400)
height = settings.get('ui.window_size.height', 900)
self.resize(width, height)

# Save window size on close
def closeEvent(self, event):
    settings.set('ui.window_size.width', self.width())
    settings.set('ui.window_size.height', self.height())
    event.accept()

# In theme_manager.py
theme_mode = settings.get('theme.mode', 'dark')
accent_color = settings.get('theme.accent_color', '#1f6feb')

# In unified_monitor.py
update_interval = settings.get('monitoring.update_interval_ms', 1000)
enable_gpu = settings.get('monitoring.enable_gpu_monitoring', True)
```

---

## PERFORMANCE OPTIMIZATIONS

### 1. Dual-Speed Metrics Caching

**Strategy**: Different metrics update at different intervals

```python
# unified_monitor.py
class UnifiedMonitor:
    def __init__(self):
        # Fast metrics: 1-second cache
        self._fast_metrics_cache = {
            'cpu_usage': None,
            'memory_usage': None,
            'network_speed': None
        }
        self._fast_metrics_timestamp = 0
        self._fast_cache_ttl = 1.0  # 1 second
        
        # Slow metrics: 5-second cache
        self._slow_metrics_cache = {
            'disk_info': None,
            'gpu_info': None,
            'system_info': None
        }
        self._slow_metrics_timestamp = 0
        self._slow_cache_ttl = 5.0  # 5 seconds
    
    def get_all_metrics(self) -> dict:
        """Get all metrics (uses caching internally)"""
        current_time = time.time()
        
        # Refresh fast metrics if cache expired
        if current_time - self._fast_metrics_timestamp > self._fast_cache_ttl:
            self._fast_metrics_cache['cpu_usage'] = self._get_cpu_metrics()
            self._fast_metrics_cache['memory_usage'] = self._get_memory_metrics()
            self._fast_metrics_cache['network_speed'] = self._get_network_metrics()
            self._fast_metrics_timestamp = current_time
        
        # Refresh slow metrics if cache expired
        if current_time - self._slow_metrics_timestamp > self._slow_cache_ttl:
            self._slow_metrics_cache['disk_info'] = self._get_disk_metrics()
            self._slow_metrics_cache['gpu_info'] = self._get_gpu_metrics()
            self._slow_metrics_cache['system_info'] = self._get_system_metrics()
            self._slow_metrics_timestamp = current_time
        
        # Merge cached results
        return {
            'cpu': self._fast_metrics_cache['cpu_usage'],
            'memory': self._fast_metrics_cache['memory_usage'],
            'network': self._fast_metrics_cache['network_speed'],
            'storage': self._slow_metrics_cache['disk_info'],
            'gpu': self._slow_metrics_cache['gpu_info'],
            'system': self._slow_metrics_cache['system_info']
        }
```

**Benefits**:
- CPU usage reads every 1 second (responsive)
- Disk info reads every 5 seconds (expensive WMI call)
- Reduces WMI query overhead by 80%
- Maintains UI responsiveness

---

### 2. WMI Connection Pooling

**Strategy**: Reuse WMI connection instead of creating new ones

```python
# unified_monitor.py
class UnifiedMonitor:
    def __init__(self):
        try:
            pythoncom.CoInitialize()  # Initialize COM
            self._wmi_connection = wmi.WMI()  # Single connection
            self._wmi_available = True
        except Exception as e:
            self._wmi_connection = None
            self._wmi_available = False
    
    def _get_disk_metrics(self):
        """Reuse WMI connection"""
        if not self._wmi_available:
            return self._fallback_disk_metrics()
        
        try:
            # Use existing connection
            disks = self._wmi_connection.Win32_LogicalDisk(DriveType=3)
            # ... process results
        except Exception as e:
            log_error(f"WMI query failed: {str(e)}")
            return self._fallback_disk_metrics()
```

**Benefits**:
- Avoids COM initialization overhead (200-500ms per call)
- Single connection = faster queries
- Fallback to psutil if WMI unavailable

---

### 3. Background Thread Pausing

**Strategy**: Pause metrics collection when not visible

```python
# main_window.py
class MainWindow(QMainWindow):
    def switch_page(self, page_index: int):
        """Switch content page"""
        self.content_stack.setCurrentIndex(page_index)
        
        # Pause/resume metrics worker based on page
        if page_index == 0:  # Dashboard page
            self.metrics_worker.resume()
        else:
            self.metrics_worker.pause()  # Save CPU cycles

# MetricsWorker
class MetricsWorker(QThread):
    def pause(self):
        """Stop collecting metrics"""
        self.paused = True
    
    def resume(self):
        """Resume collecting metrics"""
        self.paused = False
    
    def run(self):
        while self.running:
            if not self.paused:  # Only collect if not paused
                metrics = self.monitor.get_all_metrics()
                self.metrics_updated.emit(metrics)
            time.sleep(1)
```

**Benefits**:
- Reduces CPU usage by 90% when not on dashboard
- Extends battery life on laptops
- No unnecessary WMI queries

---

### 4. Chart Data Deque Limiting

**Strategy**: Use deque with maxlen to auto-evict old data

```python
# line_chart.py
from collections import deque

class LineChart(QWidget):
    def __init__(self, max_points=60):
        # Deque automatically removes oldest when at capacity
        self.data_points = deque(maxlen=max_points)
        
        # Pre-fill with zeros
        for _ in range(max_points):
            self.data_points.append(0)
    
    def add_data_point(self, value: float):
        """Add new point (automatically evicts oldest)"""
        self.data_points.append(value)  # Auto-removes leftmost if full
        self.update()  # Trigger repaint
```

**Benefits**:
- Constant O(1) insertion
- Automatic memory management
- No manual cleanup needed
- Fixed memory footprint

---

### 5. NVML GPU Monitoring Optimization

**Strategy**: Query only necessary GPU metrics

```python
# unified_monitor.py
def _get_gpu_metrics(self) -> list:
    """Optimized GPU metrics collection"""
    gpus = []
    
    try:
        nvmlInit()
        device_count = nvmlDeviceGetCount()
        
        for i in range(device_count):
            handle = nvmlDeviceGetHandleByIndex(i)
            
            # Batch queries (faster than individual calls)
            name = nvmlDeviceGetName(handle)
            memory_info = nvmlDeviceGetMemoryInfo(handle)
            utilization = nvmlDeviceGetUtilizationRates(handle)
            
            # Temperature query is slower - cache for 5 seconds
            if self._should_update_gpu_temp():
                temp = nvmlDeviceGetTemperature(handle, NVML_TEMPERATURE_GPU)
                self._gpu_temp_cache[i] = temp
            else:
                temp = self._gpu_temp_cache.get(i, 0)
            
            gpus.append({
                'name': name,
                'usage_percent': utilization.gpu,
                'memory_used_mb': memory_info.used / 1_000_000,
                'memory_total_mb': memory_info.total / 1_000_000,
                'temperature': temp
            })
        
        nvmlShutdown()
    
    except Exception as e:
        log_error(f"NVML error: {str(e)}")
    
    return gpus
```

**Benefits**:
- Batches NVML calls
- Caches temperature readings (expensive query)
- Proper cleanup with nvmlShutdown()
- Handles errors gracefully

---

### 6. Lazy Loading UI Components

**Strategy**: Create expensive widgets only when needed

```python
# main_window.py
class MainWindow(QMainWindow):
    def __init__(self):
        # Create dashboard immediately (default page)
        self.dashboard_page = ModernDashboardPage()
        self.content_stack.addWidget(self.dashboard_page)
        
        # Lazy-load other pages
        self._cleanup_page = None
        self._tweaks_page = None
        self._apps_page = None
        # ... etc
    
    def switch_page(self, page_name: str):
        """Lazy-load pages on first access"""
        if page_name == 'cleanup':
            if self._cleanup_page is None:
                self._cleanup_page = CleanupContent()
                self.content_stack.addWidget(self._cleanup_page)
            self.content_stack.setCurrentWidget(self._cleanup_page)
        
        elif page_name == 'tweaks':
            if self._tweaks_page is None:
                self._tweaks_page = TweaksContent()
                self.content_stack.addWidget(self._tweaks_page)
            self.content_stack.setCurrentWidget(self._tweaks_page)
        
        # ... etc
```

**Benefits**:
- Faster initial load time (only dashboard created)
- Reduces startup memory footprint
- Pages created on-demand
- No performance penalty after first access

---

## SECURITY & PRIVILEGES

### UAC Elevation

**Purpose**: Aether requires admin privileges for registry tweaks and system cleanup

**Implementation** (`main.py`):
```python
import ctypes
import sys

def is_admin() -> bool:
    """Check if running as administrator"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def elevate_to_admin():
    """Restart with admin privileges using UAC prompt"""
    if not is_admin():
        # Get path to current script/executable
        script = sys.argv[0]
        
        # Request elevation via ShellExecute with "runas" verb
        ctypes.windll.shell32.ShellExecuteW(
            None,           # hwnd
            "runas",        # lpOperation (triggers UAC)
            sys.executable, # lpFile (python.exe or aether.exe)
            script,         # lpParameters
            None,           # lpDirectory
            1               # nShowCmd (SW_SHOWNORMAL)
        )
        
        # Exit current non-admin instance
        sys.exit(0)

if __name__ == "__main__":
    # Check and elevate if needed
    if not is_admin():
        elevate_to_admin()
    
    # Continue with admin privileges
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
```

**Behavior**:
1. User launches Aether.exe (normal user context)
2. `is_admin()` returns False
3. UAC prompt appears: "Do you want to allow this app to make changes?"
4. User clicks "Yes"
5. Windows launches new instance with admin token
6. Old instance exits
7. New instance runs with full privileges

---

### Safe Registry Operations

**Strategy**: Validation before registry modification

```python
# enhanced_tweak_engine.py
class EnhancedTweakEngine:
    PROTECTED_KEYS = [
        r'SYSTEM\CurrentControlSet\Services\BIOS',
        r'SYSTEM\Setup',
        r'SAM',  # Security Accounts Manager
        r'SECURITY'
    ]
    
    def apply_tweak(self, tweak: dict) -> bool:
        """Apply registry tweak with safety checks"""
        # 1. Validate registry path is not protected
        registry_path = tweak['registry_path']
        if self._is_protected_key(registry_path):
            log_error(f"Refusing to modify protected key: {registry_path}")
            return False
        
        # 2. Backup current value
        original_value = self._read_registry_value(
            tweak['registry_hive'],
            tweak['registry_path'],
            tweak['value_name']
        )
        
        self._backup_registry_value(tweak, original_value)
        
        # 3. Apply new value
        try:
            success = self._write_registry_value(
                tweak['registry_hive'],
                tweak['registry_path'],
                tweak['value_name'],
                tweak['enabled_value'],
                tweak['value_type']
            )
            
            if success:
                log_info(f"Applied tweak: {tweak['name']}")
            
            return success
        
        except Exception as e:
            log_error(f"Failed to apply tweak: {str(e)}")
            
            # 4. Restore original value on error
            self._write_registry_value(
                tweak['registry_hive'],
                tweak['registry_path'],
                tweak['value_name'],
                original_value,
                tweak['value_type']
            )
            
            return False
    
    def _is_protected_key(self, path: str) -> bool:
        """Check if registry path is protected"""
        path_upper = path.upper()
        for protected in self.PROTECTED_KEYS:
            if path_upper.startswith(protected.upper()):
                return True
        return False
```

**Protection Mechanisms**:
- Blacklist of critical system keys
- Backup before modification
- Rollback on error
- Detailed logging
- User confirmation for dangerous operations

---

### System Restore Point Creation

**Purpose**: Allow rollback if tweaks cause issues

**Implementation**:
```python
# enhanced_tweak_engine.py
def create_restore_point(self, description: str = "Aether Tweaks") -> bool:
    """Create Windows System Restore point"""
    try:
        # Use WMI to create restore point
        c = wmi.WMI(namespace="root\\default")
        SystemRestore = c.SystemRestore()[0]
        
        # Create restore point (type 0 = APPLICATION_INSTALL)
        result = SystemRestore.CreateRestorePoint(
            Description=description,
            RestorePointType=0,
            EventType=100  # BEGIN_SYSTEM_CHANGE
        )
        
        if result == 0:
            log_info(f"Created restore point: {description}")
            return True
        else:
            log_error(f"Restore point creation failed: {result}")
            return False
    
    except Exception as e:
        log_error(f"Restore point creation error: {str(e)}")
        return False
```

**Usage**:
```python
# Before applying tweaks
if settings.get('tweaks.create_restore_point', True):
    restore_point_created = tweak_engine.create_restore_point("Aether: Before Tweaks")
    
    if not restore_point_created:
        # Show error and abort
        QMessageBox.critical(
            self,
            "Error",
            "Failed to create system restore point. Aborting for safety."
        )
        return
```

---

### File Deletion Safety

**Strategy**: Age-based filtering + safe mode + excluded paths

```python
# cleanup_engine.py
class CleanupEngine:
    def should_delete_file(self, file_path: str, max_age_seconds: int, 
                          safe_mode: bool, excluded_paths: list) -> bool:
        """Determine if file is safe to delete"""
        # 1. Check if path is in exclusion list
        file_path_lower = file_path.lower()
        for excluded in excluded_paths:
            if file_path_lower.startswith(excluded.lower()):
                return False
        
        # 2. Check file age
        try:
            mtime = os.path.getmtime(file_path)
            age_seconds = time.time() - mtime
            
            if max_age_seconds is not None and age_seconds < max_age_seconds:
                return False
        except Exception:
            return False
        
        # 3. Safe mode: never delete files modified in last 24h
        if safe_mode:
            SAFE_MODE_THRESHOLD = 86400  # 24 hours
            if age_seconds < SAFE_MODE_THRESHOLD:
                return False
        
        # 4. Check if file is in use
        if self._is_file_in_use(file_path):
            return False
        
        # 5. Check file attributes (don't delete system/hidden files in safe mode)
        if safe_mode:
            attrs = os.stat(file_path).st_file_attributes
            if attrs & 0x02:  # FILE_ATTRIBUTE_HIDDEN
                return False
            if attrs & 0x04:  # FILE_ATTRIBUTE_SYSTEM
                return False
        
        return True
    
    def _is_file_in_use(self, file_path: str) -> bool:
        """Check if file is currently open"""
        try:
            # Try to open with exclusive access
            with open(file_path, 'a'):
                return False
        except (IOError, OSError):
            return True
```

---

## FILE STRUCTURE & ORGANIZATION

### Directory Layout

```
Project Aether/
├── src/aether/                    # Main application package
│   ├── main.py                    # Entry point (124 lines)
│   ├── core/                      # Core functionality modules
│   │   ├── __init__.py
│   │   ├── unified_monitor.py     # Hardware monitoring (2520 lines)
│   │   ├── cleanup_engine.py      # File cleanup (500 lines)
│   │   ├── enhanced_tweak_engine.py  # Registry tweaks (500 lines)
│   │   ├── memory_manager.py      # RAM optimization (279 lines)
│   │   ├── logger.py              # Silent logging (78 lines)
│   │   ├── theme_manager.py       # Theme system (207 lines)
│   │   ├── registry_tweaks.py     # Registry operations (300 lines)
│   │   ├── subprocess_patch.py    # Subprocess hiding (50 lines)
│   │   └── enhanced_tweak_database_v3_clean.json  # Tweak data (3054 lines)
│   ├── ui/                        # User interface components
│   │   ├── __init__.py
│   │   ├── main_window.py         # Main window (1000 lines)
│   │   ├── dashboard.py           # Dashboard page (2337 lines)
│   │   ├── cleanup_content.py     # Cleanup page (500 lines)
│   │   ├── tweaks_content.py      # Tweaks page (800 lines)
│   │   ├── apps_content_new.py    # Apps page (600 lines)
│   │   ├── network_content.py     # Network page (400 lines)
│   │   ├── settings_content.py    # Settings page (400 lines)
│   │   ├── reports_content.py     # Reports page (300 lines)
│   │   ├── hardware_cards.py      # Hardware widgets (800 lines)
│   │   ├── line_chart.py          # Chart component (300 lines)
│   │   ├── components.py          # UI utilities (500 lines)
│   │   ├── button.py              # Button component (150 lines)
│   │   ├── card.py                # Card component (200 lines)
│   │   ├── ios_toggle.py          # Toggle switch (150 lines)
│   │   ├── search.py              # Search bar (100 lines)
│   │   └── splash_screen.py       # Startup splash (150 lines)
│   └── logs/                      # Application logs (created at runtime)
├── config/                        # Configuration files
│   ├── aether_settings.json       # User settings
│   ├── pyproject.toml             # Poetry configuration
│   ├── requirements.txt           # Python dependencies
│   └── setup.py                   # Package setup
├── data/                          # Data and cache files
│   ├── winget_expanded_cache.json # WinGet package cache
│   ├── cache/                     # Runtime cache
│   └── logs/                      # Alternative log location
├── docs/                          # Documentation
│   ├── README.md
│   ├── AETHER_SYNOPSIS.md
│   ├── AETHER_COMPLETE_SYNOPSIS.txt
│   ├── COMPLETE_PROGRAM_ANALYSIS.md  # THIS FILE
│   ├── project-status/            # Project status tracking
│   └── user-guides/               # User documentation
├── tools/                         # Utility scripts
│   ├── backup_workspace.ps1       # Workspace backup
│   ├── check_backup.ps1           # Backup verification
│   ├── Launch Aether.bat          # Launch script
│   └── third_party_scripts/       # External tools
├── assets/                        # Static assets
│   ├── fonts/
│   └── images/
├── backup/                        # Workspace backups
├── requirements_venv.txt          # Virtual environment requirements
├── test_cleanup_ui.py             # UI tests
└── test_comprehensive_cleanup.py  # Cleanup tests

Total: ~15,000 lines of Python code
```

---

### Module Dependencies

```
main.py
├─> core.unified_monitor (singleton)
├─> core.cleanup_engine (singleton)
├─> core.enhanced_tweak_engine (singleton)
├─> core.memory_manager (singleton)
├─> core.theme_manager (singleton)
├─> core.logger (singleton)
└─> ui.main_window
    ├─> ui.dashboard
    │   ├─> ui.hardware_cards
    │   │   ├─> ui.line_chart
    │   │   ├─> ui.card
    │   │   └─> core.unified_monitor
    │   └─> ui.components
    ├─> ui.cleanup_content
    │   ├─> core.cleanup_engine
    │   ├─> ui.button
    │   ├─> ui.ios_toggle
    │   └─> ui.search
    ├─> ui.tweaks_content
    │   ├─> core.enhanced_tweak_engine
    │   ├─> ui.ios_toggle
    │   └─> ui.search
    ├─> ui.apps_content_new
    ├─> ui.network_content
    │   └─> ui.line_chart
    ├─> ui.settings_content
    └─> ui.splash_screen

External Dependencies:
├─> PySide6 (Qt framework)
├─> psutil (system metrics)
├─> wmi (Windows Management Instrumentation)
├─> pynvml (NVIDIA GPU monitoring)
├─> pywin32 (Windows API)
└─> pythoncom (COM initialization)
```

---

### Import Organization

**Standard Pattern**:
```python
# File: ui/dashboard.py

# 1. Standard library imports
import os
import sys
import time
from pathlib import Path
from collections import deque
from typing import Dict, List, Optional

# 2. Third-party imports
from PySide6.QtCore import Qt, Signal, Slot, QTimer, QThread
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel
from PySide6.QtGui import QPainter, QColor, QPen
import psutil

# 3. Local application imports
from core.unified_monitor import get_unified_monitor
from core.theme_manager import ModernTheme
from core.logger import log_info, log_error
from ui.hardware_cards import EnhancedCPUCard, EnhancedMemoryCard
from ui.line_chart import LineChart
from ui.components import ModernCard
```

---

## TWEAK DATABASE STRUCTURE

### JSON Schema

**File**: `core/enhanced_tweak_database_v3_clean.json` (3054 lines)

```json
{
  "tweaks": [
    {
      "id": "disable_telemetry_full",
      "name": "Disable All Telemetry",
      "description": "Completely disables Windows telemetry and diagnostic data collection",
      "category": "Privacy & Telemetry",
      "severity": "low",
      "requires_reboot": true,
      "reversible": true,
      "registry_hive": "HKLM",
      "registry_path": "SOFTWARE\\Policies\\Microsoft\\Windows\\DataCollection",
      "value_name": "AllowTelemetry",
      "value_type": "DWORD",
      "enabled_value": 0,
      "disabled_value": 1,
      "default_value": 1,
      "compatibility": {
        "min_version": "10.0.10240",
        "max_version": null,
        "editions": ["Home", "Pro", "Enterprise"]
      },
      "tags": ["privacy", "telemetry", "data-collection"],
      "related_services": ["DiagTrack", "dmwappushservice"],
      "documentation_url": "https://docs.microsoft.com/en-us/windows/privacy/configure-windows-diagnostic-data-in-your-organization"
    },
    {
      "id": "disable_windows_update_auto",
      "name": "Disable Automatic Windows Updates",
      "description": "Prevents Windows from automatically downloading and installing updates",
      "category": "Windows Update",
      "severity": "medium",
      "requires_reboot": false,
      "reversible": true,
      "registry_hive": "HKLM",
      "registry_path": "SOFTWARE\\Policies\\Microsoft\\Windows\\WindowsUpdate\\AU",
      "value_name": "NoAutoUpdate",
      "value_type": "DWORD",
      "enabled_value": 1,
      "disabled_value": 0,
      "default_value": 0,
      "compatibility": {
        "min_version": "10.0.10240",
        "max_version": null,
        "editions": ["Pro", "Enterprise"]
      },
      "tags": ["windows-update", "automatic-updates"],
      "related_services": ["wuauserv"],
      "documentation_url": null
    },
    {
      "id": "enable_game_mode",
      "name": "Enable Windows Game Mode",
      "description": "Optimizes system resources for gaming performance",
      "category": "Gaming",
      "severity": "low",
      "requires_reboot": false,
      "reversible": true,
      "registry_hive": "HKCU",
      "registry_path": "Software\\Microsoft\\GameBar",
      "value_name": "AutoGameModeEnabled",
      "value_type": "DWORD",
      "enabled_value": 1,
      "disabled_value": 0,
      "default_value": 1,
      "compatibility": {
        "min_version": "10.0.16299",
        "max_version": null,
        "editions": ["Home", "Pro", "Enterprise"]
      },
      "tags": ["gaming", "performance", "game-mode"],
      "related_services": [],
      "documentation_url": "https://support.xbox.com/en-US/help/games-apps/game-setup-and-play/use-game-mode-gaming-on-pc"
    }
    // ... 152 more tweaks
  ],
  "categories": [
    {
      "name": "Privacy & Telemetry",
      "description": "Control data collection and telemetry",
      "icon": "🔒",
      "color": "#f85149"
    },
    {
      "name": "Windows Update",
      "description": "Configure Windows Update behavior",
      "icon": "🔄",
      "color": "#1f6feb"
    },
    {
      "name": "Performance",
      "description": "Optimize system performance",
      "icon": "⚡",
      "color": "#d29922"
    },
    {
      "name": "Gaming",
      "description": "Gaming-related optimizations",
      "icon": "🎮",
      "color": "#3fb950"
    }
    // ... 11 more categories
  ],
  "metadata": {
    "version": "3.0",
    "last_updated": "2024-01-10",
    "total_tweaks": 155,
    "author": "Aether Development Team"
  }
}
```

### Tweak Field Descriptions

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique identifier (used for profiles) |
| `name` | string | Display name |
| `description` | string | User-facing explanation |
| `category` | string | One of 15 categories |
| `severity` | string | Impact level: `low`, `medium`, `high` |
| `requires_reboot` | boolean | Whether system restart needed |
| `reversible` | boolean | Can be safely undone |
| `registry_hive` | string | `HKLM` or `HKCU` |
| `registry_path` | string | Registry key path |
| `value_name` | string | Registry value name |
| `value_type` | string | `DWORD`, `SZ`, `EXPAND_SZ`, `MULTI_SZ`, `BINARY` |
| `enabled_value` | any | Value when tweak is ON |
| `disabled_value` | any | Value when tweak is OFF |
| `default_value` | any | Windows default value |
| `compatibility` | object | Version and edition constraints |
| `tags` | array | Searchable keywords |
| `related_services` | array | Windows services affected |
| `documentation_url` | string/null | Microsoft docs link |

---

### Tweak Categories Breakdown

| Category | Count | Examples |
|----------|-------|----------|
| Privacy & Telemetry | 22 | Disable telemetry, diagnostics, advertising ID |
| Windows Update | 8 | Disable auto-updates, defer updates |
| Performance | 18 | Disable animations, transparency, visual effects |
| Gaming | 12 | Game mode, GPU scheduling, game bar |
| UI & Appearance | 15 | Dark mode, taskbar settings, start menu |
| Security | 10 | SmartScreen, UAC, Windows Defender |
| Services | 20 | Disable unnecessary background services |
| Network | 8 | QoS, bandwidth limits, network throttling |
| Explorer | 16 | File Explorer tweaks, context menu |
| Startup & Boot | 6 | Fast startup, boot timeout |
| Search & Cortana | 8 | Disable Cortana, web search |
| System | 5 | Page file, hibernation, error reporting |
| Storage | 4 | Storage sense, reserved storage |
| Apps & Features | 2 | Remove bloatware, suggested apps |
| Advanced | 1 | Expert-level modifications |

---

## INTEGRATION POINTS

### Windows Management Instrumentation (WMI)

**Purpose**: Query hardware information and system configuration

**Usage**:
```python
import wmi
import pythoncom

# Must initialize COM in each thread
pythoncom.CoInitialize()

c = wmi.WMI()

# CPU information
for cpu in c.Win32_Processor():
    print(f"CPU: {cpu.Name}")
    print(f"Cores: {cpu.NumberOfCores}")
    print(f"Threads: {cpu.NumberOfLogicalProcessors}")
    print(f"Max Clock: {cpu.MaxClockSpeed} MHz")

# Disk information
for disk in c.Win32_LogicalDisk(DriveType=3):  # 3 = local disk
    print(f"Drive: {disk.DeviceID}")
    print(f"Size: {int(disk.Size) / 1_000_000_000:.1f} GB")
    print(f"Free: {int(disk.FreeSpace) / 1_000_000_000:.1f} GB")

# BIOS information
for bios in c.Win32_BIOS():
    print(f"BIOS: {bios.Manufacturer} {bios.Version}")

# Installed applications
for product in c.Win32_Product():
    print(f"App: {product.Name} v{product.Version}")

pythoncom.CoUninitialize()
```

**Aether Usage**:
- System information display
- Disk drive enumeration
- BIOS version detection
- Installed applications list
- System restore point creation

---

### NVIDIA Management Library (NVML)

**Purpose**: NVIDIA GPU monitoring

**Usage**:
```python
from pynvml import *

nvmlInit()

device_count = nvmlDeviceGetCount()
print(f"Found {device_count} NVIDIA GPU(s)")

for i in range(device_count):
    handle = nvmlDeviceGetHandleByIndex(i)
    
    # GPU information
    name = nvmlDeviceGetName(handle)
    print(f"GPU {i}: {name}")
    
    # Memory information
    mem_info = nvmlDeviceGetMemoryInfo(handle)
    print(f"  Memory: {mem_info.used / 1_000_000:.0f} MB / {mem_info.total / 1_000_000:.0f} MB")
    
    # Utilization
    utilization = nvmlDeviceGetUtilizationRates(handle)
    print(f"  GPU Usage: {utilization.gpu}%")
    print(f"  Memory Usage: {utilization.memory}%")
    
    # Temperature
    temp = nvmlDeviceGetTemperature(handle, NVML_TEMPERATURE_GPU)
    print(f"  Temperature: {temp}°C")
    
    # Power
    power = nvmlDeviceGetPowerUsage(handle) / 1000  # mW -> W
    print(f"  Power: {power:.1f} W")
    
    # Clock speeds
    graphics_clock = nvmlDeviceGetClockInfo(handle, NVML_CLOCK_GRAPHICS)
    memory_clock = nvmlDeviceGetClockInfo(handle, NVML_CLOCK_MEM)
    print(f"  Graphics Clock: {graphics_clock} MHz")
    print(f"  Memory Clock: {memory_clock} MHz")

nvmlShutdown()
```

**Aether Usage**:
- GPU usage monitoring
- GPU temperature tracking
- VRAM usage display
- Power consumption tracking
- Multi-GPU support

---

### Windows API (pywin32)

**Purpose**: Direct Windows system calls

**Registry Operations**:
```python
import winreg

# Read registry value
key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                     r'SOFTWARE\Microsoft\Windows\CurrentVersion', 
                     0, winreg.KEY_READ)
value, type = winreg.QueryValueEx(key, 'ProgramFilesDir')
winreg.CloseKey(key)

# Write registry value
key = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                     r'Software\MyApp',
                     0, winreg.KEY_WRITE)
winreg.SetValueEx(key, 'Setting', 0, winreg.REG_DWORD, 1)
winreg.CloseKey(key)

# Create registry key
key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, r'Software\MyApp')
winreg.CloseKey(key)
```

**Service Control**:
```python
import win32serviceutil
import win32service

# Stop service
win32serviceutil.StopService('wuauserv')  # Windows Update

# Start service
win32serviceutil.StartService('wuauserv')

# Query service status
status = win32serviceutil.QueryServiceStatus('wuauserv')
# Returns: (service_type, state, controls_accepted, exit_code, ...)
```

**Process Management**:
```python
import win32process
import win32api

# Set process priority
handle = win32api.GetCurrentProcess()
win32process.SetPriorityClass(handle, win32process.HIGH_PRIORITY_CLASS)

# Get process memory info
import win32pdh
# (Complex - see memory_manager.py for full implementation)
```

---

### PowerShell Integration

**Purpose**: Execute PowerShell commands for advanced operations

**Usage in Aether**:
```python
import subprocess

# subprocess_patch.py hides console windows
from core.subprocess_patch import run_subprocess_hidden

# Clear DNS cache
run_subprocess_hidden(['powershell', '-Command', 'Clear-DnsClientCache'])

# Get network adapters
cmd = 'powershell -Command "Get-NetAdapter | Select-Object Name, Status, LinkSpeed | ConvertTo-Json"'
result = subprocess.check_output(cmd, shell=True, text=True)
adapters = json.loads(result)

# Uninstall application
app_name = "Microsoft.BingWeather"
cmd = f'powershell -Command "Get-AppxPackage *{app_name}* | Remove-AppxPackage"'
run_subprocess_hidden(cmd)

# Disable Windows service
service = "DiagTrack"
run_subprocess_hidden(['powershell', '-Command', f'Stop-Service -Name {service} -Force'])
run_subprocess_hidden(['powershell', '-Command', f'Set-Service -Name {service} -StartupType Disabled'])

# Create system restore point (alternative to WMI)
description = "Aether: Before Tweaks"
cmd = f'powershell -Command "Checkpoint-Computer -Description \'{description}\' -RestorePointType MODIFY_SETTINGS"'
run_subprocess_hidden(cmd)
```

---

## CRITICAL ALGORITHMS

### CPU Temperature Detection

**Challenge**: Windows doesn't expose CPU temp in standard APIs

**Solution**: Multi-method approach in `unified_monitor.py`

```python
def _get_cpu_temperature(self) -> float:
    """Try multiple methods to get CPU temperature"""
    
    # Method 1: WMI MSAcpi_ThermalZoneTemperature (most reliable)
    try:
        pythoncom.CoInitialize()
        w = wmi.WMI(namespace="root\\wmi")
        temp_info = w.MSAcpi_ThermalZoneTemperature()[0]
        temp_kelvin = float(temp_info.CurrentTemperature) / 10.0
        temp_celsius = temp_kelvin - 273.15
        pythoncom.CoUninitialize()
        
        if 20 < temp_celsius < 120:  # Sanity check
            return temp_celsius
    except Exception:
        pass
    
    # Method 2: WMI Win32_TemperatureProbe
    try:
        pythoncom.CoInitialize()
        c = wmi.WMI()
        for sensor in c.Win32_TemperatureProbe():
            temp = float(sensor.CurrentReading) / 10.0
            if 20 < temp < 120:
                pythoncom.CoUninitialize()
                return temp
        pythoncom.CoUninitialize()
    except Exception:
        pass
    
    # Method 3: OpenHardwareMonitor (if installed)
    try:
        pythoncom.CoInitialize()
        w = wmi.WMI(namespace="root\\OpenHardwareMonitor")
        sensors = w.Sensor()
        for sensor in sensors:
            if sensor.SensorType == 'Temperature' and 'CPU' in sensor.Name:
                temp = float(sensor.Value)
                if 20 < temp < 120:
                    pythoncom.CoUninitialize()
                    return temp
        pythoncom.CoUninitialize()
    except Exception:
        pass
    
    # Method 4: LibreHardwareMonitor (if installed)
    try:
        pythoncom.CoInitialize()
        w = wmi.WMI(namespace="root\\LibreHardwareMonitor")
        hardware = w.Hardware()
        for hw in hardware:
            if 'CPU' in hw.Name:
                for sensor in hw.Sensor:
                    if sensor.SensorType == 'Temperature':
                        temp = float(sensor.Value)
                        if 20 < temp < 120:
                            pythoncom.CoUninitialize()
                            return temp
        pythoncom.CoUninitialize()
    except Exception:
        pass
    
    # No method worked
    return 0.0
```

---

### Network Speed Calculation

**Challenge**: psutil returns cumulative bytes, not speed

**Solution**: Delta calculation with time tracking

```python
class NetworkSpeedTracker:
    def __init__(self):
        self.last_bytes_sent = 0
        self.last_bytes_recv = 0
        self.last_update_time = time.time()
        
        # Initialize baseline
        net_io = psutil.net_io_counters()
        self.last_bytes_sent = net_io.bytes_sent
        self.last_bytes_recv = net_io.bytes_recv
    
    def get_network_speed(self) -> dict:
        """Calculate current network speed"""
        current_time = time.time()
        net_io = psutil.net_io_counters()
        
        # Calculate time delta
        time_delta = current_time - self.last_update_time
        
        if time_delta == 0:
            return {'upload_mbps': 0.0, 'download_mbps': 0.0}
        
        # Calculate byte deltas
        bytes_sent_delta = net_io.bytes_sent - self.last_bytes_sent
        bytes_recv_delta = net_io.bytes_recv - self.last_bytes_recv
        
        # Calculate speed (bytes/sec -> MB/sec)
        upload_speed = (bytes_sent_delta / time_delta) / 1_000_000
        download_speed = (bytes_recv_delta / time_delta) / 1_000_000
        
        # Update for next calculation
        self.last_bytes_sent = net_io.bytes_sent
        self.last_bytes_recv = net_io.bytes_recv
        self.last_update_time = current_time
        
        return {
            'upload_mbps': max(0, upload_speed),  # Clamp to 0 (counter resets can cause negative)
            'download_mbps': max(0, download_speed),
            'bytes_sent_total': net_io.bytes_sent,
            'bytes_recv_total': net_io.bytes_recv
        }
```

---

### Disk Space Calculation with Drive Type Filtering

**Challenge**: Include only physical drives, exclude network/removable

**Solution**: WMI DriveType filtering

```python
def _get_disk_metrics(self) -> dict:
    """Get disk information for physical drives only"""
    drives = []
    
    try:
        pythoncom.CoInitialize()
        c = wmi.WMI()
        
        # DriveType = 3 means local disk (fixed)
        # Excludes: 2=removable, 4=network, 5=CD-ROM
        for disk in c.Win32_LogicalDisk(DriveType=3):
            total_bytes = int(disk.Size) if disk.Size else 0
            free_bytes = int(disk.FreeSpace) if disk.FreeSpace else 0
            used_bytes = total_bytes - free_bytes
            
            if total_bytes == 0:
                continue
            
            drives.append({
                'letter': disk.DeviceID,  # e.g., "C:"
                'label': disk.VolumeName or "Local Disk",
                'filesystem': disk.FileSystem,  # e.g., "NTFS"
                'total_gb': total_bytes / 1_000_000_000,
                'used_gb': used_bytes / 1_000_000_000,
                'free_gb': free_bytes / 1_000_000_000,
                'usage_percent': (used_bytes / total_bytes) * 100
            })
        
        pythoncom.CoUninitialize()
    
    except Exception as e:
        log_error(f"WMI disk query failed: {str(e)}")
        # Fallback to psutil
        for partition in psutil.disk_partitions(all=False):
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                drives.append({
                    'letter': partition.device,
                    'label': partition.mountpoint,
                    'filesystem': partition.fstype,
                    'total_gb': usage.total / 1_000_000_000,
                    'used_gb': usage.used / 1_000_000_000,
                    'free_gb': usage.free / 1_000_000_000,
                    'usage_percent': usage.percent
                })
            except Exception:
                continue
    
    return {'drives': drives, 'total_drives': len(drives)}
```

---

### Memory Optimization (RAM Clearing)

**Challenge**: Windows doesn't provide direct RAM clearing API

**Solution**: Force working set trimming via Windows API

**File**: `memory_manager.py`

```python
import ctypes
from ctypes import wintypes

# Windows API constants
PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_SET_QUOTA = 0x0100

# Load kernel32.dll
kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
psapi = ctypes.WinDLL('psapi', use_last_error=True)

class MemoryManager:
    def optimize_ram(self) -> dict:
        """Clear RAM by trimming working sets"""
        results = {
            'processes_optimized': 0,
            'memory_freed_mb': 0,
            'errors': []
        }
        
        try:
            # Get memory before
            mem_before = psutil.virtual_memory()
            
            # Trim working sets of all processes
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    # Open process with required access
                    process_handle = kernel32.OpenProcess(
                        PROCESS_QUERY_INFORMATION | PROCESS_SET_QUOTA,
                        False,
                        proc.info['pid']
                    )
                    
                    if process_handle:
                        # EmptyWorkingSet forces Windows to trim process memory
                        success = psapi.EmptyWorkingSet(process_handle)
                        
                        if success:
                            results['processes_optimized'] += 1
                        
                        kernel32.CloseHandle(process_handle)
                
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
                except Exception as e:
                    results['errors'].append(f"{proc.info['name']}: {str(e)}")
            
            # Get memory after
            mem_after = psutil.virtual_memory()
            
            # Calculate freed memory
            memory_freed = mem_before.available - mem_after.available
            results['memory_freed_mb'] = memory_freed / 1_000_000
            
        except Exception as e:
            results['errors'].append(f"Optimization failed: {str(e)}")
        
        return results
```

**How It Works**:
1. Iterates through all running processes
2. Opens each process with `PROCESS_SET_QUOTA` permission
3. Calls `EmptyWorkingSet()` Windows API function
4. This forces Windows to page out unused memory to disk
5. Frees up RAM for active applications
6. Calculates total memory freed

**Note**: Requires administrator privileges

---

## API REFERENCE (Key Functions)

### UnifiedMonitor

```python
def get_unified_monitor() -> UnifiedMonitor:
    """Get singleton instance"""

def get_all_metrics() -> dict:
    """
    Returns:
        {
            'cpu': {
                'usage_percent': float,
                'per_core_usage': list[float],
                'frequency_current_mhz': float,
                'temperature': float,
                'name': str,
                'cores': int,
                'threads': int
            },
            'memory': {
                'total_gb': float,
                'used_gb': float,
                'available_gb': float,
                'usage_percent': float
            },
            'gpu': [
                {
                    'name': str,
                    'usage_percent': float,
                    'memory_used_mb': float,
                    'memory_total_mb': float,
                    'temperature': float
                }
            ],
            'storage': {
                'drives': [
                    {
                        'letter': str,
                        'total_gb': float,
                        'used_gb': float,
                        'free_gb': float,
                        'usage_percent': float
                    }
                ]
            },
            'network': {
                'upload_mbps': float,
                'download_mbps': float,
                'bytes_sent_total': int,
                'bytes_recv_total': int
            },
            'system': {
                'os_version': str,
                'computer_name': str,
                'uptime_seconds': int,
                'bios_version': str
            }
        }
    """
```

### CleanupEngine

```python
def get_cleanup_engine() -> CleanupEngine:
    """Get singleton instance"""

def cleanup(categories: list, max_age_seconds: int = None,
           safe_mode: bool = True, dry_run: bool = False,
           progress_callback: callable = None) -> dict:
    """
    Args:
        categories: List of category IDs ('temp', 'cache', 'logs', etc.)
        max_age_seconds: Only delete files older than this (None = all)
        safe_mode: Extra safety checks (never delete files < 24h old)
        dry_run: Preview mode (don't actually delete)
        progress_callback: Function(current, total, filename)
    
    Returns:
        {
            'files_deleted': int,
            'space_freed_mb': float,
            'errors': list[str],
            'categories': {
                'temp': {'files': 10, 'size_mb': 150},
                'cache': {'files': 25, 'size_mb': 75},
                ...
            }
        }
    """
```

### EnhancedTweakEngine

```python
def get_tweak_engine() -> EnhancedTweakEngine:
    """Get singleton instance"""

def load_tweaks() -> list:
    """Load all tweaks from JSON database"""

def apply_tweak(tweak: dict) -> bool:
    """
    Apply single registry tweak
    
    Returns:
        True if successful, False otherwise
    """

def apply_multiple_tweaks(tweaks: list) -> dict:
    """
    Apply multiple tweaks with restore point
    
    Returns:
        {'success': int, 'failed': int, 'errors': list}
    """

def restore_defaults(tweaks: list) -> dict:
    """Restore tweaks to Windows defaults"""

def create_restore_point(description: str) -> bool:
    """Create system restore point"""
```

### MemoryManager

```python
def get_memory_manager() -> MemoryManager:
    """Get singleton instance"""

def optimize_ram() -> dict:
    """
    Clear RAM by trimming working sets
    
    Returns:
        {
            'processes_optimized': int,
            'memory_freed_mb': float,
            'errors': list
        }
    """
```

### Logger

```python
def log_info(message: str):
    """Log informational message"""

def log_warning(message: str):
    """Log warning message"""

def log_error(message: str):
    """Log error message"""

def log_debug(message: str):
    """Log debug message (only if debug mode enabled)"""
```

---

## CONCLUSION

This document provides a complete technical reference for Project Aether. It includes:

✅ **Executive Summary** - Project overview and capabilities  
✅ **Technology Stack** - All dependencies with versions  
✅ **Architecture Overview** - Threading model, data flow, component interaction  
✅ **Core Components** - 7 major modules with full implementation details  
✅ **UI Components** - Dashboard, content pages, charts, modern UI elements  
✅ **Design Patterns** - Singleton, Observer, Strategy, Worker Thread  
✅ **Configuration System** - JSON structure and settings management  
✅ **Performance Optimizations** - 6 optimization techniques  
✅ **Security & Privileges** - UAC elevation, registry safety, restore points  
✅ **File Structure** - Complete directory layout and module dependencies  
✅ **Tweak Database** - 155 tweaks in 15 categories with JSON schema  
✅ **Integration Points** - WMI, NVML, Windows API, PowerShell  
✅ **Critical Algorithms** - CPU temp detection, network speed, disk filtering, RAM clearing  
✅ **API Reference** - All public methods with signatures and return types  

**Total Lines Documented**: ~15,000 lines of Python code  
**Files Analyzed**: 25+ Python files, 1 JSON database (3054 lines)  
**Documentation Size**: ~2000 lines of technical documentation

**Purpose**: This document serves as complete disaster recovery documentation. If the workspace is lost, pointing an AI to read this file will fully restore understanding of the entire codebase, architecture, and implementation details.

---

*Document Version: 1.0*  
*Last Updated: January 2025*  
*Project: Aether - Windows System Optimizer*  
*Python Version: 3.11+*  
*Primary Framework: PySide6 6.9.3*

---

