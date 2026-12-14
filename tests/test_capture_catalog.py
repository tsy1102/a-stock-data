from scripts import capture_catalog
from scripts.capture_field_probe import build_collectors


def test_capture_catalog_covers_every_registered_collector_and_contract():
    collector_names = set(build_collectors())

    assert collector_names == set(capture_catalog.SOURCE_SCHEME)
    assert capture_catalog.FULL_POOL_STOCK_SOURCES <= collector_names
    assert set(capture_catalog.SOURCE_REQUIRED_PATHS) <= collector_names
    assert set(capture_catalog.NON_RAW_SOURCE_STATUS) <= collector_names


def test_capture_catalog_keeps_eastmoney_field_schemes_distinct():
    assert capture_catalog.SOURCE_SCHEME["push2"] == "em.stock_get"
    assert capture_catalog.SOURCE_SCHEME["em_fund_flow"] == "em.stock_get"
    assert capture_catalog.SOURCE_SCHEME["ulist239"] == "em.ulist_np"
    assert capture_catalog.EM_FULL_FIELDS.split(",")[0] == "f1"
    assert capture_catalog.EM_FULL_FIELDS.split(",")[-1] == "f250"
    assert len(capture_catalog.EM_FULL_FIELDS.split(",")) == 250


def test_fuyao_dragon_tiger_catalog_uses_response_date_contract():
    spec = capture_catalog.CAPTURE_UNIT_CATALOG["fuyao.dragon_tiger"]
    assert spec["interface_id"] == "/api/a-share/special-data/dragon-tiger-list"
    assert spec["output_paths"] == [("market", "dragon_tiger")]
    assert "data.trade_date" in spec["source_date_contract"]
    assert "stock_items" in spec["source_date_contract"]
    assert "hot_money_items" in spec["source_date_contract"]
    assert capture_catalog.EM_ULIST_RESEARCH_FIELDS == ("f297",)
    assert capture_catalog.SOURCE_SCHEME["st_list"] == "project.st_list_routed"


def test_kph_ladder_catalog_does_not_treat_request_date_as_source_date():
    spec = capture_catalog.CAPTURE_UNIT_CATALOG["market_sources.kph_limit_ladder"]
    contract = spec["source_date_contract"]

    assert "verified Unix-second limit_time" in contract
    assert "request date is not response-date evidence" in contract
    assert spec["source_relation"] == {
        "runtime_alias": "kph_get_zttt",
        "lineage_alias": "kph",
    }


def test_market_source_stock_changes_catalog_confirms_eastmoney_route_only():
    spec = capture_catalog.CAPTURE_UNIT_CATALOG["market_sources.stock_changes_8201"]

    assert spec["interface_id"] == "stock_common.get_stock_changes(8201)"
    assert spec["provider_hint"] == "Eastmoney Push2EX"
    assert spec["identity_status"] == "confirmed"
    assert spec["output_paths"] == [("stock_changes_8201",)]
    assert "project-generated from get_last_trading_day()" in spec["source_date_contract"]
    assert "not source-date evidence" in spec["source_date_contract"]


def test_lhb_catalog_scopes_eastmoney_identity_and_row_date_contract():
    spec = capture_catalog.CAPTURE_UNIT_CATALOG["market_sources.dragon_tiger_today"]

    assert spec["interface_id"] == (
        "stock_common.eastmoney_datacenter(RPT_DAILYBILLBOARD_DETAILSNEW)"
    )
    assert spec["provider_hint"] == "Eastmoney"
    assert spec["identity_status"] == "confirmed"
    assert "row TRADE_DATE is the listing/event date" in spec["source_date_contract"]
    assert (
        "composite collector directory are not response-date evidence"
        in spec["source_date_contract"]
    )


def test_push2ex_pool_endpoints_are_individually_catalogued():
    expected = {
        "push2ex.limit_up_pool": ("getTopicZTPool", ("limit_up_pool",)),
        "push2ex.limit_down_pool": ("getTopicDTPool", ("limit_down_pool",)),
        "push2ex.limit_broken_pool": ("getTopicZBPool", ("limit_broken_pool",)),
        "push2ex.yesterday_limit_pool": ("getYesterdayZTPool", ("yesterday_limit_pool",)),
    }

    assert set(expected) <= set(capture_catalog.CAPTURE_UNIT_CATALOG)
    for unit_id, (endpoint, output_path) in expected.items():
        spec = capture_catalog.CAPTURE_UNIT_CATALOG[unit_id]
        assert spec["collector"] == "push2ex"
        assert spec["interface_id"].endswith(endpoint)
        assert spec["output_paths"] == [output_path]
    yesterday_spec = capture_catalog.CAPTURE_UNIT_CATALOG["push2ex.yesterday_limit_pool"]
    assert yesterday_spec["field_aliases"] == {
        "yfbt": "y_first_seal",
        "ylbc": "y_limit_count",
    }
    assert "2026-11-27 official-page audit" in yesterday_spec["source_date_contract"]
    assert (
        "do not assign one source_as_of_date to the whole response"
        in yesterday_spec["source_date_contract"]
    )
    assert set(capture_catalog.SOURCE_REQUIRED_PATHS["push2ex"]) == {
        output_path for _, output_path in expected.values()
    }
