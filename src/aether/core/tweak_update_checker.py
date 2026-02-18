"""
Tweak Update Checker — Detects whether upstream tweak repos have changed.

Uses a two-tier detection strategy:
  1. **Commit hash** — query GitHub API for the latest commit on the tracked
     branch.  If the hash differs from the last synced hash → update available.
  2. **File hash** — download just the target file and SHA-256 it.  If the
     hash differs from the stored hash → update available (catches amended
     commits or force-pushes that don't change the commit pointer).

All network calls use urllib (stdlib) with timeouts; no third-party deps.
This module never writes files — it only *detects* and *reports*.

Public API:
    CheckResult             dataclass for one source's check result
    TweakUpdateChecker
        .check_source(src)  → CheckResult
        .check_all(sources) → List[CheckResult]
"""

from __future__ import annotations

import hashlib
import json
import logging
import ssl
import urllib.request
import urllib.error
from dataclasses import dataclass
from typing import List, Optional, Tuple

from core.tweak_repo_manager import RepoSource

logger = logging.getLogger("aether.tweak_update_checker")

_GITHUB_API = "https://api.github.com"
_TIMEOUT = 15  # seconds for HTTP requests
_USER_AGENT = "Aether-Updater/1.0"


# ═══════════════════════════════════════════════════════════════════════
# Result dataclass
# ═══════════════════════════════════════════════════════════════════════

@dataclass
class CheckResult:
    """Result of checking a single repo source for updates."""

    source_id: str
    has_update: bool = False
    latest_commit_hash: str = ""
    latest_file_hash: str = ""
    raw_content: bytes = b""        # downloaded file content (for downloader)
    error: str = ""
    checked: bool = False           # True if the check completed (even with no update)


# ═══════════════════════════════════════════════════════════════════════
# HTTP helpers (stdlib only)
# ═══════════════════════════════════════════════════════════════════════

def _make_request(url: str, accept: str = "application/json") -> bytes:
    """
    Perform a GET request with timeout and proper headers.
    Returns raw response bytes.  Raises on HTTP/network errors.
    """
    headers = {
        "User-Agent": _USER_AGENT,
        "Accept": accept,
    }
    req = urllib.request.Request(url, headers=headers)

    # Create SSL context that validates certs
    ctx = ssl.create_default_context()

    with urllib.request.urlopen(req, timeout=_TIMEOUT, context=ctx) as resp:
        return resp.read()


def _github_api_get(endpoint: str) -> dict:
    """Call a GitHub REST API endpoint and return parsed JSON."""
    url = f"{_GITHUB_API}{endpoint}"
    raw = _make_request(url, accept="application/vnd.github.v3+json")
    return json.loads(raw)


# ═══════════════════════════════════════════════════════════════════════
# Checker
# ═══════════════════════════════════════════════════════════════════════

class TweakUpdateChecker:
    """
    Stateless checker — given a RepoSource, determines whether an update
    is available by comparing commit hashes and file hashes.
    """

    def check_source(self, source: RepoSource) -> CheckResult:
        """
        Check a single source for updates.

        Strategy:
          1. GET /repos/{owner}/{repo}/commits/{branch} → latest commit SHA
          2. If commit SHA differs from stored → download target file
          3. SHA-256 the file → compare with stored file hash
          4. If either hash differs → has_update = True
        """
        result = CheckResult(source_id=source.id)

        if source.repo_url == "local://builtin":
            result.checked = True
            return result

        if not source.repo_url.startswith("https://github.com/"):
            result.error = f"Unsupported repo URL: {source.repo_url}"
            return result

        try:
            owner, repo = self._parse_github_url(source.repo_url)
        except ValueError as exc:
            result.error = str(exc)
            return result

        # Step 1: Check latest commit hash
        try:
            latest_commit = self._get_latest_commit(owner, repo, source.branch)
            result.latest_commit_hash = latest_commit
        except Exception as exc:
            result.error = f"Failed to check commit: {exc}"
            logger.warning("Commit check failed for %s: %s", source.id, exc)
            return result

        # Quick exit if commit hash hasn't changed
        if latest_commit == source.last_commit_hash:
            result.checked = True
            result.has_update = False
            logger.debug("Source %s: commit unchanged (%s)", source.id, latest_commit[:8])
            return result

        # Step 2: Commit changed — download the target file
        try:
            file_content = self._download_raw_file(owner, repo, source.branch, source.tweaks_path)
            result.raw_content = file_content
        except Exception as exc:
            result.error = f"Failed to download file: {exc}"
            logger.warning("File download failed for %s: %s", source.id, exc)
            return result

        # Step 3: Compute file hash
        file_hash = hashlib.sha256(file_content).hexdigest()
        result.latest_file_hash = file_hash

        # Step 4: Compare hashes
        if file_hash != source.last_file_hash:
            result.has_update = True
            logger.info(
                "Source %s: update available (commit %s → %s, file hash changed)",
                source.id, source.last_commit_hash[:8] if source.last_commit_hash else "none",
                latest_commit[:8],
            )
        else:
            # Commit changed but file content is identical
            result.has_update = False
            logger.debug("Source %s: commit changed but file unchanged", source.id)

        result.checked = True
        return result

    def check_all(self, sources: List[RepoSource]) -> List[CheckResult]:
        """Check multiple sources sequentially.  Returns all results."""
        results = []
        for source in sources:
            if not source.enabled:
                continue
            if source.repo_url == "local://builtin":
                continue
            try:
                result = self.check_source(source)
                results.append(result)
            except Exception as exc:
                logger.error("Unexpected error checking %s: %s", source.id, exc)
                results.append(CheckResult(
                    source_id=source.id,
                    error=f"Unexpected error: {exc}",
                ))
        return results

    # ── GitHub API helpers ────────────────────────────────────────

    @staticmethod
    def _parse_github_url(url: str) -> Tuple[str, str]:
        """Extract (owner, repo) from a GitHub URL."""
        # https://github.com/owner/repo or https://github.com/owner/repo.git
        url = url.rstrip("/")
        if url.endswith(".git"):
            url = url[:-4]
        parts = url.replace("https://github.com/", "").split("/")
        if len(parts) < 2:
            raise ValueError(f"Cannot parse GitHub URL: {url}")
        return parts[0], parts[1]

    @staticmethod
    def _get_latest_commit(owner: str, repo: str, branch: str) -> str:
        """Get the SHA of the latest commit on the given branch."""
        endpoint = f"/repos/{owner}/{repo}/commits/{branch}"
        data = _github_api_get(endpoint)
        sha = data.get("sha", "")
        if not sha:
            raise ValueError("GitHub API returned no SHA for commit")
        return sha

    @staticmethod
    def _download_raw_file(owner: str, repo: str, branch: str, path: str) -> bytes:
        """Download a raw file from GitHub via the raw content URL."""
        url = f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/{path}"
        return _make_request(url, accept="application/octet-stream")
