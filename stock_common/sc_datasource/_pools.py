"""_pools.py — V17.2 拆包子模块（共享命名空间片段，由 __init__ 载入）

本文件现为独立可导入子模块（不再经 exec 注入）。
由 stock_common/sc_datasource/__init__.py 通过  显式 re-export 到包命名空间；
跨片段符号由各子模块函数体内的局部懒导入（from ._DEFINER import NAME）提供，
共享可变状态集中于 _shared.py（单实例）。
"""

from __future__ import annotations
from typing import Any, Dict, List, Optional, Union
from datetime import date as Date, datetime, timedelta
import json
import math
import re
from stock_common.sc_network import (
    _HTTP_SESSION,
    UA,
    _debug_log,
    _em_wait_process_interval,
    _quick_request,
    requires_push2,
    _source_rate_limit_wait,
)
from stock_common.sc_utils import _safe_float, is_limit_down
from core.stock_cache import TTL, cached
from ._shared import _KPL_BASE, _KPL_HEADERS, _KPL_HIS, _KPL_HQ, _KPL_LAST_CALL, _KPL_LHB
from stock_common.sc_kpl import _f, get_kpl_broken_ratio, get_kpl_market_sentiment
from stock_common.stock_calendar import get_last_trading_day, latest_market_data_date


def _parse_limit_pool(data: list, *, include_route_evidence: bool = False) -> List[Dict[str, Any]]:
    """解析东财 push2ex 涨停池/炸板池/跌停池数据"""
    result = []
    for item in data:
        zttj = item.get("zttj", {})
        result.append(
            {
                "code": item.get("c", ""),
                "name": item.get("n", ""),
                "price": _safe_float(item.get("p")),
                "change_pct": _safe_float(item.get("zdp")),
                "amount": _safe_float(item.get("amount")),
                "circulating_value": _safe_float(item.get("ltsz")),
                "total_value": _safe_float(item.get("tshare")),
                "turnover_rate": _safe_float(item.get("hs")),
                "limit_count": _safe_float(item.get("lbc")),
                "first_limit_time": str(item.get("fbt", "")),
                "last_limit_time": str(item.get("lbt", "")),
                "limit_fund": _safe_float(item.get("fund")),
                "broken_count": _safe_float(item.get("zbc")),
                "sector": item.get("hybk", ""),
                "zt_days": _safe_float(zttj.get("days")) if isinstance(zttj, dict) else 0,
                "zt_continuous": _safe_float(zttj.get("ct")) if isinstance(zttj, dict) else 0,
            }
        )
        if include_route_evidence:
            # Preserve presence before _safe_float converts missing values to zero.
            required = (
                "c",
                "n",
                "p",
                "zdp",
                "amount",
                "ltsz",
                "hs",
                "fbt",
                "lbt",
                "lbc",
                "zbc",
                "fund",
                "hybk",
            )
            missing = [key for key in required if item.get(key) is None]
            for key in ("p", "zdp", "amount", "ltsz", "hs", "lbc", "zbc", "fund"):
                try:
                    valid = math.isfinite(float(item.get(key)))
                except (TypeError, ValueError, OverflowError):
                    valid = False
                if not valid and key not in missing:
                    missing.append(key)
            for key in ("fbt", "lbt"):
                value = str(item.get(key) or "")
                padded = value.zfill(6)
                valid = bool(re.fullmatch(r"\d{1,6}", value)) and (
                    int(padded[:2]) < 24 and int(padded[2:4]) < 60 and int(padded[4:]) < 60
                )
                if not valid and key not in missing:
                    missing.append(key)
            # Capture evidence must distinguish missing values from genuine zeroes.
            # The public report adapter retains its historical numeric defaults.
            numeric_fields = {
                "p": "price",
                "zdp": "change_pct",
                "amount": "amount",
                "ltsz": "circulating_value",
                "tshare": "total_value",
                "hs": "turnover_rate",
                "lbc": "limit_count",
                "zbc": "broken_count",
                "fund": "limit_fund",
            }
            for upstream, output in numeric_fields.items():
                try:
                    valid = not isinstance(item.get(upstream), bool) and math.isfinite(
                        float(item[upstream])
                    )
                except (KeyError, TypeError, ValueError, OverflowError):
                    valid = False
                if not valid:
                    result[-1][output] = None
                    if upstream not in missing:
                        missing.append(upstream)
            for upstream, output in (("fbt", "first_limit_time"), ("lbt", "last_limit_time")):
                if upstream in missing:
                    result[-1][output] = None
            result[-1]["__source_meta__"] = {
                "limit_price_raw": item.get("ztp") or item.get("dtp"),
                "limit_price_scale": 1000,
                "market_code_raw": item.get("m"),
                "zt_days_raw": zttj.get("days") if isinstance(zttj, dict) else None,
                "zt_count_raw": zttj.get("ct") if isinstance(zttj, dict) else None,
                "missing_route_fields": missing,
            }
    return result


def _parse_nonnegative_count(value: Any) -> Optional[int]:
    """Parse an explicit count while preserving zero and rejecting missing/invalid values."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value if value >= 0 else None
    if isinstance(value, float):
        return int(value) if value >= 0 and value.is_integer() else None
    if isinstance(value, str):
        normalized = value.strip()
        if normalized.isdecimal():
            return int(normalized)
    return None


def _pool_request_error(error_out: Dict[str, Any]) -> str:
    """Render safe request diagnostics without including response bodies or cookies."""
    labels = {
        "kind": "kind",
        "domain": "domain",
        "status_code": "http_status",
        "error_type": "error_type",
        "message": "message",
    }
    details = [
        f"{label}={error_out[key]}"
        for key, label in labels.items()
        if error_out.get(key) not in (None, "")
    ]
    return "; ".join(details)[:180]


def _resolve_pool_target_date(value: Any = None) -> Date:
    """Resolve the requested market-data date without substituting the run date."""
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, Date):
        return value
    if value is None or not str(value).strip():
        return latest_market_data_date(datetime.now())
    raw = str(value).strip().replace("/", "-")
    if len(raw) == 8 and raw.isdigit():
        raw = f"{raw[:4]}-{raw[4:6]}-{raw[6:]}"
    return datetime.strptime(raw, "%Y-%m-%d").date()


def _normalize_response_date(value: Any) -> Optional[str]:
    """Normalize a source's date label for exact comparison; this is not an as-of claim."""
    raw = str(value or "").strip().replace("/", "-")
    if len(raw) == 8 and raw.isdigit():
        raw = f"{raw[:4]}-{raw[4:6]}-{raw[6:]}"
    try:
        return datetime.strptime(raw[:10], "%Y-%m-%d").date().isoformat()
    except (TypeError, ValueError):
        return None


