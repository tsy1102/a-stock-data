import copy
import math
import json
from io import StringIO
from collections import defaultdict
from datetime import date
import pytest
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

from scripts import (
    collision_candidate_reviews,
    collision_candidate_triage,
    collision_dates,
    collision_rules,
)


@pytest.fixture(autouse=True)
def _allow_historical_dates_in_collision_unit_tests(monkeypatch):
    monkeypatch.setattr(collision_dates, "MIN_CAPTURE_DATE", date(2026, 8, 1))


_collide_path = Path(__file__).resolve().parents[1] / "scripts" / "collide.py"
_collide_spec = spec_from_file_location("collide_marker_test_module", _collide_path)
assert _collide_spec is not None and _collide_spec.loader is not None
collide = module_from_spec(_collide_spec)
_collide_spec.loader.exec_module(collide)


def test_flatten_ignores_error_and_skip_markers_as_fields():
    out = []

    collide._flatten(
        {"quote_snapshot": {"last_price": 1.23, "__skipped__": "unsupported"}},
        "eltdx",
        "eltdx",
        "bj920001",
        "2026-09-28",
        out,
    )
    collide._flatten(
        {"quote_snapshot": {"last_price": 1.23, "__error__": "timeout"}},
        "test",
        "test",
        "600000",
        "2026-09-28",
        out,
    )
    collide._flatten(
        {"__skipped__": "unsupported", "last_price": 1.23},
        "eltdx",
        "eltdx",
        "bj920001",
        "2026-09-28",
        out,
    )

    assert out == [
        ("eltdx.quote_snapshot.last_price", 1.23),
        ("test.quote_snapshot.last_price", 1.23),
    ]


def test_identifier_classifier_uses_field_leaf_without_hiding_date_fields():
    store = {
        "market_sources.BILLBOARD_NET_AMT": {"vals": {("600000", "T:20261127"): 123.4}},
        "market_sources.TRADE_DATE": {
            "vals": {
                ("600000", "T:20261125"): "2026-11-25",
                ("600000", "T:20261126"): "2026-11-26",
                ("600000", "T:20261127"): "2026-11-27",
            }
        },
        "datacenter.SECURITY_CODE": {"vals": {("600000", "T:20261127"): 600000}},
        "tdx.quote_raw.tradeId": {"vals": {("600000", "T:20261127"): 900001}},
    }

    collide.classify(store)

    assert store["market_sources.BILLBOARD_NET_AMT"]["is_identifier"] is False
    assert store["market_sources.TRADE_DATE"]["is_identifier"] is False
    assert store["market_sources.TRADE_DATE"]["type"] == "date"
    assert store["datacenter.SECURITY_CODE"]["is_identifier"] is True
    assert store["tdx.quote_raw.tradeId"]["is_identifier"] is True


def test_flatten_preserves_booleans_but_keeps_structured_values_opt_in():
    out = []
    collide._flatten(
        {
            "ready": False,
            "break_times": ["09:32:45", "09:33:15"],
            "empty_values": [],
            "details": {"flag": True, "values": [1, 2]},
            "__identity__": {"symbol": "000001"},
        },
        "ftshare",
        "ftshare",
        "000001",
        "T:20260827",
        out,
    )

    assert out == [
        ("ftshare.ready", "false"),
        ("ftshare.details.flag", "true"),
    ]

    structured = []
    collide._flatten(
        {
            "break_times": ["09:32:45", "09:33:15"],
            "empty_values": [],
            "details": {"flag": True, "values": [1, 2]},
            "__identity__": {"symbol": "000001"},
        },
        "ftshare",
        "ftshare",
        "000001",
        "T:20260827",
        structured,
        include_structured_values=True,
    )

    assert structured == [
        ("ftshare.break_times", '["09:32:45","09:33:15"]'),
        ("ftshare.empty_values", "[]"),
        ("ftshare.details.flag", "true"),
        ("ftshare.details.values", "[1,2]"),
    ]


def test_kpl_and_kph_raw_files_flatten_as_separate_sources():
    snapshots = [
        {
            "trade_date": "2026-09-29",
            "scheme": "kph.limit_up_history",
            "stocks": {"920779": {"limit_time": 1790645140, "seal_money": 200.0}},
            "identity_observations": [
                "920779: reported_exchange=SSE; reported_instrument_id=920779.SH"
            ],
        },
        {
            "trade_date": "2026-09-29",
            "scheme": "kpl.limit_up_detail",
            "stocks": {"600000": {"zt_time": 1790645140, "max_seal": 34.0}},
        },
    ]
    flattened = []
    for source, document in zip(("kph", "kpl"), snapshots):
        for container in collide._record_containers(document, source=source):
            for code, record in container.items():
                collide._flatten(
                    record,
                    source,
                    document["scheme"],
                    code,
                    document["trade_date"],
                    flattened,
                )

    assert ("kph.limit_time", 1790645140) in flattened
    assert ("kph.seal_money", 200.0) in flattened
    assert ("kpl.zt_time", 1790645140) in flattened
    assert ("kpl.max_seal", 34.0) in flattened
    assert not any("identity_observations" in field for field, _value in flattened)


def test_kph_collision_requires_explicit_complete_pagination():
    def snapshot(document):
        return collision_dates.Snapshot(
            source="kph",
            domain=collision_dates.TRADING,
            sample_date=date(2026, 10, 9),
            capture_date=date(2026, 10, 9),
            folder="20261009",
            path="20261009/raw_kph.json",
            document=document,
            meta={},
            phase="closed",
            status="ok",
            record_count=1,
            captured_at=None,
            date_origin="source_as_of",
        )

    document = {
        "scheme": "kph.limit_up_history",
        "stocks": {
            "600519": {
                "industry_limit_up_count": 3,
                "__identity__": {"symbol": "600519", "instrument_id": "600519.SH"},
            }
        },
    }
    store = defaultdict(lambda: {"vals": {}, "sample_meta": {}, "src": None})
    diagnostics = []

    assert collide.load_snapshots([snapshot(document)], store, diagnostics) == 0
    assert not store
    assert any("pagination.complete=true" in item for item in diagnostics)

    complete_document = {
        **document,
        "pagination": {"page_size": 50, "pages_fetched": 1, "returned_rows": 1, "complete": True},
    }
    complete_store = defaultdict(lambda: {"vals": {}, "sample_meta": {}, "src": None})
    assert collide.load_snapshots([snapshot(complete_document)], complete_store, []) == 1
    assert complete_store["kph.industry_limit_up_count"]["vals"]


def test_verified_kph_kpl_anchors_exclude_withdrawn_cross_provider_meanings():
    from scripts import collide

    context = collide.load_registry_context()
    assert context["safe_to_run"] is True
    assert {
        ("kph", code)
        for code in (
            "limit_time",
            "turnover",
            "limit_tag",
            "limit_count",
            "themes",
            "seal_amount",
            "market_cap",
            "turnover_rate",
        )
    } <= context["anchors"]
    assert ("kph", "reason") in context["anchors"]
    assert {("kph", code) for code in ("seal_money", "net_inflow")} <= context["unverified_targets"]
    assert not {("kph", code) for code in ("seal_money", "net_inflow")} & context["anchors"]

    assert {
        ("kpl", code)
        for code in (
            "amount",
            "amplitude",
            "main_buy",
            "main_sell",
            "main_inflow",
            "zt_time",
            "seal_amount",
        )
    } <= context["anchors"]
    assert ("kpl", "max_seal") in context["unverified_targets"]
    assert ("kpl", "max_seal") not in context["anchors"]
    assert ("kpl", "turnover_real") in context["anchors"]


def test_flatten_skips_only_ineligible_source_subtree_and_hides_metadata():
    out = []
    collide._flatten(
        {
            "snapshot": {"last_price": 10.0},
            "auction_final": {
                "auction_price": 10.2,
                "__source_meta__": {
                    "collision_eligible": False,
                    "exclusion_reason": "source_data_date_unavailable",
                },
            },
            "auction_live": {
                "auction_price": 10.1,
                "__source_meta__": {"collision_eligible": True},
            },
        },
        "fuyao",
        "fuyao",
        "600000",
        "T:20260929",
        out,
    )

    assert out == [
        ("fuyao.snapshot.last_price", 10.0),
        ("fuyao.auction_live.auction_price", 10.1),
    ]


def test_fuyao_ineligible_auction_is_diagnosed_without_dropping_other_fields(tmp_path):
    folder = tmp_path / "20260929"
    folder.mkdir()
    (folder / "meta.json").write_text(
        '{"data_date":"20260929","capture_date":"20260929"}', encoding="utf-8"
    )
    document = {
        "auction_snapshot_meta": {
            "collision_eligible": False,
            "exclusion_reason": "source_data_date_unavailable",
            "data_status": "ready",
            "source_data_date": None,
            "source_data_date_basis": "not_exposed_by_auction_snapshot_contract",
            "response_timestamp": "2026-09-29T09:25:00",
            "response_timestamp_date": "2026-09-29",
            "item_count": 1,
        },
        "stocks": {
            "600000": {
                "snapshot": {"last_price": 10.0},
                "auction_final": {
                    "auction_price": 10.2,
                    "__source_meta__": {
                        "collision_eligible": False,
                        "exclusion_reason": "source_data_date_unavailable",
                    },
                },
            }
        },
    }
    (folder / "raw_fuyao.json").write_text(json.dumps(document), encoding="utf-8")
    folders, _ = collision_dates.discover_capture_folders(
        str(tmp_path), lambda day: day.weekday() < 5
    )
    snapshots, _ = collision_dates.select_snapshots(folders)
    store = defaultdict(lambda: {"vals": {}, "sample_meta": {}, "src": None})
    diagnostics = []

    collide.load_snapshots(snapshots, store, diagnostics)

    assert "fuyao.snapshot.last_price" in store
    assert "fuyao.auction_final.auction_price" not in store
    assert any("stocks.*.auction_final" in item for item in diagnostics)
    assert any("source_data_date_unavailable" in item for item in diagnostics)
    assert any("response_timestamp" in item for item in diagnostics)
    assert any("response_timestamp_date='2026-09-29'" in item for item in diagnostics)
    assert any("not_exposed_by_auction_snapshot_contract" in item for item in diagnostics)
    report = collide.build_report_md(
        "20260929", [], len(store), 1, [], [], [], 0, set(), [], diagnostics=diagnostics
    )
    assert "source_data_date_unavailable" in report


def test_report_separates_registered_mapping_revalidations_from_new_candidates():
    actionable = {
        "left": "zhb.full.new_metric",
        "right": "tencent[99]",
        "level": "L1",
        "overall_hit": 0.95,
        "n_days": 3,
        "n_pairs": 60,
        "n_informative_pairs": 54,
        "ratio": None,
        "hub_flag": False,
        "in_registry": False,
        "same_code": False,
    }
    mapped = {
        **actionable,
        "left": "zhb.full.known_metric",
        "right": "tencent[41]",
        "in_registry": True,
    }

    report = collide.build_report_md(
        "20261018",
        ["20261016", "20261017", "20261018"],
        2,
        60,
        [actionable["left"]],
        [actionable, mapped],
        [],
        1,
        set(),
        [],
    )

    assert "可审定新候选=1" in report
    assert "首次发现新候选对=1" in report
    assert "已登记关系复验=1" in report
    assert "`zhb.full.new_metric`" in report
    assert "## 三、已登记映射的本窗口复验（1）" in report
    assert report.index("zhb.full.known_metric") > report.index("## 三、已登记映射的本窗口复验")


def test_l4_report_shows_informative_pair_denominator():
    l4_pair = {
        "left": "tencent[29]",
        "right": "zhb.tipinfo.forecast_type",
        "level": "L4",
        "overall_hit": 1.0,
        "n_days": 1,
        "n_pairs": 20,
        "n_informative_pairs": 8,
        "match_class": "weak_exact_overlap",
        "evidence_basis": "independent_cross_source_value_comparison",
        "adjudication_progress": "diagnostic_only",
    }

    report = collide.build_report_md(
        "20261117",
        ["20261116"],
        2,
        20,
        [],
        [],
        [l4_pair],
        0,
        set(),
        [],
        window_selection={
            "mode": "trading_days",
            "requested_trading_days": 7,
            "market_window_end": "20261116",
        },
    )

    assert "| 天数 | 配对数 | 信息配对数 |" in report
    assert "| 100.00% | 1 | 20 | 8 |" in report
    assert "近 7 个交易日（`--window`），行情数据截至 20261116" in report


