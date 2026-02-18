"""
Tweak State Detector — Queries the LIVE Windows system to determine
whether each tweak is currently applied.

This module is the GROUND TRUTH for tweak states.  It always overrides
cached or assumed states.  Every check is non-destructive and read-only.

Public API:
    detect_all_states(tweaks)  → Dict[str, bool]     (tweak_id → is_applied)
    detect_single_state(tweak) → bool                 (True = applied)
"""

from __future__ import annotations

import logging
import subprocess
import winreg
from typing import Dict, List, Optional

from core.tweak_schema import CheckOperation, CheckType, TweakDefinition

logger = logging.getLogger("aether.tweak_state_detector")

# Timeout for any subprocess call (seconds)
_SUBPROCESS_TIMEOUT = 10

# Map string hive names → winreg constants
_HIVE_MAP = {
    "HKLM": winreg.HKEY_LOCAL_MACHINE,
    "HKEY_LOCAL_MACHINE": winreg.HKEY_LOCAL_MACHINE,
    "HKCU": winreg.HKEY_CURRENT_USER,
    "HKEY_CURRENT_USER": winreg.HKEY_CURRENT_USER,
    "HKCR": winreg.HKEY_CLASSES_ROOT,
    "HKEY_CLASSES_ROOT": winreg.HKEY_CLASSES_ROOT,
    "HKU": winreg.HKEY_USERS,
    "HKEY_USERS": winreg.HKEY_USERS,
}


# ─── Low-level registry helpers ──────────────────────────────────────

def _read_registry_value(hive_str: str, path: str, name: str) -> Optional[object]:
    """
    Read a single registry value.  Returns the data or None if the
    key/value does not exist.
    """
    hive = _HIVE_MAP.get(hive_str.upper())
    if hive is None:
        logger.error("Unknown registry hive: %s", hive_str)
        return None

    try:
        with winreg.OpenKey(hive, path) as key:
            value, _ = winreg.QueryValueEx(key, name)
            return value
    except FileNotFoundError:
        return None
    except OSError as exc:
        logger.debug("Registry read failed (%s\\%s\\%s): %s", hive_str, path, name, exc)
        return None


def _registry_key_exists(hive_str: str, path: str) -> bool:
    """Check whether a registry key (not value) exists."""
    hive = _HIVE_MAP.get(hive_str.upper())
    if hive is None:
        return False
    try:
        with winreg.OpenKey(hive, path):
            return True
    except FileNotFoundError:
        return False
    except OSError:
        return False


# ─── Low-level service helper ────────────────────────────────────────

