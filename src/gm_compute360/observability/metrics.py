"""Lightweight metrics collector for pipeline instrumentation.

Collects counters, gauges, and timers. Exports as structured log entries
or to StatsD/Datadog when configured.

Usage:
    from gm_compute360.observability import MetricsCollector

    metrics = MetricsCollector(prefix="gm_compute360")
    metrics.increment("rows_processed", 1000)
    metrics.gauge("memory_mb", 512)

    with metrics.timer("transform_duration"):
        run_transform()

    metrics.flush()  # emit all metrics as log entries
"""

import time
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any

from gm_compute360.observability.logging import get_logger

logger = get_logger(__name__)


@dataclass
class MetricsCollector:
    """Collects and emits pipeline metrics."""

    prefix: str = "gm_compute360"
    _counters: dict[str, int] = field(default_factory=dict)
    _gauges: dict[str, float] = field(default_factory=dict)
    _timers: dict[str, float] = field(default_factory=dict)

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
        """Emit all collected metrics as structured log entries."""
        all_metrics: dict[str, Any] = {}
        all_metrics.update({k: {"type": "counter", "value": v} for k, v in self._counters.items()})
        all_metrics.update({k: {"type": "gauge", "value": v} for k, v in self._gauges.items()})
        all_metrics.update({k: {"type": "timer_ms", "value": round(v, 2)} for k, v in self._timers.items()})
        if all_metrics:
            logger.info("Metrics flush", extra={"metrics": all_metrics})

    def reset(self) -> None:
        self._counters.clear()
        self._gauges.clear()
        self._timers.clear()