def test_context_records_are_excluded_by_default_and_available_on_request(tmp_path):
    folder = tmp_path / "20260929"
    folder.mkdir()
    source_documents = {
        "market_sources": {
            "scheme": "market_sources",
            "kpl_sentiment": [{"code": "600000", "sentiment_metric": 0.5}],
            "dragon_tiger_today": [{"SECURITY_CODE": "600000", "context_amount": 11.0}],
        },
        "exchange": {
            "scheme": "exchange",
            "records": [{"zqdm": "600000", "context_amount": 12.0}],
        },
        "em_hot": {
            "scheme": "em_hot",
            "hot_rank": [{"ticker": "600000", "heat_score": 13.0}],
        },
        "fuyao": {
            "scheme": "fuyao",
            "stocks": {"600000": {"snapshot": {"last_price": 10.0}}},
            "market": {
                "dragon_tiger": [{"ticker": "600000", "context_amount": 14.0}],
                "hot_list_hour": [{"ticker": "600000", "heat_score": 15.0}],
                "h1_indicators_ready": True,
            },
        },
    }
    for source, document in source_documents.items():
        (folder / f"raw_{source}.json").write_text(json.dumps(document), encoding="utf-8")
    (folder / "meta.json").write_text(
        json.dumps(
            {
                "capture_date": "20260929",
                "data_date": "20260929",
                "sources": {
                    source: {
                        "ok": True,
                        "status": ("context_only" if source in {"exchange", "em_hot"} else "ok"),
                        "scheme": source,
                    }
                    for source in source_documents
                },
            }
        ),
        encoding="utf-8",
    )
    folders, _ = collision_dates.discover_capture_folders(
        str(tmp_path), lambda day: day.weekday() < 5
    )
    snapshots, _ = collision_dates.select_snapshots(folders)

    default_store = defaultdict(lambda: {"vals": {}, "sample_meta": {}, "src": None})
    default_diagnostics = []
    collide.load_snapshots(snapshots, default_store, default_diagnostics)

    assert "fuyao.snapshot.last_price" in default_store
    assert any(key.endswith("sentiment_metric") for key in default_store)
    assert not any("context_amount" in key or "heat_score" in key for key in default_store)
    assert any("exchange" in item and "默认策略排除" in item for item in default_diagnostics)
    assert any("em_hot" in item and "默认策略排除" in item for item in default_diagnostics)
    assert any("dragon_tiger_today" in item for item in default_diagnostics)

    context_store = defaultdict(lambda: {"vals": {}, "sample_meta": {}, "src": None})
    collide.load_snapshots(snapshots, context_store, [], include_context=True)

    assert any("context_amount" in key for key in context_store)
    assert any("heat_score" in key for key in context_store)


def test_ftshare_limit_up_context_uses_record_trade_date_and_stock_symbol(tmp_path):
    folder = tmp_path / "20260828"
    folder.mkdir()
    document = {
        "scheme": "ftshare",
        "stocks": {},
        "market": {
            "limit_up_pool_yesterday": [
                {
                    "symbol": "000017.XSHE",
                    "trade_date": "20260827",
                    "limit_up_break": ["09:32:45"],
                    "limit_up_enter": [],
                    "ready": True,
                },
                {
                    "symbol": "000018.XSHE",
                    "trade_date": "20260826",
                    "limit_up_break": ["09:33:15"],
                    "limit_up_enter": [],
                    "ready": False,
                },
            ]
        },
    }
    (folder / "raw_ftshare.json").write_text(json.dumps(document), encoding="utf-8")
    (folder / "meta.json").write_text(
        json.dumps(
            {
                "capture_date": "20260828",
                "data_date": "20260828",
                "sources": {"ftshare": {"ok": True, "status": "ok", "scheme": "ftshare"}},
            }
        ),
        encoding="utf-8",
    )
    folders, _ = collision_dates.discover_capture_folders(
        str(tmp_path), lambda day: day.weekday() < 5
    )
    snapshots, _ = collision_dates.select_snapshots(folders)

    default_store = defaultdict(lambda: {"vals": {}, "sample_meta": {}, "src": None})
    collide.load_snapshots(snapshots, default_store, [])
    assert not any(key.startswith("ftshare.") for key in default_store)

    context_store = defaultdict(lambda: {"vals": {}, "sample_meta": {}, "src": None})
    diagnostics = []
    collide.load_snapshots(
        snapshots,
        context_store,
        diagnostics,
        include_context=True,
        allowed_trading_dates={"20260827"},
    )

    field = context_store["ftshare.market.limit_up_pool_yesterday[].limit_up_break"]
    key = ("000017", "T:20260827")
    assert field["vals"][key] == '["09:32:45"]'
    assert (
        context_store["ftshare.market.limit_up_pool_yesterday[].limit_up_enter"]["vals"][key]
        == "[]"
    )
    assert context_store["ftshare.market.limit_up_pool_yesterday[].ready"]["vals"][key] == "true"
    assert "ftshare.limit_up_break" not in context_store
    assert field["sample_meta"][key]["as_of_date"] == "20260827"
    assert field["sample_meta"][key]["as_of_date_origin"] == "record.trade_date"
    assert not any(("000018", "T:20260826") in row["vals"] for row in context_store.values())
    assert any("市场记录不在所选交易日窗口内" in item for item in diagnostics)


def test_market_sources_kph_ladder_uses_limit_timestamp_trade_date():
    snapshot = collision_dates.Snapshot(
        source="market_sources",
        domain=collision_dates.TRADING,
        sample_date=date(2026, 11, 17),
        capture_date=date(2026, 11, 17),
        folder="20261117",
        path="20261117/raw_market_sources.json",
        document={
            "kph_limit_ladder": [{"code": "002148", "limit_time": 1794792300, "limit_count": 1}],
            "other_records": [{"code": "000001", "other_metric": 7}],
        },
        meta={},
        phase="closed",
        status="ok",
        record_count=2,
        captured_at=None,
        date_origin="folder_inferred",
    )
    store = defaultdict(lambda: {"vals": {}, "sample_meta": {}, "src": None})
    source_relation_store = defaultdict(lambda: {"vals": {}, "sample_meta": {}, "src": None})

    total = collide.load_snapshots(
        [snapshot],
        store,
        [],
        allowed_trading_dates={"20261116", "20261117"},
        source_relation_store=source_relation_store,
    )

    key = ("002148", "T:20261116")
    assert total == 5
    assert store["market_sources.kph_limit_ladder.limit_time"]["vals"][key] == 1794792300
    assert (
        store["market_sources.kph_limit_ladder.limit_time"]["sample_meta"][key]["as_of_date_origin"]
        == "record.limit_time_unix_seconds"
    )
    assert source_relation_store["kph_get_zttt.limit_time"]["vals"][key] == 1794792300
    assert (
        source_relation_store["kph_get_zttt.limit_time"]["sample_meta"][key]["as_of_date"]
        == "20261116"
    )
    assert (
        source_relation_store["kph_get_zttt.limit_time"]["sample_meta"][key]["source"]
        == "kph_get_zttt"
    )
    assert store["market_sources.other_metric"]["vals"] == {("000001", "T:20261117"): 7}

    target_only_store = defaultdict(lambda: {"vals": {}, "sample_meta": {}, "src": None})
    target_only_diagnostics = []
    collide.load_snapshots(
        [snapshot],
        target_only_store,
        target_only_diagnostics,
        allowed_trading_dates={"20261117"},
    )
    assert "market_sources.kph_limit_ladder.limit_time" not in target_only_store
    assert any("市场记录不在所选交易日窗口内" in item for item in target_only_diagnostics)


def test_kph_route_relation_view_uses_confirmed_kph_lineage_only():
    from scripts.source_relation_candidates import build_source_relation_review

    def field(source):
        values = {}
        sample_meta = {}
        for date_index, day in enumerate(("20261210", "20261211", "20261214"), start=1):
            for security_index, security in enumerate(("000721", "002148", "600000"), start=1):
                key = (security, f"T:{day}")
                values[key] = date_index * 100 + security_index
                sample_meta[key] = {
                    "phase": "closed",
                    "source": source,
                    "as_of_date": day,
                    "as_of_date_origin": (
                        "record.limit_time_unix_seconds"
                        if source == "kph_get_zttt"
                        else "source_as_of"
                    ),
                    "capture_folder": day,
                    "capture_date": day,
                    "captured_at": f"{day[:4]}-{day[4:6]}-{day[6:]}T16:00:00+08:00",
                    "status": "ok",
                    "domain": "trading",
                }
        return {
            "vals": values,
            "sample_meta": sample_meta,
            "is_low_information": False,
            "is_date_value_candidate": False,
        }

    store = {
        "kph.market_cap": field("kph"),
        "kph_get_zttt.amount": field("kph_get_zttt"),
        "fuyao.amount": field("fuyao"),
    }
    review = build_source_relation_review(
        store,
        collide.alias_src,
        collide.code_of,
        collide._source_relation_family,
        collide._eligible_for_source_relation,
        collide.is_close,
        collide._source_relation_repositories,
    )

    assert review["source_pair_count"] == 1
    assert review["eligible_same_provider_pair_count"] == 1
    assert review["excluded_different_provider_pair_count"] == 2
    row = review["rows"][0]
    assert {row["left_source"], row["right_source"]} == {"kph", "kph_get_zttt"}
    assert row["cross_path_value_candidate_count"] == 1
    assert row["cross_path_value_candidates"][0]["strong_path_evidence"] is True


def test_market_sources_kph_ladder_rejects_request_date_only_rows():
    snapshot = collision_dates.Snapshot(
        source="market_sources",
        domain=collision_dates.TRADING,
        sample_date=date(2026, 11, 17),
        capture_date=date(2026, 11, 17),
        folder="20261117",
        path="20261117/raw_market_sources.json",
        document={"kph_limit_ladder": [{"code": "002148", "limit_time": 93000}]},
        meta={},
        phase="closed",
        status="ok",
        record_count=1,
        captured_at=None,
        date_origin="folder_inferred",
    )
    store = defaultdict(lambda: {"vals": {}, "sample_meta": {}, "src": None})
    diagnostics = []

    total = collide.load_snapshots(
        [snapshot], store, diagnostics, allowed_trading_dates={"20261117"}
    )

    assert total == 0
    assert not store
    assert any("缺少可解析的来源交易日" in item for item in diagnostics)


def _field(values, source):
    phases = values.pop("_phases", {})
    return {
        "vals": values,
        "src": source,
        "is_constant": False,
        "sample_meta": {
            key: {
                "phase": phases.get(key, "closed"),
                "as_of_date_origin": "source_as_of",
            }
            for key in values
        },
    }


def _daily_fields(days, codes=20, ratio=1.0, intraday_days=()):
    left = {}
    right = {}
    phases = {}
    for day_index, day in enumerate(days):
        for code_index in range(codes):
            key = (f"{code_index:06d}", f"T:{day}")
            value = code_index + 1 + day_index * codes
            left[key] = value
            right[key] = value * ratio
            phases[key] = "intraday" if day in intraday_days else "closed"
    left["_phases"] = phases.copy()
    right["_phases"] = phases.copy()
    return _field(left, "tdx"), _field(right, "sina")


def test_l4_uses_shared_aggregate_match_rate_boundary():
    def fields_with_matches(match_count):
        left_values = {(f"{index:06d}", "T:20260929"): float(index + 1) for index in range(10)}
        right_values = {
            key: value if index < match_count else value + 1000.0
            for index, (key, value) in enumerate(left_values.items())
        }
        return _field(left_values, "tdx"), _field(right_values, "sina")

    below_threshold = collide.collide_pair(*fields_with_matches(3))
    at_threshold = collide.collide_pair(*fields_with_matches(4))

    assert below_threshold is None
    assert at_threshold is not None
    assert at_threshold["level"] == "L4"
    assert at_threshold["overall_hit"] == collision_rules.L4_MIN_OVERALL_MATCH_RATE


def test_l1_requires_minimum_samples_on_each_independent_day():
    left, right = _daily_fields(["20260924", "20260928", "20260929"], codes=18)

    result = collide.collide_pair(left, right)

    assert result["level"] == "L1"
    assert result["n_days"] == 3
    assert set(result["daily_sample_counts"].values()) == {18}
    assert set(result["daily_informative_sample_counts"].values()) == {18}


def test_l1_rejects_a_qualifying_day_below_daily_match_rate_even_at_90_percent_overall():
    days = [
        "20260924",
        "20260928",
        "20260929",
        "20260930",
        "20261001",
        "20261002",
        "20261005",
        "20261006",
        "20261007",
        "20261008",
    ]
    left, right = _daily_fields(days, codes=20)
    failed_day = days[0]
    for key, value in left["vals"].items():
        if key[1] == f"T:{failed_day}":
            right["vals"][key] = value + 10_000

    result = collide.collide_pair(left, right)

    assert result is not None
    assert result["level"] == "L4"
    assert result["overall_hit"] == 0.9
    assert result["days_ge_threshold"] == 9


def test_l1_and_l4_zero_and_missing_coincidences_do_not_meet_informative_floor():
    left, right = _daily_fields(["20260924", "20260928", "20260929"], codes=20)
    for key in left["vals"]:
        code_index = int(key[0])
        if code_index < 16:
            left["vals"][key] = 0
            right["vals"][key] = 0
        elif code_index == 16:
            left["vals"][key] = None
            right["vals"][key] = None

    result = collide.collide_pair(left, right)

    assert result is None


def test_l4_requires_eight_informative_pairs_and_uses_their_match_rate():
    left_values = {}
    right_values = {}
    for index in range(20):
        key = (f"{index:06d}", "T:20260929")
        if index < 12:
            left_values[key] = 0
            right_values[key] = 0
        else:
            value = float(index + 1)
            left_values[key] = value
            right_values[key] = value if index < 16 else value + 1

    left, right = _field(left_values, "tdx"), _field(right_values, "sina")
    result = collide.collide_pair(left, right)

    assert result is not None
    assert result["level"] == "L4"
    assert result["overall_hit"] == 0.5
    assert result["n_pairs"] == 20
    assert result["n_informative_pairs"] == 8
    assert result["daily_sample_counts"] == {"T:20260929": 20}
    assert result["daily_informative_sample_counts"] == {"T:20260929": 8}
    assert result["daily_informative_hit_counts"] == {"T:20260929": 4}


