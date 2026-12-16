import datetime as dt
import json
import re
from types import SimpleNamespace

from scripts import field_evidence_coverage as coverage
from scripts import temporal_policy as temporal_policy


def test_coverage_input_fingerprint_is_a_stable_sha256():
    fingerprint = coverage.coverage_input_fingerprint()

    assert re.fullmatch(r"[0-9a-f]{64}", fingerprint)


def test_coverage_fingerprint_tracks_capture_changes(tmp_path):
    folder = tmp_path / "20261201"
    folder.mkdir()
    raw = folder / "raw_example.json"
    raw.write_text("{}", encoding="utf-8")
    original = coverage.coverage_input_fingerprint(str(tmp_path))
    raw.write_text('{"value": 1}', encoding="utf-8")
    assert coverage.coverage_input_fingerprint(str(tmp_path)) != original


def test_verified_metadata_work_is_separate_from_unknown_semantics():
    registry = {
        "source_fields": [
            {"source": "SRC", "code": "f1", "status": "unverified"},
            {"source": "SRC", "code": "f2", "status": "verified", "meaning": "字段释义"},
            {
                "source": "SRC",
                "code": "f3",
                "status": "verified",
                "canonical": "part_a/part_b",
                "meaning": "组合字段",
            },
        ]
    }

    result = coverage.build_field_coverage(
        [],
        registry,
        _lineage(("SRC", "src")),
        dt.date(2026, 12, 16),
        trading_window_dates=[],
    )

    assert result["summary"]["pending_source_fields"] == 3
    assert result["summary"]["target_queue_counts"] == {
        "unresolved_semantics": 1,
        "verified_metadata_gaps": 0,
        "verified_canonical_name_reviews": 1,
        "verified_composite_text_reviews": 1,
    }


def _lineage(*sources):
    source_records = {
        source: {
            "runtime_aliases": [alias],
            "independence_family": None,
            "independence_status": "unconfirmed",
            "anchor_eligible": False,
        }
        for source, alias in sources
    }
    aliases = {source: alias for source, alias in sources}
    return {
        "schema_version": 1,
        "sources": source_records,
        "runtime_sources": {alias: {} for _, alias in sources},
        "source_aliases": aliases,
    }


def _snapshot(source, document, *, domain="trading", origin="source_as_of", status="ok"):
    return SimpleNamespace(
        source=source,
        domain=domain,
        sample_date=dt.date(2026, 10, 14),
        capture_date=dt.date(2026, 10, 14),
        folder="20261014",
        path="raw.json",
        document=document,
        meta={"include_context": False, "sources": {source: {"scheme": document.get("scheme")}}},
        phase="closed",
        status=status,
        date_origin=origin,
        captured_at=None,
    )


def test_zhb_full_view_maps_only_when_its_branch_owner_is_unique():
    registry = {
        "source_fields": [
            {
                "source": "ZHB-tdxstat",
                "code": "stat.change_20k_bar",
                "status": "unverified",
            },
            {
                "source": "ZHB-tdxstat2",
                "code": "stat2.low_52w",
                "status": "unverified",
            },
            {"source": "ZHB-tdxstat", "code": "stat.code", "status": "unverified"},
            {"source": "ZHB-tdxstat2", "code": "stat2.code", "status": "unverified"},
            {"source": "ZHB-tdxstat", "code": "[0]", "status": "unverified"},
            {"source": "ZHB-tdxstat2", "code": "[0]", "status": "unverified"},
            {"source": "ZHB-tipinfo", "code": "[0]", "status": "unverified"},
        ]
    }
    lineage = _lineage()
    lineage["runtime_sources"]["zhb"] = {}
    lineage["sources"].update(
        {
            "ZHB-tdxstat": {"runtime_aliases": ["zhb"]},
            "ZHB-tdxstat2": {"runtime_aliases": ["zhb"]},
            "ZHB-tipinfo": {"runtime_aliases": ["zhb"]},
        }
    )
    source_fields = registry["source_fields"]
    owners, source_records = coverage._identity_index(source_fields, lineage)

    identity, reason = coverage._resolve_runtime_identity(
        "zhb.stat.[0]", owners, source_records, lineage
    )
    full_unique_identity, full_unique_reason = coverage._resolve_runtime_identity(
        "zhb.full.change_20k_bar", owners, source_records, lineage
    )
    full_ambiguous_identity, full_ambiguous_reason = coverage._resolve_runtime_identity(
        "zhb.full.code", owners, source_records, lineage
    )
    merged_identity, merged_reason = coverage._resolve_runtime_identity(
        "zhb.full.[0]", owners, source_records, lineage
    )

    assert identity == ("ZHB-tdxstat", "[0]")
    assert reason == "mapped_by_explicit_branch"
    assert full_unique_identity == ("ZHB-tdxstat", "stat.change_20k_bar")
    assert full_unique_reason == "mapped_by_unique_full_view_owner"
    assert full_ambiguous_identity is None
    assert full_ambiguous_reason == "ambiguous_merged_zhb_full_view"
    assert merged_identity is None
    assert merged_reason == "ambiguous_merged_zhb_full_view"


