import gzip
import json
import pytest
from pathlib import Path

from scripts.reference_repository_capture import (
    _DailyReferenceCapture,
    _base_params,
    _persistent_rate_limit,
    capture_daily_reference_interfaces,
)


def _fake_reference_requester(stock_codes):
    calls = []

    def requester(interface_id, params, source_code):
        calls.append((interface_id, dict(params), source_code))
        if interface_id.startswith("efinance:"):
            event_id = interface_id.removeprefix("efinance:")
            body = params.get("__body__") or {}
            if event_id.startswith("market_realtime_quotes_page_"):
                return [{"f12": code, "f14": f"Name{code}"} for code in stock_codes]
            if event_id == "report_dates":
                return [{"REPORT_DATE": "2026-09-30"}]
            if event_id == "top10_holder_dates":
                return [{"BaoGaoQi": "2026-09-30"}]
            if event_id.startswith("index_members_"):
                return [{"StockCode": code} for code in stock_codes]
            if event_id == "latest_ipo_info":
                return [{"SECURITY_CODE": "688001"}]
            if event_id in {"company_performance", "latest_holder_number", "daily_billboard"}:
                return [{"SECURITY_CODE": code} for code in stock_codes]
            candidates = []
            for key in ("id", "keyword"):
                value = params.get(key)
                if isinstance(value, str) and len(value) == 6 and value.isdigit():
                    candidates.append(value)
            secid = params.get("secid")
            if isinstance(secid, str) and "." in secid:
                candidates.append(secid.rsplit(".", 1)[-1])
            secids = params.get("secids")
            if isinstance(secids, str):
                candidates.extend(item.rsplit(".", 1)[-1] for item in secids.split(","))
            fc = body.get("fc")
            if isinstance(fc, str) and len(fc) >= 6:
                candidates.append(fc[:6])
            selected = [code for code in dict.fromkeys(candidates) if code in stock_codes]
            if selected:
                return [{"code": code, "SECURITY_CODE": code} for code in selected]
            if event_id.startswith("top10_holder_detail"):
                return [{"holder": "sample"}]
            return [{"sample": event_id}]

        dynamic_fields = {
            "cls_sector_industry": {"plate_code": "BK001"},
            "eastmoney_stock_sector_belong": {"sector_code": "BK001"},
            "kph_sector_ranking": {"plate_id": "801807", "amount": -130, "stock_count": -130},
            "concept_related_boards_tdx": {"concept_code": f"C{params.get('code', '000001')}"},
            "cninfo_announcements": {
                "url": f"https://example.invalid/{params.get('code', '000001')}.pdf"
            },
            "stock_irm_cninfo": {"question_id": f"Q{params.get('code', '000001')}"},
        }
        if interface_id in dynamic_fields:
            return [dynamic_fields[interface_id]]
        code = params.get("code")
        if interface_id == "eastmoney_stock_realtime_snapshot" and isinstance(code, str):
            return [
                {"symbol": item.strip(), "name": f"Name{item.strip()}"}
                for item in code.split(",")
                if item.strip()
            ]
        if interface_id == "stock_basic_info_exchange" and isinstance(code, str):
            codes = [item.strip() for item in code.split(",") if item.strip()]
            return [{"code": item} for item in codes]
        if not code:
            code = params.get("stock") or params.get("symbol")
        digits = "".join(char for char in str(code or "") if char.isdigit())[-6:]
        return [{"code": digits}] if digits else [{"sample": interface_id}]

    return requester, calls


