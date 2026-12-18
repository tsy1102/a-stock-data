"""Known label conflicts in pinned reference adapters, scoped to exact routes."""

from __future__ import annotations

from typing import Any


def reference_semantic_warnings(interface_id: str) -> dict[str, dict[str, Any]]:
    """Describe upstream labels without rewriting the reference response."""
    if interface_id == "eastmoney_stock_realtime_snapshot":
        return {
            "pe_ttm": {
                "upstream_path": "ulist.np/get::f9 or clist/get::f9",
                "project_meaning": "动态市盈率",
                "reference_label": "市盈率 TTM",
                "semantic_equivalence": False,
            }
        }
    if interface_id == "tencent_realtime_snapshot":
        return {
            "pe_dynamic": {
                "upstream_path": "qt.gtimg::[39]",
                "project_meaning": "市盈率 TTM",
                "reference_label": "动态市盈率",
                "semantic_equivalence": False,
            }
        }
    return {}
