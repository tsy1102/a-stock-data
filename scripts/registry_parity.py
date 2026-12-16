"""字段登记表 parity 闸门：历史基线、声明补录与待核队列分层核验。

历史核心集合来自只读档案 field_source_reference.md，经
audit_field_completeness.registered_field_sets() 抽取。字段注册表还包含未验证候选，
它们留在 unknown_fields.md 队列，不冒充历史基线字段；证据补录和候选集合分别验证。
用于 CI / 提交前闸门。

判定（G1）：
  * 历史基线及经过验证的补录必须与注册表核心集合精确一致。
  * 未验证候选必须保持 unresolved 状态并出现在 unknown_fields.md。
  * 人工定案与采集根路径补录必须能追溯到决策文件或保留样本。
  * 原生 token 数、多源数与字段矩阵投影均须一致。

退出码：0=通过；1=未通过（不应提交）。
"""

from __future__ import annotations

import argparse
import copy
import gzip
import hashlib
import io
import json
import os
import re
import sys
import time
from datetime import date, datetime
from functools import lru_cache
from pathlib import Path
from typing import Any

for _s in (sys.stdout, sys.stderr):
    if _s is not None and hasattr(_s, "reconfigure"):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRIPT_DIR)
REGISTRY = os.path.join(REPO_ROOT, "docs", "field_verification", "field_registry.json")
SCOPE_MANIFEST = os.path.join(REPO_ROOT, "docs", "field_verification", "registry_parity_scope.json")
CAPTURE_PATH_MANIFEST = os.path.join(
    REPO_ROOT, "docs", "field_verification", "registry_capture_path_addenda.json"
)
UNKNOWN_FIELDS = os.path.join(REPO_ROOT, "docs", "unknown_fields.md")

sys.path.insert(0, SCRIPT_DIR)
import audit_field_completeness as afc
import gen_field_matrix as gm
import field_registry_api as fra
import public_web_adjudications as pwa
import apply_collision_adjudications as aca
import capture_retention
from evidence_hash import text_file_sha256_candidates


def _compatibility_projection_issues(registry: dict, source_records: list[dict]) -> list[str]:
    """Check that aggregate fields represent only adjudicated field identities."""
    expected_fields = fra.build_aggregate_fields(source_records)

    def source_map(fields: list[dict]) -> dict[str, set[str]]:
        result: dict[str, set[str]] = {}
        for row in fields:
            result[row["code"]] = set(row.get("sources", []))
        return result

    issues = []
    if source_map(registry.get("fields", [])) != source_map(expected_fields):
        issues.append("fields 与 source_fields 的有效字段来源投影不一致")
    if registry.get("fields") != expected_fields:
        issues.append("fields 聚合定义、状态或歧义标记与 source_fields 重建结果不一致")
    return issues


def _normalize_matrix_source(source: str) -> str:
    """Return the display-family name used by the field-matrix projection."""
    aliases = {
        "TDX-eltdx(适配层)": "TDX-eltdx",
        "财联社(cls)": "财联社",
    }
    return aliases.get(source, source)


def main(argv=None):
    parser = argparse.ArgumentParser(description="校验逐源字段与历史来源基线 parity")
    parser.add_argument("--registry", default=REGISTRY, help="待核对的 registry JSON")
    parser.add_argument("--profile", action="store_true", help="输出各主要校验阶段耗时")
    parser.add_argument(
        "--accepted-debt-manifest",
        help="本地治理门禁使用的已接受缺失配对清单；默认仍执行严格 parity",
    )
    parser.add_argument(
        "--scope-manifest",
        default=SCOPE_MANIFEST,
        help="历史基线中非当前生产字段的逐项范围处置清单",
    )
    args = parser.parse_args(argv)

    def measured(label, operation, *values):
        if not args.profile:
            return operation(*values)
        started = time.perf_counter()
        try:
            return operation(*values)
        finally:
            print(f"profile[{label}]: {time.perf_counter() - started:.3f}s", flush=True)

    if not os.path.exists(args.registry):
        print(f"FAIL: 未找到 registry: {args.registry}")
        return 1

    with io.open(args.registry, encoding="utf-8") as f:
        reg = json.load(f)

    # 基线（只读历史来源档案中的原生 token）：audit_field_completeness.registered_field_sets
    base_reg = afc.registered_field_sets()
    base_field_sources = {}
    for src, toks in base_reg.items():
        for t in toks:
            base_field_sources.setdefault(t, set()).add(src)
    base_pairs = {(src, token) for token, sources in base_field_sources.items() for src in sources}

    # registry 视图（原生 token）：code -> set(sources)
    try:
        source_records = fra.source_field_records(reg)
    except (KeyError, TypeError, ValueError) as exc:
        print(f"parity[native]: FAIL — source_fields 无效: {exc}")
        return 1
    if not source_records:
        print("parity[native]: FAIL — registry 缺少 source_fields")
        return 1
    e3_pairs, e3_matrix, e3_problems = measured(
        "E3", _validated_addenda, reg, source_records, base_pairs
    )
    contract_pairs, contract_matrix, contract_problems = measured(
        "contract", _validated_contract_addenda, reg, source_records, base_pairs
    )
    observation_pairs, observation_matrix, observation_problems = measured(
        "observation", _validated_observation_addenda, reg, source_records, base_pairs
    )
    declared_pairs = e3_pairs | contract_pairs | observation_pairs
    (
        empirical_pairs,
        empirical_matrix,
        empirical_matrix_removals,
        empirical_problems,
    ) = measured(
        "empirical", _validated_empirical_source_semantics_adjudications, reg, source_records
    )
    declared_pairs |= empirical_pairs
    (
        source_contract_pairs,
        source_contract_matrix,
        source_contract_matrix_removals,
        source_contract_problems,
    ) = measured(
        "source_contract",
        _validated_source_contract_adjudications,
        reg,
        source_records,
        base_pairs,
        declared_pairs,
    )
    declared_pairs |= source_contract_pairs
    adjudication_pairs, adjudication_matrix, adjudication_problems = measured(
        "adjudication",
        _validated_adjudication_addenda,
        reg,
        source_records,
        base_pairs,
        declared_pairs,
    )
    public_web_problems = measured(
        "public_web", pwa.validate_registry_adjudications, reg, Path(REPO_ROOT)
    )
    public_web_pairs, public_web_matrix = _validated_public_web_addenda(source_records, base_pairs)
    capture_path_pairs, capture_path_problems = measured(
        "capture_path",
        _validated_capture_path_addenda,
        reg,
        source_records,
        base_pairs | declared_pairs | adjudication_pairs | public_web_pairs,
    )
    addenda_pairs = declared_pairs | adjudication_pairs | capture_path_pairs | public_web_pairs
    matrix_addenda = {key: set(value) for key, value in e3_matrix.items()}
    for additional_matrix in (
        contract_matrix,
        observation_matrix,
        empirical_matrix,
        source_contract_matrix,
        adjudication_matrix,
        public_web_matrix,
    ):
        for key, value in additional_matrix.items():
            matrix_addenda.setdefault(key, set()).update(value)
    addenda_problems = (
        e3_problems
        + contract_problems
        + observation_problems
        + empirical_problems
        + source_contract_problems
    )
    actual_pairs = {(record["source"], record["code"]) for record in source_records}
    scope_entries, scope_problems = _load_scope_manifest(args.scope_manifest)
    if scope_entries is None:
        scope_entries = {}
    scope_pairs = set(scope_entries)
    stale_scope_pairs = scope_pairs - base_pairs
    registered_scope_pairs = scope_pairs & actual_pairs
    addenda_scope_pairs = scope_pairs & addenda_pairs
    if stale_scope_pairs:
        scope_problems.append(
            f"范围清单包含不再属于历史基线的配对: {sorted(stale_scope_pairs)[:10]}"
        )
    if registered_scope_pairs:
        scope_problems.append(
            f"范围清单排除项已登记在 registry 中: {sorted(registered_scope_pairs)[:10]}"
        )
    if addenda_scope_pairs:
        scope_problems.append(f"范围清单排除项与字段补录重叠: {sorted(addenda_scope_pairs)[:10]}")
    expected_pairs = (base_pairs - scope_pairs) | addenda_pairs
    accepted_missing_pairs = None
    debt_problems = []
    if args.accepted_debt_manifest:
        manifest_path = os.path.join(REPO_ROOT, args.accepted_debt_manifest)
        accepted_missing_pairs, debt_problems = _load_accepted_debt_manifest(manifest_path)
    candidate_pairs, candidate_problems = _validated_unverified_candidates(
        expected_pairs, actual_pairs, source_records, UNKNOWN_FIELDS
    )
    non_field_pairs, non_field_problems = _validated_non_field_schema_pairs(
        source_records, expected_pairs
    )
    parity_pairs = actual_pairs - candidate_pairs - non_field_pairs
    parity_field_sources = _pairs_to_field_sources(parity_pairs)
    reg_fields = len(parity_field_sources)
    reg_records = len(parity_pairs)
    reg_multi = sum(1 for v in parity_field_sources.values() if len(v) >= 2)

    missing_pairs, extra_pairs, pair_problems, pair_warnings = _native_pair_problems(
        expected_pairs, parity_pairs, accepted_missing_pairs
    )
    problems = (
        list(addenda_problems)
        + adjudication_problems
        + capture_path_problems
        + public_web_problems
        + scope_problems
        + candidate_problems
        + non_field_problems
        + debt_problems
        + pair_problems
    )
    parity_expected_pairs = _pairs_for_count_check(
        expected_pairs, missing_pairs, accepted_missing_pairs
    )
    expected_field_sources = _pairs_to_field_sources(parity_expected_pairs)
    expected_fields = len(expected_field_sources)
    expected_multi = sum(1 for v in expected_field_sources.values() if len(v) >= 2)
    if reg_fields != expected_fields:
        problems.append(f"字段数 {reg_fields} != parity 预期 {expected_fields}")
    if reg_records != len(parity_expected_pairs):
        problems.append(f"配对总数 {reg_records} != parity 预期 {len(parity_expected_pairs)}")
    if reg_multi != expected_multi:
        problems.append(f"多源数 {reg_multi} != parity 预期 {expected_multi}")

    expected_label = (
        "baseline-scope-adjusted+E3+official-contract+observation+public-web+"
        "source-contract-adjudications+empirical-source-semantics+"
        "adjudication+capture-path-addenda"
    )
    if accepted_missing_pairs is not None:
        expected_label += "-accepted-debt-adjusted"
    print(
        f"parity[native]: registry-core({reg_fields}/{reg_records}/{reg_multi}) "
        f"vs {expected_label}({expected_fields}/{len(parity_expected_pairs)}/{expected_multi})"
    )
    candidate_counts: dict[str, int] = {}
    for source, _ in candidate_pairs:
        candidate_counts[source] = candidate_counts.get(source, 0) + 1
    print(
        f"parity[unverified-candidates]: {'PASS' if not candidate_problems else 'FAIL'} "
        f"{len(candidate_pairs)} 条未验证候选已列入 unknown_fields ({candidate_counts})"
    )
    print(
        f"parity[adjudicated-non-fields]: {'PASS' if not non_field_problems else 'FAIL'} "
        f"{len(non_field_pairs)} 条基线外非字段路径已排除；"
        "带完整审计证据的基线内非字段身份仍计入历史 parity；YYYYMMDD 保留为日期值格式元数据，对应字段见裁决文档"
    )
    print(
        f"parity[source-contract-adjudications]: "
        f"{'PASS' if not source_contract_problems else 'FAIL'} {len(source_contract_pairs)} 条"
    )
    print(
        f"parity[empirical-source-semantics]: "
        f"{'PASS' if not empirical_problems else 'FAIL'} "
        f"{len(empirical_pairs)} 条已登记 / {len(empirical_problems)} 项问题"
    )
    print(
        f"parity[adjudication-addenda]: "
        f"{'PASS' if not adjudication_problems else 'FAIL'} {len(adjudication_pairs)} 条"
    )
    print(
        f"parity[public-web-adjudications]: "
        f"{'PASS' if not public_web_problems else 'FAIL'} "
        f"{len(public_web_pairs)} non-baseline paths"
    )
    for problem in public_web_problems:
        print("  public-web FAIL:", problem)
    print(
        f"parity[capture-path-addenda]: "
        f"{'PASS' if not capture_path_problems else 'FAIL'} {len(capture_path_pairs)} 条"
    )
    disposition_counts = {}
    for entry in scope_entries.values():
        disposition = entry["disposition"]
        disposition_counts[disposition] = disposition_counts.get(disposition, 0) + 1
    scope_state = "PASS" if not scope_problems else "FAIL"
    print(f"parity[scope]: {scope_state} {len(scope_pairs)} 项范围处置 " f"({disposition_counts})")
    for problem in scope_problems:
        print("  scope FAIL:", problem)
    if problems:
        print("  native FAIL:")
        for p in problems:
            print("   -", p)
    elif accepted_missing_pairs is not None:
        print(
            "  native PASS: 当前缺失配对均在已登记的接受清单中 "
            f"({len(missing_pairs)}/{len(accepted_missing_pairs)} 个)"
        )
    else:
        print("  native PASS: 历史基线及逐项声明补录完整；未验证候选另列待核")
    for warning in pair_warnings:
        print(f"  native WARN: {warning}")

    projection_issues = _compatibility_projection_issues(reg, source_records)
    if projection_issues:
        problems.extend(projection_issues)
        print("  projection FAIL: fields 与 source_fields 的有效字段投影不一致")
    else:
        print("  projection PASS: fields 聚合视图与 source_fields 一致")
    expected_aggregates = fra.build_aggregate_fields(source_records)
    if reg.get("fields") != expected_aggregates:
        problems.append("fields 聚合语义/状态与 source_fields 重建结果不一致")
        print("  aggregate semantics FAIL: fields 不是安全的 source_fields 聚合投影")
    else:
        print("  aggregate semantics PASS: fields 的定义、状态和歧义标记与 source_fields 一致")

    # ---- field_matrix 投影 parity（§零·B 生成一致性，G3 闸门）----
    matrix_removals = {key: set(value) for key, value in empirical_matrix_removals.items()}
    for key, value in source_contract_matrix_removals.items():
        matrix_removals.setdefault(key, set()).update(value)
    fm_problems = check_field_matrix(
        reg,
        matrix_addenda,
        matrix_removals,
        source_records=source_records,
        reviewed_removals=matrix_removals,
    )
    print(f"parity[field_matrix]: {'PASS' if not fm_problems else 'FAIL'}")
    for p in fm_problems:
        print("   -", p)

    all_problems = problems + fm_problems
    if all_problems:
        return 1
    print("PASS: registry 双重 parity 全部通过（原生 token + §零·B 投影）")
    return 0


