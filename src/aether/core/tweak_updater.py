"""
Tweak Updater — Orchestrates the entire update lifecycle.

This is the single integration point that ties together:
  • RepoManager     (what sources we track)
  • UpdateChecker   (are there changes?)
  • TweakDownloader (validate + stage)
  • Atomic commit   (staging → live, with rollback)
  • Hot-reload      (signal the UI to re-read definitions)

The updater NEVER touches the UI directly.  It emits Qt signals
that the UI subscribes to.

Public API:
    UpdateSummary            aggregated result of an update cycle
    TweakUpdater
        .check_for_updates() → UpdateSummary      (check only, no changes)
        .apply_updates()     → UpdateSummary      (commit staged updates)
        .get_deprecated()    → List[str]           (IDs removed upstream)

    Signals (via TweakUpdaterSignals):
        updates_available    (UpdateSummary)
        update_applied       (UpdateSummary)
        check_started        ()
        check_finished       ()
        error_occurred       (str)
"""

from __future__ import annotations

import json
import logging
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from PySide6.QtCore import QObject, Signal

from core.tweak_repo_manager import RepoManager, RepoSource
from core.tweak_update_checker import TweakUpdateChecker, CheckResult
from core.tweak_downloader import TweakDownloader, StagedUpdate

logger = logging.getLogger("aether.tweak_updater")

_EXTERNAL_TWEAKS_DIR = Path(__file__).parent.parent / "data" / "cache" / "external_tweaks"
_DEPRECATED_PATH = Path(__file__).parent.parent / "data" / "cache" / "deprecated_tweaks.json"


# ═══════════════════════════════════════════════════════════════════════
# Summary dataclass
# ═══════════════════════════════════════════════════════════════════════

@dataclass
class UpdateSummary:
    """Aggregated result of a full update check or apply cycle."""

    checked_sources: int = 0
    sources_with_updates: int = 0
    total_new_tweaks: int = 0
    total_updated_tweaks: int = 0
    total_removed_tweaks: int = 0
    errors: List[str] = field(default_factory=list)
    source_results: Dict[str, CheckResult] = field(default_factory=dict)
    staged_updates: Dict[str, StagedUpdate] = field(default_factory=dict)
    success: bool = False

    @property
    def has_updates(self) -> bool:
        return self.sources_with_updates > 0

    @property
    def summary_text(self) -> str:
        if not self.has_updates:
            return "All tweak sources are up to date."
        parts = []
        if self.total_new_tweaks:
            parts.append(f"{self.total_new_tweaks} new")
        if self.total_updated_tweaks:
            parts.append(f"{self.total_updated_tweaks} updated")
        if self.total_removed_tweaks:
            parts.append(f"{self.total_removed_tweaks} deprecated")
        return f"Updates available: {', '.join(parts)} tweaks from {self.sources_with_updates} source(s)."


# ═══════════════════════════════════════════════════════════════════════
# Qt signal bridge (keeps core logic free of QObject constraints)
# ═══════════════════════════════════════════════════════════════════════

class TweakUpdaterSignals(QObject):
    """Signals emitted during the update lifecycle."""

    updates_available = Signal(object)   # UpdateSummary
    update_applied = Signal(object)      # UpdateSummary
    check_started = Signal()
    check_finished = Signal()
    error_occurred = Signal(str)
    tweaks_reloaded = Signal()           # Fired after hot-reload


# ═══════════════════════════════════════════════════════════════════════
# Updater
# ═══════════════════════════════════════════════════════════════════════

