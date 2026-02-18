"""
Tweak Schema — Canonical data model for every tweak in Aether.

Every tweak definition **must** conform to this schema.  The UI never touches
tweak logic; it only reads TweakDefinition objects and calls the executor.

Source patterns derived from:
  • ChrisTitusTech/winutil  (registry + service + scheduled-task combos)
  • Sophia Script            (registry policies, appx removal)
  • O&O ShutUp10             (toggle-style privacy switches)
  • W4RH4WK/Debloat-Win10   (hosts-file, firewall, service disabling)

Design rules
────────────
1. ``check_state`` is a list of *CheckOperation* dicts.  The state detector
   evaluates ALL of them; the tweak is "applied" only when **every** check
   passes.
2. ``apply`` / ``revert`` are lists of *MutationOperation* dicts executed
   sequentially.  If any step fails the executor rolls back completed steps.
3. Risk levels gate UI behaviour:
   • safe      → one-click toggle
   • caution   → confirmation dialog
   • advanced  → confirmation + "I understand" checkbox
   • dangerous → blocked in normal mode, requires explicit unlock
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


# ═══════════════════════════════════════════════════════════════════════
# Enumerations
# ═══════════════════════════════════════════════════════════════════════

class RiskLevel(Enum):
    """How dangerous is this tweak?"""
    SAFE = "safe"                # No risk, easily reversible
    CAUTION = "caution"          # Minor side-effects possible
    ADVANCED = "advanced"        # May break features if misunderstood
    DANGEROUS = "dangerous"      # Irreversible or system-critical

class TweakCategory(Enum):
    """Logical grouping for the UI filter bar."""
    PRIVACY = "privacy"
    PERFORMANCE = "performance"
    GAMING = "gaming"
    NETWORK = "network"
    UI = "ui"
    SERVICES = "services"
    STORAGE = "storage"
    SECURITY = "security"
    APPS = "apps"

class OperationType(Enum):
    """Primitive operation types the executor understands."""
    REGISTRY_SET = "registry_set"          # Set a registry value
    REGISTRY_DELETE = "registry_delete"    # Delete a registry value/key
    SERVICE_SET = "service_set"            # Change service startup type
    SCHEDULED_TASK = "scheduled_task"      # Enable/disable a scheduled task
    POWERSHELL = "powershell"              # Run an inline PowerShell snippet
    FEATURE_POLICY = "feature_policy"      # Windows optional feature on/off
    APPX_REMOVE = "appx_remove"            # Remove UWP/AppX package
    FIREWALL_RULE = "firewall_rule"        # Add/remove firewall rule
    HOSTS_ENTRY = "hosts_entry"            # Add/remove hosts-file entries

class CheckType(Enum):
    """How to probe current system state."""
    REGISTRY_VALUE = "registry_value"      # Read a DWORD/String and compare
    REGISTRY_EXISTS = "registry_exists"    # Key or value exists?
    REGISTRY_ABSENT = "registry_absent"    # Key or value does NOT exist?
    SERVICE_STATUS = "service_status"      # Service startup type check
    TASK_STATUS = "task_status"            # Scheduled task enabled/disabled
    POWERSHELL_CHECK = "powershell_check"  # Arbitrary PS returning $true/$false
    FILE_CONTAINS = "file_contains"        # Grep-style check on a text file
    COMMAND_EXIT_CODE = "command_exit_code" # Run command, check exit code


# ═══════════════════════════════════════════════════════════════════════
# Operation data-classes (used inside apply / revert / check_state lists)
# ═══════════════════════════════════════════════════════════════════════

@dataclass
class CheckOperation:
    """
    One atomic check to determine if a tweak is already applied.

    Examples
    --------
    Registry value check::

        CheckOperation(
            type=CheckType.REGISTRY_VALUE,
            params={
                "hive": "HKLM",
                "path": r"SOFTWARE\\Policies\\Microsoft\\Windows\\DataCollection",
                "name": "AllowTelemetry",
                "expected": 0
            }
        )

    Service startup check::

        CheckOperation(
            type=CheckType.SERVICE_STATUS,
            params={"name": "DiagTrack", "expected_startup": "Disabled"}
        )
    """
    type: CheckType
    params: Dict[str, Any] = field(default_factory=dict)
    description: str = ""


@dataclass
class MutationOperation:
    """
    One atomic mutation (apply or revert step).

    The executor runs these sequentially.  On failure it attempts to
    undo already-completed steps using the corresponding revert list.

    Examples
    --------
    Registry set::

        MutationOperation(
            type=OperationType.REGISTRY_SET,
            params={
                "hive": "HKLM",
                "path": r"SOFTWARE\\Policies\\Microsoft\\Windows\\DataCollection",
                "name": "AllowTelemetry",
                "value": 0,
                "value_type": "DWord"
            }
        )

    Service disable::

        MutationOperation(
            type=OperationType.SERVICE_SET,
            params={"name": "DiagTrack", "startup_type": "Disabled"}
        )
    """
    type: OperationType
    params: Dict[str, Any] = field(default_factory=dict)
    description: str = ""
    requires_admin: bool = False


# ═══════════════════════════════════════════════════════════════════════
# TweakDefinition — the canonical model
# ═══════════════════════════════════════════════════════════════════════

@dataclass
class TweakDefinition:
    """
    Complete definition of a single tweak.

    This is the **only** structure the UI and executor work with.
    Tweak definition files (Python dicts / JSON) are validated and
    converted into this dataclass by the TweakLoader.

    Attributes
    ----------
    id : str
        Unique identifier, e.g. ``"disable_telemetry"``.
    name : str
        Human-readable short name shown on the card title.
    description : str
        One-liner explaining what the tweak does.
    category : TweakCategory
        Used for the filter bar in the UI.
    risk_level : RiskLevel
        Gates confirmation behaviour in the UI.
    requires_admin : bool
        If True, the tweak needs elevated privileges.
    requires_reboot : bool
        If True, a reboot is needed for full effect.
    reversible : bool
        If False, the revert list is empty and UI shows a warning.
    source_repo : str
        Attribution — which FOSS project inspired this tweak.
    tags : list[str]
        Free-form tags for search.
    check_state : list[CheckOperation]
        All checks must pass for the tweak to be considered "applied".
    apply : list[MutationOperation]
        Steps executed (in order) to apply the tweak.
    revert : list[MutationOperation]
        Steps executed (in order) to revert the tweak.
    """

    # ── Identity ──────────────────────────────────────────────────
    id: str
    name: str
    description: str
    category: TweakCategory
    risk_level: RiskLevel = RiskLevel.SAFE

    # ── Metadata ──────────────────────────────────────────────────
    requires_admin: bool = False
    requires_reboot: bool = False
    reversible: bool = True
    source_repo: str = ""
    tags: List[str] = field(default_factory=list)

    # ── Operations ────────────────────────────────────────────────
    check_state: List[CheckOperation] = field(default_factory=list)
    apply: List[MutationOperation] = field(default_factory=list)
    revert: List[MutationOperation] = field(default_factory=list)


# ═══════════════════════════════════════════════════════════════════════
# Validation helper
# ═══════════════════════════════════════════════════════════════════════

def validate_tweak_definition(td: TweakDefinition) -> List[str]:
    """
    Return a list of validation errors (empty = valid).

    Rules
    -----
    • id, name, description must be non-empty strings.
    • check_state must have at least one entry.
    • apply must have at least one entry.
    • If reversible is True, revert must have at least one entry.
    • If reversible is False, revert must be empty.
    """
    errors: List[str] = []

    if not td.id or not isinstance(td.id, str):
        errors.append("id must be a non-empty string")
    if not td.name or not isinstance(td.name, str):
        errors.append("name must be a non-empty string")
    if not td.description or not isinstance(td.description, str):
        errors.append("description must be a non-empty string")
    if not td.check_state:
        errors.append("check_state must have at least one CheckOperation")
    if not td.apply:
        errors.append("apply must have at least one MutationOperation")
    if td.reversible and not td.revert:
        errors.append("reversible=True but revert list is empty")
    if not td.reversible and td.revert:
        errors.append("reversible=False but revert list is not empty")

    return errors