def _validated_public_web_addenda(
    source_records: list[dict], base_pairs: set[tuple[str, str]]
) -> tuple[set[tuple[str, str]], dict[str, set[str]]]:
    """Admit non-baseline fields backed by a replayable public-page decision."""
    declared: set[tuple[str, str]] = set()
    matrix_addenda: dict[str, set[str]] = {}
    for row in source_records:
        if row.get("status") != "verified" or row.get("status_resolution") != pwa.RESOLUTION:
            continue
        pair = (row["source"], row["code"])
        history = row.get("adjudications")
        status_evidence = row.get("status_evidence")
        active_ids = (
            status_evidence.get("public_web_adjudication_ids", [])
            if isinstance(status_evidence, dict)
            else []
        )
        if not isinstance(history, list) or not isinstance(active_ids, list):
            continue
        has_active_public_web_decision = any(
            isinstance(item, dict)
            and item.get("id") in active_ids
            and item.get("action") == pwa.VALID_ACTION
            and item.get("status") == "verified"
            and item.get("evidence_basis") == "official_page_value_observation"
            for item in history
        )
        if not has_active_public_web_decision:
            continue
        if pair not in base_pairs:
            declared.add(pair)
        canonical = row.get("canonical")
        if isinstance(canonical, str) and canonical:
            matrix_addenda.setdefault(canonical, set()).add(_normalize_matrix_source(pair[0]))
    return declared, matrix_addenda


def _pairs_to_field_sources(pairs: set[tuple[str, str]]) -> dict[str, set[str]]:
    out: dict[str, set[str]] = {}
    for source, code in pairs:
        out.setdefault(code, set()).add(source)
    return out


def _registry_replay_matches_except_field_matrix(replayed: dict, current: dict) -> bool:
    """Compare replayed registry evidence while validating the matrix separately."""
    replayed_without_matrix = {
        key: value for key, value in replayed.items() if key != "field_matrix"
    }
    current_without_matrix = {key: value for key, value in current.items() if key != "field_matrix"}
    return replayed_without_matrix == current_without_matrix


def _validated_non_field_schema_pairs(
    source_records: list[dict],
    expected_pairs: set[tuple[str, str]],
) -> tuple[set[tuple[str, str]], list[str]]:
    """Exclude non-field tokens and paths, retaining historical baseline identities."""
    pairs: set[tuple[str, str]] = set()
    problems: list[str] = []
    for row in source_records:
        resolution = row.get("status_resolution")
        if resolution not in {
            "not_field_schema_token",
            "collector_output_container",
            "retired_legacy_path",
            "project_derived_capture_output",
            "mixed_source_capture_passthrough",
        }:
            continue
        source, code = row.get("source"), row.get("code")
        if not isinstance(source, str) or not source or not isinstance(code, str) or not code:
            problems.append(f"{resolution} 记录缺少 source/code")
            continue
        if row.get("status") != "disproved":
            problems.append(f"{source}::{code} {resolution} 路径必须保持 disproved")
            continue
        pair = (source, code)
        if resolution == "retired_legacy_path" and pair in expected_pairs:
            # Historical baseline membership preserves parity; these existing
            # retired-path records predate the stricter audit-evidence contract.
            continue
        if (
            resolution
            in {
                "retired_legacy_path",
                "collector_output_container",
                "project_derived_capture_output",
                "mixed_source_capture_passthrough",
            }
            or resolution == "not_field_schema_token"
        ):
            evidence = row.get("adjudication_evidence")
            evidence_files = evidence.get("evidence_files") if isinstance(evidence, dict) else None
            if (
                not isinstance(evidence, dict)
                or evidence.get("decision") != "disproved"
                or not isinstance(evidence.get("decision_note"), str)
                or not evidence["decision_note"].strip()
                or not isinstance(evidence.get("reason"), str)
                or not evidence["reason"].strip()
                or not isinstance(evidence_files, list)
                or not evidence_files
                or any(
                    not isinstance(path, str) or not _repo_file_exists(path)
                    for path in evidence_files
                )
                or not _repo_file_exists(evidence["decision_note"])
                or not isinstance(row.get("superseded_status_evidence"), dict)
            ):
                label = (
                    "采集容器路径"
                    if resolution == "collector_output_container"
                    else (
                        "项目派生路径"
                        if resolution == "project_derived_capture_output"
                        else (
                            "混合来源回退路径"
                            if resolution == "mixed_source_capture_passthrough"
                            else (
                                "非字段 token"
                                if resolution == "not_field_schema_token"
                                else "基线外退役路径"
                            )
                        )
                    )
                )
                problems.append(f"{source}::{code} {label}缺少决定、理由、证据文件或原状态快照")
                continue
        if (
            resolution
            in {
                "not_field_schema_token",
                "collector_output_container",
                "retired_legacy_path",
                "project_derived_capture_output",
                "mixed_source_capture_passthrough",
            }
            and pair in expected_pairs
        ):
            # Preserve historical baseline identities in native parity while
            # the adjudication removes them from the unresolved-field queue.
            continue
        pairs.add(pair)
    return pairs, problems


def _pairs_for_count_check(
    expected_pairs: set[tuple[str, str]],
    missing_pairs: set[tuple[str, str]],
    accepted_missing_pairs: set[tuple[str, str]] | None,
) -> set[tuple[str, str]]:
    """Keep strict parity counts against the full baseline; adjust only declared debt."""
    if accepted_missing_pairs is not None:
        return expected_pairs - missing_pairs
    return expected_pairs


def _load_scope_manifest(
    manifest_path: str,
) -> tuple[dict[tuple[str, str], dict] | None, list[str]]:
    """Load and validate the explicit distinction between archival and runtime scope."""
    if not _repo_file_exists(manifest_path):
        return None, [f"范围处置清单不存在或位于仓库外: {manifest_path}"]
    try:
        with io.open(manifest_path, encoding="utf-8") as f:
            manifest = json.load(f)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return None, [f"范围处置清单无法读取: {exc}"]
    entries, problems = _validate_scope_manifest(manifest)
    if entries is None:
        return None, problems
    for pair, entry in entries.items():
        for evidence_file in entry["evidence_files"]:
            if not _repo_file_exists(evidence_file):
                problems.append(
                    f"范围处置项 {pair[0]}::{pair[1]} 的证据文件不存在或位于仓库外: "
                    f"{evidence_file}"
                )
    return (entries if not problems else None), problems


def _validate_scope_manifest(
    manifest: object,
) -> tuple[dict[tuple[str, str], dict] | None, list[str]]:
    """Validate explicit field-scope dispositions without repository I/O."""
    if not isinstance(manifest, dict):
        return None, ["范围处置清单必须是 JSON 对象"]
    if set(manifest) != {"schema_version", "purpose", "entries"}:
        return None, ["范围处置清单只允许 schema_version/purpose/entries"]
    if type(manifest.get("schema_version")) is not int or manifest["schema_version"] != 1:
        return None, ["范围处置清单 schema_version 必须为 1"]
    if not isinstance(manifest.get("purpose"), str) or not manifest["purpose"].strip():
        return None, ["范围处置清单缺少非空 purpose"]
    raw_entries = manifest.get("entries")
    if not isinstance(raw_entries, list):
        return None, ["范围处置清单 entries 必须是数组"]

    entries: dict[tuple[str, str], dict] = {}
    problems = []
    required = {"source", "code", "disposition", "reason", "evidence_files", "capture_path"}
    allowed_dispositions = {"archive_only", "captured_context", "captured_runtime"}
    for index, entry in enumerate(raw_entries):
        if not isinstance(entry, dict) or set(entry) != required:
            problems.append(
                f"entries[{index}] 必须包含且仅包含 "
                "source/code/disposition/reason/evidence_files/capture_path"
            )
            continue
        source, code = entry.get("source"), entry.get("code")
        if not isinstance(source, str) or not source.strip():
            problems.append(f"entries[{index}].source 必须是非空字符串")
            continue
        if not isinstance(code, str) or not code.strip():
            problems.append(f"entries[{index}].code 必须是非空字符串")
            continue
        pair = (source, code)
        if pair in entries:
            problems.append(f"范围处置清单包含重复配对: {source}::{code}")
            continue
        disposition = entry.get("disposition")
        if disposition not in allowed_dispositions:
            problems.append(
                f"entries[{index}].disposition 必须为 archive_only、captured_context 或 captured_runtime"
            )
            continue
        if not isinstance(entry.get("reason"), str) or not entry["reason"].strip():
            problems.append(f"entries[{index}].reason 必须是非空字符串")
            continue
        evidence_files = entry.get("evidence_files")
        if (
            not isinstance(evidence_files, list)
            or not evidence_files
            or any(not isinstance(path, str) or not path.strip() for path in evidence_files)
            or len(evidence_files) != len(set(evidence_files))
        ):
            problems.append(f"entries[{index}].evidence_files 必须是非空且不重复的路径数组")
            continue
        capture_path = entry.get("capture_path")
        if disposition in {"captured_context", "captured_runtime"}:
            if not isinstance(capture_path, str) or not capture_path.strip():
                problems.append(f"entries[{index}] {disposition} 必须声明 capture_path")
                continue
        elif capture_path is not None:
            problems.append(f"entries[{index}] archive_only 的 capture_path 必须为 null")
            continue
        entries[pair] = entry
    return (entries if not problems else None), problems


def _native_pair_problems(
    expected_pairs: set[tuple[str, str]],
    actual_pairs: set[tuple[str, str]],
    accepted_missing_pairs: set[tuple[str, str]] | None = None,
) -> tuple[set[tuple[str, str]], set[tuple[str, str]], list[str], list[str]]:
    """Compare source/code pairs, optionally allowing only documented missing pairs."""
    missing_pairs = expected_pairs - actual_pairs
    extra_pairs = actual_pairs - expected_pairs
    problems = []
    warnings = []

    if accepted_missing_pairs is None:
        if missing_pairs:
            problems.append(
                f"基线或证据补录有而 registry 缺 {len(missing_pairs)}: "
                f"{sorted(missing_pairs)[:10]}"
            )
    else:
        stale_debt = accepted_missing_pairs - expected_pairs
        new_missing = missing_pairs - accepted_missing_pairs
        resolved_debt = accepted_missing_pairs - missing_pairs
        if stale_debt:
            problems.append(f"接受清单包含不再属于基线的配对: {sorted(stale_debt)[:10]}")
        if new_missing:
            problems.append(
                f"出现未登记的新缺失配对 {len(new_missing)}: {sorted(new_missing)[:10]}"
            )
        if resolved_debt:
            warnings.append(
                "部分接受差异已补齐；建议从清单移除，避免以后回退时仍被视为已接受: "
                f"{sorted(resolved_debt)[:10]}"
            )

    if extra_pairs:
        problems.append(
            f"registry 多出于基线及声明补录 {len(extra_pairs)}: {sorted(extra_pairs)[:10]}"
        )
    return missing_pairs, extra_pairs, problems, warnings


def _load_accepted_debt_manifest(
    manifest_path: str,
) -> tuple[set[tuple[str, str]] | None, list[str]]:
    """Load a repository-local, reviewable exception for the exact open parity delta."""
    if not _repo_file_exists(manifest_path):
        return None, [f"接受差异清单不存在或位于仓库外: {manifest_path}"]
    try:
        with io.open(manifest_path, encoding="utf-8") as f:
            manifest = json.load(f)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return None, [f"接受差异清单无法读取: {exc}"]
    return _validate_accepted_debt_manifest(manifest)


def _validate_accepted_debt_manifest(
    manifest: object,
) -> tuple[set[tuple[str, str]] | None, list[str]]:
    """Validate the manifest structure without reading repository files."""
    if not isinstance(manifest, dict):
        return None, ["接受差异清单必须是 JSON 对象"]
    if type(manifest.get("schema_version")) is not int or manifest["schema_version"] != 1:
        return None, ["接受差异清单 schema_version 必须为 1"]
    for key in ("debt_id", "reason", "review_trigger"):
        if not isinstance(manifest.get(key), str) or not manifest[key].strip():
            return None, [f"接受差异清单缺少非空 {key}"]
    entries = manifest.get("accepted_missing_pairs")
    if not isinstance(entries, list):
        return None, ["accepted_missing_pairs 必须是数组"]

    pairs: set[tuple[str, str]] = set()
    problems = []
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict) or set(entry) != {"source", "code"}:
            problems.append(f"accepted_missing_pairs[{index}] 必须仅包含 source/code")
            continue
        source, code = entry.get("source"), entry.get("code")
        if not isinstance(source, str) or not source.strip():
            problems.append(f"accepted_missing_pairs[{index}].source 必须是非空字符串")
            continue
        if not isinstance(code, str) or not code.strip():
            problems.append(f"accepted_missing_pairs[{index}].code 必须是非空字符串")
            continue
        pair = (source, code)
        if pair in pairs:
            problems.append(f"接受差异清单包含重复配对: {source}::{code}")
            continue
        pairs.add(pair)
    return (pairs if not problems else None), problems


def _repo_file_exists(relative_path: str) -> bool:
    target = os.path.normcase(os.path.realpath(os.path.join(REPO_ROOT, relative_path)))
    root = os.path.normcase(os.path.realpath(REPO_ROOT))
    try:
        return os.path.commonpath([root, target]) == root and os.path.isfile(target)
    except ValueError:
        return False


