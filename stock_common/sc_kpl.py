"""sc_kpl.py — 开盘啦 KPL 统一层适配器（V16.3 O35 新增，字典 §12.17/12.17.1）。

数据源：longhuvip.com 私有 API（Android UA）
- 匿名接口（无需 UserID/Token）：RiseFallAnalysis / MoodNumCount / ChangeStatistics /
  RealRankingInfo / DailyLimitPerformance
- Token 接口（可选，通过 KPL_TOKEN / KPL_USER_ID 环境变量配置）：
  MorningBiddingList（竞价涨停委买额——独有数据）

限流：匿名接口实测 1s 间隔安全；本适配器按 1.0s/请求限频
缓存：市场情绪 5 分钟；板块强度当前不缓存，报告调用显式传入请求数据日

⚠️ 私有 API 风险：非官方公开，接口/字段可能变更；生产勿高依赖
"""

from __future__ import annotations

import json
import logging
import math
import os
import threading
from stock_common.sc_rate_utils import advance_interval_timestamp
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional

from core.stock_cache import TTL, cached

_logger = logging.getLogger("sc_kpl")

# Android UA 必须（非 Dalvik 返回 errcode=0 但 List=[]）
_UA = "Dalvik/2.1.0 (Linux; U; Android 12; ALN-AL00 Build/W528JS)"
_QUERY_INTERVAL = 1.0
_DIRECT_PROXY_HANDLER = urllib.request.ProxyHandler({})
_DIRECT_OPENER = urllib.request.build_opener(_DIRECT_PROXY_HANDLER)

_HOSTS = {
    "hq": "https://apphq.longhuvip.com/w1/api/index.php",  # 实时
    "his": "https://apphis.longhuvip.com/w1/api/index.php",  # 历史
    "hwhq": "https://apphwhq.longhuvip.com/w1/api/index.php",  # 行情
    "shhq": "https://apphwshhq.longhuvip.com/w1/api/index.php",  # 情绪
}

_last_request = 0.0
# V16.4.1: 节流时间戳加锁——多线程并发下原 0.6s 间隔被打穿(报告脚本 ThreadPoolExecutor 场景)
_throttle_lock = threading.Lock()


def _throttle() -> None:
    """进程内连接级限频（1.0s/请求）。"""
    global _last_request
    with _throttle_lock:
        _last_request = advance_interval_timestamp(_last_request, _QUERY_INTERVAL)


def _post(host: str, params: Dict[str, Any]) -> Dict[str, Any]:
    """POST 请求（form 编码 + Dalvik UA）。"""
    from stock_common.sc_network import _source_rate_limit_wait

    _source_rate_limit_wait(_HOSTS[host])
    _throttle()
    body = urllib.parse.urlencode(params, doseq=True).encode("utf-8")
    req = urllib.request.Request(
        _HOSTS[host],
        data=body,
        headers={
            "User-Agent": _UA,
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "Connection": "Keep-Alive",
        },
        method="POST",
    )
    try:
        with _DIRECT_OPENER.open(req, timeout=15) as r:
            payload = json.loads(r.read().decode("utf-8", errors="ignore"))
        if isinstance(payload, dict):
            return payload
        return {"_err": "unexpected JSON response shape"}
    except Exception as e:
        _logger.warning(f"kpl {host} {params.get('a')}: {e}")
        return {"_err": str(e)[:120]}


def _base() -> Dict[str, Any]:
    """基础参数（DeviceID 固定——匿名接口仅需此）。"""
    return {
        "PhoneOSNew": 1,
        "DeviceID": os.environ.get("KPL_DEVICE_ID", "d66474b3-fd78-3a95-a56d-76e29e765ea3"),
        "VerSion": "5.23.0.4",
        "apiv": "w44",
    }


