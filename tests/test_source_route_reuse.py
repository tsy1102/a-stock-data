from collections import defaultdict
from datetime import date, datetime

from scripts.capture_catalog import EM_FUND_FLOW_FIELDS
from scripts.collision_dates import Snapshot, TRADING
from scripts.collision_snapshots import load_snapshots
from scripts.reference_repository_capture import _limit_up_project_coverage
from scripts.source_route_reuse import reuse_em_fund_flow_from_push2


def test_fund_flow_reuses_only_same_host_complete_field_subset():
    pool = [{"code": code} for code in ("000001", "000002", "000003")]
    fields = {field: 0 for field in EM_FUND_FLOW_FIELDS}
    fields["f135"] = None
    push2 = {
        "stocks": {
            "000001": {"secid": "0.000001", "host": "push2delay", "data": fields},
            "000002": {"secid": "0.000002", "host": "push2", "data": fields},
            "000003": {"secid": "0.000003", "host": "push2delay", "data": {"f135": 1}},
        }
    }
    calls = []

    def fallback(missing):
        calls.extend(item["code"] for item in missing)
        return {"stocks": {item["code"]: {"__error__": "failed"} for item in missing}}

    result = reuse_em_fund_flow_from_push2(pool, push2, fallback)
    assert calls == ["000002", "000003"]
    assert result["stocks"]["000001"]["data"] == fields
    assert result["stocks"]["000002"]["__error__"] == "failed"
    assert result["__source_meta__"]["route_reuse"]["codes"] == ["000001"]


def test_limit_up_reuse_requires_complete_same_date_and_phase():
    from scripts.reference_repository_capture import LIMIT_UP_PROJECT_FIELDS

    row = {key: 0 for key in LIMIT_UP_PROJECT_FIELDS.values()}
    row["code"] = "000001"
    row["__source_meta__"] = {
        "limit_price_raw": 12340,
        "limit_price_scale": 1000,
        "market_code_raw": 0,
        "zt_days_raw": 3,
        "zt_count_raw": 2,
        "missing_route_fields": [],
    }
    unit = {
        "status": "ok",
        "interface_id": "https://push2ex.eastmoney.com/getTopicZTPool",
        "requested_data_date": "20261214",
        "market_phase": "closed",
        "request_parameters": {
            "date_str": "20261214",
            "complete": True,
            "declared_total": 1,
            "returned_total": 1,
        },
    }
    project = {
        "push2ex": {"limit_up_pool": [row]},
        "capture_units": {"push2ex.limit_up_pool": unit},
    }
    result = _limit_up_project_coverage("2026-12-14", "closed", project)
    assert result and result["status"] == "covered_by_project_raw"
    assert result["requests_added"] == 0
    assert _limit_up_project_coverage("2026-12-11", "closed", project) is None
    assert _limit_up_project_coverage("2026-12-14", "intraday", project) is None
    for key in ("limit_price_raw", "market_code_raw", "zt_days_raw", "zt_count_raw"):
        original = row["__source_meta__"][key]
        for invalid in (None, "", "nan", True, -1):
            row["__source_meta__"][key] = invalid
            assert _limit_up_project_coverage("2026-12-14", "closed", project) is None
        row["__source_meta__"][key] = original
    row["__source_meta__"]["missing_route_fields"] = ["fund"]
    assert _limit_up_project_coverage("2026-12-14", "closed", project) is None
    row["__source_meta__"]["missing_route_fields"] = []
    unit["request_parameters"]["complete"] = False
    assert _limit_up_project_coverage("2026-12-14", "closed", project) is None


def test_reused_fund_flow_is_not_independent_collision_evidence():
    snapshot = Snapshot(
        source="em_fund_flow",
        domain=TRADING,
        sample_date=date(2026, 12, 14),
        capture_date=date(2026, 12, 14),
        folder="20261214",
        path="raw_em_fund_flow.json",
        document={
            "scheme": "em.stock_get",
            "stocks": {"000001": {"data": {"f137": 1}}, "000002": {"data": {"f137": 2}}},
            "__source_meta__": {"route_reuse": {"source": "push2", "codes": ["000001"]}},
        },
        meta={},
        phase="closed",
        status="ok",
        record_count=2,
        captured_at=datetime(2026, 12, 14, 15, 30),
        date_origin="capture_date",
    )
    store = defaultdict(lambda: {"vals": {}, "sample_meta": {}})
    diagnostics = []
    load_snapshots([snapshot], store, diagnostics, allowed_trading_dates={"20261214"})
    assert store["em_fund_flow.f137"]["vals"] == {("000002", "T:20261214"): 2}
    assert any("不作为独立碰撞证据" in item for item in diagnostics)
