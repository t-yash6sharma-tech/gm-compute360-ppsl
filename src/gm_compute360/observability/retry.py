"""Exponential backoff retry for transient failures.

Usage:
    from gm_compute360.observability import with_retry

    result = with_retry(max_attempts=3, initial_delay=1.0)(fetch_data)(url)

    # Or as a decorator:
    @with_retry(max_attempts=3)
    def fetch_data(url: str) -> dict:
        ...
"""

import functools
import time
from collections.abc import Callable
from typing import Any, TypeVar

from gm_compute360.observability.logging import get_logger

logger = get_logger(__name__)

T = TypeVar("T")


def with_retry(
    max_attempts: int = 3,
    initial_delay: float = 1.0,
    backoff_multiplier: float = 2.0,
    retryable_exceptions: tuple[type[BaseException], ...] = (Exception,),
) -> Callable[..., Any]:
    """Decorator/wrapper for retrying functions with exponential backoff."""

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> T:
            delay = initial_delay
            last_error: BaseException | None = None

            for attempt in range(1, max_attempts + 1):
                try:
                    result = func(*args, **kwargs)
                    if attempt > 1:
                        logger.info("Succeeded on attempt %d/%d for %s", attempt, max_attempts, func.__name__)
                    return result
                except retryable_exceptions as exc:
                    last_error = exc
                    if attempt < max_attempts:
                        logger.warning(
                            "Attempt %d/%d for %s failed: %s. Retrying in %.1fs",
                            attempt,
                            max_attempts,
                            func.__name__,
                            exc,
                            delay,
                        )
                        time.sleep(delay)
                        delay *= backoff_multiplier
                    else:
                        logger.error("All %d attempts failed for %s", max_attempts, func.__name__)

            raise last_error  # type: ignore[misc]

        return wrapper

    return decorator
