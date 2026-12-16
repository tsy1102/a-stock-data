import pytest
import pandas as pd
import core.tdx_client as tdx_client
from datetime import datetime
from types import SimpleNamespace
from core.tdx_client import (
    tdx_get_security_bars,
    tdx_get_quote_full,
    tdx_get_index_quote,
    tdx_get_fund_flow,
    tdx_get_history_fund_flow,
    tdx_get_dividend_history,
    tdx_get_eps_from_reports,
    tdx_get_belong_boards,
    tdx_get_board_list,
    tdx_get_board_members,
    tdx_get_all_stocks,
)


@pytest.mark.parametrize(
    ("function", "key", "period", "expected"),
    [
        (tdx_client.tdx_get_security_bars, "D:600519:5", "D", (["close"], [["10"]])),
        (tdx_client.tdx_get_weekly_bars, "W:600519:5", "W", (["close"], [["10"]])),
    ],
)
def test_tdx_breaker_keeps_memory_cache_readable(monkeypatch, function, key, period, expected):
    monkeypatch.setattr(tdx_client, "_TDX_SKIP_BARS", True)
    cache = {key: expected}
    cache_attr = "_TDX_KLINE_CACHE" if period == "D" else "_TDX_WKLINE_CACHE"
    monkeypatch.setattr(tdx_client, cache_attr, cache)

    assert function("600519", count=5) == expected


@pytest.mark.parametrize(
    ("function", "period"),
    [
        (tdx_client.tdx_get_security_bars, "D"),
        (tdx_client.tdx_get_weekly_bars, "W"),
    ],
)
def test_tdx_breaker_keeps_disk_cache_readable(monkeypatch, function, period):
    expected = (["close"], [["10"]])
    monkeypatch.setattr(tdx_client, "_TDX_SKIP_BARS", True)
    monkeypatch.setattr(tdx_client, "_TDX_KLINE_CACHE", {})
    monkeypatch.setattr(tdx_client, "_TDX_WKLINE_CACHE", {})
    monkeypatch.setattr(
        "stock_common.sc_kline_cache.get_cached_kline",
        lambda cached_period, *_: expected if cached_period == period else None,
    )

    assert function("600519", count=5) == expected


@pytest.mark.real_network
def test_tdx_security_bars():
    keys, rows = tdx_get_security_bars("600519", count=5)
    assert rows is not None


@pytest.mark.real_network
def test_tdx_quote_full():
    data = tdx_get_quote_full("600519")
    assert isinstance(data, dict)
    assert "price" in data


@pytest.mark.real_network
def test_tdx_index_quote():
    data = tdx_get_index_quote("sh000001")
    assert isinstance(data, dict)
    assert "price" in data


@pytest.mark.real_network
def test_tdx_fund_flow():
    data = tdx_get_fund_flow("600519")
    if data:
        assert "main_net" in data


@pytest.mark.real_network
def test_tdx_history_fund_flow():
    data = tdx_get_history_fund_flow("600519", days=5)
    assert isinstance(data, list)


@pytest.mark.real_network
def test_tdx_dividend_history():
    data = tdx_get_dividend_history("600519")
    # V16.2.3: None=接口失败（区别于 [] 真无分红）；list=正常返回
    assert isinstance(data, (list, type(None)))


@pytest.mark.real_network
def test_tdx_eps_from_reports():
    data = tdx_get_eps_from_reports("600519")
    if data:
        assert "eps_cur" in data


@pytest.mark.real_network
def test_tdx_belong_boards():
    sh_data = tdx_get_belong_boards("600519")
    sz_data = tdx_get_belong_boards("000001")
    assert isinstance(sh_data, dict) or isinstance(sz_data, dict)


@pytest.mark.real_network
def test_tdx_board_list():
    data = tdx_get_board_list(0)
    assert isinstance(data, list)