def test_l4_skips_fields_marked_constant():
    left_values = {(f"{index:06d}", "T:20260929"): 5 for index in range(20)}
    right_values = dict(left_values)
    left, right = _field(left_values, "tdx"), _field(right_values, "sina")
    left["is_constant"] = True
    right["is_constant"] = True

    assert collide.collide_pair(left, right) is None


def test_l1_uses_informative_hit_rate_after_daily_sample_floor():
    left, right = _daily_fields(["20260924", "20260928", "20260929"], codes=20)
    for key in left["vals"]:
        if int(key[0]) < 15:
            left["vals"][key] = 0
            right["vals"][key] = 0

    result = collide.collide_pair(left, right)

    assert result["level"] == "L1"
    assert set(result["daily_sample_counts"].values()) == {20}
    assert set(result["daily_informative_sample_counts"].values()) == {5}
    assert result["n_pairs"] == 60
    assert result["n_informative_pairs"] == 15


def test_display_rounding_is_separate_from_l1_precision_and_reported_as_a_screen():
    left, right = _daily_fields(["20261019", "20261020", "20261021"], codes=20, ratio=1.001)
    for info in (left, right):
        info.update(type="num", is_constant=False, is_identifier=False)

    collision = collide.collide_pair(left, right)
    near_match = collide.rounding_near_match_candidate(
        "tdx.turnover_rate", "sina.turnover_rate", left, right
    )

    assert collision is None or collision["level"] not in {"L1", "L1-U"}
    assert near_match is not None
    assert near_match["evidence_type"] == "rounding_near_match_screen"
    assert near_match["status"] == "screening_only"
    assert near_match["sample_count"] == 60
    assert near_match["exact_hit_count"] == 0
    assert near_match["rounded_hit_count"] == 60
    assert near_match["qualifying_dates"] == ["T:20261019", "T:20261020", "T:20261021"]
    assert not collide.is_close(100.0, 100.00001)
    assert collide.is_close(100.0, 100.0 + math.ulp(100.0))
    assert collide.is_close(100.0, 100.0 + 5e-10, strict=True)
    assert not collide.is_close(100.0, 100.0 + 2e-9, strict=True)

    constant = copy.deepcopy(left)
    constant["is_constant"] = True
    assert (
        collide.rounding_near_match_candidate(
            "tdx.turnover_rate", "sina.turnover_rate", constant, right
        )
        is None
    )


def test_below_daily_sample_floor_cannot_reach_l1():
    left, right = _daily_fields(["20260924", "20260928", "20260929"], codes=17)

    result = collide.collide_pair(left, right)

    assert result is not None
    assert result["level"] == "L4"
    assert result["n_days"] == 3


def test_intraday_samples_do_not_count_toward_l1_days():
    left, right = _daily_fields(
        ["20260924", "20260928", "20260929"],
        codes=20,
        intraday_days={"20260929"},
    )

    result = collide.collide_pair(left, right)

    assert result is not None
    assert result["level"] == "L4"
    assert result["excluded_intraday_pairs"] == 20


def test_unknown_phase_samples_do_not_count_toward_l1():
    left, right = _daily_fields(["20260924", "20260928", "20260929"])
    for info in (left, right):
        info["sample_meta"] = {key: {"phase": "unknown"} for key in info["vals"]}

    result = collide.collide_pair(left, right)

    assert result is not None
    assert result["level"] == "L4"
    assert result["excluded_unknown_phase_pairs"] == 60


def test_daily_samples_with_folder_inferred_dates_do_not_count_toward_l1():
    left, right = _daily_fields(["20261016", "20261019", "20261020"])
    for info in (left, right):
        for sample_meta in info["sample_meta"].values():
            sample_meta["as_of_date_origin"] = "folder_inferred"
        info["temporal_class"] = "daily_market"

    result = collide.collide_pair(left, right)

    assert result is not None
    assert result["level"] == "L4"
    assert result["excluded_unconfirmed_date_pairs"] == 60
    assert set(result["daily_informative_sample_counts"].values()) == {20}


def test_slow_changing_l1_marks_unconfirmed_dates_as_semantic_only():
    left, right = _daily_fields(["20261016", "20261019", "20261020"])
    for info in (left, right):
        info["temporal_class"] = "slow_changing"
        for sample_meta in info["sample_meta"].values():
            sample_meta["as_of_date_origin"] = "folder_inferred"

    result = collide.collide_pair(left, right)

    assert result["level"] == "L1"
    assert result["temporal_evidence"]["alignment_status"] == "semantic_only_date_unconfirmed"
    assert result["temporal_evidence"]["left"]["temporal_class"] == "slow_changing"


def test_trading_and_calendar_dates_cannot_align_as_same_sample():
    left = _field({(str(i), "T:20260929"): i + 1 for i in range(20)}, "tdx")
    right = _field({(str(i), "C:20260929"): i + 1 for i in range(20)}, "reports")

    assert collide.collide_pair(left, right) is None


def test_ratio_family_requires_three_full_days_and_is_l1u():
    left, right = _daily_fields(["20260924", "20260928", "20260929"], codes=20, ratio=100.0)

    result = collide.collide_pair(left, right)

    assert result["level"] == "L1-U"
    assert result["ratio"] == 100
    assert result["n_days"] == 3


def test_known_mirror_sources_do_not_count_as_independent_evidence():
    assert collide.evidence_source_family("push2.f43") == "eastmoney"
    assert collide.evidence_source_family("push2_full.f43") == "eastmoney"
    assert collide.evidence_source_family("em_fund_flow.f137") == "eastmoney"
    assert not collide.are_independent_sources("push2.f43", "push2_full.f43")
    assert not collide.are_independent_sources("push2.f137", "em_fund_flow.f137")
    assert collide.are_independent_sources("push2.f43", "tencent[4]")
    assert collide.evidence_source_family("tencent[4]") != "push2"


def test_collision_pair_scope_excludes_cross_provider_value_pairs():
    assert collide.collision_pair_scope("tdx.unknown", "eltdx.contract", contract_anchor=True) == (
        "same_provider_contract"
    )
    assert (
        collide.collision_pair_scope("tdx.unknown", "fuyao.contract", contract_anchor=True)
        == "different_provider_family"
    )
    assert (
        collide.collision_pair_scope("kph.limit_count", "kpl.limit_count", contract_anchor=True)
        == "different_provider_family"
    )
    assert collide.collision_pair_scope("market_sources.unknown", "tdx.contract") == (
        "unconfirmed_provider"
    )


def test_source_relation_allows_same_closed_capture_batch_without_l1_date_qualification():
    key = ("600000", "T:20261203")
    info = {
        "temporal_class": "daily_market",
        "is_low_information": False,
        "sample_meta": {
            key: {
                "phase": "closed",
                "domain": "equity",
                "as_of_date": "20261203",
                "as_of_date_origin": "capture_folder",
                "capture_folder": "20261203",
                "capture_date": "20261203",
                "captured_at": "2026-12-03T15:05:00+08:00",
                "status": "ok",
            }
        },
    }

    assert not collide._eligible_for_l1(info, key)
    assert collide._eligible_for_source_relation(info, key)


def test_source_relation_does_not_use_intraday_or_unknown_phase_batch_samples():
    key = ("600000", "T:20261203")
    info = {
        "temporal_class": "daily_market",
        "is_low_information": False,
        "sample_meta": {
            key: {
                "phase": "intraday",
                "domain": "equity",
                "as_of_date": "20261203",
                "as_of_date_origin": "capture_folder",
                "capture_folder": "20261203",
                "capture_date": "20261203",
                "captured_at": "2026-12-03T11:00:00+08:00",
                "status": "ok",
            }
        },
    }

    assert not collide._eligible_for_source_relation(info, key)


def test_unknown_source_lineage_is_not_independent_evidence():
    assert collide.evidence_source_family("unregistered_source.some_field") is None
    assert not collide.are_independent_sources("unregistered_source.some_field", "tencent[4]")


def test_registry_verified_identity_keeps_full_nested_code_path():
    context = collide.load_registry_context()
    verified = context["verified"]
    anchors = context["anchors"]

    assert ("tdx", "quote_full.amount_wan") in verified
    assert ("tdx", "quote_full.amount_wan") in anchors
    assert collide.is_verified("tdx.quote_full.amount_wan", verified)
    assert ("tdx", "amount_wan") in verified
    assert collide.is_verified("tdx.amount_wan", verified)
    assert ("zhb", "stat.board_count") in verified
    assert collide.is_verified("zhb.stat.board_count", verified)
    assert ("zhb", "board_count") in verified
    assert collide.is_verified("zhb.board_count", verified)


def test_tdx_quote_full_volume_aliases_exit_verified_targets():
    verified = collide.load_registry_context()["verified"]

    for alias_path, registered_code in (
        ("quote_full.bid1_vol", "bid1_vol"),
        ("quote_full.ask1_vol", "ask1_vol"),
        ("quote_full.b_vol", "b_vol"),
        ("quote_full.s_vol", "s_vol"),
    ):
        field_id = f"tdx.{alias_path}"
        assert collide.code_of(field_id) == registered_code
        assert ("tdx", registered_code) in verified
        assert collide.is_verified(field_id, verified)

    # Registered and derived quote_full paths retain their full identities.
    assert collide.code_of("tdx.quote_full.price") == "quote_full.price"
    assert collide.code_of("tdx.quote_full.change_pct") == "quote_full.change_pct"


def test_code_of_preserves_full_nested_identity():
    assert collide.code_of("tdx.quote_full.amount_wan") == "quote_full.amount_wan"
    assert collide.code_of("zhb.stat.board_count") == "stat.board_count"
    assert collide.code_of("tencent[4]") == "[4]"
    assert collide.code_of("event_dc.convertible_bonds[].ACTUAL_ISSUE_SCALE") == (
        "convertible_bonds[].ACTUAL_ISSUE_SCALE"
    )
    assert collide.alias_src("event_dc.convertible_bonds[].ACTUAL_ISSUE_SCALE") == "event_dc"
    assert collide.code_of("sina[4].label") == "[4].label"
    assert collide.code_of("zhb.full.change_5d") == "full.change_5d"
    assert collide.code_of("zhb.stat.change_5d") == "stat.change_5d"
    assert collide.code_of("zhb.stat2.low_52w") == "stat2.low_52w"


def test_verified_event_dc_array_field_exits_cracking_targets():
    context = collide.load_registry_context()
    field_id = "event_dc.convertible_bonds[].ACTUAL_ISSUE_SCALE"

    assert ("event_dc", "convertible_bonds[].ACTUAL_ISSUE_SCALE") in context["verified"]
    assert collide.is_verified(field_id, context["verified"])

    left_ids, _right_ids = collide.select_collision_fields(
        {
            field_id: {"is_identifier": False, "is_constant": False, "type": "num"},
        },
        context["verified"] | context["verified_target_exclusions"],
        context["disproved"],
        context["anchors"],
        contract_anchors=context["contract_anchors"],
    )

    assert left_ids == []


def test_cracking_targets_require_exact_unverified_registry_identity():
    context = collide.load_registry_context()
    store = {
        field_id: {"is_identifier": False, "is_constant": False, "type": "num"}
        for field_id in (
            "ulist239.f63",
            "ulist239.f145",
            "event_dc.ipo_calendar[].PE_TTM",
            "kpl.raw_columns.col_02",
            "st_list.price",
        )
    }

    assert (collide.alias_src("ulist239.f63"), collide.code_of("ulist239.f63")) in (
        context["unverified_targets"]
    )
    # The exact Ulist path is unverified even though the aggregate f145 row is
    # verified for other Eastmoney endpoints. Its deferred review is applied
    # after raw target selection, so source identity must remain in this set.
    assert (collide.alias_src("ulist239.f145"), collide.code_of("ulist239.f145")) in (
        context["unverified_targets"]
    )

    left_ids, _right_ids = collide.select_collision_fields(
        store,
        context["verified"] | context["verified_target_exclusions"],
        context["disproved"],
        context["anchors"],
        contract_anchors=context["contract_anchors"],
        target_identities=context["unverified_targets"],
    )

    # The exact IPO response path was newly discovered in retained event_dc
    # raw during round 177 and must remain a cracking target until adjudicated.
    assert set(left_ids) == {
        "ulist239.f63",
        "ulist239.f145",
        "event_dc.ipo_calendar[].PE_TTM",
    }


