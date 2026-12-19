from datetime import date, datetime, timezone
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace
from uuid import uuid4

import pytest

import stock_common
from stock_common import sc_datasource
from stock_common import sc_fuyao
from stock_common import sc_network
from stock_common.sc_datasource import _st_list

_probe_path = Path(__file__).resolve().parents[1] / "scripts" / "capture_field_probe.py"
_probe_spec = spec_from_file_location("capture_field_probe_test_module", _probe_path)
assert _probe_spec is not None and _probe_spec.loader is not None
capture_probe = module_from_spec(_probe_spec)
_probe_spec.loader.exec_module(capture_probe)


def test_historical_kline_requires_target_for_each_stock():
    complete = {"klines_all": ["2026-12-15,1", "2026-12-16,2"]}
    stale = {"klines_all": ["2026-12-15,1"]}
    future = {"klines_all": ["2026-12-16,2", "2026-12-17,3"]}
    check = capture_probe._historical_kline_contains_target
    assert check({"stocks": {"600000": complete}}, "20261216")
    assert check({"stocks": {"600000": complete, "600001": {"__error__": "timeout"}}}, "20261216")
    assert not check({"stocks": {"600001": {"__error__": "timeout"}}}, "20261216")
    assert not check({"stocks": {"600000": complete, "600001": stale}}, "20261216")
    assert not check({"stocks": {"600000": future}}, "20261216")
    assert not check({"stocks": {}}, "20261216")


@pytest.fixture(autouse=True)
def _mock_full_reference_sampler(monkeypatch):
    """Keep main-entrypoint tests offline after full reference sampling was added."""
    reference_capture = ModuleType("reference_repository_capture")
    reference_capture.capture_daily_reference_interfaces = lambda **_kwargs: {
        "status": "skipped_by_test",
        "inventory_count": 0,
        "gateway_observed_call_count": 0,
        "file": None,
    }
    monkeypatch.setitem(sys.modules, "reference_repository_capture", reference_capture)
    monkeypatch.setitem(sys.modules, "scripts.reference_repository_capture", reference_capture)


def _fake_kpl_detail(pid_type=1, capture_raw=False):
    if pid_type != 1:
        return []
    return [{"code": "600000", "zt_time": 1790645140, "seal_amount": 1.0}]


def _fake_plate_rotation_matrix(**_kwargs):
    return {
        "dates": ["2026-09-24"],
        "source": "kaipan",
        "plates": [
            {
                "rank": 1,
                "cells": [
                    {
                        "date": "2026-09-24",
                        "code": "BK0001",
                        "name": "fixture",
                        "value": "1.0",
                        "color": "red",
                    }
                ],
            }
        ],
    }


def test_startup_scope_label_shows_selected_sources_and_context_mode():
    assert (
        capture_probe._startup_scope_label(["ftshare", "kph"], True)
        == "源范围: --only ftshare,kph | 市场上下文: 启用"
    )
    assert capture_probe._startup_scope_label([], False) == "源范围: 默认源集合 | 市场上下文: 跳过"


@pytest.mark.parametrize(
    ("value", "expected"),
    [("首板", 1), ("2天2板", 2), ("4天3板", 3), ("", 0), ("未知", 0), ("4天", 0)],
)
def test_parse_consecutive_boards_uses_board_count_not_window_days(value, expected):
    assert capture_probe._parse_consecutive_boards(value) == expected


def test_dynamic_pool_refresh_does_not_fall_forward_to_another_trading_day(monkeypatch, tmp_path):
    calls = []
    monkeypatch.setattr(
        stock_common,
        "ths_limit_up_pool",
        lambda day: calls.append(day) or [],
        raising=False,
    )
    monkeypatch.setattr(
        stock_common,
        "get_limit_up_pool",
        lambda day: calls.append(f"fallback:{day}") or [],
        raising=False,
    )
    monkeypatch.setattr(capture_probe, "POOL_PATH", str(tmp_path / "pool.json"))
    monkeypatch.setattr(capture_probe, "_last_trading_day_str", lambda: "20261216")
    prior = {"fixed": [], "dynamic": [{"code": "600000", "date": "20261215"}]}
    (tmp_path / "pool.json").write_text(json.dumps(prior), encoding="utf-8")

    assert capture_probe.refresh_dynamic_layer("20261215") == []
    assert calls == ["20261215", "fallback:20261215"]
    assert json.loads((tmp_path / "pool.json").read_text(encoding="utf-8")) == prior


def test_capture_pool_metadata_freezes_and_hashes_exact_sample(tmp_path):
    pool = [{"code": "600000", "name": "样本", "tags": ["动态-沪主板"], "date": "20261216"}]
    metadata = capture_probe._capture_pool_metadata(pool, "20261216")
    meta_path = tmp_path / "meta.json"
    meta_path.write_text(json.dumps(metadata), encoding="utf-8")

    assert capture_probe._load_frozen_capture_pool(str(meta_path)) == pool
    assert metadata["capture_pool_freshness"] == "current_target_date"
    assert len(metadata["capture_pool_sha256"]) == 64


def test_frozen_pool_rejects_modified_entries(tmp_path):
    metadata = capture_probe._capture_pool_metadata([{"code": "600000"}], "20261216")
    metadata["capture_pool"][0]["code"] = "000001"
    path = tmp_path / "meta.json"
    path.write_text(json.dumps(metadata), encoding="utf-8")
    with pytest.raises(ValueError, match="摘要"):
        capture_probe._load_frozen_capture_pool(str(path))


def test_capture_coverage_preserves_stock_identity_in_lists():
    old = capture_probe._capture_payload_coverage([{"code": "600000", "price": 1}])
    new = capture_probe._capture_payload_coverage([{"code": "000001", "price": 1}])
    assert old - new


@pytest.mark.parametrize("overwrite", [False, True])
def test_first_capture_and_overwrite_never_request_live_history(tmp_path, monkeypatch, overwrite):
    from unittest.mock import Mock

    collector = Mock()
    monkeypatch.setattr(capture_probe, "OUT_BASE", str(tmp_path))
    monkeypatch.setattr(capture_probe, "load_pool", lambda: [{"code": "600000"}])
    monkeypatch.setattr(capture_probe, "build_collectors", lambda: {"push2": collector})
    monkeypatch.setattr(capture_probe, "_beijing_now", lambda: datetime(2026, 12, 16, 10))
    monkeypatch.setattr(capture_probe, "_refresh_field_evidence_coverage", lambda *_args: None)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "capture_field_probe.py",
            "--date",
            "20261215",
            "--only",
            "push2",
            *(["--overwrite"] if overwrite else []),
        ],
    )
    monkeypatch.setattr(capture_probe, "_zhb_collection_policy", lambda *_: "defer")
    monkeypatch.setitem(
        sys.modules, "axdata_daily_validation", ModuleType("axdata_daily_validation")
    )
    sys.modules["axdata_daily_validation"].run_axdata_daily_validation = lambda **_: {
        "status": "not_eligible"
    }
    capture_probe.main()
    collector.assert_not_called()
    meta = json.loads((tmp_path / "20261215" / "meta.json").read_text(encoding="utf-8"))
    assert meta["sources"]["push2"]["last_attempt"]["status"] == "deferred_intraday_supplement"


def test_dry_run_does_not_probe_network(monkeypatch, capsys):
    import core.tdx_client as tdx_client
    import core.zhb_client as zhb_client

    def reject_request(*_args, **_kwargs):
        pytest.fail("dry-run must not contact a provider")

    monkeypatch.setattr(stock_common, "_quick_request", reject_request)
    monkeypatch.setattr(tdx_client, "_check_tdx", reject_request)
    monkeypatch.setattr(zhb_client, "get_zhb", reject_request)
    monkeypatch.setattr(zhb_client, "is_data_fresh", reject_request)

    capture_probe.dry_run([{"code": "600000"}])

    output = capsys.readouterr().out
    assert "网络请求=0" in output
    assert "未探测" in output


@pytest.mark.parametrize("date_args", [[], ["--date", "20261209"]])
def test_dry_run_entrypoint_passes_date_gates_without_zhb(monkeypatch, capsys, date_args):
    import core.zhb_client as zhb_client

    class FixedDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2026, 12, 9, 16, tzinfo=tz)

    def reject_request(*_args, **_kwargs):
        pytest.fail("dry-run date validation must not refresh ZHB")

    monkeypatch.setattr(capture_probe, "datetime", FixedDateTime)
    monkeypatch.setattr(zhb_client, "get_zhb", reject_request)
    monkeypatch.setattr(capture_probe, "load_pool", lambda: [])
    monkeypatch.setattr(sys, "argv", ["capture_field_probe.py", "--dry-run", *date_args])

    capture_probe.main()

    assert "网络请求=0" in capsys.readouterr().out


@pytest.mark.parametrize("option", ["--refresh-pool", "--refresh-pool-only"])
def test_dry_run_rejects_pool_refresh_before_network_or_write(monkeypatch, option):
    monkeypatch.setattr(sys, "argv", ["capture_field_probe.py", "--dry-run", option])
    monkeypatch.setattr(
        capture_probe,
        "refresh_dynamic_layer",
        lambda **_kwargs: pytest.fail("dry-run must reject pool refresh before side effects"),
    )

    with pytest.raises(SystemExit) as exc_info:
        capture_probe.main()

    assert exc_info.value.code == 2


def test_push2ex_capture_tracks_all_pool_units_and_keeps_source_date_unconfirmed(monkeypatch):
    calls = []

    def fake_pool(name, result):
        def collect(data_date, *, evidence_out=None):
            calls.append((name, data_date))
            if evidence_out is not None:
                evidence_out.update(
                    {
                        "page_size": 10000,
                        "declared_total": len(result),
                        "returned_total": len(result),
                        "pages_fetched": 1,
                        "complete": True,
                    }
                )
            return result

        return collect

    monkeypatch.setattr(stock_common, "get_limit_up_pool", fake_pool("up", [{"code": "600000"}]))
    monkeypatch.setattr(stock_common, "get_limit_down_pool", fake_pool("down", []))
    monkeypatch.setattr(
        stock_common, "get_limit_broken_pool", fake_pool("broken", [{"code": "600001"}])
    )
    monkeypatch.setattr(
        stock_common,
        "get_yesterday_limit_pool",
        fake_pool("yesterday", [{"code": "600002", "y_first_seal": "093000", "y_limit_count": 2}]),
    )

    result = capture_probe.collect_push2ex([], data_date="20261112", market_phase="closed")

    assert set(result) == {
        "limit_up_pool",
        "limit_down_pool",
        "limit_broken_pool",
        "yesterday_limit_pool",
        "__capture_units__",
    }
    assert {name for name, _ in calls} == {"up", "down", "broken", "yesterday"}
    assert {data_date for _, data_date in calls} == {"20261112"}
    assert result["yesterday_limit_pool"][0]["y_limit_count"] == 2

    units = result["__capture_units__"]
    assert len(units) == 4
    for record in units.values():
        assert record["requested_data_date"] == "20261112"
        assert record["source_as_of_date"] is None
        assert record["network_request_count_status"] == "not_instrumented"
    assert units["push2ex.limit_down_pool"]["status"] == "empty"
    for unit_id in (
        "push2ex.limit_up_pool",
        "push2ex.limit_down_pool",
        "push2ex.limit_broken_pool",
    ):
        assert units[unit_id]["status_basis"].startswith(
            "adapter-validated response envelope/data.tc snapshot"
        )


def test_push2ex_empty_pool_records_explicit_response_evidence(monkeypatch):
    def empty_down(_date, *, evidence_out=None):
        evidence_out.update(
            {
                "complete": True,
                "http_status": 200,
                "result_code": 205,
                "declared_total": 0,
                "returned_total": 0,
                "empty_reason": "endpoint_rc_205_no_records_for_requested_date",
            }
        )
        return []

    monkeypatch.setattr(stock_common, "get_limit_down_pool", empty_down)

    result = capture_probe.collect_push2ex(
        [],
        data_date="20261127",
        selected_units={"push2ex.limit_down_pool"},
        market_phase="closed",
    )

    unit = result["__capture_units__"]["push2ex.limit_down_pool"]
    assert result["limit_down_pool"] == []
    assert unit["status"] == "empty"
    assert unit["request_parameters"]["http_status"] == 200
    assert unit["request_parameters"]["result_code"] == 205
    assert (
        unit["request_parameters"]["empty_reason"]
        == "endpoint_rc_205_no_records_for_requested_date"
    )
    assert "cache hit from a wire request" in unit["status_basis"]


def test_push2ex_down_pool_request_failure_is_recorded_as_failed(monkeypatch):
    def fail_down(_date, *, evidence_out=None):
        evidence_out.update(
            {
                "complete": False,
                "http_status": 429,
                "result_code": None,
                "error": "no HTTP response: kind=http_429; http_status=429",
            }
        )
        return []

    monkeypatch.setattr(stock_common, "get_limit_down_pool", fail_down)

    result = capture_probe.collect_push2ex(
        [],
        data_date="20261127",
        selected_units={"push2ex.limit_down_pool"},
        market_phase="closed",
    )

    unit = result["__capture_units__"]["push2ex.limit_down_pool"]
    assert result["limit_down_pool"] == {
        "__error__": "no HTTP response: kind=http_429; http_status=429"
    }
    assert unit["status"] == "failed"
    assert unit["error_count"] == 1
    assert unit["request_parameters"]["http_status"] == 429


def test_push2ex_selected_unit_calls_only_requested_endpoint(monkeypatch):
    calls = []
    monkeypatch.setattr(
        stock_common,
        "get_yesterday_limit_pool",
        lambda data_date: calls.append(("yesterday", data_date))
        or [{"code": "600002", "y_first_seal": "093000", "y_limit_count": 2}],
    )
    for adapter in ("get_limit_up_pool", "get_limit_down_pool", "get_limit_broken_pool"):
        monkeypatch.setattr(
            stock_common,
            adapter,
            lambda *_args, _adapter=adapter: pytest.fail(f"unexpected request: {_adapter}"),
        )

    result = capture_probe.collect_push2ex(
        [],
        data_date="20261112",
        selected_units={"push2ex.yesterday_limit_pool"},
        market_phase="closed",
    )

    assert calls == [("yesterday", "20261112")]
    assert "limit_up_pool" not in result
    assert result["yesterday_limit_pool"][0]["y_limit_count"] == 2
    assert set(result["__capture_units__"]) == {"push2ex.yesterday_limit_pool"}


def test_push2ex_endpoint_failure_does_not_skip_sibling_pools(monkeypatch):
    def fail_up(_data_date, *, evidence_out=None):
        raise RuntimeError("up pool unavailable")

    monkeypatch.setattr(stock_common, "get_limit_up_pool", fail_up)

    def empty_down(_date, *, evidence_out=None):
        if evidence_out is not None:
            evidence_out.update({"complete": True, "http_status": 200, "result_code": 205})
        return []

    def valid_broken(_date, *, evidence_out=None):
        if evidence_out is not None:
            evidence_out.update({"complete": True, "http_status": 200, "result_code": 0})
        return [{"code": "600001"}]

    monkeypatch.setattr(stock_common, "get_limit_down_pool", empty_down)
    monkeypatch.setattr(stock_common, "get_limit_broken_pool", valid_broken)
    monkeypatch.setattr(
        stock_common,
        "get_yesterday_limit_pool",
        lambda _date: [{"code": "600002", "y_limit_count": 2}],
    )

    result = capture_probe.collect_push2ex([], data_date="20261112")

    assert result["limit_up_pool"] == {"__error__": "up pool unavailable"}
    assert result["limit_down_pool"] == []
    assert result["limit_broken_pool"][0]["code"] == "600001"
    assert result["yesterday_limit_pool"][0]["y_limit_count"] == 2
    assert result["__capture_units__"]["push2ex.limit_up_pool"]["status"] == "failed"
    assert result["__capture_units__"]["push2ex.limit_broken_pool"]["status"] == "ok"


def test_push2ex_incomplete_limit_up_snapshot_is_recorded_as_failed(monkeypatch):
    from scripts.capture_http_collectors import collect_push2ex

    def incomplete_pool(_data_date, *, evidence_out=None):
        assert evidence_out is not None
        evidence_out.update(
            {
                "page_size": 10000,
                "declared_total": 417,
                "returned_total": 100,
                "pages_fetched": 1,
                "complete": False,
                "error": "pool pagination ended at 100 of 417 rows",
            }
        )
        return []

    monkeypatch.setattr(stock_common, "get_limit_up_pool", incomplete_pool)

    result = collect_push2ex(
        [],
        data_date="20261127",
        selected_units={"push2ex.limit_up_pool"},
        market_phase="closed",
    )

    unit = result["__capture_units__"]["push2ex.limit_up_pool"]
    assert result["limit_up_pool"]["__error__"] == "pool pagination ended at 100 of 417 rows"
    assert unit["status"] == "failed"
    assert unit["request_parameters"]["declared_total"] == 417
    assert unit["request_parameters"]["returned_total"] == 100


def test_market_sources_queries_latest_dragon_tiger_snapshot(monkeypatch):
    calls = []

    monkeypatch.setattr(stock_common, "get_cls_market_emotion", lambda: {})
    monkeypatch.setattr(stock_common, "get_kph_limit_ladder", lambda *_args: [])
    monkeypatch.setattr(stock_common, "get_stock_changes", lambda _code: [])
    monkeypatch.setattr(stock_common, "get_kpl_market_sentiment", lambda **_kwargs: {"strong": 1})
    monkeypatch.setattr(stock_common, "get_kpl_limit_up_detail", _fake_kpl_detail)
    monkeypatch.setattr(stock_common, "get_kpl_broken_ratio", lambda **_kwargs: {"zt": 1})
    monkeypatch.setattr(stock_common, "get_kpl_up_down", lambda **_kwargs: {"rise_num": 1})
    monkeypatch.setattr(
        stock_common, "get_kpl_plate_strength", lambda **_kwargs: [{"code": "BK0001"}]
    )
    monkeypatch.setattr(stock_common, "get_plate_rotation_matrix", _fake_plate_rotation_matrix)
    monkeypatch.setattr(stock_common, "get_plate_rotation_top", lambda: [])

    def fake_datacenter(*args, **kwargs):
        calls.append((args, kwargs))
        return []

    monkeypatch.setattr(stock_common, "eastmoney_datacenter", fake_datacenter)
    monkeypatch.setattr(capture_probe, "_last_completed_trading_day", lambda: date(2026, 9, 24))

    result = capture_probe.collect_market_sources([], include_context=True)

    assert result["dragon_tiger_today"] == []
    assert len(calls) == 1
    args, kwargs = calls[0]
    assert args == ("", "RPT_DAILYBILLBOARD_DETAILSNEW")
    assert kwargs["filter_str"] == "(TRADE_DATE>='2026-09-24')(TRADE_DATE<='2026-09-24')"
    assert kwargs["page_size"] == 50
    assert kwargs["sort_columns"] == "TRADE_DATE"


