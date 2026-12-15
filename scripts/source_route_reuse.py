"""Reuse proven same-endpoint responses without inventing independent evidence."""

from typing import Callable

from scripts.capture_catalog import EM_FUND_FLOW_FIELDS


def reuse_em_fund_flow_from_push2(pool: list, push2: dict, fallback: Callable) -> dict:
    """Reuse same-run push2delay stock/get responses; fetch missing records separately."""
    stocks = push2.get("stocks", {}) if isinstance(push2, dict) else {}
    reused, missing = {}, []
    for item in pool:
        code = item["code"]
        record = stocks.get(code, {}) if isinstance(stocks, dict) else {}
        data = record.get("data") if isinstance(record, dict) else None
        if (
            isinstance(record, dict)
            and record.get("host") == "push2delay"
            and isinstance(record.get("secid"), str)
            and record["secid"].endswith(f".{code}")
            and isinstance(data, dict)
            and all(field in data for field in EM_FUND_FLOW_FIELDS)
        ):
            selected = {field: data[field] for field in EM_FUND_FLOW_FIELDS}
            reused[code] = {"secid": record["secid"], "n_fields": len(selected), "data": selected}
        else:
            missing.append(item)
    result = fallback(missing) if missing else {"stocks": {}}
    if not isinstance(result, dict) or not isinstance(result.get("stocks"), dict):
        raise ValueError("fund-flow fallback returned an invalid result")
    result["stocks"].update(reused)
    if reused:
        result["__source_meta__"] = {
            "route_reuse": {
                "source": "push2",
                "host": "push2delay",
                "basis": "same_run_stock_get_field_subset",
                "codes": sorted(reused),
            }
        }
    return result