def _raw_response_fields(value: Any, prefix: str = "") -> Dict[str, Any]:
    """Expose scalar leaves from a raw JSON response under stable dotted paths."""
    fields: Dict[str, Any] = {}
    if isinstance(value, dict):
        for key, child in value.items():
            path = f"{prefix}.{key}" if prefix else str(key)
            fields.update(_raw_response_fields(child, path))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            path = f"{prefix}[{index}]" if prefix else f"[{index}]"
            fields.update(_raw_response_fields(child, path))
    elif prefix and value is not None:
        fields[f"raw_response:{prefix}"] = value
    return fields


def _include_raw_response(
    result: Dict[str, Any], payload: Dict[str, Any], capture_raw: bool
) -> Dict[str, Any]:
    if not capture_raw:
        return result
    captured = dict(result)
    captured["__raw_response__"] = payload
    if "_err" in payload or payload.get("errcode") != "0":
        error = payload.get("_err") or f"KPL response errcode={payload.get('errcode')!r}"
        captured["__error__"] = str(error)[:200]
    captured.update(_raw_response_fields(payload))
    return captured


def _optional_int(value: Any) -> Optional[int]:
    """转换来源数值；缺失、空串和非法值保留为 None，不伪造 0。"""
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    try:
        numeric = float(str(value).replace(",", "").strip())
        return int(numeric) if math.isfinite(numeric) and numeric.is_integer() else None
    except (TypeError, ValueError, OverflowError):
        return None


def _optional_float(value: Any) -> Optional[float]:
    """转换来源数值；缺失、空串和非法值保留为 None，不伪造 0。"""
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    try:
        numeric = float(str(value).replace(",", "").strip())
        return numeric if math.isfinite(numeric) else None
    except (TypeError, ValueError, OverflowError):
        return None


@cached(category="kpl_sentiment_v2", ttl_seconds=TTL["kpl_sentiment"], trading_day=True)
def get_kpl_market_sentiment(capture_raw: bool = False) -> Dict[str, Any]:
    """KPL 市场情绪（ChangeStatistics）——情绪指标 strong(0-100)/连板高度/涨停家数。

    字典 §12.17：info=[ztjs 涨停家数, Day, df_num 大幅回撤, strong 情绪指标分值, lbgd 连板高度] + tip 提示
    来源内语义证据：docs/field_verification/adjudications/20261124_kpl_market_sentiment_fields.md
    strong 为 0–100 分值，不是百分比或概率；lbgd 已用同批完整涨停名单的已验证
    col_15 最大值闭环。day 是响应日期标签，不是 as_of_date。
    """
    p = _base()
    p.update({"a": "ChangeStatistics", "st": 10, "c": "HomeDingPan"})
    d = _post("hq", p)
    if "_err" in d or d.get("errcode") != "0":
        return _include_raw_response({}, d, capture_raw)
    info_rows = d.get("info")
    info = (
        info_rows[0]
        if isinstance(info_rows, list) and info_rows and isinstance(info_rows[0], dict)
        else {}
    )
    return _include_raw_response(
        {
            "ztjs": _optional_int(info.get("ztjs")),
            "df_num": _optional_int(info.get("df_num")),
            "strong": _optional_int(info.get("strong")),
            "lbgd": _optional_int(info.get("lbgd")),
            "day": info.get("Day", ""),
            "tip": d.get("tip", ""),
        },
        d,
        capture_raw,
    )


