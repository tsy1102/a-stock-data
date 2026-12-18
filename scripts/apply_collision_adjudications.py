#!/usr/bin/env python3
"""Apply explicitly reviewed collision, source-contract, empirical, or formula decisions.

Collision reports remain discovery-only. Source-contract, empirical source-semantic,
and derived-relation decisions use separate evidence routes and never create
cross-source mappings.
This command defaults to preview and requires ``--apply`` before updating the
registry and generated views.
"""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

for _stream in (sys.stdout, sys.stderr):
    if _stream is not None and hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
VERIFY_DIR = REPO_ROOT / "docs" / "field_verification"
REGISTRY_PATH = VERIFY_DIR / "field_registry.json"
LINEAGE_PATH = VERIFY_DIR / "source_lineage.json"
FIELD_DICT_PATH = REPO_ROOT / "docs" / "field_dict.md"
FIELD_MATRIX_PATH = REPO_ROOT / "docs" / "field_matrix.md"
UNKNOWN_FIELDS_PATH = REPO_ROOT / "docs" / "unknown_fields.md"
SOURCE_MAP_PATH = REPO_ROOT / "docs" / "source_repository_map.md"
METADATA_GAPS_PATH = REPO_ROOT / "docs" / "field_metadata_gaps.md"
AGGREGATE_REVIEW_PATH = REPO_ROOT / "docs" / "field_aggregate_review.md"
_SOURCE_FIELD_PATH_RE = re.compile(
    r"(?:[A-Za-z][A-Za-z0-9_]*|<[A-Za-z][A-Za-z0-9_]*>)"
    r"(?:(?:\[\])|(?:\[\d+\]))*"
    r"(?:\.(?:[A-Za-z][A-Za-z0-9_]*|<[A-Za-z][A-Za-z0-9_]*>)"
    r"(?:(?:\[\])|(?:\[\d+\]))*)*\Z"
)
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import field_registry_api as fra
import public_web_adjudications as pwa
import collision_candidate_reviews as ccr
import derived_relation_evidence as dre
import gen_field_dict as gfd
import gen_field_matrix as gfm
import source_lineage_api as sla

from scripts.collision_adjudication_validation import (
    VALID_LEVELS,
    _candidate_identity_for_source,
    _find_l1_candidate,
    _is_placeholder_metadata,
    _is_registry_aggregate_status_conflict,
    _metadata,
    _metadata_snapshot,
    _non_empty_string,
    _require_object,
    _runtime_identity,
    _validate_anchor_metadata_correction,
    _validate_candidate_inventory,
    _validate_candidate_triage,
    _validate_collision_report_sections,
    _validate_complete_collision_report,
    _validate_external_evidence,
    _validate_iso_date,
    _validate_source_contract,
    _validate_source_contract_metadata_correction,
)
from scripts.collision_adjudication_transformations import (
    SAME_MEANING_RELATION,
    _add_verified_mapping,
    _append_adjudication_evidence,
    _append_derived_relation_decision,
    _mapping_key,
    _refresh_aggregate_projection,
)
from scripts.evidence_hash import text_file_sha256_candidates

VALID_ACTIONS = {"verify", "enrich_metadata", "link_verified"}
EMPIRICAL_RESOLVABLE_CONFLICT_RESOLUTIONS = {
    "reference_status_conflict",
    "reference_semantic_attribute_conflict",
    "status_conflict",
}


def _inside_verification_dir(
    path_value: str, label: str, relative_base: Path | None = None
) -> tuple[Path, str]:
    candidate = Path(path_value)
    if candidate.is_absolute():
        candidates = [candidate]
    else:
        base = relative_base or REPO_ROOT
        candidates = [base / candidate]
        # Adjudication records persist paths relative to VERIFY_DIR. When those
        # records are replayed later, also resolve that stored form instead of
        # interpreting it as a repository-root path.
        if relative_base is None:
            candidates.append(VERIFY_DIR / candidate)

    verification_root = VERIFY_DIR.resolve()
    for candidate_path in candidates:
        resolved = candidate_path.resolve()
        try:
            relative = resolved.relative_to(verification_root)
        except ValueError:
            continue
        return resolved, relative.as_posix()
    raise ValueError(f"{label} must be inside docs/field_verification")


def apply_adjudications(
    registry: dict[str, Any],
    lineage: dict[str, Any],
    decision_document: dict[str, Any],
    report: dict[str, Any],
    report_path: str,
    decision_path: str,
) -> tuple[dict[str, Any], dict[str, int]]:
    """Validate decisions and return an updated copy without mutating inputs."""
    if decision_document.get("schema_version") != 1:
        raise ValueError("unsupported adjudication schema_version")
    if report.get("schema_version") not in {3, 4, 5}:
        raise ValueError("unsupported collision report schema_version; expected 3, 4, or 5")
    if report.get("collision_mode") != "verified_anchor_only":
        raise ValueError("only verified_anchor_only collision reports are accepted")
    if report.get("exploratory_pair_count", 0) != 0:
        raise ValueError("exploratory reports cannot be promoted to registry decisions")
    _validate_complete_collision_report(report)

    reviewer = _non_empty_string(decision_document.get("reviewer"), "reviewer")
    reviewed_on = _validate_iso_date(decision_document.get("reviewed_on"), "reviewed_on")
    decisions = decision_document.get("decisions")
    if not isinstance(decisions, list) or not decisions:
        raise ValueError("decisions must be a non-empty list")

    updated = copy.deepcopy(registry)
    source_fields = fra.source_field_records(updated)
    by_identity = {(record["source"], record["code"]): record for record in source_fields}
    seen_ids: set[str] = set()
    seen_targets: set[tuple[str, str]] = set()
    affected_codes: set[str] = set()
    stats = {
        "verified": 0,
        "metadata_enriched": 0,
        "linked": 0,
        "anchor_metadata_corrected": 0,
        "already_applied": 0,
        "mappings_added": 0,
    }

    for raw_decision in decisions:
        decision = _require_object(raw_decision, "decision")
        decision_id = _non_empty_string(decision.get("id"), "decision.id")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{2,127}", decision_id):
            raise ValueError(f"decision.id contains unsupported characters: {decision_id!r}")
        if decision_id in seen_ids:
            raise ValueError(f"duplicate decision id: {decision_id}")
        seen_ids.add(decision_id)

        candidate_pair = _require_object(decision.get("candidate"), "decision.candidate")
        left_id = _non_empty_string(candidate_pair.get("left"), "candidate.left")
        right_id = _non_empty_string(candidate_pair.get("right"), "candidate.right")
        candidate = _find_l1_candidate(report, left_id, right_id)
        if (
            report.get("schema_version") == 5
            and candidate.get("review_disposition") != "accepted_for_adjudication"
        ):
            raise ValueError(
                "schema 5 collision candidates must be reviewed as "
                "accepted_for_adjudication before registry changes"
            )

        target_obj = _require_object(decision.get("target"), "decision.target")
        anchor_obj = _require_object(decision.get("anchor"), "decision.anchor")
        target = (
            _non_empty_string(target_obj.get("source"), "target.source"),
            _non_empty_string(target_obj.get("code"), "target.code"),
        )
        anchor = (
            _non_empty_string(anchor_obj.get("source"), "anchor.source"),
            _non_empty_string(anchor_obj.get("code"), "anchor.code"),
        )
        candidate_ids = (left_id, right_id)
        _target_field_id, _target_alias = _candidate_identity_for_source(
            candidate_ids, target, lineage, "target", by_identity.get(target)
        )
        _anchor_field_id, anchor_alias = _candidate_identity_for_source(
            candidate_ids, anchor, lineage, "anchor", by_identity.get(anchor)
        )
        if _target_field_id == _anchor_field_id:
            raise ValueError("target and anchor resolve to the same collision endpoint")
        if target not in by_identity:
            raise ValueError(f"unknown target source field: {target[0]}::{target[1]}")
        if anchor not in by_identity:
            raise ValueError(f"unknown anchor source field: {anchor[0]}::{anchor[1]}")
        if target == anchor:
            raise ValueError("target and anchor cannot be the same source field")

        target_record = by_identity[target]
        anchor_record = by_identity[anchor]
        anchor_lineage = lineage.get("sources", {}).get(anchor[0], {})
        anchor_family = sla.runtime_family(anchor_alias, lineage)
        if (
            anchor_record.get("status") != "verified"
            or not anchor_lineage.get("anchor_eligible")
            or anchor_lineage.get("independence_status") != "confirmed"
            or anchor_family != anchor_lineage.get("independence_family")
        ):
            raise ValueError(f"selected anchor is not currently verified and independent: {anchor}")

        action = _non_empty_string(decision.get("action"), "decision.action")
        if action not in VALID_ACTIONS:
            raise ValueError(
                f"unsupported adjudication action: {action!r}; only verified semantic conclusions can be written"
            )
        rationale = _non_empty_string(decision.get("rationale"), "decision.rationale")
        external_evidence = _validate_external_evidence(
            decision.get("external_evidence"), "decision.external_evidence"
        )
        current_status = target_record.get("status", "unverified")
        if target in seen_targets:
            raise ValueError(f"multiple decisions target the same field: {target}")
        seen_targets.add(target)

        if action == "link_verified":
            canonical = ""
            meaning = ""
            unit = ""
        else:
            canonical = _non_empty_string(decision.get("canonical"), "decision.canonical")
            meaning = _non_empty_string(decision.get("meaning"), "decision.meaning")
            unit = decision.get("unit", "")
            if not isinstance(unit, str):
                raise TypeError("decision.unit must be a string")
            unit = unit.strip()

        previous_metadata: dict[str, str] | None = None
        if action == "enrich_metadata":
            previous_metadata = _metadata_snapshot(decision.get("previous"), "decision.previous")
            after_metadata = {"canonical": canonical, "meaning": meaning, "unit": unit}
            if current_status != "verified":
                raise ValueError(
                    f"enrich_metadata requires an already verified target: {target[0]}::{target[1]}"
                )
            if previous_metadata == after_metadata:
                raise ValueError("enrich_metadata must add or correct at least one metadata value")
        elif action == "verify" and current_status not in {"unverified", "candidate"}:
            target_history = target_record.get("adjudications", [])
            already_recorded = isinstance(target_history, list) and any(
                isinstance(item, dict) and item.get("id") == decision_id for item in target_history
            )
            if current_status != "verified" or not already_recorded:
                raise ValueError(
                    f"target status {current_status!r} requires separate conflict review: {target}"
                )
        elif action == "verify" and not all(_metadata(anchor_record).values()):
            if not external_evidence:
                raise ValueError(
                    "verify requires external_evidence when the selected anchor metadata is incomplete"
                )
        elif action == "link_verified":
            if current_status != "verified":
                raise ValueError(
                    f"link_verified requires verified target and anchor records: {target}"
                )
            if not all(_metadata(target_record).values()):
                raise ValueError(
                    f"link_verified requires complete target metadata: {target[0]}::{target[1]}"
                )
            if not all(_metadata(anchor_record).values()):
                raise ValueError(
                    f"link_verified requires complete anchor metadata: {anchor[0]}::{anchor[1]}"
                )

        anchor_correction = _validate_anchor_metadata_correction(
            decision.get("anchor_metadata_correction")
        )
        adjudication_status = "verified"
        adjudication = {
            "id": decision_id,
            "action": action,
            "status": adjudication_status,
            "reviewer": reviewer,
            "reviewed_on": reviewed_on,
            "report": report_path,
            "decision_file": decision_path,
            "candidate": {"left": left_id, "right": right_id},
            "level": candidate["level"],
            "rationale": rationale,
            "evidence": {
                key: copy.deepcopy(candidate[key])
                for key in (
                    "ratio",
                    "overall_hit",
                    "n_days",
                    "n_pairs",
                    "distinct_days",
                    "daily_sample_counts",
                    "evidence_sources",
                )
                if key in candidate
            },
        }
        if action == "enrich_metadata":
            adjudication["metadata_change"] = {
                "before": previous_metadata,
                "after": {"canonical": canonical, "meaning": meaning, "unit": unit},
            }
        if anchor_correction:
            adjudication["anchor_metadata_correction"] = copy.deepcopy(anchor_correction)
        if action == "link_verified":
            adjudication["target"] = {"source": target[0], "code": target[1]}
            adjudication["anchor"] = {"source": anchor[0], "code": anchor[1]}
        if external_evidence:
            adjudication["external_evidence"] = external_evidence

        history = target_record.get("adjudications", [])
        if not isinstance(history, list):
            raise TypeError("source field adjudications must be a list")
        prior = next(
            (item for item in history if isinstance(item, dict) and item.get("id") == decision_id),
            None,
        )
        if prior is not None:
            if prior != adjudication or current_status != adjudication_status:
                raise ValueError(
                    f"decision id already exists with different content: {decision_id}"
                )
            if action != "link_verified" and (
                target_record.get("canonical") != canonical
                or target_record.get("meaning") != meaning
                or target_record.get("unit", "") != unit
            ):
                raise ValueError(f"decision id reuses different field attributes: {decision_id}")
            if anchor_correction:
                anchor_id = f"{decision_id}-anchor"
                anchor_history = anchor_record.get("adjudications", [])
                anchor_prior = (
                    next(
                        (
                            item
                            for item in anchor_history
                            if isinstance(item, dict) and item.get("id") == anchor_id
                        ),
                        None,
                    )
                    if isinstance(anchor_history, list)
                    else None
                )
                expected_anchor_metadata = anchor_correction["updated"]
                if (
                    anchor_prior is None
                    or anchor_prior.get("metadata_change")
                    != {
                        "before": anchor_correction["previous"],
                        "after": expected_anchor_metadata,
                    }
                    or _metadata(anchor_record) != expected_anchor_metadata
                ):
                    raise ValueError(
                        f"anchor metadata correction is partially applied or differs: {anchor}"
                    )
            evidence = f"adjudication:{decision_path}#{decision_id};report:{report_path}"
            if _add_verified_mapping(updated, target, anchor, evidence):
                stats["mappings_added"] += 1
            stats["already_applied"] += 1
            continue

        if action == "enrich_metadata":
            current_metadata = _metadata(target_record)
            if current_metadata != previous_metadata:
                raise ValueError(f"target metadata changed since review: {target[0]}::{target[1]}")
            if (
                current_metadata["canonical"] not in {"", target[1], canonical}
                or current_metadata["meaning"] not in {"", meaning}
                or current_metadata["unit"] not in {"", unit}
            ):
                raise ValueError(
                    f"enrich_metadata cannot overwrite established metadata: {target[0]}::{target[1]}"
                )
            target_record.update({"canonical": canonical, "meaning": meaning, "unit": unit})
            stats["metadata_enriched"] += 1
        elif action == "link_verified":
            stats["linked"] += 1
        else:
            target_record.update(
                {
                    "canonical": canonical,
                    "meaning": meaning,
                    "unit": unit,
                    "status": "verified",
                    "status_resolution": "manual_collision_adjudication",
                }
            )
            stats["verified"] += 1
        evidence = f"adjudication:{decision_path}#{decision_id};report:{report_path}"
        if _add_verified_mapping(updated, target, anchor, evidence):
            stats["mappings_added"] += 1
        if action != "link_verified":
            affected_codes.add(target[1])

        _append_adjudication_evidence(target_record, adjudication)

        if anchor_correction:
            if _metadata(anchor_record) != anchor_correction["previous"]:
                raise ValueError(f"anchor metadata changed since review: {anchor[0]}::{anchor[1]}")
            anchor_id = f"{decision_id}-anchor"
            anchor_adjudication = {
                "id": anchor_id,
                "action": "correct_metadata",
                "status": anchor_record.get("status", "verified"),
                "reviewer": reviewer,
                "reviewed_on": reviewed_on,
                "report": report_path,
                "decision_file": decision_path,
                "candidate": {"left": left_id, "right": right_id},
                "level": candidate["level"],
                "rationale": anchor_correction["rationale"],
                "metadata_change": {
                    "before": anchor_correction["previous"],
                    "after": anchor_correction["updated"],
                },
                "external_evidence": anchor_correction["external_evidence"],
            }
            anchor_record.update(anchor_correction["updated"])
            _append_adjudication_evidence(anchor_record, anchor_adjudication)
            stats["anchor_metadata_corrected"] += 1
            affected_codes.add(anchor[1])

    if affected_codes:
        _refresh_aggregate_projection(updated, affected_codes)
    _sync_manual_collision_matrix_projections(updated)
    return updated, stats


