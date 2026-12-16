from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest
from stock_common import stock_calendar

from scripts import update_calendar

from scripts.update_calendar import generate_calendar_file, update_calendar_data


def test_generated_calendar_keeps_makeup_weekend_closed():
    holidays = {date(2026, 10, day): "National Day" for day in range(1, 8)}
    workdays = {date(2026, 10, 10): "National Day"}
    source = generate_calendar_file(holidays, workdays, 2026, 2026)
    namespace = {}
    exec(compile(source, "generated_stock_calendar.py", "exec"), namespace)

    assert namespace["is_trading_day"](date(2026, 10, 10)) is False
    assert namespace["get_last_trading_day"](date(2026, 10, 10)) == date(2026, 10, 9)
    assert namespace["recent_trading_dates"](4, date(2026, 10, 12)) == [
        date(2026, 10, 12),
        date(2026, 10, 9),
        date(2026, 10, 8),
        date(2026, 9, 30),
    ]


def test_calendar_outside_verified_exchange_coverage_fails_closed():
    unsupported = date(2027, 1, 4)

    with pytest.raises(NotImplementedError, match="only year between"):
        stock_calendar.is_trading_day(unsupported)
    with pytest.raises(NotImplementedError, match="only year between"):
        stock_calendar.latest_market_data_date(unsupported)
    with pytest.raises(NotImplementedError, match="only year between"):
        stock_calendar.add_trading_days(date(2026, 12, 31), 1)


def test_update_appends_data_without_rewriting_existing_dates_or_logic():
    calendar_path = Path(__file__).resolve().parents[2] / "stock_common" / "stock_calendar.py"
    current = calendar_path.read_text(encoding="utf-8")
    before = {"__name__": "existing_stock_calendar"}
    exec(compile(current, "stock_calendar.py", "exec"), before)
    first, last = before["data_years"]()
    year = last + 1
    new_year_day = date(year, 1, 1)
    feb_1 = date(year, 2, 1)
    weekend = feb_1 + timedelta(days=(6 - feb_1.weekday()) % 7)
    holidays = {
        date(2026, 10, 1): "an unexpected historical label",
        new_year_day: "New Year's Day",
        date(year + 1, 1, 1): "New Year's Day",
    }
    workdays = {weekend: "Spring Festival"}

    updated = update_calendar_data(current, holidays, workdays, year)
    after = {"__name__": "updated_stock_calendar"}
    exec(compile(updated, "patched_stock_calendar.py", "exec"), after)

    assert after["holidays"] == before["holidays"] | {new_year_day: "New Year's Day"}
    assert after["workdays"] == before["workdays"] | workdays
    assert not after["is_trading_day"](weekend)
    assert f"数据范围 {first}-{year}" in updated
    assert "def is_workday_with_zhb_supplement" in updated
    assert "def trading_day_age" in updated
    assert update_calendar_data(updated, holidays, workdays, year) == updated


def test_update_rejects_missing_year_or_unknown_new_label():
    calendar_path = Path(__file__).resolve().parents[2] / "stock_common" / "stock_calendar.py"
    current = calendar_path.read_text(encoding="utf-8")

    _, years = update_calendar._read_date_table(current, "holidays")
    year = max(years) + 1
    with pytest.raises(ValueError, match="missing one or more requested years"):
        update_calendar_data(current, {date(year + 1, 1, 1): "New Year's Day"}, {}, year + 1)

    with pytest.raises(ValueError, match="unrecognized holiday label"):
        update_calendar_data(current, {date(year, 1, 1): "unrecognized"}, {}, year)


def test_loads_genuine_civil_makeup_days(monkeypatch):
    holiday = date(2027, 2, 5)
    makeup = date(2027, 1, 31)
    constants = SimpleNamespace(
        holidays={holiday: "Spring Festival"},
        workdays={makeup: "Spring Festival"},
        in_lieu_days={holiday: "Spring Festival"},
    )
    monkeypatch.setitem(
        update_calendar.sys.modules, "chinese_calendar", SimpleNamespace(constants=constants)
    )

    assert update_calendar._get_lib_data() == (
        {holiday: "Spring Festival"},
        {makeup: "Spring Festival"},
        2027,
        2027,
    )


def test_cli_preview_shows_new_rows_and_requires_explicit_year(tmp_path, monkeypatch, capsys):
    calendar_path = Path(__file__).resolve().parents[2] / "stock_common" / "stock_calendar.py"
    current = calendar_path.read_text(encoding="utf-8")
    _, years = update_calendar._read_date_table(current, "holidays")
    year = max(years) + 1
    target = tmp_path / "stock_common" / "stock_calendar.py"
    target.parent.mkdir()
    target.write_text(current, encoding="utf-8")
    monkeypatch.setattr(
        update_calendar, "__file__", str(tmp_path / "scripts" / "update_calendar.py")
    )
    monkeypatch.setattr(
        update_calendar,
        "_get_lib_data",
        lambda: ({date(year, 1, 1): "New Year's Day"}, {}, year, year),
    )
    monkeypatch.setattr(update_calendar.sys, "argv", ["update_calendar.py"])
    with pytest.raises(SystemExit) as result:
        update_calendar.main()
    assert result.value.code == 2
    assert "--through-year YEAR" in capsys.readouterr().err

    monkeypatch.setattr(
        update_calendar.sys,
        "argv",
        ["update_calendar.py", "--through-year", str(year), "--dry-run"],
    )
    update_calendar.main()
    assert f"+    datetime.date({year}, 1, 1): Holiday.new_years_day," in capsys.readouterr().out
    assert target.read_text(encoding="utf-8") == current
