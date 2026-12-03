"""Bounded, date-qualified follow-up evidence for strategy candidates."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from core.research_report_data import Statement, financial_series, number, timestamp_ms
from core.tdx_client import tdx_get_tencent_closing_quotes
from stock_common.sc_kpl import get_kpl_limit_up_detail
from stock_common.sc_utils import _debug_log


def lookup_roes(codes: list[str], target: date) -> dict[str, float]:
    try:
        quotes = tdx_get_tencent_closing_quotes(codes, target)
    except Exception as exc:
        _debug_log(f"strategy ROE snapshot: {type(exc).__name__}")
        return {}
    return {
        code: value
        for code, row in quotes.items()
        if code in codes and (value := number(row.get("roe_deduct_ttm"))) is not None
    }


@dataclass(frozen=True)
class EarningsEvidence:
    income: Statement
    prior_income: Statement | None
    cashflow: Statement | None


def earnings_evidence(code: str, target: date) -> EarningsEvidence | None:
    try:
        income = financial_series("income", code, target, annual=False, limit=8)
    except Exception as exc:
        _debug_log(f"strategy income statement {code}: {type(exc).__name__}")
        return None
    if not income:
        return None
    period = max(income)
    current = income[period]
    prior = income.get(period.replace(year=period.year - 1))
    if prior is not None and prior.source != current.source:
        prior = None
    try:
        cashflow = financial_series("cashflow", code, target, annual=False, limit=8).get(period)
    except Exception as exc:
        _debug_log(f"strategy cash flow statement {code}: {type(exc).__name__}")
        cashflow = None
    return EarningsEvidence(current, prior, cashflow)


@dataclass(frozen=True)
class LimitEvidence:
    streak: int
    opened: bool


def limit_evidence(candidates: dict[str, int], target: date) -> dict[str, LimitEvidence]:
    """Query only needed ladder groups. Accept the event date from each KPL row."""
    evidence: dict[str, LimitEvidence] = {}
    conflicts: set[str] = set()
    for group in sorted({min(streak, 5) for streak in candidates.values() if streak > 0}):
        try:
            records = get_kpl_limit_up_detail(
                pid_type=group, date=target.isoformat(), capture_raw=True
            )
        except Exception as exc:
            _debug_log(f"strategy KPL ladder: {type(exc).__name__}")
            break
        if any("__error__" in row for row in records):
            break
        for row in records:
            code = str(row.get("code") or "")
            if code not in candidates or code in conflicts:
                continue
            seconds = number(row.get("zt_time"))
            moment = timestamp_ms(seconds * 1000) if seconds is not None else None
            columns = row.get("raw_columns")
            if moment is None or moment.date() != target or not isinstance(columns, dict):
                continue
            opened = number(columns.get("col_16"))
            streak = number(columns.get("col_15"))
            if opened not in (0, 1) or streak is None or streak <= 0 or not streak.is_integer():
                continue
            item = LimitEvidence(int(streak), opened == 1)
            if code in evidence and evidence[code] != item:
                del evidence[code]
                conflicts.add(code)
            else:
                evidence[code] = item
    return evidence
