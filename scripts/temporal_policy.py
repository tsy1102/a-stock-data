"""Per-source field volatility and date-evidence policy for collision analysis.

Semantic stability and source-date assurance are independent. A stable field may
support a semantic same-provider route match without proving which date its value is
valid for; volatile or unclassified fields need an explicit source/effective date
before their samples can contribute to L1 evidence.
"""

from __future__ import annotations

import csv
import json
import math
import re
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from functools import lru_cache
from pathlib import Path
from typing import Any, cast

from scripts import field_registry_api as FRA
from scripts import source_lineage_api as SLA
from scripts.evidence_hash import text_file_sha256_candidates

POLICY_PATH = (
    Path(__file__).resolve().parents[1] / "docs" / "field_verification" / "temporal_policy.json"
)
TEMPORAL_CLASSES = {
    "intraday_sensitive",
    "daily_market",
    "periodic_or_event",
    "slow_changing",
    "static_reference",
    "unclassified",
}
STABLE_SEMANTIC_CLASSES = {"slow_changing", "static_reference"}
SOURCE_CONFIRMED_DATE_ORIGINS = {
    "source_as_of",
    "record.event_date",
    "record.trade_date",
    "record.timestamp",
    "response.trade_date",
    # KPH get_zttt rows lack trade_date; the date is derived from the
    # empirically verified Unix-second limit_time field (adjudication 20261119).
    "record.limit_time_unix_seconds",
}
SAME_PROVIDER_ROUTE_INFERRED_DATE_ORIGIN = "same_provider_route_value_witness"
SAME_SOURCE_INFERRED_DATE_ORIGIN = "same_source_row_date_witness"
BATCH_VALUE_INFERRED_DATE_ORIGIN = "audited_batch_value_date_witness"
PERIODIC_EFFECTIVE_DATE_ORIGINS = {
    "record.effective_date",
    "record.report_period",
    "record.event_date",
}


class TemporalPolicyError(ValueError):
    """Raised when a temporal policy cannot be tied to exact registry identities."""