def test_daily_reference_capture_covers_full_axdata_and_efinance_inventory_without_network(
    tmp_path,
):
    stock_codes = [
        "000001",
        "000002",
        "000063",
        "000333",
        "000651",
        "000725",
        "000858",
        "002415",
        "002594",
        "300059",
        "300124",
        "300750",
        "600000",
        "600036",
        "600276",
        "600519",
        "601318",
        "603986",
        "688001",
        "920001",
    ]
    requester, calls = _fake_reference_requester(stock_codes)
    progress = []
    result = capture_daily_reference_interfaces(
        out_dir=tmp_path,
        data_date="20261202",
        market_phase="after_close",
        pool=[{"code": code} for code in stock_codes],
        requester=requester,
        progress=progress.append,
    )

    assert result["status"] == "complete"
    assert result["inventory_count"] == 257
    assert result["efinance_route_count"] == 18
    assert result["gateway_observed_call_count"] == 0
    assert calls
    assert any("10/257" in message for message in progress)
    assert any("257/257" in message for message in progress)
    assert any("efinance" in message for message in progress)

    summary = json.loads((tmp_path / "reference_repository_capture_summary.json").read_text())
    quarantined = next(
        item for item in summary["interfaces"] if item["interface_id"] == "kph_sector_ranking"
    )
    assert quarantined["status"] == "quarantined"
    assert quarantined["requests_added"] == 0
    assert sum(call[0] == "kph_sector_ranking" for call in calls) == 1
    stock_routes = [item for item in summary["interfaces"] if item.get("scope") == "stock_pool"]
    batched_route = next(
        item for item in stock_routes if item["interface_id"] == "stock_basic_info_exchange"
    )
    batched_snapshot = next(
        item for item in stock_routes if item["interface_id"] == "eastmoney_stock_realtime_snapshot"
    )
    per_stock_routes = [
        item for item in stock_routes if item is not batched_route and item is not batched_snapshot
    ]
    assert stock_routes
    assert all(item["planned_request_count"] == 20 for item in per_stock_routes)
    assert all(item["successful_request_count"] == 20 for item in per_stock_routes)
    assert all(item["sampled_codes"] == stock_codes for item in per_stock_routes)
    assert batched_route["sampling_basis"] == "batched_stock_code_filter"
    assert batched_route["planned_request_count"] == 1
    assert batched_route["successful_request_count"] == 1
    assert batched_route["sampled_codes"] == stock_codes
    assert batched_snapshot["sampling_basis"] == "batched_stock_code_filter"
    assert batched_snapshot["planned_request_count"] == 1
    assert batched_snapshot["successful_request_count"] == 1
    assert batched_snapshot["sampled_codes"] == stock_codes
    assert batched_snapshot["missing_codes"] == []
    assert all(
        item.get("independent_source_evidence") is False for item in summary["efinance_routes"]
    )

    with gzip.open(
        tmp_path / "reference_repository_capture.jsonl.gz", "rt", encoding="utf-8"
    ) as stream:
        events = [json.loads(line) for line in stream]
    assert any(event.get("kind") == "efinance_request" for event in events)
    assert any(event.get("kind") == "request" for event in events)


def test_complete_archive_fast_path_checks_checksum_and_capture_scope(tmp_path, monkeypatch):
    from scripts import reference_repository_capture as module
    from scripts import efinance_reference_capture

    monkeypatch.setattr(
        module,
        "_load_crosswalk",
        lambda: (
            {
                "interfaces": [
                    {
                        "interface_id": "cninfo_announcements",
                        "source_code": "cninfo",
                        "category": "公告数据",
                        "parameters": [{"name": "code", "required": True, "type": "string"}],
                    }
                ]
            },
            "test-crosswalk",
            "test-basis",
        ),
    )
    monkeypatch.setattr(
        efinance_reference_capture, "capture_efinance_interfaces", lambda *_a, **_k: []
    )
    pool = [{"code": "600519"}]
    calls = []

    def requester(interface_id, params, source_code):
        calls.append((interface_id, params, source_code))
        return [{"code": params["code"]}]

    first = capture_daily_reference_interfaces(
        out_dir=tmp_path,
        data_date="20261216",
        market_phase="after_close",
        pool=pool,
        requester=requester,
    )
    assert first["status"] == "complete"
    saved_calls = len(calls)
    second = capture_daily_reference_interfaces(
        out_dir=tmp_path,
        data_date="20261216",
        market_phase="after_close",
        pool=pool,
        requester=requester,
    )
    assert second["status"] == "already_captured"
    assert len(calls) == saved_calls

    (tmp_path / "reference_repository_capture.jsonl.gz").write_bytes(b"broken archive")
    third = capture_daily_reference_interfaces(
        out_dir=tmp_path,
        data_date="20261216",
        market_phase="after_close",
        pool=pool,
        requester=requester,
    )
    assert third["status"] == "complete"
    assert third["status"] != "already_captured"
    assert len(calls) > saved_calls
    summary = json.loads((tmp_path / "reference_repository_capture_summary.json").read_text())
    assert summary["schema_version"] == module.CAPTURE_SCHEMA_VERSION
    assert summary["capture_sha256"]
    assert summary["pool_codes_sha256"]


def test_resume_keeps_new_partial_request_after_final_archive_events(tmp_path, monkeypatch):
    from scripts import reference_repository_capture as module

    monkeypatch.setattr(
        module,
        "_load_crosswalk",
        lambda: (
            {
                "interfaces": [
                    {
                        "interface_id": "cninfo_announcements",
                        "source_code": "cninfo",
                        "category": "公告数据",
                        "parameters": [{"name": "code", "required": True, "type": "string"}],
                    }
                ]
            },
            "test-crosswalk",
            "test-basis",
        ),
    )
    pool = [{"code": "600519"}]
    calls = []

    def requester(interface_id, params, source_code):
        calls.append(interface_id)
        return [{"value": "old"}]

    kwargs = {
        "out_dir": tmp_path,
        "data_date": "20261216",
        "market_phase": "after_close",
        "pool": pool,
        "only_interface_ids": {"cninfo_announcements"},
    }
    first = capture_daily_reference_interfaces(requester=requester, **kwargs)
    assert first["status"] == "complete"
    assert calls == ["cninfo_announcements"]
    with gzip.open(tmp_path / module.CAPTURE_FILENAME, "rt", encoding="utf-8") as stream:
        events = [json.loads(line) for line in stream]
    old_request = next(event for event in events if event.get("kind") == "request")
    newer_request = dict(old_request)
    newer_request["records"] = [{"value": "new"}]
    newer_request["run_id"] = "newer-partial-run"
    with (tmp_path / module.PARTIAL_FILENAME).open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(newer_request) + "\n")

    def unexpected_request(*_args):
        raise AssertionError("valid resumed success should prevent another network request")

    resumed = capture_daily_reference_interfaces(requester=unexpected_request, **kwargs)

    assert resumed["status"] == "complete"
    with gzip.open(tmp_path / module.CAPTURE_FILENAME, "rt", encoding="utf-8") as stream:
        events = [json.loads(line) for line in stream]
    requests = [event for event in events if event.get("kind") == "request"]
    assert any(event.get("records") == [{"value": "new"}] for event in requests)


