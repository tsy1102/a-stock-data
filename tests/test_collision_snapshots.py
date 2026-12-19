from collections import defaultdict
from datetime import date, datetime
from dataclasses import replace

from scripts.collision_dates import Snapshot, TRADING
from scripts.collision_snapshots import _flatten, _record_containers_with_paths, load_snapshots
from scripts.field_evidence_coverage import build_field_coverage


def test_fuyao_benchmark_requires_its_own_response_date() -> None:
    snapshot = Snapshot(
        source="fuyao",
        domain=TRADING,
        sample_date=date(2026, 12, 18),
        capture_date=date(2026, 12, 19),
        folder="20261218",
        path="raw_fuyao.json",
        document={"market": {"short_term_benchmark": [{"ticker": "600519", "name": "茅台"}]}},
        meta={
            "capture_units": {
                "fuyao.short_term_benchmark": {
                    "collector": "fuyao",
                    "status": "ok",
                    "source_as_of_date": "2026-12-18",
                    "source_as_of_date_basis": "response.data.date",
                    "collector_started_at": "2026-12-19T09:35:00+08:00",
                }
            }
        },
        phase="closed",
        status="ok",
        record_count=1,
        captured_at=datetime(2026, 12, 19, 9, 35),
        date_origin="meta_data_date",
    )
    field = "fuyao.market.short_term_benchmark[].name"
    store = defaultdict(lambda: {"vals": {}, "sample_meta": {}})
    load_snapshots([snapshot], store, [], allowed_trading_dates={"20261218"})
    assert store[field]["vals"] == {("600519", "T:20261218"): "茅台"}
    assert (
        store[field]["sample_meta"][("600519", "T:20261218")]["as_of_date_origin"] == "source_as_of"
    )
    snapshot.meta["capture_units"]["fuyao.short_term_benchmark"][
        "source_as_of_date_basis"
    ] = "request.date"
    store.clear()
    load_snapshots([snapshot], store, [], allowed_trading_dates={"20261218"})
    assert field not in store


def _etf_snapshot() -> Snapshot:
    return Snapshot(
        source="etf",
        domain=TRADING,
        sample_date=date(2026, 11, 17),
        capture_date=date(2026, 11, 18),
        folder="20261117",
        path="raw_etf.json",
        document={
            "scheme": {"name": "etf"},
            "etf_sh": [
                {"date": "2026-11-06", "exchange": "SH", "code": "510001"},
                {"date": "2026-11-16", "exchange": "SH", "code": "510002"},
                {"date": "", "exchange": "SH", "code": "510003"},
            ],
            "etf_sz": [
                {
                    "date": "2026-11-17",
                    "exchange": "SZ",
                    "code": "159001",
                    "__source_meta__": {"date_basis": "szse_current_scale_column_header"},
                    "listing_date": "2011-12-09",
                },
                {
                    "date": "2026-11-17",
                    "exchange": "SZ",
                    "code": "159002",
                    "listing_date": "2012-01-09",
                },
            ],
        },
        meta={},
        phase="closed",
        status="ok",
        record_count=4,
        captured_at=datetime(2026, 11, 18, 15, 9),
        date_origin="record_as_of_date",
    )


def test_snapshot_rank_prefers_explicit_date_evidence_before_record_count():
    explicit_date = replace(_etf_snapshot(), date_origin="source_as_of", record_count=20)
    larger_folder_inference = replace(
        _etf_snapshot(), date_origin="meta_data_date", record_count=21
    )

    assert explicit_date.rank > larger_folder_inference.rank


