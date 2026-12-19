"""Market report coverage, source isolation, transport and shell contracts."""

import asyncio
from dataclasses import replace
from datetime import date, datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

import get_mak_research_report as mak
import get_val_research_report as val
import main
from core import market_research_data as data, stock_cache, tdx_client, zhb_client
from core import strategy_research_data as strategy
from core.research_report_data import SHANGHAI, Statement
from scripts.upload_reports_to_gd import _TYPE_RE
from stock_common.sc_research_report import MarketResearchRunner, ResearchDocument

TARGET = date(2026, 11, 30)
NOW = datetime(2026, 11, 30, 18, tzinfo=SHANGHAI)


def _stat(code, day, **fields):
    return {"code": code, "date": day, "market": 1, **fields}


def test_zhb_compatibility_name_map_and_batch_adapter(monkeypatch):
    from stock_common.sc_datasource import get_zhb_stock_names

    archive = zhb_client.ZhbData()
    monkeypatch.setattr(archive, "_build_unified_name_map", lambda: {"600519": "贵州茅台"})
    monkeypatch.setattr(zhb_client, "get_zhb", lambda: archive)
    names = get_zhb_stock_names()
    assert archive.unified_name_map == archive.stock_name_map == names
    names.clear()
    assert archive.get_stock_name("600519") == "贵州茅台"


def test_zhb_keeps_tables_separate_and_reports_zero_as_observed(monkeypatch):
    stats = {
        "600000": _stat("600000", "20261130", change_pct=0),
        "600001": _stat("600001", "20261127", change_pct=1),
        "900001": _stat("900001", "20261130", change_pct=1),
    }
    activity = {
        "600000": _stat("600000", "20261130", amount=0, industry_code="880823"),
        "600001": _stat("600001", "20261130", amount=100, industry_code="881001"),
    }
    monkeypatch.setattr(data, "get_zhb_data_date", lambda: "20261130")
    monkeypatch.setattr(data, "get_zhb_market_snapshot", lambda: stats)
    monkeypatch.setattr(data, "get_zhb_market_stat2_snapshot", lambda: activity)
    monkeypatch.setattr(data, "get_zhb_report_names", lambda: {"600000": "测试"})
    monkeypatch.setattr(data, "get_zhb_ipo_list", lambda: [])
    monkeypatch.setattr(data, "get_zhb_industry_map", lambda: {})
    monkeypatch.setattr(data, "tdx_get_tencent_closing_quotes", lambda *a: {})
    snapshot = data.load_market_snapshot(NOW)
    assert snapshot.universe_by_board == {"沪市主板": 2}
    assert snapshot.source == data.ZHB
    assert [row.code for row in snapshot.rows] == ["600000"]
    assert snapshot.rows[0].amount == 0
    assert snapshot.rows[0].industry == ""
    assert snapshot.traded == ()


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        ("880301", "880301"),
        ("880492", "880492"),
        ("881001", "881001"),
        ("880823", ""),
        ("８８１００１", ""),
    ],
)
def test_industry_accepts_all_registered_industry_ranges(code, expected):
    assert data._industry({"industry_code": code}) == expected


@pytest.mark.parametrize("valid", [True, False])
def test_strategy_roe_uses_disclosed_period_and_verified_indicator(monkeypatch, valid):
    period = date(2026, 9, 30)
    monkeypatch.setattr(strategy, "is_fuyao_enabled", lambda: True)
    monkeypatch.setattr(
        strategy,
        "financial_series",
        lambda *a, **k: {period: Statement(period, date(2026, 10, 29), "来源", {"profit": 1})},
    )

    def indicators(code, report, *, verify_identity):
        assert (code, report, verify_identity) == ("600000", "2026-3", True)
        return {"profitability": {"index_deduct_weighted_avg_roe": "-1.72"}} if valid else None

    monkeypatch.setattr("core.research_report_data.get_fuyao_fin_indicators", indicators)
    result = strategy.lookup_roes(["600000", "600000"], TARGET)
    assert result == ({"600000": strategy.RoeEvidence(period, -1.72)} if valid else {})


