"""Tests for observability modules."""

from __future__ import annotations

import logging
import time

import pytest

from gm_compute360.observability import ErrorReporter, MetricsCollector, get_logger, get_secret, with_retry


class TestGetLogger:
    def test_returns_logger_with_handler(self) -> None:
        log = get_logger("test.module")
        assert isinstance(log, logging.Logger)
        assert len(log.handlers) >= 1

    def test_idempotent(self) -> None:
        log1 = get_logger("test.idem")
        log2 = get_logger("test.idem")
        assert log1 is log2
        assert len(log1.handlers) == 1


class TestMetricsCollector:
    def test_increment(self) -> None:
        m = MetricsCollector(prefix="test")
        m.increment("rows", 10)
        m.increment("rows", 5)
        assert m._counters["test.rows"] == 15

    def test_gauge(self) -> None:
        m = MetricsCollector(prefix="test")
        m.gauge("memory", 512.0)
        assert m._gauges["test.memory"] == 512.0

    def test_timer(self) -> None:
        m = MetricsCollector(prefix="test")
        with m.timer("op"):
            time.sleep(0.01)
        assert "test.op" in m._timers
        assert m._timers["test.op"] >= 10  # at least 10ms

    def test_reset(self) -> None:
        m = MetricsCollector(prefix="test")
        m.increment("x")
        m.reset()
        assert len(m._counters) == 0

    def test_flush_logs_metrics(self, caplog: pytest.LogCaptureFixture) -> None:
        m = MetricsCollector(prefix="test")
        m.increment("rows", 5)
        m.gauge("memory", 256.0)
        with caplog.at_level(logging.INFO):
            m.flush()
        assert any("Metrics flush" in r.getMessage() for r in caplog.records)

    def test_from_env_defaults_to_log_backend(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("STATSD_HOST", raising=False)
        m = MetricsCollector.from_env(prefix="test")
        from gm_compute360.observability.metrics import LogBackend

        assert isinstance(m.backend, LogBackend)

    def test_from_env_statsd_backend(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("STATSD_HOST", "localhost")
        monkeypatch.setenv("STATSD_PORT", "9125")
        m = MetricsCollector.from_env(prefix="test")
        from gm_compute360.observability.metrics import StatsdBackend

        assert isinstance(m.backend, StatsdBackend)
        m.close()

    def test_close_flushes_and_releases(self, caplog: pytest.LogCaptureFixture) -> None:
        m = MetricsCollector(prefix="test")
        m.increment("x", 1)
        with caplog.at_level(logging.INFO):
            m.close()
        assert any("Metrics flush" in r.getMessage() for r in caplog.records)


class TestErrorReporter:
    def test_capture_logs_error(self, caplog: pytest.LogCaptureFixture) -> None:
        reporter = ErrorReporter()
        reporter.capture(ValueError("test error"), context={"job": "test"})
        assert any("test error" in r.getMessage() for r in caplog.records)

    def test_from_env_no_dsn(self) -> None:
        reporter = ErrorReporter.from_env()
        assert reporter._sentry_enabled is False

    def test_capture_message(self, caplog: pytest.LogCaptureFixture) -> None:
        reporter = ErrorReporter()
        with caplog.at_level(logging.WARNING):
            reporter.capture_message("test warning", context={"job": "test"})
        assert any("test warning" in r.getMessage() for r in caplog.records)


class TestGetSecret:
    def test_reads_from_env(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("MY_SECRET", "secret_value")
        assert get_secret("MY_SECRET") == "secret_value"

    def test_returns_default(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("MISSING_SECRET", raising=False)
        monkeypatch.delenv("SECRETS_MANAGER_PREFIX", raising=False)
        assert get_secret("MISSING_SECRET", default="fallback") == "fallback"

    def test_raises_when_missing(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("NO_SUCH_SECRET", raising=False)
        monkeypatch.delenv("SECRETS_MANAGER_PREFIX", raising=False)
        with __import__("pytest").raises(KeyError, match="NO_SUCH_SECRET"):
            get_secret("NO_SUCH_SECRET")


class TestWithRetry:
    def test_succeeds_first_try(self) -> None:
        call_count = 0

        @with_retry(max_attempts=3)
        def succeed() -> str:
            nonlocal call_count
            call_count += 1
            return "ok"

        assert succeed() == "ok"
        assert call_count == 1

    def test_retries_on_failure(self) -> None:
        call_count = 0

        @with_retry(max_attempts=3, initial_delay=0.01)
        def fail_twice() -> str:
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise ConnectionError("transient")
            return "recovered"

        assert fail_twice() == "recovered"
        assert call_count == 3

    def test_logs_success_on_retry(self, caplog: pytest.LogCaptureFixture) -> None:
        call_count = 0

        @with_retry(max_attempts=3, initial_delay=0.01)
        def fail_once() -> str:
            nonlocal call_count
            call_count += 1
            if call_count < 2:
                raise ConnectionError("transient")
            return "ok"

        with caplog.at_level(logging.INFO):
            assert fail_once() == "ok"
        assert any("Succeeded on attempt" in r.getMessage() for r in caplog.records)

    def test_raises_after_max_attempts(self) -> None:
        @with_retry(max_attempts=2, initial_delay=0.01)
        def always_fail() -> None:
            raise RuntimeError("permanent")

        with pytest.raises(RuntimeError, match="permanent"):
            always_fail()
