"""_holders.py — V17.2 拆包子模块（共享命名空间片段，由 __init__ 载入）

本文件现为独立可导入子模块（不再经 exec 注入）。
由 stock_common/sc_datasource/__init__.py 通过  显式 re-export 到包命名空间；
跨片段符号由各子模块函数体内的局部懒导入（from ._DEFINER import NAME）提供，
共享可变状态集中于 _shared.py（单实例）。
"""

from __future__ import annotations
from typing import Any, Dict, List, Optional, cast
from datetime import date, datetime, timedelta, timezone
import asyncio
import code
import re
import time
from stock_common.sc_network import (
    _HTTP_SESSION,
    UA,
    _async_quick_request,
    _debug_log,
    _gen_wait_process_interval,
    _quick_request,
)
from stock_common.sc_utils import _load_settings, _safe_float, em_exchange_prefix
from core.stock_cache import TTL, cached, get_cache, make_valid_if, set_cache
from ._shared import (
    _CNINFO_ORGID_CACHE,
    _HOLDER_CACHE_REFRESH,
    _HOLDER_CACHE_TTL,
    _holder_structure_cache,
)


def _fetch_cninfo_announcement_pages(
    payload: Dict[str, Any], headers: Dict[str, str], page_size: int
) -> tuple[List[Dict[str, Any]], Optional[int], int, bool, bool]:
    """Fetch a bounded number of CNINFO pages and report whether the range is complete."""
    rows: List[Dict[str, Any]] = []
    total: Optional[int] = None
    pages_fetched = 0
    response_valid = False
    page_limit = 3
    page_count: Optional[int] = None
    normalized_page_size = max(1, page_size)
    for page_number in range(1, page_limit + 1):
        request_payload = {**payload, "pageNum": str(page_number)}
        response = _quick_request(
            "https://www.cninfo.com.cn/new/hisAnnouncement/query",
            data=request_payload,
            headers=headers,
            method="POST",
            timeout=15,
        )
        if response is None:
            break
        document = response.json()
        if not isinstance(document, dict):
            break
        response_valid = True
        page_rows = document.get("announcements", []) or []
        if not isinstance(page_rows, list):
            break
        pages_fetched += 1
        rows.extend(item for item in page_rows if isinstance(item, dict))
        for key in ("totalAnnouncement", "total", "totalCount"):
            value = document.get(key)
            try:
                if value is not None:
                    total = max(0, int(value))
                    break
            except (TypeError, ValueError, OverflowError):
                continue
        if total is not None:
            page_count = (total + normalized_page_size - 1) // normalized_page_size
        elif page_count is None:
            for key in ("totalpages", "totalPages"):
                try:
                    if document.get(key) is not None:
                        page_count = max(0, int(document[key]))
                        break
                except (TypeError, ValueError, OverflowError):
                    continue
        if not page_rows or page_count is None or page_number >= page_count:
            break
    complete = (
        page_count is not None
        and pages_fetched >= page_count
        and (total is None or len(rows) >= total)
    )
    return rows, total, pages_fetched, complete, response_valid


def _holder_fetch_from_sqlite(code: str) -> Optional[Dict[str, Any]]:
    """从 SQLite 获取股东户数数据。"""
    try:
        from core.stock_cache import get_cache

        cache_key = f"holder_data:{code}"
        cached_data = get_cache("holder", "holder_data", cache_key)
        if isinstance(cached_data, dict):
            return cached_data
    except Exception as _e:
        _debug_log(f"datasource holder fetch sqlite error: {_e}")
    return None


def _holder_update_sqlite(code: str, records: List[Dict[str, Any]], timestamp: float) -> None:
    """更新 SQLite 中的股东户数数据。"""
    try:
        from core.stock_cache import set_cache

        cache_key = f"holder_data:{code}"
        data = {"records": records, "updated": timestamp}
        # 使用 holder_cache 的 TTL（60天）
        set_cache("holder", "holder_data", data, _HOLDER_CACHE_TTL, cache_key)
    except Exception as _e:
        _debug_log(f"datasource holder update sqlite error: {_e}")


def _holder_fetch_em(code: str, page_size: int) -> List[Dict[str, Any]]:
    """从东财获取股东户数 → 按日期升序的 records 列表。"""
    from ._eastmoney import _em_filter

    data = _em_filter(
        code, "RPT_F10_EH_HOLDERNUM", page_size=page_size, sort_columns="END_DATE", sort_types="-1"
    )
    if not data:
        return []
    records: List[Dict[str, Any]] = []
    for r in data:
        records.append(
            {
                "date": str(r.get("END_DATE", ""))[:10],
                "holder_num": int(r.get("HOLDER_TOTAL_NUM") or 0),
                "avg_shares": _safe_float(r.get("AVG_FREE_SHARES")),
            }
        )
    records.sort(key=lambda x: str(x.get("date", "")))
    return records


