from scripts.audit_historical_source_paths import document_candidates, normalize_location, walk


def test_walk_preserves_nested_array_paths():
    assert list(walk({"payload": [{"value": 1}]})) == [
        ("payload", "payload"),
        ("value", "payload[].value"),
    ]


def test_only_stock_map_ids_are_normalized():
    assert normalize_location("raw_kpl.json", "stocks.600519.amount") == "stocks.{stock}.amount"
    assert (
        normalize_location("raw_market_sources.json", "stocks.600519.amount")
        == "stocks.600519.amount"
    )
    assert normalize_location("raw_kpl.json", "stocks") == "stocks"


def test_document_candidates_keep_distinct_products_and_methods():
    candidates = document_candidates({"TTMPeRate", "amplitude", "market_cap"})
    assert any(
        section == "12.17" and method == "GetStockPanKou"
        for section, method, _ in candidates["TTMPeRate"]
    )
    assert any(
        section == "Levistock method table" and method == "sector_ranking_kph"
        for section, method, _ in candidates["market_cap"]
    )
    assert len({method for _, method, _ in candidates["amplitude"]}) > 1