def test_selected_composite_fields_keep_their_own_capture_times_and_phases():
    snapshot = Snapshot(
        source="market_sources",
        domain=TRADING,
        sample_date=date(2026, 12, 8),
        capture_date=date(2026, 12, 9),
        folder="20261208",
        path="raw_market_sources.json",
        document={
            "scheme": "market.mixed",
            "cls_market_emotion": {"market_degree": 1.2},
            "kpl_sentiment": {"sentiment_score": 2.0},
        },
        meta={
            "sources": {
                "market_sources": {
                    "capture_scope": "selected_units",
                    "source_capture_started_at": "2026-12-09 10:00:00",
                    "data_market_phase": "intraday",
                }
            },
            "capture_units": {
                "market_sources.cls_market_emotion": {
                    "collector": "market_sources",
                    "collector_started_at": "2026-12-09T10:00:00+08:00",
                    "market_phase": "intraday",
                    "status": "ok",
                },
                "market_sources.kpl_sentiment": {
                    "collector": "market_sources",
                    "collector_started_at": "2026-12-08T16:00:00+08:00",
                    "market_phase": "closed",
                    "status": "ok",
                },
            },
        },
        phase="unknown",
        status="ok",
        record_count=2,
        captured_at=datetime(2026, 12, 9, 10, 0),
        date_origin="source_as_of",
    )
    store = defaultdict(lambda: {"vals": {}, "sample_meta": {}})

    load_snapshots([snapshot], store, [], allowed_trading_dates={"20261208"})

    kpl_field = "market_sources.kpl_sentiment.sentiment_score"
    kpl_meta = store[kpl_field]["sample_meta"][("__kpl_sentiment", "T:20261208")]
    assert kpl_meta["phase"] == "closed"
    assert kpl_meta["captured_at"] == "2026-12-08T16:00:00"
    assert kpl_meta["capture_unit"] == "market_sources.kpl_sentiment"

    cls_field = "market_sources.cls_market_emotion.market_degree"
    cls_meta = store[cls_field]["sample_meta"][("__cls_market_emotion", "T:20261208")]
    assert cls_meta["phase"] == "intraday"
    assert cls_meta["captured_at"] == "2026-12-09T10:00:00"
    assert cls_meta["capture_unit"] == "market_sources.cls_market_emotion"


def test_selected_unit_does_not_lend_time_to_unmatched_sibling():
    from scripts.collision_snapshots import _field_capture_metadata

    snapshot = replace(
        _etf_snapshot(),
        source="fuyao",
        meta={
            "sources": {"fuyao": {"capture_scope": "selected_units"}},
            "capture_units": {
                "fuyao.dragon_tiger": {
                    "collector": "fuyao",
                    "collector_started_at": "2026/12/4 18:37:08",
                }
            },
        },
    )
    captured, _, phase, status, _ = _field_capture_metadata(
        snapshot, "fuyao.snapshot.close", date(2026, 12, 4), "closed"
    )
    assert captured is None and phase == "unknown" and status == "unknown"


def test_etf_rows_use_their_own_market_date_and_reject_ineligible_rows():
    store = defaultdict(lambda: {"vals": {}, "sample_meta": {}})
    diagnostics = []

    load_snapshots(
        [_etf_snapshot()],
        store,
        diagnostics,
        allowed_trading_dates={"20261116", "20261117"},
    )

    assert store["etf.etf_sh.date"]["vals"] == {
        ("510002", "T:20261116"): "2026-11-16",
    }
    assert store["etf.etf_sz.date"]["vals"] == {
        ("159001", "T:20261117"): "2026-11-17",
    }
    assert (
        store["etf.etf_sh.date"]["sample_meta"][("510002", "T:20261116")]["as_of_date_origin"]
        == "record.as_of_date"
    )
    assert store["etf.etf_sz.listing_date"]["vals"] == {
        ("159001", "T:20261117"): "2011-12-09",
    }
    assert ("159002", "T:20261117") not in store["etf.etf_sz.date"]["vals"]
    assert ("159002", "T:20261117") not in store["etf.etf_sz.listing_date"]["vals"]
    assert store["etf.etf_sz.date"]["sample_meta"][("159001", "T:20261117")]["phase"] == "closed"
    assert any("1 条市场记录缺少可解析的来源交易日" in item for item in diagnostics)
    assert any(
        "1 条 SZ ETF 记录日期值可解析，但缺少已验证的数据日期依据" in item for item in diagnostics
    )
    assert any("1 条市场记录不在所选交易日窗口内" in item for item in diagnostics)