def load_policy(path: str | Path = POLICY_PATH) -> dict[str, Any]:
    """Read and validate the sidecar policy's basic shape."""
    try:
        policy = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise TemporalPolicyError(f"读取时效策略失败: {exc}") from exc
    if not isinstance(policy, dict) or policy.get("schema_version") != 1:
        raise TemporalPolicyError("时效策略 schema_version 必须为 1")
    entries = policy.get("entries")
    if not isinstance(entries, list):
        raise TemporalPolicyError("时效策略 entries 必须为列表")
    seen: set[tuple[str, str]] = set()
    for entry in entries:
        if not isinstance(entry, dict):
            raise TemporalPolicyError("时效策略 entries 只能包含对象")
        source, code = entry.get("source"), entry.get("code")
        temporal_class, reason = entry.get("class"), entry.get("reason")
        if (
            not isinstance(source, str)
            or not source.strip()
            or not isinstance(code, str)
            or not code.strip()
            or not isinstance(reason, str)
            or not reason.strip()
        ):
            raise TemporalPolicyError("每条时效策略必须有 source、完整 code 和 reason")
        if temporal_class not in TEMPORAL_CLASSES - {"unclassified"}:
            raise TemporalPolicyError(f"不支持的时效分类: {temporal_class!r}")
        identity = (source, code)
        if identity in seen:
            raise TemporalPolicyError(f"时效策略身份重复: {source}::{code}")
        seen.add(identity)
    witnesses = policy.get("row_timestamp_witnesses", [])
    if not isinstance(witnesses, list):
        raise TemporalPolicyError("row_timestamp_witnesses 必须为列表")
    witness_seen: set[tuple[str, str]] = set()
    for witness in witnesses:
        if not isinstance(witness, dict):
            raise TemporalPolicyError("row_timestamp_witnesses 只能包含对象")
        source, code = witness.get("source"), witness.get("code")
        reason = witness.get("reason")
        if (
            not isinstance(source, str)
            or not source.strip()
            or not isinstance(code, str)
            or not code.strip()
            or not isinstance(reason, str)
            or not reason.strip()
        ):
            raise TemporalPolicyError("每条行时间戳见证必须有 source、完整 code 和 reason")
        if witness.get("timestamp_format") != "unix_seconds":
            raise TemporalPolicyError("当前只支持 Unix 秒行时间戳见证")
        unit = witness.get("unit")
        meaning_contains = witness.get("meaning_contains")
        date_only_evidence = witness.get("date_only_evidence")
        if not isinstance(unit, str) or not unit.strip():
            raise TemporalPolicyError("行时间戳见证必须有 unit")
        if date_only_evidence is None:
            if not isinstance(meaning_contains, str) or not meaning_contains.strip():
                raise TemporalPolicyError("语义已验证的行时间戳见证必须有 meaning_contains")
        else:
            if meaning_contains is not None:
                raise TemporalPolicyError("date_only_evidence 不得声明字段业务释义")
            if witness.get("registry_status") != "unverified":
                raise TemporalPolicyError("date_only_evidence 必须明确绑定 unverified 注册状态")
            if not isinstance(date_only_evidence, dict) or set(date_only_evidence) != {
                "basis",
                "evidence_file",
                "evidence_sha256",
                "sample_count",
                "matched_count",
                "distinct_data_dates",
            }:
                raise TemporalPolicyError("date_only_evidence 结构无效")
            if date_only_evidence.get("basis") != "source_internal_row_date_alignment":
                raise TemporalPolicyError("date_only_evidence basis 无效")
            evidence_file = date_only_evidence.get("evidence_file")
            evidence_sha256 = date_only_evidence.get("evidence_sha256")
            if (
                not isinstance(evidence_file, str)
                or not evidence_file.strip()
                or Path(evidence_file).is_absolute()
                or ".." in Path(evidence_file).parts
                or not isinstance(evidence_sha256, str)
                or not re.fullmatch(r"[0-9a-f]{64}", evidence_sha256)
            ):
                raise TemporalPolicyError("date_only_evidence 文件路径或 SHA-256 无效")
            for count_key in ("sample_count", "matched_count", "distinct_data_dates"):
                count = date_only_evidence.get(count_key)
                if isinstance(count, bool) or not isinstance(count, int) or count <= 0:
                    raise TemporalPolicyError(f"date_only_evidence {count_key} 必须是正整数")
            if date_only_evidence["matched_count"] != date_only_evidence["sample_count"]:
                raise TemporalPolicyError("date_only_evidence 必须覆盖全部审计样本")
        date_origin = witness.get("date_origin", "record.timestamp")
        if date_origin not in {"record.timestamp", "record.event_date"}:
            raise TemporalPolicyError(
                "行时间戳见证 date_origin 只允许 record.timestamp 或 record.event_date"
            )
        if date_only_evidence is not None and date_origin != "record.timestamp":
            raise TemporalPolicyError("date_only_evidence 只能授予 record.timestamp 日期")
        identity = (source, code)
        if identity in witness_seen:
            raise TemporalPolicyError(f"行时间戳见证身份重复: {source}::{code}")
        witness_seen.add(identity)
    date_witnesses = policy.get("row_date_witnesses", [])
    if not isinstance(date_witnesses, list):
        raise TemporalPolicyError("row_date_witnesses 必须为列表")
    date_witness_seen: set[tuple[str, str]] = set()
    for witness in date_witnesses:
        if not isinstance(witness, dict):
            raise TemporalPolicyError("row_date_witnesses 只能包含对象")
        source, code = witness.get("source"), witness.get("code")
        reason = witness.get("reason")
        if (
            not isinstance(source, str)
            or not source.strip()
            or not isinstance(code, str)
            or not code.strip()
            or not isinstance(reason, str)
            or not reason.strip()
        ):
            raise TemporalPolicyError("每条行日期见证必须有 source、完整 code 和 reason")
        if witness.get("date_format") != "YYYYMMDD":
            raise TemporalPolicyError("当前只支持 YYYYMMDD 行日期见证")
        unit = witness.get("unit")
        meaning_contains = witness.get("meaning_contains")
        if not isinstance(unit, str) or not unit.strip():
            raise TemporalPolicyError("行日期见证必须有 unit")
        if not isinstance(meaning_contains, str) or not meaning_contains.strip():
            raise TemporalPolicyError("行日期见证必须有 meaning_contains")
        identity = (source, code)
        if identity in date_witness_seen:
            raise TemporalPolicyError(f"行日期见证身份重复: {source}::{code}")
        date_witness_seen.add(identity)
    batch_witnesses = policy.get("audited_batch_value_witnesses", [])
    if not isinstance(batch_witnesses, list):
        raise TemporalPolicyError("audited_batch_value_witnesses 必须为列表")
    batch_witness_sources: set[str] = set()
    required_batch_witness_keys = {
        "batch_kind",
        "source",
        "runtime_source",
        "target_date_anchor_code",
        "eligible_subpaths",
        "witness_source",
        "witness_runtime_source",
        "witness_code",
        "witness_date_code",
        "evidence_file",
        "evidence_sha256",
        "min_batch_records",
        "target_raw_path_key",
        "target_raw_sha256_key",
        "witness_raw_path_key",
        "witness_raw_sha256_key",
        "meta_sha256_key",
        "exact_column",
        "date_column",
        "unique_column",
        "candidate_dates_column",
        "reason",
    }
    for witness in batch_witnesses:
        if not isinstance(witness, dict):
            raise TemporalPolicyError("audited_batch_value_witnesses 只能包含对象")
        missing = required_batch_witness_keys - set(witness)
        if missing:
            raise TemporalPolicyError(f"批次值日期见证缺少字段: {', '.join(sorted(missing))}")
        string_keys = required_batch_witness_keys - {"eligible_subpaths", "min_batch_records"}
        if any(
            not isinstance(witness.get(key), str) or not witness[key].strip() for key in string_keys
        ):
            raise TemporalPolicyError("批次值日期见证文本配置必须为非空字符串")
        if witness["batch_kind"] not in {"fuyao_final", "tdx_quote_snapshot"}:
            raise TemporalPolicyError(f"不支持的批次值日期见证类型: {witness['batch_kind']}")
        runtime_path = witness.get("target_anchor_runtime_path")
        if runtime_path is not None and (
            not isinstance(runtime_path, str) or not runtime_path.strip()
        ):
            raise TemporalPolicyError("批次值日期见证 target_anchor_runtime_path 必须为非空字符串")
        if not re.fullmatch(r"[0-9a-f]{64}", witness["evidence_sha256"]):
            raise TemporalPolicyError("批次值日期见证必须有小写 SHA-256")
        if (
            isinstance(witness["min_batch_records"], bool)
            or not isinstance(witness["min_batch_records"], int)
            or witness["min_batch_records"] <= 0
        ):
            raise TemporalPolicyError("批次值日期见证 min_batch_records 必须为正整数")
        eligible_subpaths = witness["eligible_subpaths"]
        if (
            not isinstance(eligible_subpaths, list)
            or not eligible_subpaths
            or any(not isinstance(item, str) or not item.strip() for item in eligible_subpaths)
            or len(set(eligible_subpaths)) != len(eligible_subpaths)
        ):
            raise TemporalPolicyError("批次值日期见证 eligible_subpaths 必须是非空唯一列表")
        runtime_source = witness["runtime_source"]
        if runtime_source in batch_witness_sources:
            raise TemporalPolicyError(f"运行时来源批次日期见证重复: {runtime_source}")
        batch_witness_sources.add(runtime_source)
    value_witnesses = policy.get("same_provider_route_value_witnesses", [])
    if not isinstance(value_witnesses, list):
        raise TemporalPolicyError("same_provider_route_value_witnesses 必须为列表")
    value_witness_seen: set[tuple[str, str]] = set()
    required_value_witness_keys = {
        "source",
        "code",
        "runtime_paths",
        "witness_source",
        "witness_code",
        "witness_runtime_path",
        "evidence_file",
        "evidence_sha256",
        "reason",
        "thresholds",
    }
    required_thresholds = {
        "min_distinct_days",
        "min_pairs",
        "min_nonzero_pairs",
        "min_daily_pairs",
        "min_daily_nonzero_pairs",
        "min_unique_nonzero_values",
        "min_exact_ratio",
        "min_nonzero_exact_ratio",
        "min_daily_exact_ratio",
        "min_daily_nonzero_exact_ratio",
    }
    for witness in value_witnesses:
        if not isinstance(witness, dict):
            raise TemporalPolicyError("same_provider_route_value_witnesses 只能包含对象")
        missing = required_value_witness_keys - set(witness)
        if missing:
            raise TemporalPolicyError(f"同提供方路线日期见证缺少字段: {', '.join(sorted(missing))}")
        source, code = witness.get("source"), witness.get("code")
        witness_source, witness_code = (
            witness.get("witness_source"),
            witness.get("witness_code"),
        )
        if not all(
            isinstance(value, str) and value.strip()
            for value in (source, code, witness_source, witness_code)
        ):
            raise TemporalPolicyError("同提供方路线日期见证必须有完整 source/code 身份")
        identity = (cast(str, source), cast(str, code))
        if identity in value_witness_seen:
            raise TemporalPolicyError(f"同提供方路线日期见证目标重复: {source}::{code}")
        value_witness_seen.add(identity)
        runtime_paths = witness.get("runtime_paths")
        if (
            not isinstance(runtime_paths, list)
            or not runtime_paths
            or any(not isinstance(path, str) or not path.strip() for path in runtime_paths)
            or len(set(runtime_paths)) != len(runtime_paths)
        ):
            raise TemporalPolicyError(
                "同提供方路线日期见证 runtime_paths 必须是非空且唯一的路径列表"
            )
        if (
            not isinstance(witness.get("witness_runtime_path"), str)
            or not witness["witness_runtime_path"].strip()
        ):
            raise TemporalPolicyError("同提供方路线日期见证必须有 witness_runtime_path")
        evidence_file, evidence_sha256 = (
            witness.get("evidence_file"),
            witness.get("evidence_sha256"),
        )
        if not isinstance(evidence_file, str) or not evidence_file.strip():
            raise TemporalPolicyError("同提供方路线日期见证必须引用证据文件")
        if not isinstance(evidence_sha256, str) or not re.fullmatch(
            r"[0-9a-f]{64}", evidence_sha256
        ):
            raise TemporalPolicyError("同提供方路线日期见证必须有小写 SHA-256")
        reason = witness.get("reason")
        if not isinstance(reason, str) or not reason.strip():
            raise TemporalPolicyError("同提供方路线日期见证必须说明依据和范围")
        thresholds = witness.get("thresholds")
        if not isinstance(thresholds, dict) or set(thresholds) != required_thresholds:
            raise TemporalPolicyError("同提供方路线日期见证 thresholds 缺失或包含未知项")
        for key in required_thresholds - {
            "min_exact_ratio",
            "min_nonzero_exact_ratio",
            "min_daily_exact_ratio",
            "min_daily_nonzero_exact_ratio",
        }:
            value = thresholds.get(key)
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise TemporalPolicyError(f"同提供方路线日期见证阈值 {key} 必须为正整数")
        for key in required_thresholds & {
            "min_exact_ratio",
            "min_nonzero_exact_ratio",
            "min_daily_exact_ratio",
            "min_daily_nonzero_exact_ratio",
        }:
            value = thresholds.get(key)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 < value <= 1:
                raise TemporalPolicyError(f"同提供方路线日期见证阈值 {key} 必须位于 (0, 1]")
    return policy


def _registry_identity_index(
    registry: dict[str, Any],
) -> dict[tuple[str, str], dict[str, Any]]:
    records = FRA.source_field_records(registry)
    return {(record["source"], record["code"]): record for record in records}