def _is_same_source_alias_conflict(record: dict[str, Any], source: str) -> bool:
    """Identify the legacy candidate-vs-same-source-verified alias conflict."""
    evidence = record.get("status_evidence")
    if not isinstance(evidence, dict):
        return False
    reference_statuses = evidence.get("reference_statuses")
    values = evidence.get("values")
    sources = evidence.get("registry_aggregate_sources")
    if reference_statuses != ["candidate"]:
        return False
    if (
        not isinstance(values, list)
        or any(not isinstance(value, str) for value in values)
        or set(values) != {"candidate", "verified"}
    ):
        return False
    if evidence.get("registry_aggregate_status") != "verified" or sources != [source]:
        return False
    if record.get("attribute_conflicts") not in (None, {}, []):
        return False
    reference_evidence = record.get("reference_evidence")
    return (
        isinstance(reference_evidence, list)
        and bool(reference_evidence)
        and all(
            isinstance(item, dict) and item.get("status") == "candidate"
            for item in reference_evidence
        )
    )


def _validate_same_source_alias(
    raw_alias: Any,
    target: tuple[str, str],
    after_metadata: dict[str, str],
    by_identity: dict[tuple[str, str], dict[str, Any]],
) -> dict[str, Any] | None:
    if raw_alias is None:
        return None
    alias = _require_object(raw_alias, "decision.same_source_alias")
    required = {
        "source",
        "code",
        "evidence_path",
        "locator",
        "observed_pairs",
        "mismatches",
    }
    if set(alias) != required:
        raise ValueError(
            "decision.same_source_alias must contain exactly " + ", ".join(sorted(required))
        )
    identity = (
        _non_empty_string(alias.get("source"), "same_source_alias.source"),
        _non_empty_string(alias.get("code"), "same_source_alias.code"),
    )
    if identity[0] != target[0]:
        raise ValueError("same-source alias must use the target's source")
    if identity == target:
        raise ValueError("same-source alias must point to a different code path")
    alias_record = by_identity.get(identity)
    if alias_record is None:
        raise ValueError(f"unknown same-source alias: {identity[0]}::{identity[1]}")
    if alias_record.get("status") != "verified":
        raise ValueError("same-source alias anchor must already be verified")
    if alias_record.get("attribute_conflicts") not in (None, {}, []):
        raise ValueError("same-source alias anchor has attribute conflicts")
    if alias_record.get("attribute_ambiguities") not in (None, {}, []):
        raise ValueError("same-source alias anchor has attribute ambiguities")
    alias_status_evidence = alias_record.get("status_evidence")
    if not isinstance(alias_status_evidence, dict):
        raise ValueError("same-source alias anchor must retain verified status evidence")
    reference_statuses = alias_status_evidence.get("reference_statuses")
    values = alias_status_evidence.get("values")
    reference_evidence = alias_record.get("reference_evidence")
    strict_verified_anchor = (
        isinstance(reference_statuses, list)
        and all(isinstance(status, str) for status in reference_statuses)
        and set(reference_statuses) == {"verified"}
        and alias_status_evidence.get("registry_aggregate_status") == "verified"
        and isinstance(values, list)
        and all(isinstance(status, str) for status in values)
        and set(values) == {"verified"}
        and isinstance(reference_evidence, list)
        and bool(reference_evidence)
        and all(
            isinstance(item, dict) and item.get("status") == "verified"
            for item in reference_evidence
        )
    )

    empirical_verified_anchor = False
    if (
        alias_record.get("status_resolution") == "verified_by_empirical_addendum"
        and alias_status_evidence.get("evidence_basis") == "empirical_source_field_semantics"
        and alias_status_evidence.get("evidence_level") == "E3"
        and values == ["verified"]
        and isinstance(reference_statuses, list)
        and all(status in {"verified", "unverified"} for status in reference_statuses)
        and alias_status_evidence.get("registry_aggregate_status") in {"verified", "unverified"}
    ):
        evidence_file_value = alias_status_evidence.get("evidence_file")
        evidence_digest = alias_status_evidence.get("evidence_sha256")
        if isinstance(evidence_file_value, str) and evidence_file_value.strip():
            evidence_file, _ = _inside_verification_dir(
                evidence_file_value, "empirically verified same-source alias anchor evidence"
            )

            def anchor_evidence_path_matches(value: Any) -> bool:
                if not isinstance(value, str) or not value.strip():
                    return False
                try:
                    candidate_path, _ = _inside_verification_dir(
                        value, "empirically verified same-source alias anchor evidence"
                    )
                except ValueError:
                    return False
                return candidate_path == evidence_file

            adjudication_ids = alias_status_evidence.get("adjudication_ids", [])
            if not isinstance(adjudication_ids, list):
                adjudication_ids = []
            anchor_adjudications = alias_record.get("adjudications")
            if not isinstance(anchor_adjudications, list):
                anchor_adjudications = []
            empirical_adjudication = next(
                (
                    item
                    for item in anchor_adjudications
                    if isinstance(item, dict)
                    and item.get("id") in adjudication_ids
                    and item.get("action")
                    in {
                        "verify_empirical_source_semantics",
                        "append_empirical_source_evidence",
                    }
                    and item.get("status") == "verified"
                    and item.get("evidence_basis") == "empirical_source_field_semantics"
                    and item.get("evidence_level") == "E3"
                    and anchor_evidence_path_matches(
                        item.get("evidence_file") or item.get("decision_file")
                    )
                ),
                None,
            )
            empirical_sample = (
                empirical_adjudication.get("sample")
                if isinstance(empirical_adjudication, dict)
                else None
            )
            sample_is_complete = (
                isinstance(empirical_sample, dict)
                and type(empirical_sample.get("observation_count")) is int
                and empirical_sample["observation_count"] > 0
                and empirical_sample.get("counterexample_count") == 0
            )
            empirical_reference_exists = isinstance(reference_evidence, list) and any(
                isinstance(item, dict)
                and item.get("status") == "verified"
                and item.get("evidence_basis") == "empirical_source_field_semantics"
                and item.get("evidence_level") == "E3"
                and anchor_evidence_path_matches(item.get("evidence_file"))
                and item.get("adjudication_id")
                in {None, empirical_adjudication.get("id") if empirical_adjudication else None}
                for item in reference_evidence
            )
            digest_is_valid = evidence_digest is None or (
                isinstance(evidence_digest, str)
                and evidence_digest in text_file_sha256_candidates(evidence_file)
            )
            empirical_verified_anchor = (
                evidence_file.is_file()
                and digest_is_valid
                and sample_is_complete
                and empirical_reference_exists
                and isinstance(empirical_adjudication, dict)
            )

    source_contract_verified_anchor = False
    if (
        alias_record.get("status_resolution") == "verified_by_source_contract"
        and isinstance(reference_evidence, list)
        and isinstance(alias_record.get("adjudications"), list)
    ):
        source_contract_ids = alias_status_evidence.get("source_contract_adjudication_ids", [])
        if not isinstance(source_contract_ids, list):
            source_contract_ids = []
        for adjudication_id in source_contract_ids:
            if not isinstance(adjudication_id, str) or not adjudication_id:
                continue
            adjudication = next(
                (
                    item
                    for item in alias_record["adjudications"]
                    if isinstance(item, dict)
                    and item.get("id") == adjudication_id
                    and item.get("action")
                    in {"verify_source_contract", "register_source_contract_field"}
                    and item.get("status") == "verified"
                    and item.get("evidence_basis") == "authoritative_source_contract"
                ),
                None,
            )
            if not isinstance(adjudication, dict):
                continue
            anchor_contract = adjudication.get("source_contract")
            if not isinstance(anchor_contract, dict):
                continue
            decision_file_value = adjudication.get("decision_file")
            if not isinstance(decision_file_value, str) or not decision_file_value.strip():
                continue
            decision_file, _ = _inside_verification_dir(
                decision_file_value,
                "source-contract alias anchor decision",
                relative_base=VERIFY_DIR,
            )
            if not decision_file.is_file():
                continue
            has_verified_contract_reference = any(
                isinstance(item, dict)
                and item.get("status") == "verified"
                and item.get("evidence_basis") == "authoritative_source_contract"
                and item.get("adjudication_id") == adjudication_id
                and item.get("source_contract") == anchor_contract
                for item in reference_evidence
            )
            if not has_verified_contract_reference:
                continue
            _validate_source_contract(
                anchor_contract, "verified same-source alias anchor source_contract"
            )
            source_contract_verified_anchor = True
            break

    if (
        not strict_verified_anchor
        and not empirical_verified_anchor
        and not source_contract_verified_anchor
    ):
        raise ValueError("same-source alias anchor status evidence is not unambiguously verified")
    alias_metadata = _metadata(alias_record)
    if not alias_metadata["meaning"]:
        raise ValueError("same-source alias anchor must have a verified meaning")
    if (
        after_metadata["meaning"] != alias_metadata["meaning"]
        or after_metadata["unit"] != alias_metadata["unit"]
    ):
        raise ValueError("same-source alias meaning and unit must match its verified anchor")

    evidence_path_value = _non_empty_string(
        alias.get("evidence_path"), "same_source_alias.evidence_path"
    )
    evidence_path, evidence_relative = _inside_verification_dir(
        evidence_path_value, "same-source alias evidence"
    )
    if not evidence_path.is_file():
        raise ValueError("same-source alias evidence file does not exist")
    locator = _non_empty_string(alias.get("locator"), "same_source_alias.locator")
    observed_pairs = alias.get("observed_pairs")
    mismatches = alias.get("mismatches")
    if type(observed_pairs) is not int or observed_pairs <= 0:
        raise ValueError("same_source_alias.observed_pairs must be a positive integer")
    if type(mismatches) is not int or mismatches != 0:
        raise ValueError("same_source_alias.mismatches must be zero")
    return {
        "source": identity[0],
        "code": identity[1],
        "evidence_path": evidence_relative,
        "locator": locator,
        "observed_pairs": observed_pairs,
        "mismatches": mismatches,
    }


