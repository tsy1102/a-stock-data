import asyncio

from stock_common.sc_datasource import _financials


def test_report_rows_require_matching_security_even_from_cache(monkeypatch):
    rows = [
        {"stockCode": "600519", "title": "match"},
        {"stockCode": "000001", "title": "other"},
        {"title": "missing identity"},
        None,
    ]
    monkeypatch.setattr(_financials, "_get_reports_cached", lambda *_: rows)
    assert _financials.get_reports("600519") == rows[:1]
    assert _financials.get_reports("invalid") == []


def test_async_reports_require_matching_security(monkeypatch):
    async def request(*args, **kwargs):
        return {"data": [{"stockCode": "600519"}, {"stockCode": "000001"}, {}]}

    monkeypatch.setattr(_financials, "_async_quick_request", request)
    assert asyncio.run(_financials.get_reports_async(None, "600519", 1)) == [
        {"stockCode": "600519"}
    ]


def test_sync_reports_filter_upstream_rows(monkeypatch):
    class Response:
        def json(self):
            return {"data": [{"stockCode": "600519"}, {"stockCode": "000001"}]}

    monkeypatch.setattr(_financials, "_quick_request", lambda *args, **kwargs: Response())
    assert _financials._get_reports_cached.__wrapped__("600519", 1) == [{"stockCode": "600519"}]