def test_market_sources_skips_dragon_tiger_by_default(monkeypatch):
    calls = []
    kpl_dates = []
    monkeypatch.setattr(stock_common, "get_cls_market_emotion", lambda: {})
    kph_dates = []
    monkeypatch.setattr(
        stock_common,
        "get_kph_limit_ladder",
        lambda trade_date="": kph_dates.append(trade_date) or [],
    )
    monkeypatch.setattr(stock_common, "get_stock_changes", lambda _code: [])
    monkeypatch.setattr(stock_common, "get_kpl_market_sentiment", lambda **_kwargs: {"strong": 1})
    monkeypatch.setattr(stock_common, "get_kpl_limit_up_detail", _fake_kpl_detail)
    monkeypatch.setattr(stock_common, "get_kpl_broken_ratio", lambda **_kwargs: {"zt": 1})
    monkeypatch.setattr(stock_common, "get_kpl_up_down", lambda **_kwargs: {"rise_num": 1})
    monkeypatch.setattr(
        stock_common,
        "get_kpl_plate_strength",
        lambda **kwargs: kpl_dates.append(kwargs.get("date")) or [{"code": "BK0001"}],
    )
    monkeypatch.setattr(stock_common, "get_plate_rotation_matrix", _fake_plate_rotation_matrix)
    monkeypatch.setattr(stock_common, "get_plate_rotation_top", lambda: [])
    monkeypatch.setattr(
        stock_common,
        "eastmoney_datacenter",
        lambda *_args, **_kwargs: calls.append("requested") or [],
    )

    result = capture_probe.collect_market_sources([], trade_date="20261009")

    assert "dragon_tiger_today" not in result
    assert "trade_date" not in result
    assert calls == []
    assert kph_dates == ["2026-10-09"]
    assert kpl_dates == ["2026-10-09"]
    assert result["__source_meta__"]["kph_limit_ladder"]["requested_trade_date"] == "2026-10-09"


def test_context_paths_are_optional_and_preserved_on_default_refresh(tmp_path):
    assert ("dragon_tiger_today",) not in capture_probe._source_required_paths("market_sources")
    assert ("dragon_tiger_today",) in capture_probe._source_required_paths(
        "market_sources", include_context=True
    )

    market_path = tmp_path / "raw_market_sources.json"
    market_path.write_text(
        json.dumps({"dragon_tiger_today": [{"amount": 1}], "kpl_sentiment": {}}),
        encoding="utf-8",
    )
    market_data = {"kpl_sentiment": {"sentiment": 0.5}}
    preserved, warnings = capture_probe._preserve_context_paths(
        "market_sources", market_data, str(tmp_path)
    )
    assert preserved == ["dragon_tiger_today"]
    assert warnings == []
    assert market_data["dragon_tiger_today"] == [{"amount": 1}]

    fuyao_path = tmp_path / "raw_fuyao.json"
    fuyao_path.write_text(
        json.dumps(
            {
                "market": {
                    "dragon_tiger": [{"amount": 2}],
                    "hot_list_hour": [{"heat": 3}],
                }
            }
        ),
        encoding="utf-8",
    )
    fuyao_data = {"stocks": {}, "market": {"short_term_benchmark": []}}
    preserved, warnings = capture_probe._preserve_context_paths("fuyao", fuyao_data, str(tmp_path))
    assert preserved == ["market.dragon_tiger", "market.hot_list_hour"]
    assert warnings == []
    assert fuyao_data["market"]["dragon_tiger"] == [{"amount": 2}]
    assert fuyao_data["market"]["hot_list_hour"] == [{"heat": 3}]


def test_context_only_sources_do_not_block_default_snapshot_check(tmp_path):
    collectors = {"exchange": lambda _pool: {}}

    assert capture_probe._has_complete_snapshot(collectors, {}, str(tmp_path), []) is True
    assert (
        capture_probe._has_complete_snapshot(
            collectors, {}, str(tmp_path), [], include_context=True
        )
        is False
    )


def test_market_source_failures_do_not_skip_sibling_calls(monkeypatch):
    def fail_cls():
        raise RuntimeError("CLS down")

    monkeypatch.setattr(stock_common, "get_cls_market_emotion", fail_cls)
    monkeypatch.setattr(stock_common, "get_kph_limit_ladder", lambda *_args: ["ladder"])
    monkeypatch.setattr(stock_common, "get_stock_changes", lambda _code: ["change"])
    monkeypatch.setattr(stock_common, "get_kpl_market_sentiment", lambda **_kwargs: {"strong": 1})
    monkeypatch.setattr(stock_common, "get_kpl_limit_up_detail", _fake_kpl_detail)
    monkeypatch.setattr(stock_common, "get_kpl_broken_ratio", lambda **_kwargs: {"zt": 1})
    monkeypatch.setattr(stock_common, "get_kpl_up_down", lambda **_kwargs: {"rise_num": 1})
    monkeypatch.setattr(
        stock_common, "get_kpl_plate_strength", lambda **_kwargs: [{"code": "BK0001"}]
    )
    monkeypatch.setattr(stock_common, "get_plate_rotation_matrix", _fake_plate_rotation_matrix)
    monkeypatch.setattr(stock_common, "get_plate_rotation_top", lambda: [])
    monkeypatch.setattr(stock_common, "eastmoney_datacenter", lambda *_args, **_kwargs: [])
    monkeypatch.setattr(capture_probe, "_last_completed_trading_day", lambda: date(2026, 9, 24))

    result = capture_probe.collect_market_sources([])

    assert result["cls_market_emotion"]["__error__"] == "CLS down"
    assert result["kph_limit_ladder"] == ["ladder"]
    assert result["stock_changes_8201"] == ["change"]
    ok, info = capture_probe.assess_result(
        result, required_paths=capture_probe.SOURCE_REQUIRED_PATHS["market_sources"]
    )
    assert ok is False
    assert info["status"] == "partial"
    assert info["n_error"] == 1


def test_market_source_none_response_is_an_error(monkeypatch):
    monkeypatch.setattr(stock_common, "get_cls_market_emotion", lambda: None)
    monkeypatch.setattr(stock_common, "get_kph_limit_ladder", lambda *_args: [])
    monkeypatch.setattr(stock_common, "get_stock_changes", lambda _code: [])
    monkeypatch.setattr(stock_common, "get_kpl_market_sentiment", lambda **_kwargs: {"strong": 1})
    monkeypatch.setattr(stock_common, "get_kpl_limit_up_detail", _fake_kpl_detail)
    monkeypatch.setattr(stock_common, "get_kpl_broken_ratio", lambda **_kwargs: {"zt": 1})
    monkeypatch.setattr(stock_common, "get_kpl_up_down", lambda **_kwargs: {"rise_num": 1})
    monkeypatch.setattr(
        stock_common, "get_kpl_plate_strength", lambda **_kwargs: [{"code": "BK0001"}]
    )
    monkeypatch.setattr(stock_common, "get_plate_rotation_matrix", _fake_plate_rotation_matrix)
    monkeypatch.setattr(stock_common, "get_plate_rotation_top", lambda: [])
    monkeypatch.setattr(stock_common, "eastmoney_datacenter", lambda *_args, **_kwargs: [])
    monkeypatch.setattr(capture_probe, "_last_completed_trading_day", lambda: date(2026, 9, 24))

    result = capture_probe.collect_market_sources([])

    assert result["cls_market_emotion"] == {"__error__": "collector returned None"}
    ok, info = capture_probe.assess_result(
        result, required_paths=capture_probe.SOURCE_REQUIRED_PATHS["market_sources"]
    )
    assert ok is False
    assert info["n_error"] == 2


def test_market_source_missing_export_does_not_skip_sibling_calls(monkeypatch):
    monkeypatch.delattr(stock_common, "get_cls_market_emotion")
    monkeypatch.setattr(stock_common, "get_kph_limit_ladder", lambda *_args: ["ladder"])
    monkeypatch.setattr(stock_common, "get_stock_changes", lambda _code: [])
    monkeypatch.setattr(stock_common, "get_kpl_market_sentiment", lambda **_kwargs: {"strong": 1})
    monkeypatch.setattr(stock_common, "get_kpl_limit_up_detail", _fake_kpl_detail)
    monkeypatch.setattr(stock_common, "get_kpl_broken_ratio", lambda **_kwargs: {"zt": 1})
    monkeypatch.setattr(stock_common, "get_kpl_up_down", lambda **_kwargs: {"rise_num": 1})
    monkeypatch.setattr(
        stock_common, "get_kpl_plate_strength", lambda **_kwargs: [{"code": "BK0001"}]
    )
    monkeypatch.setattr(stock_common, "get_plate_rotation_matrix", _fake_plate_rotation_matrix)
    monkeypatch.setattr(stock_common, "get_plate_rotation_top", lambda: [])
    monkeypatch.setattr(stock_common, "eastmoney_datacenter", lambda *_args, **_kwargs: [])
    monkeypatch.setattr(capture_probe, "_last_completed_trading_day", lambda: date(2026, 9, 24))

    result = capture_probe.collect_market_sources([])

    assert "get_cls_market_emotion" in result["cls_market_emotion"]["__error__"]
    assert result["kph_limit_ladder"] == ["ladder"]


def test_assess_result_counts_expected_skips_separately():
    ok, info = capture_probe.assess_result(
        {"stocks": {"bj920001": {"quote_snapshot": {"__skipped__": "BSE unsupported"}}}}
    )

    assert ok is True
    assert info["status"] == "ok"
    assert info["n_error"] == 0
    assert info["n_skipped"] == 1
    ok, info = capture_probe.assess_result(
        {
            "stocks": {
                "bj920001": {"quote_snapshot": {"__skipped__": "BSE unsupported"}},
                "sh600000": {"quote_snapshot": {"__error__": "timeout"}},
            }
        }
    )
    assert ok is False
    assert info["status"] == "partial"
    assert info["n_error"] == 1
    assert info["n_skipped"] == 1


def test_assess_result_separates_pre_request_suppression_from_client_failures():
    result = {
        "stocks": {
            "600000": {"__error__": "push2delay: ip_banned, attempts=0"},
            "000001": {"__error__": "http_429, status=429, attempts=1"},
            "300001": {"__error__": "ReadTimeout while waiting for response"},
        }
    }

    ok, info = capture_probe.assess_result(result, expected_symbols=["600000", "000001", "300001"])

    assert ok is False
    assert info["n_error"] == 3
    assert info["error_diagnostics"]["request_attempt_states"] == {
        "not_attempted": 1,
        "client_attempted": 2,
    }
    assert info["error_diagnostics"]["categories"] == {
        "suppressed_before_request": 1,
        "rate_limited_response": 1,
        "transport_failure": 1,
    }


def test_provider_cooldown_diagnostics_distinguish_local_skip_from_remote_attempt():
    assert capture_probe._classify_capture_error("provider_cooldown attempts=0") == (
        "suppressed_before_request",
        "not_attempted",
    )
    assert capture_probe._classify_capture_error("provider_cooldown attempts=1") == (
        "provider_cooldown_after_attempt",
        "client_attempted",
    )

    detail = capture_probe._capture_error_diagnostic("provider_cooldown attempts=1", ("stocks",))

    assert detail["code"] == "provider_cooldown_after_attempt"
    assert detail["phase"] == "request"
    assert detail["risk_family"] == "provider_cooldown"
    assert detail["retryable_hint"] is False


@pytest.mark.parametrize("error", ["HTTP Error 403: Forbidden", "HTTP/1.1 403 Forbidden"])
def test_urllib_and_http_status_errors_preserve_rate_limit_evidence(error):
    detail = capture_probe._capture_error_diagnostic(error, ("market_sources",))
    assert detail["code"] == "rate_limited_response"
    assert detail["http_status"] == 403
    assert detail["risk_family"] == "rate_limit"
    assert detail["retryable_hint"] is False


def test_peer_disconnect_is_not_mislabeled_as_a_provider_response_or_ip_ban():
    error = (
        "provider_cooldown, domain=push2delay.eastmoney.com, ConnectionError, "
        "attempts=1, RemoteDisconnected('Remote end closed connection without response')"
    )

    detail = capture_probe._capture_error_diagnostic(error, ("stocks", "600519", "__error__"))

    assert detail["code"] == "peer_disconnect"
    assert detail["phase"] == "request"
    assert detail["request_attempt_state"] == "client_attempted"
    assert detail["retryable_hint"] is False
    assert detail["risk_family"] == "transport"
    assert detail["host"] == "push2delay.eastmoney.com"
    assert detail["http_status"] is None


def test_inherited_disconnect_text_on_local_cooldown_is_not_counted_as_a_request():
    suppressed = (
        "push2delay: provider_cooldown, domain=push2delay.eastmoney.com, "
        "ConnectionError, attempts=0, ('Connection aborted.', "
        "RemoteDisconnected('Remote end closed connection without response'))"
    )
    attempted = (
        "request failed (push2delay: provider_cooldown, "
        "domain=push2delay.eastmoney.com, ConnectionError, attempts=1, "
        "RemoteDisconnected('Remote end closed connection without response'); "
        "push2: provider_cooldown, domain=push2.eastmoney.com, attempts=0)"
    )
    fallback_attempted = (
        "request failed (push2delay: provider_cooldown, "
        "domain=push2delay.eastmoney.com, attempts=0; "
        "push2: connection_error, domain=push2.eastmoney.com, attempts=1, "
        "RemoteDisconnected('Remote end closed connection without response'))"
    )

    assert capture_probe._classify_capture_error(suppressed) == (
        "suppressed_before_request",
        "not_attempted",
    )
    assert capture_probe._classify_capture_error(attempted) == (
        "peer_disconnect",
        "client_attempted",
    )
    assert capture_probe._classify_capture_error(fallback_attempted) == (
        "peer_disconnect",
        "client_attempted",
    )

    ok, info = capture_probe.assess_result(
        {
            "by_type": {
                "industry": {"__error__": attempted},
                "concept": {"__error__": suppressed},
                "area": {"__error__": suppressed},
            }
        }
    )

    assert ok is False
    assert info["error_diagnostics"]["request_attempt_states"] == {
        "client_attempted": 1,
        "not_attempted": 2,
    }
    assert info["error_diagnostics"]["categories"] == {
        "peer_disconnect": 1,
        "suppressed_before_request": 2,
    }


def test_suppression_diagnostics_distinguish_provider_cooldown_from_circuit_breaker():
    cooldown = capture_probe._capture_error_diagnostic(
        "provider_cooldown, domain=push2.eastmoney.com, attempts=0", ("stocks",)
    )
    circuit = capture_probe._capture_error_diagnostic("circuit_open attempts=0", ("stocks",))

    assert cooldown["code"] == "suppressed_before_request"
    assert cooldown["request_attempt_state"] == "not_attempted"
    assert cooldown["risk_family"] == "provider_cooldown"
    assert cooldown["host"] == "push2.eastmoney.com"
    assert circuit["risk_family"] == "circuit_breaker"


def test_assess_result_marks_dns_failure_as_pre_request_and_retryable():
    result = {
        "stocks": {
            "600000": {
                "__error__": (
                    "push2delay: connection_error, domain=push2delay.eastmoney.com, "
                    "DNS resolution failed: [Errno 11001] getaddrinfo failed"
                )
            }
        }
    }

    ok, info = capture_probe.assess_result(result, expected_symbols=["600000"])

    assert ok is False
    diagnostics = info["error_diagnostics"]
    assert diagnostics["request_attempt_states"] == {"not_attempted": 1}
    assert diagnostics["categories"] == {"dns_resolution_failure": 1}
    detail = diagnostics["details"][0]
    assert detail["phase"] == "dns_resolution"
    assert detail["request_attempt_state"] == "not_attempted"
    assert detail["retryable_hint"] is True
    assert detail["risk_family"] == "dns"


def test_assess_result_emits_structured_diagnostics_without_changing_legacy_counts():
    rate_limit = (
        "http_429 status=429 attempts=1 "
        "https://push2.eastmoney.com/api/quote?token=private-value"
    )
    result = {
        "stocks": {
            "600000": {"quote_snapshot": {"__error__": rate_limit}},
            "000001": {"quote_snapshot": {"__error__": rate_limit}},
            "300001": {"details": {"error": "invalid json payload"}},
        }
    }

    ok, info = capture_probe.assess_result(result, expected_symbols=["600000", "000001", "300001"])

    assert ok is False
    diagnostics = info["error_diagnostics"]
    assert diagnostics["schema_version"] == 1
    assert diagnostics["categories"] == {
        "rate_limited_response": 2,
        "payload_or_contract_failure": 1,
    }
    rate_record = next(
        item for item in diagnostics["details"] if item["code"] == "rate_limited_response"
    )
    assert rate_record["count"] == 2
    assert rate_record["phase"] == "request"
    assert rate_record["request_attempt_state"] == "client_attempted"
    assert rate_record["retryable_hint"] is False
    assert rate_record["risk_family"] == "rate_limit"
    assert rate_record["host"] == "push2.eastmoney.com"
    assert rate_record["http_status"] == 429
    assert "stocks.600000.quote_snapshot.__error__" in rate_record["paths"]
    assert "private-value" not in rate_record["raw_error"]
    assert "[query redacted]" in rate_record["raw_error"]
    payload_record = next(
        item for item in diagnostics["details"] if item["code"] == "payload_or_contract_failure"
    )
    assert payload_record["phase"] == "response_validation"
    assert payload_record["risk_family"] == "payload_contract"
    assert payload_record["retryable_hint"] is None
    json.dumps(diagnostics)


def test_assess_result_caps_structured_diagnostic_detail_groups():
    errors = {f"code-{index:06d}": {"__error__": f"unclassified-{index}"} for index in range(25)}

    _ok, info = capture_probe.assess_result({"stocks": errors})

    diagnostics = info["error_diagnostics"]
    assert len(diagnostics["details"]) == 20
    assert diagnostics["omitted_detail_groups"] == 5
    assert sum(item["count"] for item in diagnostics["details"]) == 20


