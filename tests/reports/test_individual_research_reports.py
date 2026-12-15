"""Regression checks for the new report evidence and shell entry points."""

import asyncio
from datetime import date, datetime
from pathlib import Path

import pandas as pd
import pytest

import get_lng_research_report as long_report
import get_med_research_report as medium_report
import get_sht_research_report as short_report
import main
from core import research_report_data as data, tdx_client
from scripts.upload_reports_to_gd import _STOCK_RE
from stock_common import sc_kline_cache
from stock_common.sc_research_report import ResearchReportRunner


def test_report_names_prefer_dated_quotes_and_mark_local_fallback(monkeypatch):
    cutoff = date(2026, 11, 30)
    calls = []
    monkeypatch.setattr(
        data, "get_zhb_stock_name", lambda code: "本地名称" if code == "600001" else ""
    )

    def quotes(codes, day):
        calls.append((codes, day))
        return {"600002": {"name": "腾讯名称"}}

    monkeypatch.setattr(data, "tdx_get_tencent_closing_quotes", quotes)
    assert data.report_stock_names(["600001", "600002", "600003"], cutoff) == {
        "600001": "本地名称（简称待核）",
        "600002": "腾讯名称",
        "600003": "",
    }
    assert calls == [(["600001", "600002", "600003"], cutoff)]


@pytest.mark.parametrize(
    ("stamp", "expected"),
    [
        ((2026, 11, 30, 14, 59), date(2026, 11, 27)),
        ((2026, 11, 30, 15, 0), date(2026, 11, 30)),
        ((2026, 11, 28, 19, 0), date(2026, 11, 27)),
    ],
)
def test_target_is_latest_completed_session(stamp, expected):
    assert data.last_closed_day(datetime(*stamp, tzinfo=data.SHANGHAI)) == expected


def test_anomaly_snapshot_distinguishes_empty_and_invalid_identity(monkeypatch):
    now = datetime(2026, 11, 30, 17, tzinfo=data.SHANGHAI)
    payload = {"timestamp": int(now.timestamp() * 1000), "item": []}
    monkeypatch.setattr(data, "is_fuyao_enabled", lambda: True)
    monkeypatch.setattr(data, "get_fuyao_anomaly_snapshot", lambda codes: payload)
    result = data.closed_anomalies(["600519"], now.date(), now)["600519"]
    assert result.observed_at == now and not result.labels
    payload["item"] = [{"thscode": ["600519.SH"], "tag_name": "大涨"}]
    invalid = data.closed_anomalies(["600519"], now.date(), now)["600519"]
    assert invalid.observed_at is None and invalid.gap


def test_closed_bar_requests_never_hit_intraday_cache(monkeypatch):
    cutoff = date(2026, 11, 27)
    legacy = (["time", "close"], [["2026-11-27", "999"]])
    writes = []
    frame = pd.DataFrame(
        [
            {"datetime": "2026-11-30", "close": 999},
            {"datetime": "2026-11-27", "open": 10, "high": 12, "low": 9, "close": 11, "amount": 0},
        ]
    )
    monkeypatch.setattr(tdx_client, "_TDX_KLINE_CACHE", {"D:600519:2": legacy})
    monkeypatch.setattr(tdx_client, "_TDX_SKIP_BARS", False)
    monkeypatch.setattr(tdx_client, "_get_tdx_client", lambda: object())
    monkeypatch.setattr(tdx_client, "_tdx_throttle", lambda: None)
    monkeypatch.setattr(tdx_client, "_tdx_reset_empty_streak", lambda: None)
    monkeypatch.setattr(tdx_client, "_tdx_bars_with_timeout", lambda *a, **k: frame)
    monkeypatch.setattr(
        sc_kline_cache, "get_cached_kline", lambda period, *a: legacy if period == "D" else None
    )
    monkeypatch.setattr(sc_kline_cache, "set_cached_kline", lambda *args: writes.append(args))

    assert tdx_client.tdx_get_security_bars("600519", 2) == legacy
    keys, rows = tdx_client.tdx_get_security_bars("600519", 2, closed_through=cutoff)
    assert [row[keys.index("time")] for row in rows] == ["2026-11-27"]
    assert float(rows[0][keys.index("close")]) == 11
    assert writes == [("DC20261127", "600519", 2, (keys, rows))]