def test_market_sources_kpl_raw_column_evidence_projects_exact_runtime_paths():
    context = collide.load_registry_context()
    unknown_field_id = "market_sources.kpl_plate_strength[].raw_columns.col_11"
    verified_field_id = "market_sources.kpl_plate_strength[].raw_columns.col_02"
    adjudicated_aliases = {
        ("market_sources", "kpl_plate_strength[].raw_columns.col_04"),
        ("market_sources", "kpl_plate_strength[].raw_columns.col_10"),
        ("market_sources", "kpl_plate_strength[].raw_columns.col_12"),
        ("market_sources", "kpl_plate_strength[].raw_columns.col_13"),
        ("market_sources", "kpl_plate_strength[].raw_columns.col_15"),
        ("market_sources", "kpl_plate_strength[].raw_columns.col_16"),
        ("market_sources", "kpl_plate_strength[].raw_columns.col_17"),
        ("market_sources", "kpl_plate_strength[].raw_columns.col_18"),
    }

    assert ("market_sources", "kpl_plate_strength[].raw_columns.col_11") in context[
        "unverified_targets"
    ]
    assert ("market_sources", "kpl_plate_strength[].raw_columns.col_10") in context[
        "verified_target_exclusions"
    ]
    assert ("market_sources", "kpl_plate_strength[].raw_columns.col_02") in context[
        "verified_target_exclusions"
    ]
    assert ("market_sources", "kpl_plate_strength[].raw_columns.col_02") not in context[
        "unverified_targets"
    ]
    assert adjudicated_aliases <= context["verified_target_exclusions"]
    assert adjudicated_aliases.isdisjoint(context["unverified_targets"])

    store = {
        field_id: {
            "is_identifier": False,
            "is_constant": False,
            "is_low_information": False,
            "type": "num",
        }
        for field_id in (
            unknown_field_id,
            verified_field_id,
            "market_sources.kpl_plate_strength[].raw_columns.col_04",
            "market_sources.kpl_plate_strength[].raw_columns.col_10",
            "market_sources.kpl_plate_strength[].raw_columns.col_12",
            "market_sources.kpl_plate_strength[].raw_columns.col_13",
            "market_sources.kpl_plate_strength[].raw_columns.col_15",
            "market_sources.kpl_plate_strength[].raw_columns.col_16",
            "market_sources.kpl_plate_strength[].raw_columns.col_17",
            "market_sources.kpl_plate_strength[].raw_columns.col_18",
        )
    }
    left_ids, _right_ids = collide.select_collision_fields(
        store,
        context["verified"] | context["verified_target_exclusions"],
        context["disproved"],
        context["anchors"],
        contract_anchors=context["contract_anchors"],
        target_identities=context["unverified_targets"],
    )

    assert left_ids == [unknown_field_id]


def test_market_sources_verified_metrics_keep_their_endpoint_paths():
    context = collide.load_registry_context()
    verified = context["verified"]

    assert ("market_sources", "kph_limit_ladder.limit_time") in verified
    assert ("market_sources", "kpl_sentiment.strong") in verified
    assert ("market_sources", "kpl_sentiment.day") in verified
    assert ("market_sources", "kpl_up_down.rise_num") in verified
    assert ("market_sources", "kpl_up_down.broken_ratio") in verified
    assert ("market_sources", "kpl_broken_ratio.broken_ratio") in verified
    assert ("market_sources", "cls_market_emotion.market_degree") in verified
    assert ("market_sources", "cls_market_emotion.shsz_balance") in verified
    assert ("market_sources", "limit_time") not in verified
    assert ("market_sources", "strong") not in verified


def test_market_sources_kpl_object_responses_keep_endpoint_paths():
    containers = collide._record_containers_with_paths(
        {
            "kpl_sentiment": {"strong": 70},
            "kpl_up_down": {"rise_num": 3000},
            "kpl_broken_ratio": {"broken_ratio": 25.0},
        },
        "market_sources",
    )

    flattened = {}
    for path, records in containers:
        assert path in {"kpl_sentiment", "kpl_up_down", "kpl_broken_ratio"}
        pairs = []
        for record in records.values():
            collide._flatten(
                record,
                "market_sources",
                "market.mixed",
                "market",
                "T:20261214",
                pairs,
                path_prefix=path,
            )
        flattened[path] = {field_id for field_id, _ in pairs}

    assert flattened["kpl_sentiment"] == {"market_sources.kpl_sentiment.strong"}
    assert flattened["kpl_up_down"] == {"market_sources.kpl_up_down.rise_num"}
    assert flattened["kpl_broken_ratio"] == {"market_sources.kpl_broken_ratio.broken_ratio"}


def test_fuyao_dragon_tiger_verified_paths_do_not_claim_unrelated_leaves():
    context = collide.load_registry_context()
    assert ("fuyao", "market.dragon_tiger.stock_items[].org_net_value") in context["verified"]
    assert ("fuyao", "org_net_value") not in context["verified"]
    assert ("fuyao", "market.dragon_tiger.count") in context["verified"]
    assert ("fuyao", "count") not in context["verified"]
    assert ("market_sources", "change_pct") not in context["verified"]
    assert ("market_sources", "kpl_plate_strength[].raw_columns.col_02") in context["verified"]


def test_zhb_merged_field_paths_do_not_bypass_duplicate_registry_owners():
    context = collide.load_registry_context()

    left = (
        collide.alias_src("zhb.full.change_5d"),
        collide.code_of("zhb.full.change_5d"),
    )
    right = (collide.alias_src("ulist239.f109"), collide.code_of("ulist239.f109"))

    assert left == ("zhb", "full.change_5d")
    assert (left + right) not in context["known_mappings"]

    settled_left = ("zhb", "full.change_pct")
    settled_right = ("tencent", "[32]")
    assert settled_left in context["verified"]
    assert settled_left + settled_right in context["known_mappings"]


def test_duplicate_runtime_alias_code_is_not_used_as_a_verified_anchor(monkeypatch, tmp_path):
    registry_path = tmp_path / "registry.json"
    registry_path.write_text(
        json.dumps(
            {
                "source_fields": [
                    {
                        "source": "ZHB-a",
                        "code": "shared",
                        "status": "verified",
                        "meaning": "shared field",
                    },
                    {
                        "source": "ZHB-b",
                        "code": "shared",
                        "status": "unverified",
                        "meaning": "shared field",
                    },
                ],
                "mappings": [],
            }
        ),
        encoding="utf-8",
    )
    lineage = {
        "sources": {
            "ZHB-a": {
                "runtime_aliases": ["zhb"],
                "anchor_eligible": True,
                "independence_status": "confirmed",
                "independence_family": "tdx",
            },
            "ZHB-b": {
                "runtime_aliases": ["zhb"],
                "anchor_eligible": True,
                "independence_status": "confirmed",
                "independence_family": "tdx",
            },
        },
        "runtime_sources": {
            "zhb": {"independence_status": "confirmed", "independence_family": "tdx"}
        },
        "source_aliases": {},
    }
    monkeypatch.setattr(collide, "REG_PATH", str(registry_path))
    monkeypatch.setattr(collide.SLA, "load_source_lineage", lambda registry=None: lineage)

    context = collide.load_registry_context()

    assert context["safe_to_run"] is True
    assert ("zhb", "shared") not in context["verified"]
    assert ("zhb", "shared") not in context["anchors"]
    assert ("zhb", "shared") in context["verified_target_exclusions"]
    assert context["ambiguous_verified"] == 1

    left_ids, right_ids = collide.select_collision_fields(
        {"zhb.shared": {"is_identifier": False, "is_constant": False, "type": "num"}},
        context["verified"] | context["verified_target_exclusions"],
        context["disproved"],
        context["anchors"],
        exploratory=False,
        contract_anchors=context["contract_anchors"],
    )
    assert "zhb.shared" not in left_ids
    assert "zhb.shared" not in right_ids


def test_verified_fields_with_unresolved_semantics_exit_targets_but_not_anchors(
    monkeypatch, tmp_path
):
    registry_path = tmp_path / "registry.json"
    registry_path.write_text(
        json.dumps(
            {
                "source_fields": [
                    {
                        "source": "ZHB-test",
                        "code": "clear",
                        "status": "verified",
                        "meaning": "清晰含义",
                    },
                    {"source": "ZHB-test", "code": "missing", "status": "verified"},
                    {
                        "source": "ZHB-test",
                        "code": "placeholder",
                        "status": "verified",
                        "meaning": "待破解",
                    },
                    {
                        "source": "ZHB-test",
                        "code": "meaning_conflict",
                        "status": "verified",
                        "meaning": "含义甲",
                        "attribute_conflicts": {"meaning": ["含义甲", "含义乙"]},
                    },
                    {
                        "source": "ZHB-test",
                        "code": "unit_conflict",
                        "status": "verified",
                        "meaning": "明确含义",
                        "attribute_conflicts": {"unit": ["元", "万元"]},
                    },
                    {
                        "source": "ZHB-test",
                        "code": "alignment_ambiguity",
                        "status": "verified",
                        "meaning": "",
                        "attribute_ambiguities": {"meaning": ["字段甲/字段乙"]},
                    },
                    {
                        "source": "ZHB-test",
                        "code": "canonical_alias_only",
                        "status": "verified",
                        "meaning": "明确含义",
                        "attribute_conflicts": {"canonical": ["alias_a", "alias_b"]},
                    },
                ],
                "mappings": [],
            }
        ),
        encoding="utf-8",
    )
    lineage = {
        "sources": {
            "ZHB-test": {
                "runtime_aliases": ["zhb"],
                "anchor_eligible": True,
                "independence_status": "confirmed",
                "independence_family": "tdx",
            }
        },
        "runtime_sources": {
            "zhb": {"independence_status": "confirmed", "independence_family": "tdx"}
        },
        "source_aliases": {},
    }
    monkeypatch.setattr(collide, "REG_PATH", str(registry_path))
    monkeypatch.setattr(collide.SLA, "load_source_lineage", lambda registry=None: lineage)

    context = collide.load_registry_context()

    assert context["safe_to_run"] is True
    assert ("zhb", "clear") in context["verified"]
    assert ("zhb", "clear") in context["anchors"]
    assert ("zhb", "canonical_alias_only") in context["verified"]
    assert ("zhb", "canonical_alias_only") in context["anchors"]
    for code in (
        "missing",
        "placeholder",
        "meaning_conflict",
        "unit_conflict",
        "alignment_ambiguity",
    ):
        assert ("zhb", code) not in context["verified"]
        assert ("zhb", code) not in context["anchors"]
        assert ("zhb", code) in context["verified_target_exclusions"]
    assert context["unresolved_verified_metadata"] == 5

    target_exclusions = context["verified"] | context["verified_target_exclusions"]
    store = {
        f"zhb.{code}": {"is_identifier": False, "is_constant": False, "type": "num"}
        for code in (
            "missing",
            "placeholder",
            "meaning_conflict",
            "unit_conflict",
            "alignment_ambiguity",
        )
    }
    left_ids, _right_ids = collide.select_collision_fields(
        store,
        target_exclusions,
        context["disproved"],
        context["anchors"],
        exploratory=False,
        contract_anchors=context["contract_anchors"],
    )
    assert left_ids == []


def test_zhb_endpoint_verified_fields_map_to_nested_runtime_paths(monkeypatch, tmp_path):
    registry_path = tmp_path / "registry.json"
    registry_path.write_text(
        json.dumps(
            {
                "source_fields": [
                    {
                        "source": "ZHB-tdxstat",
                        "code": "pe_lyr",
                        "status": "verified",
                    },
                    {
                        "source": "ZHB-tdxstat2",
                        "code": "high_52w",
                        "status": "verified",
                        "meaning": "52周最高价",
                        "unit": "元",
                    },
                    {
                        "source": "ZHB-tipinfo",
                        "code": "[10]",
                        "status": "verified",
                        "canonical": "[10]",
                        "meaning": "最近跌停日期",
                        "unit": "日期",
                    },
                    {
                        "source": "ZHB-tipinfo",
                        "code": "[13]",
                        "status": "verified",
                        "canonical": "[13]",
                        "meaning": "最近解禁日期",
                        "unit": "日期",
                    },
                    {
                        "source": "ZHB-tipinfo",
                        "code": "[14]",
                        "status": "verified",
                        "canonical": "[14]",
                        "meaning": "对应限售股上市流通事件的股份数量",
                        "unit": "万股",
                    },
                ],
                "mappings": [],
            }
        ),
        encoding="utf-8",
    )
    lineage = {
        "sources": {
            source: {
                "runtime_aliases": ["zhb"],
                "anchor_eligible": True,
                "independence_status": "confirmed",
                "independence_family": "tdx",
            }
            for source in ("ZHB-tdxstat", "ZHB-tdxstat2", "ZHB-tipinfo")
        },
        "runtime_sources": {
            "zhb": {"independence_status": "confirmed", "independence_family": "tdx"}
        },
        "source_aliases": {},
    }
    monkeypatch.setattr(collide, "REG_PATH", str(registry_path))
    monkeypatch.setattr(collide.SLA, "load_source_lineage", lambda registry=None: lineage)

    context = collide.load_registry_context()

    assert ("zhb", "stat.pe_lyr") in context["verified_target_exclusions"]
    assert ("zhb", "stat.pe_lyr") not in context["verified"]
    assert ("zhb", "stat.pe_lyr") not in context["anchors"]
    assert ("zhb", "stat2.high_52w") in context["verified"]
    assert ("zhb", "stat2.high_52w") in context["anchors"]
    assert ("zhb", "tipinfo.dt_date_recent") in context["verified"]
    assert ("zhb", "tipinfo.unlock_date") in context["verified"]
    assert ("zhb", "tipinfo.unlock_shares_wan") in context["verified"]
    assert ("zhb", "tipinfo.dt_date_recent") in context["verified_target_exclusions"]
    assert ("zhb", "tipinfo.unlock_date") in context["verified_target_exclusions"]
    assert ("zhb", "tipinfo.unlock_shares_wan") in context["verified_target_exclusions"]

    store = {
        field_id: {"is_identifier": False, "is_constant": False, "type": "num"}
        for field_id in (
            "zhb.stat.pe_lyr",
            "zhb.stat2.high_52w",
            "zhb.tipinfo.dt_date_recent",
            "zhb.tipinfo.unlock_date",
            "zhb.tipinfo.unlock_shares_wan",
        )
    }
    left_ids, right_ids = collide.select_collision_fields(
        store,
        context["verified"] | context["verified_target_exclusions"],
        context["disproved"],
        context["anchors"],
        exploratory=False,
        contract_anchors=context["contract_anchors"],
    )

    assert left_ids == []
    assert "zhb.stat.pe_lyr" not in right_ids
    assert "zhb.stat2.high_52w" in right_ids
    assert "zhb.tipinfo.unlock_shares_wan" in right_ids

    date_store = {
        field_id: {
            "vals": {("600519", "T:20261112"): "20181029"},
            "sample_meta": {},
            "is_date_value_candidate": True,
            "information_state": "variable",
            "n_observed": 1,
            "n_nonblank": 1,
            "n_missing_or_blank": 0,
            "n_distinct": 1,
            "date_value_match_count": 1,
            "date_value_ratio": 1.0,
            "date_value_formats": {"YYYYMMDD": 1},
            "date_value_examples": ["2018-10-29"],
        }
        for field_id in ("zhb.tipinfo.dt_date_recent", "zhb.tipinfo.unlock_date")
    }
    queues = collide._build_semantic_review_queues(
        date_store,
        context["verified"] | context["verified_target_exclusions"],
        context["disproved"],
    )
    assert queues["date_value_candidates"] == []


