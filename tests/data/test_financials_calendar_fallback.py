from datetime import date
import subprocess

import pytest

import chinese_calendar

from stock_common import stock_calendar
from stock_common import sc_network
from stock_common.sc_datasource import _financials, _quotes


def test_calendar_fallback_does_not_open_makeup_weekends(monkeypatch):
    makeup_weekend = date(2026, 10, 10)
    assert chinese_calendar.is_workday(makeup_weekend) is True

    def calendar_out_of_range(_day):
        raise NotImplementedError("test calendar fallback")

    monkeypatch.setattr(stock_calendar, "is_workday", calendar_out_of_range)

    assert _financials.is_trading_day(makeup_weekend) is False


def test_missing_local_and_civil_calendar_never_installs_dependencies(monkeypatch, capsys):
    day = date(2030, 1, 1)

    def calendar_out_of_range(_day):
        raise NotImplementedError("no available data for year 2030")

    def unexpected_upgrade():
        raise AssertionError("calendar lookup must not install dependencies")

    monkeypatch.setattr(stock_calendar, "is_workday", calendar_out_of_range)
    monkeypatch.setattr(chinese_calendar, "is_workday", calendar_out_of_range)
    monkeypatch.setattr(_financials, "_try_upgrade_calendar", unexpected_upgrade)
    monkeypatch.setattr(_financials, "_calendar_fallback_warned", False)

    assert _financials.is_trading_day(day) is True  # Legacy Monday–Friday estimate.
    assert "不代表交易所确认" in capsys.readouterr().err


def test_civil_calendar_only_fallback_is_explicitly_unconfirmed(monkeypatch, capsys):
    def calendar_out_of_range(_day):
        raise NotImplementedError

    monkeypatch.setattr(stock_calendar, "is_workday", calendar_out_of_range)
    monkeypatch.setattr(chinese_calendar, "is_workday", lambda _day: False)
    monkeypatch.setattr(_financials, "_calendar_fallback_warned", False)

    assert _financials.is_trading_day(date(2030, 1, 1)) is False
    assert "民用节假日数据" in capsys.readouterr().err


def test_deprecated_explicit_calendar_upgrade_never_runs_pip(monkeypatch):
    def unexpected_subprocess(*_args, **_kwargs):
        raise AssertionError("compatibility helper must not install packages")

    monkeypatch.setattr(subprocess, "run", unexpected_subprocess)
    with pytest.warns(DeprecationWarning, match="no longer installs packages"):
        assert _financials._try_upgrade_calendar() is False


def test_stock_changes_skips_request_without_a_confirmed_date(monkeypatch):
    def calendar_out_of_range():
        raise NotImplementedError("test calendar fallback")

    def unexpected_request(*_args, **_kwargs):
        pytest.fail("stock changes must not be requested if the date is unconfirmed")

    monkeypatch.setattr(stock_calendar, "get_last_trading_day", calendar_out_of_range)
    monkeypatch.setattr(sc_network, "_quick_request", unexpected_request)

    # Bypass the cache to check ordering at the adapter's request entry point.
    assert _quotes.get_stock_changes.__wrapped__() == []