def test_audited_batch_witness_opens_only_its_exact_ineligible_subtree():
    witness = {
        "validated": True,
        "date": "20261119",
        "capture_folder": "20261119",
        "item_count": 20,
        "eligible_subpaths": ["auction_final"],
        "target_anchor_field_id": "fuyao.auction_final.open_price",
        "witness_field_id": "sina[1]",
        "witness_date_field_id": "sina[30]",
        "evidence_file": "research/20261123_fuyao_auction_batch_date_witness.json",
        "evidence_sha256": "a" * 64,
    }
    snapshot = Snapshot(
        source="fuyao",
        domain=TRADING,
        sample_date=date(2026, 11, 19),
        capture_date=date(2026, 11, 20),
        folder="20261119",
        path="raw_fuyao.json",
        document={
            "auction_snapshot_meta": {"collision_eligible": False},
            "stocks": {
                "600000": {
                    "auction_final": {
                        "open_price": 10.0,
                        "auction_amount": 1000,
                        "__source_meta__": {"collision_eligible": False},
                    },
                    "unreviewed_subtree": {
                        "value": 1000,
                        "__source_meta__": {"collision_eligible": False},
                    },
                }
            },
        },
        meta={},
        phase="closed",
        status="ok",
        record_count=1,
        captured_at=datetime(2026, 11, 20, 8, 0),
        date_origin="source_as_of",
        batch_date_witness=witness,
    )
    store = defaultdict(lambda: {"vals": {}, "sample_meta": {}})
    diagnostics = []

    load_snapshots([snapshot], store, diagnostics)

    key = ("600000", "T:20261119")
    assert store["fuyao.auction_final.open_price"]["vals"][key] == 10.0
    assert store["fuyao.auction_final.auction_amount"]["vals"][key] == 1000
    assert store["fuyao.unreviewed_subtree.value"]["vals"] == {}
    metadata = store["fuyao.auction_final.open_price"]["sample_meta"][key]
    assert metadata["as_of_date_origin"] == "audited_batch_value_date_witness"
    assert metadata["audited_batch_date_witness"] == witness
    assert any("按已审计批次日期见证仅开放精确竞价子树" in item for item in diagnostics)


def test_kpl_type5_history_is_excluded_from_type1_field_collisions():
    snapshot = Snapshot(
        source="market_sources",
        domain=TRADING,
        sample_date=date(2026, 11, 27),
        capture_date=date(2026, 11, 30),
        folder="20261130",
        path="raw_market_sources.json",
        document={
            "kpl_plate_strength": [
                {"code": "801001", "name": "测试板块", "raw_columns": {"col_17": 9}}
            ],
            "__source_meta__": {
                "kpl_plate_strength": {
                    "collision_eligible": False,
                    "collision_exclusion_reason": (
                        "Type=5 historical response; Type=1 field adjudications do not apply"
                    ),
                }
            },
        },
        meta={},
        phase="closed",
        status="ok",
        record_count=1,
        captured_at=datetime(2026, 11, 30, 16, 0),
        date_origin="source_as_of",
    )
    store = defaultdict(lambda: {"vals": {}, "sample_meta": {}})
    diagnostics = []

    load_snapshots([snapshot], store, diagnostics, allowed_trading_dates={"20261127"})

    assert not store
    assert any("market_sources/kpl_plate_strength: 已排除正式碰撞" in item for item in diagnostics)


def test_legacy_kpl_history_without_collision_marker_fails_closed():
    document = {
        "kpl_plate_strength": [
            {"code": "801001", "name": "测试板块", "raw_columns": {"col_17": 9}}
        ],
        "__source_meta__": {
            "kpl_plate_strength": {
                "adapter": "stock_common.get_kpl_plate_strength",
                "requested_trade_date": "2026-11-27",
                "response_day": "2026-11-27",
            }
        },
    }
    snapshot = Snapshot(
        source="market_sources",
        domain=TRADING,
        sample_date=date(2026, 11, 27),
        capture_date=date(2026, 11, 30),
        folder="20261130",
        path="raw_market_sources.json",
        document=document,
        meta={},
        phase="closed",
        status="ok",
        record_count=1,
        captured_at=datetime(2026, 11, 30, 16, 0),
        date_origin="source_as_of",
    )
    store = defaultdict(lambda: {"vals": {}, "sample_meta": {}})
    diagnostics = []

    load_snapshots([snapshot], store, diagnostics, allowed_trading_dates={"20261127"})

    assert not store
    assert any("历史快照未明确声明" in item for item in diagnostics)