@lru_cache(maxsize=8)
def _load_audited_batch_date_evidence(
    evidence_path: str, expected_sha256: str
) -> tuple[dict[str, Any], tuple[dict[str, str], ...]]:
    """Load a pinned batch audit and its pinned row-level evidence once per run."""
    path = Path(evidence_path)
    if expected_sha256 not in text_file_sha256_candidates(path):
        raise TemporalPolicyError(f"批次日期见证证据哈希变化: {path}")
    try:
        evidence = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise TemporalPolicyError(f"读取批次日期见证证据失败: {path}: {exc}") from exc
    if not isinstance(evidence, dict) or evidence.get("schema_version") != 1:
        raise TemporalPolicyError(f"批次日期见证证据 schema 无效: {path}")
    csv_name, csv_hash = evidence.get("csv_path"), evidence.get("csv_sha256_lf")
    if not isinstance(csv_name, str) or not isinstance(csv_hash, str):
        raise TemporalPolicyError(f"批次日期见证证据缺少 CSV 摘要: {path}")
    project_root = Path(__file__).resolve().parents[1]
    csv_path = (project_root / csv_name).resolve()
    if project_root.resolve() not in csv_path.parents:
        raise TemporalPolicyError("批次日期见证 CSV 路径越出项目目录")
    if csv_hash not in text_file_sha256_candidates(csv_path):
        raise TemporalPolicyError(f"批次日期见证 CSV 哈希变化: {csv_path}")
    try:
        with csv_path.open(encoding="utf-8-sig", newline="") as stream:
            rows = tuple(dict(row) for row in csv.DictReader(stream))
    except (OSError, UnicodeError, csv.Error) as exc:
        raise TemporalPolicyError(f"读取批次日期见证 CSV 失败: {csv_path}: {exc}") from exc
    batches = evidence.get("batch_metadata")
    if not isinstance(batches, list):
        raise TemporalPolicyError(f"批次日期见证证据缺少 batch_metadata: {path}")
    return evidence, rows


def resolve_audited_batch_value_date_witness(
    runtime_source: str,
    capture_folder: str,
    raw_path: str | Path,
    folder_meta: dict[str, Any],
    folder_market_date: date | None,
    document: dict[str, Any],
    *,
    policy_path: str | Path = POLICY_PATH,
) -> dict[str, Any] | None:
    """Resolve a date only for an exact capture batch pinned by complete audit evidence."""
    policy = load_policy(policy_path)
    witnesses = [
        item
        for item in policy.get("audited_batch_value_witnesses", [])
        if item["runtime_source"] == runtime_source
    ]
    if not witnesses:
        return None
    if len(witnesses) != 1:
        raise TemporalPolicyError(f"运行时来源存在多个批次日期见证: {runtime_source}")
    witness = witnesses[0]
    registry = FRA.load_registry()
    lineage = SLA.load_source_lineage(registry=registry)
    records = _registry_identity_index(registry)
    target_identity = (witness["source"], witness["target_date_anchor_code"])
    value_identity = (witness["witness_source"], witness["witness_code"])
    date_identity = (witness["witness_source"], witness["witness_date_code"])
    for identity in (target_identity, value_identity, date_identity):
        record = records.get(identity)
        if record is None or record.get("status") != "verified":
            raise TemporalPolicyError(
                f"批次日期见证锚未按精确路径验证: {identity[0]}::{identity[1]}"
            )
    target_aliases = SLA.runtime_aliases_for_source(witness["source"], lineage)
    value_aliases = SLA.runtime_aliases_for_source(witness["witness_source"], lineage)
    target_family = SLA.runtime_family(runtime_source, lineage)
    value_family = SLA.runtime_family(witness["witness_runtime_source"], lineage)
    if (
        runtime_source not in target_aliases
        or witness["witness_runtime_source"] not in value_aliases
        or not target_family
        or not value_family
        or target_family != value_family
    ):
        raise TemporalPolicyError("批次日期见证必须属于同一已确认提供方族")

    policy_dir = Path(policy_path).resolve().parent
    evidence_path = (policy_dir / witness["evidence_file"]).resolve()
    project_root = Path(__file__).resolve().parents[1]
    if project_root.resolve() not in evidence_path.parents:
        raise TemporalPolicyError("批次日期见证 evidence_file 路径越出项目目录")
    evidence, csv_rows = _load_audited_batch_date_evidence(
        str(evidence_path), witness["evidence_sha256"]
    )
    batch_records = [
        item
        for item in evidence["batch_metadata"]
        if isinstance(item, dict) and item.get("capture_folder") == capture_folder
    ]
    if len(batch_records) != 1:
        return None
    batch = batch_records[0]
    batch_kind = witness["batch_kind"]
    if batch.get("date_context_valid") is not True:
        return None
    if batch_kind == "fuyao_final":
        if (
            batch.get("eligible_complete_final_batch") is not True
            or batch.get("source_data_date") is not None
            or batch.get("data_date") != capture_folder
            or _compact_day(batch.get("latest_completed_session")) != capture_folder
            or batch.get("item_count") != witness["min_batch_records"]
            or batch.get("actual_item_count") != witness["min_batch_records"]
        ):
            return None
    else:
        if (
            batch.get("eligible_complete_quote_batch") is not True
            or batch.get("source_data_date") is not None
            or batch.get("data_date") != capture_folder
            or _compact_day(batch.get("source_date")) != capture_folder
            or _compact_day(batch.get("latest_completed_session")) != capture_folder
            or batch.get("item_count") != witness["min_batch_records"]
            or batch.get("actual_item_count") != witness["min_batch_records"]
            or batch.get("batch_exact_count") != witness["min_batch_records"]
            or batch.get("batch_record_count") != witness["min_batch_records"]
            or batch.get("row_timestamps_all_match_source_date") is not True
            or batch.get("unique_candidate_dates") != [capture_folder]
        ):
            return None
    if folder_market_date is None or folder_market_date.strftime("%Y%m%d") != capture_folder:
        return None
    if folder_meta.get("data_date") != capture_folder:
        return None
    if batch.get("run_datetime") != folder_meta.get("run_datetime"):
        return None
    source_map = folder_meta.get("sources")
    source_entry = source_map.get(runtime_source) if isinstance(source_map, dict) else None
    if not isinstance(source_entry, dict):
        return None
    if batch_kind == "fuyao_final":
        if _compact_day(source_entry.get("as_of_date")) != capture_folder:
            return None
    elif (
        source_entry.get("status") != "ok"
        or source_entry.get("data_market_phase") != "closed"
        or source_entry.get("n_received") != witness["min_batch_records"]
        or _compact_day(source_entry.get("source_capture_date"))
        != _compact_day(batch.get("source_capture_date"))
        or source_entry.get("source_capture_started_at") != batch.get("source_capture_started_at")
        or (
            source_entry.get("as_of_date") is not None
            and _compact_day(source_entry.get("as_of_date")) != capture_folder
        )
    ):
        return None

    target_file = Path(raw_path).resolve()
    target_path_key = witness["target_raw_path_key"]
    target_hash_key = witness["target_raw_sha256_key"]
    value_path_key = witness["witness_raw_path_key"]
    value_hash_key = witness["witness_raw_sha256_key"]
    meta_path = (Path(target_file.parent) / "meta.json").resolve()
    value_path = (
        Path(target_file.parent) / f"raw_{witness['witness_runtime_source']}.json"
    ).resolve()
    expected_paths = {
        target_path_key: target_file,
        value_path_key: value_path,
        "meta_path": meta_path,
    }
    expected_hashes = {
        target_hash_key: batch.get(target_hash_key),
        value_hash_key: batch.get(value_hash_key),
        witness["meta_sha256_key"]: batch.get(witness["meta_sha256_key"]),
    }
    for key, expected_path in expected_paths.items():
        stored = batch.get(key)
        if not isinstance(stored, str) or (project_root / stored).resolve() != expected_path:
            return None
    for key, path in (
        (target_hash_key, target_file),
        (value_hash_key, value_path),
        (witness["meta_sha256_key"], meta_path),
    ):
        expected_hash = expected_hashes.get(key)
        if not isinstance(expected_hash, str) or expected_hash not in text_file_sha256_candidates(
            path
        ):
            return None

    stocks = document.get("stocks")
    if not isinstance(stocks, dict):
        return None
    if batch_kind == "fuyao_final":
        auction_meta = document.get("auction_snapshot_meta")
        if (
            not isinstance(auction_meta, dict)
            or auction_meta.get("requested_stage") != "final"
            or auction_meta.get("data_status") != "final"
            or auction_meta.get("auction_phase") != "closed"
            or auction_meta.get("collision_eligible") is not False
            or auction_meta.get("source_data_date") is not None
            or auction_meta.get("item_count") != witness["min_batch_records"]
        ):
            return None
        target_codes = {
            str(code)
            for code, stock in stocks.items()
            if isinstance(stock, dict)
            and isinstance(stock.get("auction_final"), dict)
            and "__error__" not in stock["auction_final"]
        }
    else:
        target_codes = {
            str(code)
            for code, stock in stocks.items()
            if isinstance(stock, dict)
            and isinstance(stock.get("quote_raw"), dict)
            and "__error__" not in stock["quote_raw"]
        }
    rows = [row for row in csv_rows if row.get("capture_folder") == capture_folder]
    if len(rows) != witness["min_batch_records"]:
        return None
    row_codes = {row.get("stock_code") for row in rows}
    if len(row_codes) != witness["min_batch_records"] or row_codes != target_codes:
        return None
    data_date = (
        _compact_day(batch.get("source_date"))
        if batch_kind == "tdx_quote_snapshot"
        else batch["data_date"]
    )
    if not all(
        row.get(witness["exact_column"]) == "true"
        and row.get(witness["date_column"]) == data_date
        and row.get(witness["unique_column"]) == "true"
        and row.get(witness["candidate_dates_column"]) == data_date
        for row in rows
    ):
        return None

    return {
        "validated": True,
        "date": data_date,
        "capture_folder": capture_folder,
        "item_count": witness["min_batch_records"],
        "eligible_subpaths": list(witness["eligible_subpaths"]),
        "target_anchor_field_id": (
            f"{runtime_source}."
            f"{witness.get('target_anchor_runtime_path', witness['target_date_anchor_code'])}"
        ),
        "witness_field_id": _runtime_field_id(
            witness["witness_runtime_source"], witness["witness_code"]
        ),
        "witness_date_field_id": _runtime_field_id(
            witness["witness_runtime_source"], witness["witness_date_code"]
        ),
        "evidence_file": witness["evidence_file"],
        "evidence_sha256": witness["evidence_sha256"],
        "raw_target_sha256": batch[target_hash_key],
        "raw_witness_sha256": batch[value_hash_key],
        "reason": witness["reason"],
    }


