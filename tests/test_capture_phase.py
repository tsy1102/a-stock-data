from datetime import datetime

import pytest

from scripts.capture_phase import classify_capture_market_phase


@pytest.mark.parametrize(
    ("clock", "expected"),
    [
        ((9, 14), "pre_open"),
        ((9, 20), "call_auction"),
        ((9, 27), "pre_open"),
        ((9, 30), "morning_session"),
        ((11, 30), "lunch_break"),
        ((13, 0), "afternoon_session"),
        ((15, 0), "closed"),
    ],
)
def test_classifies_capture_clock_independently_of_data_date(clock, expected):
    current = datetime(2026, 10, 9, *clock)

    assert classify_capture_market_phase(current, session_checker=lambda _date: True) == expected


def test_non_trading_day_is_never_classified_as_closed():
    current = datetime(2026, 10, 10, 16, 0)

    assert (
        classify_capture_market_phase(current, session_checker=lambda _date: False)
        == "non_trading_day"
    )


def test_calendar_failure_fails_closed():
    def raise_calendar_error(_date):
        raise RuntimeError("calendar unavailable")

    current = datetime(2026, 10, 9, 16, 0)

    assert classify_capture_market_phase(current, session_checker=raise_calendar_error) == "unknown"
