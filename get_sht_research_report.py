"""Short horizon: completed trading session, liquidity, limit state and catalysts."""

from datetime import datetime
from statistics import median

from core.research_report_data import (
    announcements,
    closed_anomalies,
    daily_bars,
    last_closed_day,
    zhb_limit_state,
)
from stock_common.sc_research_report import (
    MISSING,
    ResearchDocument,
    ResearchReportRunner,
    ResearchRun,
    announcement_section,
    fmt,
    table,
    text,
    yuan_yi,
)
from stock_common.stock_calendar import previous_trading_day, recent_trading_dates


def prepare(codes: list[str], now: datetime) -> ResearchRun:
    return ResearchRun(now, closed_anomalies(codes, last_closed_day(now), now))


def build_report(code: str, run: ResearchRun) -> ResearchDocument:
    cutoff = last_closed_day(run.now)
    bars = {bar.day: bar for bar in daily_bars(code, cutoff)}
    current = bars.get(cutoff)
    previous = bars.get(previous_trading_day(cutoff, include_current=False))
    dates = recent_trading_dates(21, cutoff)[1:]
    amounts = [bars[day].amount for day in dates if day in bars]
    positive = [value for value in amounts if value is not None and value > 0]
    rel_amount = (
        current.amount / median(positive)
        if current and current.amount is not None and len(positive) == len(dates)
        else None
    )
    change = (current.close / previous.close - 1) * 100 if current and previous else None
    gap = (current.open / previous.close - 1) * 100 if current and previous else None
    range_position = (
        (current.close - current.low) / (current.high - current.low) * 100
        if current and current.high > current.low
        else None
    )
    latest = max(bars, default=None)
    limit = zhb_limit_state(code, cutoff)
    summary: list[str] = []
    if current is None:
        summary.append(
            f"{cutoff} 收盘价未核实。最近可用日 K 为 {latest or '无'}，暂缓收盘结构判断。"
        )
    else:
        summary.append(
            f"{cutoff} 收于 {fmt(current.close)} 元，收盘价较上一交易日变动 {fmt(change, suffix='%')}。"
        )
    if rel_amount is not None:
        summary.append(f"成交额为此前 20 个完整交易日中位数的 {fmt(rel_amount)} 倍。")
    else:
        summary.append("当日或基准窗口成交额缺失，量能比较暂缓。")
    if limit.streak is not None:
        summary.append(f"目标数据日 ZHB 连板数 {limit.streak}。")
    elif limit.day != cutoff:
        summary.append(f"ZHB 数据日 {limit.day or '未确认'}，目标日的连板与封单状态待核。")

    lines = [
        "## 收盘与成交",
        "",
        f"目标收盘日 {cutoff}。来源为通达信未复权日 K。除权除息会影响相邻价格变化。",
        "",
        *table(
            ("指标", "目标日读数"),
            (
                (
                    "开 / 高 / 低 / 收（元）",
                    (
                        " / ".join(
                            fmt(x) for x in (current.open, current.high, current.low, current.close)
                        )
                        if current
                        else MISSING
                    ),
                ),
                ("开盘价较昨收", fmt(gap, suffix="%")),
                ("收盘价较昨收", fmt(change, suffix="%")),
                ("收盘在日内区间的位置", fmt(range_position, suffix="%")),
                ("成交额（亿元）", yuan_yi(current.amount if current else None)),
                (
                    f"成交额 / 前 20 日中位数（有效基准 {len(positive)}/20）",
                    fmt(rel_amount, suffix=" 倍"),
                ),
            ),
        ),
        "",
        "## 连板、封单与异动",
        "",
        f"- ZHB 包数据日 {limit.day or '未确认'}。连板 {limit.streak if limit.streak is not None else MISSING}，"
        f"涨跌停封单额 {fmt(limit.seal_wan, suffix=' 万元')}（涨停正、跌停负）。",
    ]
    evidence = run.anomalies.get(code)
    if evidence and evidence.observed_at:
        lines.append(f"- Fuyao 异动快照 {evidence.observed_at:%Y-%m-%d %H:%M:%S}。解读由来源提供。")
        if not evidence.labels:
            lines.append("- 此次合格快照未返回该股异动记录。")
        for label, analysis in evidence.labels[:5]:
            lines.append(f"  - **{text(label, 80)}** {text(analysis)}")
    else:
        lines.append(f"- Fuyao 异动待核。{evidence.gap if evidence else '本轮无响应证据'}。")
    lines.extend(
        [
            "",
            *announcement_section(
                announcements(
                    code,
                    run.now.date(),
                    days=7,
                    keywords=["异动", "停牌", "复牌", "风险提示", "立案"],
                ),
                7,
            ),
        ]
    )
    return ResearchDocument(f"{text(limit.name, 40)} 短线复盘".strip(), summary, lines)


if __name__ == "__main__":
    ResearchReportRunner("sht", "短线复盘", build_report, prepare).run()