def build_runtime_policy_index(
    policy: dict[str, Any],
    registry: dict[str, Any],
    lineage: dict[str, Any],
) -> dict[tuple[str, str], dict[str, Any]]:
    """Map exact registry identities to runtime (source alias, full path) keys."""
    records = _registry_identity_index(registry)
    runtime_index: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for entry in policy["entries"]:
        identity = (entry["source"], entry["code"])
        record = records.get(identity)
        if record is None:
            raise TemporalPolicyError(
                f"策略字段不在逐源注册表中: {entry['source']}::{entry['code']}"
            )
        expected_status = entry.get("registry_status")
        if expected_status and record.get("status") != expected_status:
            raise TemporalPolicyError(
                f"策略字段注册表状态变化: {entry['source']}::{entry['code']} "
                f"期望 {expected_status}，当前 {record.get('status')}"
            )
        aliases = SLA.runtime_aliases_for_source(entry["source"], lineage)
        if not aliases:
            raise TemporalPolicyError(f"策略来源没有运行时别名: {entry['source']}")
        resolved = dict(entry)
        resolved["registry_status"] = record.get("status")
        for alias in aliases:
            runtime_code = SLA.normalize_runtime_field_code(alias, entry["code"])
            runtime_index[(alias, runtime_code)].append(resolved)
    ambiguous = [key for key, values in runtime_index.items() if len(values) != 1]
    if ambiguous:
        alias, code = ambiguous[0]
        raise TemporalPolicyError(f"时效策略映射到多个逐源身份: {alias}::{code}")
    return {key: values[0] for key, values in runtime_index.items()}


def _runtime_code(fid: str, source: str) -> str | None:
    if fid.startswith(f"{source}."):
        return fid[len(source) + 1 :]
    if fid.startswith(f"{source}["):
        return fid[len(source) :]
    return None


def _policy_failure_summary(store: dict[str, dict[str, Any]], exc: Exception) -> dict[str, Any]:
    count = len(store)
    return {
        "status": "invalid",
        "policy_version": None,
        "classified_fields": 0,
        "unclassified_fields": count,
        "class_counts": {"unclassified": count},
        "diagnostics": [f"时效策略未生效，全部字段按 unclassified 处理: {exc}"],
    }


def _classify_runtime_field(
    fid: str, info: dict[str, Any], runtime_index: dict[tuple[str, str], dict[str, Any]]
) -> str:
    source = info.get("src")
    code = _runtime_code(fid, str(source or "")) if source else None
    if code is None:
        return "unclassified"
    alias = str(source)
    normalized = SLA.normalize_runtime_field_code(alias, code)
    entry = runtime_index.get((alias, normalized))
    if entry:
        info["temporal_policy_identity"] = {
            "source": entry["source"],
            "code": entry["code"],
        }
        return cast(str, entry["class"])
    return "unclassified"


def build_runtime_timestamp_witness_index(
    policy: dict[str, Any],
    registry: dict[str, Any],
    lineage: dict[str, Any],
) -> dict[str, dict[str, Any]]:
    """Resolve trusted row timestamps to exact runtime source aliases."""
    records = _registry_identity_index(registry)
    runtime_index: dict[str, dict[str, Any]] = {}
    for witness in policy.get("row_timestamp_witnesses", []):
        source, code = witness["source"], witness["code"]
        record = records.get((source, code))
        if record is None:
            raise TemporalPolicyError(f"行时间戳见证不在逐源注册表中: {source}::{code}")
        date_only_evidence = witness.get("date_only_evidence")
        if record.get("status") == "verified":
            if date_only_evidence is not None:
                raise TemporalPolicyError(f"date_only_evidence 注册状态已不匹配: {source}::{code}")
            if record.get("unit") != witness["unit"]:
                raise TemporalPolicyError(f"行时间戳见证单位变化: {source}::{code}")
            meaning = record.get("meaning")
            meaning_contains = witness.get("meaning_contains")
            if (
                not isinstance(meaning_contains, str)
                or not isinstance(meaning, str)
                or meaning_contains not in meaning
            ):
                raise TemporalPolicyError(f"行时间戳见证语义变化: {source}::{code}")
            evidence_scope = "verified_field_semantics"
        elif record.get("status") == "unverified":
            if witness.get("registry_status") != "unverified":
                raise TemporalPolicyError(f"行时间戳见证字段未验证: {source}::{code}")
            if record.get("status_resolution") != "historical_meaning_withdrawn_unresolved":
                raise TemporalPolicyError(
                    f"date_only_evidence 注册表状态处置变化: {source}::{code}"
                )
            date_only_evidence = _validated_date_only_timestamp_evidence(witness, source, code)
            evidence_scope = "date_only_evidence"
        else:
            raise TemporalPolicyError(f"行时间戳见证字段状态不允许: {source}::{code}")
        aliases = SLA.runtime_aliases_for_source(source, lineage)
        if not aliases:
            raise TemporalPolicyError(f"行时间戳见证来源没有运行时别名: {source}")
        for alias in aliases:
            if alias in runtime_index:
                raise TemporalPolicyError(f"运行时来源存在多个行时间戳见证: {alias}")
            runtime_code = SLA.normalize_runtime_field_code(alias, code)
            runtime_index[alias] = {
                "field_id": f"{alias}.{runtime_code}",
                "source": source,
                "code": code,
                "timestamp_format": witness["timestamp_format"],
                "date_origin": witness.get("date_origin", "record.timestamp"),
                "evidence_scope": evidence_scope,
                "date_only_evidence": date_only_evidence,
            }
    return runtime_index


