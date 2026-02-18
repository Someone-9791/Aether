"""
Tweak State Cache — JSON-backed persistence for detected tweak states.

The cache is a convenience layer for quick UI repaints.  The STATE
DETECTOR always overrides cached values — the cache never wins over
a live system query.

Public API:
    TweakStateCache(path)
        .load()                       → Dict[str, bool]
        .save(states)                 → None
        .get(tweak_id)                → Optional[bool]
        .set(tweak_id, applied)       → None
        .merge_live(live_states)      → Dict[str, bool]
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Dict, Optional

logger = logging.getLogger("aether.tweak_state_cache")

_DEFAULT_CACHE_PATH = Path(__file__).parent.parent / "data" / "cache" / "tweak_states.json"


class TweakStateCache:
    """Thin JSON cache for tweak applied/unapplied states."""

    def __init__(self, path: Optional[Path] = None):
        self._path = path or _DEFAULT_CACHE_PATH
        self._states: Dict[str, bool] = {}

    # ─── IO ──────────────────────────────────────────────────────

    def load(self) -> Dict[str, bool]:
        """Load cached states from disk.  Returns empty dict on failure."""
        if not self._path.exists():
            logger.debug("Cache file not found at %s — starting fresh", self._path)
            self._states = {}
            return self._states

        try:
            with open(self._path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                self._states = {k: bool(v) for k, v in data.items()}
                logger.debug("Loaded %d cached tweak states", len(self._states))
            else:
                self._states = {}
        except (json.JSONDecodeError, OSError) as exc:
            logger.warning("Failed to load tweak state cache: %s", exc)
            self._states = {}

        return dict(self._states)

    def save(self, states: Optional[Dict[str, bool]] = None) -> None:
        """Persist states to disk.  Creates parent directories."""
        if states is not None:
            self._states = dict(states)

        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            with open(self._path, "w", encoding="utf-8") as f:
                json.dump(self._states, f, indent=2, sort_keys=True)
            logger.debug("Saved %d tweak states to cache", len(self._states))
        except OSError as exc:
            logger.warning("Failed to save tweak state cache: %s", exc)

    # ─── Accessors ───────────────────────────────────────────────

    def get(self, tweak_id: str) -> Optional[bool]:
        """Get cached state for a single tweak.  None if not cached."""
        return self._states.get(tweak_id)

    def set(self, tweak_id: str, applied: bool) -> None:
        """Update cached state for a single tweak (in-memory only)."""
        self._states[tweak_id] = applied

    # ─── Merge ───────────────────────────────────────────────────

    def merge_live(self, live_states: Dict[str, bool]) -> Dict[str, bool]:
        """
        Merge live-detected states into the cache.
        LIVE ALWAYS WINS — this is the cardinal rule.

        Returns the merged result.
        """
        # Start with cached values (preserves tweaks that weren't re-detected)
        merged = dict(self._states)
        # Overwrite with every live detection
        merged.update(live_states)
        self._states = merged
        return dict(self._states)
