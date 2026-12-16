"""Collectors for project-specific verified source families.

This module captures AxData, Fuyao, FTShare REST, and KPH/KPL evidence. The
entry point passes its patchable policy/date helpers through a frozen dependency
record; source adapters and their network state remain owned by ``stock_common``.
"""

from dataclasses import dataclass
from datetime import datetime, time as dt_time
from typing import Any, Callable, Dict, List, Optional
from scripts.capture_phase import eligible_capture_items


@dataclass(frozen=True)
class CaptureSourceDependencies:
    identity_capture_block_reason: Callable[..., Any]
    attach_identity_validation_suppression: Callable[..., Any]
    request_is_rate_limited: Callable[..., Any]
    defer_axdata_codes: Callable[..., Any]
    capture_source_fields: Callable[..., Any]
    kpl_timestamp_date: Callable[..., Any]
    parse_capture_date: Callable[..., Any]
    six_digit_symbol: Callable[..., Any]
    kph_history_trade_date: Callable[..., Any]
    kph_ladder_blocks_followup: Callable[..., Any]
    fuyao_auction_items: Callable[..., Any]
    fuyao_auction_snapshot_meta: Callable[..., Any]
    last_completed_trading_day: Callable[..., Any]


__all__ = [
    "CaptureSourceDependencies",
    "collect_axdata",
    "collect_kpl_detail",
    "collect_kph_history",
    "collect_fuyao",
    "collect_ftshare",
    "collect_ftshare_rest",
]


def collect_axdata(
    pool: list, deps: CaptureSourceDependencies, identity_policy: Optional[dict] = None
) -> dict:
    """采集 AxData 的 TDX 短线接口；ZHB 统计文件本地读取，接口仍可能访问网络。"""
    policy = identity_policy if isinstance(identity_policy, dict) else {}
    block_reason = deps.identity_capture_block_reason(policy)
    if block_reason:
        reason = str(policy.get("reason") or "endpoint_redundant")
        identity = policy.get("identity")
        identity = identity if isinstance(identity, dict) else {}
        interface_id = identity.get("interface_id")
        return {
            "stocks": {item["code"]: {"__skipped__": reason} for item in pool},
            "__source_meta__": {
                "capture_block": {
                    "status": identity.get("status"),
                    "interface_id": interface_id,
                    "reference_source": policy.get("reference_source"),
                    "reason": reason,
                    "evidence_dates": identity.get("evidence_dates", []),
                    "capture_performed": False,
                }
            },
        }
    from stock_common import get_shortline_indicators_result

    out: Dict[str, Any] = {"stocks": {}}
    deps.attach_identity_validation_suppression(out, identity_policy)
    for index, p in eligible_capture_items(enumerate(pool)):
        c = p["code"]
        try:
            result = get_shortline_indicators_result(c)
            if result.get("status") != "ok":
                error = result.get("error") or (
                    "request_error: AxData stock_shortline_indicators_tdx (TDX) "
                    f"failed with status {result.get('status', 'unknown')}"
                )
                out["stocks"][c] = {"__error__": str(error)[:200]}
                detail = {
                    "kind": result.get("kind") or result.get("status"),
                    "status_code": result.get("status_code") or result.get("http_status"),
                    "message": str(error),
                }
                if deps.request_is_rate_limited(detail):
                    deps.defer_axdata_codes(out, pool, index + 1, c)
                    break
                continue

            rec = result.get("data")
            if not isinstance(rec, dict) or not rec:
                out["stocks"][c] = {
                    "__error__": (
                        "no_records: AxData stock_shortline_indicators_tdx "
                        "(TDX) returned no usable records"
                    )
                }
            else:
                out["stocks"][c] = {"n_fields": len(rec), "data": rec}
        except Exception as e:
            out["stocks"][c] = {"__error__": str(e)[:200]}
            if deps.request_is_rate_limited({"kind": type(e).__name__, "message": str(e)}):
                deps.defer_axdata_codes(out, pool, index + 1, c)
                break
    return out


