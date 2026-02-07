""""""

import psutil
import ctypes
import ctypes.wintypes

class MemoryManager:
    def __init__(self):
        pass

    def clear_ram(self):
        # Attempt to clear RAM by emptying working sets of all processes
        cleared = 0
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                handle = ctypes.windll.kernel32.OpenProcess(0x001F0FFF, False, proc.info['pid'])
                if handle:
                    ctypes.windll.psapi.EmptyWorkingSet(handle)
                    ctypes.windll.kernel32.CloseHandle(handle)
                    cleared += 1
            except Exception:
                pass
        return cleared

import gc
from typing import Dict, Any, Tuple
import logging

# Windows API constants
PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_SET_QUOTA = 0x0100

# Windows API function definitions
kernel32 = ctypes.windll.kernel32
psapi = ctypes.windll.psapi

# Function prototypes
SetProcessWorkingSetSize = kernel32.SetProcessWorkingSetSize
SetProcessWorkingSetSize.argtypes = [ctypes.wintypes.HANDLE, ctypes.c_size_t, ctypes.c_size_t]
SetProcessWorkingSetSize.restype = ctypes.wintypes.BOOL

EmptyWorkingSet = psapi.EmptyWorkingSet
EmptyWorkingSet.argtypes = [ctypes.wintypes.HANDLE]
EmptyWorkingSet.restype = ctypes.wintypes.BOOL

OpenProcess = kernel32.OpenProcess
OpenProcess.argtypes = [ctypes.wintypes.DWORD, ctypes.wintypes.BOOL, ctypes.wintypes.DWORD]
OpenProcess.restype = ctypes.wintypes.HANDLE

CloseHandle = kernel32.CloseHandle
CloseHandle.argtypes = [ctypes.wintypes.HANDLE]
CloseHandle.restype = ctypes.wintypes.BOOL


