"""Classify the actual wall-clock phase of an A-share capture request."""

from __future__ import annotations

from datetime import date, datetime, time as dt_time, timedelta, timezone
from contextvars import ContextVar
from typing import Callable, Optional

_CHINA_TIMEZONE = timezone(timedelta(hours=8))
capture_request_window: ContextVar[tuple[str, bool, bool, Callable[[], datetime]] | None] = (
    ContextVar("capture_request_window", default=None)
)


def current_capture_request_defer_reason() -> str | None:
    window = capture_request_window.get()
    if window is None:
        return None
    target, dated_history, event, clock = window
    return daily_capture_eligibility(
        clock(),
        target,
        latest_completed_session,
        dated_history=dated_history,
        event=event,
    )


def eligible_capture_items(items):
    """Stop a long stock batch when its capture window closes."""
    for item in items:
        if current_capture_request_defer_reason():
            break
        yield item


def latest_completed_session(now: datetime, session_checker=None) -> date:
    """Resolve the last completed A-share session without a network refresh."""
    current = now.astimezone(_CHINA_TIMEZONE) if now.tzinfo is not None else now
    if session_checker is None:
        from stock_common.stock_calendar import is_trading_day

        session_checker = is_trading_day
    candidate = current.date()
    if not (session_checker(candidate) and current.time() >= dt_time(15)):
        candidate -= timedelta(days=1)
    for _ in range(370):
        if session_checker(candidate):
            return candidate
        candidate -= timedelta(days=1)
    raise RuntimeError("calendar has no completed session")


def is_market_capture_blocked(now: datetime, session_checker=None) -> bool:
    """Block live daily repairs from auction start through the close, including gaps."""
    current = now.astimezone(_CHINA_TIMEZONE) if now.tzinfo is not None else now
    if session_checker is None:
        from stock_common.stock_calendar import is_trading_day

        session_checker = is_trading_day
    try:
        return bool(
            session_checker(current.date()) and dt_time(9, 15) <= current.time() < dt_time(15)
        )
    except Exception:
        return True


def daily_capture_eligibility(
    now: datetime,
    target: str,
    latest_completed: Callable[[datetime], date],
    *,
    dated_history: bool = False,
    event: bool = False,
    session_checker=None,
) -> str | None:
    """Return a reason to defer a daily request, or None when it is eligible."""
    if event:
        return None
    if is_market_capture_blocked(now, session_checker):
        return "deferred_intraday_supplement"
    try:
        target_day = datetime.strptime(target, "%Y%m%d").date()
        latest = latest_completed(now)
    except (ValueError, RuntimeError, OverflowError, NotImplementedError):
        return "calendar_unavailable"
    if target_day > latest:
        return "target_not_completed"
    if target_day != latest and not dated_history:
        return "live_source_cannot_recover_historical_date"
    return None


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
        return "auction_gap"
    if clock < dt_time(11, 30):
        return "morning_session"
    if clock < dt_time(13, 0):
        return "lunch_break"
    if clock < dt_time(15, 0):
        return "afternoon_session"
    return "closed"