def apply_source_contract_adjudications(
    registry: dict[str, Any], decision_document: dict[str, Any], decision_path: str
) -> tuple[dict[str, Any], dict[str, int]]:
    """Verify individual field contracts without asserting cross-source equivalence."""
    if decision_document.get("schema_version") != 1:
        raise ValueError("unsupported source-contract adjudication schema_version")
    if decision_document.get("evidence_basis") != "source_contract":
        raise ValueError("source-contract decisions require evidence_basis='source_contract'")
    if decision_document.get("report"):
        raise ValueError("source-contract decisions cannot include a collision report")

    reviewer = _non_empty_string(decision_document.get("reviewer"), "reviewer")
    reviewed_on = _validate_iso_date(decision_document.get("reviewed_on"), "reviewed_on")
    decisions = decision_document.get("decisions")
    if not isinstance(decisions, list) or not decisions:
        raise ValueError("decisions must be a non-empty list")

    updated = copy.deepcopy(registry)
    source_fields = fra.source_field_records(updated)
    by_identity = {(record["source"], record["code"]): record for record in source_fields}
    seen_ids: set[str] = set()
    seen_targets: set[tuple[str, str]] = set()
    affected_codes: set[str] = set()
    stats = {
        "source_contract_verified": 0,
        "status_conflicts_resolved": 0,
        "metadata_corrected": 0,
        "already_applied": 0,
        "mappings_added": 0,
    }

    for raw_decision in decisions:
        decision = _require_object(raw_decision, "decision")
        decision_id = _non_empty_string(decision.get("id"), "decision.id")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{2,127}", decision_id):
            raise ValueError(f"decision.id contains unsupported characters: {decision_id!r}")
        if decision_id in seen_ids:
            raise ValueError(f"duplicate decision id: {decision_id}")
        seen_ids.add(decision_id)
        action = decision.get("action")
        if action not in {
            "verify_source_contract",
            "correct_verified_metadata",
            "register_source_contract_field",
            "reconcile_source_contract_matrix",
        }:
            raise ValueError(
                "source-contract workflow only accepts 'verify_source_contract', "
                "'correct_verified_metadata', 'register_source_contract_field', or "
                "'reconcile_source_contract_matrix'"
            )

        target_obj = _require_object(decision.get("target"), "decision.target")
        target = (
            _non_empty_string(target_obj.get("source"), "target.source"),
            _non_empty_string(target_obj.get("code"), "target.code"),
        )
        target_path = target[1]
        if action == "register_source_contract_field":
            target_path = _non_empty_string(target_obj.get("path", target[1]), "target.path")
            if not _SOURCE_FIELD_PATH_RE.fullmatch(target_path):
                raise ValueError(
                    "register_source_contract_field target.path must be a complete source path"
                )
        if target in seen_targets:
            raise ValueError(f"multiple decisions target the same field: {target}")
        seen_targets.add(target)
        previous_status = _non_empty_string(
            decision.get("previous_status"), "decision.previous_status"
        )
        previous_resolution = _non_empty_string(
            decision.get("previous_status_resolution"),
            "decision.previous_status_resolution",
        )
        target_record = by_identity.get(target)
        if action == "register_source_contract_field":
            if (
                previous_status != "unverified"
                or previous_resolution != "runtime_path_unregistered"
            ):
                raise ValueError(
                    "register_source_contract_field requires previous_status='unverified' "
                    "and previous_status_resolution='runtime_path_unregistered'"
                )
            if target_record is None:
                known_sources = updated.get("sources", [])
                if not isinstance(known_sources, list) or not any(
                    isinstance(source_record, dict) and source_record.get("name") == target[0]
                    for source_record in known_sources
                ):
                    raise ValueError(
                        "register_source_contract_field only accepts an already registered source"
                    )
                target_record = {
                    "source": target[0],
                    "code": target[1],
                    "identity": f"{target[0]}::{target[1]}",
                    "path": target_path,
                    "canonical": "",
                    "meaning": "",
                    "unit": "",
                    "section": "",
                    "sections": [],
                    "status": "unverified",
                    "status_resolution": "runtime_path_unregistered",
                    "status_evidence": {
                        "reference_statuses": [],
                        "reference_status_raw": [],
                        "registry_aggregate_status": None,
                        "registry_aggregate_sources": [],
                        "values": ["runtime_path_unregistered"],
                    },
                    "reference_evidence": [],
                    "attribute_conflicts": {},
                    "attribute_ambiguities": {},
                    "registry_aggregate": None,
                    "adjudications": [],
                }
                source_fields.append(target_record)
                by_identity[target] = target_record

                aggregates = [
                    item
                    for item in updated.get("fields", [])
                    if isinstance(item, dict) and item.get("code") == target[1]
                ]
                if len(aggregates) > 1:
                    raise ValueError(
                        f"expected at most one compatibility aggregate for code {target[1]!r}; "
                        f"found {len(aggregates)}"
                    )
                if not aggregates:
                    aggregate = fra.build_aggregate_fields([target_record])[0]
                    updated.setdefault("fields", []).append(aggregate)
            else:
                history = target_record.get("adjudications", [])
                if not isinstance(history, list) or not any(
                    isinstance(item, dict) and item.get("id") == decision_id for item in history
                ):
                    raise ValueError(
                        f"source field already exists; use verify_source_contract: "
                        f"{target[0]}::{target[1]}"
                    )
        elif target_record is None:
            raise ValueError(f"unknown target source field: {target[0]}::{target[1]}")

        if action == "verify_source_contract":
            if previous_status not in {"unverified", "candidate", "conflict"}:
                raise ValueError(
                    "source-contract verification only accepts unverified, candidate, "
                    "or resolvable status-conflict fields"
                )
        elif action == "correct_verified_metadata" and (
            previous_status != "verified" or previous_resolution != "matched"
        ):
            raise ValueError(
                "correct_verified_metadata requires a verified target with "
                "status_resolution='matched'"
            )
        previous_metadata = _metadata_snapshot(decision.get("previous"), "decision.previous")
        canonical = _non_empty_string(decision.get("canonical"), "decision.canonical")
        meaning = _non_empty_string(decision.get("meaning"), "decision.meaning")
        unit = decision.get("unit", "")
        if not isinstance(unit, str):
            raise TypeError("decision.unit must be a string")
        unit = unit.strip()
        rationale = _non_empty_string(decision.get("rationale"), "decision.rationale")
        source_contract = _validate_source_contract(
            decision.get("source_contract"), "decision.source_contract"
        )
        after_metadata = {"canonical": canonical, "meaning": meaning, "unit": unit}
        same_source_alias = _validate_same_source_alias(
            decision.get("same_source_alias"), target, after_metadata, by_identity
        )
        metadata_correction = _validate_source_contract_metadata_correction(
            decision.get("metadata_correction"), previous_metadata, after_metadata
        )
        matrix_projection_removals = _validate_source_contract_matrix_removals(
            decision.get("matrix_projection_removals", []),
            action=action,
            target_source=target[0],
            by_identity=by_identity,
        )
        if action == "reconcile_source_contract_matrix":
            if (
                previous_status != "verified"
                or previous_resolution != "verified_by_source_contract"
                or previous_metadata != after_metadata
                or metadata_correction is not None
                or same_source_alias is not None
                or decision.get("previous_attribute_conflicts") is not None
            ):
                raise ValueError(
                    "reconcile_source_contract_matrix must preserve an already verified "
                    "source-contract field without semantic changes"
                )
        previous_attribute_conflicts_raw = decision.get("previous_attribute_conflicts")
        previous_attribute_conflicts: dict[str, Any] | None = None
        if previous_attribute_conflicts_raw is not None:
            previous_attribute_conflicts = _require_object(
                previous_attribute_conflicts_raw,
                "decision.previous_attribute_conflicts",
            )
            if not previous_attribute_conflicts:
                raise ValueError("decision.previous_attribute_conflicts must be non-empty")
            for attribute, values in previous_attribute_conflicts.items():
                if not isinstance(attribute, str) or not attribute:
                    raise ValueError(
                        "decision.previous_attribute_conflicts keys must be non-empty strings"
                    )
                if not isinstance(values, list) or any(
                    not isinstance(value, str) for value in values
                ):
                    raise ValueError(
                        "decision.previous_attribute_conflicts values must be string arrays"
                    )
                if len(set(values)) < 2:
                    raise ValueError(
                        "decision.previous_attribute_conflicts must preserve at least two "
                        "distinct values per attribute"
                    )
        if previous_attribute_conflicts is not None and action not in {
            "correct_verified_metadata",
            "verify_source_contract",
        }:
            raise ValueError(
                "previous_attribute_conflicts requires metadata correction or source verification"
            )
        if action == "correct_verified_metadata":
            if metadata_correction is None:
                raise ValueError(
                    "correct_verified_metadata requires an explicit metadata_correction"
                )
            if same_source_alias is not None:
                raise ValueError(
                    "correct_verified_metadata cannot include same_source_alias; "
                    "apply aliases as a separate decision"
                )
        section = (
            f"source contract: {source_contract['authority']} · {source_contract['path']}"
            f"#{source_contract['locator']} @ {source_contract['revision']}"
        )
        adjudication = {
            "id": decision_id,
            "action": action,
            "status": "verified",
            "reviewer": reviewer,
            "reviewed_on": reviewed_on,
            "decision_file": decision_path,
            "evidence_basis": "authoritative_source_contract",
            "previous_status": previous_status,
            "status_resolution_change": {
                "before": previous_resolution,
                "after": "verified_by_source_contract",
            },
            "metadata_change": {"before": previous_metadata, "after": after_metadata},
            "rationale": rationale,
            "source_contract": source_contract,
        }
        if same_source_alias is not None:
            adjudication["same_source_alias"] = copy.deepcopy(same_source_alias)
        if metadata_correction is not None:
            adjudication["metadata_correction"] = copy.deepcopy(metadata_correction)
        if previous_attribute_conflicts is not None:
            adjudication["resolved_attribute_conflicts"] = copy.deepcopy(
                previous_attribute_conflicts
            )
        if matrix_projection_removals:
            adjudication["matrix_projection_removals"] = copy.deepcopy(matrix_projection_removals)

        history = target_record.get("adjudications", [])
        if not isinstance(history, list):
            raise TypeError("source field adjudications must be a list")
        prior = next(
            (item for item in history if isinstance(item, dict) and item.get("id") == decision_id),
            None,
        )
        if prior is not None:
            persisted_conflicts = target_record.get("attribute_conflicts", {})
            if previous_attribute_conflicts is not None:
                if prior.get(
                    "resolved_attribute_conflicts"
                ) != previous_attribute_conflicts or persisted_conflicts not in (
                    None,
                    {},
                    [],
                ):
                    raise ValueError(
                        f"resolved attribute conflicts changed after decision: {decision_id}"
                    )
            elif prior.get("resolved_attribute_conflicts") is not None:
                raise ValueError(
                    f"decision is missing its resolved attribute conflict snapshot: {decision_id}"
                )
            if (
                prior != adjudication
                or target_record.get("status") != "verified"
                or _metadata(target_record) != after_metadata
                or target_record.get("status_resolution") != "verified_by_source_contract"
                or (
                    action == "register_source_contract_field"
                    and target_record.get("path") != target_path
                )
            ):
                raise ValueError(
                    f"decision id already exists with different content: {decision_id}"
                )
            if action in {"verify_source_contract", "register_source_contract_field"}:
                _add_source_contract_matrix_source(updated, target[0], canonical)
            for removal in matrix_projection_removals:
                _remove_stale_field_matrix_projection(
                    updated,
                    removal["canonical"],
                    removal["source"],
                    must_exist=False,
                )
            if action == "register_source_contract_field":
                fields = updated.get("fields")
                if isinstance(fields, list):
                    fields.sort(key=lambda record: record.get("code", ""))
            stats["already_applied"] += 1
            continue

        attribute_conflicts = target_record.get("attribute_conflicts", {})
        if action == "verify_source_contract" and (
            previous_attribute_conflicts is not None
            or (
                previous_status == "unverified"
                and target[0] == "东财-ulist239(np/get)"
                and attribute_conflicts not in (None, {}, [])
            )
        ):
            if previous_attribute_conflicts != attribute_conflicts:
                raise ValueError(
                    "source verification requires an exact previous_attribute_conflicts snapshot"
                )
            # Historical imports sometimes joined several Eastmoney fid labels into one
            # canonical value. Only resolve that mechanical shape with blank prior metadata.
            code = target[1]
            values = (
                attribute_conflicts.get("canonical", [])
                if isinstance(attribute_conflicts, dict)
                else []
            )
            composite = re.compile(r"f\d+(?:/f\d+)+(?: \(\+f\d+\))?")
            if not (
                previous_status == "unverified"
                and target[0] == "东财-ulist239(np/get)"
                and re.fullmatch(r"f\d+", code)
                and all(not value for value in previous_metadata.values())
                and set(attribute_conflicts) == {"canonical"}
                and code in values
                and all(
                    value == code
                    or (composite.fullmatch(value) and code in re.findall(r"f\d+", value))
                    for value in values
                )
            ):
                raise ValueError("source verification cannot resolve semantic attribute conflicts")
        if action == "correct_verified_metadata":
            if attribute_conflicts not in (None, {}, []):
                if previous_attribute_conflicts != attribute_conflicts:
                    raise ValueError(
                        "correct_verified_metadata requires an exact "
                        "previous_attribute_conflicts snapshot"
                    )
            elif previous_attribute_conflicts is not None:
                raise ValueError(
                    "previous_attribute_conflicts does not match the current target field"
                )

        current_status = target_record.get("status", "unverified")
        current_resolution = target_record.get("status_resolution") or "status_missing"
        if current_status != previous_status or current_resolution != previous_resolution:
            raise ValueError(f"target status changed since review: {target[0]}::{target[1]}")
        if previous_status == "conflict":
            status_only_conflict = _is_registry_aggregate_status_conflict(target_record)
            alias_conflict = same_source_alias is not None and _is_same_source_alias_conflict(
                target_record, target[0]
            )
            if previous_resolution != "status_conflict" or not (
                status_only_conflict or alias_conflict
            ):
                raise ValueError(
                    "source-contract verification cannot resolve semantic or attribute conflicts "
                    "without a verified same-source alias"
                )
        if _metadata(target_record) != previous_metadata:
            raise ValueError(f"target metadata changed since review: {target[0]}::{target[1]}")
        requires_correction = False
        for key, new_value in after_metadata.items():
            old_value = previous_metadata[key]
            if old_value != new_value and not _is_placeholder_metadata(old_value, key, target[1]):
                requires_correction = True
        if requires_correction and metadata_correction is None:
            changed_keys = [
                key
                for key, new_value in after_metadata.items()
                if previous_metadata[key] != new_value
                and not _is_placeholder_metadata(previous_metadata[key], key, target[1])
            ]
            raise ValueError(
                "source-contract verification cannot overwrite established "
                f"{', '.join(changed_keys)} without an explicit metadata_correction"
            )
        if (
            not requires_correction
            and metadata_correction is not None
            and previous_attribute_conflicts is None
        ):
            raise ValueError(
                "metadata_correction is only valid for established metadata or "
                "an explicit attribute-conflict resolution"
            )

        target_record.update(after_metadata)
        if previous_attribute_conflicts is not None:
            target_record["attribute_conflicts"] = {}
        target_record["status"] = "verified"
        target_record["status_resolution"] = "verified_by_source_contract"
        target_record.setdefault("adjudications", []).append(copy.deepcopy(adjudication))
        if action in {"verify_source_contract", "register_source_contract_field"}:
            _add_source_contract_matrix_source(updated, target[0], canonical)
        for removal in matrix_projection_removals:
            _remove_stale_field_matrix_projection(
                updated,
                removal["canonical"],
                removal["source"],
                must_exist=False,
            )

        reference_evidence = target_record.setdefault("reference_evidence", [])
        if not isinstance(reference_evidence, list):
            raise TypeError("source field reference_evidence must be a list")
        reference_record = {
            "section": section,
            **after_metadata,
            "status_raw": f"人工核验上游契约 {reviewed_on}：{decision_id}",
            "status": "verified",
            "adjudication_id": decision_id,
            "evidence_basis": "authoritative_source_contract",
            "source_contract": copy.deepcopy(source_contract),
            "metadata_change": copy.deepcopy(adjudication["metadata_change"]),
        }
        if same_source_alias is not None:
            reference_record["same_source_alias"] = copy.deepcopy(same_source_alias)
        reference_evidence.append(reference_record)
        sections = target_record.setdefault("sections", [])
        if not isinstance(sections, list):
            raise TypeError("source field sections must be a list")
        if section not in sections:
            sections.append(section)
            sections.sort()
        if not target_record.get("section"):
            target_record["section"] = section

        status_evidence = target_record.setdefault("status_evidence", {})
        if not isinstance(status_evidence, dict):
            raise TypeError("source field status_evidence must be an object")
        adjudication_ids = status_evidence.setdefault("adjudication_ids", [])
        if not isinstance(adjudication_ids, list):
            raise TypeError("source field status_evidence.adjudication_ids must be a list")
        if decision_id not in adjudication_ids:
            adjudication_ids.append(decision_id)
        contract_ids = status_evidence.setdefault("source_contract_adjudication_ids", [])
        if not isinstance(contract_ids, list):
            raise TypeError(
                "source field status_evidence.source_contract_adjudication_ids must be a list"
            )
        if decision_id not in contract_ids:
            contract_ids.append(decision_id)

        affected_codes.add(target[1])
        if action == "reconcile_source_contract_matrix":
            stats["matrix_projections_reconciled"] = (
                stats.get("matrix_projections_reconciled", 0) + 1
            )
        else:
            stats["source_contract_verified"] += 1
        if previous_status == "conflict":
            stats["status_conflicts_resolved"] += 1
        if metadata_correction is not None:
            stats["metadata_corrected"] += 1

    if affected_codes:
        _refresh_aggregate_projection(updated, affected_codes)
    return updated, stats


