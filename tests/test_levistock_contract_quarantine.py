import json
from datetime import datetime

import pytest

from scripts import levistock_daily_probe as probe
from scripts.levistock_daily_validation import _candidate_evidence
from scripts.reference_repository_capture import _DailyReferenceCapture
from stock_common.sc_datasource import get_levistock_candidate_sample
from stock_common.sc_datasource._axdata import SourceRequestValidationError, get_axdata_records
from stock_common.levistock_contracts import QUARANTINED_CANDIDATES


def test_quarantined_candidate_is_rejected_before_network(monkeypatch):
    def unexpected(_family):
        pytest.fail("quarantined candidate reached the network limiter")

    monkeypatch.setattr("stock_common.sc_network._levistock_provider_is_blocked", unexpected)
    with pytest.raises(ValueError, match="quarantined"):
        get_levistock_candidate_sample("kph_sector_ranking", data_date="2026-12-02")


def test_same_axdata_route_is_rejected_before_network():
    with pytest.raises(SourceRequestValidationError, match="quarantined"):
        get_axdata_records("kph_sector_ranking", params={"trade_date": "20261202"})


def test_reference_capture_marks_quarantine_without_request(tmp_path):
    def unexpected(*_args):
        pytest.fail("quarantined route requested")

    interface = {"interface_id": "kph_sector_ranking", "source_code": "kph"}
    capture = _DailyReferenceCapture(
        out_dir=tmp_path,
        data_date="2026-12-02",
        market_phase="closed",
        interfaces=[interface],
        crosswalk_sha256="test",
        requester=unexpected,
    )
    summary = capture._capture_interface(interface)
    assert summary["status"] == "quarantined"
    assert summary["requests_added"] == 0


def test_kph_dependency_keeps_only_valid_plate_ids(tmp_path):
    from scripts.reference_repository_capture import KPH_SECTOR_IDS_ROUTE

    interface = {"interface_id": "kph_sector_ranking", "source_code": "kph"}
    capture = _DailyReferenceCapture(
        out_dir=tmp_path,
        data_date="2026-12-02",
        market_phase="closed",
        interfaces=[interface],
        crosswalk_sha256="test",
        requester=lambda *_args: [
            {"plate_id": "801807", "amount": -130, "stock_count": -130},
            {"plate_id": "invalid"},
        ],
    )
    assert capture._dependency_values("plate_id", None) == ["801807"]
    event = capture.interface_events[KPH_SECTOR_IDS_ROUTE][0]
    assert event["records"] == [{"plate_id": "801807"}]


def test_quarantined_history_is_not_eligible_for_comparison(tmp_path):
    record = {
        "data_date": "2026-12-02",
        "probe": {
            "status": "observed",
            "candidate_id": "kph_sector_ranking",
            "request_params": {"date": "2026-12-02"},
        },
        "payload": [{"amount": -130, "stock_count": -130}],
    }
    (tmp_path / "levistock_candidate_raw.json").write_text(json.dumps(record), encoding="utf-8")
    evidence = _candidate_evidence(tmp_path, None, "2026-12-02")
    assert evidence["status"] == "quarantined"
    assert evidence["fields"] == []
    assert not evidence["eligible_for_date_comparison"]
    assert not evidence["eligible_for_request_aligned_comparison"]
    assert (tmp_path / "levistock_candidate_raw.json").exists()


def test_probe_rotation_skips_quarantined_candidate(tmp_path, monkeypatch):
    state_path = tmp_path / "state.json"
    monkeypatch.setattr(probe, "LOCK_DIR", tmp_path / "locks")
    monkeypatch.setattr(probe.metadata, "version", lambda _name: "0.1.8")
    monkeypatch.setattr(probe, "_provider_is_blocked", lambda _family: False)
    monkeypatch.setattr(probe, "classify_capture_market_phase", lambda _now: "closed")
    index = next(
        i for i, item in enumerate(probe.CANDIDATES) if item["id"] in QUARANTINED_CANDIDATES
    )
    state_path.write_text(json.dumps({"next_candidate_index": index}), encoding="utf-8")
    calls = []

    def request(candidate_id, *_args):
        calls.append(candidate_id)
        candidate = next(item for item in probe.CANDIDATES if item["id"] == candidate_id)
        return [{"value": 1}], {}, candidate["adapter"]

    result = probe.run_levistock_daily_probe(
        out_dir=tmp_path,
        data_date="2026-10-09",
        latest_completed_trade_date="2026-10-09",
        data_date_domain="trading",
        data_market_phase="closed",
        only="",
        market_data={
            "cls_market_emotion": {"emotion_index": 0},
            "kph_limit_ladder": [{"code": "600000"}],
        },
        pool=[{"code": "600000"}],
        now=datetime(2026, 10, 9, 16),
        state_path=state_path,
        candidate_requester=request,
    )
    assert result["status"] == "observed"
    assert calls == ["cls_sector_rotation"]
