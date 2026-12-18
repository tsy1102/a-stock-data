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
        if endpoints:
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


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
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


if __name__ == "__main__":
    main()