@pytest.mark.real_network
def test_tdx_board_members():
    boards = tdx_get_belong_boards("600519")
    if boards and boards.get("industry"):
        board_code = boards["industry"][0]["code"]
        members = tdx_get_board_members(board_code)
        assert isinstance(members, list)


def test_tdx_board_members_sort_by_change_is_applied(monkeypatch):
    class FakeMacClient:
        def get_board_members(self, _board_code):
            return pd.DataFrame(
                [
                    {"code": "600001", "name": "down", "close": 90, "pre_close": 100},
                    {"code": "600002", "name": "up", "close": 110, "pre_close": 100},
                ]
            )

    monkeypatch.setattr(tdx_client, "_get_mac_client", lambda: FakeMacClient())

    sorted_members = tdx_client.tdx_get_board_members("BK001")
    source_order = tdx_client.tdx_get_board_members("BK001", sort_by_change=False)

    assert [member["code"] for member in sorted_members] == ["600002", "600001"]
    assert [member["code"] for member in source_order] == ["600001", "600002"]


def test_tdx_board_members_sort_by_change_applies_to_eastmoney_fallback(monkeypatch):
    source_members = [
        {"code": "600001", "change_pct": -1.0},
        {"code": "600002", "change_pct": 2.0},
    ]
    monkeypatch.setattr(tdx_client, "_get_mac_client", lambda: None)
    monkeypatch.setattr(
        "stock_common.sc_datasource.get_em_board_members", lambda _board_code: source_members
    )

    result = tdx_client.tdx_get_board_members("BK001")

    assert [member["code"] for member in result] == ["600002", "600001"]


@pytest.mark.real_network
def test_tdx_all_stocks():
    data = tdx_get_all_stocks()
    assert isinstance(data, list)


@pytest.mark.parametrize(
    ("timestamp", "expected_date", "expected_status"),
    [
        ("20261124150100", "2026-11-24", "verified"),
        ("2026112415", "", "invalid_or_missing"),
    ],
)
def test_tencent_batch_retains_quote_timestamp_provenance(
    monkeypatch, timestamp, expected_date, expected_status
):
    values = [""] * tdx_client._TENCENT_MIN_FIELDS
    for field, value in (
        ("name", "测试"),
        ("price", "10.0"),
        ("volume_hand", "100"),
        ("change_pct", "0.0"),
        ("quote_timestamp", timestamp),
        ("amount_wan", "0"),
        ("turnover_pct", "0"),
    ):
        values[tdx_client._TENCENT_FIELD_INDEX[field]] = value
    response = SimpleNamespace(text='v_sh600001="' + "~".join(values) + '";')
    monkeypatch.setattr(tdx_client, "_http_get", lambda *_args, **_kwargs: response)
    monkeypatch.setattr(tdx_client, "_TENCENT_BATCH_CACHE", {})
    monkeypatch.setattr(tdx_client, "_TENCENT_BATCH_CACHE_DATE", datetime.now().strftime("%Y%m%d"))

    import core.stock_cache as stock_cache

    monkeypatch.setattr(stock_cache, "read_tencent_batch_l2", lambda *_args, **_kwargs: {})
    monkeypatch.setattr(stock_cache, "persist_tencent_batch_l2", lambda *_args, **_kwargs: None)
    result = tdx_client._tencent_batch_fallback(["600001"])
    quote = result["600001"]

    assert quote["_quote_timestamp_status"] == expected_status
    assert quote["_as_of_date"] == expected_date
    if expected_date:
        assert quote["change_pct"] == 0.0
        assert quote["_field_as_of_dates"]["change_pct"] == expected_date
        assert quote["_field_as_of_dates"]["amount_wan"] == expected_date
        assert quote["_field_as_of_dates"]["turnover_pct"] == expected_date
    else:
        assert quote["_field_as_of_dates"] == {}