def _validated_addenda(
    reg: dict, source_records: list[dict], base_pairs: set[tuple[str, str]]
) -> tuple[set, dict, list]:
    declarations = reg.get("source_field_addenda", [])
    if not isinstance(declarations, list):
        return set(), {}, ["source_field_addenda 必须是数组"]
    source_names = {item.get("name") for item in reg.get("sources", []) if isinstance(item, dict)}
    rows = {(row["source"], row["code"]): row for row in source_records}
    declared = set()
    matrix_addenda: dict[str, set[str]] = {}
    problems = []
    seen_pairs: set[tuple[str, str]] = set()
    for item in declarations:
        if not isinstance(item, dict):
            problems.append("source_field_addenda 包含非对象记录")
            continue
        source, code = item.get("source"), item.get("code")
        if not isinstance(source, str) or not source or not isinstance(code, str) or not code:
            problems.append("source_field_addenda 需要非空 source/code")
            continue
        pair = (source, code)
        if pair in seen_pairs:
            problems.append(f"source_field_addenda 身份重复: {source}::{code}")
            continue
        seen_pairs.add(pair)
        if pair not in rows or source not in source_names:
            problems.append(
                f"source_field_addenda 身份重复或 registry 无对应源字段: {source}::{code}"
            )
            continue
        row = rows[pair]
        entry_problems: list[str] = []
        if item.get("evidence_level") != "E3":
            entry_problems.append(f"{source}::{code} 补录必须具备 E3 证据等级")
        evidence_file = item.get("evidence_file")
        if (
            not isinstance(evidence_file, str)
            or not evidence_file
            or not _repo_file_exists(evidence_file)
        ):
            entry_problems.append(f"{source}::{code} 证据文件不存在或位于仓库外: {evidence_file}")
        for key in ("canonical", "meaning", "unit"):
            if row.get(key, "") != item.get(key, ""):
                entry_problems.append(f"{source}::{code} 补录的 {key} 与 source_fields 不一致")
        if row.get("status") != "verified":
            entry_problems.append(f"{source}::{code} E3 补录必须为 verified")
        matrix_field, matrix_source = item.get("matrix_field"), item.get("matrix_source")
        if not isinstance(matrix_field, str) or not matrix_field:
            entry_problems.append(f"{source}::{code} 缺少 matrix_field")
        elif not isinstance(matrix_source, str) or not matrix_source:
            entry_problems.append(f"{source}::{code} 缺少 matrix_source")
        if entry_problems:
            problems.extend(entry_problems)
            continue
        if pair not in base_pairs:
            declared.add(pair)
        if isinstance(matrix_field, str) and isinstance(matrix_source, str):
            matrix_addenda.setdefault(matrix_field, set()).add(matrix_source)
    return declared, matrix_addenda, problems


def _validated_contract_addenda(
    reg: dict, source_records: list[dict], base_pairs: set[tuple[str, str]]
) -> tuple[set, dict, list]:
    """Validate fields whose meanings come from an explicit public API contract."""
    declarations = reg.get("source_contract_addenda", [])
    if not isinstance(declarations, list):
        return set(), {}, ["source_contract_addenda 必须是数组"]
    source_configs = {
        item.get("name"): item
        for item in reg.get("sources", [])
        if isinstance(item, dict) and isinstance(item.get("name"), str)
    }
    rows = {(row["source"], row["code"]): row for row in source_records}
    declared: set[tuple[str, str]] = set()
    matrix_addenda: dict[str, set[str]] = {}
    problems: list[str] = []
    catalog_path = os.path.join(REPO_ROOT, "docs", "ftshare_contract_catalog.json")
    try:
        with io.open(catalog_path, encoding="utf-8") as handle:
            catalog = json.load(handle)
    except (OSError, ValueError, TypeError) as exc:
        return set(), {}, [f"FTShare 官方契约目录无法读取: {exc}"]
    contracts = catalog.get("verified_contracts", {})
    if not isinstance(contracts, dict):
        return set(), {}, ["FTShare 官方契约目录缺少 verified_contracts 对象"]

    for item in declarations:
        if not isinstance(item, dict):
            problems.append("source_contract_addenda 包含非对象记录")
            continue
        source, code, contract_id = item.get("source"), item.get("code"), item.get("contract_id")
        if not all(isinstance(value, str) and value for value in (source, code, contract_id)):
            problems.append("source_contract_addenda 需要非空 source/code/contract_id")
            continue
        pair = (source, code)
        source_config = source_configs.get(source, {})
        contract = contracts.get(contract_id)
        if pair in base_pairs:
            problems.append(f"source_contract_addenda 不能重复声明历史基线字段: {source}::{code}")
            continue
        if pair in declared or pair not in rows or source not in source_configs:
            problems.append(
                f"source_contract_addenda 身份重复或 registry 无对应源字段: {source}::{code}"
            )
            continue
        declared.add(pair)
        if source_config.get("source_role") != "documented_contract_anchor":
            problems.append(f"{source}::{code} 来源未声明 documented_contract_anchor")
        if not isinstance(contract, dict):
            problems.append(f"{source}::{code} 引用未知契约: {contract_id}")
            continue
        if item.get("evidence_level") != "official_contract":
            problems.append(f"{source}::{code} 证据等级必须是 official_contract")
        field_names = {
            field.get("name")
            for field in contract.get("returned_fields", [])
            if isinstance(field, dict)
        }
        if code not in field_names:
            problems.append(f"{source}::{code} 不在 {contract_id} 官方返回字段表中")
        evidence_file = item.get("evidence_file")
        if (
            not isinstance(evidence_file, str)
            or not evidence_file
            or not _repo_file_exists(evidence_file)
        ):
            problems.append(f"{source}::{code} 官方契约证据文件不存在或位于仓库外: {evidence_file}")
        else:
            evidence_path = os.path.join(REPO_ROOT, evidence_file.replace("/", os.sep))
            with io.open(evidence_path, encoding="utf-8") as handle:
                evidence_text = handle.read()
            doc_url = contract.get("documentation_url")
            if not isinstance(doc_url, str) or doc_url not in evidence_text:
                problems.append(f"{source}::{code} 证据文件未链接对应的官方接口文档")
            if f"`{code}`" not in evidence_text:
                problems.append(f"{source}::{code} 证据文件未列出字段代码")
        row = rows[pair]
        raw_evidence = row.get("evidence")
        evidence: dict[str, Any] = raw_evidence if isinstance(raw_evidence, dict) else {}
        for key in ("canonical", "meaning", "unit"):
            if row.get(key, "") != item.get(key, ""):
                problems.append(f"{source}::{code} 契约补录的 {key} 与 source_fields 不一致")
        if row.get("status") != "verified":
            problems.append(f"{source}::{code} 官方契约字段必须为 verified")
        if (
            evidence.get("basis") != "official_contract"
            or evidence.get("contract_id") != contract_id
            or evidence.get("evidence_file") != evidence_file
        ):
            problems.append(f"{source}::{code} source_fields 缺少匹配的官方契约证据")
        matrix_field, matrix_source = item.get("matrix_field"), item.get("matrix_source")
        if not isinstance(matrix_field, str) or not matrix_field:
            problems.append(f"{source}::{code} 缺少 matrix_field")
        elif not isinstance(matrix_source, str) or not matrix_source:
            problems.append(f"{source}::{code} 缺少 matrix_source")
        elif matrix_source != source:
            problems.append(f"{source}::{code} matrix_source 必须等于源身份 {source}")
        else:
            matrix_addenda.setdefault(matrix_field, set()).add(matrix_source)

    for source, config in source_configs.items():
        if config.get("source_role") != "documented_contract_anchor":
            continue
        for row in source_records:
            raw_evidence = row.get("evidence")
            evidence = raw_evidence if isinstance(raw_evidence, dict) else {}
            is_official_contract_field = (
                row.get("status_resolution") == "official_contract"
                or evidence.get("basis") == "official_contract"
            )
            if (
                row.get("source") == source
                and row.get("status") == "verified"
                and is_official_contract_field
            ):
                pair = (source, row.get("code"))
                if pair not in declared:
                    problems.append(f"{source}::{row.get('code')} 缺少官方契约补录")
    return declared, matrix_addenda, problems


def _validated_observation_addenda(
    reg: dict, source_records: list[dict], base_pairs: set[tuple[str, str]]
) -> tuple[set, dict, list]:
    """Track captured fields that are observed but not defined by a public contract."""
    declarations = reg.get("source_observation_addenda", [])
    if not isinstance(declarations, list):
        return set(), {}, ["source_observation_addenda 必须是数组"]
    rows = {(row["source"], row["code"]): row for row in source_records}
    source_names = {item.get("name") for item in reg.get("sources", []) if isinstance(item, dict)}
    declared: set[tuple[str, str]] = set()
    matrix_addenda: dict[str, set[str]] = {}
    problems: list[str] = []
    catalog_path = os.path.join(REPO_ROOT, "docs", "ftshare_contract_catalog.json")
    try:
        with io.open(catalog_path, encoding="utf-8") as handle:
            catalog = json.load(handle)
        contract = catalog["verified_contracts"]["a_share_realtime_quote"]
        observed_schema = contract["observed_response_schema"]
        observed_names = set(observed_schema["field_names"])
        documented_names = {item["name"] for item in contract["returned_fields"]}
        undocumented = observed_names - documented_names
    except (OSError, ValueError, TypeError, KeyError) as exc:
        return set(), {}, [f"FTShare 单次观测目录无法读取: {exc}"]

    for item in declarations:
        if not isinstance(item, dict):
            problems.append("source_observation_addenda 包含非对象记录")
            continue
        source, code = item.get("source"), item.get("code")
        if not isinstance(source, str) or not source or not isinstance(code, str) or not code:
            problems.append("source_observation_addenda 需要非空 source/code")
            continue
        pair = (source, code)
        if pair in base_pairs or pair in declared or pair not in rows or source not in source_names:
            problems.append(
                f"source_observation_addenda 身份重复或 registry 无对应源字段: {source}::{code}"
            )
            continue
        declared.add(pair)
        row = rows[pair]
        if item.get("evidence_level") != "single_live_response_observation":
            problems.append(f"{source}::{code} 观测证据等级必须为 single_live_response_observation")
        if code not in undocumented:
            problems.append(f"{source}::{code} 不是文档之外的单次观测字段")
        if code not in observed_names:
            problems.append(f"{source}::{code} 不在目录记录的观测响应结构中")
        status_evidence = row.get("status_evidence")
        history = row.get("adjudications", [])
        empirical_adjudication_ids = set()
        if isinstance(history, list):
            empirical_adjudication_ids = {
                entry["id"]
                for entry in history
                if isinstance(entry, dict)
                and isinstance(entry.get("id"), str)
                and entry.get("action") == "verify_empirical_source_semantics"
                and entry.get("status") == "verified"
                and entry.get("evidence_basis") == "empirical_source_field_semantics"
                and entry.get("evidence_level") == "E3"
            }
        status_adjudication_ids = (
            status_evidence.get("adjudication_ids", []) if isinstance(status_evidence, dict) else []
        )
        verified_by_empirical_evidence = (
            row.get("status") == "verified"
            and row.get("status_resolution") == "verified_by_empirical_addendum"
            and isinstance(status_evidence, dict)
            and status_evidence.get("evidence_basis") == "empirical_source_field_semantics"
            and status_evidence.get("evidence_level") == "E3"
            and isinstance(status_adjudication_ids, list)
            and bool(
                empirical_adjudication_ids
                & {item for item in status_adjudication_ids if isinstance(item, str)}
            )
        )
        if (
            row.get("status") not in {"unverified", "candidate"}
            and not verified_by_empirical_evidence
        ):
            problems.append(f"{source}::{code} 单次观测字段不能标记为已验证")
        evidence_file = item.get("evidence_file")
        if (
            not isinstance(evidence_file, str)
            or not evidence_file
            or not _repo_file_exists(evidence_file)
        ):
            problems.append(f"{source}::{code} 观测证据文件不存在或位于仓库外: {evidence_file}")
        else:
            evidence_path = os.path.join(REPO_ROOT, evidence_file.replace("/", os.sep))
            with io.open(evidence_path, encoding="utf-8") as handle:
                if f"`{code}`" not in handle.read():
                    problems.append(f"{source}::{code} 证据文件未列出观测字段")
        matrix_field, matrix_source = item.get("matrix_field"), item.get("matrix_source")
        if not isinstance(matrix_field, str) or not matrix_field:
            problems.append(f"{source}::{code} 缺少 matrix_field")
        elif matrix_source != source:
            problems.append(f"{source}::{code} matrix_source 必须等于来源身份 {source}")
        else:
            matrix_addenda.setdefault(matrix_field, set()).add(matrix_source)
    return declared, matrix_addenda, problems


def _validated_adjudication_addenda(
    reg: dict,
    source_records: list[dict],
    base_pairs: set[tuple[str, str]],
    declared_pairs: set[tuple[str, str]],
) -> tuple[set[tuple[str, str]], dict[str, set[str]], list[str]]:
    """Validate verified source paths admitted by persisted collision decisions."""
    rows = {(row["source"], row["code"]): row for row in source_records}
    verification_root = Path(REPO_ROOT, "docs", "field_verification").resolve()
    declared: set[tuple[str, str]] = set()
    matrix_addenda: dict[str, set[str]] = {}
    problems: list[str] = []
    seen_ids: set[str] = set()
    decision_cache: dict[str, dict[str, Any] | None] = {}

    for pair, row in rows.items():
        if (
            pair in declared_pairs
            or row.get("status_resolution") != "manual_collision_adjudication"
        ):
            continue
        row_valid = _validate_adjudicated_row(
            pair, row, verification_root, decision_cache, seen_ids, problems
        )
        if row_valid:
            if pair not in base_pairs:
                declared.add(pair)
            canonical = row.get("canonical")
            if isinstance(canonical, str) and canonical:
                matrix_addenda.setdefault(canonical, set()).add(pair[0])

    return declared, matrix_addenda, problems


