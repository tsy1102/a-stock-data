"""Independent archived day-market replay; run from the repository root."""

import csv
import hashlib
import json
import re
import struct
from collections import Counter, defaultdict
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

CAPTURE = Path("docs/field_verification")
SZSE = Path(".tmp/verified_revalidation_batch03_szse")
EXCHANGE = Path(".tmp/verified_revalidation_batch03_exchange")
OUT = Path(".tmp/verified_revalidation_batch03_results")
SINA = "新浪(hq.sinajs)"
TENCENT = "腾讯(qt.gtimg)"
ELTDX = "TDX-eltdx(适配层)"
STAT = "ZHB-tdxstat"
STAT2 = "ZHB-tdxstat2"
EVENTS = {
    ("601288", "20261021"): (
        D("0.1297"),
        "https://www.abchina.com/cn/AboutABC/investor_relations/announcements/a-announcement/202610/P020261013646259582955.pdf#page=1",
    ),
    ("300788", "20261030"): (
        D("0.102"),
        "https://static.cninfo.com.cn/finalpage/2026-10-23/1225620807.PDF#page=2",
    ),
    ("301190", "20261118"): (
        D("0.2870213"),
        "https://static.cninfo.com.cn/finalpage/2026-11-11/1225667384.PDF#page=1",
    ),
}
STAR = {"688553", "688589", "688327"}


def as_day(raw):
    x = str(raw).replace("-", "")[:8]
    return x if re.fullmatch(r"20\d{6}", x) else ""


def decimal(value):
    try:
        x = D(str(value))
        return x if x.is_finite() else None
    except ArithmeticError:
        return None


def read_json(path):
    payload = path.read_bytes()
    return payload, json.loads(payload[payload.index(b"{") : payload.rindex(b"}") + 1])