def _validated_date_only_timestamp_evidence(
    witness: dict[str, Any], source: str, code: str
) -> dict[str, Any]:
    """Allow an unverified field to witness only its audited same-row date."""
    evidence = witness.get("date_only_evidence")
    if not isinstance(evidence, dict) or set(evidence) != {
        "basis",
        "evidence_file",
        "evidence_sha256",
        "sample_count",
        "matched_count",
        "distinct_data_dates",
    }:
        raise TemporalPolicyError(f"未验证行时间戳缺少 date_only_evidence: {source}::{code}")
    if evidence.get("basis") != "source_internal_row_date_alignment":
        raise TemporalPolicyError(f"date_only_evidence basis 无效: {source}::{code}")
    evidence_root = Path(__file__).resolve().parents[1] / "docs" / "field_verification"
    evidence_file = evidence.get("evidence_file")
    if not isinstance(evidence_file, str) or not evidence_file.strip():
        raise TemporalPolicyError(f"date_only_evidence 路径缺失: {source}::{code}")
    relative_path = Path(evidence_file)
    if relative_path.is_absolute() or ".." in relative_path.parts:
        raise TemporalPolicyError(f"date_only_evidence 路径无效: {source}::{code}")
    evidence_path = (evidence_root / relative_path).resolve()
    if evidence_root.resolve() not in evidence_path.parents:
        raise TemporalPolicyError("date_only_evidence 路径越出字段验证目录")
    expected_digest = evidence.get("evidence_sha256")
    if (
        not isinstance(expected_digest, str)
        or not re.fullmatch(r"[0-9a-f]{64}", expected_digest)
        or expected_digest not in text_file_sha256_candidates(evidence_path)
    ):
        raise TemporalPolicyError(f"date_only_evidence 哈希变化: {source}::{code}")
    try:
        evidence_text = evidence_path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise TemporalPolicyError(f"读取 date_only_evidence 失败: {evidence_path}: {exc}") from exc
    normalized_text = evidence_text.replace(",", "")
    sample_count = evidence.get("sample_count")
    matched_count = evidence.get("matched_count")
    distinct_data_dates = evidence.get("distinct_data_dates")
    if (
        any(
            isinstance(value, bool) or not isinstance(value, int) or value <= 0
            for value in (sample_count, matched_count, distinct_data_dates)
        )
        or matched_count != sample_count
    ):
        raise TemporalPolicyError(f"date_only_evidence 样本门槛无效: {source}::{code}")
    if (
        source not in evidence_text
        or code not in evidence_text
        or f"{matched_count}/{sample_count}" not in normalized_text
        or f"{distinct_data_dates} 个归档数据日" not in evidence_text
    ):
        raise TemporalPolicyError(f"date_only_evidence 范围或样本门槛不符: {source}::{code}")
    return evidence


def build_runtime_date_witness_index(
    policy: dict[str, Any],
    registry: dict[str, Any],
    lineage: dict[str, Any],
) -> dict[str, dict[str, Any]]:
    """Resolve verified date-valued row anchors to exact runtime source aliases."""
    records = _registry_identity_index(registry)
    runtime_index: dict[str, dict[str, Any]] = {}
    for witness in policy.get("row_date_witnesses", []):
        source, code = witness["source"], witness["code"]
        record = records.get((source, code))
        if record is None:
            raise TemporalPolicyError(f"行日期见证不在逐源注册表中: {source}::{code}")
        if record.get("status") != "verified":
            raise TemporalPolicyError(f"行日期见证字段未验证: {source}::{code}")
        if record.get("unit") != witness["unit"]:
            raise TemporalPolicyError(f"行日期见证字段单位变化: {source}::{code}")
        meaning = record.get("meaning")
        if not isinstance(meaning, str) or witness["meaning_contains"] not in meaning:
            raise TemporalPolicyError(f"行日期见证语义变化: {source}::{code}")
        aliases = SLA.runtime_aliases_for_source(source, lineage)
        if not aliases:
            raise TemporalPolicyError(f"行日期见证来源没有运行时别名: {source}")
        for alias in aliases:
            if alias in runtime_index:
                raise TemporalPolicyError(f"运行时来源存在多个行日期见证: {alias}")
            runtime_code = SLA.normalize_runtime_field_code(alias, code)
            runtime_index[alias] = {
                "field_id": f"{alias}.{runtime_code}",
                "source": source,
                "code": code,
                "date_format": witness["date_format"],
            }
    return runtime_index


def parse_timestamp_date(value: Any, timestamp_format: str) -> date | None:
    """Convert a validated Unix-seconds value to its China market date."""
    if timestamp_format != "unix_seconds" or isinstance(value, bool):
        return None
    if not isinstance(value, (str, int, float)):
        return None
    try:
        seconds = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    if not math.isfinite(seconds) or not 946684800 <= seconds < 4102444800:
        return None
    try:
        china_timezone = timezone(timedelta(hours=8))
        return datetime.fromtimestamp(seconds, tz=china_timezone).date()
    except (OverflowError, OSError, ValueError):
        return None


def parse_row_date(value: Any, date_format: str) -> date | None:
    """Parse a configured date field without coercing floats or malformed dates."""
    if date_format != "YYYYMMDD" or isinstance(value, bool):
        return None
    if not isinstance(value, (str, int)):
        return None
    text = str(value).strip()
    if not re.fullmatch(r"\d{8}", text):
        return None
    try:
        return datetime.strptime(text, "%Y%m%d").date()
    except ValueError:
        return None


def _compact_day(value: Any) -> str | None:
    if isinstance(value, date):
        return value.strftime("%Y%m%d")
    if not isinstance(value, str):
        return None
    compact = value.strip().replace("-", "")
    if len(compact) >= 8 and compact[:8].isdigit():
        return compact[:8]
    return None


def _runtime_field_id(alias: str, runtime_path: str) -> str:
    return f"{alias}{runtime_path}" if runtime_path.startswith("[") else f"{alias}.{runtime_path}"


def _same_provider_route_value_witness_index(
    policy: dict[str, Any],
    registry: dict[str, Any],
    lineage: dict[str, Any],
    policy_path: str | Path,
) -> list[dict[str, Any]]:
    """Resolve reviewed same-provider route date witnesses and fail closed on drift."""
    records = _registry_identity_index(registry)
    resolved: list[dict[str, Any]] = []
    policy_dir = Path(policy_path).resolve().parent
    for witness in policy.get("same_provider_route_value_witnesses", []):
        source, code = witness["source"], witness["code"]
        witness_source, witness_code = witness["witness_source"], witness["witness_code"]
        target_record = records.get((source, code))
        anchor_record = records.get((witness_source, witness_code))
        if target_record is None:
            raise TemporalPolicyError(f"同提供方路线日期见证目标不在逐源注册表中: {source}::{code}")
        if target_record.get("status") in {"conflict", "disproved"}:
            raise TemporalPolicyError(f"同提供方路线日期见证目标处于阻断状态: {source}::{code}")
        if anchor_record is None or anchor_record.get("status") != "verified":
            raise TemporalPolicyError(
                f"同提供方路线日期见证锚字段未验证: {witness_source}::{witness_code}"
            )
        target_aliases = SLA.runtime_aliases_for_source(source, lineage)
        anchor_aliases = SLA.runtime_aliases_for_source(witness_source, lineage)
        if not target_aliases or not anchor_aliases:
            raise TemporalPolicyError("同提供方路线日期见证来源缺少运行时别名")
        for target_alias in target_aliases:
            target_family = SLA.runtime_family(target_alias, lineage)
            for anchor_alias in anchor_aliases:
                anchor_family = SLA.runtime_family(anchor_alias, lineage)
                if not target_family or not anchor_family or target_family != anchor_family:
                    raise TemporalPolicyError(
                        f"同提供方路线日期见证来源族不一致或未确认: {target_alias} / {anchor_alias}"
                    )
        evidence_path = policy_dir / witness["evidence_file"]
        try:
            evidence_hash_candidates = text_file_sha256_candidates(evidence_path)
        except OSError as exc:
            raise TemporalPolicyError(
                f"同提供方路线日期见证证据文件无法读取: {evidence_path}: {exc}"
            ) from exc
        if witness["evidence_sha256"] not in evidence_hash_candidates:
            raise TemporalPolicyError(
                f"同提供方路线日期见证证据哈希变化: {witness['evidence_file']}"
            )
        for target_alias in target_aliases:
            expected_target_code = SLA.normalize_runtime_field_code(target_alias, code)
            for runtime_path in witness["runtime_paths"]:
                normalized_target_path = SLA.normalize_runtime_field_code(
                    target_alias, runtime_path
                )
                if normalized_target_path != expected_target_code:
                    raise TemporalPolicyError(
                        f"同提供方路线日期见证运行路径不对应注册身份: {source}::{runtime_path}"
                    )
                for anchor_alias in anchor_aliases:
                    expected_anchor_code = SLA.normalize_runtime_field_code(
                        anchor_alias, witness_code
                    )
                    normalized_anchor_path = SLA.normalize_runtime_field_code(
                        anchor_alias, witness["witness_runtime_path"]
                    )
                    if normalized_anchor_path != expected_anchor_code:
                        raise TemporalPolicyError(
                            "同提供方路线日期见证锚运行路径不对应注册身份: "
                            f"{witness_source}::{witness['witness_runtime_path']}"
                        )
                    resolved.append(
                        {
                            **witness,
                            "target_field_id": _runtime_field_id(target_alias, runtime_path),
                            "witness_field_id": _runtime_field_id(
                                anchor_alias, witness["witness_runtime_path"]
                            ),
                            "target_alias": target_alias,
                            "witness_alias": anchor_alias,
                        }
                    )
    return resolved