def collect_kpl_detail(capture_date: Any, deps: CaptureSourceDependencies) -> dict:
    """Collect all five KPL limit-up ladders with source and date provenance."""
    import stock_common

    rows = []
    warnings = []
    pid_type_counts = {}
    for pid_type in range(1, 6):
        try:
            ladder_rows = stock_common.get_kpl_limit_up_detail(pid_type=pid_type, capture_raw=True)
        except Exception as exc:
            warnings.append(f"PidType={pid_type} request failed: {str(exc)[:160]}")
            continue
        if ladder_rows is None or not isinstance(ladder_rows, list):
            warnings.append(f"PidType={pid_type} returned an invalid response")
            continue
        if len(ladder_rows) == 1 and isinstance(ladder_rows[0], dict):
            error = ladder_rows[0].get("__error__")
            if error:
                warnings.append(f"PidType={pid_type} request failed: {str(error)[:160]}")
                continue
        pid_type_counts[str(pid_type)] = len(ladder_rows)
        for row in ladder_rows:
            if isinstance(row, dict):
                row.setdefault("pid_type", pid_type)
                rows.append(row)
    if not rows:
        return {
            "stocks": {},
            "capture_date": deps.parse_capture_date(capture_date).isoformat(),
            "pid_type_counts": pid_type_counts,
            "warnings": warnings,
            "__error__": "KPL detail returned no rows across PidType=1..5",
        }

    dated_rows = []
    trade_dates = set()
    for row in rows:
        if not isinstance(row, dict):
            continue
        row_date = deps.kpl_timestamp_date(row.get("zt_time"))
        if row_date is not None:
            trade_dates.add(row_date)
            dated_rows.append((row, row_date))
    if len(trade_dates) != 1:
        return {
            "stocks": {},
            "capture_date": deps.parse_capture_date(capture_date).isoformat(),
            "__error__": (
                "KPL detail must contain exactly one date derived from zt_time; "
                f"observed {sorted(day.isoformat() for day in trade_dates)}"
            ),
        }

    trade_date = next(iter(trade_dates))
    stocks: Dict[str, Any] = {}
    duplicate_rows = []
    missing_date_rows = len(rows) - len(dated_rows)
    if missing_date_rows:
        warnings.append(f"excluded {missing_date_rows} KPL rows without a valid zt_time")
    for row, row_date in dated_rows:
        if row_date != trade_date:
            continue
        symbol = deps.six_digit_symbol(row)
        if symbol is None:
            warnings.append("excluded a KPL row without a six-digit stock code")
            continue
        captured_fields = deps.capture_source_fields(row)
        if symbol in stocks:
            warnings.append(f"duplicate KPL stock code {symbol}; preserved first row")
            duplicate_rows.append({"symbol": symbol, "fields": captured_fields})
            continue
        stocks[symbol] = captured_fields

    return {
        "trade_date": trade_date.isoformat(),
        "capture_date": deps.parse_capture_date(capture_date).isoformat(),
        "stocks": stocks,
        "row_count": len(stocks),
        "raw_row_count": len(dated_rows),
        "duplicate_row_count": len(duplicate_rows),
        "duplicate_rows": duplicate_rows,
        "pid_type_counts": pid_type_counts,
        "warnings": warnings,
    }