def test_etf_record_date_counts_as_explicit_source_date_in_field_coverage():
    result = build_field_coverage(
        [_etf_snapshot()],
        {
            "source_fields": [
                {
                    "source": "沪深交易所",
                    "code": "etf_sh.date",
                    "canonical": "",
                    "meaning": "",
                    "unit": "",
                    "status": "unverified",
                },
                {
                    "source": "沪深交易所",
                    "code": "etf_sz.date",
                    "canonical": "",
                    "meaning": "",
                    "unit": "",
                    "status": "unverified",
                },
                {
                    "source": "沪深交易所",
                    "code": "etf_sz.listing_date",
                    "canonical": "",
                    "meaning": "",
                    "unit": "",
                    "status": "unverified",
                },
            ]
        },
        {
            "sources": {
                "沪深交易所": {
                    "runtime_aliases": ["etf"],
                    "independence_family": "exchange",
                    "independence_status": "confirmed",
                    "anchor_eligible": True,
                }
            },
            "runtime_sources": {
                "etf": {
                    "independence_family": "exchange",
                    "independence_status": "confirmed",
                }
            },
        },
        date(2026, 11, 18),
        trading_window_dates=[date(2026, 11, 16), date(2026, 11, 17)],
    )

    target = next(row for row in result["fields"] if row["code"] == "etf_sh.date")
    assert target["source_as_of_days"] == ["T:20261116"]
    assert target["date_origins"] == ["record.as_of_date"]
    assert target["phases"] == ["closed"]
    sz_target = next(row for row in result["fields"] if row["code"] == "etf_sz.date")
    assert sz_target["source_as_of_days"] == ["T:20261117"]
    assert sz_target["candidate_days"] == ["T:20261117"]
    assert result["summary"]["missing_market_record_trade_dates"] == 2
    assert result["summary"]["market_records_unverified_date_basis"] == 1
    assert any(
        "1 条 SZ ETF 记录有可解析日期值，但缺少已验证的数据日期依据" in item
        for item in result["diagnostics"]
    )


def test_event_dc_top_level_collections_keep_full_field_paths():
    snapshot = Snapshot(
        source="event_dc",
        domain=TRADING,
        sample_date=date(2026, 11, 19),
        capture_date=date(2026, 11, 19),
        folder="20261119",
        path="raw_event_dc.json",
        document={
            "scheme": {"name": "em.datacenter"},
            "convertible_bonds": [
                {
                    "SECURITY_CODE": "110003",
                    "ACTUAL_ISSUE_SCALE": 27.6,
                    "source": "convertible_bonds",
                    "source_url": "https://example.invalid/convertible_bonds",
                    "fetched_at": 1795129149.85995,
                }
            ],
            "ipo_calendar": [
                {
                    "SECURITY_CODE": "600000",
                    "CHANGE": "申购",
                    "NEWEST_PRICE": 12.34,
                    "source": "ipo_calendar",
                    "source_url": "https://example.invalid/ipo_calendar",
                    "fetched_at": 1795129149.85995,
                }
            ],
        },
        meta={},
        phase="closed",
        status="ok",
        record_count=2,
        captured_at=datetime(2026, 11, 19, 19, 52),
        date_origin="capture_date",
    )
    store = defaultdict(lambda: {"vals": {}, "sample_meta": {}})

    load_snapshots(
        [snapshot],
        store,
        [],
        allowed_trading_dates={"20261119"},
    )

    assert store["event_dc.convertible_bonds[].ACTUAL_ISSUE_SCALE"]["vals"] == {
        ("110003", "T:20261119"): 27.6,
    }
    assert store["event_dc.ipo_calendar[].CHANGE"]["vals"] == {
        ("600000", "T:20261119"): "申购",
    }
    assert "event_dc.ipo_calendar[].NEWEST_PRICE" not in store
    for collection in ("convertible_bonds[]", "ipo_calendar[]"):
        for field in ("source", "source_url", "fetched_at"):
            assert f"event_dc.{collection}.{field}" not in store
    assert "event_dc.ACTUAL_ISSUE_SCALE" not in store