def _validated_source_contract_adjudications(
    reg: dict,
    source_records: list[dict],
    base_pairs: set[tuple[str, str]],
    declared_pairs: set[tuple[str, str]],
) -> tuple[set[tuple[str, str]], dict[str, set[str]], dict[str, set[str]], list[str]]:
    """Validate verified paths admitted by source-contract adjudication files."""
    source_actions = {
        "verify_source_contract",
        "correct_verified_metadata",
        "register_source_contract_field",
        "reconcile_source_contract_matrix",
    }
    verification_root = Path(REPO_ROOT, "docs", "field_verification").resolve()
    rows = {(row["source"], row["code"]): row for row in source_records}
    baseline_matrix, _ = gm.build_matrix_from_md()
    declared: set[tuple[str, str]] = set()
    matrix_addenda: dict[str, set[str]] = {}
    matrix_removals: dict[str, set[str]] = {}
    problems: list[str] = []
    seen_ids: set[str] = set()
    decision_cache: dict[str, dict[str, Any] | None] = {}
    persisted_ids_by_file: dict[str, set[str]] = {}
    decision_rows_by_file: dict[
        str, dict[str, tuple[tuple[str, str], dict, dict, dict, str, bool]]
    ] = {}
    invalid_pairs: set[tuple[str, str]] = set()

    for pair, row in rows.items():
        history = row.get("adjudications", [])
        is_source_contract_status = row.get("status_resolution") == "verified_by_source_contract"
        if not isinstance(history, list):
            if is_source_contract_status:
                problems.append(f"{pair[0]}::{pair[1]} 源契约定案历史必须为数组")
            continue
        source_entries = [
            item
            for item in history
            if isinstance(item, dict)
            and (
                item.get("action") in source_actions
                or item.get("evidence_basis") == "authoritative_source_contract"
            )
        ]
        if is_source_contract_status and not source_entries:
            problems.append(f"{pair[0]}::{pair[1]} 缺少源契约定案记录")
            continue
        if not source_entries:
            continue

        row_valid = True
        for history_index, adjudication in enumerate(history):
            if not isinstance(adjudication, dict) or not (
                adjudication.get("action") in source_actions
                or adjudication.get("evidence_basis") == "authoritative_source_contract"
            ):
                continue
            if adjudication.get("action") not in source_actions:
                problems.append(f"{pair[0]}::{pair[1]} 源契约定案 action 无效")
                row_valid = False
                continue
            if adjudication.get("evidence_basis") != "authoritative_source_contract":
                problems.append(f"{pair[0]}::{pair[1]} 源契约定案 evidence_basis 无效")
                row_valid = False
                continue
            decision_id = adjudication.get("id")
            if not isinstance(decision_id, str) or not decision_id:
                problems.append(f"{pair[0]}::{pair[1]} 源契约定案缺少 id")
                row_valid = False
                continue
            if decision_id in seen_ids:
                problems.append(f"源契约定案 id 重复: {decision_id}")
                row_valid = False
                continue
            seen_ids.add(decision_id)

            decision_file = adjudication.get("decision_file")
            if not isinstance(decision_file, str) or not decision_file:
                problems.append(f"{pair[0]}::{pair[1]} 源契约定案缺少决策文件")
                row_valid = False
                continue
            decision_path = _safe_repo_path(verification_root, decision_file)
            if decision_path is None or not decision_path.is_file():
                problems.append(f"{pair[0]}::{pair[1]} 源契约决策文件不存在或越界: {decision_file}")
                row_valid = False
                continue
            cache_key = str(decision_path)
            if cache_key not in decision_cache:
                try:
                    with io.open(decision_path, encoding="utf-8") as handle:
                        decision_cache[cache_key] = json.load(handle)
                except (OSError, ValueError, TypeError) as exc:
                    problems.append(f"源契约决策文件无法读取 {decision_file}: {exc}")
                    decision_cache[cache_key] = None
            document = decision_cache[cache_key]
            if not isinstance(document, dict):
                row_valid = False
                continue
            file_ids = _source_contract_document_ids(document, decision_file, problems)
            if file_ids is None:
                row_valid = False
                continue

            decisions = document.get("decisions", [])
            matches = [
                item
                for item in decisions
                if isinstance(item, dict) and item.get("id") == decision_id
            ]
            if len(matches) != 1:
                problems.append(
                    f"{pair[0]}::{pair[1]} 决策文件中的定案 id 不唯一或缺失: {decision_id}"
                )
                row_valid = False
                continue
            decision = matches[0]
            target = decision.get("target")
            if not isinstance(target, dict) or (target.get("source"), target.get("code")) != pair:
                problems.append(f"{pair[0]}::{pair[1]} 定案目标与注册表身份不一致: {decision_id}")
                row_valid = False
                continue
            if decision.get("action") == "register_source_contract_field":
                declared_path = target.get("path", target.get("code"))
                if declared_path != row.get("path", row.get("code")):
                    problems.append(
                        f"{pair[0]}::{pair[1]} 定案完整路径与注册表不一致: {decision_id}"
                    )
                    row_valid = False

            file_rows = decision_rows_by_file.setdefault(cache_key, {})
            if decision_id in file_rows:
                problems.append(f"源契约决策 id 在注册表中重复: {decision_id}")
                row_valid = False
                continue
            superseded = _source_contract_entry_superseded_by_empirical(
                row, history, history_index, adjudication
            )
            file_rows[decision_id] = (
                pair,
                row,
                adjudication,
                decision,
                decision_file,
                superseded,
            )
            persisted_ids_by_file.setdefault(cache_key, set()).add(decision_id)

        if is_source_contract_status:
            if row.get("status") != "verified":
                problems.append(f"{pair[0]}::{pair[1]} 源契约定案字段必须为 verified")
                row_valid = False
            latest = source_entries[-1]
            metadata_change = latest.get("metadata_change")
            after = metadata_change.get("after") if isinstance(metadata_change, dict) else None
            current_metadata = {key: row.get(key, "") for key in ("canonical", "meaning", "unit")}
            if after != current_metadata:
                problems.append(f"{pair[0]}::{pair[1]} 最新源契约元数据与注册表不一致")
                row_valid = False
            status_evidence = row.get("status_evidence")
            if not isinstance(status_evidence, dict):
                problems.append(f"{pair[0]}::{pair[1]} 缺少源契约 status_evidence")
                row_valid = False
            else:
                for key in ("adjudication_ids", "source_contract_adjudication_ids"):
                    values = status_evidence.get(key)
                    if not isinstance(values, list) or any(
                        item.get("id") not in values
                        for item in source_entries
                        if isinstance(item.get("id"), str)
                    ):
                        problems.append(f"{pair[0]}::{pair[1]} status_evidence.{key} 不完整")
                        row_valid = False
        if not row_valid:
            invalid_pairs.add(pair)

        if row_valid and is_source_contract_status:
            if pair not in (base_pairs | declared_pairs):
                declared.add(pair)

    for cache_key, document in decision_cache.items():
        if not isinstance(document, dict):
            continue
        relative_path = str(Path(cache_key).relative_to(verification_root)).replace(os.sep, "/")
        expected_ids = _source_contract_document_ids(document, relative_path, problems)
        persisted_ids = persisted_ids_by_file.get(cache_key, set())
        if expected_ids is not None and expected_ids != persisted_ids:
            missing = sorted(expected_ids - persisted_ids)
            extra = sorted(persisted_ids - expected_ids)
            problems.append(
                f"源契约决策文件与注册表历史覆盖不一致 {relative_path}: "
                f"缺少 {missing[:5]}，多出 {extra[:5]}"
            )
            invalid_pairs.update(
                entry[0] for entry in decision_rows_by_file.get(cache_key, {}).values()
            )
            continue

        file_rows = decision_rows_by_file.get(cache_key, {})
        if expected_ids is None or set(file_rows) != expected_ids:
            invalid_pairs.update(entry[0] for entry in file_rows.values())
            continue
        file_rows = decision_rows_by_file.get(cache_key, {})
        superseded_rows = {
            decision_id: entry for decision_id, entry in file_rows.items() if entry[5]
        }
        active_file_rows = {
            decision_id: entry for decision_id, entry in file_rows.items() if not entry[5]
        }
        for decision_id, (
            pair,
            _,
            adjudication,
            decision,
            decision_file,
            _,
        ) in superseded_rows.items():
            if not _source_contract_history_matches_decision(
                adjudication, decision, document, decision_file
            ):
                problems.append(
                    f"{pair[0]}::{pair[1]} 已被来源内实证承接的源契约历史与决策文件不一致: "
                    f"{decision_id}"
                )
                invalid_pairs.add(pair)
        if not active_file_rows:
            continue

        # Reset only the rows touched by this decision file. The adjudication
        # function makes its own full copy before modifying the registry.
        replay_registry = dict(reg)
        active_targets = {entry[0] for entry in active_file_rows.values()}
        replay_registry["source_fields"] = [
            copy.deepcopy(row) if (row["source"], row["code"]) in active_targets else row
            for row in fra.source_field_records(reg)
        ]
        replay_rows = {
            (item["source"], item["code"]): item
            for item in fra.source_field_records(replay_registry)
        }
        reset_failed = False
        for decision_id, (pair, _, _, decision, _, _) in active_file_rows.items():
            if decision.get("action") == "register_source_contract_field":
                # Reconstruct the pre-adjudication state: this action exists
                # specifically because the exact runtime identity was absent.
                source_field_list = replay_registry.get("source_fields")
                if not isinstance(source_field_list, list):
                    problems.append("源契约路径登记无法重建前置 source_fields")
                    invalid_pairs.add(pair)
                    reset_failed = True
                    continue
                remaining = [
                    item
                    for item in source_field_list
                    if not (
                        isinstance(item, dict)
                        and item.get("source") == pair[0]
                        and item.get("code") == pair[1]
                    )
                ]
                if len(remaining) != len(source_field_list) - 1:
                    problems.append(f"{pair[0]}::{pair[1]} 新路徑登記無法重建唯一的缺失前置身份")
                    invalid_pairs.add(pair)
                    reset_failed = True
                    continue
                replay_registry["source_fields"] = remaining
                continue
            replay_row = replay_rows.get(pair)
            previous = decision.get("previous")
            if replay_row is None or not isinstance(previous, dict):
                problems.append(f"{pair[0]}::{pair[1]} 无法重建源契约定案的前置字段状态")
                invalid_pairs.add(pair)
                reset_failed = True
                continue
            replay_row.update(
                {
                    "status": decision.get("previous_status"),
                    "status_resolution": decision.get("previous_status_resolution"),
                    "canonical": previous.get("canonical", ""),
                    "meaning": previous.get("meaning", ""),
                    "unit": previous.get("unit", ""),
                }
            )
            previous_attribute_conflicts = decision.get("previous_attribute_conflicts")
            if previous_attribute_conflicts is not None:
                # Rebuild the exact pre-decision state. Metadata corrections may
                # clear active conflicts after preserving them in adjudication
                # history, so replay must restore the recorded snapshot first.
                replay_row["attribute_conflicts"] = copy.deepcopy(previous_attribute_conflicts)
            replay_row["adjudications"] = [
                item
                for item in replay_row.get("adjudications", [])
                if not isinstance(item, dict) or item.get("id") != decision_id
            ]
            replay_row["reference_evidence"] = [
                item
                for item in replay_row.get("reference_evidence", [])
                if not isinstance(item, dict) or item.get("adjudication_id") != decision_id
            ]
            status_evidence = replay_row.get("status_evidence")
            if isinstance(status_evidence, dict):
                for key in ("adjudication_ids", "source_contract_adjudication_ids"):
                    values = status_evidence.get(key)
                    if isinstance(values, list):
                        status_evidence[key] = [value for value in values if value != decision_id]
        if reset_failed:
            continue

        decision_file = next(iter(active_file_rows.values()))[4]
        replay_document = dict(document)
        replay_document["decisions"] = [
            decision
            for decision in document.get("decisions", [])
            if isinstance(decision, dict) and decision.get("id") in active_file_rows
        ]
        try:
            replayed_registry, _ = aca.apply_source_contract_adjudications(
                replay_registry, replay_document, decision_file
            )
        except (KeyError, TypeError, ValueError) as exc:
            problems.append(f"源契约定案批次重放失败 {relative_path}: {exc}")
            invalid_pairs.update(entry[0] for entry in active_file_rows.values())
            continue

        replayed_rows = {
            (item["source"], item["code"]): item
            for item in fra.source_field_records(replayed_registry)
        }
        for decision_id, (pair, row, adjudication, decision, _, _) in active_file_rows.items():
            replayed_row = replayed_rows.get(pair, {})
            expected_adjudications = [
                item
                for item in replayed_row.get("adjudications", [])
                if isinstance(item, dict) and item.get("id") == decision_id
            ]
            persisted_adjudications = [
                item
                for item in row.get("adjudications", [])
                if isinstance(item, dict) and item.get("id") == decision_id
            ]
            if (
                len(expected_adjudications) != 1
                or persisted_adjudications != expected_adjudications
            ):
                problems.append(
                    f"{pair[0]}::{pair[1]} 注册表定案记录与决策文件不一致: {decision_id}"
                )
                invalid_pairs.add(pair)
            replayed_refs = [
                item
                for item in replayed_row.get("reference_evidence", [])
                if isinstance(item, dict) and item.get("adjudication_id") == decision_id
            ]
            persisted_refs = [
                item
                for item in row.get("reference_evidence", [])
                if isinstance(item, dict) and item.get("adjudication_id") == decision_id
            ]
            if len(replayed_refs) != 1 or persisted_refs != replayed_refs:
                problems.append(f"{pair[0]}::{pair[1]} 注册表源契约引用证据不一致: {decision_id}")
                invalid_pairs.add(pair)
            if decision.get("action") == "reconcile_source_contract_matrix":
                removals = decision.get("matrix_projection_removals")
                if not isinstance(removals, list) or not removals:
                    problems.append(f"{decision_id} 缺少来源契约矩阵投影移除清单")
                    invalid_pairs.add(pair)
                    continue
                seen_removals: set[tuple[str, str]] = set()
                row_removals: list[tuple[str, str]] = []
                for removal in removals:
                    if not isinstance(removal, dict):
                        problems.append(f"{decision_id} 矩阵投影移除项格式无效")
                        invalid_pairs.add(pair)
                        continue
                    canonical = removal.get("canonical")
                    display_source = removal.get("source")
                    if (
                        not isinstance(canonical, str)
                        or not canonical
                        or not isinstance(display_source, str)
                        or not display_source
                    ):
                        problems.append(f"{decision_id} 矩阵投影移除项缺少规范名或来源")
                        invalid_pairs.add(pair)
                        continue
                    removal_pair = (canonical, display_source)
                    retired = rows.get((pair[0], canonical))
                    snapshot = (
                        retired.get("superseded_status_evidence")
                        if isinstance(retired, dict)
                        else None
                    )
                    evidence = (
                        retired.get("adjudication_evidence") if isinstance(retired, dict) else None
                    )
                    if (
                        display_source != _normalize_matrix_source(pair[0])
                        or removal_pair in seen_removals
                        or not isinstance(retired, dict)
                        or retired.get("status") != "disproved"
                        or retired.get("status_resolution") != "retired_legacy_path"
                        or not isinstance(snapshot, dict)
                        or snapshot.get("source") != pair[0]
                        or snapshot.get("code") != canonical
                        or not isinstance(evidence, dict)
                        or evidence.get("decision") != "disproved"
                        or any(
                            row.get("source") == pair[0]
                            and row.get("canonical") == canonical
                            and row.get("status") != "disproved"
                            for row in rows.values()
                        )
                    ):
                        problems.append(
                            f"{decision_id} 矩阵移除项未对应已审计退役路径: "
                            f"{pair[0]}::{canonical}"
                        )
                        invalid_pairs.add(pair)
                        continue
                    seen_removals.add(removal_pair)
                    row_removals.append((canonical, display_source))
                if pair not in invalid_pairs:
                    for canonical, display_source in row_removals:
                        matrix_removals.setdefault(canonical, set()).add(display_source)
            elif decision.get("matrix_projection_removals"):
                problems.append(f"{decision_id} 未授权 source-contract action 声明矩阵移除")
                invalid_pairs.add(pair)

    declared.difference_update(invalid_pairs)
    matrix_addenda.clear()
    # Native source paths already in the historical baseline can still introduce
    # a verified adapter label that the legacy matrix does not contain.
    registry_matrix = reg.get("field_matrix", {})
    for pair, row in rows.items():
        if (
            pair in invalid_pairs
            or pair in declared_pairs
            or row.get("status_resolution") != "verified_by_source_contract"
        ):
            continue
        canonical = row.get("canonical")
        registry_sources = (
            registry_matrix.get(canonical, []) if isinstance(registry_matrix, dict) else []
        )
        matrix_source = _normalize_matrix_source(pair[0])
        registry_matrix_sources = (
            {
                _normalize_matrix_source(source)
                for source in registry_sources
                if isinstance(source, str)
            }
            if isinstance(registry_sources, list)
            else set()
        )
        baseline_matrix_sources = {
            _normalize_matrix_source(source) for source in baseline_matrix.get(canonical, set())
        }
        if (
            isinstance(canonical, str)
            and canonical
            and matrix_source in registry_matrix_sources
            and matrix_source not in baseline_matrix_sources
        ):
            matrix_addenda.setdefault(canonical, set()).add(pair[0])

    return declared, matrix_addenda, matrix_removals, problems


