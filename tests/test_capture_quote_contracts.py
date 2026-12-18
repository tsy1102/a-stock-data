from types import SimpleNamespace

import pytest

import stock_common
from scripts.capture_http_collectors import collect_sina, collect_tencent


@pytest.mark.parametrize("source", ["sina", "tencent"])
@pytest.mark.parametrize("case", ["valid", "empty", "wrong_symbol", "bad_date", "short"])
def test_quote_capture_rejects_invalid_responses(monkeypatch, source, case):
    code = "920118"
    fields = ["0"] * 34
    fields[0] = "sample"
    fields[2] = code
    fields[30] = "2026-12-17" if source == "sina" else "20261217150000"
    variable = "hq_str_bj920118" if source == "sina" else "v_bj920118"
    separator = "," if source == "sina" else "~"
    if case == "wrong_symbol":
        if source == "sina":
            variable = "hq_str_sh600519"
        else:
            fields[2] = "600519"
    elif case == "bad_date":
        fields[30] = "invalid"
    elif case == "short":
        fields = fields[:3]
    payload = "" if case == "empty" else separator.join(fields)
    response = SimpleNamespace(text=f'{variable}="{payload}";')
    monkeypatch.setattr(stock_common, "_quick_request", lambda *_args, **_kwargs: response)
    collector = collect_sina if source == "sina" else collect_tencent
    result = collector([{"code": code}])["stocks"][code]
    if case == "valid":
        assert result["fields"] == fields
    else:
        assert "__error__" in result
        assert "fields" not in result
