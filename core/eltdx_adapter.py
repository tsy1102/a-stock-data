#!/usr/bin/env python3
"""eltdx 适配器 — 把 eltdx (Rust 内核 7709/7615 通达信客户端) 包装成 mootdx 兼容接口。

V17.2.15: 取代 easy_tdx 成为 TDX TCP 主源（core/tdx_client.py 调用）。

设计要点:
  - eltdx Rust 握手已含 2026-09 新式单条随机 msg_id → tdx_client 不再需要 _tdx_handshake_patch。
  - 返回结构与 _EasyTdxAdapter 对齐（DataFrame 列名/单位 mootdx 兼容），下游零改动。
  - FinanceRecord *_raw_float 聚合字段为**千元**口径，映射兼容字段的角口径需 ×10000
    （data_provider 对 zongzichan/jingzichan/jinglirun 按角处理 /10 得元，已用平安银行反推验证）。
  - 北交所代码统一使用 bj 前缀(尤其 92xxxx)；快照与短线指标按代码池请求，避免错误市场码。
  - 主站固定: pin 白名单 FULL 主机 + probe_hosts=False，避免冷连接全量探测（~6min）。
  - F10 二进制分类(0x02CF/0x02D0) eltdx 无等价实现 → F10C/F10 返回空，F10 函数走东财 fallback。
  - xdxr category=1 的分红、送转、配股协议值按每10股计；适配器归一化为每股，兼容 easy_tdx 和报告层。
"""

from __future__ import annotations

from dataclasses import asdict, is_dataclass
import math
from typing import Any, Dict, List, Optional, Tuple, cast

from stock_common import _debug_log

import time

import pandas as _pd

# get_eltdx_shortline_bundle 模块级缓存: 同进程同 codes 集合共享 bundle, 避免 val 多策略重复连接 eltdx。
_SHORTLINE_BUNDLE_CACHE: dict = {"key": None, "ts": 0.0, "val": None}
_SHORTLINE_TTL: float = 300.0

# 已知全量 FULL 主机（V16.2.11/16.3.9 复测 6 台），pin 避免 eltdx 冷探测。
# 注意 eltdx 主机格式须为 "ip:7709"（裸 IP 会被 rank_hosts_from_cache 过滤）。
_ELTDX_HOSTS = [
    "180.153.18.170:7709",
    "115.238.56.198:7709",
    "115.238.90.165:7709",
    "218.75.126.9:7709",
    "159.75.55.232:7709",
    "120.76.152.87:7709",
]


def _json_friendly(value: Any) -> Any:
    if isinstance(value, bytes):
        return value.hex()
    if isinstance(value, (list, tuple)):
        return [_json_friendly(item) for item in value]
    if isinstance(value, dict):
        return {str(key): _json_friendly(item) for key, item in value.items()}
    if is_dataclass(value) and not isinstance(value, type):
        return _json_friendly(asdict(value))
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return str(value)


def _per_ten_to_per_share(value: Any) -> float:
    """Convert a TDX category-1 per-10-share value to a finite per-share value."""
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return 0.0
    return number / 10.0 if math.isfinite(number) else 0.0


def _normalize_eltdx_code(code: str) -> str:
    """Normalize a plain stock code to the exchange prefix expected by eltdx."""
    normalized = str(code).strip().lower()
    if normalized.startswith("sh92"):
        return "bj" + normalized[2:]
    if normalized.startswith(("sh", "sz", "bj")):
        return normalized
    if normalized.startswith(("92", "8", "4")):
        return "bj" + normalized
    if normalized.startswith(("6", "5", "9", "11", "13")):
        return "sh" + normalized
    return "sz" + normalized


# mootdx frequency(int) → eltdx period(str)
_FREQ_TO_ELTDX = {
    0: "5min",
    1: "15min",
    2: "30min",
    3: "60min",
    4: "day",
    5: "week",
    6: "month",
    7: "1min",
    8: "1min",
    9: "day",
    10: "quarter",
    11: "year",
}