def test_reference_restore_deduplicates_and_quarantines_changed_crosswalk(tmp_path):
    from scripts import reference_repository_capture as module

    final = tmp_path / module.CAPTURE_FILENAME
    partial = tmp_path / module.PARTIAL_FILENAME
    event = {
        "kind": "request",
        "interface_id": "sample",
        "params": {"code": "600000"},
        "data_date": "2026-12-16",
        "market_phase": "closed",
        "pool_codes_sha256": "pool",
        "crosswalk_sha256": "current",
        "status": "ok",
    }
    with gzip.open(final, "wt", encoding="utf-8") as stream:
        stream.write(json.dumps(event) + "\n")
    partial.write_text(json.dumps({**event, "records": ["new"]}) + "\n", encoding="utf-8")
    kwargs = dict(
        data_date="2026-12-16",
        market_phase="closed",
        pool_codes_sha256="pool",
        crosswalk_sha256="current",
    )
    for _ in range(3):
        assert module._restore_partial_requests(final_path=final, partial_path=partial, **kwargs)
    assert len(partial.read_text(encoding="utf-8").splitlines()) == 1
    module._quarantine_stale_partial(partial, **{**kwargs, "crosswalk_sha256": "changed"})
    assert partial.read_text(encoding="utf-8") == ""
    assert len(list(tmp_path.glob("*.stale-*"))) == 1


def test_reference_restore_does_not_relabel_old_crosswalk_events(tmp_path):
    from scripts import reference_repository_capture as module

    final = tmp_path / module.CAPTURE_FILENAME
    partial = tmp_path / module.PARTIAL_FILENAME
    event = {
        "kind": "request",
        "interface_id": "sample",
        "data_date": "2026-12-16",
        "market_phase": "closed",
        "pool_codes_sha256": "pool",
        "crosswalk_sha256": "old",
    }
    with gzip.open(final, "wt", encoding="utf-8") as stream:
        stream.write(json.dumps(event) + "\n")
    assert module._restore_partial_requests(
        final_path=final,
        partial_path=partial,
        data_date="2026-12-16",
        market_phase="closed",
        pool_codes_sha256="pool",
        crosswalk_sha256="current",
    )
    assert not partial.exists()


def test_reference_publication_failure_preserves_previous_pair(tmp_path, monkeypatch):
    from scripts import collision_state, reference_repository_capture as module

    capture = _DailyReferenceCapture(
        out_dir=tmp_path,
        data_date="2026-12-16",
        market_phase="closed",
        interfaces=[],
        crosswalk_sha256="test",
        requester=None,
    )
    capture.final_path.write_bytes(b"old archive")
    capture.summary_path.write_text("old summary", encoding="utf-8")
    original_replace = collision_state.os.replace

    def fail_summary(src, dst):
        if Path(dst) == capture.summary_path:
            raise OSError("simulated failure")
        return original_replace(src, dst)

    monkeypatch.setattr(collision_state.os, "replace", fail_summary)
    with pytest.raises(OSError, match="simulated failure"):
        capture._finalize([])
    assert capture.final_path.read_bytes() == b"old archive"
    assert capture.summary_path.read_text(encoding="utf-8") == "old summary"


def test_axdata_interface_selection_does_not_run_efinance(tmp_path, monkeypatch):
    from scripts import reference_repository_capture as module
    from scripts import efinance_reference_capture

    monkeypatch.setattr(
        module,
        "_load_crosswalk",
        lambda: (
            {
                "interfaces": [
                    {
                        "interface_id": "cninfo_announcements",
                        "source_code": "cninfo",
                        "category": "公告数据",
                        "parameters": [{"name": "code", "required": True, "type": "string"}],
                    }
                ]
            },
            "test-crosswalk",
            "test-basis",
        ),
    )
    monkeypatch.setattr(
        efinance_reference_capture,
        "capture_efinance_interfaces",
        lambda *_a, **_k: pytest.fail("AxData-only selection must not invoke efinance"),
    )
    requester, calls = _fake_reference_requester(["600519"])

    result = capture_daily_reference_interfaces(
        out_dir=tmp_path,
        data_date="20261216",
        market_phase="after_close",
        pool=[{"code": "600519"}],
        requester=requester,
        only_interface_ids={"cninfo_announcements"},
    )

    assert result["status"] == "complete"
    assert calls and all(call[0] == "cninfo_announcements" for call in calls)


