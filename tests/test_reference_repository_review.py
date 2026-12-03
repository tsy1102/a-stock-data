from scripts import reference_repository_review as review


def test_reference_review_maps_aggregator_interfaces_to_provider_routes():
    result = review.build_reference_repository_review()

    assert result["status"] == "ok"
    assert result["evidence_role"] == "repository_interface_reference_only"
    assert result["axdata"]["interface_count"] == 257
    assert result["axdata"]["field_occurrence_count"] == 3343
    routes = {row["interface_id"]: row for row in result["axdata"]["routes"]}
    assert routes["stock_shortline_indicators_tdx"]["provider"] == "tdx"
    assert routes["tencent_realtime_snapshot"]["provider"] == "tencent"
    eastmoney = routes["eastmoney_stock_realtime_snapshot"]
    assert eastmoney["provider"] == "eastmoney"
    assert eastmoney["relation_status"] == "same_endpoint_candidate"
    assert eastmoney["project_route_detail"][0]["repository_endpoint"].endswith(
        "/api/qt/ulist.np/get"
    )
    assert eastmoney["independent_source_evidence"] is False
    assert result["collision_candidate_pairs_added"] == 0
    assert result["registry_changes"] == 0


def test_reference_review_attaches_route_samples_without_counting_them_as_sources():
    daily = {
        "axdata": {
            "daily_records": [
                {
                    "data_date": "20261120",
                    "endpoint_identities": {
                        "stock_shortline_indicators_tdx": {
                            "status": "operationally_redundant",
                            "matched_data_dates": ["20261118", "20261119", "20261120"],
                            "matched_symbols": 60,
                            "confirmed_fields": ["open_price"],
                            "unresolved_fields": [],
                        }
                    },
                    "passive_evidence": {},
                    "probe": {
                        "source_identity": {
                            "status": "observing",
                            "matched_data_dates": ["20261120"],
                            "matched_symbols": 20,
                            "value_equivalent_fields": ["amount"],
                            "semantic_unresolved_fields": ["pe_dynamic"],
                        }
                    },
                }
            ]
        }
    }

    result = review.build_reference_repository_review(daily)
    routes = {row["interface_id"]: row for row in result["axdata"]["routes"]}

    tdx_sample = routes["stock_shortline_indicators_tdx"]["observed_route_evidence"][-1]
    assert tdx_sample["status"] == "operationally_redundant"
    assert tdx_sample["matched_symbols"] == 60
    tencent_sample = routes["tencent_realtime_snapshot"]["observed_route_evidence"][-1]
    assert tencent_sample["value_equivalent_fields"] == ["amount"]
    assert routes["tencent_realtime_snapshot"]["independent_source_evidence"] is False


def test_reference_review_preserves_endpoint_scoped_f63_meaning_in_report():
    result = review.build_reference_repository_review()
    report = review.append_reference_repository_review_report("# Collision", result)

    assert "聚合/客户端仓库接口级核验（单独证据层）" in report
    assert "不作为独立行情来源" in report
    assert "daykline/get" in report
    assert "不能据此推断 Ulist `f63`" in report
    assert "f124` 相差 30 秒" in report
    assert "不加入碰撞配对" in report