# eltdx FinanceRecord 字段 → (mootdx 列名, 单位换算)
#   scale: 'qy2jiao' = 千元→角 ×10000; 'shares' = 万股→股 ×10000;
#          'yuan' = 元 ×1; 'raw' = 原样(户/字符串/日期)
#   实测反推(eltdx zong_zi_chan_raw_float=6.029e9 → 平安银行总资产~6万亿 元):
#   eltdx 聚合字段为**千元**口径(非万元)，千元→角=×10000；data_provider 对 zongzichan/
#   jingzichan/jinglirun 按角处理 /10 得元，故 ×10000 后链路口径闭合。
#   股本类 eltdx 槽位为万股；TDX 兼容接口及消费者约定使用股，故转换 ×10000。
#   两个历史命名为“法人股”的槽位已由保留样本和发行人财报确认实际为上年同期净利润、收入，
#   原始值为千元，须按金额转换为角；不能按名称当作股数透传。
_FIN_MAP = [
    ("liu_tong_gu_ben_raw_float", "liutongguben", "shares"),
    ("zong_gu_ben_raw_float", "zongguben", "shares"),
    ("guo_jia_gu_raw_float", "guojiagu", "shares"),
    ("fa_qi_ren_fa_ren_gu_raw_float", "fajirenfarengu", "qy2jiao"),
    ("fa_ren_gu_raw_float", "farengu", "qy2jiao"),
    ("b_gu_raw_float", "bgu", "shares"),
    ("h_gu_raw_float", "hgu", "shares"),
    ("zong_zi_chan_raw_float", "zongzichan", "qy2jiao"),
    ("liu_dong_zi_chan_raw_float", "liudongzichan", "qy2jiao"),
    ("gu_ding_zi_chan_raw_float", "gudingzichan", "qy2jiao"),
    ("wu_xing_zi_chan_raw_float", "wuxingzichan", "qy2jiao"),
    ("gu_dong_ren_shu_raw_float", "gudongrenshu", "raw"),
    ("liu_dong_fu_zhai_raw_float", "liudongfuzhai", "qy2jiao"),
    # 该 ELTDX 输入是少数股东权益（千元）。输出沿用旧拼写并转成角，
    # 不能据此认作长期负债；不要外推到其他 TDX 后端。
    ("chang_qi_fu_zhai_raw_float", "changqifuzhai", "qy2jiao"),
    ("zi_ben_gong_ji_jin_raw_float", "zibengongjijin", "qy2jiao"),
    ("jing_zi_chan_raw_float", "jingzichan", "qy2jiao"),
    ("zhu_ying_shou_ru_raw_float", "zhuyingshouru", "qy2jiao"),
    ("zhu_ying_li_run_raw_float", "zhuyinglyrun", "qy2jiao"),
    ("ying_shou_zhang_kuan_raw_float", "yingshouzhangkuan", "qy2jiao"),
    ("ying_ye_li_run_raw_float", "yingyelirun", "qy2jiao"),
    ("tou_zi_shou_yu_raw_float", "touzishouyu", "qy2jiao"),
    ("jing_ying_xian_jin_liu_raw_float", "jingyingxianjinliu", "qy2jiao"),
    ("zong_xian_jin_liu_raw_float", "zongxianjinliu", "qy2jiao"),
    ("cun_huo_raw_float", "cunhuo", "qy2jiao"),
    ("li_run_zong_he_raw_float", "lirunzonghe", "qy2jiao"),
    ("shui_hou_li_run_raw_float", "shuihoulirun", "qy2jiao"),
    ("jing_li_run_raw_float", "jinglirun", "qy2jiao"),
    ("wei_fen_li_run_raw_float", "weifenlirun", "qy2jiao"),
    ("mei_gu_jing_zi_chan_raw_float", "meigujingzichan", "yuan"),
    ("bao_liu_2_raw_float", "baoliu2", "raw"),
    ("eps_raw", "eps", "yuan"),
]


