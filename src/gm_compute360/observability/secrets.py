"""Secrets management with AWS Secrets Manager fallback to env vars.

Loads secrets from AWS Secrets Manager when available, falling back
to environment variables for local development.

Usage:
    from gm_compute360.observability.secrets import get_secret

    db_password = get_secret("DB_PASSWORD")
    api_key = get_secret("DATADOG_API_KEY", default="")
"""

from __future__ import annotations

import json
import os
from functools import lru_cache
from typing import Any

from gm_compute360.observability.logging import get_logger

logger = get_logger(__name__)

_SECRETS_CACHE: dict[str, str] = {}


def get_secret(name: str, *, default: str | None = None) -> str:
    """Retrieve a secret by name.

    Resolution order:
    1. Explicit environment variable
    2. AWS Secrets Manager (if configured via SECRETS_MANAGER_PREFIX)
    3. Default value (if provided)
    4. Raises KeyError
    """
    env_value = os.environ.get(name)
    if env_value is not None:
        return env_value

    if name in _SECRETS_CACHE:
        return _SECRETS_CACHE[name]

    prefix = os.environ.get("SECRETS_MANAGER_PREFIX")
    if prefix:
        value = _fetch_from_aws(prefix, name)
        if value is not None:
            _SECRETS_CACHE[name] = value
            return value

    if default is not None:
        return default

    raise KeyError(f"Secret {name!r} not found in env vars or Secrets Manager")


@lru_cache(maxsize=32)
def _fetch_secret_bundle(secret_id: str) -> dict[str, Any]:
    """Fetch a secret bundle from AWS Secrets Manager (cached)."""
    try:
        import boto3

        client = boto3.client("secretsmanager", region_name=os.environ.get("AWS_REGION", "ap-south-1"))
        response = client.get_secret_value(SecretId=secret_id)
        return json.loads(response["SecretString"])  # type: ignore[no-any-return]
    except ImportError:
        logger.warning("boto3 not installed — skipping Secrets Manager lookup")
        return {}
    except Exception:
        logger.warning("Failed to fetch secret %s from Secrets Manager", secret_id, exc_info=True)
        return {}


def _fetch_from_aws(prefix: str, name: str) -> str | None:
    """Look up a single key from an AWS Secrets Manager bundle."""
    bundle = _fetch_secret_bundle(prefix)
    return bundle.get(name)
