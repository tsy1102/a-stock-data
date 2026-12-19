#!/usr/bin/env python3
"""Build a local, read-only coverage index for unresolved registry fields."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import os
import re
import sys
import tempfile
from collections import Counter, defaultdict
from typing import Any

from scripts.zhb_record_dates import zhb_field_date_qualified

for stream in (sys.stdout, sys.stderr):
    if stream is not None and hasattr(stream, "reconfigure"):
        stream.reconfigure(encoding="utf-8", errors="replace")

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRIPT_DIR)
DEFAULT_DATA_DIR = os.path.join(REPO_ROOT, "docs", "field_verification")
LOCAL_STATE_DIR = os.path.join(REPO_ROOT, ".tmp", "field_evidence_coverage")
TRADING_WINDOW_DAYS = 7
COVERAGE_ALGORITHM_VERSION = 6
ZHB_BRANCH_SOURCES = {
    "stat": "ZHB-tdxstat",
    "stat2": "ZHB-tdxstat2",
    "tipinfo": "ZHB-tipinfo",
}
COMPOSITE_TEXT = re.compile(r"[/／+＋、;；]|(?:或|兼)")


def coverage_input_fingerprint(data_dir: str = DEFAULT_DATA_DIR) -> str:
    """Identify policies and local capture revisions used by cached coverage."""
    inputs = (
        "docs/field_verification/field_registry.json",
        "docs/field_verification/source_lineage.json",
        "docs/field_verification/temporal_policy.json",
        "scripts/capture_retention.py",
        "scripts/collision_dates.py",
        "scripts/collision_registry_context.py",
        "scripts/collision_snapshots.py",
        "scripts/zhb_record_dates.py",
        "scripts/field_evidence_coverage.py",
        "scripts/temporal_policy.py",
        "scripts/field_registry_api.py",
        "scripts/source_lineage_api.py",
    )
    digest = hashlib.sha256()
    digest.update(f"coverage-algorithm:{COVERAGE_ALGORITHM_VERSION}\0".encode("ascii"))
    for relative in inputs:
        path = os.path.join(REPO_ROOT, *relative.split("/"))
        digest.update(relative.encode("utf-8"))
        digest.update(b"\0")
        with open(path, "rb") as handle:
            digest.update(handle.read())
        digest.update(b"\0")
    # Capture payloads can be gigabytes. File identity, size and nanosecond
    # modification time invalidate on normal writes without rereading raw data.
    from pathlib import Path
    from scripts.raw_capture_store import ARCHIVE_PATH, MIN_CAPTURE_DATE

    root = Path(data_dir)
    candidates: list[Path] = []
    if root.is_dir():
        for folder in sorted(root.iterdir()):
            if not folder.is_dir() or not re.fullmatch(r"\d{8}", folder.name):
                continue
            if folder.name < MIN_CAPTURE_DATE.strftime("%Y%m%d"):
                continue
            candidates.extend(
                p
                for p in folder.iterdir()
                if p.is_file()
                and (
                    p.name == "meta.json"
                    or p.name == ".capture-publication.json"
                    or (p.name.startswith("raw_") and p.suffix == ".json")
                )
            )
    if ARCHIVE_PATH.is_file():
        candidates.append(ARCHIVE_PATH)
    for capture_path in sorted(candidates, key=str):
        if capture_path.name == "meta.json":
            # The coverage summary is written after the index. Exclude that
            # derived value so publishing it does not invalidate its own index.
            metadata = json.loads(capture_path.read_text(encoding="utf-8"))
            if isinstance(metadata, dict):
                metadata.pop("field_evidence_coverage", None)
            digest.update(str(capture_path.relative_to(root)).encode("utf-8") + b"\0")
            digest.update(json.dumps(metadata, sort_keys=True, ensure_ascii=False).encode("utf-8"))
            continue
        stat = capture_path.stat()
        digest.update(
            f"{capture_path.relative_to(root) if capture_path.is_relative_to(root) else capture_path.name}:{stat.st_size}:{stat.st_mtime_ns}\0".encode(
                "utf-8"
            )
        )
    return digest.hexdigest()


sys.path.insert(0, SCRIPT_DIR)
import collision_dates as cdates
import collide
import field_registry_api as fra
import source_lineage_api as sla
from scripts.collision_snapshots import _UNQUALIFIED_QUOTE_FIELDS, _field_capture_metadata
from scripts import temporal_policy as TP
from scripts.collision_registry_context import _runtime_codes_for_source_identity


def _runtime_field_parts(fid: str) -> tuple[str, str]:
    if "." in fid:
        return tuple(fid.split(".", 1))  # type: ignore[return-value]
    if "[" in fid:
        split_at = fid.index("[")
        return fid[:split_at], fid[split_at:]
    return fid, ""


def _identity_index(
    source_fields: list[dict[str, Any]], lineage: dict[str, Any]
) -> tuple[dict[tuple[str, str], set[tuple[str, str]]], dict[tuple[str, str], dict[str, Any]]]:
    owners: dict[tuple[str, str], set[tuple[str, str]]] = defaultdict(set)
    records: dict[tuple[str, str], dict[str, Any]] = {}
    for record in source_fields:
        if record.get("status_resolution") == "retired_legacy_path":
            # A historical endpoint identity must not make a current runtime
            # path ambiguous merely because both share the same short leaf.
            continue
        identity = (record["source"], record["code"])
        records[identity] = record
        for alias in sla.runtime_aliases_for_source(record["source"], lineage):
            for normalized in _runtime_codes_for_source_identity(
                record["source"],
                alias,
                record["code"],
                capture_evidence=record.get("capture_evidence"),
                field_path=record.get("path"),
                field_record=record,
            ):
                owners[(alias, normalized)].add(identity)
            if alias == "zhb":
                full_view_code = sla.zhb_full_view_field_code(record["source"], record["code"])
                if full_view_code:
                    owners[(alias, full_view_code)].add(identity)
    return owners, records


def _target_route(
    identity: tuple[str, str],
    owners: dict[tuple[str, str], set[tuple[str, str]]],
    lineage: dict[str, Any],
    record: dict[str, Any] | None = None,
) -> tuple[str, list[str]]:
    source, code = identity
    if source in ZHB_BRANCH_SOURCES.values():
        return "mapped_by_explicit_branch", ["zhb"]
    aliases = sla.runtime_aliases_for_source(source, lineage)
    if not aliases:
        return "unmapped_source_alias", []
    exact = []
    ambiguous = []
    for alias in aliases:
        record = record or {}
        for normalized in _runtime_codes_for_source_identity(
            source,
            alias,
            code,
            capture_evidence=record.get("capture_evidence"),
            field_path=record.get("path"),
            field_record=record,
        ):
            matched = owners.get((alias, normalized), set())
            if matched == {identity}:
                exact.append(alias)
            elif identity in matched and len(matched) > 1:
                ambiguous.append(alias)
    if exact:
        return "mapped", sorted(set(exact))
    if ambiguous:
        return "ambiguous_runtime_identity", sorted(set(ambiguous))
    return "unmapped_runtime_path", sorted(set(aliases))


def _resolve_runtime_identity(
    fid: str,
    owners: dict[tuple[str, str], set[tuple[str, str]]],
    source_records: dict[tuple[str, str], dict[str, Any]],
    lineage: dict[str, Any],
) -> tuple[tuple[str, str] | None, str]:
    alias, code = _runtime_field_parts(fid)
    if alias == "zhb":
        prefix = "zhb."
        if not fid.startswith(prefix):
            return None, "unmapped_zhb_path"
        branch_path = fid[len(prefix) :]
        branch, separator, branch_code = branch_path.partition(".")
        if branch == "full":
            matches = owners.get(("zhb", branch_code), set())
            if len(matches) == 1:
                owner_identity = next(iter(matches))
                if owner_identity in source_records:
                    return owner_identity, "mapped_by_unique_full_view_owner"
            if len(matches) > 1:
                return None, "ambiguous_merged_zhb_full_view"
            return None, "unmapped_merged_zhb_full_view"
        source = ZHB_BRANCH_SOURCES.get(branch)
        branch_identity = (source, branch_code) if source and separator else None
        if branch_identity is not None and branch_identity in source_records:
            return branch_identity, "mapped_by_explicit_branch"
        return None, "unmapped_zhb_branch_or_code"

    if not code:
        return None, "runtime_path_has_no_field_code"
    if alias not in lineage.get("runtime_sources", {}):
        return None, "unknown_runtime_alias"
    normalized = sla.normalize_runtime_field_code(alias, code)
    matched = owners.get((alias, normalized), set())
    if len(matched) == 1:
        identity = next(iter(matched))
        return identity, "exact_runtime_identity"
    if len(matched) > 1:
        return None, "ambiguous_runtime_identity"
    return None, "unmapped_runtime_path"


def _has_value(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, bool):
        return True
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (int, float)):
        return math.isfinite(float(value))
    if isinstance(value, (list, dict)):
        return True
    return False


def _target_kind(record: dict[str, Any]) -> str | None:
    status = record.get("status", "unverified")
    if status == "disproved":
        return None
    if status in {"unverified", "candidate", "conflict"}:
        return "unresolved_status"
    if status != "verified":
        return "unresolved_status"
    if fra.source_field_semantic_issues(record):
        return "metadata_gap"
    if not str(record.get("canonical") or "").strip():
        return "canonical_name_review"
    if COMPOSITE_TEXT.search(
        " ".join(str(record.get(key) or "") for key in ("canonical", "meaning"))
    ):
        return "composite_text_review"
    return None


def build_field_coverage(
    snapshots: list[Any],
    registry: dict[str, Any],
    lineage: dict[str, Any],
    report_date: dt.date,
    *,
    trading_window_dates: list[dt.date],
    event_start: dt.date | None = None,
    event_end: dt.date | None = None,
    selection_warnings: list[str] | None = None,
    timestamp_witness_index: dict[str, dict[str, Any]] | None = None,
    input_fingerprint: str | None = None,
) -> dict[str, Any]:
    """Summarize source-specific raw observations without retaining their values."""
    source_fields = fra.source_field_records(registry)
    owners, source_records = _identity_index(source_fields, lineage)
    timestamp_witness_index = timestamp_witness_index or {}
    targets: dict[tuple[str, str], dict[str, Any]] = {}
    for record in source_fields:
        kind = _target_kind(record)
        if kind is None:
            continue
        identity = (record["source"], record["code"])
        route_status, aliases = _target_route(identity, owners, lineage, record)
        source_lineage = lineage.get("sources", {}).get(record["source"], {})
        targets[identity] = {
            "source": record["source"],
            "code": record["code"],
            "registry_status": record.get("status", "unverified"),
            "target_kind": kind,
            "identity_status": route_status,
            "runtime_aliases": aliases,
            "independence_family": source_lineage.get("independence_family"),
            "independence_status": source_lineage.get("independence_status", "unconfirmed"),
            "anchor_eligible": bool(source_lineage.get("anchor_eligible", False)),
            "candidate_samples": defaultdict(set),
            "source_as_of_samples": defaultdict(set),
            "event_record_samples": defaultdict(set),
            "date_origins": set(),
            "phases": set(),
            "source_statuses": set(),
        }

    path_diagnostics: dict[tuple[str, str, str], set[str]] = defaultdict(set)
    missing_event_dates = 0
    missing_market_dates = 0
    unverified_market_date_basis_records = 0
    out_of_window_market_dates = 0
    scheme_mismatches = 0
    snapshots_seen = 0
    kph_incomplete_pagination_snapshots = 0
    trading_window_set = set(trading_window_dates)
    field_capture_cache = {}
    for snapshot in snapshots:
        document = snapshot.document
        if not isinstance(document, dict):
            continue
        snapshots_seen += 1
        if snapshot.source == "kph":
            pagination = document.get("pagination")
            if not isinstance(pagination, dict) or pagination.get("complete") is not True:
                kph_incomplete_pagination_snapshots += 1
                continue
        include_context = bool(snapshot.meta.get("include_context")) or snapshot.source == "ftshare"
        if snapshot.source in collide.CONTEXT_ONLY_SOURCES and not include_context:
            continue
        if not include_context:
            document, _ = collide._without_context_records(document, snapshot.source)
        scheme = document.get("scheme")
        reuse_meta = document.get("__source_meta__")
        reuse = reuse_meta.get("route_reuse") if isinstance(reuse_meta, dict) else None
        reused_codes = (
            set(reuse["codes"])
            if snapshot.source == "em_fund_flow"
            and isinstance(reuse, dict)
            and reuse.get("source") == "push2"
            and isinstance(reuse.get("codes"), list)
            else set()
        )
        meta_sources = snapshot.meta.get("sources")
        source_meta = (
            meta_sources.get(snapshot.source, {}) if isinstance(meta_sources, dict) else {}
        )
        meta_schemes = snapshot.meta.get("schemes")
        declared_scheme = source_meta.get("scheme") if isinstance(source_meta, dict) else None
        if not declared_scheme and isinstance(meta_schemes, dict):
            declared_scheme = meta_schemes.get(snapshot.source)
        scheme_ok = bool(scheme) and (not declared_scheme or scheme == declared_scheme)
        if not scheme_ok:
            scheme_mismatches += 1
            path_diagnostics[("scheme", snapshot.source, str(scheme or "missing"))].add(
                str(declared_scheme or "missing")
            )

        for path_prefix, container in collide._record_containers_with_paths(
            document, snapshot.source, include_context=include_context
        ):
            for container_code, record in container.items():
                if container_code in reused_codes or (
                    snapshot.source == "market_sources" and path_prefix == "stock_changes_8201[]"
                ):
                    continue
                if not isinstance(record, dict):
                    continue
                event_source = snapshot.domain == cdates.CALENDAR
                sample_phase = snapshot.phase
                if event_source:
                    sample_day = cdates.event_record_date(snapshot.source, record)
                    if sample_day is None:
                        missing_event_dates += 1
                        continue
                    if event_start is not None and sample_day < event_start:
                        continue
                    if event_end is not None and sample_day > event_end:
                        continue
                    sample_date_origin = "record.event_date"
                else:
                    kph_ladder_trade_day = collide._kph_ladder_record_date(
                        snapshot.source, path_prefix, record
                    )
                    if snapshot.source == "fuyao" and (
                        path_prefix == "market.short_term_benchmark[]"
                        or isinstance(path_prefix, str)
                        and path_prefix.startswith("market.dragon_tiger.")
                    ):
                        units = snapshot.meta.get("capture_units", {})
                        benchmark = path_prefix == "market.short_term_benchmark[]"
                        if benchmark:
                            unit = (
                                units.get("fuyao.short_term_benchmark", {})
                                if isinstance(units, dict)
                                else {}
                            )
                            sample_day = (
                                cdates.parse_date(unit.get("source_as_of_date"))
                                if isinstance(unit, dict)
                                and unit.get("source_as_of_date_basis") == "response.data.date"
                                else None
                            )
                        else:
                            market = document.get("market")
                            dragon = (
                                market.get("dragon_tiger") if isinstance(market, dict) else None
                            )
                            sample_day = (
                                cdates.parse_date(dragon.get("trade_date"))
                                if isinstance(dragon, dict)
                                else None
                            )
                        if sample_day is None:
                            missing_market_dates += 1
                            continue
                        if sample_day not in trading_window_set or sample_day > min(
                            report_date, snapshot.capture_date
                        ):
                            out_of_window_market_dates += 1
                            continue
                        sample_date_origin = "source_as_of" if benchmark else "response.trade_date"
                        if sample_day < snapshot.capture_date:
                            sample_phase = "closed"
                    elif snapshot.source == "market_sources" and path_prefix == "kph_limit_ladder":
                        if kph_ladder_trade_day is None:
                            missing_market_dates += 1
                            continue
                        if (
                            kph_ladder_trade_day not in trading_window_set
                            or kph_ladder_trade_day > report_date
                            or kph_ladder_trade_day > snapshot.capture_date
                        ):
                            out_of_window_market_dates += 1
                            continue
                        sample_day = kph_ladder_trade_day
                        sample_date_origin = "record.limit_time_unix_seconds"
                        if kph_ladder_trade_day < snapshot.capture_date:
                            sample_phase = "closed"
                    else:
                        market_trade_day = collide._ftshare_limit_up_trade_date(
                            snapshot.source, container_code, record
                        )
                        if collide._is_ftshare_limit_up_record(snapshot.source, container_code):
                            if market_trade_day is None:
                                missing_market_dates += 1
                                continue
                            if (
                                market_trade_day not in trading_window_set
                                or market_trade_day > report_date
                                or market_trade_day > snapshot.sample_date
                            ):
                                out_of_window_market_dates += 1
                                continue
                            sample_day = market_trade_day
                            sample_date_origin = "record.trade_date"
                        elif snapshot.source == "etf":
                            etf_trade_day = cdates.record_source_as_of_date(snapshot.source, record)
                            if etf_trade_day is None:
                                missing_market_dates += 1
                                if cdates.record_source_date_basis_unverified(
                                    snapshot.source, record
                                ):
                                    unverified_market_date_basis_records += 1
                                continue
                            if (
                                etf_trade_day not in trading_window_set
                                or etf_trade_day > report_date
                                or etf_trade_day > snapshot.capture_date
                            ):
                                out_of_window_market_dates += 1
                                continue
                            sample_day = etf_trade_day
                            sample_date_origin = "record.as_of_date"
                            if etf_trade_day < snapshot.capture_date:
                                sample_phase = "closed"
                        else:
                            sample_day = snapshot.sample_date
                            sample_date_origin = snapshot.date_origin
                if sample_day > report_date:
                    continue
                day_key = cdates.sample_date_key(snapshot.domain, sample_day)
                pairs: list[tuple[str, Any]] = []
                collide._flatten(
                    record,
                    snapshot.source,
                    scheme,
                    str(container_code),
                    day_key,
                    pairs,
                    include_structured_values=True,
                    path_prefix=None if snapshot.source == "push2ex" else path_prefix,
                )
                if snapshot.source == "push2ex":
                    from scripts.collision_snapshots import _push2ex_runtime_pairs

                    pairs = _push2ex_runtime_pairs(pairs, path_prefix)
                row_timestamp_checked = False
                if not event_source:
                    witness = timestamp_witness_index.get(snapshot.source)
                    if isinstance(witness, dict):
                        witness_field_id = witness.get("field_id")
                        raw_timestamp = next(
                            (value for field_id, value in pairs if field_id == witness_field_id),
                            None,
                        )
                        timestamp_date = TP.parse_timestamp_date(
                            raw_timestamp, str(witness.get("timestamp_format", ""))
                        )
                        if timestamp_date is not None:
                            row_timestamp_checked = True
                            sample_date_origin = (
                                "record.timestamp"
                                if timestamp_date == sample_day
                                else "timestamp_mismatch"
                            )
                for fid, value in pairs:
                    if fid in _UNQUALIFIED_QUOTE_FIELDS:
                        # Quote enrichment has no verified per-row trade date.
                        continue
                    if snapshot.source == "zhb" and not zhb_field_date_qualified(
                        record, fid, document.get("zhb_date")
                    ):
                        continue
                    if not _has_value(value):
                        continue
                    runtime_identity, route_reason = _resolve_runtime_identity(
                        fid, owners, source_records, lineage
                    )
                    if runtime_identity is None:
                        alias, runtime_code = _runtime_field_parts(fid)
                        normalized = sla.normalize_runtime_field_code(alias, runtime_code)
                        path_diagnostics[(route_reason, alias, normalized)].add(fid)
                        continue
                    target = targets.get(runtime_identity)
                    if target is None:
                        continue
                    entity_code = collide._record_code(
                        record, container_code, source=snapshot.source
                    )
                    target["candidate_samples"][day_key].add(entity_code)
                    target["date_origins"].add(sample_date_origin)
                    target["phases"].add(sample_phase)
                    target["source_statuses"].add(snapshot.status)
                    event_date_is_explicit = event_source
                    capture_key = (id(snapshot), fid, sample_day, sample_phase, path_prefix)
                    if capture_key not in field_capture_cache:
                        field_capture_cache[capture_key] = _field_capture_metadata(
                            snapshot, fid, sample_day, sample_phase, path_prefix
                        )
                    _, _, field_phase, field_status, provenance = field_capture_cache[capture_key]
                    closed_snapshot = event_source or field_phase == "closed"
                    if row_timestamp_checked:
                        source_date_is_explicit = sample_date_origin == "record.timestamp"
                    else:
                        source_date_is_explicit = (
                            snapshot.date_origin == "source_as_of"
                            and not provenance.get("capture_unit")
                        ) or sample_date_origin in {
                            "record.trade_date",
                            "record.as_of_date",
                            "record.limit_time_unix_seconds",
                            "record.timestamp",
                            "response.trade_date",
                        }
                        if provenance.get("capture_unit"):
                            unit = snapshot.meta.get("capture_units", {}).get(
                                provenance["capture_unit"], {}
                            )
                            basis = str(unit.get("source_as_of_date_basis") or "")
                            source_date_is_explicit |= cdates.parse_date(
                                unit.get("source_as_of_date")
                            ) == sample_day and basis.startswith(
                                ("response.", "record.", "validated_response.")
                            )
                    status_is_usable = field_status in {"ok", "partial"}
                    if scheme_ok and status_is_usable and event_date_is_explicit:
                        target["event_record_samples"][day_key].add(entity_code)
                    elif (
                        scheme_ok
                        and status_is_usable
                        and closed_snapshot
                        and source_date_is_explicit
                    ):
                        target["source_as_of_samples"][day_key].add(entity_code)

    field_rows = []
    for identity in sorted(targets):
        target = targets[identity]
        candidate_samples = target.pop("candidate_samples")
        source_as_of_samples = target.pop("source_as_of_samples")
        event_record_samples = target.pop("event_record_samples")
        date_origins = sorted(target.pop("date_origins"))
        phases = sorted(target.pop("phases"))
        source_statuses = sorted(target.pop("source_statuses"))
        valid_counts = {day: len(source_as_of_samples[day]) for day in sorted(source_as_of_samples)}
        candidate_counts = {day: len(candidate_samples[day]) for day in sorted(candidate_samples)}
        event_record_counts = {
            day: len(event_record_samples[day]) for day in sorted(event_record_samples)
        }
        target.update(
            {
                "source_as_of_days": sorted(source_as_of_samples),
                "event_record_days": sorted(event_record_samples),
                "candidate_days": sorted(candidate_samples),
                "source_as_of_sample_counts": valid_counts,
                "event_record_sample_counts": event_record_counts,
                "candidate_sample_counts": candidate_counts,
                "source_as_of_day_count": len(source_as_of_samples),
                "event_record_day_count": len(event_record_samples),
                "qualified_day_count": len(set(source_as_of_samples) | set(event_record_samples)),
                "candidate_day_count": len(candidate_samples),
                "latest_observed_day": max(candidate_samples) if candidate_samples else None,
                "date_origins": date_origins,
                "phases": phases,
                "source_statuses": source_statuses,
            }
        )
        field_rows.append(target)

    route_counts = Counter(reason for reason, _, _ in path_diagnostics)
    target_counts = Counter(row["identity_status"] for row in field_rows)
    queue_counts = Counter(row["target_kind"] for row in field_rows)
    verified_quality = {
        (record["source"], record["code"])
        for record in source_fields
        if record.get("status") == "verified" and fra.source_field_semantic_issues(record)
    }
    metadata_queue = {
        (row["source"], row["code"]) for row in field_rows if row["target_kind"] == "metadata_gap"
    }
    summary = {
        "status": "ok",
        "input_fingerprint": input_fingerprint or coverage_input_fingerprint(),
        "report_date": report_date.isoformat(),
        "date_policy": (
            "same as collision_dates; KPH requires pagination.complete=true; "
            "source_as_of or record event date required for qualified coverage"
        ),
        "trading_window_days": TRADING_WINDOW_DAYS,
        "trading_window_dates": [day.isoformat() for day in trading_window_dates],
        "event_window_start": event_start.isoformat() if event_start else None,
        "event_window_end": event_end.isoformat() if event_end else None,
        "snapshots_seen": snapshots_seen,
        "kph_incomplete_pagination_snapshots_excluded": kph_incomplete_pagination_snapshots,
        "pending_source_fields": len(field_rows),
        "target_queue_counts": {
            "unresolved_semantics": queue_counts.get("unresolved_status", 0),
            "verified_metadata_gaps": queue_counts.get("metadata_gap", 0),
            "verified_canonical_name_reviews": queue_counts.get("canonical_name_review", 0),
            "verified_composite_text_reviews": queue_counts.get("composite_text_review", 0),
        },
        "metadata_quality_identity_check": {
            "quality_audit_count": len(verified_quality),
            "coverage_only": sorted(metadata_queue - verified_quality),
            "quality_only": sorted(verified_quality - metadata_queue),
        },
        "mapped_targets": target_counts.get("mapped", 0)
        + target_counts.get("mapped_by_explicit_branch", 0),
        "ambiguous_targets": target_counts.get("ambiguous_runtime_identity", 0),
        "unmapped_targets": sum(
            count
            for route, count in target_counts.items()
            if route not in {"mapped", "mapped_by_explicit_branch", "ambiguous_runtime_identity"}
        ),
        "targets_observed": sum(bool(row["candidate_days"]) for row in field_rows),
        "targets_with_3_source_as_of_days": sum(
            row["source_as_of_day_count"] >= 3 for row in field_rows
        ),
        "targets_with_7_source_as_of_days": sum(
            row["source_as_of_day_count"] >= TRADING_WINDOW_DAYS for row in field_rows
        ),
        "targets_with_3_event_record_days": sum(
            row["event_record_day_count"] >= 3 for row in field_rows
        ),
        "ambiguous_or_unmapped_runtime_paths": sum(
            count
            for reason, count in route_counts.items()
            if reason not in {"exact_runtime_identity", "mapped_by_explicit_branch"}
        ),
        "missing_event_date_records": missing_event_dates,
        "missing_market_record_trade_dates": missing_market_dates,
        "market_records_unverified_date_basis": unverified_market_date_basis_records,
        "market_records_outside_trading_window": out_of_window_market_dates,
        "scheme_mismatches": scheme_mismatches,
    }
    diagnostics = list(selection_warnings or [])
    if kph_incomplete_pagination_snapshots:
        diagnostics.append(
            f"{kph_incomplete_pagination_snapshots} 份 KPH 快照因缺少 pagination.complete=true，"
            "已从字段覆盖和有效来源日统计中排除"
        )
    if unverified_market_date_basis_records:
        diagnostics.append(
            f"{unverified_market_date_basis_records} 条 SZ ETF 记录有可解析日期值，但缺少已验证的数据日期依据"
        )
    diagnostics.extend(
        f"{reason}: runtime={alias} path={path} examples={len(examples)}"
        for (reason, alias, path), examples in sorted(path_diagnostics.items())
    )
    return {
        "schema_version": 1,
        "summary": summary,
        "fields": field_rows,
        "diagnostics": diagnostics[:200],
    }


def _write_coverage(path: str, payload: dict[str, Any]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=os.path.dirname(path),
            prefix="field_coverage_",
            suffix=".tmp",
            delete=False,
        ) as stream:
            temp_path = stream.name
            json.dump(payload, stream, ensure_ascii=False, indent=1)
            stream.write("\n")
        os.replace(temp_path, path)
        temp_path = None
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


def refresh_daily_coverage(
    out_dir: str,
    snapshot_meta: dict[str, Any],
    *,
    data_dir: str = DEFAULT_DATA_DIR,
) -> dict[str, Any]:
    """Recompute the seven-session coverage index from existing local snapshots."""
    report_day = cdates.parse_date(snapshot_meta.get("data_date"))
    if report_day is None:
        return {"status": "missing_data_date", "message": "meta.data_date is absent or invalid"}

    folders, discovery_warnings = cdates.discover_capture_folders(data_dir)
    folder_window = cdates.select_folder_window(
        folders,
        TRADING_WINDOW_DAYS,
        report_day,
        False,
        excluded_trading_dates=getattr(collide, "EXCLUDE_DIRS", set()),
    )
    snapshots, snapshot_warnings = cdates.select_snapshots(
        folder_window.folders,
        allowed_trading_folders=folder_window.market_folders,
        allowed_event_folders=folder_window.event_folders,
        allowed_event_window=(folder_window.event_start, folder_window.event_end),
    )
    trading_window_dates = []
    for day_text in folder_window.trading_dates:
        day = cdates.parse_date(day_text)
        if day is None:
            raise ValueError(f"invalid trading-window date from collision_dates: {day_text!r}")
        trading_window_dates.append(day)
    registry = fra.load_registry()
    lineage = sla.load_source_lineage(registry=registry)
    timestamp_witness_index = TP.build_runtime_timestamp_witness_index(
        TP.load_policy(), registry, lineage
    )
    coverage = build_field_coverage(
        snapshots,
        registry,
        lineage,
        report_day,
        trading_window_dates=trading_window_dates,
        event_start=folder_window.event_start,
        event_end=folder_window.event_end,
        timestamp_witness_index=timestamp_witness_index,
        input_fingerprint=coverage_input_fingerprint(data_dir),
        selection_warnings=[
            *discovery_warnings,
            *folder_window.warnings,
            *snapshot_warnings,
        ],
    )
    capture_name = os.path.basename(os.path.normpath(out_dir))
    safe_capture_date = re.sub(r"[^0-9]", "", capture_name)
    if not re.fullmatch(r"\d{8}", safe_capture_date):
        safe_capture_date = report_day.strftime("%Y%m%d")
    os.makedirs(LOCAL_STATE_DIR, exist_ok=True)
    output_path = os.path.join(LOCAL_STATE_DIR, f"coverage_{safe_capture_date}.json")
    _write_coverage(output_path, coverage)
    return {
        **coverage["summary"],
        "file": os.path.relpath(output_path, REPO_ROOT).replace(os.sep, "/"),
    }


if __name__ == "__main__":
    raise SystemExit(
        "Run via capture_field_probe.py; this module intentionally has no network CLI."
    )
