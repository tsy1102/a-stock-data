# -*- coding: utf-8 -*-
"""tests/test_field_routing.py — V12.6 field routing classification tests

Validates the REQUIRES_REALTIME_HTTP and ZHB_SUFFICIENT sets defined in
data_provider.py, plus the helper functions:
  - is_realtime_http_field()
  - is_zhb_sufficient_field()

These tests are pure-python, do not touch network, and do not depend on
ZHB files being installed.
"""

from __future__ import annotations

import os
import sys
import unittest
from contextlib import ExitStack, contextmanager
from datetime import datetime
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import core.data_provider as dp


class _FixedDateTime(datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 10, 19, 12, 0, tzinfo=tz)


@contextmanager
def _offline_canonical_sources():
    """Keep canonical assembly tests independent of ZHB files and live providers."""
    patches = {
        "stock_common.stock_calendar.is_workday": False,
        "stock_common.get_zhb_single_stock_data": {},
        "core.zhb_client.get_zhb": None,
        "core.zhb_client.get_stock_name_from_zhb": None,
        "core.zhb_client.get_stock_name_from_zhb_offline_only": None,
        "core.zhb_client.cache_stock_name_from_network": None,
        "core.tdx_client.tdx_get_quote_full": {},
        "core.tdx_client.tdx_get_fund_flow": {},
        "core.tdx_client.tdx_get_finance_info": {},
        "core.tdx_client.tdx_get_belong_boards": {},
        "core.tdx_client.tdx_get_share_capital": {},
        "stock_common.get_tencent_quote": {},
        "stock_common.get_em_industry_l2": "",
        "stock_common.sc_datasource.get_em_quote_full_delay": {},
        "stock_common.sc_datasource.get_em_quote_full": {},
        "stock_common.sc_datasource.get_em_fund_flow_multiday": {},
        "stock_common.sc_datasource.get_gross_margin_and_roe": {},
        "stock_common.sc_datasource.get_sina_financial_report": [],
        "stock_common.sc_datasource.get_tdx_day_tail": {},
        "stock_common.sc_datasource.get_stock_permanent_info": {},
        "stock_common.sc_capital_cache.get_share_capital": {},
        "core.eltdx_adapter.get_eltdx_shortline_for_code": {},
        "stock_common.sc_network._quick_request": None,
        "stock_common.sc_network._do_request": None,
    }
    with ExitStack() as stack:
        for target, result in patches.items():
            stack.enter_context(mock.patch(target, return_value=result))
        stack.enter_context(mock.patch.object(dp, "get_stock_basic_info_from_zhb", return_value={}))
        stack.enter_context(mock.patch.object(dp, "get_stock_price", return_value=0))
        stack.enter_context(mock.patch("stock_common._quick_request", return_value=None))
        yield


class TestRealtimeHttpField(unittest.TestCase):
    """Fields that MUST use HTTP real-time API."""

    def test_quote_fields_are_realtime(self):
        """Quote-class fields must be in REQUIRES_REALTIME_HTTP."""
        for f in ["price", "change_pct", "amount", "volume", "open", "high", "low", "prev_close"]:
            self.assertTrue(
                dp.is_realtime_http_field(f),
                f"{f} should be realtime HTTP field",
            )

    def test_fund_flow_fields_are_realtime(self):
        """Fund-flow fields must be in REQUIRES_REALTIME_HTTP."""
        for f in [
            "main_net_buy_hands",
            "main_net_buy_amount",
            "main_net_buy_hands_1d",
            "main_net_buy_amount_1d",
        ]:
            self.assertTrue(
                dp.is_realtime_http_field(f),
                f"{f} should be realtime HTTP field",
            )

    def test_valuation_fields_not_in_realtime(self):
        """Valuation fields must NOT be marked realtime HTTP (use ZHB)."""
        for f in ["pe_ttm", "pb", "dividend_yield"]:
            self.assertFalse(
                dp.is_realtime_http_field(f),
                f"{f} should NOT be realtime (T-1 is OK)",
            )

    def test_unknown_field_defaults_to_false(self):
        """Unknown field name returns False (safe default)."""
        self.assertFalse(dp.is_realtime_http_field("not_a_real_field"))


