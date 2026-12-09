from scripts.reconcile_field_registry import (
    reconcile_registry,
    resolve_aggregate_scope_status_conflicts,
)
import pytest


def _reference(source, code, statuses=()):
    return {
        "source": source,
        "code": code,
        "canonical": code,
        "meaning": "",
        "unit": "",
        "section": "",
        "sections": [],
        "evidence": [],
        "reference_statuses": list(statuses),
        "status_raw_values": [],
    }


def test_aggregate_status_is_not_distributed_to_unscoped_source_rows():
    current = {
        "meta": {},
        "fields": [
            {
                "code": "nested.value",
                "source": None,
                "sources": ["src-a", "src-b"],
                "status": "verified",
            }
        ],
        "mappings": [],
    }
    extracted = {
        "source_fields": [
            _reference("src-a", "nested.value"),
            _reference("src-b", "nested.value"),
        ]
    }

    migrated, report = reconcile_registry(current, extracted)

    assert report["union_identity_count"] == 2
    assert {record["status"] for record in migrated["source_fields"]} == {"unverified"}
    assert {record["status_resolution"] for record in migrated["source_fields"]} == {
        "aggregate_status_scope_unresolved"
    }
    assert all(
        record["status_evidence"]["registry_aggregate_status"] == "verified"
        for record in migrated["source_fields"]
    )


@pytest.mark.parametrize("aggregate_status", ["verified", "candidate", "disproved"])
def test_nonverified_aggregate_labels_are_not_distributed_to_multiple_sources(aggregate_status):
    current = {
        "meta": {},
        "fields": [
            {
                "code": "f59",
                "source": None,
                "sources": ["src-a", "src-b"],
                "status": aggregate_status,
            }
        ],
        "mappings": [],
    }
    extracted = {"source_fields": [_reference("src-a", "f59"), _reference("src-b", "f59")]}

    migrated, _ = reconcile_registry(current, extracted)

    assert {record["status"] for record in migrated["source_fields"]} == {"unverified"}
    assert {record["status_resolution"] for record in migrated["source_fields"]} == {
        "aggregate_status_scope_unresolved"
    }
    assert all(
        record["status_evidence"]["registry_aggregate_status"] == aggregate_status
        for record in migrated["source_fields"]
    )


def test_exact_source_status_overrides_multi_source_aggregate_status():
    current = {
        "meta": {},
        "fields": [
            {"code": "value", "source": None, "sources": ["src-a", "src-b"], "status": "verified"}
        ],
        "mappings": [],
    }
    verified_reference = _reference("src-b", "value", ["verified"])
    verified_reference["meaning"] = "verified meaning"
    extracted = {
        "source_fields": [
            _reference("src-a", "value", ["unverified"]),
            verified_reference,
        ]
    }

    migrated, _ = reconcile_registry(current, extracted)
    by_source = {record["source"]: record for record in migrated["source_fields"]}

    assert by_source["src-a"]["status"] == "unverified"
    assert by_source["src-a"]["status_resolution"] == "source_scoped_reference_status"
    assert by_source["src-b"]["status"] == "verified"
    assert by_source["src-b"]["status_resolution"] == "matched"
    assert migrated["fields"][0]["status"] == "unverified"


def test_exact_source_status_mismatch_with_single_source_remains_conflict():
    current = {
        "meta": {},
        "fields": [
            {"code": "value", "source": "src-a", "sources": ["src-a"], "status": "verified"}
        ],
        "mappings": [],
    }
    extracted = {"source_fields": [_reference("src-a", "value", ["unverified"])]}

    migrated, _ = reconcile_registry(current, extracted)

    record = migrated["source_fields"][0]
    assert record["status"] == "conflict"
    assert record["status_resolution"] == "status_conflict"


