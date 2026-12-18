from datetime import date, timedelta
from uuid import uuid4

import stock_common
import stock_common.sc_datasource._pools as pools
import stock_common.sc_datasource._eastmoney as eastmoney
import stock_common.sc_datasource as datasource
import stock_common.sc_datasource._zhb as zhb
import stock_common.sc_datasource._industry as industry
import stock_common.sc_kpl as kpl
import levistock.stock.stock_fupanla_kph as fupan
import stock_common.sc_network as sc_network
import time


def test_ths_pool_distinguishes_window_from_board_count(monkeypatch):
    class Response:
        def json(self):
            return {
                "data": {
                    "info": [
                        {"code": "600000", "high_days": "4天3板"},
                        {"code": "600001", "high_days": "首板"},
                    ]
                }
            }

    monkeypatch.setattr(pools, "_quick_request", lambda *args, **kwargs: Response())
    rows = pools._ths_limit_up_pool_for_date.__wrapped__("20261216")
    assert [row["limit_count"] for row in rows] == [3, 1]


def test_limit_pool_route_evidence_preserves_missing_and_raw_values():
    raw = {"c": "000001", "p": 12340, "m": 0, "ztp": 13580, "zttj": {"days": "3", "ct": 2}}
    plain = pools._parse_limit_pool([raw])[0]
    assert "__source_meta__" not in plain
    row = pools._parse_limit_pool([raw], include_route_evidence=True)[0]
    evidence = row["__source_meta__"]
    assert evidence["limit_price_raw"] == 13580
    assert evidence["market_code_raw"] == 0
    assert evidence["zt_days_raw"] == "3" and evidence["zt_count_raw"] == 2
    assert "fund" in evidence["missing_route_fields"]


def test_capture_limit_pool_does_not_turn_missing_or_invalid_values_into_zero():
    raw = {
        "c": "000001",
        "p": 12000,
        "zdp": 0,
        "amount": "nan",
        "ltsz": 0,
        "tshare": None,
        "hs": 1.2,
        "lbc": 1,
        "zbc": 0,
        "fund": "-",
        "fbt": "93001",
        "lbt": "256199",
    }
    row = pools._parse_limit_pool([raw], include_route_evidence=True)[0]
    assert row["amount"] is None
    assert row["total_value"] is None
    assert row["limit_fund"] is None
    assert row["last_limit_time"] is None
    assert row["circulating_value"] == row["broken_count"] == row["change_pct"] == 0
    assert row["first_limit_time"] == "93001"
    assert {"amount", "tshare", "fund", "lbt"} <= set(
        row["__source_meta__"]["missing_route_fields"]
    )
    report = pools._pool_report_rows([row])[0]
    assert "__source_meta__" not in report
    assert report["amount"] == report["total_value"] == report["limit_fund"] == 0
    assert report["last_limit_time"] == ""


def test_limit_up_pool_uses_declared_total_and_large_page(monkeypatch):
    calls = []

    class FakeResponse:
        def json(self):
            return {
                "rc": 0,
                "data": {
                    "tc": 2,
                    "pool": [{"c": "600000", "n": "甲"}, {"c": "000001", "n": "乙"}],
                },
            }

    def fake_request(url, *, params, headers, timeout):
        calls.append((url, params, headers, timeout))
        return FakeResponse()

    monkeypatch.setattr(pools, "_quick_request", fake_request)

    result = pools._fetch_limit_up_pool_snapshot("20261127")

    assert len(calls) == 1
    url, params, headers, timeout = calls[0]
    assert url == "https://push2ex.eastmoney.com/getTopicZTPool"
    assert params["date"] == "20261127"
    assert params["Pageindex"] == 0
    assert params["pagesize"] == 10000
    assert headers == {"User-Agent": pools.UA}
    assert timeout == 10
    assert result["complete"] is True
    assert result["declared_total"] == result["returned_total"] == 2
    assert result["pages_fetched"] == 1
    assert [row["code"] for row in result["rows"]] == ["600000", "000001"]


def test_limit_up_pool_paginates_until_declared_total(monkeypatch):
    page_indexes = []

    class FakeResponse:
        def __init__(self, payload):
            self.payload = payload

        def json(self):
            return self.payload

    def fake_request(_url, *, params, headers, timeout):
        page_indexes.append(params["Pageindex"])
        rows = [{"c": "600000"}, {"c": "000001"}] if params["Pageindex"] == 0 else [{"c": "300001"}]
        return FakeResponse({"rc": 0, "data": {"tc": 3, "pool": rows}})

    monkeypatch.setattr(pools, "_quick_request", fake_request)

    result = pools._fetch_limit_up_pool_snapshot("20261127")

    assert page_indexes == [0, 1]
    assert result["complete"] is True
    assert result["declared_total"] == result["returned_total"] == 3
    assert result["pages_fetched"] == 2
    assert len(result["rows"]) == 3


