"""
DataRefreshManager — Centralized polling controller.

Coordinates refresh intervals so different metric categories are polled
at the optimal rate:

    * **fast** (1 s)  — CPU usage, RAM usage, network throughput
    * **medium** (5 s) — GPU, storage, battery, per-core CPU
    * **slow** (60 s)  — system info, chipset, WMI-heavy queries

Subscribers register callbacks that are invoked with fresh data dicts.
The manager runs its own daemon thread; callers never need to sleep.
"""

import logging
import threading
import time
from typing import Any, Callable, Dict, List, Optional

logger = logging.getLogger("aether")

# Tier names => default interval in seconds
DEFAULT_INTERVALS = {
    "fast": 1.0,
    "medium": 5.0,
    "slow": 60.0,
}


class DataRefreshManager:
    """
    Central scheduler that owns the polling loop.

    Usage::

        drm = DataRefreshManager.get_instance()
        drm.register("fast", my_callback)      # called every 1 s
        drm.register("medium", my_other_cb)     # called every 5 s
        drm.start()
    """

    _instance: Optional["DataRefreshManager"] = None
    _lock = threading.Lock()

    @classmethod
    def get_instance(cls) -> "DataRefreshManager":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    def __init__(
        self,
        intervals: Optional[Dict[str, float]] = None,
    ) -> None:
        self._intervals: Dict[str, float] = dict(DEFAULT_INTERVALS)
        if intervals:
            self._intervals.update(intervals)

        # tier -> list of callbacks
        self._subscribers: Dict[str, List[Callable[[Dict[str, Any]], None]]] = {
            tier: [] for tier in self._intervals
        }
        self._data_providers: Dict[str, List[Callable[[], Dict[str, Any]]]] = {
            tier: [] for tier in self._intervals
        }

        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()

        # Latest snapshot per tier
        self._latest: Dict[str, Dict[str, Any]] = {}

    # ── configuration ──────────────────────────────────────────
    def set_interval(self, tier: str, seconds: float) -> None:
        """Change the polling interval for *tier* at runtime."""
        if tier not in self._intervals:
            raise ValueError(f"Unknown tier: {tier}")
        self._intervals[tier] = max(0.25, seconds)

    def register_provider(
        self,
        tier: str,
        provider: Callable[[], Dict[str, Any]],
    ) -> None:
        """Add a data-provider function that returns a dict of metrics."""
        if tier not in self._data_providers:
            self._data_providers[tier] = []
        self._data_providers[tier].append(provider)

    def register(
        self,
        tier: str,
        callback: Callable[[Dict[str, Any]], None],
    ) -> None:
        """Subscribe *callback* to receive merged data every *tier* tick."""
        if tier not in self._subscribers:
            self._subscribers[tier] = []
        self._subscribers[tier].append(callback)

    def unregister(
        self,
        tier: str,
        callback: Callable[[Dict[str, Any]], None],
    ) -> None:
        """Remove a previously registered callback."""
        try:
            self._subscribers[tier].remove(callback)
        except (KeyError, ValueError):
            pass

    # ── lifecycle ──────────────────────────────────────────────
    def start(self) -> None:
        if self._running:
            return
        self._running = True
        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._polling_loop, daemon=True, name="DataRefreshMgr"
        )
        self._thread.start()

    def stop(self) -> None:
        self._running = False
        self._stop_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=5)
        self._thread = None

    @property
    def is_running(self) -> bool:
        return self._running

    def get_latest(self, tier: str) -> Dict[str, Any]:
        """Return the most recent snapshot for *tier* (may be empty)."""
        return dict(self._latest.get(tier, {}))

    # ── internal loop ──────────────────────────────────────────
    def _polling_loop(self) -> None:
        # Track last-run timestamps per tier
        last_run: Dict[str, float] = {tier: 0.0 for tier in self._intervals}

        while not self._stop_event.is_set():
            now = time.monotonic()
            for tier, interval in self._intervals.items():
                if now - last_run[tier] >= interval:
                    last_run[tier] = now
                    self._tick(tier)
            # Sleep a short tick to avoid busy-wait
            self._stop_event.wait(0.1)

    def _tick(self, tier: str) -> None:
        """Run all providers for *tier*, merge results, notify subscribers."""
        merged: Dict[str, Any] = {}
        for provider in self._data_providers.get(tier, []):
            try:
                result = provider()
                if isinstance(result, dict):
                    merged.update(result)
            except Exception as exc:
                logger.debug("DataRefreshManager provider error (%s): %s", tier, exc)

        self._latest[tier] = merged

        for callback in list(self._subscribers.get(tier, [])):
            try:
                callback(merged)
            except Exception as exc:
                logger.debug("DataRefreshManager callback error (%s): %s", tier, exc)
