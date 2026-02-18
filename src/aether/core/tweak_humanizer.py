"""
Tweak Humanizer — Converts technical tweak names/descriptions to human-readable format.

This module provides utilities to enhance tweak metadata quality:
  • Detects technical names (e.g., WPFTweaksHiber, WPFToggleStickyKeys)
  • Humanizes them using smart algorithms (acronym expansion, CamelCase splitting)
  • Enhances metadata using the clean database
  • Applies to both names AND descriptions

This is used by:
  • tweak_downloader.py — Apply during staging (makes changes permanent)
  • tweak_loader.py — Runtime enhancement as fallback

Public API:
    enhance_tweak_dict(raw_dict) → dict     # Main enhancement function
    is_technical_name(name) → bool
    humanize_technical_name(name) → str
"""

from __future__ import annotations

import json
import logging
import re
from pathlib import Path
from typing import Dict, Optional

logger = logging.getLogger("aether.tweak_humanizer")

_CLEAN_DATABASE_PATH = Path(__file__).parent / "enhanced_tweak_database_v3_clean.json"
_clean_database_cache: Optional[Dict[str, dict]] = None


def load_clean_database() -> Dict[str, dict]:
    """Load the clean tweak database (cached)."""
    global _clean_database_cache
    
    if _clean_database_cache is not None:
        return _clean_database_cache
    
    _clean_database_cache = {}
    
    if not _CLEAN_DATABASE_PATH.exists():
        logger.warning("Clean database not found at %s", _CLEAN_DATABASE_PATH)
        return _clean_database_cache
    
    try:
        with open(_CLEAN_DATABASE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        if isinstance(data, list):
            for entry in data:
                if isinstance(entry, dict) and "id" in entry:
                    _clean_database_cache[entry["id"]] = entry
        elif isinstance(data, dict):
            _clean_database_cache = data
        
        logger.debug("Loaded %d tweaks from clean database", len(_clean_database_cache))
    except (json.JSONDecodeError, OSError) as exc:
        logger.error("Failed to load clean database: %s", exc)
    
    return _clean_database_cache


def is_technical_name(name: str) -> bool:
    """
    Check if a name looks like a technical ID (e.g., WPFToggleStickyKeys).
    
    Returns True if:
      - Starts with WPF/WinUtil/Optimizer prefix
      - Is CamelCase without spaces
      - Is same as ID (lowercase comparison)
      - Is empty
    """
    if not name:
        return True
    
    # Technical names have common prefixes
    if any(name.startswith(prefix) for prefix in ["WPF", "WinUtil", "Optimizer"]):
        return True
    
    # Technical names are CamelCase without spaces
    if " " not in name and any(c.isupper() for c in name):
        return True
    
    # If name looks like an ID (all lowercase/underscore)
    if name.lower().replace("_", "").replace(" ", "") == name.replace(" ", ""):
        return True
    
    return False


def humanize_technical_name(name: str) -> str:
    """
    Convert technical names to human-readable format.
    
    Examples:
      WPFTweaksHiber → Configure Hibernation
      WPFToggleStickyKeys → Sticky Keys (if detected as toggle)
      EndTaskOnTaskbar → Configure End Task On Taskbar
      WPBT → Configure Windows Platform Binary Table
    """
    if not name or not is_technical_name(name):
        return name
    
    original_name = name
    
    # Step 1: Remove common prefixes
    for prefix in ["WPFTweaks", "WPFToggle", "WPF", "WinUtil", "Optimizer"]:
        if name.startswith(prefix):
            name = name[len(prefix):]
            break
    
    # Step 2: Handle acronyms and special terms BEFORE CamelCase splitting
    acronym_replacements = {
        "WPBT": "Windows Platform Binary Table",
        "RestorePoint": "System Restore Point",
        "GameDVR": "Game DVR",
        "FSO": "Fullscreen Optimizations",
    }
    for old, new in acronym_replacements.items():
        if old in name:
            name = name.replace(old, new)
    
    # Step 3: Insert spaces before capital letters (CamelCase → Camel Case)
    if " " not in name:
        name = re.sub(r'(?<!^)(?=[A-Z])', ' ', name)
    
    # Step 4: Handle word-level replacements (after splitting)
    word_replacements = {
        " Hiber ": " Hibernation ",
        " Hiber$": " Hibernation",
        "^Hiber ": "Hibernation ",
        "^Hiber$": "Hibernation",
        " Loc ": " Location ",
        " Loc$": " Location",
        "^Loc ": "Location ",
        "^Loc$": "Location",
        " Accel ": " Acceleration ",
        " Accel$": " Acceleration",
        "^Accel ": "Acceleration ",
        "^Accel$": "Acceleration",
        " Tray ": " System Tray ",
        " Tray$": " System Tray",
    }
    for pattern, replacement in word_replacements.items():
        name = re.sub(pattern, replacement, name)
    
    # Step 5: Clean up double spaces
    name = re.sub(r'\s+', ' ', name).strip()
    
    # Step 6: Remove duplicate word fragments
    words = name.split()
    cleaned_words = []
    for i, word in enumerate(words):
        # Skip if this word is a substring of the next word
        if i < len(words) - 1 and (word in words[i+1] or words[i+1] in word):
            if len(words[i+1]) > len(word):
                continue
        # Skip if already added
        if word not in cleaned_words:
            cleaned_words.append(word)
    name = ' '.join(cleaned_words)
    
    # Step 7: Add context-appropriate prefix if no action verb present
    action_verbs = ['enable', 'disable', 'show', 'hide', 'configure', 'set', 'remove', 'add', 'toggle']
    has_action = any(name.lower().startswith(verb) for verb in action_verbs)
    
    if not has_action and name:
        name = f"Configure {name}"
    
    # Step 8: Final cleanup and sanity check
    name = name.strip()
    
    # For short names (<15 chars), allow up to 4x expansion
    # For longer names, allow up to 2x expansion
    max_length = len(original_name) * (4 if len(original_name) < 15 else 2)
    if len(name) > max_length or not name:
        return original_name
    
    return name


def enhance_tweak_dict(raw_dict: dict, clean_db: Optional[Dict[str, dict]] = None) -> dict:
    """
    Enhance a raw tweak dictionary with better names and descriptions.
    
    Steps:
      1. Check if tweak exists in clean database — use those names/descriptions if better
      2. If not in clean DB, apply humanization to name AND description
      3. Return enhanced dict (original dict is not modified)
    
    Args:
        raw_dict: Raw tweak definition dict (from adapter)
        clean_db: Optional pre-loaded clean database (for efficiency)
    
    Returns:
        Enhanced tweak dict (copy with improved metadata)
    """
    # Make a copy to avoid modifying the original
    enhanced = raw_dict.copy()
    
    tweak_id = enhanced.get("id", "")
    current_name = enhanced.get("name", "")
    current_desc = enhanced.get("description", "")
    
    if not tweak_id:
        return enhanced  # Can't enhance without ID
    
    # Load clean database if not provided
    if clean_db is None:
        clean_db = load_clean_database()
    
    # Try to find in clean database
    clean_entry = clean_db.get(tweak_id)
    
    if clean_entry:
        clean_name = clean_entry.get("name", "")
        clean_desc = clean_entry.get("description", "")
        
        # Use clean database name if current name is technical
        if clean_name and is_technical_name(current_name):
            enhanced["name"] = clean_name
            logger.debug("Enhanced name for %s: %s → %s", tweak_id, current_name, clean_name)
        
        # Use clean database description if it's longer/better
        if clean_desc and (is_technical_name(current_desc) or len(clean_desc) > len(current_desc)):
            enhanced["description"] = clean_desc
            logger.debug("Enhanced description for %s", tweak_id)
    
    # Fallback humanization if name/description are still technical
    if is_technical_name(enhanced.get("name", "")):
        humanized_name = humanize_technical_name(enhanced["name"])
        if humanized_name != enhanced["name"]:
            logger.debug("Humanized name for %s: %s → %s", tweak_id, enhanced["name"], humanized_name)
            enhanced["name"] = humanized_name
    
    if is_technical_name(enhanced.get("description", "")):
        humanized_desc = humanize_technical_name(enhanced["description"])
        if humanized_desc != enhanced["description"]:
            logger.debug("Humanized description for %s", tweak_id)
            enhanced["description"] = humanized_desc
    
    return enhanced


def enhance_tweak_list(tweak_dicts: list) -> list:
    """
    Enhance a list of tweak dicts (batch processing).
    
    More efficient than calling enhance_tweak_dict() repeatedly since it loads
    the clean database only once.
    """
    clean_db = load_clean_database()
    return [enhance_tweak_dict(td, clean_db) for td in tweak_dicts]
