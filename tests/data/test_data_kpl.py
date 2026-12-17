from __future__ import annotations

from typing import Any
from unittest.mock import patch

import pytest

from core import stock_cache
from stock_common import sc_kpl


def test_market_sentiment_cache_uses_integer_ttl() -> None:
    cache_writes = []
    response = {
        "errcode": "0",
        "info": [{"ztjs": "74", "df_num": "4", "strong": "63", "lbgd": "4"}],
        "tip": "ok",
    }

    with patch.object(stock_cache, "_DISABLE_CACHE", False):
        with patch.object(stock_cache, "get_cache", return_value=None):
            with patch.object(
                stock_cache,
                "set_cache",
                side_effect=lambda *args, **kwargs: cache_writes.append((args, kwargs)),
            ):
                with patch.object(sc_kpl, "_post", return_value=response):
                    result = sc_kpl.get_kpl_market_sentiment()

    assert result == {"ztjs": 74, "df_num": 4, "strong": 63, "lbgd": 4, "day": "", "tip": "ok"}
    assert len(cache_writes) == 1
    args, kwargs = cache_writes[0]
    assert args[:2] == ("kpl_sentiment_v2", "get_kpl_market_sentiment")
    assert args[3] == stock_cache.TTL["kpl_sentiment"]
    assert isinstance(args[3], int)
    assert kwargs["trading_day"] is True


def test_market_adapter_can_capture_raw_response_fields() -> None:
    response = {
        "errcode": "0",
        "list": {
            "SZJS": "20",
            "XDJS": "5",
            "future_field": "kept",
            "nested": {"flag": True},
        },
    }
    with patch.object(sc_kpl, "_post", return_value=response):
        result = sc_kpl.get_kpl_up_down(capture_raw=True)

    assert result["rise_num"] == 20
    assert result["__raw_response__"] == response
    assert result["raw_response:list.SZJS"] == "20"
    assert result["raw_response:list.future_field"] == "kept"
    assert result["raw_response:list.nested.flag"] is True


def test_kpl_detail_capture_preserves_raw_columns_and_pid_type() -> None:
    row = [
        "600000",
        "浦发银行",
        "raw_2",
        "raw_3",
        1790645140,
        "概念",
        10,
        11,
        12,
        13,
        14,
        15,
        "行业",
        16,
        17,
        18,
        19,
        20,
        "raw_18",
        "BK0001",
        21,
    ]
    with patch.object(sc_kpl, "_post", return_value={"errcode": "0", "info": [[row]]}):
        result = sc_kpl.get_kpl_limit_up_detail(pid_type=3, capture_raw=True)

    assert len(result) == 1
    assert result[0]["pid_type"] == 3
    assert result[0]["raw_columns"]["col_02"] == "raw_2"
    assert result[0]["raw_columns"]["col_20"] == 21
    assert result[0]["__raw_row__"] == row


@pytest.mark.parametrize(
    ("day", "host", "controller"),
    [(None, "hwhq", "HomeDingPan"), ("2026-12-04", "his", "HisHomeDingPan")],
)
def test_kpl_detail_routes_live_and_historical_requests(day, host, controller) -> None:
    with patch.object(sc_kpl, "_post", return_value={"errcode": "0", "info": []}) as post:
        assert sc_kpl.get_kpl_limit_up_detail(date=day) == []
    actual_host, params = post.call_args.args
    assert actual_host == host
    assert params["c"] == controller
    assert params.get("Day") == day


def test_kpl_plate_strength_capture_preserves_source_columns() -> None:
    row = ["BK0001", "AI", 1, 2, 3, 4, 5, 6, 7, 8, 9, "skip", 10, 11, 12, 13, 14]
    with patch.object(sc_kpl, "_post", return_value={"errcode": "0", "list": [row]}) as post:
        result = sc_kpl.get_kpl_plate_strength(capture_raw=True)

    assert result[0]["code"] == "BK0001"
    assert result[0]["pe_next"] == 14
    assert result[0]["raw_columns"]["col_12"] == 10
    assert result[0]["__raw_row__"] == row
    post.assert_called_once()
    assert post.call_args.args[0] == "hq"
    assert post.call_args.args[1]["Type"] == 1
    assert "Date" not in post.call_args.args[1]


def test_kpl_plate_strength_explicit_date_uses_historical_endpoint() -> None:
    row = ["801001", "芯片", 165619, 10.727, 0.743, 1, 2, 3, 4, 1.3, 5, 10.19, 6, 7, 8, 9, 10]
    date_evidence: dict[str, Any] = {}
    with patch.object(
        sc_kpl,
        "_post",
        return_value={"errcode": "0", "Day": ["2026-11-27"], "list": [row]},
    ) as post:
        result = sc_kpl.get_kpl_plate_strength(
            top_n=60,
            date="20261127",
            capture_raw=True,
            date_evidence_out=date_evidence,
        )

    assert result[0]["code"] == "801001"
    assert "strength" not in result[0]
    assert "main_inflow" not in result[0]
    assert result[0]["raw_columns"]["col_11"] == 10.19
    assert result[0]["raw_columns"]["col_02"] == 165619
    post.assert_called_once()
    assert post.call_args.args[0] == "his"
    params = post.call_args.args[1]
    assert params["Type"] == 5
    assert params["Date"] == "2026-11-27"
    assert params["RStart"] == "0925"
    assert params["REnd"] == "1500"
    assert params["st"] == 60
    assert date_evidence == {
        "requested_date": "2026-11-27",
        "response_day": ["2026-11-27"],
    }


def test_kpl_plate_strength_empty_historical_result_does_not_fallback_to_live() -> None:
    with patch.object(
        sc_kpl,
        "_post",
        return_value={"errcode": "0", "Day": "2026-11-27", "list": []},
    ) as post:
        result = sc_kpl.get_kpl_plate_strength(date="2026-11-27")

    assert result == []
    post.assert_called_once()
    assert post.call_args.args[0] == "his"


def test_kpl_plate_strength_rejects_historical_response_for_wrong_date() -> None:
    with patch.object(
        sc_kpl,
        "_post",
        return_value={"errcode": "0", "Day": ["2026-12-01"], "list": []},
    ) as post:
        with pytest.raises(RuntimeError, match="historical response day mismatch"):
            sc_kpl.get_kpl_plate_strength(date="2026-11-27")

    post.assert_called_once()
    assert post.call_args.args[0] == "his"
