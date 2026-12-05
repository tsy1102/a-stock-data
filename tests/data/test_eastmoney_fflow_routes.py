"""Unit tests for Eastmoney money-flow host selection."""

from __future__ import annotations

import random

import requests

import core.stock_cache as stock_cache
from stock_common.sc_datasource import _eastmoney


def test_em_fflow_request_applies_shuffled_primary_hosts(monkeypatch):
    hosts = (
        "push2delay.eastmoney.com",
        "push2his.eastmoney.com",
        "push2.eastmoney.com",
    )
    monkeypatch.setattr(_eastmoney, "_FFLOW_HOSTS", hosts)
    monkeypatch.setattr(random, "shuffle", lambda items: items.reverse())
    requests = []
    response = object()

    def fake_em_get(url, **kwargs):
        requests.append(url)
        return response

    monkeypatch.setattr(_eastmoney, "em_get", fake_em_get)

    result = _eastmoney._em_fflow_request("/api/qt/stock/fflow/daykline/get", {})

    assert result is response
    assert requests == ["https://push2his.eastmoney.com/api/qt/stock/fflow/daykline/get"]


def test_em_fflow_request_keeps_history_route_first(monkeypatch):
    monkeypatch.setattr(
        _eastmoney,
        "_FFLOW_HOSTS",
        (
            "push2delay.eastmoney.com",
            "push2his.eastmoney.com",
            "push2.eastmoney.com",
        ),
    )

    def fail_if_shuffled(items):
        raise AssertionError("historical requests must keep Push2His first")

    monkeypatch.setattr(random, "shuffle", fail_if_shuffled)
    requests = []
    response = object()

    def fake_em_get(url, **kwargs):
        requests.append(url)
        return response

    monkeypatch.setattr(_eastmoney, "em_get", fake_em_get)

    result = _eastmoney._em_fflow_request("/api/qt/stock/fflow/daykline/get", {}, prefer_his=True)

    assert result is response
    assert requests == ["https://push2his.eastmoney.com/api/qt/stock/fflow/daykline/get"]


def test_em_fflow_request_stops_after_remote_disconnect(monkeypatch):
    hosts = (
        "push2delay.eastmoney.com",
        "push2his.eastmoney.com",
        "push2.eastmoney.com",
    )
    monkeypatch.setattr(_eastmoney, "_FFLOW_HOSTS", hosts)
    monkeypatch.setattr(random, "shuffle", lambda _items: None)
    requests_seen = []

    def fail_after_request(url, **kwargs):
        requests_seen.append(url)
        raise requests.exceptions.ConnectionError("RemoteDisconnected")

    monkeypatch.setattr(_eastmoney, "em_get", fail_after_request)

    result = _eastmoney._em_fflow_request("/api/qt/stock/fflow/daykline/get", {})

    assert result is None
    assert requests_seen == ["https://push2delay.eastmoney.com/api/qt/stock/fflow/daykline/get"]


def test_em_fflow_request_stops_after_local_cooldown_or_rate_limit(monkeypatch):
    hosts = (
        "push2delay.eastmoney.com",
        "push2his.eastmoney.com",
        "push2.eastmoney.com",
    )
    monkeypatch.setattr(_eastmoney, "_FFLOW_HOSTS", hosts)
    monkeypatch.setattr(random, "shuffle", lambda _items: None)
    requests_seen = []

    def blocked_before_response(url, **kwargs):
        requests_seen.append(url)
        return None

    monkeypatch.setattr(_eastmoney, "em_get", blocked_before_response)

    result = _eastmoney._em_fflow_request("/api/qt/stock/fflow/daykline/get", {})

    assert result is None
    assert requests_seen == ["https://push2delay.eastmoney.com/api/qt/stock/fflow/daykline/get"]


def test_em_fflow_request_allows_one_dns_fallback(monkeypatch):
    hosts = (
        "push2delay.eastmoney.com",
        "push2his.eastmoney.com",
        "push2.eastmoney.com",
    )
    monkeypatch.setattr(_eastmoney, "_FFLOW_HOSTS", hosts)
    requests_seen = []
    response = object()

    def dns_then_ok(url, **kwargs):
        requests_seen.append(url)
        if len(requests_seen) == 1:
            raise requests.exceptions.ConnectionError("getaddrinfo failed")
        return response

    monkeypatch.setattr(_eastmoney, "em_get", dns_then_ok)

    result = _eastmoney._em_fflow_request("/api/qt/stock/fflow/daykline/get", {}, prefer_his=True)

    assert result is response
    assert requests_seen == [
        "https://push2his.eastmoney.com/api/qt/stock/fflow/daykline/get",
        "https://push2delay.eastmoney.com/api/qt/stock/fflow/daykline/get",
    ]


def test_em_fflow_request_stops_after_alternate_dns_failure(monkeypatch):
    hosts = (
        "push2delay.eastmoney.com",
        "push2his.eastmoney.com",
        "push2.eastmoney.com",
    )
    monkeypatch.setattr(_eastmoney, "_FFLOW_HOSTS", hosts)
    requests_seen = []

    def dns_failure(url, **kwargs):
        requests_seen.append(url)
        raise requests.exceptions.ConnectionError("getaddrinfo failed")

    monkeypatch.setattr(_eastmoney, "em_get", dns_failure)

    result = _eastmoney._em_fflow_request("/api/qt/stock/fflow/daykline/get", {}, prefer_his=True)

    assert result is None
    assert requests_seen == [
        "https://push2his.eastmoney.com/api/qt/stock/fflow/daykline/get",
        "https://push2delay.eastmoney.com/api/qt/stock/fflow/daykline/get",
    ]


def test_minute_fund_flow_parses_observed_six_column_rows(monkeypatch):
    monkeypatch.setattr(stock_cache, "_DISABLE_CACHE", True)
    calls = []

    class FakeResponse:
        def json(self):
            return {
                "data": {
                    "klines": [
                        "2026-12-04 09:31,100,20,30,40,10",
                        "2026-12-04 09:32,101,21,31,41",
                    ]
                }
            }

    def fake_request(path, params):
        calls.append((path, params))
        return FakeResponse()

    monkeypatch.setattr(_eastmoney, "_em_fflow_request", fake_request)

    result = _eastmoney.get_eastmoney_minute_fund_flow("600519")

    assert len(calls) == 1
    assert calls[0][0] == "/api/qt/stock/fflow/kline/get"
    assert calls[0][1]["fields2"] == "f51,f52,f53,f54,f55,f56"
    assert result == [
        {
            "time": "2026-12-04 09:31",
            "main_net_inflow": 100.0,
            "small_net_inflow": 20.0,
            "medium_net_inflow": 30.0,
            "large_net_inflow": 40.0,
            "super_net_inflow": 10.0,
        }
    ]