def test_targeted_efinance_route_resume_does_not_probe_other_interfaces(tmp_path):
    stock_codes = ["000007", "600519", "920508"]
    requester, calls = _fake_reference_requester(stock_codes)

    result = capture_daily_reference_interfaces(
        out_dir=tmp_path,
        data_date="20261203",
        market_phase="closed",
        pool=[{"code": code} for code in stock_codes],
        requester=requester,
        only_efinance_routes={"get_realtime_quotes_by_fs"},
    )

    assert result["status"] == "partial"
    assert result["inventory_count"] == 257
    assert result["gateway_observed_call_count"] == 0
    assert calls
    assert all(call[0].startswith("efinance:") for call in calls)
    assert all(call[0] == "efinance:market_realtime_quotes_page_1" for call in calls)

    summary = json.loads((tmp_path / "reference_repository_capture_summary.json").read_text())
    assert summary["capture_scope"] == "targeted_resume"
    assert summary["resumed_efinance_routes"] == ["get_realtime_quotes_by_fs"]
    assert all(item["status"] == "not_run_in_targeted_resume" for item in summary["interfaces"])
    selected = next(
        item
        for item in summary["efinance_routes"]
        if item["function"] == "get_realtime_quotes_by_fs"
    )
    assert selected["status"] == "sampled"
    assert selected["matched_stock_count"] == len(stock_codes)


def test_targeted_efinance_resume_accepts_daily_sample_name_after_cooldown(tmp_path):
    stock_codes = ["000007", "600519", "920508"]
    first_calls = []

    def cooldown_requester(interface_id, params, source_code):
        first_calls.append((interface_id, dict(params), source_code))
        if interface_id == "efinance:quote_history":
            raise RuntimeError("provider_cooldown")
        return _fake_reference_requester(stock_codes)[0](interface_id, params, source_code)

    first = capture_daily_reference_interfaces(
        out_dir=tmp_path,
        data_date="20261203",
        market_phase="closed",
        pool=[{"code": code} for code in stock_codes],
        requester=cooldown_requester,
        only_efinance_routes={"get_quote_history_single"},
    )
    assert first["status"] == "partial"
    assert len(first_calls) == 1

    requester, calls = _fake_reference_requester(stock_codes)
    resumed = capture_daily_reference_interfaces(
        out_dir=tmp_path,
        data_date="20261203",
        market_phase="closed",
        pool=[{"code": code} for code in stock_codes],
        requester=requester,
        only_efinance_routes={"quote_history"},
    )

    assert resumed["status"] == "partial"
    assert calls
    assert all(call[0] == "efinance:quote_history" for call in calls)
    summary = json.loads((tmp_path / "reference_repository_capture_summary.json").read_text())
    selected = next(
        item
        for item in summary["efinance_routes"]
        if item["function"] == "get_quote_history_single"
    )
    assert summary["resumed_efinance_routes"] == ["quote_history"]
    assert selected["status"] == "sampled"
    assert selected["successful_stock_request_count"] == len(stock_codes)


def test_targeted_efinance_page_event_name_selects_parent_market_route(tmp_path):
    stock_codes = ["000007", "600519"]
    requester, calls = _fake_reference_requester(stock_codes)

    capture_daily_reference_interfaces(
        out_dir=tmp_path,
        data_date="20261203",
        market_phase="closed",
        pool=[{"code": code} for code in stock_codes],
        requester=requester,
        only_efinance_routes={"market_realtime_quotes_page_5"},
    )

    assert calls
    assert all(call[0] == "efinance:market_realtime_quotes_page_1" for call in calls)
    summary = json.loads((tmp_path / "reference_repository_capture_summary.json").read_text())
    selected = next(
        item
        for item in summary["efinance_routes"]
        if item["function"] == "get_realtime_quotes_by_fs"
    )
    assert selected["status"] == "sampled"


def test_efinance_summary_distinguishes_local_cooldown_from_upstream_rate_limit():
    from scripts.efinance_reference_capture import _summarize_direct

    spec = {"function": "get_base_info", "daily_sample": "base_info"}
    local_cooldown = _summarize_direct(
        spec,
        [
            {
                "event_id": "base_info",
                "status": "rate_limited",  # legacy event written before classification split
                "status_code": None,
                "error": "_ReferenceRequestError: provider_cooldown",
                "code": "600519",
            }
        ],
        ["600519"],
    )
    upstream_limit = _summarize_direct(
        spec,
        [
            {
                "event_id": "base_info",
                "status": "rate_limited",
                "status_code": 429,
                "error": "HTTP 429 Too Many Requests",
                "code": "600519",
            }
        ],
        ["600519"],
    )

    assert local_cooldown["status"] == "provider_cooldown"
    assert local_cooldown["provider_cooldown_skip_count"] == 1
    assert local_cooldown["upstream_rate_limit_count"] == 0
    assert upstream_limit["status"] == "rate_limited"
    assert upstream_limit["provider_cooldown_skip_count"] == 0
    assert upstream_limit["upstream_rate_limit_count"] == 1