_LIMIT_UP_POOL_PAGE_SIZE = 10000
_LIMIT_UP_POOL_MAX_PAGES = 100


def _fetch_limit_up_pool_snapshot(date_str: str) -> Dict[str, Any]:
    """Fetch every page and retain the endpoint's declared ``data.tc`` total."""
    url = "https://push2ex.eastmoney.com/getTopicZTPool"
    base_params = {
        "ut": "7eea3edcaed734bea9cbfc24409ed989",
        "dpt": "wz.ztzt",
        "pagesize": _LIMIT_UP_POOL_PAGE_SIZE,
        "sort": "fbt:asc",
        "date": date_str,
    }
    raw_items: List[Dict[str, Any]] = []
    declared_total: Optional[int] = None
    seen_codes: set[str] = set()

    for page_index in range(_LIMIT_UP_POOL_MAX_PAGES):
        params = {**base_params, "Pageindex": page_index}
        try:
            response = _quick_request(url, params=params, headers={"User-Agent": UA}, timeout=10)
            if response is None:
                raise RuntimeError(f"no response on page {page_index}")
            payload = response.json()
            if not isinstance(payload, dict):
                raise RuntimeError(f"invalid response object on page {page_index}")
            result_code = payload.get("rc")
            if result_code is not None and str(result_code) != "0":
                raise RuntimeError(f"Eastmoney rc={result_code} on page {page_index}")
            data = payload.get("data")
            if not isinstance(data, dict) or not isinstance(data.get("pool"), list):
                raise RuntimeError(f"missing data.pool on page {page_index}")
            page_total = _parse_nonnegative_count(data.get("tc"))
            if page_total is None:
                raise RuntimeError(f"missing or invalid data.tc on page {page_index}")
            if declared_total is None:
                declared_total = page_total
            elif page_total != declared_total:
                raise RuntimeError(
                    f"data.tc changed during pagination ({declared_total} to {page_total})"
                )

            page_items = data["pool"]
            if any(not isinstance(item, dict) for item in page_items):
                raise RuntimeError(f"invalid pool row on page {page_index}")
            if len(raw_items) + len(page_items) > declared_total:
                raise RuntimeError(
                    f"received more rows than data.tc ({len(raw_items) + len(page_items)} > {declared_total})"
                )
            for item in page_items:
                code = str(item.get("c", "")).strip()
                if not code:
                    raise RuntimeError(f"missing stock code on page {page_index}")
                if code in seen_codes:
                    raise RuntimeError(f"duplicate stock {code} across pool pages")
                seen_codes.add(code)
                raw_items.append(item)

            if len(raw_items) == declared_total:
                return {
                    "rows": _parse_limit_pool(raw_items, include_route_evidence=True),
                    "declared_total": declared_total,
                    "returned_total": len(raw_items),
                    "pages_fetched": page_index + 1,
                    "page_size": _LIMIT_UP_POOL_PAGE_SIZE,
                    "complete": True,
                }
            if not page_items:
                raise RuntimeError(
                    f"pool pagination ended at {len(raw_items)} of {declared_total} rows"
                )
        except Exception as exc:
            _debug_log(f"datasource get_limit_up_pool page {page_index}: {exc}")
            return {
                "rows": [],
                "declared_total": declared_total,
                "returned_total": len(raw_items),
                "pages_fetched": page_index + 1,
                "page_size": _LIMIT_UP_POOL_PAGE_SIZE,
                "complete": False,
                "error": str(exc)[:240],
            }

    error = f"pool pagination exceeded {_LIMIT_UP_POOL_MAX_PAGES} pages"
    _debug_log(f"datasource get_limit_up_pool: {error}")
    return {
        "rows": [],
        "declared_total": declared_total,
        "returned_total": len(raw_items),
        "pages_fetched": _LIMIT_UP_POOL_MAX_PAGES,
        "page_size": _LIMIT_UP_POOL_PAGE_SIZE,
        "complete": False,
        "error": error,
    }


@cached(
    category="limit_up_pool_v5",
    ttl_seconds=TTL["limit_pool"],
    trading_day=True,
    valid_if=lambda snapshot: isinstance(snapshot, dict) and snapshot.get("complete") is True,
)
@requires_push2  # Push2EX 通过其独立规范化主机组执行节奏与冷却。
def _get_limit_up_pool_snapshot_for_date(date_str: str) -> Dict[str, Any]:
    """获取并缓存经 data.tc 校验完整的东财涨停池快照。"""
    return _fetch_limit_up_pool_snapshot(date_str)


def get_limit_up_pool(
    date_str: str = "", *, evidence_out: Optional[Dict[str, Any]] = None
) -> List[Dict[str, Any]]:
    """Get the Eastmoney limit-up list for an explicit or latest market-data date."""
    target = _resolve_pool_target_date(date_str).strftime("%Y%m%d")
    snapshot = _get_limit_up_pool_snapshot_for_date(target)
    if evidence_out is not None:
        evidence_out.update(
            {
                "page_size": snapshot.get("page_size"),
                "declared_total": snapshot.get("declared_total"),
                "returned_total": snapshot.get("returned_total"),
                "pages_fetched": snapshot.get("pages_fetched"),
                "complete": snapshot.get("complete") is True,
            }
        )
        if snapshot.get("error"):
            evidence_out["error"] = snapshot["error"]
    if snapshot.get("complete") is not True:
        _debug_log(
            "datasource get_limit_up_pool rejected incomplete snapshot: "
            f"{snapshot.get('error') or 'data.tc count mismatch'}"
        )
        return []
    rows = snapshot.get("rows")
    if not isinstance(rows, list):
        return []
    return rows if evidence_out is not None else _pool_report_rows(rows)


