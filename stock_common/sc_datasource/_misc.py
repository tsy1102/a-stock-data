"""_misc.py — V17.2 拆包子模块（共享命名空间片段，由 __init__ 载入）

本文件现为独立可导入子模块（不再经 exec 注入）。
由 stock_common/sc_datasource/__init__.py 通过  显式 re-export 到包命名空间；
跨片段符号由各子模块函数体内的局部懒导入（from ._DEFINER import NAME）提供，
共享可变状态集中于 _shared.py（单实例）。
"""

from __future__ import annotations
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta
import code
import os
from stock_common.sc_network import UA, _debug_log, _em_wait_process_interval, _quick_request
from core.stock_cache import TTL, cached
from stock_common.sc_kpl import _f


def _tdx_root() -> str:
    """TDX 安装根目录（M12 修复：原代码硬编码 C:\\new_tdx64，非该安装路径的机器直接 FileNotFoundError）。

    优先读取环境变量 TDX_HOME / TDX_ROOT，缺省回退 C:\\new_tdx64 以保持兼容。
    """
    return os.environ.get("TDX_HOME") or os.environ.get("TDX_ROOT") or r"C:\new_tdx64"


def get_historical_high_qfq(code: str, count: int = 640) -> Optional[float]:
    """V17.0.5 P2: 历史最高价（腾讯前复权日线, ~640 根≈2.6 年窗口）。

    参考仓库 v3.7.0/3.2.5#28 同源问题修复: TDX bars 为不复权原始价,
    长期分红股跨除权比较会低估真实回撤。qfq 口径与现价同基准可直接比。
    接口: web.ifzq.gtimg.cn fqkline(字典 §12.1 备胎——免费无鉴权, 与 TDX 实测一致)。
    """
    from stock_common.sc_network import _quick_request

    mkt = (
        "bj"
        if code.startswith(("92", "8", "4", "43", "83", "87"))
        else ("sh" if code.startswith(("6", "9", "5")) else "sz")
    )
    url = "https://web.ifzq.gtimg.cn/appstock/app/fqkline/get"
    try:
        r = _quick_request(
            url,
            params={"param": f"{mkt}{code},day,,,{count},qfq"},
            headers={"Referer": "https://gu.qq.com/"},
            timeout=10,
        )
        if r is None:
            return None
        d = (r.json() or {}).get("data") or {}
        node = d.get(f"{mkt}{code}") or {}
        days = node.get("qfqday") or node.get("day") or []
        highs = [float(row[3]) for row in days if len(row) > 3 and float(row[3]) > 0]
        return max(highs) if highs else None
    except Exception as _e:
        _debug_log(f"datasource historical_high_qfq ({code}): {_e}")
        return None


def _today_str() -> str:
    """当日 YYYYMMDD(缓存日期口径用)."""
    import datetime as _dt

    return _dt.date.today().strftime("%Y%m%d")


def _query_dt_pool_tc(date_str: str = "") -> Optional[int]:
    """V17.0.8: 东财 getTopicDTPool 的 tc 权威总数——pool 明细可能为空但 tc>0。
    用于 get_limit_pool_summary 跌停兜底（替代会读到 T-1 的 ZHB 快照）。"""
    if not date_str:
        from datetime import datetime

        date_str = datetime.now().strftime("%Y%m%d")
    url = "https://push2ex.eastmoney.com/getTopicDTPool"
    params = {
        "ut": "7eea3edcaed734bea9cbfc24409ed989",
        "dpt": "wz.ztzt",
        "Pageindex": 0,
        "pagesize": 100,
        "sort": "fbt:asc",
        "date": date_str,
    }
    try:
        r = _quick_request(url, params=params, headers={"User-Agent": UA}, timeout=10)
        if r is None:
            return None
        d = r.json()
        tc = (d.get("data") or {}).get("tc")
        return int(tc) if tc is not None else None
    except Exception as _e:
        _debug_log(f"datasource dt pool tc: {_e}")
        return None