@pytest.mark.parametrize("timestamp", ["", "2026112415", "20260230150000", "2026112415000X"])
def test_tencent_quote_timestamp_parser_rejects_invalid_values(timestamp):
    assert tdx_client._parse_tencent_quote_timestamp(timestamp) is None


#!/usr/bin/env python3
"""test_tdx_health.py — V15.5 easy_tdx 适配层单元测试

覆盖:
  - _FREQ_TO_CATEGORY 映射（mootdx freq → easy_tdx category）
  - _easy_market 市场判断（股票/ETF/指数）
  - _EasyTdxAdapter 字段对齐（vol 股→手、pre_close→last_close、finance 去下划线、datetime 列）
  - 空 DataFrame / 异常降级（不崩溃）
离线测试（mock DataFrame，不联网）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import pandas as pd
import pytest

import core.tdx_client as tc

# ── _FREQ_TO_CATEGORY 映射 ──


class TestFreqToCategory:
    def test_day_freq9(self):
        assert tc._FREQ_TO_CATEGORY[9] == 4  # mootdx 9=日线 → easy_tdx DAY

    def test_week_freq5(self):
        assert tc._FREQ_TO_CATEGORY[5] == 5  # WEEK

    def test_min_freqs(self):
        assert tc._FREQ_TO_CATEGORY[0] == 0  # 5min
        assert tc._FREQ_TO_CATEGORY[1] == 1  # 15min
        assert tc._FREQ_TO_CATEGORY[2] == 2  # 30min
        assert tc._FREQ_TO_CATEGORY[3] == 3  # 60min
        assert tc._FREQ_TO_CATEGORY[7] == 7  # 1min

    def test_unknown_freq_default_day(self):
        assert tc._FREQ_TO_CATEGORY.get(999, 4) == 4


# ── _easy_market 市场判断 ──


class TestEasyMarket:
    def test_sh_stock(self):
        assert tc._easy_market("600519") == 1  # 沪市股票

    def test_sz_stock(self):
        assert tc._easy_market("000001") == 0  # 平安银行（深）
        assert tc._easy_market("300750") == 0  # 创业板（深）

    def test_etf_sh(self):
        assert tc._easy_market("510300") == 1  # 沪深300ETF（沪）

    def test_bse(self):
        # V16.2.2: 北交所 8/4/92 段 → 北京（原映射到深圳/上海导致 K 线空响应）
        assert tc._easy_market("832000") == 2
        assert tc._easy_market("430047") == 2
        assert tc._easy_market("920001") == 2
        assert tc._market_prefix("920001") == "bj"

    def test_index_sh(self):
        assert tc._easy_market("000001", is_index=True) == 1  # 上证指数

    def test_index_sz(self):
        assert tc._easy_market("399006", is_index=True) == 0  # 创业板指
        assert tc._easy_market("399001", is_index=True) == 0  # 深证成指


# ── _EasyTdxAdapter 字段对齐 ──


class _MockClient:
    """mock easy_tdx TdxClient。"""

    def __init__(
        self,
        bars_df=None,
        quotes_df=None,
        finance_df=None,
        index_df=None,
        raise_on=None,
        f10_cats_df=None,
        f10_content=None,
    ):
        self.bars_df = bars_df
        self.quotes_df = quotes_df
        self.finance_df = finance_df
        self.index_df = index_df
        self.raise_on = raise_on or set()
        self.closed_flag = False
        self.f10_cats_df = f10_cats_df
        self.f10_content = f10_content

    def get_company_info_category(self, *a, **k):
        if "f10cats" in self.raise_on:
            raise RuntimeError("f10cats fail")
        return self.f10_cats_df

    def get_company_info_content(self, *a, **k):
        if "f10content" in self.raise_on:
            raise RuntimeError("f10content fail")
        return self.f10_content

    def get_security_bars(self, *a, **k):
        if "bars" in self.raise_on:
            raise RuntimeError("bars fail")
        return self.bars_df

    def get_index_bars(self, *a, **k):
        if "index" in self.raise_on:
            raise RuntimeError("index fail")
        return self.index_df

    def get_security_quotes(self, *a, **k):
        if "quotes" in self.raise_on:
            raise RuntimeError("quotes fail")
        return self.quotes_df

    def get_finance_info(self, *a, **k):
        if "finance" in self.raise_on:
            raise RuntimeError("finance fail")
        return self.finance_df

    def close(self):
        self.closed_flag = True


def _make_bars_df(vol=5512752.0, amount=7.3e9):
    return pd.DataFrame(
        [
            {
                "date": "2026-07-31",
                "open": 1330.03,
                "close": 1350.6,
                "high": 1355.72,
                "low": 1325.77,
                "vol": vol,
                "amount": amount,
            }
        ]
    )


class TestAdapterBars:
    def test_vol_stock_to_hand(self):
        """easy_tdx vol(股) → mootdx vol(手) /100。"""
        a = tc._EasyTdxAdapter(_MockClient(bars_df=_make_bars_df(vol=5512752.0)))
        df = a.bars(symbol="600519", frequency=9, offset=1)
        assert abs(df.iloc[0]["vol"] - 55127.52) < 0.01

    def test_datetime_column_added(self):
        a = tc._EasyTdxAdapter(_MockClient(bars_df=_make_bars_df()))
        df = a.bars(symbol="600519")
        assert "datetime" in df.columns
        assert df.iloc[0]["datetime"].startswith("2026-07-31")

    def test_empty_df(self):
        a = tc._EasyTdxAdapter(_MockClient(bars_df=pd.DataFrame()))
        df = a.bars(symbol="600519")
        assert df is not None and df.empty  # 不崩溃

    def test_exception_returns_empty(self):
        a = tc._EasyTdxAdapter(_MockClient(raise_on={"bars"}))
        df = a.bars(symbol="600519")
        assert df is not None and df.empty  # 异常降级为空表


class TestAdapterQuotes:
    def test_pre_close_renamed(self):
        qdf = pd.DataFrame(
            [{"price": 1350.6, "pre_close": 1361.76, "open": 1330.03, "vol": 55127.52}]
        )
        a = tc._EasyTdxAdapter(_MockClient(quotes_df=qdf))
        q = a.quotes(symbol="600519")
        assert "last_close" in q.columns
        assert q.iloc[0]["last_close"] == 1361.76

    def test_empty_quotes(self):
        a = tc._EasyTdxAdapter(_MockClient(quotes_df=pd.DataFrame()))
        q = a.quotes(symbol="600519")
        assert q is not None and q.empty


class TestAdapterFinance:
    def test_columns_underscore_removed(self):
        fdf = pd.DataFrame([{"zong_guben": 12.5e8, "jing_lirun": 2.7e11, "liutong_guben": 12.5e8}])
        a = tc._EasyTdxAdapter(_MockClient(finance_df=fdf))
        f = a.finance(symbol="600519")
        cols = set(f.columns)
        assert "zongguben" in cols and "jinglirun" in cols and "liutongguben" in cols
        assert "net_profit" not in cols

    def test_empty_finance(self):
        a = tc._EasyTdxAdapter(_MockClient(finance_df=pd.DataFrame()))
        f = a.finance(symbol="600519")
        assert f is not None and f.empty


class TestAdapterIndexBars:
    def test_index_bars_basic(self):
        idf = pd.DataFrame(
            [
                {
                    "date": "2026-07-31",
                    "open": 3820.0,
                    "close": 3832.26,
                    "high": 3840.0,
                    "low": 3810.0,
                    "vol": 5e8,
                    "amount": 5e11,
                }
            ]
        )
        a = tc._EasyTdxAdapter(_MockClient(index_df=idf))
        df = a.index_bars(symbol="000001", frequency=9)
        assert len(df) == 1
        assert df.iloc[0]["close"] == 3832.26
        assert "datetime" in df.columns


class TestAdapterClose:
    def test_close_propagates(self):
        mc = _MockClient()
        a = tc._EasyTdxAdapter(mc)
        a.close()
        assert a.closed is True
        assert mc.closed_flag is True


class TestAdapterF10:
    """V16.3 O: F10C/F10 代理（0x02CF 分类目录 + 0x02D0 内容切片）。"""

    def _cats(self, start_nan=False):
        rows = [
            {"name": "最新提示", "filename": "000100.txt", "start": "0", "length": "1000"},
            {"name": "财务分析", "filename": "000100.txt", "start": "1000", "length": "500"},
        ]
        if start_nan:
            rows[1]["start"] = float("nan")
        return pd.DataFrame(rows)

    def test_f10c_returns_category_list(self):
        a = tc._EasyTdxAdapter(_MockClient(f10_cats_df=self._cats()))
        cats = a.F10C(symbol="000100")
        assert len(cats) == 2
        assert cats[1]["name"] == "财务分析"
        assert cats[1]["start"] == "1000"

    def test_f10c_empty_df_returns_empty_list(self):
        a = tc._EasyTdxAdapter(_MockClient(f10_cats_df=pd.DataFrame()))
        assert a.F10C(symbol="000100") == []

    def test_f10_returns_content_for_matching_category(self):
        mc = _MockClient(f10_cats_df=self._cats(), f10_content="财务分析文本")
        a = tc._EasyTdxAdapter(mc)
        assert a.F10(symbol="000100", name="财务分析") == "财务分析文本"

    def test_f10_unknown_category_returns_empty(self):
        a = tc._EasyTdxAdapter(_MockClient(f10_cats_df=self._cats(), f10_content="x"))
        assert a.F10(symbol="000100", name="不存在的分类") == ""

    def test_f10_nan_start_skips_row(self):
        """NaN start/length 行跳过而非整体失败（V16.3 O 修复）。"""
        mc = _MockClient(f10_cats_df=self._cats(start_nan=True), f10_content="财务分析文本")
        a = tc._EasyTdxAdapter(mc)
        assert a.F10(symbol="000100", name="财务分析") == ""

    def test_f10_exception_returns_empty(self):
        a = tc._EasyTdxAdapter(_MockClient(f10_cats_df=self._cats(), raise_on={"f10content"}))
        assert a.F10(symbol="000100", name="财务分析") == ""


class TestGrossMarginAndRoeEpsContract:
    """V16.3 O: get_gross_margin_and_roe F10 路径返回契约含 eps 键（main_indicators）。

    canonical 的 eps 离线兜底依赖该键；新浪 fallback 分支无 eps 键（调用方 .get() 容缺）。
    """

    def test_f10_path_returns_eps_and_roe(self):
        fake = {
            "profitability": [{"营业毛利率": "12.4975", "加权净资产收益率": "2.47"}],
            "main_indicators": [{"period": "2026-03-31", "基本每股收益(元)": "0.0692"}],
        }
        from unittest.mock import patch

        with patch("core.tdx_client.tdx_get_financial_analysis", return_value=fake):
            from stock_common.sc_datasource import get_gross_margin_and_roe

            out = get_gross_margin_and_roe("F10TEST01")
            assert out is not None
            assert out["roe"] == 2.47
            assert out["gross_margin"] == 12.4975
            assert out["eps"] == 0.0692


# ── 服务器白名单 ──


class TestServerWhitelist:
    def test_primary_host_known(self):
        assert tc._EASY_TDX_PRIMARY_HOST == "180.153.18.170"

    def test_preferred_hosts_contains_primary(self):
        assert tc._EASY_TDX_PREFERRED_HOSTS[0] == tc._EASY_TDX_PRIMARY_HOST
        assert len(tc._EASY_TDX_PREFERRED_HOSTS) >= 1
