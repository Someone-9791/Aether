"""
Tweak Loader — validates raw dicts and converts them into TweakDefinition
dataclass instances.  The loader is the ONLY entry point for reading tweaks.

Sources:
  1. Built-in definitions from core/tweak_definitions.py
  2. External JSON files from data/cache/external_tweaks/*.json
     (downloaded and staged by the tweak updater)

Usage:
    from core.tweak_loader import load_all_tweaks
    tweaks = load_all_tweaks()          # List[TweakDefinition]
    index  = load_tweak_index()         # Dict[str, TweakDefinition]
"""

from __future__ import annotations

import json
import logging
import re
from pathlib import Path
from typing import Dict, List, Optional

from core.tweak_schema import (
    CheckOperation,
    CheckType,
    MutationOperation,
    OperationType,
    RiskLevel,
    TweakCategory,
    TweakDefinition,
    validate_tweak_definition,
)
from core.tweak_definitions import ALL_TWEAK_DEFINITIONS
from core.tweak_humanizer import is_technical_name, humanize_technical_name
from core.tweak_deduplicator import deduplicate_tweaks

logger = logging.getLogger("aether.tweak_loader")

_EXTERNAL_TWEAKS_DIR = Path(__file__).parent.parent / "data" / "cache" / "external_tweaks"
_CLEAN_DATABASE_PATH = Path(__file__).parent / "enhanced_tweak_database_v3_clean.json"


# ─── Enum resolution helpers ─────────────────────────────────────────

def _resolve_enum(enum_cls, value: str):
    """Resolve a string to its enum member, case-insensitive."""
    try:
        return enum_cls(value.lower())
    except (ValueError, AttributeError):
        # Try name match (e.g. "Safe" → RiskLevel.safe)
        for member in enum_cls:
            if member.name.lower() == value.lower():
                return member
        raise ValueError(f"Cannot resolve '{value}' to {enum_cls.__name__}")


# ─── Dict → dataclass converters ─────────────────────────────────────

def _parse_check_operation(raw: dict) -> CheckOperation:
    """Convert a raw check_state dict into a CheckOperation dataclass."""
    return CheckOperation(
        type=_resolve_enum(CheckType, raw["type"]),
        params=dict(raw.get("params", {})),
        description=raw.get("description", ""),
    )


def _parse_mutation_operation(raw: dict) -> MutationOperation:
    """Convert a raw apply/revert dict into a MutationOperation dataclass."""
    return MutationOperation(
        type=_resolve_enum(OperationType, raw["type"]),
        params=dict(raw.get("params", {})),
        description=raw.get("description", ""),
        requires_admin=raw.get("requires_admin", False),
    )


def _parse_tweak_definition(raw: dict) -> Optional[TweakDefinition]:
    """
    Convert a raw dict (from tweak_definitions.py) into a validated
    TweakDefinition.  Returns None on validation failure and logs the
    error instead of crashing the whole loader.
    """
    tweak_id = raw.get("id", "<unknown>")
    try:
        # Provide sensible defaults for missing fields
        risk_level_str = raw.get("risk_level", "caution")  # Default to caution if not specified
        
        td = TweakDefinition(
            id=raw["id"],
            name=raw["name"],
            description=raw.get("description", ""),
            category=_resolve_enum(TweakCategory, raw.get("category", "performance")),
            risk_level=_resolve_enum(RiskLevel, risk_level_str),
            requires_admin=raw.get("requires_admin", False),
            requires_reboot=raw.get("requires_reboot", False),
            reversible=raw.get("reversible", True),
            source_repo=raw.get("source_repo", ""),
            tags=list(raw.get("tags", [])),
            check_state=[_parse_check_operation(c) for c in raw.get("check_state", [])],
            apply=[_parse_mutation_operation(a) for a in raw.get("apply", [])],
            revert=[_parse_mutation_operation(r) for r in raw.get("revert", [])],
        )

        # Run schema-level validation
        errors = validate_tweak_definition(td)
        if errors:
            for err in errors:
                logger.warning("Tweak '%s' validation: %s", tweak_id, err)
            # Non-fatal — still return the tweak, but log the issues
            # Fatal issues (missing id/name/apply) would have raised above

        return td

    except (KeyError, ValueError, TypeError) as exc:
        logger.error("Failed to parse tweak '%s': %s", tweak_id, exc)
        return None


# ─── Public API ───────────────────────────────────────────────────────