def test_fuyao_indicator_rejects_mismatched_identity_when_requested(monkeypatch):
    from stock_common import sc_fuyao

    payload = {
        "code": 0,
        "data": {
            "thscode": "600001.SH",
            "report": "2026-3",
            "abilities": [
                {
                    "ability": "profitability",
                    "indicators": [{"index_id": "index_deduct_weighted_avg_roe", "value": "2.1"}],
                }
            ],
        },
    }
    monkeypatch.setattr(sc_fuyao, "_fuyao_raw", lambda *a, **k: payload)
    assert sc_fuyao.get_fuyao_fin_indicators("600000", "2026-3", verify_identity=True) is None
    assert sc_fuyao.get_fuyao_fin_indicators("600001", "2026-2", verify_identity=True) is None
    assert sc_fuyao.get_fuyao_fin_indicators("600001", "2026-3", verify_identity=True)


def test_tencent_fallback_replaces_cohort_without_inheriting_older_industry(monkeypatch):
    stats = {
        "600000": _stat("600000", "20261127", change_pct=-9),
        "600001": _stat("600001", "20261127", change_pct=3),
    }
    monkeypatch.setattr(data, "get_zhb_data_date", lambda: "20261127")
    monkeypatch.setattr(data, "get_zhb_market_snapshot", lambda: stats)
    monkeypatch.setattr(
        data,
        "tdx_get_tencent_closing_quotes",
        lambda codes, target: (
            {
                "600000": {
                    "name": "测试",
                    "change_pct": 4,
                    "amount_wan": 100,
                    "price": 10,
                    "limit_up": 10,
                    "limit_down": 8,
                },
            }
            if target == TARGET and codes == ["600000", "600001"]
            else {}
        ),
    )
    snapshot = data.load_market_snapshot(NOW)
    assert snapshot.source == data.TENCENT
    assert any("上一交易日（2026-11-27）" in note for note in snapshot.diagnostics)
    assert snapshot.rows == (
        data.MarketRow("600000", "测试", "沪市主板", 4, 1_000_000, limit_state=1),
    )
    report = mak.render_market_report(snapshot).markdown("", NOW)
    assert "尚缺 1 只" in report
    assert "上涨 1 只、平盘 0 只、下跌 0 只" in report
    assert "收盘价等于涨停价 1 只" in report


def _wire_quote(code, stamp, amount, roe=""):
    vals = [""] * 69
    for index, value in {
        1: "测试",
        2: code,
        3: "10",
        30: stamp,
        32: "0",
        37: amount,
        65: roe,
    }.items():
        vals[index] = value
    return f'v_sh{code}="{"~".join(vals)}";'


def test_close_quotes_reject_intraday_missing_turnover_and_unrequested_rows(monkeypatch):
    response = SimpleNamespace(
        status_code=200,
        text="".join(
            [
                _wire_quote("600000", "20261130150000", "0", "-2.34"),
                _wire_quote("600001", "20261130145900", "20"),
                _wire_quote("600002", "20261130150001", ""),
                _wire_quote("600005", "20261130150001", "20"),
            ]
        ),
    )
    writes = []
    monkeypatch.setattr(
        stock_cache,
        "read_tencent_batch_l2",
        lambda *a, **k: {
            "600003": {
                "_as_of_date": "2026-11-27",
                "_as_of_timestamp": "2026-11-27 15:00:00",
                "_quote_timestamp_status": "verified",
                "price": 10,
                "amount_wan": 20,
                "change_pct": 0,
            }
        },
    )
    monkeypatch.setattr(
        stock_cache,
        "persist_tencent_batch_l2",
        lambda rows, *, category: writes.append((rows, category)),
    )
    monkeypatch.setattr(tdx_client, "_http_get", lambda *a, **k: response)
    result = tdx_client.tdx_get_tencent_closing_quotes(
        ["600000", "600001", "600002", "600003"], TARGET
    )
    assert set(result) == {"600000"}
    assert result["600000"]["amount_wan"] == 0
    assert result["600000"]["dividend_yield"] is None
    assert result["600000"]["roe_deduct_ttm"] == -2.34
    assert writes == [(result, "tencent_close_v3_20261130")]
    monkeypatch.setattr(stock_cache, "read_tencent_batch_l2", lambda *a, **k: result)
    monkeypatch.setattr(
        tdx_client, "_http_get", lambda *a, **k: pytest.fail("cache hit requested HTTP")
    )
    assert tdx_client.tdx_get_tencent_closing_quotes(["600000"], TARGET) == result
    assert len(writes) == 1


