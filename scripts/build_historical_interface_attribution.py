"""Build a reviewable historical interface attribution ledger from pinned evidence."""

from __future__ import annotations

import argparse
import collections
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "docs/field_verification/research"
INVENTORY = RESEARCH / "20261218_source_provenance"
EVIDENCE = RESEARCH / "20261218_interface_attribution/upstream_evidence.json"
OTHER_PROVIDERS = {
    "涨停/炸板/跌停池": "xuangubao",
    "market_indicator/line": "xuangubao",
    "surge_stock/stocks+plates": "xuangubao",
    "fupanwang /kpl/zhibo": "fupanwang",
}


def classify(source: str, code: str, candidates: list[dict], evidence: dict) -> dict:
    """Keep endpoint documentation separate from proof of the old field's origin."""
    endpoints = []
    alternatives = []
    if source == "Levistock历史未归属":
        methods = evidence["levistock_methods"]
        for candidate in candidates:
            name = candidate["candidate_method"]
            if candidate["document_section"] == "Levistock method table" and name in methods:
                spec = methods[name]
                expression = spec['client_field_expressions'].get(
                    code, 'documented label; inspect source'
                )
                endpoints.append(f"{spec['provider']}:{name} [{spec['endpoint']}; {expression}]")
            elif candidate["document_section"] == "FTShare mirror":
                endpoints.append(f"ftshare_service:{name} [underlying provider unconfirmed]")
        state = (
            "multiple_documented_interfaces"
            if len(set(endpoints)) > 1
            else "documented_interface_candidate"
        )
    elif source == "开盘啦(kpl)":
        for sample in evidence["kpl_samples"].values():
            for path in sample["paths"]:
                if path.rsplit(".", 1)[-1] == code:
                    endpoints.append(f"kpl:{sample['endpoint']}:{path}")
        for candidate in candidates:
            if candidate["document_section"] in {"12.17", "12.17.1", "12.21.1"}:
                method = candidate["candidate_method"]
                if not any(method in endpoint for endpoint in endpoints):
                    provider = OTHER_PROVIDERS.get(method, "historical_table")
                    alternatives.append(f"{provider}:{method}")
        historical_methods = {
            candidate["candidate_method"]
            for candidate in candidates
            if candidate["document_section"] == "12.17"
        }
        corroborated = {
            f"kpl:{sample['endpoint']}:{path}"
            for sample in evidence["kpl_samples"].values()
            if sample["endpoint"].split(" / ", 1)[0] in historical_methods
            for path in sample["paths"]
            if path.rsplit(".", 1)[-1] == code
        }
        if endpoints and len(historical_methods) == 1 and len(corroborated) == 1:
            state = "historical_document_and_response_agree"
        elif endpoints:
            state = "documented_raw_path_candidate"
        else:
            for candidate in candidates:
                if candidate["document_section"] in {"12.17", "12.17.1", "12.21.1"}:
                    method = candidate["candidate_method"]
                    provider = OTHER_PROVIDERS.get(method, "historical_table")
                    endpoints.append(f"{provider}:{method}")
            state = "historical_table_candidate"
    else:
        raise ValueError(f"unsupported historical source {source}")
    endpoints = sorted(set(endpoints))
    if not endpoints:
        state = "no_direct_documented_candidate"
    elif len(endpoints) > 1 and state != "multiple_documented_interfaces":
        state = "multiple_documented_interfaces"
    return {
        "source": source,
        "code": code,
        "state": state,
        "candidates": " | ".join(endpoints),
        "other_documented_candidates": " | ".join(sorted(set(alternatives))),
    }


def build() -> list[dict]:
    evidence = json.loads(EVIDENCE.read_text(encoding="utf-8"))
    with (INVENTORY / "document_candidates.csv").open(encoding="utf-8", newline="") as stream:
        candidates = list(csv.DictReader(stream))
    by_identity = collections.defaultdict(list)
    for row in candidates:
        by_identity[(row["historical_source"], row["code"])].append(row)
    with (INVENTORY / "paths.csv").open(encoding="utf-8", newline="") as stream:
        identities = {(row["historical_source"], row["code"]) for row in csv.DictReader(stream)}
    return [
        classify(source, code, by_identity[(source, code)], evidence)
        for source, code in sorted(identities)
    ]


def corroborated_kpl_bindings() -> dict[str, dict[str, str]]:
    """Return matching historical endpoint labels and pinned response paths.

    This establishes documentary scope only. No project capture or field semantics
    are implied by a third-party example.
    """
    evidence = json.loads(EVIDENCE.read_text(encoding="utf-8"))
    with (INVENTORY / "document_candidates.csv").open(encoding="utf-8", newline="") as stream:
        candidates = list(csv.DictReader(stream))
    methods: dict[str, set[str]] = collections.defaultdict(set)
    for row in candidates:
        if row["historical_source"] == "开盘啦(kpl)" and row["document_section"] == "12.17":
            methods[row["code"]].add(row["candidate_method"])
    result = {}
    for code, names in methods.items():
        matches = [
            (sample["endpoint"], path)
            for sample in evidence["kpl_samples"].values()
            if sample["endpoint"].split(" / ", 1)[0] in names
            for path in sample["paths"]
            if path.rsplit(".", 1)[-1] == code
        ]
        if len(names) == len(matches) == 1:
            endpoint, path = matches[0]
            result[code] = {"endpoint": endpoint, "response_path": path}
    return result