def _source_contract_entry_superseded_by_empirical(
    row: dict, history: list, history_index: int, adjudication: dict
) -> bool:
    """Recognize contract history retained beneath a later active empirical decision."""
    status_evidence = row.get("status_evidence")
    active_ids = (
        set(status_evidence.get("adjudication_ids", []))
        if isinstance(status_evidence, dict)
        and isinstance(status_evidence.get("adjudication_ids"), list)
        else set()
    )
    if (
        row.get("status") != "verified"
        or row.get("status_resolution") != "verified_by_empirical_addendum"
        or not isinstance(status_evidence, dict)
        or status_evidence.get("evidence_basis") != "empirical_source_field_semantics"
        or status_evidence.get("evidence_level") != "E3"
        or not isinstance(adjudication.get("id"), str)
    ):
        return False
    empirical_actions = {
        "verify_empirical_source_semantics",
        "revise_empirical_source_semantics",
    }
    return any(
        isinstance(item, dict)
        and item.get("id") in active_ids
        and item.get("action") in empirical_actions
        and item.get("status") == "verified"
        and item.get("evidence_basis") == "empirical_source_field_semantics"
        for item in history[history_index + 1 :]
    )


def _source_contract_history_matches_decision(
    adjudication: dict, decision: dict, document: dict, decision_file: str
) -> bool:
    """Validate preserved contract history without replaying an obsolete precondition."""
    try:
        previous = aca._metadata_snapshot(decision.get("previous"), "decision.previous")
        source_contract = aca._validate_source_contract(
            decision.get("source_contract"), "decision.source_contract"
        )
        after = {key: decision.get(key, "") for key in ("canonical", "meaning", "unit")}
        metadata_correction = aca._validate_source_contract_metadata_correction(
            decision.get("metadata_correction"), previous, after
        )
    except (KeyError, TypeError, ValueError):
        return False
    same_source_alias = decision.get("same_source_alias")
    if isinstance(same_source_alias, dict):
        same_source_alias = dict(same_source_alias)
        alias_evidence_path = same_source_alias.get("evidence_path")
        if isinstance(alias_evidence_path, str):
            alias_evidence_path = alias_evidence_path.strip().replace("\\", "/")
            verification_prefix = "docs/field_verification/"
            if alias_evidence_path.startswith(verification_prefix):
                alias_evidence_path = alias_evidence_path[len(verification_prefix) :]
            same_source_alias["evidence_path"] = alias_evidence_path
    expected = {
        "id": decision.get("id"),
        "action": decision.get("action"),
        "status": "verified",
        "reviewer": document.get("reviewer"),
        "reviewed_on": document.get("reviewed_on"),
        "decision_file": decision_file,
        "evidence_basis": "authoritative_source_contract",
        "previous_status": decision.get("previous_status"),
        "status_resolution_change": {
            "before": decision.get("previous_status_resolution"),
            "after": "verified_by_source_contract",
        },
        "metadata_change": {"before": previous, "after": after},
        "rationale": decision.get("rationale"),
        "source_contract": source_contract,
    }
    for optional_key in (
        "same_source_alias",
        "metadata_correction",
        "resolved_attribute_conflicts",
    ):
        if optional_key == "resolved_attribute_conflicts":
            value = decision.get("previous_attribute_conflicts")
        elif optional_key == "metadata_correction":
            value = metadata_correction
        elif optional_key == "same_source_alias":
            # Source-contract applications persist evidence paths relative to
            # VERIFY_DIR, while older decision files may spell the same path
            # from the repository root. Compare their normalized identities.
            value = same_source_alias
        else:
            value = decision.get(optional_key)
        if value is not None:
            expected[optional_key] = value
    return adjudication == expected


def _source_contract_document_ids(
    document: dict, decision_file: str, problems: list[str]
) -> set[str] | None:
    if document.get("schema_version") != 1 or document.get("evidence_basis") != "source_contract":
        problems.append(f"源契约决策文件 schema/evidence_basis 无效: {decision_file}")
        return None
    decisions = document.get("decisions")
    if not isinstance(decisions, list) or not decisions:
        problems.append(f"源契约决策文件 decisions 必须为非空数组: {decision_file}")
        return None
    ids: set[str] = set()
    targets: set[tuple[str, str]] = set()
    for item in decisions:
        if not isinstance(item, dict):
            problems.append(f"源契约决策文件包含非对象定案: {decision_file}")
            return None
        decision_id = item.get("id")
        target = item.get("target")
        if not isinstance(decision_id, str) or not decision_id or decision_id in ids:
            problems.append(f"源契约决策文件 id 缺失或重复: {decision_file}")
            return None
        if (
            not isinstance(target, dict)
            or not isinstance(target.get("source"), str)
            or not target.get("source")
            or not isinstance(target.get("code"), str)
            or not target.get("code")
        ):
            problems.append(f"源契约决策文件目标身份无效: {decision_file}#{decision_id}")
            return None
        identity = (target["source"], target["code"])
        if identity in targets:
            problems.append(f"源契约决策文件重复目标: {decision_file} {identity}")
            return None
        ids.add(decision_id)
        targets.add(identity)
    return ids


def _validate_adjudicated_row(
    pair: tuple[str, str],
    row: dict,
    verification_root: Path,
    decision_cache: dict[str, dict[str, Any] | None],
    seen_ids: set[str],
    problems: list[str],
) -> bool:
    if row.get("status") != "verified":
        problems.append(f"{pair[0]}::{pair[1]} 人工定案补录必须为 verified")
        return False
    adjudications = row.get("adjudications")
    if not isinstance(adjudications, list) or not adjudications:
        problems.append(f"{pair[0]}::{pair[1]} 缺少持久化人工定案记录")
        return False

    row_valid = True
    has_verified_decision = False
    for adjudication in adjudications:
        if not isinstance(adjudication, dict):
            problems.append(f"{pair[0]}::{pair[1]} 人工定案记录必须为对象")
            row_valid = False
            continue
        if adjudication.get("action") != "verify" or adjudication.get("status") != "verified":
            continue
        has_verified_decision = True
        if not _validate_adjudication_record(
            pair, row, adjudication, verification_root, decision_cache, seen_ids, problems
        ):
            row_valid = False
    if not has_verified_decision:
        problems.append(f"{pair[0]}::{pair[1]} 缺少 verify 定案")
        row_valid = False
    return row_valid


def _validate_adjudication_record(
    pair: tuple[str, str],
    row: dict,
    adjudication: dict,
    verification_root: Path,
    decision_cache: dict[str, dict[str, Any] | None],
    seen_ids: set[str],
    problems: list[str],
) -> bool:
    identity = _resolve_adjudication_files(
        pair, adjudication, verification_root, seen_ids, problems
    )
    if identity is None:
        return False
    decision_id, decision_path, report_file = identity
    plan = _load_adjudication_plan(pair, decision_id, decision_path, decision_cache, problems)
    if plan is None:
        return False
    if isinstance(plan.get("findings"), list) and not isinstance(plan.get("decisions"), list):
        return _validate_legacy_field_semantics_adjudication(
            pair,
            row,
            adjudication,
            decision_id,
            report_file,
            plan,
            verification_root,
            problems,
        )
    candidate = _match_adjudication_plan(
        pair, adjudication, decision_id, report_file, plan, problems
    )
    if candidate is None:
        return False
    return _validate_adjudication_evidence(
        pair, row, adjudication, decision_id, candidate, problems
    )


def _validate_legacy_field_semantics_adjudication(
    pair: tuple[str, str],
    row: dict,
    adjudication: dict,
    decision_id: str,
    report_file: str,
    plan: dict[str, Any],
    verification_root: Path,
    problems: list[str],
) -> bool:
    """Validate the retained 2026-11-06 TDX semantic-evidence document format."""
    evidence = adjudication.get("evidence")
    candidate = adjudication.get("candidate")
    if (
        plan.get("schema_version") != 1
        or plan.get("source") != pair[0]
        or plan.get("review_date") != adjudication.get("reviewed_on")
        or adjudication.get("id") != decision_id
        or adjudication.get("status") != "verified"
        or adjudication.get("level") != "E3"
        or not isinstance(evidence, dict)
        or not isinstance(candidate, dict)
    ):
        problems.append(f"{pair[0]}::{pair[1]} 旧格式字段语义裁决元数据不一致: {decision_id}")
        return False

    root_adjudication = plan.get("adjudication")
    scope = plan.get("scope")
    candidate_report = plan.get("candidate_report")
    if (
        not isinstance(root_adjudication, dict)
        or root_adjudication.get("source_semantics") != "verified"
        or root_adjudication.get("cross_source_same_day_mapping") != "not_adjudicated"
        or root_adjudication.get("mapping_rows_added") != 0
        or not isinstance(scope, dict)
        or scope.get("tdx_source_date_status") != "date_unconfirmed"
        or evidence.get("tdx_source_date_status") != "date_unconfirmed"
        or evidence.get("same_day_mapping_adjudicated") is not False
    ):
        problems.append(f"{pair[0]}::{pair[1]} 旧格式字段语义裁决越过日期/映射边界: {decision_id}")
        return False

    findings = [
        item
        for item in plan["findings"]
        if isinstance(item, dict) and item.get("identity") == f"{pair[0]}::{pair[1]}"
    ]
    if len(findings) != 1:
        problems.append(f"{pair[0]}::{pair[1]} 旧格式字段证据未唯一匹配身份: {decision_id}")
        return False
    finding = findings[0]
    runtime_path = finding.get("runtime_path")
    if (
        not isinstance(runtime_path, str)
        or runtime_path.rsplit(".", 1)[-1] != pair[1]
        or candidate.get("left") != runtime_path
        or any(row.get(key, "") != finding.get(key, "") for key in ("canonical", "meaning", "unit"))
    ):
        problems.append(f"{pair[0]}::{pair[1]} 旧格式路径或语义与注册表不一致: {decision_id}")
        return False

    n_days = evidence.get("n_days")
    n_pairs = evidence.get("n_pairs_per_independent_anchor")
    hit = evidence.get("overall_hit_per_independent_anchor")
    distinct_days = evidence.get("distinct_days")
    accepted_ids = evidence.get("candidate_ids")
    duplicate_ids = evidence.get("duplicate_candidate_ids")
    candidate_evidence = finding.get("candidate_evidence")
    summary = finding.get("evidence_summary")
    if (
        type(n_days) is not int
        or n_days < 1
        or type(n_pairs) is not int
        or n_pairs < 1
        or hit != 1.0
        or not isinstance(distinct_days, list)
        or len(distinct_days) != n_days
        or not isinstance(accepted_ids, list)
        or not accepted_ids
        or not all(isinstance(item, str) and item for item in accepted_ids)
        or not isinstance(duplicate_ids, list)
        or not all(isinstance(item, str) and item for item in duplicate_ids)
        or not isinstance(candidate_evidence, list)
        or not isinstance(summary, dict)
    ):
        problems.append(f"{pair[0]}::{pair[1]} 旧格式逐日样本统计不完整: {decision_id}")
        return False

    accepted = [
        item
        for item in candidate_evidence
        if isinstance(item, dict) and item.get("disposition") == "accepted_for_adjudication"
    ]
    duplicates = [
        item
        for item in candidate_evidence
        if isinstance(item, dict) and item.get("disposition") == "duplicate_grouped"
    ]
    accepted_by_id = {item.get("candidate_id"): item for item in accepted}
    duplicate_by_id = {item.get("candidate_id"): item for item in duplicates}
    supporting_pairs_raw = candidate.get("supporting_pairs")
    if (
        len(accepted_by_id) != len(accepted)
        or len(duplicate_by_id) != len(duplicates)
        or len(accepted_ids) != len(set(accepted_ids))
        or len(duplicate_ids) != len(set(duplicate_ids))
        or set(accepted_ids) != set(accepted_by_id)
        or set(duplicate_ids) != set(duplicate_by_id)
        or not isinstance(supporting_pairs_raw, list)
        or len(supporting_pairs_raw) != len(accepted)
    ):
        problems.append(f"{pair[0]}::{pair[1]} 旧格式候选 ID/重复锚清单不一致: {decision_id}")
        return False

    supporting_pairs = {
        (item.get("left"), item.get("right"))
        for item in supporting_pairs_raw
        if isinstance(item, dict)
    }
    accepted_pairs = set()
    for item in accepted:
        candidate_id = item.get("candidate_id")
        anchor = item.get("right")
        candidate_days = item.get("distinct_days")
        if (
            item.get("left") != runtime_path
            or not isinstance(anchor, str)
            or item.get("anchor_basis") != "independent_source"
            or item.get("source_independence_confirmed") is not True
            or item.get("left_date_status") != "date_unconfirmed"
            or item.get("right_date_status") != "source_date_confirmed"
            or item.get("n_pairs") != n_pairs
            or item.get("n_days") != n_days
            or item.get("overall_hit") != hit
            or candidate_days != distinct_days
        ):
            problems.append(
                f"{pair[0]}::{pair[1]} 旧格式独立锚样本与裁定统计不一致: {candidate_id}"
            )
            return False
        accepted_pairs.add((item.get("left"), anchor))
    if accepted_pairs != supporting_pairs:
        problems.append(f"{pair[0]}::{pair[1]} 旧格式支持候选与独立锚证据不一致: {decision_id}")
        return False

    anchor_sources = summary.get("independent_anchor_sources")
    anchor_source_aliases = {"sina": "新浪(hq.sinajs)", "tencent": "腾讯(qt.gtimg)"}
    accepted_anchor_sources: set[str] = set()
    for _, anchor in accepted_pairs:
        prefix = anchor.split("[", 1)[0] if isinstance(anchor, str) else ""
        normalized = anchor_source_aliases.get(prefix)
        if normalized is None:
            accepted_anchor_sources.clear()
            break
        accepted_anchor_sources.add(normalized)
    if (
        not isinstance(anchor_sources, list)
        or not all(isinstance(item, str) and item for item in anchor_sources)
        or len(set(anchor_sources)) != len(accepted)
        or accepted_anchor_sources != set(anchor_sources)
        or summary.get("each_source_pairs") != n_pairs
        or summary.get("distinct_dates") != n_days
        or summary.get("exact_pairs_per_anchor") != n_pairs
        or summary.get("temporal_alignment") != "date_unconfirmed"
        or summary.get("decision_scope")
        != "source field semantics only; no cross-source mapping row"
    ):
        problems.append(f"{pair[0]}::{pair[1]} 旧格式独立来源摘要不一致: {decision_id}")
        return False

    if (
        not isinstance(candidate_report, dict)
        or candidate_report.get("path") != report_file
        or not isinstance(candidate_report.get("uncompressed_sha256"), str)
        or not re.fullmatch(r"[0-9a-f]{64}", candidate_report["uncompressed_sha256"])
    ):
        problems.append(f"{pair[0]}::{pair[1]} 旧格式碰撞报告路径或 SHA-256 无效: {decision_id}")
        return False
    report_path = _safe_repo_path(verification_root, report_file)
    if report_path is None or not report_path.is_file():
        problems.append(f"{pair[0]}::{pair[1]} 旧格式碰撞报告不存在或越界: {report_file}")
        return False
    try:
        stat = report_path.stat()
        report_digest = _uncompressed_report_sha256(report_path, stat.st_mtime_ns, stat.st_size)
    except (OSError, EOFError, gzip.BadGzipFile) as exc:
        problems.append(f"{pair[0]}::{pair[1]} 旧格式碰撞报告无法校验: {exc}")
        return False
    if report_digest != candidate_report["uncompressed_sha256"]:
        problems.append(f"{pair[0]}::{pair[1]} 旧格式碰撞报告 SHA-256 不一致: {report_file}")
        return False

    external = adjudication.get("external_evidence")
    public_docs = plan.get("public_documentation")
    public_urls = (
        {
            item.get("url")
            for item in public_docs
            if isinstance(item, dict) and isinstance(item.get("url"), str)
        }
        if isinstance(public_docs, list)
        else set()
    )
    if (
        not isinstance(external, list)
        or not external
        or not all(isinstance(item, str) and item for item in external)
        or not set(external) <= public_urls
    ):
        problems.append(f"{pair[0]}::{pair[1]} 旧格式公开证据引用与文档不一致: {decision_id}")
        return False
    return True


