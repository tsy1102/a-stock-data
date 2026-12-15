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

MARKET_SCOPED_PREFIXES = (
    "cls_market_emotion.",
    "kph_limit_ladder.",
    "kpl_plate_strength[].",
    "kpl_sentiment.",
    "kpl_up_down.",
    "kpl_broken_ratio.",
    "stock_changes_8201[].",
    "plate_rotation_matrix.",
    "dragon_tiger_today[].",
)

# These historical registry identities have explicit endpoint-scoped decisions.
# Other unqualified market_sources fields have no unique endpoint owner.
_MARKET_LEGACY_SCOPED_CODES = {
    "limit_time": ("kph_limit_ladder.limit_time", "20261119-market-sources-limit-time"),
    "one_word": ("kph_limit_ladder.one_word", "20261126-market-sources-one-word"),
    "popular": ("kph_limit_ladder.popular", "20261126-market-sources-popular"),
    "Day": ("kpl_sentiment.day", "20261127-market-sources-kpl-day-mirror"),
    "day": ("kpl_sentiment.day", "20261203-market-sources-kpl-day-normalized"),
    "df_num": ("kpl_sentiment.df_num", "20261127-market-sources-kpl-df_num-mirror"),
    "lbgd": ("kpl_sentiment.lbgd", "20261127-market-sources-kpl-lbgd-mirror"),
    "strong": ("kpl_sentiment.strong", "20261127-market-sources-kpl-strong-mirror"),
    "tip": ("kpl_sentiment.tip", "20261127-market-sources-kpl-tip-mirror"),
    "ztjs": ("kpl_sentiment.ztjs", "20261127-market-sources-kpl-ztjs-mirror"),
    "change_type": (
        "stock_changes_8201[].change_type",
        "20261117-market-sources-change-type",
    ),
    "DTJS": ("kpl_up_down.dt_num", "20261128-market-sources-kpl-moodnumcount-dtjs"),
    "SZJS": ("kpl_up_down.rise_num", "20261128-market-sources-kpl-moodnumcount-szjs"),
    "XDJS": ("kpl_up_down.fall_num", "20261128-market-sources-kpl-moodnumcount-xdjs"),
    "ZTJS": ("kpl_up_down.zt_num", "20261127-market-sources-kpl-moodnum-ztjs-mirror"),
    "bl": ("kpl_up_down.broken_ratio", "20261128-kpl-moodnumcount-raw-bl"),
    "q_zrcs": ("kpl_up_down.prev_amount_wan", "20261128-market-sources-kpl-moodnumcount-q-zrcs"),
    "qscln": ("kpl_up_down.total_amount_wan", "20261128-market-sources-kpl-moodnumcount-qscln"),
    "dt_num": ("kpl_up_down.dt_num", "20261208-market-sources-kpl-dt-num-normalized-output"),
    "zt_num": ("kpl_up_down.zt_num", "20261208-market-sources-kpl-zt-num-normalized-output"),
    "prev_amount_wan": (
        "kpl_up_down.prev_amount_wan",
        "20261127-kpl-previous-session-market-turnover-amount",
    ),
    "total_amount_wan": (
        "kpl_up_down.total_amount_wan",
        "20261127-kpl-total-market-turnover-amount",
    ),
    "broken_num": (
        "kpl_broken_ratio.broken_num",
        "20261127-market-sources-kpl-rise-fall-broken-count",
    ),
    "dt": ("kpl_broken_ratio.dt", "20261127-market-sources-kpl-rise-fall-limit-down-count"),
    "dt_ever": (
        "kpl_broken_ratio.dt_ever",
        "20261127-market-sources-kpl-rise-fall-ever-limit-down-count",
    ),
    "zt": ("kpl_broken_ratio.zt", "20261127-market-sources-kpl-rise-fall-limit-up-count"),
    "zt_natural": (
        "kpl_broken_ratio.zt_natural",
        "20261127-market-sources-kpl-rise-fall-natural-limit-up-count",
    ),
    "limit_up_board": ("cls_market_emotion.limit_up_board", "20261127-cls-market-limit-up-board"),
    "market_degree": (
        "cls_market_emotion.market_degree",
        "20261206-market-sources-cls-market-degree",
    ),
    "performance": (
        "cls_market_emotion.performance",
        "20261128-cls-previous-limit-up-next-day-performance",
    ),
    "preview_balance": (
        "cls_market_emotion.preview_balance",
        "20261206-cls-preview-turnover-amount",
    ),
    "preview_balance_change_px": (
        "cls_market_emotion.preview_balance_change_px",
        "20261206-cls-preview-turnover-change",
    ),
    "profit_ratio": (
        "cls_market_emotion.profit_ratio",
        "20261128-cls-previous-limit-up-next-day-profit-ratio",
    ),
    "shsz_balance": ("cls_market_emotion.shsz_balance", "20261128-cls-shsz-turnover-amount"),
    "shsz_balance_change_px": (
        "cls_market_emotion.shsz_balance_change_px",
        "20261128-cls-shsz-turnover-change",
    ),
    "up_open_num": ("cls_market_emotion.up_open_num", "20261127-cls-market-up-open-num"),
    "up_open_ratio": (
        "cls_market_emotion.up_open_ratio",
        "20261128-cls-previous-limit-up-next-day-high-open-ratio",
    ),
    "up_ratio": ("cls_market_emotion.up_ratio", "20261127-cls-market-up-ratio"),
    "up_ratio_num": ("cls_market_emotion.up_ratio_num", "20261127-cls-market-up-ratio-num"),
}