def test_assess_result_distinguishes_all_stock_failures_from_partial_failure():
    all_failed = {
        "stocks": {
            "600000": {"quote_snapshot": {"__error__": "blocked"}},
            "000001": {"shortline": {"error": "unavailable"}},
        }
    }
    ok, failed_info = capture_probe.assess_result(all_failed, expected_symbols=["600000", "000001"])

    assert ok is False
    assert failed_info["status"] == "failed"
    assert failed_info["n_dead"] == 2

    partly_failed = {
        "stocks": {
            "600000": {"quote_snapshot": {"__error__": "blocked"}},
            "000001": {"quote_snapshot": {"last_price": 10}},
        }
    }
    ok, partial_info = capture_probe.assess_result(
        partly_failed, expected_symbols=["600000", "000001"]
    )

    assert ok is False
    assert partial_info["status"] == "partial"
    assert partial_info["n_dead"] == 1


def test_assess_result_detects_legacy_markers_deferred_and_missing_contracts():
    ok, info = capture_probe.assess_result(
        {
            "stocks": {"600000": {"quote_snapshot": {"last_price": 1.0}}},
            "market": {"shortline": {"__skipped__": "deferred: not ready before 09:25"}},
        },
        expected_symbols=["600000", "000001"],
        required_paths=[("records",)],
    )

    assert ok is False
    assert info["status"] == "partial"
    assert info["n_deferred"] == 1
    assert info["n_missing_stocks"] == 1
    assert info["n_missing_contracts"] == 1

    ok, legacy = capture_probe.assess_result(
        {"levistock_error": "blocked", "__error_szse__": "timeout", "error": "disabled"}
    )
    assert ok is False
    assert legacy["status"] == "failed"
    assert legacy["n_error"] == 3


def test_assess_result_treats_null_required_path_as_missing():
    ok, info = capture_probe.assess_result({"records": None}, required_paths=[("records",)])

    assert ok is False
    assert info["status"] == "partial"
    assert info["n_missing_contracts"] == 1


def test_capture_market_phase_tracks_actual_session(monkeypatch):
    checker = lambda _day: True

    assert capture_probe._capture_market_phase(datetime(2026, 9, 30, 8, 50), checker) == "pre_open"
    assert (
        capture_probe._capture_market_phase(datetime(2026, 9, 30, 9, 20), checker) == "call_auction"
    )
    assert (
        capture_probe._capture_market_phase(datetime(2026, 9, 30, 12, 0), checker) == "lunch_break"
    )
    assert capture_probe._capture_market_phase(datetime(2026, 9, 30, 15, 1), checker) == "closed"
    assert (
        capture_probe._capture_market_phase(datetime(2026, 9, 27, 10, 0), lambda _day: False)
        == "non_trading_day"
    )


def test_source_as_of_date_is_explicit_and_reads_market_metadata():
    assert capture_probe._source_as_of_date("zhb", {"zhb_date": "2026-09-29"}) == "2026-09-29"
    assert (
        capture_probe._source_as_of_date("ftshare", {"market": {"probe_trading_day": "20260929"}})
        == "20260929"
    )
    assert capture_probe._source_as_of_date("push2", {"stocks": {}}) is None


def test_zhb_freshness_uses_latest_trade_date_for_weekend_target():
    ok, info = capture_probe._apply_zhb_freshness(
        True,
        {"status": "ok", "n_error": 0, "n_received": 20},
        {"zhb_date": "20261016"},
        "20261017",
    )

    assert ok is True
    assert info["status"] == "ok"
    assert info["freshness"] == {
        "status": "current",
        "expected_as_of_date": "20261016",
        "actual_as_of_date": "20261016",
        "matches_expected_date": True,
        "reason": None,
    }


def test_zhb_stale_cache_is_partial_even_when_all_stocks_loaded(monkeypatch):
    from datetime import date

    from stock_common import stock_calendar

    monkeypatch.setattr(
        stock_calendar,
        "latest_market_data_date",
        lambda _target: date(2026, 10, 16),
    )
    ok, info = capture_probe._apply_zhb_freshness(
        True,
        {"status": "ok", "n_error": 0, "n_received": 20},
        {"zhb_date": "20261015"},
        "20261017",
    )

    assert ok is False
    assert info["status"] == "partial"
    assert info["n_error"] == 0
    assert info["freshness"]["status"] == "stale"
    assert info["freshness"]["expected_as_of_date"] == "20261016"
    assert info["freshness"]["actual_as_of_date"] == "20261015"
    assert "20261015" in info["freshness_issue"]


def test_zhb_future_or_missing_date_cannot_report_current(monkeypatch):
    from datetime import date

    from stock_common import stock_calendar

    monkeypatch.setattr(
        stock_calendar,
        "latest_market_data_date",
        lambda _target: date(2026, 10, 15),
    )
    ok, future = capture_probe._apply_zhb_freshness(
        True, {"status": "ok"}, {"zhb_date": "20261016"}, "20261015"
    )
    assert ok is False
    assert future["status"] == "partial"
    assert future["freshness"]["status"] == "future"

    ok, missing = capture_probe._apply_zhb_freshness(
        True, {"status": "ok"}, {"stocks": {}}, "20261017"
    )
    assert ok is False
    assert missing["status"] == "partial"
    assert missing["freshness"]["status"] == "unknown"


def test_zhb_calendar_failure_is_visible_and_fails_closed(monkeypatch):
    from stock_common import stock_calendar

    def unavailable(_target):
        raise RuntimeError("calendar unavailable")

    monkeypatch.setattr(stock_calendar, "latest_market_data_date", unavailable)
    ok, info = capture_probe._apply_zhb_freshness(
        True, {"status": "ok"}, {"zhb_date": "20261016"}, "20261017"
    )

    assert ok is False
    assert info["status"] == "partial"
    assert info["freshness"]["status"] == "unverified"
    assert "calendar unavailable" in info["freshness_issue"]


def test_stale_zhb_rerun_preserves_existing_current_snapshot(tmp_path, monkeypatch):
    from datetime import date

    from stock_common import stock_calendar

    monkeypatch.setattr(
        stock_calendar,
        "latest_market_data_date",
        lambda _target: date(2026, 10, 16),
    )
    path = tmp_path / "raw_zhb.json"
    existing_text = '{"zhb_date":"20261016","stocks":{"600000":{"full":{"x":1}}}}'
    path.write_text(existing_text, encoding="utf-8")
    attempted = {"zhb_date": "20261015", "stocks": {"600000": {"full": {"x": 0}}}}

    selected, write_raw, note = capture_probe._retain_current_zhb_snapshot(
        attempted, str(path), "20261017"
    )

    assert selected["zhb_date"] == "20261016"
    assert write_raw is False
    assert note["status"] == "noncurrent_refresh_rejected"
    assert note["attempted_freshness"]["status"] == "stale"
    assert note["retained_as_of_date"] == "20261016"
    assert path.read_text(encoding="utf-8") == existing_text


def test_older_stale_zhb_refresh_does_not_regress_existing_snapshot(tmp_path, monkeypatch):
    from datetime import date

    from stock_common import stock_calendar

    monkeypatch.setattr(
        stock_calendar,
        "latest_market_data_date",
        lambda _target: date(2026, 10, 16),
    )
    path = tmp_path / "raw_zhb.json"
    existing_text = '{"zhb_date":"20261015","stocks":{"600000":{"full":{"x":1}}}}'
    path.write_text(existing_text, encoding="utf-8")
    attempted = {"zhb_date": "20261014", "stocks": {"600000": {"full": {"x": 0}}}}

    selected, write_raw, note = capture_probe._retain_current_zhb_snapshot(
        attempted, str(path), "20261017"
    )

    assert selected["zhb_date"] == "20261015"
    assert write_raw is False
    assert note["status"] == "older_refresh_rejected"
    assert note["retained_as_of_date"] == "20261015"
    assert path.read_text(encoding="utf-8") == existing_text


def test_stale_zhb_rerun_does_not_overwrite_unreadable_snapshot(tmp_path, monkeypatch):
    from datetime import date

    from stock_common import stock_calendar

    monkeypatch.setattr(
        stock_calendar,
        "latest_market_data_date",
        lambda _target: date(2026, 10, 16),
    )
    path = tmp_path / "raw_zhb.json"
    path.write_text("unreadable", encoding="utf-8")
    attempted = {"zhb_date": "20261015", "stocks": {}}

    selected, write_raw, note = capture_probe._retain_current_zhb_snapshot(
        attempted, str(path), "20261017"
    )

    assert selected is attempted
    assert write_raw is False
    assert note["status"] == "existing_snapshot_unreadable"
    assert path.read_text(encoding="utf-8") == "unreadable"


def test_unverified_zhb_refresh_preserves_existing_snapshot(tmp_path, monkeypatch):
    from stock_common import stock_calendar

    def unavailable(_target):
        raise RuntimeError("calendar unavailable")

    monkeypatch.setattr(stock_calendar, "latest_market_data_date", unavailable)
    path = tmp_path / "raw_zhb.json"
    existing_text = '{"zhb_date":"20261016","stocks":{"600000":{"full":{"x":1}}}}'
    path.write_text(existing_text, encoding="utf-8")
    attempted = {"zhb_date": "20261015", "stocks": {"600000": {"full": {"x": 0}}}}

    selected, write_raw, note = capture_probe._retain_current_zhb_snapshot(
        attempted, str(path), "20261017"
    )

    assert selected["zhb_date"] == "20261016"
    assert write_raw is False
    assert note["status"] == "freshness_unverified"
    assert path.read_text(encoding="utf-8") == existing_text


def test_current_zhb_result_is_writable_when_no_snapshot_exists(tmp_path):
    path = tmp_path / "raw_zhb.json"
    current = {"zhb_date": "20261016", "stocks": {}}

    selected, write_raw, note = capture_probe._retain_current_zhb_snapshot(
        current, str(path), "20261017"
    )

    assert selected is current
    assert write_raw is True
    assert note is None


def test_fuyao_auction_timestamp_is_not_treated_as_source_data_date():
    meta = capture_probe._fuyao_auction_snapshot_meta(
        {
            "code": 0,
            "timestamp": "2026-09-29T09:25:00",
            "data": {"auction_phase": "final", "data_status": "ready", "item": []},
        },
        "final",
        date(2026, 9, 29),
    )

    assert meta["response_timestamp"] == "2026-09-29T09:25:00"
    assert meta["response_timestamp_date"] == "2026-09-29"
    assert meta["response_timestamp_semantics"] == "response_assembly_time_only"
    assert meta["source_data_date"] is None
    assert meta["source_data_date_basis"] == "not_exposed_by_auction_snapshot_contract"
    assert meta["collision_eligible"] is False
    assert meta["exclusion_reason"] == "source_data_date_unavailable"


def test_fuyao_auction_timestamp_date_uses_shanghai_time_but_never_unlocks_collision():
    timestamp_ms = int(datetime(2026, 9, 28, 17, 0, tzinfo=timezone.utc).timestamp() * 1000)
    meta = capture_probe._fuyao_auction_snapshot_meta(
        {
            "code": 0,
            "timestamp": timestamp_ms,
            "data": {"auction_phase": "final", "data_status": "ready", "item": []},
        },
        "final",
        date(2026, 9, 29),
    )

    assert meta["response_timestamp_date"] == "2026-09-29"
    assert meta["source_data_date"] is None
    assert meta["collision_eligible"] is False
    assert meta["exclusion_reason"] == "source_data_date_unavailable"


def test_fuyao_auction_requires_ready_status_and_matching_explicit_date():
    eligible = capture_probe._fuyao_auction_snapshot_meta(
        {
            "code": 0,
            "timestamp": "2026-09-29T09:25:00",
            "data": {
                "trade_date": "20260929",
                "auction_phase": "final",
                "data_status": "ready",
                "item": [],
            },
        },
        "final",
        date(2026, 9, 29),
    )
    not_ready = capture_probe._fuyao_auction_snapshot_meta(
        {
            "code": 0,
            "data": {"trade_date": "2026-09-29", "data_status": "not_ready", "item": []},
        },
        "final",
        date(2026, 9, 29),
    )
    mismatched = capture_probe._fuyao_auction_snapshot_meta(
        {
            "code": 0,
            "data": {"trade_date": "2026-09-30", "data_status": "ready", "item": []},
        },
        "final",
        date(2026, 9, 29),
    )

    assert eligible["source_data_date"] == "2026-09-29"
    assert eligible["source_data_date_basis"] == "explicit_response_field:trade_date"
    assert eligible["collision_eligible"] is True
    assert eligible["exclusion_reason"] is None
    assert not_ready["collision_eligible"] is False
    assert not_ready["exclusion_reason"] == "source_status_not_confirmed_ready"
    assert mismatched["collision_eligible"] is False
    assert mismatched["exclusion_reason"] == "source_date_differs_from_snapshot_date"


def test_fuyao_auction_legacy_api_still_returns_item_list(monkeypatch):
    items = [{"ticker": "600000.SH", "auction_price": 10.0}]
    envelope = {"code": 0, "data": {"item": items}}
    calls = []
    stage = f"unit_test_{uuid4().hex}"

    def fake_raw(path, params):
        calls.append((path, params))
        return envelope

    monkeypatch.setattr(sc_fuyao, "_fuyao_raw", fake_raw)
    codes = ["600000", "000001"]

    assert stock_common.get_fuyao_auction_snapshot_envelope(codes, stage=stage) == envelope
    assert stock_common.get_fuyao_auction_snapshot(codes, stage=stage) == items
    assert calls == [
        (
            sc_fuyao.EP_AUCTION_SNAP,
            {"thscodes": "600000.SH,000001.SZ", "stage": stage},
        )
    ]
    assert callable(stock_common.get_fuyao_auction_snapshot_envelope)


def test_fuyao_benchmark_envelope_preserves_query_date_and_legacy_list_api(monkeypatch):
    items = [{"ticker": "600000", "auction_pct": 1.2}]
    envelope = {"code": 0, "data": {"date": "2026-12-11", "item": items}}
    calls = []

    def fake_raw(path, params):
        calls.append((path, params))
        return envelope

    monkeypatch.setattr(sc_fuyao, "_fuyao_raw", fake_raw)

    assert stock_common.get_fuyao_auction_benchmark_envelope("2026-12-11") == envelope
    assert stock_common.get_fuyao_auction_benchmark("2026-12-11") == items
    assert calls == [
        (sc_fuyao.EP_AUCTION_BENCH, {"date": "2026-12-11"}),
        (sc_fuyao.EP_AUCTION_BENCH, {"date": "2026-12-11"}),
    ]


def test_fuyao_dragon_tiger_uses_official_date_parameter_and_keeps_full_stock_items(
    monkeypatch,
):
    rows = [{"ticker": f"{index:06d}", "net_value": float(index)} for index in range(84)]
    envelope = {
        "code": 0,
        "data": {
            "trade_date": "2026-12-04",
            "stock_items": rows,
            "hot_money_items": [],
        },
    }
    calls = []

    def fake_raw(path, params):
        calls.append((path, params))
        return envelope

    monkeypatch.setattr(sc_fuyao, "_fuyao_raw", fake_raw)

    assert (
        stock_common.get_fuyao_dragon_tiger_envelope(date="2026-12-04", board_type="all")
        == envelope
    )
    assert stock_common.get_fuyao_dragon_tiger("2026-12-04") == rows
    assert calls == [
        (
            sc_fuyao.EP_DRAGON_TIGER,
            {"board_type": "all", "date": "2026-12-04"},
        ),
        (
            sc_fuyao.EP_DRAGON_TIGER,
            {"board_type": "all", "date": "2026-12-04"},
        ),
    ]


@pytest.mark.parametrize("include_context", [False, True])
def test_collect_fuyao_preserves_auction_envelope_and_tags_rows(monkeypatch, include_context):
    envelope_calls = []
    context_calls = []
    dragon_rows = [{"ticker": f"{index:06d}", "net_value": index} for index in range(84)]
    auction_item = {"ticker": "600000", "auction_price": 10.2}

    monkeypatch.setattr(capture_probe, "_last_completed_trading_day", lambda: date(2026, 9, 29))
    monkeypatch.setattr(stock_common, "is_fuyao_enabled", lambda: True)
    monkeypatch.setattr(stock_common, "get_fuyao_snapshot", lambda _codes: [{"ticker": "600000"}])
    monkeypatch.setattr(stock_common, "get_fuyao_valuation", lambda _codes: [])
    monkeypatch.setattr(stock_common, "get_fuyao_fin_indicators", lambda *_args: None)

    def auction_envelope(codes, stage="final"):
        envelope_calls.append((codes, stage))
        return {
            "code": 0,
            "timestamp": "2026-09-29T09:25:00",
            "data": {
                "auction_phase": "final",
                "data_status": "ready",
                "item": [auction_item],
            },
        }

    monkeypatch.setattr(stock_common, "get_fuyao_auction_snapshot_envelope", auction_envelope)
    monkeypatch.setattr(
        stock_common,
        "get_fuyao_auction_benchmark_envelope",
        lambda _day: {
            "code": 0,
            "data": {"date": "2026-09-29", "date_ms": 1790640000000, "item": []},
        },
    )
    monkeypatch.setattr(
        stock_common,
        "get_fuyao_limit_pool",
        lambda *_args, **_kwargs: {"item": [], "pagination": {"total": 0}},
    )
    monkeypatch.setattr(stock_common, "get_fuyao_anomaly", lambda: [])
    monkeypatch.setattr(
        stock_common,
        "get_fuyao_dragon_tiger_envelope",
        lambda **kwargs: context_calls.append(("dragon_tiger", kwargs))
        or {
            "code": 0,
            "data": {
                "trade_date": "2026-09-29",
                "board_type": "all",
                "count": 84,
                "stock_count": 84,
                "stock_items": dragon_rows,
                "hot_money_items": [],
            },
        },
    )
    monkeypatch.setattr(
        stock_common,
        "get_fuyao_hot_list",
        lambda _period: context_calls.append("hot_list_hour") or [],
    )
    monkeypatch.setattr(sc_fuyao, "get_fuyao_financials", lambda *_args, **_kwargs: [])

    result = capture_probe.collect_fuyao([{"code": "600000"}], include_context=include_context)

    stock = result["stocks"]["600000"]
    assert envelope_calls == [(["600000"], "final")]
    assert result["probe_trading_day"] == "2026-09-29"
    assert result["auction_snapshot_meta"]["source_data_date"] is None
    assert stock["snapshot"] == {"ticker": "600000"}
    assert stock["auction_final"]["auction_price"] == auction_item["auction_price"]
    assert stock["auction_final"]["__source_meta__"]["collision_eligible"] is False
    assert context_calls == (
        [("dragon_tiger", {"date": "2026-09-29", "board_type": "all"}), "hot_list_hour"]
        if include_context
        else []
    )
    assert ("dragon_tiger" in result["market"]) is include_context
    if include_context:
        assert result["market"]["dragon_tiger"]["trade_date"] == "2026-09-29"
        assert len(result["market"]["dragon_tiger"]["stock_items"]) == 84
        unit = result["__capture_units__"]["fuyao.dragon_tiger"]
        assert unit["request_parameters"] == {"date": "2026-09-29", "board_type": "all"}
        assert unit["source_as_of_date"] == "2026-09-29"
        assert unit["source_as_of_date_basis"] == "response.trade_date"
    benchmark_unit = result["__capture_units__"]["fuyao.short_term_benchmark"]
    assert benchmark_unit["source_as_of_date"] == "2026-09-29"
    assert benchmark_unit["source_as_of_date_basis"] == "response.data.date"
    assert "final query date" in benchmark_unit["source_date_contract"]
    assert ("hot_list_hour" in result["market"]) is include_context