def test_market_quote_sample_uses_complete_share_market_filter_and_stable_order(tmp_path):
    from scripts.efinance_reference_capture import (
        EFINANCE_ENDPOINTS,
        _sample_market_realtime_quotes,
    )

    stock_codes = ["000007", "600519", "920508"]
    requester, calls = _fake_reference_requester(stock_codes)
    capture = _DailyReferenceCapture(
        out_dir=tmp_path,
        data_date="2026-12-03",
        market_phase="closed",
        interfaces=[],
        crosswalk_sha256="test",
        requester=requester,
    )
    capture.pool_codes = stock_codes
    spec = next(
        item for item in EFINANCE_ENDPOINTS if item["function"] == "get_realtime_quotes_by_fs"
    )

    events = _sample_market_realtime_quotes(capture, spec, stock_codes)

    assert len(events) == 1
    assert calls[0][1]["fs"] == "m:0+t:6,m:0+t:80,m:1+t:2,m:1+t:23,m:0+t:81+s:2048"
    assert calls[0][1]["fid"] == "f12"


def test_efinance_resume_cache_key_includes_request_parameters(tmp_path):
    from scripts.efinance_reference_capture import _request_event

    requester, calls = _fake_reference_requester(["600519"])
    capture = _DailyReferenceCapture(
        out_dir=tmp_path,
        data_date="2026-12-03",
        market_phase="closed",
        interfaces=[],
        crosswalk_sha256="test",
        requester=requester,
    )

    _request_event(
        capture,
        "one_route",
        code="600519",
        url="https://example.invalid/quote",
        params={"fields": "f2,f12"},
    )
    _request_event(
        capture,
        "one_route",
        code="600519",
        url="https://example.invalid/quote",
        params={"fields": "f2,f63"},
    )

    assert len(calls) == 2
    assert calls[0][1]["fields"] == "f2,f12"
    assert calls[1][1]["fields"] == "f2,f63"


def test_exchange_stock_basic_info_batches_codes_into_one_adapter_request(tmp_path):
    stock_codes = ["600519", "601288", "000001"]
    requester, calls = _fake_reference_requester(stock_codes)
    interface = {
        "interface_id": "stock_basic_info_exchange",
        "source_code": "exchange",
        "category": "基础数据",
        "parameters": [{"name": "code", "required": True, "type": "string"}],
    }
    capture = _DailyReferenceCapture(
        out_dir=tmp_path,
        data_date="2026-12-03",
        market_phase="closed",
        interfaces=[interface],
        crosswalk_sha256="test",
        requester=requester,
    )
    capture.pool_codes = stock_codes

    summary = capture._capture_interface(interface)

    assert summary["status"] == "collected"
    assert summary["planned_request_count"] == 1
    assert summary["successful_request_count"] == 1
    assert summary["sampled_codes"] == stock_codes
    assert calls == [
        (
            "stock_basic_info_exchange",
            {"code": ",".join(stock_codes)},
            "exchange",
        )
    ]


def test_eastmoney_snapshot_batches_codes_and_reports_partial_response_coverage(tmp_path):
    stock_codes = ["600519", "000001", "920508"]
    calls = []

    def requester(interface_id, params, source_code):
        calls.append((interface_id, dict(params), source_code))
        return [{"symbol": "600519", "instrument_id": "600519.SH"}]

    interface = {
        "interface_id": "eastmoney_stock_realtime_snapshot",
        "source_code": "eastmoney",
        "category": "实时数据",
        "parameters": [
            {"name": "code", "required": False, "type": "string/list"},
            {"name": "filter_st", "required": False, "type": "boolean", "default": True},
        ],
    }
    capture = _DailyReferenceCapture(
        out_dir=tmp_path,
        data_date="2026-12-03",
        market_phase="closed",
        interfaces=[interface],
        crosswalk_sha256="test",
        requester=requester,
    )
    capture.pool_codes = stock_codes

    summary = capture._capture_interface(interface)

    assert summary["status"] == "partial"
    assert summary["sampling_basis"] == "batched_stock_code_filter"
    assert summary["planned_request_count"] == 1
    assert summary["successful_request_count"] == 1
    assert summary["sampled_codes"] == ["600519"]
    assert summary["missing_codes"] == ["000001", "920508"]
    assert calls == [
        (
            "eastmoney_stock_realtime_snapshot",
            {"code": ",".join(stock_codes), "filter_st": True},
            "eastmoney",
        )
    ]


