"""
Tweak Executor — Safely applies and reverts tweaks with rollback.

Each mutation operation is executed in order.  If ANY step fails, the
executor attempts to roll back all previously-completed steps by running
the corresponding revert operations.

Public API:
    apply_tweak(tweak, dry_run=False) → TweakResult
    revert_tweak(tweak, dry_run=False) → TweakResult
"""

from __future__ import annotations

import ctypes
import logging
import subprocess
import winreg
from dataclasses import dataclass, field
from typing import List, Optional

from core.tweak_schema import MutationOperation, OperationType, TweakDefinition

logger = logging.getLogger("aether.tweak_executor")

_SUBPROCESS_TIMEOUT = 30  # generous timeout for apply/revert ops

# Registry hive map
_HIVE_MAP = {
    "HKLM": winreg.HKEY_LOCAL_MACHINE,
    "HKEY_LOCAL_MACHINE": winreg.HKEY_LOCAL_MACHINE,
    "HKCU": winreg.HKEY_CURRENT_USER,
    "HKEY_CURRENT_USER": winreg.HKEY_CURRENT_USER,
    "HKCR": winreg.HKEY_CLASSES_ROOT,
    "HKU": winreg.HKEY_USERS,
}

# Registry value type map
_TYPE_MAP = {
    "dword": winreg.REG_DWORD,
    "string": winreg.REG_SZ,
    "expandstring": winreg.REG_EXPAND_SZ,
    "multistring": winreg.REG_MULTI_SZ,
    "binary": winreg.REG_BINARY,
    "qword": winreg.REG_QWORD,
}


# ─── Result types ─────────────────────────────────────────────────────

@dataclass
class StepResult:
    """Result of a single mutation step."""
    index: int
    description: str
    success: bool
    error: str = ""
    dry_run: bool = False


@dataclass
class TweakResult:
    """Full result of an apply or revert operation."""
    tweak_id: str
    tweak_name: str
    action: str              # "apply" or "revert"
    success: bool
    steps: List[StepResult] = field(default_factory=list)
    rollback_attempted: bool = False
    rollback_success: bool = False
    error_summary: str = ""
    dry_run: bool = False


# ─── Admin check ──────────────────────────────────────────────────────

def is_admin() -> bool:
    """Check if the current process has administrator privileges."""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except (AttributeError, OSError):
        return False


# ─── Low-level executors ──────────────────────────────────────────────

def _exec_registry_set(params: dict) -> None:
    """Set a registry value.  Creates the key path if it doesn't exist."""
    hive = _HIVE_MAP[params["hive"].upper()]
    path = params["path"]
    name = params["name"]
    value = params["value"]
    vtype_str = params.get("value_type", "DWord").lower()
    vtype = _TYPE_MAP.get(vtype_str, winreg.REG_DWORD)

    # Create key if it doesn't exist
    key = winreg.CreateKeyEx(hive, path, 0, winreg.KEY_WRITE)
    try:
        winreg.SetValueEx(key, name, 0, vtype, value)
    finally:
        winreg.CloseKey(key)


def _exec_registry_delete(params: dict) -> None:
    """Delete a single registry value.  Silently succeeds if missing."""
    hive = _HIVE_MAP[params["hive"].upper()]
    path = params["path"]
    name = params.get("name")

    if name:
        try:
            key = winreg.OpenKey(hive, path, 0, winreg.KEY_SET_VALUE)
            try:
                winreg.DeleteValue(key, name)
            finally:
                winreg.CloseKey(key)
        except FileNotFoundError:
            pass  # Already gone — not an error
    else:
        # Delete entire key (use with caution)
        try:
            winreg.DeleteKey(hive, path)
        except FileNotFoundError:
            pass


