from datetime import date, datetime

from stock_common.sc_datasource import _holders


class _JsonResponse:
    def __init__(self, payload):
        self._payload = payload

    def json(self):
        return self._payload


def test_announcement_window_is_keyed_by_requested_day(monkeypatch):
    calls = []
    monkeypatch.setattr(
        _holders, "_cached_strategic_announcements", lambda *args: calls.append(args) or []
    )
    for day in (date(2026, 12, 18), date(2026, 12, 19)):
        _holders.get_strategic_announcements("600449", days=7, query_day=day)
    assert [args[-1] for args in calls] == [date(2026, 12, 18), date(2026, 12, 19)]


def test_announcement_query_uses_inclusive_requested_window(monkeypatch):
    calls = []
    monkeypatch.setattr(_holders, "_cninfo_get_orgid", lambda code: "org")

    def fetch(payload, headers, page_size):
        calls.append(payload["seDate"])
        return [], 0, 1, True, True

    monkeypatch.setattr(_holders, "_fetch_cninfo_announcement_pages", fetch)
    result = _holders._cached_strategic_announcements.__wrapped__(
        "600449", 30, 7, False, ["公告"], True, date(2026, 12, 18)
    )
    assert calls == ["2026-12-12~2026-12-18"] * 2
    assert result["coverage"]["query_end"] == "2026-12-18"


def test_strategic_announcement_paths_preserve_id_and_pdf_url(monkeypatch):
    timestamp_ms = 1795536000000
    row = {
        "secCode": "600449",
        "announcementTitle": "<em>示例公司董事会决议公告</em>",
        "announcementTime": timestamp_ms,
        "announcementTypeName": None,
        "announcementId": "1225685351",
        "adjunctUrl": "finalpage/2026-11-25/1225685351.PDF",
    }
    monkeypatch.setattr(_holders, "_cninfo_get_orgid", lambda _code: "gssh0600449")
    monkeypatch.setattr("stock_common.sc_network._source_rate_limit_wait", lambda _url: None)
    monkeypatch.setattr(
        _holders,
        "_quick_request",
        lambda *_args, **_kwargs: _JsonResponse({"announcements": [row]}),
    )

    result = _holders.get_strategic_announcements("600449", page_size=1, keywords=["公告"])

    assert len(result) == 1
    announcement = result[0]
    assert announcement["title"] == "示例公司董事会决议公告"
    assert announcement["date"] == datetime.fromtimestamp(timestamp_ms / 1000).strftime("%Y-%m-%d")
    assert announcement["type"] == ""
    assert announcement["announcement_id"] == "1225685351"
    assert announcement["adjunct_url"] == "finalpage/2026-11-25/1225685351.PDF"
    assert "url" not in announcement


def test_cninfo_announcement_fetch_reads_reported_pages_with_a_three_page_cap(monkeypatch):
    responses = [
        _JsonResponse(
            {
                "totalAnnouncement": 2,
                "announcements": [{"announcementTitle": "公告1"}],
            }
        ),
        _JsonResponse(
            {
                "totalAnnouncement": 2,
                "announcements": [{"announcementTitle": "公告2"}],
            }
        ),
    ]
    calls = []

    def request(_url, *, data, **_kwargs):
        calls.append(data["pageNum"])
        return responses.pop(0)

    monkeypatch.setattr(_holders, "_quick_request", request)

    rows, total, pages, complete, response_valid = _holders._fetch_cninfo_announcement_pages(
        {"pageSize": "1"}, {}, 1
    )

    assert [row["announcementTitle"] for row in rows] == ["公告1", "公告2"]
    assert total == 2
    assert pages == 2
    assert complete is True
    assert response_valid is True
    assert calls == ["1", "2"]


def test_cninfo_announcement_fetch_reports_truncation_at_page_budget(monkeypatch):
    calls = []

    def request(_url, *, data, **_kwargs):
        calls.append(data["pageNum"])
        return _JsonResponse(
            {
                "totalAnnouncement": 5,
                "announcements": [{"announcementTitle": f"公告{data['pageNum']}"}],
            }
        )

    monkeypatch.setattr(_holders, "_quick_request", request)

    rows, total, pages, complete, response_valid = _holders._fetch_cninfo_announcement_pages(
        {"pageSize": "1"}, {}, 1
    )

    assert len(rows) == 3
    assert total == 5
    assert pages == 3
    assert complete is False
    assert response_valid is True
    assert calls == ["1", "2", "3"]


def test_tdx_announcement_fallback_uses_requested_window_and_reports_unknown(monkeypatch):
    from core import tdx_client

    monkeypatch.setattr(
        _holders,
        "_quick_request",
        lambda *_args, **_kwargs: _JsonResponse({"totalAnnouncement": 0, "announcements": []}),
    )
    calls = []

    def tdx_fallback(code, *, days):
        calls.append((code, days))
        return [{"title": "公司公告标题", "date": "2026-12-15"}]

    monkeypatch.setattr(tdx_client, "tdx_get_latest_announcements", tdx_fallback)

    result = _holders.get_strategic_announcements(
        "999999", days=45, keywords=["公告"], with_coverage=True
    )

    assert calls == [("999999", 45)]
    assert result["coverage"]["source"] == "tdx_f10"
    assert result["coverage"]["requested_days"] == 45
    assert result["coverage"]["status"] == "unknown"
    assert result["rows"][0]["title"] == "公司公告标题"


def test_announcement_coverage_distinguishes_failed_requests_from_empty_results(monkeypatch):
    from core import tdx_client

    monkeypatch.setattr(_holders, "_quick_request", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(tdx_client, "tdx_get_latest_announcements", lambda *_args, **_kwargs: [])

    result = _holders.get_strategic_announcements(
        "999998", days=7, keywords=["公告"], with_coverage=True
    )

    assert result["rows"] == []
    assert result["coverage"]["status"] == "request_failed_or_unavailable"