def test_axdata_request_receives_source_adapter_with_request_protocol(tmp_path, monkeypatch):
    from stock_common.sc_datasource import _axdata

    interface = {
        "interface_id": "cls_limit_up_pool",
        "source_code": "cls",
        "category": "涨停池",
        "parameters": [],
    }
    capture = _DailyReferenceCapture(
        out_dir=tmp_path,
        data_date="2026-12-03",
        market_phase="closed",
        interfaces=[interface],
        crosswalk_sha256="test",
        requester=None,
    )

    class SourceAdapter:
        last_meta = {"source_url": "https://example.invalid/cls"}

        def supports(self, interface_name):
            return interface_name == "cls_limit_up_pool"

        def request(self, interface_name, params):
            raise AssertionError("request_interface owns the adapter call")

    provider_adapter = SourceAdapter()
    capture.provider_adapters["cls"] = provider_adapter
    received = {}

    def fake_get_axdata_records(interface_name, *, params, adapter):
        received.update(
            {"interface_name": interface_name, "params": dict(params), "adapter": adapter}
        )
        return [{"code": "600000"}]

    monkeypatch.setattr(_axdata, "get_axdata_records", fake_get_axdata_records)

    event = capture._execute_request("cls_limit_up_pool", {}, None)

    assert received["interface_name"] == "cls_limit_up_pool"
    assert received["adapter"] is provider_adapter
    assert event["status"] == "ok"
    assert event["records"] == [{"code": "600000"}]
    assert event["response_meta"] == {"source_url": "https://example.invalid/cls"}


def test_resume_keeps_eastmoney_cooldown_at_endpoint_scope(tmp_path):
    partial = Path(tmp_path) / ".reference_repository_capture.jsonl.partial"
    events = [
        {
            "kind": "request",
            "interface_id": "cls_limit_up_pool",
            "source_code": "cls",
            "params": {},
            "status": "blocked_source",
            "error": "three consecutive interface failures; source sampling stopped",
            "data_date": "2026-12-03",
            "market_phase": "closed",
        },
        {
            "kind": "request",
            "interface_id": "eastmoney_limit_up_pool",
            "source_code": "eastmoney",
            "params": {},
            "status": "blocked_source",
            "error": "HTTP 429 provider cooldown",
            "data_date": "2026-12-03",
            "market_phase": "closed",
        },
        {
            "kind": "efinance_request",
            "event_id": "get_quote_history_single",
            "source_code": "eastmoney",
            "code": "600000",
            "status": "blocked_source",
            "error": "provider_cooldown",
            "data_date": "2026-12-03",
            "market_phase": "closed",
        },
    ]
    partial.write_text("".join(json.dumps(event) + "\n" for event in events), encoding="utf-8")

    capture = _DailyReferenceCapture(
        out_dir=tmp_path,
        data_date="2026-12-03",
        market_phase="closed",
        interfaces=[],
        crosswalk_sha256="test",
        requester=None,
    )

    assert capture.stopped_sources == {}
    assert _persistent_rate_limit("HTTP 429") is True
    assert _persistent_rate_limit("provider_cooldown") is False


def test_eastmoney_cooldown_is_scoped_to_the_failed_interface(tmp_path):
    def requester(interface_id, _params, _source_code):
        if interface_id == "eastmoney_push2delay_route":
            raise RuntimeError("HTTP 429 provider cooldown")
        return [{"ok": True}]

    interfaces = [
        {"interface_id": "eastmoney_push2delay_route", "source_code": "eastmoney"},
        {"interface_id": "eastmoney_datacenter_route", "source_code": "eastmoney"},
    ]
    capture = _DailyReferenceCapture(
        out_dir=tmp_path,
        data_date="2026-12-03",
        market_phase="closed",
        interfaces=interfaces,
        crosswalk_sha256="test",
        requester=requester,
    )

    blocked = capture._execute_request("eastmoney_push2delay_route", {}, "600000")
    healthy = capture._execute_request("eastmoney_datacenter_route", {}, "600000")

    assert blocked["status"] == "rate_limited"
    assert healthy["status"] == "ok"
    assert capture.stopped_sources == {}
    assert "eastmoney:eastmoney_push2delay_route" in capture.stopped_interfaces


def test_stopped_efinance_route_does_not_log_per_stock_synthetic_skips(tmp_path):
    from scripts.efinance_reference_capture import _request_event

    capture = _DailyReferenceCapture(
        out_dir=tmp_path,
        data_date="2026-12-03",
        market_phase="closed",
        interfaces=[],
        crosswalk_sha256="test",
        requester=None,
    )
    capture.stopped_interfaces["eastmoney:efinance:quote_history"] = "provider_cooldown"
    partial = tmp_path / ".reference_repository_capture.jsonl.partial"

    result = _request_event(
        capture,
        "quote_history",
        code="600000",
        url="https://push2.eastmoney.com/api/qt/stock/kline/get",
    )

    assert result["status"] == "blocked_interface"
    assert not partial.exists()