def _exec_service_set(params: dict) -> None:
    """Change a service's startup type using sc.exe."""
    name = params["name"]
    startup = params["startup_type"]

    # Map friendly names → sc.exe config values
    sc_map = {
        "disabled": "disabled",
        "manual": "demand",
        "automatic": "auto",
        "automaticdelayed": "delayed-auto",
    }
    sc_type = sc_map.get(startup.lower())
    if sc_type is None:
        raise ValueError(f"Unknown startup type: {startup}")

    result = subprocess.run(
        ["sc.exe", "config", name, f"start={sc_type}"],
        capture_output=True, text=True, timeout=_SUBPROCESS_TIMEOUT,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    if result.returncode != 0:
        raise RuntimeError(f"sc.exe config {name} failed: {result.stderr.strip() or result.stdout.strip()}")

    # Also stop the service if disabling it
    if startup.lower() == "disabled":
        subprocess.run(
            ["sc.exe", "stop", name],
            capture_output=True, text=True, timeout=_SUBPROCESS_TIMEOUT,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        # Don't check return code — service may already be stopped


def _exec_scheduled_task(params: dict) -> None:
    """Enable or disable a scheduled task."""
    name = params["name"]
    action = params.get("action", "disable").lower()

    if action == "disable":
        cmd = f"Disable-ScheduledTask -TaskName '{name}' -ErrorAction Stop"
    elif action == "enable":
        cmd = f"Enable-ScheduledTask -TaskName '{name}' -ErrorAction Stop"
    else:
        raise ValueError(f"Unknown task action: {action}")

    result = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", cmd],
        capture_output=True, text=True, timeout=_SUBPROCESS_TIMEOUT,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Scheduled task {action} failed: {result.stderr.strip()}")


def _exec_powershell(params: dict) -> None:
    """Run an arbitrary PowerShell command."""
    code = params.get("code", "")
    if not code:
        raise ValueError("Empty PowerShell code")

    result = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", code],
        capture_output=True, text=True, timeout=_SUBPROCESS_TIMEOUT,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    if result.returncode != 0:
        stderr = result.stderr.strip()
        # Some PS commands write to stderr but succeed — only fail on exit code
        raise RuntimeError(f"PowerShell failed (exit {result.returncode}): {stderr[:500]}")


def _exec_feature_policy(params: dict) -> None:
    """Set a Windows feature policy via DISM or PowerShell."""
    feature = params.get("feature", "")
    action = params.get("action", "disable").lower()

    if action == "disable":
        cmd = f"Disable-WindowsOptionalFeature -Online -FeatureName '{feature}' -NoRestart -ErrorAction Stop"
    else:
        cmd = f"Enable-WindowsOptionalFeature -Online -FeatureName '{feature}' -NoRestart -ErrorAction Stop"

    result = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", cmd],
        capture_output=True, text=True, timeout=60,  # features can be slow
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Feature policy failed: {result.stderr.strip()[:500]}")


def _exec_appx_remove(params: dict) -> None:
    """Remove a UWP/AppX package."""
    package = params.get("package", "")
    all_users = params.get("all_users", False)
    
    if not package:
        raise ValueError("Package name required for AppX removal")
    
    if all_users:
        # Remove for all users
        cmd = f"Get-AppxPackage -Name '{package}' -AllUsers | Remove-AppxPackage -AllUsers -ErrorAction Stop"
    else:
        # Remove for current user only
        cmd = f"Get-AppxPackage -Name '{package}' | Remove-AppxPackage -ErrorAction Stop"
    
    result = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", cmd],
        capture_output=True, text=True, timeout=_SUBPROCESS_TIMEOUT,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    if result.returncode != 0:
        stderr = result.stderr.strip()
        # AppX removal can succeed but write to stderr, check for specific errors
        if "Cannot find" in stderr or "doesn't exist" in stderr.lower():
            # Package not found is not an error (already removed)
            pass
        else:
            raise RuntimeError(f"AppX removal failed: {stderr[:500]}")


def _exec_firewall_rule(params: dict) -> None:
    """Add or remove a Windows Firewall rule."""
    action = params.get("action", "add").lower()
    rule_name = params.get("name", "")
    
    if not rule_name:
        raise ValueError("Rule name required for firewall operations")
    
    if action == "add":
        # Add firewall rule
        direction = params.get("direction", "outbound")  # in/out/inbound/outbound
        protocol = params.get("protocol", "TCP")
        port = params.get("port", "")
        program = params.get("program", "")
        rule_action = params.get("rule_action", "block")  # allow/block
        
        cmd_parts = ["netsh", "advfirewall", "firewall", "add", "rule", f"name={rule_name}"]
        cmd_parts.append(f"dir={direction}")
        cmd_parts.append(f"action={rule_action}")
        
        if protocol:
            cmd_parts.append(f"protocol={protocol}")
        if port:
            cmd_parts.append(f"localport={port}")
        if program:
            cmd_parts.append(f"program={program}")
        
    elif action == "remove" or action == "delete":
        # Remove firewall rule by name
        cmd_parts = ["netsh", "advfirewall", "firewall", "delete", "rule", f"name={rule_name}"]
    else:
        raise ValueError(f"Unknown firewall action: {action}")
    
    result = subprocess.run(
        cmd_parts,
        capture_output=True, text=True, timeout=_SUBPROCESS_TIMEOUT,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    if result.returncode != 0:
        stderr = result.stderr.strip() or result.stdout.strip()
        # Deletion of non-existent rule is not an error
        if action in ["remove", "delete"] and ("No rules" in stderr or "not found" in stderr.lower()):
            pass
        else:
            raise RuntimeError(f"Firewall rule {action} failed: {stderr[:500]}")


def _exec_hosts_entry(params: dict) -> None:
    """Add or remove an entry in the Windows hosts file."""
    import os
    
    action = params.get("action", "add").lower()
    ip = params.get("ip", "")
    hostname = params.get("hostname", "")
    
    if not hostname:
        raise ValueError("Hostname required for hosts file operations")
    
    hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
    
    # Read current hosts file
    try:
        with open(hosts_path, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
    except FileNotFoundError:
        lines = []
    
    if action == "add":
        if not ip:
            raise ValueError("IP address required for adding hosts entry")
        
        # Check if entry already exists
        entry_line = f"{ip}\t{hostname}\n"
        for line in lines:
            if line.strip() and not line.strip().startswith("#"):
                parts = line.split()
                if len(parts) >= 2 and parts[1] == hostname:
                    # Entry exists, update it
                    lines[lines.index(line)] = entry_line
                    break
        else:
            # Entry doesn't exist, add it
            lines.append(entry_line)
        
    elif action == "remove" or action == "delete":
        # Remove all entries matching the hostname
        lines = [line for line in lines if not (
            line.strip() and 
            not line.strip().startswith("#") and 
            len(line.split()) >= 2 and 
            line.split()[1] == hostname
        )]
    else:
        raise ValueError(f"Unknown hosts file action: {action}")
    
    # Write back to hosts file (requires admin)
    try:
        with open(hosts_path, "w", encoding="utf-8") as f:
            f.writelines(lines)
    except PermissionError:
        raise RuntimeError("Administrator privileges required to modify hosts file")


# ─── Operation dispatcher ────────────────────────────────────────────

_EXECUTOR_MAP = {
    OperationType.REGISTRY_SET: _exec_registry_set,
    OperationType.REGISTRY_DELETE: _exec_registry_delete,
    OperationType.SERVICE_SET: _exec_service_set,
    OperationType.SCHEDULED_TASK: _exec_scheduled_task,
    OperationType.POWERSHELL: _exec_powershell,
    OperationType.FEATURE_POLICY: _exec_feature_policy,
    OperationType.APPX_REMOVE: _exec_appx_remove,
    OperationType.FIREWALL_RULE: _exec_firewall_rule,
    OperationType.HOSTS_ENTRY: _exec_hosts_entry,
}


def _execute_operation(op: MutationOperation, dry_run: bool = False) -> None:
    """
    Execute a single MutationOperation.
    In dry_run mode, logs what WOULD happen but doesn't execute.
    """
    executor = _EXECUTOR_MAP.get(op.type)
    if executor is None:
        raise NotImplementedError(f"No executor for operation type: {op.type}")

    if dry_run:
        logger.info("[DRY RUN] Would execute %s: %s", op.type.value, op.description or op.params)
        return

    executor(op.params)


# ─── Rollback logic ──────────────────────────────────────────────────

def _attempt_rollback(
    completed_ops: List[MutationOperation],
    revert_ops: List[MutationOperation],
    tweak_id: str,
) -> bool:
    """
    Attempt to rollback after a failure.  Runs the revert operations
    for any steps that completed.  Returns True if rollback succeeded.

    Note: We run ALL revert operations (not just the ones that completed)
    because partial state is worse than full rollback.
    """
    if not revert_ops:
        logger.warning("No revert operations for tweak '%s' — cannot rollback", tweak_id)
        return False

    success = True
    for op in revert_ops:
        try:
            _execute_operation(op, dry_run=False)
        except Exception as exc:
            logger.error("Rollback step failed for '%s': %s", tweak_id, exc)
            success = False

    return success


# ─── Public API ───────────────────────────────────────────────────────

def apply_tweak(tweak: TweakDefinition, dry_run: bool = False) -> TweakResult:
    """
    Apply a tweak by executing all its apply operations in order.
    If any step fails, rolls back using the tweak's revert operations.
    """
    result = TweakResult(
        tweak_id=tweak.id,
        tweak_name=tweak.name,
        action="apply",
        success=False,
        dry_run=dry_run,
    )

    # Admin check
    if tweak.requires_admin and not is_admin() and not dry_run:
        result.error_summary = "Administrator privileges required"
        result.steps.append(StepResult(
            index=0, description="Admin check",
            success=False, error="Not running as administrator",
        ))
        return result

    if not tweak.apply:
        result.error_summary = "No apply operations defined"
        return result

    completed: List[MutationOperation] = []

    for idx, op in enumerate(tweak.apply):
        step = StepResult(
            index=idx,
            description=op.description or f"{op.type.value}: {op.params}",
            success=False,
            dry_run=dry_run,
        )

        try:
            _execute_operation(op, dry_run=dry_run)
            step.success = True
            completed.append(op)
        except Exception as exc:
            step.error = str(exc)
            result.steps.append(step)
            logger.error(
                "Apply step %d failed for tweak '%s': %s",
                idx, tweak.id, exc,
            )

            # Attempt rollback
            if not dry_run and completed:
                result.rollback_attempted = True
                result.rollback_success = _attempt_rollback(
                    completed, tweak.revert, tweak.id,
                )

            result.error_summary = f"Step {idx} failed: {exc}"
            return result

        result.steps.append(step)

    result.success = True
    if not dry_run:
        logger.info("Tweak '%s' applied successfully (%d steps)", tweak.id, len(tweak.apply))
    return result


def revert_tweak(tweak: TweakDefinition, dry_run: bool = False) -> TweakResult:
    """
    Revert a tweak by executing all its revert operations in order.
    """
    result = TweakResult(
        tweak_id=tweak.id,
        tweak_name=tweak.name,
        action="revert",
        success=False,
        dry_run=dry_run,
    )

    if not tweak.reversible:
        result.error_summary = "This tweak is marked as irreversible"
        return result

    if not tweak.revert:
        result.error_summary = "No revert operations defined"
        return result

    # Admin check — revert ops may also need admin
    needs_admin = any(op.requires_admin for op in tweak.revert) or tweak.requires_admin
    if needs_admin and not is_admin() and not dry_run:
        result.error_summary = "Administrator privileges required for revert"
        return result

    for idx, op in enumerate(tweak.revert):
        step = StepResult(
            index=idx,
            description=op.description or f"{op.type.value}: {op.params}",
            success=False,
            dry_run=dry_run,
        )

        try:
            _execute_operation(op, dry_run=dry_run)
            step.success = True
        except Exception as exc:
            step.error = str(exc)
            step.success = False
            logger.error(
                "Revert step %d failed for tweak '%s': %s",
                idx, tweak.id, exc,
            )

        result.steps.append(step)

    # Revert is "successful" if all steps passed
    result.success = all(s.success for s in result.steps)
    if result.success and not dry_run:
        logger.info("Tweak '%s' reverted successfully (%d steps)", tweak.id, len(tweak.revert))
    elif not result.success:
        failed = [s for s in result.steps if not s.success]
        result.error_summary = f"{len(failed)} revert step(s) failed"

    return result