def test_limit_up_pool_rejects_a_response_that_ends_before_declared_total(monkeypatch):
    page_indexes = []

    class FakeResponse:
        def __init__(self, rows):
            self.rows = rows

        def json(self):
            return {"rc": 0, "data": {"tc": 2, "pool": self.rows}}

    def fake_request(_url, *, params, headers, timeout):
        page_indexes.append(params["Pageindex"])
        return FakeResponse([{"c": "600000"}] if params["Pageindex"] == 0 else [])

    monkeypatch.setattr(pools, "_quick_request", fake_request)

    result = pools._fetch_limit_up_pool_snapshot("20261127")

    assert page_indexes == [0, 1]
    assert result["complete"] is False
    assert result["returned_total"] == 1
    assert "pagination ended at 1 of 2 rows" in result["error"]
    assert result["rows"] == []


def test_limit_pool_snapshot_keeps_explicit_no_data_response_as_empty(monkeypatch):
    calls = []

    class FakeResponse:
        status_code = 200

        def json(self):
            return {"rc": 205, "data": None}

    def fake_request(url, *, params, headers, timeout, error_out=None):
        calls.append((url, params, headers, timeout))
        return FakeResponse()

    monkeypatch.setattr(pools, "_quick_request", fake_request)

    result = pools._fetch_limit_down_pool_snapshot("20261127")

    assert len(calls) == 1
    assert calls[0][0] == "https://push2ex.eastmoney.com/getTopicDTPool"
    assert calls[0][1]["date"] == "20261127"
    assert result["complete"] is True
    assert result["rows"] == []
    assert result["result_code"] == 205
    assert result["empty_reason"] == "endpoint_rc_205_no_records_for_requested_date"


def test_limit_pool_snapshot_paginates_until_declared_total(monkeypatch):
    calls = []
    rows = [{"c": f"{index:06d}", "n": f"股票{index}"} for index in range(101)]

    class FakeResponse:
        status_code = 200

        def __init__(self, payload):
            self.payload = payload

        def json(self):
            return self.payload

    def fake_request(_url, *, params, headers, timeout, error_out=None):
        calls.append(params["Pageindex"])
        start = params["Pageindex"] * params["pagesize"]
        return FakeResponse(
            {"rc": 0, "data": {"tc": len(rows), "pool": rows[start : start + params["pagesize"]]}}
        )

    monkeypatch.setattr(pools, "_quick_request", fake_request)

    result = pools._fetch_limit_broken_pool_snapshot("20261127")

    assert calls == [0, 1]
    assert result["complete"] is True
    assert result["declared_total"] == result["returned_total"] == 101
    assert result["pages_fetched"] == 2
    assert len(result["rows"]) == 101


def test_limit_pool_snapshot_accepts_explicit_zero_total(monkeypatch):
    class FakeResponse:
        status_code = 200

        def json(self):
            return {"rc": 0, "data": {"tc": 0, "pool": []}}

    monkeypatch.setattr(
        pools,
        "_quick_request",
        lambda _url, *, params, headers, timeout, error_out=None: FakeResponse(),
    )

    result = pools._fetch_limit_down_pool_snapshot("20261127")

    assert result["complete"] is True
    assert result["rows"] == []
    assert result["empty_reason"] == "endpoint_data_tc_zero"


def test_limit_pool_snapshot_exposes_request_failure_without_empty_success(monkeypatch):
    def fake_request(_url, *, params, headers, timeout, error_out=None):
        assert error_out is not None
        error_out.update(
            {
                "kind": "http_429",
                "domain": "push2ex.eastmoney.com",
                "status_code": 429,
                "message": "rate limited",
            }
        )
        return None

    monkeypatch.setattr(pools, "_quick_request", fake_request)

    result = pools._fetch_limit_broken_pool_snapshot("20261127")

    assert result["complete"] is False
    assert result["rows"] == []
    assert result["http_status"] == 429
    assert "kind=http_429" in result["error"]
    assert "http_status=429" in result["error"]