def _numeric_decimal(value: Any) -> Decimal | None:
    if isinstance(value, bool) or value is None:
        return None
    try:
        result = Decimal(str(value).strip())
    except (InvalidOperation, TypeError, ValueError):
        return None
    return result if result.is_finite() else None


def _apply_same_provider_route_value_witnesses(
    store: dict[str, dict[str, Any]],
    witnesses: list[dict[str, Any]],
) -> tuple[dict[str, Any], list[str]]:
    """Infer dates only for exact same-provider route rows after a strict multi-day audit."""
    summaries: dict[str, Any] = {}
    diagnostics: list[str] = []
    for witness in witnesses:
        target_id = witness["target_field_id"]
        anchor_id = witness["witness_field_id"]
        target_info = store.get(target_id)
        anchor_info = store.get(anchor_id)
        summary_key = f"{target_id} <- {anchor_id}"
        if target_info is None or anchor_info is None:
            summaries[summary_key] = {
                "status": "missing_runtime_field",
                "target_field_id": target_id,
                "witness_field_id": anchor_id,
                "evidence_file": witness["evidence_file"],
                "evidence_sha256": witness["evidence_sha256"],
            }
            diagnostics.append(f"同提供方路线日期见证缺少样本字段: {summary_key}")
            continue
        if (
            target_info.get("src") != witness["target_alias"]
            or anchor_info.get("src") != witness["witness_alias"]
        ):
            raise TemporalPolicyError(f"同提供方路线日期见证运行时来源不匹配: {summary_key}")

        target_values = target_info.get("vals", {})
        anchor_values = anchor_info.get("vals", {})
        target_metadata = target_info.get("sample_meta", {})
        anchor_metadata = anchor_info.get("sample_meta", {})
        common_keys = target_values.keys() & anchor_values.keys()
        per_day: dict[str, dict[str, Any]] = defaultdict(
            lambda: {"pairs": 0, "exact": 0, "nonzero_pairs": 0, "nonzero_exact": 0}
        )
        exact_keys: list[tuple[Any, Any]] = []
        nonzero_values: set[Decimal] = set()
        pairs = exact = nonzero_pairs = nonzero_exact = 0
        for key in common_keys:
            if (
                not isinstance(key, tuple)
                or len(key) != 2
                or not isinstance(key[1], str)
                or not key[1].startswith("T:")
            ):
                continue
            day = key[1][2:]
            target_meta = target_metadata.get(key)
            anchor_meta = anchor_metadata.get(key)
            if not isinstance(target_meta, dict) or not isinstance(anchor_meta, dict):
                continue
            if target_meta.get("phase") not in {"closed", "calendar"}:
                continue
            if anchor_meta.get("phase") not in {"closed", "calendar"}:
                continue
            if anchor_meta.get("as_of_date_origin") not in SOURCE_CONFIRMED_DATE_ORIGINS:
                continue
            if _compact_day(target_meta.get("as_of_date")) != day:
                continue
            if _compact_day(anchor_meta.get("as_of_date")) != day:
                continue
            left = _numeric_decimal(target_values[key])
            right = _numeric_decimal(anchor_values[key])
            if left is None or right is None:
                continue
            pairs += 1
            matched = left == right
            row = per_day[day]
            row["pairs"] += 1
            row["exact"] += int(matched)
            if left != 0 and right != 0:
                nonzero_pairs += 1
                nonzero_exact += int(matched)
                nonzero_values.add(left)
                row["nonzero_pairs"] += 1
                row["nonzero_exact"] += int(matched)
            if matched:
                exact += 1
                exact_keys.append((key, target_meta))

        thresholds = witness["thresholds"]
        daily_qualified = {
            day: row
            for day, row in per_day.items()
            if row["pairs"] >= thresholds["min_daily_pairs"]
            and row["nonzero_pairs"] >= thresholds["min_daily_nonzero_pairs"]
            and row["exact"] / row["pairs"] >= thresholds["min_daily_exact_ratio"]
            and row["nonzero_exact"] / row["nonzero_pairs"]
            >= thresholds["min_daily_nonzero_exact_ratio"]
        }
        exact_ratio = exact / pairs if pairs else 0.0
        nonzero_exact_ratio = nonzero_exact / nonzero_pairs if nonzero_pairs else 0.0
        thresholds_met = (
            len(daily_qualified) >= thresholds["min_distinct_days"]
            and pairs >= thresholds["min_pairs"]
            and nonzero_pairs >= thresholds["min_nonzero_pairs"]
            and len(nonzero_values) >= thresholds["min_unique_nonzero_values"]
            and exact_ratio >= thresholds["min_exact_ratio"]
            and nonzero_exact_ratio >= thresholds["min_nonzero_exact_ratio"]
        )
        if thresholds_met:
            for key, metadata in exact_keys:
                day = key[1][2:]
                if day not in daily_qualified:
                    continue
                metadata["as_of_date_origin"] = SAME_PROVIDER_ROUTE_INFERRED_DATE_ORIGIN
                metadata["same_provider_route_date_witness"] = {
                    "source": witness["witness_source"],
                    "code": witness["witness_code"],
                    "date": day,
                    "evidence_file": witness["evidence_file"],
                    "evidence_sha256": witness["evidence_sha256"],
                    "validated": True,
                }
        summaries[summary_key] = {
            "status": "thresholds_met" if thresholds_met else "thresholds_not_met",
            "target_field_id": target_id,
            "witness_field_id": anchor_id,
            "evidence_file": witness["evidence_file"],
            "evidence_sha256": witness["evidence_sha256"],
            "distinct_days": sorted(daily_qualified),
            "pairs": pairs,
            "exact": exact,
            "exact_ratio": round(exact_ratio, 6),
            "nonzero_pairs": nonzero_pairs,
            "nonzero_exact": nonzero_exact,
            "nonzero_exact_ratio": round(nonzero_exact_ratio, 6),
            "distinct_nonzero_values": len(nonzero_values),
            "promoted_samples": len(exact_keys) if thresholds_met else 0,
            "daily": {
                day: {
                    **row,
                    "exact_ratio": round(row["exact"] / row["pairs"], 6),
                    "nonzero_exact_ratio": (
                        round(row["nonzero_exact"] / row["nonzero_pairs"], 6)
                        if row["nonzero_pairs"]
                        else 0.0
                    ),
                    "qualified": day in daily_qualified,
                }
                for day, row in sorted(per_day.items())
            },
        }
        diagnostics.append(
            f"同提供方路线日期见证 {summary_key}: {exact}/{pairs} 精确，"
            f"{nonzero_exact}/{nonzero_pairs} 非零精确，"
            f"{len(daily_qualified)} 个交易日满足日阈值；"
            f"{'日期推断已启用' if thresholds_met else '未达到门槛'}"
        )
    return {"configured_witness_count": len(witnesses), "by_witness": summaries}, diagnostics


