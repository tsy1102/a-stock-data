"""Evidence-linked decisions to pause repeatedly analyzed collision targets."""

from __future__ import annotations

import json
import re
from datetime import date
from functools import lru_cache
from pathlib import Path, PurePosixPath
from typing import Any

from scripts import field_registry_api as FRA
from scripts import source_lineage_api as SLA
from scripts.evidence_hash import text_file_sha256_candidates
from scripts.collision_registry_context import (
    MARKET_SCOPED_PREFIXES,
    _runtime_codes_for_source_identity,
)

SCHEMA_VERSION = 1
VERIFY_DIR = Path(__file__).resolve().parents[1] / "docs" / "field_verification"
STATE_PATH = VERIFY_DIR / "collision_target_reviews.json"
_SHA256_RE = re.compile(r"[0-9a-f]{64}")
_ZHB_RUNTIME_PATH_PREFIXES = {
    "ZHB-tdxstat": "stat",
    "ZHB-tdxstat2": "stat2",
    "ZHB-tipinfo": "tipinfo",
}


@lru_cache(maxsize=1)
def _market_sources_capture_aliases() -> dict[tuple[str, str], tuple[str, ...]]:
    """Project exact KPL capture-evidence paths into market_sources runtime IDs.

    The registry uses ``市场源(market_sources)::col_N`` for these legacy raw
    slots, while collision snapshots retain them under
    ``market_sources.kpl_plate_strength[].raw_columns.col_N``. Keep this mapping evidence-bound to
    the specific KPL endpoint recorded by each registry identity.
    """
    try:
        registry = FRA.load_registry()
        records = FRA.source_field_records(registry)
    except (OSError, ValueError, TypeError):
        return {}

    aliases: dict[tuple[str, str], list[str]] = {}
    prefix = "kpl_plate_strength.[*]."
    for record in records:
        source = record.get("source")
        code = record.get("code")
        if source != "市场源(market_sources)" or not isinstance(code, str):
            continue
        evidence = record.get("capture_evidence")
        if not isinstance(evidence, list):
            continue
        for item in evidence:
            if not isinstance(item, dict):
                continue
            path = item.get("path")
            if not isinstance(path, str) or not path.startswith(prefix):
                continue
            runtime_path = path[len(prefix) :]
            if runtime_path.rsplit(".", 1)[-1] != code:
                continue
            normalized = SLA.normalize_runtime_field_code(
                "market_sources", f"kpl_plate_strength[].{runtime_path}"
            )
            aliases.setdefault((source, code), [])
            if normalized not in aliases[(source, code)]:
                aliases[(source, code)].append(normalized)
    return {identity: tuple(paths) for identity, paths in aliases.items()}


@lru_cache(maxsize=1)
def _scoped_registry_paths() -> dict[tuple[str, str], str]:
    """Resolve registered paths whose runtime identity includes an endpoint."""
    try:
        records = FRA.source_field_records()
    except (OSError, ValueError, TypeError):
        return {}
    return {
        (record["source"], record["code"]): (
            f"market.{record['path']}" if record["source"] == "同花顺-fuyao" else record["path"]
        )
        for record in records
        if record.get("source") in {"同花顺-fuyao", "FTShare"}
        and isinstance(record.get("code"), str)
        and isinstance(record.get("path"), str)
        and record["path"].startswith(("dragon_tiger.", "market.limit_up_pool_yesterday[]."))
    }


@lru_cache(maxsize=1)
def _market_registry_records() -> dict[tuple[str, str], dict[str, Any]]:
    try:
        records = FRA.source_field_records()
    except (OSError, ValueError, TypeError):
        return {}
    return {
        (record["source"], record["code"]): record
        for record in records
        if isinstance(record.get("source"), str) and isinstance(record.get("code"), str)
    }


