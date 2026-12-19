"""Medium horizon: earnings delivery, comparisons and dated issuer events."""

from datetime import date

from core.research_report_data import Statement, announcements, financial_series, period_indicators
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


def _yoy(current: Statement, prior: Statement | None, key: str) -> str:
    value = current.values.get(key)
    baseline = prior.values.get(key) if prior and prior.source == current.source else None
    if value is None or baseline is None:
        return MISSING
    if baseline < 0 and value > 0:
        return "扭亏"
    if baseline <= 0:
        return "基数非正"
    return fmt((value / baseline - 1) * 100, suffix="%")


def _prior_year(rows: dict[date, Statement], row: Statement) -> Statement | None:
    return rows.get(row.period.replace(year=row.period.year - 1))


def build_report(code: str, run: ResearchRun) -> ResearchDocument:
    today = run.now.date()
    income = financial_series("income", code, today, annual=False, limit=8)
    cash = financial_series("cashflow", code, today, annual=False, limit=8)
    period = max(income, default=None)
    latest = income[period] if period else None
    summary: list[str] = []
    if latest:
        previous = _prior_year(income, latest)
        summary.append(
            f"最新可用利润表截至 {latest.period}，来源标注日 {latest.published}。"
            f"累计营业收入同比 {_yoy(latest, previous, 'revenue')}，归母净利润同比 {_yoy(latest, previous, 'profit')}。"
        )
        indicators = period_indicators(code, latest)
        if indicators:
            summary.append(
                f"同花顺 {indicators.period} 毛利率 {fmt(indicators.values.get('gross_margin'), suffix='%')}，"
                f"扣非加权 ROE {fmt(indicators.values.get('deducted_roe'), suffix='%')}。"
            )
    else:
        summary.append("未取得有报告期和披露日期的合格利润表，业绩判断暂缓。")
    current_cash = cash.get(period) if period else None
    latest_cash = max(cash, default=None)
    if latest and current_cash and "cfo" in current_cash.values:
        summary.append(
            f"同报告期经营现金流 {yuan_yi(current_cash.values['cfo'])} 亿元（{current_cash.source}）。"
        )
    else:
        summary.append(
            f"利润表对应期的经营现金流缺失。现金流表最近可用报告期 {latest_cash or '无'}。"
        )

    lines = [
        "## 业绩兑现",
        "",
        "利润、收入和经营现金流均用年初至报告期末的累计值。同比只比较上一年同报告期。来源标注日可能对应后续披露或重述。",
        "",
    ]
    if income:
        lines.extend(
            table(
                (
                    "报告期末",
                    "来源标注日",
                    "营业收入（亿元）",
                    "收入同比",
                    "归母净利润（亿元）",
                    "利润同比",
                    "营业利润（亿元）",
                    "来源",
                ),
                (
                    (
                        str(row.period),
                        str(row.published),
                        yuan_yi(row.values.get("revenue")),
                        _yoy(row, _prior_year(income, row), "revenue"),
                        yuan_yi(row.values.get("profit")),
                        _yoy(row, _prior_year(income, row), "profit"),
                        yuan_yi(row.values.get("operating_profit")),
                        row.source,
                    )
                    for _, row in sorted(income.items(), reverse=True)[:4]
                ),
            )
        )
    else:
        lines.append("利润表无合格记录。")

    lines.extend(["", "## 现金流跟踪", ""])
    if cash:
        lines.extend(
            table(
                ("报告期末", "来源标注日", "经营现金流（亿元）", "同比", "来源"),
                (
                    (
                        str(row.period),
                        str(row.published),
                        yuan_yi(row.values.get("cfo")),
                        _yoy(row, _prior_year(cash, row), "cfo"),
                        row.source,
                    )
                    for _, row in sorted(cash.items(), reverse=True)[:4]
                ),
            )
        )
    else:
        lines.append("现金流表无合格记录。")

    lines.extend(
        [
            "",
            *announcement_section(
                announcements(
                    code,
                    today,
                    days=45,
                    keywords=[
                        "业绩预告",
                        "业绩快报",
                        "业绩说明会",
                        "定期报告",
                        "季报",
                        "年度报告",
                        "中标",
                        "重大合同",
                        "资产重组",
                        "立案",
                    ],
                ),
                45,
            ),
        ]
    )
    return ResearchDocument("中线业绩跟踪", summary, lines)


if __name__ == "__main__":
    ResearchReportRunner("med", "中线业绩跟踪", build_report).run()