_KPL_SOURCE_SCOPED_CODES = {
    "Day": (
        "kpl_sentiment.day",
        "20261124-kpl-Day-sentiment-response-date-label",
    ),
    "ZTJS": ("kpl_up_down.zt_num", "20261124-kpl-ZTJS-limit-up-count"),
    "date": (
        "kpl_broken_ratio.date",
        "20261124-kpl-date-rise-fall-response-date-label",
    ),
    "df_num": (
        "kpl_sentiment.df_num",
        "20261124-kpl-df-num-large-drawdown-count",
    ),
    "lbgd": (
        "kpl_sentiment.lbgd",
        "20261124-kpl-lbgd-current-streak-height",
    ),
    "strong": ("kpl_sentiment.strong", "20261124-kpl-strong-sentiment-score"),
    "tip": ("kpl_sentiment.tip", "20261124-kpl-tip-sentiment-guidance-text"),
    "ztjs": ("kpl_sentiment.ztjs", "20261124-kpl-ztjs-limit-up-count"),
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
    field_path=None,
    field_record=None,
):
    """Map a registry identity to its merged and endpoint-specific runtime paths."""

    normalized_code = SLA.normalize_runtime_field_code(alias, code)
    # Fuyao reuses leaf names across endpoints. The dragon-tiger contract
    # describes a specific response branch, never the unqualified leaf.
    if (
        source == "同花顺-fuyao"
        and alias == "fuyao"
        and isinstance(field_path, str)
        and field_path.startswith("dragon_tiger.")
    ):
        return (SLA.normalize_runtime_field_code(alias, f"market.{field_path}"),)
    if (
        source == "FTShare"
        and alias == "ftshare"
        and isinstance(field_path, str)
        and field_path.startswith("market.limit_up_pool_yesterday[].")
    ):
        return (SLA.normalize_runtime_field_code(alias, field_path),)
    if source == "开盘啦(kpl)" and alias == "market_sources":
        if isinstance(field_record, dict):
            legacy = _KPL_SOURCE_SCOPED_CODES.get(code)
            evidence = field_record.get("status_evidence")
            active_ids = evidence.get("adjudication_ids", []) if isinstance(evidence, dict) else []
            if legacy and isinstance(active_ids, list) and legacy[1] in active_ids:
                return (legacy[0],)
        # Legacy KPL dictionary rows without an endpoint-specific decision do
        # not uniquely identify a field in the composite runtime collector.
        return ()
    codes = [normalized_code]
    # ``market_sources`` is a collector aggregate. Registry rows with capture
    # evidence from the KPL plate-strength list use the original column token
    # (for example ``col_17``), while the collision store sees the preserved
    # raw object path. Project only this exact source,
    # endpoint, and evidence path so unrelated market_sources endpoints cannot
    # be conflated by a generic ``col_N`` rewrite.
    if source == "市场源(market_sources)" and alias == "market_sources":
        capture_evidence = capture_evidence if isinstance(capture_evidence, list) else []
        codes = []
        if normalized_code.startswith(MARKET_SCOPED_PREFIXES):
            codes.append(normalized_code)
        legacy = _MARKET_LEGACY_SCOPED_CODES.get(normalized_code)
        if legacy and isinstance(field_record, dict):
            # No implicit promotion of a bare code. The caller must provide
            # the exact registry decision that binds it to this endpoint.
            evidence = field_record.get("status_evidence")
            active_ids = evidence.get("adjudication_ids", []) if isinstance(evidence, dict) else []
            if isinstance(active_ids, list) and legacy[1] in active_ids:
                codes.append(legacy[0])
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
            runtime_path = SLA.normalize_runtime_field_code(
                alias, f"kpl_plate_strength[].{runtime_path}"
            )
            if runtime_path not in codes:
                codes.append(runtime_path)
        # A bare code in this aggregate has no unique endpoint owner. Keep it
        # in the registry for historical review without projecting an anchor.
        return tuple(codes)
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
                candidate.get("path"),
                candidate,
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
    registry_fields_by_identity = defaultdict(list)
    for field in source_fields:
        if not isinstance(field, dict):
            continue
        source, code = field.get("source"), field.get("code")
        if not isinstance(source, str) or not isinstance(code, str):
            continue
        registry_fields_by_identity[(source, code)].append(field)

    def mapping_field_record(source, alias, code):
        matches = [
            field
            for field in registry_fields_by_identity.get((source, code), [])
            if alias in _lineage_aliases(source, lineage)
        ]
        return matches[0] if len(matches) == 1 else None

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
                    field.get("path"),
                    field,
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
                    field.get("path"),
                    field,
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
                field.get("path"),
                field,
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
        # The legacy extractor assigned this relation to rows without an
        # explicit equivalence marker. It is not positive evidence, even when
        # both endpoints are verified.
        if mapping.get("relation") != "same_number_same_meaning":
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
            left_record = mapping_field_record(left.get("source"), left_alias, left_code)
            left_codes = _runtime_codes_for_source_identity(
                left.get("source"),
                left_alias,
                left_code,
                explicit_runtime_owners,
                full_view_owners,
                adjudicated_full_view_owners,
                (
                    left_record.get("capture_evidence")
                    if left_record
                    else left.get("capture_evidence")
                ),
                left_record.get("path") if left_record else None,
                left_record,
            )
            for right_alias in right_aliases:
                right_record = mapping_field_record(right.get("source"), right_alias, right_code)
                right_codes = _runtime_codes_for_source_identity(
                    right.get("source"),
                    right_alias,
                    right_code,
                    explicit_runtime_owners,
                    full_view_owners,
                    adjudicated_full_view_owners,
                    (
                        right_record.get("capture_evidence")
                        if right_record
                        else right.get("capture_evidence")
                    ),
                    right_record.get("path") if right_record else None,
                    right_record,
                )
                for normalized_left_code in left_codes:
                    for normalized_right_code in right_codes:
                        # Historical mappings remain in the registry for audit.
                        # Only current, exact verified identities can serve as
                        # positive controls in the runtime collision workflow.
                        if (left_alias, normalized_left_code) not in context["verified"] or (
                            right_alias,
                            normalized_right_code,
                        ) not in context["verified"]:
                            continue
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
