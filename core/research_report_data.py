"""Date and source boundaries for the three individual-stock research reports."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from typing import Any, Literal

from core.tdx_client import tdx_get_security_bars, tdx_get_tencent_closing_quotes
from stock_common.enrich_helpers import cninfo_announcement_pdf_markdown
from stock_common.sc_datasource import get_sina_financial_report_raw, get_strategic_announcements
from stock_common.sc_datasource import (
    get_zhb_data_date,
    get_zhb_single_stock_data,
    get_zhb_stock_name,
)
from stock_common.sc_fuyao import (
    fuyao_to_thscode,
    get_fuyao_adjustment_factors,
    get_fuyao_anomaly_snapshot,
    get_fuyao_financials,
    is_fuyao_enabled,
)
from stock_common.stock_calendar import is_trading_day, previous_trading_day

SHANGHAI = timezone(timedelta(hours=8))
StatementKind = Literal["income", "cashflow", "balance"]


def number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        return None
    try:
        result = float(value)
    except (ValueError, OverflowError):
        return None
    return result if math.isfinite(result) else None


def parse_day(value: Any) -> date | None:
    text = str(value)
    if not re.fullmatch(r"\d{8}|\d{4}-\d{2}-\d{2}", text, re.ASCII):
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


def timestamp_ms(value: Any) -> datetime | None:
    numeric = number(value)
    if numeric is None or numeric < 1_000_000_000_000 or not numeric.is_integer():
        return None
    try:
        return datetime.fromtimestamp(numeric / 1_000, SHANGHAI)
    except (OverflowError, OSError, ValueError):
        return None


def last_closed_day(now: datetime) -> date:
    local = now.astimezone(SHANGHAI)
    return previous_trading_day(local.date(), include_current=local.time() >= time(15))


def report_stock_names(codes: list[str], cutoff: date) -> dict[str, str]:
    """Prefer dated closing names and mark local fallback names as unverified."""
    try:
        quotes = tdx_get_tencent_closing_quotes(codes, cutoff)
    except Exception:
        quotes = {}
    names = {}
    for code in codes:
        name = quotes.get(code, {}).get("name")
        clean = "".join(name.split()) if isinstance(name, str) else ""
        if not clean:
            local = "".join(get_zhb_stock_name(code).split())
            clean = f"{local}（简称待核）" if local else ""
        names[code] = clean
    return names


def closing_limit_state(row: dict[str, Any]) -> int | None:
    """Compare a dated closing quote with its own valid price limits."""
    price, upper, lower = (number(row.get(key)) for key in ("price", "limit_up", "limit_down"))
    if (
        price is None
        or upper is None
        or lower is None
        or lower <= 0
        or not lower <= price <= upper
        or lower == upper
    ):
        return None
    return 1 if price == upper else -1 if price == lower else 0


@dataclass(frozen=True)
class Bar:
    day: date
    open: float
    high: float
    low: float
    close: float
    amount: float | None


def daily_bars(code: str, cutoff: date) -> list[Bar]:
    keys, rows = tdx_get_security_bars(code, count=25, closed_through=cutoff)
    by_day: dict[date, Bar] = {}
    rejected: set[date] = set()
    for row in rows:
        values = dict(zip(keys, row))
        day = parse_day(values.get("time"))
        if day is None or day > cutoff or day in rejected or not is_trading_day(day):
            continue
        opening = number(values.get("open"))
        high = number(values.get("high"))
        low = number(values.get("low"))
        close = number(values.get("close"))
        if (
            opening is None
            or high is None
            or low is None
            or close is None
            or low <= 0
            or low > min(opening, close)
            or high < max(opening, close)
        ):
            continue
        amount = number(values.get("amount"))
        bar = Bar(
            day, opening, high, low, close, amount if amount is not None and amount >= 0 else None
        )
        previous = by_day.get(day)
        if previous is not None and previous != bar:
            del by_day[day]
            rejected.add(day)
        else:
            by_day[day] = bar
    return sorted(by_day.values(), key=lambda bar: bar.day)


@dataclass(frozen=True)
class LimitState:
    day: date | None
    name: str
    streak: int | None
    seal_wan: float | None


def zhb_limit_state(code: str, cutoff: date) -> LimitState:
    before = parse_day(get_zhb_data_date())
    if before != cutoff:
        return LimitState(before, "", None, None)
    row = get_zhb_single_stock_data(code) or {}
    after = parse_day(get_zhb_data_date())
    if before != after or (row.get("date") and parse_day(row["date"]) != cutoff):
        return LimitState(None, "", None, None)
    streak = number(row.get("zt_lianban"))
    count = int(streak) if streak is not None and streak >= 0 and streak.is_integer() else None
    return LimitState(after, str(row.get("name") or ""), count, number(row.get("zt_seal_amount")))


@dataclass(frozen=True)
class AnomalyEvidence:
    observed_at: datetime | None
    labels: tuple[tuple[str, str], ...] = ()
    gap: str = ""


def closed_anomalies(codes: list[str], cutoff: date, now: datetime) -> dict[str, AnomalyEvidence]:
    if cutoff != now.astimezone(SHANGHAI).date():
        return dict.fromkeys(
            codes, AnomalyEvidence(None, gap="该接口只查当日，目标收盘日早于运行日")
        )
    if not is_fuyao_enabled():
        return dict.fromkeys(codes, AnomalyEvidence(None, gap="Fuyao 未配置或不可用"))

    result: dict[str, AnomalyEvidence] = {}
    for start in range(0, len(codes), 50):
        batch = codes[start : start + 50]
        payload = get_fuyao_anomaly_snapshot(batch)
        observed = timestamp_ms((payload or {}).get("timestamp"))
        if payload is None or observed is None or observed.date() != cutoff:
            result.update(dict.fromkeys(batch, AnomalyEvidence(None, gap="未取得目标日的异动响应")))
            continue
        if observed > datetime.now(SHANGHAI):
            result.update(dict.fromkeys(batch, AnomalyEvidence(None, gap="来源时间晚于接收时间")))
            continue
        identities = {fuyao_to_thscode(code): code for code in batch}
        grouped: dict[str, set[tuple[str, str]]] = {code: set() for code in batch}
        invalid = False
        for item in payload["item"]:
            identity = item.get("thscode") if isinstance(item, dict) else None
            if not isinstance(identity, str) or identity not in identities:
                invalid = True
                break
            label, analysis = item.get("tag_name"), item.get("analysis_content")
            if not isinstance(label, str) or not label.strip():
                invalid = True
                break
            grouped[identities[identity]].add(
                (label.strip(), analysis.strip() if isinstance(analysis, str) else "")
            )
        if invalid:
            result.update(
                dict.fromkeys(batch, AnomalyEvidence(None, gap="响应记录缺少有效个股身份或标签"))
            )
        else:
            result.update(
                (code, AnomalyEvidence(observed, tuple(sorted(labels))))
                for code, labels in grouped.items()
            )
    return result


@dataclass(frozen=True)
class Statement:
    period: date
    published: date
    source: str
    values: dict[str, float]


FUYAO_FIELDS: dict[StatementKind, dict[str, str]] = {
    "income": {
        "revenue": "operating_income",
        "profit": "parent_holder_net_profit",
        "eps": "basic_eps",
    },
    "cashflow": {"cfo": "act_cash_flow_net", "capex": "pay_fixed_assets_etc_cash"},
    "balance": {"assets": "assets_total", "liabilities": "total_debt", "cash": "cash"},
}

SINA_FIELDS: dict[StatementKind, tuple[str, dict[str, tuple[str, str]]]] = {
    "income": (
        "lrb",
        {
            "revenue": ("BIZINCO", "营业收入"),
            "profit": ("PARENETP", "归属于母公司所有者的净利润"),
            "eps": ("BASICEPS", "基本每股收益"),
        },
    ),
    "cashflow": (
        "llb",
        {
            "cfo": ("MANANETR", "经营活动产生的现金流量净额"),
            "capex": ("ACQUASSETCASH", "购建固定资产、无形资产和其他长期资产所支付的现金"),
        },
    ),
    "balance": (
        "fzb",
        {
            "assets": ("TOTASSET", "资产总计"),
            "liabilities": ("TOTLIAB", "负债合计"),
            "cash": ("CURFDS", "货币资金"),
        },
    ),
}


def _eligible_period(
    period: date | None, published: date | None, today: date, annual: bool
) -> bool:
    if period is None or published is None or not period < published <= today:
        return False
    quarters = {(3, 31), (6, 30), (9, 30), (12, 31)}
    return (period.month, period.day) in ({(12, 31)} if annual else quarters)


def _latest_statements(rows: list[Statement], limit: int) -> dict[date, Statement]:
    grouped: dict[date, list[Statement]] = {}
    for row in rows:
        grouped.setdefault(row.period, []).append(row)
    result: dict[date, Statement] = {}
    for period, versions in sorted(grouped.items(), reverse=True):
        if len(result) >= limit:
            break
        last_date = max(row.published for row in versions)
        latest = [row for row in versions if row.published == last_date]
        if latest[0].values and all(row == latest[0] for row in latest):
            result[period] = latest[0]
    return result


def _fuyao_statements(
    kind: StatementKind, code: str, today: date, annual: bool, limit: int
) -> dict[date, Statement]:
    period_kind = "annual" if annual else "quarterly"
    rows = get_fuyao_financials(kind, code, limit=limit, period=period_kind)
    records = []
    for row in rows:
        if not isinstance(row, dict) or row.get("currency") != "CNY":
            continue
        if (
            row.get("ticker") != code
            or row.get("thscode") != fuyao_to_thscode(code)
            or row.get("period") != period_kind
        ):
            continue
        end = timestamp_ms(row.get("period_end_ms"))
        filed = timestamp_ms(row.get("report_date_ms"))
        if end is None or filed is None or end.time() != time.min:
            continue
        period, published = end.date(), filed.date()
        if not _eligible_period(period, published, today, annual):
            continue
        values = {
            metric: value
            for metric, key in FUYAO_FIELDS[kind].items()
            if (value := number(row.get(key))) is not None
        }
        records.append(Statement(period, published, "同花顺 Fuyao", values))
    return _latest_statements(records, limit)


def _sina_statements(
    kind: StatementKind, code: str, today: date, annual: bool, limit: int
) -> dict[date, Statement]:
    category, fields = SINA_FIELDS[kind]
    payload = get_sina_financial_report_raw(
        code, category, num_periods=limit * 4 if annual else limit
    )
    report_list = (payload or {}).get("report_list")
    if not isinstance(report_list, dict):
        return {}
    records = []
    for key, row in report_list.items():
        if (
            not isinstance(row, dict)
            or row.get("rCurrency") != "CNY"
            or row.get("rType") != "合并期末"
            or row.get("data_source") != "定期报告"
        ):
            continue
        period, published = parse_day(key), parse_day(row.get("publish_date"))
        if (
            period is None
            or published is None
            or not _eligible_period(period, published, today, annual)
        ):
            continue
        data = row.get("data")
        if not isinstance(data, list):
            continue
        items: dict[tuple[str, str], set[float | None]] = {}
        for item in data:
            if not isinstance(item, dict) or item.get("item_source") != category:
                continue
            identity = (str(item.get("item_field")), str(item.get("item_title")))
            items.setdefault(identity, set()).add(number(item.get("item_value")))
        values = {}
        for metric, identity in fields.items():
            candidates = items.get(identity, set()) - {None}
            if metric == "capex":
                alternate = ("ACQUASSETCASH", "购建固定资产、无形资产和其他长期资产支付的现金")
                candidates |= items.get(alternate, set()) - {None}
            if len(candidates) == 1:
                value = next(iter(candidates))
                if value is not None:
                    values[metric] = value
        records.append(Statement(period, published, "新浪合并财报", values))
    return _latest_statements(records, limit)


def financial_series(
    kind: StatementKind, code: str, today: date, *, annual: bool, limit: int
) -> dict[date, Statement]:
    if is_fuyao_enabled():
        rows = _fuyao_statements(kind, code, today, annual, limit)
        expected_metrics = set(FUYAO_FIELDS[kind])
        if rows and all(expected_metrics <= set(row.values) for row in rows.values()):
            return rows
    return _sina_statements(kind, code, today, annual, limit)


@dataclass(frozen=True)
class Announcement:
    day: date
    title: str
    pdf: str


class AnnouncementCollection(list[Announcement]):
    """List-compatible announcement results with explicit retrieval coverage."""

    def __init__(self, rows: list[Announcement], coverage: dict[str, Any]):
        super().__init__(rows)
        self.coverage = coverage


def announcements(
    code: str, today: date, *, days: int, keywords: list[str]
) -> AnnouncementCollection:
    result = get_strategic_announcements(
        code, page_size=30, days=days, keywords=keywords, with_coverage=True
    )
    if isinstance(result, dict):
        rows = result.get("rows", [])
        coverage = result.get("coverage", {})
    else:
        rows = result
        coverage = {}
    by_key: dict[tuple[date, str], Announcement] = {}
    for row in rows:
        day = parse_day(row.get("date"))
        title = " ".join(str(row.get("title") or "").split())
        if day is None or not today - timedelta(days=days - 1) <= day <= today or not title:
            continue
        pdf = cninfo_announcement_pdf_markdown(row)
        key = day, title
        if pdf or key not in by_key:
            by_key[key] = Announcement(day, title, pdf)
    ordered = sorted(by_key.values(), key=lambda item: (item.day, item.title), reverse=True)
    return AnnouncementCollection(ordered, coverage if isinstance(coverage, dict) else {})


def cash_dividends(code: str, today: date) -> list[tuple[date, float]] | None:
    if not is_fuyao_enabled():
        return None
    rows = get_fuyao_adjustment_factors(code)
    if not rows:  # This adapter merges truly empty and unavailable responses.
        return None
    by_day: dict[date, set[float]] = {}
    for row in rows:
        if not isinstance(row, dict) or row.get("ticker") != code:
            continue
        observed = timestamp_ms(row.get("ex_date_ms"))
        per_share = number(row.get("dividend_per_share"))
        if (
            observed is not None
            and observed.time() == time.min
            and observed.date() <= today
            and per_share is not None
            and per_share > 0
        ):
            by_day.setdefault(observed.date(), set()).add(per_share)
    return [
        (day, next(iter(values)))
        for day, values in sorted(by_day.items(), reverse=True)
        if len(values) == 1
    ]