def test_same_runtime_code_owned_by_two_identities_is_not_counted():
    registry = {
        "source_fields": [
            {"source": "source-a", "code": "seal_amount", "status": "unverified"},
            {"source": "source-b", "code": "seal_amount", "status": "unverified"},
        ]
    }
    lineage = _lineage(("source-a", "kph"), ("source-b", "kph"))
    snapshot = _snapshot(
        "kph",
        {
            "scheme": "kph.history",
            "pagination": {"complete": True},
            "stocks": {"600000": {"seal_amount": 12.0}},
        },
    )

    result = coverage.build_field_coverage(
        [snapshot],
        registry,
        lineage,
        dt.date(2026, 10, 14),
        trading_window_dates=[dt.date(2026, 10, 14)],
    )

    assert result["summary"]["ambiguous_targets"] == 2
    assert result["summary"]["targets_observed"] == 0
    assert all(row["candidate_day_count"] == 0 for row in result["fields"])
    assert any("ambiguous_runtime_identity" in item for item in result["diagnostics"])


def test_sse_feed_item_contract_paths_resolve_to_verified_registry_identity():
    source_fields = [
        {
            "source": "沪深交易所",
            "code": "sse_e_interaction[].id",
            "status": "verified",
        },
        {
            "source": "沪深交易所",
            "code": "sse_e_interaction[].answer_time",
            "status": "verified",
        },
    ]
    lineage = _lineage(("沪深交易所", "exchange"))
    lineage["sources"]["沪深交易所"]["runtime_aliases"] = ["sse_e_interaction"]
    lineage["runtime_sources"]["sse_e_interaction"] = {}
    owners, source_records = coverage._identity_index(source_fields, lineage)

    identity, id_reason = coverage._resolve_runtime_identity(
        "sse_e_interaction.id", owners, source_records, lineage
    )
    answer_identity, answer_reason = coverage._resolve_runtime_identity(
        "sse_e_interaction.answer_time", owners, source_records, lineage
    )

    assert identity == ("沪深交易所", "sse_e_interaction[].id")
    assert id_reason == "exact_runtime_identity"
    assert answer_identity == ("沪深交易所", "sse_e_interaction[].answer_time")
    assert answer_reason == "exact_runtime_identity"


def test_inferred_capture_date_is_candidate_coverage_not_source_as_of_evidence():
    registry = {
        "source_fields": [
            {
                "source": "Eastmoney",
                "code": "f44",
                "canonical": "",
                "meaning": "",
                "status": "unverified",
            }
        ]
    }
    lineage = _lineage(("Eastmoney", "push2"))
    snapshot = _snapshot(
        "push2",
        {"scheme": "em.stock_get", "stocks": {"600000": {"data": {"f44": 10.5}}}},
        origin="meta_data_date",
    )

    result = coverage.build_field_coverage(
        [snapshot],
        registry,
        lineage,
        dt.date(2026, 10, 14),
        trading_window_dates=[dt.date(2026, 10, 14)],
    )
    row = result["fields"][0]

    assert row["candidate_days"] == ["T:20261014"]
    assert row["source_as_of_days"] == []
    assert row["candidate_sample_counts"] == {"T:20261014": 1}
    assert "10.5" not in json.dumps(result, ensure_ascii=False)