def _validate_empirical_sample(value: Any, label: str = "sample") -> dict[str, Any]:
    sample = _require_object(value, label)
    scope = _non_empty_string(sample.get("scope"), f"{label}.scope")
    counts = {}
    for key in ("comparison_count", "matched_count", "counterexample_count"):
        count = sample.get(key)
        if type(count) is not int or count < 0:
            raise ValueError(f"{label}.{key} must be a non-negative integer")
        counts[key] = count
    if counts["comparison_count"] == 0:
        raise ValueError(f"{label}.comparison_count must be positive")
    if counts["matched_count"] != counts["comparison_count"]:
        raise ValueError(
            f"{label} must account for every comparable sample; matched_count must equal comparison_count"
        )
    if counts["counterexample_count"] != 0:
        raise ValueError(f"{label}.counterexample_count must be zero for an E3 adjudication")
    normalized = copy.deepcopy(sample)
    normalized["scope"] = scope
    normalized.update(counts)
    for key in (
        "official_report_count",
        "excluded_count",
        "observation_count",
        "stock_count",
    ):
        if key in normalized and (type(normalized[key]) is not int or normalized[key] < 0):
            raise ValueError(f"{label}.{key} must be a non-negative integer")
    sample_trade_dates = normalized.get("sample_trade_dates")
    overlap_counts = normalized.get("overlap_counts")
    if sample_trade_dates is not None:
        if not isinstance(sample_trade_dates, list) or not sample_trade_dates:
            raise ValueError(f"{label}.sample_trade_dates must be a non-empty list")
        parsed_dates = []
        for index, sample_date in enumerate(sample_trade_dates):
            if not isinstance(sample_date, str):
                raise ValueError(f"{label}.sample_trade_dates[{index}] must be an ISO date")
            try:
                parsed_date = dt.date.fromisoformat(sample_date)
            except ValueError as exc:
                raise ValueError(
                    f"{label}.sample_trade_dates[{index}] must be an ISO date"
                ) from exc
            if parsed_date.isoformat() != sample_date:
                raise ValueError(f"{label}.sample_trade_dates[{index}] must be YYYY-MM-DD")
            parsed_dates.append(parsed_date)
        if parsed_dates != sorted(set(parsed_dates)):
            raise ValueError(f"{label}.sample_trade_dates must be unique and sorted")
        normalized["sample_trade_dates"] = [value.isoformat() for value in parsed_dates]
    if overlap_counts is not None:
        if (
            sample_trade_dates is None
            or not isinstance(overlap_counts, list)
            or len(overlap_counts) != len(sample_trade_dates)
            or any(type(count) is not int or count < 0 for count in overlap_counts)
        ):
            raise ValueError(
                f"{label}.overlap_counts must be non-negative counts matching sample_trade_dates"
            )
    return normalized