def test_daily_params_respect_exchange_date_and_tdx_anchor_contracts():
    trade_date_params, trade_date_unresolved = _base_params(
        {
            "interface_id": "stock_historical_list_exchange",
            "parameters": [
                {"name": "trade_date", "required": False},
                {"name": "start_date", "required": False},
                {"name": "end_date", "required": False},
            ],
        },
        None,
        "2026-12-03",
    )
    assert trade_date_params == {"trade_date": "20261203"}
    assert trade_date_unresolved == []

    none_adjust_params, _ = _base_params(
        {
            "interface_id": "stock_kline_daily_tdx",
            "parameters": [
                {"name": "adjust", "required": False, "default": "none"},
                {"name": "anchor_date", "required": False},
            ],
        },
        "600000",
        "2026-12-03",
    )
    fixed_qfq_params, _ = _base_params(
        {
            "interface_id": "stock_kline_daily_tdx",
            "parameters": [
                {"name": "adjust", "required": False, "default": "fixed_qfq"},
                {"name": "anchor_date", "required": False},
            ],
        },
        "600000",
        "2026-12-03",
    )
    assert none_adjust_params == {"adjust": "none"}
    assert fixed_qfq_params["anchor_date"] == "20261203"

    for interface_id in ("stock_kline_minute_tdx", "stock_kline_nminute_tdx"):
        params, _ = _base_params(
            {
                "interface_id": interface_id,
                "parameters": [
                    {"name": "anchor_date", "required": False},
                    {"name": "adjust", "required": False, "default": "none"},
                ],
            },
            "600000",
            "2026-12-03",
        )
        fixed_qfq_params, _ = _base_params(
            {
                "interface_id": interface_id,
                "parameters": [
                    {"name": "anchor_date", "required": False},
                    {"name": "adjust", "required": False, "default": "fixed_qfq"},
                ],
            },
            "600000",
            "2026-12-03",
        )
        assert params == {"adjust": "none"}
        assert fixed_qfq_params == {"anchor_date": "20261203", "adjust": "fixed_qfq"}


def test_tdx_interface_errors_do_not_stop_other_source_interfaces(tmp_path):
    validation_error = type("SourceRequestValidationError", (Exception,), {})
    adapter_error = type("SourceAdapterError", (Exception,), {})
    error_types = {
        "tdx_validation": validation_error,
        "tdx_adapter": adapter_error,
    }

    def requester(interface_id, _params, _source_code):
        error_type = error_types.get(interface_id)
        if error_type is not None:
            raise error_type("invalid interface-specific payload or parameters")
        return [{"ok": True}]

    interfaces = [
        {"interface_id": interface_id, "source_code": "tdx"}
        for interface_id in (*error_types, "tdx_healthy")
    ]
    capture = _DailyReferenceCapture(
        out_dir=tmp_path,
        data_date="2026-12-03",
        market_phase="closed",
        interfaces=interfaces,
        crosswalk_sha256="test",
        requester=requester,
    )

    for interface_id in error_types:
        for index in range(3):
            event = capture._execute_request(interface_id, {"sample": index}, "600000")
            assert event["status"] == "failed"

    healthy = capture._execute_request("tdx_healthy", {}, "600000")
    assert healthy["status"] == "ok"
    assert capture.stopped_sources == {}
    assert set(capture.stopped_interfaces) == {"tdx:tdx_validation", "tdx:tdx_adapter"}


def test_tdx_provider_outage_still_stops_source_after_three_failures(tmp_path):
    def requester(_interface_id, _params, _source_code):
        raise type("SourceUnavailableError", (Exception,), {})("TDX upstream HTTP 502")

    capture = _DailyReferenceCapture(
        out_dir=tmp_path,
        data_date="2026-12-03",
        market_phase="closed",
        interfaces=[
            {"interface_id": "tdx_unavailable", "source_code": "tdx"},
            {"interface_id": "tdx_other", "source_code": "tdx"},
        ],
        crosswalk_sha256="test",
        requester=requester,
    )

    for index in range(3):
        event = capture._execute_request("tdx_unavailable", {"sample": index}, "600000")
        assert event["status"] == "failed"

    blocked = capture._execute_request("tdx_other", {}, "600000")
    assert blocked["status"] == "blocked_source"
    assert capture.stopped_sources["tdx"] == (
        "three consecutive provider failures; source sampling stopped"
    )


def test_targeted_resume_preserves_unselected_interface_summaries(tmp_path):
    calls = []

    def requester(interface_id, _params, source_code):
        calls.append((interface_id, source_code))
        return [{"ok": True}]

    previous_summary = {
        "interfaces": [
            {
                "interface_id": "sina_previous",
                "source_code": "sina",
                "status": "collected",
                "planned_request_count": 1,
            }
        ],
        "efinance_routes": [{"function": "previous", "status": "sampled"}],
    }
    capture = _DailyReferenceCapture(
        out_dir=tmp_path,
        data_date="2026-12-03",
        market_phase="closed",
        interfaces=[
            {"interface_id": "sina_previous", "source_code": "sina", "parameters": []},
            {"interface_id": "cninfo_retry", "source_code": "cninfo", "parameters": []},
        ],
        crosswalk_sha256="test",
        requester=requester,
        only_sources={"cninfo"},
        previous_summary=previous_summary,
    )

    result = capture.run()

    assert calls == [("cninfo_retry", "cninfo")]
    assert result["inventory_count"] == 2
    assert result["efinance_route_count"] == 1
    saved = json.loads((tmp_path / "reference_repository_capture_summary.json").read_text())
    assert saved["capture_scope"] == "targeted_resume"
    assert saved["resumed_sources"] == ["cninfo"]
    by_id = {row["interface_id"]: row for row in saved["interfaces"]}
    assert by_id["sina_previous"]["status"] == "collected"
    assert by_id["cninfo_retry"]["status"] == "collected"


