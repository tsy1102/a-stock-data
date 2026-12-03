"""Keep third-party aggregator/client repositories in an interface-scoped evidence lane.

Repository field labels are useful for route discovery, but the repository is
not an independent data provider. This module joins pinned interface metadata
to the project's provider lineage and already-recorded route observations.
It never performs network requests or changes collision candidates.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

from scripts.axdata_crosswalk_summary import read_summary
from scripts.efinance_reference_capture import EFINANCE_ENDPOINTS, EFINANCE_PINNED_COMMIT

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CROSSWALK_PATH = PROJECT_ROOT / "docs" / "axdata_interface_crosswalk.json"
CROSSWALK_SUMMARY_PATH = PROJECT_ROOT / "docs" / "axdata_interface_crosswalk_summary.json"
EFINANCE_REVIEW_PATH = PROJECT_ROOT / "docs" / "efinance_eastmoney_review_20261105.md"

AXDATA_INTERFACE_ROUTES = {
    "stock_shortline_indicators_tdx": {
        "project_route": "TDX-eltdx(适配层)::shortline",
        "comparison_lane": "axdata_shortline_vs_eltdx",
        "meaning": "AxData TDX shortline fields compared with the project's ELTDX route",
    },
    "tencent_realtime_snapshot": {
        "project_route": "腾讯(qt.gtimg)::raw_tencent.json",
        "comparison_lane": "axdata Tencent probe",
        "meaning": "AxData Tencent snapshot compared with the project's Tencent raw response",
    },
    "eastmoney_stock_realtime_snapshot": {
        "project_route": "东财-ulist239(np/get)::raw_ulist239.json",
        "comparison_lane": "efinance review host probe only",
        "meaning": "Same Eastmoney Ulist endpoint path; AxData uses push2 and the project uses push2delay",
    },
}

EFINANCE_HOST_PROBE = {
    "evidence_file": "docs/efinance_eastmoney_review_20261105.md",
    "probe_date": "2026-11-05",
    "security": "600000",
    "project_requests": 2,
    "host_pair": ["push2delay.eastmoney.com", "push2.eastmoney.com"],
    "equal_fields": ["f12", "f14", "f2", "f3", "f297"],
    "different_fields": [{"field": "f124", "difference_seconds": 30}],
    "scope": "One authorized project-side Ulist host comparison; not a multi-day field adjudication.",
}


def _read_crosswalk() -> tuple[dict[str, Any] | None, str, dict[str, Any] | None]:
    try:
        raw = CROSSWALK_PATH.read_bytes()
        crosswalk = json.loads(raw.decode("utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return None, f"crosswalk_unavailable:{type(exc).__name__}", None
    if not isinstance(crosswalk, dict) or not isinstance(crosswalk.get("interfaces"), list):
        return None, "crosswalk_invalid", None
    summary = read_summary(CROSSWALK_SUMMARY_PATH)
    if summary is None or hashlib.sha256(raw).hexdigest() != summary.get("source_sha256"):
        return crosswalk, "crosswalk_summary_stale", summary
    return crosswalk, "ok", summary


def _interface_lookup(crosswalk: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {
        str(item.get("interface_id")): item
        for item in crosswalk.get("interfaces", [])
        if isinstance(item, dict) and isinstance(item.get("interface_id"), str)
    }


def _axdata_route_rows(
    crosswalk: dict[str, Any], daily_evidence: dict[str, Any] | None
) -> list[dict[str, Any]]:
    interfaces = _interface_lookup(crosswalk)
    axdata_evidence = (daily_evidence or {}).get("axdata", {})
    daily_records = axdata_evidence.get("daily_records", [])
    daily_records = daily_records if isinstance(daily_records, list) else []
    capture_evidence = (daily_evidence or {}).get("reference_repository_capture", {})
    capture_records = capture_evidence.get("daily_records", [])
    capture_records = capture_records if isinstance(capture_records, list) else []
    latest_capture = capture_records[-1] if capture_records else {}
    capture_interfaces = latest_capture.get("axdata_interface_samples", [])
    capture_interfaces = capture_interfaces if isinstance(capture_interfaces, list) else []
    capture_by_id = {
        str(item.get("interface_id")): item
        for item in capture_interfaces
        if isinstance(item, dict) and item.get("interface_id")
    }
    route_rows: list[dict[str, Any]] = []
    for interface_id, route in AXDATA_INTERFACE_ROUTES.items():
        interface = interfaces.get(interface_id)
        if interface is None:
            route_rows.append(
                {
                    "interface_id": interface_id,
                    "status": "interface_missing_from_crosswalk",
                    "project_route": route["project_route"],
                }
            )
            continue
        reconciliation = interface.get("static_reconciliation")
        reconciliation = reconciliation if isinstance(reconciliation, dict) else {}
        project_routes = reconciliation.get("project_routes")
        project_routes = project_routes if isinstance(project_routes, list) else []
        route_evidence = []
        for record in daily_records:
            endpoint_identities = record.get("endpoint_identities")
            endpoint_identities = (
                endpoint_identities if isinstance(endpoint_identities, dict) else {}
            )
            identity = endpoint_identities.get(interface_id)
            passive = record.get("passive_evidence")
            passive = passive if isinstance(passive, dict) else {}
            lane = passive.get(route.get("comparison_lane"))
            probe_identity = (record.get("probe") or {}).get("source_identity")
            if isinstance(identity, dict):
                route_evidence.append(
                    {
                        "data_date": record.get("data_date"),
                        "status": identity.get("status"),
                        "matched_data_dates": identity.get("matched_data_dates"),
                        "matched_symbols": identity.get("matched_symbols"),
                        "confirmed_fields": identity.get("confirmed_fields"),
                        "unresolved_fields": identity.get("unresolved_fields"),
                    }
                )
            elif isinstance(lane, dict):
                route_evidence.append(
                    {
                        "data_date": record.get("data_date"),
                        "status": lane.get("status"),
                        "matched_trade_date": lane.get("matched_trade_date"),
                        "paired_stocks": lane.get("paired_stocks"),
                        "field_comparisons": lane.get("field_comparisons", {}),
                    }
                )
            elif interface_id == "tencent_realtime_snapshot" and isinstance(probe_identity, dict):
                route_evidence.append(
                    {
                        "data_date": record.get("data_date"),
                        "status": probe_identity.get("status"),
                        "matched_data_dates": probe_identity.get("matched_data_dates"),
                        "matched_symbols": probe_identity.get("matched_symbols"),
                        "value_equivalent_fields": probe_identity.get("value_equivalent_fields"),
                        "semantic_unresolved_fields": probe_identity.get(
                            "semantic_unresolved_fields"
                        ),
                    }
                )
        clean_routes: list[dict[str, Any]] = [
            {
                key: value
                for key, value in candidate.items()
                if key
                in {
                    "source_name",
                    "collector",
                    "active",
                    "axdata_endpoint_or_protocol",
                    "project_endpoint_or_protocol",
                    "raw_file_pattern",
                    "date_domain",
                    "scope_note",
                }
            }
            for candidate in project_routes
            if isinstance(candidate, dict)
        ]
        fields = interface.get("fields")
        field_relation_counts: Counter[str] = Counter()
        project_candidate_identities: set[str] = set()
        if isinstance(fields, list):
            for field in fields:
                if not isinstance(field, dict):
                    continue
                field_relation = field.get("static_reconciliation")
                field_relation = field_relation if isinstance(field_relation, dict) else {}
                field_relation_counts[str(field_relation.get("relation_status") or "unknown")] += 1
                identities = field_relation.get("candidate_project_field_identities")
                if isinstance(identities, list):
                    project_candidate_identities.update(
                        str(identity) for identity in identities if isinstance(identity, str)
                    )
        project_route_detail: list[dict[str, Any]] = [
            {
                "repository_endpoint": candidate.get("axdata_endpoint_or_protocol"),
                "project_endpoint": candidate.get("project_endpoint_or_protocol"),
                "scope_note": candidate.get("scope_note"),
                "raw_file_pattern": candidate.get("raw_file_pattern"),
            }
            for candidate in clean_routes
            if candidate.get("axdata_endpoint_or_protocol")
            or candidate.get("project_endpoint_or_protocol")
        ]
        route_rows.append(
            {
                "interface_id": interface_id,
                "provider": interface.get("source_code"),
                "interface_display_name": interface.get("display_name_zh"),
                "catalog_kind": interface.get("catalog_kind"),
                "field_occurrence_count": len(fields) if isinstance(fields, list) else 0,
                "field_relation_status_counts": dict(sorted(field_relation_counts.items())),
                "project_candidate_field_identities": sorted(project_candidate_identities),
                "relation_status": reconciliation.get("relation_status", "unknown"),
                "evidence_level": reconciliation.get("evidence_level"),
                "project_route": route["project_route"],
                "project_routes_in_crosswalk": clean_routes,
                "project_route_detail": project_route_detail,
                "comparison_lane": route["comparison_lane"],
                "route_note": route["meaning"],
                "daily_sample": capture_by_id.get(interface_id),
                "observed_route_evidence": route_evidence[-5:],
                "observed_route_evidence_count": len(route_evidence),
                "independent_source_evidence": False,
            }
        )
    return route_rows


def build_reference_repository_review(
    daily_evidence: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a compact, read-only repository-to-provider route audit for reports."""
    crosswalk, crosswalk_status, summary = _read_crosswalk()
    capture_evidence = (daily_evidence or {}).get("reference_repository_capture", {})
    capture_records = (
        capture_evidence.get("daily_records", []) if isinstance(capture_evidence, dict) else []
    )
    capture_records = capture_records if isinstance(capture_records, list) else []
    latest_capture = capture_records[-1] if capture_records else None
    if crosswalk is None:
        return {
            "status": crosswalk_status,
            "evidence_role": "repository_interface_reference_only",
            "routes": [],
            "efinance": {"status": "documented_reference", "endpoints": EFINANCE_ENDPOINTS},
            "daily_capture": latest_capture,
        }
    interfaces = [item for item in crosswalk.get("interfaces", []) if isinstance(item, dict)]
    source_counts = Counter(str(item.get("source_code") or "unknown") for item in interfaces)
    relation_counts = Counter(
        str((item.get("static_reconciliation") or {}).get("relation_status") or "unknown")
        for item in interfaces
    )
    return {
        "status": crosswalk_status,
        "daily_capture": latest_capture,
        "evidence_role": "repository_interface_reference_only",
        "policy": (
            "Aggregator/client repositories are not independent providers. Resolve each exact interface, "
            "endpoint/reportName, parameters, underlying provider, project route, date domain and request stage. "
            "Repository labels alone cannot create collision pairs, official definitions, registry promotions, "
            "or collection suppression."
        ),
        "axdata": {
            "repository": crosswalk.get("source_basis", {}).get("upstream_repository"),
            "pinned_commit": crosswalk.get("source_basis", {}).get("upstream_commit_checked"),
            "catalog_status": crosswalk_status,
            "interface_count": summary.get("interface_count") if summary else len(interfaces),
            "field_occurrence_count": (
                summary.get("field_occurrence_count")
                if summary
                else sum(len(item.get("fields", [])) for item in interfaces)
            ),
            "source_code_interface_counts": dict(sorted(source_counts.items())),
            "relation_status_counts": dict(sorted(relation_counts.items())),
            "routes": _axdata_route_rows(crosswalk, daily_evidence),
            "crosswalk_file": "docs/axdata_interface_crosswalk.json",
            "interface_detail_file": "docs/axdata_interface_crosswalk.md",
        },
        "efinance": {
            "repository": "https://github.com/Micro-sheep/efinance",
            "pinned_commit": EFINANCE_PINNED_COMMIT,
            "status": "documented_reference",
            "provider": "eastmoney",
            "review_file": "docs/efinance_eastmoney_review_20261105.md",
            "endpoint_count": len(EFINANCE_ENDPOINTS),
            "endpoints": EFINANCE_ENDPOINTS,
            "daily_route_samples": (
                latest_capture.get("efinance_route_samples", [])
                if isinstance(latest_capture, dict)
                else []
            ),
            "historical_host_probe": EFINANCE_HOST_PROBE,
            "field_identity_rule": "A field key is endpoint/reportName scoped; equal fNN tokens on distinct interfaces are not the same field identity.",
            "independent_source_evidence": False,
        },
        "collision_candidate_pairs_added": 0,
        "registry_changes": 0,
        "collection_suppression_changes": 0,
    }


