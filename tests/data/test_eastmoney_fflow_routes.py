"""Unit tests for Eastmoney money-flow host selection."""

from __future__ import annotations

import random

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
