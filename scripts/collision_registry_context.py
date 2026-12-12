"""Read-only registry and source-lineage context for collision analysis.

The caller supplies the registry path, lineage loader, and state-update callback so
the collision façade retains its path and monkeypatch compatibility contract.
"""

from __future__ import annotations

import json
import os
from collections import defaultdict

from scripts import field_registry_api as FRA
from scripts import source_lineage_api as SLA

_ZHB_RUNTIME_PATH_PREFIXES = {
    "ZHB-tdxstat": "stat",
    "ZHB-tdxstat2": "stat2",
    "ZHB-tipinfo": "tipinfo",
}

# tipinfo's main dictionary uses the original TDX column positions for these
# fields, while the capture adapter exposes named convenience keys. Keep the
# exact parser mappings here so verified source identities exclude their
# runtime aliases from cracking targets and semantic-review queues.
_ZHB_RUNTIME_FIELD_ALIASES = {
    ("ZHB-tipinfo", "[10]"): "tipinfo.dt_date_recent",
    ("ZHB-tipinfo", "[13]"): "tipinfo.unlock_date",
    ("ZHB-tipinfo", "[14]"): "tipinfo.unlock_shares_wan",
}


def _lineage_aliases(source, lineage):
    """Resolve an exact registry source to its runtime source identity or identities."""

    if not isinstance(source, str) or not source:

        return []

    runtime_sources = lineage.get("runtime_sources", {})

    if source in runtime_sources:

        return [source]

    aliases = SLA.runtime_aliases_for_source(source, lineage)

    return [alias for alias in aliases if alias in runtime_sources]


def _runtime_codes_for_source_identity(
    source,
    alias,
    code,
    explicit_runtime_owners=None,
    full_view_owners=None,
    adjudicated_full_view_owners=None,
    capture_evidence=None,
):
    """Map a registry identity to its merged and endpoint-specific runtime paths."""

    normalized_code = SLA.normalize_runtime_field_code(alias, code)
    codes = [normalized_code]
    # ``market_sources`` is a collector aggregate whose record containers are
    # flattened without their endpoint prefix. Registry rows with capture
    # evidence from the KPL plate-strength list use the original column token
    # (for example ``col_17``), while the collision store sees the preserved
    # raw object path (``raw_columns.col_17``). Project only this exact source,
    # endpoint, and evidence path so unrelated market_sources endpoints cannot
    # be conflated by a generic ``col_N`` rewrite.
    if source == "市场源(market_sources)" and alias == "market_sources":
        capture_evidence = capture_evidence if isinstance(capture_evidence, list) else []
        prefix = "kpl_plate_strength.[*]."
        for item in capture_evidence:
            if not isinstance(item, dict):
                continue
            path = item.get("path")
            if not isinstance(path, str) or not path.startswith(prefix):
                continue
            runtime_path = path[len(prefix) :]
            if runtime_path.rsplit(".", 1)[-1] != code:
                continue
            runtime_path = SLA.normalize_runtime_field_code(alias, runtime_path)
            if runtime_path not in codes:
                codes.append(runtime_path)
    prefix = _ZHB_RUNTIME_PATH_PREFIXES.get(source) if alias == "zhb" else None
    if prefix and normalized_code != prefix and not normalized_code.startswith(f"{prefix}."):
        qualified_code = SLA.normalize_runtime_field_code(alias, f"{prefix}.{normalized_code}")
        identity = (source, code)
        explicit_owners = (explicit_runtime_owners or {}).get((alias, qualified_code), set())
        if qualified_code not in codes and (not explicit_owners or identity in explicit_owners):
            codes.append(qualified_code)
    runtime_alias_code = _ZHB_RUNTIME_FIELD_ALIASES.get((source, code)) if alias == "zhb" else None
    if runtime_alias_code:
        runtime_alias_code = SLA.normalize_runtime_field_code(alias, runtime_alias_code)
        identity = (source, code)
        explicit_owners = (explicit_runtime_owners or {}).get((alias, runtime_alias_code), set())
        if runtime_alias_code not in codes and (not explicit_owners or identity in explicit_owners):
            codes.append(runtime_alias_code)
    if alias == "zhb":
        full_view_code = SLA.zhb_full_view_field_code(source, code)
        identity = (source, code)
        owners = (full_view_owners or {}).get((alias, full_view_code), set())
        adjudicated_owners = (adjudicated_full_view_owners or {}).get(
            (alias, full_view_code), set()
        )
        runtime_full_code = f"full.{full_view_code}" if full_view_code else None
        if (
            runtime_full_code
            and (owners == {identity} or adjudicated_owners == {identity})
            and runtime_full_code not in codes
        ):
            codes.append(runtime_full_code)
    return tuple(codes)