@pytest.mark.parametrize(
    ("response_date", "expected_source_date"),
    [("2026-09-29", "2026-09-29"), ("2026-09-28", None), ("invalid", None), (None, None)],
)
def test_fuyao_benchmark_date_qualifies_only_when_response_matches_requested_trade_date(
    monkeypatch, response_date, expected_source_date
):
    monkeypatch.setattr(capture_probe, "_last_completed_trading_day", lambda: date(2026, 9, 29))
    monkeypatch.setattr(stock_common, "is_fuyao_enabled", lambda: True)
    monkeypatch.setattr(
        stock_common,
        "get_fuyao_auction_benchmark_envelope",
        lambda requested_date: {
            "code": 0,
            "data": {"date": response_date, "item": [{"ticker": "600000", "auction_pct": 1.2}]},
        },
    )

    result = capture_probe.collect_fuyao(
        [{"code": "600000"}], selected_units={"fuyao.short_term_benchmark"}
    )

    unit = result["__capture_units__"]["fuyao.short_term_benchmark"]
    assert result["market"]["short_term_benchmark"] == [{"ticker": "600000", "auction_pct": 1.2}]
    assert unit["request_parameters"] == {"trade_date": "2026-09-29"}
    assert unit["source_as_of_date"] == expected_source_date
    assert unit["source_as_of_date_basis"] == (
        "response.data.date" if expected_source_date else None
    )


def test_fuyao_benchmark_adapter_exception_remains_visible_in_raw_unit(monkeypatch):
    monkeypatch.setattr(capture_probe, "_last_completed_trading_day", lambda: date(2026, 9, 29))
    monkeypatch.setattr(stock_common, "is_fuyao_enabled", lambda: True)

    def fail(_requested_date):
        raise RuntimeError("benchmark transport failed")

    monkeypatch.setattr(stock_common, "get_fuyao_auction_benchmark_envelope", fail)
    result = capture_probe.collect_fuyao(
        [{"code": "600000"}], selected_units={"fuyao.short_term_benchmark"}
    )

    assert result["market"]["short_term_benchmark"] == {
        "__error__": "RuntimeError: benchmark transport failed"
    }
    unit = result["__capture_units__"]["fuyao.short_term_benchmark"]
    assert unit["status"] == "failed"
    assert unit["source_as_of_date"] is None


def test_axdata_scheme_describes_its_local_shortline_source():
    assert capture_probe.SOURCE_SCHEME["axdata"] == "axdata.shortline"


def test_recent_trade_days_excludes_weekends_and_public_holidays():
    trade_days = capture_probe._recent_trade_days(6, date(2026, 10, 5))
    after_national_day = capture_probe._recent_trade_days(4, date(2026, 10, 12))
    calendar_days = capture_probe._recent_calendar_days(3, date(2026, 9, 28))

    assert "2026-10-05" not in trade_days
    assert after_national_day == ["2026-10-12", "2026-10-09", "2026-10-08", "2026-09-30"]
    assert "2026-10-10" not in after_national_day
    assert "2026-05-09" not in capture_probe._recent_trade_days(6, date(2026, 5, 11))
    assert all(date.fromisoformat(day).weekday() < 5 for day in trade_days)
    assert calendar_days == ["2026-09-28", "2026-09-27", "2026-09-26"]


def test_last_completed_trading_day_respects_close_and_exchange_holidays(monkeypatch):
    class FixedDateTime:
        value = datetime(2026, 9, 28, 14, 59)

        @classmethod
        def now(cls, tz=None):
            return cls.value

    monkeypatch.setattr(capture_probe, "datetime", FixedDateTime)
    known_trading_days = {date(2026, 9, 24), date(2026, 9, 28), date(2026, 10, 9)}
    monkeypatch.setattr(
        "stock_common.stock_calendar.is_trading_day",
        lambda value: value in known_trading_days,
    )
    FixedDateTime.value = datetime(2026, 9, 28, 8, 59)
    assert capture_probe._last_completed_trading_day() == date(2026, 9, 24)

    FixedDateTime.value = datetime(2026, 9, 28, 14, 59)
    assert capture_probe._last_completed_trading_day() == date(2026, 9, 24)

    FixedDateTime.value = datetime(2026, 9, 28, 15, 0)
    assert capture_probe._last_completed_trading_day() == date(2026, 9, 28)

    FixedDateTime.value = datetime(2026, 10, 10, 16, 0)
    assert capture_probe._last_completed_trading_day() == date(2026, 10, 9)


def test_source_capture_metadata_keeps_run_and_data_dates_separate():
    captured_at = datetime(2026, 10, 10, 9, 30)

    metadata = capture_probe._source_capture_metadata(captured_at, "20261009", "trading")

    assert metadata == {
        "source_capture_date": "20261010",
        "source_capture_started_at": "2026-10-10 09:30:00",
        "data_market_phase": "closed",
    }


def test_collect_etf_uses_recent_market_sessions(monkeypatch):
    attempted = []
    sessions = ["2026-09-28", "2026-09-24", "2026-09-23", "2026-09-22"]

    def fake_etf_shares(day, exchange):
        attempted.append((day, exchange))
        if exchange == "SH" and day == "2026-09-24":
            return [{"code": "510300", "shares": 123.0}]
        if exchange == "SZ":
            return [{"code": "159919", "shares": 456.0}]
        return []

    monkeypatch.setattr(stock_common.sc_datasource, "etf_shares", fake_etf_shares)
    monkeypatch.setattr(capture_probe, "_recent_trade_days", lambda _n: sessions)

    result = capture_probe.collect_etf([])

    assert attempted == [
        ("2026-09-28", "SH"),
        ("2026-09-24", "SH"),
        ("2026-09-28", "SZ"),
    ]
    assert result["etf_sh"][0]["code"] == "510300"
    assert result["etf_sz"][0]["code"] == "159919"
    assert result["etf_sh"][0].get("__source_meta__") is None
    assert result["etf_sz"][0]["__source_meta__"]["date_basis"] == (
        "szse_current_scale_column_header"
    )


def test_capture_date_validation_uses_trading_days_for_market_sources():
    is_session = lambda day: day.weekday() < 5 and day != date(2026, 10, 16)

    with pytest.raises(ValueError, match="不是 A 股交易日"):
        capture_probe._validate_capture_data_date("20261018", ["push2"], is_session)
    with pytest.raises(ValueError, match="不是 A 股交易日"):
        capture_probe._validate_capture_data_date("20261016", ["tdx"], is_session)


def test_capture_date_validation_allows_natural_days_for_event_only_sources():
    capture_day, domain = capture_probe._validate_capture_data_date(
        "20261018", ["reports", "news_wscn_cctv"], lambda _day: False
    )

    assert capture_day == date(2026, 10, 18)
    assert domain == "calendar"


def test_capture_date_validation_rejects_pre_retention_dates():
    with pytest.raises(ValueError, match="早于采集数据保留起始日 20261015"):
        capture_probe._validate_capture_data_date(
            "20261014", ["reports", "news_wscn_cctv"], lambda _day: False
        )


def test_capture_date_validation_rejects_malformed_dates():
    with pytest.raises(ValueError, match="YYYYMMDD"):
        capture_probe._validate_capture_data_date("2026-10-18", ["reports"])


def test_default_capture_date_uses_last_completed_session(monkeypatch):
    expected = date(2026, 9, 29)
    monkeypatch.setattr(capture_probe, "_last_completed_trading_day", lambda: expected)

    assert capture_probe._last_trading_day_str() == "20260929"


def test_zhb_collection_policy_uses_beijing_0800_cutoff():
    before_open = datetime(2026, 11, 10, 7, 59, 59)
    at_open = datetime(2026, 11, 10, 8, 0, 0)

    assert not capture_probe._zhb_collection_window_open(before_open)
    assert capture_probe._zhb_collection_window_open(at_open)
    assert capture_probe._zhb_collection_policy([], before_open) == "defer"
    assert capture_probe._zhb_collection_policy(["zhb"], before_open) == "reject"
    assert capture_probe._zhb_collection_policy(["zhb"], at_open) == "collect"


def test_early_default_capture_defers_only_zhb():
    collectors = {
        "tdx": lambda _pool: {},
        "zhb": lambda _pool: {},
        "tencent": lambda _pool: {},
    }

    eligible, was_deferred = capture_probe._apply_zhb_collection_policy(collectors, "defer")

    assert was_deferred
    assert set(eligible) == {"tdx", "tencent"}
    assert set(collectors) == {"tdx", "zhb", "tencent"}


def test_main_rejects_explicit_zhb_before_window_before_creating_capture_folder(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(capture_probe, "_zhb_collection_policy", lambda *_args: "reject")
    monkeypatch.setattr(capture_probe, "OUT_BASE", str(tmp_path))
    monkeypatch.setattr(
        capture_probe,
        "_validate_capture_data_date",
        lambda *_args: (date(2026, 11, 9), "trading"),
    )
    monkeypatch.setattr(
        sys,
        "argv",
        ["capture_field_probe.py", "--date", "20261109", "--only", "zhb"],
    )

    with pytest.raises(SystemExit) as exc_info:
        capture_probe.main()

    assert exc_info.value.code == 2
    assert not (tmp_path / "20261109").exists()


def test_push2_failures_include_domain_and_use_single_attempt(monkeypatch):
    calls = []

    def fake_request(url, **kwargs):
        calls.append((url, kwargs))
        kwargs["error_out"].update(
            {
                "kind": "connection_error",
                "domain": url.split("/")[2],
                "attempts": 1,
            }
        )
        return None

    monkeypatch.setattr(stock_common, "_quick_request", fake_request)
    monkeypatch.setattr(sc_network, "_em_is_banned", lambda _domain: False)

    result = capture_probe.collect_push2([{"code": "600000"}])

    error = result["stocks"]["600000"]["__error__"]
    assert len(calls) == 1
    assert all(kwargs["max_retries"] == 1 for _, kwargs in calls)
    assert "push2delay.eastmoney.com" in error
    assert "push2.eastmoney.com" in error
    assert "connection_error" in error


def test_rate_limit_detection_accepts_string_http_status():
    assert capture_probe._request_is_rate_limited({"status_code": "403"})
    assert capture_probe._request_is_rate_limited({"status_code": 429})
    assert not capture_probe._request_is_rate_limited({"status_code": "503"})


def test_push2_delay_cooldown_does_not_probe_primary_host(monkeypatch):
    calls = []
    cooled_hosts = {"push2delay.eastmoney.com"}

    def fake_request(url, **kwargs):
        calls.append((url, kwargs))
        code = kwargs["params"]["secid"].split(".")[-1]
        return SimpleNamespace(json=lambda: {"data": {"f1": "1", "f12": code}})

    monkeypatch.setattr(stock_common, "_quick_request", fake_request)
    monkeypatch.setattr(sc_network, "_em_is_banned", lambda domain: domain in cooled_hosts)

    result = capture_probe.collect_push2([{"code": "600000"}, {"code": "000001"}])

    delay_calls = [call for call in calls if "push2delay.eastmoney.com" in call[0]]
    primary_calls = [call for call in calls if "push2.eastmoney.com" in call[0]]
    assert delay_calls == []
    assert primary_calls == []
    assert calls == []
    assert "__error__" in result["stocks"]["600000"]
    assert "__skipped__" in result["stocks"]["000001"]


@pytest.mark.parametrize(
    ("collector", "pool", "expected_pairs"),
    [
        ("push2", [{"code": f"60000{i}"} for i in range(4)], 4),
        ("clist", [], 3),
        ("slist", [{"code": f"60000{i}"} for i in range(4)], 4),
    ],
)
def test_dns_preflight_failure_allows_one_uncooled_alternate_host_request(
    monkeypatch, collector, pool, expected_pairs
):
    calls = []

    def fake_request(url, **kwargs):
        calls.append((url, kwargs))
        host = url.split("/")[2]
        if host == "push2delay.eastmoney.com":
            kwargs["error_out"].update(
                {
                    "kind": "connection_error",
                    "domain": host,
                    "attempts": 0,
                    "error_type": "DNSResolutionError",
                    "message": f"DNS resolution failed for {host}",
                }
            )
            return None
        return SimpleNamespace(
            json=lambda: {
                "data": {
                    "f1": "1",
                    "f12": "600000",
                    "total": 0,
                    "diff": [],
                }
            }
        )

    monkeypatch.setattr(stock_common, "_quick_request", fake_request)
    monkeypatch.setattr(sc_network, "_em_is_banned", lambda _domain: False)

    if collector == "push2":
        capture_probe.collect_push2(pool)
    elif collector == "clist":
        capture_probe.collect_clist(pool)
    else:
        capture_probe.collect_slist(pool)

    assert len(calls) == expected_pairs * 2
    for index in range(expected_pairs):
        assert "push2delay.eastmoney.com" in calls[index * 2][0]
        assert "push2.eastmoney.com" in calls[index * 2 + 1][0]
    assert all(kwargs["max_retries"] == 1 for _, kwargs in calls)


def test_clist_disconnect_does_not_immediately_probe_primary_host(monkeypatch):
    calls = []
    cooled_hosts = set()

    def fake_request(url, **kwargs):
        calls.append((url, kwargs))
        kwargs["error_out"].update(
            {
                "kind": "provider_cooldown",
                "domain": url.split("/")[2],
                "error_type": "RemoteDisconnected",
                "message": "Remote end closed connection without response",
                "attempts": 1,
            }
        )
        cooled_hosts.add(url.split("/")[2])
        return None

    monkeypatch.setattr(stock_common, "_quick_request", fake_request)
    monkeypatch.setattr(sc_network, "_em_is_banned", lambda domain: domain in cooled_hosts)

    result = capture_probe.collect_clist([])

    assert len(calls) == 1
    assert "push2delay.eastmoney.com" in calls[0][0]
    requested_fields = calls[0][1]["params"]["fields"].split(",")
    assert {"f257", "f258", "f259"}.issubset(requested_fields)
    assert all(kwargs["max_retries"] == 1 for _, kwargs in calls)
    error = result["by_type"]["industry"]["__error__"]
    assert "RemoteDisconnected" in error
    assert "alternate_host_not_attempted" in error
    for label in ("concept", "area"):
        assert "suppressed_after_failures" in result["by_type"][label]["__error__"]


def test_slist_preserves_transport_details_and_stops_after_ban(monkeypatch):
    calls = []

    def fake_request(url, **kwargs):
        calls.append((url, kwargs))
        kwargs["error_out"].update(
            {"kind": "http_403", "domain": url.split("/")[2], "status_code": 403}
        )
        return None

    monkeypatch.setattr(stock_common, "_quick_request", fake_request)
    monkeypatch.setattr(sc_network, "_em_is_banned", lambda _domain: False)

    result = capture_probe.collect_slist([{"code": "600000"}, {"code": "000001"}])

    assert len(calls) == 1
    requested_fields = calls[0][1]["params"]["fields"].split(",")
    assert "f141" in requested_fields
    assert all(kwargs["max_retries"] == 1 for _, kwargs in calls)
    error = result["stocks"]["600000"]["__error__"]
    assert "status=403" in error
    assert "alternate_host_not_attempted" in error
    assert "source paused after" in result["stocks"]["000001"]["__skipped__"]


def test_slist_requests_and_preserves_leader_market_prefix(monkeypatch):
    calls = []

    class Response:
        def json(self):
            return {
                "data": {
                    "diff": [
                        {
                            "f12": "BK0438",
                            "f14": "食品饮料",
                            "f3": 1.25,
                            "f128": "贵州茅台",
                            "f140": "600519",
                            "f141": 1,
                        }
                    ]
                }
            }

    def fake_request(url, **kwargs):
        calls.append((url, kwargs))
        return Response()

    monkeypatch.setattr(stock_common, "_quick_request", fake_request)
    monkeypatch.setattr(sc_network, "_em_is_banned", lambda _domain: False)

    result = capture_probe.collect_slist([{"code": "600000"}])

    assert len(calls) == 1
    fields = calls[0][1]["params"]["fields"].split(",")
    assert {"f128", "f140", "f141"}.issubset(fields)
    assert result["stocks"]["600000"]["boards"][0]["f141"] == 1


def test_ulist_reports_missing_pool_codes_and_limits_request_attempts(monkeypatch):
    calls = []

    class Response:
        def json(self):
            return {"data": {"diff": [{"f12": "600000", "f1": "1"}]}}

    def fake_request(url, **kwargs):
        calls.append((url, kwargs))
        return Response()

    monkeypatch.setattr(stock_common, "_quick_request", fake_request)
    result = capture_probe.collect_ulist239([{"code": "600000"}, {"code": "000001"}])

    assert calls[0][1]["max_retries"] == 1
    fields = calls[0][1]["params"]["fields"].split(",")
    assert fields[:250] == [f"f{i}" for i in range(1, 251)]
    assert fields[250:] == ["f297"]
    assert "missing" in result["stocks"]["000001"]["__error__"]
    ok, info = capture_probe.assess_result(result, expected_symbols=["600000", "000001"])
    assert ok is False
    assert info["status"] == "partial"
    assert info["n_error"] == 1


def test_eltdx_exposes_preopen_shortline_as_deferred(monkeypatch):
    readiness_error = RuntimeError("shortline indicators not ready before 09:25")

    class FakeHelpers:
        def limit_ladder(self, **_kwargs):
            raise readiness_error

        def theme_strength_rank(self, **_kwargs):
            raise readiness_error

        def realtime_rank(self):
            return []

        def shortline_indicators(self, _codes):
            raise readiness_error

    client = SimpleNamespace(
        helpers=FakeHelpers(),
        quotes=SimpleNamespace(
            get_snapshots=lambda _codes, **_kwargs: {"sh600000": {"last_price": 10.0}}
        ),
        bars=SimpleNamespace(get=lambda *_args, **_kwargs: []),
        close=lambda: None,
    )
    fake_eltdx = ModuleType("eltdx")
    fake_eltdx.TdxClient = lambda **_kwargs: client
    fake_eltdx.F10Client = lambda **_kwargs: None
    monkeypatch.setitem(sys.modules, "eltdx", fake_eltdx)

    class FixedDateTime:
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 9, 30, 8, 50)

    monkeypatch.setattr(capture_probe, "datetime", FixedDateTime)
    result = capture_probe.collect_eltdx([{"code": "600000"}], lite=True)

    assert result["stocks"]["600000"]["shortline"]["__skipped__"].startswith("deferred:")
    assert result["global_helpers"]["limit_ladder"]["__skipped__"].startswith("deferred:")
    ok, info = capture_probe.assess_result(result, expected_symbols=["600000"])
    assert ok is False
    assert info["status"] == "partial"
    assert info["n_error"] == 0
    assert info["n_deferred"] == 3