class TestCanonicalDayTailValidation(unittest.TestCase):
    @staticmethod
    def _load_with_day_tail(day_tail):
        from datetime import date

        snapshot = {"price": 10.0, "change_pct": 0.0, "prev_close": 9.8}
        with ExitStack() as stack:
            stack.enter_context(_offline_canonical_sources())
            stack.enter_context(mock.patch.object(dp, "datetime", _FixedDateTime))
            stack.enter_context(
                mock.patch("stock_common.get_zhb_single_stock_data", return_value=snapshot)
            )
            stack.enter_context(
                mock.patch("stock_common.sc_datasource.get_zhb_data_date", return_value="20261019")
            )
            stack.enter_context(
                mock.patch(
                    "core.canonical_metadata.filter_zhb_snapshot_fields",
                    side_effect=lambda raw, *_args, **_kwargs: dict(raw),
                )
            )
            stack.enter_context(
                mock.patch(
                    "stock_common.stock_calendar.latest_market_data_date",
                    return_value=date(2026, 10, 19),
                )
            )
            day_tail_mock = mock.Mock(return_value=day_tail)
            stack.enter_context(
                mock.patch("stock_common.sc_datasource.get_tdx_day_tail", new=day_tail_mock)
            )
            cdata = dp.get_canonical_stock_data("600519")
            if not day_tail_mock.called:
                raise AssertionError("canonical assembly did not query the mocked TDX .day tail")
            return cdata

    def test_rejects_stale_or_inconsistent_day_tail(self):
        invalid_tails = (
            {"date": 20260924, "price": 10.0, "open": 9.8, "high": 10.2, "low": 9.7},
            {"date": 20261019, "price": 9.9, "open": 9.8, "high": 10.2, "low": 9.7},
            {"date": 20261019, "price": 10.0, "open": 9.8, "high": 10.2, "low": 10.1},
        )

        for day_tail in invalid_tails:
            with self.subTest(day_tail=day_tail):
                cdata = self._load_with_day_tail(day_tail)
                self.assertEqual((cdata.open, cdata.high, cdata.low), (0.0, 0.0, 0.0))
                self.assertNotIn("open", cdata.field_as_of_dates)
                self.assertNotIn("high", cdata.field_as_of_dates)
                self.assertNotIn("low", cdata.field_as_of_dates)

    def test_accepts_same_day_bar_when_close_matches_canonical_price(self):
        day_tail = {
            "date": 20261019,
            "price": 10.0,
            "open": 9.8,
            "high": 10.2,
            "low": 9.7,
        }

        cdata = self._load_with_day_tail(day_tail)

        self.assertEqual(
            (cdata.open, cdata.high, cdata.low),
            (9.8, 10.2, 9.7),
            f"price={cdata.price}, sources={cdata.field_sources}, dates={cdata.field_as_of_dates}",
        )
        self.assertEqual(
            {field: cdata.field_as_of_dates[field] for field in ("open", "high", "low")},
            {"open": "2026-10-19", "high": "2026-10-19", "low": "2026-10-19"},
        )


class TestZhbSufficientField(unittest.TestCase):
    """Fields that ZHB alone is sufficient for (no HTTP needed)."""

    def test_valuation_fields_zhb_sufficient(self):
        for f in ["pe_ttm", "pe_dynamic", "pb", "dividend_yield"]:
            self.assertTrue(
                dp.is_zhb_sufficient_field(f),
                f"{f} should be ZHB sufficient",
            )

    def test_finance_fields_zhb_sufficient(self):
        for f in ["net_profit", "revenue", "roe", "eps"]:
            self.assertTrue(
                dp.is_zhb_sufficient_field(f),
                f"{f} should be ZHB sufficient",
            )

    def test_share_capital_fields_zhb_sufficient(self):
        for f in ["total_shares", "float_shares", "mcap"]:
            self.assertTrue(
                dp.is_zhb_sufficient_field(f),
                f"{f} should be ZHB sufficient",
            )

    def test_sector_fields_zhb_sufficient(self):
        for f in ["industry", "industry_code", "board", "concept"]:
            self.assertTrue(
                dp.is_zhb_sufficient_field(f),
                f"{f} should be ZHB sufficient",
            )

    def test_historical_change_fields_zhb_sufficient(self):
        for f in ["change_5d", "change_10d", "change_20d", "change_ytd"]:
            self.assertTrue(
                dp.is_zhb_sufficient_field(f),
                f"{f} should be ZHB sufficient",
            )

    def test_realtime_fields_NOT_zhb_sufficient(self):
        """Realtime fields should NOT be in ZHB_SUFFICIENT
        (they need HTTP, not ZHB-only)."""
        for f in ["price", "change_pct", "amount"]:
            self.assertFalse(
                dp.is_zhb_sufficient_field(f),
                f"{f} should NOT be ZHB sufficient (needs HTTP)",
            )


class TestSetsDisjoint(unittest.TestCase):
    """REQUIRES_REALTIME_HTTP and ZHB_SUFFICIENT must be disjoint."""

    def test_sets_have_no_overlap(self):
        overlap = dp.REQUIRES_REALTIME_HTTP & dp.ZHB_SUFFICIENT
        self.assertEqual(
            overlap,
            set(),
            f"REQUIRES_REALTIME_HTTP and ZHB_SUFFICIENT must be disjoint, "
            f"but overlap = {overlap}",
        )


