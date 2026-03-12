"""Lightweight metrics collector for pipeline instrumentation.

Collects counters, gauges, and timers. Exports to StatsD/Datadog when
STATSD_HOST is set, otherwise falls back to structured log entries.

Usage:
    from gm_compute360.observability import MetricsCollector

    metrics = MetricsCollector.from_env(prefix="gm_compute360")
    metrics.increment("rows_processed", 1000)
    metrics.gauge("memory_mb", 512)

    with metrics.timer("transform_duration"):
        run_transform()

    metrics.flush()
"""

from __future__ import annotations

import os
import time
from abc import ABC, abstractmethod
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any

from gm_compute360.observability.logging import get_logger

logger = get_logger(__name__)


class MetricsBackend(ABC):
    """Interface for metrics export backends."""

    @abstractmethod
    def emit_counter(self, key: str, value: int) -> None: ...

    @abstractmethod
    def emit_gauge(self, key: str, value: float) -> None: ...

    @abstractmethod
    def emit_timer(self, key: str, value_ms: float) -> None: ...

    def close(self) -> None:
        pass


class LogBackend(MetricsBackend):
    """Emits metrics as structured log entries (default)."""

    def __init__(self) -> None:
        self._buffer: dict[str, Any] = {}

    def emit_counter(self, key: str, value: int) -> None:
        self._buffer[key] = {"type": "counter", "value": value}

    def emit_gauge(self, key: str, value: float) -> None:
        self._buffer[key] = {"type": "gauge", "value": value}

    def emit_timer(self, key: str, value_ms: float) -> None:
        self._buffer[key] = {"type": "timer_ms", "value": round(value_ms, 2)}

    def flush(self) -> None:
        if self._buffer:
            logger.info("Metrics flush", extra={"metrics": self._buffer})
            self._buffer.clear()


class StatsdBackend(MetricsBackend):
    """Emits metrics to a StatsD/Datadog agent via the datadog library."""

    def __init__(self, host: str, port: int, prefix: str) -> None:
        from datadog import DogStatsd  # type: ignore[import-untyped]

        self._client = DogStatsd(host=host, port=port, namespace=prefix)

    def emit_counter(self, key: str, value: int) -> None:
        self._client.increment(key, value)

    def emit_gauge(self, key: str, value: float) -> None:
        self._client.gauge(key, value)

    def emit_timer(self, key: str, value_ms: float) -> None:
        self._client.timing(key, value_ms)

    def close(self) -> None:
        self._client.close()


@dataclass
class MetricsCollector:
    """Collects and emits pipeline metrics via a pluggable backend."""

    prefix: str = "gm_compute360"
    backend: MetricsBackend = field(default_factory=LogBackend)
    _counters: dict[str, int] = field(default_factory=dict)
    _gauges: dict[str, float] = field(default_factory=dict)
    _timers: dict[str, float] = field(default_factory=dict)

    @classmethod
    def from_env(cls, prefix: str = "gm_compute360") -> MetricsCollector:
        """Create a MetricsCollector with the backend selected by env vars.

        Set STATSD_HOST (and optionally STATSD_PORT, default 8125) to enable
        the DogStatsD/StatsD backend.  Otherwise uses structured logging.
        """
        statsd_host = os.environ.get("STATSD_HOST")
        if statsd_host:
            port = int(os.environ.get("STATSD_PORT", "8125"))
            backend: MetricsBackend = StatsdBackend(host=statsd_host, port=port, prefix=prefix)
            logger.info("Metrics backend: statsd", extra={"host": statsd_host, "port": port})
        else:
            backend = LogBackend()
        return cls(prefix=prefix, backend=backend)

    def increment(self, name: str, value: int = 1) -> None:
        key = f"{self.prefix}.{name}"
        self._counters[key] = self._counters.get(key, 0) + value

    def gauge(self, name: str, value: float) -> None:
        self._gauges[f"{self.prefix}.{name}"] = value

    @contextmanager
    def timer(self, name: str) -> Generator[None, None, None]:
        start = time.monotonic()
        try:
            yield
        finally:
            elapsed = (time.monotonic() - start) * 1000
            self._timers[f"{self.prefix}.{name}"] = elapsed

    def flush(self) -> None:
        """Export all collected metrics through the configured backend."""
        for k, v in self._counters.items():
            self.backend.emit_counter(k, v)
        for k, v in self._gauges.items():
            self.backend.emit_gauge(k, v)
        for k, v in self._timers.items():
            self.backend.emit_timer(k, round(v, 2))
        if isinstance(self.backend, LogBackend):
            self.backend.flush()

    def reset(self) -> None:
        self._counters.clear()
        self._gauges.clear()
        self._timers.clear()

    def close(self) -> None:
        """Flush remaining metrics and release backend resources."""
        self.flush()
        self.backend.close()
