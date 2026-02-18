"""
Tweak Repo Manager — Tracks upstream open-source tweak repositories.

Persists repo metadata (commit hashes, file hashes, sync timestamps)
to a local JSON file.  The manager never downloads tweaks itself; it
only knows *what* sources exist and *when* they were last checked.

Public API:
    RepoSource              dataclass for one upstream source
    RepoManager
        .load()             read persisted state from disk
        .save()             write current state to disk
        .sources            list of RepoSource objects
        .get_source(id)     lookup by id
        .add_source(src)    register a new source
        .remove_source(id)  unregister a source
        .update_source(...)  update hash/timestamp after a sync
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

logger = logging.getLogger("aether.tweak_repo_manager")

_DEFAULT_REPO_STATE_PATH = (
    Path(__file__).parent.parent / "data" / "cache" / "tweak_repo_state.json"
)

# ═══════════════════════════════════════════════════════════════════════
# Data model
# ═══════════════════════════════════════════════════════════════════════

@dataclass
class RepoSource:
    """One upstream repository that supplies tweak definitions."""

    id: str                                    # e.g. "winutil", "sophia"
    display_name: str                          # e.g. "ChrisTitusTech/winutil"
    repo_url: str                              # GitHub HTTPS URL
    branch: str = "main"                       # Branch to track
    tweaks_path: str = ""                      # Relative path inside the repo to the tweaks file/dir
    enabled: bool = True                       # User can disable a source
    last_commit_hash: str = ""                 # SHA of last synced commit
    last_file_hash: str = ""                   # SHA-256 of last downloaded tweaks file
    last_check_time: str = ""                  # ISO-8601 timestamp of last check
    last_sync_time: str = ""                   # ISO-8601 timestamp of last successful sync
    tweak_count: int = 0                       # Number of tweaks from this source
    status: str = "never_checked"              # never_checked | up_to_date | update_available | error
    error_message: str = ""                    # Last error message, if any


# ═══════════════════════════════════════════════════════════════════════
# Built-in sources — shipped with the app
# ═══════════════════════════════════════════════════════════════════════

def _default_sources() -> List[RepoSource]:
    """Return the built-in tracked repository sources."""
    return [
        RepoSource(
            id="aether_builtin",
            display_name="Aether Built-in Tweaks",
            repo_url="local://builtin",
            branch="",
            tweaks_path="core/tweak_definitions.py",
            enabled=True,
            status="up_to_date",
        ),
        RepoSource(
            id="winutil",
            display_name="ChrisTitusTech/winutil",
            repo_url="https://github.com/ChrisTitusTech/winutil",
            branch="main",
            tweaks_path="config/tweaks.json",
            enabled=True,
        ),
        RepoSource(
            id="sophia_script",
            display_name="farag2/Sophia-Script-for-Windows",
            repo_url="https://github.com/farag2/Sophia-Script-for-Windows",
            branch="master",
            tweaks_path="src/Sophia_Script_for_Windows_11/Module/Sophia.psm1",
            enabled=False,  # Disabled by default — needs mapping work
        ),
        RepoSource(
            id="win11debloat",
            display_name="Raphire/Win11Debloat",
            repo_url="https://github.com/Raphire/Win11Debloat",
            branch="master",
            tweaks_path="Win11Debloat.ps1",
            enabled=False,
        ),
    ]


# ═══════════════════════════════════════════════════════════════════════
# Manager
# ═══════════════════════════════════════════════════════════════════════

class RepoManager:
    """
    Manages the list of tracked tweak repositories and their sync state.

    Persistence is handled via a single JSON file.
    """

    def __init__(self, state_path: Optional[Path] = None):
        self._path = state_path or _DEFAULT_REPO_STATE_PATH
        self._sources: Dict[str, RepoSource] = {}
        self._loaded = False

    # ── Properties ────────────────────────────────────────────────

    @property
    def sources(self) -> List[RepoSource]:
        """Return all registered sources."""
        if not self._loaded:
            self.load()
        return list(self._sources.values())

    @property
    def enabled_sources(self) -> List[RepoSource]:
        """Return only enabled remote sources (excludes builtin)."""
        return [
            s for s in self.sources
            if s.enabled and s.repo_url != "local://builtin"
        ]

    # ── CRUD ─────────────────────────────────────────────────────

    def get_source(self, source_id: str) -> Optional[RepoSource]:
        if not self._loaded:
            self.load()
        return self._sources.get(source_id)

    def add_source(self, source: RepoSource) -> None:
        """Register a new source (overwrites if id already exists)."""
        self._sources[source.id] = source
        self.save()
        logger.info("Added repo source: %s", source.id)

    def remove_source(self, source_id: str) -> bool:
        """Unregister a source.  Returns True if it existed."""
        if source_id in self._sources:
            del self._sources[source_id]
            self.save()
            logger.info("Removed repo source: %s", source_id)
            return True
        return False

    def update_source(
        self,
        source_id: str,
        *,
        last_commit_hash: Optional[str] = None,
        last_file_hash: Optional[str] = None,
        last_check_time: Optional[str] = None,
        last_sync_time: Optional[str] = None,
        tweak_count: Optional[int] = None,
        status: Optional[str] = None,
        error_message: Optional[str] = None,
    ) -> None:
        """Update specific fields on a source and persist."""
        src = self._sources.get(source_id)
        if not src:
            logger.warning("Cannot update unknown source '%s'", source_id)
            return

        if last_commit_hash is not None:
            src.last_commit_hash = last_commit_hash
        if last_file_hash is not None:
            src.last_file_hash = last_file_hash
        if last_check_time is not None:
            src.last_check_time = last_check_time
        if last_sync_time is not None:
            src.last_sync_time = last_sync_time
        if tweak_count is not None:
            src.tweak_count = tweak_count
        if status is not None:
            src.status = status
        if error_message is not None:
            src.error_message = error_message

        self.save()

    def set_source_enabled(self, source_id: str, enabled: bool) -> None:
        """Toggle a source on/off."""
        src = self._sources.get(source_id)
        if src:
            src.enabled = enabled
            self.save()

    # ── Persistence ──────────────────────────────────────────────

    def load(self) -> None:
        """Load persisted repo state from disk, merging with defaults."""
        self._loaded = True

        # Start with defaults
        for src in _default_sources():
            self._sources[src.id] = src

        if not self._path.exists():
            logger.debug("No repo state file at %s — using defaults", self._path)
            return

        try:
            with open(self._path, "r", encoding="utf-8") as f:
                data = json.load(f)

            if not isinstance(data, dict) or "sources" not in data:
                logger.warning("Malformed repo state file — using defaults")
                return

            for raw in data["sources"]:
                try:
                    src = RepoSource(**raw)
                    self._sources[src.id] = src
                except (TypeError, KeyError) as exc:
                    logger.warning("Skipping malformed source entry: %s", exc)

            logger.info("Loaded %d repo sources from disk", len(self._sources))

        except (json.JSONDecodeError, OSError) as exc:
            logger.error("Failed to load repo state: %s", exc)

    def save(self) -> None:
        """Persist current repo state to disk."""
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            data = {
                "version": 1,
                "last_modified": datetime.utcnow().isoformat() + "Z",
                "sources": [asdict(s) for s in self._sources.values()],
            }
            # Atomic write: write to temp then rename
            tmp_path = self._path.with_suffix(".tmp")
            with open(tmp_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            tmp_path.replace(self._path)
            logger.debug("Saved %d repo sources to disk", len(self._sources))

        except OSError as exc:
            logger.error("Failed to save repo state: %s", exc)

    # ── Convenience ──────────────────────────────────────────────

    def now_iso(self) -> str:
        """Return current UTC time as ISO-8601 string."""
        return datetime.utcnow().isoformat() + "Z"