def get_tdx_day_tail(code: str) -> Dict[str, Any]:
    """V17.0.1d(2026-08-16): TDX 本机 .day 尾部快速读(零网络毫秒级).

    新版 .day 32B 记录: date<uint32> + open/high/low/close<int32×0.01元(分)> +
    amount<float32 元> + volume<int32 股> + reserved。
    返回 {price, open, high, low, amount_wan, date}。
    ⚠️ C1 终审修复(2026-08-15): 价格刻度 ÷1000→÷100(实测 600519 close=134199→1341.99)。
    用途: 休市/盘前 canonical OHLC/成交额缺口兜底(与 TDX 快照同源, 零网络)。
    """
    try:
        import os as _os
        import struct as _st

        _mkt = (
            "bj"
            if code.startswith(("92", "8", "4", "43", "83", "87"))
            else ("sh" if code.startswith(("6", "9")) else "sz")
        )
        _path = _os.path.join(_tdx_root(), "vipdoc", _mkt, "lday", f"{_mkt}{code}.day")
        with open(_path, "rb") as _f:
            _f.seek(-32, 2)
            _rec = _f.read(32)
        if len(_rec) < 32:
            return {}
        _date = _st.unpack_from("<I", _rec, 0)[0]
        _open = _st.unpack_from("<I", _rec, 4)[0] / 100.0
        _high = _st.unpack_from("<I", _rec, 8)[0] / 100.0
        _low = _st.unpack_from("<I", _rec, 12)[0] / 100.0
        _close = _st.unpack_from("<I", _rec, 16)[0] / 100.0
        if _close <= 0:
            return {}
        _amount = _st.unpack_from("<f", _rec, 20)[0]  # 元
        _volume = _st.unpack_from("<I", _rec, 24)[0]  # 股
        return {
            "price": _close,
            "open": _open,
            "high": _high,
            "low": _low,
            "amount_wan": (_amount / 1e4) if _amount and _amount > 0 else 0.0,
            "volume_hand": (_volume / 100.0) if _volume and _volume > 0 else 0.0,
            "date": _date,
        }
    except Exception as _e:
        _debug_log(f"get_tdx_day_tail ({code}): {_e}")
        return {}


def get_share_capital(code: str) -> Dict[str, Any]:
    """V10.1: 获取单只股票的股本数据（总股本、流通股）。

    Returns:
        {"total_shares": float, "float_shares": float, "updated_at": str}
        单位：万股
    """
    try:
        from stock_common.sc_capital_cache import get_share_capital as _get_cap

        return _get_cap(code)
    except Exception as _e:
        _debug_log(f"datasource share_capital ({code}): {_e}")
        return {"total_shares": 0, "float_shares": 0, "updated_at": ""}


def calc_mcap_yi(code: str, price: float) -> float:
    """V10.1: 计算总市值（亿元）。

    Args:
        code: 股票代码
        price: 现价（元）

    Returns:
        总市值（亿元），失败返回0
    """
    try:
        from stock_common.sc_capital_cache import calc_mcap_yi as _calc

        return _calc(code, price)
    except Exception as _e:
        _debug_log(f"datasource calc_mcap_yi ({code}): {_e}")
        return 0.0


def calc_float_mcap_yi(code: str, price: float) -> float:
    """V10.1: 计算流通市值（亿元）。

    Args:
        code: 股票代码
        price: 现价（元）

    Returns:
        流通市值（亿元），失败返回0
    """
    try:
        from stock_common.sc_capital_cache import calc_float_mcap_yi as _calc

        return _calc(code, price)
    except Exception as _e:
        _debug_log(f"datasource calc_float_mcap_yi ({code}): {_e}")
        return 0.0


def print_batch_summary(results: List[Dict[str, Any]], total: int) -> None:
    """批量执行结果汇总打印。

    Args:
        results: 结果列表，每项应为 {"code": str, "status": str, "error": str}。
        total: 总股票数量。
    """
    ok = [r for r in results if r["status"] == "成功"]
    fd = [r for r in results if r["status"] == "数据失败"]
    fg = [
        r
        for r in results
        if r["status"] in ("GD上传失败", "GD上传异常", "GD文件夹失败", "GD未连接")
    ]
    print(f"\n{'=' * 60}")
    print(f"  批量执行完成 — 共处理 {total} 只股票")
    print(f"{'=' * 60}")
    print(f"  ✅ 全部成功: {len(ok)}  |  ❌ 数据失败: {len(fd)}  |  ⚠️ GD上传失败: {len(fg)}")


@cached(category="market_emotion", ttl_seconds=TTL["limit_pool"], trading_day=True)
def get_cls_market_emotion() -> Dict[str, Any]:
    """V16.1.7: 财联社市场情绪（字典 §12.10.2，实测可用）。

    返回: market_degree(热度0-100)/shsz_balance(两市成交额)/
          up_ratio_num(涨停股数)/up_ratio(封板率)/up_open_num(封板未遂数)/
          performance(昨涨停今表现)/up_open_ratio(高开率)/profit_ratio(获利率)/
          up_down_dis(涨跌分布)/limit_up_board(涨停梯队计数与晋级率)
    """
    try:
        import levistock as lk

        # Levistock 直连 CLS host，绕过 sc_network HTTP 客户端，使用 CLS 专属跨进程限流。
        from stock_common.sc_network import _cls_wait_process_interval

        _cls_wait_process_interval()
        d = lk.market_emotion_cls()
        if isinstance(d, dict) and d:
            return d
    except Exception as _e:
        try:
            from stock_common.sc_network import _mark_levistock_provider_block

            _mark_levistock_provider_block("cls", _e)
        except Exception as _block_error:
            _debug_log(f"datasource get_cls_market_emotion block-state error: {_block_error}")
        _debug_log(f"datasource get_cls_market_emotion: {_e}")
    return {}