def test_limit_down_request_failure_is_not_cached(monkeypatch):
    calls = []
    unique_day = (date(2099, 1, 1) + timedelta(days=uuid4().int % 365)).strftime("%Y%m%d")

    class FakeResponse:
        status_code = 200

        def json(self):
            return {"rc": 0, "data": {"tc": 1, "pool": [{"c": "600000", "n": "甲"}]}}

    def fake_request(_url, *, params, headers, timeout, error_out=None):
        calls.append(params["date"])
        if len(calls) == 1:
            assert error_out is not None
            error_out.update({"kind": "http_429", "status_code": 429, "message": "rate limited"})
            return None
        return FakeResponse()

    monkeypatch.setattr(pools, "_quick_request", fake_request)

    first_evidence = {}
    first = pools.get_limit_down_pool(unique_day, evidence_out=first_evidence)
    second_evidence = {}
    second = pools.get_limit_down_pool(unique_day, evidence_out=second_evidence)

    assert first == []
    assert first_evidence["complete"] is False
    assert second_evidence["complete"] is True
    assert second[0]["code"] == "600000"
    assert calls == [unique_day, unique_day]


def test_push2_audit_skips_explicitly_disabled_route(monkeypatch):
    audit_stats = {"push2_call_count": 0}
    monkeypatch.setattr(sc_network, "_RL_STATS", audit_stats)

    def endpoint(allow_push2ex=True):
        return allow_push2ex

    wrapped = sc_network.requires_push2(endpoint)

    def keyword_only_endpoint(unrelated=False, *, allow_push2ex=True):
        return unrelated, allow_push2ex

    wrapped_keyword_only = sc_network.requires_push2(keyword_only_endpoint)

    assert wrapped(allow_push2ex=False) is False
    assert wrapped(False) is False
    assert audit_stats["push2_call_count"] == 0
    assert wrapped_keyword_only(False) == (False, True)
    assert audit_stats["push2_call_count"] == 1
    assert wrapped() is True
    assert audit_stats["push2_call_count"] == 2


def test_em_batch_quote_cooldown_uses_tier2_status_adapter(monkeypatch):
    observed = []

    def fake_is_banned(domain):
        observed.append(domain)
        return True

    monkeypatch.setattr(eastmoney, "_em_is_banned", fake_is_banned)

    assert datasource.is_em_batch_quotes_cooling_down() is True
    assert observed == ["push2delay.eastmoney.com"]


def test_multi_source_marks_push2ex_unqueried_when_disabled(monkeypatch):
    monkeypatch.setattr(time, "sleep", lambda _seconds: None)
    monkeypatch.setattr(
        stock_common,
        "get_cls_market_emotion",
        lambda: (_ for _ in ()).throw(AssertionError("unverified CLS count used")),
    )
    monkeypatch.setattr(
        stock_common,
        "get_kpl_market_sentiment",
        lambda: {"day": "2099-12-31", "ztjs": 47, "lbgd": 4},
    )
    monkeypatch.setattr(
        fupan,
        "get_zttt",
        lambda: (_ for _ in ()).throw(AssertionError("unverified KPH count used")),
    )
    monkeypatch.setattr(sc_network, "_kph_wait_process_interval", lambda: None)
    monkeypatch.setattr(
        stock_common,
        "get_limit_up_pool",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(AssertionError("push2ex called")),
    )

    result = pools._get_limit_pool_multi_source_for_date.__wrapped__(
        "2099-12-31", allow_push2ex=False
    )

    assert result["total"] == 47
    assert result["cross_verified"] is False
    assert result["sources"]["cls"] is None
    assert result["sources"]["kpl"] == 47
    assert result["sources"]["fupan"] is None
    assert result["sources"]["push2ex"] is None
    assert result["unqueried_sources"] == ["cls", "fupan", "push2ex"]


def test_multi_source_keeps_missing_counts_unknown(monkeypatch):
    monkeypatch.setattr(time, "sleep", lambda _seconds: None)
    monkeypatch.setattr(stock_common, "get_cls_market_emotion", lambda: {})
    monkeypatch.setattr(stock_common, "get_kpl_market_sentiment", lambda: {})
    monkeypatch.setattr(fupan, "get_zttt", lambda: {})
    monkeypatch.setattr(sc_network, "_kph_wait_process_interval", lambda: None)

    result = pools._get_limit_pool_multi_source_for_date.__wrapped__(
        "2026-11-24", allow_push2ex=False
    )

    assert result["sources"] == {
        "cls": None,
        "kpl": None,
        "fupan": None,
        "push2ex": None,
    }
    assert result["total"] is None
    assert result["cross_verified"] is False
    assert result["max_ladder"] is None


