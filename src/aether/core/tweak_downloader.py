"""
Tweak Downloader — Securely downloads, validates, and stages tweak files.

Responsibilities:
  1. Accept raw content (bytes) from the update checker
  2. Parse it into Aether tweak JSON format (with repo-specific adapters)
  3. Validate every tweak definition against the schema
  4. Write to a staging directory — NEVER directly to the live location
  5. Return a manifest of what was staged for the updater to commit

The downloader never touches live tweak files.  The updater orchestrator
handles the atomic commit step.

Public API:
    StagedUpdate            dataclass describing a staged update
    TweakDownloader
        .stage_update(source, raw_content) → StagedUpdate
        .clear_staging()                    → None
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

from core.tweak_repo_manager import RepoSource
from core.tweak_schema import validate_tweak_definition
from core.tweak_loader import _parse_tweak_definition
from core.tweak_humanizer import enhance_tweak_list

logger = logging.getLogger("aether.tweak_downloader")

_STAGING_DIR = Path(__file__).parent.parent / "data" / "cache" / "tweak_staging"
_EXTERNAL_TWEAKS_DIR = Path(__file__).parent.parent / "data" / "cache" / "external_tweaks"


# ═══════════════════════════════════════════════════════════════════════
# Result dataclass
# ═══════════════════════════════════════════════════════════════════════

@dataclass
class StagedUpdate:
    """Describes a staged tweak update ready for commit."""

    source_id: str
    staged_path: Path = field(default_factory=lambda: Path())
    tweak_count: int = 0
    new_tweaks: List[str] = field(default_factory=list)      # IDs of brand-new tweaks
    updated_tweaks: List[str] = field(default_factory=list)   # IDs of tweaks with changes
    removed_tweaks: List[str] = field(default_factory=list)   # IDs no longer present upstream
    validation_errors: List[str] = field(default_factory=list)
    file_hash: str = ""
    success: bool = False
    error: str = ""


# ═══════════════════════════════════════════════════════════════════════
# Repo-specific adapters (convert foreign format → Aether schema)
# ═══════════════════════════════════════════════════════════════════════

def _adapt_winutil(raw_json: dict) -> List[dict]:
    """
    Convert winutil's tweaks.json format into Aether tweak dicts.

    winutil format:
      { "tweakName": { "registry": [...], "service": [...], ... } }

    We extract registry and service operations and map them to our schema.
    """
    tweaks = []

    for tweak_name, tweak_data in raw_json.items():
        if not isinstance(tweak_data, dict):
            continue

        tweak_id = f"winutil_{tweak_name.lower().replace(' ', '_')}"

        # Determine category from winutil's data
        category = "performance"
        description = tweak_data.get("description", tweak_name)
        if isinstance(description, list):
            description = " ".join(description)

        # Build check_state and apply/revert from registry entries
        check_state = []
        apply_ops = []
        revert_ops = []

        # Registry operations
        for reg_entry in tweak_data.get("registry", []):
            if not isinstance(reg_entry, dict):
                continue

            path = reg_entry.get("Path", "")
            name = reg_entry.get("Name", "")
            value = reg_entry.get("Value", "")
            orig_value = reg_entry.get("OriginalValue", "")
            reg_type = reg_entry.get("Type", "DWord")

            if not path or not name:
                continue

            # Parse hive from path
            hive = "HKLM"
            reg_path = path
            if path.startswith("HKLM:"):
                hive = "HKLM"
                reg_path = path[5:].lstrip("\\")
            elif path.startswith("HKCU:"):
                hive = "HKCU"
                reg_path = path[5:].lstrip("\\")
            elif path.startswith("HKEY_LOCAL_MACHINE\\"):
                hive = "HKLM"
                reg_path = path[len("HKEY_LOCAL_MACHINE\\"):]
            elif path.startswith("HKEY_CURRENT_USER\\"):
                hive = "HKCU"
                reg_path = path[len("HKEY_CURRENT_USER\\"):]

            check_state.append({
                "type": "registry_value",
                "params": {
                    "hive": hive,
                    "path": reg_path,
                    "name": name,
                    "expected": value,
                },
                "description": f"Check {name} in {reg_path}",
            })

            apply_ops.append({
                "type": "registry_set",
                "params": {
                    "hive": hive,
                    "path": reg_path,
                    "name": name,
                    "value": value,
                    "value_type": reg_type,
                },
                "description": f"Set {name} = {value}",
                "requires_admin": hive == "HKLM",
            })

            if orig_value != "":
                revert_ops.append({
                    "type": "registry_set",
                    "params": {
                        "hive": hive,
                        "path": reg_path,
                        "name": name,
                        "value": orig_value,
                        "value_type": reg_type,
                    },
                    "description": f"Restore {name} = {orig_value}",
                    "requires_admin": hive == "HKLM",
                })

        # Service operations
        for svc_entry in tweak_data.get("service", []):
            if not isinstance(svc_entry, dict):
                continue

            svc_name = svc_entry.get("Name", "")
            startup = svc_entry.get("StartupType", "")
            orig_startup = svc_entry.get("OriginalType", "")

            if not svc_name or not startup:
                continue

            check_state.append({
                "type": "service_status",
                "params": {"name": svc_name, "expected_startup": startup},
                "description": f"Check {svc_name} startup type",
            })

            apply_ops.append({
                "type": "service_set",
                "params": {"name": svc_name, "startup_type": startup},
                "description": f"Set {svc_name} to {startup}",
                "requires_admin": True,
            })

            if orig_startup:
                revert_ops.append({
                    "type": "service_set",
                    "params": {"name": svc_name, "startup_type": orig_startup},
                    "description": f"Restore {svc_name} to {orig_startup}",
                    "requires_admin": True,
                })

        # Skip tweaks with no actionable operations
        if not check_state or not apply_ops:
            continue

        # Categorize based on name heuristics
        name_lower = tweak_name.lower()
        if any(w in name_lower for w in ["telemetry", "privacy", "tracking", "cortana", "advertising"]):
            category = "privacy"
        elif any(w in name_lower for w in ["game", "gaming", "xbox"]):
            category = "gaming"
        elif any(w in name_lower for w in ["network", "dns", "wifi"]):
            category = "network"
        elif any(w in name_lower for w in ["visual", "animation", "ui", "taskbar", "start menu"]):
            category = "ui"
        elif any(w in name_lower for w in ["service", "defender"]):
            category = "services"
        elif any(w in name_lower for w in ["storage", "disk", "cleanup", "temp"]):
            category = "storage"

        tweaks.append({
            "id": tweak_id,
            "name": tweak_name,
            "description": description if isinstance(description, str) else str(description),
            "category": category,
            "risk_level": "caution",
            "requires_admin": any(op.get("requires_admin", False) for op in apply_ops),
            "requires_reboot": tweak_data.get("restart", False) is True or tweak_data.get("restart", "") == "true",
            "reversible": len(revert_ops) > 0,
            "source_repo": "ChrisTitusTech/winutil",
            "tags": ["winutil", category],
            "check_state": check_state,
            "apply": apply_ops,
            "revert": revert_ops,
        })

    return tweaks


def _adapt_generic_json(raw_json: Any) -> List[dict]:
    """
    Attempt to parse a generic JSON file as a list of Aether tweak dicts.
    Supports both list-of-dicts and dict-of-dicts formats.
    """
    if isinstance(raw_json, list):
        return [item for item in raw_json if isinstance(item, dict)]
    elif isinstance(raw_json, dict):
        # Could be {id: tweak_dict, ...} format
        result = []
        for key, val in raw_json.items():
            if isinstance(val, dict):
                if "id" not in val:
                    val["id"] = key
                result.append(val)
        return result
    return []


_ADAPTERS = {
    "winutil": _adapt_winutil,
}


# ═══════════════════════════════════════════════════════════════════════
# Downloader
# ═══════════════════════════════════════════════════════════════════════

class TweakDownloader:
    """
    Downloads, adapts, validates, and stages tweak definitions.
    """

    def __init__(
        self,
        staging_dir: Optional[Path] = None,
        external_dir: Optional[Path] = None,
    ):
        self._staging_dir = staging_dir or _STAGING_DIR
        self._external_dir = external_dir or _EXTERNAL_TWEAKS_DIR

    def stage_update(
        self,
        source: RepoSource,
        raw_content: bytes,
        commit_hash: str = "",
    ) -> StagedUpdate:
        """
        Parse raw content, validate, and write to staging directory.

        Does NOT touch the live external_tweaks directory.
        Returns a StagedUpdate describing what was staged.
        """
        result = StagedUpdate(source_id=source.id)
        result.file_hash = hashlib.sha256(raw_content).hexdigest()

        # Step 1: Parse raw content (with JSONC / control-char sanitization)
        try:
            raw_json = self._parse_json_lenient(raw_content)
        except (json.JSONDecodeError, UnicodeDecodeError, ValueError) as exc:
            result.error = f"Failed to parse JSON: {exc}"
            logger.error("JSON parse failed for %s: %s", source.id, exc)
            return result

        # Step 2: Adapt to Aether format using repo-specific adapter
        adapter = _ADAPTERS.get(source.id, _adapt_generic_json)
        try:
            tweak_dicts = adapter(raw_json)
        except Exception as exc:
            result.error = f"Adapter failed: {exc}"
            logger.error("Adapter failed for %s: %s", source.id, exc)
            return result

        if not tweak_dicts:
            result.error = "No tweaks found after adaptation"
            logger.warning("No tweaks extracted from %s", source.id)
            return result

        # Step 2.5: Enhance tweak metadata (humanize names/descriptions)
        try:
            tweak_dicts = enhance_tweak_list(tweak_dicts)
            logger.info("Enhanced metadata for %d tweaks from %s", len(tweak_dicts), source.id)
        except Exception as exc:
            logger.warning("Failed to enhance tweaks from %s: %s", source.id, exc)
            # Continue with original tweaks if enhancement fails

        # Step 2.6: Remove internal duplicates (same ID within this source)
        seen_ids = set()
        deduplicated_tweaks = []
        for tweak_dict in tweak_dicts:
            tweak_id = tweak_dict.get("id", "")
            if tweak_id and tweak_id not in seen_ids:
                seen_ids.add(tweak_id)
                deduplicated_tweaks.append(tweak_dict)
            elif tweak_id:
                logger.warning("Duplicate ID '%s' within source '%s', skipping duplicate", tweak_id, source.id)
        
        if len(deduplicated_tweaks) < len(tweak_dicts):
            logger.info("Removed %d internal duplicates from %s", 
                       len(tweak_dicts) - len(deduplicated_tweaks), source.id)
        tweak_dicts = deduplicated_tweaks

        # Step 3: Validate every tweak
        valid_tweaks = []
        for raw_dict in tweak_dicts:
            td = _parse_tweak_definition(raw_dict)
            if td is None:
                result.validation_errors.append(
                    f"Failed to parse: {raw_dict.get('id', '<unknown>')}"
                )
                continue

            errors = validate_tweak_definition(td)
            # We allow tweaks with non-fatal validation warnings
            if any("must be a non-empty string" in e for e in errors):
                result.validation_errors.append(
                    f"Invalid tweak {td.id}: {'; '.join(errors)}"
                )
                continue

            valid_tweaks.append(raw_dict)

        if not valid_tweaks:
            result.error = f"No valid tweaks after validation ({len(result.validation_errors)} errors)"
            return result

        # Step 4: Diff against existing external tweaks (for new/updated/removed)
        existing_path = self._external_dir / f"{source.id}.json"
        existing_ids = set()
        if existing_path.exists():
            try:
                with open(existing_path, "r", encoding="utf-8") as f:
                    existing_data = json.load(f)
                existing_ids = {t.get("id", "") for t in existing_data if isinstance(t, dict)}
            except (json.JSONDecodeError, OSError):
                pass

        new_ids = {t.get("id", "") for t in valid_tweaks}
        result.new_tweaks = sorted(new_ids - existing_ids)
        result.updated_tweaks = sorted(new_ids & existing_ids)
        result.removed_tweaks = sorted(existing_ids - new_ids)
        result.tweak_count = len(valid_tweaks)

        # Step 5: Write to staging directory
        try:
            self._staging_dir.mkdir(parents=True, exist_ok=True)
            staged_path = self._staging_dir / f"{source.id}.json"

            staged_data = {
                "source_id": source.id,
                "commit_hash": commit_hash,
                "file_hash": result.file_hash,
                "tweak_count": len(valid_tweaks),
                "tweaks": valid_tweaks,
            }

            with open(staged_path, "w", encoding="utf-8") as f:
                json.dump(staged_data, f, indent=2)

            result.staged_path = staged_path
            result.success = True
            logger.info(
                "Staged %d tweaks for %s (%d new, %d updated, %d removed)",
                len(valid_tweaks), source.id,
                len(result.new_tweaks), len(result.updated_tweaks), len(result.removed_tweaks),
            )

        except OSError as exc:
            result.error = f"Failed to write staging file: {exc}"
            logger.error("Staging write failed for %s: %s", source.id, exc)

        return result

    def clear_staging(self) -> None:
        """Remove all files from the staging directory."""
        if self._staging_dir.exists():
            shutil.rmtree(self._staging_dir, ignore_errors=True)
            logger.debug("Cleared staging directory")

    def get_external_tweaks_dir(self) -> Path:
        """Return the path to the external tweaks directory."""
        return self._external_dir

    @staticmethod
    def _parse_json_lenient(raw_content: bytes) -> Any:
        """
        Parse JSON content leniently — handles JSONC (comments) and
        control characters that upstream repos may include.

        Comment stripping is done *outside* quoted strings so that URLs
        like ``https://...`` are preserved.
        """
        text = raw_content.decode("utf-8-sig")  # Handle BOM

        # ---- strip comments while respecting JSON strings ----
        # Walk the text character-by-character.  When inside a quoted
        # string (tracking the opening `"` and skipping `\"`), copy
        # verbatim.  Otherwise replace // … and /* … */ with blanks.
        out: list[str] = []
        i = 0
        length = len(text)
        in_string = False
        while i < length:
            ch = text[i]
            if in_string:
                out.append(ch)
                if ch == '\\' and i + 1 < length:
                    # escaped char — consume next char too
                    i += 1
                    out.append(text[i])
                elif ch == '"':
                    in_string = False
                i += 1
                continue
            # outside a string
            if ch == '"':
                in_string = True
                out.append(ch)
                i += 1
            elif ch == '/' and i + 1 < length and text[i + 1] == '/':
                # single-line comment — skip to EOL
                i += 2
                while i < length and text[i] != '\n':
                    i += 1
            elif ch == '/' and i + 1 < length and text[i + 1] == '*':
                # multi-line comment — skip to */
                i += 2
                while i < length:
                    if text[i] == '*' and i + 1 < length and text[i + 1] == '/':
                        i += 2
                        break
                    i += 1
            else:
                out.append(ch)
                i += 1

        text = ''.join(out)

        # Strip trailing commas before ] or }  (common in hand-edited JSON)
        text = re.sub(r',\s*([}\]])', r'\1', text)

        # strict=False allows control characters inside string values
        return json.loads(text, strict=False)