def test_verified_zhb_full_view_alias_exits_targets_even_with_duplicate_owners(
    monkeypatch, tmp_path
):
    registry_path = tmp_path / "registry.json"
    registry_path.write_text(
        json.dumps(
            {
                "source_fields": [
                    {
                        "source": "ZHB-tdxstat",
                        "code": "stat.change_20k_bar",
                        "status": "verified",
                        "canonical": "change_20k_bar",
                        "meaning": "近20根K线涨跌幅",
                        "unit": "%",
                    },
                    {
                        "source": "ZHB-tdxstat",
                        "code": "stat.code",
                        "status": "verified",
                        "canonical": "stock_code",
                        "meaning": "证券代码",
                        "unit": "-",
                    },
                    {
                        "source": "ZHB-tdxstat2",
                        "code": "stat2.code",
                        "status": "verified",
                        "canonical": "stock_code",
                        "meaning": "证券代码",
                        "unit": "-",
                    },
                ],
                "mappings": [],
            }
        ),
        encoding="utf-8",
    )
    lineage = {
        "sources": {
            source: {
                "runtime_aliases": ["zhb"],
                "anchor_eligible": False,
                "independence_status": "unconfirmed",
                "independence_family": None,
            }
            for source in ("ZHB-tdxstat", "ZHB-tdxstat2")
        },
        "runtime_sources": {"zhb": {"independence_status": "unconfirmed"}},
        "source_aliases": {},
    }
    monkeypatch.setattr(collide, "REG_PATH", str(registry_path))
    monkeypatch.setattr(collide.SLA, "load_source_lineage", lambda registry=None: lineage)

    context = collide.load_registry_context()
    target_exclusions = context["verified"] | context["verified_target_exclusions"]
    assert collide.is_verified("zhb.full.change_20k_bar", context["verified"])
    assert not collide.is_verified("zhb.full.code", context["verified"])
    assert ("zhb", "full.code") in context["verified_target_exclusions"]
    assert ("zhb", "full.code") not in context["anchors"]
    assert context["resolved_ambiguous_full_views"][("zhb", "full.code")] == ["verified"]

    store = {
        field_id: {"is_identifier": False, "is_constant": False, "type": "num"}
        for field_id in ("zhb.full.change_20k_bar", "zhb.full.code")
    }
    left_ids, _ = collide.select_collision_fields(
        store,
        target_exclusions,
        context["disproved"],
        context["anchors"],
        exploratory=False,
        contract_anchors=context["contract_anchors"],
    )

    assert left_ids == []


def test_zhb_full_view_remains_a_target_when_any_owner_is_unverified(monkeypatch, tmp_path):
    registry_path = tmp_path / "registry.json"
    registry_path.write_text(
        json.dumps(
            {
                "source_fields": [
                    {
                        "source": "ZHB-tdxstat",
                        "code": "shared_value",
                        "status": "verified",
                        "canonical": "known_value",
                        "meaning": "已确认值",
                        "unit": "元",
                    },
                    {
                        "source": "ZHB-tdxstat2",
                        "code": "shared_value",
                        "status": "unverified",
                    },
                ],
                "mappings": [],
            }
        ),
        encoding="utf-8",
    )
    lineage = {
        "sources": {
            source: {
                "runtime_aliases": ["zhb"],
                "anchor_eligible": False,
                "independence_status": "unconfirmed",
                "independence_family": None,
            }
            for source in ("ZHB-tdxstat", "ZHB-tdxstat2")
        },
        "runtime_sources": {"zhb": {"independence_status": "unconfirmed"}},
        "source_aliases": {},
    }
    monkeypatch.setattr(collide, "REG_PATH", str(registry_path))
    monkeypatch.setattr(collide.SLA, "load_source_lineage", lambda registry=None: lineage)

    context = collide.load_registry_context()
    assert ("zhb", "full.shared_value") not in context["verified_target_exclusions"]
    assert ("zhb", "full.shared_value") in context["unverified_targets"]
    left_ids, _ = collide.select_collision_fields(
        {
            "zhb.full.shared_value": {
                "is_identifier": False,
                "is_constant": False,
                "type": "num",
            }
        },
        context["verified"] | context["verified_target_exclusions"],
        context["disproved"],
        context["anchors"],
        exploratory=False,
        contract_anchors=context["contract_anchors"],
        target_identities=context["unverified_targets"],
    )
    assert left_ids == ["zhb.full.shared_value"]


def test_disproved_zhb_full_view_stays_out_of_cracking_targets(monkeypatch, tmp_path):
    registry_path = tmp_path / "registry.json"
    registry_path.write_text(
        json.dumps(
            {
                "source_fields": [
                    {
                        "source": "ZHB-tdxstat",
                        "code": "duplicate_value",
                        "status": "disproved",
                    },
                    {
                        "source": "ZHB-tdxstat",
                        "code": "stat.duplicate_value",
                        "status": "disproved",
                    },
                ],
                "mappings": [],
            }
        ),
        encoding="utf-8",
    )
    lineage = {
        "sources": {
            "ZHB-tdxstat": {
                "runtime_aliases": ["zhb"],
                "anchor_eligible": False,
                "independence_status": "unconfirmed",
                "independence_family": None,
            }
        },
        "runtime_sources": {"zhb": {"independence_status": "unconfirmed"}},
        "source_aliases": {},
    }
    monkeypatch.setattr(collide, "REG_PATH", str(registry_path))
    monkeypatch.setattr(collide.SLA, "load_source_lineage", lambda registry=None: lineage)

    context = collide.load_registry_context()
    assert ("zhb", "full.duplicate_value") in context["disproved"]
    assert context["resolved_ambiguous_full_views"][("zhb", "full.duplicate_value")] == [
        "disproved"
    ]
    left_ids, _ = collide.select_collision_fields(
        {
            "zhb.full.duplicate_value": {
                "is_identifier": False,
                "is_constant": False,
                "type": "num",
            }
        },
        context["verified"] | context["verified_target_exclusions"],
        context["disproved"],
        context["anchors"],
        exploratory=False,
        contract_anchors=context["contract_anchors"],
    )
    assert left_ids == []


def test_retired_legacy_path_does_not_suppress_current_route_alias(monkeypatch, tmp_path):
    registry_path = tmp_path / "registry.json"
    registry_path.write_text(
        json.dumps(
            {
                "source_fields": [
                    {
                        "source": "开盘红",
                        "code": "net_inflow",
                        "status": "unverified",
                    },
                    {
                        "source": "开盘红(Levistock适配)",
                        "code": "net_inflow",
                        "status": "disproved",
                        "status_resolution": "retired_legacy_path",
                    },
                ],
                "mappings": [],
            }
        ),
        encoding="utf-8",
    )
    lineage = {
        "sources": {
            "开盘红": {
                "runtime_aliases": ["kph"],
                "anchor_eligible": True,
                "independence_status": "confirmed",
                "independence_family": "kph",
            },
            "开盘红(Levistock适配)": {
                "runtime_aliases": ["kph"],
                "anchor_eligible": True,
                "independence_status": "confirmed",
                "independence_family": "kph",
            },
        },
        "runtime_sources": {"kph": {"independence_status": "confirmed"}},
        "source_aliases": {},
    }
    monkeypatch.setattr(collide, "REG_PATH", str(registry_path))
    monkeypatch.setattr(collide.SLA, "load_source_lineage", lambda registry=None: lineage)

    context = collide.load_registry_context()
    assert ("kph", "net_inflow") in context["unverified_targets"]
    assert ("kph", "net_inflow") not in context["disproved"]
    assert context["retired_legacy_path_count"] == 1

    left_ids, _ = collide.select_collision_fields(
        {
            "kph.net_inflow": {
                "is_identifier": False,
                "is_constant": False,
                "is_low_information": False,
                "type": "num",
            }
        },
        context["verified"] | context["verified_target_exclusions"],
        context["disproved"],
        context["anchors"],
        contract_anchors=context["contract_anchors"],
        target_identities=context["unverified_targets"],
    )

    assert left_ids == ["kph.net_inflow"]


def test_verified_zhb_full_view_adjudication_resolves_duplicate_leaf_owner(monkeypatch, tmp_path):
    registry_path = tmp_path / "registry.json"
    registry_path.write_text(
        json.dumps(
            {
                "source_fields": [
                    {
                        "source": "ZHB-tdxstat",
                        "code": "change_pct",
                        "status": "verified",
                        "canonical": "change_pct",
                        "meaning": "当日涨跌幅",
                        "unit": "%",
                        "adjudications": [
                            {
                                "id": "verified-full-view-change-pct",
                                "action": "verify",
                                "status": "verified",
                                "candidate": {
                                    "left": "zhb.full.change_pct",
                                    "right": "tencent[32]",
                                },
                            }
                        ],
                    },
                    {
                        "source": "ZHB-tdxstat",
                        "code": "stat.change_pct",
                        "status": "verified",
                        "canonical": "stat.change_pct",
                        "meaning": "涨跌幅",
                        "unit": "%",
                    },
                    {
                        "source": "腾讯(qt.gtimg)",
                        "code": "[32]",
                        "status": "verified",
                        "canonical": "change_pct",
                        "meaning": "涨跌幅",
                        "unit": "%",
                    },
                    {
                        "source": "腾讯(qt.gtimg)",
                        "code": "[33]",
                        "status": "verified",
                        "canonical": "high",
                        "meaning": "最高价",
                        "unit": "元",
                    },
                ],
                "mappings": [
                    {
                        "from": {"source": "ZHB-tdxstat", "code": "change_pct"},
                        "to": {"source": "腾讯(qt.gtimg)", "code": "[32]"},
                        "relation": "same_number_same_meaning",
                    },
                    {
                        "from": {"source": "ZHB-tdxstat", "code": "change_pct"},
                        "to": {"source": "腾讯(qt.gtimg)", "code": "[33]"},
                        "relation": "cross_number_diff_meaning",
                    },
                ],
            }
        ),
        encoding="utf-8",
    )
    lineage = {
        "sources": {
            source: {
                "runtime_aliases": [alias],
                "anchor_eligible": False,
                "independence_status": "unconfirmed",
                "independence_family": None,
            }
            for source, alias in (
                ("ZHB-tdxstat", "zhb"),
                ("腾讯(qt.gtimg)", "tencent"),
            )
        },
        "runtime_sources": {
            "zhb": {"independence_status": "unconfirmed"},
            "tencent": {"independence_status": "unconfirmed"},
        },
        "source_aliases": {},
    }
    monkeypatch.setattr(collide, "REG_PATH", str(registry_path))
    monkeypatch.setattr(collide.SLA, "load_source_lineage", lambda registry=None: lineage)

    context = collide.load_registry_context()

    assert ("zhb", "full.change_pct") in context["verified"]
    assert ("zhb", "stat.change_pct") in context["verified"]
    assert (
        "zhb",
        "full.change_pct",
        "tencent",
        "[32]",
    ) in context["known_mappings"]
    assert (
        "tencent",
        "[32]",
        "zhb",
        "full.change_pct",
    ) in context["known_mappings"]
    assert ("zhb", "full.change_pct", "tencent", "[33]") not in context["known_mappings"]
    assert ("tencent", "[33]", "zhb", "full.change_pct") not in context["known_mappings"]

    store = {
        field_id: {"is_identifier": False, "is_constant": False, "type": "num"}
        for field_id in (
            "zhb.full.change_pct",
            "zhb.stat.change_pct",
            "tencent[32]",
        )
    }
    left_ids, _ = collide.select_collision_fields(
        store,
        context["verified"] | context["verified_target_exclusions"],
        context["disproved"],
        context["anchors"],
        exploratory=False,
        contract_anchors=context["contract_anchors"],
    )
    assert "zhb.full.change_pct" not in left_ids