class _EltdxAdapter:
    """mootdx 兼容接口封装（V17.2.15, eltdx 内核）。"""

    def __init__(self, client: Any) -> None:
        self._client = client
        self.closed = False

    @staticmethod
    def _empty() -> Any:
        return _pd.DataFrame()

    # ── 实时行情快照 ───────────────────────────────────────────────
    def quotes(self, symbol: str) -> Any:
        try:
            snaps = self._client.quotes.get_snapshots([symbol])
        except Exception as _e:  # 北交所等偶发解析失败 → 交上层 fallback
            _debug_log(f"eltdx quotes error ({symbol}): {_e}")
            return self._empty()
        if not snaps:
            return self._empty()
        s = snaps[0]
        row = {
            "code": getattr(s, "code", symbol),
            "price": s.last_price,
            "last_close": s.pre_close_price,
            "open": s.open_price,
            "high": s.high_price,
            "low": s.low_price,
            "amount": s.amount,
            "s_vol": s.inside_dish,
            "b_vol": s.outer_disc,
        }
        for i, lv in enumerate(s.buy_levels[:5], 1):
            row[f"bid{i}"] = lv.price
            row[f"bid{i}_vol"] = lv.volume
        for i, lv in enumerate(s.sell_levels[:5], 1):
            row[f"ask{i}"] = lv.price
            row[f"ask{i}_vol"] = lv.volume
        return _pd.DataFrame([row])

    # ── K 线 ───────────────────────────────────────────────────────
    def bars(self, symbol, frequency=9, start=0, offset=800) -> Any:
        # 北交所老段（8/4 开头非 92）已知无 K 线 → 直接返回空（同 easy_tdx 处理）
        if symbol.startswith(("8", "4")) and not symbol.startswith("92"):
            return self._empty()
        period = _FREQ_TO_ELTDX.get(frequency, "day")
        try:
            series = self._client.bars.get(
                symbol, period=period, start=start, count=offset, include_raw=False
            )
        except Exception as _e:
            _debug_log(f"eltdx bars error ({symbol}): {_e}")
            return self._empty()
        bars = getattr(series, "bars", None) or []
        rows = []
        for b in bars:
            d = str(b.time)[:10]
            rows.append(
                {
                    "date": d,
                    "datetime": f"{d} 00:00",
                    "open": b.open,
                    "close": b.close,
                    "high": b.high,
                    "low": b.low,
                    "vol": b.volume_lots,
                    "amount": b.amount,
                }
            )
        return _pd.DataFrame(rows)

    def index_bars(self, symbol, frequency=9, start=0, offset=800, market=None) -> Any:
        return self.bars(symbol, frequency, start, offset)

    # ── 分红除权（7709 0x000f，映射到 mootdx xdxr）────────────────
    def xdxr(self, symbol: str) -> Any:
        code = _normalize_eltdx_code(symbol)
        block = self._client.corporate.capital_changes(code, include_raw=False)
        records = getattr(block, "records", None) or []
        rows = []
        for record in records:
            category = getattr(record, "category", None)
            if category is None:
                category = getattr(record, "category_raw", 0)
            try:
                category = int(category or 0)
            except (TypeError, ValueError):
                continue

            event_date = getattr(record, "date", None) or getattr(record, "date_raw", "")
            event_date = str(event_date or "").strip()[:10]
            if len(event_date) == 8 and event_date.isdigit():
                event_date = f"{event_date[:4]}-{event_date[4:6]}-{event_date[6:8]}"
            row = {"category": category, "date": event_date}
            if category == 1:
                row.update(
                    {
                        "fenhong": _per_ten_to_per_share(
                            getattr(record, "c1_value", getattr(record, "c1", 0))
                        ),
                        "peigu_price": getattr(record, "c2_value", getattr(record, "c2", 0)),
                        "songzhuangu": _per_ten_to_per_share(
                            getattr(record, "c3_value", getattr(record, "c3", 0))
                        ),
                        "peigu": _per_ten_to_per_share(
                            getattr(record, "c4_value", getattr(record, "c4", 0))
                        ),
                    }
                )
            rows.append(row)
        return _pd.DataFrame(rows)

    # ── 财务 0x0010 ───────────────────────────────────────────────
    def finance(self, symbol: str) -> Any:
        try:
            batch = self._client.corporate.finance_batch(symbol, include_raw=False)
        except Exception as _e:
            _debug_log(f"eltdx finance error ({symbol}): {_e}")
            return self._empty()
        recs = getattr(batch, "records", None) or []
        if not recs:
            return self._empty()
        r = recs[0]
        out: dict[str, Any] = {}
        for attr, col, scale in _FIN_MAP:
            v = getattr(r, attr, None)
            if v is None:
                continue
            if scale == "qy2jiao":
                v = v * 10000.0  # 千元 → 角（对齐 mootdx 角口径）
            elif scale == "shares":
                v = v * 10000.0  # 万股 → 股（对齐 easy_tdx 与下游股本契约）
            out[col] = v
        out["updated_date"] = str(getattr(r, "updated_date", ""))
        out["ipo_date"] = str(getattr(r, "ipo_date", ""))
        # 带下划线别名兼容下游双格式读取
        for k in list(out.keys()):
            no_us = str(k).replace(" ", "").replace("_", "")
            if no_us != k and no_us not in out:
                out[no_us] = out[k]
        return _pd.DataFrame([out])

    def get_finance_info(self, market=None, symbol="") -> Any:
        if not symbol and market is not None and isinstance(market, str):
            symbol = market
        if not symbol:
            return self._empty()
        return self.finance(symbol)

    # ── 涨跌停价（eltdx 无直接接口，交上层 ±10% 计算或跳过）──────
    def price_limits(self, symbol, pre_close):
        return (None, None)

    # ── 市场统计（eltdx limits 尽力而为）──────────────────────────
    def market_stat(self):
        try:
            lim = getattr(self._client, "limits", None)
            if lim is not None and hasattr(lim, "market_stat"):
                return lim.market_stat()
        except Exception as _e:
            _debug_log(f"eltdx market_stat error: {_e}")
        return None

    # ── F10 二进制分类（eltdx 无等价，返回空 → F10 函数走东财）────
    def F10C(self, symbol: str) -> list:
        return []

    def F10(self, symbol: str, name: str) -> str:
        return ""

    def close(self) -> None:
        self.closed = True
        try:
            self._client.close()
        except Exception:
            pass