def test_multi_source_preserves_explicit_zero_counts(monkeypatch):
    monkeypatch.setattr(time, "sleep", lambda _seconds: None)
    monkeypatch.setattr(
        stock_common,
        "get_cls_market_emotion",
        lambda: (_ for _ in ()).throw(AssertionError("unverified CLS count used")),
    )
    monkeypatch.setattr(
        stock_common,
        "get_kpl_market_sentiment",
        lambda: {"day": "2026-11-24", "ztjs": 0, "lbgd": 0},
    )
    monkeypatch.setattr(
        fupan,
        "get_zttt",
        lambda: (_ for _ in ()).throw(AssertionError("unverified KPH count used")),
    )
    monkeypatch.setattr(sc_network, "_kph_wait_process_interval", lambda: None)

    result = pools._get_limit_pool_multi_source_for_date.__wrapped__(
        "2026-11-24", allow_push2ex=False
    )

    assert result["sources"]["cls"] is None
    assert result["sources"]["kpl"] == 0
    assert result["sources"]["fupan"] is None
    assert result["total"] == 0
    assert result["cross_verified"] is False
    assert result["max_ladder"] == 0


def test_limit_pool_summary_does_not_use_unverified_kpl_risefall_counts(monkeypatch):
    monkeypatch.setattr(pools, "ths_limit_up_pool", lambda _day: [{"code": "600000", "name": "甲"}])
    monkeypatch.setattr(industry, "_tdxhy_industry_map", lambda: {})
    monkeypatch.setattr(
        zhb,
        "get_zhb_data_date",
        lambda: "2026-10-29",
    )
    monkeypatch.setattr(zhb, "get_zhb_full_market_snapshot", lambda: {})
    monkeypatch.setattr(
        pools,
        "get_limit_up_pool",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(AssertionError("push2ex called")),
    )
    monkeypatch.setattr(
        pools,
        "get_limit_broken_pool",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(AssertionError("push2ex called")),
    )
    monkeypatch.setattr(
        pools,
        "get_limit_down_pool",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(AssertionError("push2ex called")),
    )
    monkeypatch.setattr(
        pools,
        "get_limit_pool_multi_source",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(AssertionError("unexpected fallback")),
    )
    monkeypatch.setattr(
        kpl,
        "get_kpl_broken_ratio",
        lambda: (_ for _ in ()).throw(AssertionError("unverified RiseFallAnalysis used")),
    )

    result = pools._get_limit_pool_summary_for_date.__wrapped__.__wrapped__(
        "20261030", allow_push2ex=False
    )

    assert result["limit_up_count"] == 1
    assert result["limit_up_count_available"] is True
    assert result["limit_broken_count"] is None
    assert result["limit_broken_count_source"] is None
    assert result["limit_down_count"] is None
    assert result["limit_down_count_available"] is False
    assert result["success_rate"] is None
    assert result["requested_data_date"] == "2026-10-30"


def test_limit_pool_summary_does_not_compute_rate_without_limit_up_count(monkeypatch):
    monkeypatch.setattr(pools, "ths_limit_up_pool", lambda _day: [])
    monkeypatch.setattr(zhb, "get_zhb_data_date", lambda: "2026-10-29")
    monkeypatch.setattr(zhb, "get_zhb_full_market_snapshot", lambda: {})

    result = pools._get_limit_pool_summary_for_date.__wrapped__.__wrapped__(
        "20261030", allow_push2ex=False
    )

    assert result["limit_up_count"] == 0
    assert result["limit_up_count_available"] is False
    assert result["limit_broken_count"] is None
    assert result["limit_broken_count_available"] is False
    assert result["success_rate"] is None


def test_limit_pool_summary_keeps_down_count_unknown_when_sources_fail(monkeypatch):
    monkeypatch.setattr(pools, "ths_limit_up_pool", lambda _day: [])
    monkeypatch.setattr(pools, "get_limit_up_pool", lambda *_args, **_kwargs: [])
    monkeypatch.setattr(pools, "get_limit_broken_pool", lambda *_args, **_kwargs: [])
    monkeypatch.setattr(pools, "get_limit_down_pool", lambda *_args, **_kwargs: [])
    monkeypatch.setattr(datasource, "_query_dt_pool_tc", lambda _day: None)
    monkeypatch.setattr(zhb, "get_zhb_data_date", lambda: "2026-10-29")

    result = pools._get_limit_pool_summary_for_date.__wrapped__.__wrapped__(
        "20261030", allow_push2ex=True
    )

    assert result["limit_down_count"] is None
    assert result["limit_down_count_available"] is False
    assert result["limit_down_count_source"] is None