def test_close_batch_stops_after_risk_or_transport_failure(monkeypatch):
    calls = []
    monkeypatch.setattr(stock_cache, "read_tencent_batch_l2", lambda *a, **k: {})

    def blocked(url, **kwargs):
        calls.append(url)
        return SimpleNamespace(status_code=429)

    monkeypatch.setattr(tdx_client, "_http_get", blocked)
    assert (
        tdx_client.tdx_get_tencent_closing_quotes([f"600{x:03d}" for x in range(125)], TARGET) == {}
    )
    assert len(calls) == 1


def test_strategy_excludes_name_risk_and_reports_optional_field_coverage():
    base = tuple(
        data.MarketRow(
            f"600{i:03d}", f"股票{i}", "沪市主板", 1, 100 + i, pe_ttm=5 + i, dividend_yield=2
        )
        for i in range(10)
    )
    flagged = data.MarketRow(
        "600100", "*ST 样本", "沪市主板", 9, 1_000, pe_ttm=1, dividend_yield=10
    )
    suspended = data.MarketRow("600101", "停牌样本", "沪市主板", 0, 0, pe_ttm=1, dividend_yield=10)
    unnamed = data.MarketRow("600102", "", "沪市主板", 1, 100, pe_ttm=2)
    snapshot = data.MarketSnapshot(
        TARGET, TARGET, {"沪市主板": 13}, data.ZHB, base + (flagged, suspended, unnamed)
    )
    report = val.render_strategy_report(snapshot).markdown("", NOW)
    assert "600100" not in report and "600101" not in report
    assert "| 相对估值 | 12 | 6 | 4 | 1 | 1 |" in report
    assert "| 相对趋势 | 未评价 | 0 | 0 | 0 | 0 |" in report
    assert "600102" not in report.split("## 风险待核")[0]
    assert "| 相对估值 | 600102 |" in report.split("## 风险待核")[1]


def test_strategy_marks_zero_evaluable_sample_as_not_evaluated():
    snapshot = data.MarketSnapshot(TARGET, TARGET, {}, data.ZHB, ())

    report = val.render_strategy_report(snapshot).markdown("", NOW)

    assert "| 异常放量 | 未评价 | 0 |" in report
    assert "本轮未评价：没有足够的可评价样本或可比基准。" in report
    assert "本轮无可展示的命中项。" not in report


def test_strategy_history_uses_only_prior_complete_trade_dates(monkeypatch):
    code, incomplete = "600001", "600002"
    rows = tuple(
        data.MarketRow(symbol, "样本", "沪市主板", 1, 100) for symbol in (code, incomplete)
    )
    snapshot = data.MarketSnapshot(TARGET, TARGET, {"沪市主板": 2}, data.ZHB, rows)
    calls = []

    def local(day, *, with_valuation):
        calls.append((day.day, with_valuation))
        key = day.strftime("%Y%m%d")
        return (
            {code: _stat(code, key, change_pct=2, pe_ttm=10)} if with_valuation else {},
            {
                code: _stat(code, key, amount=day.day),
                incomplete: _stat(incomplete, key if day.day != 26 else "20261127", amount=1),
            },
        )

    monkeypatch.setattr(data, "get_zhb_local_stat_tables", local)
    history = data.load_strategy_history(snapshot, 5)
    assert calls == [(27, True), (26, False), (25, False), (24, False), (23, False)]
    assert len(history.amount_days) == 5
    assert history.amount_medians == {code: 250_000}
    assert history.prior_rows == (data.MarketRow(code, "", "沪市主板", 2, 270_000, pe_ttm=10),)
    assert (
        data.load_strategy_history(replace(snapshot, source=data.TENCENT), 5)
        == data.StrategyHistory()
    )
    assert len(calls) == 5