@lru_cache(maxsize=16)
def _uncompressed_report_sha256(path: Path, mtime_ns: int, size: int) -> str:
    del mtime_ns, size  # Included in the cache key to invalidate changed report files.
    digest = hashlib.sha256()
    opener = gzip.open if path.suffix.lower() == ".gz" else open
    with opener(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _read_report_text(path: Path) -> str:
    opener = gzip.open if path.suffix.lower() == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as handle:
        return handle.read()


def _resolve_adjudication_files(
    pair: tuple[str, str],
    adjudication: dict,
    verification_root: Path,
    seen_ids: set[str],
    problems: list[str],
) -> tuple[str, Path, str] | None:
    decision_id = adjudication.get("id")
    if not isinstance(decision_id, str) or not decision_id:
        problems.append(f"{pair[0]}::{pair[1]} 人工定案缺少 id")
        return None
    if decision_id in seen_ids:
        problems.append(f"人工定案 id 重复: {decision_id}")
        return None
    seen_ids.add(decision_id)
    decision_file, report_file = adjudication.get("decision_file"), adjudication.get("report")
    if not isinstance(decision_file, str) or not decision_file or not isinstance(report_file, str):
        problems.append(f"{pair[0]}::{pair[1]} 人工定案缺少决策文件或报告路径")
        return None
    decision_path = _safe_repo_path(verification_root, decision_file)
    report_path = _safe_repo_path(verification_root, report_file)
    if decision_path is None or not decision_path.is_file():
        problems.append(f"{pair[0]}::{pair[1]} 决策文件不存在或越界: {decision_file}")
        return None
    if report_path is None:
        problems.append(f"{pair[0]}::{pair[1]} 定案报告路径越界: {report_file}")
        return None
    # Full collision JSON reports are local, ignored artifacts; the persisted decision carries
    # the candidate, target identity, and sample statistics needed by the repository gate.
    return decision_id, decision_path, report_file


def _load_adjudication_plan(
    pair: tuple[str, str],
    decision_id: str,
    decision_path: Path,
    decision_cache: dict[str, dict[str, Any] | None],
    problems: list[str],
) -> dict[str, Any] | None:
    decision_key = str(decision_path)
    if decision_key not in decision_cache:
        try:
            with io.open(decision_path, encoding="utf-8") as handle:
                loaded = json.load(handle)
            decision_cache[decision_key] = loaded if isinstance(loaded, dict) else None
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            problems.append(f"{pair[0]}::{pair[1]} 决策文件无法读取: {exc}")
            decision_cache[decision_key] = None
    plan = decision_cache[decision_key]
    if plan is None:
        problems.append(f"{pair[0]}::{pair[1]} 人工定案文件无效: {decision_id}")
    return plan


def _match_adjudication_plan(
    pair: tuple[str, str],
    adjudication: dict,
    decision_id: str,
    report_file: str,
    plan: dict[str, Any],
    problems: list[str],
) -> dict[str, Any] | None:
    decisions = plan.get("decisions")
    if not isinstance(decisions, list):
        problems.append(f"{pair[0]}::{pair[1]} 决策文件缺少 decisions 数组")
        return None
    matching = [
        item for item in decisions if isinstance(item, dict) and item.get("id") == decision_id
    ]
    if len(matching) != 1:
        problems.append(f"{pair[0]}::{pair[1]} 决策文件未唯一列出 {decision_id}")
        return None
    candidate = adjudication.get("candidate")
    decision = matching[0]
    expected_target = {"source": pair[0], "code": pair[1]}
    if (
        decision.get("action") != "verify"
        or decision.get("candidate") != candidate
        or plan.get("report") != report_file
        or plan.get("reviewed_on") != adjudication.get("reviewed_on")
        or decision.get("target") != expected_target
        or (
            adjudication.get("target") is not None and adjudication.get("target") != expected_target
        )
    ):
        problems.append(f"{pair[0]}::{pair[1]} 人工定案、目标身份与决策文件不一致: {decision_id}")
        return None
    if (
        not isinstance(candidate, dict)
        or not isinstance(candidate.get("left"), str)
        or not candidate["left"].strip()
        or not isinstance(candidate.get("right"), str)
        or not candidate["right"].strip()
    ):
        problems.append(f"{pair[0]}::{pair[1]} 人工定案未指向完整字段路径")
        return None
    return candidate


def _validate_adjudication_evidence(
    pair: tuple[str, str],
    row: dict,
    adjudication: dict,
    decision_id: str,
    candidate: dict[str, Any],
    problems: list[str],
) -> bool:
    evidence = adjudication.get("evidence")
    if (
        not isinstance(evidence, dict)
        or not isinstance(evidence.get("n_days"), int)
        or evidence.get("n_days", 0) < 1
        or not isinstance(evidence.get("n_pairs"), int)
        or evidence.get("n_pairs", 0) < 1
        or not isinstance(evidence.get("evidence_sources"), list)
        or not evidence["evidence_sources"]
    ):
        problems.append(f"{pair[0]}::{pair[1]} 人工定案缺少可复核的碰撞统计")
        return False
    references = row.get("reference_evidence")
    if not isinstance(references, list):
        problems.append(f"{pair[0]}::{pair[1]} source_fields 缺少定案引用: {decision_id}")
        return False
    matching = [
        item
        for item in references
        if isinstance(item, dict) and item.get("adjudication_id") == decision_id
    ]
    if len(matching) != 1 or matching[0].get("status") != "verified":
        problems.append(f"{pair[0]}::{pair[1]} source_fields 未引用定案状态: {decision_id}")
        return False
    reference = matching[0]
    if any(row.get(key, "") != reference.get(key, "") for key in ("canonical", "meaning", "unit")):
        problems.append(f"{pair[0]}::{pair[1]} 定案语义与 source_fields 不一致: {decision_id}")
        return False
    return bool(candidate)


def _validated_empirical_source_semantics_adjudications(
    reg: dict, source_records: list[dict]
) -> tuple[set[tuple[str, str]], dict[str, set[str]], dict[str, set[str]], list[str]]:
    """Validate active E3 semantics, including legacy Markdown decisions."""
    verification_root = Path(REPO_ROOT, "docs", "field_verification").resolve()
    rows = {(row["source"], row["code"]): row for row in source_records}
    decision_files: dict[str, tuple[Path, dict[str, Any]]] = {}
    declared: set[tuple[str, str]] = set()
    matrix_addenda: dict[str, set[str]] = {}
    matrix_removals: dict[str, set[str]] = {}
    problems: list[str] = []
    seen_ids: set[str] = set()

    def normalize_verification_path(value: object) -> str | None:
        if not isinstance(value, str) or not value.strip():
            return None
        normalized = value.strip().replace("\\", "/")
        prefix = "docs/field_verification/"
        if normalized.startswith(prefix):
            normalized = normalized[len(prefix) :]
        return normalized

    def matrix_source_label(source: str) -> str:
        # Registry keeps the adapter identity; the shared matrix presents its
        # underlying ELTDX source family, matching the reference document.
        return "TDX-eltdx" if source == "TDX-eltdx(适配层)" else source

    for pair, row in rows.items():
        history = row.get("adjudications", [])
        if not isinstance(history, list):
            continue
        empirical_history = [
            item
            for item in history
            if isinstance(item, dict)
            and item.get("action")
            in {
                "verify_empirical_source_semantics",
                "append_empirical_source_evidence",
                "revise_empirical_source_semantics",
                "empirical_semantic_adjudication",
            }
        ]
        status_evidence = row.get("status_evidence")
        active_empirical = (
            row.get("status") == "verified"
            and row.get("status_resolution") == "verified_by_empirical_addendum"
            and isinstance(status_evidence, dict)
            and status_evidence.get("evidence_basis") == "empirical_source_field_semantics"
            and status_evidence.get("evidence_level") == "E3"
        )
        if not active_empirical or not isinstance(status_evidence, dict):
            continue
        if not empirical_history:
            # Pre-workflow E3 rows are covered by source_field_addenda or the
            # existing adjudication validator. The replayable route applies to
            # records that explicitly carry this action.
            continue

        # Earlier E3 actions may have been superseded. The active status
        # evidence identifies the document that supports the current meaning.
        adjudication = empirical_history[-1]
        if adjudication.get("action") == "empirical_semantic_adjudication":
            legacy_evidence = adjudication.get("evidence")
            if (
                adjudication.get("status") != "verified"
                or adjudication.get("level") != "E3"
                or not isinstance(legacy_evidence, dict)
            ):
                problems.append(f"{pair[0]}::{pair[1]} 旧格式 E3 定案状态不完整")
                continue
            evidence_rel = normalize_verification_path(status_evidence.get("evidence_file"))
            if evidence_rel is None:
                problems.append(f"{pair[0]}::{pair[1]} 旧格式 E3 缺少活动证据路径")
                continue
            evidence_path = _safe_repo_path(verification_root, evidence_rel)
            supplemental_evidence_rel = normalize_verification_path(
                legacy_evidence.get("evidence_file")
            )
            supplemental_evidence_path = (
                _safe_repo_path(verification_root, supplemental_evidence_rel)
                if supplemental_evidence_rel is not None
                else None
            )
            report_rel = normalize_verification_path(adjudication.get("report"))
            report_path = (
                _safe_repo_path(verification_root, report_rel) if report_rel is not None else None
            )
            report_digest = legacy_evidence.get("report_sha256") or status_evidence.get(
                "report_sha256"
            )
            try:
                evidence_text = evidence_path.read_text(encoding="utf-8") if evidence_path else ""
                if (
                    supplemental_evidence_path is not None
                    and not supplemental_evidence_path.is_file()
                ):
                    raise OSError(
                        f"supplemental evidence does not exist: {supplemental_evidence_rel}"
                    )
                report_text = _read_report_text(report_path) if report_path else ""
            except (OSError, UnicodeDecodeError) as exc:
                problems.append(f"{pair[0]}::{pair[1]} 旧格式 E3 证据无法读取: {exc}")
                continue
            candidate_ids = adjudication.get("candidate_ids")
            if (
                evidence_path is None
                or report_path is None
                or not isinstance(report_digest, str)
                or (
                    isinstance(legacy_evidence.get("report_sha256"), str)
                    and legacy_evidence.get("report_sha256") != status_evidence.get("report_sha256")
                )
                or pair[1] not in evidence_text
                or (evidence_path.suffix.lower() == ".md" and "定案" not in evidence_text)
                or (
                    isinstance(candidate_ids, list)
                    and any(
                        not isinstance(candidate_id, str) or candidate_id not in report_text
                        for candidate_id in candidate_ids
                    )
                )
                or (
                    (not isinstance(candidate_ids, list) or not candidate_ids)
                    and pair[1] not in report_text
                )
            ):
                problems.append(f"{pair[0]}::{pair[1]} 旧格式 E3 报告哈希、候选或精确字段证据无效")
                continue
            canonical = row.get("canonical")
            if not isinstance(canonical, str) or not canonical:
                problems.append(f"{pair[0]}::{pair[1]} E3 已验证字段缺少 canonical")
                continue
            decision_id = adjudication.get("id")
            if not isinstance(decision_id, str) or not decision_id or decision_id in seen_ids:
                problems.append(f"{pair[0]}::{pair[1]} 旧格式 E3 决定 id 缺失或重复")
                continue
            seen_ids.add(decision_id)
            declared.add(pair)
            matrix_addenda.setdefault(canonical, set()).add(matrix_source_label(pair[0]))
            continue

        if (
            adjudication.get("status") != "verified"
            or adjudication.get("evidence_basis") != "empirical_source_field_semantics"
        ):
            problems.append(f"{pair[0]}::{pair[1]} E3 定案状态或证据基础不一致")
            continue
        if adjudication.get("evidence_level", "E3") != "E3":
            problems.append(f"{pair[0]}::{pair[1]} E3 定案证据等级不一致")
            continue
        metadata_change = adjudication.get("metadata_change")
        after = metadata_change.get("after") if isinstance(metadata_change, dict) else None
        if not isinstance(after, dict) or any(
            row.get(key, "") != after.get(key, "") for key in ("canonical", "meaning", "unit")
        ):
            problems.append(f"{pair[0]}::{pair[1]} E3 当前语义与注册表元数据不一致")
            continue

        decision_id = adjudication.get("id")
        if not isinstance(decision_id, str) or not decision_id:
            problems.append(f"{pair[0]}::{pair[1]} E3 定案缺少 id")
            continue
        if decision_id in seen_ids:
            problems.append(f"E3 来源内定案 id 重复: {decision_id}")
            continue
        seen_ids.add(decision_id)

        decision_reference = adjudication.get("decision_file")
        decision_rel = normalize_verification_path(decision_reference)
        if decision_rel is None:
            problems.append(f"{pair[0]}::{pair[1]} E3 定案缺少决策文件")
            continue
        decision_path = _safe_repo_path(verification_root, decision_rel)
        if decision_path is None or not decision_path.is_file():
            problems.append(f"{pair[0]}::{pair[1]} E3 决策文件不存在或越界: {decision_rel}")
            continue

        expected_evidence = normalize_verification_path(status_evidence.get("evidence_file"))
        adjudication_evidence = normalize_verification_path(adjudication.get("evidence_file"))
        if expected_evidence is None or (
            adjudication_evidence is not None and adjudication_evidence != expected_evidence
        ):
            problems.append(f"{pair[0]}::{pair[1]} E3 证据路径与当前状态快照不一致")
            continue
        evidence_path = _safe_repo_path(verification_root, expected_evidence)
        if evidence_path is None or not evidence_path.is_file():
            problems.append(f"{pair[0]}::{pair[1]} E3 证据文件不存在或越界: {expected_evidence}")
            continue

        if decision_path.suffix.lower() == ".json":
            key = decision_path.as_posix()
            cached = decision_files.get(key)
            if cached is None:
                try:
                    with decision_path.open(encoding="utf-8") as handle:
                        document = json.load(handle)
                except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
                    problems.append(f"E3 决策文件无法读取 {decision_rel}: {exc}")
                    continue
                if not isinstance(document, dict):
                    problems.append(f"E3 决策文件必须是对象: {decision_rel}")
                    continue
                cached = (decision_path, document)
                decision_files[key] = cached

            document = cached[1]
            decisions = document.get("decisions")
            matches = (
                [
                    item
                    for item in decisions or []
                    if isinstance(item, dict) and item.get("id") == decision_id
                ]
                if isinstance(decisions, list)
                else []
            )
            if len(matches) != 1:
                problems.append(f"{pair[0]}::{pair[1]} E3 决策文件未唯一包含 id {decision_id}")
                continue
            target = matches[0].get("target")
            if not isinstance(target, dict) or (target.get("source"), target.get("code")) != pair:
                problems.append(f"{pair[0]}::{pair[1]} E3 决策目标身份不一致: {decision_id}")
                continue
            document_evidence = normalize_verification_path(document.get("evidence_file"))
            adjudication_evidence_sha = adjudication.get("evidence_sha256")
            if (
                document_evidence != expected_evidence
                or not isinstance(adjudication_evidence_sha, str)
                or adjudication_evidence_sha != document.get("evidence_sha256")
                or adjudication_evidence_sha != status_evidence.get("evidence_sha256")
            ):
                problems.append(f"{pair[0]}::{pair[1]} E3 证据路径或 SHA-256 与决策文件不一致")
                continue
        else:
            # Earlier reviews used Markdown as their decision record. Preserve
            # those records while still requiring the exact field and a live
            # evidence path referenced by the active registry status.
            try:
                evidence_text = decision_path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError) as exc:
                problems.append(f"E3 Markdown 决策文件无法读取 {decision_rel}: {exc}")
                continue
            if f"`{pair[1]}`" not in evidence_text or "定案" not in evidence_text:
                problems.append(f"{pair[0]}::{pair[1]} E3 Markdown 决策未标明精确字段与定案")
                continue

        canonical = row.get("canonical")
        if not isinstance(canonical, str) or not canonical:
            problems.append(f"{pair[0]}::{pair[1]} E3 已验证字段缺少 canonical")
            continue
        declared.add(pair)
        matrix_addenda.setdefault(canonical, set()).add(matrix_source_label(pair[0]))

    for path, document in decision_files.values():
        decision_rel = path.relative_to(verification_root).as_posix()
        try:
            replayed, _ = aca.apply_empirical_source_semantics_adjudications(
                reg, document, decision_rel, repo_root=Path(REPO_ROOT)
            )
        except (OSError, TypeError, ValueError, KeyError) as exc:
            problems.append(f"E3 决策重放失败 {decision_rel}: {exc}")
            continue
        if not _registry_replay_matches_except_field_matrix(replayed, reg):
            problems.append(f"E3 决策重放会改动当前 registry 证据: {decision_rel}")
            continue
        decisions = document.get("decisions", [])
        for decision in decisions:
            if not isinstance(decision, dict):
                continue
            for removal in decision.get("matrix_projection_removals", []):
                if not isinstance(removal, dict):
                    continue
                canonical, source = removal.get("canonical"), removal.get("source")
                if isinstance(canonical, str) and isinstance(source, str):
                    matrix_removals.setdefault(canonical, set()).add(matrix_source_label(source))

    withdrawal_removals, withdrawal_problems = _validated_empirical_semantics_withdrawals(
        reg, source_records
    )
    for field, sources in withdrawal_removals.items():
        matrix_removals.setdefault(field, set()).update(sources)
    problems.extend(withdrawal_problems)
    return declared, matrix_addenda, matrix_removals, problems