class MemoryManager:
    """Windows memory management and RAM clearing functionality."""
    
    def __init__(self):
        """Initialize memory manager."""
        self.logger = logging.getLogger(__name__)
    
    def get_memory_info_before_clear(self) -> Dict[str, float]:
        """Get memory information before clearing."""
        try:
            mem = psutil.virtual_memory()
            return {
                'total_gb': round(mem.total / (1024**3), 2),
                'used_gb': round(mem.used / (1024**3), 2),
                'available_gb': round(mem.available / (1024**3), 2),
                'percent_used': round(mem.percent, 1)
            }
        except Exception as e:
            self.logger.error(f"Error getting memory info: {e}")
            return {}
    
    def clear_current_process_memory(self) -> bool:
        """Clear memory for the current process."""
        try:
            # Get current process handle
            current_process = kernel32.GetCurrentProcess()
            
            # Force garbage collection first
            gc.collect()
            
            # Empty working set for current process
            result = EmptyWorkingSet(current_process)
            
            if result:
                self.logger.info("Successfully cleared current process working set")
                return True
            else:
                self.logger.warning("Failed to clear current process working set")
                return False
                
        except Exception as e:
            self.logger.error(f"Error clearing current process memory: {e}")
            return False
    
    def clear_system_memory(self, exclude_critical: bool = True) -> Tuple[bool, int, float]:
        """
        Clear system memory by emptying working sets of running processes.
        
        Args:
            exclude_critical: If True, skip critical system processes
            
        Returns:
            Tuple of (success, processes_cleared, memory_freed_mb)
        """
        processes_cleared = 0
        memory_before = self.get_memory_info_before_clear()
        
        if not memory_before:
            return False, 0, 0.0
        
        # Critical processes to exclude by default
        critical_processes = {
            'system', 'csrss.exe', 'wininit.exe', 'winlogon.exe', 
            'services.exe', 'lsass.exe', 'svchost.exe', 'dwm.exe',
            'explorer.exe', 'audiodg.exe'
        } if exclude_critical else set()
        
        try:
            # Get all running processes
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    proc_name = proc.info['name'].lower()
                    proc_pid = proc.info['pid']
                    
                    # Skip critical processes
                    if exclude_critical and proc_name in critical_processes:
                        continue
                    
                    # Skip our own process
                    if proc_pid == psutil.Process().pid:
                        continue
                    
                    # Try to open process handle
                    proc_handle = OpenProcess(
                        PROCESS_QUERY_INFORMATION | PROCESS_SET_QUOTA,
                        False,
                        proc_pid
                    )
                    
                    if proc_handle:
                        try:
                            # Empty working set
                            if EmptyWorkingSet(proc_handle):
                                processes_cleared += 1
                        finally:
                            CloseHandle(proc_handle)
                            
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    # Skip processes we can't access
                    continue
                except Exception as e:
                    # Log but continue with other processes
                    self.logger.debug(f"Error clearing memory for process {proc.info.get('name', 'unknown')}: {e}")
                    continue
            
            # Force garbage collection
            gc.collect()
            
            # Get memory after clearing
            memory_after = self.get_memory_info_before_clear()
            
            if memory_after and memory_before:
                memory_freed_mb = round((memory_before['used_gb'] - memory_after['used_gb']) * 1024, 1)
                self.logger.info(f"Memory clearing completed: {processes_cleared} processes, {memory_freed_mb} MB freed")
                return True, processes_cleared, memory_freed_mb
            else:
                return True, processes_cleared, 0.0
                
        except Exception as e:
            self.logger.error(f"Error during system memory clearing: {e}")
            return False, processes_cleared, 0.0
    
    def optimize_current_process_memory(self) -> bool:
        """Optimize memory for current process using SetProcessWorkingSetSize."""
        try:
            current_process = kernel32.GetCurrentProcess()
            
            # Force minimum working set size to encourage memory trimming
            # -1 means use system default minimum and maximum
            result = SetProcessWorkingSetSize(current_process, ctypes.c_size_t(-1), ctypes.c_size_t(-1))
            
            if result:
                # Also force garbage collection
                gc.collect()
                self.logger.info("Successfully optimized current process memory")
                return True
            else:
                self.logger.warning("Failed to optimize current process memory")
                return False
                
        except Exception as e:
            self.logger.error(f"Error optimizing current process memory: {e}")
            return False
    
    def clear_ram_comprehensive(self) -> Dict[str, Any]:
        """
        Comprehensive RAM clearing combining multiple techniques.
        
        Returns:
            Dictionary with results of the clearing operation
        """
        results = {
            'success': False,
            'memory_before_gb': 0.0,
            'memory_after_gb': 0.0,
            'memory_freed_mb': 0.0,
            'processes_cleared': 0,
            'current_process_cleared': False,
            'current_process_optimized': False
        }
        
        try:
            # Get initial memory state
            memory_before = self.get_memory_info_before_clear()
            if memory_before:
                results['memory_before_gb'] = memory_before['used_gb']
            
            # Step 1: Clear current process memory
            results['current_process_cleared'] = self.clear_current_process_memory()
            
            # Step 2: Optimize current process working set
            results['current_process_optimized'] = self.optimize_current_process_memory()
            
            # Step 3: Clear system memory
            success, processes_cleared, system_memory_freed = self.clear_system_memory()
            results['processes_cleared'] = processes_cleared
            
            # Get final memory state
            memory_after = self.get_memory_info_before_clear()
            if memory_after:
                results['memory_after_gb'] = memory_after['used_gb']
                
                if memory_before:
                    total_freed = round((memory_before['used_gb'] - memory_after['used_gb']) * 1024, 1)
                    results['memory_freed_mb'] = max(total_freed, system_memory_freed)
            
            # Consider successful if any operation succeeded or memory was freed
            results['success'] = (
                results['current_process_cleared'] or 
                results['current_process_optimized'] or 
                success or 
                results['memory_freed_mb'] > 0
            )
            
            self.logger.info(f"RAM clearing completed: {results}")
            return results
            
        except Exception as e:
            self.logger.error(f"Error during comprehensive RAM clearing: {e}")
            results['error'] = str(e)
            return results


# Global instance for easy access
memory_manager = MemoryManager()


def clear_ram() -> Dict[str, Any]:
    """
    Convenient function to clear RAM.
    
    Returns:
        Dictionary with results of the clearing operation
    """
    return memory_manager.clear_ram_comprehensive()


def get_memory_status() -> Dict[str, float]:
    """
    Get current memory status.
    
    Returns:
        Dictionary with current memory information
    """
    return memory_manager.get_memory_info_before_clear()