def _get_service_startup_type(service_name: str) -> Optional[str]:
    """
    Query a Windows service's startup type via sc.exe.
    Returns one of: 'Disabled', 'Manual', 'Automatic', 'AutomaticDelayed'
    or None if the service doesn't exist.
    """
    try:
        result = subprocess.run(
            ["sc.exe", "qc", service_name],
            capture_output=True, text=True, timeout=_SUBPROCESS_TIMEOUT,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        if result.returncode != 0:
            return None

        for line in result.stdout.splitlines():
            stripped = line.strip()
            if stripped.startswith("START_TYPE"):
                # e.g.  "START_TYPE         : 4   DISABLED"
                upper = stripped.upper()
                if "DISABLED" in upper:
                    return "Disabled"
                elif "AUTO_START" in upper:
                    if "DELAYED" in upper:
                        return "AutomaticDelayed"
                    return "Automatic"
                elif "DEMAND_START" in upper:
                    return "Manual"
                elif "BOOT_START" in upper or "SYSTEM_START" in upper:
                    return "Automatic"
        return None
    except (subprocess.TimeoutExpired, OSError) as exc:
        logger.debug("Service query failed for '%s': %s", service_name, exc)
        return None


# ─── Low-level PowerShell helper ─────────────────────────────────────

def _run_powershell_check(code: str) -> bool:
    """
    Run a PowerShell snippet that should output 'True' or 'False'.
    Returns True if output is truthy.
    """
    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", code],
            capture_output=True, text=True, timeout=_SUBPROCESS_TIMEOUT,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        output = result.stdout.strip().lower()
        return output in ("true", "1", "yes")
    except (subprocess.TimeoutExpired, OSError) as exc:
        logger.debug("PowerShell check failed: %s", exc)
        return False


# ─── Scheduled Task helper ───────────────────────────────────────────

def _get_scheduled_task_state(task_name: str) -> Optional[str]:
    """
    Query a scheduled task's state.
    Returns 'Disabled', 'Ready', 'Running', etc. or None.
    """
    try:
        result = subprocess.run(
            [
                "powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                f"(Get-ScheduledTask -TaskName '{task_name}' -ErrorAction SilentlyContinue).State",
            ],
            capture_output=True, text=True, timeout=_SUBPROCESS_TIMEOUT,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        state = result.stdout.strip()
        return state if state else None
    except (subprocess.TimeoutExpired, OSError):
        return None


# ─── Single check-operation evaluator ────────────────────────────────

def _evaluate_check(check: CheckOperation) -> bool:
    """
    Evaluate ONE CheckOperation and return True if the tweak is in the
    "applied" state.
    """
    p = check.params

    if check.type == CheckType.REGISTRY_VALUE:
        actual = _read_registry_value(p["hive"], p["path"], p["name"])
        expected = p["expected"]
        if actual is None:
            return False
        # Loose comparison (int vs str, etc.)
        return str(actual).lower() == str(expected).lower()

    elif check.type == CheckType.REGISTRY_EXISTS:
        hive = p.get("hive", "HKLM")
        path = p.get("path", "")
        name = p.get("name")
        if name:
            return _read_registry_value(hive, path, name) is not None
        return _registry_key_exists(hive, path)

    elif check.type == CheckType.REGISTRY_ABSENT:
        hive = p.get("hive", "HKLM")
        path = p.get("path", "")
        name = p.get("name")
        if name:
            return _read_registry_value(hive, path, name) is None
        return not _registry_key_exists(hive, path)

    elif check.type == CheckType.SERVICE_STATUS:
        actual_startup = _get_service_startup_type(p["name"])
        expected = p.get("expected_startup", "Disabled")
        if actual_startup is None:
            return False
        return actual_startup.lower() == expected.lower()

    elif check.type == CheckType.TASK_STATUS:
        actual_state = _get_scheduled_task_state(p["name"])
        expected = p.get("expected_state", "Disabled")
        if actual_state is None:
            return False
        return actual_state.lower() == expected.lower()

    elif check.type == CheckType.POWERSHELL_CHECK:
        return _run_powershell_check(p.get("code", ""))

    elif check.type == CheckType.COMMAND_EXIT_CODE:
        cmd = p.get("command", "")
        expected_exit = p.get("expected_exit_code", 0)
        try:
            result = subprocess.run(
                cmd, shell=True, capture_output=True, timeout=_SUBPROCESS_TIMEOUT,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            return result.returncode == expected_exit
        except (subprocess.TimeoutExpired, OSError):
            return False

    else:
        logger.warning("Unknown check type: %s", check.type)
        return False


# ─── Public API ───────────────────────────────────────────────────────

def detect_single_state(tweak: TweakDefinition) -> bool:
    """
    Detect whether a single tweak is currently applied.

    Logic: ALL check_state operations must return True for the tweak
    to be considered "applied".  If there are no checks, it defaults to
    False (unapplied) — never assume applied.
    """
    if not tweak.check_state:
        return False

    for check in tweak.check_state:
        try:
            if not _evaluate_check(check):
                return False
        except Exception as exc:
            logger.warning("Check failed for tweak '%s': %s", tweak.id, exc)
            return False

    return True


def detect_all_states(tweaks: List[TweakDefinition]) -> Dict[str, bool]:
    """
    Detect the live state of every tweak.  Returns {tweak_id: is_applied}.
    This is the ground-truth — always overrides cached state.
    """
    states: Dict[str, bool] = {}

    for tweak in tweaks:
        applied = detect_single_state(tweak)
        states[tweak.id] = applied
        logger.debug("Tweak '%s' state: %s", tweak.id, "APPLIED" if applied else "default")

    applied_count = sum(1 for v in states.values() if v)
    logger.info(
        "State detection complete: %d/%d tweaks currently applied",
        applied_count, len(states),
    )
    return states