def _pool_report_rows(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Remove capture metadata and retain the public adapter's missing-value defaults."""
    numeric = {
        "price",
        "change_pct",
        "amount",
        "circulating_value",
        "total_value",
        "turnover_rate",
        "limit_count",
        "broken_count",
        "limit_fund",
    }
    result = []
    for row in rows:
        clean = {key: value for key, value in row.items() if key != "__source_meta__"}
        for key in numeric:
            if key in clean and clean[key] is None:
                clean[key] = 0.0
        for key in ("first_limit_time", "last_limit_time"):
            if key in clean and clean[key] is None:
                clean[key] = ""
        result.append(clean)
    return result


def _fetch_simple_limit_pool_snapshot(url: str, date_str: str) -> Dict[str, Any]:
    """Fetch and validate every Eastmoney pool page before accepting the snapshot."""
    base_params = {
        "ut": "7eea3edcaed734bea9cbfc24409ed989",
        "dpt": "wz.ztzt",
        "pagesize": 100,
        "sort": "fbt:asc",
        "date": date_str,
    }
    result_code: Any = None
    declared_total: Optional[int] = None
    raw_rows: List[Dict[str, Any]] = []
    seen_codes: set[str] = set()
    last_http_status: Optional[int] = None

    for page_index in range(_LIMIT_UP_POOL_MAX_PAGES):
        params = {**base_params, "Pageindex": page_index}
        request_error: Dict[str, Any] = {}
        response = None
        try:
            response = _quick_request(
                url,
                params=params,
                headers={"User-Agent": UA},
                timeout=10,
                error_out=request_error,
            )
            last_http_status = (
                getattr(response, "status_code", None) if response is not None else None
            )
            if response is None:
                request_detail = _pool_request_error(request_error)
                detail = f": {request_detail}" if request_detail else ""
                rejected_status = request_error.get("status_code")
                if rejected_status is not None:
                    raise RuntimeError(f"HTTP {rejected_status} response rejected{detail}")
                raise RuntimeError(f"no HTTP response{detail}")
            if isinstance(last_http_status, int) and not 200 <= last_http_status < 300:
                raise RuntimeError(f"HTTP {last_http_status}")

            payload = response.json()
            if not isinstance(payload, dict):
                raise RuntimeError("response root is not an object")
            result_code = payload.get("rc")
            if str(result_code) == "205" and page_index == 0:
                return {
                    "rows": [],
                    "declared_total": 0,
                    "returned_total": 0,
                    "pages_fetched": 1,
                    "page_size": base_params["pagesize"],
                    "http_status": last_http_status,
                    "result_code": result_code,
                    "complete": True,
                    "empty_reason": "endpoint_rc_205_no_records_for_requested_date",
                }
            if result_code is not None and str(result_code) != "0":
                raise RuntimeError(f"Eastmoney rc={result_code}")

            data = payload.get("data")
            if not isinstance(data, dict) or not isinstance(data.get("pool"), list):
                raise RuntimeError("response is missing data.pool list")
            page_rows = data["pool"]
            page_total = _parse_nonnegative_count(data.get("tc"))
            if page_total is None:
                raise RuntimeError("response is missing a valid data.tc total")
            if declared_total is None:
                declared_total = page_total
            elif page_total != declared_total:
                raise RuntimeError(
                    f"data.tc changed during pagination ({declared_total} to {page_total})"
                )
            if any(not isinstance(row, dict) for row in page_rows):
                raise RuntimeError("data.pool contains a non-object row")
            if len(raw_rows) + len(page_rows) > declared_total:
                raise RuntimeError(
                    f"received more rows than data.tc ({len(raw_rows) + len(page_rows)} > {declared_total})"
                )
            for row in page_rows:
                code = str(row.get("c", "")).strip()
                if not code:
                    raise RuntimeError("data.pool contains a row without a stock code")
                if code in seen_codes:
                    raise RuntimeError(f"duplicate stock {code} across pool pages")
                seen_codes.add(code)
                raw_rows.append(row)

            if len(raw_rows) == declared_total:
                snapshot = {
                    "rows": _parse_limit_pool(raw_rows, include_route_evidence=True),
                    "declared_total": declared_total,
                    "returned_total": len(raw_rows),
                    "pages_fetched": page_index + 1,
                    "page_size": base_params["pagesize"],
                    "http_status": last_http_status,
                    "result_code": result_code,
                    "complete": True,
                }
                if declared_total == 0:
                    snapshot["empty_reason"] = "endpoint_data_tc_zero"
                return snapshot
            if not page_rows:
                raise RuntimeError(
                    f"pool pagination ended at {len(raw_rows)} of {declared_total} rows"
                )
        except Exception as exc:
            request_detail = _pool_request_error(request_error)
            error = str(exc)
            if request_detail and request_detail not in error:
                error = f"{error}; {request_detail}"
            error = error[:240]
            _debug_log(
                f"datasource Push2EX pool {url.rsplit('/', 1)[-1]} page {page_index}: {error}"
            )
            return {
                "rows": [],
                "declared_total": declared_total,
                "returned_total": len(raw_rows),
                "pages_fetched": page_index + 1,
                "page_size": base_params["pagesize"],
                "http_status": last_http_status or request_error.get("status_code"),
                "result_code": result_code,
                "complete": False,
                "error": error,
            }

    error = f"pool pagination exceeded {_LIMIT_UP_POOL_MAX_PAGES} pages"
    _debug_log(f"datasource Push2EX pool {url.rsplit('/', 1)[-1]}: {error}")
    return {
        "rows": [],
        "declared_total": declared_total,
        "returned_total": len(raw_rows),
        "pages_fetched": _LIMIT_UP_POOL_MAX_PAGES,
        "page_size": base_params["pagesize"],
        "http_status": last_http_status,
        "result_code": result_code,
        "complete": False,
        "error": error,
    }


def _copy_pool_snapshot_evidence(
    snapshot: Dict[str, Any], evidence_out: Optional[Dict[str, Any]]
) -> None:
    if evidence_out is None:
        return
    for key in (
        "page_size",
        "declared_total",
        "returned_total",
        "pages_fetched",
        "http_status",
        "result_code",
        "empty_reason",
        "complete",
        "error",
    ):
        if key in snapshot:
            evidence_out[key] = snapshot[key]


def _limit_pool_snapshot_rows(
    snapshot: Dict[str, Any], evidence_out: Optional[Dict[str, Any]], label: str
) -> List[Dict[str, Any]]:
    _copy_pool_snapshot_evidence(snapshot, evidence_out)
    if snapshot.get("complete") is not True:
        _debug_log(
            f"datasource {label} rejected incomplete snapshot: "
            f"{snapshot.get('error') or 'response completeness was not confirmed'}"
        )
        return []
    rows = snapshot.get("rows")
    if not isinstance(rows, list):
        return []
    if evidence_out is not None:
        return rows
    return _pool_report_rows(rows)


def _fetch_limit_broken_pool_snapshot(date_str: str) -> Dict[str, Any]:
    return _fetch_simple_limit_pool_snapshot(
        "https://push2ex.eastmoney.com/getTopicZBPool", date_str
    )


def _fetch_limit_down_pool_snapshot(date_str: str) -> Dict[str, Any]:
    return _fetch_simple_limit_pool_snapshot(
        "https://push2ex.eastmoney.com/getTopicDTPool", date_str
    )


@cached(
    category="limit_broken_pool_v4",
    ttl_seconds=TTL["limit_pool"],
    trading_day=True,
    valid_if=lambda snapshot: isinstance(snapshot, dict) and snapshot.get("complete") is True,
)
@requires_push2  # Push2EX 的失败/不完整响应不缓存；断连与 HTTP 429 按其独立主机组冷却。
def _get_limit_broken_pool_snapshot_for_date(date_str: str) -> Dict[str, Any]:
    return _fetch_limit_broken_pool_snapshot(date_str)


def get_limit_broken_pool(
    date_str: str = "", *, evidence_out: Optional[Dict[str, Any]] = None
) -> List[Dict[str, Any]]:
    """Get a complete Eastmoney broken-limit list and optionally expose response evidence."""
    target = _resolve_pool_target_date(date_str).strftime("%Y%m%d")
    snapshot = _get_limit_broken_pool_snapshot_for_date(target)
    return _limit_pool_snapshot_rows(snapshot, evidence_out, "get_limit_broken_pool")


@cached(
    category="limit_down_pool_v4",
    ttl_seconds=TTL["limit_pool"],
    trading_day=True,
    valid_if=lambda snapshot: isinstance(snapshot, dict) and snapshot.get("complete") is True,
)
@requires_push2  # Push2EX 的失败/不完整响应不缓存；断连与 HTTP 429 按其独立主机组冷却。
def _get_limit_down_pool_snapshot_for_date(date_str: str) -> Dict[str, Any]:
    return _fetch_limit_down_pool_snapshot(date_str)


def get_limit_down_pool(
    date_str: str = "", *, evidence_out: Optional[Dict[str, Any]] = None
) -> List[Dict[str, Any]]:
    """Get a complete Eastmoney limit-down list and optionally expose response evidence."""
    target = _resolve_pool_target_date(date_str).strftime("%Y%m%d")
    snapshot = _get_limit_down_pool_snapshot_for_date(target)
    return _limit_pool_snapshot_rows(snapshot, evidence_out, "get_limit_down_pool")


@cached(category="limit_pool", ttl_seconds=TTL["limit_pool"], trading_day=True)
@requires_push2  # Push2EX 通过其独立规范化主机组执行节奏与冷却。
def get_yesterday_limit_pool(
    date_str: str = "", allow_push2ex: bool = True
) -> List[Dict[str, Any]]:
    """V16.1: 东财昨日涨停池（getYesterdayZTPool）— 昨涨停今表现。

    用于计算晋级率/赚钱效应（sht/mak 打板情绪）。

    Args:
        date_str: 日期字符串，格式 YYYYMMDD，默认当天（昨涨停池按当日接口返回昨日涨停股今日表现）

    Returns:
        列表，每项含:
            code/name/price/change_pct(今日涨幅)/turnover_rate/amplitude_pct(振幅)/
            speed(涨速)/y_first_seal(昨封板时间)/y_limit_count(昨连板数)/
            sector(行业)/zt_days/zt_continuous(N天M板)
    """
    if not allow_push2ex:
        # Daily reports avoid push2ex. Rebuild yesterday's pool from THS's dated
        # limit-up list and the ZHB snapshot only when both dates are explicit and
        # aligned; missing current rows remain unknown instead of becoming 0%.
        try:
            from datetime import datetime as _dt
            from stock_common.stock_calendar import is_trading_day, previous_trading_day
            from ._zhb import get_zhb_data_date, get_zhb_full_market_snapshot

            _zhb_date = str(get_zhb_data_date() or "").replace("-", "")
            _target = str(date_str or _zhb_date).replace("-", "")
            if len(_target) != 8 or _target != _zhb_date:
                _debug_log(
                    f"get_yesterday_limit_pool: aligned ZHB date unavailable "
                    f"(target={_target or 'unknown'}, zhb={_zhb_date or 'unknown'})"
                )
                return []
            _target_day = _dt.strptime(_target, "%Y%m%d").date()
            if not is_trading_day(_target_day):
                _debug_log(
                    f"get_yesterday_limit_pool: ZHB snapshot date is not a trading day ({_target})"
                )
                return []
            _previous_day = previous_trading_day(_target_day)
            _previous = _previous_day.strftime("%Y%m%d")
            if _previous < "20261015":
                _debug_log(
                    f"get_yesterday_limit_pool: previous-day source is before retention floor ({_previous})"
                )
                return []

            _yesterday_pool = ths_limit_up_pool(_previous) or []
            _snapshot = get_zhb_full_market_snapshot() or {}
            _result = []
            for _item in _yesterday_pool:
                _code = str(_item.get("code") or "")
                if not _code:
                    continue
                _today = _snapshot.get(_code) or {}
                _change = _today.get("change_pct")
                _amplitude = _today.get("amplitude_pct")
                _result.append(
                    {
                        "code": _code,
                        "name": _item.get("name", ""),
                        "price": (
                            _safe_float(_today.get("price"))
                            if _today.get("price") is not None
                            else None
                        ),
                        "change_pct": _safe_float(_change) if _change is not None else None,
                        "amplitude_pct": (
                            _safe_float(_amplitude) if _amplitude is not None else None
                        ),
                        "y_limit_count": _safe_float(
                            _item.get("limit_count") or _item.get("zt_days") or 1
                        ),
                        "date": _target,
                        "y_limit_date": _previous,
                    }
                )
            return _result
        except Exception as _e:
            _debug_log(f"get_yesterday_limit_pool aligned THS/ZHB fallback: {_e}")
            return []

    if not date_str:
        from datetime import datetime

        date_str = datetime.now().strftime("%Y%m%d")

    url = "https://push2ex.eastmoney.com/getYesterdayZTPool"
    params = {
        "ut": "7eea3edcaed734bea9cbfc24409ed989",
        "dpt": "wz.ztzt",
        "Pageindex": 0,
        "pagesize": 100,
        "sort": "zs:desc",
        "date": date_str,
    }
    try:
        r = _quick_request(url, params=params, headers={"User-Agent": UA}, timeout=10)
        if r is None:
            return []
        d = r.json()
        pool = d.get("data", {}).get("pool", [])
        result = []
        for item in pool:
            zttj = item.get("zttj", {}) or {}
            result.append(
                {
                    "code": item.get("c", ""),
                    "name": item.get("n", ""),
                    "price": _safe_float(item.get("p")),
                    "change_pct": _safe_float(item.get("zdp")),  # 今日涨幅
                    "turnover_rate": _safe_float(item.get("hs")),
                    "amplitude_pct": _safe_float(item.get("zf")),  # 振幅
                    "speed": _safe_float(item.get("zs")),  # 涨速
                    "y_first_seal": str(item.get("yfbt", "")),  # 昨封板时间
                    "y_limit_count": _safe_float(item.get("ylbc")),  # 昨连板数
                    "sector": item.get("hybk", ""),
                    "zt_days": _safe_float(zttj.get("days")) if isinstance(zttj, dict) else 0,
                    "zt_continuous": _safe_float(zttj.get("ct")) if isinstance(zttj, dict) else 0,
                }
            )
        return result
    except Exception as _e:
        _debug_log(f"datasource get_yesterday_limit_pool: {_e}")
        return []


@cached(
    category="limit_pool_v5",
    ttl_seconds=TTL["limit_pool"],
    trading_day=True,
    valid_if=lambda r: bool(
        r
        and isinstance(r, dict)
        and (
            r.get("limit_up_count_available") is True
            or r.get("limit_down_count_available") is True
            or r.get("limit_broken_count_available") is True
            or (r.get("limit_up_count") or 0) > 0
            or (r.get("limit_down_count") or 0) > 0
            or (r.get("limit_broken_count") or 0) > 0
        )
    ),
)
@requires_push2  # V17.0.1g: 涨停池同花顺优先, push2ex 仅在显式允许时调用
def _get_limit_pool_summary_for_date(date_str: str, allow_push2ex: bool = True) -> Dict[str, Any]:
    """获取打板数据汇总（涨停池+炸板池+跌停池）

    V17.0.1g(2026-08-16): 涨停池改**同花顺优先**（10jqka 官方 dataapi, 字段更丰富:
    涨停原因/板型/封板率/炸板次数; 与东财 push2ex 62 vs 63 只仅差北交所口径）;
    同花顺无 sector 字段 → 用 TDX 本机 tdxhy 行业注入（零网络, 权威一级行业）;
    失败可由 push2ex 兜底。未提供日期时统一按 ``latest_market_data_date`` 请求，
    不把自然日直接作为行情日期。未定案的 CLS/KPL RiseFallAnalysis 计数不参与正式汇总。

    Returns:
        包含涨停/炸板/跌停数量和详细数据的字典
    """
    from ._industry import _tdxhy_industry_map
    from ._zhb import get_zhb_data_date
    from ._zhb import get_zhb_full_market_snapshot

    target_date = _resolve_pool_target_date(date_str)
    target_iso = target_date.isoformat()
    target_compact = target_date.strftime("%Y%m%d")

    # 涨停池: 同花顺优先，显式允许时东财名单兜底。空名单无法区分真实零值与请求失败，
    # KPL Day 仅为响应标签，不能在这里补成已确认的同日总数。
    zt = ths_limit_up_pool(target_compact)
    zt_source = "ths"
    if not zt and allow_push2ex:
        zt = get_limit_up_pool(target_compact)
        zt_source = "em"
    # 入口已将自然日请求统一解析为最新行情基准日；涨停、炸板、跌停共用该目标日期。
    _zt_date = target_compact
    # 同花顺源无 sector → TDX 本机 tdxhy 一级行业注入(零网络)
    if zt_source == "ths" and zt:
        try:
            _ind_map = _tdxhy_industry_map()
            for item in zt:
                item["sector"] = _ind_map.get(item.get("code") or "", "") or ""
        except Exception as _e:
            _debug_log(f"get_limit_pool_summary tdxhy sector inject: {_e}")
    zb = get_limit_broken_pool(_zt_date or date_str) if allow_push2ex else []
    dt = get_limit_down_pool(_zt_date or date_str) if allow_push2ex else []
    # 跌停计数只采用显式目标日期的东财 tc，或日期完全匹配且非空的 ZHB 快照。
    # KPL RiseFallAnalysis 的 dt 尚未定案，不作为报告数值。
    _dt_fb = None
    _dt_source = None
    if not dt:
        try:
            _target = target_compact
            if allow_push2ex:
                try:
                    from stock_common.sc_datasource import _query_dt_pool_tc

                    _dt_tc = _parse_nonnegative_count(_query_dt_pool_tc(_target))
                    if _dt_tc is not None:
                        _dt_fb = _dt_tc
                        _dt_source = "push2ex"
                except Exception as _e1:
                    _debug_log(f"get_limit_pool_summary dt tc: {_e1}")
            # ZHB fallback: only count a snapshot when its own date matches target.
            if _dt_fb is None:
                try:
                    from stock_common import is_limit_down

                    _zhb_date = get_zhb_data_date().replace("-", "")
                    if _zhb_date == _target:
                        _snap = get_zhb_full_market_snapshot() or {}
                        if _snap:
                            _dt_fb = sum(
                                1
                                for _c, _d in _snap.items()
                                if _d
                                and isinstance(_d, dict)
                                and is_limit_down(
                                    _c,
                                    str(_d.get("name", "") or ""),
                                    _safe_float(_d.get("change_pct", 0)),
                                )
                            )
                            _dt_source = "zhb"
                    else:
                        _debug_log(
                            f"get_limit_pool_summary dt: zhb date {_zhb_date} != target {_target}, 跳过 T-1 误判兜底"
                        )
                except Exception as _e3:
                    _debug_log(f"get_limit_pool_summary zhb dt fallback: {_e3}")
        except Exception as _e:
            _debug_log(f"get_limit_pool_summary dt fallback: {_e}")

    # 按板块统计涨停分布。缺失行业字段不等于真实“其他行业”，单独标识以免伪造板块归属。
    sector_stats: Dict[str, int] = {}
    for item in zt:
        sec = str(item.get("sector") or "").strip() or "板块信息未提供"
        sector_stats[sec] = sector_stats.get(sec, 0) + 1

    # 空名单不能区分真实零值与请求失败；没有有效涨停明细时，计数与封板率保持未知。
    _zt_count = len(zt)
    _zt_available = bool(zt)
    # An empty list cannot distinguish a true zero from a failed/empty response.
    _broken_count = len(zb) if zb else None
    total_attempt = _zt_count + _broken_count if _broken_count is not None else None
    if _zt_available and total_attempt is not None:
        success_rate = round(_zt_count / total_attempt * 100, 1) if total_attempt > 0 else 0.0
    else:
        success_rate = None
    _down_count = len(dt) if dt else _dt_fb

    return {
        "limit_up_count": _zt_count,
        "limit_up_count_available": _zt_available,
        "limit_up_count_source": zt_source if _zt_available else None,
        "limit_broken_count": _broken_count,
        "limit_broken_count_available": _broken_count is not None,
        "limit_broken_count_source": "detail" if zb else None,
        "limit_down_count": _down_count,
        "limit_down_count_available": _down_count is not None,
        "limit_down_count_source": "detail" if dt else _dt_source,
        "success_rate": success_rate,
        "sector_stats": dict(sorted(sector_stats.items(), key=lambda x: x[1], reverse=True)[:10]),
        "limit_up_list": zt,
        "limit_broken_list": zb,
        "limit_down_list": dt,
        "requested_data_date": target_iso,
    }


def get_limit_pool_summary(date_str: str = "", allow_push2ex: bool = True) -> Dict[str, Any]:
    """Get limit-pool data with its resolved market date included in the cache key."""
    target = _resolve_pool_target_date(date_str).strftime("%Y%m%d")
    return _get_limit_pool_summary_for_date(target, allow_push2ex=allow_push2ex)


@cached(category="limit_pool_v4", ttl_seconds=TTL["limit_pool"], trading_day=True)
def _ths_limit_up_pool_for_date(date_str: str) -> List[Dict[str, Any]]:
    """同花顺涨停揭秘（涨停原因 + 封板质量增强源）。

    V9.6 新增：与东财涨停池互为补充，提供东财没有的字段：
    - 涨停原因题材（reason）
    - 板型（一字板/换手板/T字板）
    - 封板成功率（seal_rate）
    - 炸板次数（break_times）

    V17.0.1g(2026-08-16): 升格为涨停池**优先源**(同花顺优先, push2ex 兜底);
    公开包装函数负责把空日期解析为最新行情基准日，本函数按传入日期请求。
    V17.0.1h(2026-08-16): 新增 7 字段(turnover_rate/currency_value/order_volume/
    last_time/change_tag/market_type/is_new——同一次请求已返回, 零额外压力);
    **缓存 category 升 limit_pool_v3**(日期默认口径变化，旧结果失效)。

    Args:
        date_str: 交易日，格式 YYYYMMDD

    Returns:
        涨停列表，包含 code/name/price/pct/reason/board_type/seal_rate 等字段
    """
    from datetime import datetime

    url = "https://data.10jqka.com.cn/dataapi/limit_up/limit_up_pool"
    params = {
        "page": 1,
        "limit": 200,
        "field": "199112,10,9001,330323,330324,330325,9002,330329,133971,133970,1968584,3475914,9003,9004",
        "filter": "HS,GEM2STAR",
        "order_field": "330324",
        "order_type": "0",
        "date": date_str,
    }

    try:
        r = _quick_request(url, params=params, headers={"User-Agent": UA}, timeout=10)
        if r is None:
            return []
        info = (r.json().get("data") or {}).get("info", [])
        if not info:
            return []

        out = []
        for it in info:
            # V17.0.1g: high_days 中文文本("首板"/"2板"/"3板"...) → 连板数; 东财契约兼容
            _hd = str(it.get("high_days", "") or "")
            _lc = 1
            if _hd.endswith("板"):
                _n = _hd[:-1].rsplit("天", 1)[-1]
                if _n.isdigit():
                    _lc = int(_n)

            # V17.0.1h: 附加字段(同一次请求已返回, 零额外压力)——打板质量/弹性/风险分层
            # M2(审查 2026-08-16): 时间戳可能为 "0"/None/非数字 → 0 或异常会输出 1970-01-01
            # 或整池吞错; 先 _safe_float 再判 >0(精度 <1s 无影响)
            def _fmt_ts(_v: Any) -> str:
                _f = _safe_float(_v)
                if _f > 0:
                    try:
                        return datetime.fromtimestamp(int(_f)).strftime("%H:%M:%S")
                    except (ValueError, OverflowError, OSError):
                        pass
                return ""

            _lbt = it.get("last_limit_up_time")
            out.append(
                {
                    "code": it.get("code"),
                    "name": it.get("name"),
                    "price": _safe_float(it.get("latest")),
                    "change_pct": _safe_float(it.get("change_rate")),
                    "reason": it.get("reason_type", ""),
                    "board_type": it.get("limit_up_type", ""),
                    "seal_rate": _safe_float(
                        it.get("limit_up_suc_rate")
                    ),  # 0-1 小数(实测全池 0-1, 1.0=完全封死)
                    "break_times": it.get("open_num") or 0,
                    "seal_amount": it.get("order_amount"),
                    "limit_fund": _safe_float(it.get("order_amount", 0)),  # 元, 东财契约同口径
                    "limit_count": _lc,
                    "zt_days": _lc,
                    "high_days": _hd,
                    "first_time": _fmt_ts(it.get("first_limit_up_time")),
                    "last_time": _fmt_ts(_lbt),
                    "is_again": it.get("is_again_limit"),
                    "turnover_rate": _safe_float(it.get("turnover_rate")),
                    "currency_value": _safe_float(it.get("currency_value")),  # 元
                    "order_volume": it.get("order_volume"),  # 股
                    "change_tag": it.get("change_tag", ""),
                    "market_type": it.get("market_type", ""),
                    "is_new": it.get("is_new"),
                }
            )
        return out
    except Exception as _e:
        _debug_log(f"datasource ths_limit_up_pool: {_e}")
        return []


def ths_limit_up_pool(date_str: str = "") -> List[Dict[str, Any]]:
    """Get the THS limit-up list for an explicit or latest market-data date."""
    target = _resolve_pool_target_date(date_str).strftime("%Y%m%d")
    return _ths_limit_up_pool_for_date(target)


@cached(category="limit_pool", ttl_seconds=TTL["limit_pool"], trading_day=True)
def em_stock_monitor(only_active: bool = True) -> List[Dict[str, Any]]:
    """获取交易所重点监控池（风险警示/重点监控名单）。

    V16.0 新增，参考 a-stock-data V3.6 `em_stock_monitor`。
    2026-08-03 联网验证：接口可用（实测 17 条）。

    Args:
        only_active: True=仅返回监控期内（VALIDATESTARTDATE~VALIDATEENDDATE）的标的

    Returns:
        [{code, name, market, start, end, link}]
        market: "SH"/"SZ"/"BJ"（注意 MARKET="B"=北交所，参考仓库实测 920575 *ST康乐）
    """
    url = "https://mobappconfig.securities.eastmoney.com/emcfg/stock_monitor.json"
    _mkt_map = {"1": "SH", "0": "SZ", "B": "BJ"}
    try:
        r = _quick_request(
            url,
            headers={"User-Agent": UA, "Referer": "https://vipmoney.eastmoney.com/"},
            timeout=15,
        )
        if r is None:
            return []
        rows = r.json()
        if not isinstance(rows, list):
            return []
        today = datetime.now().strftime("%Y-%m-%d")
        out = []
        for x in rows:
            start = str(x.get("VALIDATESTARTDATE", "") or "")
            end = str(x.get("VALIDATEENDDATE", "") or "")
            if only_active and not (start <= today <= end):
                continue
            raw_mkt = str(x.get("MARKET", "")).upper()
            out.append(
                {
                    "code": str(x.get("STKCODE", "")),
                    "name": str(x.get("STKNAME", "")),
                    "market": _mkt_map.get(raw_mkt, f"?{raw_mkt}"),
                    "start": start,
                    "end": end,
                    "link": str(x.get("LINK_URL", "") or ""),
                }
            )
        return out
    except Exception as _e:
        _debug_log(f"datasource em_stock_monitor: {_e}")
        return []


@cached(
    category="market_emotion_multi_v4",
    ttl_seconds=TTL["market_emotion_multi"],
    trading_day=True,
    valid_if=lambda r: bool(
        r
        and isinstance(r, dict)
        and any(type(value) is int and value >= 0 for value in (r.get("sources") or {}).values())
    ),
)
def _get_limit_pool_multi_source_for_date(date: str, allow_push2ex: bool = True) -> Dict[str, Any]:
    """并列比较 KPL 响应统计与显式日期东财名单计数。

    CLS 情绪计数字段及 KPL/KPH 复盘榜的相关计数尚未定案，故不参与投票。
    KPL ``day`` 只作响应标签，不证明来源实际数据日；东财列表按显式请求日期读取，
    也不单独证明返回数据的实际日期。两数相同只记录数值一致，不表示同日交叉确认。
    KPL 标签不匹配、计数缺失，或东财列表为空/达到分页上限时，相应计数记为未知。

    Args:
        date: 目标行情日期 YYYY-MM-DD 或 YYYYMMDD；省略时使用最新行情基准日

    Returns:
        dict: {
            "total": Optional[int],    # 单源观测值或相同计数；不是未经日期核实的权威总数
            "sources": {源: 数量},     # 各源实测值（None=源失败或未查询）
            "unqueried_sources": [],   # 因已有替代结果或策略禁止而未查询的来源
            "cross_verified": bool,    # 仅当两源实际数据日均有证据且同值时为 True
            "counts_agree": bool,      # 计数值相同；不代表 KPL 来源日期已确认
            "max_ladder": Optional[int],  # 最高连板；无有效来源数据时为 None
            "detail": dict,            # 保留结构；未定案来源明细不进入结果
            "requested_data_date": str,
        }
    """
    target_date = _resolve_pool_target_date(date)
    target_iso = target_date.isoformat()
    target_compact = target_date.strftime("%Y%m%d")
    out: Dict[str, Any] = {
        "sources": {"cls": None, "kpl": None, "fupan": None, "push2ex": None},
        "unqueried_sources": ["cls", "fupan"],
        "cross_verified": False,
        "counts_agree": False,
        "max_ladder": None,
        "detail": {},
        "requested_data_date": target_iso,
    }
    try:
        from stock_common import get_kpl_market_sentiment

        sent = get_kpl_market_sentiment()
        if isinstance(sent, dict) and _normalize_response_date(sent.get("day")) == target_iso:
            out["sources"]["kpl"] = _parse_nonnegative_count(sent.get("ztjs"))
            out["max_ladder"] = _parse_nonnegative_count(sent.get("lbgd"))
    except Exception as _e:
        _debug_log(f"multi_source kpl: {_e}")

    if allow_push2ex:
        try:
            from stock_common import get_limit_up_pool

            pool = get_limit_up_pool(target_compact) or []
            # Endpoint requests at most 100 rows. A full page may be truncated;
            # an empty list may mean either zero or request failure. Neither is a count.
            if 0 < len(pool) < 100:
                out["sources"]["push2ex"] = len(pool)
        except Exception as _e:
            _debug_log(f"multi_source push2ex: {_e}")
    else:
        out["unqueried_sources"].append("push2ex")

    available_counts = [
        value
        for value in (out["sources"]["kpl"], out["sources"]["push2ex"])
        if type(value) is int and value >= 0
    ]
    if len(available_counts) == 2:
        if available_counts[0] == available_counts[1]:
            out["total"] = available_counts[0]
            out["counts_agree"] = True
        else:
            out["total"] = None
    elif available_counts:
        out["total"] = available_counts[0]
    else:
        out["total"] = None

    return out


def get_limit_pool_multi_source(
    date: Optional[str] = None, allow_push2ex: bool = True
) -> Dict[str, Any]:
    """Compare limit-count observations using a date-specific cache key."""
    target = _resolve_pool_target_date(date).isoformat()
    return _get_limit_pool_multi_source_for_date(target, allow_push2ex=allow_push2ex)


def _resolve_kph_trade_date(date_str: str = "") -> str:
    """Resolve a valid, completed trading date for the Levistock KPH endpoint."""
    from datetime import time as _time
    from stock_common.stock_calendar import (
        get_last_trading_day,
        is_workday_with_zhb_supplement,
        previous_trading_day,
    )

    if date_str:
        try:
            target = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            target = datetime.strptime(date_str, "%Y%m%d").date()
        if not is_workday_with_zhb_supplement(target):
            raise ValueError(f"KPH date is not a trading day: {date_str}")
        return target.isoformat()

    now = datetime.now()
    target = get_last_trading_day(now.date())
    if target == now.date() and now.time() < _time(15, 0):
        target = previous_trading_day(target)
    return target.isoformat()


@cached(category="limit_pool", ttl_seconds=TTL["limit_pool"], trading_day=True)
def _get_kph_limit_ladder_for_date(date_str: str) -> List[Dict[str, Any]]:
    """Fetch one explicitly dated KPH ladder; preserve the public list contract."""
    try:
        import levistock as lk
        from stock_common.sc_network import _kph_wait_process_interval

        _kph_wait_process_interval()
        data = lk.get_zttt(date=date_str)
        # Levistock get_zttt returns {"StockList": [...], "ZhuShuList": [...]}.
        if isinstance(data, dict):
            data = data.get("StockList") or []
        if not isinstance(data, list):
            return []
        rows = []
        for item in data:
            if isinstance(item, dict):
                rows.append(item)
            elif isinstance(item, (list, tuple)) and len(item) >= 11:
                # KPH tuple fields: code/name/limit_count/time/plate_code/plate_name/one_word/
                # popular/plate_limit_up_count/amount/plate_amount.
                rows.append(
                    {
                        "code": item[0],
                        "name": item[1],
                        "limit_count": item[2],
                        "limit_time": item[3],
                        "plate_code": item[4],
                        "plate_name": item[5],
                        "one_word": item[6],
                        "popular": item[7],
                        "plate_limit_up_count": item[8],
                        "amount": item[9],
                        "plate_amount": item[10],
                    }
                )
        return rows
    except Exception as _e:
        try:
            from stock_common.sc_network import _mark_levistock_provider_block

            _mark_levistock_provider_block("kph", _e)
        except Exception as _block_error:
            _debug_log(f"datasource get_kph_limit_ladder block-state error: {_block_error}")
        _debug_log(f"datasource get_kph_limit_ladder: {_e}")
        return []


def get_kph_limit_ladder(date_str: str = "") -> List[Dict[str, Any]]:
    """Return the KPH ladder for one trading date using one rate-limited request.

    Historical fallback is disabled so an unavailable requested date stays visible as
    an empty result instead of silently returning stale rows from an earlier session.
    """
    try:
        target = _resolve_kph_trade_date(date_str)
        return _get_kph_limit_ladder_for_date(target)
    except Exception as _e:
        _debug_log(f"datasource get_kph_limit_ladder date: {_e}")
        return []


def _kpl_post(
    url: str,
    action: str,
    controller: str,
    extra: Optional[Dict[str, Any]] = None,
) -> Optional[Union[Dict[str, Any], List[Any]]]:
    """KPL 统一 POST（必须用 Dalvik UA，_quick_request 会覆盖导致空数据）。
    共享 KPL 来源限流器负责进程内外节流。V17.0.7 字典 §12.21.5。"""
    import time as _time

    global _KPL_LAST_CALL
    _source_rate_limit_wait(url)
    el = _time.time() - _KPL_LAST_CALL
    if el < 0.2:
        _time.sleep(0.2 - el)
    _KPL_LAST_CALL = _time.time()

    params = dict(_KPL_BASE)
    params["a"] = action
    params["c"] = controller
    if extra:
        params.update(extra)
    body_parts = []
    for k, v in params.items():
        body_parts.append(f"{k}={v}")
    body = "&".join(body_parts) + "&"
    try:
        r = _HTTP_SESSION.post(
            url, data=body.encode("utf-8"), headers=dict(_KPL_HEADERS), timeout=15
        )
        if r.status_code != 200:
            return None
        txt = r.text
        cleaned = re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]", "", txt)
        d = json.loads(cleaned)
        ec = str(d.get("errcode", ""))
        if ec != "0":
            _debug_log(f"kpl {action}/{controller}: errcode={ec} {d.get('errmsg','')[:60]}")
            return None
        payload = d.get("data") or d
        if isinstance(payload, dict):
            return payload
        if isinstance(payload, list):
            return payload
        return None
    except Exception as e:
        _debug_log(f"kpl {action}/{controller}: {e}")
        return None