def test_market_sources_request_metadata_is_not_flattened_as_a_field():
    snapshot = Snapshot(
        source="market_sources",
        domain=TRADING,
        sample_date=date(2026, 11, 19),
        capture_date=date(2026, 11, 20),
        folder="20261119",
        path="raw_market_sources.json",
        document={
            "__source_meta__": {
                "kph_limit_ladder": {
                    "adapter": "levistock.get_zttt",
                    "provider_family": "kph",
                    "date_domain": "trading_day",
                    "requested_trade_date": "2026-11-19",
                    "date_evidence": "request_parameter",
                }
            },
            "kph_limit_ladder": [
                {
                    "code": "002685",
                    "limit_count": 4,
                    "limit_time": 1794965100,
                }
            ],
        },
        meta={},
        phase="closed",
        status="ok",
        record_count=1,
        captured_at=datetime(2026, 11, 20, 8, 30),
        date_origin="capture_date",
    )
    store = defaultdict(lambda: {"vals": {}, "sample_meta": {}})

    load_snapshots(
        [snapshot],
        store,
        [],
        allowed_trading_dates={"20261118"},
    )

    assert store["market_sources.kph_limit_ladder.limit_count"]["vals"] == {
        ("002685", "T:20261118"): 4,
    }
    assert "market_sources.limit_count" not in store
    assert "market_sources.requested_trade_date" not in store
    assert not any("requested_trade_date" in field for field in store)


def test_market_sources_distinct_endpoint_leaves_keep_their_paths():
    containers = _record_containers_with_paths(
        {
            "kpl_plate_strength": [{"code": "000001", "name": "板块", "change_pct": 1}],
            "stock_changes_8201": [{"code": "000001", "name": "股票", "change_pct": 2}],
        },
        "market_sources",
    )
    flattened = []
    for prefix, records in containers:
        for record in records.values():
            _flatten(record, "market_sources", "", "", "", flattened, path_prefix=prefix)
    assert ("market_sources.kpl_plate_strength[].change_pct", 1) in flattened
    assert ("market_sources.stock_changes_8201[].change_pct", 2) in flattened
    assert not any(field == "market_sources.change_pct" for field, _ in flattened)


def test_market_sources_cls_emotion_preserves_deep_field_paths():
    snapshot = Snapshot(
        source="market_sources",
        domain=TRADING,
        sample_date=date(2026, 12, 4),
        capture_date=date(2026, 12, 4),
        folder="20261204",
        path="raw_market_sources.json",
        document={
            "cls_market_emotion": {
                "up_ratio_num": 37,
                "limit_up_board": {
                    "高度板": {"count": 0, "continuous_rate": "-"},
                },
            },
        },
        meta={},
        phase="closed",
        status="ok",
        record_count=1,
        captured_at=datetime(2026, 12, 4, 16, 0),
        date_origin="capture_date",
    )
    store = defaultdict(lambda: {"vals": {}, "sample_meta": {}})

    load_snapshots([snapshot], store, [], allowed_trading_dates={"20261204"})

    key = ("__cls_market_emotion", "T:20261204")
    assert store["market_sources.cls_market_emotion.up_ratio_num"]["vals"] == {
        key: 37,
    }
    assert store["market_sources.cls_market_emotion.limit_up_board.高度板.continuous_rate"][
        "vals"
    ] == {key: "-"}
    assert store["market_sources.cls_market_emotion.limit_up_board.高度板.count"]["vals"] == {
        key: 0,
    }
    assert "market_sources.continuous_rate" not in store