def collect_kph_history(
    capture_date: Any,
    deps: CaptureSourceDependencies,
    prior_market_sources: Any = None,
    identity_policy: Optional[dict] = None,
) -> dict:
    """Request a complete KPH historical batch; never retry or persist it."""
    try:
        trade_date = deps.kph_history_trade_date(capture_date)
    except Exception as exc:
        return {"stocks": {}, "__error__": f"KPH date selection failed: {str(exc)[:240]}"}

    policy = identity_policy if isinstance(identity_policy, dict) else {}
    block_reason = deps.identity_capture_block_reason(policy)
    if block_reason:
        reason = str(policy.get("reason") or "endpoint_redundant")
        identity = policy.get("identity")
        identity = identity if isinstance(identity, dict) else {}
        return {
            "trade_date": trade_date.isoformat(),
            "requested_trade_date": trade_date.isoformat(),
            "stocks": {},
            "__skipped__": reason,
            "__source_meta__": {
                "capture_block": {
                    "status": identity.get("status"),
                    "interface_id": identity.get("interface_id"),
                    "reference_source": policy.get("reference_source"),
                    "reason": reason,
                    "evidence_dates": identity.get("evidence_dates", []),
                    "capture_performed": False,
                }
            },
        }

    if deps.kph_ladder_blocks_followup(prior_market_sources):
        return {
            "trade_date": trade_date.isoformat(),
            "stocks": {},
            "__skipped__": (
                "KPH history skipped because the same-run Levistock sample was "
                "empty, failed, or throttled"
            ),
        }

    try:
        from stock_common.sc_datasource import get_kph_limit_up_history

        records, pagination = get_kph_limit_up_history(trade_date.isoformat())
    except Exception as exc:
        return {
            "trade_date": trade_date.isoformat(),
            "stocks": {},
            "__error__": f"KPH history request failed: {type(exc).__name__}: {str(exc)[:240]}",
        }
    if not records:
        return {
            "trade_date": trade_date.isoformat(),
            "stocks": {},
            "__error__": f"KPH history returned no records for {trade_date.isoformat()}",
            "pagination": pagination,
        }

    stocks: Dict[str, Any] = {}
    identity_observations: List[str] = []
    warnings = []
    response_dates = set()
    for row in records:
        raw_date = row.get("trade_date")
        row_day = None
        if raw_date is not None:
            try:
                row_day = deps.parse_capture_date(str(raw_date)).isoformat()
                response_dates.add(row_day)
            except ValueError:
                warnings.append(f"unparseable KPH row trade_date: {raw_date!r}")
        if row_day != trade_date.isoformat():
            continue
        symbol = deps.six_digit_symbol(row)
        if symbol is None:
            warnings.append("excluded KPH row without a six-digit stock code")
            continue
        if row.get("exchange") is not None and symbol.startswith("92"):
            exchange = str(row.get("exchange")).strip().upper()
            instrument_id = str(row.get("instrument_id") or "")
            if exchange in {"SSE", "SH", "SHSE", "SHANGHAI"} or instrument_id.upper().endswith(
                ".SH"
            ):
                identity_observations.append(
                    f"{symbol}: reported_exchange={row.get('exchange')}; "
                    f"reported_instrument_id={row.get('instrument_id')}"
                )
                warnings.append(
                    f"KPH reports Beijing code {symbol} as Shanghai; raw identity preserved separately"
                )
        # Keep every JSON-safe source field, including text, flags, and arrays.
        # Identity/date metadata remains available under __identity__ but is not
        # exposed as a candidate metric by the collision flattener.
        captured_fields = deps.capture_source_fields(row)
        if symbol in stocks:
            warnings.append(f"duplicate KPH stock code {symbol}; preserved first row")
            continue
        stocks[symbol] = captured_fields

    if response_dates != {trade_date.isoformat()}:
        return {
            "trade_date": trade_date.isoformat(),
            "stocks": {},
            "__error__": (
                f"KPH response trade dates {sorted(response_dates)} do not match "
                f"requested {trade_date.isoformat()}"
            ),
            "warnings": warnings,
        }
    if not stocks:
        return {
            "trade_date": trade_date.isoformat(),
            "stocks": {},
            "__error__": f"KPH response had no usable stock records for {trade_date.isoformat()}",
            "warnings": warnings,
            "identity_observations": identity_observations,
        }

    output = {
        "trade_date": trade_date.isoformat(),
        "requested_trade_date": trade_date.isoformat(),
        "capture_date": deps.parse_capture_date(capture_date).isoformat(),
        "stocks": stocks,
        "row_count": len(stocks),
        "warnings": warnings,
        "pagination": pagination,
    }
    deps.attach_identity_validation_suppression(output, identity_policy)
    if identity_observations:
        output["identity_observations"] = identity_observations
    if trade_date != deps.parse_capture_date(capture_date):
        output["date_selection_note"] = (
            "AxData KPH history requires a date before the natural current day; "
            "the source trade date is recorded explicitly."
        )
    return output