def _eltdx_fetch_probe(client: Any) -> bool:
    """V17.4: #52 思路移植——取数级验活。

    上游 mootdx #52 根因: TCP 握手通过 ≠ 能取数(行情命令失效返回 0 行空 body)。
    仅做握手/快照验证会静默拿到空表。故此处必须**真实拉一根日 K 线非空**才算验活通过;
    否则视为"连通但取数损坏", 明确返回 False 交上层 fallback(tencent/zhb/easy_tdx),
    不把空表当正常数据。
    """
    try:
        _snaps = client.quotes.get_snapshots(["sh600519"])
        if not _snaps:
            return False
        _series = client.bars.get("sh600519", period="day", count=5, include_raw=False)
        _bars = getattr(_series, "bars", None) or []
        return len(_bars) > 0
    except Exception as _e:
        _debug_log(f"eltdx fetch probe error: {_e}")
        return False


# 取数级验活结果缓存(进程内 300s TTL), 避免重复拉 K 线
_ELTDX_PROBE_CACHE: Dict[str, Any] = {"ok": None, "ts": 0.0}
_ELTDX_PROBE_TTL = 300.0


def create_eltdx_adapter() -> Optional[Any]:
    """创建 eltdx 适配器（pin 白名单主机，避免冷探测）。失败返回 None。

    V17.4: #52 思路移植——取数级验活: 连通但取数损坏(日K返回空/异常)时明确返回
    None 交上层 fallback, 不再静默空表。验活结果缓存 300s。
    """
    try:
        from eltdx import TdxClient

        c = TdxClient(hosts=_ELTDX_HOSTS, probe_hosts=False, timeout=8.0)
        _now = time.time()
        if (
            _ELTDX_PROBE_CACHE["ok"] is None
            or (_now - _ELTDX_PROBE_CACHE["ts"]) >= _ELTDX_PROBE_TTL
        ):
            _ok = _eltdx_fetch_probe(c)
            _ELTDX_PROBE_CACHE["ok"] = _ok
            _ELTDX_PROBE_CACHE["ts"] = _now
        else:
            _ok = _ELTDX_PROBE_CACHE["ok"]
        if not _ok:
            _debug_log(
                "eltdx adapter create: 取数级验活失败(连通但 K 线为空/异常) → 不可用, "
                "交上层 tencent/zhb/easy_tdx fallback"
            )
            try:
                c.close()
            except Exception:
                pass
            return None
        return _EltdxAdapter(c)
    except Exception as _e:
        _debug_log(f"eltdx adapter create error: {_e}")
        return None


