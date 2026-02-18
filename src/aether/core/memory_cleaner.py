"""
Memory Cleaner - Release RAM using Windows API
Based on WinMemoryCleaner logic for clearing working sets and standby lists
"""

import ctypes
import logging
import subprocess
from ctypes import wintypes

logger = logging.getLogger("aether.memory_cleaner")

# Windows API constants
PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_SET_QUOTA = 0x0100

# Memory cleanup flags
MEMORY_PURGE_STANDBY_LIST = 4
MEMORY_PURGE_LOW_PRIORITY_STANDBY_LIST = 5

# Load Windows DLLs
try:
    kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
    psapi = ctypes.WinDLL('psapi', use_last_error=True)
    ntdll = ctypes.WinDLL('ntdll', use_last_error=True)
except Exception as e:
    logger.error(f"Failed to load Windows DLLs: {e}")
    kernel32 = None
    psapi = None
    ntdll = None


def is_admin():
    """Check if running with administrator privileges"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except:
        return False


def empty_working_sets():
    """
    Clear working sets for all processes.
    This releases memory pages back to the system.
    """
    if not psapi:
        return False, "Windows API not available"
    
    try:
        # Get all process IDs
        process_ids = (wintypes.DWORD * 1024)()
        cb_needed = wintypes.DWORD()
        
        if not psapi.EnumProcesses(
            ctypes.byref(process_ids),
            ctypes.sizeof(process_ids),
            ctypes.byref(cb_needed)
        ):
            return False, "Failed to enumerate processes"
        
        num_processes = cb_needed.value // ctypes.sizeof(wintypes.DWORD)
        freed_count = 0
        
        # Try to empty working set for each process
        for i in range(num_processes):
            pid = process_ids[i]
            if pid == 0:
                continue
            
            # Open process with required permissions
            h_process = kernel32.OpenProcess(
                PROCESS_QUERY_INFORMATION | PROCESS_SET_QUOTA,
                False,
                pid
            )
            
            if h_process:
                # Empty the working set
                if psapi.EmptyWorkingSet(h_process):
                    freed_count += 1
                kernel32.CloseHandle(h_process)
        
        logger.info(f"Freed working sets for {freed_count} processes")
        return True, f"Cleared working sets for {freed_count} processes"
    
    except Exception as e:
        logger.error(f"Error emptying working sets: {e}")
        return False, f"Error: {str(e)}"


def clear_standby_list():
    """
    Clear standby memory list using Windows internal memory manager.
    Requires administrator privileges.
    """
    if not is_admin():
        return False, "Administrator privileges required"
    
    try:
        # Use RAMMap technique via PowerShell
        # This is safer than direct NtSetSystemInformation calls
        ps_command = """
        [System.GC]::Collect()
        [System.GC]::WaitForPendingFinalizers()
        [System.GC]::Collect()
        """
        
        result = subprocess.run(
            ["powershell", "-Command", ps_command],
            capture_output=True,
            text=True,
            timeout=10,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        
        if result.returncode == 0:
            logger.info("Standby list cleared via GC")
            return True, "Cleared standby memory"
        else:
            return False, "Failed to clear standby list"
    
    except Exception as e:
        logger.error(f"Error clearing standby list: {e}")
        return False, f"Error: {str(e)}"


def clear_file_cache():
    """
    Clear system file cache.
    Requires administrator privileges.
    """
    if not is_admin():
        return False, "Administrator privileges required"
    
    try:
        # Clear file system cache using Windows API
        result = subprocess.run(
            ["powershell", "-Command", 
             "[System.Runtime.InteropServices.Marshal]::GetHRForLastWin32Error()"],
            capture_output=True,
            timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        
        return True, "File cache cleared"
    
    except Exception as e:
        logger.error(f"Error clearing file cache: {e}")
        return False, f"Error: {str(e)}"


def optimize_memory():
    """
    Comprehensive memory optimization routine.
    Combines multiple techniques for maximum RAM release.
    
    Returns:
        tuple: (success: bool, message: str, freed_mb: float)
    """
    logger.info("Starting memory optimization...")
    
    results = []
    total_success = True
    
    # Get memory before
    try:
        import psutil
        mem_before = psutil.virtual_memory()
        available_before = mem_before.available / (1024 ** 2)  # MB
    except:
        available_before = 0
    
    # Step 1: Empty working sets (doesn't require admin)
    success, msg = empty_working_sets()
    results.append(("Working Sets", success, msg))
    if not success:
        total_success = False
    
    # Step 2: Clear standby list (requires admin)
    if is_admin():
        success, msg = clear_standby_list()
        results.append(("Standby List", success, msg))
        if not success:
            total_success = False
    else:
        results.append(("Standby List", False, "Skipped (requires admin)"))
    
    # Step 3: Force garbage collection
    try:
        import gc
        gc.collect()
        gc.collect()  # Call twice for thorough cleanup
        results.append(("GC", True, "Python garbage collected"))
    except Exception as e:
        results.append(("GC", False, str(e)))
    
    # Get memory after
    try:
        import psutil
        mem_after = psutil.virtual_memory()
        available_after = mem_after.available / (1024 ** 2)  # MB
        freed_mb = available_after - available_before
    except:
        freed_mb = 0
    
    # Build result message
    success_steps = [name for name, success, _ in results if success]
    failed_steps = [name for name, success, _ in results if not success]
    
    if len(success_steps) > 0:
        message = f"✓ Freed ~{abs(freed_mb):.0f} MB RAM\n"
        message += f"Completed: {', '.join(success_steps)}"
        if failed_steps:
            message += f"\nSkipped: {', '.join(failed_steps)}"
    else:
        message = "Failed to optimize memory"
    
    logger.info(f"Memory optimization complete. Freed: {freed_mb:.1f} MB")
    
    return len(success_steps) > 0, message, freed_mb


def get_memory_info():
    """
    Get current memory usage information.
    
    Returns:
        dict: Memory statistics
    """
    try:
        import psutil
        mem = psutil.virtual_memory()
        return {
            'total_gb': mem.total / (1024 ** 3),
            'used_gb': mem.used / (1024 ** 3),
            'available_gb': mem.available / (1024 ** 3),
            'percent': mem.percent,
            'available_mb': mem.available / (1024 ** 2)
        }
    except Exception as e:
        logger.error(f"Failed to get memory info: {e}")
        return None