def collect_fuyao(
    pool: list,
    deps: CaptureSourceDependencies,
    include_context: bool = False,
    selected_units: Optional[set[str]] = None,
    market_phase: str = "unknown",
) -> dict:
    """fuyao 官方 REST 全景采集（V17.0.5 新源——字典 §12.8.12c，全量契约见 verify/fuyao_api_full.md）。

    个股级: 行情快照 / 估值(ps_ttm·pcf_ttm 新维度) / 集合竞价终态 /
            五类财务指标(ROE·扣非ROE·ROA 官方口径——tx65/tx66 对撞终判源)
    市场级: 短线风向标基准 / 涨跌停炸板池(date_ms 任意交易日回查) / 异动原因
    龙虎榜与热股榜仅在 include_context=True 时请求。
    无 Key 时自动禁用(meta 标记 no_key)；~35 请求 @2rps(sc_network 域限流)。
    """
    from stock_common import (
        get_fuyao_snapshot,
        get_fuyao_valuation,
        get_fuyao_fin_indicators,
        get_fuyao_auction_snapshot_envelope,
        get_fuyao_auction_benchmark_envelope,
        get_fuyao_limit_pool,
        get_fuyao_anomaly,
        is_fuyao_enabled,
    )

    from scripts.capture_unit_evidence import (
        build_capture_unit_evidence,
        capture_units_for_collector,
        extract_capture_unit_payload,
    )
    from scripts.capture_catalog import CAPTURE_UNIT_CATALOG

    all_units = capture_units_for_collector("fuyao")
    requested_units = set(selected_units) if selected_units is not None else all_units
    out: dict = {"stocks": {}, "market": {}}
    unit_evidence: Dict[str, Any] = {}
    unit_times: Dict[str, tuple[datetime, datetime]] = {}
    unit_parameters: Dict[str, Dict[str, Any]] = {}
    unit_logical_calls: Dict[str, int] = {}
    unit_skip_reasons: Dict[str, str] = {}
    unit_capture_stopped = False
    unit_capture_stop_reason = None

    def call_api(unit_name: str, function: Callable[..., Any], *args, **kwargs) -> Any:
        unit_id = f"fuyao.{unit_name}"
        unit_logical_calls[unit_id] = unit_logical_calls.get(unit_id, 0) + 1
        return function(*args, **kwargs)

    def run_unit(
        unit_name: str,
        callback: Callable[[], Any],
        *,
        stop_following_units: bool = True,
    ) -> Any:
        nonlocal unit_capture_stopped, unit_capture_stop_reason
        unit_id = f"fuyao.{unit_name}"
        if unit_id not in requested_units:
            unit_skip_reasons[unit_id] = "unit was not selected by the collector scope"
            return None
        if unit_capture_stopped:
            unit_skip_reasons[unit_id] = unit_capture_stop_reason or "previous Fuyao unit failed"
            return None
        started = datetime.now().astimezone()
        try:
            return callback()
        except Exception as exc:
            if stop_following_units:
                unit_capture_stopped = True
                unit_capture_stop_reason = f"{unit_id} failed; later Fuyao units were not requested"
            return {"__error__": f"{type(exc).__name__}: {str(exc)[:200]}"}
        finally:
            unit_times[unit_id] = (started, datetime.now().astimezone())

    codes = [p["code"] for p in pool]
    if not is_fuyao_enabled():
        out["error"] = "no_key_disabled"
        for unit_id in eligible_capture_items(sorted(requested_units)):
            unit_name = unit_id.split(".", 1)[1]
            unit_evidence[unit_id] = build_capture_unit_evidence(
                unit_id,
                {"__skipped__": "no_key_disabled"},
                collector_started_at=None,
                collector_finished_at=None,
                requested_data_date="",
                market_phase=market_phase,
                collector_invoked=False,
                skip_reason="no_key_disabled",
            )
        if selected_units is None:
            for unit_id in all_units - requested_units:
                unit_evidence[unit_id] = build_capture_unit_evidence(
                    unit_id,
                    {"__skipped__": "context is disabled"},
                    collector_started_at=None,
                    collector_finished_at=None,
                    requested_data_date="",
                    market_phase=market_phase,
                    collector_invoked=False,
                    skip_reason="context is disabled",
                )
        out["__capture_units__"] = unit_evidence
        return out

    td = deps.last_completed_trading_day()
    date_ms = int(datetime.combine(td, dt_time()).timestamp() * 1000)
    out["probe_trading_day"] = td.isoformat()
    out["date_ms"] = date_ms
    code_count = len(codes)

    def capture_snapshot() -> dict:
        rows = call_api("snapshot", get_fuyao_snapshot, codes) or []
        return {row.get("ticker"): row for row in rows if isinstance(row, dict)}

    snap = run_unit("snapshot", capture_snapshot)
    if "fuyao.snapshot" in requested_units:
        unit_parameters["fuyao.snapshot"] = {"code_count": code_count}
        if "fuyao.snapshot" in unit_times and isinstance(snap, dict):
            for code in eligible_capture_items(codes):
                if "__error__" in snap:
                    out["stocks"].setdefault(code, {})["snapshot"] = {
                        "__error__": snap["__error__"]
                    }
                else:
                    out["stocks"].setdefault(code, {})["snapshot"] = snap.get(code)

    val = run_unit(
        "valuation",
        lambda: {
            row.get("ticker"): row
            for row in (call_api("valuation", get_fuyao_valuation, codes) or [])
            if isinstance(row, dict)
        },
    )
    if "fuyao.valuation" in requested_units:
        unit_parameters["fuyao.valuation"] = {"code_count": code_count}
        if "fuyao.valuation" in unit_times and isinstance(val, dict):
            for code in eligible_capture_items(codes):
                if "__error__" in val:
                    out["stocks"].setdefault(code, {})["valuation"] = {
                        "__error__": val["__error__"]
                    }
                else:
                    out["stocks"].setdefault(code, {})["valuation"] = val.get(code)

    def capture_auction() -> dict:
        envelope = call_api(
            "auction_final", get_fuyao_auction_snapshot_envelope, codes, stage="final"
        )
        items = deps.fuyao_auction_items(envelope)
        auction_meta = deps.fuyao_auction_snapshot_meta(envelope, "final", td)
        auction_meta["item_count"] = len(items)
        values = {}
        for item in items:
            enriched = dict(item)
            enriched["__source_meta__"] = dict(auction_meta)
            values[item.get("ticker")] = enriched
        return {"items": values, "meta": auction_meta}

    auction = run_unit("auction_final", capture_auction)
    if "fuyao.auction_final" in requested_units:
        unit_parameters["fuyao.auction_final"] = {"code_count": code_count, "stage": "final"}
        if (
            "fuyao.auction_final" in unit_times
            and isinstance(auction, dict)
            and "__error__" not in auction
        ):
            out["auction_snapshot_meta"] = auction.get("meta")
            for code in eligible_capture_items(codes):
                out["stocks"].setdefault(code, {})["auction_final"] = auction.get("items", {}).get(
                    code
                )
        elif "fuyao.auction_final" in unit_times and isinstance(auction, dict):
            out["auction_snapshot_meta"] = {"__error__": auction["__error__"]}
            for code in eligible_capture_items(codes):
                out["stocks"].setdefault(code, {})["auction_final"] = {
                    "__error__": auction["__error__"]
                }

    from stock_common.sc_fuyao import get_fuyao_financials as _get_financials

    statement_units = (
        ("income_statements", "income", ("income_q", "quarterly", 8), ("income_a", "annual", 3)),
        ("balance_sheets", "balance", ("balance_q", "quarterly", 8)),
        ("cash_flow_statements", "cashflow", ("cashflow_q", "quarterly", 8)),
    )
    statement_capture_stopped = False
    statement_stop_reason = None
    for unit_name, kind, *outputs in eligible_capture_items(statement_units):

        def capture_statement_values(
            _unit_name=unit_name, _kind=kind, _outputs=tuple(outputs)
        ) -> dict:
            result: Dict[str, Dict[str, Any]] = {}
            for code in eligible_capture_items(codes):
                result[code] = {}
                for field, period, limit in _outputs:
                    result[code][field] = (
                        call_api(
                            _unit_name,
                            _get_financials,
                            _kind,
                            code,
                            limit=limit,
                            period=period,
                        )
                        or []
                    )
            return result

        unit_id = f"fuyao.{unit_name}"
        if statement_capture_stopped:
            statement_values = None
            unit_skip_reasons[unit_id] = (
                statement_stop_reason or "previous statement endpoint failed"
            )
        else:
            statement_values = run_unit(
                unit_name,
                capture_statement_values,
                stop_following_units=False,
            )
            if isinstance(statement_values, dict) and statement_values.get("__error__"):
                statement_capture_stopped = True
                statement_stop_reason = (
                    f"{unit_id} failed; remaining financial statement endpoints were skipped"
                )
        if unit_id in requested_units:
            unit_parameters[unit_id] = {
                "code_count": code_count,
                "periods": [f"{period}:{limit}" for _, period, limit in outputs],
            }
        if unit_id in unit_times and isinstance(statement_values, dict):
            for code in eligible_capture_items(codes):
                values = statement_values.get(code)
                if not isinstance(values, dict) and statement_values.get("__error__"):
                    values = {
                        field: {"__error__": statement_values["__error__"]}
                        for field, _, _ in outputs
                    }
                if isinstance(values, dict):
                    out["stocks"].setdefault(code, {}).setdefault("financials", {}).update(values)

    report_periods = [td.strftime("%Y") + "-2", td.strftime("%Y") + "-1"]
    year = td.strftime("%Y")

    def capture_fin_indicators() -> dict:
        result = {}
        for code in eligible_capture_items(codes):
            indicator = None
            used_report = None
            for report in report_periods:
                indicator = call_api("fin_indicators", get_fuyao_fin_indicators, code, report)
                if indicator:
                    used_report = report
                    break
            result[code] = {"fin_indicators": indicator, "fin_report": used_report}

        sentinel = (
            call_api("fin_indicators", get_fuyao_fin_indicators, codes[0], year + "-2")
            if codes
            else None
        )
        h1 = {}
        if sentinel:
            for code in eligible_capture_items(codes):
                indicator = (
                    call_api("fin_indicators", get_fuyao_fin_indicators, code, year + "-2") or {}
                )
                profitability = indicator.get("profitability") or {}
                if profitability:
                    h1[code] = {
                        "ded_weighted_roe": profitability.get("index_deduct_weighted_avg_roe"),
                        "weighted_roe": profitability.get("index_weighted_avg_roe"),
                        "roa": profitability.get("total_assets_net_ratio"),
                    }
        return {
            "stocks": result,
            "h1_indicators_ready": bool(sentinel),
            "h1_indicators": h1,
        }

    indicators = run_unit("fin_indicators", capture_fin_indicators)
    if "fuyao.fin_indicators" in requested_units:
        unit_parameters["fuyao.fin_indicators"] = {
            "code_count": code_count,
            "report_period_fallbacks": report_periods,
            "h1_report_period": year + "-2",
        }
        if "fuyao.fin_indicators" in unit_times and isinstance(indicators, dict):
            if "__error__" in indicators:
                for code in eligible_capture_items(codes):
                    out["stocks"].setdefault(code, {}).update(
                        {
                            "fin_indicators": {"__error__": indicators["__error__"]},
                            "fin_report": None,
                        }
                    )
                out["market"]["h1_indicators_ready"] = False
                out["market"]["h1_indicators"] = {"__error__": indicators["__error__"]}
            else:
                for code in eligible_capture_items(codes):
                    out["stocks"].setdefault(code, {}).update(
                        indicators.get("stocks", {}).get(code, {})
                    )
                out["market"]["h1_indicators_ready"] = indicators.get("h1_indicators_ready", False)
                out["market"]["h1_indicators"] = indicators.get("h1_indicators", {})
                if indicators.get("h1_indicators_ready"):
                    print(
                        f"  ⭐ 中报指标已入库({len(indicators.get('h1_indicators', {}))} 只)——"
                        "tx65/tx66 L1 终判条件达成"
                    )

    benchmark_response_date = None
    benchmark_response = run_unit(
        "short_term_benchmark",
        lambda: call_api(
            "short_term_benchmark", get_fuyao_auction_benchmark_envelope, td.isoformat()
        ),
    )
    if "fuyao.short_term_benchmark" in unit_times:
        unit_parameters["fuyao.short_term_benchmark"] = {"trade_date": td.isoformat()}
        if isinstance(benchmark_response, dict) and "__error__" in benchmark_response:
            out["market"]["short_term_benchmark"] = benchmark_response
        else:
            benchmark = deps.fuyao_auction_items(benchmark_response)
            out["market"]["short_term_benchmark"] = benchmark[:80]
        if (
            isinstance(benchmark_response, dict)
            and benchmark_response.get("code") == 0
            and isinstance(benchmark_response.get("data"), dict)
        ):
            benchmark_response_date = benchmark_response["data"].get("date")
        if not isinstance(benchmark_response_date, str):
            benchmark_response_date = None
        if benchmark_response_date:
            benchmark_response_date = benchmark_response_date.strip()
        else:
            benchmark_response_date = None

    for unit_name, kind, output_key in (
        ("limit_up_pool", "up", "limit_up_pool"),
        ("limit_down_pool", "down", "limit_down_pool"),
        ("limit_break_pool", "break", "limit_break_pool"),
    ):

        def capture_limit_pool(_unit: str = unit_name, _kind: str = kind) -> Any:
            return call_api(_unit, get_fuyao_limit_pool, _kind, page=1, size=200, date_ms=date_ms)

        pool_values = run_unit(unit_name, capture_limit_pool)
        unit_id = f"fuyao.{unit_name}"
        if unit_id in requested_units:
            unit_parameters[unit_id] = {"date_ms": date_ms, "page": 1, "size": 200}
        if unit_id in unit_times and isinstance(pool_values, dict):
            items = pool_values.get("item") or []
            out["market"][output_key] = {
                "total": (pool_values.get("pagination") or {}).get("total"),
                "count_captured": len(items),
                "item": items,
            }

    anomalies = run_unit("anomaly_list", lambda: call_api("anomaly_list", get_fuyao_anomaly) or [])
    if "fuyao.anomaly_list" in unit_times:
        unit_parameters["fuyao.anomaly_list"] = {"limit": 60}
        out["market"]["anomaly_list"] = anomalies

    if include_context:
        from stock_common import get_fuyao_dragon_tiger_envelope, get_fuyao_hot_list

        def capture_dragon_tiger() -> Any:
            envelope = call_api(
                "dragon_tiger",
                get_fuyao_dragon_tiger_envelope,
                date=td.isoformat(),
                board_type="all",
            )
            if not isinstance(envelope, dict):
                return {"__error__": "Fuyao dragon-tiger response is not an object"}
            if envelope.get("code") != 0:
                return {"__error__": f"Fuyao dragon-tiger response code {envelope.get('code')!r}"}
            data = envelope.get("data")
            if not isinstance(data, dict):
                return {"__error__": "Fuyao dragon-tiger response data is not an object"}
            return data

        dragon = run_unit(
            "dragon_tiger",
            capture_dragon_tiger,
        )
        hot = run_unit(
            "hot_list_hour",
            lambda: (call_api("hot_list_hour", get_fuyao_hot_list, "hour") or [])[:50],
        )
        if "fuyao.dragon_tiger" in unit_times:
            unit_parameters["fuyao.dragon_tiger"] = {
                "date": td.isoformat(),
                "board_type": "all",
            }
            out["market"]["dragon_tiger"] = dragon
        if "fuyao.hot_list_hour" in unit_times:
            unit_parameters["fuyao.hot_list_hour"] = {"period": "hour"}
            out["market"]["hot_list_hour"] = hot

    for unit_id in sorted(requested_units):
        unit_name = unit_id.split(".", 1)[1]
        spec = CAPTURE_UNIT_CATALOG[unit_id]
        if unit_id in unit_times:
            payload = extract_capture_unit_payload(out, unit_id)
            attempted = True
            skip_reason = None
        else:
            payload = {"__skipped__": "unit was not requested"}
            attempted = False
            if spec.get("context_only") and not include_context:
                skip_reason = "context is disabled"
            elif unit_id in unit_skip_reasons:
                skip_reason = unit_skip_reasons[unit_id]
            elif unit_capture_stopped:
                skip_reason = unit_capture_stop_reason or "previous unit failed"
            else:
                skip_reason = "unit was not selected by the collector scope"
            payload["__skipped__"] = skip_reason
        started, finished = unit_times.get(unit_id, (None, None))
        source_as_of_date = None
        source_as_of_date_basis = None
        if unit_id == "fuyao.auction_final" and isinstance(out.get("auction_snapshot_meta"), dict):
            auction_meta = out["auction_snapshot_meta"]
            if auction_meta.get("source_data_date"):
                source_as_of_date = str(auction_meta["source_data_date"])
                source_as_of_date_basis = "response.auction_snapshot_meta.source_data_date"
        elif unit_id == "fuyao.dragon_tiger":
            market = out.get("market")
            response = market.get("dragon_tiger") if isinstance(market, dict) else None
            response_date = response.get("trade_date") if isinstance(response, dict) else None
            if response_date:
                try:
                    parsed_date = deps.parse_capture_date(str(response_date))
                except ValueError:
                    parsed_date = None
                if parsed_date is not None and parsed_date <= td:
                    source_as_of_date = parsed_date.isoformat()
                    source_as_of_date_basis = "response.trade_date"
        elif unit_id == "fuyao.short_term_benchmark" and benchmark_response_date == td.isoformat():
            source_as_of_date = benchmark_response_date
            source_as_of_date_basis = "response.data.date"
        unit_evidence[unit_id] = build_capture_unit_evidence(
            unit_id,
            payload,
            collector_started_at=started,
            collector_finished_at=finished,
            requested_data_date=td.isoformat(),
            market_phase=market_phase,
            collector_invoked=attempted,
            logical_call_count=unit_logical_calls.get(unit_id, 0),
            skip_reason=skip_reason,
            request_parameters=unit_parameters.get(unit_id),
            source_as_of_date=source_as_of_date,
            source_as_of_date_basis=source_as_of_date_basis,
        )
    if selected_units is None:
        for unit_id in all_units - requested_units:
            unit_evidence[unit_id] = build_capture_unit_evidence(
                unit_id,
                {"__skipped__": "context is disabled"},
                collector_started_at=None,
                collector_finished_at=None,
                requested_data_date=td.isoformat(),
                market_phase=market_phase,
                collector_invoked=False,
                skip_reason="context is disabled",
            )
    out["__capture_units__"] = unit_evidence
    return out