def kpl_get_market_emotion() -> Optional[Dict[str, Any]]:
    """市场情绪实时数据（涨停数/跌停数/强度/连板高度）。

    Returns:
        {"ztjs": 涨停数, "df_num": 跌停数, "strong": 强度,
         "lbgd": 连板高度, "Day": 日期}
    """
    result = _kpl_post(_KPL_HQ, "ChangeStatistics", "HomeDingPan")
    return result if isinstance(result, dict) else None


def kpl_get_rise_fall_analysis() -> Optional[List[Any]]:
    """涨跌分析 [涨停数,?,跌停数,?,涨跌比%,?,日期]。"""
    result = _kpl_post(_KPL_HQ, "RiseFallAnalysis", "HomeDingPan")
    return result if isinstance(result, list) else None


def kpl_get_stock_zd_num() -> Optional[Dict[str, Any]]:
    """涨跌家数。"""
    result = _kpl_post(_KPL_HQ, "MarketStockZDNum", "HomeDingPan")
    return result if isinstance(result, dict) else None


def kpl_get_real_ranking_info(date: str = "", index: int = 0) -> Optional[Dict[str, Any]]:
    """板块排行列表(30只/页, 19列含 code/name/strength/change_pct/speed/
    turnover/main_net/main_buy/main_sell/vol_ratio/circ_mv/big_order_net/
    total_mv/pe_today/pe_next 等)。"""
    result = _kpl_post(
        _KPL_HIS,
        "RealRankingInfo",
        "ZhiShuRanking",
        {
            "Type": "1",
            "ZSType": "7",
            "Index": str(index),
            "st": "30",
            "Date": date,
            "Order": "1",
        },
    )
    return result if isinstance(result, dict) else None


