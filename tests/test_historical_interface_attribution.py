from scripts.build_historical_interface_attribution import (
    EVIDENCE,
    RESEARCH,
    build,
    classify,
    corroborated_kpl_bindings,
    corroborated_eastmoney_pool_bindings,
    corroborated_ftshare_documentary_bindings,
    xuangubao_legacy_scope_conflicts,
    xuangubao_query_parameter_conflicts,
    kpl_request_role_conflicts,
)
import csv
import json


def test_classify_preserves_multiple_providers():
    evidence = {
        'levistock_methods': {
            'one': {
                'provider': 'kph',
                'endpoint': 'A',
                'client_field_expressions': {'x': 'row[2]'},
            },
            'two': {
                'provider': 'cls',
                'endpoint': 'B',
                'client_field_expressions': {'x': 'item.get(x)'},
            },
        }
    }
    candidates = [
        {'document_section': 'Levistock method table', 'candidate_method': method}
        for method in ('one', 'two')
    ]
    result = classify('Levistock历史未归属', 'x', candidates, evidence)
    assert result['state'] == 'multiple_documented_interfaces'
    assert 'kph:one' in result['candidates'] and 'cls:two' in result['candidates']


def test_kpl_raw_sample_does_not_resolve_legacy_identity():
    result = classify(
        '开盘啦(kpl)',
        'TTMPeRate',
        [],
        {'kpl_samples': {'28': {'endpoint': 'GetStockPanKou', 'paths': ['real.TTMPeRate']}}},
    )
    assert result['state'] == 'documented_raw_path_candidate'
    assert 'real.TTMPeRate' in result['candidates']


def test_ledger_covers_frozen_inventory_without_duplicates():
    rows = build()
    assert len(rows) == len({(r['source'], r['code']) for r in rows}) == 214
    by_id = {(r['source'], r['code']): r for r in rows}
    assert by_id['开盘啦(kpl)', 'TTMPeRate']['state'] == 'historical_document_and_response_agree'
    assert by_id['Levistock历史未归属', 'market_cap']['state'] == 'multiple_documented_interfaces'


def test_corroborated_kpl_bindings_require_historical_endpoint_and_response_agreement():
    bindings = corroborated_kpl_bindings()
    assert len(bindings) == 24
    assert bindings["TTMPeRate"]["response_path"] == "real.TTMPeRate"
    assert bindings["stateZT"]["response_path"] == "stateZT"
    assert bindings["last_px"]["response_path"] == "real.last_px"
    assert "total_turnover" not in bindings and "px_change_rate" not in bindings


def test_registry_keeps_documentary_scope_separate_from_verified_semantics():
    registry = json.loads((RESEARCH.parent / "field_registry.json").read_text("utf-8"))
    bindings = corroborated_kpl_bindings()
    rows = {
        row["code"]: row
        for row in registry["source_fields"]
        if row["source"] == "开盘啦(kpl)" and "historical_interface_evidence" in row
    }
    assert rows.keys() == bindings.keys()
    for code, row in rows.items():
        evidence = row["historical_interface_evidence"]
        assert row["status"] == "unverified"
        assert evidence["scope"] == "documentary_candidate"
        assert all(evidence[key] == value for key, value in bindings[code].items())
    with (EVIDENCE.parent / "kpl_documented_bindings.csv").open(
        encoding="utf-8", newline=""
    ) as stream:
        ledger = {row["code"]: row for row in csv.DictReader(stream)}
    assert ledger.keys() == bindings.keys()


def test_eastmoney_pool_bindings_preserve_exact_upstream_keys():
    bindings = corroborated_eastmoney_pool_bindings()
    assert {code: row["upstream_key"] for code, row in bindings.items()} == {
        "first_zt_time": "fbt",
        "last_zt_time": "lbt",
        "open_times": "zbc",
    }
    registry = json.loads((RESEARCH.parent / "field_registry.json").read_text("utf-8"))
    by_id = {(row["source"], row["code"]): row for row in registry["source_fields"]}
    for row in bindings.values():
        source, code = row["project_identity"].split("::")
        assert by_id[source, code]["status"] == "verified"


def test_ftshare_documentary_candidates_do_not_verify_or_identify_upstream():
    bindings = corroborated_ftshare_documentary_bindings()
    assert bindings['hs300_index']['endpoint'] == '/api/v1/market/data/pledge/pledge-summary'
    assert bindings['mid_net']['method'] == 'ft_get_eastmoney_dapan_flow'
    assert bindings['participation_wish']['method'] == 'ft_stock_comment_desire_em'
    registry = json.loads((RESEARCH.parent / 'field_registry.json').read_text('utf-8'))
    rows = {
        row['code']: row
        for row in registry['source_fields']
        if row['source'] == 'Levistock历史未归属' and 'historical_ftshare_contract_candidate' in row
    }
    assert rows.keys() == bindings.keys()
    for code, row in rows.items():
        assert row['status'] == 'unverified'
        candidate = row['historical_ftshare_contract_candidate']
        assert candidate['scope'] == 'documentary_candidate'
        assert all(candidate[key] == value for key, value in bindings[code].items())
    with (EVIDENCE.parent / 'ftshare_documented_bindings.csv').open(
        encoding='utf-8', newline=''
    ) as stream:
        assert {row['code'] for row in csv.DictReader(stream)} == bindings.keys()


def test_xuangubao_historical_scopes_are_not_kpl_fields():
    conflicts = xuangubao_legacy_scope_conflicts()
    assert len(conflicts) == 10
    assert conflicts['rise_count'] == 'market_indicator/line'
    assert conflicts['cur_price'] == 'surge_stock/stocks+plates'
    assert 'px_change_rate' not in conflicts
    assert xuangubao_query_parameter_conflicts() == {'fields': 'market_indicator/line'}
    registry = json.loads((RESEARCH.parent / 'field_registry.json').read_text('utf-8'))
    rows = {row['code']: row for row in registry['source_fields'] if row['source'] == '开盘啦(kpl)'}
    for code in conflicts.keys() | xuangubao_query_parameter_conflicts().keys():
        assert rows[code]['status_resolution'] == 'retired_legacy_path'


def test_kpl_request_parameters_are_not_response_fields():
    conflicts = kpl_request_role_conflicts()
    assert set(conflicts) == {'PidType', 'Money', 'Tur', 'Vol', 'PlateID', 'apiv', 'FAIL'}
    registry = json.loads((RESEARCH.parent / 'field_registry.json').read_text('utf-8'))
    rows = {row['code']: row for row in registry['source_fields'] if row['source'] == '开盘啦(kpl)'}
    assert all(rows[code]['status_resolution'] == 'retired_legacy_path' for code in conflicts)