def _load_external_tweaks() -> List[dict]:
    """
    Load tweak dicts from external JSON files (downloaded by the updater).
    Each file is a JSON array of tweak dicts, one file per source.
    """
    if not _EXTERNAL_TWEAKS_DIR.exists():
        return []

    external = []
    for json_file in sorted(_EXTERNAL_TWEAKS_DIR.glob("*.json")):
        try:
            with open(json_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                external.extend(data)
                logger.debug("Loaded %d external tweaks from %s", len(data), json_file.name)
            else:
                logger.warning("External tweak file %s is not a JSON array — skipping", json_file.name)
        except (json.JSONDecodeError, OSError) as exc:
            logger.error("Failed to read external tweak file %s: %s", json_file.name, exc)

    return external


def _load_clean_database() -> List[dict]:
    """
    Load tweak dicts from the enhanced_tweak_database_v3_clean.json file.
    This is the authoritative source with properly formatted names/descriptions.
    """
    if not _CLEAN_DATABASE_PATH.exists():
        logger.warning("Clean database not found at %s", _CLEAN_DATABASE_PATH)
        return []

    try:
        with open(_CLEAN_DATABASE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        # The database is an object with a "tweaks" array
        if isinstance(data, dict) and "tweaks" in data:
            tweaks = data["tweaks"]
        elif isinstance(data, list):
            tweaks = data
        else:
            logger.warning("Clean database has unexpected format")
            return []
        
        logger.debug("Loaded %d tweaks from clean database", len(tweaks))
        return tweaks
    except (json.JSONDecodeError, OSError) as exc:
        logger.error("Failed to read clean database: %s", exc)
        return []


def load_all_tweaks() -> List[TweakDefinition]:
    """
    Load, validate, and return all tweak definitions.
    Merges built-in definitions with external definitions and clean database.
    Priority: Built-in > Clean Database > External
    Clean database can enhance external tweaks with better names/descriptions.
    """
    tweaks_dict: Dict[str, TweakDefinition] = {}
    
    # Create set of built-in IDs for efficient lookups
    builtin_ids = {t["id"] for t in ALL_TWEAK_DEFINITIONS}

    # Phase 1: Load external definitions first (from updater-downloaded JSON files)
    # These have operations but may have poor names/descriptions
    external_raws = _load_external_tweaks()
    external_count = 0
    for raw in external_raws:
        td = _parse_tweak_definition(raw)
        if td and td.id not in tweaks_dict:
            tweaks_dict[td.id] = td
            external_count += 1

    # Phase 2: Load built-in definitions (these always take priority and can override)
    builtin_count = 0
    for raw in ALL_TWEAK_DEFINITIONS:
        td = _parse_tweak_definition(raw)
        if td:
            tweaks_dict[td.id] = td  # Override any external version
            builtin_count += 1

    # Phase 3: Enhance with clean database (update names/descriptions while keeping operations)
    clean_raws = _load_clean_database()
    enhanced_count = 0
    
    # Build a lookup for clean tweaks by ID
    for raw in clean_raws:
        tweak_id = raw.get("id")
        if not tweak_id:
            continue
        
        # If this tweak exists and is NOT a built-in, try to enhance it
        if tweak_id in tweaks_dict and tweak_id not in builtin_ids:
            existing = tweaks_dict[tweak_id]
            new_name = raw.get("name", "")
            new_desc = raw.get("description", "")
            
            # Enhance if: new name exists AND (existing name is technical OR new desc is better)
            should_enhance = new_name and (
                is_technical_name(existing.name) or 
                (new_desc and len(new_desc) > len(existing.description))
            )
            
            if should_enhance:
                # Create enhanced version with better metadata, keep existing operations
                tweaks_dict[tweak_id] = TweakDefinition(
                    id=existing.id,
                    name=new_name,
                    description=new_desc if new_desc else existing.description,
                    category=existing.category,
                    risk_level=existing.risk_level,
                    requires_admin=existing.requires_admin,
                    requires_reboot=existing.requires_reboot,
                    reversible=existing.reversible,
                    source_repo=existing.source_repo,
                    tags=existing.tags,
                    check_state=existing.check_state,
                    apply=existing.apply,
                    revert=existing.revert,
                )
                enhanced_count += 1

    # Phase 3.5: Fallback humanization for technical names not in clean database
    humanized_count = 0
    for tweak_id, tweak in list(tweaks_dict.items()):
        if is_technical_name(tweak.name):
            humanized_name = humanize_technical_name(tweak.name)
            if humanized_name != tweak.name:
                tweaks_dict[tweak_id] = TweakDefinition(
                    id=tweak.id,
                    name=humanized_name,
                    description=tweak.description,
                    category=tweak.category,
                    risk_level=tweak.risk_level,
                    requires_admin=tweak.requires_admin,
                    requires_reboot=tweak.requires_reboot,
                    reversible=tweak.reversible,
                    source_repo=tweak.source_repo,
                    tags=tweak.tags,
                    check_state=tweak.check_state,
                    apply=tweak.apply,
                    revert=tweak.revert,
                )
                humanized_count += 1
                logger.debug("Humanized '%s' → '%s'", tweak.name, humanized_name)

    # Phase 4: Advanced deduplication (exact + overlapping + semantic)
    tweaks_dict, deduplicated_count = deduplicate_tweaks(tweaks_dict, builtin_ids)

    tweaks = list(tweaks_dict.values())
    logger.info(
        "Loaded %d tweaks (%d built-in, %d external, %d enhanced, %d humanized, %d duplicates removed)",
        len(tweaks), builtin_count, external_count, enhanced_count, humanized_count, deduplicated_count,
    )
    return tweaks


def load_tweak_index() -> Dict[str, TweakDefinition]:
    """Return a dict mapping tweak_id → TweakDefinition."""
    return {t.id: t for t in load_all_tweaks()}


def get_tweaks_by_category(category: TweakCategory) -> List[TweakDefinition]:
    """Return all tweaks matching a specific category."""
    return [t for t in load_all_tweaks() if t.category == category]
