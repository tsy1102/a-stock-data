from collections import Counter, defaultdict

from scripts.audit_source_route_overlap import _compare
from scripts.reference_field_semantics import reference_semantic_warnings


def test_reference_label_conflicts_are_scoped_to_exact_interfaces():
    eastmoney = reference_semantic_warnings("eastmoney_stock_realtime_snapshot")
    assert eastmoney["pe_ttm"]["semantic_equivalence"] is False
    assert (
        reference_semantic_warnings("tencent_realtime_snapshot")["pe_dynamic"]["project_meaning"]
        == "市盈率 TTM"
    )
    assert reference_semantic_warnings("other") == {}


def test_equal_values_with_conflicting_labels_remain_distinguishable():
    counts = defaultdict(Counter)
    _compare(counts, "pe_ttm", 21.84, 21.84, semantic_conflict=True)
    _compare(counts, "pb", 6.92, 6.92)
    _compare(counts, "pe_ttm", None, 21.84, semantic_conflict=True)
    assert counts["pe_ttm"] == {"equal_with_semantic_conflict": 1, "one_null": 1}
    assert counts["pb"] == {"equal": 1}
