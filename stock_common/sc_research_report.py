"""Shared Markdown and lifecycle for the research reports."""

from __future__ import annotations

import asyncio
import html
import re
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, cast

from core.research_report_data import AnomalyEvidence, Announcement, SHANGHAI
from core.research_report_data import last_closed_day, report_stock_names
from stock_common.sc_report_runner import BaseReportRunner

MISSING = "—"


def text(value: str, limit: int = 240) -> str:
    clean = " ".join(value.split())
    if len(clean) > limit:
        clean = clean[:limit] + "…"
    return re.sub(r"([\\|`*_\[\]~])", r"\\\1", html.escape(clean, quote=False))


def fmt(value: float | None, *, digits: int = 2, suffix: str = "") -> str:
    return MISSING if value is None else f"{value:,.{digits}f}{suffix}"


def yuan_yi(value: float | None) -> str:
    return fmt(value / 100_000_000 if value is not None else None)


def table(headers: Sequence[str], rows: Iterable[Sequence[str]]) -> list[str]:
    return [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
        *("| " + " | ".join(row) + " |" for row in rows),
    ]


def announcement_section(rows: list[Announcement], days: int) -> list[str]:
    coverage = getattr(rows, "coverage", {})
    source_names = {
        "cninfo_orgid": "巨潮证券代码查询",
        "cninfo_searchkey": "巨潮股票代码关键词查询",
        "tdx_f10": "通达信 F10 回退",
    }
    source = source_names.get(str(coverage.get("source")), "未识别或未返回")
    status = coverage.get("status")
    if status == "complete":
        reported_total = coverage.get("reported_total")
        total_summary = (
            f"接口报告 {reported_total} 条，"
            if isinstance(reported_total, int)
            else "接口分页已读取至末页，"
        )
        coverage_line = (
            f"查询来源：{source}；{total_summary}"
            f"已读取 {coverage.get('returned_count')} 条，关键词匹配 {coverage.get('matched_count')} 条；"
            f"分页完整（最多 {coverage.get('page_limit')} 页）。"
        )
    elif status == "truncated_or_unknown":
        coverage_line = (
            f"查询来源：{source}；已读取 {coverage.get('returned_count', 0)} 条、"
            f"{coverage.get('pages_fetched', 0)} 页；接口未能证明覆盖完整，可能达到分页上限。"
        )
    elif status == "unknown":
        coverage_line = (
            f"查询来源：{source}；请求窗口为最近 {days} 个自然日，"
            "提供方未返回可验证的完整分页总量，覆盖完整性未知。"
        )
    elif status == "request_failed_or_unavailable":
        coverage_line = "公告接口请求失败或不可用；本节没有可核验的覆盖结论。"
    else:
        coverage_line = "本次未提供公告覆盖元数据；不得把空列表解释成期间内没有公告。"
    lines = [
        "## 近期公告",
        "",
        f"最近 {days} 个自然日。仅展示标题命中的记录，每只股票最多展示 6 条。",
        coverage_line,
        "",
    ]
    if not rows:
        if status == "complete":
            return lines + ["完整接口返回范围内没有符合关键词的可展示公告。"]
        return lines + ["本次没有可展示的匹配记录，公告覆盖未知。"]
    return lines + table(
        ("发布日期", "公告标题", "原文"),
        ((str(item.day), text(item.title), item.pdf or MISSING) for item in rows[:6]),
    )


@dataclass
class ResearchDocument:
    title: str
    summary: list[str]
    sections: list[str]

    def markdown(self, code: str, now: datetime, name: str = "") -> str:
        heading = " ".join(part for part in (code, text(name, 40), self.title) if part)
        return "\n".join(
            [
                f"# {heading}",
                "",
                f"生成基准时间（北京时间） {now.strftime('%Y-%m-%d %H:%M:%S')}",
                "",
                "## 先看结论",
                "",
                *(f"- {item}" for item in self.summary),
                "",
                *self.sections,
                "",
                "— 表示缺失、日期不符或不满足计算条件。有效数值零照常展示。",
                "",
            ]
        )