def _sync_empirical_field_matrix(
    registry: dict[str, Any], source: str, old_canonical: str, new_canonical: str
) -> None:
    matrix_source = _matrix_display_source(source)
    field_matrix = registry.get("field_matrix")
    if field_matrix is None:
        field_matrix = {}
        registry["field_matrix"] = field_matrix
    if not isinstance(field_matrix, dict):
        raise TypeError("registry.field_matrix must be an object")

    if old_canonical and old_canonical != new_canonical:
        still_used = any(
            row.get("source") == source and row.get("canonical") == old_canonical
            for row in fra.source_field_records(registry)
        )
        old_sources = field_matrix.get(old_canonical)
        if old_sources is not None:
            if not isinstance(old_sources, list) or any(
                not isinstance(item, str) for item in old_sources
            ):
                raise TypeError(f"registry.field_matrix[{old_canonical!r}] must be a string list")
            if not still_used:
                for stale_source in {
                    source,
                    matrix_source,
                    *_legacy_matrix_display_sources(source),
                }:
                    if stale_source in old_sources:
                        old_sources.remove(stale_source)
                if not old_sources:
                    del field_matrix[old_canonical]

    new_sources = field_matrix.setdefault(new_canonical, [])
    if not isinstance(new_sources, list) or any(not isinstance(item, str) for item in new_sources):
        raise TypeError(f"registry.field_matrix[{new_canonical!r}] must be a string list")
    for legacy_source in _legacy_matrix_display_sources(source):
        if legacy_source != matrix_source and legacy_source in new_sources:
            new_sources.remove(legacy_source)
    if source != matrix_source and source in new_sources:
        new_sources.remove(source)
    if matrix_source not in new_sources:
        new_sources.append(matrix_source)
        new_sources.sort()


def _sync_public_web_field_matrix(
    registry: dict[str, Any], decision_document: dict[str, Any]
) -> None:
    """Project every applied public-page decision into the source-field matrix."""
    decisions = decision_document.get("decisions")
    if not isinstance(decisions, list):
        raise TypeError("public-page decisions must be a list")
    by_identity = {
        (row.get("source"), row.get("code")): row for row in fra.source_field_records(registry)
    }
    for decision in decisions:
        if not isinstance(decision, dict):
            raise TypeError("public-page decision must be an object")
        target = decision.get("target")
        if not isinstance(target, dict):
            raise TypeError("public-page decision target must be an object")
        identity = (target.get("source"), target.get("code"))
        row = by_identity.get(identity)
        if (
            row is None
            or row.get("status") != "verified"
            or row.get("status_resolution") != pwa.RESOLUTION
        ):
            continue
        previous = decision.get("previous")
        old_canonical = previous.get("canonical", "") if isinstance(previous, dict) else ""
        canonical = row.get("canonical")
        if isinstance(canonical, str) and canonical:
            _sync_empirical_field_matrix(
                registry,
                row["source"],
                old_canonical if isinstance(old_canonical, str) else "",
                canonical,
            )


def _remove_stale_field_matrix_projection(
    registry: dict[str, Any], canonical: str, source: str, *, must_exist: bool
) -> bool:
    """Remove one explicitly reviewed projection that has no matching source field."""
    field_matrix = registry.get("field_matrix")
    if not isinstance(field_matrix, dict):
        raise TypeError("registry.field_matrix must be an object")
    sources = field_matrix.get(canonical)
    if sources is None:
        if must_exist:
            raise ValueError(f"stale field-matrix projection not found: {canonical} <- {source}")
        return False
    if not isinstance(sources, list) or any(not isinstance(item, str) for item in sources):
        raise TypeError(f"registry.field_matrix[{canonical!r}] must be a string list")
    if source not in sources:
        if must_exist:
            raise ValueError(f"stale field-matrix projection not found: {canonical} <- {source}")
        return False
    if any(
        row.get("source") == source and row.get("canonical") == canonical
        for row in fra.source_field_records(registry)
    ):
        raise ValueError(f"cannot remove active field-matrix projection: {canonical} <- {source}")
    sources.remove(source)
    if not sources:
        del field_matrix[canonical]
    return True


