"""Tests for pipeline configuration."""

from __future__ import annotations

import os
from datetime import date
from pathlib import Path

import pytest

from gm_compute360.config import ConfigError, PipelineConfig, _load_env_file, _parse_date


class TestParseDate:
    def test_valid_date(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("TEST_DATE", "2026-03-01")
        assert _parse_date("TEST_DATE") == date(2026, 3, 1)

    def test_missing_var_raises(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("MISSING_DATE", raising=False)
        with pytest.raises(ConfigError, match="MISSING_DATE"):
            _parse_date("MISSING_DATE")

    def test_invalid_format_raises(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("BAD_DATE", "not-a-date")
        with pytest.raises(ConfigError, match="not a valid"):
            _parse_date("BAD_DATE")


class TestPipelineConfig:
    def test_from_env_success(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("PIPELINE_START_DATE", "2026-03-01")
        monkeypatch.setenv("PIPELINE_END_DATE", "2026-03-10")
        monkeypatch.setenv("APP_ENV", "test")
        monkeypatch.setenv("LOG_LEVEL", "DEBUG")
        monkeypatch.setenv("OUTPUT_PATH", "/tmp/output")
        monkeypatch.setenv("DRY_RUN", "true")

        config = PipelineConfig.from_env()

        assert config.start_date == date(2026, 3, 1)
        assert config.end_date == date(2026, 3, 10)
        assert config.app_env == "test"
        assert config.log_level == "DEBUG"
        assert config.output_path == "/tmp/output"
        assert config.dry_run is True

    def test_end_before_start_raises(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("PIPELINE_START_DATE", "2026-03-10")
        monkeypatch.setenv("PIPELINE_END_DATE", "2026-03-01")

        with pytest.raises(ConfigError, match="must be >="):
            PipelineConfig.from_env()

    def test_defaults(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("PIPELINE_START_DATE", "2026-03-01")
        monkeypatch.setenv("PIPELINE_END_DATE", "2026-03-01")
        monkeypatch.setenv("APP_ENV", "no_env_file")
        monkeypatch.delenv("LOG_LEVEL", raising=False)
        monkeypatch.delenv("OUTPUT_PATH", raising=False)
        monkeypatch.delenv("DRY_RUN", raising=False)

        config = PipelineConfig.from_env()

        assert config.app_env == "no_env_file"
        assert config.log_level == "INFO"
        assert config.output_path == "output/"
        assert config.dry_run is False

    def test_env_file_defaults_applied(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Env-specific config file provides defaults when env vars are unset."""
        monkeypatch.setenv("PIPELINE_START_DATE", "2026-03-01")
        monkeypatch.setenv("PIPELINE_END_DATE", "2026-03-01")
        monkeypatch.setenv("APP_ENV", "development")
        monkeypatch.delenv("LOG_LEVEL", raising=False)
        monkeypatch.delenv("DRY_RUN", raising=False)

        config = PipelineConfig.from_env()

        assert config.log_level == "DEBUG"
        assert config.dry_run is True

    def test_frozen(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("PIPELINE_START_DATE", "2026-03-01")
        monkeypatch.setenv("PIPELINE_END_DATE", "2026-03-01")

        config = PipelineConfig.from_env()

        with pytest.raises(AttributeError):
            config.app_env = "prod"  # type: ignore[misc]


class TestLoadEnvFile:
    def test_loads_defaults_from_env_file(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        env_file = tmp_path / "testing.env"
        env_file.write_text("MY_TEST_VAR=from_file\nANOTHER_VAR=also_from_file\n")
        monkeypatch.delenv("MY_TEST_VAR", raising=False)
        monkeypatch.delenv("ANOTHER_VAR", raising=False)
        monkeypatch.chdir(tmp_path)
        (tmp_path / "config").mkdir()
        (tmp_path / "config" / "testing.env").write_text("MY_TEST_VAR=from_file\nANOTHER_VAR=also_from_file\n")

        _load_env_file("testing")
        assert os.environ.get("MY_TEST_VAR") == "from_file"

        monkeypatch.delenv("MY_TEST_VAR", raising=False)
        monkeypatch.delenv("ANOTHER_VAR", raising=False)

    def test_env_vars_override_file(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        monkeypatch.setenv("MY_OVERRIDE_VAR", "from_env")
        monkeypatch.chdir(tmp_path)
        (tmp_path / "config").mkdir()
        (tmp_path / "config" / "testing.env").write_text("MY_OVERRIDE_VAR=from_file\n")

        _load_env_file("testing")
        assert os.environ["MY_OVERRIDE_VAR"] == "from_env"

    def test_missing_env_file_is_noop(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        monkeypatch.chdir(tmp_path)
        _load_env_file("nonexistent")