def test_market_sources_plate_rotation_matrix_cells_use_their_verified_record_dates():
    snapshot = Snapshot(
        source="market_sources",
        domain=TRADING,
        sample_date=date(2026, 11, 27),
        capture_date=date(2026, 11, 29),
        folder="20261127",
        path="raw_market_sources.json",
        document={
            "plate_rotation_matrix": {
                "dates": ["2026-11-27", "2026-11-26"],
                "source": "kaipan",
                "plates": [
                    {
                        "rank": 1,
                        "cells": [
                            {
                                "date": "2026-11-27",
                                "code": "801001",
                                "name": "芯片",
                                "value": "165119",
                            },
                            {
                                "date": "2026-11-26",
                                "code": "801001",
                                "name": "芯片",
                                "value": "6849",
                            },
                            {
                                "date": "2026-11-28",
                                "code": "801001",
                                "name": "芯片",
                                "value": "9999",
                            },
                        ],
                    }
                ],
            },
            # This collector projection has no row-level source date. Keep it
            # out of the historical collision store instead of borrowing the
            # capture-directory date or flattening it to a bare `value` field.
            "plate_rotation_top": [
                {"rank": 1, "code": "801001", "name": "芯片", "value": "165119"}
            ],
        },
        meta={},
        phase="closed",
        status="ok",
        record_count=1,
        captured_at=datetime(2026, 11, 29, 10, 0),
        date_origin="folder_inferred",
    )
    store = defaultdict(lambda: {"vals": {}, "sample_meta": {}})
    diagnostics = []

    load_snapshots(
        [snapshot],
        store,
        diagnostics,
        allowed_trading_dates={"20261126", "20261127"},
    )

    value_field = "market_sources.plate_rotation_matrix.plates[].cells[].value"
    assert store[value_field]["vals"] == {
        ("801001", "T:20261127"): "165119",
        ("801001", "T:20261126"): "6849",
    }
    assert (
        store[value_field]["sample_meta"][("801001", "T:20261127")]["as_of_date_origin"]
        == "record.date"
    )
    assert "market_sources.value" not in store
    assert not any("plate_rotation_top" in field for field in store)
    assert any("1 条市场记录不在所选交易日窗口内" in item for item in diagnostics)


def test_market_sources_lhb_rows_keep_full_path_and_row_trade_date():
    snapshot = Snapshot(
        source="market_sources",
        domain=TRADING,
        sample_date=date(2026, 11, 29),
        capture_date=date(2026, 11, 29),
        folder="20261129",
        path="raw_market_sources.json",
        document={
            "trade_date": "2026-11-29",
            "dragon_tiger_today": [
                {
                    "SECURITY_CODE": "600000",
                    "TRADE_DATE": "2026-11-27 00:00:00",
                    "BILLBOARD_NET_AMT": 123456.0,
                },
                {
                    "SECURITY_CODE": "600001",
                    "BILLBOARD_NET_AMT": 456.0,
                },
            ],
        },
        meta={},
        phase="closed",
        status="ok",
        record_count=1,
        captured_at=datetime(2026, 11, 29, 6, 9),
        date_origin="folder_inferred",
    )
    store = defaultdict(lambda: {"vals": {}, "sample_meta": {}})
    diagnostics = []

    load_snapshots(
        [snapshot],
        store,
        diagnostics,
        include_context=True,
        allowed_trading_dates={"20261127"},
    )

    field = "market_sources.dragon_tiger_today[].BILLBOARD_NET_AMT"
    trade_date = "market_sources.dragon_tiger_today[].TRADE_DATE"
    key = ("600000", "T:20261127")
    assert store[field]["vals"] == {key: 123456.0}
    assert store[trade_date]["vals"] == {key: "2026-11-27 00:00:00"}
    assert store[field]["sample_meta"][key]["as_of_date_origin"] == "record.TRADE_DATE"
    assert "market_sources.BILLBOARD_NET_AMT" not in store
    assert any("1 条市场记录缺少可解析的来源交易日" in item for item in diagnostics)

    without_context = defaultdict(lambda: {"vals": {}, "sample_meta": {}})
    load_snapshots(
        [snapshot],
        without_context,
        [],
        include_context=False,
        allowed_trading_dates={"20261127"},
    )
    assert not any("dragon_tiger_today" in field for field in without_context)


