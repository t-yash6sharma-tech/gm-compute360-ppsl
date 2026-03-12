"""CLI entry point for the GM Compute360 pipeline.

Usage:
    python -m gm_compute360
    python -m gm_compute360 --dry-run
"""

from __future__ import annotations

import argparse
import os
import signal
import sys
from types import FrameType

from gm_compute360.config import ConfigError, PipelineConfig
from gm_compute360.observability import ErrorReporter, MetricsCollector, get_logger
from gm_compute360.pipeline import Pipeline

logger = get_logger(__name__)

_metrics: MetricsCollector | None = None


def _shutdown_handler(signum: int, _frame: FrameType | None) -> None:
    """Flush metrics and exit cleanly on SIGTERM/SIGINT."""
    sig_name = signal.Signals(signum).name
    logger.info("Received %s — shutting down gracefully", sig_name)
    if _metrics is not None:
        _metrics.close()
    sys.exit(128 + signum)


def main(argv: list[str] | None = None) -> int:
    """Parse CLI args, build config, and run the pipeline."""
    global _metrics  # noqa: PLW0603

    signal.signal(signal.SIGTERM, _shutdown_handler)
    signal.signal(signal.SIGINT, _shutdown_handler)

    parser = argparse.ArgumentParser(description="GM Compute360 pipeline")
    parser.add_argument("--dry-run", action="store_true", help="Run without writing output")
    args = parser.parse_args(argv)

    if args.dry_run:
        os.environ.setdefault("DRY_RUN", "true")

    reporter = ErrorReporter.from_env()

    try:
        config = PipelineConfig.from_env()
    except ConfigError as exc:
        logger.error("Configuration error: %s", exc)
        return 1

    try:
        pipeline = Pipeline(config)
        _metrics = pipeline.metrics
        pipeline.run()
    except Exception as exc:
        reporter.capture(exc, context={"pipeline": "gm_compute360"})
        return 1
    finally:
        if _metrics is not None:
            _metrics.close()

    return 0


if __name__ == "__main__":
    sys.exit(main())