def test_default_field_selection_uses_only_verified_independent_anchors():
    store = {
        field_id: {
            "is_identifier": False,
            "is_constant": False,
            "type": "num",
        }
        for field_id in (
            "tdx.quote_full.amount_wan",
            "tdx.amount_wan",
            "sina.amount_wan",
            "tdx.disproved_field",
        )
    }
    verified = {("tdx", "quote_full.amount_wan")}
    anchors = {("tdx", "quote_full.amount_wan")}
    disproved = {("tdx", "disproved_field")}

    left, right = collide.select_collision_fields(
        store, verified, disproved, anchors, exploratory=False
    )

    assert left == ["tdx.amount_wan", "sina.amount_wan"]
    assert right == ["tdx.quote_full.amount_wan"]


def test_all_missing_or_blank_fields_do_not_reenter_collision_targets():
    store = {
        "tencent[29]": {
            "is_identifier": False,
            "is_constant": False,
            "is_low_information": True,
            "information_state": "all_missing_or_blank",
            "type": "enum",
        },
        "tencent[55]": {
            "is_identifier": False,
            "is_constant": False,
            "is_low_information": True,
            "information_state": "all_missing_or_blank",
            "type": "enum",
        },
        "push2.f1": {
            "is_identifier": False,
            "is_constant": False,
            "is_low_information": False,
            "information_state": "variable",
            "type": "num",
        },
    }

    left, right = collide.select_collision_fields(
        store, verified=set(), disproved=set(), anchors=set(), exploratory=False
    )

    assert left == ["push2.f1"]
    assert right == []


def test_exploratory_selection_includes_unknowns_but_does_not_promote_matches():
    store = {
        field_id: {"is_identifier": False, "is_constant": False, "type": "num"}
        for field_id in ("tdx.unknown", "sina.unknown", "tdx.disproved")
    }

    left, right = collide.select_collision_fields(
        store,
        verified=set(),
        disproved={("tdx", "disproved")},
        anchors=set(),
        exploratory=True,
    )
    result = {"level": "L1-U"}

    assert left == ["tdx.unknown", "sina.unknown"]
    assert right == ["tdx.unknown", "sina.unknown"]
    assert collide.mark_exploratory_candidate(result, right_is_anchor=False)
    assert result == {
        "level": "L4",
        "exploratory": True,
        "adjudication_progress": "diagnostic_only",
        "match_class": "exploratory_non_anchor_match",
    }


def test_verified_anchor_candidate_is_not_downgraded():
    result = {"level": "L1"}

    assert not collide.mark_exploratory_candidate(result, right_is_anchor=True)
    assert result == {"level": "L1"}


def test_missing_registry_disables_collision_context(monkeypatch, tmp_path):
    monkeypatch.setattr(collide, "REG_PATH", str(tmp_path / "missing_registry.json"))

    context = collide.load_registry_context()

    assert context["safe_to_run"] is False
    assert context["verified"] == set()
    assert context["anchors"] == set()
    assert context["diagnostics"]


def test_collision_gate_rejects_same_source_mirror_fields():
    left, right = _daily_fields(["20260924", "20260928", "20260929"])
    left["src"] = "push2"
    right["src"] = "push2_full"

    assert collide.collide_pair(left, right) is None


def test_missing_source_provenance_cannot_create_l1():
    left, right = _daily_fields(["20260924", "20260928", "20260929"])
    right["src"] = ""

    result = collide.collide_pair(left, right)

    assert result is not None
    assert result["level"] == "L4"


def test_method_candidates_keep_metrics_dates_and_source_provenance():
    left_values = {}
    right_values = {}
    for index in range(20):
        key = (f"{index:06d}", "T:20260929")
        left_values[key] = index + 1
        right_values[key] = 2 * (index + 1) + 3
    left = _field(left_values, "tdx")
    right = _field(right_values, "sina")

    candidate = collide.method_candidates_for_pair(
        "tdx.close_price", "sina.close_price", left, right
    )

    assert candidate is not None
    methods = {method["method"] for method in candidate["methods"]}
    assert {"robust_correlation", "affine_formula", "semantic_label"} <= methods
    assert candidate["sample_dates"] == ["T:20260929"]
    assert candidate["evidence_sources"] == ["sina", "tdx"]
    assert candidate["distinct_security_count"] == 20


def test_method_candidate_rejects_repeated_observations_from_only_two_securities():
    left_values = {}
    right_values = {}
    for day_index in range(10):
        day = f"202610{day_index + 1:02d}"
        left_values[("000007", f"T:{day}")] = day_index + 1
        left_values[("000011", f"T:{day}")] = day_index + 101
        right_values[("000007", f"T:{day}")] = 1.8988
        right_values[("000011", f"T:{day}")] = 1.3186
    left = _field(left_values, "ulist239")
    right = _field(right_values, "event_dc")

    candidate, reason = collide._method_candidate_for_pair(
        "ulist239.f63", "event_dc.ipo_calendar[].TURNOVERRATE", left, right
    )

    assert candidate is None
    assert reason == "insufficient_distinct_securities"


def test_range_disjoint_unit_conversion_pairs_remain_eligible_for_analysis(monkeypatch):
    left, right = _daily_fields(["20260924", "20260928", "20260929"], ratio=10_000)
    right["src"] = "tencent"
    monkeypatch.setattr(collide, "are_independent_sources", lambda _left, _right: True)
    store = {"tdx.finance_info.zhongguben": left, "tencent[73]": right}
    collide.classify(store)

    eligible, reason = collide._pair_analysis_eligibility(left, right)
    candidate = collide.method_candidates_for_pair(
        "tdx.finance_info.zhongguben", "tencent[73]", left, right
    )
    result = collide.collide_pair(left, right)

    assert left["vmax"] < right["vmin"]
    assert eligible is True
    assert reason == "range_disjoint"
    assert candidate is not None
    assert result is not None
    assert result["level"] == "L1-U"
    assert result["ratio"] == 10_000


def test_known_mapping_control_excludes_cross_provider_pairs(monkeypatch):
    left, right = _daily_fields(["20260924", "20260928", "20260929"], ratio=10_000)
    right["src"] = "tencent"
    monkeypatch.setattr(collide, "are_independent_sources", lambda _left, _right: True)
    store = {"tdx.zongguben": left, "tencent[73]": right}
    collide.classify(store)
    mappings = {("tdx", "zongguben", "tencent", "[73]")}

    positive = collide._known_mapping_candidate_controls(store, mappings)["positive_control"]

    assert positive["eligible_numeric_pairs"] == 0
    assert positive["cross_or_unconfirmed_provider_pairs"] == 1


def test_known_mapping_control_evaluates_same_provider_routes(monkeypatch):
    monkeypatch.setattr(collide, "_SOURCE_LINEAGE", collide.SLA.load_source_lineage())
    left, right = _daily_fields(["20260924", "20260928", "20260929"], ratio=10_000)
    right["src"] = "eltdx"
    store = {"tdx.zongguben": left, "eltdx.zongguben": right}
    collide.classify(store)
    mappings = {("tdx", "zongguben", "eltdx", "zongguben")}

    positive = collide._known_mapping_candidate_controls(store, mappings)["positive_control"]

    assert positive["eligible_numeric_pairs"] == 1
    assert positive["range_disjoint_pairs"] == 1
    assert positive["with_method_signal"] == 1


def test_candidate_frontier_preserves_a_best_candidate_per_target():
    def candidate(left, right, sample_count):
        return {
            "left": left,
            "right": right,
            "methods": [{"method": "robust_correlation", "pearson": 0.99}],
            "sample_count": sample_count,
            "sample_dates": ["T:20261019"],
            "evidence_sources": ["source-a", "source-b"],
            "sample_codes": ["600000"],
        }

    first = candidate("unknown.a", "anchor.a1", 50)
    omitted_for_a = candidate("unknown.a", "anchor.a2", 40)
    omitted_for_b = candidate("unknown.b", "anchor.b1", 35)
    by_left = {
        "unknown.a": [first, omitted_for_a],
        "unknown.b": [omitted_for_b],
    }

    frontier = collide.select_method_candidate_frontier(by_left, [first])

    assert {(row["left"], row["right"]) for row in frontier} == {
        ("unknown.a", "anchor.a2"),
        ("unknown.b", "anchor.b1"),
    }


def test_candidate_summary_preserves_method_specific_evidence():
    method = {
        "method": "per_stock_time_series",
        "median_abs_pearson": 0.91,
        "sign_consistency": 1.0,
        "stocks": 8,
        "sample_dates": ["T:20261009", "T:20261012", "T:20261013"],
        "stock_correlations": [{"code": f"600{index:03d}", "pearson": 0.9} for index in range(8)],
    }
    candidate = {
        "left": "unknown.field",
        "right": "anchor.field",
        "methods": [method],
        "sample_count": 24,
        "sample_dates": method["sample_dates"],
        "evidence_sources": ["anchor"],
    }

    summary = collide._method_candidate_summary(candidate)

    assert summary["methods"][0]["sample_dates"] == method["sample_dates"]
    assert summary["methods"][0]["median_abs_pearson"] == 0.91
    assert len(summary["methods"][0]["stock_correlations"]) == 5


def test_formula_candidates_require_out_of_stock_validation():
    random = __import__("random").Random(20261020)
    left_values = {}
    price_values = {}
    shares_values = {}
    days = ("20261009", "20261012", "20261013", "20261014")
    for stock_index in range(20):
        code = f"600{stock_index:03d}"
        shares = random.uniform(10, 1000)
        for day in days:
            key = (code, f"T:{day}")
            price = random.uniform(5, 200)
            price_values[key] = price
            shares_values[key] = shares
            left_values[key] = price * shares * 1000 + 2

    def numeric_field(values, source):
        return {
            "vals": values,
            "src": source,
            "type": "num",
            "sample_meta": {
                key: {"phase": "closed", "as_of_date_origin": "source_as_of"} for key in values
            },
        }

    store = {
        "unknown.target": numeric_field(left_values, "unknown"),
        "tencent.price": numeric_field(price_values, "tencent"),
        "fuyao.shares": numeric_field(shares_values, "fuyao"),
    }
    formulas, stats = collide.formula_candidates_for_target(
        "unknown.target",
        store,
        [{"right": "tencent.price"}, {"right": "fuyao.shares"}],
    )

    assert stats["tested"] > 0
    assert formulas
    assert formulas[0]["operator"] == "product"
    assert formulas[0]["validation_r2"] >= 0.985
    assert formulas[0]["adjudication_status"] == "candidate_only"


def test_discriminating_sample_prefers_stock_with_out_of_sample_disagreement():
    left_values = {}
    first_values = {}
    second_values = {}
    days = ("20261009", "20261012", "20261013")
    for stock_index in range(20):
        code = f"600{stock_index:03d}"
        for day_index, day in enumerate(days):
            key = (code, f"T:{day}")
            value = 100 + stock_index * 50 + day_index * 3
            left_values[key] = value
            first_values[key] = value
            second_values[key] = value + (500 if stock_index == 0 else 0)

    def numeric_field(values, source):
        return {
            "vals": values,
            "src": source,
            "type": "num",
            "sample_meta": {
                key: {"phase": "closed", "as_of_date_origin": "source_as_of"} for key in values
            },
        }

    store = {
        "unknown.target": numeric_field(left_values, "unknown"),
        "anchor.first": numeric_field(first_values, "anchor-a"),
        "anchor.second": numeric_field(second_values, "anchor-b"),
    }

    suggestion = collide.discriminating_sample_for_target(
        "unknown.target",
        store,
        [{"right": "anchor.first"}, {"right": "anchor.second"}],
    )

    assert suggestion["status"] == "prioritize_recheck"
    assert suggestion["stock_code"] == "600000"
    assert suggestion["normalized_prediction_spread"] > 0.02