def _apply_row_timestamp_witnesses(
    store: dict[str, dict[str, Any]],
    policy: dict[str, Any],
    registry: dict[str, Any],
    lineage: dict[str, Any],
) -> tuple[dict[str, Any], list[str]]:
    """Confirm daily sample dates only when the same-row timestamp agrees."""
    witness_index = build_runtime_timestamp_witness_index(policy, registry, lineage)
    by_source: dict[str, dict[str, Any]] = {}
    diagnostics: list[str] = []
    for alias, witness in witness_index.items():
        witness_info = store.get(witness["field_id"])
        if witness_info is None:
            diagnostics.append(
                f"{alias}: 已配置行时间戳见证，但碰撞样本未包含 {witness['field_id']}"
            )
            by_source[witness["source"]] = {
                "evidence_scope": witness["evidence_scope"],
                "witness_rows": 0,
                "date_confirmed_rows": 0,
                "date_mismatch_rows": 0,
                "invalid_timestamp_rows": 0,
                "field_samples_updated": 0,
                "field_samples_skipped_other_capture_folder": 0,
            }
            continue

        witness_values = witness_info.get("vals", {})
        source_fields = [info for info in store.values() if info.get("src") == alias]
        counts = {
            "evidence_scope": witness["evidence_scope"],
            "witness_rows": 0,
            "date_confirmed_rows": 0,
            "date_mismatch_rows": 0,
            "invalid_timestamp_rows": 0,
            "field_samples_updated": 0,
            "field_samples_skipped_other_capture_folder": 0,
        }
        for key, raw_timestamp in witness_values.items():
            if (
                not isinstance(key, tuple)
                or len(key) != 2
                or not isinstance(key[1], str)
                or not key[1].startswith("T:")
            ):
                continue
            counts["witness_rows"] += 1
            timestamp_day = parse_timestamp_date(raw_timestamp, witness["timestamp_format"])
            if timestamp_day is None:
                counts["invalid_timestamp_rows"] += 1
                continue
            timestamp_text = timestamp_day.strftime("%Y%m%d")
            indexed_day = key[1][2:]
            row_matches = timestamp_text == indexed_day
            anchor_metadata = witness_info.get("sample_meta", {}).get(key)
            if not isinstance(anchor_metadata, dict):
                counts["invalid_timestamp_rows"] += 1
                continue
            anchor_folder = anchor_metadata.get("capture_folder")
            if not isinstance(anchor_folder, str) or not anchor_folder:
                counts["invalid_timestamp_rows"] += 1
                continue
            row_updates = 0
            for field_info in source_fields:
                values = field_info.get("vals", {})
                if key not in values:
                    continue
                metadata = field_info.get("sample_meta", {}).get(key)
                if not isinstance(metadata, dict):
                    continue
                if metadata.get("capture_folder") != anchor_folder:
                    counts["field_samples_skipped_other_capture_folder"] += 1
                    continue
                metadata_day = _compact_day(metadata.get("as_of_date"))
                if metadata_day is None:
                    metadata_day = indexed_day
                matches = row_matches and timestamp_text == metadata_day
                witness_metadata = {
                    "source": witness["source"],
                    "code": witness["code"],
                    "timestamp_date": timestamp_text,
                    "indexed_date": indexed_day,
                    "evidence_scope": witness["evidence_scope"],
                }
                date_only_evidence = witness.get("date_only_evidence")
                if isinstance(date_only_evidence, dict):
                    witness_metadata["evidence_file"] = date_only_evidence["evidence_file"]
                    witness_metadata["evidence_sha256"] = date_only_evidence["evidence_sha256"]
                metadata["row_timestamp_witness"] = witness_metadata
                if matches:
                    metadata["as_of_date_origin"] = witness.get("date_origin", "record.timestamp")
                    row_updates += 1
                else:
                    metadata["as_of_date_origin"] = "timestamp_mismatch"
                    metadata["row_timestamp_witness"]["metadata_date"] = metadata_day
                counts["field_samples_updated"] += 1
            if row_matches and row_updates:
                counts["date_confirmed_rows"] += 1
            else:
                counts["date_mismatch_rows"] += 1
        by_source[witness["source"]] = counts
        if counts["date_confirmed_rows"] or counts["date_mismatch_rows"]:
            diagnostics.append(
                f"{witness['source']} 行时间戳日期见证（{witness['evidence_scope']}）："
                f"确认 {counts['date_confirmed_rows']} 行，"
                f"日期冲突 {counts['date_mismatch_rows']} 行，"
                f"无效时间戳 {counts['invalid_timestamp_rows']} 行，"
                f"跨采集目录字段跳过 {counts['field_samples_skipped_other_capture_folder']} 条"
            )
    return {
        "configured_source_count": len(witness_index),
        "by_source": by_source,
    }, diagnostics


def _apply_row_date_witnesses(
    store: dict[str, dict[str, Any]],
    policy: dict[str, Any],
    registry: dict[str, Any],
    lineage: dict[str, Any],
) -> tuple[dict[str, Any], list[str]]:
    """Infer sibling-field dates from a verified date on the same source row."""
    witness_index = build_runtime_date_witness_index(policy, registry, lineage)
    by_source: dict[str, dict[str, int]] = {}
    diagnostics: list[str] = []
    for alias, witness in witness_index.items():
        witness_info = store.get(witness["field_id"])
        counts = {
            "witness_rows": 0,
            "date_confirmed_rows": 0,
            "date_mismatch_rows": 0,
            "invalid_date_rows": 0,
            "field_samples_updated": 0,
        }
        if witness_info is None:
            diagnostics.append(f"{alias}: 已配置行日期见证，但碰撞样本未包含 {witness['field_id']}")
            by_source[witness["source"]] = counts
            continue

        for key, raw_date in witness_info.get("vals", {}).items():
            if (
                not isinstance(key, tuple)
                or len(key) != 2
                or not isinstance(key[0], str)
                or not isinstance(key[1], str)
                or not key[1].startswith("T:")
            ):
                continue
            counts["witness_rows"] += 1
            row_date = parse_row_date(raw_date, witness["date_format"])
            if row_date is None:
                counts["invalid_date_rows"] += 1
                continue
            date_text = row_date.strftime("%Y%m%d")
            indexed_day = key[1][2:]
            row_matches = date_text == indexed_day
            anchor_metadata = witness_info.get("sample_meta", {}).get(key)
            if not isinstance(anchor_metadata, dict):
                counts["invalid_date_rows"] += 1
                continue
            anchor_folder = anchor_metadata.get("capture_folder")
            if not isinstance(anchor_folder, str) or not anchor_folder:
                counts["invalid_date_rows"] += 1
                continue
            row_updates = 0
            for field_id, field_info in store.items():
                if field_info.get("src") != alias or key not in field_info.get("vals", {}):
                    continue
                metadata = field_info.get("sample_meta", {}).get(key)
                if not isinstance(metadata, dict):
                    continue
                # Values for the same stock/day may be selected from different
                # duplicate capture folders. A date witness only applies to
                # fields retained from the exact same capture batch.
                if metadata.get("capture_folder") != anchor_folder:
                    continue
                metadata_day = _compact_day(metadata.get("as_of_date"))
                timestamp_witness = metadata.get("row_timestamp_witness")
                timestamp_day = (
                    _compact_day(timestamp_witness.get("timestamp_date"))
                    if isinstance(timestamp_witness, dict)
                    else None
                )
                source_date_conflict = (metadata_day is not None and metadata_day != date_text) or (
                    timestamp_day is not None and timestamp_day != date_text
                )
                validated = row_matches and not source_date_conflict
                metadata["same_source_row_date_witness"] = {
                    "source": witness["source"],
                    "code": witness["code"],
                    "date": date_text,
                    "security": key[0],
                    "validated": validated,
                    "indexed_date": indexed_day,
                    "metadata_date": metadata_day,
                    "timestamp_date": timestamp_day,
                }
                if not validated:
                    metadata["as_of_date_origin"] = "same_source_row_date_conflict"
                    continue
                if metadata_day is None:
                    metadata["as_of_date"] = date_text
                if metadata.get("as_of_date_origin") not in SOURCE_CONFIRMED_DATE_ORIGINS:
                    metadata["as_of_date_origin"] = (
                        "record.trade_date"
                        if field_id == witness["field_id"]
                        else SAME_SOURCE_INFERRED_DATE_ORIGIN
                    )
                row_updates += 1
            if row_matches and row_updates:
                counts["date_confirmed_rows"] += 1
                counts["field_samples_updated"] += row_updates
            else:
                counts["date_mismatch_rows"] += 1
        by_source[witness["source"]] = counts
        if counts["date_confirmed_rows"] or counts["date_mismatch_rows"]:
            diagnostics.append(
                f"{witness['source']} 同源行日期见证："
                f"确认 {counts['date_confirmed_rows']} 行，"
                f"日期冲突 {counts['date_mismatch_rows']} 行，"
                f"无效日期 {counts['invalid_date_rows']} 行"
            )
    return {"configured_source_count": len(witness_index), "by_source": by_source}, diagnostics


