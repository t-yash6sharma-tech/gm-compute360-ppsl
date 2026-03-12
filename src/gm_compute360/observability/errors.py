"""Centralised error reporting with optional Sentry integration.

Usage:
    from gm_compute360.observability import ErrorReporter

    reporter = ErrorReporter.from_env()
    reporter.capture(exception, context={"job": "compute", "date": "2026-03-12"})
"""

import os
from typing import Any

from gm_compute360.observability.logging import get_logger

logger = get_logger(__name__)


class ErrorReporter:
    """Captures and reports errors via structured logging and optionally Sentry."""

    def __init__(self, sentry_dsn: str | None = None, environment: str = "unknown") -> None:
        self._sentry_enabled = False
        if sentry_dsn:
            try:
                import sentry_sdk

                sentry_sdk.init(dsn=sentry_dsn, environment=environment, traces_sample_rate=0.1)
                self._sentry_enabled = True
                logger.info("Sentry initialised", extra={"environment": environment})
            except ImportError:
                logger.warning("sentry-sdk not installed — errors will only be logged")

    @classmethod
    def from_env(cls) -> "ErrorReporter":
        return cls(
            sentry_dsn=os.environ.get("SENTRY_DSN"),
            environment=os.environ.get("APP_ENV", "unknown"),
        )

    def capture(self, error: BaseException, context: dict[str, Any] | None = None) -> None:
        ctx = context or {}
        logger.error(
            "Error captured: %s",
            str(error),
            exc_info=error,
            extra=ctx,
        )
        if self._sentry_enabled:
            import sentry_sdk

            with sentry_sdk.push_scope() as scope:
                for k, v in ctx.items():
                    scope.set_tag(k, str(v))
                sentry_sdk.capture_exception(error)

    def capture_message(self, message: str, level: str = "warning", context: dict[str, Any] | None = None) -> None:
        ctx = context or {}
        logger.warning("Message captured: %s", message, extra=ctx)
        if self._sentry_enabled:
            import sentry_sdk

            with sentry_sdk.push_scope() as scope:
                for k, v in ctx.items():
                    scope.set_tag(k, str(v))
                sentry_sdk.capture_message(message, level=level)
