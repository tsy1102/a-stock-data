"""Replay the 2026-12-09 ZHB versus issuer-report revalidation from retained ZIPs."""

import csv
import hashlib
from datetime import date
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile

BASE = Path("docs/field_verification/research/20261209_verified_revalidation")
ISSUERS = {
    "600519": (
        "1",
        "2026-10-31/1225649896",
        {14: "64324824599.18", 16: "147652442.32", 24: "49926813769.81", 25: "2084485744.75"},
    ),
    "000002": (
        "0",
        "2026-10-30/1225644984",
        {14: "-21537523659.32", 16: "331453561.16", 24: "52446036708.82", 25: "65888844417.49"},
    ),
    "002594": (
        "0",
        "2026-10-30/1225641442",
        {
            14: "21003793000",
            16: "36277138000",
            24: "30988011000",
            25: "92946398000",
            34: "17080815000",
        },
    ),
    "300750": (
        "0",
        "2026-10-21/1225613175",
        {14: "57875782000", 16: "18516986000", 24: "369813786000", 25: "40668908000"},
    ),
    "000001": ("0", "2026-10-24/1225620609", {14: "39124000000", 34: "80000000000"}),
}
ALIAS = {
    14: "net_profit_kcf",
    16: "rd_input_fee",
    24: "cash_reserve_wan",
    25: "pre_receive_zj",
    34: "other_qy_jzc",
}


def write_csv(name, header, rows):
    with (BASE / name).open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main():
    import sys

    sys.path.insert(0, str(Path.cwd()))
    from core.zhb_client import ZhbData

    archives = sorted(
        p
        for p in Path("cache/zhb").glob("zhb_2026????.zip")
        if "20261106" <= p.stem[4:] <= "20261207"
    )
    if len(archives) != 22:
        raise ValueError(f"Expected 22 archives, found {len(archives)}")
    samples = []
    for p in archives:
        data_day = p.stem[4:]
        with ZipFile(p) as z:
            raw = z.read("tdxstat.cfg")
        raw_hash = hashlib.sha256(raw).hexdigest()
        client = ZhbData()
        client.raw_files = {"tdxstat.cfg": raw}
        projected = client._parse_tdxstat()
        subset = {}
        for row in raw.decode("gbk").splitlines():
            values = row.split("|")
            code = values[1]
            if code not in ISSUERS or values[0] != ISSUERS[code][0]:
                continue
            if code in subset or values[4] != data_day:
                raise ValueError((p.name, code, values[4]))
            subset[code] = values
        if set(subset) != set(ISSUERS):
            raise ValueError((p.name, sorted(subset)))
        for code, (market, file_ref, amounts) in ISSUERS.items():
            amounts = {**amounts}
            if code == "000001":
                amounts[24] = (
                    "285521000000"  # Alternative bank-specific line, not the same account.
                )
            raw_day = date.fromisoformat(f"{data_day[:4]}-{data_day[4:6]}-{data_day[6:]}")
            disclosed = date.fromisoformat(file_ref.split("/")[0])
            if disclosed > raw_day:
                raise ValueError((disclosed, raw_day))
            for col, report_yuan in sorted(amounts.items()):
                val = subset[code][col]
                alias = ALIAS[col]
                if projected[code]["market"] != int(market) or Decimal(
                    str(projected[code][alias])
                ) != Decimal(val):
                    raise ValueError((p.name, code, col, val))
                residual = Decimal(val) * 10000 - Decimal(report_yuan)
                outcome = (
                    "bank_noncomparable"
                    if (code, col) == ("000001", 24)
                    else "match" if abs(residual) <= 50 else "mismatch"
                )
                samples.append(
                    (
                        p.name,
                        raw_hash,
                        data_day,
                        market,
                        code,
                        col,
                        f"stat.{alias}",
                        val,
                        report_yuan,
                        str(residual),
                        "2026-09-30",
                        disclosed.isoformat(),
                        f"https://static.cninfo.com.cn/finalpage/{file_ref}.PDF",
                        outcome,
                    )
                )
    if len(samples) != 440 or sum(r[-1] == "match" for r in samples) != 418:
        raise ValueError("Evidence changed; inspect all rows before accepting this batch.")
    write_csv(
        "batch01_zhb_finance_observations.csv",
        (
            "archive",
            "member_sha256",
            "source_date",
            "market",
            "security_code",
            "column",
            "alias",
            "raw_10k_cny",
            "reported_cny",
            "residual_cny",
            "report_period",
            "report_file_date",
            "public_url",
            "outcome",
        ),
        samples,
    )


if __name__ == "__main__":
    main()
