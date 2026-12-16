import json
from pathlib import Path

import pytest

from scripts import collision_state


def test_missing_state_uses_empty_v2_contract(tmp_path):
    state = collision_state.load_state(tmp_path / "missing.json")

    assert state == {"version": 2, "findings": {}, "warnings": []}


def test_v1_findings_are_archived_without_being_promoted(tmp_path):
    path = tmp_path / "legacy.json"
    legacy = {"version": 1, "findings": {"field": {"level": "L1"}}}
    path.write_text(json.dumps(legacy), encoding="utf-8")

    state = collision_state.load_state(path)

    assert state["version"] == 2
    assert state["findings"] == {}
    assert state["legacy_findings_v1"] == legacy["findings"]
    assert path.read_text(encoding="utf-8") == json.dumps(legacy)


def test_invalid_state_is_reported_without_overwriting_original(tmp_path):
    path = tmp_path / "invalid.json"
    original = "[]"
    path.write_text(original, encoding="utf-8")

    state = collision_state.load_state(path)

    assert state["read_error"] is True
    assert state["findings"] == {}
    assert state["warnings"]
    assert path.read_text(encoding="utf-8") == original


def test_v2_state_round_trips_through_existing_path_contract(tmp_path):
    path = tmp_path / "collision_state.json"
    state = {"version": 2, "findings": {"field": {"level": "L4"}}, "warnings": []}

    collision_state.save_state(path, state)

    assert collision_state.load_state(path) == state
    assert list(tmp_path.glob(".collision_state.json.*.tmp")) == []


def test_failed_atomic_save_preserves_previous_state(tmp_path, monkeypatch):
    path = tmp_path / "collision_state.json"
    original = {"version": 2, "findings": {"old": {}}, "warnings": []}
    collision_state.save_state(path, original)

    def fail_replace(_source, _destination):
        raise OSError("simulated replace failure")

    monkeypatch.setattr(collision_state.os, "replace", fail_replace)
    try:
        collision_state.save_state(path, {"version": 2, "findings": {"new": {}}})
    except OSError as exc:
        assert "simulated" in str(exc)
    else:
        raise AssertionError("save_state should propagate a failed atomic replacement")

    assert collision_state.load_state(path) == original
    assert list(tmp_path.glob(".collision_state.json.*.tmp")) == []


def test_historical_findings_remain_available_without_becoming_current():
    state = {
        "findings": {
            "old": {"last_seen": "20261005", "status": "confirmed"},
            "new": {"last_seen": "20261015"},
            "unknown": {},
        }
    }
    collision_state.partition_historical_findings(state)
    assert set(state["findings"]) == {"new", "unknown"}
    assert state["historical_findings"]["old"]["status"] == "confirmed"


def test_report_publication_rolls_back_all_files(tmp_path, monkeypatch):
    first, second = tmp_path / "a.md", tmp_path / "b.json"
    first.write_text("old a", encoding="utf-8")
    second.write_text("old b", encoding="utf-8")
    replace = collision_state.os.replace

    def fail_second(src, dst):
        if Path(dst) == second:
            raise OSError("interrupted")
        replace(src, dst)

    monkeypatch.setattr(collision_state.os, "replace", fail_second)
    with pytest.raises(OSError, match="interrupted"):
        collision_state.publish_report_files({first: "new a", second: "new b"})
    assert first.read_text(encoding="utf-8") == "old a"
    assert second.read_text(encoding="utf-8") == "old b"
    assert not (tmp_path / ".collision-publication.json").exists()


def test_interrupted_publication_can_be_previewed_and_restored(tmp_path):
    workspace = tmp_path / ".collision-recovery-test"
    workspace.mkdir()
    (workspace / "0.previous").write_text("old", encoding="utf-8")
    (tmp_path / "a.md").write_text("new", encoding="utf-8")
    (tmp_path / "b.json").write_text("new", encoding="utf-8")
    marker = tmp_path / ".collision-publication.json"
    marker.write_text(
        json.dumps(
            {"workspace": workspace.name, "files": ["a.md", "b.json"], "existing": ["a.md"]}
        ),
        encoding="utf-8",
    )
    assert collision_state.recover_report_publication(tmp_path) == ["a.md", "b.json"]
    assert marker.exists()
    collision_state.recover_report_publication(tmp_path, apply=True)
    assert (tmp_path / "a.md").read_text(encoding="utf-8") == "old"
    assert not (tmp_path / "b.json").exists()
    assert not marker.exists()
    assert (workspace / "0.previous").exists()


def test_recovery_rejects_paths_outside_root_before_writing(tmp_path):
    workspace = tmp_path / ".collision-recovery-test"
    workspace.mkdir()
    marker = tmp_path / ".collision-publication.json"
    marker.write_text(
        json.dumps({"workspace": workspace.name, "files": ["../outside"], "existing": []}),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="outside"):
        collision_state.recover_report_publication(tmp_path, apply=True)
    assert marker.exists()
