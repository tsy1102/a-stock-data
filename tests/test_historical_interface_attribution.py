from scripts.build_historical_interface_attribution import build, classify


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
    assert by_id['开盘啦(kpl)', 'TTMPeRate']['state'] == 'documented_raw_path_candidate'
    assert by_id['Levistock历史未归属', 'market_cap']['state'] == 'multiple_documented_interfaces'