def test_amount_and_trend_screen_out_marketwide_volume_and_keep_intraday_pullback():
    normal = tuple(
        data.MarketRow(f"600{i:03d}", "样本", "沪市主板", 1, 100, change_5k=1, change_20k=2)
        for i in range(10)
    )
    leader = replace(normal[0], code="600010", amount=400, change_20k=10)
    pullback = replace(leader, code="600011", change_pct=-1, change_20k=12)
    rows = normal + (leader, pullback)
    normal_amounts = data.StrategyHistory({row.code: 100 for row in rows})
    broad_activity = data.StrategyHistory({row.code: row.amount / 4 for row in rows})
    assert [s.row.code for s in val._amount_screen(rows, normal_amounts).hits] == [leader.code]
    assert val._amount_screen(rows, broad_activity).hits == []
    assert [s.row.code for s in val._trend_screen(rows).hits] == [pullback.code, leader.code]


def test_trend_excludes_known_short_listing_history(monkeypatch):
    target = date(2026, 11, 30)
    first = val.recent_trading_dates(20, target)[-1]
    peers = tuple(
        data.MarketRow(f"600{i:03d}", "样本", "沪市主板", 1, 100, change_5k=1, change_20k=2)
        for i in range(10)
    )
    recent = replace(peers[0], code="600010", change_20k=100, listing_date=target)
    boundary = replace(recent, code="600011", listing_date=first)
    result = val._trend_screen(peers + (recent, boundary), target)
    assert [signal.row.code for signal in result.hits] == [boundary.code]


def test_listing_dates_use_listing_not_subscription_and_reject_conflicts(monkeypatch):
    monkeypatch.setattr(
        data,
        "get_zhb_ipo_list",
        lambda: [
            {"code": "600001", "date": "20261101", "listing_date": "20261120"},
            {"code": "600002", "date": "20261101", "listing_date": ""},
            {"code": "600003", "listing_date": "20261120"},
            {"code": "600003", "listing_date": "20261123"},
            {"code": "600004", "listing_date": "20261201"},
        ],
    )
    assert data._listing_dates(TARGET) == {"600001": date(2026, 11, 20)}


def test_value_screen_changes_are_same_comparison_group_and_weekly_board():
    base = tuple(
        data.MarketRow(f"600{i:03d}", "样本", "沪市主板", 1, 100, pe_ttm=10, industry="881001")
        for i in range(10)
    )
    entry = replace(base[0], code="600010", pe_ttm=8)
    exit_ = replace(base[0], code="600011", pe_ttm=12)
    switched = replace(base[0], code="600012", pe_ttm=8)
    current = base + (entry, exit_, switched)
    previous = base + (
        replace(entry, pe_ttm=12),
        replace(exit_, pe_ttm=8),
        replace(switched, pe_ttm=12, industry=""),
    )
    history = data.StrategyHistory(prior_rows=previous)
    snapshot = data.MarketSnapshot(TARGET, TARGET, {"沪市主板": 13}, data.ZHB, current)
    value = val._value_screen(snapshot, history)
    assert [s.row.code for s in value.displayed] == [entry.code]
    assert [s.row.code for s in value.exited] == [exit_.code]
    assert "行业 881001" == value.displayed[0].basis
    friday = val._value_screen(replace(snapshot, target=date(2026, 11, 27)), history)
    assert len(friday.displayed) == len(friday.screen.hits)


def test_value_screen_keeps_daily_entries_when_calendar_ends(monkeypatch):
    target = date(2026, 12, 31)
    base = tuple(
        data.MarketRow(f"600{i:03d}", "样本", "沪市主板", 1, 100, pe_ttm=10, industry="881001")
        for i in range(10)
    )
    entered = replace(base[0], code="600010", pe_ttm=8)
    exited = replace(base[0], code="600011", pe_ttm=12)
    snapshot = data.MarketSnapshot(
        target, target, {"沪市主板": 12}, data.ZHB, base + (entered, exited)
    )
    history = data.StrategyHistory(
        prior_rows=base + (replace(entered, pe_ttm=12), replace(exited, pe_ttm=8))
    )

    def calendar_exhausted(day, offset):
        assert (day, offset) == (target, 1)
        raise NotImplementedError("unsupported calendar date")

    monkeypatch.setattr(val, "add_trading_days", calendar_exhausted)
    result = val._value_screen(snapshot, history)
    assert [signal.row.code for signal in result.displayed] == [entered.code]
    assert [signal.row.code for signal in result.exited] == [exited.code]
    assert len(result.screen.hits) > len(result.displayed)
    assert "无法判定本周最后一个交易日" in result.basis_note