def get_kpl_up_down(capture_raw: bool = False) -> Dict[str, Any]:
    """KPL 涨跌家数（MoodNumCount）——涨跌家数/涨停跌停/全市场量能。

    字典 §12.17：list={SZJS 上涨, XDJS 下跌, ZTJS 涨停, DTJS 跌停, qscln 全市场成交额(万元), q_zrcs 前一交易日成交额(万元), bl 成交额较前一交易日变动百分比, color}。
    qscln 和 q_zrcs 的来源内释义见 docs/field_verification/adjudications/20261127_kpl_turnover_amounts_evidence.md。
    两个原始键的 market_sources 精确路径登记见
    docs/field_verification/adjudications/20261128_kpl_moodnumcount_amount_raw_alias_evidence.md。
    MoodNumCount.list.bl 在当前 w44 请求版本下的实证定义见
    docs/field_verification/adjudications/20261128_kpl_moodnumcount_bl_evidence.md。
    MoodNumCount.list.SZJS / XDJS / DTJS 的来源内释义及口径边界见
    docs/field_verification/adjudications/20261128_kpl_moodnumcount_counts_evidence.md。
    下方归一化字段名 broken_ratio 是历史兼容名称，不表示涨停破板率；后者来自独立 RiseFallAnalysis 端点。
    ZTJS 的来源内核验见 docs/field_verification/adjudications/20261124_kpl_market_sentiment_fields.md。
    """
    p = _base()
    p.update({"a": "MoodNumCount", "c": "MarketMood"})
    d = _post("shhq", p)
    if "_err" in d or d.get("errcode") != "0":
        return _include_raw_response({}, d, capture_raw)
    lst = d.get("list") or {}
    return _include_raw_response(
        {
            "rise_num": int(lst.get("SZJS") or 0),
            "fall_num": int(lst.get("XDJS") or 0),
            "zt_num": int(lst.get("ZTJS") or 0),
            "dt_num": int(lst.get("DTJS") or 0),
            "total_amount_wan": int(lst.get("qscln") or 0),  # 万
            "prev_amount_wan": int(lst.get("q_zrcs") or 0),
            "broken_ratio": float(lst.get("bl") or 0),
        },
        d,
        capture_raw,
    )


