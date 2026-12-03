"""Evidence-linked decisions to pause repeatedly analyzed collision targets."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import date
from pathlib import Path, PurePosixPath
from typing import Any

SCHEMA_VERSION = 1
VERIFY_DIR = Path(__file__).resolve().parents[1] / "docs" / "field_verification"
STATE_PATH = VERIFY_DIR / "collision_target_reviews.json"
_SHA256_RE = re.compile(r"[0-9a-f]{64}")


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
        digest = hashlib.sha256(evidence_path.read_bytes()).hexdigest()
    except (OSError, ValueError):
        return False
    return digest == reference["sha256"]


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
    field_ids: list[str], reviews: dict[str, dict[str, Any]]
) -> tuple[list[str], list[dict[str, Any]]]:
    """Remove only exact, currently evidenced deferred field identities."""
    active: list[str] = []
    deferred: list[dict[str, Any]] = []
    for field_id in field_ids:
        review = reviews.get(field_id)
        if review is None or review.get("status") != "deferred":
            active.append(field_id)
        else:
            deferred.append(review)
    return active, deferred