def test_stock_derived_dynamic_interfaces_sample_the_pool_and_deduplicate_shared_selectors(
    tmp_path,
):
    stock_codes = [f"{index:06d}" for index in range(1, 21)]
    requester, calls = _fake_reference_requester(stock_codes)
    interfaces = [
        {
            "interface_id": "cninfo_announcements",
            "source_code": "cninfo",
            "category": "公告数据",
            "parameters": [{"name": "code", "required": True, "type": "string"}],
        },
        {
            "interface_id": "cninfo_announcement_detail",
            "source_code": "cninfo",
            "category": "公告数据",
            "parameters": [{"name": "url", "required": True, "type": "string"}],
        },
        {
            "interface_id": "eastmoney_stock_sector_belong",
            "source_code": "eastmoney",
            "category": "板块数据",
            "parameters": [{"name": "code", "required": True, "type": "string"}],
        },
        {
            "interface_id": "eastmoney_sector_constituents",
            "source_code": "eastmoney",
            "category": "板块数据",
            "parameters": [{"name": "sector_code", "required": True, "type": "string"}],
        },
    ]
    capture = _DailyReferenceCapture(
        out_dir=tmp_path,
        data_date="2026-12-02",
        market_phase="after_close",
        interfaces=interfaces,
        crosswalk_sha256="test",
        requester=requester,
    )
    capture.pool_codes = stock_codes

    announcement = capture._capture_interface(interfaces[1])
    constituents = capture._capture_interface(interfaces[3])

    assert announcement["status"] == "collected"
    assert announcement["planned_request_count"] == 20
    assert announcement["sampled_codes"] == stock_codes
    assert constituents["planned_request_count"] == 1
    assert constituents["sampled_codes"] == stock_codes
    assert constituents["sampling_basis"] == "stock_derived_selector"
    assert len([call for call in calls if call[0] == "cninfo_announcements"]) == 20
    assert len([call for call in calls if call[0] == "cninfo_announcement_detail"]) == 20
    assert len([call for call in calls if call[0] == "eastmoney_stock_sector_belong"]) == 20
    assert len([call for call in calls if call[0] == "eastmoney_sector_constituents"]) == 1


def test_sina_stock_alias_uses_all_pool_codes_and_target_date(tmp_path):
    stock_codes = [f"{index:06d}" for index in range(1, 21)]
    calls = []

    def requester(interface_id, params, _source_code):
        calls.append((interface_id, dict(params)))
        return [{"sample": True}]

    interface = {
        "interface_id": "stock_intraday_sina",
        "source_code": "sina",
        "category": "股票行情",
        "parameters": [
            {"name": "symbol", "required": False, "default": "sz000001"},
            {"name": "date", "required": False, "default": "20260703"},
            {"name": "page", "required": False, "default": 1},
            {"name": "limit", "required": False, "default": 60},
        ],
    }
    capture = _DailyReferenceCapture(
        out_dir=tmp_path,
        data_date="2026-12-02",
        market_phase="after_close",
        interfaces=[interface],
        crosswalk_sha256="test",
        requester=requester,
    )
    capture.pool_codes = stock_codes

    summary = capture._capture_interface(interface)

    assert summary["status"] == "collected"
    assert [params["symbol"] for _, params in calls] == [f"sz{code}" for code in stock_codes]
    assert {params["date"] for _, params in calls} == {"20261202"}


def test_efinance_request_logs_redact_static_query_tokens(tmp_path):
    from scripts.efinance_reference_capture import _request_event

    requester, _ = _fake_reference_requester(["600000"])
    capture = _DailyReferenceCapture(
        out_dir=tmp_path,
        data_date="2026-12-02",
        market_phase="after_close",
        interfaces=[],
        crosswalk_sha256="test",
        requester=requester,
    )
    event = _request_event(
        capture,
        "token_redaction",
        code=None,
        url="https://example.invalid/data",
        params={"token": "secret-token", "ut": "secret-ut", "client": "WEB"},
    )

    assert event["params"] == {
        "token": "<redacted>",
        "ut": "<redacted>",
        "client": "WEB",
    }
    assert (
        "secret-token" not in (tmp_path / ".reference_repository_capture.jsonl.partial").read_text()
    )
    assert "secret-ut" not in (tmp_path / ".reference_repository_capture.jsonl.partial").read_text()
