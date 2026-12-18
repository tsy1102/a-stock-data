"""Inventory exact historical field names against retained raw paths without assigning semantics."""

from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from stock_common.levistock_contracts import QUARANTINED_CANDIDATES

ROOT = Path(__file__).resolve().parents[1]
VERIFY = ROOT / "docs/field_verification"
TARGETS = ("Levistock历史未归属", "开盘啦(kpl)")
FILES = ("raw_kpl.json", "raw_market_sources.json", "raw_kph.json", "levistock_candidate_raw.json")


def document_candidates(codes: set[str]) -> dict[str, list[tuple[str, str, int]]]:
    """Find explicitly named interface rows in the immutable historical documentation.

    These are candidates only. A shared token does not prove that an old registry
    identity originated from the interface named by the row.
    """
    result: dict[str, list[tuple[str, str, int]]] = collections.defaultdict(list)
    archive = ROOT / "docs/field_source_reference.md"
    section = ""
    for number, line in enumerate(archive.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("#"):
            section = line.lstrip("# ").split(" ", 1)[0]
        if section not in {"12.17", "12.17.1", "12.21.1"} or not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) < 3 or not cells[0] or cells[0].startswith(":"):
            continue
        if section == "12.21.1":
            # This table has two index/name pairs per row.
            for index in (0, 3):
                if index + 1 < len(cells):
                    slot, field = cells[index : index + 2]
                    if re.fullmatch(r"\[\d+\]", slot) and field in codes:
                        result[field].append((section, f"ZhiShuStockList_W8{slot}", number))
            continue
        # The first column names the interface, not a returned field. Do not
        # treat incidental prose such as FAIL or parameter values as fields.
        if not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*(?:/[A-Za-z_0-9+]+)*", cells[0].strip("`")):
            continue
        field_text = cells[2]
        if section == "12.17.1":
            # Only explicit slash-separated field lists qualify as labels.
            if not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*(?:/[A-Za-z_][A-Za-z_0-9]*)+", field_text):
                continue
            fields = set(field_text.split("/"))
            for code in sorted(codes & fields):
                result[code].append((section, cells[0].strip("`"), number))
            continue
        for code in codes:
            if re.search(r"(?<![A-Za-z0-9_])" + re.escape(code) + r"(?![A-Za-z0-9_])", field_text):
                result[code].append((section, cells[0].strip("`"), number))
    levi = ROOT / "docs/verify/levistock_field_verify.md"
    for number, line in enumerate(levi.read_text(encoding="utf-8").splitlines(), 1):
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) < 3 or not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", cells[0]):
            continue
        fields = {field.strip() for field in cells[2].split(",")}
        for code in sorted(codes & fields):
            result[code].append(("Levistock method table", cells[0], number))
    mirror = ROOT / "docs/verify/ftshare_fields_mirror.md"
    method = ""
    for number, line in enumerate(mirror.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("## "):
            method = line[3:].split("（", 1)[0].strip()
        if not method or not line.startswith("- 字段("):
            continue
        for code in codes:
            if re.search(r"(?<![A-Za-z0-9_])" + re.escape(code) + r"(?![A-Za-z0-9_])", line):
                result[code].append(("FTShare mirror", method, number))
    return result


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def walk(value: object, path: str = ""):
    if isinstance(value, dict):
        for key, child in value.items():
            current = f"{path}.{key}" if path else str(key)
            yield str(key), current
            yield from walk(child, current)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child, path + "[]")


def normalize_location(filename: str, full: str) -> str:
    """Replace stock IDs only at the known stock-map boundary."""
    parts = full.split(".")
    if filename in ("raw_kpl.json", "raw_kph.json") and len(parts) > 2 and parts[0] == "stocks":
        parts[1] = "{stock}"
    return ".".join(parts)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    registry = json.loads((VERIFY / "field_registry.json").read_text(encoding="utf-8"))
    targets = sorted(
        (r["source"], r["code"])
        for r in registry["source_fields"]
        if r["source"] in TARGETS and r["status"] == "unverified"
    )
    codes = {code for _, code in targets}
    observations: dict[tuple[str, str, str, str], collections.Counter[str]] = (
        collections.defaultdict(collections.Counter)
    )
    manifest = []
    for folder in sorted(VERIFY.glob("20??????")):
        if folder.name < "20261015" or not folder.is_dir():
            continue
        meta_path = folder / "meta.json"
        if not meta_path.is_file():
            continue
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if str(meta.get("data_date", "")).replace("-", "") != folder.name:
            continue
        for filename in FILES:
            path = folder / filename
            if not path.is_file():
                continue
            raw = json.loads(path.read_text(encoding="utf-8"))
            if filename == "levistock_candidate_raw.json":
                probe = raw.get("probe") or {}
                if probe.get("status") != "observed":
                    continue
                candidate_id = probe.get("candidate_id")
                if isinstance(candidate_id, str) and candidate_id in QUARANTINED_CANDIDATES:
                    continue
                scope = f"levistock:{probe.get('provider_family', '?')}:{probe.get('adapter', '?')}"
                phase = "probe_observation"
            else:
                name = {
                    "raw_kpl.json": "kpl",
                    "raw_kph.json": "kph",
                    "raw_market_sources.json": "market_sources",
                }[filename]
                source = (meta.get("sources") or {}).get(name) or {}
                if source.get("status") != "ok":
                    continue
                scope = name
                phase = str(source.get("data_market_phase", "unknown"))
            manifest.append(
                {
                    "date": folder.name,
                    "file": filename,
                    "scope": scope,
                    "phase": phase,
                    "raw_sha256": digest(path),
                    "meta_sha256": digest(meta_path),
                }
            )
            value = raw.get("payload") if filename == "levistock_candidate_raw.json" else raw
            for key, full in walk(
                value, "payload" if filename == "levistock_candidate_raw.json" else ""
            ):
                if key not in codes:
                    continue
                # Keep provider-specific roots and array paths, collapse stock identifiers.
                location = normalize_location(filename, full)
                observations[(key, scope, location, phase)][folder.name] += 1
    args.output.mkdir(parents=True, exist_ok=True)
    candidates = document_candidates(codes)
    with (args.output / "document_candidates.csv").open(
        "w", encoding="utf-8", newline=""
    ) as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            ["historical_source", "code", "document_section", "candidate_method", "line"]
        )
        for source, code in targets:
            for section, method, line in candidates.get(code, []):
                writer.writerow([source, code, section, method, line])
    with (args.output / "paths.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            [
                "historical_source",
                "code",
                "observed_scope",
                "observed_path",
                "phase",
                "dates",
                "occurrences",
                "first_date",
                "last_date",
            ]
        )
        for source, code in targets:
            found = [
                (scope, path, phase, counts)
                for (key, scope, path, phase), counts in observations.items()
                if key == code
            ]
            if not found:
                writer.writerow([source, code, "", "", "", 0, 0, "", ""])
            for scope, observed_path, phase, counts in sorted(found):
                writer.writerow(
                    [
                        source,
                        code,
                        scope,
                        observed_path,
                        phase,
                        len(counts),
                        sum(counts.values()),
                        min(counts),
                        max(counts),
                    ]
                )
    (args.output / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"targets={len(targets)} observed_names={len({key for key, *_ in observations})} archives={len(manifest)}"
    )


if __name__ == "__main__":
    main()