def test_eltdx_captures_bse_snapshot_and_shortline_with_bj_prefix(monkeypatch):
    pool_codes = ["920118", "920508"]
    requested_shortline = []
    requested_snapshots = []
    requested_bars = []
    requested_finance = []
    requested_theme_strength = []

    class FakeHelpers:
        def limit_ladder(self, codes=None):
            assert codes == ["bj920118", "bj920508"]
            return SimpleNamespace(rows=[])

        def theme_strength_rank(self, codes=None):
            assert codes == ["bj920118", "bj920508"]
            requested_theme_strength.append(list(codes))
            return SimpleNamespace(rows=[])

        def stock_theme_strength_rank(self, codes=None):
            raise AssertionError("stock_theme_strength_rank duplicates theme_strength_rank")

        def realtime_rank(self):
            return []

        def shortline_indicators(self, codes):
            requested_shortline.extend(codes)
            return SimpleNamespace(
                rows=[
                    {"full_code": code, "stats_date": "2026-10-09", "last_price": 12.34}
                    for code in codes
                ]
            )

    class FakeQuotes:
        def get_snapshots(self, codes, *, on_missing="raise"):
            requested_snapshots.append((list(codes), on_missing))
            return {code: {"code": code, "exchange": "bj", "last_price": 12.34} for code in codes}

    def get_bars(code, **_kwargs):
        requested_bars.append(code)
        return SimpleNamespace(bars=[{"code": code, "time": "2026-10-09"}])

    def get_finance(code, **_kwargs):
        requested_finance.append(code)
        return SimpleNamespace(records=[{"code": code, "market_id": 2}])

    client = SimpleNamespace(
        helpers=FakeHelpers(),
        quotes=FakeQuotes(),
        bars=SimpleNamespace(get=get_bars),
        corporate=SimpleNamespace(finance_batch=get_finance),
        close=lambda: None,
    )
    fake_eltdx = ModuleType("eltdx")
    fake_eltdx.TdxClient = lambda **_kwargs: client
    monkeypatch.setitem(sys.modules, "eltdx", fake_eltdx)

    result = capture_probe.collect_eltdx([{"code": code} for code in pool_codes], lite=False)

    assert requested_shortline == ["bj920118", "bj920508"]
    assert requested_snapshots == [(["bj920118", "bj920508"], "skip")]
    assert requested_bars == ["sh880005", "bj920118", "bj920508"]
    assert requested_finance == ["bj920118", "bj920508"]
    assert requested_theme_strength == [["bj920118", "bj920508"]]
    for code in pool_codes:
        assert result["stocks"][code]["quote_snapshot"]["exchange"] == "bj"
        assert result["stocks"][code]["shortline"]["stats_date"] == "2026-10-09"
        assert result["stocks"][code]["kline_day"][0]["code"] == f"bj{code}"
        assert result["stocks"][code]["finance_batch"][0]["market_id"] == 2


def test_eltdx_capture_keeps_partial_snapshot_batch_and_retries_only_missing_code(monkeypatch):
    requested_snapshots = []

    class FakeHelpers:
        def limit_ladder(self, **_kwargs):
            return SimpleNamespace(rows=[])

        def theme_strength_rank(self, **_kwargs):
            return SimpleNamespace(rows=[])

        def realtime_rank(self):
            return []

        def shortline_indicators(self, codes):
            return SimpleNamespace(rows=[{"full_code": code} for code in codes])

    class FakeQuotes:
        def get_snapshots(self, codes, *, on_missing="raise"):
            requested_snapshots.append((list(codes), on_missing))
            if len(codes) > 1:
                return [{"full_code": "sh600000", "last_price": 10.0}]
            return []

    client = SimpleNamespace(
        helpers=FakeHelpers(),
        quotes=FakeQuotes(),
        bars=SimpleNamespace(get=lambda *_args, **_kwargs: []),
        close=lambda: None,
    )
    fake_eltdx = ModuleType("eltdx")
    fake_eltdx.TdxClient = lambda **_kwargs: client
    monkeypatch.setitem(sys.modules, "eltdx", fake_eltdx)

    result = capture_probe.collect_eltdx([{"code": "600000"}, {"code": "000001"}], lite=True)

    assert requested_snapshots == [
        (["sh600000", "sz000001"], "skip"),
        (["sz000001"], "raise"),
    ]
    assert result["stocks"]["600000"]["quote_snapshot"]["last_price"] == 10.0
    assert result["stocks"]["000001"]["quote_snapshot"]["__error__"] == (
        "snapshot request returned no record"
    )


def test_eltdx_partial_snapshot_without_identity_never_uses_position(monkeypatch):
    class FakeHelpers:
        def limit_ladder(self, **_kwargs):
            return SimpleNamespace(rows=[])

        def theme_strength_rank(self, **_kwargs):
            return SimpleNamespace(rows=[])

        def realtime_rank(self):
            return []

        def shortline_indicators(self, codes):
            return SimpleNamespace(rows=[{"full_code": code} for code in codes])

    calls = []

    def snapshots(codes, *, on_missing="raise"):
        calls.append(list(codes))
        if len(codes) > 1:
            return [{"last_price": 99.0}, {"full_code": "sz000001", "last_price": 20.0}]
        return [{"full_code": codes[0], "last_price": 10.0}]

    client = SimpleNamespace(
        helpers=FakeHelpers(),
        quotes=SimpleNamespace(get_snapshots=snapshots),
        close=lambda: None,
    )
    fake_eltdx = ModuleType("eltdx")
    fake_eltdx.TdxClient = lambda **_kwargs: client
    monkeypatch.setitem(sys.modules, "eltdx", fake_eltdx)

    result = capture_probe.collect_eltdx([{"code": "600000"}, {"code": "000001"}], lite=True)

    assert calls == [["sh600000", "sz000001"], ["sh600000"]]
    assert result["stocks"]["600000"]["quote_snapshot"]["last_price"] == 10.0
    assert result["stocks"]["000001"]["quote_snapshot"]["last_price"] == 20.0


def test_eltdx_capture_does_not_request_unused_f10_news(monkeypatch):
    class FakeHelpers:
        def limit_ladder(self, **_kwargs):
            return SimpleNamespace(rows=[])

        def theme_strength_rank(self, **_kwargs):
            return SimpleNamespace(rows=[])

        def realtime_rank(self):
            return []

        def shortline_indicators(self, codes):
            return SimpleNamespace(rows=[{"full_code": codes[0], "stats_date": "2026-10-09"}])

    client = SimpleNamespace(
        helpers=FakeHelpers(),
        quotes=SimpleNamespace(
            get_snapshots=lambda codes, **_kwargs: {
                code: {"code": code, "last_price": 10.0} for code in codes
            }
        ),
        bars=SimpleNamespace(get=lambda *_args, **_kwargs: SimpleNamespace(bars=[])),
        corporate=SimpleNamespace(
            finance_batch=lambda *_args, **_kwargs: SimpleNamespace(records=[])
        ),
        close=lambda: None,
    )

    def unexpected_f10_client(**_kwargs):
        raise AssertionError("unused F10 news must not be requested")

    fake_eltdx = ModuleType("eltdx")
    fake_eltdx.TdxClient = lambda **_kwargs: client
    fake_eltdx.F10Client = unexpected_f10_client
    monkeypatch.setitem(sys.modules, "eltdx", fake_eltdx)

    result = capture_probe.collect_eltdx([{"code": "600000"}], lite=False)

    assert "f10_news" not in result["stocks"]["600000"]


@pytest.mark.parametrize("failure_kind", ["http_403", "http_429", "ip_banned", "provider_cooldown"])
@pytest.mark.parametrize(
    "collector", [capture_probe.collect_em_kline_f61, capture_probe.collect_em_fund_flow]
)
def test_eastmoney_collector_stops_after_rate_limit(monkeypatch, collector, failure_kind):
    calls = []

    def fake_request(url, **kwargs):
        calls.append(url)
        error = kwargs["error_out"]
        error.update({"kind": failure_kind, "domain": url.split("/")[2], "attempts": 1})
        if failure_kind in {"http_403", "http_429"}:
            error["status_code"] = int(failure_kind[-3:])
        return None

    monkeypatch.setattr(stock_common, "_quick_request", fake_request)
    pool = [{"code": "600000"}, {"code": "000001"}, {"code": "920118"}]

    result = collector(pool)

    assert len(calls) == 1
    assert failure_kind in result["stocks"]["600000"]["__error__"]
    assert "source paused after" in result["stocks"]["000001"]["__skipped__"]
    assert "source paused after" in result["stocks"]["920118"]["__skipped__"]


@pytest.mark.parametrize(
    "collector", [capture_probe.collect_em_kline_f61, capture_probe.collect_em_fund_flow]
)
def test_eastmoney_collector_stops_after_failed_recovery(monkeypatch, collector):
    from scripts.capture_em_recovery import EastmoneyCaptureRecovery

    calls = []
    sleeps = []
    before_request = EastmoneyCaptureRecovery.before_request

    def without_sleep(self):
        self.sleep = sleeps.append
        return before_request(self)

    monkeypatch.setattr(EastmoneyCaptureRecovery, "before_request", without_sleep)

    def fake_request(url, **kwargs):
        calls.append(url)
        kwargs["error_out"].update(
            {"kind": "connection_error", "domain": url.split("/")[2], "attempts": 1}
        )
        return None

    monkeypatch.setattr(stock_common, "_quick_request", fake_request)
    pool = [{"code": f"60000{index}"} for index in range(8)]

    result = collector(pool)

    assert len(calls) == 6
    assert sleeps == [45.0]
    assert "connection_error" in result["stocks"]["600000"]["__error__"]
    assert "connection_error" in result["stocks"]["600002"]["__error__"]
    assert "repeated transport failures" in result["stocks"]["600006"]["__skipped__"]


def test_kline_and_fund_flow_failures_keep_transport_details(monkeypatch):
    calls = []

    def fake_request(url, **kwargs):
        calls.append((url, kwargs))
        kwargs["error_out"].update(
            {"kind": "ip_banned", "domain": url.split("/")[2], "attempts": 0}
        )
        return None

    monkeypatch.setattr(stock_common, "_quick_request", fake_request)
    pool = [{"code": "600000"}]

    kline = capture_probe.collect_em_kline_f61(pool)
    flow = capture_probe.collect_em_fund_flow(pool)

    assert "ip_banned" in kline["stocks"]["600000"]["__error__"]
    assert "push2his.eastmoney.com" in kline["stocks"]["600000"]["__error__"]
    assert "ip_banned" in flow["stocks"]["600000"]["__error__"]
    assert "push2delay.eastmoney.com" in flow["stocks"]["600000"]["__error__"]
    assert all(kwargs["max_retries"] == 1 for _, kwargs in calls)


def test_em_kline_binds_end_date_to_capture_data_date(monkeypatch):
    calls = []

    def fake_request(url, **kwargs):
        calls.append((url, kwargs))
        return SimpleNamespace(json=lambda: {"data": {"dktotal": 1, "klines": ["2026-11-30,1,2"]}})

    monkeypatch.setattr(stock_common, "_quick_request", fake_request)

    result = capture_probe.collect_em_kline_f61([{"code": "600000"}], data_date="20261130")

    assert len(calls) == 1
    assert calls[0][1]["params"]["end"] == "20261130"
    assert result["stocks"]["600000"]["klines_all"] == ["2026-11-30,1,2"]

    with pytest.raises(ValueError, match="data_date must be YYYYMMDD"):
        capture_probe.collect_em_kline_f61([{"code": "600000"}], data_date="2026-11-30")


def test_failed_raw_snapshot_does_not_pass_idempotency_check(tmp_path):
    raw_path = tmp_path / "raw_push2.json"
    pool = [{"code": "600000"}, {"code": "000001"}]
    collectors = {"push2": capture_probe.collect_push2}
    meta = {"sources": {"push2": {"ok": True, "status": "ok"}}}

    raw_path.write_text(
        '{"stocks":{"600000":{"data":{"f1":"1"}}},"scheme":"em.stock_get"}',
        encoding="utf-8",
    )
    assert not capture_probe._has_complete_snapshot(collectors, meta, str(tmp_path), pool)

    raw_path.write_text(
        '{"stocks":{"600000":{"data":{"f1":"1"}},"000001":{"data":{"f1":"2"}}},'
        '"scheme":"em.stock_get"}',
        encoding="utf-8",
    )
    assert capture_probe._has_complete_snapshot(collectors, meta, str(tmp_path), pool)

    raw_path.write_text(
        '{"stocks":{"600000":{"__error__":"ip_banned"},' '"000001":{"__error__":"ip_banned"}}}',
        encoding="utf-8",
    )
    assert not capture_probe._has_complete_snapshot(collectors, meta, str(tmp_path), pool)


def test_snapshot_idempotency_requires_prior_source_status(tmp_path):
    raw_path = tmp_path / "raw_push2.json"
    raw_path.write_text(
        '{"stocks":{"600000":{"data":{"f1":"1"}}},"scheme":"em.stock_get"}',
        encoding="utf-8",
    )
    collectors = {"push2": capture_probe.collect_push2}
    pool = [{"code": "600000"}]

    assert not capture_probe._has_complete_snapshot(collectors, {}, str(tmp_path), pool)
    assert capture_probe._has_complete_snapshot(
        collectors,
        {"sources": {"push2": {"ok": True, "status": "ok"}}},
        str(tmp_path),
        pool,
    )


def test_non_raw_source_states_are_complete_without_raw_files(tmp_path):
    collectors = {"future_source": lambda _pool: {}, "baidu": capture_probe.collect_baidu}
    meta = {
        "sources": {
            "future_source": {"ok": False, "status": "unwired"},
            "baidu": {"ok": False, "status": "pending_validation"},
        }
    }

    assert capture_probe._has_complete_snapshot(collectors, meta, str(tmp_path), [])

    meta["sources"]["baidu"]["status"] = "unwired"
    assert not capture_probe._has_complete_snapshot(collectors, meta, str(tmp_path), [])


def test_incomplete_snapshot_sources_only_selects_sources_needing_supplement(tmp_path):
    pool = [{"code": "600000"}]
    (tmp_path / "raw_push2.json").write_text(
        '{"stocks":{"600000":{"data":{"f1":"1"}}},"scheme":"em.stock_get"}',
        encoding="utf-8",
    )
    collectors = {
        "push2": capture_probe.collect_push2,
        "future_source": lambda _pool: {"value": 1},
    }
    metadata = {
        "sources": {
            "push2": {"ok": True, "status": "ok"},
            "future_source": {"ok": False, "status": "failed"},
        }
    }

    assert capture_probe._incomplete_snapshot_sources(
        collectors, metadata, str(tmp_path), pool
    ) == {"future_source"}