def collect_ftshare(pool: list, *, data_date: str = "", force_reprobe: bool = False) -> dict:
    """Keep legacy private-MCP captures visible without making requests."""
    del pool, data_date, force_reprobe
    return {
        "__unwired__": "deprecated",
        "registry_name": "FTShare",
        "reason": (
            "Retired: legacy FTShare private MCP captures are historical only; "
            "the public REST collector uses the separate ftshare_rest identity."
        ),
    }


def collect_ftshare_rest(pool: list, *, data_date: str = "", force_reprobe: bool = False) -> dict:
    """Capture the documented FTShare REST quote contract for the configured stock pool."""
    del force_reprobe
    from stock_common.sc_ftshare import FTShareRequestError, get_a_share_quote_snapshot

    codes = list(
        dict.fromkeys(
            str(item.get("code", "")).strip()
            for item in pool
            if isinstance(item, dict) and str(item.get("code", "")).strip()
        )
    )
    if not codes:
        return {
            "__skipped__": "stock pool is empty; no FTShare request was sent",
            "registry_name": "FTShare REST",
        }
    try:
        result = get_a_share_quote_snapshot(codes, data_date=data_date)
    except FTShareRequestError as exc:
        return {"__error__": str(exc), "registry_name": "FTShare REST"}
    result["registry_name"] = "FTShare REST"
    return result
