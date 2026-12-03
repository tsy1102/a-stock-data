"""Pinned efinance Eastmoney route samples for the daily reference lane."""

from __future__ import annotations

from datetime import datetime, timedelta
import hashlib
import json
import re
from typing import Any, Callable, Mapping

from scripts.reference_repository_capture import (
    _local_provider_cooldown,
    _persistent_rate_limit,
    _rate_limited,
)


def _efinance_request_cache_key(
    *,
    event_id: str,
    code: Any,
    url: str,
    method: str,
    params: Any,
    body: Any,
) -> str:
    """Bind resumed samples to the exact endpoint and request parameters."""
    identity = {
        "event_id": event_id,
        "code": code,
        "url": url,
        "method": method.upper(),
        "params": _redact_mapping(params),
        "body": _redact_mapping(body),
    }
    serialized = json.dumps(identity, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


EFINANCE_PINNED_COMMIT = "c8fd370a3109b2d14a121e3a32a86e9c8354b01b"
EFINANCE_ENDPOINTS: list[dict[str, Any]] = [
    {
        "function": "get_realtime_quotes_by_fs",
        "endpoint": "/api/qt/clist/get",
        "provider": "eastmoney",
        "project_route": "direct pinned-route sample",
        "daily_sample": "market_realtime_quotes",
        "scope_note": "Market-scope clist route; page through the pinned A-share fs filter until all target codes are found or the result set is exhausted.",
    },
    {
        "function": "get_quote_history_single",
        "endpoint": "/api/qt/stock/kline/get",
        "provider": "eastmoney",
        "project_route": "direct pinned-route sample",
        "daily_sample": "quote_history",
        "scope_note": "Directly sample a bounded 90-day daily-adjusted history window per stock.",
    },
    {
        "function": "get_history_bill",
        "endpoint": "/api/qt/stock/fflow/daykline/get",
        "provider": "eastmoney",
        "project_route": "direct pinned-route sample",
        "daily_sample": "history_bill",
        "scope_note": "Directly sample the latest 100 daily money-flow rows per stock.",
    },
    {
        "function": "get_today_bill",
        "endpoint": "/api/qt/stock/fflow/kline/get",
        "provider": "eastmoney",
        "project_route": "direct pinned-route sample",
        "daily_sample": "today_bill",
        "scope_note": "Directly sample the pinned latest-session minute money-flow route; retain capture phase and verify its actual date before collision use.",
    },
    {
        "function": "get_base_info",
        "endpoint": "/api/qt/stock/get",
        "provider": "eastmoney",
        "project_route": "direct pinned-route sample",
        "daily_sample": "base_info",
        "scope_note": "Directly sample the pinned stock/get field set per stock; preserve endpoint-scoped fNN identity.",
    },
    {
        "function": "get_deal_detail",
        "endpoint": "/api/qt/stock/details/get",
        "provider": "eastmoney",
        "project_route": "direct project-limited sample",
        "daily_sample": "deal_detail",
        "scope_note": "Sample the latest 100 detail rows per stock, not efinance's unbounded million-row request.",
    },
    {
        "function": "get_latest_quote",
        "endpoint": "/api/qt/ulist.np/get",
        "provider": "eastmoney",
        "project_route": "direct pinned-route sample",
        "daily_sample": "latest_quote_batch",
        "scope_note": "Directly sample one Ulist request containing the complete 20-stock pool; fNN remains Ulist-specific.",
    },
    {
        "function": "get_latest_ndays_quote",
        "endpoint": "/api/qt/stock/trends2/get",
        "provider": "eastmoney",
        "project_route": "direct project-limited sample",
        "daily_sample": "latest_ndays",
        "scope_note": "Use the pinned efinance 1-minute route with ndays=1; preserve raw trend tuples.",
    },
    {
        "function": "get_top10_stock_holder_info",
        "endpoint": "emh5.eastmoney.com/api/GuBenGuDong/GetFirstRequest2Data + GetShiDaLiuTongGuDong",
        "provider": "eastmoney",
        "project_route": "direct project-limited sample",
        "daily_sample": "top10_holder",
        "scope_note": "Fetch available report dates, then the latest report-period detail per stock.",
    },
    {
        "function": "get_all_report_dates",
        "endpoint": "datacenter.eastmoney.com/securities/api/data/get (RPT_LICO_FN_CPD_BBBQ)",
        "provider": "eastmoney",
        "project_route": "direct project-limited market sample",
        "daily_sample": "report_dates",
        "scope_note": "Market-level report-period catalogue; used as the pinned performance route's date dependency.",
    },
    {
        "function": "get_all_company_performance",
        "endpoint": "datacenter-web.eastmoney.com/api/data/get (RPT_LICO_FN_CPD)",
        "provider": "eastmoney",
        "project_route": "direct project-limited sample",
        "daily_sample": "company_performance",
        "scope_note": "Latest published report period, filtered to the complete 20-stock pool.",
    },
    {
        "function": "get_latest_holder_number",
        "endpoint": "datacenter-web.eastmoney.com/api/data/v1/get (RPT_HOLDERNUMLATEST)",
        "provider": "eastmoney",
        "project_route": "direct project-limited sample",
        "daily_sample": "latest_holder_number",
        "scope_note": "Latest holder-number records filtered to the complete 20-stock pool.",
    },
    {
        "function": "get_daily_billboard",
        "endpoint": "datacenter-web.eastmoney.com/api/data/v1/get (RPT_DAILYBILLBOARD_DETAILS)",
        "provider": "eastmoney",
        "project_route": "direct project-limited sample",
        "daily_sample": "daily_billboard",
        "scope_note": "Request the directory data date for all 20 stocks; empty rows are a valid observation.",
    },
    {
        "function": "get_members",
        "endpoint": "fundztapi.eastmoney.com/FundSpecialApiNew/FundSpecialZSB30ZSCFG",
        "provider": "eastmoney",
        "project_route": "direct market-index member samples",
        "daily_sample": "index_members",
        "scope_note": "Index-scoped, not stock-scoped; sample Shanghai, Shenzhen, and Beijing broad index member lists and report pool-code coverage.",
    },
    {
        "function": "get_latest_ipo_info",
        "endpoint": "datacenter-web.eastmoney.com/api/data/get (RPT_REGISTERED_INFO)",
        "provider": "eastmoney",
        "project_route": "direct project-limited market sample",
        "daily_sample": "latest_ipo_info",
        "scope_note": "Market-level registration list; not represented as per-pool stock data.",
    },
    {
        "function": "get_quote_snapshot",
        "endpoint": "hsmarketwg.eastmoney.com/api/SHSZQuoteSnapshot",
        "provider": "eastmoney",
        "project_route": "direct project-limited sample",
        "daily_sample": "quote_snapshot",
        "scope_note": "Named quote and five-level book route; not interchangeable with Ulist fNN fields.",
    },
    {
        "function": "get_belong_board",
        "endpoint": "/api/qt/slist/get",
        "provider": "eastmoney",
        "project_route": "direct pinned-route sample",
        "daily_sample": "belong_board",
        "scope_note": "Directly sample the pinned Slist route per stock; preserve its exact secid and spt values.",
    },
    {
        "function": "search_quote",
        "endpoint": "search-codetable.eastmoney.com/codetable/search/web",
        "provider": "eastmoney",
        "project_route": "direct project-limited sample",
        "daily_sample": "search_quote",
        "scope_note": "Exact code lookup for every pool stock; not used as a separate quote source.",
    },
]

_SECRET_PARAMETER_NAMES = {"token", "ut", "appkey", "api_key", "apikey"}


def _redact_mapping(values: Mapping[str, Any] | None) -> dict[str, Any]:
    return {
        key: "<redacted>" if str(key).lower() in _SECRET_PARAMETER_NAMES else value
        for key, value in (values or {}).items()
    }


def _redact_error(value: Any) -> str:
    text = str(value or "")
    return re.sub(
        r"(?i)([?&](?:token|ut|appkey|api_key|apikey)=)[^&\s]+",
        r"\1<redacted>",
        text,
    )[:500]


def _codes_in_payload(value: Any, codes: set[str]) -> set[str]:
    found: set[str] = set()
    if isinstance(value, Mapping):
        for key, item in value.items():
            normalized_key = re.sub(r"[^a-z0-9\u4e00-\u9fff]", "", str(key).lower())
            if normalized_key in {
                "code",
                "stockcode",
                "securitycode",
                "f12",
                "f57",
                "证券代码",
                "股票代码",
            }:
                code = re.sub(r"\D", "", str(item or ""))[-6:]
                if code in codes:
                    found.add(code)
            found.update(_codes_in_payload(item, codes))
    elif isinstance(value, list):
        for item in value:
            found.update(_codes_in_payload(item, codes))
    return found


def _walk_key(value: Any, keys: set[str]) -> list[Any]:
    found: list[Any] = []
    if isinstance(value, Mapping):
        for key, item in value.items():
            if re.sub(r"[^a-z0-9]", "", str(key).lower()) in keys:
                found.append(item)
            found.extend(_walk_key(item, keys))
    elif isinstance(value, list):
        for item in value:
            found.extend(_walk_key(item, keys))
    return found


def _parse_response(response: Any) -> Any:
    try:
        return response.json()
    except (ValueError, json.JSONDecodeError):
        text = str(getattr(response, "text", ""))
        start, end = text.find("{"), text.rfind("}")
        if start >= 0 and end > start:
            try:
                return json.loads(text[start : end + 1])
            except json.JSONDecodeError:
                pass
        return {"raw_text": text[:100000]}


def _market_prefix(code: str) -> str:
    from stock_common.sc_utils import em_secid_prefix

    return em_secid_prefix(code).rstrip(".")


def _request_event(
    capture: Any,
    event_id: str,
    *,
    code: str | None,
    url: str,
    params: Mapping[str, Any] | None = None,
    method: str = "GET",
    body: Mapping[str, Any] | None = None,
    payload_selector: Callable[[Any], Any] | None = None,
) -> dict[str, Any]:
    key = _efinance_request_cache_key(
        event_id=event_id,
        code=code,
        url=url,
        method=method,
        params=params,
        body=body,
    )
    previous = capture.efinance_request_cache.get(key)
    if previous and (
        previous.get("status") in {"ok", "ok_empty"} or previous.get("run_id") == capture.run_id
    ):
        return {str(key): value for key, value in previous.items()}
    source_code = "eastmoney"
    interface_stop_key = f"eastmoney:efinance:{event_id}"
    started = datetime.now().astimezone().isoformat(timespec="seconds")
    before = capture.gateway.request_counts[source_code]
    status = "failed"
    error = None
    status_code = None
    payload: Any = None
    if source_code in capture.stopped_sources:
        event = {
            "kind": "efinance_request",
            "event_id": event_id,
            "source_code": source_code,
            "code": code,
            "url": url,
            "params": _redact_mapping(params),
            "body": _redact_mapping(body),
            "method": method,
            "status": "blocked_source",
            "status_code": None,
            "error": str(capture.stopped_sources[source_code])[:500],
            "payload": None,
            "requests_added": 0,
            "request_started_at": started,
            "request_finished_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "data_date": capture.data_date,
            "market_phase": capture.market_phase,
            "run_id": capture.run_id,
        }
        capture._append(event)
        capture.efinance_request_cache[key] = event
        capture.efinance_events.append(event)
        return event
    if interface_stop_key in capture.stopped_interfaces:
        # Once a route has stopped, later stock codes are synthetic skips, not
        # request evidence. Return the status to the route aggregator without
        # appending one duplicate log row per remaining stock.
        return {
            "kind": "efinance_request",
            "event_id": event_id,
            "source_code": source_code,
            "code": code,
            "url": url,
            "params": _redact_mapping(params),
            "body": _redact_mapping(body),
            "method": method,
            "status": "blocked_interface",
            "status_code": None,
            "error": str(capture.stopped_interfaces[interface_stop_key])[:500],
            "payload": None,
            "requests_added": 0,
            "request_started_at": started,
            "request_finished_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "data_date": capture.data_date,
            "market_phase": capture.market_phase,
            "run_id": capture.run_id,
        }
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36",
            "Accept": "application/json, text/plain, */*",
            "Referer": "https://quote.eastmoney.com/",
        }
        data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
        if data is not None:
            headers["Content-Type"] = "application/json"
        if capture.requester is not None:
            test_params = {"__url__": url, "__method__": method, **dict(params or {})}
            if body is not None:
                test_params["__body__"] = dict(body)
            test_records = capture.requester(f"efinance:{event_id}", test_params, source_code)
            payload = {"data": test_records}
        else:
            response = capture.gateway.request(
                source_code,
                url,
                params=params,
                headers=headers,
                timeout=12,
                method=method,
                data=data,
            )
            payload = _parse_response(response)
        if payload_selector is not None:
            payload = payload_selector(payload)
        status = "ok" if payload not in (None, {}, [], {"raw_text": ""}) else "ok_empty"
        capture.efinance_fail_streak[event_id] = 0
    except Exception as exc:
        error = _redact_error(f"{type(exc).__name__}: {exc}")
        status_code = getattr(exc, "status_code", None)
        status = (
            "provider_cooldown"
            if _local_provider_cooldown(error, status_code)
            else "rate_limited" if _rate_limited(error, status_code) else "failed"
        )
        capture.efinance_fail_streak[event_id] += 1
        if status in {"rate_limited", "provider_cooldown"}:
            capture.stopped_interfaces[interface_stop_key] = error
        elif capture.efinance_fail_streak[event_id] >= 3:
            capture.stopped_interfaces[interface_stop_key] = (
                "three consecutive requests failed; this efinance route was stopped"
            )
    event = {
        "kind": "efinance_request",
        "event_id": event_id,
        "source_code": source_code,
        "code": code,
        "url": url,
        "params": _redact_mapping(params),
        "body": _redact_mapping(body),
        "method": method,
        "status": status,
        "status_code": status_code,
        "error": error,
        "payload": payload,
        "requests_added": capture.gateway.request_counts[source_code] - before,
        "request_started_at": started,
        "request_finished_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "data_date": capture.data_date,
        "market_phase": capture.market_phase,
        "run_id": capture.run_id,
    }
    capture._append(event)
    capture.efinance_request_cache[key] = event
    capture.efinance_events.append(event)
    return event


