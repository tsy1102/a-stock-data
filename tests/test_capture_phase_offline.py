"""The phase gate uses the Beijing clock and must not refresh market data."""

from datetime import date, datetime, timezone
from unittest.mock import Mock

import pytest

from scripts import collision_dates
from scripts.capture_phase import classify_capture_market_phase
from stock_common import stock_calendar


def test_phase_normalizes_aware_clock_before_checking_session_date() -> None:
    checker = Mock(return_value=True)

    assert (
        classify_capture_market_phase(datetime(2026, 12, 8, 23, tzinfo=timezone.utc), checker)
        == "pre_open"
    )
    checker.assert_called_once_with(date(2026, 12, 9))
    assert (
        classify_capture_market_phase(datetime(2026, 12, 9, 7, tzinfo=timezone.utc), checker)
        == "closed"
    )


def test_phase_gate_does_not_call_network_capable_calendar(monkeypatch) -> None:
    supplemented = Mock(side_effect=AssertionError("ZHB may perform live I/O"))
    monkeypatch.setattr(stock_calendar, "is_workday_with_zhb_supplement", supplemented)

    assert classify_capture_market_phase(datetime(2026, 12, 9, 9, 15)) == "call_auction"
    assert classify_capture_market_phase(datetime(2026, 12, 12, 15)) == "non_trading_day"
    supplemented.assert_not_called()


def test_collision_calendar_is_offline_and_unsupported_year_fails_closed(monkeypatch) -> None:
    supplemented = Mock(side_effect=AssertionError("ZHB may perform live I/O"))
    monkeypatch.setattr(stock_calendar, "is_workday_with_zhb_supplement", supplemented)

    assert collision_dates.is_trading_session(date(2026, 12, 9))
    assert not collision_dates.is_trading_session(date(2026, 12, 12))
    with pytest.raises(collision_dates.CalendarResolutionError):
        collision_dates.is_trading_session(date(2100, 1, 4))
    supplemented.assert_not_called()
