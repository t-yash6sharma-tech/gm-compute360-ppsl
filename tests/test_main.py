"""Tests for the CLI entry point."""

from __future__ import annotations

import signal

import pytest

from gm_compute360.__main__ import _shutdown_handler, main


class TestMain:
    def test_missing_config_returns_1(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("PIPELINE_START_DATE", raising=False)
        monkeypatch.delenv("PIPELINE_END_DATE", raising=False)
        assert main([]) == 1

    def test_dry_run_success(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("PIPELINE_START_DATE", "2026-03-01")
        monkeypatch.setenv("PIPELINE_END_DATE", "2026-03-01")
        assert main(["--dry-run"]) == 0

    def test_dry_run_flag_sets_env(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("PIPELINE_START_DATE", "2026-03-01")
        monkeypatch.setenv("PIPELINE_END_DATE", "2026-03-01")
        monkeypatch.delenv("DRY_RUN", raising=False)
        main(["--dry-run"])
        import os

        assert os.environ.get("DRY_RUN") == "true"

    def test_signal_handlers_registered(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("PIPELINE_START_DATE", "2026-03-01")
        monkeypatch.setenv("PIPELINE_END_DATE", "2026-03-01")
        main(["--dry-run"])
        assert signal.getsignal(signal.SIGTERM) is _shutdown_handler
        assert signal.getsignal(signal.SIGINT) is _shutdown_handler

    def test_shutdown_handler_exits(self) -> None:
        with pytest.raises(SystemExit) as exc_info:
            _shutdown_handler(signal.SIGTERM, None)
        assert exc_info.value.code == 128 + signal.SIGTERM