def kpl_get_stock_list_w8(
    plate_id: str, date: str = "", stock_type: int = 0
) -> Optional[Dict[str, Any]]:
    """板块成分股详情(字段参考表列出63项，留存原始行有70个槽位)。
    需遍历 Type 0~19 合并去重。
    域名必须用 apphis.longhuvip.com；响应 key 是小写 list。"""
    result = _kpl_post(
        _KPL_HIS,
        "ZhiShuStockList_W8",
        "ZhiShuRanking",
        {
            "PlateID": plate_id,
            "Date": date,
            "Type": str(stock_type),
            "Index": "0",
            "st": "30",
            "Order": "1",
            "TSZB": "0",
            "IsZZ": "0",
            "TSZB_Type": "0",
            "filterType": "0",
            "old": "1",
        },
    )
    return result if isinstance(result, dict) else None


def kpl_get_ytfp_bkhx(date: str = "") -> Optional[Dict[str, Any]]:
    """复盘啦板块核心(涨停原因+题材+个股明细)。"""
    extra: Dict[str, Any] = {}
    if date:
        extra["Date"] = date
    result = _kpl_post(_KPL_HIS, "GetYTFP_BKHX", "FuPanLa", extra)
    return result if isinstance(result, dict) else None


def kpl_get_ytfp_sctd(date: str = "") -> Optional[Dict[str, Any]]:
    """复盘啦市场题材(几天几板 Tips，如'3天2板')。"""
    extra: Dict[str, Any] = {}
    if date:
        extra["Date"] = date
    result = _kpl_post(_KPL_HIS, "GetYTFP_SCTD", "FuPanLa", extra)
    return result if isinstance(result, dict) else None


