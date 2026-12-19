"""Bounded recovery for sequential Eastmoney capture batches."""

from __future__ import annotations

import time
from typing import Any, Callable


class EastmoneyCaptureRecovery:
    """Allow one quiet period after a run of transport failures per batch.

    Explicit rejections and local admission failures remain terminal. The
    network layer owns endpoint cooldowns and cross-process pacing.
    """

    def __init__(
        self, is_blocked: Callable[[dict], bool], sleep: Callable[[float], Any] = time.sleep
    ):
        self.is_blocked = is_blocked
        self.sleep = sleep
        self.failures = 0
        self.recoveries = 0
        self.stopped: str | None = None

    def before_request(self) -> str | None:
        if self.stopped:
            return self.stopped
        if self.failures >= 3:
            if self.recoveries:
                self.stopped = "stopped after repeated transport failures following recovery"
            else:
                self.sleep(45.0)
                self.recoveries += 1
                self.failures = 0
        return self.stopped

    def observe(self, detail: dict, *, success: bool = False) -> None:
        if success:
            self.failures = 0
        elif (
            detail.get("status_code") == 567
            or detail.get("kind") == "http_567"
            or self.is_blocked(detail)
        ):
            self.stopped = (
                f"request blocked: {detail.get('kind') or detail.get('status_code') or 'unknown'}"
            )
        elif detail.get("kind") in {"connection_error", "timeout"} and detail.get("attempts") != 0:
            self.failures += 1
        else:
            self.failures = 0
