import json
from datetime import datetime

import pytest

import scripts.levistock_daily_probe as probe


def _context(**overrides):
    values = {
        "out_dir": None,
        "data_date": "2026-10-09",
        "latest_completed_trade_date": "2026-10-09",
        "data_date_domain": "trading",
        "data_market_phase": "closed",
        "now": datetime(2026, 10, 9, 15, 30),
        "only": "",
        "market_data": {
            "cls_market_emotion": {"emotion_index": 0},
            "kph_limit_ladder": [{"code": "600000", "limit_count": 1}],
        },
        "pool": [{"code": "600000"}],
    }
    values.update(overrides)
    return values


def _configure(tmp_path, monkeypatch):
    state_path = tmp_path / "state.json"
    monkeypatch.setattr(probe, "LOCK_DIR", tmp_path / "locks")
    monkeypatch.setattr(probe.metadata, "version", lambda _name: "0.1.8")
    monkeypatch.setattr(probe, "_provider_is_blocked", lambda _family: False)
    monkeypatch.setattr(probe, "_mark_provider_block", lambda _family, _error: True)

    def capture_phase(now):
        if now.weekday() >= 5:
            return "non_trading_day"
        if now.hour < 9 or (now.hour == 9 and now.minute < 30):
            return "pre_open"
        if now.hour < 11 or (now.hour == 11 and now.minute < 30):
            return "morning_session"
        if now.hour < 13:
            return "lunch_break"
        if now.hour < 15:
            return "afternoon_session"
        return "closed"

    monkeypatch.setattr(probe, "classify_capture_market_phase", capture_phase)
    return state_path


def test_daily_candidate_records_one_numeric_sample_and_package_version(tmp_path, monkeypatch):
    state_path = _configure(tmp_path, monkeypatch)
    calls = []

    def requester(candidate_id, target_date, stock_code, expected_family):
        calls.append((candidate_id, target_date, stock_code, expected_family))
        return (
            [{"secu_name": "通信", "change": 0.0, "main_fund_diff": 0}],
            {},
            probe.CANDIDATES[0]["adapter"],
        )

    result = probe.run_levistock_daily_probe(
        **_context(out_dir=tmp_path),
        state_path=state_path,
        candidate_requester=requester,
    )

    assert result["status"] == "observed"
    assert result["candidate_id"] == "cls_sector_industry"
    assert result["request_count"] == 1
    assert result["package_version"] == "0.1.8"
    assert result["version_matches_requirement"] is True
    assert result["capture_market_phase"] == "closed"
    assert calls == [("cls_sector_industry", "2026-10-09", None, "cls")]
    saved = json.loads((tmp_path / "levistock_candidate_raw.json").read_text(encoding="utf-8"))
    assert saved["data_date"] == "2026-10-09"
    assert saved["payload"][0]["main_fund_diff"] == 0
    assert saved["probe"]["capture_market_phase"] == "closed"
    assert saved["probe"]["source_capture_started_at"] == "2026-10-09T15:30:00"


def test_package_version_mismatch_skips_candidate_without_consuming_daily_slot(
    tmp_path, monkeypatch
):
    state_path = _configure(tmp_path, monkeypatch)
    monkeypatch.setattr(probe.metadata, "version", lambda _name: "0.1.7")
    calls = []

    result = probe.run_levistock_daily_probe(
        **_context(out_dir=tmp_path),
        state_path=state_path,
        candidate_requester=lambda *_args: calls.append("called"),
    )

    assert result["status"] == "skipped"
    assert result["reason"] == "installed_package_version_does_not_match_requirement"
    assert result["version_matches_requirement"] is False
    assert result["request_count"] == 0
    assert calls == []
    assert not state_path.exists()
    assert not (tmp_path / "levistock_candidate_raw.json").exists()


def test_daily_candidate_is_idempotent_for_same_data_date(tmp_path, monkeypatch):
    state_path = _configure(tmp_path, monkeypatch)
    calls = []
    values = _context(out_dir=tmp_path)
    options = {
        "state_path": state_path,
        "candidate_requester": lambda *_args: calls.append("called")
        or ([{"change": 1}], {}, probe.CANDIDATES[0]["adapter"]),
    }

    first = probe.run_levistock_daily_probe(**values, **options)
    second = probe.run_levistock_daily_probe(**values, **options)

    assert first["status"] == "observed"
    assert second["status"] == "already_recorded"
    assert second["request_count"] == 0
    assert calls == ["called"]


def test_daily_candidate_skips_intraday_clock_even_when_data_date_is_closed(tmp_path, monkeypatch):
    state_path = _configure(tmp_path, monkeypatch)
    calls = []

    result = probe.run_levistock_daily_probe(
        **_context(out_dir=tmp_path, now=datetime(2026, 10, 9, 10, 0)),
        state_path=state_path,
        candidate_requester=lambda *_args: calls.append("called"),
    )

    assert result["status"] == "skipped"
    assert result["reason"] == "candidate_probe_requires_after_close_capture"
    assert result["capture_market_phase"] == "morning_session"
    assert result["request_count"] == 0
    assert calls == []
    assert not state_path.exists()
    assert not (tmp_path / "levistock_candidate_raw.json").exists()