def _validated_empirical_semantics_withdrawals(
    reg: dict, source_records: list[dict]
) -> tuple[dict[str, set[str]], list[str]]:
    """Replay reviewed semantic withdrawals that remove stale matrix aliases.

    A withdrawal is intentionally separate from active E3 decisions: its target
    may later be verified again, so the active-adjudication replay cannot by
    itself discover the historical matrix removal. The referenced correction
    report must prove the prior and restored states; a later verified E3 event
    may supersede that restored snapshot only when current status evidence names it.
    """
    verification_root = Path(REPO_ROOT, "docs", "field_verification").resolve()
    rows = {(row["source"], row["code"]): row for row in source_records}
    withdrawal_actions: dict[str, dict[tuple[str, str], dict[str, Any]]] = {}
    documents: dict[str, tuple[Path, dict[str, Any]]] = {}
    problems: list[str] = []

    def normalize_path(value: object) -> str | None:
        if not isinstance(value, str) or not value.strip():
            return None
        normalized = value.strip().replace("\\", "/")
        prefix = "docs/field_verification/"
        if normalized.startswith(prefix):
            normalized = normalized[len(prefix) :]
        return normalized

    for pair, row in rows.items():
        history = row.get("adjudications", [])
        if not isinstance(history, list):
            continue
        for action in history:
            if (
                not isinstance(action, dict)
                or action.get("action") != "withdraw_empirical_source_semantics"
            ):
                continue
            decision_rel = normalize_path(action.get("decision_file"))
            evidence_rel = normalize_path(action.get("evidence_file"))
            decision_path = (
                _safe_repo_path(verification_root, decision_rel) if decision_rel else None
            )
            evidence_path = (
                _safe_repo_path(verification_root, evidence_rel) if evidence_rel else None
            )
            digest = action.get("evidence_sha256")
            if (
                action.get("status") != "withdrawn"
                or not isinstance(action.get("id"), str)
                or not action.get("id")
                or decision_path is None
                or not decision_path.is_file()
                or evidence_path is None
                or not evidence_path.is_file()
                or not isinstance(digest, str)
                or digest not in text_file_sha256_candidates(evidence_path)
            ):
                problems.append(f"{pair[0]}::{pair[1]} 语义撤回记录路径、状态或证据哈希无效")
                continue
            key = str(decision_path)
            if key not in documents:
                try:
                    with decision_path.open(encoding="utf-8") as stream:
                        document = json.load(stream)
                except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
                    problems.append(f"语义撤回决策文件无法读取 {decision_rel}: {exc}")
                    continue
                if not isinstance(document, dict):
                    problems.append(f"语义撤回决策文件必须是对象: {decision_rel}")
                    continue
                documents[key] = (decision_path, document)
            actions_for_file = withdrawal_actions.setdefault(key, {})
            if pair in actions_for_file:
                problems.append(f"语义撤回目标重复引用: {pair[0]}::{pair[1]}")
                continue
            actions_for_file[pair] = action

    matrix_removals: dict[str, set[str]] = {}
    for key, (decision_path, document) in documents.items():
        restored_projections: set[tuple[str, str]] = set()
        decision_rel = decision_path.relative_to(verification_root).as_posix()
        report = document.get("report")
        report_rel = normalize_path(report.get("path")) if isinstance(report, dict) else None
        report_path = _safe_repo_path(verification_root, report_rel) if report_rel else None
        report_digest = report.get("sha256") if isinstance(report, dict) else None
        if (
            document.get("schema_version") != 1
            or not isinstance(report_digest, str)
            or report_path is None
            or not report_path.is_file()
            or report_digest not in text_file_sha256_candidates(report_path)
        ):
            problems.append(f"语义撤回决策报告路径或 SHA-256 无效: {decision_rel}")
            continue

        corrections = document.get("field_status_corrections")
        if not isinstance(corrections, list):
            problems.append(f"语义撤回缺少 field_status_corrections: {decision_rel}")
            continue
        actions_for_file = withdrawal_actions.get(key, {})
        correction_by_pair: dict[tuple[str, str], dict[str, Any]] = {}
        for correction in corrections:
            if not isinstance(correction, dict) or not isinstance(correction.get("identity"), str):
                problems.append(f"语义撤回字段快照格式无效: {decision_rel}")
                continue
            source, separator, code = correction["identity"].partition("::")
            pair = (source, code)
            previous_snapshot = correction.get("previous")
            if not separator or not source or not code or pair in correction_by_pair:
                problems.append(
                    f"语义撤回字段身份无效或重复: {decision_rel} {correction['identity']}"
                )
                continue
            if (
                not isinstance(previous_snapshot, dict)
                or (
                    previous_snapshot.get("source"),
                    previous_snapshot.get("code"),
                )
                != pair
            ):
                problems.append(
                    f"语义撤回字段旧状态身份不一致: {decision_rel} {correction['identity']}"
                )
                continue
            correction_by_pair[pair] = correction

        if set(correction_by_pair) != set(actions_for_file):
            missing = sorted(set(correction_by_pair) - set(actions_for_file))
            extra = sorted(set(actions_for_file) - set(correction_by_pair))
            problems.append(
                f"语义撤回文档与 registry 历史覆盖不一致 {decision_rel}: 缺少 {missing[:5]}，多出 {extra[:5]}"
            )
            continue

        for pair, correction in correction_by_pair.items():
            current_row = rows.get(pair)
            withdrawal_record = actions_for_file[pair]
            previous_snapshot = correction.get("previous")
            restored_status = correction.get("restored_status")
            restored_resolution = correction.get("restored_status_resolution")
            history = current_row.get("adjudications", []) if current_row else []
            history = history if isinstance(history, list) else []
            withdrawal_index = next(
                (
                    index
                    for index, item in enumerate(history)
                    if isinstance(item, dict) and item.get("id") == withdrawal_record.get("id")
                ),
                None,
            )
            status_evidence = current_row.get("status_evidence", {}) if current_row else {}
            status_evidence = status_evidence if isinstance(status_evidence, dict) else {}
            active_adjudication_ids = status_evidence.get("adjudication_ids", [])
            active_adjudication_ids = (
                active_adjudication_ids if isinstance(active_adjudication_ids, list) else []
            )
            later_verified_evidence = (
                withdrawal_index is not None
                and current_row is not None
                and current_row.get("status") == "verified"
                and current_row.get("status_resolution") == "verified_by_empirical_addendum"
                and any(
                    isinstance(item, dict)
                    and item.get("action")
                    in {
                        "verify_empirical_source_semantics",
                        "append_empirical_source_evidence",
                        "revise_empirical_source_semantics",
                        "empirical_semantic_adjudication",
                    }
                    and item.get("status") == "verified"
                    and item.get("id") in active_adjudication_ids
                    and item.get("evidence_file") == status_evidence.get("evidence_file")
                    and item.get("evidence_sha256") == status_evidence.get("evidence_sha256")
                    for item in history[withdrawal_index + 1 :]
                )
            )
            restored_snapshot_is_current = (
                current_row is not None
                and current_row.get("status") == restored_status
                and current_row.get("status_resolution") == restored_resolution
            )
            if (
                current_row is None
                or not isinstance(previous_snapshot, dict)
                or previous_snapshot.get("status") != "verified"
                or previous_snapshot.get("status_resolution") != "verified_by_empirical_addendum"
                or not isinstance(restored_status, str)
                or not isinstance(restored_resolution, str)
                or not (restored_snapshot_is_current or later_verified_evidence)
                or withdrawal_index is None
                or withdrawal_record.get("restored_status") != restored_status
                or withdrawal_record.get("restored_status_resolution") != restored_resolution
                or normalize_path(withdrawal_record.get("evidence_file")) != report_rel
                or withdrawal_record.get("evidence_sha256") != report_digest
            ):
                problems.append(f"语义撤回状态快照与 registry 不一致: {pair[0]}::{pair[1]}")
            elif later_verified_evidence and current_row is not None:
                # A later, independently validated decision may restore the same
                # projection. Keep the withdrawal history, but do not apply its
                # old removal to the newly supported canonical.
                canonical = current_row.get("canonical")
                if isinstance(canonical, str) and canonical:
                    restored_projections.add((pair[0], canonical))

        declared_removals = document.get("matrix_projection_removals", [])
        if not isinstance(declared_removals, list):
            problems.append(f"语义撤回矩阵删除项必须是数组: {decision_rel}")
            continue
        seen_removals: set[tuple[str, str]] = set()
        for removal in declared_removals:
            if not isinstance(removal, dict):
                problems.append(f"语义撤回矩阵删除项格式无效: {decision_rel}")
                continue
            canonical, source = removal.get("canonical"), removal.get("source")
            if not isinstance(canonical, str) or not isinstance(source, str):
                problems.append(f"语义撤回矩阵删除项来源或规范名无效: {removal!r}")
                continue
            matrix_pair = (source, canonical)
            if (
                not source
                or not canonical
                or matrix_pair in seen_removals
                or not any(
                    identity[0] == source
                    and correction.get("previous", {}).get("canonical") == canonical
                    for identity, correction in correction_by_pair.items()
                )
            ):
                problems.append(f"语义撤回矩阵删除项无对应的旧字段释义或重复: {removal!r}")
                continue
            seen_removals.add(matrix_pair)
            if matrix_pair not in restored_projections:
                matrix_removals.setdefault(canonical, set()).add(source)

    return matrix_removals, problems