def _valid_review(review: Any) -> tuple[bool, str | None]:
    required = {
        "field_id",
        "status",
        "reviewed_on",
        "rationale",
        "evidence_refs",
        "reopen_when",
    }
    if not isinstance(review, dict) or set(review) != required:
        return False, "review has an invalid shape"
    if (
        not isinstance(review.get("field_id"), str)
        or not review["field_id"].strip()
        or review["field_id"] != review["field_id"].strip()
    ):
        return False, "review field_id must be a non-empty string"
    status = review.get("status")
    if not isinstance(status, str) or status not in {"deferred", "active"}:
        return False, "review status must be deferred or active"
    reviewed_on = review.get("reviewed_on")
    if not isinstance(reviewed_on, str):
        return False, "reviewed_on must be an ISO date"
    try:
        if date.fromisoformat(reviewed_on).isoformat() != reviewed_on:
            return False, "reviewed_on must be an ISO date"
    except ValueError:
        return False, "reviewed_on must be an ISO date"
    if not isinstance(review.get("rationale"), str) or not review["rationale"].strip():
        return False, "review rationale must be non-empty"
    references = review.get("evidence_refs")
    if not isinstance(references, list) or not references:
        return False, "review must cite at least one evidence file"
    for reference in references:
        if not isinstance(reference, dict) or set(reference) != {"path", "sha256"}:
            return False, "evidence reference has an invalid shape"
        if not isinstance(reference.get("path"), str) or not reference["path"].strip():
            return False, "evidence reference path must be non-empty"
        if not isinstance(reference.get("sha256"), str) or not _SHA256_RE.fullmatch(
            reference["sha256"]
        ):
            return False, "evidence reference SHA-256 is invalid"
    conditions = review.get("reopen_when")
    if (
        not isinstance(conditions, list)
        or not conditions
        or any(not isinstance(item, str) or not item.strip() for item in conditions)
    ):
        return False, "reopen_when must contain at least one condition"
    return True, None


def _evidence_is_current(reference: dict[str, str], repository_root: Path) -> bool:
    relative = PurePosixPath(reference["path"])
    if (
        relative.is_absolute()
        or not relative.parts
        or any(part in {"", ".", ".."} for part in relative.parts)
    ):
        return False
    root = repository_root.resolve()
    evidence_path = root.joinpath(*relative.parts).resolve()
    try:
        evidence_path.relative_to(root)
        digests = text_file_sha256_candidates(evidence_path)
    except (OSError, ValueError):
        return False
    return reference["sha256"] in digests


def load_reviews(
    path: str | Path = STATE_PATH,
    *,
    repository_root: str | Path | None = None,
) -> tuple[dict[str, dict[str, Any]], list[str], bool]:
    """Load review decisions without rewriting them; stale evidence reopens its target."""
    state_path = Path(path)
    if not state_path.is_file():
        return {}, [], True
    try:
        with state_path.open("r", encoding="utf-8") as handle:
            state = json.load(handle)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        return {}, [f"目标审阅台账读取失败，不应用搁置状态：{exc}"], False
    if (
        not isinstance(state, dict)
        or set(state) != {"schema_version", "reviews"}
        or type(state.get("schema_version")) is not int
        or state["schema_version"] != SCHEMA_VERSION
        or not isinstance(state.get("reviews"), list)
    ):
        return {}, ["目标审阅台账结构或版本无效，不应用搁置状态"], False

    root = Path(repository_root) if repository_root is not None else VERIFY_DIR.parents[1]
    reviews: dict[str, dict[str, Any]] = {}
    warnings: list[str] = []
    for review in state["reviews"]:
        valid, reason = _valid_review(review)
        if not valid:
            return {}, [f"目标审阅台账记录无效，不应用搁置状态：{reason}"], False
        field_id = review["field_id"]
        if field_id in reviews:
            return {}, [f"目标审阅台账重复登记字段 {field_id}，不应用搁置状态"], False
        if not all(_evidence_is_current(reference, root) for reference in review["evidence_refs"]):
            warnings.append(
                f"字段 {field_id} 的搁置证据已变化或不可读，本轮重新开放该目标并要求复核"
            )
            continue
        reviews[field_id] = review
    return reviews, warnings, True