@pytest.mark.parametrize(
    ("run_at", "expected_phase"),
    [
        (datetime(2026, 10, 10, 8, 30), "non_trading_day"),
        (datetime(2026, 10, 12, 8, 30), "pre_open"),
        (datetime(2026, 10, 9, 12, 0), "lunch_break"),
        (datetime(2026, 10, 9, 14, 0), "afternoon_session"),
    ],
    ids=["holiday", "pre_open", "lunch", "afternoon"],
)
def test_daily_candidate_skips_without_an_after_close_capture(
    tmp_path, monkeypatch, run_at, expected_phase
):
    state_path = _configure(tmp_path, monkeypatch)
    calls = []

    def requester(candidate_id, target_date, stock_code, expected_family):
        calls.append((candidate_id, target_date, stock_code, expected_family))
        return (
            [{"secu_name": "通信", "change": 0.0, "main_fund_diff": 0}],
            {},
            probe.CANDIDATES[0]["adapter"],
        )

    result = probe.run_levistock_daily_probe(
        **_context(out_dir=tmp_path, now=run_at),
        state_path=state_path,
        candidate_requester=requester,
    )

    assert result["status"] == "skipped"
    assert result["reason"] == "candidate_probe_requires_after_close_capture"
    assert result["capture_market_phase"] == expected_phase
    assert result["request_count"] == 0
    assert calls == []
    assert not state_path.exists()
    assert not (tmp_path / "levistock_candidate_raw.json").exists()


def test_daily_candidate_skips_missing_trade_date_without_consuming_slot(tmp_path, monkeypatch):
    state_path = _configure(tmp_path, monkeypatch)
    calls = []

    result = probe.run_levistock_daily_probe(
        **_context(out_dir=tmp_path, data_date=None),
        state_path=state_path,
        candidate_requester=lambda *_args: calls.append("called"),
    )

    assert result["status"] == "skipped"
    assert result["request_count"] == 0
    assert calls == []
    assert not state_path.exists()


def test_counterpart_403_blocks_only_that_provider_family(tmp_path, monkeypatch):
    state_path = _configure(tmp_path, monkeypatch)
    calls = []
    market_data = {
        "cls_market_emotion": {"__error__": "HTTP 403 forbidden"},
        "kph_limit_ladder": [{"code": "600000", "limit_count": 1}],
    }

    def requester(candidate_id, target_date, stock_code, expected_family):
        calls.append((candidate_id, target_date, stock_code, expected_family))
        candidate = next(item for item in probe.CANDIDATES if item["id"] == candidate_id)
        return {"zt": 0, "dt": 0}, {"date": target_date}, candidate["adapter"]

    result = probe.run_levistock_daily_probe(
        **_context(out_dir=tmp_path, market_data=market_data),
        state_path=state_path,
        candidate_requester=requester,
    )

    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert result["status"] == "observed"
    assert result["candidate_id"] == "kph_market_emotion"
    assert result["request_params"] == {"date": "2026-10-09"}
    assert state["blocked_families"] == ["cls"]
    assert calls == [("kph_market_emotion", "2026-10-09", None, "kph")]


def test_candidate_request_429_persistently_blocks_provider_family(tmp_path, monkeypatch):
    state_path = _configure(tmp_path, monkeypatch)

    def raise_429(*_args):
        error = RuntimeError("429 Too Many Requests")
        error.request_started = True
        raise error

    result = probe.run_levistock_daily_probe(
        **_context(out_dir=tmp_path),
        state_path=state_path,
        candidate_requester=raise_429,
    )

    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert result["status"] == "blocked"
    assert result["reason"] == "provider_rate_limited"
    assert result["request_count"] == 1
    assert state["blocked_families"] == ["cls"]


def test_zero_request_counterpart_skip_can_retry_same_trade_date(tmp_path, monkeypatch):
    state_path = _configure(tmp_path, monkeypatch)
    calls = []
    values = _context(
        out_dir=tmp_path,
        market_data={
            "cls_market_emotion": {"__error__": "temporary counterpart failure"},
            "kph_limit_ladder": [],
        },
    )
    first = probe.run_levistock_daily_probe(
        **values,
        state_path=state_path,
        candidate_requester=lambda *_args: calls.append("called"),
    )

    state_after_skip = json.loads(state_path.read_text(encoding="utf-8"))
    values["market_data"] = _context()["market_data"]
    second = probe.run_levistock_daily_probe(
        **values,
        state_path=state_path,
        candidate_requester=lambda *_args: calls.append("called")
        or ([{"change": 0}], {}, probe.CANDIDATES[0]["adapter"]),
    )
    third = probe.run_levistock_daily_probe(
        **values,
        state_path=state_path,
        candidate_requester=lambda *_args: calls.append("duplicate"),
    )

    assert first["status"] == "skipped"
    assert first["request_count"] == 0
    assert state_after_skip["last_outcome"] == "no_eligible_candidate"
    assert state_after_skip["last_evaluated_data_date"] == "2026-10-09"
    assert "last_attempted_data_date" not in state_after_skip
    assert second["status"] == "observed"
    assert third["status"] == "already_recorded"
    assert calls == ["called"]