def apply_empirical_source_semantics_adjudications(
    registry: dict[str, Any],
    decision_document: dict[str, Any],
    decision_path: str,
    repo_root: Path = REPO_ROOT,
) -> tuple[dict[str, Any], dict[str, int]]:
    """Apply a source-internal E3 decision without requiring collision candidates.

    The evidence file must document the exact source path, sample scope, exclusions,
    comparison method, and counterexamples. The validator deliberately sets no
    minimum number of stocks, capture dates, or report periods.
    """
    if decision_document.get("schema_version") != 1:
        raise ValueError("unsupported empirical source-semantics schema_version")
    if decision_document.get("evidence_basis") != "empirical_source_field_semantics":
        raise ValueError(
            "empirical decisions require evidence_basis='empirical_source_field_semantics'"
        )
    if decision_document.get("report"):
        raise ValueError("empirical source-semantics decisions cannot include a collision report")
    reviewer = _non_empty_string(decision_document.get("reviewer"), "reviewer")
    reviewed_on = _validate_iso_date(decision_document.get("reviewed_on"), "reviewed_on")
    evidence_path_value = _non_empty_string(decision_document.get("evidence_file"), "evidence_file")
    evidence_path, evidence_relative = _inside_verification_dir(
        evidence_path_value, "empirical evidence file", relative_base=repo_root
    )
    if not evidence_path.is_file():
        raise FileNotFoundError(f"empirical evidence file does not exist: {evidence_relative}")
    evidence_digest = decision_document.get("evidence_sha256")
    if not isinstance(evidence_digest, str) or evidence_digest not in text_file_sha256_candidates(
        evidence_path
    ):
        raise ValueError("evidence_sha256 does not match the empirical evidence file")

    decisions = decision_document.get("decisions")
    if not isinstance(decisions, list) or not decisions:
        raise ValueError("decisions must be a non-empty list")
    updated = copy.deepcopy(registry)
    records = fra.source_field_records(updated)
    by_identity = {(row["source"], row["code"]): row for row in records}
    seen_ids: set[str] = set()
    seen_targets: set[tuple[str, str]] = set()
    affected_codes: set[str] = set()
    stats = {
        "empirical_source_semantics_verified": 0,
        "empirical_source_semantics_revised": 0,
        "empirical_metadata_corrected": 0,
        "empirical_source_evidence_appended": 0,
        "already_applied": 0,
        "mappings_added": 0,
    }

    for raw_decision in decisions:
        decision = _require_object(raw_decision, "decision")
        decision_id = _non_empty_string(decision.get("id"), "decision.id")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{2,127}", decision_id):
            raise ValueError(f"decision.id contains unsupported characters: {decision_id!r}")
        if decision_id in seen_ids:
            raise ValueError(f"duplicate decision id: {decision_id}")
        seen_ids.add(decision_id)
        action = decision.get("action")
        evidence_followup = action == "append_empirical_source_evidence"
        evidence_revision = action == "revise_empirical_source_semantics"
        if action not in {
            "verify_empirical_source_semantics",
            "append_empirical_source_evidence",
            "revise_empirical_source_semantics",
        }:
            raise ValueError(
                "empirical source-semantics decisions require action="
                "'verify_empirical_source_semantics', 'append_empirical_source_evidence', "
                "or 'revise_empirical_source_semantics'"
            )
        target_obj = _require_object(decision.get("target"), "decision.target")
        target = (
            _non_empty_string(target_obj.get("source"), "target.source"),
            _non_empty_string(target_obj.get("code"), "target.code"),
        )
        if target in seen_targets:
            raise ValueError(f"multiple decisions target the same field: {target}")
        seen_targets.add(target)
        row = by_identity.get(target)
        if row is None:
            raise ValueError(f"unknown target source field: {target[0]}::{target[1]}")

        previous_status = _non_empty_string(
            decision.get("previous_status"), "decision.previous_status"
        )
        previous_resolution = _non_empty_string(
            decision.get("previous_status_resolution"),
            "decision.previous_status_resolution",
        )
        if previous_status not in {"unverified", "candidate", "verified", "conflict"}:
            raise ValueError("empirical decisions cannot override disproved fields")
        if previous_status == "conflict" and previous_resolution not in (
            EMPIRICAL_RESOLVABLE_CONFLICT_RESOLUTIONS
        ):
            raise ValueError(
                "empirical decisions cannot resolve this conflict type; "
                "only reference-status or reference-semantic conflicts are eligible"
            )
        if evidence_followup and (
            previous_status != "verified" or previous_resolution != "verified_by_empirical_addendum"
        ):
            raise ValueError(
                "empirical evidence follow-ups require a target already verified by E3"
            )
        if evidence_revision:
            status_evidence = row.get("status_evidence")
            history = row.get("adjudications", [])
            active_ids = (
                status_evidence.get("adjudication_ids", [])
                if isinstance(status_evidence, dict)
                else []
            )
            prior_e3_ids = (
                {
                    item.get("id")
                    for item in history
                    if isinstance(item, dict)
                    and item.get("action")
                    in {
                        "verify_empirical_source_semantics",
                        "append_empirical_source_evidence",
                        "revise_empirical_source_semantics",
                    }
                    and item.get("status") == "verified"
                    and item.get("evidence_basis") == "empirical_source_field_semantics"
                    and item.get("evidence_level") == "E3"
                }
                if isinstance(history, list)
                else set()
            )
            if (
                previous_status != "verified"
                or previous_resolution != "verified_by_empirical_addendum"
                or not isinstance(status_evidence, dict)
                or status_evidence.get("evidence_basis") != "empirical_source_field_semantics"
                or status_evidence.get("evidence_level") != "E3"
                or not isinstance(active_ids, list)
                or not prior_e3_ids.intersection(active_ids)
            ):
                raise ValueError(
                    "empirical metadata revisions require an active E3-verified target"
                )
        if (
            previous_status == "verified"
            and not evidence_followup
            and not evidence_revision
            and previous_resolution not in {"matched", "verified_by_source_contract"}
        ):
            raise ValueError(
                "verified metadata correction requires previous_status_resolution="
                "'matched' or 'verified_by_source_contract'"
            )
        previous = _metadata_snapshot(decision.get("previous"), "decision.previous")
        matrix_projection_removals = decision.get("matrix_projection_removals", [])
        if not isinstance(matrix_projection_removals, list):
            raise TypeError("decision.matrix_projection_removals must be a list")
        normalized_matrix_removals: list[dict[str, str]] = []
        seen_matrix_removals: set[tuple[str, str]] = set()
        for index, raw_removal in enumerate(matrix_projection_removals):
            removal = _require_object(raw_removal, f"decision.matrix_projection_removals[{index}]")
            pair = (
                _non_empty_string(removal.get("canonical"), "matrix removal canonical"),
                _non_empty_string(removal.get("source"), "matrix removal source"),
            )
            if pair in seen_matrix_removals:
                raise ValueError(f"duplicate field-matrix projection removal: {pair}")
            seen_matrix_removals.add(pair)
            normalized_matrix_removals.append({"canonical": pair[0], "source": pair[1]})
        if normalized_matrix_removals and (
            action != "verify_empirical_source_semantics" or evidence_followup
        ):
            raise ValueError(
                "matrix projection removals require a new empirical source-semantics decision"
            )
        after = {
            "canonical": _non_empty_string(decision.get("canonical"), "decision.canonical"),
            "meaning": _non_empty_string(decision.get("meaning"), "decision.meaning"),
            "unit": decision.get("unit", ""),
        }
        if not isinstance(after["unit"], str):
            raise TypeError("decision.unit must be a string")
        after["unit"] = after["unit"].strip()
        if evidence_followup and previous != after:
            raise ValueError(
                "empirical evidence follow-ups must preserve canonical, meaning, and unit"
            )
        rationale = _non_empty_string(decision.get("rationale"), "decision.rationale")
        sample = _validate_empirical_sample(decision.get("sample"))
        previous_conflicts = decision.get("previous_attribute_conflicts")
        section = _non_empty_string(decision.get("section"), "decision.section")
        adjudication = {
            "id": decision_id,
            "action": action,
            "status": "verified",
            "reviewer": reviewer,
            "reviewed_on": reviewed_on,
            "decision_file": decision_path.replace("\\", "/"),
            "evidence_file": evidence_relative,
            "evidence_sha256": evidence_digest,
            "evidence_basis": "empirical_source_field_semantics",
            "evidence_level": "E3",
            "previous_status": previous_status,
            "previous_status_resolution": previous_resolution,
            "previous_metadata": previous,
            "metadata_change": {"before": previous, "after": after},
            "previous_attribute_conflicts": copy.deepcopy(previous_conflicts),
            "rationale": rationale,
            "sample": sample,
        }
        if normalized_matrix_removals:
            adjudication["matrix_projection_removals"] = copy.deepcopy(normalized_matrix_removals)
        history = row.get("adjudications", [])
        if not isinstance(history, list):
            raise TypeError("source field adjudications must be a list")
        prior = next(
            (item for item in history if isinstance(item, dict) and item.get("id") == decision_id),
            None,
        )
        if prior is not None:
            if (
                prior != adjudication
                or row.get("status") != "verified"
                or row.get("status_resolution") != "verified_by_empirical_addendum"
            ):
                raise ValueError(
                    f"decision id already exists with different content: {decision_id}"
                )
            if _metadata(row) != after:
                history_index = history.index(prior)
                expected_metadata = after
                later_empirical_actions = [
                    item
                    for item in history[history_index + 1 :]
                    if isinstance(item, dict)
                    and item.get("action")
                    in {
                        "append_empirical_source_evidence",
                        "revise_empirical_source_semantics",
                    }
                ]
                for later in later_empirical_actions:
                    transition = later.get("metadata_change")
                    before = transition.get("before") if isinstance(transition, dict) else None
                    later_after = transition.get("after") if isinstance(transition, dict) else None
                    if (
                        later.get("status") != "verified"
                        or later.get("evidence_basis") != "empirical_source_field_semantics"
                        or later.get("evidence_level") != "E3"
                        or later.get("previous_metadata") != expected_metadata
                        or before != expected_metadata
                        or not isinstance(later_after, dict)
                    ):
                        raise ValueError(
                            f"decision id already exists with different content: {decision_id}"
                        )
                    if (
                        later.get("action") == "append_empirical_source_evidence"
                        and later_after != expected_metadata
                    ):
                        raise ValueError(
                            f"decision id already exists with different content: {decision_id}"
                        )
                    expected_metadata = _metadata_snapshot(
                        later_after, "registry adjudication metadata_change.after"
                    )
                if not later_empirical_actions or _metadata(row) != expected_metadata:
                    raise ValueError(
                        f"decision id already exists with different content: {decision_id}"
                    )
                stats["already_applied"] += 1
                continue
            _sync_empirical_field_matrix(
                updated, target[0], previous["canonical"], after["canonical"]
            )
            for removal in normalized_matrix_removals:
                _remove_stale_field_matrix_projection(
                    updated,
                    removal["canonical"],
                    removal["source"],
                    must_exist=False,
                )
            stats["already_applied"] += 1
            continue

        if (
            row.get("status") != previous_status
            or (row.get("status_resolution") or "status_missing") != previous_resolution
        ):
            raise ValueError(f"target status changed since review: {target[0]}::{target[1]}")
        if _metadata(row) != previous:
            raise ValueError(f"target metadata changed since review: {target[0]}::{target[1]}")

        current_conflicts = row.get("attribute_conflicts", {})
        if evidence_followup and current_conflicts not in (None, {}, []):
            raise ValueError(
                "empirical evidence follow-ups cannot target active attribute conflicts"
            )
        if previous_conflicts is not None:
            if not isinstance(previous_conflicts, dict) or previous_conflicts != current_conflicts:
                raise ValueError("previous_attribute_conflicts must exactly match the target")
        elif current_conflicts not in (None, {}, []):
            raise ValueError(
                "empirical decisions with active attribute conflicts must snapshot them"
            )

        row.update(after)
        _sync_empirical_field_matrix(updated, target[0], previous["canonical"], after["canonical"])
        for removal in normalized_matrix_removals:
            _remove_stale_field_matrix_projection(
                updated,
                removal["canonical"],
                removal["source"],
                # A source's old projection may already have moved to its new
                # canonical in _sync_empirical_field_matrix. The historical
                # removal was validated above; absence here is then expected.
                must_exist=False,
            )
        row["status"] = "verified"
        if not evidence_followup:
            row["status_resolution"] = "verified_by_empirical_addendum"
        if previous_conflicts is not None:
            row["attribute_conflicts"] = {}
        row.setdefault("adjudications", []).append(copy.deepcopy(adjudication))
        reference_evidence = row.setdefault("reference_evidence", [])
        if not isinstance(reference_evidence, list):
            raise TypeError("source field reference_evidence must be a list")
        reference_evidence.append(
            {
                "section": section,
                **after,
                "status_raw": f"E3 empirical source-field semantic adjudication {reviewed_on}",
                "status": "verified",
                "adjudication_id": decision_id,
                "evidence_basis": "empirical_source_field_semantics",
                "evidence_level": "E3",
                "evidence_file": evidence_relative,
                "evidence_sha256": evidence_digest,
                "metadata_change": {"before": previous, "after": after},
                "sample": sample,
            }
        )
        sections = row.setdefault("sections", [])
        if not isinstance(sections, list):
            raise TypeError("source field sections must be a list")
        if section not in sections:
            sections.append(section)
            sections.sort()
        if not row.get("section"):
            row["section"] = section

        status_evidence = row.setdefault("status_evidence", {})
        if not isinstance(status_evidence, dict):
            raise TypeError("source field status_evidence must be an object")
        values = status_evidence.setdefault("values", [])
        if not isinstance(values, list):
            raise TypeError("source field status_evidence.values must be a list")
        status_evidence["values"] = ["verified"]
        adjudication_ids = status_evidence.setdefault("adjudication_ids", [])
        if not isinstance(adjudication_ids, list):
            raise TypeError("source field status_evidence.adjudication_ids must be a list")
        if decision_id not in adjudication_ids:
            adjudication_ids.append(decision_id)
        status_evidence.update(
            {
                "evidence_basis": "empirical_source_field_semantics",
                "evidence_level": "E3",
                "evidence_file": evidence_relative,
                "evidence_sha256": evidence_digest,
                "sample": sample,
            }
        )
        # This projection points at the latest E3 evidence. Do not leave the
        # previous evidence's date/count summary attached to the new file.
        for summary_key in ("sample_trade_dates", "overlap_counts"):
            status_evidence.pop(summary_key, None)
            if summary_key in sample:
                status_evidence[summary_key] = copy.deepcopy(sample[summary_key])
        affected_codes.add(target[1])
        if evidence_followup:
            stats["empirical_source_evidence_appended"] += 1
        elif evidence_revision:
            stats["empirical_source_semantics_revised"] += 1
        else:
            stats["empirical_source_semantics_verified"] += 1
        if not evidence_followup and previous != after:
            stats["empirical_metadata_corrected"] += 1

    # Repair projections for older active E3 rows as well. Before this route
    # existed, several evidence-complete decisions were entered manually and
    # their field_matrix entries were left stale or absent.
    for row in updated.get("source_fields", []):
        if not isinstance(row, dict):
            continue
        history = row.get("adjudications", [])
        has_empirical_history = isinstance(history, list) and any(
            isinstance(item, dict)
            and item.get("action")
            in {
                "verify_empirical_source_semantics",
                "append_empirical_source_evidence",
                "empirical_semantic_adjudication",
            }
            for item in history
        )
        status_evidence = row.get("status_evidence")
        if (
            has_empirical_history
            and row.get("status") == "verified"
            and row.get("status_resolution") == "verified_by_empirical_addendum"
            and isinstance(status_evidence, dict)
            and status_evidence.get("evidence_basis") == "empirical_source_field_semantics"
            and status_evidence.get("evidence_level") == "E3"
            and isinstance(row.get("source"), str)
            and isinstance(row.get("canonical"), str)
            and row.get("canonical")
        ):
            _sync_empirical_field_matrix(updated, row["source"], "", row["canonical"])
            _sync_empirical_source_field_addenda(updated, row, repo_root)

    if affected_codes:
        _refresh_aggregate_projection(updated, affected_codes)
    return updated, stats