def test_source_as_of_date_and_closed_phase_count_as_qualified_coverage():
    registry = {
        "source_fields": [
            {
                "source": "Eastmoney",
                "code": "f44",
                "canonical": "",
                "meaning": "",
                "status": "unverified",
            }
        ]
    }
    lineage = _lineage(("Eastmoney", "push2"))
    snapshot = _snapshot(
        "push2",
        {"scheme": "em.stock_get", "stocks": {"600000": {"data": {"f44": 10.5}}}},
    )

    result = coverage.build_field_coverage(
        [snapshot],
        registry,
        lineage,
        dt.date(2026, 10, 14),
        trading_window_dates=[dt.date(2026, 10, 14)],
    )

    assert result["fields"][0]["source_as_of_days"] == ["T:20261014"]
    assert result["fields"][0]["source_as_of_sample_counts"] == {"T:20261014": 1}


def test_kph_coverage_requires_complete_pagination_like_collision():
    registry = {
        "source_fields": [
            {
                "source": "开盘红",
                "code": "market_cap",
                "canonical": "",
                "meaning": "",
                "status": "unverified",
            }
        ]
    }
    lineage = _lineage(("开盘红", "kph"))
    complete = _snapshot(
        "kph",
        {
            "scheme": "kph.history",
            "pagination": {"complete": True},
            "stocks": {"600000": {"market_cap": 100.0}},
        },
    )
    incomplete = _snapshot(
        "kph",
        {
            "scheme": "kph.history",
            "pagination": {"complete": False},
            "stocks": {"600000": {"market_cap": 90.0}},
        },
    )
    incomplete.sample_date = dt.date(2026, 10, 15)
    incomplete.capture_date = dt.date(2026, 10, 15)

    result = coverage.build_field_coverage(
        [complete, incomplete],
        registry,
        lineage,
        dt.date(2026, 10, 15),
        trading_window_dates=[dt.date(2026, 10, 14), dt.date(2026, 10, 15)],
    )

    row = result["fields"][0]
    assert row["candidate_days"] == ["T:20261014"]
    assert row["source_as_of_days"] == ["T:20261014"]
    assert result["summary"]["kph_incomplete_pagination_snapshots_excluded"] == 1
    assert any("pagination.complete=true" in item for item in result["diagnostics"])


def test_retired_legacy_identity_does_not_make_current_kph_path_ambiguous():
    registry = {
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
        ]
    }
    lineage = _lineage(("开盘红", "kph"), ("开盘红(Levistock适配)", "kph"))
    snapshot = _snapshot(
        "kph",
        {
            "scheme": "kph.history",
            "pagination": {"complete": True},
            "stocks": {"600000": {"net_inflow": 1200.0}},
        },
    )

    result = coverage.build_field_coverage(
        [snapshot],
        registry,
        lineage,
        dt.date(2026, 10, 14),
        trading_window_dates=[dt.date(2026, 10, 14)],
    )

    assert result["summary"]["ambiguous_targets"] == 0
    assert result["fields"][0]["identity_status"] == "mapped"
    assert result["fields"][0]["source_as_of_days"] == ["T:20261014"]