class TestCanonicalDataAPI(unittest.TestCase):
    """V15 Unified Canonical Data API Tests."""

    def test_market_snapshot_em_fallback_hides_adapter_metadata(self):
        quotes = {
            "600519": {
                "price": 1500.0,
                "_source_as_of_date": "2026-11-24",
                "_source_as_of_date_status": "verified",
            }
        }
        with mock.patch("stock_common.is_zhb_data_fresh", return_value=False):
            with mock.patch("stock_common.get_em_batch_quotes", return_value=quotes) as fetch:
                snapshot = dp.get_market_snapshot(["600519"])

        self.assertEqual(snapshot, {"600519": {"price": 1500.0}})
        fetch.assert_called_once_with(["600519"])

    def test_accessor_uses_canonical_realtime_gate(self):
        """拆分后的访问器应调用 canonical 路由，且盘中走 TDX fallback。"""
        from unittest.mock import patch

        from core import _accessors
        import core.stock_cache as stock_cache

        with patch.object(stock_cache, "_DISABLE_CACHE", True):
            with patch.object(dp, "_should_use_zhb_for_realtime", return_value=False) as route:
                with patch("core.tdx_client.tdx_get_quote_full", return_value={"change_pct": 2.5}):
                    self.assertEqual(_accessors.get_change_pct("600519"), 2.5)
        route.assert_called_once_with()

    def test_get_canonical_stock_data_returns_dataclass(self):
        with _offline_canonical_sources():
            with mock.patch("stock_common.sc_fuyao.is_fuyao_enabled", return_value=False):
                cdata = dp.get_canonical_stock_data("600519")
        self.assertEqual(cdata.code, "600519")
        self.assertTrue(hasattr(cdata, "price"))
        self.assertTrue(hasattr(cdata, "pe_ttm"))
        self.assertTrue(hasattr(cdata, "data_source"))
        self.assertTrue(hasattr(cdata, "time_anchor"))

    def test_canonical_stock_data_to_dict(self):
        with _offline_canonical_sources():
            with mock.patch("stock_common.sc_fuyao.is_fuyao_enabled", return_value=False):
                cdata = dp.get_canonical_stock_data("600519")
        d = cdata.to_dict()
        self.assertIsInstance(d, dict)
        self.assertEqual(d["code"], "600519")
        self.assertIn("price", d)

    def test_push2_eps_ttm_populates_canonical_and_legacy_alias(self):
        value = 0.206361573
        with _offline_canonical_sources():
            with mock.patch("stock_common.sc_fuyao.is_fuyao_enabled", return_value=False):
                with mock.patch.object(dp, "_PD_EXTRA_CACHE", {}):
                    with mock.patch(
                        "stock_common.sc_datasource.get_em_quote_full_delay",
                        return_value={"eps_ttm": value},
                    ):
                        cdata = dp.get_canonical_stock_data("600519")

        self.assertEqual(cdata.eps_ttm, value)
        self.assertEqual(cdata.eps_deduct_ttm, value)

    def test_graceful_circuit_breaker_fallback(self):
        """当 TDX/腾讯/东财全部抛异常时，get_canonical_stock_data 不抛异常并降级为 ZHB。"""
        from unittest.mock import patch

        # data_provider 函数内 `from stock_common import get_tencent_quote`，patch 包属性
        with _offline_canonical_sources():
            with patch("stock_common.get_zhb_single_stock_data", return_value={"price": 100.0}):
                with patch("stock_common.sc_datasource.get_zhb_data_date", return_value="20261019"):
                    with patch("stock_common.sc_datasource.zhb_field_safe", return_value=True):
                        with patch.object(dp, "datetime", _FixedDateTime):
                            self._assert_circuit_breaker_falls_back_to_zhb(patch)

    def _assert_circuit_breaker_falls_back_to_zhb(self, patch):
        with patch("stock_common.sc_fuyao.is_fuyao_enabled", return_value=False):
            with patch(
                "core.tdx_client.tdx_get_quote_full",
                side_effect=RuntimeError("Circuit Breaker Open"),
            ):
                with patch("stock_common.get_tencent_quote", return_value={}):
                    with patch(
                        "stock_common.sc_datasource.get_em_quote_full_delay", return_value={}
                    ):
                        with patch("stock_common.sc_datasource.get_em_quote_full", return_value={}):
                            cdata = dp.get_canonical_stock_data("600519", force_realtime=True)
                            self.assertIsNotNone(cdata)
                            self.assertEqual(cdata.code, "600519")
                            self.assertEqual(cdata.data_source, "zhb")
                            self.assertEqual(cdata.quote_date, "2026-10-19")
                            self.assertEqual(cdata.field_as_of_dates["price"], "2026-10-19")
                            self.assertEqual(cdata.time_anchor, "t_day")
                            self.assertTrue(cdata.collected_at)
                            self.assertEqual(cdata.field_sources["price"], "zhb:cache")


class TestZtStreakInfo(unittest.TestCase):
    def test_normalizes_zhb_values_and_rejects_fractional_streak(self):
        payload = {
            "zt_lianban": 2.5,
            "zt_type": None,
            "zt_seal_amount": "1250.5",
            "zt_seal_amount_1d": "invalid",
            "zt_seal_amount_2d": 900,
        }
        with mock.patch(
            "stock_common.sc_datasource.get_zhb_single_stock_data", return_value=payload
        ) as fetch:
            result = dp.get_zt_streak_info("600000")

        fetch.assert_called_once_with("600000")
        self.assertEqual(result["zt_lianban"], 0)
        self.assertEqual(result["zt_type"], -1)
        self.assertEqual(result["zt_seal_amount"], 1250.5)
        self.assertEqual(result["zt_seal_amount_1d"], 0.0)
        self.assertEqual(result["zt_seal_amount_2d"], 900.0)


if __name__ == "__main__":
    unittest.main()