def test_earnings_review_preserves_disclosed_income_and_matches_cashflow_period(monkeypatch):
    period, year_ago = date(2026, 9, 30), date(2025, 9, 30)
    current = Statement(period, date(2026, 10, 20), "利润表来源", {"revenue": 150, "profit": 40})
    prior = Statement(year_ago, date(2025, 10, 20), "利润表来源", {"revenue": 100, "profit": 20})
    cash = Statement(period, date(2026, 10, 21), "现金流表来源", {"cfo": 30})
    values = {"income": {period: current, year_ago: prior}, "cashflow": {period: cash}}
    monkeypatch.setattr(strategy, "financial_series", lambda kind, *a, **k: values[kind])
    assert strategy.earnings_evidence("600001", TARGET) == strategy.EarningsEvidence(
        current, prior, cash
    )
    values["cashflow"] = {year_ago: replace(cash, period=year_ago)}
    assert strategy.earnings_evidence("600001", TARGET) == strategy.EarningsEvidence(
        current, prior, None
    )


def test_kpl_review_requires_target_day_and_exact_columns(monkeypatch):
    calls = []
    today = int(NOW.timestamp())

    def row(code, opened, moment=today):
        return {"code": code, "zt_time": moment, "raw_columns": {"col_15": "3", "col_16": opened}}

    def ladder(*, pid_type, date, capture_raw):
        calls.append((pid_type, date, capture_raw))
        if pid_type == 3:
            return [
                row("600001", 0),
                row("600002", 0, today - 86_400),
                row("600003", 1),
                row("600003", 0),
                row("600004", 2),
            ]
        return [{"__error__": "limited"}]

    monkeypatch.setattr(strategy, "get_kpl_limit_up_detail", ladder)
    assert strategy.limit_evidence(
        {f"60000{i}": 3 for i in range(1, 5)} | {"600005": 4, "600006": 5}, TARGET
    ) == {"600001": strategy.LimitEvidence(3, False)}
    assert calls == [(3, TARGET.isoformat(), True), (4, TARGET.isoformat(), True)]


def test_strategy_report_bounds_optional_reviews_and_shows_evidence(monkeypatch):
    rows = tuple(
        data.MarketRow(
            f"600{i:03d}",
            "样本",
            "沪市主板",
            1,
            100_000_000,
            pe_ttm=10,
            change_5k=1,
            change_20k=i + 1,
            streak=2,
            seal_amount=5_000_000,
        )
        for i in range(30)
    )
    snapshot = data.MarketSnapshot(TARGET, TARGET, {"沪市主板": 30}, data.ZHB, rows)
    calls = {}
    income = Statement(
        date(2026, 9, 30), date(2026, 10, 20), "利润表", {"revenue": 100, "profit": 20}
    )
    prior = Statement(
        date(2025, 9, 30), date(2025, 10, 20), "利润表", {"revenue": 50, "profit": 10}
    )
    cashflow = Statement(income.period, date(2026, 10, 21), "现金流", {"cfo": 15})

    def roes(codes, target):
        calls["roe"] = codes, target
        return {codes[0]: strategy.RoeEvidence(date(2026, 9, 30), 2)}

    def earnings(code, target):
        calls.setdefault("earnings", []).append((code, target))
        return strategy.EarningsEvidence(income, prior, cashflow)

    def limit(candidates, target):
        calls["limit"] = candidates, target
        return {next(iter(candidates)): strategy.LimitEvidence(3, False)}

    monkeypatch.setattr(val, "lookup_roes", roes)
    monkeypatch.setattr(val, "earnings_evidence", earnings)
    monkeypatch.setattr(val, "limit_evidence", limit)
    report = val.render_strategy_report(snapshot, follow_up=True).markdown("", NOW)
    assert calls["roe"] == ([row.code for row in rows[:12]], TARGET)
    assert calls["earnings"] == [(row.code, TARGET) for row in rows[:4]]
    assert calls["limit"] == ({row.code: 2 for row in rows[-4:]}, TARGET)
    assert "| 2.00%（2026-09-30） | 正 ROE |" in report and "ROE 待核" in report
    assert "营收与归母利润同比增加，经营现金流为正" in report
    assert "| 5.00% | 3 | 否 | 两源计数有差异 |" in report


