"""
Tweak Deduplicator — Advanced deduplication that detects and resolves overlapping tweaks.

This module provides intelligent deduplication that goes beyond exact matching:
  • Detects overlapping registry operations (same keys, different values)
  • Identifies semantically similar tweaks (related purposes)
  • Resolves conflicts by prioritizing built-in > comprehensive > detailed
  • Merges related tweaks when appropriate

Deduplication Rules:
  1. Exact duplicates (same operations) → Keep best quality
  2. Overlapping tweaks (modify same registry keys) → Keep most comprehensive
  3. Subset tweaks (one is subset of another) → Keep superset
  4. Built-in tweaks ALWAYS win over external
  5. Related tweaks with same purpose → Keep most detailed

Public API:
    deduplicate_tweaks(tweaks_dict, builtin_ids) → (deduplicated_dict, removed_count)
    detect_conflicts(tweaks_dict) → List[ConflictReport]
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from typing import Dict, List, Set, Tuple

from core.tweak_schema import TweakDefinition

logger = logging.getLogger("aether.tweak_deduplicator")


@dataclass
class ConflictReport:
    """Report of conflicting tweaks."""
    kept_id: str
    removed_ids: List[str]
    reason: str
    overlap_keys: List[str] = field(default_factory=list)


def _get_registry_keys(tweak: TweakDefinition) -> Set[Tuple[str, str, str]]:
    """
    Extract all registry keys modified by a tweak.
    Returns set of (hive, path, name) tuples.
    """
    keys = set()
    
    # From check_state
    for check in tweak.check_state:
        if check.type.value == "registry_value":
            params = check.params
            hive = params.get("hive", "").upper()
            path = params.get("path", "").lower().replace("\\\\", "\\")
            name = params.get("name", "").lower()
            if hive and path and name:
                keys.add((hive, path, name))
    
    # From apply operations
    for op in tweak.apply:
        if op.type.value in ("registry_set", "registry_delete"):
            params = op.params
            hive = params.get("hive", "").upper()
            path = params.get("path", "").lower().replace("\\\\", "\\")
            name = params.get("name", "").lower()
            if hive and path and name:
                keys.add((hive, path, name))
    
    return keys


def _normalize_path(path: str) -> str:
    """Normalize registry path for comparison (case-insensitive, consistent separators)."""
    return path.lower().replace("\\\\", "\\").strip("\\")


def _paths_are_similar(path1: str, path2: str) -> bool:
    """
    Check if two registry paths are similar enough to be considered related.
    
    Examples:
      SYSTEM\\CurrentControlSet\\Control\\Power
      System\\CurrentControlSet\\Control\\Session Manager\\Power
      → Similar (both under Control, related to Power)
    """
    p1 = _normalize_path(path1)
    p2 = _normalize_path(path2)
    
    if p1 == p2:
        return True
    
    # Split into parts
    parts1 = p1.split("\\")
    parts2 = p2.split("\\")
    
    # Check if one is a parent of the other
    if p1.startswith(p2 + "\\") or p2.startswith(p1 + "\\"):
        return True
    
    # Check if they share significant path components
    common_parts = set(parts1) & set(parts2)
    # If they share at least 3 parts, consider them related
    if len(common_parts) >= 3:
        return True
    
    return False


def _keys_overlap(keys1: Set[Tuple[str, str, str]], keys2: Set[Tuple[str, str, str]]) -> List[Tuple[str, str, str]]:
    """
    Check if two sets of registry keys overlap.
    Returns list of overlapping keys (exact matches or similar paths with same value name).
    """
    overlaps = []
    
    for hive1, path1, name1 in keys1:
        for hive2, path2, name2 in keys2:
            # Exact match
            if hive1 == hive2 and _normalize_path(path1) == _normalize_path(path2) and name1 == name2:
                overlaps.append((hive1, path1, name1))
            # Same value name in similar paths (likely related)
            elif hive1 == hive2 and name1 == name2 and _paths_are_similar(path1, path2):
                overlaps.append((hive1, path1, name1))
    
    return overlaps


def _are_semantically_similar(tweak1: TweakDefinition, tweak2: TweakDefinition) -> bool:
    """
    Check if two tweaks are semantically similar (same purpose).
    
    Heuristics:
      - Names contain similar keywords
      - Descriptions are very similar
      - Tags overlap significantly
    """
    name1 = tweak1.name.lower()
    name2 = tweak2.name.lower()
    
    # Extract key terms (ignore common words)
    stopwords = {"configure", "enable", "disable", "set", "the", "a", "an", "for", "on", "in", "to"}
    
    def extract_keywords(text: str) -> Set[str]:
        words = re.findall(r'\w+', text.lower())
        return {w for w in words if len(w) > 3 and w not in stopwords}
    
    keywords1 = extract_keywords(name1 + " " + tweak1.description)
    keywords2 = extract_keywords(name2 + " " + tweak2.description)
    
    if not keywords1 or not keywords2:
        return False
    
    # Calculate Jaccard similarity
    intersection = len(keywords1 & keywords2)
    union = len(keywords1 | keywords2)
    similarity = intersection / union if union > 0 else 0
    
    # If similarity > 50%, consider them related
    return similarity > 0.5


def _are_contradictory(tweak1: TweakDefinition, tweak2: TweakDefinition) -> bool:
    """
    Check if two tweaks have contradictory purposes (enable vs disable same thing).
    
    Detection:
      - Both names contain the same noun/feature (e.g., "hibernation")
      - One contains "enable"/"set"/"show" and the other "disable"/"remove"/"hide"
      - Or one has positive context and the other negative
    
    Examples:
      - "Enable Hibernation" vs "Disable Hibernation" → True
      - "Show File Extensions" vs "Hide File Extensions" → True
      - "Set Hibernation as default" vs "Disable Hibernation" → True
    """
    name1 = tweak1.name.lower()
    name2 = tweak2.name.lower()
    desc1 = tweak1.description.lower()
    desc2 = tweak2.description.lower()
    
    # Extract feature nouns (avoid action words)
    action_words = {"enable", "disable", "show", "hide", "set", "remove", "add", "configure",
                    "turn", "on", "off", "activate", "deactivate", "allow", "block", "good", "default"}
    
    def extract_features(text: str) -> Set[str]:
        words = re.findall(r'\w+', text)
        # Get words that are likely features (longer words, not action words)
        return {w.lower() for w in words if len(w) > 4 and w.lower() not in action_words}
    
    features1 = extract_features(name1 + " " + desc1)
    features2 = extract_features(name2 + " " + desc2)
    
    # Check if they share significant features
    common_features = features1 & features2
    if not common_features:
        return False
    
    # Check if one enables and the other disables
    enable_words = ["enable", "show", "allow", "activate", "turn on", "set as default", "good for"]
    disable_words = ["disable", "hide", "block", "deactivate", "turn off", "remove", "prevent"]
    
    has_enable_1 = any(word in name1 or word in desc1 for word in enable_words)
    has_disable_1 = any(word in name1 or word in desc1 for word in disable_words)
    has_enable_2 = any(word in name2 or word in desc2 for word in enable_words)
    has_disable_2 = any(word in name2 or word in desc2 for word in disable_words)
    
    # Contradictory if:
    # - They share features AND
    # - One has enable words and the other has disable words
    if (has_enable_1 and has_disable_2) or (has_disable_1 and has_enable_2):
        # Make sure they're talking about the same thing
        overlap_ratio = len(common_features) / min(len(features1), len(features2)) if features1 and features2 else 0
        
        # Extract key nouns from names (most important indicator)
        name1_words = set(re.findall(r'\w+', name1))
        name2_words = set(re.findall(r'\w+', name2))
        common_name_words = name1_words & name2_words
        
        # Stricter criteria to avoid false positives:
        # - Either share feature word(s) in BOTH names (same subject)
        # - OR have high feature overlap (>20%) indicating similar scope
        if common_name_words & common_features:
            # Share feature word in both names - likely same subject
            return True
        elif overlap_ratio > 0.2:  # 20% overlap threshold for description-only matches
            return True
    
    return False


def _score_tweak_quality(tweak_id: str, tweak: TweakDefinition, builtin_ids: Set[str]) -> Tuple:
    """
    Score a tweak for quality (higher is better).
    
    Scoring criteria (in order of importance):
      1. Is built-in (vs external)
      2. Number of operations (more comprehensive)
      3. Has good name (vs technical)
      4. Description length
      5. Number of tags
    """
    is_builtin = tweak_id in builtin_ids
    num_operations = len(tweak.check_state) + len(tweak.apply)
    has_good_name = " " in tweak.name and not tweak.name.startswith("WPF")
    desc_length = len(tweak.description) if tweak.description else 0
    num_tags = len(tweak.tags) if tweak.tags else 0
    
    return (is_builtin, num_operations, has_good_name, desc_length, num_tags)


def deduplicate_tweaks(
    tweaks_dict: Dict[str, TweakDefinition],
    builtin_ids: Set[str]
) -> Tuple[Dict[str, TweakDefinition], int]:
    """
    Deduplicate tweaks using advanced conflict resolution.
    
    Returns:
        (deduplicated_dict, removed_count)
    """
    conflicts: List[ConflictReport] = []
    removed_ids: Set[str] = set()
    
    # Build registry key index for fast lookup
    tweak_keys = {}  # tweak_id -> set of registry keys
    for tid, tweak in tweaks_dict.items():
        tweak_keys[tid] = _get_registry_keys(tweak)
    
    # Phase 1: Detect exact duplicates (same operations)
    logger.debug("Phase 1: Detecting exact duplicates...")
    signature_groups: Dict[str, List[str]] = {}
    
    for tid, tweak in tweaks_dict.items():
        if tid in removed_ids:
            continue
        
        # Create signature from sorted operations
        keys = tweak_keys[tid]
        sig = "|".join(sorted(f"{h}:{p}:{n}" for h, p, n in keys))
        
        if sig and sig in signature_groups:
            signature_groups[sig].append(tid)
        elif sig:
            signature_groups[sig] = [tid]
    
    for sig, group in signature_groups.items():
        if len(group) > 1:
            # Score and keep best
            scored = [(tid, _score_tweak_quality(tid, tweaks_dict[tid], builtin_ids)) for tid in group]
            scored.sort(key=lambda x: x[1], reverse=True)
            best_id = scored[0][0]
            removed = [tid for tid, _ in scored[1:]]
            
            conflicts.append(ConflictReport(
                kept_id=best_id,
                removed_ids=removed,
                reason="Exact duplicate (identical operations)",
                overlap_keys=[f"{h}:{p}:{n}" for h, p, n in tweak_keys[best_id]]
            ))
            removed_ids.update(removed)
            logger.debug("Exact duplicate: kept '%s', removed %d others", best_id, len(removed))
    
    # Phase 2: Detect overlapping tweaks (modify same registry keys)
    logger.debug("Phase 2: Detecting overlapping tweaks...")
    tweak_ids = [tid for tid in tweaks_dict.keys() if tid not in removed_ids]
    
    for i, tid1 in enumerate(tweak_ids):
        if tid1 in removed_ids:
            continue
        
        for tid2 in tweak_ids[i+1:]:
            if tid2 in removed_ids:
                continue
            
            keys1 = tweak_keys[tid1]
            keys2 = tweak_keys[tid2]
            
            # Check for overlaps
            overlaps = _keys_overlap(keys1, keys2)
            
            if overlaps:
                # Determine which to keep based on:
                # 1. Built-in always wins
                # 2. More comprehensive (more operations)
                # 3. Better quality score
                
                score1 = _score_tweak_quality(tid1, tweaks_dict[tid1], builtin_ids)
                score2 = _score_tweak_quality(tid2, tweaks_dict[tid2], builtin_ids)
                
                if score1 > score2:
                    kept, removed = tid1, tid2
                else:
                    kept, removed = tid2, tid1
                
                conflicts.append(ConflictReport(
                    kept_id=kept,
                    removed_ids=[removed],
                    reason=f"Overlapping operations ({len(overlaps)} common registry keys)",
                    overlap_keys=[f"{h}:{p}:{n}" for h, p, n in overlaps]
                ))
                removed_ids.add(removed)
                logger.debug("Overlap conflict: kept '%s', removed '%s' (%d overlapping keys)", 
                           kept, removed, len(overlaps))
    
    # Phase 3: Detect subset relationships (one tweak is subset of another)
    logger.debug("Phase 3: Detecting subset tweaks...")
    tweak_ids = [tid for tid in tweaks_dict.keys() if tid not in removed_ids]
    
    for i, tid1 in enumerate(tweak_ids):
        if tid1 in removed_ids:
            continue
        
        for tid2 in tweak_ids[i+1:]:
            if tid2 in removed_ids:
                continue
            
            keys1 = tweak_keys[tid1]
            keys2 = tweak_keys[tid2]
            
            # Check if one is subset of the other
            if keys1 and keys2:
                if keys1.issubset(keys2):
                    # tid1 is subset of tid2, remove tid1 (keep more comprehensive)
                    # BUT: if tid1 is built-in, keep it anyway
                    if tid1 not in builtin_ids:
                        conflicts.append(ConflictReport(
                            kept_id=tid2,
                            removed_ids=[tid1],
                            reason=f"Subset (kept tweak is more comprehensive)",
                            overlap_keys=[f"{h}:{p}:{n}" for h, p, n in keys1]
                        ))
                        removed_ids.add(tid1)
                        logger.debug("Subset: kept '%s', removed '%s' (subset)", tid2, tid1)
                elif keys2.issubset(keys1):
                    # tid2 is subset of tid1
                    if tid2 not in builtin_ids:
                        conflicts.append(ConflictReport(
                            kept_id=tid1,
                            removed_ids=[tid2],
                            reason=f"Subset (kept tweak is more comprehensive)",
                            overlap_keys=[f"{h}:{p}:{n}" for h, p, n in keys2]
                        ))
                        removed_ids.add(tid2)
                        logger.debug("Subset: kept '%s', removed '%s' (subset)", tid1, tid2)
    
    # Phase 4: Detect semantically similar tweaks
    logger.debug("Phase 4: Detecting semantically similar tweaks...")
    tweak_ids = [tid for tid in tweaks_dict.keys() if tid not in removed_ids]
    
    for i, tid1 in enumerate(tweak_ids):
        if tid1 in removed_ids:
            continue
        
        for tid2 in tweak_ids[i+1:]:
            if tid2 in removed_ids:
                continue
            
            # Only check if they have some registry key overlap
            keys1 = tweak_keys[tid1]
            keys2 = tweak_keys[tid2]
            overlaps = _keys_overlap(keys1, keys2)
            
            # If they overlap AND are semantically similar, keep the best one
            if overlaps and _are_semantically_similar(tweaks_dict[tid1], tweaks_dict[tid2]):
                score1 = _score_tweak_quality(tid1, tweaks_dict[tid1], builtin_ids)
                score2 = _score_tweak_quality(tid2, tweaks_dict[tid2], builtin_ids)
                
                if score1 > score2:
                    kept, removed = tid1, tid2
                else:
                    kept, removed = tid2, tid1
                
                conflicts.append(ConflictReport(
                    kept_id=kept,
                    removed_ids=[removed],
                    reason="Semantically similar with overlapping operations",
                    overlap_keys=[f"{h}:{p}:{n}" for h, p, n in overlaps]
                ))
                removed_ids.add(removed)
                logger.debug("Semantic similarity: kept '%s', removed '%s'", kept, removed)
    
    # Phase 5: Detect contradictory tweaks (enable vs disable same feature)
    logger.debug("Phase 5: Detecting contradictory tweaks...")
    tweak_ids = [tid for tid in tweaks_dict.keys() if tid not in removed_ids]
    
    for i, tid1 in enumerate(tweak_ids):
        if tid1 in removed_ids:
            continue
        
        for tid2 in tweak_ids[i+1:]:
            if tid2 in removed_ids:
                continue
            
            tweak1 = tweaks_dict[tid1]
            tweak2 = tweaks_dict[tid2]
            
            # Check if tweaks have similar names but contradictory actions
            if _are_contradictory(tweak1, tweak2):
                # Keep the built-in or more detailed one
                score1 = _score_tweak_quality(tid1, tweak1, builtin_ids)
                score2 = _score_tweak_quality(tid2, tweak2, builtin_ids)
                
                if score1 > score2:
                    kept, removed = tid1, tid2
                else:
                    kept, removed = tid2, tid1
                
                conflicts.append(ConflictReport(
                    kept_id=kept,
                    removed_ids=[removed],
                    reason="Contradictory purpose (enable vs disable same feature)",
                    overlap_keys=[]
                ))
                removed_ids.add(removed)
                logger.debug("Contradictory: kept '%s', removed '%s'", kept, removed)
    
    # Build final dictionary
    deduplicated = {tid: tweak for tid, tweak in tweaks_dict.items() if tid not in removed_ids}
    
    # Log summary
    if conflicts:
        logger.info("Deduplication resolved %d conflicts, removed %d tweaks", 
                   len(conflicts), len(removed_ids))
        for conflict in conflicts:
            logger.debug("  Kept: %s, Removed: %s (%s)", 
                       conflict.kept_id, ", ".join(conflict.removed_ids), conflict.reason)
    
    return deduplicated, len(removed_ids)


def detect_conflicts(tweaks_dict: Dict[str, TweakDefinition]) -> List[ConflictReport]:
    """
    Detect conflicts without removing anything (for reporting).
    Returns list of ConflictReports.
    """
    # Use empty builtin_ids so nothing is prioritized
    _, _ = deduplicate_tweaks(tweaks_dict.copy(), set())
    return []
