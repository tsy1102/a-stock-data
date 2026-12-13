from stock_common import sc_datasource
from scripts.capture_context_collectors import collect_event_dc


def test_event_dc_collector_requests_recent_ipo_calendar(monkeypatch):
    calls = []
    rows = [{"SECURITY_CODE": "688815"}]

    monkeypatch.setattr(sc_datasource, "earnings_forecast", lambda _code: [])
    monkeypatch.setattr(sc_datasource, "institution_survey", lambda _code: [])
    monkeypatch.setattr(sc_datasource, "holder_trades", lambda _code: [])
    monkeypatch.setattr(sc_datasource, "equity_pledge", lambda _code: [])
    monkeypatch.setattr(
        sc_datasource,
        "ipo_calendar_recent",
        lambda limit: calls.append(("recent", limit)) or rows,
    )
    monkeypatch.setattr(
        sc_datasource,
        "ipo_calendar",
        lambda *_args, **_kwargs: calls.append(("legacy", None)) or [],
    )
    monkeypatch.setattr(sc_datasource, "convertible_bonds", lambda: [])

    result = collect_event_dc([{"code": "688815"}])

    assert result["ipo_calendar"] == rows
    assert calls == [("recent", 40)]