def _verified_official_contract_kind(field, source_config, source_record, adjudications):
    """Return the reviewed contract-evidence kind for an active verified identity."""

    if source_config.get("status") != "active":

        return None

    direct = field.get("evidence")

    source_contract = source_record.get("contract")

    contract_ids = source_config.get("contract_ids")

    if (
        source_config.get("source_role") == "documented_contract_anchor"
        and source_record.get("semantic_anchor_basis") == "official_contract"
        and isinstance(direct, dict)
        and direct.get("basis") == "official_contract"
        and isinstance(source_contract, dict)
        and direct.get("contract_id") == source_contract.get("contract_id")
        and isinstance(contract_ids, list)
        and direct.get("contract_id") in contract_ids
        and direct.get("evidence_file") == source_contract.get("evidence_file")
        and direct.get("documentation_url") == source_contract.get("documentation_url")
    ):

        return "semantic_anchor_contract"

    status_evidence = field.get("status_evidence")

    adjudication_ids = (
        status_evidence.get("source_contract_adjudication_ids", [])
        if isinstance(status_evidence, dict)
        else []
    )

    if not isinstance(adjudication_ids, list):

        return None

    reference_evidence = field.get("reference_evidence", [])

    if not isinstance(reference_evidence, list):

        return None

    for evidence in reference_evidence:

        if not isinstance(evidence, dict):

            continue

        if evidence.get("status") != "verified":

            continue

        if evidence.get("evidence_basis") not in {
            "authoritative_source_contract",
            "official_contract",
        }:

            continue

        contract = evidence.get("source_contract")

        adjudication_id = evidence.get("adjudication_id")

        if (
            not isinstance(contract, dict)
            or not all(contract.get(key) for key in ("authority", "path", "locator", "url"))
            or not isinstance(adjudication_id, str)
            or adjudication_id not in adjudication_ids
        ):

            continue

        adjudication = adjudications.get(adjudication_id, {})

        adjudicated_contract = adjudication.get("source_contract")

        if (
            adjudication.get("action")
            not in {"verify_source_contract", "register_source_contract_field"}
            or adjudication.get("status") != "verified"
            or adjudication.get("evidence_basis") != evidence.get("evidence_basis")
            or not isinstance(adjudicated_contract, dict)
            or any(adjudicated_contract.get(key) != contract.get(key) for key in contract)
        ):

            continue

        return "source_contract"

    return None


