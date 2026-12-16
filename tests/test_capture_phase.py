from datetime import datetime

import pytest

from scripts.capture_phase import (
    classify_capture_market_phase,
    daily_capture_eligibility,
    is_market_capture_blocked,
    latest_completed_session,
)


@pytest.mark.parametrize(
    ("clock", "expected"),
    [
        ((9, 14), "pre_open"),
        ((9, 20), "call_auction"),
        ((9, 27), "auction_gap"),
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
    assert is_market_capture_blocked(current, session_checker=raise_calendar_error)


@pytest.mark.parametrize(
    "clock,blocked",
    [((9, 14), False), ((9, 15), True), ((9, 27), True), ((12, 0), True), ((15, 0), False)],
)
def test_live_repair_gate_includes_auction_and_opening_gap(clock, blocked):
    assert is_market_capture_blocked(datetime(2026, 10, 9, *clock), lambda _day: True) is blocked


@pytest.mark.parametrize("clock", [(9, 15), (9, 27), (10, 0), (12, 0), (14, 59)])
def test_daily_capture_blocks_first_and_historical_requests_during_session(clock):
    now = datetime(2026, 10, 9, *clock)
    for historical in (False, True):
        assert (
            daily_capture_eligibility(
                now,
                "20261008",
                latest_completed_session,
                dated_history=historical,
                session_checker=lambda _: True,
            )
            == "deferred_intraday_supplement"
        )


def test_daily_capture_checks_latest_completed_and_history_contract():
    from datetime import date

    checker = lambda day: day.weekday() < 5
    latest = lambda now: latest_completed_session(now, checker)
    saturday = datetime(2026, 10, 10, 10)
    assert latest(saturday) == date(2026, 10, 9)
    assert daily_capture_eligibility(saturday, "20261009", latest, session_checker=checker) is None
    assert daily_capture_eligibility(saturday, "20261008", latest, session_checker=checker) == (
        "live_source_cannot_recover_historical_date"
    )
    assert (
        daily_capture_eligibility(
            saturday, "20261008", latest, dated_history=True, session_checker=checker
        )
        is None
    )
    assert daily_capture_eligibility(saturday, "20261012", latest, session_checker=checker) == (
        "target_not_completed"
    )
    assert (
        daily_capture_eligibility(saturday, "20261008", latest, event=True, session_checker=checker)
        is None
    )


def test_capture_window_stops_long_batch_and_restores_context(monkeypatch):
    from scripts.capture_phase import (
        capture_request_window,
        current_capture_request_defer_reason,
        eligible_capture_items,
    )

    times = iter([datetime(2026, 12, 16, 9, 14), datetime(2026, 12, 16, 9, 15)])
    token = capture_request_window.set(("20261215", False, False, lambda: next(times)))
    try:
        assert list(eligible_capture_items([1, 2, 3])) == [1]
    finally:
        capture_request_window.reset(token)
    assert current_capture_request_defer_reason() is None


def test_http_capture_window_blocks_before_dns_or_request(monkeypatch):
    from stock_common import sc_network
    from scripts.capture_phase import capture_request_window

    calls = []
    monkeypatch.setattr(sc_network, "_resolve_host_with_timeout", lambda *args: calls.append("dns"))
    monkeypatch.setattr(
        sc_network._HTTP_SESSION, "get", lambda *args, **kwargs: calls.append("http")
    )
    token = capture_request_window.set(
        ("20261215", False, False, lambda: datetime(2026, 12, 16, 10, 0))
    )
    failure = {}
    try:
        result = sc_network._do_request(
            "https://example.com", None, None, 1, 1, None, "GET", True, failure
        )
    finally:
        capture_request_window.reset(token)
    assert result is None
    assert failure["kind"] == "capture_window_deferred"
    assert calls == []