def test_existing_aggregate_scope_conflicts_are_reconciled_with_audit_evidence():
    source_a = {
        "source": "src-a",
        "code": "value",
        "identity": "src-a::value",
        "path": "value",
        "canonical": "",
        "meaning": "",
        "unit": "",
        "section": "",
        "sections": [],
        "status": "conflict",
        "status_resolution": "status_conflict",
        "status_evidence": {
            "reference_statuses": ["unverified"],
            "reference_status_raw": ["different"],
            "registry_aggregate_status": "verified",
            "registry_aggregate_sources": ["src-a", "src-b"],
            "values": ["unverified", "verified"],
        },
        "reference_evidence": [{"status": "unverified"}],
        "attribute_conflicts": {},
        "attribute_ambiguities": {},
        "registry_aggregate": {
            "code": "value",
            "sources": ["src-a", "src-b"],
            "status": "verified",
        },
    }
    source_b = {
        **source_a,
        "source": "src-b",
        "identity": "src-b::value",
        "status": "verified",
        "status_resolution": "matched",
        "status_evidence": {
            "reference_statuses": ["verified"],
            "reference_status_raw": ["verified"],
            "registry_aggregate_status": "verified",
            "registry_aggregate_sources": ["src-a", "src-b"],
            "values": ["verified"],
        },
        "reference_evidence": [{"status": "verified"}],
    }
    registry = {
        "meta": {},
        "fields": [],
        "source_fields": [source_a, source_b],
        "mappings": [],
    }
    extracted = {
        "source_fields": [
            _reference("src-a", "value", ["unverified"]),
            _reference("src-b", "value", ["verified"]),
        ]
    }

    updated, report = resolve_aggregate_scope_status_conflicts(
        registry,
        extracted,
        evidence_ref="docs/field_verification/adjudications/example.md",
        evidence_sha256="abc123",
    )

    assert report["resolved_count"] == 1
    resolved = updated["source_fields"][0]
    assert resolved["status"] == "unverified"
    assert resolved["status_resolution"] == "source_scoped_reference_status"
    assert resolved["status_evidence"]["registry_aggregate_status"] == "verified"
    assert resolved["status_evidence"]["scope_resolution"]["evidence_sha256"] == "abc123"
    assert updated["fields"][0]["status"] == "unverified"
    assert updated["meta"]["source_field_stats"]["unverified"] == 1


def test_aggregate_metadata_is_blank_when_any_source_row_is_blank():
    first = _reference("src-a", "f44")
    first.update({"canonical": "profit.total", "meaning": "利润总额", "unit": "元"})
    second = _reference("src-b", "f44")
    second.update({"canonical": "", "meaning": "", "unit": ""})
    migrated, _ = reconcile_registry(
        {"meta": {}, "fields": [], "mappings": []},
        {"source_fields": [first, second]},
    )

    aggregate = next(row for row in migrated["fields"] if row["code"] == "f44")
    assert aggregate["source"] is None
    assert aggregate["sources"] == ["src-a", "src-b"]
    assert aggregate["canonical"] == ""
    assert aggregate["meaning"] == ""
    assert aggregate["unit"] == ""


def test_conflicting_reference_rows_remain_conflict_without_guessing():
    current = {"meta": {}, "fields": [], "mappings": []}
    extracted = {"source_fields": [_reference("src-a", "value", ["verified", "unverified"])]}

    migrated, _ = reconcile_registry(current, extracted)

    field = migrated["source_fields"][0]
    assert field["status"] == "conflict"
    assert field["status_resolution"] == "reference_status_conflict"


def test_migration_does_not_mutate_input_registry():
    current = {
        "meta": {"version": 1},
        "fields": [{"code": "one", "source": "src-a", "sources": ["src-a"], "status": "verified"}],
        "mappings": [],
    }
    original = {
        key: value.copy() if isinstance(value, dict) else value for key, value in current.items()
    }

    reconcile_registry(current, {"source_fields": [_reference("src-a", "one", ["verified"])]})

    assert current == original
