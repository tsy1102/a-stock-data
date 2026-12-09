"""Classify the actual wall-clock phase of an A-share capture request."""

from __future__ import annotations

from datetime import date, datetime, time as dt_time, timedelta, timezone
from typing import Callable, Optional

_CHINA_TIMEZONE = timezone(timedelta(hours=8))


def classify_capture_market_phase(
    now: Optional[datetime] = None,
    session_checker: Optional[Callable[[date], bool]] = None,
) -> str:
    """Return the Beijing-time session containing ``now``, without live requests.

    Naive timestamps are interpreted as Beijing wall-clock times. The default
    calendar is the checked-in exchange table: this gate must not refresh ZHB
    before deciding whether the capture is allowed.
    """
    current = now or datetime.now(_CHINA_TIMEZONE)
    if current.tzinfo is not None:
        current = current.astimezone(_CHINA_TIMEZONE)
    if session_checker is None:
        from stock_common.stock_calendar import is_trading_day

        session_checker = is_trading_day
    try:
        if not session_checker(current.date()):
            return "non_trading_day"
    except Exception:
        return "unknown"

    clock = current.time()
    if clock < dt_time(9, 15):
        return "pre_open"
    if clock < dt_time(9, 25):
        return "call_auction"
    if clock < dt_time(9, 30):
        return "pre_open"
    if clock < dt_time(11, 30):
        return "morning_session"
    if clock < dt_time(13, 0):
        return "lunch_break"
    if clock < dt_time(15, 0):
        return "afternoon_session"
    return "closed"