def _sina_row(published: str, revenue: str | None, profit: str | None) -> dict:
    return {
        "rCurrency": "CNY",
        "rType": "合并期末",
        "data_source": "定期报告",
        "publish_date": published,
        "data": [
            {
                "item_field": "BIZINCO",
                "item_title": "营业收入",
                "item_source": "lrb",
                "item_value": revenue,
            },
            {
                "item_field": "PARENETP",
                "item_title": "归属于母公司所有者的净利润",
                "item_source": "lrb",
                "item_value": profit,
            },
        ],
    }


def test_sina_uses_only_disclosed_periods_and_preserves_zero(monkeypatch):
    payload = {
        "report_list": {
            "20260930": _sina_row("20261031", "0", None),
            "20250930": _sina_row("20251030", "100", "-9"),
            "20261231": _sina_row("20270430", "20", "10"),
        }
    }
    monkeypatch.setattr(data, "is_fuyao_enabled", lambda: False)
    monkeypatch.setattr(data, "get_sina_financial_report_raw", lambda *a, **k: payload)
    records = data.financial_series("income", "600519", date(2026, 12, 2), annual=False, limit=8)
    current, prior = records[date(2026, 9, 30)], records[date(2025, 9, 30)]
    assert len(records) == 2
    assert current.values == {"revenue": 0.0}
    assert medium_report._yoy(current, prior, "revenue") == "-100.00%"
    assert medium_report._yoy(current, prior, "profit") == "—"


@pytest.mark.parametrize(
    ("horizon", "module", "section"),
    [
        ("sht", short_report, "连板、封单与异动"),
        ("med", medium_report, "现金流跟踪"),
        ("lng", long_report, "股东回报"),
    ],
)
def test_actual_report_runner_writes_dated_markdown_with_empty_sources(
    monkeypatch, tmp_path, horizon, module, section
):
    monkeypatch.setattr(
        "stock_common.sc_research_report.report_stock_names",
        lambda codes, day: {"600519": "贵州茅台"},
    )
    monkeypatch.setattr("sys.argv", [module.__file__, "600519", "-o", str(tmp_path), "--no-upload"])
    monkeypatch.setattr(module, "announcements", lambda *a, **k: [])
    if module is short_report:
        monkeypatch.setattr(module, "daily_bars", lambda *a: [])
        monkeypatch.setattr(
            module, "zhb_limit_state", lambda *a: data.LimitState(None, "", None, None)
        )
        monkeypatch.setattr(module, "closed_anomalies", lambda *a: {})
    else:
        monkeypatch.setattr(module, "financial_series", lambda *a, **k: {})
    if module is long_report:
        monkeypatch.setattr(module, "cash_dividends", lambda *a: None)
    runner = ResearchReportRunner(
        horizon, "报告", module.build_report, getattr(module, "prepare", None)
    )
    result = runner.run()
    assert not hasattr(runner.args, "depth")
    path = Path(result["results"][0]["path"])
    markdown = path.read_text(encoding="utf-8")
    assert _STOCK_RE.fullmatch(path.name)
    assert f"_{horizon}_research_" in path.name
    assert markdown.startswith("# 600519 贵州茅台 ")
    assert "## 先看结论" in markdown and f"## {section}" in markdown
    assert "0.00" not in markdown


@pytest.mark.parametrize("compat", [False, True])
def test_main_research_selection_runs_only_three_new_reports(monkeypatch, tmp_path, compat):
    monkeypatch.setattr(
        "sys.argv",
        [
            "main.py",
            *(["--research"] if compat else []),
            "--all",
            "600519",
            "-o",
            str(tmp_path),
            "--no-upload",
        ],
    )
    called = []

    async def run_script(script, codes, output, no_upload, label):
        called.append((script, codes, no_upload))
        return script, 0, 0.0, label

    async def no_wait(*args, **kwargs):
        return None

    monkeypatch.setattr(main, "_run_script_async", run_script)
    monkeypatch.setattr(main.asyncio, "sleep", no_wait)
    with pytest.raises(SystemExit) as exit_info:
        asyncio.run(main.main_async())
    assert exit_info.value.code == 0
    assert called == [
        ("get_sht_research_report.py", ["600519"], True),
        ("get_med_research_report.py", ["600519"], True),
        ("get_lng_research_report.py", ["600519"], True),
    ]