def filter_targets(
    field_ids: list[str],
    reviews: dict[str, dict[str, Any]],
    *,
    lineage: dict[str, Any] | None = None,
) -> tuple[list[str], list[dict[str, Any]]]:
    """Remove currently evidenced deferred identities across registered aliases.

    Collision reports use runtime IDs such as ``kpl.max_seal`` while review
    decisions may retain registry IDs such as
    ``开盘啦(kpl_limit_up_detail)::max_seal``. Resolve both through the
    confirmed source-lineage aliases and the exact runtime path normalizer so
    a valid deferral applies to the same field without crossing providers.
    """
    if lineage is None:
        lineage = SLA.load_source_lineage()

    def identity_keys(field_id: str) -> set[tuple[str, str]]:
        if "::" in field_id:
            source, code = field_id.split("::", 1)
        else:
            source, separator, code = field_id.partition(".")
            if not separator:
                bracket = field_id.find("[")
                if bracket <= 0:
                    return {(field_id, "")}
                source, code = field_id[:bracket], field_id[bracket:]
        if not source or not code:
            return set()

        runtime_sources = lineage.get("runtime_sources", {})
        aliases = (
            [source]
            if source in runtime_sources
            else SLA.runtime_aliases_for_source(source, lineage)
        )
        if not aliases:
            return {(source, code)}
        identities = set()
        for alias in aliases:
            if alias not in runtime_sources:
                continue
            normalized_code = SLA.normalize_runtime_field_code(alias, code)
            if (alias, source) in {("fuyao", "同花顺-fuyao"), ("ftshare", "FTShare")}:
                scoped_path = _scoped_registry_paths().get((source, code))
                if scoped_path:
                    identities.add((alias, scoped_path))
                    continue
            zhb_branch = _ZHB_RUNTIME_PATH_PREFIXES.get(source) if alias == "zhb" else None
            if (
                zhb_branch
                and normalized_code != zhb_branch
                and not normalized_code.startswith(f"{zhb_branch}.")
            ):
                normalized_code = f"{zhb_branch}.{normalized_code}"
            if alias == "market_sources" and source in {
                "市场源(market_sources)",
                "开盘啦(kpl)",
            }:
                record = _market_registry_records().get((source, code))
                scoped_codes = _runtime_codes_for_source_identity(
                    source,
                    alias,
                    code,
                    capture_evidence=record.get("capture_evidence") if record else None,
                    field_path=record.get("path") if record else None,
                    field_record=record,
                )
                if scoped_codes:
                    identities.update((alias, runtime_code) for runtime_code in scoped_codes)
                    continue
                if source == "开盘啦(kpl)":
                    identities.add((source, code))
                    continue
                scoped_codes = _market_sources_capture_aliases().get((source, code), ())
                if scoped_codes:
                    identities.update((alias, runtime_code) for runtime_code in scoped_codes)
                    continue
                if source == "市场源(market_sources)" and not normalized_code.startswith(
                    MARKET_SCOPED_PREFIXES
                ):
                    identities.add((source, code))
                    continue
            identities.add((alias, normalized_code))
        return identities

    normalized_reviews = [(identity_keys(field_id), review) for field_id, review in reviews.items()]
    active: list[str] = []
    deferred: list[dict[str, Any]] = []
    deferred_review_ids: set[str] = set()
    for field_id in field_ids:
        target_keys = identity_keys(field_id)
        matching = [
            review
            for review_keys, review in normalized_reviews
            if target_keys and target_keys.intersection(review_keys)
        ]
        if not matching:
            active.append(field_id)
            continue

        # A newer explicit activation reopens the identity even if an older
        # alias spelling remains deferred. On the same review date, prefer
        # active so conflicting aliases fail open instead of suppressing work.
        review = max(
            matching,
            key=lambda item: (item.get("reviewed_on", ""), item.get("status") == "active"),
        )
        if review.get("status") == "deferred":
            review_id = review.get("field_id")
            if isinstance(review_id, str) and review_id not in deferred_review_ids:
                deferred.append(review)
                deferred_review_ids.add(review_id)
        else:
            active.append(field_id)
    return active, deferred
