"""Close-based candidate screens and bounded research follow-up."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime
from statistics import median, quantiles

from core.market_research_data import (
    TENCENT,
    ZHB,
    MarketRow,
    MarketSnapshot,
    StrategyHistory,
    load_market_snapshot,
    load_strategy_history,
)
from core.strategy_research_data import (
    EarningsEvidence,
    LimitEvidence,
    RoeEvidence,
    earnings_evidence,
    limit_evidence,
    lookup_roes,
)
from stock_common.sc_research_report import (
    MISSING,
    MarketResearchRunner,
    ResearchDocument,
    fmt,
    table,
    text,
    yuan_yi,
)
from stock_common.stock_calendar import add_trading_days, recent_trading_dates

MIN_PEERS = 10
MAX_LIST_ROWS = 12
AMOUNT_DAYS = 5
AMPLIFICATION = 1.5
REVIEW_LIMIT = 4


@dataclass(frozen=True)
class Signal:
    row: MarketRow
    score: float
    basis: str
    detail: str = ""


@dataclass(frozen=True)
class Screen:
    name: str
    evaluated: int
    hits: list[Signal]


def _groups(rows: tuple[MarketRow, ...], field: str) -> dict[str, list[MarketRow]]:
    groups: dict[str, list[MarketRow]] = defaultdict(list)
    for row in rows:
        key = row.industry if field == "industry" else row.board
        if key:
            groups[key].append(row)
    return groups


def _risk(row: MarketRow) -> str:
    name = "".join(row.name.upper().split())
    if not name:
        return "简称缺失"
    if name.startswith(("XD", "XR", "DR")):
        name = name[2:]
    if name.startswith(("ST", "*ST", "SST", "S*ST", "退")) or "退市" in name:
        return "名称风险标记"
    return ""


def _rank(signals: list[Signal], *, lower_first: bool = False) -> list[Signal]:
    return sorted(
        signals,
        key=lambda signal: (signal.score if lower_first else -signal.score, signal.row.code),
    )


def _amount_screen(rows: tuple[MarketRow, ...], history: StrategyHistory) -> Screen:
    ratios = {
        row.code: row.amount / history.amount_medians[row.code]
        for row in rows
        if history.amount_medians.get(row.code, 0) > 0
    }
    by_board = _groups(rows, "board")
    liquid_floor = {
        board: quantiles([row.amount for row in peers], n=5, method="inclusive")[3]
        for board, peers in by_board.items()
        if len(peers) >= MIN_PEERS
    }
    board_ratios = {}
    for board, peers in by_board.items():
        values = [ratios[row.code] for row in peers if row.code in ratios]
        if len(values) >= MIN_PEERS:
            board_ratios[board] = median(values)
    eligible = [
        row
        for row in rows
        if row.board in board_ratios and row.board in liquid_floor and row.code in ratios
    ]
    hits = []
    for row in eligible:
        own = ratios[row.code]
        base = board_ratios[row.board]
        relative = own / base
        if (
            row.change_pct > 0
            and row.amount >= liquid_floor[row.board]
            and own >= AMPLIFICATION
            and relative >= AMPLIFICATION
        ):
            hits.append(
                Signal(row, relative, row.board, f"自身 {own:.2f} 倍 / 板块中位 {base:.2f} 倍")
            )
    return Screen("异常放量", len(eligible), _rank(hits))


def _trend_screen(rows: tuple[MarketRow, ...], target: date | None = None) -> Screen:
    if target is not None:
        first_required = recent_trading_dates(20, target)[-1]
        rows = tuple(
            row for row in rows if row.listing_date is None or row.listing_date <= first_required
        )
    peers = _groups(rows, "board")
    medians = {}
    for board, records in peers.items():
        values = [row.change_20k for row in records if row.change_20k is not None]
        if len(values) >= MIN_PEERS:
            medians[board] = median(values)
    eligible = [
        row
        for row in rows
        if row.board in medians and row.change_5k is not None and row.change_20k is not None
    ]
    hits = []
    for row in eligible:
        assert row.change_20k is not None and row.change_5k is not None
        excess = row.change_20k - medians[row.board]
        if row.change_5k > 0 and row.change_20k > 0 and excess > 0:
            hits.append(
                Signal(
                    row,
                    excess,
                    row.board,
                    f"5 根 {row.change_5k:.2f}% / 20 根 {row.change_20k:.2f}% / 板块 {medians[row.board]:.2f}%",
                )
            )
    return Screen("相对趋势", len(eligible), _rank(hits))


def _valuation(rows: tuple[MarketRow, ...]) -> dict[str, Signal]:
    eligible = tuple(
        row for row in rows if row.amount > 0 and row.pe_ttm is not None and row.pe_ttm > 0
    )

    def baselines(level: str) -> dict[str, float]:
        result = {}
        for key, peers in _groups(eligible, level).items():
            values = [row.pe_ttm for row in peers if row.pe_ttm is not None]
            if len(values) >= MIN_PEERS:
                result[key] = median(values)
        return result

    industries, boards = baselines("industry"), baselines("board")
    signals = {}
    for row in eligible:
        assert row.pe_ttm is not None
        if row.industry in industries:
            basis, reference = f"行业 {row.industry}", industries[row.industry]
        elif row.board in boards:
            basis, reference = f"板块 {row.board}", boards[row.board]
        else:
            continue
        signals[row.code] = Signal(row, row.pe_ttm / reference, basis, f"基准 PE {reference:.2f}")
    return signals


@dataclass(frozen=True)
class ValueScreen:
    screen: Screen
    displayed: list[Signal]
    exited: list[Signal]
    basis_note: str


def _value_screen(snapshot: MarketSnapshot, history: StrategyHistory) -> ValueScreen:
    current = _valuation(snapshot.traded)
    hits = _rank([signal for signal in current.values() if signal.score <= 1], lower_first=True)
    prior = _valuation(history.prior_rows) if snapshot.source == ZHB else {}
    comparable = {
        code for code in current.keys() & prior.keys() if current[code].basis == prior[code].basis
    }
    entered = [
        signal
        for signal in hits
        if signal.row.code in comparable and prior[signal.row.code].score > 1
    ]
    exited = _rank(
        [current[code] for code in comparable if prior[code].score <= 1 < current[code].score]
    )
    if not comparable:
        displayed = hits
        note = "缺少前一交易日同口径记录。本轮显示估值观察榜，无法确认进出。"
    else:
        try:
            next_trading_day = add_trading_days(snapshot.target, 1)
        except NotImplementedError:
            displayed = entered
            display_note = "交易日历未覆盖下一交易日，无法判定本周最后一个交易日；仅展示新增项。"
        else:
            weekly = next_trading_day.isocalendar()[:2] != snapshot.target.isocalendar()[:2]
            displayed = hits if weekly else entered
            display_note = "本周最后一个交易日展示估值观察榜。" if weekly else "日常只展示新增项。"
        note = (
            f"前一交易日同口径可比 {len(comparable)} 只，估值条件新增 {len(entered)} 只、退出 {len(exited)} 只。"
            + display_note
        )
    return ValueScreen(Screen("相对估值", len(current), hits), displayed, exited, note)


def _named(signals: list[Signal]) -> list[Signal]:
    return [signal for signal in signals if not _risk(signal.row)]


def _limit_candidates(amount: Screen, trend: Screen) -> list[MarketRow]:
    distinct: dict[str, MarketRow] = {}
    for screen in (amount, trend):
        for signal in _named(screen.hits)[:MAX_LIST_ROWS]:
            row = signal.row
            if row.streak is not None and row.streak > 0:
                distinct.setdefault(row.code, row)
    return list(distinct.values())[:REVIEW_LIMIT]


def _signal_rows(
    signals: list[Signal], unit: str, roes: dict[str, RoeEvidence] | None = None
) -> list[str]:
    headers: tuple[str, ...] = (
        "代码",
        "简称",
        "当日涨跌",
        "成交额（亿元）",
        "比较范围",
        "指标",
        "依据",
    )
    entries: list[tuple[str, ...]] = [
        (
            s.row.code,
            text(s.row.name),
            fmt(s.row.change_pct, suffix="%"),
            yuan_yi(s.row.amount),
            s.basis,
            fmt(s.score, suffix=unit),
            s.detail,
        )
        for s in signals[:MAX_LIST_ROWS]
    ]
    if roes is not None:
        headers += ("PE（TTM）", "来源股息率", "Fuyao 扣非加权 ROE（报告期）", "ROE 状态")
        with_quality: list[tuple[str, ...]] = []
        for row, signal in zip(entries, signals):
            roe = roes.get(signal.row.code)
            with_quality.append(
                row
                + (
                    fmt(signal.row.pe_ttm),
                    fmt(signal.row.dividend_yield, suffix="%"),
                    f"{fmt(roe.value, suffix='%')}（{roe.period}）" if roe else MISSING,
                    "ROE 待核" if roe is None else "正 ROE" if roe.value > 0 else "ROE 非正",
                )
            )
        entries = with_quality
    return table(headers, entries)


def _fundamentals_lines(
    signals: list[Signal], reviews: dict[str, EarningsEvidence | None]
) -> list[str]:
    lines = ["## 业绩兑现", "", "复核已披露利润表、上年同报告期和同报告期经营现金流。"]
    rows = []
    for signal in signals:
        code = signal.row.code
        item = reviews.get(code)
        if item is None:
            rows.append(
                (code, MISSING, MISSING, MISSING, MISSING, MISSING, MISSING, "报表证据待核")
            )
            continue
        income, prior, cashflow = item.income, item.prior_income, item.cashflow
        revenue = income.values.get("revenue")
        profit = income.values.get("profit")
        old_revenue = prior.values.get("revenue") if prior else None
        old_profit = prior.values.get("profit") if prior else None
        cfo = cashflow.values.get("cfo") if cashflow else None
        if (
            revenue is None
            or profit is None
            or old_revenue is None
            or old_profit is None
            or cfo is None
        ):
            result = "同比或现金流证据不全"
        elif revenue > old_revenue and profit > max(old_profit, 0) and cfo > 0:
            result = "营收与归母利润同比增加，经营现金流为正"
        else:
            result = "未同时满足兑现条件"
        rows.append(
            (
                code,
                str(income.period),
                f"{income.published} {income.source}"
                + (f" / {cashflow.published} {cashflow.source}" if cashflow else ""),
                f"{yuan_yi(revenue)} / {yuan_yi(old_revenue)}",
                f"{yuan_yi(profit)} / {yuan_yi(old_profit)}",
                f"{yuan_yi(income.values.get('operating_profit'))} / "
                f"{yuan_yi(prior.values.get('operating_profit') if prior else None)}",
                yuan_yi(cfo),
                result,
            )
        )
    return lines + (
        [
            "",
            *table(
                (
                    "代码",
                    "报告期",
                    "利润表 / 现金流表标注日及来源",
                    "营业收入本期 / 同期（亿元）",
                    "归母利润本期 / 同期（亿元）",
                    "营业利润本期 / 同期（亿元）",
                    "经营现金流（亿元）",
                    "复核",
                ),
                rows,
            ),
        ]
        if rows
        else ["", "本轮无待复核的估值候选。"]
    )


def _limit_lines(rows: list[MarketRow], reviews: dict[str, LimitEvidence]) -> list[str]:
    lines = ["## 连板质量", "", "只复核已有目标日 ZHB 连板证据的短线候选。"]
    if not rows:
        return lines + ["", "本轮无满足条件的连板复核候选。"]
    return lines + [
        "",
        *table(
            (
                "代码",
                "ZHB 连板",
                "ZHB 封单额（亿元）",
                "封单 / 当日成交额",
                "KPL 连板",
                "KPL 当日曾炸板",
                "连板复核",
            ),
            (
                (
                    row.code,
                    str(row.streak),
                    yuan_yi(row.seal_amount),
                    (
                        fmt(100 * row.seal_amount / row.amount, suffix="%")
                        if row.seal_amount is not None and row.seal_amount >= 0
                        else MISSING
                    ),
                    str(check.streak) if (check := reviews.get(row.code)) is not None else MISSING,
                    ("是" if check.opened else "否") if check else MISSING,
                    (
                        ("一致" if check.streak == row.streak else "两源计数有差异")
                        if check
                        else "KPL 日期或字段待核"
                    ),
                )
                for row in rows
            ),
        ),
    ]


def render_strategy_report(
    snapshot: MarketSnapshot, history: StrategyHistory | None = None, *, follow_up: bool = False
) -> ResearchDocument:
    history = history or StrategyHistory()
    rows = snapshot.traded
    amount, trend, value = (
        _amount_screen(rows, history),
        _trend_screen(rows, snapshot.target),
        _value_screen(snapshot, history),
    )
    screens = (amount, trend, value.screen)
    lines = [
        "## 筛选覆盖",
        "",
        f"数值底池覆盖 {len(rows)} 只正成交额股票。简称只用于分列风险，已识别风险标记触发后排除出展示名单。初始观察阈值用于留存回放。",
        "",
        *table(
            ("条件", "数值可评价", "数值命中", "简称无风险标记", "简称缺失", "触发风险标记"),
            (
                (
                    screen.name,
                    str(screen.evaluated) if screen.evaluated else "未评价",
                    str(len(screen.hits)),
                    str(len(_named(screen.hits))),
                    str(sum(_risk(s.row) == "简称缺失" for s in screen.hits)),
                    str(sum(_risk(s.row) == "名称风险标记" for s in screen.hits)),
                )
                for screen in screens
            ),
        ),
        "",
    ]
    daily_value = _named(value.displayed)[:MAX_LIST_ROWS]
    roe: dict[str, RoeEvidence] = {}
    if follow_up and daily_value:
        print(f"  复核 {len(daily_value)} 只估值候选的已披露扣非加权 ROE", flush=True)
        roe = lookup_roes([s.row.code for s in daily_value], snapshot.target)
    for screen, signals, method, unit, roes in (
        (
            amount,
            _named(amount.hits),
            f"个股基准为前 {AMOUNT_DAYS} 个连续交易日的正成交额中位数。个股放量倍数与板块校正后倍数均须达到 {AMPLIFICATION:g} 倍，当日上涨且成交额达到板块第 80 百分位。有日期合格成交额的前序交易日 {len(history.amount_days)}/{AMOUNT_DAYS}。",
            " 倍",
            None,
        ),
        (
            trend,
            _named(trend.hits),
            "近 5 根、20 根 K 线涨幅均为正，按 20 根 K 线涨幅超过板块中位数的幅度排序。"
            "已知上市日期不足 20 个交易日的股票排除；上市日期未知时采用来源的周期读数。",
            " 个百分点",
            None,
        ),
        (
            value.screen,
            daily_value,
            "正 PE 不高于所在行业或交易板块的正 PE 中位数。股息率和扣非加权 ROE 单列，低估值不足以确认企业质量。"
            + value.basis_note,
            " 倍",
            roe,
        ),
    ):
        lines.extend([f"## {screen.name}", "", method, ""])
        if signals:
            lines.extend(_signal_rows(signals, unit, roes))
        elif not screen.evaluated:
            lines.append("本轮未评价：没有足够的可评价样本或可比基准。")
        else:
            lines.append("本轮无可展示的命中项。")
        lines.append("")
    exited = _named(value.exited)
    if exited:
        lines.extend(["## 估值观察退出", "", *_signal_rows(exited, " 倍"), ""])
    lines.extend(["## 风险待核", "", "每组展示最多 12 只简称缺失的数值命中项。", ""])
    pending = [
        (screen.name, signal.row.code, signal.basis, signal.detail)
        for screen in screens
        for signal in [s for s in screen.hits if _risk(s.row) == "简称缺失"][:MAX_LIST_ROWS]
    ]
    if pending:
        lines.extend(table(("条件", "代码", "比较范围", "依据"), pending))
    else:
        lines.append("本轮无可展示的简称缺失命中项。")
    fundamentals = daily_value[:REVIEW_LIMIT]
    limits = _limit_candidates(amount, trend)
    earnings = {}
    if follow_up:
        for signal in fundamentals:
            print(f"  复核 {signal.row.code} 已披露业绩", flush=True)
            earnings[signal.row.code] = earnings_evidence(signal.row.code, snapshot.target)
    limit_rows = {row.code: row.streak for row in limits if row.streak is not None}
    ladder = limit_evidence(limit_rows, snapshot.target) if follow_up and limit_rows else {}
    lines.extend(
        ["", *_fundamentals_lines(fundamentals, earnings), "", *_limit_lines(limits, ladder)]
    )
    summary = [
        f"目标收盘日 {snapshot.target}。行情来源 {snapshot.source or '未取得'}，ZHB 股票池日期 {snapshot.package_day or '未确认'}。",
        f"池内 {sum(snapshot.universe_by_board.values())} 只，行情合格 {len(snapshot.rows)} 只，数值底池 {len(rows)} 只。",
        f"异常放量 {len(amount.hits)}、相对趋势 {len(trend.hits)}、估值初筛 {len(value.screen.hits)} 只。风险待核单列。",
        *snapshot.diagnostics,
    ]
    if snapshot.source == TENCENT:
        summary.append("腾讯收盘模式可做估值初筛。ZHB 历史及趋势条件需要同口径来源日期证据。")
    return ResearchDocument("全市场策略观察", summary, lines)


def build_report(now: datetime) -> ResearchDocument:
    snapshot = load_market_snapshot(now)
    return render_strategy_report(
        snapshot, load_strategy_history(snapshot, AMOUNT_DAYS), follow_up=True
    )


if __name__ == "__main__":
    MarketResearchRunner("val", "全市场策略观察", build_report).run()
