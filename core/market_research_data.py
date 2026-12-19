"""One date-qualified equity universe for the strategy and market reports."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from datetime import date, datetime
from statistics import median
from typing import Any

from core.research_report_data import closing_limit_state, last_closed_day, number, parse_day
from core.tdx_client import tdx_get_tencent_closing_quotes
from core.zhb_client import is_industry_code
from stock_common.sc_datasource import (
    get_zhb_data_date,
    get_zhb_ipo_list,
    get_zhb_industry_map,
    get_zhb_local_stat_tables,
    get_zhb_market_snapshot,
    get_zhb_market_stat2_snapshot,
    get_zhb_report_names,
)
from stock_common.stock_calendar import is_trading_day, previous_trading_day

ZHB = "通达信 ZHB"
TENCENT = "腾讯收盘行情"
ZHB_REQUIRED_COVERAGE = 0.95
BOARD_PREFIXES = (
    (1, "沪市主板", ("600", "601", "603", "605")),
    (1, "科创板", ("688",)),
    (0, "深市主板", ("000", "001", "002", "003")),
    (0, "创业板", ("300", "301")),
    (2, "北交所", ("920",)),
)


@dataclass(frozen=True)
class MarketRow:
    code: str
    name: str
    board: str
    change_pct: float
    amount: float
    pe_ttm: float | None = None
    dividend_yield: float | None = None
    change_5k: float | None = None
    change_20k: float | None = None
    previous_amount: float | None = None
    limit_state: int | None = None
    streak: int | None = None
    industry: str = ""
    seal_amount: float | None = None
    listing_date: date | None = None


@dataclass(frozen=True)
class MarketSnapshot:
    target: date
    package_day: date | None
    universe_by_board: dict[str, int]
    source: str = ""
    rows: tuple[MarketRow, ...] = ()
    industry_names: dict[str, str] = field(default_factory=dict)
    diagnostics: tuple[str, ...] = ()

    @property
    def traded(self) -> tuple[MarketRow, ...]:
        return tuple(row for row in self.rows if row.amount > 0)


def _board(code: str, market: Any) -> str:
    if len(code) != 6 or not code.isascii() or not code.isdigit() or isinstance(market, bool):
        return ""
    return next(
        (
            name
            for flag, name, prefixes in BOARD_PREFIXES
            if market == flag and code.startswith(prefixes)
        ),
        "",
    )


def _nonnegative(value: Any) -> float | None:
    result = number(value)
    return result if result is not None and result >= 0 else None


def _amount(value: Any) -> float | None:
    result = _nonnegative(value)
    return number(result * 10_000) if result is not None else None


def _streak(value: Any) -> int | None:
    result = _nonnegative(value)
    return int(result) if result is not None and result.is_integer() else None


def _industry(row: dict[str, Any]) -> str:
    value = str(row.get("industry_code") or "")
    return value if value.isascii() and is_industry_code(value) else ""


def _closing_limit(row: dict[str, Any]) -> int | None:
    return closing_limit_state(row)


def _same_stat(row: dict[str, Any], code: str, market: Any, target: date) -> bool:
    return (
        row.get("code") == code
        and row.get("market") == market
        and parse_day(row.get("date")) == target
    )


def _listing_dates(target: date) -> dict[str, date]:
    """Use disclosed IPO listing dates only; subscription dates are not listing dates."""
    dates: dict[str, set[date]] = {}
    for row in get_zhb_ipo_list():
        code, day = row.get("code"), parse_day(row.get("listing_date"))
        if isinstance(code, str) and day is not None and day <= target:
            dates.setdefault(code, set()).add(day)
    return {code: next(iter(days)) for code, days in dates.items() if len(days) == 1}


def _zhb_rows(
    universe: dict[str, str],
    stats: dict[str, dict[str, Any]],
    activity: dict[str, dict[str, Any]],
    names: dict[str, str],
    target: date,
    listing_dates: dict[str, date] | None = None,
) -> tuple[MarketRow, ...]:
    rows = []
    for code, board in universe.items():
        stats_row = stats[code]
        activity_row = activity.get(code, {})
        market = stats_row.get("market")
        if not _same_stat(stats_row, code, market, target) or not _same_stat(
            activity_row, code, market, target
        ):
            continue
        change, amount = number(stats_row.get("change_pct")), _amount(activity_row.get("amount"))
        if change is None or amount is None:
            continue
        seal_wan = number(activity_row.get("zt_seal_amount"))
        rows.append(
            MarketRow(
                code,
                names.get(code, ""),
                board,
                change,
                amount,
                pe_ttm=number(stats_row.get("pe_ttm")),
                dividend_yield=number(stats_row.get("dividend_yield")),
                change_5k=number(stats_row.get("change_5k_bar")),
                change_20k=number(stats_row.get("change_20k_bar")),
                previous_amount=_amount(activity_row.get("amount_1d")),
                streak=_streak(stats_row.get("zt_lianban")),
                industry=_industry(activity_row),
                seal_amount=number(seal_wan * 10_000) if seal_wan is not None else None,
                listing_date=(listing_dates or {}).get(code),
            )
        )
    return tuple(rows)


def _tencent_rows(universe: dict[str, str], target: date) -> tuple[MarketRow, ...]:
    quotes = tdx_get_tencent_closing_quotes(list(universe), target)
    rows = []
    for code, board in universe.items():
        quote = quotes.get(code, {})
        change, amount = number(quote.get("change_pct")), _amount(quote.get("amount_wan"))
        if change is None or amount is None:
            continue
        rows.append(
            MarketRow(
                code,
                str(quote.get("name") or ""),
                board,
                change,
                amount,
                pe_ttm=number(quote.get("pe_ttm")),
                dividend_yield=number(quote.get("dividend_yield")),
                limit_state=_closing_limit(quote),
            )
        )
    return tuple(rows)


def load_market_snapshot(now: datetime) -> MarketSnapshot:
    target = last_closed_day(now)
    print(f"  核对 {target} 收盘证据与 ZHB 股票池", flush=True)
    package_day = parse_day(get_zhb_data_date())
    if package_day is None or package_day > target or not is_trading_day(package_day):
        return MarketSnapshot(
            target, package_day, {}, diagnostics=("无法确认合格的 ZHB 股票池日期。",)
        )
    if package_day != target:
        prior_session = previous_trading_day(target)
        if package_day != prior_session:
            return MarketSnapshot(
                target,
                package_day,
                {},
                diagnostics=(
                    f"ZHB 股票池日期 {package_day} 早于上一交易日 {prior_session}，"
                    "不使用旧股票范围生成全市场结果。",
                ),
            )
    stats = get_zhb_market_snapshot()
    activity = get_zhb_market_stat2_snapshot() if package_day == target else {}
    names = get_zhb_report_names() if package_day == target else {}
    listing_dates = _listing_dates(target) if package_day == target else {}
    if package_day == target:
        for row in get_zhb_ipo_list():
            code, name = row.get("code"), row.get("name")
            if code in listing_dates and isinstance(name, str) and name.strip():
                names[code] = name.strip()
    industry_names = get_zhb_industry_map() if activity else {}
    if parse_day(get_zhb_data_date()) != package_day:
        return MarketSnapshot(target, None, {}, diagnostics=("读取时 ZHB 数据包日期发生变化。",))

    universe = {
        code: board
        for code, row in sorted(stats.items())
        if row.get("code") == code and (board := _board(code, row.get("market")))
    }
    counts = dict(Counter(universe.values()))
    if not universe:
        return MarketSnapshot(
            target, package_day, counts, diagnostics=("ZHB 中没有可确认市场身份的股票。",)
        )

    zhb_rows = (
        _zhb_rows(universe, stats, activity, names, target, listing_dates) if activity else ()
    )
    if len(zhb_rows) / len(universe) >= ZHB_REQUIRED_COVERAGE:
        return MarketSnapshot(target, package_day, counts, ZHB, zhb_rows, industry_names)
    print(
        f"  ZHB 日期合格 {len(zhb_rows)}/{len(universe)}，通过限流入口核对腾讯收盘快照", flush=True
    )
    tencent_rows = _tencent_rows(universe, target)
    note: tuple[str, ...] = (f"本轮合格行 ZHB {len(zhb_rows)}，腾讯 {len(tencent_rows)}。",)
    if package_day != target:
        note += (f"腾讯行情仅覆盖上一交易日（{package_day}）的 ZHB 股票池范围。",)
    if zhb_rows and len(zhb_rows) >= len(tencent_rows):
        return MarketSnapshot(target, package_day, counts, ZHB, zhb_rows, industry_names, note)
    if tencent_rows:
        return MarketSnapshot(target, package_day, counts, TENCENT, tencent_rows, diagnostics=note)
    return MarketSnapshot(target, package_day, counts, diagnostics=note + ("无目标日的合格行情。",))


@dataclass(frozen=True)
class StrategyHistory:
    amount_medians: dict[str, float] = field(default_factory=dict)
    amount_days: tuple[date, ...] = ()
    prior_rows: tuple[MarketRow, ...] = ()


def load_strategy_history(snapshot: MarketSnapshot, days: int) -> StrategyHistory:
    """Reuse dated ZHB files to establish comparable turnover and prior PE cohorts."""
    if days < 1:
        raise ValueError("strategy history requires at least one trading day")
    if snapshot.source != ZHB or not snapshot.rows:
        return StrategyHistory()
    target_codes = {row.code: row.board for row in snapshot.traded}
    samples: dict[str, list[float]] = {code: [] for code in target_codes}
    covered = []
    prior_rows: tuple[MarketRow, ...] = ()
    day = snapshot.target
    for offset in range(days):
        day = previous_trading_day(day, include_current=False)
        stats, activity = get_zhb_local_stat_tables(day, with_valuation=offset == 0)
        if not activity:
            continue
        if offset == 0 and stats:
            universe = {
                code: board
                for code, row in stats.items()
                if (board := _board(code, row.get("market")))
            }
            prior_rows = _zhb_rows(universe, stats, activity, {}, day)
        has_qualified_amount = False
        for code, row in activity.items():
            market = row.get("market")
            if code not in samples or target_codes[code] != _board(code, market):
                continue
            amount = _amount(row.get("amount"))
            if amount is not None and _same_stat(row, code, market, day):
                has_qualified_amount = True
                if amount > 0:
                    samples[code].append(amount)
        if has_qualified_amount:
            covered.append(day)
    return StrategyHistory(
        {code: median(values) for code, values in samples.items() if len(values) == days},
        tuple(covered),
        prior_rows,
    )