def corroborated_eastmoney_pool_bindings() -> dict[str, dict[str, str]]:
    """Match pinned Levistock expressions to the project's dated pool parser."""
    evidence = json.loads(EVIDENCE.read_text(encoding="utf-8"))
    method = evidence["levistock_methods"]["stock_zt_pool_em"]
    expected = {
        "first_zt_time": ("str(item.get('fbt', ''))", "fbt", "first_limit_time"),
        "last_zt_time": ("str(item.get('lbt', ''))", "lbt", "last_limit_time"),
        "open_times": ("item.get('zbc', '-')", "zbc", "broken_count"),
    }
    with (INVENTORY / "document_candidates.csv").open(encoding="utf-8", newline="") as stream:
        candidates = list(csv.DictReader(stream))
    result = {}
    for code, (expression, upstream_key, project_field) in expected.items():
        matching = [
            row
            for row in candidates
            if row["historical_source"] == "Levistock历史未归属"
            and row["code"] == code
            and row["document_section"] == "Levistock method table"
        ]
        if (
            method["provider"] != "eastmoney"
            or method["endpoint"] != "push2ex.eastmoney.com/getTopicZTPool"
            or method["client_field_expressions"].get(code) != expression
            or len(matching) != 1
            or matching[0]["candidate_method"] != "stock_zt_pool_em"
        ):
            raise ValueError(f"unconfirmed Eastmoney pool binding: {code}")
        result[code] = {
            "endpoint": method["endpoint"],
            "upstream_key": upstream_key,
            "project_identity": f"东财-push2ex::{project_field}",
        }
    return result


def corroborated_ftshare_documentary_bindings() -> dict[str, dict[str, str]]:
    """Match historical FTShare labels with the provider's pinned API documentation.

    This establishes a service contract candidate, not the underlying provider or
    the provenance of a historical project record.
    """
    evidence = json.loads(
        (EVIDENCE.parent / "ftshare_documentary_evidence.json").read_text("utf-8")
    )
    with (INVENTORY / "document_candidates.csv").open(encoding="utf-8", newline="") as stream:
        candidates = list(csv.DictReader(stream))
    methods: dict[str, set[str]] = collections.defaultdict(set)
    for row in candidates:
        if (
            row["historical_source"] == "Levistock历史未归属"
            and row["document_section"] == "FTShare mirror"
        ):
            methods[row["code"]].add(row["candidate_method"])
    result = {}
    for code, names in methods.items():
        # This legacy identity was already retired after a separate ambiguity review.
        if code == "turnover_rate":
            continue
        matches = [
            name
            for name in names
            if name in evidence["methods"] and code in evidence["methods"][name]["fields"]
        ]
        if len(matches) == 1:
            name = matches[0]
            spec = evidence["methods"][name]
            result[code] = {"method": name, "endpoint": spec["endpoint"], "document": spec["path"]}
    return result


def xuangubao_legacy_scope_conflicts() -> dict[str, str]:
    """Identify historical KPL identities whose explicit table names another provider.

    Require a single historical interface and an explicit Xuangubao row in the
    frozen section. A third-party table does not establish a runtime mapping.
    """
    with (INVENTORY / "document_candidates.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    methods: dict[str, set[str]] = collections.defaultdict(set)
    for row in rows:
        if row["historical_source"] == "开盘啦(kpl)" and row["document_section"] == "12.17":
            methods[row["code"]].add(row["candidate_method"])
    return {
        code: next(iter(names))
        for code, names in methods.items()
        if code != "fields"
        and len(names) == 1
        and next(iter(names)) in OTHER_PROVIDERS
        and OTHER_PROVIDERS[next(iter(names))] == "xuangubao"
    }


def xuangubao_query_parameter_conflicts() -> dict[str, str]:
    """Return parameters mistakenly extracted from the Xuangubao URL table."""
    return (
        {"fields": "market_indicator/line"}
        if xuangubao_legacy_scope_conflicts().get("rise_count") == "market_indicator/line"
        else {}
    )


def kpl_request_role_conflicts() -> dict[str, str]:
    """Return reviewed historical request parameters and non-response text."""
    evidence = json.loads((EVIDENCE.parent / "kpl_request_roles.json").read_text("utf-8"))
    return {
        **{
            code: "请求参数，见固定版本接口 URL：" + ", ".join(names)
            for code, names in evidence["roles"].items()
        },
        **evidence["non_field_text"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--bindings-output", type=Path)
    parser.add_argument("--eastmoney-bindings-output", type=Path)
    parser.add_argument("--ftshare-bindings-output", type=Path)
    args = parser.parse_args()
    rows = build()
    with args.output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=["source", "code", "state", "candidates", "other_documented_candidates"],
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)
    print(dict(collections.Counter(row["state"] for row in rows)))
    if args.bindings_output:
        with args.bindings_output.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(
                stream,
                fieldnames=["source", "code", "endpoint", "response_path"],
                lineterminator="\n",
            )
            writer.writeheader()
            for code, binding in sorted(corroborated_kpl_bindings().items()):
                writer.writerow({"source": "开盘啦(kpl)", "code": code, **binding})
    if args.eastmoney_bindings_output:
        with args.eastmoney_bindings_output.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(
                stream,
                fieldnames=["source", "code", "endpoint", "upstream_key", "project_identity"],
                lineterminator="\n",
            )
            writer.writeheader()
            for code, binding in sorted(corroborated_eastmoney_pool_bindings().items()):
                writer.writerow({"source": "Levistock历史未归属", "code": code, **binding})
    if args.ftshare_bindings_output:
        with args.ftshare_bindings_output.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(
                stream,
                fieldnames=["source", "code", "method", "endpoint", "document"],
                lineterminator="\n",
            )
            writer.writeheader()
            for code, binding in sorted(corroborated_ftshare_documentary_bindings().items()):
                writer.writerow({"source": "Levistock历史未归属", "code": code, **binding})


if __name__ == "__main__":
    main()