def get_kpl_plate_strength(
    top_n: int = 20,
    capture_raw: bool = False,
    date: Optional[str] = None,
    date_evidence_out: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    """KPL 精选板块强度（RealRankingInfo ZSType=7）——强度/涨幅/主力净额/今明 PE。

    Type=1 字典 §12.17：list 19 元素数组：
      [0]=板块代码 [1]=名称 [2]=强度 [3]=涨幅 [4]=涨速 [5]=成交额 [6]=主力净额
      [7]=主买 [8]=主卖 [9]=量比 [10]=流通值 [12]=300万大单净额 [13]=总市值
      [14]=机构增仓 [15]=今PE [16]=明PE
    [9] 的来源内语义及未公开的公式边界见
    docs/field_verification/adjudications/20261128_kpl_plate_vol_ratio_semantics.md。
    date: 可选目标数据日（YYYY-MM-DD）。传入时走 apphis / Type=5 历史端，并固定 09:25–15:00；
          响应 Day 必须唯一且与请求日相同。Type=1 的字段语义裁决不适用于 Type=5，故历史模式
          只返回 code/name 和可选原始列。不传时走 apphq / Type=1 实时端并返回已登记的字段名。
    """
    p = _base()
    p.update(
        {
            "a": "RealRankingInfo",
            "Order": 1,
            "st": top_n,
            "Type": 5 if date else 1,
            "c": "ZhiShuRanking",
            "Index": 0,
            "ZSType": 7,
        }
    )
    requested_date: Optional[str] = None
    if date:
        from datetime import datetime

        normalized_date = str(date).strip().replace("/", "-")
        if len(normalized_date) == 8 and normalized_date.isdigit():
            normalized_date = f"{normalized_date[:4]}-{normalized_date[4:6]}-{normalized_date[6:]}"
        requested_date = datetime.strptime(normalized_date, "%Y-%m-%d").date().isoformat()
        p["Date"] = requested_date
        p["RStart"] = "0925"
        p["REnd"] = "1500"
    d = _post("his" if date else "hq", p)
    if "_err" in d or d.get("errcode") != "0":
        return []
    if requested_date is not None:
        response_day = d.get("Day")
        if date_evidence_out is not None:
            date_evidence_out.update(
                {"requested_date": requested_date, "response_day": response_day}
            )
        response_days = response_day if isinstance(response_day, list) else [response_day]
        normalized_days = [
            str(value).strip().replace("/", "-")
            for value in response_days
            if value is not None and str(value).strip()
        ]
        if normalized_days != [requested_date]:
            raise RuntimeError(
                "KPL historical response day mismatch: "
                f"requested={requested_date}, response={response_day!r}"
            )
    out = []
    for row in d.get("list") or []:
        if len(row) < 17:
            continue
        result = {"code": row[0], "name": row[1]}
        if requested_date is None:
            result.update(
                {
                    "strength": _optional_float(row[2]),
                    "change_pct": _optional_float(row[3]),
                    "speed": _optional_float(row[4]),
                    "amount": _optional_float(row[5]),
                    "main_inflow": _optional_float(row[6]),
                    "main_buy": _optional_float(row[7]),
                    "main_sell": _optional_float(row[8]),
                    "vol_ratio": _optional_float(row[9]),
                    "circulation_value": _optional_float(row[10]),
                    "big_order_300w_net": _optional_float(row[12]),
                    "total_value": _optional_float(row[13]),
                    "institution_add": _optional_float(row[14]),
                    "pe_now": _optional_float(row[15]),
                    "pe_next": _optional_float(row[16]),
                }
            )
        if capture_raw:
            result["raw_columns"] = {
                f"col_{index:02d}": value for index, value in enumerate(row) if index not in (0, 1)
            }
            result["__raw_row__"] = row
        out.append(result)
    return out


def get_kpl_limit_up_detail(
    pid_type: int = 1, date: Optional[str] = None, capture_raw: bool = False
) -> List[Dict[str, Any]]:
    """KPL 连板梯队（DailyLimitPerformance）——涨停股明细（涨停原因/封单/主力）。

    字典 §12.17：PidType=1 首板 / 2 二板 / 3 三板 / 4 四板 / 5 更高
    历史查询使用 HisHomeDingPan，实时查询使用 HomeDingPan。
    当前归一化字段使用 row[0:2]、row[4:13]、row[14]、row[17]、row[19]；其余位置仅在
    capture_raw=True 时保留于 raw_columns，不应按旧注释中的常量或字段猜测写入业务输出。
    2026-11-06 的历史实证裁决已将 raw_columns.col_15（当前连续涨停板数）、col_21（现价）
    和 col_22（当日涨跌幅）登记为来源内 E3 已验证语义。2026-11-16 将 col_20 定为同一来源日
    按 col_19 分类码分组后的涨停梯队返回行数；不等同于 KPH industry_limit_up_count。
    2026-11-18 以 20 个来源交易日和 13 组同股同日历史行情核定 row[17]/col_17 为振幅%，
    其值与东财日 K f58 及 OHLC 公式吻合；证据见 docs/field_verification/adjudications/
    20261118_kpl_amplitude_empirical_semantics.md。开盘啦公开资料仍未说明 DailyLimitPerformance
    的正式原始列号契约；其他未核列继续只保留在 raw_columns，不新增归一化输出。
    col_15 与 KPH.limit_count 不同义；与 Eastmoney push2ex 的逐值映射仍待其来源日期确认。
    col_20 证据见 docs/field_verification/adjudications/20261116_kpl_col20_category_limit_up_count.md；
    col_15/21/22 证据见 docs/field_verification/adjudications/20261106_kpl_raw_columns_semantics.md。
    """
    p = _base()
    p.update(
        {
            "a": "DailyLimitPerformance",
            "Order": 0,
            "st": 2000,
            "c": "HisHomeDingPan" if date else "HomeDingPan",
            "Index": 0,
            "PidType": pid_type,
            "Type": 4,
        }
    )
    if date:
        p["Day"] = date
    host = "his" if date else "hwhq"
    d = _post(host, p)
    if "_err" in d or d.get("errcode") != "0":
        if capture_raw:
            return [
                {
                    "__error__": str(d.get("_err") or f"KPL response errcode={d.get('errcode')!r}")[
                        :200
                    ],
                    "__identity__": {"pid_type": pid_type},
                    "__raw_response__": d,
                }
            ]
        return []
    out = []
    for grp in d.get("info") or []:
        # info 嵌套：[[[row1], [row2], ...]] —— 遍历全部行
        rows = grp if isinstance(grp, list) and grp and isinstance(grp[0], list) else [grp]
        for row in rows:
            if not isinstance(row, list) or len(row) < 14:
                continue
            result = {
                "code": row[0],
                "name": row[1],
                "zt_time": row[4] if len(row) > 4 else None,
                "reason": row[5] if len(row) > 5 else "",
                "seal_amount": _f(row[6]) if len(row) > 6 else 0,
                "max_seal": _f(row[7]) if len(row) > 7 else 0,
                "main_inflow": _f(row[8]) if len(row) > 8 else 0,
                "main_buy": _f(row[9]) if len(row) > 9 else 0,
                "main_sell": _f(row[10]) if len(row) > 10 else 0,
                "amount": _f(row[11]) if len(row) > 11 else 0,
                "sector": row[12] if len(row) > 12 else "",
                "turnover_real": _f(row[14]) if len(row) > 14 else 0,
                "amplitude": _f(row[17]) if len(row) > 17 else 0,
                "sector_code": row[19] if len(row) > 19 else "",
            }
            if capture_raw:
                result["pid_type"] = pid_type
                result["raw_columns"] = {
                    f"col_{index:02d}": value
                    for index, value in enumerate(row)
                    if index not in (0, 1)
                }
                result["__raw_row__"] = row
            out.append(result)
    return out


def get_kpl_broken_ratio(capture_raw: bool = False) -> Dict[str, Any]:
    """KPL RiseFallAnalysis 原始计数字段。

    zt、dt、zt_natural、dt_ever、broken_num 的来源内类别计数语义已定案；自然涨停与曾跌停
    的服务端名单筛选规则未公开。market_sources.kpl_broken_ratio.broken_ratio 已按
    25 个保留期响应定案为涨停破板率，样本符合 broken_num / (zt + broken_num) × 100；
    公式是样本归纳，不声称为官方公布公式。MoodNumCount 的 kpl_up_down.broken_ratio
    来自 list.bl，释义仍未定案，不能与本字段混用。字段证据见
    docs/field_verification/adjudications/20261127_kpl_broken_ratio_evidence.md、
    docs/field_verification/adjudications/20261127_kpl_rise_fall_counts.md 与
    docs/field_verification/adjudications/20261127_kpl_natural_ever_down.md。
    本适配器当前保留用于采集和研究，未接入正式报告的计数口径。
    """
    p = _base()
    p.update({"a": "RiseFallAnalysis", "c": "HomeDingPan"})
    d = _post("shhq", p)
    if "_err" in d or d.get("errcode") != "0":
        return _include_raw_response({}, d, capture_raw)
    info = (d.get("info") or [[]])[0]
    if not isinstance(info, list) or len(info) < 6:
        return _include_raw_response({}, d, capture_raw)
    return _include_raw_response(
        {
            "zt": _optional_int(info[0]),
            "dt": _optional_int(info[1]),
            "zt_natural": _optional_int(info[2]),
            "dt_ever": _optional_int(info[3]),
            "broken_ratio": _optional_float(info[4]),
            "broken_num": _optional_int(info[5]),
            "date": str(info[6]) if len(info) > 6 else "",
        },
        d,
        capture_raw,
    )


def _f(v: Any) -> float:
    try:
        value = float(v) if v not in ("", None, "--") else 0.0
        return value if math.isfinite(value) else 0.0
    except (TypeError, ValueError):
        return 0.0


if __name__ == "__main__":
    print("情绪:", get_kpl_market_sentiment())
    print("涨跌家数:", get_kpl_up_down())
    print("涨停梯队首板:", len(get_kpl_limit_up_detail(1)), "只")
    print("板块强度 top3:", get_kpl_plate_strength(3)[:1])
    print("涨跌停:", get_kpl_broken_ratio())