def test_selected_market_unit_capture_preserves_levistock_candidate_metadata(tmp_path, monkeypatch):
    monkeypatch.setattr(capture_probe, "_beijing_now", lambda: datetime(2026, 11, 30, 16))
    out_dir = tmp_path / "20261130"
    out_dir.mkdir()
    candidate = {
        "status": "observed",
        "candidate_id": "cls_sector_industry",
        "request_count": 1,
    }
    prior_raw = {
        "kpl_plate_strength": [{"code": "BK0001", "strength": 1.0}],
        "plate_rotation_matrix": {"dates": ["2026-11-30"], "plates": []},
        "__source_meta__": {
            "levistock_daily_candidate": candidate,
            "kpl_plate_strength": {"response_day": ["2026-11-27"]},
        },
    }
    (out_dir / "raw_market_sources.json").write_text(json.dumps(prior_raw), encoding="utf-8")
    prior_meta = {
        "date": "20261130",
        "data_date": "20261130",
        "data_date_domain": "trading",
        "market_phase": "closed",
        "capture_date": "20261130",
        "run_date": "20261130",
        "run_datetime": "2026-11-30 16:00:00",
        "sources": {"market_sources": {"ok": True, "status": "ok"}},
        "capture_units": {
            "market_sources.kpl_plate_strength": {
                "status": "ok",
                "requested_data_date": "2026-11-30",
                "source_as_of_date": "2026-11-27",
            }
        },
        "levistock_daily_candidate": candidate,
    }
    (out_dir / "meta.json").write_text(json.dumps(prior_meta), encoding="utf-8")

    def fake_market_sources(_pool, **kwargs):
        assert kwargs["selected_units"] == {"market_sources.kpl_plate_strength"}
        return {
            "kpl_plate_strength": [{"code": "BK0001", "strength": 2.0}],
            "__source_meta__": {"kpl_plate_strength": {"response_day": ["2026-11-30"]}},
            "__capture_units__": {
                "market_sources.kpl_plate_strength": {
                    "status": "ok",
                    "requested_data_date": "2026-11-30",
                    "source_as_of_date": "2026-11-30",
                    "record_count": 1,
                }
            },
        }

    monkeypatch.setattr(capture_probe, "OUT_BASE", str(tmp_path))
    monkeypatch.setattr(capture_probe, "load_pool", lambda: [])
    monkeypatch.setattr(
        capture_probe, "build_collectors", lambda: {"market_sources": fake_market_sources}
    )
    monkeypatch.setattr(capture_probe, "_source_required_paths", lambda *_args: [])
    monkeypatch.setattr(capture_probe, "_refresh_field_evidence_coverage", lambda *_args: None)
    monkeypatch.setattr(
        capture_probe,
        "_validate_capture_data_date",
        lambda *_args: (date(2026, 11, 30), "trading"),
    )
    monkeypatch.setattr(capture_probe, "_is_closed_phase_now", lambda *_args: True)
    monkeypatch.setattr(capture_probe, "_capture_market_phase", lambda *_args: "closed")
    monkeypatch.setattr(capture_probe, "is_market_capture_blocked", lambda *_args: False)
    monkeypatch.setattr(capture_probe, "_last_trading_day_str", lambda: "20261130")
    monkeypatch.setattr(capture_probe, "_zhb_collection_policy", lambda *_args: "defer")
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "capture_field_probe.py",
            "--date",
            "20261130",
            "--only-unit",
            "market_sources.kpl_plate_strength",
        ],
    )

    axdata_validation = ModuleType("axdata_daily_validation")
    axdata_validation.run_axdata_daily_validation = lambda **_kwargs: pytest.fail(
        "selected-unit capture must skip auxiliary AxData validation"
    )
    monkeypatch.setitem(sys.modules, "axdata_daily_validation", axdata_validation)
    monkeypatch.setitem(sys.modules, "scripts.axdata_daily_validation", axdata_validation)
    candidate_probe = ModuleType("levistock_daily_probe")
    candidate_probe.run_levistock_daily_probe = lambda **_kwargs: pytest.fail(
        "selected-unit capture must skip the auxiliary Levistock candidate probe"
    )
    monkeypatch.setitem(sys.modules, "levistock_daily_probe", candidate_probe)

    capture_probe.main()

    saved_raw = json.loads((out_dir / "raw_market_sources.json").read_text(encoding="utf-8"))
    saved_meta = json.loads((out_dir / "meta.json").read_text(encoding="utf-8"))
    assert saved_raw["kpl_plate_strength"][0]["strength"] == 2.0
    assert saved_raw["plate_rotation_matrix"] == prior_raw["plate_rotation_matrix"]
    assert saved_raw["__source_meta__"]["levistock_daily_candidate"] == candidate
    assert saved_meta["levistock_daily_candidate"] == candidate


def test_kph_snapshot_without_complete_pagination_is_recaptured(tmp_path):
    raw_path = tmp_path / "raw_kph.json"
    raw_path.write_text(
        '{"scheme":"kph.limit_up_history","stocks":{"600000":{' '"industry_limit_up_count":1}}}',
        encoding="utf-8",
    )
    collectors = {"kph": capture_probe.collect_kph_history}
    metadata = {"sources": {"kph": {"ok": True, "status": "ok"}}}

    assert capture_probe._incomplete_snapshot_sources(collectors, metadata, str(tmp_path), []) == {
        "kph"
    }

    raw_path.write_text("[]", encoding="utf-8")
    assert capture_probe._incomplete_snapshot_sources(collectors, metadata, str(tmp_path), []) == {
        "kph"
    }

    raw_path.write_text(
        '{"scheme":"kph.limit_up_history","pagination":{"complete":true},'
        '"stocks":{"600000":{"industry_limit_up_count":1}}}',
        encoding="utf-8",
    )
    assert (
        capture_probe._incomplete_snapshot_sources(collectors, metadata, str(tmp_path), []) == set()
    )