def load_registry_context(registry_path, source_lineage_loader, set_source_lineage):
    """Load verified identities, contract evidence, anchors, mappings and diagnostics."""
    context = {
        "verified": set(),
        "unverified_targets": set(),
        "verified_target_exclusions": set(),
        "source_field_statuses": {},
        "resolved_ambiguous_full_views": {},
        "disproved": set(),
        "anchors": set(),
        "contract_anchors": set(),
        "official_contract_verified": set(),
        "official_contract_anchors": set(),
        "known_mappings": set(),
        "diagnostics": [],
        "unmapped_verified": 0,
        "unconfirmed_verified": 0,
        "ambiguous_verified": 0,
        "unresolved_verified_metadata": 0,
        "unresolved_verified_metadata_by_issue": {},
        "retired_legacy_path_count": 0,
        "source_fields": 0,
        "safe_to_run": False,
    }
    if not os.path.exists(registry_path):
        context["diagnostics"].append(f"字段注册表不存在：{registry_path}；本轮无已知字段锚")
        return context
    try:
        with open(registry_path, encoding="utf-8") as handle:
            registry = json.load(handle)
    except (OSError, ValueError, TypeError) as exc:
        context["diagnostics"].append(f"字段注册表读取失败；本轮无已知字段锚：{exc}")
        return context

    try:
        lineage = source_lineage_loader(registry=registry)
        lineage_valid = True
    except (OSError, ValueError, TypeError) as exc:
        lineage = {"sources": {}, "source_aliases": {}, "runtime_sources": {}}
        context["diagnostics"].append(f"来源血缘校验失败；禁止生成已确认锚：{exc}")
        lineage_valid = False
    set_source_lineage(lineage)
    if not lineage_valid:
        return context

    source_fields = registry.get("source_fields")
    if source_fields is None:
        # Compatibility for old one-source aggregate rows only. A multi-source
        # aggregate status cannot safely be attributed to any individual source.
        source_fields = []
        for field in registry.get("fields", []):
            sources = field.get("sources", [])
            source = field.get("source")
            if not source and len(sources) == 1:
                source = sources[0]
            if isinstance(source, str) and source and len(sources or [source]) == 1:
                source_fields.append({**field, "source": source})
        context["diagnostics"].append(
            "注册表没有 source_fields；仅使用可精确归属的单源旧记录，多源汇总状态不分摊"
        )
    if not isinstance(source_fields, list):
        context["diagnostics"].append("注册表 source_fields 格式无效；本轮无已知字段锚")
        return context

    context["source_fields"] = len(source_fields)
    context["source_field_statuses"] = {
        (field.get("source"), field.get("code")): field.get("status", "unverified")
        for field in source_fields
        if isinstance(field, dict)
        and isinstance(field.get("source"), str)
        and isinstance(field.get("code"), str)
    }
    registry_sources = {
        item.get("name"): item
        for item in registry.get("sources", [])
        if isinstance(item, dict) and isinstance(item.get("name"), str)
    }
    adjudications = {}
    adjudication_sources = [registry.get("adjudications", [])]
    adjudication_sources.extend(
        field.get("adjudications", []) for field in source_fields if isinstance(field, dict)
    )
    for records in adjudication_sources:
        if not isinstance(records, list):
            continue
        for record in records:
            if isinstance(record, dict) and isinstance(record.get("id"), str):
                adjudications[record["id"]] = record
    explicit_runtime_owners = defaultdict(set)
    full_view_owners = defaultdict(set)
    adjudicated_full_view_owners = defaultdict(set)
    for candidate in source_fields:
        if not isinstance(candidate, dict):
            continue
        candidate_source = candidate.get("source")
        candidate_code = candidate.get("code")
        if not isinstance(candidate_source, str) or not isinstance(candidate_code, str):
            continue
        for alias in _lineage_aliases(candidate_source, lineage):
            normalized_code = SLA.normalize_runtime_field_code(alias, candidate_code)
            explicit_runtime_owners[(alias, normalized_code)].add(
                (candidate_source, candidate_code)
            )
            if alias == "zhb":
                full_view_code = SLA.zhb_full_view_field_code(candidate_source, candidate_code)
                if full_view_code:
                    identity = (candidate_source, candidate_code)
                    full_view_owners[(alias, full_view_code)].add(identity)
                    runtime_full_code = f"zhb.full.{full_view_code}"
                    linked_records = candidate.get("adjudications")
                    if not isinstance(linked_records, list):
                        linked_records = []
                    for record_ref in linked_records:
                        if not isinstance(record_ref, dict):
                            continue
                        record = adjudications.get(record_ref.get("id"), record_ref)
                        if not isinstance(record, dict) or record.get("status") != "verified":
                            continue
                        adjudicated_candidate = record.get("candidate")
                        if not isinstance(adjudicated_candidate, dict):
                            continue
                        if runtime_full_code in {
                            adjudicated_candidate.get("left"),
                            adjudicated_candidate.get("right"),
                        }:
                            adjudicated_full_view_owners[(alias, full_view_code)].add(identity)

    alias_identity_owners = defaultdict(set)
    for candidate in source_fields:
        if not isinstance(candidate, dict):
            continue
        candidate_source = candidate.get("source")
        candidate_code = candidate.get("code")
        if not isinstance(candidate_source, str) or not isinstance(candidate_code, str):
            continue
        for alias in _lineage_aliases(candidate_source, lineage):
            for runtime_code in _runtime_codes_for_source_identity(
                candidate_source,
                alias,
                candidate_code,
                explicit_runtime_owners,
                full_view_owners,
                adjudicated_full_view_owners,
                candidate.get("capture_evidence"),
            ):
                alias_identity_owners[(alias, runtime_code)].add((candidate_source, candidate_code))

    # A merged ZHB full-view path can have multiple registry owners because the
    # same endpoint field is registered both as a leaf and as a branch-qualified
    # path. Such a path is not a safe anchor without a unique/adjudicated owner.
    # It is also not an unknown target when every owner is already resolved:
    # exclude all-verified and mixed verified/disproved paths, and retain an
    # all-disproved path as a negative guardrail. Keep ambiguity in diagnostics.
    source_field_by_identity = {
        (field.get("source"), field.get("code")): field
        for field in source_fields
        if isinstance(field, dict)
        and isinstance(field.get("source"), str)
        and isinstance(field.get("code"), str)
    }
    for (alias, full_view_code), owners in full_view_owners.items():
        if alias != "zhb" or not owners:
            continue
        owner_statuses = {
            source_field_by_identity.get(owner, {}).get("status", "unverified") for owner in owners
        }
        runtime_identity = ("zhb", f"full.{full_view_code}")
        if owner_statuses and owner_statuses.issubset({"verified", "disproved"}):
            if len(owners) > 1:
                context["resolved_ambiguous_full_views"][runtime_identity] = sorted(owner_statuses)
            if owner_statuses == {"disproved"}:
                context["disproved"].add(runtime_identity)
            else:
                context["verified_target_exclusions"].add(runtime_identity)
        elif "unverified" in owner_statuses:
            context["unverified_targets"].add(runtime_identity)

    seen_source_identities = set()
    for field in source_fields:
        if not isinstance(field, dict):
            context["diagnostics"].append("source_fields 含非对象记录；已禁用本轮字段对撞")
            return context
        source = field.get("source")
        code = field.get("code")
        if not isinstance(source, str) or not isinstance(code, str) or not code:
            context["diagnostics"].append("source_fields 含无效来源/完整路径；已禁用本轮字段对撞")
            return context
        if field.get("status") not in {
            "verified",
            "unverified",
            "candidate",
            "conflict",
            "disproved",
        }:
            context["diagnostics"].append(
                f"source_fields 含未知状态 {source}::{code}；已禁用本轮字段对撞"
            )
            return context
        identity = (source, code)
        if identity in seen_source_identities:
            context["diagnostics"].append(
                f"source_fields 存在重复身份 {source}::{code}；已禁用全部 registry 锚"
            )
            context["verified"].clear()
            context["unverified_targets"].clear()
            context["disproved"].clear()
            context["anchors"].clear()
            context["contract_anchors"].clear()
            context["official_contract_verified"].clear()
            context["official_contract_anchors"].clear()
            context["known_mappings"].clear()
            return context
        seen_source_identities.add(identity)
        aliases = _lineage_aliases(source, lineage)
        if field.get("status") == "disproved":
            if field.get("status_resolution") == "retired_legacy_path":
                # A retired identity belongs to an old endpoint/path. Its leaf
                # token can be reused by a current route under the same runtime
                # alias, so do not project its negative status onto that route.
                context["retired_legacy_path_count"] += 1
                continue
            for alias in aliases:
                for runtime_code in _runtime_codes_for_source_identity(
                    source,
                    alias,
                    code,
                    explicit_runtime_owners,
                    full_view_owners,
                    adjudicated_full_view_owners,
                    field.get("capture_evidence"),
                ):
                    runtime_identity = (alias, runtime_code)
                    if alias != "zhb" or len(alias_identity_owners[runtime_identity]) == 1:
                        context["disproved"].add(runtime_identity)
            continue
        if field.get("status") == "unverified":
            # A runtime field is a main-dictionary target only when it can be
            # projected from an exact unverified source identity. Raw paths
            # without registry ownership and conflict/candidate rows have their
            # own coverage or adjudication queues.
            for alias in aliases:
                for runtime_code in _runtime_codes_for_source_identity(
                    source,
                    alias,
                    code,
                    explicit_runtime_owners,
                    full_view_owners,
                    adjudicated_full_view_owners,
                    field.get("capture_evidence"),
                ):
                    runtime_identity = (alias, runtime_code)
                    owner_statuses = {
                        source_field_by_identity.get(owner, {}).get("status", "unverified")
                        for owner in alias_identity_owners[runtime_identity]
                    }
                    if "unverified" in owner_statuses:
                        context["unverified_targets"].add(runtime_identity)
            continue
        if field.get("status") != "verified":
            continue
        runtime_identities = []
        has_ambiguous_identity = False
        for alias in aliases:
            for runtime_code in _runtime_codes_for_source_identity(
                source,
                alias,
                code,
                explicit_runtime_owners,
                full_view_owners,
                adjudicated_full_view_owners,
                field.get("capture_evidence"),
            ):
                runtime_identity = (alias, runtime_code)
                context["verified_target_exclusions"].add(runtime_identity)
                # ZHB folds historical endpoint identities into one runtime alias.
                # Endpoint-qualified paths remain distinct; merged paths stay
                # ambiguous when multiple source identities own the same code.
                if alias == "zhb" and len(alias_identity_owners[runtime_identity]) > 1:
                    has_ambiguous_identity = True
                    continue
                runtime_identities.append(runtime_identity)
        if has_ambiguous_identity:
            context["ambiguous_verified"] += 1
        metadata_issues = FRA.source_field_semantic_issues(field)
        if metadata_issues:
            context["unresolved_verified_metadata"] += 1
            for issue in metadata_issues:
                issue_counts = context["unresolved_verified_metadata_by_issue"]
                issue_counts[issue] = issue_counts.get(issue, 0) + 1
            continue
        if not aliases:
            context["unmapped_verified"] += 1
            continue
        context["verified"].update(runtime_identities)
        if not runtime_identities:
            context["unconfirmed_verified"] += 1
            continue
        source_record = lineage.get("sources", {}).get(source, {})
        source_config = registry_sources.get(source, {})
        contract_evidence_kind = _verified_official_contract_kind(
            field, source_config, source_record, adjudications
        )
        for identity in runtime_identities:
            if contract_evidence_kind:
                context["official_contract_verified"].add(identity)
        has_anchor = False
        for identity in runtime_identities:
            alias = identity[0]
            family = SLA.runtime_family(alias, lineage)
            if (
                source_record.get("anchor_eligible")
                and source_record.get("independence_status") == "confirmed"
                and family == source_record.get("independence_family")
            ):
                context["anchors"].add(identity)
                if contract_evidence_kind:
                    context["official_contract_anchors"].add(identity)
                has_anchor = True
            elif (
                contract_evidence_kind == "semantic_anchor_contract"
                and source_record.get("semantic_anchor_basis") == "official_contract"
            ):
                context["contract_anchors"].add(identity)
                context["official_contract_anchors"].add(identity)
                has_anchor = True
        if not has_anchor:
            context["unconfirmed_verified"] += 1

    for mapping in registry.get("mappings", []):
        if not isinstance(mapping, dict):
            continue
        left = mapping.get("from", {})
        right = mapping.get("to", {})
        if not isinstance(left, dict) or not isinstance(right, dict):
            continue
        left_aliases = _lineage_aliases(left.get("source"), lineage)
        right_aliases = _lineage_aliases(right.get("source"), lineage)
        left_code = left.get("code")
        right_code = right.get("code")
        if not isinstance(left_code, str) or not isinstance(right_code, str):
            continue
        for left_alias in left_aliases:
            left_codes = _runtime_codes_for_source_identity(
                left.get("source"),
                left_alias,
                left_code,
                explicit_runtime_owners,
                full_view_owners,
                adjudicated_full_view_owners,
                left.get("capture_evidence"),
            )
            for right_alias in right_aliases:
                right_codes = _runtime_codes_for_source_identity(
                    right.get("source"),
                    right_alias,
                    right_code,
                    explicit_runtime_owners,
                    full_view_owners,
                    adjudicated_full_view_owners,
                    right.get("capture_evidence"),
                )
                for normalized_left_code in left_codes:
                    for normalized_right_code in right_codes:
                        if (
                            left_alias == "zhb"
                            and len(alias_identity_owners[(left_alias, normalized_left_code)]) != 1
                        ):
                            continue
                        if (
                            right_alias == "zhb"
                            and len(alias_identity_owners[(right_alias, normalized_right_code)])
                            != 1
                        ):
                            continue
                        context["known_mappings"].add(
                            (
                                left_alias,
                                normalized_left_code,
                                right_alias,
                                normalized_right_code,
                            )
                        )
                        context["known_mappings"].add(
                            (
                                right_alias,
                                normalized_right_code,
                                left_alias,
                                normalized_left_code,
                            )
                        )

    context["safe_to_run"] = True

    if context["unmapped_verified"]:
        context["diagnostics"].append(
            f"{context['unmapped_verified']} 条 verified 源字段无法映射到运行时来源，未作锚"
        )
    if context["unconfirmed_verified"]:
        context["diagnostics"].append(
            f"{context['unconfirmed_verified']} 条 verified 源字段来源未确认独立性，作为已知字段跳过重解但不作锚"
        )
    if context["official_contract_anchors"]:
        context["diagnostics"].append(
            f"{len(context['official_contract_anchors'])} 条逐字段审定的官方契约锚；"
            "只允许与同提供方目标字段对照，强候选标为 L1-C"
        )
    if context["ambiguous_verified"]:
        context["diagnostics"].append(
            f"{context['ambiguous_verified']} 条 verified 源字段映射到重复运行时身份；"
            "相关运行时路径已退出破解目标，但身份消歧前不作锚"
        )
    if context["resolved_ambiguous_full_views"]:
        context["diagnostics"].append(
            f"{len(context['resolved_ambiguous_full_views'])} 条 ZHB full-view 路径的所有注册 owner 均已 verified/disproved，"
            "但归属不唯一；不作锚，且不作为未知目标重复破解"
        )
    if context["retired_legacy_path_count"]:
        context["diagnostics"].append(
            f"{context['retired_legacy_path_count']} 条 retired_legacy_path 仅保留历史身份，"
            "未将其 disproved 状态投射到当前运行时路径"
        )
    if context["unresolved_verified_metadata"]:
        issue_labels = {
            "meaning_missing": "缺义/占位",
            "meaning_conflict": "含义冲突",
            "unit_conflict": "单位冲突",
            "meaning_alignment_ambiguous": "含义分组待对齐",
            "unit_alignment_ambiguous": "单位分组待对齐",
        }
        issue_summary = "、".join(
            f"{issue_labels.get(issue, issue)} {count} 条"
            for issue, count in sorted(context["unresolved_verified_metadata_by_issue"].items())
        )
        context["diagnostics"].append(
            f"{context['unresolved_verified_metadata']} 条 verified 源字段元数据未达锚点条件"
            f"（{issue_summary}）；已退出破解目标，但保留在元数据补全队列且不作碰撞锚"
        )
    if not context["official_contract_anchors"]:
        context["diagnostics"].append("没有可用的逐字段官方契约锚；未知字段不跨提供方组成数值候选")
    return context


