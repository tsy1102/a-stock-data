"""Long horizon: annual profitability, cash generation, balance sheet and distributions."""

from datetime import date

from core.research_report_data import (
    Statement,
    announcements,
    cash_dividends,
    financial_series,
    period_indicators,
)
from stock_common.sc_research_report import (
    MISSING,
    ResearchDocument,
    ResearchReportRunner,
    ResearchRun,
    announcement_section,
    fmt,
    table,
    yuan_yi,
)


def _cash_after_capex(row: Statement) -> float | None:
    cfo, capex = row.values.get("cfo"), row.values.get("capex")
    return cfo - capex if cfo is not None and capex is not None and capex >= 0 else None


def _liability_ratio(row: Statement) -> float | None:
    assets, liabilities = row.values.get("assets"), row.values.get("liabilities")
    if assets is None or assets <= 0 or liabilities is None or liabilities < 0:
        return None
    return 100 * liabilities / assets


def _profit_consistency(income: dict[date, Statement], periods: list[date]) -> str:
    values = [
        income[period].values.get("profit") if period in income else None for period in periods
    ]
    observed = [value for value in values if value is not None]
    positives = sum(value > 0 for value in observed)
    return (
        f"{periods[-1].year}–{periods[0].year} 财年归母利润为正 {positives}/{len(observed)} 个可比年，缺失 {5-len(observed)} 年。"
        if observed
        else "年报归母利润缺失，无法评价连续性。"
    )


def build_report(code: str, run: ResearchRun) -> ResearchDocument:
    today = run.now.date()
    income = financial_series("income", code, today, annual=True, limit=5)
    cash = financial_series("cashflow", code, today, annual=True, limit=5)
    balance = financial_series("balance", code, today, annual=True, limit=5)
    dividends = cash_dividends(code, today)
    periods = [date(today.year - offset, 12, 31) for offset in range(1, 6)]
    summary = [_profit_consistency(income, periods)]
    recent = next(
        (period for period in periods if period in income or period in cash or period in balance),
        None,
    )
    if recent:
        c, b = cash.get(recent), balance.get(recent)
        cash_difference = _cash_after_capex(c) if c else None
        surplus = (
            fmt(cash_difference / 100_000_000, suffix=" 亿元")
            if cash_difference is not None
            else MISSING
        )
        debt = fmt(_liability_ratio(b), suffix="%") if b else MISSING
        summary.append(
            f"最近可用年报期末 {recent}。经营现金流减资本开支 {surplus}，资产负债率 {debt}。"
        )
        if recent in income:
            indicators = period_indicators(code, income[recent])
            if indicators:
                summary.append(
                    f"同花顺 {indicators.period} 年报毛利率 {fmt(indicators.values.get('gross_margin'), suffix='%')}，"
                    f"扣非加权 ROE {fmt(indicators.values.get('deducted_roe'), suffix='%')}。"
                )
    else:
        summary.append("未取得合格年报，现金创造和资产负债判断暂缓。")
    if dividends:
        day, amount = dividends[0]
        summary.append(f"最近查得现金分红除权除息日 {day}，税前 {fmt(amount, digits=4)} 元/股。")
    else:
        summary.append("本次无可展示的有效现金分红记录，分红连续性待核。")

    lines = ["## 年报利润与现金", ""]
    rows = []
    for period in periods:
        i, c = income.get(period), cash.get(period)
        rows.append(
            (
                str(period),
                yuan_yi(i.values.get("revenue") if i else None),
                yuan_yi(i.values.get("profit") if i else None),
                yuan_yi(i.values.get("operating_profit") if i else None),
                yuan_yi(i.values.get("research_expense") if i else None),
                fmt(i.values.get("eps") if i else None, digits=4),
                yuan_yi(c.values.get("cfo") if c else None),
                yuan_yi(c.values.get("capex") if c else None),
                yuan_yi(_cash_after_capex(c) if c else None),
                f"{i.source} {i.published}" if i else MISSING,
                f"{c.source} {c.published}" if c else MISSING,
            )
        )
    if recent:
        lines.extend(
            table(
                (
                    "财年末",
                    "营收（亿元）",
                    "归母净利润（亿元）",
                    "营业利润（亿元）",
                    "研发费用（亿元）",
                    "基本 EPS（元/股）",
                    "经营现金流（亿元）",
                    "购建支出（亿元）",
                    "经营现金流减购建支出（亿元）",
                    "利润表来源 / 标注日",
                    "现金流表来源 / 标注日",
                ),
                rows,
            )
        )
        lines.extend(
            [
                "",
                "来源标注日可能对应后续披露或重述。研发费用不等于全部研发投入。现金差额比较同一份现金流表的经营净流量和购建支付额。金融机构需按行业口径解读。",
            ]
        )
    else:
        lines.append("无日期合格的年度记录。")

    lines.extend(["", "## 资产负债", ""])
    if any(period in balance for period in periods):
        lines.extend(
            table(
                (
                    "财年末",
                    "来源标注日",
                    "资产（亿元）",
                    "负债（亿元）",
                    "资产负债率",
                    "货币资金（亿元）",
                    "来源",
                ),
                (
                    (
                        str(period),
                        str(row.published),
                        yuan_yi(row.values.get("assets")),
                        yuan_yi(row.values.get("liabilities")),
                        fmt(_liability_ratio(row), suffix="%"),
                        yuan_yi(row.values.get("cash")),
                        row.source,
                    )
                    for period in periods
                    if (row := balance.get(period)) is not None
                ),
            )
        )
    else:
        lines.append("资产负债表无合格记录。")

    lines.extend(["", "## 股东回报", ""])
    if dividends:
        lines.extend(
            table(
                ("除权除息日", "每股现金（元，税前）", "来源"),
                (
                    (str(day), fmt(amount, digits=4), "同花顺 Fuyao")
                    for day, amount in dividends[:8]
                ),
            )
        )
    else:
        lines.append(
            "Fuyao 分红证据不可用。" if dividends is None else "该次响应没有可展示的现金分红记录。"
        )
    lines.extend(
        [
            "",
            *announcement_section(
                announcements(
                    code,
                    today,
                    days=180,
                    keywords=[
                        "利润分配",
                        "权益分派",
                        "回购",
                        "减值",
                        "担保",
                        "审计意见",
                        "立案",
                        "退市风险",
                    ],
                ),
                180,
            ),
        ]
    )
    return ResearchDocument("长线企业质量", summary, lines)


if __name__ == "__main__":
    ResearchReportRunner("lng", "长线企业质量", build_report).run()