def is_eltdx_available() -> bool:
    """V17.3: 轻量探测 eltdx(TDX 公网主站适配层)是否已安装。

    供 val 报告在 eltdx 依赖策略(26 连板梯队 / 27 短线资金强度)空产出时,
    区分'数据源缺失(eltdx 包未装 / 公网主站不可达)'与'真实无符合标的',
    避免误导用户以为当日无连板/抢筹标的。
    """
    try:
        import eltdx  # noqa: F401

        return True
    except Exception:
        return False


def download_eltdx_report_file(filename: str, timeout: float = 8.0) -> Optional[bytes]:
    """V17.3.1 P0: 经 eltdx 底层 ResourceApi.download_file (0x06B9 协议) 下载 ZHB 等报告包。

    ZHB 下载从 easy_tdx 迁移至 eltdx 主源 (zhb_client._download_zhb_zip 调用)。
    - pin _ELTDX_HOSTS 避免冷连接全量探测 (~6min, 同 create_eltdx_adapter 策略)。
    - download_file(path, *, chunk_size=30000, max_bytes=None) -> bytes, 失败时抛异常。
    成功返回 zip 原始 bytes, 失败/不可用/返回空返回 None (交由上层 easy_tdx 兜底)。
    """
    try:
        from eltdx import TdxClient

        c = TdxClient(hosts=_ELTDX_HOSTS, probe_hosts=False, timeout=timeout)
        try:
            data = c.resources.download_file(filename)
        finally:
            try:
                c.close()
            except Exception:
                pass
        if isinstance(data, (bytes, bytearray, memoryview)):
            return bytes(data) or None
        if data is not None:
            _debug_log(
                f"eltdx report_file returned unexpected payload type ({type(data).__name__})"
            )
        return None
    except Exception as _e:
        _debug_log(f"eltdx report_file download error ({filename}): {_e}")
        return None