def test_default_repeat_supplements_missing_source_without_recollecting_complete_sources(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(capture_probe, "_beijing_now", lambda: datetime(2026, 9, 29, 16))
    from types import ModuleType

    out_dir = tmp_path / "20260929"
    out_dir.mkdir()
    push2_raw = '{"stocks":{"600000":{"data":{"f1":"complete"}}},' '"scheme":"em.stock_get"}'
    (out_dir / "raw_push2.json").write_text(push2_raw, encoding="utf-8")
    (out_dir / "meta.json").write_text(
        '{"date":"20260929","data_date":"20260929","market_phase":"closed",'
        '"capture_date":"20260929","run_date":"20260929",'
        '"run_datetime":"2026-09-29 16:00:00",'
        '"sources":{"push2":{"ok":true,"status":"ok"}}}',
        encoding="utf-8",
    )
    calls = []
    monkeypatch.setattr(capture_probe, "OUT_BASE", str(tmp_path))
    monkeypatch.setattr(capture_probe, "_refresh_field_evidence_coverage", lambda *_args: None)
    monkeypatch.setattr(capture_probe, "load_pool", lambda: [{"code": "600000"}])
    monkeypatch.setattr(
        capture_probe,
        "build_collectors",
        lambda: {
            "push2": lambda _pool: calls.append("push2") or {},
            "zhb": lambda _pool: calls.append("zhb") or {"stocks": {}},
            "em_kline_f61": lambda _pool, *, data_date: calls.append(f"em_kline_f61:{data_date}")
            or {"stocks": {}},
            "future_source": lambda _pool: calls.append("future_source") or {"value": 1},
        },
    )
    monkeypatch.setattr(sys, "argv", ["capture_field_probe.py", "--date", "20260929"])
    monkeypatch.setattr(
        capture_probe, "_validate_capture_data_date", lambda *_args: (date(2026, 9, 29), "trading")
    )
    monkeypatch.setattr(capture_probe, "_is_closed_phase_now", lambda *_args: True)
    monkeypatch.setattr(capture_probe, "_capture_market_phase", lambda *_args: "closed")
    monkeypatch.setattr(capture_probe, "is_market_capture_blocked", lambda *_args: False)
    monkeypatch.setattr(capture_probe, "_last_trading_day_str", lambda: "20260929")
    monkeypatch.setattr(capture_probe, "_zhb_collection_policy", lambda *_args: "defer")

    axdata_validation = ModuleType("axdata_daily_validation")
    axdata_validation.run_axdata_daily_validation = lambda **_kwargs: {"status": "not_eligible"}
    monkeypatch.setitem(sys.modules, "axdata_daily_validation", axdata_validation)
    monkeypatch.setitem(sys.modules, "scripts.axdata_daily_validation", axdata_validation)
    levistock_validation = ModuleType("levistock_daily_validation")
    levistock_validation.run_levistock_daily_validation = lambda **_kwargs: {
        "status": "not_eligible",
        "methods": {},
        "network_requests_added": 0,
    }
    monkeypatch.setitem(sys.modules, "levistock_daily_validation", levistock_validation)
    monkeypatch.setitem(sys.modules, "scripts.levistock_daily_validation", levistock_validation)

    capture_probe.main()

    assert calls == ["em_kline_f61:20260929", "future_source"]
    assert (out_dir / "raw_push2.json").read_text(encoding="utf-8") == push2_raw
    assert (out_dir / "raw_future_source.json").is_file()
    saved_meta = json.loads((out_dir / "meta.json").read_text(encoding="utf-8"))
    assert saved_meta["collection_mode"] == "missing_source_supplement"
    assert saved_meta["supplemented_sources"] == ["em_kline_f61", "future_source"]
    assert saved_meta["sources"]["push2"]["status"] == "ok"
    assert saved_meta["sources"]["push2"]["source_capture_date"] == "20260929"
    assert saved_meta["sources"]["push2"]["source_capture_date_origin"] == "legacy_global_metadata"
    assert "source_capture_started_at" not in saved_meta["sources"]["push2"]


@pytest.mark.parametrize("selected_only", [False, True], ids=["missing-source", "only-source"])
def test_failed_source_refresh_preserves_better_existing_raw_snapshot(
    tmp_path, monkeypatch, selected_only
):
    monkeypatch.setattr(capture_probe, "_beijing_now", lambda: datetime(2026, 9, 29, 16))
    from types import ModuleType

    out_dir = tmp_path / "20260929"
    out_dir.mkdir()
    prior_raw = json.dumps(
        {"stocks": {"600000": {"data": {"f1": "previous-success"}}}, "scheme": "em.stock_get"}
    )
    (out_dir / "raw_push2.json").write_text(prior_raw, encoding="utf-8")
    (out_dir / "meta.json").write_text(
        '{"date":"20260929","data_date":"20260929","market_phase":"closed",'
        '"capture_date":"20260930","run_date":"20260930",'
        '"run_datetime":"2026-09-30 00:12:00",'
        '"sources":{"push2":{"ok":false,"status":"partial",'
        '"source_capture_date":"20260930",'
        '"source_capture_started_at":"2026-09-30 00:11:00",'
        '"data_market_phase":"closed"}}}',
        encoding="utf-8",
    )
    monkeypatch.setattr(capture_probe, "OUT_BASE", str(tmp_path))
    monkeypatch.setattr(capture_probe, "_refresh_field_evidence_coverage", lambda *_args: None)
    monkeypatch.setattr(capture_probe, "load_pool", lambda: [{"code": "600000"}])
    monkeypatch.setattr(
        capture_probe,
        "build_collectors",
        lambda: {"push2": lambda _pool: {"stocks": {"600000": {"__error__": "ip_banned"}}}},
    )
    monkeypatch.setattr(capture_probe, "_source_required_paths", lambda *_args: None)
    argv = ["capture_field_probe.py", "--date", "20260929"]
    if selected_only:
        argv.extend(["--only", "push2"])
    monkeypatch.setattr(sys, "argv", argv)
    monkeypatch.setattr(
        capture_probe, "_validate_capture_data_date", lambda *_args: (date(2026, 9, 29), "trading")
    )
    monkeypatch.setattr(capture_probe, "_is_closed_phase_now", lambda *_args: True)
    monkeypatch.setattr(capture_probe, "_capture_market_phase", lambda *_args: "closed")
    monkeypatch.setattr(capture_probe, "is_market_capture_blocked", lambda *_args: False)
    monkeypatch.setattr(capture_probe, "_last_trading_day_str", lambda: "20260929")
    monkeypatch.setattr(capture_probe, "_zhb_collection_policy", lambda *_args: "defer")

    axdata_validation = ModuleType("axdata_daily_validation")
    axdata_validation.run_axdata_daily_validation = lambda **_kwargs: {"status": "not_eligible"}
    monkeypatch.setitem(sys.modules, "axdata_daily_validation", axdata_validation)
    monkeypatch.setitem(sys.modules, "scripts.axdata_daily_validation", axdata_validation)
    levistock_validation = ModuleType("levistock_daily_validation")
    levistock_validation.run_levistock_daily_validation = lambda **_kwargs: {
        "status": "not_eligible",
        "methods": {},
        "network_requests_added": 0,
    }
    monkeypatch.setitem(sys.modules, "levistock_daily_validation", levistock_validation)
    monkeypatch.setitem(sys.modules, "scripts.levistock_daily_validation", levistock_validation)

    capture_probe.main()

    assert (out_dir / "raw_push2.json").read_text(encoding="utf-8") == prior_raw
    saved_meta = json.loads((out_dir / "meta.json").read_text(encoding="utf-8"))
    entry = saved_meta["sources"]["push2"]
    assert entry["ok"] is False
    assert entry["status"] == "failed"
    assert entry["previous_probe_snapshot_preserved"] is True
    assert entry["source_capture_date"] == "20260930"
    assert entry["preserved_snapshot"]["status"] == "partial"
    assert entry["last_attempt"]["status"] == "failed"


def test_only_selection_reruns_a_complete_existing_source(tmp_path, monkeypatch):
    monkeypatch.setattr(capture_probe, "_beijing_now", lambda: datetime(2026, 9, 29, 16))
    out_dir = tmp_path / "20260929"
    out_dir.mkdir()
    (out_dir / "raw_push2.json").write_text(
        '{"stocks":{"600000":{"data":{"f1":"old"}}},"scheme":"em.stock_get"}',
        encoding="utf-8",
    )
    (out_dir / "meta.json").write_text(
        '{"date":"20260929","data_date":"20260929","market_phase":"closed",'
        '"sources":{"push2":{"ok":true,"status":"ok"}}}',
        encoding="utf-8",
    )
    calls = []
    coverage_calls = []

    monkeypatch.setattr(capture_probe, "OUT_BASE", str(tmp_path))
    monkeypatch.setattr(
        capture_probe,
        "_refresh_field_evidence_coverage",
        lambda path, metadata: coverage_calls.append((path, metadata.get("data_date"))),
    )
    monkeypatch.setattr(capture_probe, "load_pool", lambda: [{"code": "600000"}])
    monkeypatch.setattr(
        sys,
        "argv",
        ["capture_field_probe.py", "--date", "20260929", "--only", "push2"],
    )
    monkeypatch.setattr(
        capture_probe, "_validate_capture_data_date", lambda *_args: (date(2026, 9, 29), "trading")
    )
    monkeypatch.setattr(capture_probe, "_is_closed_phase_now", lambda *_args: True)
    monkeypatch.setattr(capture_probe, "_capture_market_phase", lambda *_args: "closed")
    monkeypatch.setattr(capture_probe, "is_market_capture_blocked", lambda *_args: False)
    monkeypatch.setattr(capture_probe, "_last_trading_day_str", lambda: "20260929")
    axdata_validation = ModuleType("axdata_daily_validation")
    axdata_validation.run_axdata_daily_validation = lambda **_kwargs: {"status": "not_eligible"}
    monkeypatch.setitem(sys.modules, "axdata_daily_validation", axdata_validation)
    monkeypatch.setitem(sys.modules, "scripts.axdata_daily_validation", axdata_validation)

    def fake_push2(pool):
        calls.append([item["code"] for item in pool])
        return {"as_of_date": "20260929", "stocks": {"600000": {"data": {"f1": "new"}}}}

    monkeypatch.setattr(capture_probe, "collect_push2", fake_push2)
    capture_probe.main()

    assert calls == [["600000"]]
    assert coverage_calls == [(str(out_dir), "20260929")]
    raw = json.loads((out_dir / "raw_push2.json").read_text(encoding="utf-8"))
    assert raw["stocks"]["600000"]["data"]["f1"] == "new"


def test_field_evidence_coverage_hook_is_fail_open_and_does_not_change_dates_or_raw(
    tmp_path, monkeypatch
):
    from types import ModuleType

    out_dir = tmp_path / "20261014"
    out_dir.mkdir()
    raw_path = out_dir / "raw_push2.json"
    raw_path.write_text('{"scheme":"em.stock_get","stocks":{}}', encoding="utf-8")
    calls = []
    coverage_module = ModuleType("field_evidence_coverage")

    def fake_refresh(path, metadata, *, data_dir):
        calls.append((path, metadata["data_date"], data_dir))
        return {"status": "ok", "pending_source_fields": 10, "targets_observed": 2}

    coverage_module.refresh_daily_coverage = fake_refresh
    monkeypatch.setitem(sys.modules, "field_evidence_coverage", coverage_module)
    monkeypatch.setattr(capture_probe, "OUT_BASE", str(tmp_path))
    snapshot_meta = {"data_date": "20261014", "source_as_of_dates": {"push2": "20261014"}}

    capture_probe._refresh_field_evidence_coverage(str(out_dir), snapshot_meta)

    assert calls == [(str(out_dir), "20261014", str(tmp_path))]
    assert snapshot_meta["data_date"] == "20261014"
    assert snapshot_meta["source_as_of_dates"] == {"push2": "20261014"}
    assert snapshot_meta["field_evidence_coverage"]["status"] == "ok"
    assert raw_path.read_text(encoding="utf-8") == '{"scheme":"em.stock_get","stocks":{}}'
    saved_meta = json.loads((out_dir / "meta.json").read_text(encoding="utf-8"))
    assert saved_meta["field_evidence_coverage"]["pending_source_fields"] == 10


def test_field_evidence_coverage_failure_does_not_abort_capture(tmp_path, monkeypatch):
    from types import ModuleType

    out_dir = tmp_path / "20261014"
    out_dir.mkdir()
    raw_path = out_dir / "raw_push2.json"
    raw_path.write_text('{"stocks":{}}', encoding="utf-8")
    coverage_module = ModuleType("field_evidence_coverage")

    def fail_refresh(*_args, **_kwargs):
        raise OSError("offline index unavailable")

    coverage_module.refresh_daily_coverage = fail_refresh
    monkeypatch.setitem(sys.modules, "field_evidence_coverage", coverage_module)
    capture_probe._refresh_field_evidence_coverage(str(out_dir), {"data_date": "20261014"})

    assert raw_path.read_text(encoding="utf-8") == '{"stocks":{}}'
    saved_meta = json.loads((out_dir / "meta.json").read_text(encoding="utf-8"))
    assert saved_meta["field_evidence_coverage"]["status"] == "failed_open"
    assert "offline index unavailable" in saved_meta["field_evidence_coverage"]["reason"]


def test_network_failure_diagnostics_redact_query_parameters(monkeypatch):
    monkeypatch.setattr(sc_network, "_EM_BANNED_UNTIL", {})
    monkeypatch.setattr(sc_network, "_load_banned_file", lambda: {})
    monkeypatch.setattr(sc_network, "_record_em_disconnect", lambda _domain: None)
    monkeypatch.setattr(sc_network, "_HAS_FAULT_TOLERANCE", False)

    class FailingSession:
        def get(self, *_args, **_kwargs):
            raise sc_network.requests.exceptions.ConnectionError(
                "RemoteDisconnected at /quote?ut=secret-token"
            )

    monkeypatch.setattr(sc_network, "_HTTP_SESSION", FailingSession())
    monkeypatch.setattr(sc_network, "_resolve_host_with_timeout", lambda _domain: None)
    monkeypatch.setattr(sc_network, "_em_wait_process_interval", lambda _domain=None: None)
    detail = {}

    response = sc_network._do_request(
        "https://push2delay.eastmoney.com/quote?ut=secret-token",
        params=None,
        headers=None,
        timeout=1,
        max_retries=1,
        data=None,
        method="GET",
        verify=True,
        error_out=detail,
    )

    assert response is None
    assert detail["kind"] == "connection_error"
    assert detail["error_type"] == "ConnectionError"
    assert "secret-token" not in str(detail)


def test_network_diagnostics_are_opt_in_for_http_error_responses(monkeypatch):
    monkeypatch.setattr(sc_network, "_EM_BANNED_UNTIL", {})
    monkeypatch.setattr(sc_network, "_load_banned_file", lambda: {})
    monkeypatch.setattr(sc_network, "_HAS_FAULT_TOLERANCE", False)
    response = SimpleNamespace(status_code=503, headers={})

    class FailingSession:
        def get(self, *_args, **_kwargs):
            return response

    monkeypatch.setattr(sc_network, "_HTTP_SESSION", FailingSession())
    monkeypatch.setattr(sc_network, "_resolve_host_with_timeout", lambda _domain: None)
    monkeypatch.setattr(sc_network, "_em_wait_process_interval", lambda _domain=None: None)
    detail = {}

    diagnosed = sc_network._do_request(
        "https://push2delay.eastmoney.com/quote",
        params=None,
        headers=None,
        timeout=1,
        max_retries=1,
        data=None,
        method="GET",
        verify=True,
        error_out=detail,
    )
    legacy = sc_network._do_request(
        "https://push2delay.eastmoney.com/quote",
        params=None,
        headers=None,
        timeout=1,
        max_retries=1,
        data=None,
        method="GET",
        verify=True,
    )

    assert diagnosed is None
    assert detail["kind"] == "http_error"
    assert detail["status_code"] == 503
    assert legacy is response


def test_network_stream_option_reaches_requests_session(monkeypatch):
    captured = {}
    response = SimpleNamespace(status_code=200, headers={})

    class StreamingSession:
        def get(self, _url, **kwargs):
            captured.update(kwargs)
            return response

    monkeypatch.setattr(sc_network, "_HTTP_SESSION", StreamingSession())
    monkeypatch.setattr(sc_network, "_resolve_host_with_timeout", lambda _domain: None)
    monkeypatch.setattr(sc_network, "_em_wait_process_interval", lambda _domain=None: None)

    result = sc_network._do_request(
        "https://stock.gtimg.cn/data/index.php",
        params=None,
        headers=None,
        timeout=(5, 15),
        max_retries=1,
        data=None,
        method="GET",
        verify=True,
        stream=True,
    )

    assert result is response
    assert captured["stream"] is True
    assert captured["timeout"] == (5, 15)


def test_streamed_http_error_closes_response(monkeypatch):
    closed = []
    response = SimpleNamespace(status_code=503, headers={}, close=lambda: closed.append(True))
    detail = {}

    class StreamingSession:
        def get(self, _url, **_kwargs):
            return response

    monkeypatch.setattr(sc_network, "_HTTP_SESSION", StreamingSession())
    monkeypatch.setattr(sc_network, "_resolve_host_with_timeout", lambda _domain: None)
    monkeypatch.setattr(sc_network, "_em_wait_process_interval", lambda _domain=None: None)

    result = sc_network._do_request(
        "https://stock.gtimg.cn/data/index.php",
        params=None,
        headers=None,
        timeout=(5, 15),
        max_retries=1,
        data=None,
        method="GET",
        verify=True,
        error_out=detail,
        stream=True,
    )

    assert result is None
    assert closed == [True]
    assert detail["status_code"] == 503


def test_non_eastmoney_403_does_not_touch_eastmoney_ban_counter(monkeypatch):
    response = SimpleNamespace(status_code=403, headers={})

    class DeniedSession:
        def get(self, _url, **_kwargs):
            return response

    monkeypatch.setattr(sc_network, "_HTTP_SESSION", DeniedSession())
    monkeypatch.setattr(sc_network, "_resolve_host_with_timeout", lambda _domain: None)
    monkeypatch.setattr(sc_network, "_em_wait_process_interval", lambda _domain=None: None)
    monkeypatch.setattr(sc_network, "_HAS_FAULT_TOLERANCE", False)
    monkeypatch.setattr(sc_network, "_CONSECUTIVE_403", {})
    detail = {}

    result = sc_network._do_request(
        "https://stock.gtimg.cn/data/index.php",
        params=None,
        headers=None,
        timeout=1,
        max_retries=1,
        data=None,
        method="GET",
        verify=True,
        error_out=detail,
    )

    assert result is None
    assert detail["kind"] == "http_403"
    assert sc_network._CONSECUTIVE_403 == {}


@pytest.mark.parametrize("status", [403, 567])
def test_eastmoney_explicit_rejection_stops_and_preserves_retry_after(monkeypatch, status):
    calls = []
    bans = []

    class DeniedSession:
        def get(self, url, **kwargs):
            calls.append(url)
            return SimpleNamespace(status_code=status, headers={"Retry-After": "120"})

    monkeypatch.setattr(sc_network, "_HTTP_SESSION", DeniedSession())
    monkeypatch.setattr(sc_network, "_resolve_host_with_timeout", lambda _domain: None)
    monkeypatch.setattr(sc_network, "_em_wait_process_interval", lambda _domain=None: None)
    monkeypatch.setattr(sc_network, "_em_wait_disconnect_recovery", lambda _domain: False)
    monkeypatch.setattr(sc_network, "_HAS_FAULT_TOLERANCE", False)
    monkeypatch.setattr(sc_network, "_record_em_403", lambda _domain: 1)
    monkeypatch.setattr(sc_network, "_mark_em_banned", lambda *args, **kwargs: bans.append(kwargs))
    detail = {}
    result = sc_network._do_request(
        "https://push2delay.eastmoney.com/api/qt/stock/get",
        params=None,
        headers=None,
        timeout=1,
        max_retries=3,
        data=None,
        method="GET",
        verify=True,
        error_out=detail,
    )
    assert result is None
    assert len(calls) == 1
    assert detail["status_code"] == status
    assert bans[0]["reason"] == f"http_{status}"
    assert bans[0]["retry_after"] == "120"


def test_quick_request_reports_preexisting_ban_without_request(monkeypatch):
    monkeypatch.setattr(sc_network, "_em_is_banned", lambda _domain: True)
    detail = {"stale": "previous request"}

    response = sc_network._quick_request(
        "https://push2delay.eastmoney.com/api/qt/stock/get?ut=secret-token",
        error_out=detail,
    )

    assert response is None
    assert detail["kind"] == "provider_cooldown"
    assert detail["domain"] == "push2delay.eastmoney.com"
    assert "stale" not in detail
    assert "secret-token" not in str(detail)


def test_em_get_ban_short_circuit_does_not_use_optional_request_details(monkeypatch):
    monkeypatch.setattr(sc_network, "_em_is_banned", lambda _domain: True)

    assert sc_network.em_get("https://push2.eastmoney.com/api/quote") is None


def test_baostock_fallback_uses_public_login_signature(monkeypatch):
    class FakeRows:
        error_code = "0"

        def __init__(self):
            self._read = False

        def next(self):
            if self._read:
                return False
            self._read = True
            return True

        def get_row_data(self):
            return ["sh.600001", "ST Sample"]

    fake_baostock = ModuleType("baostock")
    fake_baostock.login = lambda: SimpleNamespace(error_code="0", error_msg="success")
    fake_baostock.query_stock_basic = lambda: FakeRows()
    fake_baostock.logout = lambda: None
    monkeypatch.setitem(sys.modules, "baostock", fake_baostock)

    result = _st_list._st_list_baostock()

    assert result == [
        {
            "code": "600001",
            "market": "sh",
            "name": "ST Sample",
            "st_type": "ST",
            "price": None,
            "pct_change": None,
        }
    ]


def test_st_list_route_provenance_records_baostock_fallback(monkeypatch):
    fallback_rows = [
        {
            "code": "600001",
            "market": "sh",
            "name": "ST Sample",
            "st_type": "ST",
            "price": None,
            "pct_change": None,
        }
    ]

    def fake_em_clist(fs, _fields):
        if fs == "m:0+f:4,m:1+f:4":
            raise RuntimeError("primary route unavailable")
        return [], "https://push2delay.eastmoney.com/api/qt/clist/get"

    monkeypatch.setattr(_st_list, "_em_clist_all", fake_em_clist)
    monkeypatch.setattr(_st_list, "_st_list_baostock", lambda: fallback_rows)

    rows, provenance = _st_list.st_stock_list_with_provenance()

    assert rows == fallback_rows
    assert provenance["routes"]["shsz"] == {
        "provider": "baostock",
        "interface": "query_stock_basic",
        "status": "fallback_used",
        "record_count": 1,
        "primary_attempt": {
            "provider": "eastmoney",
            "interface": "clist/get",
            "status": "failed",
            "failure_type": "RuntimeError",
        },
    }
    assert provenance["routes"]["bj"]["provider"] == "eastmoney"
    assert provenance["routes"]["bj"]["status"] == "ok"
    assert "f2" in provenance["field_lineage"]["price"]
    assert "f3" in provenance["field_lineage"]["pct_change"]


def test_collect_st_list_persists_provider_provenance(monkeypatch):
    from scripts.capture_context_collectors import collect_st_list

    rows = [{"code": "600001", "st_type": "ST"}]
    provenance = {"schema_version": 1, "routes": {"shsz": {"provider": "baostock"}}}
    monkeypatch.setattr(
        sc_datasource,
        "st_stock_list_with_provenance",
        lambda: (rows, provenance),
    )

    result = collect_st_list([])

    assert result == {
        "st_list": rows,
        "__source_meta__": {"source_provenance": provenance},
    }
    assert capture_probe._source_provenance_entry(result) == {"source_provenance": provenance}


def test_preserved_snapshot_keeps_only_its_existing_source_provenance():
    previous_provenance = {"routes": {"shsz": {"provider": "baostock"}}}
    failed_attempt = {
        "__source_meta__": {"source_provenance": {"routes": {"shsz": {"provider": "eastmoney"}}}}
    }

    assert capture_probe._source_provenance_entry(
        failed_attempt,
        previous_entry={"source_provenance": previous_provenance},
        preserve_previous_snapshot=True,
    ) == {"source_provenance": previous_provenance}
    assert (
        capture_probe._source_provenance_entry(
            failed_attempt,
            previous_entry={},
            preserve_previous_snapshot=True,
        )
        == {}
    )


def test_kph_history_date_uses_trading_calendar_and_stays_before_today(monkeypatch):
    from stock_common import stock_calendar

    trading_days = {date(2026, 9, 28)}
    monkeypatch.setattr(
        stock_calendar,
        "is_trading_day",
        lambda candidate: candidate in trading_days,
    )

    assert capture_probe._kph_history_trade_date("20260930", today=date(2026, 9, 30)) == date(
        2026, 9, 28
    )
    with pytest.raises(ValueError, match="future"):
        capture_probe._kph_history_trade_date("20261001", today=date(2026, 9, 30))


def test_collect_kpl_detail_preserves_all_source_fields_and_row_identity(monkeypatch):
    rows_by_pid_type = {
        1: [
            {
                "code": "600000",
                "name": "浦发银行",
                "zt_time": 1790645140,
                "seal_amount": 12.0,
                "max_seal": 34.0,
                "main_inflow": 56.0,
                "amount": 78.0,
                "turnover_real": 0.37,
                "reason": "文字概念",
                "ready": False,
                "break_times": ["09:32:45", "09:33:15"],
                "detail": {"source_flag": "raw"},
            }
        ],
        2: [{"code": "000001", "name": "平安银行", "zt_time": 1790645140, "reason": "二板"}],
        3: [{"code": "600000", "name": "浦发银行", "zt_time": 1790645140, "reason": "重复接口行"}],
    }
    calls = []

    def fake_kpl_detail(pid_type=1, capture_raw=False):
        calls.append(pid_type)
        return rows_by_pid_type.get(pid_type, [])

    monkeypatch.setattr(stock_common, "get_kpl_limit_up_detail", fake_kpl_detail)

    result = capture_probe.collect_kpl_detail("20260929")

    assert calls == [1, 2, 3, 4, 5]
    assert result["trade_date"] == "2026-09-29"
    assert result["capture_date"] == "2026-09-29"
    assert result["pid_type_counts"] == {"1": 1, "2": 1, "3": 1, "4": 0, "5": 0}
    assert result["row_count"] == 2
    assert result["raw_row_count"] == 3
    assert result["duplicate_row_count"] == 1
    assert result["duplicate_rows"][0]["symbol"] == "600000"
    assert result["duplicate_rows"][0]["fields"]["__identity__"]["pid_type"] == 3
    assert result["stocks"]["600000"] == {
        "name": "浦发银行",
        "zt_time": 1790645140,
        "seal_amount": 12.0,
        "max_seal": 34.0,
        "main_inflow": 56.0,
        "amount": 78.0,
        "turnover_real": 0.37,
        "reason": "文字概念",
        "ready": False,
        "break_times": ["09:32:45", "09:33:15"],
        "detail": {"source_flag": "raw"},
        "__identity__": {"code": "600000", "pid_type": 1},
    }
    assert result["stocks"]["000001"]["__identity__"] == {
        "code": "000001",
        "pid_type": 2,
    }


def test_collect_kph_history_preserves_all_source_fields_and_separates_identity(monkeypatch):
    from stock_common import sc_datasource

    monkeypatch.setattr(
        capture_probe,
        "_kph_history_trade_date",
        lambda _capture_date: date(2026, 9, 29),
    )
    calls = []

    def fake_records(trade_date):
        calls.append(trade_date)
        return [
            {
                "trade_date": "20260929",
                "symbol": "920779",
                "instrument_id": "920779.SH",
                "exchange": "SSE",
                "name": "示例证券",
                "limit_time": 1790645140,
                "seal_amount": 100.0,
                "seal_money": 200.0,
                "net_inflow": 300.0,
                "turnover": 400.0,
                "turnover_rate": 0.5,
                "future_numeric_candidate": 12.5,
                "reason": "文本原因",
            }
        ], {
            "page_size": 50,
            "pages_fetched": 1,
            "returned_rows": 1,
            "complete": True,
        }

    monkeypatch.setattr(sc_datasource, "get_kph_limit_up_history", fake_records)
    result = capture_probe.collect_kph_history("20260929")

    assert calls == ["2026-09-29"]
    assert result["trade_date"] == "2026-09-29"
    assert result["pagination"]["complete"] is True
    assert result["stocks"]["920779"] == {
        "limit_time": 1790645140,
        "seal_amount": 100.0,
        "seal_money": 200.0,
        "net_inflow": 300.0,
        "turnover": 400.0,
        "turnover_rate": 0.5,
        "future_numeric_candidate": 12.5,
        "name": "示例证券",
        "reason": "文本原因",
        "__identity__": {
            "trade_date": "20260929",
            "symbol": "920779",
            "instrument_id": "920779.SH",
            "exchange": "SSE",
        },
    }
    assert result["identity_observations"] == [
        "920779: reported_exchange=SSE; reported_instrument_id=920779.SH"
    ]
    assert any("as Shanghai" in warning for warning in result["warnings"])


def test_kph_ladder_rate_limit_skips_history_request(monkeypatch):
    from stock_common import sc_datasource

    monkeypatch.setattr(
        capture_probe,
        "_kph_history_trade_date",
        lambda _capture_date: date(2026, 9, 29),
    )
    monkeypatch.setattr(
        sc_datasource,
        "get_kph_limit_up_history",
        lambda *_args, **_kwargs: pytest.fail("request must be skipped after 429"),
    )

    result = capture_probe.collect_kph_history(
        "20260929",
        prior_market_sources={
            "kph_limit_ladder": {"__error__": "HTTP Error 429: Too Many Requests"}
        },
    )

    assert result["__skipped__"].startswith("KPH history skipped")
    assert result["stocks"] == {}


def _stub_market_capture_dependencies(monkeypatch):
    monkeypatch.setattr(capture_probe, "_last_completed_trading_day", lambda: date(2026, 11, 6))
    monkeypatch.setattr(stock_common, "get_cls_market_emotion", lambda: {})
    monkeypatch.setattr(stock_common, "get_kph_limit_ladder", lambda *_args: [])
    monkeypatch.setattr(stock_common, "get_stock_changes", lambda _code: [])
    monkeypatch.setattr(stock_common, "get_kpl_market_sentiment", lambda **_kwargs: {"strong": 1})
    monkeypatch.setattr(stock_common, "get_kpl_up_down", lambda **_kwargs: {"rise_num": 1})
    monkeypatch.setattr(stock_common, "get_kpl_broken_ratio", lambda **_kwargs: {"zt": 1})
    monkeypatch.setattr(
        stock_common, "get_kpl_plate_strength", lambda **_kwargs: [{"code": "BK0001"}]
    )


def test_market_source_strength_uses_latest_completed_trading_day(monkeypatch):
    _stub_market_capture_dependencies(monkeypatch)
    requested_dates = []
    monkeypatch.setattr(
        stock_common,
        "get_kpl_plate_strength",
        lambda **kwargs: requested_dates.append(kwargs.get("date")) or [{"code": "BK0001"}],
    )

    capture_probe.collect_market_sources([], include_kpl_detail=False)

    assert requested_dates == ["2026-11-06"]


def test_market_source_strength_records_validated_response_date(monkeypatch):
    _stub_market_capture_dependencies(monkeypatch)

    def collect_strength(**kwargs):
        kwargs["date_evidence_out"].update(
            {
                "requested_date": kwargs["date"],
                "response_day": [kwargs["date"]],
            }
        )
        return [{"code": "BK0001", "strength": 1.0}]

    monkeypatch.setattr(stock_common, "get_kpl_plate_strength", collect_strength)

    result = capture_probe.collect_market_sources(
        [], trade_date="20261106", include_kpl_detail=False
    )

    source_meta = result["__source_meta__"]["kpl_plate_strength"]
    assert source_meta["requested_trade_date"] == "2026-11-06"
    assert source_meta["response_day"] == ["2026-11-06"]
    assert source_meta["source_as_of_date"] == "2026-11-06"
    assert source_meta["collision_eligible"] is False
    assert "Type=5" in source_meta["collision_exclusion_reason"]
    unit = result["__capture_units__"]["market_sources.kpl_plate_strength"]
    assert unit["requested_data_date"] == "2026-11-06"
    assert unit["source_as_of_date"] == "2026-11-06"
    assert unit["source_as_of_date_basis"] == "validated_response.Day"


def test_market_source_strength_refuses_live_fallback_without_valid_trading_date(monkeypatch):
    _stub_market_capture_dependencies(monkeypatch)
    calls = []
    monkeypatch.setattr(
        stock_common,
        "get_kpl_plate_strength",
        lambda **kwargs: calls.append(kwargs) or [{"code": "BK0001"}],
    )

    result = capture_probe.collect_market_sources(
        [], trade_date="not-a-date", include_kpl_detail=False
    )

    assert calls == []
    assert "historical date selection failed" in result["kpl_plate_strength"]["__error__"]


def test_market_sources_derives_plate_top_from_the_single_matrix_request(monkeypatch):
    _stub_market_capture_dependencies(monkeypatch)
    calls = []
    matrix = {
        "dates": ["2026-11-06"],
        "source": "kaipan",
        "plates": [
            {
                "rank": 1,
                "cells": [
                    {
                        "date": "2026-11-06",
                        "code": "801001",
                        "name": "测试板块",
                        "value": "3.2",
                        "color": "red",
                    }
                ],
            }
        ],
    }

    def get_matrix(**kwargs):
        calls.append(kwargs)
        return matrix

    monkeypatch.setattr(stock_common, "get_plate_rotation_matrix", get_matrix)
    monkeypatch.setattr(
        stock_common,
        "get_plate_rotation_top",
        lambda: pytest.fail("top rows must be derived from the captured matrix"),
    )

    result = capture_probe.collect_market_sources([], include_kpl_detail=False)

    assert calls == [{"source": "kaipan", "days": 20, "top_n": 30}]
    assert result["plate_rotation_top"] == [
        {
            "rank": 1,
            "code": "801001",
            "name": "测试板块",
            "value": "3.2",
            "color": "red",
        }
    ]


def test_market_sources_preserves_plate_rotation_error_instead_of_empty_success(monkeypatch):
    _stub_market_capture_dependencies(monkeypatch)
    calls = []

    def fail_matrix(**kwargs):
        calls.append(kwargs)
        raise RuntimeError("CERTIFICATE_VERIFY_FAILED")

    monkeypatch.setattr(stock_common, "get_plate_rotation_matrix", fail_matrix)
    monkeypatch.setattr(
        stock_common,
        "get_plate_rotation_top",
        lambda: pytest.fail("top rows must not issue a second request"),
    )

    result = capture_probe.collect_market_sources([], include_kpl_detail=False)

    assert calls == [{"source": "kaipan", "days": 20, "top_n": 30}]
    assert "CERTIFICATE_VERIFY_FAILED" in result["plate_rotation_matrix"]["__error__"]
    assert result["plate_rotation_top"] == result["plate_rotation_matrix"]


def test_market_sources_can_omit_kpl_detail_when_collected_separately(monkeypatch):
    monkeypatch.setattr(stock_common, "get_cls_market_emotion", lambda: {})
    monkeypatch.setattr(stock_common, "get_kph_limit_ladder", lambda *_args: [])
    monkeypatch.setattr(stock_common, "get_stock_changes", lambda _code: [])
    monkeypatch.setattr(stock_common, "get_kpl_market_sentiment", lambda **_kwargs: {"strong": 1})
    monkeypatch.setattr(stock_common, "get_kpl_up_down", lambda **_kwargs: {"rise_num": 1})
    monkeypatch.setattr(
        stock_common,
        "get_kpl_limit_up_detail",
        lambda **_kwargs: pytest.fail("KPL detail must be requested only by its own collector"),
    )
    monkeypatch.setattr(stock_common, "get_kpl_broken_ratio", lambda **_kwargs: {"zt": 1})
    monkeypatch.setattr(
        stock_common, "get_kpl_plate_strength", lambda **_kwargs: [{"code": "BK0001"}]
    )
    monkeypatch.setattr(stock_common, "get_plate_rotation_matrix", _fake_plate_rotation_matrix)
    monkeypatch.setattr(stock_common, "get_plate_rotation_top", lambda: [])

    result = capture_probe.collect_market_sources([], include_kpl_detail=False)

    assert "kpl_limit_up_detail" not in result


def test_axdata_public_adapter_is_read_only_single_call_and_validates_records(monkeypatch):
    import axdata_core
    from stock_common.sc_datasource import get_axdata_records

    calls = []

    def fake_request(interface, **kwargs):
        calls.append((interface, kwargs))
        return SimpleNamespace(records=[{"symbol": "600000"}])

    monkeypatch.setattr(axdata_core, "request_interface", fake_request)
    assert get_axdata_records("kph_limit_up_history", params={"trade_date": "2026-09-29"}) == [
        {"symbol": "600000"}
    ]
    assert calls == [
        (
            "kph_limit_up_history",
            {
                "params": {"trade_date": "2026-09-29"},
                "fields": None,
                "persist": False,
                "adapter": None,
            },
        )
    ]

    provider_adapter = object()
    assert get_axdata_records(
        "kph_limit_up_history",
        params={"trade_date": "2026-09-29"},
        adapter=provider_adapter,
    ) == [{"symbol": "600000"}]
    assert calls[-1][1]["adapter"] is provider_adapter

    monkeypatch.setattr(
        axdata_core,
        "request_interface",
        lambda *_args, **_kwargs: SimpleNamespace(records=None),
    )
    with pytest.raises(TypeError, match="records must be a list"):
        get_axdata_records("kph_limit_up_history", params={"trade_date": "2026-09-29"})


def test_closed_snapshot_validation_refresh_reuses_raw_without_relabeling_mixed_date(
    tmp_path, monkeypatch
):
    output = tmp_path / "20261009"
    output.mkdir()
    market_data = {
        "cls_market_emotion": {"emotion_index": 1},
        "kph_limit_ladder": [{"trade_date": "2026-10-09", "code": "600519"}],
    }
    (output / "raw_market_sources.json").write_text(json.dumps(market_data), encoding="utf-8")
    calls = {}

    def fake_axdata(**kwargs):
        calls["axdata"] = kwargs
        return {"status": "already_recorded"}

    def fake_candidate(**kwargs):
        calls["candidate"] = kwargs
        return {
            "status": "observed",
            "candidate_id": "cls_sector_industry",
            "provider_family": "cls",
            "request_count": 1,
            "payload": {"field": 1},
        }

    def fake_levistock_validation(**kwargs):
        calls["levistock_validation"] = kwargs
        return {"status": "partial", "network_requests_added": 0}

    axdata_module = ModuleType("axdata_daily_validation")
    axdata_module.run_axdata_daily_validation = fake_axdata
    probe_module = ModuleType("levistock_daily_probe")
    probe_module.run_levistock_daily_probe = fake_candidate
    validation_module = ModuleType("levistock_daily_validation")
    validation_module.run_levistock_daily_validation = fake_levistock_validation
    monkeypatch.setitem(sys.modules, "axdata_daily_validation", axdata_module)
    monkeypatch.setitem(sys.modules, "levistock_daily_probe", probe_module)
    monkeypatch.setitem(sys.modules, "levistock_daily_validation", validation_module)
    monkeypatch.setattr(capture_probe, "_last_trading_day_str", lambda: "2026-10-09")

    snapshot_meta = {
        "data_date_domain": "mixed",
        "market_phase": "closed",
        "sources": {"market_sources": {"status": "ok"}},
    }
    capture_probe._refresh_closed_snapshot_validations(
        out_dir=str(output),
        data_date="20261009",
        pool=[{"code": "600519"}],
        snapshot_meta=snapshot_meta,
    )

    assert calls["axdata"]["data_date_domain"] == "mixed"
    assert calls["axdata"]["only"] == ""
    assert calls["candidate"]["data_date_domain"] == "trading"
    assert calls["candidate"]["data_market_phase"] == "closed"
    assert calls["candidate"]["market_data"] == market_data
    assert calls["levistock_validation"]["candidate_probe_meta"]["status"] == "observed"
    assert snapshot_meta["levistock_daily_candidate"]["request_count"] == 1
    assert "payload" not in snapshot_meta["levistock_daily_candidate"]
    persisted = json.loads((output / "meta.json").read_text(encoding="utf-8"))
    assert persisted["axdata_validation"]["status"] == "already_recorded"
    assert persisted["levistock_validation"]["status"] == "partial"


def test_ftshare_capture_is_retired_without_network(monkeypatch):
    def fail_if_requested(*_args, **_kwargs):
        raise AssertionError("retired FTShare source must not make network requests")

    monkeypatch.setattr(stock_common, "_quick_request", fail_if_requested)
    result = capture_probe.collect_ftshare([{"code": "600000"}], data_date="20261012")

    assert result["__unwired__"] == "deprecated"
    assert result["registry_name"] == "FTShare"
    assert "private MCP" in result["reason"]


def test_ftshare_rest_is_registered_as_daily_collector(monkeypatch):
    from stock_common import sc_ftshare

    calls = []

    def fake_snapshot(codes, *, data_date):
        calls.append((codes, data_date))
        return {
            "scheme": "ftshare.rest.a_share_quote",
            "as_of_date": "2026-10-20",
            "stocks": {"600000": {"symbol": "600000.SH", "close": "10.5"}},
        }

    monkeypatch.setattr(sc_ftshare, "get_a_share_quote_snapshot", fake_snapshot)
    collectors = capture_probe.build_collectors()
    result = collectors["ftshare_rest"](
        [{"code": "600000"}, {"code": "600000"}, {"code": "000001"}],
        data_date="20261020",
    )

    assert calls == [(["600000", "000001"], "20261020")]
    assert result["registry_name"] == "FTShare REST"
    assert result["scheme"] == "ftshare.rest.a_share_quote"


def test_ftshare_rest_collector_reports_client_errors(monkeypatch):
    from stock_common import sc_ftshare

    def fail(*args, **kwargs):
        raise sc_ftshare.FTShareRateLimitError("HTTP 429; no retry")

    monkeypatch.setattr(sc_ftshare, "get_a_share_quote_snapshot", fail)
    result = capture_probe.collect_ftshare_rest([{"code": "600000"}], data_date="20261020")
    assert result["registry_name"] == "FTShare REST"
    assert result["__error__"] == "HTTP 429; no retry"


def test_ftshare_rest_main_dispatch_passes_selected_data_date(monkeypatch, tmp_path):
    monkeypatch.setattr(capture_probe, "_beijing_now", lambda: datetime(2026, 10, 20, 16))
    import sys

    calls = []

    def fake_collector(pool, *, data_date):
        calls.append((pool, data_date))
        return {
            "scheme": "ftshare.rest.a_share_quote",
            "as_of_date": "2026-10-20",
            "stocks": {"600000": {"symbol": "600000.SH", "close": "10.5"}},
        }

    monkeypatch.setattr(capture_probe, "OUT_BASE", str(tmp_path))
    monkeypatch.setattr(capture_probe, "load_pool", lambda: [{"code": "600000"}])
    monkeypatch.setattr(capture_probe, "build_collectors", lambda: {"ftshare_rest": fake_collector})
    monkeypatch.setattr(
        sys,
        "argv",
        ["capture_field_probe.py", "--date", "20261020", "--only", "ftshare_rest"],
    )

    capture_probe.main()

    assert calls == [([{"code": "600000"}], "20261020")]


def test_tdx_capture_quote_normalization_handles_nullable_wire_values():
    from scripts.capture_field_probe import _normalize_tdx_capture_quote

    assert (
        _normalize_tdx_capture_quote(
            {"price": None, "last_close": None, "pre_close": None, "bid1": None}
        )
        is None
    )

    normalized = _normalize_tdx_capture_quote(
        {
            "price": "101",
            "pre_close": 100,
            "bid1": 100.9,
            "bid1_vol": 10,
            "ask1_vol": 20,
        }
    )

    assert normalized == {
        "price": "101",
        "last_close": 100,
        "bid1": 100.9,
        "bid1_vol": 10,
        "ask1_vol": 20,
        "change_pct": 1.0,
        "change_amt": 1.0,
    }


@pytest.mark.parametrize(
    ("payload", "expected_rejection"),
    [
        ({"stocks": {"600000": {"__error__": "adapter failure"}}}, True),
        ({"stocks": {"600000": {"data": {}}}}, True),
        ({"stocks": {"600000": {"data": {"f1": "stale"}}}, "as_of_date": "20261207"}, True),
        ({"stocks": {"600000": {"data": {"f1": "bad date"}}}, "as_of_date": "INVALID"}, True),
        ({"stocks": {"600000": {"data": {"f1": "missing date"}}}}, True),
        (
            {
                "stocks": {"600000": {"data": {"f2": "different coverage"}}},
                "as_of_date": "20261208",
            },
            True,
        ),
        ({"stocks": {"600000": {"data": {"f1": "new"}}}, "as_of_date": "20261208"}, False),
    ],
)
@pytest.mark.parametrize("use_overwrite", [True, False])
def test_overwrite_preserves_better_raw_and_provenance(
    tmp_path, monkeypatch, payload, expected_rejection, use_overwrite
):
    out_dir = tmp_path / "20261208"
    out_dir.mkdir()
    raw = out_dir / "raw_push2.json"
    meta = out_dir / "meta.json"
    unrelated = out_dir / "raw_sina.json"
    prior_data = '{"stocks":{"600000":{"data":{"f1":"old"}}},"as_of_date":"20261208"}'
    raw.write_text(prior_data, encoding="utf-8")
    unrelated.write_text('{"value":123}', encoding="utf-8")
    previous = {
        "status": "ok",
        "ok": True,
        "as_of_date": "20261208",
        "source_capture_started_at": "2026-12-08 16:00:00",
        "data_market_phase": "closed",
    }
    meta.write_text(
        json.dumps(
            {
                "data_date": "20261208",
                "sources": {"push2": previous, "sina": {"status": "ok", "ok": True}},
                "source_as_of_dates": {"push2": "20261208"},
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(capture_probe, "OUT_BASE", str(tmp_path))
    monkeypatch.setattr(capture_probe, "_refresh_field_evidence_coverage", lambda *_args: None)
    monkeypatch.setattr(capture_probe, "load_pool", lambda: [{"code": "600000"}])
    monkeypatch.setattr(capture_probe, "_source_required_paths", lambda *_args: None)
    monkeypatch.setattr(
        capture_probe, "_beijing_now", lambda: datetime.fromisoformat("2026-12-09T07:02:00+08:00")
    )

    def collect(_pool):
        assert raw.read_text(encoding="utf-8") == prior_data
        assert json.loads(meta.read_text(encoding="utf-8"))["sources"]["push2"] == previous
        return payload

    monkeypatch.setattr(capture_probe, "build_collectors", lambda: {"push2": collect})
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "capture_field_probe.py",
            "--date",
            "20261208",
            "--only",
            "push2",
            *(["--overwrite"] if use_overwrite else []),
        ],
    )
    validation = ModuleType("axdata_daily_validation")
    validation.run_axdata_daily_validation = lambda **_kwargs: {"status": "not_eligible"}
    monkeypatch.setitem(sys.modules, "axdata_daily_validation", validation)

    capture_probe.main()

    assert unrelated.read_text(encoding="utf-8") == '{"value":123}'
    after = json.loads(meta.read_text(encoding="utf-8"))
    assert after["run_datetime"] == "2026-12-09 07:02:00"
    result = after["sources"]["push2"]
    if expected_rejection:
        assert raw.read_text(encoding="utf-8") == prior_data
        assert result["status"] == "ok"
        assert result["source_capture_started_at"] == previous["source_capture_started_at"]
        assert result["last_attempt"]["previous_snapshot_preserved"] is True
        assert after["run"]["abnormal"] == ["push2"]
    else:
        assert (
            json.loads(raw.read_text(encoding="utf-8"))["stocks"]["600000"]["data"]["f1"] == "new"
        )
        assert result["source_capture_started_at"] == "2026-12-09 07:02:00"
        assert "last_attempt" not in result
        assert after["run"]["abnormal"] == []


def test_intraday_selected_source_supplement_is_deferred_without_request(tmp_path, monkeypatch):
    from unittest.mock import Mock

    out_dir = tmp_path / "20261208"
    out_dir.mkdir()
    raw = out_dir / "raw_push2.json"
    raw.write_text(
        '{"stocks":{"600000":{"data":{"f1":"close"}}},"as_of_date":"20261208"}',
        encoding="utf-8",
    )
    prior = {
        "scheme": "em.stock_get",
        "ok": True,
        "status": "ok",
        "as_of_date": "20261208",
        "source_capture_started_at": "2026-12-08 16:00:00",
        "data_market_phase": "closed",
        "file": str(raw),
    }
    (out_dir / "meta.json").write_text(
        json.dumps(
            {
                "data_date": "20261208",
                "data_date_domain": "trading",
                "sources": {"push2": prior},
                "source_as_of_dates": {"push2": "20261208"},
            }
        ),
        encoding="utf-8",
    )
    collector = Mock(return_value={"stocks": {"600000": {"data": {"f1": "intraday"}}}})
    monkeypatch.setattr(capture_probe, "OUT_BASE", str(tmp_path))
    monkeypatch.setattr(capture_probe, "load_pool", lambda: [{"code": "600000"}])
    monkeypatch.setattr(
        capture_probe, "_beijing_now", lambda: datetime.fromisoformat("2026-12-09T10:00:00+08:00")
    )
    monkeypatch.setattr(capture_probe, "build_collectors", lambda: {"push2": collector})
    monkeypatch.setattr(capture_probe, "_refresh_field_evidence_coverage", lambda *_args: None)
    monkeypatch.setattr(capture_probe, "_source_required_paths", lambda *_args: None)
    monkeypatch.setattr(
        sys,
        "argv",
        ["capture_field_probe.py", "--date", "20261208", "--only", "push2"],
    )
    validation = ModuleType("axdata_daily_validation")
    validation.run_axdata_daily_validation = lambda **_kwargs: {"status": "not_eligible"}
    monkeypatch.setitem(sys.modules, "axdata_daily_validation", validation)

    capture_probe.main()

    collector.assert_not_called()
    assert json.loads(raw.read_text(encoding="utf-8"))["stocks"]["600000"]["data"]["f1"] == "close"
    after = json.loads((out_dir / "meta.json").read_text(encoding="utf-8"))
    assert after["sources"]["push2"]["last_attempt"]["status"] == "deferred_intraday_supplement"