def test_local_field_coverage_index_maps_status_and_date_evidence(tmp_path, monkeypatch):
    old_folder = tmp_path / "docs" / "field_verification" / "20261012"
    old_folder.mkdir(parents=True)
    (old_folder / "meta.json").write_text(
        json.dumps(
            {
                "data_date": "2026-10-12",
                "sources": {"foo": {"status": "blocked"}},
            }
        ),
        encoding="utf-8",
    )
    folder = tmp_path / "docs" / "field_verification" / "20261019"
    folder.mkdir(parents=True)
    coverage_dir = tmp_path / ".tmp" / "field_evidence_coverage"
    coverage_dir.mkdir(parents=True)
    meta = {
        "data_date": "2026-10-19",
        "sources": {"foo": {"status": "partial"}},
        "field_evidence_coverage": {"report_date": "2026-10-19", "status": "ok"},
    }
    coverage = {
        "fields": [
            {
                "source": "Foo",
                "code": "bar",
                "registry_status": "unverified",
                "identity_status": "mapped",
                "runtime_aliases": ["foo"],
                "independence_family": "family-b",
                "independence_status": "confirmed",
                "anchor_eligible": True,
                "source_as_of_days": ["T:20261019"],
                "candidate_days": ["T:20261019"],
                "source_as_of_sample_counts": {"T:20261019": 20},
                "source_statuses": ["ok"],
            }
        ]
    }
    (folder / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    (coverage_dir / "coverage_20261019.json").write_text(json.dumps(coverage), encoding="utf-8")
    monkeypatch.setattr(collide, "ROOT", str(tmp_path))

    index = collide.load_field_coverage_index(
        [
            str(old_folder),
            collision_dates.CaptureFolder(
                name=folder.name,
                path=str(folder),
                folder_date=date(2026, 10, 19),
                capture_date=date(2026, 10, 19),
                market_date=date(2026, 10, 19),
                meta=meta,
                market_date_origin="meta.data_date",
            ),
        ],
        ["2026-10-19"],
        date(2026, 10, 13),
        date(2026, 10, 19),
    )
    target = collide._coverage_records_for_target("foo.bar", index)

    assert index["summary"]["detail_status"] == "available"
    assert index["source_statuses"]["foo"]["non_ok_dates"] == ["20261019"]
    assert target["source_count"] == 1
    assert "independent_anchor_families" not in target
    assert target["source_as_of_days"] == ["T:20261019"]


def test_local_field_coverage_uses_current_registry_status_over_stale_cache(tmp_path, monkeypatch):
    folder = tmp_path / "docs" / "field_verification" / "20261019"
    folder.mkdir(parents=True)
    coverage_dir = tmp_path / ".tmp" / "field_evidence_coverage"
    coverage_dir.mkdir(parents=True)
    meta = {
        "data_date": "2026-10-19",
        "field_evidence_coverage": {"report_date": "2026-10-19", "status": "ok"},
    }
    (folder / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    (coverage_dir / "coverage_20261019.json").write_text(
        json.dumps(
            {
                "fields": [
                    {
                        "source": "Foo",
                        "code": "bar",
                        "registry_status": "unverified",
                        "runtime_aliases": ["foo"],
                        "source_as_of_days": ["T:20261019"],
                        "candidate_days": ["T:20261019"],
                        "source_as_of_sample_counts": {"T:20261019": 20},
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(collide, "ROOT", str(tmp_path))

    index = collide.load_field_coverage_index(
        [str(folder)],
        ["2026-10-19"],
        date(2026, 10, 13),
        date(2026, 10, 19),
        registry_statuses={("Foo", "bar"): "verified"},
    )
    target = collide._coverage_records_for_target("foo.bar", index)

    assert target["sources"][0]["registry_status"] == "verified"
    assert index["summary"]["stale_registry_status_count"] == 1
    assert any("已按当前逐源注册表状态校正" in item for item in index["diagnostics"])


def test_stale_field_coverage_cache_is_refreshed_before_collision_triage(tmp_path):
    folder = tmp_path / "docs" / "field_verification" / "20261019"
    folder.mkdir(parents=True)
    coverage_dir = tmp_path / ".tmp" / "field_evidence_coverage"
    coverage_dir.mkdir(parents=True)
    meta = {
        "data_date": "2026-10-19",
        "field_evidence_coverage": {"report_date": "2026-10-19", "status": "ok"},
    }
    (folder / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    cache_path = coverage_dir / "coverage_20261019.json"
    cache_path.write_text(
        json.dumps({"fields": [], "summary": {"input_fingerprint": "old"}}),
        encoding="utf-8",
    )
    fresh_fingerprint = "current-registry-policy-fingerprint"

    def refresh(folder_path, metadata):
        cache_path.write_text(
            json.dumps(
                {
                    "summary": {"input_fingerprint": fresh_fingerprint},
                    "fields": [
                        {
                            "source": "Foo",
                            "code": "bar",
                            "registry_status": "unverified",
                            "identity_status": "mapped",
                            "runtime_aliases": ["foo"],
                            "source_as_of_days": ["T:20261019"],
                            "candidate_days": ["T:20261019"],
                            "source_as_of_sample_counts": {"T:20261019": 20},
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )
        return {"status": "ok"}

    index = collision_candidate_triage.load_field_coverage_index(
        [str(folder)],
        ["2026-10-19"],
        date(2026, 10, 13),
        date(2026, 10, 19),
        str(coverage_dir),
        refresh_stale_cache=True,
        cache_fingerprint=fresh_fingerprint,
        refresh_coverage=refresh,
    )

    assert index["summary"]["cache_refresh_count"] == 1
    assert index["summary"]["cache_refresh_failures"] == 0
    assert index["records"][("Foo", "bar")]["source_as_of_days"] == {"T:20261019"}


def test_malformed_field_coverage_summary_is_refreshed_without_crashing(tmp_path):
    folder = tmp_path / "docs" / "field_verification" / "20261019"
    folder.mkdir(parents=True)
    coverage_dir = tmp_path / ".tmp" / "field_evidence_coverage"
    coverage_dir.mkdir(parents=True)
    meta = {"data_date": "2026-10-19"}
    (folder / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    cache_path = coverage_dir / "coverage_20261019.json"
    cache_path.write_text(json.dumps({"fields": [], "summary": []}), encoding="utf-8")
    fresh_fingerprint = "current-registry-policy-fingerprint"

    def refresh(folder_path, metadata):
        cache_path.write_text(
            json.dumps({"summary": {"input_fingerprint": fresh_fingerprint}, "fields": []}),
            encoding="utf-8",
        )
        return {"status": "ok"}

    index = collision_candidate_triage.load_field_coverage_index(
        [str(folder)],
        ["2026-10-19"],
        date(2026, 10, 13),
        date(2026, 10, 19),
        str(coverage_dir),
        refresh_stale_cache=True,
        cache_fingerprint=fresh_fingerprint,
        refresh_coverage=refresh,
    )

    assert index["summary"]["cache_refresh_count"] == 1
    assert index["summary"]["cache_refresh_failures"] == 0
    assert index["summary"]["detail_status"] == "available"


def test_candidate_triage_reports_provider_local_contract_scope():
    triage = collide.build_candidate_triage(
        ["unknown.target"],
        {},
        {"unknown.target": {"contract_anchor_pairs": 2}},
        {},
        {
            "records": {
                "Foo.target": {
                    "source": "Foo",
                    "code": "target",
                    "runtime_aliases": {"unknown"},
                    "source_as_of_days": set(),
                    "candidate_days": set(),
                }
            },
            "summary": {"coverage_detail_files": 1},
        },
        {},
        {},
    )

    target = triage["targets"][0]
    assert target["status"] == "no_current_method_signal"
    assert target["pair_counts"]["contract_anchor_pairs"] == 2
    assert triage["summary"]["targets_with_same_provider_contract_comparisons"] == 1


def test_candidate_triage_prioritizes_independent_sample_gap_over_partial_lineage_skips():
    triage = collide.build_candidate_triage(
        ["ulist239.f63"],
        {},
        {
            "ulist239.f63": {
                "contract_anchor_pairs": 68,
                "unknown_lineage_skips": 28,
                "insufficient_numeric_samples": 34,
                "insufficient_distinct_security_pairs": 31,
            }
        },
        {},
        {
            "records": {
                "东财-ulist239.f63": {
                    "source": "东财-ulist239(np/get)",
                    "code": "f63",
                    "runtime_aliases": {"ulist239"},
                    "source_as_of_days": {"T:20261203"},
                    "candidate_days": {"T:20261203"},
                }
            },
            "summary": {"coverage_detail_files": 1},
        },
        {},
        {},
    )

    assert triage["targets"][0]["status"] == "insufficient_independent_securities"


def test_candidate_triage_routes_unpaired_fields_to_source_local_semantics():
    triage = collide.build_candidate_triage(
        ["unknown.target"],
        {},
        {},
        {},
        {"records": {}, "summary": {"coverage_detail_files": 0}},
        {},
        {},
    )

    assert triage["targets"][0]["status"] == "source_local_semantics_required"


def test_candidate_lineage_skips_do_not_mislabel_confirmed_target_source():
    triage = collide.build_candidate_triage(
        ["kph.market_cap"],
        {},
        {"kph.market_cap": {"unknown_lineage_skips": 5}},
        {},
        {
            "records": {
                "开盘红::market_cap": {
                    "source": "开盘红",
                    "code": "market_cap",
                    "runtime_aliases": {"kph"},
                    "source_as_of_days": {"T:20261211"},
                    "candidate_days": {"T:20261211"},
                    "independence_family": "kph",
                    "independence_status": "confirmed",
                }
            },
            "summary": {"coverage_detail_files": 1},
        },
        {},
        {},
    )

    target = triage["targets"][0]
    assert target["status"] == "unconfirmed_candidate_lineage_skips"
    assert target["coverage"]["sources"][0]["independence_status"] == "confirmed"


def test_unconfirmed_target_lineage_remains_a_source_lineage_gap():
    triage = collide.build_candidate_triage(
        ["unknown.market_cap"],
        {},
        {"unknown.market_cap": {"unknown_lineage_skips": 5}},
        {},
        {
            "records": {
                "unknown::market_cap": {
                    "source": "unknown",
                    "code": "market_cap",
                    "runtime_aliases": {"unknown"},
                    "source_as_of_days": {"T:20261211"},
                    "candidate_days": {"T:20261211"},
                    "independence_family": None,
                    "independence_status": "unconfirmed",
                }
            },
            "summary": {"coverage_detail_files": 1},
        },
        {},
        {},
    )

    assert triage["targets"][0]["status"] == "source_lineage_gap"


def test_candidate_triage_markdown_renders_evidence_and_control_summaries():
    triage = {
        "summary": {
            "target_count": 1,
            "targets_with_method_candidates": 1,
            "targets_without_method_candidates": 0,
            "targets_with_multiple_candidates": 1,
            "candidate_pairs_generated": 4,
            "global_details_retained": 2,
            "global_detail_limit": 500,
            "field_frontier_details_retained": 1,
            "candidate_pairs_without_full_detail": 0,
            "method_candidate_inventory_count": 3,
            "candidate_pairs_outside_primary_and_frontier": 1,
            "field_coverage": {
                "detail_status": "available",
                "coverage_identity_count": 1,
            },
            "formula_combinations_tested": 5,
            "capture_source_statuses": {
                "source-a": {
                    "non_ok_dates": ["20261019"],
                    "status_counts": {"partial": 1},
                }
            },
        },
        "targets": [
            {
                "left": "unknown.field",
                "status": "multiple_method_candidates_need_discrimination",
                "candidate_count": 2,
                "pair_counts": {"contract_anchor_pairs": 3},
                "top_candidates": [
                    {
                        "right": "anchor.field",
                        "methods": [{"method": "robust_correlation", "pearson": 0.99}],
                    }
                ],
                "formula_candidates": [],
                "next_sample": {
                    "status": "prioritize_recheck",
                    "stock_code": "600000",
                    "normalized_prediction_spread": 0.2,
                },
                "coverage": {
                    "status": "available",
                    "source_as_of_days": ["T:20261019"],
                },
            }
        ],
    }
    frontier = [
        {
            "left": "unknown.field",
            "right": "anchor.field",
            "methods": [{"method": "affine_formula"}],
            "sample_count": 42,
            "sample_dates": ["T:20261019"],
            "evidence_sources": ["family-a", "family-b"],
        }
    ]
    formulas = [
        {
            "left": "unknown.field",
            "formula": "unknown.field ≈ x × (a × b) + y",
            "validation_r2": 0.99,
            "normalized_rmse": 0.01,
            "validation_samples": 10,
            "validation_stocks": 4,
        }
    ]
    controls = {
        "positive_control": {
            "eligible_numeric_pairs": 2,
            "with_method_signal": 1,
            "insufficient_numeric_samples": 0,
            "insufficient_distinct_security_pairs": 0,
        },
        "negative_control": {"numeric_refuted_pairs": 1, "with_method_signal": 1},
    }

    rendered = collide.append_candidate_triage_report(
        "# collision report", triage, frontier, formulas, controls
    )

    assert "候选覆盖、公式与下一步采样" in rendered
    assert "补足全局截断的字段候选" in rendered
    assert "双输入公式候选" in rendered
    assert "source-a" in rendered
    assert "600000" in rendered
    assert "已证伪负向对照" in rendered
    assert "完整明细 3 条" in rendered
    assert "同提供方契约对照/候选数" in rendered


def test_report_completeness_reconciles_full_candidate_inventory_and_markdown_caps():
    inventory = [{"left": "unknown.field", "right": f"anchor.{index}"} for index in range(501)]
    targets = [
        {"left": f"unknown.{index}", "candidate_count": 501 if index == 0 else 0}
        for index in range(51)
    ]
    report = {
        "L1": [],
        "L1-C": [],
        "source_coverage": [],
        "actionable_L1": [],
        "mapped_pair_revalidations": [],
        "L4": [{} for _ in range(61)],
        "guardrail_hits": [{}],
        "method_candidates": inventory[:500],
        "method_candidate_count": 501,
        "method_candidate_inventory": inventory,
        "method_candidate_frontier": [],
        "candidate_triage": {
            "summary": {"target_count": 51},
            "targets": targets,
            "low_information_fields": [],
            "date_value_candidates": [],
        },
        "source_relation_review": {"rows": []},
        "formula_candidates": [{} for _ in range(51)],
        "diagnostics": ["warning"] * 101,
        "source_identity_reconciliation": {"status": "ok", "endpoints": {"ep": {}}},
    }

    completeness = collide.build_report_completeness(report)
    markdown = collide.append_report_completeness_report("# Report", completeness)

    assert completeness["status"] == "complete"
    assert completeness["method_candidate_inventory"]["generated_count"] == 501
    assert completeness["method_candidate_inventory"]["saved_count"] == 501
    assert completeness["method_candidate_inventory"]["missing_detail_count"] == 0
    assert completeness["method_candidate_inventory"]["target_candidate_count_sum"] == 501
    assert completeness["sections"]["method_candidates"]["json_record_count"] == 500
    assert completeness["sections"]["guardrail_hits"]["json_record_count"] == 1
    assert completeness["sections"]["source_identity_reconciliation"]["detail_scope"].startswith(
        "完整 JSON 顶层内容"
    )
    omissions = {
        row["section"]: row["omitted_from_markdown"] for row in completeness["markdown_omissions"]
    }
    assert omissions["L4"] == 1
    assert omissions["method_candidates"] == 400
    assert omissions["method_candidate_inventory"] == 501
    assert omissions["candidate_triage.targets"] == 1
    assert omissions["formula_candidates"] == 1
    assert omissions["diagnostics"] == 1
    assert "全量方法候选位于同名 JSON" in markdown
    assert "Markdown 未逐行展示" in markdown


def test_report_completeness_blocks_a_missing_method_candidate_detail():
    report = {
        "L1": [],
        "L1-C": [],
        "source_coverage": [],
        "actionable_L1": [],
        "mapped_pair_revalidations": [],
        "L4": [],
        "guardrail_hits": [],
        "method_candidates": [],
        "method_candidate_count": 2,
        "method_candidate_inventory": [{"left": "unknown.a", "right": "anchor.a"}],
        "method_candidate_frontier": [],
        "candidate_triage": {"summary": {"target_count": 0}, "targets": []},
        "formula_candidates": [],
        "diagnostics": [],
    }

    completeness = collide.build_report_completeness(report)
    markdown = collide.append_report_completeness_report("# Report", completeness)

    assert completeness["status"] == "incomplete"
    assert completeness["method_candidate_inventory"]["missing_detail_count"] == 1
    assert "审阅阻断" in markdown


def test_report_completeness_blocks_duplicate_candidate_pairs():
    candidate = {"left": "unknown.a", "right": "anchor.a"}
    report = {
        "L1": [],
        "L1-C": [],
        "source_coverage": [],
        "actionable_L1": [],
        "mapped_pair_revalidations": [],
        "L4": [],
        "guardrail_hits": [],
        "method_candidates": [candidate, candidate],
        "method_candidate_count": 2,
        "method_candidate_inventory": [candidate, candidate],
        "method_candidate_frontier": [],
        "candidate_triage": {
            "summary": {"target_count": 1},
            "targets": [{"left": "unknown.a", "candidate_count": 2}],
        },
        "formula_candidates": [],
        "diagnostics": [],
    }

    completeness = collide.build_report_completeness(report)

    assert completeness["status"] == "incomplete"
    assert completeness["method_candidate_inventory"]["duplicate_pair_count"] == 1


def test_schema5_report_separates_machine_completeness_from_pending_human_review():
    candidate = {
        "left": "unknown.a",
        "right": "anchor.a",
        "sample_count": 12,
        "sample_dates": ["T:20261020"],
        "sample_codes": ["600000"],
        "evidence_sources": ["source-a", "source-b"],
        "methods": [{"method": "scale", "ratio": 1.0}],
    }
    report = {
        "schema_version": 5,
        "L1": [],
        "L1-C": [],
        "source_coverage": [],
        "actionable_L1": [],
        "mapped_pair_revalidations": [],
        "L4": [],
        "guardrail_hits": [],
        "method_candidates": [copy.deepcopy(candidate)],
        "method_candidate_count": 1,
        "method_candidate_inventory": [candidate],
        "method_candidate_frontier": [],
        "candidate_triage": {
            "summary": {"target_count": 1},
            "targets": [{"left": "unknown.a", "candidate_count": 1}],
            "low_information_fields": [],
            "date_value_candidates": [],
        },
        "source_relation_review": {"rows": []},
        "formula_candidates": [],
        "diagnostics": [],
    }
    review_summary = collision_candidate_reviews.annotate_report(
        report, collision_candidate_reviews.empty_state()
    )

    completeness = collide.build_report_completeness(report)
    markdown = collision_candidate_reviews.append_review_summary_report("# Report", review_summary)
    markdown = collide.append_report_completeness_report(markdown, completeness)

    assert completeness["status"] == "complete"
    assert completeness["candidate_review"]["status"] == "complete"
    assert review_summary["human_review"]["status"] == "pending"
    assert review_summary["human_review"]["pending_count"] == 1
    assert "已审 0，待处理 1" in markdown
    assert "机器可读完整性：`complete`" in markdown
    assert "状态 `pending`" in markdown

    report["candidate_review"]["human_review"]["status"] = "complete"
    assert collide.build_report_completeness(report)["status"] == "incomplete"


def test_source_coverage_reports_contract_evidence_and_actual_pair_participation():
    tdx_key = ("600000", "T:20261019")
    fuyao_key = ("600000", "T:20261019")
    store = {
        "tdx.f1": {
            "vals": {tdx_key: 10.0},
            "sample_meta": {tdx_key: {"domain": "trading", "as_of_date": "20261019"}},
        },
        "fuyao.snapshot.close": {
            "vals": {fuyao_key: 10.0},
            "sample_meta": {fuyao_key: {"domain": "trading", "as_of_date": "20261019"}},
        },
    }
    coverage = collide.build_source_coverage_report(
        store=store,
        verified={("fuyao", "snapshot.close"), ("ftshare_rest", "close")},
        anchors={("fuyao", "snapshot.close")},
        contract_anchors={("ftshare_rest", "close")},
        official_contract_verified={
            ("fuyao", "snapshot.close"),
            ("ftshare_rest", "close"),
        },
        official_contract_anchors={
            ("fuyao", "snapshot.close"),
            ("ftshare_rest", "close"),
        },
        left_ids=["tdx.f1"],
        right_ids=["fuyao.snapshot.close", "ftshare_rest.close"],
        pair_evaluations_by_source={
            "tdx": {"as_target": 2},
            "fuyao": {"as_right_field": 1},
            "ftshare_rest": {"as_right_field": 1, "l1c_anchor": 1},
        },
        l1_relations=[{"left": "tdx.f1", "right": "fuyao.snapshot.close"}],
        l1_contract_relations=[{"left": "tdx.f2", "right": "ftshare_rest.close"}],
        l4_relations=[{"left": "tdx.f3", "right": "fuyao.snapshot.close"}],
        method_candidate_inventory=[{"left": "tdx.f4", "right": "fuyao.snapshot.close"}],
    )
    by_source = {row["source"]: row for row in coverage}
    fuyao = by_source["fuyao"]
    ftshare = by_source["ftshare_rest"]

    assert fuyao["official_contract_verified_field_count"] == 1
    assert fuyao["independent_anchor_field_count"] == 1
    assert fuyao["contract_only_anchor_field_count"] == 0
    assert fuyao["observed_window_field_value_count"] == 1
    assert fuyao["observed_window_trading_day_count"] == 1
    assert fuyao["L1_relation_count"] == 1
    assert fuyao["L4_relation_count"] == 1
    assert ftshare["official_contract_anchor_field_count"] == 1
    assert ftshare["contract_only_anchor_field_count"] == 1
    assert ftshare["L1_C_anchor_comparisons"] == 1
    assert ftshare["L1_C_relation_count"] == 1

    rendered = collide.append_source_coverage_report("# Report", coverage)
    assert "来源字段覆盖与碰撞参与" in rendered
    assert "窗口字段 / 字段值样本 / 交易日" in rendered
    assert "fuyao" in rendered and "ftshare_rest" in rendered


def test_per_stock_time_series_is_an_explicit_candidate_method():
    left_values = {}
    right_values = {}
    for code_index in range(4):
        for day_index, day in enumerate(("20260924", "20260928", "20260929")):
            key = (f"{code_index:06d}", f"T:{day}")
            value = day_index + code_index + 1
            left_values[key] = value
            right_values[key] = value * 3 + 2
    left = _field(left_values, "tdx")
    right = _field(right_values, "sina")

    candidate = collide.method_candidates_for_pair("tdx.f1", "sina.f2", left, right)

    assert candidate is not None
    assert "per_stock_time_series" in {method["method"] for method in candidate["methods"]}


def test_linear_leave_one_out_matches_direct_recalculation():
    x_values = [1.0, 2.0, 3.0, 4.0, 100.0]
    y_values = [1.0, 2.0, 3.0, 4.0, -100.0]
    direct = [
        collide._pearson(
            x_values[:index] + x_values[index + 1 :],
            y_values[:index] + y_values[index + 1 :],
        )
        for index in range(len(x_values))
    ]
    direct = [value for value in direct if value is not None]

    result = collide._correlation_metrics(x_values, y_values)

    assert result is not None
    assert result["leave_one_out_sign_stable"] is False
    assert math.isclose(result["leave_one_out_min"], min(direct), rel_tol=1e-12)
    assert math.isclose(result["leave_one_out_max"], max(direct), rel_tol=1e-12)


def test_event_snapshots_keep_natural_dates_and_source_scoped_identity(tmp_path):
    folder = tmp_path / "20260929"
    folder.mkdir()
    (folder / "meta.json").write_text(
        '{"data_date":"20260929","capture_date":"20260930"}', encoding="utf-8"
    )
    documents = {
        "news_wscn_cctv": {"cctv_xwlb": [{"id": "1", "date": "2026-09-29", "title": "same"}]},
        "cls": {"news": [{"id": "1", "pub_time": "2026-09-29", "title": "same"}]},
    }
    for source, document in documents.items():
        (folder / f"raw_{source}.json").write_text(json.dumps(document), encoding="utf-8")

    folders, _ = collision_dates.discover_capture_folders(
        str(tmp_path), lambda day: day.weekday() < 5
    )
    snapshots, _ = collision_dates.select_snapshots(folders)
    store = defaultdict(lambda: {"vals": {}, "sample_meta": {}, "src": None})
    diagnostics = []
    collide.load_snapshots(
        snapshots,
        store,
        diagnostics,
        event_start=date(2026, 9, 29),
        event_end=date(2026, 9, 29),
    )

    news_values = store["news_wscn_cctv.title"]["vals"]
    cls_values = store["cls.title"]["vals"]
    assert len(news_values) == len(cls_values) == 1
    assert next(iter(news_values))[1] == "C:20260929"
    assert set(news_values) == set(cls_values)
    news_meta = next(iter(store["news_wscn_cctv.title"]["sample_meta"].values()))
    assert news_meta["as_of_date"] == "20260929"
    assert news_meta["capture_date"] == "20260930"

    cls_snapshot = next(snapshot for snapshot in snapshots if snapshot.source == "cls")
    cls_snapshot.document["news"][0]["title"] = "a different event"
    unmatched_store = defaultdict(lambda: {"vals": {}, "sample_meta": {}, "src": None})
    collide.load_snapshots(
        snapshots,
        unmatched_store,
        [],
        event_start=date(2026, 9, 29),
        event_end=date(2026, 9, 29),
    )
    assert (
        unmatched_store["news_wscn_cctv.title"]["vals"]
        .keys()
        .isdisjoint(unmatched_store["cls.title"]["vals"])
    )


def test_registered_source_contract_paths_are_exposed_as_contract_evidence():
    context = collide.load_registry_context()

    assert {
        ("eltdx", "limit_ladder.limit_board_text"),
        ("eltdx", "limit_ladder.limit_stat_days"),
        ("eltdx", "limit_ladder.limit_up_count_in_stat_days"),
        ("eltdx", "limit_ladder.prev2_seal_amount"),
    } <= context["official_contract_verified"]


def test_official_contract_anchor_rule_is_in_runtime_banner_and_generated_docs():
    generated_path = collision_rules.emit_markdown()
    rendered = Path(generated_path).read_text(encoding="utf-8")
    output = StringIO()

    collision_rules.print_active_rules(output)

    assert "## 二、对撞匹配类别（自动候选，不是定案进度）" in rendered
    assert "| L1-U |" in rendered
    assert "| L1-C |" in rendered
    assert "| L2 |" not in rendered
    assert "| L3 |" not in rendered
    assert "不组成从低到高的晋级链" in rendered
    assert "`match_class`" in rendered
    assert "`evidence_basis`" in rendered
    assert "`adjudication_progress`" in rendered
    assert "合并精确命中率 ≥40%" in rendered
    assert "每个计入日信息配对 ≥8" in rendered
    assert "按信息配对计算" in rendered
    assert "不是 8~17 个命中数的区间" in rendered
    assert "L1/L1-U 是数值候选" in output.getvalue()
    assert "L1-L4 是兼容类别而非晋级阶梯" in output.getvalue()
    assert "## 三、官方契约语义锚候选 L1-C" in rendered
    assert "不计独立来源覆盖" in rendered
    assert "来源范围 : 数值破解仅用同提供方官方契约锚" in output.getvalue()
    assert "不同提供方字段不生成对撞候选" in output.getvalue()
    assert "不自动定案" in output.getvalue()
    assert "### 聚合仓库/客户端参考证据层" in rendered
    assert "fNN" in " ".join(collision_rules.REFERENCE_REPOSITORY_RULES)
    assert "聚合仓库 : AxData/efinance" in output.getvalue()


def test_ftshare_rest_source_status_separates_active_contract_and_retired_mcp():
    base_report = "## L1 候选\n\n保持原候选内容。"
    result = {
        "status": "active_with_historical_legacy",
        "active_runtime_source": "ftshare_rest",
    }

    report = collide.append_source_identity_report(base_report, result)

    assert report.startswith(base_report)
    assert "来源身份状态（不参与字段语义定案）" in report
    assert "已进入日常采集" in report
    assert "旧私有托管 MCP 采集器已退役" in report