def _add_source_contract_matrix_source(
    registry: dict[str, Any], source: str, canonical: str
) -> None:
    """Keep the field-matrix projection in sync with a verified source field."""
    registry_source = source
    source = _matrix_display_source(registry_source)
    field_matrix = registry.get("field_matrix")
    if field_matrix is None:
        field_matrix = {}
        registry["field_matrix"] = field_matrix
    if not isinstance(field_matrix, dict):
        raise TypeError("registry.field_matrix must be an object")
    sources = field_matrix.setdefault(canonical, [])
    if not isinstance(sources, list) or any(not isinstance(item, str) for item in sources):
        raise TypeError(f"registry.field_matrix[{canonical!r}] must be a list of source names")
    for legacy_source in _legacy_matrix_display_sources(registry_source):
        if legacy_source != source and legacy_source in sources:
            sources.remove(legacy_source)
    if source not in sources:
        sources.append(source)
        sources.sort()


def _sync_empirical_source_field_addenda(
    registry: dict[str, Any], row: dict[str, Any], repo_root: Path
) -> None:
    """Keep legacy baseline addenda aligned with the active source-field E3 metadata."""
    declarations = registry.get("source_field_addenda", [])
    status_evidence = row.get("status_evidence")
    if not isinstance(declarations, list) or not isinstance(status_evidence, dict):
        return
    evidence_file = status_evidence.get("evidence_file")
    evidence_level = status_evidence.get("evidence_level")
    if (
        row.get("status") != "verified"
        or row.get("status_resolution") != "verified_by_empirical_addendum"
        or status_evidence.get("evidence_basis") != "empirical_source_field_semantics"
        or evidence_level != "E3"
        or not isinstance(evidence_file, str)
        or not evidence_file
    ):
        return

    evidence_path_value = Path(evidence_file)
    if evidence_path_value.parts[:2] == ("docs", "field_verification"):
        resolved_evidence_path, _ = _inside_verification_dir(
            evidence_file, "empirical source-field addendum evidence", relative_base=repo_root
        )
    else:
        resolved_evidence_path, _ = _inside_verification_dir(
            evidence_file, "empirical source-field addendum evidence", relative_base=VERIFY_DIR
        )
    repo_relative_evidence = resolved_evidence_path.relative_to(repo_root.resolve()).as_posix()

    source, code = row.get("source"), row.get("code")
    for item in declarations:
        if not isinstance(item, dict) or (item.get("source"), item.get("code")) != (source, code):
            continue
        prior_canonical = item.get("canonical")
        for key in ("canonical", "meaning", "unit"):
            item[key] = row.get(key, "")
        item["evidence_level"] = evidence_level
        item["evidence_file"] = repo_relative_evidence
        if item.get("matrix_field") == prior_canonical:
            item["matrix_field"] = row.get("canonical", "")


def _matrix_display_source(source: str) -> str:
    """Normalize a registry source identity to the display label used by field_matrix."""
    aliases = {
        "TDX-eltdx(适配层)": "TDX-eltdx",
    }
    if source in aliases:
        return aliases[source]
    return source


def _legacy_matrix_display_sources(source: str) -> tuple[str, ...]:
    """Return retired display labels that can be removed during source re-projection."""
    aliases = {"财联社(cls)": ("财联社",)}
    return aliases.get(source, ())


def _validate_source_contract_matrix_removals(
    value: Any,
    *,
    action: str,
    target_source: str,
    by_identity: dict[tuple[str, str], dict[str, Any]],
) -> list[dict[str, str]]:
    """Validate projection cleanup tied to explicitly retired legacy identities."""
    if not isinstance(value, list):
        raise TypeError("decision.matrix_projection_removals must be a list")
    if value and action != "reconcile_source_contract_matrix":
        raise ValueError(
            "matrix projection removals require action='reconcile_source_contract_matrix'"
        )
    if action == "reconcile_source_contract_matrix" and not value:
        raise ValueError("reconcile_source_contract_matrix requires projection removals")

    display_sources = {
        _matrix_display_source(target_source),
        *_legacy_matrix_display_sources(target_source),
    }
    seen: set[tuple[str, str]] = set()
    normalized: list[dict[str, str]] = []
    for index, raw in enumerate(value):
        removal = _require_object(raw, f"decision.matrix_projection_removals[{index}]")
        canonical = _non_empty_string(removal.get("canonical"), "matrix removal canonical")
        source = _non_empty_string(removal.get("source"), "matrix removal source")
        pair = (canonical, source)
        if pair in seen:
            raise ValueError(f"duplicate field-matrix projection removal: {pair}")
        seen.add(pair)
        if source not in display_sources:
            raise ValueError(
                "source-contract matrix reconciliation may remove only the target source's "
                "display projection"
            )

        retired = by_identity.get((target_source, canonical))
        snapshot = retired.get("superseded_status_evidence") if isinstance(retired, dict) else None
        evidence = retired.get("adjudication_evidence") if isinstance(retired, dict) else None
        if (
            not isinstance(retired, dict)
            or retired.get("status") != "disproved"
            or retired.get("status_resolution") != "retired_legacy_path"
            or not isinstance(snapshot, dict)
            or snapshot.get("source") != target_source
            or snapshot.get("code") != canonical
            or not isinstance(evidence, dict)
            or evidence.get("decision") != "disproved"
        ):
            raise ValueError(
                f"matrix projection removal must reference an evidenced retired legacy path: "
                f"{target_source}::{canonical}"
            )
        if any(
            row.get("source") == target_source
            and row.get("canonical") == canonical
            and row.get("status") != "disproved"
            for row in by_identity.values()
        ):
            raise ValueError(
                f"cannot remove a matrix projection still supported by an active source field: "
                f"{target_source}::{canonical}"
            )
        normalized.append({"canonical": canonical, "source": source})
    return normalized


def _sync_manual_collision_matrix_projections(registry: dict[str, Any]) -> None:
    """Repair projections for all persisted manual collision decisions, idempotently."""
    for row in fra.source_field_records(registry):
        canonical = row.get("canonical")
        if (
            row.get("status") == "verified"
            and row.get("status_resolution") == "manual_collision_adjudication"
            and isinstance(row.get("source"), str)
            and isinstance(canonical, str)
            and canonical
        ):
            _add_source_contract_matrix_source(registry, row["source"], canonical)