def get_eltdx_shortline_bundle(all_codes: List[str], timeout: float = 20.0) -> Tuple[list, dict]:
    """eltdx 连板天梯(limit_ladder) + 批量短线指标(shortline_indicators) 一体化采集。

    V17.2.16: 供 val 策略层(策略26 连板梯队·短线封单强度)使用。
    数据: TDX 公网主站 7709/7615 实时(TCP)(包内 tdx_server.json 的 45 台公网主站, 与 mootdx 同源);
          不依赖本地通达信安装; eltdx 包缺失 / 公网主站不可达 / 上游异常 / 卡死(墙钟超时)
          → 返回 ([], {}) 降级为空选, 不阻断其余策略。
    返回: (ladder_list, shortline_map)
      ladder_list:  list[dict]  —— limit_ladder(ecodes) 代码池内连板天梯(rows)
      shortline_map: {ecode: dict} —— shortline_indicators(ecodes) 批量命中(ShortlineIndicator 41 字段)
    """
    # 模块级缓存: 同进程同 codes 集合 300s 内复用 bundle, 避免 val 多策略/统一层重复连接 eltdx
    _ecodes = [_normalize_eltdx_code(c) for c in all_codes]
    _ckey = frozenset(_ecodes)
    _cache = _SHORTLINE_BUNDLE_CACHE
    if _cache.get("key") == _ckey and (time.time() - _cache.get("ts", 0.0)) < _SHORTLINE_TTL:
        _cached = _cache.get("val")
        if _cached:
            return cast(Tuple[list, dict], _cached)

    def _work():
        try:
            from eltdx import TdxClient
        except Exception as _e:  # eltdx 未安装 → 下游策略降级为空选
            _debug_log(f"eltdx shortline bundle: import failed {_e}")
            return ([], {})
        client = None
        try:
            client = TdxClient(hosts=_ELTDX_HOSTS, probe_hosts=False, timeout=8.0)
            # ── 连板天梯(限定传入代码, 一次调用) ──
            ladder: list = []
            try:
                _ll = client.helpers.limit_ladder(codes=_ecodes)
                _rows = getattr(_ll, "rows", None) or []
                ladder = [_json_friendly(row) for row in _rows]
            except Exception as _e:
                _debug_log(f"eltdx limit_ladder: {_e}")
            # ── 批量短线指标(按代码, 一次批量) ──
            ecodes = _ecodes
            sl_map: dict = {}
            try:
                _sl = client.helpers.shortline_indicators(ecodes)
                _sl_rows = getattr(_sl, "rows", None)
                _sl_iter = _sl_rows if _sl_rows is not None else _sl
                for _rec in _sl_iter or []:
                    _d = _json_friendly(_rec)
                    _cc = _d.get("code") or _d.get("full_code")
                    if _cc:
                        sl_map[_cc] = _d
            except Exception as _e:
                _debug_log(f"eltdx shortline_indicators: {_e}")
            return (ladder, sl_map)
        except Exception as _e:  # 连接/握手失败(公网主站不可达 / eltdx 引擎异常) → 降级
            _debug_log(f"eltdx shortline bundle: {_e}")
            return ([], {})
        finally:
            try:
                if client is not None:
                    client.close()
            except Exception:
                pass

    # 硬墙钟封顶: eltdx 在公网主站不可达(网络阻断/全主站 down)时连接阶段可能超出 timeout=8 长效挂起。
    # 用 daemon 线程 + join(timeout) 兜底(非 ThreadPoolExecutor: 其 __exit__ 的
    # shutdown(wait=True) 会阻塞等待挂起线程, 使超时失效)。daemon=True 保证进程退出不被拖住。
    import threading

    _result: dict = {"val": ([], {})}

    def _target():
        try:
            _result["val"] = _work()
        except Exception as _e:
            _debug_log(f"eltdx shortline bundle: {_e}")
            _result["val"] = ([], {})

    _t = threading.Thread(target=_target, daemon=True)
    _t.start()
    _t.join(timeout=timeout)
    if _t.is_alive():
        _debug_log(f"eltdx shortline bundle: 墙钟超时({timeout}s)降级为空选(无本地TDX/主站不可达)")
        return ([], {})
    _val = cast(Tuple[list, dict], _result["val"])
    _ladder, _sl = _val
    # 仅缓存有效数据(非降级空选), 避免空选污染缓存导致 300s 内无法重试
    if _ladder or _sl:
        _SHORTLINE_BUNDLE_CACHE["key"] = _ckey
        _SHORTLINE_BUNDLE_CACHE["ts"] = time.time()
        _SHORTLINE_BUNDLE_CACHE["val"] = _val
    return _val