def test_verified_row_timestamp_qualifies_only_matching_record_dates():
    registry = {
        "source_fields": [
            {"source": "Eastmoney", "code": "f63", "status": "unverified"},
            {
                "source": "Eastmoney",
                "code": "f124",
                "status": "verified",
                "unit": "Unix 秒",
                "meaning": "行情更新时间戳",
            },
        ]
    }
    lineage = _lineage(("Eastmoney", "ulist239"))
    policy = {
        "row_timestamp_witnesses": [
            {
                "source": "Eastmoney",
                "code": "f124",
                "timestamp_format": "unix_seconds",
                "unit": "Unix 秒",
                "meaning_contains": "时间戳",
            }
        ]
    }
    timestamp_witness_index = temporal_policy.build_runtime_timestamp_witness_index(
        policy, registry, lineage
    )
    snapshot = _snapshot(
        "ulist239",
        {
            "scheme": "em.ulist_np",
            "stocks": {
                "600000": {"data": {"f63": 100.0, "f124": 1794987252}},
                "600001": {"data": {"f63": 200.0, "f124": 1794900852}},
            },
        },
        origin="meta_data_date",
    )
    snapshot.sample_date = dt.date(2026, 11, 18)
    snapshot.capture_date = dt.date(2026, 11, 19)

    result = coverage.build_field_coverage(
        [snapshot],
        registry,
        lineage,
        dt.date(2026, 11, 19),
        trading_window_dates=[dt.date(2026, 11, 18)],
        timestamp_witness_index=timestamp_witness_index,
    )

    target = next(row for row in result["fields"] if row["code"] == "f63")
    assert target["candidate_sample_counts"] == {"T:20261118": 2}
    assert target["source_as_of_sample_counts"] == {"T:20261118": 1}
    assert target["date_origins"] == ["record.timestamp", "timestamp_mismatch"]


def test_ftshare_context_fields_are_covered_by_explicit_record_trade_date():
    codes = (
        "first_limit_up_time",
        "limit_up_break",
        "limit_up_break_count",
        "limit_up_enter",
        "limit_up_price",
        "ready",
        "status",
        "symbol",
        "trade_date",
    )
    registry = {
        "source_fields": [
            {
                "source": "FTShare",
                "code": code,
                "path": f"market.limit_up_pool_yesterday[].{code}",
                "canonical": "",
                "meaning": "",
                "status": "unverified",
            }
            for code in codes
        ]
    }
    lineage = _lineage(("FTShare", "ftshare"))
    snapshot = _snapshot(
        "ftshare",
        {
            "scheme": "ftshare",
            "stocks": {},
            "market": {
                "limit_up_pool_yesterday": [
                    {
                        "symbol": "000017.XSHE",
                        "trade_date": "20261013",
                        "first_limit_up_time": "09:32:24",
                        "limit_up_break": ["09:32:45"],
                        "limit_up_break_count": 1,
                        "limit_up_enter": [],
                        "limit_up_price": "10.4100",
                        "ready": False,
                        "status": "limit_up",
                    }
                ]
            },
        },
        origin="meta_data_date",
    )
    snapshot.sample_date = dt.date(2026, 10, 14)

    result = coverage.build_field_coverage(
        [snapshot],
        registry,
        lineage,
        dt.date(2026, 10, 14),
        trading_window_dates=[dt.date(2026, 10, 13)],
    )

    assert result["summary"]["targets_observed"] == len(codes)
    assert result["summary"]["targets_with_3_source_as_of_days"] == 0
    for row in result["fields"]:
        assert row["candidate_days"] == ["T:20261013"]
        assert row["source_as_of_days"] == ["T:20261013"]
        assert row["candidate_sample_counts"] == {"T:20261013": 1}
        assert row["date_origins"] == ["record.trade_date"]
    assert "10.4100" not in json.dumps(result, ensure_ascii=False)


