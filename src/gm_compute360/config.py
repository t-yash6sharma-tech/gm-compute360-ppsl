"""Pipeline configuration loaded from environment variables.

All pipeline settings are loaded from environment variables at startup.
Missing required variables cause an immediate, clear failure.

Supports environment-specific config files (config/{APP_ENV}.env) which
are loaded first, then overridden by any explicitly set env vars.

Usage:
    from gm_compute360.config import PipelineConfig

    config = PipelineConfig.from_env()
    print(config.start_date, config.end_date)
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path


class ConfigError(Exception):
    """Raised when a required configuration variable is missing or invalid."""


def _load_env_file(env_name: str) -> None:
    """Load defaults from config/{env_name}.env without overwriting existing env vars."""
    for base in (Path("config"), Path(__file__).resolve().parent.parent.parent / "config"):
        env_file = base / f"{env_name}.env"
        if env_file.is_file():
            with open(env_file) as fh:
                for line in fh:
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    key, _, value = line.partition("=")
                    os.environ.setdefault(key.strip(), value.strip())
            return


@dataclass(frozen=True)
class PipelineConfig:
    """Immutable pipeline configuration loaded from environment."""

    app_env: str
    log_level: str
    start_date: date
    end_date: date
    output_path: str
    dry_run: bool
    pipeline_version: str

    @classmethod
    def from_env(cls) -> PipelineConfig:
        """Build config from environment variables; fails fast on missing values.

        Loads defaults from config/{APP_ENV}.env first, then any explicitly set
        env vars take precedence.
        """
        app_env = os.environ.get("APP_ENV", "development")
        _load_env_file(app_env)

        log_level = os.environ.get("LOG_LEVEL", "INFO")
        dry_run = os.environ.get("DRY_RUN", "false").lower() in ("true", "1", "yes")
        output_path = os.environ.get("OUTPUT_PATH", "output/")

        start_date = _parse_date("PIPELINE_START_DATE")
        end_date = _parse_date("PIPELINE_END_DATE")

        if end_date < start_date:
            raise ConfigError(
                f"PIPELINE_END_DATE ({end_date}) must be >= PIPELINE_START_DATE ({start_date})"
            )

        version = _read_version()

        return cls(
            app_env=app_env,
            log_level=log_level,
            start_date=start_date,
            end_date=end_date,
            output_path=output_path,
            dry_run=dry_run,
            pipeline_version=version,
        )


def _parse_date(var_name: str) -> date:
    """Parse a YYYY-MM-DD date from an environment variable."""
    raw = os.environ.get(var_name)
    if not raw:
        raise ConfigError(f"Required environment variable {var_name} is not set")
    try:
        return datetime.strptime(raw, "%Y-%m-%d").date()
    except ValueError as exc:
        raise ConfigError(f"{var_name}={raw!r} is not a valid YYYY-MM-DD date") from exc


def _read_version() -> str:
    """Read pipeline version from the VERSION file at repo root."""
    for path in ("VERSION", "../VERSION"):
        try:
            with open(path) as fh:
                return fh.read().strip()
        except FileNotFoundError:
            continue
    return "unknown"