@pytest.mark.parametrize(
    ("kind", "module", "heading"),
    [
        ("val", val, "全市场策略观察"),
        ("mak", mak, "全市场收盘观察"),
    ],
)
def test_market_runner_writes_upload_compatible_report(
    monkeypatch, tmp_path, kind, module, heading
):
    monkeypatch.setattr("sys.argv", [module.__file__, "-o", str(tmp_path), "--no-upload"])
    monkeypatch.setattr(
        module, "load_market_snapshot", lambda now: data.MarketSnapshot(TARGET, None, {})
    )
    upload_roots = []
    monkeypatch.setattr(
        MarketResearchRunner,
        "_handle_gd_upload",
        lambda self, root, results: upload_roots.append(Path(root)),
    )
    path = Path(MarketResearchRunner(kind, heading, module.build_report).run())
    match = _TYPE_RE.fullmatch(path.name)
    assert match and match.group(1) == kind
    assert path.read_text(encoding="utf-8").startswith(f"# {heading}\n")
    assert upload_roots == [Path(main.__file__).resolve().parent]


def test_market_report_keeps_local_file_and_returns_failure_on_drive_upload_error(
    monkeypatch, tmp_path
):
    from stock_common import sc_report_runner

    monkeypatch.setattr("sys.argv", ["get_val_research_report.py", "-o", str(tmp_path)])
    monkeypatch.setattr(sc_report_runner, "init_gd", lambda _base: (object(), False, "root", False))
    monkeypatch.setattr(sc_report_runner, "upload_type_reports", lambda *_args: 0)
    monkeypatch.setattr(sc_report_runner, "cleanup_gd_proxy", lambda _was_set: None)
    runner = MarketResearchRunner("val", "测试报告", lambda _now: ResearchDocument("测试", [], []))

    with pytest.raises(SystemExit) as result:
        runner.run()

    assert result.value.code == 2
    assert list(tmp_path.glob("*.md"))
    assert runner.upload_status["status"] == "failed"


def test_main_research_selects_market_and_stock_routes(monkeypatch, tmp_path):
    monkeypatch.setattr(
        "sys.argv",
        [
            "main.py",
            "--research",
            "--all",
            "600519",
            "--val",
            "--mak",
            "-o",
            str(tmp_path),
            "--no-upload",
        ],
    )
    called = []

    async def run_script(script, codes, output, no_upload, label):
        called.append((script, codes))
        return script, 0, 0.0, label

    async def no_wait(*args, **kwargs):
        return None

    monkeypatch.setattr(main, "_run_script_async", run_script)
    monkeypatch.setattr(main.asyncio, "sleep", no_wait)
    with pytest.raises(SystemExit) as result:
        asyncio.run(main.main_async())
    assert result.value.code == 0
    assert called == [
        ("get_val_research_report.py", []),
        ("get_mak_research_report.py", []),
        ("get_sht_research_report.py", ["600519"]),
        ("get_med_research_report.py", ["600519"]),
        ("get_lng_research_report.py", ["600519"]),
    ]


def test_market_snapshot_rejects_outdated_zhb_universe_before_fetching_any_rows(monkeypatch):
    monkeypatch.setattr(data, "get_zhb_data_date", lambda: "20261126")
    monkeypatch.setattr(
        data, "get_zhb_market_snapshot", lambda: pytest.fail("opened obsolete ZHB universe")
    )
    monkeypatch.setattr(
        data, "tdx_get_tencent_closing_quotes", lambda *a: pytest.fail("requested stale universe")
    )

    snapshot = data.load_market_snapshot(NOW)

    assert snapshot.source == ""
    assert snapshot.package_day == date(2026, 11, 26)
    assert snapshot.universe_by_board == {}
    assert snapshot.rows == ()
    assert any("早于上一交易日 2026-11-27" in note for note in snapshot.diagnostics)