def _validated_capture_path_addenda(
    reg: dict,
    source_records: list[dict],
    declared_pairs: set[tuple[str, str]],
    manifest: object | None = None,
    repo_root: Path | str = REPO_ROOT,
) -> tuple[set[tuple[str, str]], list[str]]:
    """Validate retained raw-capture root paths without asserting field semantics."""
    if manifest is None:
        try:
            with io.open(CAPTURE_PATH_MANIFEST, encoding="utf-8") as handle:
                manifest = json.load(handle)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            return set(), [f"采集路径补录清单无法读取: {exc}"]
    source_names: set[str] = set()
    for item in reg.get("sources", []):
        if isinstance(item, dict):
            name = item.get("name")
            if isinstance(name, str):
                source_names.add(name)
    return _validate_capture_path_manifest(
        manifest,
        source_records,
        source_names,
        declared_pairs,
        Path(repo_root),
        capture_retention.MIN_CAPTURE_DATE,
    )


def _validate_capture_path_manifest(
    manifest: object,
    source_records: list[dict],
    source_names: set[str],
    declared_pairs: set[tuple[str, str]],
    repo_root: Path,
    min_capture_date: date,
) -> tuple[set[tuple[str, str]], list[str]]:
    problems: list[str] = []
    entries = _capture_manifest_entries(manifest, problems)
    if entries is None:
        return set(), problems
    rows = {(row["source"], row["code"]): row for row in source_records}
    declared: set[tuple[str, str]] = set()
    root = repo_root.resolve()
    for index, entry in enumerate(entries):
        fields = _capture_path_entry_fields(entry, index, problems)
        if fields is None:
            continue
        source, code, evidence_file, capture_path = fields
        pair = (source, code)
        if (
            pair in declared
            or pair in declared_pairs
            or pair not in rows
            or source not in source_names
        ):
            problems.append(f"采集路径身份重复、已声明或 registry 无对应字段: {source}::{code}")
            continue
        row = rows[pair]
        if (
            row.get("status") != "verified"
            or row.get("status_resolution") != "registry_status_only_single_source"
            or any(str(row.get(key) or "").strip() for key in ("canonical", "meaning", "unit"))
            or row.get("reference_evidence")
        ):
            problems.append(f"{source}::{code} 采集路径补录只允许无语义声明的已观测根路径")
            continue
        if not _capture_path_matches_retention(
            source, code, evidence_file, capture_path, min_capture_date, problems
        ):
            continue
        if not _capture_path_sample_is_valid(root, source, code, evidence_file, problems):
            continue
        declared.add(pair)
    return declared, problems


def _capture_manifest_entries(manifest: object, problems: list[str]) -> list | None:
    if not isinstance(manifest, dict):
        problems.append("采集路径补录清单必须是 JSON 对象")
        return None
    if set(manifest) != {"schema_version", "purpose", "entries"}:
        problems.append("采集路径补录清单只允许 schema_version/purpose/entries")
        return None
    if manifest.get("schema_version") != 1 or type(manifest.get("schema_version")) is not int:
        problems.append("采集路径补录清单 schema_version 必须为 1")
        return None
    if not isinstance(manifest.get("purpose"), str) or not manifest["purpose"].strip():
        problems.append("采集路径补录清单缺少非空 purpose")
        return None
    entries = manifest.get("entries")
    if not isinstance(entries, list):
        problems.append("采集路径补录清单 entries 必须是数组")
        return None
    return entries


def _capture_path_entry_fields(
    entry: object, index: int, problems: list[str]
) -> tuple[str, str, str, str] | None:
    required = {"source", "code", "evidence_file", "capture_path"}
    if not isinstance(entry, dict) or set(entry) != required:
        problems.append(f"entries[{index}] 必须包含且仅包含 source/code/evidence_file/capture_path")
        return None
    fields = tuple(entry.get(key) for key in ("source", "code", "evidence_file", "capture_path"))
    if any(not isinstance(value, str) or not value.strip() for value in fields):
        problems.append(
            f"entries[{index}] 的 source/code/evidence_file/capture_path 必须为非空字符串"
        )
        return None
    return fields  # type: ignore[return-value]


def _capture_path_matches_retention(
    source: str,
    code: str,
    evidence_file: str,
    capture_path: str,
    min_capture_date: date,
    problems: list[str],
) -> bool:
    relative = Path(evidence_file)
    match = re.fullmatch(
        r"docs/field_verification/(\d{8})/raw_([A-Za-z0-9_]+)\.json",
        relative.as_posix(),
    )
    source_match = re.search(r"\(([^()]+)\)$", source)
    if not match or not source_match:
        problems.append(f"{source}::{code} 证据必须是按日期归档的源 raw JSON")
        return False
    try:
        capture_date = datetime.strptime(match.group(1), "%Y%m%d").date()
    except ValueError:
        problems.append(f"{source}::{code} evidence_file 日期无效: {evidence_file}")
        return False
    if capture_date < min_capture_date:
        problems.append(
            f"{source}::{code} 证据早于保留起始日 {min_capture_date.isoformat()}: {evidence_file}"
        )
        return False
    if match.group(2) != source_match.group(1) or capture_path != f"/{code}":
        problems.append(f"{source}::{code} 采集文件名或根路径与来源身份不匹配")
        return False
    return True


def _capture_path_sample_is_valid(
    root: Path, source: str, code: str, evidence_file: str, problems: list[str]
) -> bool:
    evidence_path = _safe_repo_path(root, Path(evidence_file).as_posix())
    if evidence_path is None or not evidence_path.is_file():
        problems.append(f"{source}::{code} 采集证据不存在或位于仓库外: {evidence_file}")
        return False
    try:
        with io.open(evidence_path, encoding="utf-8") as handle:
            payload = json.load(handle)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        problems.append(f"{source}::{code} raw JSON 无法读取: {exc}")
        return False
    value = payload.get(code) if isinstance(payload, dict) else None
    if value is None or (isinstance(value, dict) and "__error__" in value) or value == []:
        problems.append(f"{source}::{code} raw JSON 中没有有效的非空根路径")
        return False
    return True


def _validated_unverified_candidates(
    expected_pairs: set[tuple[str, str]],
    actual_pairs: set[tuple[str, str]],
    source_records: list[dict],
    unknown_fields_path: str = UNKNOWN_FIELDS,
) -> tuple[set[tuple[str, str]], list[str]]:
    """Separate unresolved inventory rows from verified baseline/addenda parity."""
    extras = actual_pairs - expected_pairs
    rows = {(row["source"], row["code"]): row for row in source_records}
    try:
        with io.open(unknown_fields_path, encoding="utf-8") as handle:
            queue_counts = _markdown_field_pair_counts(handle.read())
    except (OSError, UnicodeDecodeError) as exc:
        return set(), [f"未知字段队列无法读取: {exc}"]

    allowed_resolutions = {
        "registry_status_only_single_source",
        "aggregate_status_scope_unresolved",
        "source_scoped_reference_status",
        "status_missing",
        "historical_meaning_withdrawn_unresolved",
        "runtime_path_unregistered",
    }
    candidates: set[tuple[str, str]] = set()
    problems: list[str] = []
    for pair in extras:
        row = rows[pair]
        adjudications = row.get("adjudications")
        has_verified_decision = isinstance(adjudications, list) and any(
            isinstance(item, dict)
            and item.get("action") == "verify"
            and item.get("status") == "verified"
            for item in adjudications
        )
        if (
            has_verified_decision
            or row.get("status") not in {"unverified", "candidate"}
            or row.get("status_resolution") not in allowed_resolutions
        ):
            continue
        candidates.add(pair)
        count = queue_counts.get(pair, 0)
        if count != 1:
            problems.append(
                f"未验证候选 {pair[0]}::{pair[1]} 在 unknown_fields 中出现 {count} 次（应为 1 次）"
            )
    return candidates, problems


def _markdown_field_pair_counts(markdown: str) -> dict[tuple[str, str], int]:
    counts: dict[tuple[str, str], int] = {}
    for line in markdown.splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 2 or not cells[1].startswith("`") or not cells[1].endswith("`"):
            continue
        pair = (cells[0], cells[1][1:-1])
        counts[pair] = counts.get(pair, 0) + 1
    return counts


def _safe_repo_path(repo_root: Path, relative_path: str) -> Path | None:
    relative = Path(relative_path)
    if relative.is_absolute():
        return None
    root = repo_root.resolve()
    candidate = (root / relative).resolve()
    if candidate == root or not candidate.is_relative_to(root):
        return None
    return candidate


def check_field_matrix(
    reg: dict,
    addenda: dict | None = None,
    removals: dict | None = None,
    *,
    source_records: list[dict] | None = None,
    reviewed_removals: dict | None = None,
) -> list:
    """§零·B 投影 parity：registry.field_matrix 须与 gen_field_matrix.build_matrix_from_md 同构。

    历史投影可按已验证裁决显式增补或删除；删除项须存在于历史基线，且不得有活动源字段支持。
    """
    if "field_matrix" not in reg:
        return ["registry 缺少 field_matrix 投影（请重跑 extract_registry.py）"]
    fm = reg["field_matrix"]
    ns, _ = gm.build_matrix_from_md()
    base_sets = {key: set(value) for key, value in ns.items()}
    historical_sets = {key: set(value) for key, value in ns.items()}
    for field, sources in (addenda or {}).items():
        base_sets.setdefault(field, set()).update(sources)
    # Withdrawn projections can have originated in a prior E3 addendum rather
    # than the Markdown baseline. The caller supplies these only after replaying
    # the referenced withdrawal decisions and their evidence hashes.
    for field, sources in (reviewed_removals or {}).items():
        historical_sets.setdefault(field, set()).update(sources)
        base_sets.setdefault(field, set()).update(sources)
    problems = []

    active_pairs = {
        (row.get("canonical"), _normalize_matrix_source(row.get("source", "")))
        for row in (source_records or [])
        if isinstance(row, dict)
    }
    for field, sources in (removals or {}).items():
        if not isinstance(field, str) or not field or not isinstance(sources, (set, list, tuple)):
            problems.append("field_matrix 裁决删除项必须是 canonical -> source 集合")
            continue
        for source in sources:
            if not isinstance(source, str) or not source:
                problems.append(f"field_matrix 裁决删除项来源无效: {field!r}")
                continue
            if source not in historical_sets.get(field, set()):
                problems.append(f"field_matrix 裁决删除项不在历史基线: {field} <- {source}")
                continue
            if (field, _normalize_matrix_source(source)) in active_pairs:
                problems.append(f"field_matrix 裁决删除项仍有活动源字段支持: {field} <- {source}")
                continue
            current_sources = base_sets.get(field)
            if current_sources is None or source not in current_sources:
                problems.append(f"field_matrix 裁决删除项不存在于投影: {field} <- {source}")
                continue
            current_sources.remove(source)
            if not current_sources:
                del base_sets[field]
    base = {key: sorted(value) for key, value in base_sets.items()}

    def normalize_sources(sources: list[str] | set[str]) -> list[str]:
        # ELTDX adapter paths and the ELTDX source are one source family in
        # the field matrix; keep exact adapter identities in source_fields.
        normalized = {_normalize_matrix_source(source) for source in sources}
        return sorted(normalized)

    if set(fm) != set(base):
        problems.append(
            f"field_matrix 字段集 != 基线 {len(fm)} vs {len(base)}; "
            f"缺 {len(set(base) - set(fm))} 多 {len(set(fm) - set(base))}"
        )
    bad = []
    for k in set(fm) & set(base):
        if normalize_sources(fm[k]) != normalize_sources(base[k]):
            bad.append(k)
            if len(bad) >= 10:
                break
    if bad:
        problems.append(f"field_matrix 源集合不一致(抽样): {bad}")
    return problems


if __name__ == "__main__":
    sys.exit(main())
