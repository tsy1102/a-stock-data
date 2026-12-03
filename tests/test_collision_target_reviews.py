import hashlib
import json

from scripts import collision_target_reviews as target_reviews


def _review(evidence_path, evidence_content, *, field_id="ulist239.f63", status="deferred"):
    evidence_path.write_bytes(evidence_content)
    return {
        "field_id": field_id,
        "status": status,
        "reviewed_on": "2026-12-03",
        "rationale": "Repeated analysis produced no discriminating evidence.",
        "evidence_refs": [
            {
                "path": "research.md",
                "sha256": hashlib.sha256(evidence_content).hexdigest(),
            }
        ],
        "reopen_when": ["A new exact source contract is documented."],
    }


def test_current_evidence_defers_only_exact_target(tmp_path):
    evidence = tmp_path / "research.md"
    review = _review(evidence, b"reviewed evidence")
    ledger = tmp_path / "reviews.json"
    ledger.write_text(json.dumps({"schema_version": 1, "reviews": [review]}), encoding="utf-8")

    loaded, warnings, usable = target_reviews.load_reviews(ledger, repository_root=tmp_path)
    active, deferred = target_reviews.filter_targets(["ulist239.f63", "push2.f63"], loaded)

    assert usable is True
    assert warnings == []
    assert active == ["push2.f63"]
    assert [row["field_id"] for row in deferred] == ["ulist239.f63"]


def test_changed_evidence_reopens_target_and_reports_warning(tmp_path):
    evidence = tmp_path / "research.md"
    review = _review(evidence, b"reviewed evidence")
    evidence.write_bytes(b"new evidence added")
    ledger = tmp_path / "reviews.json"
    ledger.write_text(json.dumps({"schema_version": 1, "reviews": [review]}), encoding="utf-8")

    loaded, warnings, usable = target_reviews.load_reviews(ledger, repository_root=tmp_path)
    active, deferred = target_reviews.filter_targets(["ulist239.f63"], loaded)

    assert usable is True
    assert len(warnings) == 1
    assert active == ["ulist239.f63"]
    assert deferred == []


def test_explicitly_reactivated_target_is_not_deferred(tmp_path):
    evidence = tmp_path / "research.md"
    review = _review(evidence, b"reviewed evidence", status="active")
    ledger = tmp_path / "reviews.json"
    ledger.write_text(json.dumps({"schema_version": 1, "reviews": [review]}), encoding="utf-8")

    loaded, warnings, usable = target_reviews.load_reviews(ledger, repository_root=tmp_path)
    active, deferred = target_reviews.filter_targets(["ulist239.f63"], loaded)

    assert usable is True
    assert warnings == []
    assert active == ["ulist239.f63"]
    assert deferred == []


def test_invalid_ledger_fails_open_without_suppressing_targets(tmp_path):
    ledger = tmp_path / "reviews.json"
    ledger.write_text('{"schema_version": 99, "reviews": []}', encoding="utf-8")

    loaded, warnings, usable = target_reviews.load_reviews(ledger, repository_root=tmp_path)
    active, deferred = target_reviews.filter_targets(["ulist239.f63"], loaded)

    assert usable is False
    assert warnings
    assert active == ["ulist239.f63"]
    assert deferred == []


def test_repository_review_ledger_defers_its_evidenced_target():
    loaded, warnings, usable = target_reviews.load_reviews()
    active, deferred = target_reviews.filter_targets(["ulist239.f63"], loaded)

    assert usable is True
    assert warnings == []
    assert active == []
    assert [review["field_id"] for review in deferred] == ["ulist239.f63"]