def append_reference_repository_review_report(markdown: str, review: dict[str, Any]) -> str:
    """Render repository route evidence separately from provider collisions."""
    axdata = review.get("axdata", {}) if isinstance(review, dict) else {}
    efinance = review.get("efinance", {}) if isinstance(review, dict) else {}
    latest_capture = review.get("daily_capture", {}) if isinstance(review, dict) else {}
    if not isinstance(latest_capture, dict):
        latest_capture = {}
    lines = [
        markdown.rstrip(),
        "",
        "## 聚合/客户端仓库接口级核验（单独证据层）",
        "",
        "AxData 与 efinance 是多接口客户端/汇总仓库，不作为独立行情来源。下表先按接口、底层提供方和项目路线归属，再显示项目已保存的路线观测；其内容不会加入跨提供方字段候选、主字典定案或自动停采。",
        "",
        f"AxData 固定快照 `{axdata.get('pinned_commit', '—')}`：接口 {axdata.get('interface_count', 0)} 个、字段位置 {axdata.get('field_occurrence_count', 0)} 个；交叉表状态 `{axdata.get('catalog_status', review.get('status', 'unknown'))}`。来源代码分布：",
    ]
    source_counts = axdata.get("source_code_interface_counts", {})
    lines.append(
        ", ".join(f"`{key}` {value}" for key, value in sorted(source_counts.items())) or "无"
    )
    if latest_capture:
        lines.extend(
            [
                "",
                (
                    f"最近全接口参考采样：`{latest_capture.get('data_date', '—')}` "
                    f"（{latest_capture.get('market_phase', '阶段未知')}），状态 `"
                    f"{latest_capture.get('status', 'unknown')}`；AxData "
                    f"{latest_capture.get('axdata_interface_count', 0)} 个接口，efinance "
                    f"{latest_capture.get('efinance_route_count', 0)} 条路由。"
                ),
                "请求数是项目网关可观测调用；不包含 TDX 适配器内部 socket 调用和提供方内部重试。",
            ]
        )
    lines.extend(
        [
            "",
            "| 仓库接口 | 仓库声明的提供方 | 项目对应路线 | 静态接口关系 | 每日采样 / 已存路线观测 |",
            "|:--|:--|:--|:--|:--|",
        ]
    )
    for route in axdata.get("routes", []):
        observations = route.get("observed_route_evidence", [])
        latest = observations[-1] if observations else {}
        observed = (
            f"{latest.get('data_date', '—')} `{latest.get('status', 'unknown')}`"
            if latest
            else "无该接口的逐日数值证据"
        )
        route_detail = route.get("project_route_detail", [])
        if route_detail:
            detail = route_detail[0]
            observed += (
                f"; endpoint `{detail.get('repository_endpoint', '—')}` → "
                f"`{detail.get('project_endpoint', '—')}`"
            )
        if latest.get("field_comparisons"):
            counts = latest["field_comparisons"]
            equal = sum(
                int(value.get("equal", 0) or 0)
                for value in counts.values()
                if isinstance(value, dict)
            )
            different = sum(
                int(value.get("different", 0) or 0)
                for value in counts.values()
                if isinstance(value, dict)
            )
            observed += f"; 最近日 equal/different={equal}/{different}"
        sample = route.get("daily_sample")
        if isinstance(sample, dict):
            observed = (
                f"采样 `{sample.get('status', 'unknown')}` "
                f"({sample.get('successful_request_count', 0)}/"
                f"{sample.get('planned_request_count', 0)} 请求)；{observed}"
            )
        lines.append(
            f"| `{route.get('interface_id', '—')}` | `{route.get('provider', '—')}` | "
            f"{route.get('project_route', '—')} | `{route.get('relation_status', route.get('status', 'unknown'))}` "
            f"(E{route.get('evidence_level', '?')}) | {observed} |"
        )
    lines.extend(
        [
            "",
            f"efinance 固定快照 `{efinance.get('pinned_commit', EFINANCE_PINNED_COMMIT)}` 将下列接口归到东方财富；这是客户端对响应的解析，不是东财官方字段字典。接口清单见 `{efinance.get('review_file', '—')}`。",
            "",
            "| efinance 函数 / 接口 | 项目对应路线 | 每日采样 / 核验说明 |",
            "|:--|:--|:--|",
        ]
    )
    daily_efinance = efinance.get("daily_route_samples", [])
    daily_efinance = daily_efinance if isinstance(daily_efinance, list) else []
    sample_by_function = {
        str(item.get("function")): item
        for item in daily_efinance
        if isinstance(item, dict) and item.get("function")
    }
    for endpoint in efinance.get("endpoints", []):
        sample = sample_by_function.get(str(endpoint.get("function") or ""), {})
        sample_text = (
            f"`{sample.get('status', 'unknown')}`; "
            f"匹配 {sample.get('matched_stock_count', 0)}/{sample.get('target_stock_count', 0)} 股"
            if sample
            else "无本窗口逐日采样"
        )
        lines.append(
            f"| `{endpoint.get('function', '—')}` · `{endpoint.get('endpoint', '—')}` | {endpoint.get('project_route', '—')} | "
            f"{sample_text}；{endpoint.get('scope_note', '—')} |"
        )
    probe = efinance.get("historical_host_probe", {})
    if probe:
        lines.extend(
            [
                "",
                f"已有单次 Ulist 主机对照（{probe.get('probe_date')}、股票 `{probe.get('security')}`）："
                f"字段 {', '.join(f'`{name}`' for name in probe.get('equal_fields', []))} 相同，"
                f"`f124` 相差 {probe.get('different_fields', [{}])[0].get('difference_seconds', '—')} 秒。"
                "这只证明该次响应的有限主机路线重叠；不证明长期时效、完整字段覆盖或独立数据来源。",
            ]
        )
    lines.extend(
        [
            "",
            "字段映射必须绑定完整接口身份：例如 efinance 的 `f63` 在 `/api/qt/stock/fflow/daykline/get` 中被映射为涨跌幅，不能据此推断 Ulist `f63`。路线一致性由同接口、同参数、同股票、同日期/阶段的原始值比较；覆盖差异由接口字段清单和项目实际 raw 路径比对；业务释义仍须回到对应提供方的官方定义或官网数据核实。",
            "",
            "本层仅提供路线/覆盖研究证据，不加入碰撞配对、注册表状态或采集抑制。",
        ]
    )
    return "\n".join(lines) + "\n"
