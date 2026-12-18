"""Compare retained same-provider routes without network requests or registry writes."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import gzip
import json
import math
from pathlib import Path
import re
import sys
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.raw_capture_store import FIELD_VERIFICATION_ROOT, read_capture_json
from scripts.reference_field_semantics import reference_semantic_warnings
from scripts.reference_repository_capture import LIMIT_UP_PROJECT_FIELDS

DEFAULT_DATES = ("20261203", "20261204", "20261208", "20261214")
TENCENT_INDEXES = {
    "symbol": 2,
    "name": 1,
    "last_price": 3,
    "pre_close": 4,
    "open": 5,
    "volume": 6,
    "change": 31,
    "change_pct": 32,
    "high": 33,
    "low": 34,
    "turnover_rate": 38,
    "pe_dynamic": 39,
    "total_market_value": 45,
    "float_market_value": 44,
    "pb": 46,
    "limit_up_price": 47,
    "limit_down_price": 48,
    "amount": 57,
}


def _number(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        result = float(value.strip().removesuffix("%") if isinstance(value, str) else value)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError):
        return None


def _same(left: Any, right: Any) -> bool:
    a, b = _number(left), _number(right)
    if a is not None and b is not None:
        return math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-6)
    return bool(left == right)


def _raw(folder: Path, source: str) -> dict[str, Any]:
    try:
        value = read_capture_json(folder / f"raw_{source}.json")
    except FileNotFoundError:
        return {}
    return value if isinstance(value, dict) else {}


def _compare(
    counts: dict[str, Counter],
    field: str,
    left: Any,
    right: Any,
    *,
    semantic_conflict: bool = False,
) -> None:
    if left is None or right is None:
        status = "both_null" if left is None and right is None else "one_null"
    else:
        status = "equal" if _same(left, right) else "different"
        if semantic_conflict:
            status += "_with_semantic_conflict"
    counts[field][status] += 1


def _date(value: Any) -> str:
    return re.sub(r"\D", "", str(value or ""))[:8]


def audit_day(folder: Path, *, include_reference: bool = True) -> dict[str, Any]:
    day = folder.name
    push = _raw(folder, "push2").get("stocks", {})
    flow = _raw(folder, "em_fund_flow").get("stocks", {})
    tencent = _raw(folder, "tencent").get("stocks", {})
    ulist = _raw(folder, "ulist239").get("stocks", {})
    reports = _raw(folder, "reports").get("stocks", {})
    datacenter = _raw(folder, "datacenter").get("stocks", {})
    eltdx = _raw(folder, "eltdx").get("stocks", {})
    up = _raw(folder, "push2ex").get("limit_up_pool", [])
    pools = _raw(folder, "push2ex") if include_reference else {}
    market = _raw(folder, "market_sources") if include_reference else {}
    yesterday = pools.get("yesterday_limit_pool", [])
    yesterday_by_code = {str(row.get("code")): row for row in yesterday if isinstance(row, dict)}
    changes = market.get("stock_changes_8201", [])
    changes_by_key = {
        (str(row.get("code")), str(row.get("time"))): row
        for row in changes
        if isinstance(row, dict)
    }
    counts: dict[str, dict[str, Counter]] = defaultdict(lambda: defaultdict(Counter))
    pairs: Counter[str] = Counter()
    for code in push.keys() & flow.keys():
        a, b = push[code].get("data"), flow[code].get("data")
        if not isinstance(a, dict) or not isinstance(b, dict) or not b:
            continue
        pairs["push2_fund_flow"] += 1
        for field, value in b.items():
            if field not in a:
                counts["push2_fund_flow"][field]["missing"] += 1
            else:
                _compare(counts["push2_fund_flow"], field, value, a[field])
    up_by_code = {str(row.get("code")): row for row in up if isinstance(row, dict)}
    ax_up_codes = set()
    path = folder / "reference_repository_capture.jsonl.gz"
    if include_reference and path.exists():
        with gzip.open(path, "rt", encoding="utf-8") as stream:
            for line in stream:
                event = json.loads(line)
                if (
                    event.get("kind") == "efinance_request"
                    and event.get("event_id") == "quote_snapshot"
                    and event.get("status") == "ok"
                ):
                    code = str(event.get("code"))
                    row = event.get("payload") or {}
                    quote = row.get("realtimequote") or {}
                    five = row.get("fivequote") or {}
                    other = ulist.get(code, {}).get("data", {})
                    if _date(quote.get("date")) == day and _date(other.get("f297")) == day:
                        pairs["efinance_quote"] += 1
                        values = {
                            "code": row.get("code"),
                            "name": row.get("name"),
                            "f2": quote.get("currentPrice"),
                            "f3": quote.get("zdf"),
                            "f4": quote.get("zd"),
                            "f5": quote.get("volume"),
                            "f6": quote.get("amount"),
                            "f8": quote.get("turnover"),
                            "f15": quote.get("high"),
                            "f16": quote.get("low"),
                            "f17": quote.get("open"),
                            "f18": five.get("yesClosePrice"),
                        }
                        for field, value in values.items():
                            raw_field = {"code": "f12", "name": "f14"}.get(field, field)
                            _compare(
                                counts["efinance_quote"], raw_field, value, other.get(raw_field)
                            )
                if event.get("kind") != "request" or event.get("status") != "ok":
                    continue
                interface = event.get("interface_id")
                if interface == "eastmoney_limit_up_pool":
                    for row in event.get("records", []):
                        if str(row.get("trade_date")) != day:
                            continue
                        code = str(row.get("symbol"))
                        ax_up_codes.add(code)
                        other = up_by_code.get(code)
                        if not other:
                            continue
                        pairs["axdata_limit_up"] += 1
                        for field, raw_field in LIMIT_UP_PROJECT_FIELDS.items():
                            value = other.get(raw_field)
                            numeric = _number(value)
                            if field == "last_price" and numeric is not None:
                                value = numeric / 1000
                            if field in {"first_limit_time", "last_limit_time"}:
                                value = str(value).zfill(6) if value is not None else None
                            _compare(counts["axdata_limit_up"], field, row.get(field), value)
                elif interface == "eastmoney_yesterday_limit_up_pool":
                    mapping = {
                        "symbol": "code",
                        "name": "name",
                        "last_price": "price",
                        "change_pct": "change_pct",
                        "float_market_value": "circulating_value",
                        "turnover_rate": "turnover_rate",
                        "amplitude": "amplitude_pct",
                        "yesterday_limit_time": "y_first_seal",
                        "yesterday_continuous_count": "y_limit_count",
                        "sector": "sector",
                    }
                    for row in event.get("records", []):
                        other = yesterday_by_code.get(str(row.get("symbol")))
                        if not other:
                            continue
                        pairs["axdata_yesterday_limit_up"] += 1
                        for field, raw_field in mapping.items():
                            value = other.get(raw_field)
                            numeric = _number(value)
                            if field == "last_price" and numeric is not None:
                                value = numeric / 1000
                            if field == "yesterday_limit_time" and value is not None:
                                value = str(value).zfill(6)
                            _compare(
                                counts["axdata_yesterday_limit_up"], field, row.get(field), value
                            )
                elif interface == "cls_market_emotion":
                    other = market.get("cls_market_emotion") or {}
                    if not isinstance(other, dict) or not other:
                        continue
                    for row in event.get("records", []):
                        pairs["axdata_cls_emotion"] += 1
                        for field in (
                            "market_degree",
                            "shsz_balance",
                            "preview_balance",
                            "up_ratio",
                            "up_ratio_num",
                            "up_open_num",
                            "performance",
                        ):
                            _compare(
                                counts["axdata_cls_emotion"],
                                field,
                                row.get(field),
                                other.get(field),
                            )
                        distribution = other.get("up_down_dis") or {}
                        for field in ("rise_num", "fall_num", "flat_num", "up_num", "down_num"):
                            _compare(
                                counts["axdata_cls_emotion"],
                                field,
                                row.get(field),
                                distribution.get(field),
                            )
                        _compare(
                            counts["axdata_cls_emotion"],
                            "raw_limit_up_board",
                            row.get("raw_limit_up_board"),
                            other.get("limit_up_board"),
                        )
                elif interface == "eastmoney_stock_changes":
                    mapping = {
                        "symbol": "code",
                        "name": "name",
                        "change_type": "change_type",
                        "change_time": "time",
                        "change_pct": "change_pct",
                    }
                    for row in event.get("records", []):
                        other = changes_by_key.get(
                            (str(row.get("symbol")), str(row.get("change_time")))
                        )
                        if not other:
                            continue
                        pairs["axdata_stock_changes_8201"] += 1
                        for field, raw_field in mapping.items():
                            _compare(
                                counts["axdata_stock_changes_8201"],
                                field,
                                row.get(field),
                                other.get(raw_field),
                            )
                elif interface == "tencent_realtime_snapshot":
                    for row in event.get("records", []):
                        raw = tencent.get(str(row.get("symbol")), {}).get("fields", [])
                        if len(raw) <= 57 or str(row.get("quote_time")) != str(raw[30]):
                            continue
                        if not str(raw[30]).startswith(day):
                            continue
                        pairs["axdata_tencent"] += 1
                        for field, index in TENCENT_INDEXES.items():
                            value = row.get(field)
                            numeric = _number(value)
                            if field == "amount" and numeric is not None:
                                value = numeric / 10000
                            _compare(
                                counts["axdata_tencent"],
                                field,
                                value,
                                raw[index],
                                semantic_conflict=field in reference_semantic_warnings(interface),
                            )
                elif interface == "eastmoney_stock_realtime_snapshot":
                    mapping = {
                        "symbol": "f12",
                        "name": "f14",
                        "last_price": "f2",
                        "change_pct": "f3",
                        "change": "f4",
                        "volume": "f5",
                        "amount": "f6",
                        "amplitude": "f7",
                        "turnover_rate": "f8",
                        "pe_ttm": "f9",
                        "volume_ratio": "f10",
                        "high": "f15",
                        "low": "f16",
                        "open": "f17",
                        "pre_close": "f18",
                        "total_market_value": "f20",
                        "float_market_value": "f21",
                        "pb": "f23",
                    }
                    for row in event.get("records", []):
                        other = ulist.get(str(row.get("symbol")), {}).get("data", {})
                        if _date(other.get("f297")) != day:
                            continue
                        pairs["axdata_em_quote"] += 1
                        for field, raw_field in mapping.items():
                            _compare(
                                counts["axdata_em_quote"],
                                field,
                                row.get(field),
                                other.get(raw_field),
                                semantic_conflict=field in reference_semantic_warnings(interface),
                            )
                elif interface == "eastmoney_research_reports":
                    mapping = {
                        "report_id": "infoCode",
                        "symbol": "stockCode",
                        "title": "title",
                        "publish_date": "publishDate",
                        "org_name": "orgName",
                        "rating": "emRatingName",
                        "researcher": "researcher",
                        "eps_forecast_this_year": "predictThisYearEps",
                        "pe_forecast_this_year": "predictThisYearPe",
                        "file_size_kb": "attachSize",
                        "page_count": "attachPages",
                    }
                    for row in event.get("records", []):
                        candidates = reports.get(str(row.get("symbol")), [])
                        other = next(
                            (
                                item
                                for item in candidates
                                if isinstance(item, dict)
                                and item.get("infoCode") == row.get("report_id")
                            ),
                            None,
                        )
                        if not other:
                            continue
                        pairs["axdata_research"] += 1
                        for field, raw_field in mapping.items():
                            value = other.get(raw_field)
                            if field == "publish_date":
                                value = _date(value)
                            _compare(counts["axdata_research"], field, row.get(field), value)
                elif interface == "eastmoney_margin_trading":
                    mapping = {
                        "margin_balance": "rzye",
                        "margin_buy_amount": "rzmre",
                        "margin_repay_amount": "rzche",
                        "margin_net_buy_amount": "rzjme",
                        "short_balance": "rqye",
                        "short_sell_volume": "rqmcl",
                        "short_repay_volume": "rqchl",
                        "short_net_sell_volume": "rqjmg",
                        "total_balance": "rzrqye",
                    }
                    for row in event.get("records", []):
                        history = datacenter.get(str(row.get("symbol")), {}).get(
                            "margin_trading", []
                        )
                        other = next(
                            (
                                item
                                for item in history
                                if isinstance(item, dict)
                                and _date(item.get("date")) == _date(row.get("trade_date"))
                            ),
                            None,
                        )
                        if not other:
                            continue
                        pairs["axdata_margin"] += 1
                        for field, raw_field in mapping.items():
                            _compare(
                                counts["axdata_margin"], field, row.get(field), other.get(raw_field)
                            )
                elif interface == "stock_shortline_indicators_tdx":
                    for row in event.get("records", []):
                        other = eltdx.get(str(row.get("symbol")), {}).get("shortline", {})
                        if not isinstance(other, dict) or not _date(row.get("stats_date")):
                            continue
                        if _date(row.get("stats_date")) != _date(other.get("stats_date")):
                            continue
                        pairs["axdata_tdx_shortline"] += 1
                        for field in row.keys() & other.keys() - {
                            "stats_date",
                            "exchange",
                            "symbol",
                            "code",
                        }:
                            _compare(
                                counts["axdata_tdx_shortline"], field, row[field], other[field]
                            )
    return {
        "pairs": dict(pairs),
        "limit_up_code_coverage": {
            "project": len(up_by_code),
            "axdata": len(ax_up_codes),
            "project_only": sorted(set(up_by_code) - ax_up_codes),
            "axdata_only": sorted(ax_up_codes - set(up_by_code)),
        },
        "fields": counts,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dates", nargs="+", default=list(DEFAULT_DATES))
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--no-reference", action="store_true", help="Only compare project raw files"
    )
    args = parser.parse_args()
    if any(not re.fullmatch(r"\d{8}", day) for day in args.dates):
        parser.error("dates must use YYYYMMDD")
    result = {
        day: audit_day(FIELD_VERIFICATION_ROOT / day, include_reference=not args.no_reference)
        for day in args.dates
    }
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