@dataclass(frozen=True)
class ResearchRun:
    now: datetime
    anomalies: dict[str, AnomalyEvidence] = field(default_factory=dict)
    closing_limits: dict[str, int] = field(default_factory=dict)


class ResearchReportRunner(BaseReportRunner):
    """Reuse the batch lifecycle and cloud upload used by the project's shell entry."""

    include_depth = False

    def __init__(
        self,
        horizon: str,
        description: str,
        build: Callable[[str, ResearchRun], ResearchDocument],
        prepare: Callable[[list[str], datetime], ResearchRun] | None = None,
    ) -> None:
        super().__init__(f"get_{horizon}_research_report", f"{horizon}_research", description)
        self.build = build
        self.prepare = prepare
        self.stock_names: dict[str, str] = {}

    def execute_pipeline(self) -> dict[str, Any]:
        now = datetime.now(SHANGHAI)
        self.report_ts = now.strftime("%Y%m%d_%H%M%S_%f")
        run: ResearchRun | None = ResearchRun(now) if self.prepare is None else None
        prepare_run = self.prepare

        def prepare(codes: list[str]) -> dict[str, Any]:
            nonlocal run
            self.stock_names = report_stock_names(codes, last_closed_day(now))
            if prepare_run is not None:
                run = prepare_run(codes, now)
                return {code: row for code, row in run.anomalies.items() if row.observed_at}
            return {}

        async def generate(_session: Any, code: str, output: str) -> None:
            if run is None:
                raise RuntimeError("研究数据准备失败，无法建立本轮基准")
            report = await asyncio.to_thread(self.build, code, run)
            Path(output).write_text(
                report.markdown(code, run.now, self.stock_names.get(code, "")),
                encoding="utf-8",
                newline="\n",
            )

        return self.execute_batch_pipeline(
            self.report_type,
            generate,
            prefetch_fn=prepare,
            prefetch_label="股票名称与报告证据",
        )

    def upload_reports(self, drive: Any, folder_id: str, results: Any) -> None:
        self.upload_multi_reports(
            drive, folder_id, results, name_resolver=lambda code: self.stock_names.get(code) or code
        )

    def run(self) -> dict[str, Any]:
        result = super().run()
        rows = result.get("results", [])
        if not rows or any(row["status"] == "数据失败" for row in rows):
            raise SystemExit(1)
        if result.get("upload_status", {}).get("status") in {"failed", "pending_retry"}:
            raise SystemExit(2)
        return cast(dict[str, Any], result)


class MarketResearchRunner(BaseReportRunner):
    """Write and upload one market-wide research report."""

    include_depth = False

    def __init__(
        self, kind: str, description: str, build: Callable[[datetime], ResearchDocument]
    ) -> None:
        super().__init__(f"get_{kind}_research_report", kind, description)
        self.build = build

    def execute_pipeline(self) -> str:
        if self.args is None:
            raise RuntimeError("report arguments have not been initialized")
        if self.args.codes:
            raise ValueError("全市场报告无需输入股票代码")
        now = datetime.now(SHANGHAI)
        self.report_ts = now.strftime("%Y%m%d_%H%M%S_%f")
        output = Path(self.args.output) / f"{self.script_name}_{self.report_ts}.md"
        output.write_text(self.build(now).markdown("", now), encoding="utf-8", newline="\n")
        print(f"  已保存 {output}", flush=True)
        return str(output)

    def upload_reports(self, drive: Any, folder_id: str, output_file: str) -> bool:
        return self.upload_single_report(drive, folder_id, output_file)

    def run(self) -> str:
        result = super().run()
        if getattr(self, "upload_status", {}).get("status") in {"failed", "pending_retry"}:
            raise SystemExit(2)
        return cast(str, result)