def _query_id(code: str) -> str:
    return f"{_market_prefix(code)}.{code}"


def _market_quote_rows(payload: Any) -> list[Mapping[str, Any]]:
    if not isinstance(payload, Mapping):
        return []
    data = payload.get("data")
    if isinstance(data, list):
        return [row for row in data if isinstance(row, Mapping)]
    if not isinstance(data, Mapping):
        return []
    rows = data.get("diff")
    if isinstance(rows, Mapping):
        rows = list(rows.values())
    return [row for row in rows or [] if isinstance(row, Mapping)]


def _market_quote_page_selector(
    payload: Any, codes: set[str], page: int, page_size: int
) -> dict[str, Any]:
    rows = _market_quote_rows(payload)
    selected = [row for row in rows if _codes_in_payload(row, codes)]
    data = payload.get("data") if isinstance(payload, Mapping) else None
    total = data.get("total") if isinstance(data, Mapping) else None
    return {
        "data": {
            "total": total,
            "diff": selected,
            "sample_page": page,
            "page_size": page_size,
        }
    }


def _sample_market_realtime_quotes(
    capture: Any, spec: Mapping[str, Any], codes: list[str]
) -> list[dict[str, Any]]:
    """Page the pinned market list only until the configured stock pool is covered."""
    if not codes:
        return []
    fields = "f12,f14,f3,f2,f15,f16,f17,f4,f8,f10,f9,f5,f6,f18,f20,f21,f13,f124,f297"
    page_size = 200
    max_pages = 200
    fs = "m:0+t:6,m:0+t:80,m:1+t:2,m:1+t:23,m:0+t:81+s:2048"
    events: list[dict[str, Any]] = []
    matched: set[str] = set()
    page_count = 1
    page = 1
    while page <= min(page_count, max_pages) and matched != set(codes):

        def select_page(payload: Any, page_number: int = page) -> dict[str, Any]:
            return _market_quote_page_selector(payload, set(codes), page_number, page_size)

        event = _request_event(
            capture,
            f"market_realtime_quotes_page_{page}",
            code=None,
            url="http://push2.eastmoney.com/api/qt/clist/get",
            params={
                "pn": page,
                "pz": page_size,
                "po": 1,
                "np": 1,
                "fltt": 2,
                "invt": 2,
                "fid": "f12",
                "fs": fs,
                "fields": fields,
            },
            payload_selector=select_page,
        )
        events.append(event)
        matched.update(_codes_in_payload(event.get("payload"), set(codes)))
        data = (
            event.get("payload", {}).get("data")
            if isinstance(event.get("payload"), Mapping)
            else None
        )
        total = data.get("total") if isinstance(data, Mapping) else None
        total_count = int(total) if isinstance(total, (int, str)) else 0
        page_count = max(1, min(max_pages, (total_count + page_size - 1) // page_size))
        if event.get("status") not in {"ok", "ok_empty"}:
            break
        page += 1
    return events


def _efinance_route_summaries(
    capture: Any, only_functions: set[str] | None = None
) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    codes = list(capture.pool_codes)
    previous = {
        str(item.get("function")): item
        for item in capture.previous_summary.get("efinance_routes", [])
        if isinstance(item, Mapping) and item.get("function")
    }
    for spec in EFINANCE_ENDPOINTS:
        function = str(spec.get("function") or "")
        daily_sample = str(spec.get("daily_sample") or "")
        # Targeted resumes are initiated from either registry function IDs or
        # the stable daily_sample names stored in capture summaries. Market
        # clist resumes may also name a specific page event; retry the parent
        # route so successful cached pages are reused and only failed pages run.
        selected = (
            only_functions is None or function in only_functions or daily_sample in only_functions
        )
        if (
            not selected
            and daily_sample == "market_realtime_quotes"
            and any(key.startswith(f"{daily_sample}_page_") for key in (only_functions or set()))
        ):
            selected = True
        if not selected:
            previous_item = previous.get(function)
            if previous_item is not None:
                result.append(dict(previous_item))
            else:
                result.append(
                    {
                        **dict(spec),
                        "status": "not_run_in_targeted_resume",
                        "sample_count": 0,
                        "successful_sample_count": 0,
                        "target_stock_count": len(codes),
                        "matched_stock_count": 0,
                        "matched_codes": [],
                        "unmatched_codes": list(codes),
                        "sample_event_ids": [],
                    }
                )
            continue
        if daily_sample == "market_realtime_quotes":
            events = _sample_market_realtime_quotes(capture, spec, codes)
            result.append(_summarize_direct(spec, events, codes))
            continue
        if daily_sample == "quote_history":
            end = datetime.strptime(capture.data_date, "%Y-%m-%d")
            begin = (end - timedelta(days=90)).strftime("%Y%m%d")
            samples = [
                _request_event(
                    capture,
                    daily_sample,
                    code=code,
                    url="https://push2his.eastmoney.com/api/qt/stock/kline/get",
                    params={
                        "fields1": "f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12,f13",
                        "fields2": "f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61",
                        "beg": begin,
                        "end": end.strftime("%Y%m%d"),
                        "rtntype": "6",
                        "secid": _query_id(code),
                        "klt": "101",
                        "fqt": "1",
                    },
                )
                for code in codes
            ]
            result.append(_summarize_direct(spec, samples, codes))
            continue
        if daily_sample == "history_bill":
            samples = [
                _request_event(
                    capture,
                    daily_sample,
                    code=code,
                    url="http://push2his.eastmoney.com/api/qt/stock/fflow/daykline/get",
                    params={
                        "lmt": "100",
                        "klt": "101",
                        "secid": _query_id(code),
                        "fields1": "f1,f2,f3,f7",
                        "fields2": "f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61,f62,f63",
                    },
                )
                for code in codes
            ]
            result.append(_summarize_direct(spec, samples, codes))
            continue
        if daily_sample == "today_bill":
            samples = [
                _request_event(
                    capture,
                    daily_sample,
                    code=code,
                    url="http://push2.eastmoney.com/api/qt/stock/fflow/kline/get",
                    params={
                        "lmt": "0",
                        "klt": "1",
                        "secid": _query_id(code),
                        "fields1": "f1,f2,f3,f7",
                        "fields2": "f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61,f62,f63",
                    },
                )
                for code in codes
            ]
            result.append(_summarize_direct(spec, samples, codes))
            continue
        if daily_sample == "base_info":
            samples = [
                _request_event(
                    capture,
                    daily_sample,
                    code=code,
                    url="http://push2.eastmoney.com/api/qt/stock/get",
                    params={
                        "ut": "fa5fd1943c7b386f172d6893dbfba10b",
                        "invt": "2",
                        "fltt": "2",
                        "fields": "f57,f58,f162,f167,f127,f116,f117,f198,f173,f187,f105,f186",
                        "secid": _query_id(code),
                    },
                )
                for code in codes
            ]
            result.append(_summarize_direct(spec, samples, codes))
            continue
        if daily_sample == "latest_quote_batch":
            samples = [
                _request_event(
                    capture,
                    daily_sample,
                    code=None,
                    url="https://push2.eastmoney.com/api/qt/ulist.np/get",
                    params={
                        "OSVersion": "14.3",
                        "appVersion": "6.3.8",
                        "fields": "f12,f14,f3,f2,f15,f16,f17,f4,f8,f10,f9,f5,f6,f18,f20,f21,f13,f124,f297",
                        "fltt": "2",
                        "plat": "Iphone",
                        "product": "EFund",
                        "secids": ",".join(_query_id(code) for code in codes),
                        "serverVersion": "6.3.6",
                        "version": "6.3.8",
                    },
                )
            ]
            result.append(_summarize_direct(spec, samples, codes))
            continue
        if daily_sample == "index_members":
            samples = [
                _request_event(
                    capture,
                    f"{daily_sample}_{index_code}",
                    code=None,
                    url="https://fundztapi.eastmoney.com/FundSpecialApiNew/FundSpecialZSB30ZSCFG",
                    params={
                        "IndexCode": index_code,
                        "pageIndex": "1",
                        "pageSize": "10000",
                        "deviceid": "1234567890",
                        "version": "6.9.9",
                        "product": "EFund",
                        "plat": "Iphone",
                        "ServerVersion": "6.9.9",
                    },
                )
                for index_code in ("000001", "399001", "899050")
            ]
            result.append(_summarize_direct(spec, samples, codes))
            continue
        if daily_sample == "belong_board":
            samples = [
                _request_event(
                    capture,
                    daily_sample,
                    code=code,
                    url="https://push2.eastmoney.com/api/qt/slist/get",
                    params={
                        "forcect": "1",
                        "spt": "3",
                        "fields": "f1,f12,f152,f3,f14,f128,f136",
                        "pi": "0",
                        "pz": "1000",
                        "po": "1",
                        "fid": "f3",
                        "fid0": "f4003",
                        "invt": "2",
                        "secid": _query_id(code),
                    },
                )
                for code in codes
            ]
            result.append(_summarize_direct(spec, samples, codes))
            continue
        if daily_sample == "quote_snapshot":
            samples = [
                _request_event(
                    capture,
                    daily_sample,
                    code=code,
                    url="https://hsmarketwg.eastmoney.com/api/SHSZQuoteSnapshot",
                    params={
                        "id": code,
                        "callback": "jQuery183026310160411569883_1646052793441",
                    },
                )
                for code in codes
            ]
            result.append(_summarize_direct(spec, samples, codes))
            continue
        if daily_sample == "deal_detail":
            samples = [
                _request_event(
                    capture,
                    daily_sample,
                    code=code,
                    url="https://push2.eastmoney.com/api/qt/stock/details/get",
                    params={
                        "secid": _query_id(code),
                        "fields1": "f1,f2,f3,f4,f5",
                        "fields2": "f51,f52,f53,f54,f55",
                        "pos": "-100",
                    },
                )
                for code in codes
            ]
            result.append(_summarize_direct(spec, samples, codes))
            continue
        if daily_sample == "latest_ndays":
            samples = [
                _request_event(
                    capture,
                    daily_sample,
                    code=code,
                    url="https://push2his.eastmoney.com/api/qt/stock/trends2/get",
                    params={
                        "secid": _query_id(code),
                        "ndays": "1",
                        "iscr": "0",
                        "iscca": "0",
                        "fields1": "f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12,f13",
                        "fields2": "f51,f52,f53,f54,f55,f56,f57",
                    },
                )
                for code in codes
            ]
            result.append(_summarize_direct(spec, samples, codes))
            continue
        if daily_sample == "search_quote":
            samples = [
                _request_event(
                    capture,
                    daily_sample,
                    code=code,
                    url="https://search-codetable.eastmoney.com/codetable/search/web",
                    params={
                        "client": "web",
                        "clientType": "webSuggest",
                        "clientVersion": "lastest",
                        "keyword": code,
                        "pageIndex": 1,
                        "pageSize": 5,
                    },
                )
                for code in codes
            ]
            result.append(_summarize_direct(spec, samples, codes))
            continue
        if daily_sample == "top10_holder":
            samples = []
            for code in codes:
                fc = f"{code}{'01' if _market_prefix(code) == '1' else '02'}"
                dates_event = _request_event(
                    capture,
                    "top10_holder_dates",
                    code=code,
                    url="https://emh5.eastmoney.com/api/GuBenGuDong/GetFirstRequest2Data",
                    method="POST",
                    body={"fc": fc},
                )
                dates = _walk_key(
                    dates_event.get("payload"),
                    {"baogaoqi"},
                )
                date_values = sorted(
                    {
                        str(value).strip()
                        for value in dates
                        if re.search(r"\d{4}[-/]?\d{2}[-/]?\d{2}", str(value))
                    },
                    reverse=True,
                )
                if dates_event.get("status") not in {"ok", "ok_empty"}:
                    samples.append(dates_event)
                    continue
                if not date_values:
                    samples.append(
                        {
                            **dates_event,
                            "status": "ok_empty",
                            "error": "no_report_period_available",
                        }
                    )
                    continue
                detail = _request_event(
                    capture,
                    "top10_holder_detail",
                    code=code,
                    url="https://emh5.eastmoney.com/api/GuBenGuDong/GetShiDaLiuTongGuDong",
                    method="POST",
                    body={"fc": fc, "BaoGaoQi": date_values[0]},
                )
                detail["report_period"] = date_values[0]
                samples.append(detail)
            result.append(_summarize_direct(spec, samples, codes))
            continue
        if daily_sample == "report_dates":
            samples = [
                _request_event(
                    capture,
                    daily_sample,
                    code=None,
                    url="https://datacenter.eastmoney.com/securities/api/data/get",
                    params={
                        "type": "RPT_LICO_FN_CPD_BBBQ",
                        "sty": "REPORT_DATE,DATATYPE",
                        "p": 1,
                        "ps": 2000,
                    },
                )
            ]
            result.append(_summarize_direct(spec, samples, []))
            continue
        if daily_sample == "company_performance":
            date_events = [
                event
                for event in capture.efinance_request_cache.values()
                if event.get("event_id") == "report_dates"
                and event.get("status") in {"ok", "ok_empty"}
            ]
            report_dates: list[str] = []
            for event in date_events:
                report_dates.extend(
                    str(value)[:10]
                    for value in _walk_key(event.get("payload"), {"reportdate"})
                    if value
                )
            report_date = max(report_dates, default=None)
            if report_date is None:
                result.append(
                    {
                        **spec,
                        "status": "blocked_missing_report_date",
                        "data_date": capture.data_date,
                        "stock_count": 0,
                        "independent_source_evidence": False,
                    }
                )
                continue
            security_filter = ",".join(f'"{code}"' for code in codes)
            sample = _request_event(
                capture,
                daily_sample,
                code=None,
                url="https://datacenter-web.eastmoney.com/api/data/get",
                params={
                    "st": "NOTICE_DATE,SECURITY_CODE",
                    "sr": "-1,-1",
                    "ps": 100,
                    "p": 1,
                    "type": "RPT_LICO_FN_CPD",
                    "sty": "ALL",
                    "token": "894050c76af8597a853f5b408b759f5d",
                    "filter": f'(SECURITY_TYPE_CODE in ("058001001","058001008"))(REPORTDATE=\'{report_date}\')(SECURITY_CODE in ({security_filter}))',
                },
            )
            sample["report_period"] = report_date
            result.append(_summarize_direct(spec, [sample], codes))
            continue
        if daily_sample == "latest_holder_number":
            security_filter = ",".join(f'"{code}"' for code in codes)
            sample = _request_event(
                capture,
                daily_sample,
                code=None,
                url="https://datacenter-web.eastmoney.com/api/data/v1/get",
                params={
                    "sortColumns": "HOLD_NOTICE_DATE,SECURITY_CODE",
                    "sortTypes": "-1,-1",
                    "pageSize": 100,
                    "pageNumber": 1,
                    "columns": "SECURITY_CODE,SECURITY_NAME_ABBR,END_DATE,INTERVAL_CHRATE,AVG_MARKET_CAP,AVG_HOLD_NUM,TOTAL_MARKET_CAP,TOTAL_A_SHARES,HOLD_NOTICE_DATE,HOLDER_NUM,PRE_HOLDER_NUM,HOLDER_NUM_CHANGE,HOLDER_NUM_RATIO,PRE_END_DATE",
                    "quoteColumns": "f2,f3",
                    "source": "WEB",
                    "client": "WEB",
                    "reportName": "RPT_HOLDERNUMLATEST",
                    "filter": f'(SECURITY_CODE in ({security_filter}))',
                },
            )
            result.append(_summarize_direct(spec, [sample], codes))
            continue
        if daily_sample == "daily_billboard":
            security_filter = ",".join(f'"{code}"' for code in codes)
            day = capture.data_date
            sample = _request_event(
                capture,
                daily_sample,
                code=None,
                url="https://datacenter-web.eastmoney.com/api/data/v1/get",
                params={
                    "sortColumns": "TRADE_DATE,SECURITY_CODE",
                    "sortTypes": "-1,1",
                    "pageSize": 100,
                    "pageNumber": 1,
                    "reportName": "RPT_DAILYBILLBOARD_DETAILS",
                    "columns": "ALL",
                    "source": "WEB",
                    "client": "WEB",
                    "filter": f"(TRADE_DATE<='{day}')(TRADE_DATE>='{day}')(SECURITY_CODE in ({security_filter}))",
                },
            )
            result.append(_summarize_direct(spec, [sample], codes))
            continue
        if daily_sample == "latest_ipo_info":
            sample = _request_event(
                capture,
                daily_sample,
                code=None,
                url="https://datacenter-web.eastmoney.com/api/data/get",
                params={
                    "st": "UPDATE_DATE,SECURITY_CODE",
                    "sr": "-1,-1",
                    "ps": 100,
                    "p": 1,
                    "type": "RPT_REGISTERED_INFO",
                    "sty": "ORG_CODE,ISSUER_NAME,CHECK_STATUS,CHECK_STATUS_CODE,REG_ADDRESS,CSRC_INDUSTRY,RECOMMEND_ORG,LAW_FIRM,ACCOUNT_FIRM,UPDATE_DATE,ACCEPT_DATE,TOLIST_MARKET,SECURITY_CODE",
                    "token": "894050c76af8597a853f5b408b759f5d",
                    "client": "WEB",
                },
            )
            result.append(_summarize_direct(spec, [sample], []))
            continue
        result.append({**spec, "status": "not_sampled", "reason": "unimplemented_route"})
    return result


def _summarize_direct(
    spec: Mapping[str, Any], events: list[dict[str, Any]], codes: list[str]
) -> dict[str, Any]:
    success = [event for event in events if event.get("status") in {"ok", "ok_empty"}]
    provider_cooldown_skip_count = sum(
        _local_provider_cooldown(str(event.get("error") or ""), event.get("status_code"))
        for event in events
    )
    upstream_rate_limit_count = sum(
        _rate_limited(str(event.get("error") or ""), event.get("status_code"))
        and _persistent_rate_limit(str(event.get("error") or ""), event.get("status_code"))
        for event in events
    )
    transport_or_other_failure_count = sum(event.get("status") == "failed" for event in events)
    code_scoped_events = [event for event in events if event.get("code")]
    successful_sampled_codes = {
        str(event.get("code")) for event in success if event.get("code") in set(codes)
    }
    matched_codes: set[str] = set()
    for event in success:
        matched_codes.update(_codes_in_payload(event.get("payload"), set(codes)))
    missing_request_codes = (
        sorted(set(codes) - successful_sampled_codes)
        if code_scoped_events
        else (list(codes) if events and not success else [])
    )
    unmatched_codes = sorted(set(codes) - matched_codes)
    if not events:
        status = "not_sampled"
    elif len(success) == len(events):
        status = "sampled"
    elif success:
        status = "partial"
    elif upstream_rate_limit_count:
        status = "rate_limited"
    elif transport_or_other_failure_count:
        status = "failed"
    elif provider_cooldown_skip_count:
        status = "provider_cooldown"
    else:
        status = "failed"
    return {
        **dict(spec),
        "status": status,
        "sample_count": len(events),
        "successful_sample_count": len(success),
        "target_stock_count": len(codes),
        "successful_stock_request_count": len(successful_sampled_codes),
        "matched_stock_count": len(matched_codes),
        "matched_codes": sorted(matched_codes),
        "unmatched_codes": unmatched_codes,
        "missing_request_codes": missing_request_codes,
        "sample_event_ids": [event.get("event_id") for event in events],
        "upstream_rate_limit_count": upstream_rate_limit_count,
        "provider_cooldown_skip_count": provider_cooldown_skip_count,
        "data_date_qualification": "exploratory; verify source business date before collision use",
        "independent_source_evidence": False,
    }


def capture_efinance_interfaces(
    capture: Any, only_functions: set[str] | None = None
) -> list[dict[str, Any]]:
    """Capture unique efinance stock routes and link exact project raw reuse."""
    return _efinance_route_summaries(capture, only_functions=only_functions)


__all__ = ["EFINANCE_ENDPOINTS", "EFINANCE_PINNED_COMMIT", "capture_efinance_interfaces"]