def _normalize_tdx_finance_update_date(value: Any) -> Optional[str]:
    """将 TDX 财务数据更新日规范为 ISO 日期；拒绝无法确认的格式。"""
    raw = str(value).strip() if value is not None else ""
    if re.fullmatch(r"\d{8}(?:\.0+)?", raw):
        raw = raw[:8]
        date_format = "%Y%m%d"
    elif re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw):
        date_format = "%Y-%m-%d"
    else:
        return None
    try:
        return datetime.strptime(raw, date_format).date().isoformat()
    except ValueError:
        return None


def _holder_fetch_tdx_optimized(code: str, records: List[Dict[str, Any]], now: float) -> bool:
    """从 TDX 拿最新 1 期，去重后追加到 records（优化版：直接更新 SQLite）。"""
    from core.tdx_client import _get_tdx_client

    client = _get_tdx_client()
    if client is None:
        return False
    info = client.get_finance_info(
        1 if em_exchange_prefix(code, upper=True) == "SH" else 0, code
    )  # V17.2.11
    if info is None or info.empty:
        return False
    # V15.1: 修正股东户数 key（参考 docs/field_dict.md 第 7 章）
    # 正确 key: gudongrenshu（无下划线）
    hnum = int(info.iloc[0].get('gudongrenshu', 0))
    # TDX 适配器输出财务数据更新日；保留样本既有 YYYYMMDD 与 ELTDX ISO 格式。
    date_str = _normalize_tdx_finance_update_date(info.iloc[0].get("updated_date"))
    if hnum <= 0 or date_str is None:
        return False
    if not records or records[-1].get("holder_num") != hnum:
        records.append({"date": date_str, "holder_num": hnum})
        if len(records) > 10:
            records = records[-10:]
        _holder_update_sqlite(code, records, now)
        return True
    return False


def _holder_fetch_tdx(code: str, records: List[Dict[str, Any]], now: float) -> bool:
    """从 TDX 拿最新 1 期，去重后追加到 records（保持向后兼容）。"""
    return _holder_fetch_tdx_optimized(code, records, now)


def holder_change(code: str, local_only: bool = False) -> List[Dict[str, Any]]:
    """获取股东户数多期变化（优化版：直接使用 SQLite）。

    逻辑：
      - 缓存新鲜 < 60 天 → 直接返回
      - 缓存为空 → F10 优先（多期）→ 东财 10 期兜底
      - 缓存过期 ≥ 60 天且 < 90 天 → TDX 追加 1 期（同季度增量）
      - 缓存过期 ≥ 90 天 → F10 优先 → 东财 5 期兜底

    返回: [{date, holder_num, change_num, change_ratio, avg_shares}, ...] 最新在前

    V17.0(2026-08-15) H6 修复: 新增 local_only——缓存未命中时直接返回 []
    （val 策略23 全市场扫描禁逐股网络请求, 仅缓存命中判筹码集中）。
    """
    from core.stock_cache import get_cache

    # 尝试从缓存获取
    cache_key = f"holder_data:{code}"
    cached_data = get_cache("holder", "holder_change", cache_key)

    if isinstance(cached_data, list):
        return cached_data
    if local_only:
        return []

    # 缓存未命中，重新获取数据
    now = time.time()

    # 尝试从 SQLite 获取现有记录
    existing_data = _holder_fetch_from_sqlite(code)
    if existing_data:
        records = existing_data.get("records", [])
        updated = existing_data.get("updated", 0)
        age = now - updated

        # ① 缓存新鲜 < 60 天 → 直接返回
        if age < _HOLDER_CACHE_TTL:
            return _compute_holder_changes(records)

        # ② 缓存过期 ≥ 90 天 → F10 优先 → 东财 5 期兜底（跨季度补全）
        if age >= _HOLDER_CACHE_REFRESH:
            # V9.0: F10 优先（76+ 期，远多于东财 5 期）
            f10_records = _holder_fetch_f10(code)
            if f10_records:
                _holder_update_sqlite(code, f10_records, now)
                return _compute_holder_changes(f10_records)
            records = _holder_fetch_em(code, 5)
            if records:
                _holder_update_sqlite(code, records, now)
                return _compute_holder_changes(records)
    else:
        records = []

    # ③ 缓存为空 → F10 优先 → 东财 10 期兜底（首次初始化）
    if not records:
        # V9.0: F10 优先（一次拿全所有历史期数）
        f10_records = _holder_fetch_f10(code)
        if f10_records:
            _holder_update_sqlite(code, f10_records, now)
            return _compute_holder_changes(f10_records)
        records = _holder_fetch_em(code, 10)
        if records:
            _holder_update_sqlite(code, records, now)
            return _compute_holder_changes(records)

    # ④ 尝试从 SQLite 获取现有记录（如果还没有的话）
    if not records:
        existing_data = _holder_fetch_from_sqlite(code)
        if existing_data:
            records = existing_data.get("records", [])

    # ⑤ 缓存过期 ≥ 60 天且 < 90 天 → TDX 追加 1 期
    if _holder_fetch_tdx_optimized(code, records, now):
        return _compute_holder_changes(records)

    # ⑥ 全部失败 → 返回现有记录
    return _compute_holder_changes(records)