class LevistockCandidateRequestError(RuntimeError):
    """Wrap an upstream failure after the candidate network call has started."""

    request_started = True

    def __init__(self, original_error: Exception) -> None:
        self.response = getattr(original_error, "response", None)
        self.status_code = getattr(original_error, "status_code", None)
        self.original_error = original_error
        super().__init__(str(original_error))


def get_levistock_candidate_sample(
    candidate_id: str,
    *,
    data_date: str,
    stock_code: Optional[str] = None,
    expected_family: Optional[str] = None,
) -> tuple[Any, Dict[str, Any], str]:
    """Return one uncached, rate-limited raw sample for the bounded Levistock audit.

    Candidate responses remain raw research evidence and are stored outside the
    production collision sources. The adapter owns the upstream route and the
    corresponding CLS/KPH process limiter.
    """
    from stock_common.levistock_contracts import QUARANTINED_CANDIDATES
    from importlib import import_module

    if candidate_id in QUARANTINED_CANDIDATES:
        raise ValueError(f"quarantined Levistock candidate: {candidate_id}")

    routes = {
        "cls_sector_industry": (
            "cls",
            "levistock.sector.sector_cls",
            "sector_industry_cls",
        ),
        "kph_market_emotion": (
            "kph",
            "levistock.market.market_emotion_kph",
            "market_emotion_kph",
        ),
        "cls_sector_heat": ("cls", "levistock.sector.sector_heat_cls", "get_sector_heat"),
        "kph_sector_ranking": (
            "kph",
            "levistock.sector.sector_ranking_kph",
            "sector_ranking_kph",
        ),
        "cls_sector_rotation": (
            "cls",
            "levistock.sector.sector_rotation_cls",
            "get_sector_rotation",
        ),
        "cls_stock_kline": (
            "cls",
            "levistock.stock.stock_kline_cls",
            "stock_kline_cls",
        ),
        "cls_stock_timeline": (
            "cls",
            "levistock.stock.stock_kline_cls",
            "stock_timeline_cls",
        ),
    }
    route = routes.get(candidate_id)
    if route is None:
        raise ValueError(f"unsupported Levistock candidate: {candidate_id}")
    family, module_name, method_name = route
    if expected_family is not None and expected_family != family:
        raise ValueError(f"Levistock candidate family mismatch: {candidate_id}")
    try:
        datetime.strptime(data_date, "%Y-%m-%d")
    except (TypeError, ValueError) as exc:
        raise ValueError("data_date must be YYYY-MM-DD") from exc
    if candidate_id in {"cls_stock_kline", "cls_stock_timeline"}:
        if not isinstance(stock_code, str) or len(stock_code) != 6 or not stock_code.isdigit():
            raise ValueError(f"{candidate_id} requires a six-digit stock_code")

    from stock_common import sc_network

    if sc_network._levistock_provider_is_blocked(family):
        raise RuntimeError(f"Levistock {family.upper()} provider family is blocked")
    limiter = (
        sc_network._cls_wait_process_interval
        if family == "cls"
        else sc_network._kph_wait_process_interval
    )
    limiter()

    params: Dict[str, Any] = {}
    if candidate_id == "kph_market_emotion":
        params = {"date": data_date}
    elif candidate_id == "kph_sector_ranking":
        params = {"date": data_date, "zs_type": "7", "fetch_all": False}
    elif candidate_id == "cls_sector_rotation":
        params = {"days": 4}
    elif candidate_id == "cls_stock_kline":
        params = {
            "stock_code": stock_code,
            "kline_type": "daily",
            "limit": 5,
            "offset": 0,
        }
    elif candidate_id == "cls_stock_timeline":
        params = {"stock_code": stock_code}

    module = import_module(module_name)
    method = getattr(module, method_name)
    try:
        payload = method(**params)
    except Exception as exc:
        raise LevistockCandidateRequestError(exc) from exc
    return payload, params, f"{module_name}.{method_name}"


__all__ = [
    'TTL',
    'UA',
    '_debug_log',
    '_em_wait_process_interval',
    '_f',
    '_query_dt_pool_tc',
    '_quick_request',
    '_tdx_root',
    '_today_str',
    'cached',
    'calc_float_mcap_yi',
    'calc_mcap_yi',
    'code',
    'datetime',
    'get_cls_market_emotion',
    'get_levistock_candidate_sample',
    'LevistockCandidateRequestError',
    'get_historical_high_qfq',
    'get_share_capital',
    'get_tdx_day_tail',
    'os',
    'print_batch_summary',
    'timedelta',
]