def test_kph_ladder_coverage_uses_limit_timestamp_date_not_request_folder():
    registry = {
        "source_fields": [
            {
                "source": "市场源(market_sources)",
                "code": "limit_time",
                "status_evidence": {"adjudication_ids": ["20261119-market-sources-limit-time"]},
                "canonical": "limit_time",
                "meaning": "涨停时间",
                "status": "unverified",
            }
        ]
    }
    lineage = _lineage(("市场源(market_sources)", "market_sources"))
    snapshot = _snapshot(
        "market_sources",
        {
            "scheme": "market.mixed",
            "kph_limit_ladder": [{"code": "002148", "limit_time": 1794792300, "limit_count": 1}],
        },
        origin="folder_inferred",
    )
    snapshot.sample_date = dt.date(2026, 11, 17)
    snapshot.capture_date = dt.date(2026, 11, 17)
    snapshot.folder = "20261117"

    result = coverage.build_field_coverage(
        [snapshot],
        registry,
        lineage,
        dt.date(2026, 11, 17),
        trading_window_dates=[dt.date(2026, 11, 16), dt.date(2026, 11, 17)],
    )

    row = result["fields"][0]
    assert row["candidate_days"] == ["T:20261116"]
    assert row["source_as_of_days"] == ["T:20261116"]
    assert row["date_origins"] == ["record.limit_time_unix_seconds"]
    assert result["summary"]["missing_market_record_trade_dates"] == 0


def test_daily_refresh_merges_tuple_window_warnings_and_writes_local_index(tmp_path, monkeypatch):
    report_day = dt.date(2026, 10, 14)
    registry = {
        "source_fields": [
            {
                "source": "Eastmoney",
                "code": "f44",
                "canonical": "",
                "meaning": "",
                "status": "unverified",
            }
        ]
    }
    lineage = _lineage(("Eastmoney", "push2"))
    snapshot = _snapshot(
        "push2",
        {"scheme": "em.stock_get", "stocks": {"600000": {"data": {"f44": 10.5}}}},
    )
    folder_window = SimpleNamespace(
        folders=[],
        market_folders=[],
        event_folders=[],
        trading_dates=(report_day.strftime("%Y%m%d"),),
        event_start=None,
        event_end=None,
        warnings=("window warning",),
    )
    state_dir = tmp_path / "coverage"
    monkeypatch.setattr(
        coverage.cdates, "discover_capture_folders", lambda _: ([], ["discovery warning"])
    )
    monkeypatch.setattr(
        coverage.cdates, "select_folder_window", lambda *args, **kwargs: folder_window
    )
    monkeypatch.setattr(
        coverage.cdates,
        "select_snapshots",
        lambda *args, **kwargs: ([snapshot], ["snapshot warning"]),
    )
    monkeypatch.setattr(coverage.fra, "load_registry", lambda: registry)
    monkeypatch.setattr(coverage.sla, "load_source_lineage", lambda **kwargs: lineage)
    monkeypatch.setattr(
        coverage.TP,
        "load_policy",
        lambda: {"row_timestamp_witnesses": []},
    )
    monkeypatch.setattr(coverage, "LOCAL_STATE_DIR", str(state_dir))

    summary = coverage.refresh_daily_coverage(
        str(tmp_path / "20261014"), {"data_date": "20261014"}, data_dir=str(tmp_path)
    )

    saved = json.loads((state_dir / "coverage_20261014.json").read_text(encoding="utf-8"))
    assert summary["status"] == "ok"
    assert "discovery warning" in saved["diagnostics"]
    assert "window warning" in saved["diagnostics"]
    assert "snapshot warning" in saved["diagnostics"]


def test_coverage_fingerprint_ignores_its_own_derived_summary(tmp_path):
    import json
    from scripts.field_evidence_coverage import coverage_input_fingerprint

    folder = tmp_path / "20261216"
    folder.mkdir()
    meta = folder / "meta.json"
    meta.write_text(json.dumps({"data_date": "20261216"}), encoding="utf-8")
    before = coverage_input_fingerprint(str(tmp_path))
    meta.write_text(
        json.dumps({"data_date": "20261216", "field_evidence_coverage": {"count": 1}}),
        encoding="utf-8",
    )
    assert coverage_input_fingerprint(str(tmp_path)) == before
    meta.write_text(
        json.dumps({"data_date": "20261216", "sources": {"push2": {"ok": True}}}), encoding="utf-8"
    )
    assert coverage_input_fingerprint(str(tmp_path)) != before
