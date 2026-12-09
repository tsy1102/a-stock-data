"""Replay two banks' cash composition against filed H1 and Q3 statements."""

import csv
import hashlib
import sys
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile

BASE = Path("docs/field_verification/research/20261209_verified_revalidation")
PIN = "https://static.cninfo.com.cn/finalpage/2026-10-24/1225620609.PDF"
PIN_H = "https://disc.static.szse.cn/download/disc/disk03/finalpage/2026-08-15/c351dfd7-cc8c-4c32-8002-cd22f3576814.PDF"
CCB = "https://static.cninfo.com.cn/finalpage/2026-10-31/1225650076.PDF"
CCB_H = "https://static.cninfo.com.cn/finalpage/2026-08-29/1225531678.PDF"
# Values in CNY millions: adjusted profit, consolidated cash/central-bank,
# consolidated due from banks, bank-only cash/central-bank, bank-only due
# from banks, consolidated and bank-only cash equivalents (optional).
ANCHORS = {
    ("000001", "20260630"): (PIN_H, 25633, 277326, 77551, 277326, 74819, 289251, 286519),
    ("000001", "20260930"): (PIN, 39124, 285521, 130440, 285521, 128730, 348507, 346796),
    ("601939", "20260630"): (CCB_H, 168269, 2624659, 203006, 2610296, 146978, None, None),
    ("601939", "20260930"): (CCB, 272803, 2818615, 178496, 2804317, 131315, 821777, 750122),
}
MARKET = {"000001": 0, "601939": 1}


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def main():
    sys.path.insert(0, str(Path.cwd()))
    from core.zhb_client import ZhbData

    result = []
    groups = set()
    for archive in sorted(Path("cache/zhb").glob("zhb_2026????.zip")):
        if not "20261015" <= archive.stem[4:] <= "20261207":
            continue
        archive_hash = digest(archive.read_bytes())
        zhb = ZhbData()
        with ZipFile(archive) as z:
            keys = [
                n
                for n in z.namelist()
                if Path(n).name.lower() in ("tdxstat.cfg", "tipinfo.cfg", "tipinfo.dat")
            ]
            zhb.raw_files = {Path(n).name.lower(): z.read(n) for n in keys}
        payload = zhb.raw_files["tdxstat.cfg"]
        payload_hash = digest(payload)
        tip_names = sorted(k for k in zhb.raw_files if k.startswith("tipinfo."))
        tip_hashes = ";".join(f"{n}:{digest(zhb.raw_files[n])}" for n in tip_names)
        tip = zhb.tip_info
        parsed = zhb._parse_tdxstat()
        seen = set()
        for line in payload.decode("gbk").splitlines():
            values = line.split("|")
            code = values[1]
            if code not in MARKET or int(values[0]) != MARKET[code]:
                continue
            if code in seen:
                raise ValueError("Duplicate bank in one ZIP")
            seen.add(code)
            row = tip[code]
            group = (code, row["report_period"])
            groups.add(group)
            url, profit, cash, peer, solo_cash, solo_peer, equivalents, solo_equiv = ANCHORS[group]
            raw = Decimal(values[24])
            if Decimal(values[14]) != profit * 100:
                raise ValueError("Period control does not match the independent report")
            if (
                parsed[code]["market"] != MARKET[code]
                or Decimal(str(parsed[code]["cash_reserve_wan"])) != raw
            ):
                raise ValueError("Parser alias differs from raw")
            expected = (cash + peer) * 100
            alternatives = [cash * 100, (solo_cash + solo_peer) * 100]
            alternatives += [item * 100 for item in (equivalents, solo_equiv) if item is not None]
            if raw != expected or raw in alternatives:
                raise ValueError("The scoped candidate is not unique in the tested alternatives")
            result.append(
                (
                    archive.name,
                    archive_hash,
                    payload_hash,
                    tip_hashes,
                    values[4],
                    code,
                    MARKET[code],
                    row["report_period"],
                    row["disclose_date"],
                    values[14],
                    values[24],
                    profit,
                    cash,
                    peer,
                    solo_cash,
                    solo_peer,
                    equivalents,
                    solo_equiv,
                    expected,
                    str(raw - expected),
                    url,
                )
            )
        if seen != set(MARKET):
            raise ValueError("Missing issuer record")
    if len(result) != 72 or groups != set(ANCHORS):
        raise ValueError("The retained corpus differs from the reviewed batch")
    with (BASE / "batch02b_zhb_bank_cash_observations.csv").open(
        "w", encoding="utf-8", newline=""
    ) as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            (
                "archive",
                "archive_sha256",
                "tdxstat_sha256",
                "tipinfo_members_sha256",
                "tdxstat_data_date",
                "security_code",
                "market",
                "tip_report_period",
                "tip_disclose_date",
                "raw_14_10k_cny",
                "raw_24_10k_cny",
                "issuer_adjusted_profit_m_cny",
                "group_cash_central_m_cny",
                "group_due_from_banks_m_cny",
                "solo_cash_central_m_cny",
                "solo_due_from_banks_m_cny",
                "group_equivalents_m_cny",
                "solo_equivalents_m_cny",
                "expected_24_10k_cny",
                "residual_10k_cny",
                "issuer_url",
            )
        )
        writer.writerows(result)
    print(
        f"Bank cash: {len(result)} matching archive rows; {len(groups)} distinct issuer/report periods"
    )


if __name__ == "__main__":
    main()