def get_eltdx_limit_ladder(timeout: float = 20.0, *, codes: Optional[List[str]] = None) -> list:
    """eltdx 全局连板天梯(limit_ladder) —— 独立轻量接口，供市场级扫描(mak)使用。

    仅请求 limit_ladder；上游会用 shortline_indicators 生成结果，因此生产调用应显式传入代码范围。
    给出 codes 时只扫描指定代码；省略 codes 时保留上游全市场默认行为(可能耗时较长)。
    数据: TDX 公网主站 7709/7615 实时(TCP)(包内 tdx_server.json 的 45 台公网主站, 与 mootdx 同源);
          不依赖本地通达信安装; eltdx 包缺失 / 公网主站不可达 / 上游异常 / 卡死(墙钟超时)
          → 返回 [] 降级, 不阻断报告。
    返回: list[dict] —— 每行含 code/full_code/ladder_level/limit_up_streak_days/
          limit_board_text/seal_to_float_ratio/open_volume_ratio 等(ShortlineIndicator schema)。
    """

    def _work():
        try:
            from eltdx import TdxClient
        except Exception as _e:
            _debug_log(f"eltdx limit_ladder: import failed {_e}")
            return []
        client = None
        try:
            client = TdxClient(hosts=_ELTDX_HOSTS, probe_hosts=False, timeout=8.0)
            _ecodes = None if codes is None else [_normalize_eltdx_code(c) for c in codes]
            if _ecodes == []:
                return []
            _ll = client.helpers.limit_ladder(codes=_ecodes)
            _rows = getattr(_ll, "rows", None) or []
            return [_json_friendly(row) for row in _rows]
        except Exception as _e:
            _debug_log(f"eltdx limit_ladder: {_e}")
            return []
        finally:
            try:
                if client is not None:
                    client.close()
            except Exception:
                pass

    import threading

    _result: dict = {"val": []}

    def _target():
        try:
            _result["val"] = _work()
        except Exception as _e:
            _debug_log(f"eltdx limit_ladder: {_e}")
            _result["val"] = []

    _t = threading.Thread(target=_target, daemon=True)
    _t.start()
    _t.join(timeout=timeout)
    if _t.is_alive():
        _debug_log(f"eltdx limit_ladder: 墙钟超时({timeout}s)降级为空(无本地TDX/主站不可达)")
        return []
    return cast(list, _result["val"])


def get_eltdx_shortline_for_code(code: str, timeout: float = 20.0) -> Optional[Dict[str, Any]]:
    """从模块级 bundle 缓存读取单只股票的 eltdx 短线/连板指标(不触发取数)。

    V17.2.22: 供统一层 get_canonical_stock_data 暴露 eltdx 数据。
    仅当此前某处调用过 get_eltdx_shortline_bundle(all_codes) 预热缓存(批量, 300s TTL)时有效;
    否则返回 None —— 调用方应自行批量预热, 禁止 per-stock 触发取数(N+1 打爆 TDX TCP)。
    返回 dict 含: ladder_level / limit_up_streak_days / limit_board_text / seal_to_float_ratio /
    open_volume_ratio / seal_amount / opening_rush / auction_prev_volume_ratio /
    open_prev_amount_ratio / open_change_pct / open_turnover_z (ShortlineIndicator schema)。
    """
    c = str(code)
    ek = _normalize_eltdx_code(c)
    _cache = _SHORTLINE_BUNDLE_CACHE
    if _cache.get("key") is None or (time.time() - _cache.get("ts", 0.0)) >= _SHORTLINE_TTL:
        return None
    _val = _cache.get("val")
    if not _val:
        return None
    _ladder, _sl_map = _val
    rec: Dict[str, Any] = {}
    # 优先 sl_map(ShortlineIndicator 41 字段全量)
    _sl = _sl_map.get(ek) or _sl_map.get(code)
    if _sl:
        rec.update(_sl)
    # 连板天梯行按 code 匹配(兜底, 部分标的 sl_map 可能缺)
    if _ladder:
        for _r in _ladder:
            _rc = _r.get("code") or _r.get("full_code") or ""
            if _rc in (ek, code):
                rec.update(_r)
                break
    return rec if rec else None
