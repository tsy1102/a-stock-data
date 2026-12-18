import json

from scripts.audit_ambiguous_legacy_interfaces import EVIDENCE, REFERENCE, audit


def test_historical_scopes_keep_distinct_interfaces():
    result = audit(REFERENCE.read_text(encoding="utf-8"), json.loads(EVIDENCE.read_text("utf-8")))
    assert set(result) == {"market_cap", "turnover_rate", "Theme"}
    assert "row[10]" in result["market_cap"][1]["scope"]
    assert "row[9]" in result["turnover_rate"][1]["scope"]
    assert "Index / NewGetList" in result["Theme"][1]["scope"]
    assert all(len({entry["scope"] for entry in rows}) == 2 for rows in result.values())