class TweakUpdater:
    """
    Orchestrates tweak updates: check → stage → commit → reload.

    This class does NOT run on a QThread itself — the caller is
    responsible for running it in a background thread and connecting
    the signals on the main thread.
    """

    def __init__(self):
        self.signals = TweakUpdaterSignals()
        self._repo_manager = RepoManager()
        self._checker = TweakUpdateChecker()
        self._downloader = TweakDownloader()
        self._last_summary: Optional[UpdateSummary] = None

    # ── Properties ────────────────────────────────────────────────

    @property
    def repo_manager(self) -> RepoManager:
        return self._repo_manager

    @property
    def last_summary(self) -> Optional[UpdateSummary]:
        return self._last_summary

    # ── Main operations ──────────────────────────────────────────

    def check_for_updates(self) -> UpdateSummary:
        """
        Check all enabled sources for available updates.

        This only checks and stages — it does NOT commit to live.
        Returns an UpdateSummary the UI can inspect.
        """
        summary = UpdateSummary()
        self.signals.check_started.emit()

        try:
            sources = self._repo_manager.enabled_sources
            summary.checked_sources = len(sources)

            if not sources:
                logger.info("No enabled remote sources to check")
                summary.success = True
                self._last_summary = summary
                self.signals.check_finished.emit()
                return summary

            # Check each source
            check_results = self._checker.check_all(sources)

            for result in check_results:
                summary.source_results[result.source_id] = result

                # Update repo manager with check timestamp
                self._repo_manager.update_source(
                    result.source_id,
                    last_check_time=self._repo_manager.now_iso(),
                )

                if result.error:
                    summary.errors.append(f"{result.source_id}: {result.error}")
                    self._repo_manager.update_source(
                        result.source_id,
                        status="error",
                        error_message=result.error,
                    )
                    continue

                if not result.has_update:
                    existing_src = self._repo_manager.get_source(result.source_id)
                    self._repo_manager.update_source(
                        result.source_id,
                        status="up_to_date",
                        last_commit_hash=result.latest_commit_hash or
                            (existing_src.last_commit_hash if existing_src else ""),
                        error_message="",
                    )
                    continue

                # Stage the update
                source = self._repo_manager.get_source(result.source_id)
                if source and result.raw_content:
                    staged = self._downloader.stage_update(
                        source, result.raw_content, result.latest_commit_hash,
                    )
                    summary.staged_updates[result.source_id] = staged

                    if staged.success:
                        summary.sources_with_updates += 1
                        summary.total_new_tweaks += len(staged.new_tweaks)
                        summary.total_updated_tweaks += len(staged.updated_tweaks)
                        summary.total_removed_tweaks += len(staged.removed_tweaks)

                        self._repo_manager.update_source(
                            result.source_id,
                            status="update_available",
                            error_message="",
                        )
                    else:
                        summary.errors.append(
                            f"{result.source_id}: staging failed — {staged.error}"
                        )
                        self._repo_manager.update_source(
                            result.source_id,
                            status="error",
                            error_message=staged.error,
                        )

            summary.success = True
            self._last_summary = summary

            if summary.has_updates:
                self.signals.updates_available.emit(summary)
            self.signals.check_finished.emit()

            logger.info(
                "Update check complete: %d sources checked, %d with updates",
                summary.checked_sources, summary.sources_with_updates,
            )

        except Exception as exc:
            summary.errors.append(f"Unexpected: {exc}")
            self.signals.error_occurred.emit(str(exc))
            self.signals.check_finished.emit()
            logger.error("Update check failed: %s", exc, exc_info=True)

        return summary

    def apply_updates(self) -> UpdateSummary:
        """
        Commit all staged updates to the live external_tweaks directory.

        Atomic: writes each source's tweaks as a single JSON file.
        On failure, rolls back to the previous version.
        """
        summary = self._last_summary
        if not summary or not summary.staged_updates:
            logger.info("No staged updates to apply")
            return summary or UpdateSummary()

        external_dir = _EXTERNAL_TWEAKS_DIR
        external_dir.mkdir(parents=True, exist_ok=True)

        rollback_files: Dict[str, Optional[bytes]] = {}  # source_id → previous content (or None)

        try:
            for source_id, staged in summary.staged_updates.items():
                if not staged.success:
                    continue

                live_path = external_dir / f"{source_id}.json"

                # Backup existing file for rollback
                if live_path.exists():
                    rollback_files[source_id] = live_path.read_bytes()
                else:
                    rollback_files[source_id] = None

                # Read staged data and extract just the tweaks list
                try:
                    with open(staged.staged_path, "r", encoding="utf-8") as f:
                        staged_data = json.load(f)

                    tweaks_list = staged_data.get("tweaks", [])

                    # Atomic write: write to .tmp then rename
                    tmp_path = live_path.with_suffix(".tmp")
                    with open(tmp_path, "w", encoding="utf-8") as f:
                        json.dump(tweaks_list, f, indent=2)
                    tmp_path.replace(live_path)

                    # Track deprecated tweaks
                    if staged.removed_tweaks:
                        self._record_deprecated(staged.removed_tweaks, source_id)

                    # Update repo manager
                    source_result = summary.source_results.get(source_id)
                    self._repo_manager.update_source(
                        source_id,
                        last_commit_hash=source_result.latest_commit_hash if source_result else "",
                        last_file_hash=staged.file_hash,
                        last_sync_time=self._repo_manager.now_iso(),
                        tweak_count=staged.tweak_count,
                        status="up_to_date",
                        error_message="",
                    )

                    logger.info("Committed %d tweaks for source %s", staged.tweak_count, source_id)

                except Exception as exc:
                    # Rollback this specific file
                    logger.error("Failed to commit %s: %s — rolling back", source_id, exc)
                    self._rollback_file(live_path, rollback_files.get(source_id))
                    summary.errors.append(f"Commit failed for {source_id}: {exc}")
                    continue

            # Clean up staging
            self._downloader.clear_staging()

            # Emit reload signal
            self.signals.update_applied.emit(summary)
            self.signals.tweaks_reloaded.emit()

            logger.info("All updates committed successfully")

        except Exception as exc:
            # Catastrophic failure — rollback everything
            logger.error("Catastrophic update failure: %s — rolling back all", exc)
            for source_id, prev_content in rollback_files.items():
                live_path = external_dir / f"{source_id}.json"
                self._rollback_file(live_path, prev_content)
            summary.errors.append(f"Catastrophic failure: {exc}")
            self.signals.error_occurred.emit(str(exc))

        return summary

    # ── Deprecated tweak tracking ────────────────────────────────

    def _record_deprecated(self, tweak_ids: List[str], source_id: str) -> None:
        """Record deprecated tweak IDs (removed upstream but may still be applied)."""
        deprecated = self._load_deprecated()

        for tid in tweak_ids:
            if tid not in deprecated:
                deprecated[tid] = {
                    "source_id": source_id,
                    "deprecated_at": self._repo_manager.now_iso(),
                }

        self._save_deprecated(deprecated)
        logger.info("Recorded %d deprecated tweaks from %s", len(tweak_ids), source_id)

    def _load_deprecated(self) -> Dict[str, dict]:
        """Load the deprecated tweaks registry."""
        if not _DEPRECATED_PATH.exists():
            return {}
        try:
            with open(_DEPRECATED_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return {}

    def _save_deprecated(self, deprecated: Dict[str, dict]) -> None:
        """Save the deprecated tweaks registry."""
        try:
            _DEPRECATED_PATH.parent.mkdir(parents=True, exist_ok=True)
            with open(_DEPRECATED_PATH, "w", encoding="utf-8") as f:
                json.dump(deprecated, f, indent=2)
        except OSError as exc:
            logger.error("Failed to save deprecated tweaks: %s", exc)

    def get_deprecated(self) -> Dict[str, dict]:
        """Return the set of deprecated tweak IDs and their metadata."""
        return self._load_deprecated()

    # ── Rollback helper ──────────────────────────────────────────

    @staticmethod
    def _rollback_file(path: Path, prev_content: Optional[bytes]) -> None:
        """Restore a file to its previous content, or delete if it didn't exist."""
        try:
            if prev_content is None:
                if path.exists():
                    path.unlink()
            else:
                with open(path, "wb") as f:
                    f.write(prev_content)
            logger.info("Rolled back %s", path.name)
        except OSError as exc:
            logger.error("Rollback failed for %s: %s", path.name, exc)
