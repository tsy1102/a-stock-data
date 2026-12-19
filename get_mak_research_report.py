"""Measure market breadth, turnover concentration and dated strength."""

from collections import defaultdict
from datetime import datetime
from statistics import median

from core.market_research_data import TENCENT, ZHB, MarketRow, MarketSnapshot, load_market_snapshot
from stock_common.sc_research_report import (
    MarketResearchRunner,
    ResearchDocument,
    fmt,
    table,
    text,
    yuan_yi,
)

MIN_INDUSTRY_ROWS = 5


def _breadth(rows: list[MarketRow]) -> tuple[int, int, int]:
    return (
        sum(row.change_pct > 0 for row in rows),
        sum(row.change_pct == 0 for row in rows),
        sum(row.change_pct < 0 for row in rows),
    )


def _industry_section(snapshot: MarketSnapshot, traded: list[MarketRow]) -> list[str]:
    by_industry: dict[str, list[MarketRow]] = defaultdict(list)
    for row in traded:
        if row.industry:
            by_industry[row.industry].append(row)
    lines = ["## 行业强弱", ""]
    groups = (
        ("申万行业", ("881",)),
        ("通达信自建行业", ("8803", "8804")),
    )
    for label, prefixes in groups:
        members = {code: rows for code, rows in by_industry.items() if code.startswith(prefixes)}
        qualified = [
            (code, rows, median(row.change_pct for row in rows))
            for code, rows in members.items()
            if len(rows) >= MIN_INDUSTRY_ROWS
        ]
        if not qualified:
            continue
        ordered = sorted(qualified, key=lambda group: (-group[2], group[0]))
        shown = ordered if len(ordered) <= 10 else ordered[:5] + ordered[-5:]
        lines.extend(
            [
                f"### {label}",
                "",
                f"按同日已成交股票涨跌幅中位数排序。归属覆盖 {sum(map(len, members.values()))}/{len(traded)} 只，单组至少 {MIN_INDUSTRY_ROWS} 只。",
                "",
                *table(
                    ("行业", "样本数", "涨跌幅中位数", "样本成交额（亿元）"),
                    (
                        (
                            text(snapshot.industry_names.get(code) or code),
                            str(len(rows)),
                            fmt(change, suffix="%"),
                            yuan_yi(sum(x.amount for x in rows)),
                        )
                        for code, rows, change in shown
                    ),
                ),
                "",
            ]
        )
    if len(lines) == 2:
        return lines + ["本轮缺少同日且覆盖足够的行业归属样本。"]
    return lines