def _holder_fetch_f10(code: str) -> List[Dict[str, Any]]:
    """V9.0: 从 F10 股东研究获取股东户数多期记录。

    F10 holder_count 通常包含 76+ 期历史数据，远多于东财 10 期。
    字段映射：F10 entry (period + 股东人数(户) + 人均流通股(股) + etc.) → records [{date, holder_num, avg_shares}]
    """
    try:
        from core.tdx_client import tdx_get_shareholder_research

        f10 = tdx_get_shareholder_research(code)
        if not f10:
            return []
        holder_count = f10.get('holder_count', [])
        if not holder_count:
            return []
        records: List[Dict[str, Any]] = []
        for entry in holder_count:
            period = (entry.get('period', '') or '').strip()
            if not period:
                continue
            # F10 字段名带后缀，如 "股东人数(户)"、"人均流通股(股)"
            # 用 startswith 匹配，兼容不同后缀
            holder_num = 0
            for k, v in entry.items():
                if k.startswith('股东人数') or k.startswith('股东户数') or k == '户数':
                    holder_num = int(_safe_float(v or 0))
                    break
            if holder_num <= 0:
                continue
            avg_shares = 0.0
            for k, v in entry.items():
                if (
                    k.startswith('人均流通股')
                    or k.startswith('户均持股')
                    or k.startswith('户均流通股')
                    or k.startswith('人均持股')
                ):
                    avg_shares = _safe_float(v or 0)
                    break
            records.append(
                {
                    "date": str(period)[:10],
                    "holder_num": holder_num,
                    "avg_shares": avg_shares,
                }
            )
        # 按日期升序（_compute_holder_changes 内部会 reverse）
        records.sort(key=lambda x: x["date"])
        return records
    except Exception as _e:
        _debug_log(f"datasource holder_change ({code}): {_e}")
        return []


async def holder_change_async(session: Any, code: str) -> List[Dict[str, Any]]:
    """async 版：股东户数多期变化（代理到同步版）。"""
    return await asyncio.to_thread(holder_change, code)