def _prepare_derived_relation_decision(
    raw_decision: Any,
    reviewer: str,
    reviewed_on: str,
    decision_path: str,
    by_identity: dict[tuple[str, str], dict[str, Any]],
    lineage: dict[str, Any],
) -> dict[str, Any]:
    decision = _require_object(raw_decision, "decision")
    if any(marker in reviewer.casefold() for marker in ("填写", "占位", "待确认", "待验证")):
        raise ValueError("reviewer must replace the template placeholder")
    decision_id = _non_empty_string(decision.get("id"), "decision.id")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{2,127}", decision_id):
        raise ValueError(f"decision.id contains unsupported characters: {decision_id!r}")
    if decision.get("action") != "verify_derived_relation":
        raise ValueError("derived-relation decisions require action='verify_derived_relation'")
    target_obj = _require_object(decision.get("target"), "decision.target")
    target = (
        _non_empty_string(target_obj.get("source"), "target.source"),
        _non_empty_string(target_obj.get("code"), "target.code"),
    )
    target_record = by_identity.get(target)
    if target_record is None:
        raise ValueError(f"unknown target source field: {target[0]}::{target[1]}")
    previous_status = _non_empty_string(decision.get("previous_status"), "decision.previous_status")
    if previous_status not in {"unverified", "candidate"}:
        raise ValueError(
            "derived-relation verification only accepts unverified or candidate fields"
        )
    previous_resolution = _non_empty_string(
        decision.get("previous_status_resolution"),
        "decision.previous_status_resolution",
    )
    previous_metadata = _metadata_snapshot(decision.get("previous"), "decision.previous")
    after_metadata = {
        key: _non_empty_string(decision.get(key), f"decision.{key}")
        for key in ("canonical", "meaning", "unit")
    }
    for key, new_value in after_metadata.items():
        if _is_placeholder_metadata(new_value, key, target[1]):
            raise ValueError(f"derived-relation evidence requires a concrete {key}")
        old_value = previous_metadata[key]
        if old_value != new_value and not _is_placeholder_metadata(old_value, key, target[1]):
            raise ValueError(f"derived-relation evidence cannot overwrite established {key}")
    rationale = _non_empty_string(decision.get("rationale"), "decision.rationale")
    if any(marker in rationale.casefold() for marker in ("填写", "占位", "待确认", "待验证")):
        raise ValueError("decision.rationale must replace the template placeholder")
    formula_evidence = dre.validate_derived_relation(
        decision.get("formula_evidence"),
        target,
        by_identity,
        lineage,
        VERIFY_DIR,
        reviewed_on,
    )
    section = (
        f"derived relation: {formula_evidence['expression']} · {formula_evidence['sample_file']}"
    )
    adjudication = {
        "id": decision_id,
        "action": "verify_derived_relation",
        "status": "verified",
        "reviewer": reviewer,
        "reviewed_on": reviewed_on,
        "decision_file": decision_path,
        "evidence_basis": "derived_relation",
        "previous_status": previous_status,
        "status_resolution_change": {
            "before": previous_resolution,
            "after": "verified_by_derived_relation",
        },
        "metadata_change": {"before": previous_metadata, "after": after_metadata},
        "rationale": rationale,
        "formula_evidence": formula_evidence,
    }
    return {
        "id": decision_id,
        "target": target,
        "record": target_record,
        "previous_status": previous_status,
        "previous_status_resolution": previous_resolution,
        "previous_metadata": previous_metadata,
        "after_metadata": after_metadata,
        "adjudication": adjudication,
        "section": section,
    }


def apply_derived_relation_adjudications(
    registry: dict[str, Any],
    lineage: dict[str, Any],
    decision_document: dict[str, Any],
    decision_path: str,
) -> tuple[dict[str, Any], dict[str, int]]:
    """Verify unknown fields through independently sourced, replayable equations."""
    if decision_document.get("schema_version") != 1:
        raise ValueError("unsupported derived-relation schema_version")
    if decision_document.get("evidence_basis") != "derived_relation":
        raise ValueError("derived-relation decisions require evidence_basis='derived_relation'")
    if decision_document.get("report"):
        raise ValueError("derived-relation decisions cannot include a collision report")
    reviewer = _non_empty_string(decision_document.get("reviewer"), "reviewer")
    reviewed_on = _validate_iso_date(decision_document.get("reviewed_on"), "reviewed_on")
    decisions = decision_document.get("decisions")
    if not isinstance(decisions, list) or not decisions:
        raise ValueError("decisions must be a non-empty list")

    updated = copy.deepcopy(registry)
    by_identity = {
        (record["source"], record["code"]): record for record in fra.source_field_records(updated)
    }
    seen_ids: set[str] = set()
    seen_targets: set[tuple[str, str]] = set()
    affected_codes: set[str] = set()
    stats = {"derived_relation_verified": 0, "already_applied": 0, "mappings_added": 0}
    for raw_decision in decisions:
        payload = _prepare_derived_relation_decision(
            raw_decision, reviewer, reviewed_on, decision_path, by_identity, lineage
        )
        decision_id = payload["id"]
        target = payload["target"]
        if decision_id in seen_ids:
            raise ValueError(f"duplicate decision id: {decision_id}")
        if target in seen_targets:
            raise ValueError(f"multiple decisions target the same field: {target}")
        seen_ids.add(decision_id)
        seen_targets.add(target)
        if _append_derived_relation_decision(payload):
            stats["derived_relation_verified"] += 1
            affected_codes.add(target[1])
        else:
            stats["already_applied"] += 1
    if affected_codes:
        _refresh_aggregate_projection(updated, affected_codes)
    return updated, stats


def _atomic_write_batch(outputs: dict[Path, str]) -> None:
    originals = {path: path.read_bytes() if path.exists() else None for path in outputs}
    staged: dict[Path, str] = {}
    replaced: list[Path] = []
    try:
        for path, content in outputs.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            descriptor, temporary = tempfile.mkstemp(
                prefix=path.name + ".", suffix=".tmp", dir=path.parent
            )
            staged[path] = temporary
            with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(content)
                handle.flush()
                os.fsync(handle.fileno())
        for path, temporary in staged.items():
            os.replace(temporary, path)
            replaced.append(path)
    except Exception as original_error:
        rollback_errors = []
        for path in reversed(replaced):
            try:
                original = originals[path]
                if original is None:
                    path.unlink(missing_ok=True)
                else:
                    descriptor, temporary = tempfile.mkstemp(
                        prefix=path.name + ".rollback.", suffix=".tmp", dir=path.parent
                    )
                    with os.fdopen(descriptor, "wb") as handle:
                        handle.write(original)
                        handle.flush()
                        os.fsync(handle.fileno())
                    os.replace(temporary, path)
            except Exception as rollback_error:  # rollback failure must be surfaced
                rollback_errors.append(f"{path}: {rollback_error}")
        if rollback_errors:
            raise RuntimeError(
                f"write failed ({original_error}); rollback also failed: {'; '.join(rollback_errors)}"
            ) from original_error
        raise
    finally:
        for temporary in staged.values():
            if os.path.exists(temporary):
                os.remove(temporary)


def _load_json(path: Path, label: str) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        value = json.load(handle)
    return _require_object(value, label)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="复核字段证据并同步字段注册表")
    parser.add_argument("--decisions", required=True, help="docs/field_verification 下的决策 JSON")
    parser.add_argument(
        "--apply", action="store_true", help="应用决策并原子更新 registry 与生成文档"
    )
    args = parser.parse_args(argv)

    try:
        decision_path, decision_rel = _inside_verification_dir(args.decisions, "decision file")
        if not decision_path.is_file():
            raise FileNotFoundError(f"decision file not found: {decision_rel}")
        decision_document = _load_json(decision_path, "decision document")
        registry = fra.load_registry(str(REGISTRY_PATH))
        evidence_basis = decision_document.get("evidence_basis")
        lineage: dict[str, Any] | None = None
        if evidence_basis == "source_contract":
            updated, stats = apply_source_contract_adjudications(
                registry, decision_document, decision_rel
            )
        elif evidence_basis == "empirical_source_field_semantics":
            updated, stats = apply_empirical_source_semantics_adjudications(
                registry, decision_document, decision_rel, repo_root=REPO_ROOT
            )
        elif evidence_basis == "public_web_observation":
            updated, stats = pwa.apply_public_web_observation_adjudications(
                registry, decision_document, decision_rel
            )
            _sync_public_web_field_matrix(updated, decision_document)
            if stats["public_web_observation_verified"]:
                affected_codes = {
                    item["target"]["code"]
                    for item in decision_document["decisions"]
                    if isinstance(item, dict) and isinstance(item.get("target"), dict)
                }
                _refresh_aggregate_projection(updated, affected_codes)
        elif evidence_basis == "derived_relation":
            lineage = sla.load_source_lineage(str(LINEAGE_PATH), registry=registry)
            updated, stats = apply_derived_relation_adjudications(
                registry, lineage, decision_document, decision_rel
            )
        elif evidence_basis is None:
            lineage = sla.load_source_lineage(str(LINEAGE_PATH), registry=registry)
            report_value = _non_empty_string(
                decision_document.get("report"), "decision document.report"
            )
            report_path, report_rel = _inside_verification_dir(
                report_value, "collision report", relative_base=VERIFY_DIR
            )
            if not report_path.is_file():
                raise FileNotFoundError(f"collision report not found: {report_rel}")
            report = _load_json(report_path, "collision report")
            updated, stats = apply_adjudications(
                registry,
                lineage,
                decision_document,
                report,
                report_rel,
                decision_rel,
            )
        else:
            raise ValueError(f"unsupported adjudication evidence_basis: {evidence_basis!r}")
        print(json.dumps(stats, ensure_ascii=False, sort_keys=True))
        if not args.apply:
            print("Preview only. Re-run with --apply after reviewing the proposed decisions.")
            return 0
        if updated == registry:
            print("All decisions were already applied; no files changed.")
            return 0

        if lineage is None:
            lineage = sla.load_source_lineage(str(LINEAGE_PATH), registry=registry)
        outputs = {
            REGISTRY_PATH: json.dumps(updated, ensure_ascii=False, indent=2) + "\n",
            FIELD_DICT_PATH: gfd.render_field_dict(updated),
            UNKNOWN_FIELDS_PATH: gfd.render_unknown_fields(updated),
            SOURCE_MAP_PATH: gfd.render_source_repository_map(updated, lineage),
            METADATA_GAPS_PATH: gfd.render_field_metadata_gaps(updated),
            AGGREGATE_REVIEW_PATH: gfd.render_field_aggregate_review(updated),
        }
        if updated.get("field_matrix") != registry.get("field_matrix"):
            matrix_view = fra.field_matrix_map(updated)
            matrix_sets = {key: set(value) for key, value in matrix_view.items()}
            outputs[FIELD_MATRIX_PATH] = gfm.render_document(
                matrix_sets, sum(len(value) for value in matrix_sets.values())
            )
        _atomic_write_batch(outputs)
        generated_views = [
            "field_dict.md",
            "unknown_fields.md",
            "source_repository_map.md",
            "field_metadata_gaps.md",
            "field_aggregate_review.md",
        ]
        if FIELD_MATRIX_PATH in outputs:
            generated_views.insert(1, "field_matrix.md")
        print("Updated field_registry.json and regenerated " + ", ".join(generated_views))
        return 0
    except (OSError, TypeError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