def render_market_report(snapshot: MarketSnapshot) -> ResearchDocument:
    traded = list(snapshot.traded)
    universe = sum(snapshot.universe_by_board.values())
    up, flat, down = _breadth(traded)
    summary = [
        f"目标收盘日 {snapshot.target}。行情来源 {snapshot.source or '未取得'}，ZHB 股票池日期 {snapshot.package_day or '未确认'}。",
        f"池内 {universe} 只，行情合格 {len(snapshot.rows)} 只，其中有成交 {len(traded)} 只、零成交额 {len(snapshot.rows) - len(traded)} 只。尚缺 {universe - len(snapshot.rows)} 只。",
        *snapshot.diagnostics,
    ]
    if traded:
        summary.append(
            f"有成交样本上涨 {up} 只、平盘 {flat} 只、下跌 {down} 只。涨跌幅中位数 {fmt(median(row.change_pct for row in traded), suffix='%')}。"
        )
    else:
        summary.append("本轮没有同时满足日期、涨跌幅和成交额条件的已成交样本。")

    by_board: dict[str, list[MarketRow]] = defaultdict(list)
    valid_by_board: dict[str, int] = defaultdict(int)
    for row in snapshot.rows:
        valid_by_board[row.board] += 1
        if row.amount > 0:
            by_board[row.board].append(row)
    board_rows = []
    for board, count in snapshot.universe_by_board.items():
        active = by_board[board]
        rising, unchanged, falling = _breadth(active)
        middle = median(row.change_pct for row in active) if active else None
        board_rows.append(
            (
                board,
                f"{valid_by_board[board]}/{count}",
                str(valid_by_board[board] - len(active)),
                str(rising) if active else "—",
                str(unchanged) if active else "—",
                str(falling) if active else "—",
                fmt(middle, suffix="%"),
                yuan_yi(sum(x.amount for x in active) if active else None),
            )
        )

    lines = ["## 市场广度", ""]
    if snapshot.source == TENCENT:
        lines.extend(["腾讯成交额按万元取整，来源零值单列。", ""])
    if board_rows:
        lines.extend(
            table(
                (
                    "板块",
                    "行情合格 / 池内",
                    "零成交额",
                    "涨",
                    "平",
                    "跌",
                    "涨跌幅中位数",
                    "样本成交额（亿元）",
                ),
                board_rows,
            )
        )
    else:
        lines.append("股票池不可用。")

    lines.extend(["", "## 成交分布", ""])
    if traded:
        total = sum(row.amount for row in traded)
        leaders = sorted(traded, key=lambda row: (-row.amount, row.code))[:10]
        concentration = 100 * sum(row.amount for row in leaders) / total
        lines.append(
            f"已成交样本合计 {yuan_yi(total)} 亿元。前 {len(leaders)} 只占 {fmt(concentration, suffix='%')}。"
        )
        paired = [
            (row.amount, row.previous_amount)
            for row in traded
            if row.previous_amount is not None and row.previous_amount > 0
        ]
        if paired:
            previous = sum(y for _, y in paired)
            current = sum(x for x, _ in paired)
            lines.append(
                f"同一批 {len(paired)} 只股票，目标日成交额合计较上一交易日变化 {fmt((current / previous - 1) * 100, suffix='%')}。"
            )
        else:
            lines.append("上一交易日的同口径成交额配对不足。")
    else:
        lines.append("成交分布待补齐合格行情。")

    lines.extend(["", "## 收盘涨跌停与连板", ""])
    if snapshot.source == TENCENT:
        limit_rows = [row for row in traded if row.limit_state is not None]
        if limit_rows:
            upper = sum(row.limit_state == 1 for row in limit_rows)
            lower = sum(row.limit_state == -1 for row in limit_rows)
            lines.append(
                f"同时具备有效上下限价的样本 {len(limit_rows)}/{len(traded)} 只。收盘价等于涨停价 {upper} 只，等于跌停价 {lower} 只。"
            )
        else:
            lines.append("本轮缺少有效的收盘涨跌停价对照。")
    elif snapshot.source == ZHB:
        seals = [row.seal_amount for row in traded if row.seal_amount is not None]
        if seals:
            lines.append(
                f"涨跌停封单额覆盖 {len(seals)}/{len(traded)} 只，涨停方向 {sum(x > 0 for x in seals)} 只、"
                f"跌停方向 {sum(x < 0 for x in seals)} 只；封单方向统计仅限有值样本。"
            )
        streaks = [row for row in traded if row.streak is not None]
        if streaks:
            limits = [row for row in streaks if row.streak is not None and row.streak > 0]
            ladder: dict[int, int] = defaultdict(int)
            for row in limits:
                if row.streak is not None:
                    ladder[row.streak] += 1
            lines.append(
                f"ZHB 连板字段覆盖 {len(streaks)}/{len(traded)} 只，记录为正的有 {len(limits)} 只。"
            )
            if ladder:
                lines.extend(
                    [
                        "",
                        *table(
                            ("连板数", "股票数"),
                            ((str(key), str(ladder[key])) for key in sorted(ladder)),
                        ),
                    ]
                )
        else:
            lines.append("本轮没有日期和字段均可核实的 ZHB 连板记录。")
    else:
        lines.append("涨跌停与连板待补齐合格行情。")

    lines.extend(["", *_industry_section(snapshot, traded), "", "## 单日涨跌幅观察", ""])
    moves = sorted(
        (row for row in traded if row.change_pct != 0),
        key=lambda row: (-abs(row.change_pct), row.code),
    )[:10]
    if moves:
        lines.extend(
            table(
                ("代码", "简称", "板块", "涨跌幅", "成交额（亿元）"),
                (
                    (
                        row.code,
                        text(row.name) if row.name else "—",
                        row.board,
                        fmt(row.change_pct, suffix="%"),
                        yuan_yi(row.amount),
                    )
                    for row in moves
                ),
            )
        )
        lines.extend(["", "按涨跌幅绝对值排列。该表仅反映单日价格变化。"])
    else:
        lines.append("本轮无可展示的非零涨跌样本。")
    return ResearchDocument("全市场收盘观察", summary, lines)


def build_report(now: datetime) -> ResearchDocument:
    return render_market_report(load_market_snapshot(now))


if __name__ == "__main__":
    MarketResearchRunner("mak", "全市场收盘观察", build_report).run()