def kpl_get_lhb_stock_list() -> Optional[Dict[str, Any]]:
    """龙虎榜股票列表。"""
    result = _kpl_post(_KPL_LHB, "GetStockList", "LongHuBang")
    return result if isinstance(result, dict) else None


def kpl_get_info() -> Optional[Dict[str, Any]]:
    """首页聚合(ErBanList/JJJYList/TKGKList)。"""
    extra = {"View": "1"}
    result = _kpl_post(_KPL_HQ, "GetInfo", "Index", extra)
    return result if isinstance(result, dict) else None


__all__ = [
    "TTL",
    "UA",
    "_KPL_BASE",
    "_KPL_HEADERS",
    "_KPL_HIS",
    "_KPL_HQ",
    "_KPL_LAST_CALL",
    "_KPL_LHB",
    "_debug_log",
    "_em_wait_process_interval",
    "_f",
    "_kpl_post",
    "_parse_limit_pool",
    "_quick_request",
    "_safe_float",
    "cached",
    "datetime",
    "em_stock_monitor",
    "get_kph_limit_ladder",
    "get_kpl_broken_ratio",
    "get_kpl_market_sentiment",
    "get_last_trading_day",
    "get_limit_broken_pool",
    "get_limit_down_pool",
    "get_limit_pool_multi_source",
    "get_limit_pool_summary",
    "get_limit_up_pool",
    "get_yesterday_limit_pool",
    "is_limit_down",
    "json",
    "kpl_get_info",
    "kpl_get_lhb_stock_list",
    "kpl_get_market_emotion",
    "kpl_get_real_ranking_info",
    "kpl_get_rise_fall_analysis",
    "kpl_get_stock_list_w8",
    "kpl_get_stock_zd_num",
    "kpl_get_ytfp_bkhx",
    "kpl_get_ytfp_sctd",
    "re",
    "requires_push2",
    "ths_limit_up_pool",
    "timedelta",
]
