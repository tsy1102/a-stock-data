"""Replay ELTDX financial fields against transcribed issuer report figures."""

import csv
import hashlib
import json
import math
import struct
from collections import Counter, defaultdict
import sys
from decimal import Decimal as D
from pathlib import Path

file = Path('docs/field_verification/20261208/raw_eltdx.json')
b = file.read_bytes()
j = json.loads(b)['stocks']
keys = 'zong_zi_chan liu_dong_zi_chan gu_ding_zi_chan wu_xing_zi_chan cun_huo ying_shou_zhang_kuan liu_dong_fu_zhai chang_qi_fu_zhai zi_ben_gong_ji_jin jing_zi_chan wei_fen_li_run zhu_ying_shou_ru zhu_ying_li_run ying_ye_li_run tou_zi_shou_yu li_run_zong_he shui_hou_li_run jing_li_run fa_qi_ren_fa_ren_gu fa_ren_gu jing_ying_xian_jin_liu zong_xian_jin_liu eps'.split()
data = {
    '600519': (
        '2026-10-31/1225649896',
        '318304891882.72 269646861755.67 21819359530.45 8522163065.22 61390820964.46 364538360.24 37520507877.81 9216876481.22 1577095.18 271204740541.63 219633762376.29 130970743649.04 13645718932.90 88979846257.79 230947.61 89017661971.63 66717143218.04 64467425981.95 64626746712.18 128453707655.86 84058979832.29 84058979832.29+25825156841.90+-40316159517.78 51.53',
        '362766982.06',
    ),
    '600309': (
        '2026-10-27/1225622843',
        '353970547062.10 113262095053.71 157859654056.79 12560698747.44 33527663132.86 18286628470.03 157047246972.16 13325573321.86 3760897106.57 116306449989.32 106767885079.19 185866695487.88 155233319413.52 21450082946.35 787727962.47 21389451060.26 17714176455.40 15657978353.00 9157288304.88 144225795451.00 20919837985.41 20919837985.41+-13474931863.46+11067058335.46 5.00',
        '67291276778.76',
    ),
    '000568': (
        '2026-10-30/1225639079',
        '59346398004.74 40556070687.91 8168339010.11 3372815756.64 15679403351.42 32425289.30 11174932894.84 161781272.04 5440926475.37 47053709808.49 38611993869.65 14667616562.73 2399983662.33 7508280036.85 105765315.60 7508585182.72 5720956296.00 5671059241.53 10762394649.32 23127459902.13 4445413276.27 4445413276.27+158076418.32+-9352015724.85 3.85',
        '955974029.37',
    ),
}

BASE = Path("docs/field_verification/research/20261209_verified_revalidation")
RAW_PATH = "docs/field_verification/20261208/raw_eltdx.json"
SOURCE = "TDX-eltdx(适配层)::"
FULL = {
    "fa_qi_ren_fa_ren_gu",
    "fa_ren_gu",
    "ying_ye_li_run",
    "zhu_ying_li_run",
    "zhu_ying_shou_ru",
    "zong_xian_jin_liu",
}


def paths(key):
    leaf = key + "_raw_float" if key != "eps" else "eps_raw"
    full = f"finance_batch[].{leaf}"
    if key in {"fa_qi_ren_fa_ren_gu", "fa_ren_gu"}:
        return (full,)
    if key in FULL:
        return (leaf, full)
    return (leaf,)


def f32(number):
    return struct.unpack("<f", struct.pack("<f", float(number)))[0]


def observations():
    digest = hashlib.sha256(b).hexdigest()
    if digest != "7658df3f7c48a80112f482921ec32a389dd321596a42fb40e20fbffca6f07abf":
        raise ValueError("Unexpected retained raw capture digest")
    for code, (report, expressions, noncurrent_liability) in data.items():
        (row,) = j[code]["finance_batch"]
        if code != row["code"] or row["exchange"] != ("sh" if code.startswith("6") else "sz"):
            raise ValueError("Security mismatch")
        for key, expression in zip(keys, expressions.split(), strict=True):
            leaf = key + "_raw_float" if key != "eps" else "eps_raw"
            raw = row[leaf]
            report_value = sum(map(D, expression.split("+")))
            factor = 1 if key == "eps" else 1000
            rounded = f32(report_value / factor)
            ulp = D(2) ** (math.frexp(abs(raw))[1] - 24)
            residual = D(raw) * factor - report_value
            yield (
                code,
                row["exchange"],
                row["updated_date"],
                "2026-09-30",
                "https://static.cninfo.com.cn/finalpage/" + report + ".PDF",
                RAW_PATH,
                digest,
                f"stocks.{code}.finance_batch[0].{leaf}",
                ";".join(SOURCE + p for p in paths(key)),
                str(raw),
                str(factor),
                expression,
                str(rounded),
                str(residual),
                str((abs(residual) / factor / ulp).quantize(D("0.000001"))),
                "wire_exact" if rounded == raw else "residual_needs_explanation",
                noncurrent_liability if key == "chang_qi_fu_zhai" else "",
            )


def main():
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE
    stats = defaultdict(Counter)
    rows = list(observations())
    for row in rows:
        for identity in row[8].split(";"):
            stats[identity][row[-2]] += 1
    with (output / "batch02_eltdx_finance_observations.csv").open(
        "w", encoding="utf-8", newline=""
    ) as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            (
                "security_code",
                "market",
                "provider_updated_date",
                "report_period",
                "public_url",
                "retained_capture",
                "capture_sha256",
                "capture_path",
                "registry_identities",
                "raw_value",
                "factor_to_report_unit",
                "reported_value_or_component_sum",
                "expected_raw_float32",
                "residual_in_report_unit",
                "abs_residual_in_ulp",
                "result",
                "alternative_noncurrent_liabilities_cny",
            )
        )
        writer.writerows(rows)
    counts = Counter(row[-2] for row in rows)
    print(f"{len(rows)} observations: {dict(counts)}; {len(stats)} identities")
    print(f"{sum(x['wire_exact']==3 for x in stats.values())} fully exact identities")
    if (
        len(rows) != 69
        or counts["wire_exact"] != 40
        or len(stats) != 27
        or sum(x["wire_exact"] == 3 for x in stats.values()) != 6
    ):
        raise ValueError("Batch evidence changed")


if __name__ == "__main__":
    main()