def _compute_holder_changes(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """从原始记录列表计算环比变化。"""
    if not records:
        return []
    result = []
    for i in range(len(records)):
        r = records[i]
        prev_num = records[i - 1]["holder_num"] if i > 0 else 0
        change_num = r["holder_num"] - prev_num if i > 0 and prev_num > 0 else 0
        change_ratio = round(change_num / prev_num * 100, 2) if i > 0 and prev_num > 0 else 0.0
        result.append(
            {
                "date": r["date"],
                "holder_num": r["holder_num"],
                "change_num": change_num,
                "change_ratio": change_ratio,
                "avg_shares": r.get("avg_shares", 0),
            }
        )
    # 最新在前
    result.reverse()
    return result


def _cninfo_get_orgid(code: str) -> str:
    """动态查询巨潮公告的 orgId（SKILL.md V3.2.2 推荐）。

    优先从缓存获取，缓存未命中时先尝试动态查询官方映射表，
    失败则使用硬编码fallback。

    Args:
        code: 股票代码

    Returns:
        orgId 字符串
    """
    # 先查缓存
    if code in _CNINFO_ORGID_CACHE:
        return _CNINFO_ORGID_CACHE[code]

    # 硬编码 fallback（用于动态查询失败时）
    # 市场前缀 → cninfo orgId 前缀：
    #   6xxxxx(沪市主板/科创板) → gssh0
    #   8xxxxx/4xxxxx/92xxxx(北交所) → gsbj0
    #   0xxxxx/3xxxxx(深市) → gssz0
    # M10 修复：原代码把 92x(北交所新代码段) 落入 else 得 gssz0(深市)，单位/主体错乱；
    # 现归入北交所分支。
    if em_exchange_prefix(code, upper=True) == "SH":  # V17.2.11: 收敛散点 startswith("6")
        fallback = f"gssh0{code}"
    elif code.startswith("8") or code.startswith("4") or code.startswith("92"):
        fallback = f"gsbj0{code}"
    else:
        fallback = f"gssz0{code}"

    # 尝试动态查询（SKILL.md V3.2.2 推荐方案）
    # M10 修复：原仅查 szse(深市) 列表，沪/北交所代码恒查不到 → 恒走错误 fallback。
    # 现按市场补充 shse(沪市) 列表，任一命中即返回真实 orgId。
    _cninfo_json_candidates = [
        "https://www.cninfo.com.cn/new/data/szse_stock.json",
        "https://www.cninfo.com.cn/new/data/shse_stock.json",
    ]
    for url in _cninfo_json_candidates:
        try:
            r = _quick_request(url, timeout=10)
            if r is not None:
                data = r.json()
                for item in data:
                    if item.get("code") == code:
                        orgid = str(item.get("orgId") or fallback)
                        _CNINFO_ORGID_CACHE[code] = orgid
                        return orgid
        except Exception as _e:
            _debug_log(f"datasource cninfo orgid query error ({url}): {_e}")

    # 动态查询失败，返回硬编码 fallback
    _CNINFO_ORGID_CACHE[code] = fallback
    return fallback


def get_strategic_announcements(
    code: str,
    page_size: int = 50,
    days: Optional[int] = None,
    importance_filter: bool = False,
    keywords: Optional[List[str]] = None,
    with_coverage: bool = False,
    *,
    query_day: date | None = None,
) -> Any:
    day = query_day or datetime.now(timezone(timedelta(hours=8))).date()
    return _cached_strategic_announcements(
        code, page_size, days, importance_filter, keywords, with_coverage, day
    )


@cached(
    category="announcements",
    ttl_seconds=TTL["announcements"],
    valid_if=lambda r: (
        bool(r)
        and (
            not isinstance(r, dict)
            or r.get("coverage", {}).get("status") in {"complete", "truncated_or_unknown"}
        )
    ),
)
def _cached_strategic_announcements(
    code: str,
    page_size: int,
    days: Optional[int],
    importance_filter: bool,
    keywords: Optional[List[str]],
    with_coverage: bool,
    query_day: date,
) -> Any:
    """巨潮公告查询 → orgId → searchkey → TDX F10 三层兜底（SKILL.md V3.2.2 增强：动态orgId查询）。

    Args:
        code: 股票代码
        page_size: 返回数量上限
        days: 限定最近 N 天，None=不限（长线），30=中线，7=短线
        importance_filter: V7.5新增，是否仅返回重要公告（True=仅重要，False=全部）
        keywords: V17.0 S4 新增——自定义关键词过滤（覆盖默认列表；mak 异动公告用 ["异常波动"]）
        with_coverage: 同时返回接口范围、分页和完整性元数据
    返回: [{title, date, type, is_important}, ...]
    """
    # 计算日期范围
    sd_str = ""
    if days:
        sd_str = (query_day - timedelta(days=max(days - 1, 0))).strftime("%Y-%m-%d")
        td_str = query_day.strftime("%Y-%m-%d")
        se_date = f"{sd_str}~{td_str}"
    else:
        se_date = ""

    # SKILL.md V3.2.2 推荐：先尝试动态查询orgId，失败则用硬编码fallback
    ext_org_id = _cninfo_get_orgid(code)

    payload = {
        "orgId": ext_org_id,
        "stock": f"{code},{ext_org_id}",
        "tabName": "fulltext",
        "pageSize": str(page_size),
        "pageNum": "1",
        "column": "",
        "category": "",
        "plate": "",
        "seDate": se_date,
        "searchkey": "",
        "secid": "",
        "sortName": "",
        "sortType": "",
        "isHLtitle": "true",
    }
    headers = {
        "User-Agent": UA,
        "Content-Type": "application/x-www-form-urlencoded",
        "Referer": "https://www.cninfo.com.cn/new/disclosure",
    }
    _cfg = _load_settings()
    if keywords is None:
        keywords = _cfg.get(
            "announcement_keywords",
            [
                "回购",
                "增持",
                "减持",
                "年报",
                "分红",
                "派息",
                "激励",
                "员工持股",
                "战略合作",
                "业绩预告",
                "中标",
                "立案",
                "合同",
                "收购",
                "股权转让",
                "异动",
                "严重异动",
            ],
        )
    _noise = _cfg.get("announcement_noise", ["摘要", "提示性", "英文版"])
    _importance_kw = _cfg.get("announcement_importance_keywords", [])
    source = "cninfo_orgid"
    reported_total: Optional[int] = None
    pages_fetched = 0
    pagination_complete = False
    cninfo_response_valid = False
    try:
        (
            anns,
            reported_total,
            pages_fetched,
            pagination_complete,
            cninfo_response_valid,
        ) = _fetch_cninfo_announcement_pages(payload, headers, page_size)
        if not anns:
            # orgId 失败 → searchkey 兜底
            payload2 = {
                "orgId": "",
                "stock": "",
                "tabName": "fulltext",
                "pageSize": str(page_size),
                "pageNum": "1",
                "column": "",
                "category": "",
                "plate": "",
                "seDate": se_date,
                "searchkey": str(code),
                "secid": "",
                "sortName": "",
                "sortType": "",
                "isHLtitle": "true",
            }
            anns2, total2, pages2, complete2, response_valid2 = _fetch_cninfo_announcement_pages(
                payload2, headers, page_size
            )
            cninfo_response_valid = cninfo_response_valid or response_valid2
            if anns2 or total2 == 0:
                anns = anns2
                reported_total = total2
                pages_fetched = pages2
                pagination_complete = complete2
                source = "cninfo_searchkey"
        if not anns and query_day == datetime.now(timezone(timedelta(hours=8))).date():
            # 巨潮双路径均失败 → TDX F10 兜底
            try:
                from core.tdx_client import tdx_get_latest_announcements

                tdx_anns = tdx_get_latest_announcements(code, days=days or 0)
                if tdx_anns:
                    anns = [
                        {
                            "announcementTitle": a["title"],
                            "announcementTime": (
                                int(datetime.strptime(a["date"], "%Y-%m-%d").timestamp() * 1000)
                                if a.get("date")
                                else 0
                            ),
                        }
                        for a in tdx_anns
                    ]
                    source = "tdx_f10"
                    reported_total = None
                    pages_fetched = 0
                    pagination_complete = False
            except Exception as _e:
                _debug_log(f"datasource tdx announcements fallback error: {_e}")
        rows = []
        for item in anns:
            _sc = str(item.get("secCode", ""))
            if _sc and _sc != str(code):
                continue
            title = item.get("announcementTitle", "")
            title = re.sub(r'<[^>]+>', '', title)
            if any(k in title for k in keywords) and not any(noise in title for noise in _noise):
                ts = item.get("announcementTime", 0)
                if isinstance(ts, (int, float)) and ts > 1000000000000:
                    date_str = datetime.fromtimestamp(
                        ts / 1000, timezone(timedelta(hours=8))
                    ).strftime("%Y-%m-%d")
                else:
                    date_str = str(ts)[:10]
                # V7.5新增：重要等级标记
                is_important = any(imp_k in title for imp_k in _importance_kw)
                # 如果开启重要过滤且不是重要公告，跳过
                if importance_filter and not is_important:
                    continue
                rows.append(
                    {
                        "title": title,
                        "date": date_str,
                        "type": item.get("announcementTypeName", "") or "",
                        "is_important": is_important,
                        # V16.1: 保留 PDF 直链/公告 ID（sht/med/lng 可下附件）
                        "adjunct_url": item.get("adjunctUrl", "") or "",
                        "announcement_id": item.get("announcementId", "") or "",
                    }
                )
        if source.startswith("cninfo"):
            if not cninfo_response_valid:
                coverage_status = "request_failed_or_unavailable"
            else:
                coverage_status = "complete" if pagination_complete else "truncated_or_unknown"
        else:
            coverage_status = "unknown"
        coverage = {
            "source": source,
            "requested_days": days,
            "query_start": sd_str or None,
            "query_end": td_str if days else None,
            "page_size": page_size,
            "page_limit": 3,
            "pages_fetched": pages_fetched,
            "reported_total": reported_total,
            "returned_count": len(anns),
            "matched_count": len(rows),
            "complete": pagination_complete if source.startswith("cninfo") else None,
            "status": coverage_status,
        }
        return {"rows": rows, "coverage": coverage} if with_coverage else rows
    except Exception as _e:
        _debug_log(f"datasource strategic_announcements ({code}): {_e}")
        if with_coverage:
            return {
                "rows": [],
                "coverage": {
                    "source": source,
                    "requested_days": days,
                    "page_size": page_size,
                    "page_limit": 3,
                    "pages_fetched": pages_fetched,
                    "reported_total": reported_total,
                    "returned_count": 0,
                    "matched_count": 0,
                    "complete": False,
                    "status": "request_failed_or_unavailable",
                },
            }
        return []


async def get_strategic_announcements_async(
    session: Any, code: str, page_size: int = 50, days: Optional[int] = None
) -> List[Dict[str, Any]]:
    """async 版：巨潮公告查询

    V9.4: 原生 aiohttp 实现，移除 asyncio.to_thread 包装。
          TDX F10 兜底保留 asyncio.to_thread。
    """
    from datetime import datetime, timedelta

    _cfg = _load_settings()
    keywords = _cfg.get("announcement_keywords", [])
    _noise = _cfg.get("announcement_noise", ["摘要", "提示性", "英文版"])
    _importance_kw = _cfg.get("announcement_importance_keywords", [])

    if days:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        se_date = f"{start_date.strftime('%Y-%m-%d')}~{end_date.strftime('%Y-%m-%d')}"
    else:
        se_date = ""

    importance_filter = bool(_cfg.get("strategy_announcement_importance_filter", False))

    url = "http://www.cninfo.com.cn/new/hisAnnouncement/query"
    headers = {
        "User-Agent": UA,
        "Referer": "http://www.cninfo.com.cn/",
        "X-Requested-With": "XMLHttpRequest",
        "Content-Type": "application/json",
    }

    try:
        payload = {
            "orgId": "",
            "stock": str(code),
            "tabName": "fulltext",
            "pageSize": str(page_size),
            "pageNum": "1",
            "column": "",
            "category": "",
            "plate": "",
            "seDate": se_date,
            "searchkey": "",
            "secid": "",
            "sortName": "",
            "sortType": "",
            "isHLtitle": "true",
        }
        d = await _async_quick_request(
            session, url, data=payload, headers=headers, method="POST", timeout=15
        )
        anns: List[Dict[str, Any]] = []
        if isinstance(d, dict):
            anns = d.get("announcements", []) or []

        if not anns:
            payload2 = {
                "orgId": "",
                "stock": "",
                "tabName": "fulltext",
                "pageSize": str(page_size),
                "pageNum": "1",
                "column": "",
                "category": "",
                "plate": "",
                "seDate": se_date,
                "searchkey": str(code),
                "secid": "",
                "sortName": "",
                "sortType": "",
                "isHLtitle": "true",
            }
            d2 = await _async_quick_request(
                session, url, data=payload2, headers=headers, method="POST", timeout=15
            )
            if isinstance(d2, dict):
                anns2 = d2.get("announcements", []) or []
                if anns2:
                    anns = anns2

        if not anns:
            try:
                import asyncio
                from core.tdx_client import tdx_get_latest_announcements

                tdx_anns = await asyncio.to_thread(
                    tdx_get_latest_announcements, code, days=days or 0
                )
                if tdx_anns:
                    anns = [
                        {
                            "announcementTitle": a["title"],
                            "announcementTime": (
                                int(datetime.strptime(a["date"], "%Y-%m-%d").timestamp() * 1000)
                                if a.get("date")
                                else 0
                            ),
                        }
                        for a in tdx_anns
                    ]
            except Exception as _e:
                _debug_log(f"datasource tdx announcements fallback async error: {_e}")

        rows = []
        for item in anns:
            _sc = str(item.get("secCode", ""))
            if _sc and _sc != str(code):
                continue
            title = item.get("announcementTitle", "")
            title = re.sub(r'<[^>]+>', '', title)
            if any(k in title for k in keywords) and not any(noise in title for noise in _noise):
                ts = item.get("announcementTime", 0)
                if isinstance(ts, (int, float)) and ts > 1000000000000:
                    date_str = datetime.fromtimestamp(ts / 1000).strftime("%Y-%m-%d")
                else:
                    date_str = str(ts)[:10]
                is_important = any(imp_k in title for imp_k in _importance_kw)
                if importance_filter and not is_important:
                    continue
                rows.append(
                    {
                        "title": title,
                        "date": date_str,
                        "type": item.get("announcementTypeName", "") or "",
                        "is_important": is_important,
                        # V16.1: 保留 PDF 直链/公告 ID
                        "adjunct_url": item.get("adjunctUrl", "") or "",
                        "announcement_id": item.get("announcementId", "") or "",
                    }
                )
        return rows
    except Exception as _e:
        _debug_log(f"datasource strategic_announcements_async ({code}): {_e}")
        return []


@cached(
    category="financial",
    ttl_seconds=TTL["financial"],
    cross_verify=True,
    trading_day=True,
    valid_if=make_valid_if(),
)
def get_holder_structure(code: str) -> List[Dict[str, Any]]:
    """东财 RPT_F10_EH_HOLDERS → 多季度十大流通股东分类统计。
    模块级缓存，同一脚本运行期内不重复调 API。

    返回: [{date, total, northbound, foreign, foreign_count,
            domestic, domestic_count, individual, individual_count}, ...] 最新在前

    V9.1: 移除 F10 优先逻辑（F10 缺持股比例字段，机构持股计算为 0）。
    """
    from ._eastmoney import eastmoney_datacenter

    if code in _holder_structure_cache:
        return _holder_structure_cache[code]

    # V9.1: 已移除 F10 优先逻辑（F10 缺持股比例字段，机构持股计算为 0）

    # 东财 HTTP
    data = eastmoney_datacenter(
        code,
        "RPT_F10_EH_HOLDERS",
        columns="END_DATE,HOLDER_NAME,HOLD_NUM_RATIO",
        filter_str=f'(SECURITY_CODE="{code}")',
        page_size=50,
        sort_columns="END_DATE",
        sort_types="-1",
    )
    if not data:
        return []

    # 按报告期分组
    periods: Dict[str, List[Dict[str, Any]]] = {}
    for h in data:
        ed = str(h.get("END_DATE", ""))[:10]
        if ed not in periods:
            periods[ed] = []
        periods[ed].append(h)

    result = []
    for date_key in sorted(periods.keys(), reverse=True)[:4]:
        holders = periods[date_key]
        nb = fe = dm = ind = 0.0
        fc = dc = ic = 0
        dm_tags = {"国资": 0.0, "证金汇金": 0.0, "公募": 0.0, "险资": 0.0, "社保": 0.0}

        for h in holders[:10]:
            name = (h.get("HOLDER_NAME", "") or "").strip()
            ratio = float(h.get("HOLD_NUM_RATIO", 0))
            has_cn = any('\u4e00' <= c <= '\u9fff' for c in name)
            has_en = any(c.isalpha() and ord(c) < 128 for c in name)

            if '香港中央结算' in name or 'HKSCC' in name.upper():
                nb += ratio
            elif not has_cn and has_en:
                fe += ratio
                fc += 1
            elif (
                has_cn
                and len([c for c in name if '\u4e00' <= c <= '\u9fff']) <= 3
                and not any(
                    kw in name
                    for kw in [
                        '公司',
                        '基金',
                        '保险',
                        '银行',
                        '信托',
                        '证券',
                        '合伙',
                        '集团',
                        '投资',
                        '控股',
                    ]
                )
            ):
                ind += ratio
                ic += 1
            else:
                dm += ratio
                dc += 1
                # 境内机构细分
                if '社保' in name:
                    dm_tags["社保"] += ratio
                elif '保险' in name:
                    dm_tags["险资"] += ratio
                elif '中国证券金融' in name or '中央汇金' in name:
                    dm_tags["证金汇金"] += ratio
                elif '基金' in name:
                    dm_tags["公募"] += ratio
                elif '集团' in name or '国有' in name or '国资委' in name:
                    dm_tags["国资"] += ratio

        result.append(
            {
                "date": date_key,
                "total": round(nb + fe + dm + ind, 1),
                "northbound": round(nb, 2),
                "foreign": round(fe, 1),
                "foreign_count": fc,
                "domestic": round(dm, 1),
                "domestic_count": dc,
                "individual": round(ind, 1),
                "individual_count": ic,
                "dm_detail": {k: round(v, 1) for k, v in dm_tags.items() if v > 0},
            }
        )

    _holder_structure_cache[code] = result
    return result


async def get_holder_structure_async(
    session: Any, code: str, today_str: str = ""
) -> List[Dict[str, Any]]:
    """异步版 get_holder_structure"""
    import asyncio

    return await asyncio.to_thread(get_holder_structure, code)


def cninfo_irm(code: str, page_size: int = 30, page_num: int = 1) -> List[Dict[str, Any]]:
    """互动易问答（深沪统一走巨潮）。

    V9.6 新增：两步调用——先获取orgId，再获取问答列表。
    参数放query string（POST但body空），否则400。

    Args:
        code: 6位股票代码
        page_size: 每页条数，默认30
        page_num: 页码，默认1

    Returns:
        问答列表，包含 question/answer/ask_time/answerer 字段
    """
    from datetime import datetime

    # 巨潮互动易无统一入口（交易所直连）；两步请求均按 CNINFO 来源组跨进程限速。
    try:
        from stock_common.sc_network import _source_rate_limit_wait

        _source_rate_limit_wait("https://irm.cninfo.com.cn/newircs/index/queryKeyboardInfo")
        # Shared session has trust_env=False; request-level None proxies do not override ALL_PROXY.
        r1 = _HTTP_SESSION.post(
            "https://irm.cninfo.com.cn/newircs/index/queryKeyboardInfo",
            data={"keyWord": code},
            headers={"User-Agent": UA},
            timeout=10,
        )
        d1 = r1.json().get("data") or []
        if not d1:
            return []
        # P0 修复(#440): 键盘查询为模糊搜索, 返回结果必须精确匹配请求代码。
        # 即使只有一个模糊结果也不能沿用, 否则可能把其他公司的问答写进请求股票名下。
        _matched = None
        for _it in d1:
            if str(_it.get("stockCode") or "") == str(code) or str(_it.get("code") or "") == str(
                code
            ):
                _matched = _it
                break
        if _matched is None:
            _debug_log(f"datasource cninfo_irm ({code}): keyword lookup has no exact stock code")
            return []
        org_id = _matched.get("secid")
        if not org_id:
            _debug_log(f"datasource cninfo_irm ({code}): exact keyword result has no secid")
            return []

        params = {
            "_t": 1,
            "stockcode": code,
            "orgId": org_id,
            "pageSize": page_size,
            "pageNum": page_num,
            "keyWord": "",
            "startDay": "",
            "endDay": "",
        }
        _source_rate_limit_wait("https://irm.cninfo.com.cn/newircs/company/question")
        r2 = _HTTP_SESSION.post(
            "https://irm.cninfo.com.cn/newircs/company/question",
            params=params,
            headers={"User-Agent": UA},
            timeout=10,
        )
        rows = r2.json().get("rows") or []

        out = []
        for it in rows:
            if str(it.get("stockCode") or "") != str(code):
                _debug_log(
                    f"datasource cninfo_irm ({code}): skipped response row for "
                    f"stockCode={it.get('stockCode')}"
                )
                continue
            pd = it.get("pubDate")
            out.append(
                {
                    "code": it.get("stockCode"),
                    "company": it.get("companyShortName"),
                    "question": it.get("mainContent"),
                    "answer": it.get("attachedContent"),
                    "answerer": it.get("attachedAuthor"),
                    "ask_time": (
                        datetime.fromtimestamp(pd / 1000).strftime("%Y-%m-%d %H:%M") if pd else ""
                    ),
                }
            )
        return out
    except Exception as _e:
        _debug_log(f"datasource cninfo_irm ({code}): {_e}")
        return []


def get_irm_qa(code: str, page_size: int = 30) -> List[Dict[str, Any]]:
    """互动易问答统一入口（按市场路由, #441）。

    沪市(60/68/900 开头)互动问答只在上证e互动(sse_e_interaction)有数据,
    巨潮互动易(cninfo_irm)对沪市实测返回 0 条(见 _sse_e_interaction.py 头部说明);
    深市/北交所走 cninfo_irm。返回归一化结构 {ask_time, question, answer},
    与报告渲染层约定一致, 调用方无需关心底层双平台差异。
    """
    _digits = str(code)
    if _digits.startswith(("60", "68", "900")):
        try:
            from stock_common.sc_datasource import sse_e_interaction

            _rows = sse_e_interaction(code, kind="answered", page=1, page_size=page_size) or []
            return [
                {
                    "ask_time": r.get("question_time") or "",
                    "question": r.get("question") or "",
                    "answer": r.get("answer"),
                }
                for r in _rows
            ]
        except Exception as _e:
            _debug_log(f"datasource get_irm_qa sse({code}): {_e}")
            return []
    # 深市/北交所: 巨潮互动易
    return cninfo_irm(code, page_size=page_size)


__all__ = [
    'TTL',
    'UA',
    '_CNINFO_ORGID_CACHE',
    '_HOLDER_CACHE_REFRESH',
    '_HOLDER_CACHE_TTL',
    '_async_quick_request',
    '_cninfo_get_orgid',
    '_compute_holder_changes',
    '_debug_log',
    '_gen_wait_process_interval',
    '_holder_fetch_em',
    '_holder_fetch_f10',
    '_holder_fetch_from_sqlite',
    '_holder_fetch_tdx',
    '_holder_fetch_tdx_optimized',
    '_holder_structure_cache',
    '_holder_update_sqlite',
    '_load_settings',
    '_quick_request',
    '_safe_float',
    'asyncio',
    'cached',
    'cninfo_irm',
    'get_irm_qa',
    'code',
    'datetime',
    'em_exchange_prefix',
    'get_cache',
    'get_holder_structure',
    'get_holder_structure_async',
    'get_strategic_announcements',
    'get_strategic_announcements_async',
    'holder_change',
    'holder_change_async',
    'make_valid_if',
    're',
    'set_cache',
    'time',
    'timedelta',
]