def norm_src_of(fid):
    separators = [index for token in (".", "[") if (index := fid.find(token)) >= 0]
    if separators:
        return fid[: min(separators)]
    return fid


def alias_source(fid, lineage):
    source = norm_src_of(fid)
    if source in lineage.get("runtime_sources", {}):
        return source
    aliases = _lineage_aliases(source, lineage)
    return aliases[0] if aliases else source


def evidence_source_family(fid, lineage):
    """Return a confirmed producer family, or None when lineage is unknown."""
    return SLA.runtime_family(alias_source(fid, lineage), lineage)


def are_independent_sources(left_fid, right_fid, lineage):
    left_family = evidence_source_family(left_fid, lineage)
    right_family = evidence_source_family(right_fid, lineage)
    return left_family is not None and right_family is not None and left_family != right_family


def code_of(fid, normalize_runtime_field_code):
    source = norm_src_of(fid)
    if fid.startswith(f"{source}."):
        code = fid[len(source) + 1 :]
    elif fid.startswith(f"{source}["):
        code = fid[len(source) :]
    else:
        return fid
    if source == "zhb" and code.startswith("full."):
        # Keep the merged-view namespace explicit. Registry loading adds this
        # alias only for a unique stat/stat2 owner; stripping it here could
        # conflate a merged field with an unrelated unqualified registry path.
        return code
    return normalize_runtime_field_code(source, code)


