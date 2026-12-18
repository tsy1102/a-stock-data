"""Inspect the documented interface scopes of ambiguous historical leaf identities."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "docs/field_source_reference.md"
EVIDENCE = (
    ROOT / "docs/field_verification/research/20261218_interface_attribution/upstream_evidence.json"
)


def audit(reference: str, evidence: dict) -> dict[str, list[dict[str, str]]]:
    """Keep historical section labels and client slots separate from official semantics."""
    sections: dict[str, list[str]] = {}
    section = ""
    for line in reference.splitlines():
        if line.startswith("#"):
            section = line.lstrip("# ").split(" ", 1)[0]
        if line.startswith("|"):
            sections.setdefault(section, []).append(line)

    result: dict[str, list[dict[str, str]]] = {}
    for code, historical_name, slot in (
        ("market_cap", "market_cap", "row[10]"),
        ("turnover_rate", "turnover_rate", "row[9]"),
    ):
        review_rows = [line for line in sections["12.10.4"] if historical_name in line]
        ranking_rows = [line for line in sections["12.10.7"] if historical_name in line]
        method = evidence["levistock_methods"]["sector_ranking_kph"]
        assert len(review_rows) == len(ranking_rows) == 1
        assert slot in method["client_field_expressions"][code]
        result[code] = [
            {
                "section": "12.10.4",
                "scope": "GetPlateInfo_w38 / HisLimitResumption",
                "row": review_rows[0],
            },
            {
                "section": "12.10.7",
                "scope": f"sector_ranking_kph / {method['endpoint']} / {slot}",
                "row": ranking_rows[0],
            },
        ]
    theme = [line for line in sections["12.17.1"] if "| Theme/InfoBKR |" in line]
    homepage = [line for line in sections["12.17.1"] if "| Index/NewGetList |" in line]
    assert len(theme) == len(homepage) == 1 and "Theme" in homepage[0]
    result["Theme"] = [
        {"section": "12.17.1", "scope": "Theme / InfoBKR (interface)", "row": theme[0]},
        {"section": "12.17.1", "scope": "Index / NewGetList (response field)", "row": homepage[0]},
    ]
    return result


def main() -> None:
    evidence = json.loads(EVIDENCE.read_text(encoding="utf-8"))
    print(
        json.dumps(
            audit(REFERENCE.read_text(encoding="utf-8"), evidence), ensure_ascii=False, indent=2
        )
    )


if __name__ == "__main__":
    main()
