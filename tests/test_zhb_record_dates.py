from collections import defaultdict
from datetime import date, datetime

import pytest

from scripts.collision_dates import Snapshot, TRADING
from scripts.collision_snapshots import load_snapshots
from scripts.zhb_record_dates import zhb_branch_date_qualified, zhb_field_date_qualified


@pytest.mark.parametrize("value", ["", None, "20261215", "20260230", "２０２６１２１６"])
def test_zhb_statistics_require_exact_package_date(value):
    record = {"stat": {"date": value}, "stat2": {"date": "20261216"}}
    assert not zhb_branch_date_qualified(record, "stat", "20261216")
    assert zhb_branch_date_qualified(record, "stat2", "20261216")
    assert not zhb_field_date_qualified(record, "zhb.full.pe_ttm", "20261216")
    assert zhb_field_date_qualified(record, "zhb.stat2.amount", "20261216")
    assert zhb_field_date_qualified(record, "zhb.tipinfo.report_period", "20261216")


def test_zhb_collision_excludes_stale_stat_and_full_but_keeps_current_stat2():
    record = {
        "stat": {"date": "20261215", "pe_ttm": 12},
        "stat2": {"date": "20261216", "amount": 42},
        "full": {"date": "20261216", "pe_ttm": 12, "amount": 42},
    }
    snapshot = Snapshot(
        source="zhb",
        domain=TRADING,
        sample_date=date(2026, 12, 16),
        capture_date=date(2026, 12, 16),
        folder="20261216",
        path="raw_zhb.json",
        document={"zhb_date": "20261216", "stocks": {"600000": record}},
        meta={},
        phase="closed",
        status="ok",
        record_count=1,
        captured_at=datetime(2026, 12, 16, 16),
        date_origin="source_as_of",
    )
    store = defaultdict(lambda: {"vals": {}, "sample_meta": {}})
    load_snapshots([snapshot], store, [], allowed_trading_dates={"20261216"})
    assert "zhb.stat.pe_ttm" not in store
    assert "zhb.full.pe_ttm" not in store
    assert store["zhb.stat2.amount"]["vals"][("600000", "T:20261216")] == 42