def apply_store_policies(
    store: dict[str, dict[str, Any]],
    *,
    policy_path: str | Path = POLICY_PATH,
    registry: dict[str, Any] | None = None,
    lineage: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Annotate collision fields; on policy errors, fail closed to unclassified."""
    for info in store.values():
        info["temporal_class"] = "unclassified"
        info["temporal_policy_identity"] = None
    try:
        policy = load_policy(policy_path)
        registry = FRA.load_registry() if registry is None else registry
        lineage = SLA.load_source_lineage() if lineage is None else lineage
        runtime_index = build_runtime_policy_index(policy, registry, lineage)
        value_witness_index = _same_provider_route_value_witness_index(
            policy, registry, lineage, policy_path
        )
    except (OSError, TypeError, ValueError) as exc:
        return _policy_failure_summary(store, exc)

    counts: Counter[str] = Counter()
    for fid, info in store.items():
        temporal_class = _classify_runtime_field(fid, info, runtime_index)
        info["temporal_class"] = temporal_class
        counts.update((temporal_class,))

    timestamp_witness_summary, witness_diagnostics = _apply_row_timestamp_witnesses(
        store, policy, registry, lineage
    )
    row_date_witness_summary, row_date_witness_diagnostics = _apply_row_date_witnesses(
        store, policy, registry, lineage
    )
    value_witness_summary, value_witness_diagnostics = _apply_same_provider_route_value_witnesses(
        store, value_witness_index
    )

    return {
        "status": "ok",
        "policy_version": policy.get("policy_version"),
        "classified_fields": sum(count for key, count in counts.items() if key != "unclassified"),
        "unclassified_fields": counts["unclassified"],
        "class_counts": dict(sorted(counts.items())),
        "row_timestamp_witnesses": timestamp_witness_summary,
        "row_date_witnesses": row_date_witness_summary,
        "same_provider_route_value_witnesses": value_witness_summary,
        "diagnostics": (
            witness_diagnostics + row_date_witness_diagnostics + value_witness_diagnostics
        ),
    }


def l1_date_eligible(info: dict[str, Any], sample_meta: dict[str, Any]) -> bool:
    """Require source dates for volatile fields; allow stable semantic evidence explicitly."""
    if sample_meta.get("phase") not in {"closed", "calendar"}:
        return False
    temporal_class = info.get("temporal_class", "unclassified")
    date_origin = sample_meta.get("as_of_date_origin")
    if temporal_class in STABLE_SEMANTIC_CLASSES:
        return True
    if temporal_class == "periodic_or_event":
        return sample_meta.get("value_effective_date_origin") in PERIODIC_EFFECTIVE_DATE_ORIGINS
    if date_origin in SOURCE_CONFIRMED_DATE_ORIGINS:
        return True
    same_source_witness = sample_meta.get("same_source_row_date_witness")
    if (
        date_origin == SAME_SOURCE_INFERRED_DATE_ORIGIN
        and isinstance(same_source_witness, dict)
        and same_source_witness.get("validated") is True
        and _compact_day(same_source_witness.get("date"))
        == _compact_day(sample_meta.get("as_of_date"))
        and isinstance(same_source_witness.get("source"), str)
        and isinstance(same_source_witness.get("code"), str)
    ):
        return True
    same_provider_route_witness = sample_meta.get("same_provider_route_date_witness")
    if (
        date_origin == SAME_PROVIDER_ROUTE_INFERRED_DATE_ORIGIN
        and isinstance(same_provider_route_witness, dict)
        and same_provider_route_witness.get("validated") is True
        and isinstance(same_provider_route_witness.get("evidence_sha256"), str)
    ):
        return True
    batch_witness = sample_meta.get("audited_batch_date_witness")
    return (
        date_origin == BATCH_VALUE_INFERRED_DATE_ORIGIN
        and isinstance(batch_witness, dict)
        and batch_witness.get("validated") is True
        and _compact_day(batch_witness.get("date")) == _compact_day(sample_meta.get("as_of_date"))
        and isinstance(batch_witness.get("evidence_file"), str)
        and bool(batch_witness.get("evidence_file"))
        and isinstance(batch_witness.get("evidence_sha256"), str)
        and re.fullmatch(r"[0-9a-f]{64}", batch_witness["evidence_sha256"]) is not None
        and isinstance(batch_witness.get("target_anchor_field_id"), str)
        and isinstance(batch_witness.get("witness_field_id"), str)
        and isinstance(batch_witness.get("witness_date_field_id"), str)
        and isinstance(batch_witness.get("item_count"), int)
        and batch_witness["item_count"] > 0
    )


def relation_date_evidence(
    left: dict[str, Any], right: dict[str, Any], selected_days: set[str] | list[str]
) -> dict[str, Any]:
    """Summarize date certainty separately from the semantic relation level."""
    selected = set(selected_days)

    def side(info: dict[str, Any]) -> dict[str, Any]:
        metadata = info.get("sample_meta", {})
        origins = Counter(
            (metadata.get(key, {}) or {}).get("as_of_date_origin", "missing")
            for key in info.get("vals", {})
            if key[1] in selected
        )
        origins = Counter({key: count for key, count in origins.items() if count})
        source_confirmed = bool(origins) and set(origins).issubset(SOURCE_CONFIRMED_DATE_ORIGINS)
        same_source_inferred = (
            bool(origins)
            and SAME_SOURCE_INFERRED_DATE_ORIGIN in origins
            and set(origins).issubset(
                SOURCE_CONFIRMED_DATE_ORIGINS | {SAME_SOURCE_INFERRED_DATE_ORIGIN}
            )
        )
        same_provider_route_inferred = (
            bool(origins)
            and SAME_PROVIDER_ROUTE_INFERRED_DATE_ORIGIN in origins
            and set(origins).issubset(
                SOURCE_CONFIRMED_DATE_ORIGINS | {SAME_PROVIDER_ROUTE_INFERRED_DATE_ORIGIN}
            )
        )
        batch_inferred = (
            bool(origins)
            and BATCH_VALUE_INFERRED_DATE_ORIGIN in origins
            and set(origins).issubset(
                SOURCE_CONFIRMED_DATE_ORIGINS | {BATCH_VALUE_INFERRED_DATE_ORIGIN}
            )
        )
        stable = info.get("temporal_class", "unclassified") in STABLE_SEMANTIC_CLASSES
        if source_confirmed:
            status = "source_date_confirmed"
        elif same_source_inferred:
            status = "same_source_date_inferred"
        elif same_provider_route_inferred:
            status = "same_provider_route_date_inferred"
        elif batch_inferred:
            status = "audited_batch_date_inferred"
        elif stable:
            status = "semantic_only_date_unconfirmed"
        else:
            status = "date_unconfirmed"
        return {
            "temporal_class": info.get("temporal_class", "unclassified"),
            "date_status": status,
            "date_origin_counts": dict(sorted(origins.items())),
        }

    left_evidence, right_evidence = side(left), side(right)
    sides = (left_evidence, right_evidence)
    if all(item["date_status"] == "source_date_confirmed" for item in sides):
        alignment = "source_dates_confirmed"
    elif all(
        item["date_status"]
        in {
            "source_date_confirmed",
            "same_source_date_inferred",
            "same_provider_route_date_inferred",
            "audited_batch_date_inferred",
        }
        for item in sides
    ):
        if any(item["date_status"] == "audited_batch_date_inferred" for item in sides):
            alignment = "audited_batch_dates_inferred"
        elif any(item["date_status"] == "same_provider_route_date_inferred" for item in sides):
            alignment = "same_provider_route_dates_inferred"
        elif any(item["date_status"] == "same_source_date_inferred" for item in sides):
            alignment = "same_source_dates_inferred"
        else:
            alignment = "source_dates_confirmed"
    elif all(
        item["date_status"] in {"source_date_confirmed", "semantic_only_date_unconfirmed"}
        for item in sides
    ):
        alignment = "semantic_only_date_unconfirmed"
    else:
        alignment = "date_unconfirmed"
    return {
        "alignment_status": alignment,
        "left": left_evidence,
        "right": right_evidence,
    }