def test_fuyao_dragon_tiger_uses_echoed_response_date_and_path_scoped_records():
    snapshot = Snapshot(
        source="fuyao",
        domain=TRADING,
        sample_date=date(2026, 11, 30),
        capture_date=date(2026, 11, 30),
        folder="20261130",
        path="raw_fuyao.json",
        document={
            "market": {
                "dragon_tiger": {
                    "trade_date": "2026-11-27",
                    "stock_items": [{"ticker": "600000", "net_value": 123.0}],
                    "hot_money_items": [
                        {
                            "name": "测试游资",
                            "buying": 456.0,
                            "rows": [{"ticker": "600001", "net_value": 78.0}],
                        }
                    ],
                },
                "hot_list_hour": [{"ticker": "600002", "rank": 1}],
            }
        },
        meta={},
        phase="closed",
        status="ok",
        record_count=2,
        captured_at=datetime(2026, 11, 30, 15, 10),
        date_origin="folder_inferred",
    )
    store = defaultdict(lambda: {"vals": {}, "sample_meta": {}})
    diagnostics = []

    load_snapshots(
        [snapshot],
        store,
        diagnostics,
        include_context=True,
        allowed_trading_dates={"20261127"},
    )

    stock_field = "fuyao.market.dragon_tiger.stock_items[].net_value"
    money_row_field = "fuyao.market.dragon_tiger.hot_money_items[].rows[].net_value"
    key = ("600000", "T:20261127")
    assert store[stock_field]["vals"] == {key: 123.0}
    assert store[stock_field]["sample_meta"][key]["as_of_date_origin"] == "response.trade_date"
    assert store[money_row_field]["vals"] == {("600001", "T:20261127"): 78.0}
    assert store["fuyao.market.hot_list_hour[].rank"]["vals"] == {("600002", "T:20261130"): 1}
    assert (
        store["fuyao.market.hot_list_hour[].rank"]["sample_meta"][("600002", "T:20261130")][
            "as_of_date_origin"
        ]
        == "folder_inferred"
    )
    assert "fuyao.net_value" not in store
    assert not diagnostics


def test_fuyao_dragon_tiger_without_response_date_is_excluded():
    snapshot = Snapshot(
        source="fuyao",
        domain=TRADING,
        sample_date=date(2026, 11, 27),
        capture_date=date(2026, 11, 27),
        folder="20261127",
        path="raw_fuyao.json",
        document={"market": {"dragon_tiger": {"stock_items": [{"ticker": "600000", "x": 1}]}}},
        meta={},
        phase="closed",
        status="ok",
        record_count=1,
        captured_at=datetime(2026, 11, 27, 15, 10),
        date_origin="folder_inferred",
    )
    store = defaultdict(lambda: {"vals": {}, "sample_meta": {}})
    diagnostics = []

    load_snapshots(
        [snapshot],
        store,
        diagnostics,
        include_context=True,
        allowed_trading_dates={"20261127"},
    )

    assert store["fuyao.market.dragon_tiger.stock_items[].x"]["vals"] == {}
    assert any("1 条市场记录缺少可解析的来源交易日" in item for item in diagnostics)


def test_clist_pagination_and_board_type_metadata_are_not_fields():
    snapshot = Snapshot(
        source="clist",
        domain=TRADING,
        sample_date=date(2026, 11, 18),
        capture_date=date(2026, 11, 18),
        folder="20261118",
        path="raw_clist.json",
        document={
            "scheme": {"name": "em.clist"},
            "records": [
                {
                    "f12": "BK0001",
                    "f14": "测试行业",
                    "f208": "600000",
                    "_board_type": "industry",
                }
            ],
            "by_type": {
                "industry": {"n": 1, "total": 496},
                "concept": {"n": 1, "total": 554},
                "area": {"n": 1, "total": 31},
            },
        },
        meta={},
        phase="closed",
        status="ok",
        record_count=1,
        captured_at=datetime(2026, 11, 18, 17, 0),
        date_origin="capture_date",
    )
    store = defaultdict(lambda: {"vals": {}, "sample_meta": {}})

    load_snapshots([snapshot], store, [], allowed_trading_dates={"20261118"})

    assert store["clist.f208"]["vals"] == {("BK0001", "T:20261118"): "600000"}
    assert "clist._board_type" not in store
    assert "clist.n" not in store
    assert "clist.total" not in store


def test_push2ex_pool_fields_do_not_merge_across_endpoints():
    from scripts.collision_snapshots import _push2ex_runtime_pairs

    pairs = [("push2ex.price", 10), ("push2ex.y_first_seal", "093000")]
    assert _push2ex_runtime_pairs(pairs, "limit_up_pool[]") == pairs
    assert (
        _push2ex_runtime_pairs(pairs, "limit_down_pool[]")[0][0] == "push2ex.limit_down_pool.price"
    )
    yesterday = _push2ex_runtime_pairs(pairs, "yesterday_limit_pool[]")
    assert yesterday[0][0] == "push2ex.yesterday_limit_pool.price"
    assert yesterday[1][0] == "push2ex.y_first_seal"
