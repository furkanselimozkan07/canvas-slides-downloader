"""Retrying flaky operations with exponential backoff (pure helpers, easy to test)."""

from __future__ import annotations

import logging
import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")

log = logging.getLogger("slides_downloader")


def backoff_delays(retries: int, base: float = 2.0, factor: float = 2.0, cap: float = 60.0) -> list[float]:
    """Delays (seconds) to wait before each retry: ``base, base*factor, ...`` capped at ``cap``."""
    if retries < 0:
        raise ValueError("retries must be >= 0")
    return [min(cap, base * factor**i) for i in range(retries)]


def retry_call(
    func: Callable[[], T],
    *,
    retries: int,
    exceptions: tuple[type[BaseException], ...],
    base: float = 2.0,
    sleep: Callable[[float], None] = time.sleep,
    what: str = "operation",
) -> T:
    """Call ``func``; on one of ``exceptions`` wait with increasing delay and try again.

    The last exception is re-raised once all ``retries`` extra attempts are used up.
    """
    delays = backoff_delays(retries, base)
    attempt = 0
    while True:
        try:
            return func()
        except exceptions as exc:
            if attempt >= len(delays):
                raise
            delay = delays[attempt]
            attempt += 1
            log.warning(
                "%s failed (%s); retry %d/%d in %.0fs", what, exc, attempt, len(delays), delay
            )
            sleep(delay)
