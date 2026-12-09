"""Revalidate flat ZHB tdxstat aliases against nested stat and official SSE/SZSE rows."""

from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

ROOT = Path("docs/field_verification")
CAPTURE_MIN = "20261015"
PUBLIC_ROWS = ROOT / "research/20261209_verified_revalidation/batch03_market_public_rows.csv"
CASES = ROOT / "research/20261209_verified_revalidation/batch03_market_cases.csv"
OUT = ROOT / "research/20261209_verified_revalidation/batch03_zhb_alias_official_audit.csv"
FIELDS = {"change_pct": 0, "change_pct_1d": 1, "change_pct_2d": 2}
EVENTS = {
    ("601288", "20261021"),
    ("300788", "20261030"),
    ("301190", "20261118"),
}


def day(value: object) -> str:
    value = str(value or "").replace("-", "")
    return value[:8] if len(value) >= 8 else ""


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def main() -> None:
    public_bytes = PUBLIC_ROWS.read_bytes()
    case_evidence: dict[tuple[str, str, str], list[dict[str, str]]] = defaultdict(list)
    with CASES.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["identity"].startswith("ZHB-tdxstat::stat.change_pct"):
                case_evidence[(row["code"], row["date"], row["identity"])].append(row)
    public_rows: dict[str, dict[str, dict[str, str]]] = defaultdict(dict)
    with PUBLIC_ROWS.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            public_rows[row["code"]][row["date"]] = row
    trading_dates = {code: sorted(values) for code, values in public_rows.items()}

    observations: dict[tuple[str, str, str], list[dict[str, object]]] = defaultdict(list)
    row_date_mismatches: list[tuple[str, str, str, str]] = []
    folders = sorted(
        path
        for path in ROOT.iterdir()
        if path.is_dir() and path.name.isdigit() and path.name >= CAPTURE_MIN
    )
    archived_raw_files = 0
    for folder in folders:
        raw_path = folder / "raw_zhb.json"
        if not raw_path.is_file():
            continue
        archived_raw_files += 1
        raw_bytes = raw_path.read_bytes()
        raw = json.loads(raw_bytes.decode("utf-8-sig"))
        archived_date = day(raw.get("zhb_date"))
        archive_sha = hashlib.sha256(raw_bytes).hexdigest().upper()
        meta_path = folder / "meta.json"
        meta_sha = sha256(meta_path) if meta_path.is_file() else ""
        meta = json.loads(meta_path.read_text(encoding="utf-8-sig")) if meta_path.is_file() else {}
        zhb_meta_date = day(meta.get("zhb_data_date"))
        zhb_source_date = day(meta.get("sources", {}).get("zhb", {}).get("as_of_date"))
        if not archived_date or archived_date != zhb_meta_date or archived_date != zhb_source_date:
            row_date_mismatches.append(
                (folder.name, "<archive-date>", archived_date, zhb_meta_date or zhb_source_date)
            )
            continue
        # The ZHB archive date is the source snapshot date. Exclude archives
        # before the retention floor even when their per-stock record date is newer.
        if archived_date < CAPTURE_MIN:
            continue
        stocks = raw.get("stocks", {})
        if not isinstance(stocks, dict):
            continue

        for code, record in stocks.items():
            if code not in public_rows or not isinstance(record, dict):
                continue
            stat = record.get("stat")
            full = record.get("full")
            if not isinstance(stat, dict) or not isinstance(full, dict):
                continue
            source_date = day(stat.get("date"))
            full_date = day(full.get("date"))
            if not source_date or full_date != source_date:
                row_date_mismatches.append((folder.name, code, archived_date, source_date))
                continue
            if source_date < CAPTURE_MIN or source_date not in public_rows[code]:
                continue

            dates = trading_dates[code]
            current_index = dates.index(source_date)
            for field, offset in FIELDS.items():
                if current_index < offset:
                    continue
                target_date = dates[current_index - offset]
                if target_date < CAPTURE_MIN:
                    continue
                public = public_rows[code][target_date]
                reference = Decimal(public["quote_pct"])
                identity = f"ZHB-tdxstat::stat.{field}"
                case_rows = case_evidence.get((code, target_date, identity), [])
                case_signatures = {
                    (
                        item["public_url"],
                        item["public_sha256"],
                        item["reference"],
                        item["event_filing"],
                        item["public_accessed_utc"],
                    )
                    for item in case_rows
                }
                if len(case_signatures) > 1:
                    raise SystemExit(
                        f"official evidence conflicts for {identity} {code} {target_date}"
                    )
                if case_signatures:
                    public_url, public_sha, reported_reference, event_filing, accessed_utc = next(
                        iter(case_signatures)
                    )
                    if Decimal(reported_reference) != reference:
                        raise SystemExit(
                            f"official public rows/cases mismatch for {identity} {code} {target_date}"
                        )
                else:
                    public_url = public_sha = event_filing = accessed_utc = ""
                alias_value = full.get(field)
                anchor_value = stat.get(field)
                if alias_value is None or anchor_value is None:
                    continue
                alias_decimal = Decimal(str(alias_value))
                anchor_decimal = Decimal(str(anchor_value))
                observations[(field, code, target_date)].append(
                    {
                        "archive_date": folder.name,
                        "archive_data_date": archived_date,
                        "source_date": source_date,
                        "alias": alias_decimal,
                        "anchor": anchor_decimal,
                        "reference": reference,
                        "reference_url": public_url,
                        "reference_sha256": public_sha,
                        "reference_accessed_utc": accessed_utc,
                        "event_filing": event_filing,
                        "raw_sha256": archive_sha,
                        "meta_sha256": meta_sha,
                        "raw_path": raw_path.as_posix(),
                    }
                )

    if row_date_mismatches:
        raise SystemExit(f"ZHB source-date mismatch: {row_date_mismatches[:5]}")

    rows = []
    summary: dict[str, Counter[str]] = defaultdict(Counter)
    event_reports: dict[str, set[str]] = defaultdict(set)
    date_sets: dict[str, set[str]] = defaultdict(set)
    stock_sets: dict[str, set[str]] = defaultdict(set)
    duplicate_observations: dict[str, int] = Counter()

    for (field, code, target_date), captures in sorted(observations.items()):
        signatures = {
            (
                item["alias"],
                item["anchor"],
                item["reference"],
                item["reference_url"],
                item["reference_sha256"],
            )
            for item in captures
        }
        if len(signatures) != 1:
            result = "duplicate_capture_conflict"
        else:
            alias, anchor, reference, _, _ = next(iter(signatures))
            result = "match" if alias == anchor == reference else "residual"
        first = captures[0]
        identity = f"ZHB-tdxstat::{field}"
        rows.append(
            {
                "identity": identity,
                "stock": code,
                "official_trading_date": target_date,
                "zhb_archive_data_date": first["archive_data_date"],
                "zhb_record_date": first["source_date"],
                "full_alias_value": str(first["alias"]),
                "nested_stat_value": str(first["anchor"]),
                "official_quote_pct": str(first["reference"]),
                "archive_observations": len(captures),
                "archive_dates": "|".join(str(item["archive_date"]) for item in captures),
                "raw_sha256": "|".join(str(item["raw_sha256"]) for item in captures),
                "meta_sha256": "|".join(str(item["meta_sha256"]) for item in captures),
                "official_reference_url": first["reference_url"],
                "official_reference_sha256": first["reference_sha256"],
                "official_accessed_utc": first["reference_accessed_utc"],
                "event_filing": first["event_filing"],
                "result": result,
            }
        )
        summary[field][result] += 1
        summary[field]["archive_observations"] += len(captures)
        date_sets[field].add(target_date)
        stock_sets[field].add(code)
        if first["event_filing"]:
            event_reports[field].add(str(first["event_filing"]))
        duplicate_observations[field] += max(0, len(captures) - 1)

    if not rows:
        raise SystemExit("No qualified alias observations found.")
    with OUT.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    print(
        f"archives={archived_raw_files} public_rows_sha256={hashlib.sha256(public_bytes).hexdigest().upper()}"
    )
    print(f"qualified_unique_pairs={len(rows)} audit_sha256={sha256(OUT)}")
    for field in sorted(FIELDS):
        print(
            f"ZHB-tdxstat::{field}",
            dict(summary[field]),
            f"dates={len(date_sets[field])}",
            f"range={min(date_sets[field])}..{max(date_sets[field])}",
            f"stocks={len(stock_sets[field])}",
            f"issuer_filings={len(event_reports[field])}",
            f"repeat_archive_observations={duplicate_observations[field]}",
            f"event_days={sorted(EVENTS & {(code, date) for (f, code, date) in observations if f == field})}",
        )


if __name__ == "__main__":
    main()
