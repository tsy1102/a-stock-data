#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""collision_rules.py — 对撞证据规则与结果类别（运行时规则真相源）

每次运行对撞破解脚本（scripts/crack_*.py）时，由脚本在入口调用
``print_active_rules()`` 自动「查询」本规则并打印横幅，确保破解严格遵循
下方硬阈值与判定逻辑，而非依赖记忆或散落注释。

设计要点
--------
- 以本文件的 Python 常量为**唯一权威**（single source of truth）；
  人读文档 ``docs/field_verification/COLLISION_RULES.md`` 由本模块派生
  （``./scripts/run_with_system_python.ps1 scripts/collision_rules.py --emit``），避免双源漂移。
- ``print_active_rules()`` 默认输出到 **stderr**，不污染对撞脚本自身的
  stdout 报告（报告通常重定向到 .md）。

用法
----
    .\\scripts\\run_with_system_python.ps1 scripts\\collision_rules.py  # 打印规则横幅（stderr）
    .\\scripts\\run_with_system_python.ps1 scripts\\collision_rules.py --emit  # 派生文档
在对撞脚本入口：
    from collision_rules import print_active_rules
    if __name__ == "__main__":
        print_active_rules()   # 每次运行自动查询规则
        main()
"""

from __future__ import annotations

import os
import sys
from datetime import date
from typing import TextIO, TypedDict

# ───────────────────────────────────────────────────────────────────────
# 对撞四铁律（硬阈值，不可在脚本内随意下调）
# ───────────────────────────────────────────────────────────────────────
# 1. 精度对齐。机器浮点误差使用 ULP；展示精度差异单独进入近似候选层。
PRECISION = "非整数浮点误差 |a−b| ≤ max(ulp_a, ulp_b)；整数/枚举严格 1e-9；展示舍入不计 L1"
# 2. 命中率分层
HIT_RATE_L1 = 18  # 固定 20 股候选池中 18/20 对应 90%；不是运行时的固定命中数
MIN_DAILY_SAMPLES_L1 = 18  # 单日样本不足 18，不参与 L1 日数/命中率
MIN_INFORMATIVE_SAMPLES_L1 = 5  # 同日还需至少 5 个非 0/0、非双方缺失配对
MIN_DAILY_INFORMATIVE_SAMPLES_L4 = 8  # L4 每日最少 8 个信息配对，0/0 和共同缺失不计
L4_MIN_OVERALL_MATCH_RATE = 0.4  # L4 合格日合并后的最低精确命中率
# 3. 比值族（单位/比例关系候选）
RATIO_CV_MAX = 1e-4  # 变异系数阈值（CV = std/mean）
RATIO_STEPS = (10, 100, 1000, 10000)  # 合法单位换算比集合
# 4. 多日复核
MULTI_DAY_MIN = 3  # 至少 3 个独立采集日重复方可定案
# 5. 相关性仅生成候选
CORR_SPEARMAN_MIN = 0.6  # |Spearman| 阈值；且需 Pearson+Spearman 同号 + 留一法不翻号

# 近似数值只用于独立研究候选，不进入 L1/L1-U 或注册表写入。
ROUNDING_SCREEN_REL_TOL = 0.005
ROUNDING_SCREEN_ABS_TOL = 0.01

# 来源内官方接口契约可提供语义锚；跨提供方的字段值不组成默认破解配对。
CONTRACT_ANCHOR_RULES = [
    "仅 active 来源中 status=verified 且含逐字段审定契约证据的身份可标为官方契约字段；单次观察字段不可作契约锚",
    "数值字段对撞只在目标与锚属于同一已确认提供方族时进行；来源族未确认时，仅允许同一运行源内的官方契约锚",
    "同提供方官方契约锚的强匹配单列 L1-C；不把该结果解释为独立来源证据或跨提供方映射",
    "不同提供方之间不生成字段值候选；公开资料只核验某个精确来源路径，不合并提供方样本",
    "同提供方不同运行客户端按同名完整路径及同股同日同阶段的异名精确值进入路线审阅；日期未确认时同批次仅作探索，不作为字段语义定案",
    "正向方法校准只使用同一提供方族或同一运行源的既有映射；跨提供方映射不参加当前数值校准",
    "L1-C 不计独立来源覆盖、不混入普通 L1/L1-U，也不自动定案",
]

REFERENCE_REPOSITORY_RULES = [
    "AxData、efinance 等汇总/客户端仓库按精确接口、底层提供方、endpoint/reportName、参数和日期阶段拆分，不把整个仓库登记成一个数据源",
    "仓库字段映射是第三方客户端解释；只能用于接口路径、字段覆盖和待核映射线索，不能单独证明官方释义、字段定案或独立来源",
    "同一底层提供方且接口/参数/证券/日期/阶段对齐时，仓库路线值可进入单独的路线证据层；不加入跨提供方碰撞或独立来源计数",
    "覆盖审查逐接口比对仓库字段清单与项目实际采集路径，报告缺失和独有字段；只有官方来源契约和样本证据支持后才能修改采集或注册表",
    "字段键按 endpoint、reportName 和完整路径定身份；同一个 fNN 在不同接口中的含义不得互相转移",
]

# ───────────────────────────────────────────────────────────────────────
# 自动对撞匹配类别。历史 level 字段保留兼容，不表示逐级晋升。
# ───────────────────────────────────────────────────────────────────────
PAIR_RESULT_CATEGORIES = [
    ("L1", "精确匹配统计候选", "达到多日精确匹配门槛；仍须核验字段身份并人工裁决"),
    ("L1-U", "稳定比例统计候选", f"达到多日门槛且比值 CV≤{RATIO_CV_MAX:g}；仍须人工确认语义与单位"),
    (
        "L1-C",
        "官方契约锚候选",
        "同提供方或同运行源官方契约锚的强匹配；不计独立来源覆盖且不自动裁决",
    ),
    (
        "L4",
        "较弱精确匹配线索",
        f"每个计入日信息配对 ≥{MIN_DAILY_INFORMATIVE_SAMPLES_L4}，按信息配对计算的合并精确命中率 ≥{L4_MIN_OVERALL_MATCH_RATE:.0%}；只供复核",
    ),
]

MATCH_CLASSES = [
    ("multi_day_exact_match", "多日精确值关系候选"),
    ("stable_unit_ratio", "稳定比例候选"),
    ("weak_exact_overlap", "弱精确重叠线索"),
    ("date_value_correspondence", "日期值对应线索，须核业务角色"),
    ("hub_downgraded_match", "多重匹配冲突后降为诊断"),
    ("exploratory_non_anchor_match", "探索模式非锚线索"),
]

EVIDENCE_BASES = [
    ("official_contract_anchor_and_value_comparison", "官方契约路径与采集值对照"),
    ("official_contract_anchor_same_provider_value_comparison", "同提供方官方契约锚与采集值对照"),
    ("official_contract_anchor_provider_unconfirmed", "官方契约锚；底层提供方关系未确认"),
    ("independent_cross_source_value_comparison", "历史报告中的独立来源数值对照"),
]

ADJUDICATION_PROGRESS = [
    ("candidate_only", "候选；不自动改变注册表"),
    ("diagnostic_only", "诊断线索；不能直接进入映射裁决"),
    ("registered_relation_revalidation", "已登记关系的当前窗口复验"),
]

# ───────────────────────────────────────────────────────────────────────
# 不对撞（跳过）规则
# ───────────────────────────────────────────────────────────────────────
SKIP_IDENTIFIERS = ["id", "code", "ticker", "symbol", "url", "host", "secid", "thscode"]
SKIP_RULES = [
    "已通过注册表裁决的字段：移出 FOCUS，不再主攻；仅进全历史复核的回归保护池",
    "默认主攻仅取 field_registry.source_fields 中精确登记为 unverified 的运行路径；未登记、candidate、conflict 路径分别进入身份补录或状态复核，不计入主字典未知字段目标",
    "标识符只按完整字段路径末级名称中的精确 token（id/code/ticker/symbol/url/host/secid/thscode）排除；来源名不参与判断，日期字段进入日期语义核验而非按标识符过滤",
    "恒空、恒零或当前恒定字段进入低信息队列，暂不碰撞；新样本变化后重新评估，不能仅凭恒值断言永远无意义",
    "高比例合法 YYYYMMDD / ISO 日期值进入日期语义队列；不参与比例/公式猜测，先核业务日期角色",
    "20 股 ZHB 锚巧合陷阱：任何新映射若与已确立映射矛盾，判为巧合而非发现，须打印原数据人工核实",
    "相关性（Pearson/Spearman）只生成候选，绝不定案",
    f"L1 每日有效样本须 ≥{MIN_DAILY_SAMPLES_L1}，且 ≥{MULTI_DAY_MIN} 个独立交易日/自然事件日",
    "不同提供方字段不组成日常数值候选；同提供方路线可审阅同名路径及同股同日同阶段异名精确值，未确认日期时同批次线索不得定案",
    "实际采集时刻处于交易时段的行情快照从收盘碰撞输入整体排除；采集时段未知的快照可进入候选分析但不计入 L1",
    f"L1 每日须有 ≥{MIN_INFORMATIVE_SAMPLES_L1} 个信息配对；双方同时为 0 或同时缺失不计信息配对",
    f"L4 每日须有 ≥{MIN_DAILY_INFORMATIVE_SAMPLES_L4} 个信息配对；命中率只按信息配对计算，双方同时为 0 或同时缺失不计",
    "行情日按交易所日历与 ZHB 补充日历校验；新闻/公告按记录自然日对齐",
    "采集目录名、来源 as_of_date、记录事件日和实际采集时间分别保留；历史目录不自动改名或删除",
]


# ───────────────────────────────────────────────────────────────────────
# 已证伪结论护栏（2026-09-16 立规，源自对 Gemini 跨源对撞报告的实证核查）
# ───────────────────────────────────────────────────────────────────────
# 用途：把经数值实证推翻的「伪结论」固化为对撞反例，使后续自动对撞一旦产出
# 同类候选直接判伪，防止污染 field_dict.md。护栏只拒绝、不新增字段。
#   false_claim   : 伪主张原文
#   correct       : 已定案真相（L1）
#   evidence      : 可复现数值证据（采集快照 / 字典行号）
#   blocked_pairs : 若两 token 相等即代表该伪结论，collide 直接跳过
#   settled       : 该 token 语义已定，若作为对撞左字段被赋新含义即翻案，判伪
class RefutedConclusion(TypedDict):
    id: str
    false_claim: str
    correct: str
    evidence: str
    blocked_pairs: list[list[str]]
    settled: list[str]


REFUTED_CONCLUSIONS: list[RefutedConclusion] = [
    {
        "id": "R1_tencent_shares_reversed",
        "false_claim": "tencent[72]=总股本、tencent[73]=流通股本",
        "correct": "tencent[72]=A股流通股本、tencent[73]=总股本（[76]=A股流通=[72]）",
        "evidence": "raw_tencent.json 农行601288(含H股): [72]=3192.442亿 < [73]=3499.830亿 → [72]为流通、[73]为总本",
        "blocked_pairs": [["tencent[72]", "tencent[73]"]],
        "settled": ["tencent[72]", "tencent[73]"],
    },
    {
        "id": "R2_tipinfo_unlock_mislabel",
        "false_claim": "tipinfo Col[7~9]/[13~16]=限售解禁(召开日/预告日/净利润/解禁日/股数/前次解禁)",
        "correct": "Col[7]=异动日(未定)、Col[8]=分红日、Col[9]=分红金额(每10股,元)、Col[13]=股权登记日、"
        "Col[14]=配股/除权金额(万元)、Col[15]=增发事件日、Col[16]=增发募集金额(万元)",
        "evidence": "field_dict:611-635(TdxQuant实锤+单位万元)；Col[14]=25224.80与字典配股金额逐字一致",
        "blocked_pairs": [],
        "settled": [
            "tipinfo.Col[7]",
            "tipinfo.Col[8]",
            "tipinfo.Col[9]",
            "tipinfo.Col[13]",
            "tipinfo.Col[14]",
            "tipinfo.Col[15]",
            "tipinfo.Col[16]",
        ],
    },
    {
        "id": "R3_tdxstat_col22_shape",
        "false_claim": "tdxstat Col[22]=三周期(K线)走势形态复合码 A*10000+B*100+C",
        "correct": "tdxstat Col[22]=概念/热点分类码（50913/110113 等对应具体概念，tdxhy.cfg 实锤）",
        "evidence": "field_dict:26/3414 据 tdxhy.cfg 概念树定案；多位数分解对任意整数恒成立，不证形态语义",
        "blocked_pairs": [],
        "settled": ["tdxstat.Col[22]"],
    },
    {
        "id": "R4_finance_info_raw_index_shift",
        "false_claim": "eltdx finance_info_raw 槽位：总股本[1]/EPS[8]/总资产[9]/归母净利润[29] …",
        "correct": "34 槽结构正确但索引偏移+2：总股本[4]/EPS[10]/总资产[11]/归母净利润[30]；"
        "field_dict §二 0x0010 财务协议36字段表已正确收录",
        "evidence": "raw_eltdx.json 茅台600519 finance_info_raw 34浮点解析：槽[4]=125008.1562(总本)≠Gemini[1]；"
        "槽[30]=44516880(归母)≠Gemini[29]",
        "blocked_pairs": [],
        "settled": [],
    },
    {
        "id": "R5_tipinfo_col11_not_ipo",
        "false_claim": "tipinfo Col[11]=ipo_date/自由流通股本/配股比例",
        "correct": "Col[11]=最新业绩预告发布日(YYYYMMDD); 跨期跳变实证(002475 20260429->20260825 等); "
        "tdxstat Col[11]=free_ltgb 为另一文件, 与 tipinfo 不同源",
        "evidence": "20260923_tipinfo_verify.md: 002475/300497/000100 跨期跳变精确命中; 000100 H1 后转空; 非空率 0.7%",
        "blocked_pairs": [],
        "settled": ["tipinfo.Col[11]"],
    },
    {
        "id": "R7_f113xb38_not_rigid_identity",
        "false_claim": "f113 x f38 是 f58(归母) 或 f135(合并) 的刚性恒等式（比值恒 1.000000）",
        "correct": "f113=每股净资产(BPS); f113xf38 在 18/20 股精确=f58(归母BPS口径), 但高少数股东股(000568) f113 为合并BPS 使 f113xf38~=f135(合并, 比值0.9967), 600309 介于二者(1.023); 即 f113 母/合口径与快照刷新漂移 → 既不能证 f58 也不能证 f135, 禁作刚性恒等式定案",
        "evidence": "20260923 raw_ulist239 全20股扫描: f113xf38/f58 18/20=1.000000(000568=1.1657/600309=1.0228例外); f47/f38=f48 18/20(000568=25.3279=官方每股未分配利润, 证 f47=未分配利润总额非留存收益)",
        "blocked_pairs": [],
        "settled": ["ulist.f113", "ulist.f58", "ulist.f135"],
    },
    {
        "id": "R8_f129_not_f45_div_f132",
        "false_claim": "f129 = f45 / f132 x 100（销售净利率 = 归母净利/TTM营收, 残差小）",
        "correct": "f129 = 销售净利率%(同报告期); f45=单报告期归母净利(茅台445亿=2026H1)/f132=TTM营收(1732亿) 周期错配 -> 比值!=净利率(误差35~77%); 正确≈ f45/f40(同报告期营收, 全样本误差<2.5pp), 禁 f45/f132 身份证定案",
        "evidence": "20260923_gemini_analysis_verify_round2.md: 600519 f129=50.75% vs f45/f132=25.70% 误差49%; 本轮20股复算 f129 vs f45/f40 误差<2.5pp(茅台2.5pp/600309 1.3pp/其余<0.5pp)",
        "blocked_pairs": [],
        "settled": ["ulist.f129"],
    },
    {
        "id": "R9_zhb_unknown2_not_volratio_minus1",
        "false_claim": "stat.unknown_2 (tdxstat Col[2]) = 量比−1",
        "correct": "stat.unknown_2 真义仍未知（⚠️候选）；同日量比源(由 cache/kline 日K线 volume 计算 量比=vtoday/mean(v_prev5)) 与 unknown_2 全市场 1000 股同码比对 corr≈−0.08，证伪量比−1 假设",
        "evidence": "probe5: 1000 matched stocks (2026-09-22), corr(unknown_2,量比)=−0.0807, corr(unknown_2,量比−1)=−0.0807, 回归残差中位 0.70（非量比−1）",
        "blocked_pairs": [],
        "settled": [],
    },
    {
        "id": "R10_zhb_unknown26_not_concept_count",
        "false_claim": "stat.unknown_26 (tdxstat Col[26]) = 概念板块成分计数",
        "correct": "概念计数假设被证伪（⚠️候选维持）；tdxstat Col[26] 为有界分类码(0-62,42类)，板块分层极清晰：中小板6.14>深主板5.72>沪主板4.95，而创业板0.88/科创板0.86(中位0)。科创板概念最密集却 unknown_26≈0，故'概念成分计数'不成立。最一致假设=主板专属 指数/名单 成分计数(沪深300/中证100/上证50·180/深证成指·100/红利等，天然排除双创)，待主板指数成分股名单反查。",
        "evidence": "probe_b_unknown26: 8058股解析/5576非空；按板块 unknown_26 均值 中小板6.14/深主板5.72/沪主板4.95/创业板0.88/科创板0.86；规模代理 corr=-0.17(非单调)；与股息率-0.37/年初至今+0.39(主板子样本)无单一驱动",
        "blocked_pairs": [],
        "settled": [],
    },
]

# 语义已定 token 集合（合并各条 settled），左字段若为其中之一且属新主张 → 翻案，判伪
SETTLED_REFUTED: set[str] = set()
for _c in REFUTED_CONCLUSIONS:
    SETTLED_REFUTED.update(_c.get("settled", []))


def match_refuted(left: str, right: str) -> RefutedConclusion | None:
    """若 (left,right) 命中已证伪结论，返回该结论 dict；否则 None。

    命中条件：
      * 显式 blocked_pairs（双向相等）；
      * 或 left 属于 SETTLED_REFUTED（对撞左字段=待破解侧，对已定语义 token
        提出新映射即翻案类伪结论）。
    注：right 为已 verified 锚属正常破解用法，不拦截。
    """
    for c in REFUTED_CONCLUSIONS:
        for a, b in c.get("blocked_pairs", []):
            if (left == a and right == b) or (left == b and right == a):
                return c
    if left in SETTLED_REFUTED:
        for c in REFUTED_CONCLUSIONS:
            if left in c.get("settled", []):
                return c
    return None


def print_active_rules(stream: TextIO | None = None) -> TextIO:
    """运行时自动查询并打印当前生效的对撞规则横幅。

    默认输出到 stderr，以免污染对撞脚本 stdout 上的 .md 报告。
    返回被写入的流对象。
    """
    out = stream or sys.stderr
    bar = "=" * 66
    print(bar, file=out)
    print("【对撞证据规则 · 运行时生效规则】每次对撞自动查询", file=out)
    print(bar, file=out)
    print(f"1. 精度对齐 : {PRECISION}", file=out)
    print(
        "近似值筛查 : "
        f"|a−b|≤max({ROUNDING_SCREEN_ABS_TOL:g}, "
        f"{ROUNDING_SCREEN_REL_TOL:.1%}×max(|a|,|b|))；仅研究层，不算 L1/L1-U",
        file=out,
    )
    print(
        f"2. 精确匹配候选: 至少 {MULTI_DAY_MIN} 个独立日；每个合格日样本≥{MIN_DAILY_SAMPLES_L1}，"
        f"信息配对≥{MIN_INFORMATIVE_SAMPLES_L1}，日命中率及合并命中率≥{HIT_RATE_L1 / 20:.0%}",
        file=out,
    )
    print(
        f"L4 线索: 每个计入日信息配对 ≥{MIN_DAILY_INFORMATIVE_SAMPLES_L4}，按信息配对计算的合并精确命中率 ≥"
        f"{L4_MIN_OVERALL_MATCH_RATE:.0%}",
        file=out,
    )
    print(f"3. 比值族   : CV≤{RATIO_CV_MAX:g} 且比值∈{RATIO_STEPS} → L1-U 比例候选", file=out)
    print(f"4. 多日复核 : ≥{MULTI_DAY_MIN} 个独立采集日是 L1/L1-U 候选门槛；仍需后续裁决", file=out)
    print(
        f"5. 相关性   : 仅 Pearson+Spearman 同号且 |Spearman|≥{CORR_SPEARMAN_MIN} "
        f"且留一法不翻号 → 候选，绝不定案",
        file=out,
    )
    print("-" * 66, file=out)
    print(
        "来源范围 : 数值破解仅用同提供方官方契约锚；不同提供方字段不生成对撞候选。",
        file=out,
    )
    print(
        "接口关系 : 只比较已确认同一提供方的路线；核对同名路径及同股同样本键/来源日/阶段的异名精确值；日期未确认时仅限同批次探索，不跨提供方、不自动定语义或停采。",
        file=out,
    )
    print(
        "聚合仓库 : AxData/efinance 等按具体接口还原底层提供方；仓库映射仅作单独路线/覆盖证据，不作独立来源或自动定案。",
        file=out,
    )
    print("-" * 66, file=out)
    print("对撞结果类别（候选，不是注册表定案）:", file=out)
    for code, name, desc in PAIR_RESULT_CATEGORIES:
        print(f"  {code} {name}: {desc}", file=out)
    print("匹配类别、证据依据、定案进度分开记录；L1-L4 是兼容类别而非晋级阶梯。", file=out)
    print("-" * 66, file=out)
    print("官方契约语义锚分支（参与碰撞，不代表来源独立）:", file=out)
    for rule in CONTRACT_ANCHOR_RULES:
        print(f"  • {rule}", file=out)
    print("-" * 66, file=out)
    print("不对撞（跳过）规则:", file=out)
    for r in SKIP_RULES:
        print(f"  ✗ {r}", file=out)
    print(bar, file=out)
    print(
        "⚠ L1/L1-U 是数值候选，不等于字段语义定案；需经候选审阅与注册表裁决。",
        file=out,
    )
    print(bar, file=out)
    return out


def emit_markdown(path: str | None = None) -> str:
    """由本模块派生 COLLISION_RULES.md（与代码常量一致，避免双源漂移）。"""
    L = []
    L.append("# 对撞数值证据规则与结果类别（运行时规则真相源）\n")
    L.append(
        f"> 本文件由 `scripts/collision_rules.py` 自动派生"
        f"（`.\\scripts\\run_with_system_python.ps1 scripts\\collision_rules.py --emit`），生成日 {date.today().isoformat()}。\n"
    )
    L.append(
        "> 对撞脚本运行时自动 `print_active_rules()` 查询本规则；"
        "以代码常量（`collision_rules.py`）为唯一权威，本文档为其人读镜像。\n"
    )
    L.append("## 一、对撞硬门槛与方法边界\n")
    L.append("| # | 规则 | 阈值 / 判定 |")
    L.append("|:--|:--|:--|")
    L.append(f"| 1 | 精度对齐 | {PRECISION} |")
    L.append(
        f"| 2 | L1/L1-U 候选门槛 | 至少 {MULTI_DAY_MIN} 个独立日；每个合格日有效样本 ≥{MIN_DAILY_SAMPLES_L1}、"
        f"信息配对 ≥{MIN_INFORMATIVE_SAMPLES_L1}，各合格日及合并命中率均 ≥{HIT_RATE_L1 / 20:.0%} |"
    )
    L.append(f"| 3 | 比值族 | CV≤{RATIO_CV_MAX:g} 且比值∈{RATIO_STEPS} → L1-U 比例候选 |")
    L.append(f"| 4 | 多日复核 | ≥{MULTI_DAY_MIN} 个独立采集日是 L1/L1-U 候选门槛；单日快照不够 |")
    L.append(
        f"| 4a | 每日样本下限 | L1 每个独立日有效配对样本 ≥{MIN_DAILY_SAMPLES_L1}；"
        f"L4 每日信息配对 ≥{MIN_DAILY_INFORMATIVE_SAMPLES_L4} |"
    )
    L.append(
        f"| 4a-1 | 信息样本下限 | L1 每日还需 ≥{MIN_INFORMATIVE_SAMPLES_L1} 个信息配对；"
        f"L4 每日需 ≥{MIN_DAILY_INFORMATIVE_SAMPLES_L4} 个；双方同为 0 或双方缺失不计入命中率 |"
    )
    L.append("| 4b | 来源独立性 | 同源及已知镜像/别名不得作为跨源证据 |")
    L.append(
        "| 4c | 日期域 | 行情按交易日历；新闻/公告按自然日事件时间；盘中行情样本整体排除，时段未知样本不计 L1 |"
    )
    L.append(
        f"| 5 | 相关性 | 仅 Pearson+Spearman 同号且 |Spearman|≥{CORR_SPEARMAN_MIN} "
        f"且留一法不翻号 → 候选，绝不定案 |\n"
    )
    L.append("## 近似数值研究层（不改变 L1/L1-U）\n")
    L.append(
        f"- 近似筛查窗口：|a−b|≤max({ROUNDING_SCREEN_ABS_TOL:g}, "
        f"{ROUNDING_SCREEN_REL_TOL:.1%}×max(|a|,|b|))；只生成网页/原始证据复核线索。"
    )
    L.append(
        "- 近似命中不会计入精确命中率、L1/L1-U、已登记映射或字段注册表；单位换算按独立比值证据记录。\n"
    )
    L.append("## 二、对撞匹配类别（自动候选，不是定案进度）\n")
    L.append(
        "`level` 中的 L1/L1-U/L1-C/L4 是历史兼容代码，不组成从低到高的晋级链。新报告同时写入 `match_class`、`evidence_basis` 和 `adjudication_progress`，分别描述值关系、证据路径和处理状态。"
    )
    L.append("")
    L.append("| 兼容类别 | 含义 | 解释 / 后续处理 |")
    L.append("|:--|:--|:--|")
    for code, name, desc in PAIR_RESULT_CATEGORIES:
        L.append(f"| {code} | {name} | {desc} |")
    L.append("")
    L.append(
        f"L1/L1-U 是匹配规则的兼容类别；本项目新碰撞不再用不同提供方字段组成候选。"
        f"同提供方官方契约对照只列 L1-C，仍须经过字段身份、单位、日期与注册表裁决。"
        f"L4 的运行门槛为每个计入日信息配对数 ≥{MIN_DAILY_INFORMATIVE_SAMPLES_L4}，"
        f"这些日子只按信息配对计算合并精确命中率，且须 ≥{L4_MIN_OVERALL_MATCH_RATE:.0%}；"
        "它不是 8~17 个命中数的区间。"
    )
    L.append("\n### 独立分类维度\n")
    L.append("| 维度 | 值 | 含义 |")
    L.append("|:--|:--|:--|")
    for code, desc in MATCH_CLASSES:
        L.append(f"| `match_class` | `{code}` | {desc} |")
    for code, desc in EVIDENCE_BASES:
        L.append(f"| `evidence_basis` | `{code}` | {desc} |")
    for code, desc in ADJUDICATION_PROGRESS:
        L.append(f"| `adjudication_progress` | `{code}` | {desc} |")
    L.append("")
    L.append(
        "- 官方字段定义与项目完整路径精确对应时，可走来源契约路径直接确认该字段语义；不以 L1 或历史 E3 标记作为前置步骤。"
    )
    L.append(
        "- `E3` 是既有经验实证记录的兼容标记，不是 `L1-L4` 的另一等级，也不是强制晋级步骤；新规则按证据依据与适用范围分别记录。"
    )
    L.append("")
    L.append("## 三、官方契约语义锚候选 L1-C\n")
    for rule in CONTRACT_ANCHOR_RULES:
        L.append(f"- {rule}")
    L.append("")
    L.append("### 聚合仓库/客户端参考证据层\n")
    for rule in REFERENCE_REPOSITORY_RULES:
        L.append(f"- {rule}")
    L.append("")
    L.append("## 四、不对撞（跳过）规则\n")
    for r in SKIP_RULES:
        L.append(f"- {r}")
    L.append("")
    L.append("## 五、对撞 / 不降解撞的判定边界\n")
    L.append(
        "- **主攻对撞（crack）**：仅对 `FOCUS` 内未定案的 residual unknowns 跑；"
        "已 **L1** 字段从攻击目标移除。"
    )
    L.append(
        "- **全历史复核 / 再确认（re-validation）**：全量扫描会顺带扫到已定案字段，"
        "结果标注「再确认 / 强化现有结论，未改动语义」，作为回归保护。"
    )
    L.append(
        "- **字段语义已验证才成为字段锚**：只有注册表对精确来源路径记录 verified，"
        "并满足来源谱系和元数据要求时，才可作为同提供方契约对照锚；跨提供方字段不参与新碰撞。"
    )
    L.append(
        "- **双向可修正**：L1 遇矛盾新证据可降级或重议"
        "；反例应标为冲突/失配并保留证据，不能把数值类别当成字段语义等级。\n"
    )
    L.append("")
    L.append("## 五、已证伪结论护栏（回归反例，2026-09-16 立规）\n")
    L.append(
        "> 经数值实证推翻的伪结论，固化为对撞反例；`collide.py` 命中即跳过该候选并记入报告，"
        "防止污染 field_dict.md。护栏只拒绝、不新增字段。\n"
    )
    for c in REFUTED_CONCLUSIONS:
        L.append(f"- **{c['id']}**｜伪主张：`{c['false_claim']}`")
        L.append(f"  - 真相（L1）：{c['correct']}")
        L.append(f"  - 证据：{c['evidence']}")
    L.append("")
    L.append("---\n")
    L.append("> 数据来源：通达信 / 项目字段对撞体系。以上为方法论梳理，不构成投资建议。\n")

    text = "\n".join(L)
    if path is None:
        path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "docs",
            "field_verification",
            "COLLISION_RULES.md",
        )
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"[collision_rules] 已派生 {path}", file=sys.stderr)
    return path


if __name__ == "__main__":
    if "--emit" in sys.argv:
        emit_markdown()
    else:
        print_active_rules()