def put(csvname, fields, rows):
    with (OUT / csvname).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def main():
    OUT.mkdir(exist_ok=True)
    quotes, sources = {}, {}
    public_rows = []
    candidates = [("SZSE", p) for p in SZSE.glob("*.json") if p.stem.isdigit()]
    candidates += [
        (p.stem.split("_")[0], p)
        for p in EXCHANGE.glob("*.json")
        if re.fullmatch(r"(?:SSE|SZSE)_\d{6}", p.stem)
    ]
    for venue, p in sorted(candidates):
        code = p.stem.split("_")[-1]
        if code in {"000001", "399001", "399006"}:
            continue  # index volume has a different scope
        meta = json.loads(p.with_stem(p.stem + "_meta").read_text(encoding="utf-8-sig"))
        data, obj = read_json(p)
        digest = hashlib.sha256(data).hexdigest()
        assert digest == meta["sha256"], p
        if venue == "SZSE":
            assert obj["data"]["code"] == code
            rows = obj["data"]["picupdata"]
        else:
            assert obj["code"] == code
            rows = obj["kline"]
        assert code not in quotes
        quotes[code] = {}
        sources[code] = (venue, meta["url"], digest, meta["accessed_at"])
        previous = None
        for row in rows:
            date = as_day(row[0])
            if date >= "20261209":  # fixed completed-session evidence window
                continue
            assert date and date not in quotes[code]
            if venue == "SZSE":
                op, cl, lo, hi, change, pct, vol, amt = map(D, map(str, row[1:]))
            else:
                op, hi, lo, cl, vol, amt = map(D, map(str, row[1:]))
                change = cl - previous if previous is not None else None
                pct = (
                    (change / previous * 100).quantize(D(".01"), rounding=ROUND_HALF_UP)
                    if previous and change is not None
                    else None
                )
            q = dict(
                open=op,
                close=cl,
                low=lo,
                high=hi,
                chg=change,
                pct=pct,
                vol=vol,
                amt=amt,
                preceding_close=previous,
            )
            # Reference-price semantics are intentionally not inferred from historical chart change.
            if None not in (change, previous) and cl - change == previous:
                q["unadjusted_base"] = previous
            if previous and "unadjusted_base" in q:
                distribution, _ = EVENTS.get((code, date), (D(0), ""))
                base = (previous - distribution).quantize(D(".01"), rounding=ROUND_HALF_UP)
                q["quote_base"] = base
                q["quote_chg"] = cl - base
                q["quote_pct"] = ((cl - base) / base * 100).quantize(
                    D(".01"), rounding=ROUND_HALF_UP
                )
            quotes[code][date] = q
            previous = cl
            if "20261008" <= date:
                public_rows.append(
                    dict(venue=venue, code=code, date=date, **{k: v for k, v in q.items()})
                )

    # Separate missing values, sample mismatches, and restricted precision.
    # Use half of public display units (with ties), not relative percentage tolerances.
    obs, hashes, ignored = [], {}, Counter()

    def put_obs(
        provider, field, stock, date, actual, fieldkind, raw_path, location, scale=1, mode="plain"
    ):
        q = quotes[stock].get(date)
        if (
            date < "20261015"
            or q is None
            or q.get(fieldkind) is None
            or actual is None
            or actual == ""
        ):
            ignored[(provider, field, "missing_value_or_reference")] += 1
            return
        raw = decimal(actual)
        if raw is None:
            ignored[(provider, field, "non_numeric")] += 1
            return
        a, e = raw * D(scale), q[fieldkind]
        venue, url, digest, accessed = sources[stock]
        if fieldkind == "vol":
            if venue == "SZSE" and mode in {"shares", "exact_lots"}:
                e, tolerance = e * 100, D(50)
                if mode == "exact_lots":
                    a *= 100
                rule = "SZSE whole-lot display; <= 50 shares"
            elif venue == "SSE" and mode in {"rounded_lots", "truncated_lots", "exact_lots"}:
                if mode == "truncated_lots":
                    e, tolerance = e // 100, D(0)
                elif mode == "rounded_lots":
                    e, tolerance = (e / 100).quantize(D(1), rounding=ROUND_HALF_UP), D(0)
                else:
                    a *= 100
                    tolerance = D(0)
                rule = "SSE raw shares compared in declared representation"
            elif venue == "SZSE" and mode == "truncated_lots":
                # Rounded public lots cannot distinguish floor from nearest lot.
                tolerance = D(1)
                rule = "SZSE rounded lots; floor may be one lot lower"
            else:
                tolerance = D(0)
                rule = "exchange volume in native precision"
        elif fieldkind == "amt":
            if mode == "f32":

                def f32(v):
                    return D.from_float(struct.unpack("<f", struct.pack("<f", float(v)))[0])

                bounds = {f32(e - D(".5")), f32(e + D(".5")), f32(e)}
                e = min(bounds, key=lambda x: (abs(x - a), x))
                tolerance = D(0)
                rule = "exchange integer CNY projected into binary32"
            else:
                tolerance = {"scaled": D("5000.5"), "scaled_2dp": D("50.5")}.get(mode, D(".5"))
                rule = "half display unit after CNY conversion"
        else:
            tolerance = D(0)
            rule = "equal at displayed precision"
        delta = a - e
        match = abs(delta) <= tolerance
        if venue == "SZSE" and fieldkind == "vol" and mode == "truncated_lots":
            match = delta in {D(0), D(-1)}
        obs.append(
            dict(
                identity=f"{provider}::{field}",
                venue=venue,
                code=stock,
                date=date,
                archive=raw_path.as_posix(),
                location=location,
                archive_sha256=hashes[raw_path],
                public_url=url,
                public_sha256=digest,
                event_filing=EVENTS.get((stock, date), (None, ""))[1],
                public_accessed_utc=accessed,
                concept=fieldkind,
                raw=str(actual),
                compared_value=str(a),
                reference=str(e),
                residual=str(delta),
                criterion=rule,
                outcome="match" if match else "residual",
            )
        )

    sina = {
        1: ("open", 1, "plain"),
        2: ("quote_base", 1, "plain"),
        3: ("close", 1, "plain"),
        4: ("high", 1, "plain"),
        5: ("low", 1, "plain"),
        8: ("vol", 1, "shares"),
        9: ("amt", 1, "plain"),
    }
    tencent = {
        3: ("close", 1, "plain"),
        4: ("quote_base", 1, "plain"),
        5: ("open", 1, "plain"),
        6: ("vol", 1, "rounded_lots"),
        31: ("quote_chg", 1, "plain"),
        32: ("quote_pct", 1, "plain"),
        33: ("high", 1, "plain"),
        34: ("low", 1, "plain"),
        36: ("vol", 1, "rounded_lots"),
        37: ("amt", 10000, "scaled"),
    }
    kline = {k: (k, 1, "plain") for k in ("open", "close", "high", "low")}
    kline.update(
        {k + "_price_milli": (k, D(".001"), "plain") for k in ("open", "close", "high", "low")}
    )
    kline.update(
        last_close_price_milli=("unadjusted_base", D(".001"), "plain"),
        volume_wire_value=("vol", 1, "shares"),
        volume_lots=("vol", 1, "exact_lots"),
        amount=("amt", 1, "f32"),
    )

    for p in sorted(CAPTURE.iterdir()):
        if not (
            p.is_dir() and re.fullmatch(r"20\d{6}", p.name) and "20261015" <= p.name <= "20261208"
        ):
            continue
        for kind in ("sina", "tencent", "eltdx", "zhb"):
            raw_path = p / f"raw_{kind}.json"
            if not raw_path.is_file():
                continue
            meta_path = p / "meta.json"
            meta = json.loads(meta_path.read_bytes()) if meta_path.is_file() else {}
            el_start = str(
                meta.get("sources", {}).get(kind, {}).get("source_capture_started_at")
                or meta.get("start")
                or ""
            )
            rawfile = raw_path.read_bytes()
            payload = json.loads(rawfile)
            hashes[raw_path] = hashlib.sha256(rawfile).hexdigest()
            for stock, rec in (payload.get("stocks") or {}).items():
                if stock not in quotes or not isinstance(rec, dict):
                    continue
                root = f"stocks.{stock}"
                if kind in {"sina", "tencent"}:
                    f = rec.get("fields")
                    if not isinstance(f, list) or len(f) < (38 if kind == "tencent" else 32):
                        continue
                    ts = str(f[30])
                    date = as_day(ts)
                    tm = str(f[31]).replace(":", "") if kind == "sina" else ts[8:14]
                    if not (date and tm.isdigit() and "150000" <= tm <= "235959"):
                        ignored[(kind, "all", "not_final_timestamp")] += 1
                        continue
                    for field, (meaning, scale, mode) in (
                        sina if kind == "sina" else tencent
                    ).items():
                        if kind == "tencent" and field in {6, 36} and stock in STAR:
                            mode = "shares"
                        put_obs(
                            SINA if kind == "sina" else TENCENT,
                            f"[{field}]",
                            stock,
                            date,
                            f[field],
                            meaning,
                            raw_path,
                            f"{root}.fields[{field}]",
                            scale,
                            mode,
                        )
                elif kind == "eltdx":
                    for i, bar in enumerate(rec.get("kline_day") or ()):
                        ts = str(bar.get("time") or "")
                        if not re.fullmatch(r"20\d{2}-\d{2}-\d{2}T15:00:00\+08:00", ts):
                            continue
                        date = as_day(ts)
                        capture_day = as_day(el_start)
                        if (
                            not capture_day
                            or date > capture_day
                            or (date == capture_day and el_start[11:19] < "15:30:00")
                        ):
                            ignored[(kind, "all", "ongoing_or_unknown_capture_date")] += 1
                            continue
                        for field, (meaning, scale, mode) in kline.items():
                            put_obs(
                                ELTDX,
                                field,
                                stock,
                                date,
                                bar.get(field),
                                meaning,
                                raw_path,
                                f"{root}.kline_day[{i}].{field}",
                                scale,
                                mode,
                            )
                else:
                    trading = sorted(quotes[stock])
                    for name, provider, meaning, field, scale in [
                        ("stat", STAT, "quote_pct", "change_pct", 1),
                        ("stat2", STAT2, "amt", "amount", 10000),
                    ]:
                        row = rec.get(name)
                        if not isinstance(row, dict) or str(row.get("code")) != stock:
                            continue
                        date = as_day(row.get("date"))
                        if date not in trading:
                            continue
                        current = trading.index(date)
                        for offset, suffix in enumerate(("", "_1d", "_2d")):
                            if current < offset:
                                continue
                            actual_date = trading[current - offset]
                            if (
                                meaning == "quote_pct"
                                and quotes[stock][actual_date].get("quote_pct") is None
                            ):
                                continue
                            key = field + suffix
                            put_obs(
                                provider,
                                f"{name}.{key}",
                                stock,
                                actual_date,
                                row.get(key),
                                meaning,
                                raw_path,
                                f"{root}.{name}.{key}",
                                scale,
                                "scaled_2dp" if meaning == "amt" else "plain",
                            )

    # Repeated file captures are useful corroboration, not new independent code/day pairs.
    groups = defaultdict(list)
    for row in obs:
        groups[row["identity"]].append(row)
    summary = []
    for identity, records in sorted(groups.items()):
        counts = Counter(x["outcome"] for x in records)
        distinct = {(x["venue"], x["code"], x["date"]) for x in records}
        bad = [x for x in records if x["outcome"] == "residual"]
        summary.append(
            dict(
                identity=identity,
                matches=counts["match"],
                residuals=counts["residual"],
                code_days=len(distinct),
                venues="+".join(sorted({x[0] for x in distinct})),
                sample_residuals=";".join(
                    f"{x['code']}:{x['date']}:{x['residual']}" for x in bad[:3]
                ),
            )
        )
    for name, rows in [
        ("public_rows.csv", public_rows),
        ("observations.csv", obs),
        ("summary.csv", summary),
    ]:
        assert rows, name
        put(
            name,
            (
                list(rows[0])
                if name != "public_rows.csv"
                else sorted(set().union(*(set(x) for x in rows)))
            ),
            rows,
        )
    print("Public securities", len(quotes), "archived files", len(hashes), "observations", len(obs))
    print(
        "Unique observed securities",
        len({x["code"] for x in obs}),
        "date span",
        min(x["date"] for x in obs),
        max(x["date"] for x in obs),
    )
    print("Excluded/noneligible", sum(ignored.values()))
    for row in summary:
        print(
            row["identity"],
            row["matches"],
            row["residuals"],
            row["code_days"],
            row["venues"],
            row["sample_residuals"],
        )


if __name__ == "__main__":
    main()