def is_verified(fid, verified, lineage):
    return (
        alias_source(fid, lineage),
        code_of(fid, SLA.normalize_runtime_field_code),
    ) in verified


def is_disproved(fid, disproved, lineage):
    return (
        alias_source(fid, lineage),
        code_of(fid, SLA.normalize_runtime_field_code),
    ) in disproved


def select_collision_fields(
    store,
    verified,
    disproved,
    anchors,
    exploratory=False,
    contract_anchors=None,
    lineage=None,
    target_identities=None,
):
    """Return unknown cracking targets and the allowed comparison field set.

    Verified status removes an identity only from the left-hand cracking targets.
    Independently confirmed verified fields remain on the right as anchors; capture
    routing is source-level and never consults this field status. When supplied,
    ``target_identities`` restricts the left side to runtime identities projected
    from exact ``source_fields.status == "unverified"`` registry rows.
    """
    eligible = [
        fid
        for fid, info in store.items()
        if not info["is_identifier"]
        and not info["is_constant"]
        and not info.get("is_low_information", False)
        and info["type"] in ("num", "enum", "date")
        and not is_disproved(fid, disproved, lineage)
    ]
    if target_identities is None:
        left = [fid for fid in eligible if not is_verified(fid, verified, lineage)]
    else:
        left = [
            fid
            for fid in eligible
            if (alias_source(fid, lineage), code_of(fid, SLA.normalize_runtime_field_code))
            in target_identities
            and not is_verified(fid, verified, lineage)
        ]
    if exploratory:
        return left, eligible
    contract_anchors = contract_anchors or set()
    right = [
        fid
        for fid in eligible
        if (alias_source(fid, lineage), code_of(fid, SLA.normalize_runtime_field_code)) in anchors
        or (alias_source(fid, lineage), code_of(fid, SLA.normalize_runtime_field_code))
        in contract_anchors
    ]
    return left, right