def test_limit_pool_summary_does_not_treat_empty_pool_as_verified_zero(monkeypatch):
    monkeypatch.setattr(pools, "ths_limit_up_pool", lambda _day: [])
    monkeypatch.setattr(zhb, "get_zhb_data_date", lambda: "2026-10-29")
    monkeypatch.setattr(zhb, "get_zhb_full_market_snapshot", lambda: {})
    monkeypatch.setattr(
        pools,
        "get_limit_pool_multi_source",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(
            AssertionError("unverified KPL observation used as summary count")
        ),
    )

    result = pools._get_limit_pool_summary_for_date.__wrapped__.__wrapped__(
        "20261030", allow_push2ex=False
    )

    assert result["limit_up_count"] == 0
    assert result["limit_up_count_available"] is False
    assert result["limit_up_count_source"] is None


def test_yesterday_pool_uses_aligned_ths_and_zhb_data_without_push2ex(monkeypatch):
    monkeypatch.setattr(zhb, "get_zhb_data_date", lambda: "2026-10-30")
    monkeypatch.setattr(
        zhb,
        "get_zhb_full_market_snapshot",
        lambda: {"600000": {"change_pct": 9.99, "price": 11.0}},
    )
    calls = []

    def fake_ths(day):
        calls.append(day)
        return [{"code": "600000", "name": "甲", "limit_count": 2}]

    monkeypatch.setattr(pools, "ths_limit_up_pool", fake_ths)
    monkeypatch.setattr(
        "stock_common.stock_calendar.previous_trading_day",
        lambda _day: date(2026, 10, 29),
    )
    monkeypatch.setattr("stock_common.stock_calendar.is_trading_day", lambda _day: True)
    monkeypatch.setattr(
        pools,
        "_quick_request",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(AssertionError("push2ex called")),
    )

    result = pools.get_yesterday_limit_pool.__wrapped__("2026-10-30", allow_push2ex=False)

    assert calls == ["20261029"]
    assert result[0]["date"] == "20261030"
    assert result[0]["y_limit_date"] == "20261029"
    assert result[0]["y_limit_count"] == 2
    assert result[0]["change_pct"] == 9.99
    assert result[0]["amplitude_pct"] is None


def test_yesterday_pool_uses_supported_push2ex_sort(monkeypatch):
    calls = []

    class FakeResponse:
        def json(self):
            return {
                "data": {
                    "qdate": "20261127",
                    "pool": [
                        {
                            "c": "000158",
                            "n": "常山北明",
                            "p": "15270",
                            "zdp": "10.01441",
                            "hs": "16.2",
                            "zf": "10.01",
                            "zs": "2.31",
                            "yfbt": "100439",
                            "ylbc": "1",
                            "hybk": "IT服务",
                            "zttj": {"days": "1", "ct": "1"},
                        }
                    ],
                }
            }

    def fake_request(url, *, params, headers, timeout):
        calls.append((url, params, headers, timeout))
        return FakeResponse()

    monkeypatch.setattr(pools, "_quick_request", fake_request)

    result = pools.get_yesterday_limit_pool.__wrapped__.__wrapped__("20261127")

    assert len(calls) == 1
    url, params, headers, timeout = calls[0]
    assert url == "https://push2ex.eastmoney.com/getYesterdayZTPool"
    assert params["date"] == "20261127"
    assert params["sort"] == "zs:desc"
    assert headers == {"User-Agent": pools.UA}
    assert timeout == 10
    assert result == [
        {
            "code": "000158",
            "name": "常山北明",
            "price": 15270.0,
            "change_pct": 10.01441,
            "turnover_rate": 16.2,
            "amplitude_pct": 10.01,
            "speed": 2.31,
            "y_first_seal": "100439",
            "y_limit_count": 1.0,
            "sector": "IT服务",
            "zt_days": 1.0,
            "zt_continuous": 1.0,
        }
    ]


def test_yesterday_pool_rejects_non_trading_zhb_date(monkeypatch):
    monkeypatch.setattr(zhb, "get_zhb_data_date", lambda: "2026-10-31")
    monkeypatch.setattr(
        zhb,
        "get_zhb_full_market_snapshot",
        lambda: {"600000": {"change_pct": 9.99, "price": 11.0}},
    )
    monkeypatch.setattr("stock_common.stock_calendar.is_trading_day", lambda _day: False)
    monkeypatch.setattr(
        pools,
        "ths_limit_up_pool",
        lambda _day: (_ for _ in ()).throw(AssertionError("THS must not be queried")),
    )

    result = pools.get_yesterday_limit_pool.__wrapped__("2026-10-31", allow_push2ex=False)

    assert result == []
