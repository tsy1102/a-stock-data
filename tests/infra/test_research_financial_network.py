"""Optional live checks for the financial evidence used by research reports."""

from datetime import date

import pytest

from core.research_report_data import financial_series, is_fuyao_enabled


@pytest.mark.real_network
def test_live_financial_statements_have_period_source_and_units(skip_if_upstream_down):
    if not is_fuyao_enabled():
        pytest.skip("Fuyao key is not configured")
    skip_if_upstream_down("fuyao", "https://fuyao.aicubes.cn")
    for kind, field in (("income", "revenue"), ("cashflow", "cfo"), ("balance", "assets")):
        rows = financial_series(kind, "600519", date.today(), annual=True, limit=3)
        assert rows, f"No qualified {kind} statement"
        assert all(row.period.month == 12 and row.period.day == 31 for row in rows.values())
        assert all(row.period < row.published <= date.today() for row in rows.values())
        assert any(field in row.values for row in rows.values())
