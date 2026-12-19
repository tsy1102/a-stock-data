#!/usr/bin/env python3
"""zhb_client.py — 通达信 zhb.zip 全局配置总包下载与解析模块。

通过 0x06B9 协议从通达信服务器下载 zhb.zip，解压解析后提供：

**A级数据（结构性，季度/半年度更新）**：
    - spblock.dat: 大板块成分股（中证2000/沪深港通等，突破400只限制）
    - tdxzs3.cfg: 板块代码映射 + 申万行业分类（467个四级分类）
    - tdxzs.cfg / tdxbk.cfg: 板块简称↔全称映射
    - needini.dat: 节假日数据（1991-2030）
    - incon.dat: 证监会行业分类（3703个）
    - brkcomp.dat: 券商名称表（842家）

**B级数据（准时效，日线级别，可能有1-2天延迟）**：
    - tdxstat.cfg: 全市场个股统计快照（7938只，35字段：涨跌幅/PE/5-60日涨跌幅等）
    - tdxstat2.cfg: 全市场资金流向+板块归属（21字段：行业代码/52周高低价等）

**辅助数据（事件驱动/套利策略）**：
    - tipinfo.dat: 财报日历（5609只，EPS/财报披露日/除权除息日/分红日）
    - xgsg.cfg: 新股申购日历（近期新股）
    - tdxahrate.cfg: A+H股比价
    - tdxadr.cfg: 中概股ADR对应表（30只）
    - othersg.cfg: 可转债信息
    - pttab.dat: 股票代码对照表（含退市股）

缓存策略：
    - 原始 zip 保存到 cache/zhb/zhb_{YYYYMMDD}.zip
    - 内存缓存解析结果，同一进程内重复调用零成本
    - 自动清理 7 天前的旧文件

版本信息:
    V10.0  2026-07-14 - 全面升级：新增证监会行业/中概股ADR/可转债/退市股；进程安全文件锁；磁盘空间保护；节假日导出
    V9.6   2026-07-14 - 初始版本：基于 pytdx GetReportFile 下载 zhb.zip
    V16.1.1 2026-08-04 - 下载改用 easy_tdx 首选（get_report_file 实测可用），mootdx/pytdx 降为备胎
"""

from __future__ import annotations

# V17.3.x: eltdx 负责 ZHB 下载主路径 (0x06B9)；easy_tdx 仍作为兜底下载引擎，而其真实上游
# (github.com/yanwei99521/easy-tdx 1.20.8) 仍发布静态三握手，对 2026-09 主站数据请求返回空包，
# 故重新植入动态单握手补丁（须在 easy_tdx 任何 transport import 之前）。
import core._tdx_handshake_patch  # noqa: F401  植入 2026-09 新式动态单握手（修复空数据）

import os
import io
import zipfile
import zlib

# V16.4.0: 全市场解析结果持久化——键=zip 日期 + schema 版本
# marshal 比 pickle 快 5-10 倍（数据全为 dict/float/str/int 内置类型）
_ZHB_PARSE_SCHEMA = 5  # V17.2.7(2026-09-12): 补抽 tdxstat 8 个遗漏列(Col[2]/[11]/[16]/[22]/[23]/[25]/[26]/[34],含 Col[22]=shape_value 官方L1)——解析缓存失效重解析


def _zhb_parse_cache_path(name: str, date: str, content: bytes) -> str:
    """Bind parsed results to the actual source member, including same-day revisions."""
    import hashlib

    digest = hashlib.sha256(content).hexdigest()
    directory = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cache", "zhb_parsed"
    )
    os.makedirs(directory, exist_ok=True)
    return os.path.join(directory, f"{name}_{date}_v{_ZHB_PARSE_SCHEMA}_{digest}.bin")


def _zhb_parse_load(name: str, date: str, content: bytes):
    if not date or not content:
        return None
    try:
        import marshal

        fp = _zhb_parse_cache_path(name, date, content)
        with open(fp, "rb") as f:
            result = marshal.load(f)
        return result if isinstance(result, dict) else None
    except (OSError, EOFError, ValueError, TypeError):
        return None


def _zhb_parse_save(name: str, date: str, content: bytes, data) -> None:
    if not date or not content or data is None:
        return
    tmp = None
    try:
        import marshal
        import tempfile

        fp = _zhb_parse_cache_path(name, date, content)
        # Concurrent processes must not share a temporary output path.
        with tempfile.NamedTemporaryFile(dir=os.path.dirname(fp), delete=False) as f:
            tmp = f.name
            marshal.dump(data, f)
        os.replace(tmp, fp)
        tmp = None
    except (OSError, ValueError, TypeError) as exc:
        _debug_log(f"zhb: parsed cache save failed: {exc}")
    finally:
        if tmp is not None:
            try:
                os.remove(tmp)
            except OSError:
                pass


import time
import threading
import stat
from datetime import date, datetime
from functools import lru_cache
from typing import Any, Dict, List, Optional

from stock_common import _debug_log

# ═══════════════════════════════════════
# 配置常量
# ═══════════════════════════════════════

# V17.0 包化: 上提一级到仓库根（模块移入 core/ 后 __file__ 在 core/ 下）
_ZHB_CACHE_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cache", "zhb"
)
# V15.1: 自动清理已移除（M3: _cleanup_old_files 随 _KEEP_DAYS 删除）；
# cache/zhb 的日期化 ZHB 文件按项目保留起点 20261015 手动维护，旧包与对应解析缓存已清理。
_MIN_DISK_SPACE_MB = 100  # 最小保留磁盘空间（MB）
_LOCK_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cache", "zhb", ".zhb.lock"
)

# 通达信行情节点（优先招商/国信主站，数据更新快）
# V16.1.1: 前 3 个为 easy_tdx 实测可用主机（2026-08-04 实测 zhb.zip 下载成功）；
#          其余保留历史招商/国信节点（可能失效，作 fallback 尝试）
_ZHB_HOSTS = [
    ("180.153.18.170", 7709),  # easy_tdx 实测可用（V16.1.1 首选）
    ("150.158.160.2", 7709),  # easy_tdx 实测可用
    ("124.71.187.122", 7709),  # easy_tdx 实测可用
    ("119.147.212.81", 7709),  # 招商证券深圳主站
    ("121.14.110.194", 7709),  # 国信证券深圳主站
    ("112.74.214.43", 7709),  # 招商深圳
    ("101.227.73.20", 7709),  # 国信上海
    ("101.227.77.254", 7709),  # 国信上海
    ("14.17.75.71", 7709),  # 广东电信
    ("120.76.152.87", 7709),  # 备用节点
]

# ═══════════════════════════════════════
# 全局状态
# ═══════════════════════════════════════

_zhb_memory_cache: Optional["ZhbData"] = None
_zhb_cache_lock = threading.Lock()


# ═══════════════════════════════════════
# 进程安全文件锁
# ═══════════════════════════════════════


def _acquire_file_lock(timeout: float = 30.0) -> bool:
    """获取文件锁（进程安全）。

    Args:
        timeout: 超时时间（秒）

    Returns:
        True if lock acquired, False if timeout
    """
    _ensure_cache_dir()
    lock_path = _LOCK_FILE

    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            # 尝试创建锁文件
            fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            # 写入进程ID
            os.write(fd, f"{os.getpid()}\n".encode())
            os.close(fd)
            return True
        except FileExistsError:
            # 锁文件已存在，检查是否过期（超过60秒）
            try:
                mtime = os.path.getmtime(lock_path)
                if time.time() - mtime > 60:
                    # 锁已过期，删除后重试
                    os.remove(lock_path)
                    continue
            except OSError:
                pass
            time.sleep(0.5)
        except OSError:
            time.sleep(0.5)
    return False


def _release_file_lock() -> None:
    """释放文件锁。仅删除属于当前进程的锁文件，防止误删其他进程的锁。"""
    try:
        if os.path.exists(_LOCK_FILE):
            with open(_LOCK_FILE, "r", encoding="utf-8") as f:
                lock_pid = f.read().strip()
            if lock_pid == str(os.getpid()):
                os.remove(_LOCK_FILE)
    except OSError:
        pass


def _check_disk_space() -> bool:
    """检查磁盘空间；保留归档由项目维护流程管理。"""
    try:
        import shutil

        # 首次运行时缓存目录可能尚未创建，检查最近的已存在父目录。
        path = _ZHB_CACHE_DIR
        while not os.path.exists(path):
            parent = os.path.dirname(path)
            if parent == path:
                break
            path = parent
        free_mb = shutil.disk_usage(path).free / (1024 * 1024)
        if free_mb < _MIN_DISK_SPACE_MB:
            _debug_log(f"zhb: disk space low ({free_mb:.1f}MB < {_MIN_DISK_SPACE_MB}MB)")
            return False
        return True
    except OSError as exc:
        _debug_log(f"zhb: disk space check error: {exc}")
        return False


def _safe_cast(parts: list, idx: int, cast: type = float) -> Any:
    """安全取值并转换类型（H1: 原 4 个 parser 内重复的 _f 嵌套函数提取为模块级）。

    从分割后的行 parts 中取第 idx 列，空值返回 None，转换失败返回原始字符串。
    """
    if idx >= len(parts):
        return None
    v = parts[idx].strip()
    if not v:
        return None
    try:
        return cast(v)
    except (ValueError, TypeError):
        return v


# ═══════════════════════════════════════
# ZhbData 数据类
# ═══════════════════════════════════════


class ZhbData:
    """zhb.zip 解析后的数据容器。"""

    def __init__(self) -> None:
        self.date: str = ""
        self.raw_files: Dict[str, bytes] = {}
        self._sp_blocks: Optional[Dict[str, List[str]]] = None
        self._sw_industries: Optional[Dict[str, str]] = None
        self._industry_map: Optional[Dict[str, str]] = None
        self._holidays: Optional[List[str]] = None
        self._stock_stats: Optional[Dict[str, Dict[str, Any]]] = None
        self._stock_stats2: Optional[Dict[str, Dict[str, Any]]] = None
        self._tip_info: Optional[Dict[str, Dict[str, Any]]] = None
        self._ipo_list: Optional[List[Dict[str, Any]]] = None
        self._ah_stocks: Optional[List[Dict[str, str]]] = None
        self._brokers: Optional[Dict[str, str]] = None
        self._csrc_industries: Optional[Dict[str, str]] = None
        self._adr_stocks: Optional[List[Dict[str, str]]] = None
        self._convertible_bonds: Optional[List[Dict[str, Any]]] = None
        self._delisted_stocks: Optional[Dict[str, str]] = None
        # V14.2 新增
        self._stock_profile: Optional[Dict[str, str]] = None
        self._unified_name_map: Optional[Dict[str, str]] = None  # V15.1 合并多个 ZHB 字典
        self._concept_chain: Optional[Dict[str, List[str]]] = None
        self._neednote_holidays: Optional[List[str]] = None
        self._neednote_jyweek: Optional[List[str]] = None
        self._brk_seat: Optional[Dict[str, str]] = None
        self._special_tags: Optional[Dict[str, List[str]]] = None
        self._trading_rules: Optional[Dict[str, Any]] = None
        # V17.3.1 ZHB 深度重排查落实（2026-09-19）
        self._index_names: Optional[Dict[str, str]] = None  # ilong.dat 跨市场指数名
        self._block_short_names: Optional[Dict[str, str]] = None  # tdxbk.cfg 板块全称→简称
        self._bj_stock_metadata: Optional[Dict[str, Dict[str, Any]]] = None  # 北交所元数据(合并)
        self._concept_tree: Optional[Dict[str, Dict[str, Any]]] = None  # tend_std.cfg 题材概念树
        self._pinyin_codes: Optional[Dict[str, str]] = None  # hspy.dat 拼音助记码

    # ── V14.2 新增：profile.dat 全市场简称 ──

    @property
    def stock_profile(self) -> Dict[str, str]:
        """全市场 4888 只 A 股代码→标准中文简称（GBK 编码，V14.2 新增）。

        用途：替代 `get_stock_basic_info()` 中东财 code_to_name HTTP 调用。
        返回: {6位代码: 中文简称}
        """
        if self._stock_profile is None:
            self._stock_profile = self._parse_profile()
        return self._stock_profile

    def _parse_profile(self) -> Dict[str, str]:
        """解析 profile.dat（64 字节/记录固定长二进制格式）。

        格式：每 64 字节一条记录，前 1 字节为市场标识（0=深圳/1=上海），
              紧接 6 字节为股票代码（ASCII），之后是 GBK 编码的中文简称。

        V15.1 修复：原实现取前 6 字节作为代码，但实际前 1 字节是市场标识，
              导致沪市代码错位、深市记录全部被过滤（4889 → 仅 224 条）。
        修复后跳过首字节市场标识，从第 1 字节开始取 6 位代码。
        """
        data = self.raw_files.get("profile.dat", b"")
        if not data:
            return {}
        result: Dict[str, str] = {}
        record_size = 64
        # profile.dat 是 GBK 编码的固定长记录
        try:
            for i in range(0, len(data), record_size):
                record = data[i : i + record_size]
                if len(record) < 8:
                    continue
                # V15.1: 跳过首字节市场标识，从第 1 字节开始取 6 位代码
                code_bytes = (
                    record[1:7].replace(b"\x00", b"").decode("ascii", errors="ignore").strip()
                )
                if not code_bytes or len(code_bytes) != 6:
                    continue
                # V16.3 D1: 名称段修正为 record[8:16]——实测结构为
                # market(1)+code(6)+null(1)+name(8)+ts(4)+pad(44)，
                # 原 record[7:15] 首字节是 null 分隔符导致解析恒空（0 条），
                # 股票名称离线字典实际从未生效（此 bug 是"名称靠腾讯"的根因之一）
                name_bytes = record[8:16]
                # 取第一个 \x00 之前的内容（去除填充 0）
                null_pos = name_bytes.find(b"\x00")
                if null_pos >= 0:
                    name_bytes = name_bytes[:null_pos]
                try:
                    # V14.2.1: 增加全角空格去除（个别股票简称尾部可能残余全角空格）
                    name = name_bytes.decode("gbk", errors="ignore").strip().strip("\u3000")
                except Exception:
                    name = ""
                if name and code_bytes:
                    result[code_bytes] = name
        except Exception as e:
            _debug_log(f"_parse_profile error: {e}")
        return result

    def get_stock_name(self, code: str) -> Optional[str]:
        """获取股票简称（V14.2 新增便捷方法）。

        V17.3.3 修正：直接走合并全称字典 stock_name_map（覆盖 全宇宙~44% / 纯A股~58%，
        ZHB 名称源硬天花板）。该字典已按"越新越优先"合并 profile+relation+tdxpkmore+
        tdxbjmore+addedcode_bj+othersg+xgsg+pttab，profile(最旧/含旧名) 已降为最低优先，
        故不再单独优先查 stock_profile——否则更名股会返回旧名（如 002459 天业通联→晶澳科技）。
        统一委托 stock_name_map，保证 get_stock_name 与 stock_name_map 完全一致。
        """
        return self.stock_name_map.get(code)

    @property
    def unified_name_map(self) -> Dict[str, str]:
        """V15.1 统一简称字典（向后兼容别名），现由 stock_name_map 全面替代。

        V17.3.2 实测覆盖度: 全宇宙 44.0% / 纯A股 57.9%（ZHB 名称源硬天花板）。
        """
        return self._get_unified_name_map()

    @property
    def stock_name_map(self) -> Dict[str, str]:
        """V17.3.2 个股简称全集字典（降网主线）。

        合并全部可用 ZHB 名称源: profile + relation + tdxpkmore + tdxbjmore
        + addedcode_bj + othersg + xgsg + pttab（退市兜底）。
        覆盖度实测: 全宇宙 44.0% / 纯A股 57.9%（约 42% 普通主板名不在任何
        ZHB 文件中，需网络兜底或持久化名称缓存，见 docs 报告）。
        """
        return self._get_unified_name_map()

    def _get_unified_name_map(self) -> Dict[str, str]:
        """懒加载统一简称字典（合并 4 个 ZHB 文件）。"""
        if self._unified_name_map is None:
            self._unified_name_map = self._build_unified_name_map()
        return self._unified_name_map

    def report_name_map(self) -> Dict[str, str]:
        """Names excluding the potentially obsolete profile.dat fallback."""
        return self._build_unified_name_map(include_profile=False)

    def _build_unified_name_map(self, *, include_profile: bool = True) -> Dict[str, str]:
        """V17.3.2 合并 ALL 可用 ZHB 名称源的个股简称字典（降网主线）。

        覆盖度实测（zhb_20260918, 8055 全市场 / 5831 纯A股）:
          - 旧实现仅 3 源(tdxpkmore/pttab/relation) 且 profile 被误排除 → 全宇宙 ~21.5%
          - 现合并 profile(含!)+relation+tdxpkmore+tdxbjmore+addedcode_bj+othersg
            +xgsg → 全宇宙 44.0% / 纯A股 57.9%（ZHB 名称源硬天花板, 约42%普通
            主板名不在任何 ZHB 文件, 需网络兜底或持久化名称缓存）

        优先级（高→低，高优先直接赋值覆盖低优先，确保更名后取新名）:
          tdxpkmore(新股/特色,最新) > tdxbjmore/addedcode_bj(北交所)
          > othersg/xgsg(转债/新股) > relation(A/B) > pttab(退市兜底)
          > profile(沪市老股,可能旧名,仅 setdefault 补缺,绝不覆盖更源)
        """
        import re as _re

        result: Dict[str, str] = {}

        def _norm(name: str) -> str:
            # 全角 Ａ/Ｂ → 半角；去首尾空白；去末尾括注状态(如 "(已切换)")
            name = name.replace("Ａ", "A").replace("Ｂ", "B").strip().strip("　")
            name = _re.sub(r"[（(][^）)]*[）)]$", "", name).strip()
            return name

        def _is_name(s: str) -> bool:
            return bool(s) and _re.search(r"[\u4e00-\u9fff]", s) is not None and 1 < len(s) <= 12

        # ---- 低优先: profile.dat（沪市老股，含旧名，仅补缺） ----
        for code, name in (self.stock_profile.items() if include_profile else ()):
            n = _norm(name)
            if n:
                result.setdefault(code, n)

        # ---- relation.dat（A/B 股，二进制正则） ----
        data = self.raw_files.get("relation.dat", b"")
        if data:
            try:
                pattern = _re.compile(rb"\x00{4,6}(\d{6})\x00{4,6}([\x80-\xff]{4,16})")
                for m in pattern.finditer(data):
                    code = m.group(1).decode("ascii", errors="ignore")
                    try:
                        name = m.group(2).decode("gbk", errors="ignore").strip().strip("　")
                    except Exception:
                        name = ""
                    if code and _is_name(name) and not name.startswith(("A股", "B股")):
                        result[code] = _norm(name)  # 直接赋值，覆盖 profile 旧名
            except Exception as _e:
                _debug_log(f"_parse_relation error: {_e}")

        # ---- othersg.cfg / xgsg.cfg（可转债 / 新股，名称在末段中文域） ----
        for fn in ("othersg.cfg", "xgsg.cfg"):
            data = self.raw_files.get(fn, b"")
            if not data:
                continue
            try:
                for ln in data.decode("gbk", errors="ignore").splitlines():
                    parts = ln.split("|")
                    if len(parts) < 2:
                        continue
                    code = parts[1].strip()
                    if len(code) != 6 or not code.isdigit():
                        continue
                    nm = next((_norm(p) for p in parts if _is_name(_norm(p))), "")
                    if nm:
                        result[code] = nm  # 直接赋值，覆盖低优先
            except Exception as _e:
                _debug_log(f"_parse_{fn} error: {_e}")

        # ---- 北交所: tdxbjmore.cfg + addedcode_bj.cfg（920xxx，高于 relation） ----
        data = self.raw_files.get("tdxbjmore.cfg", b"")
        if data:
            try:
                for ln in data.decode("gbk", errors="ignore").splitlines():
                    parts = ln.split("|")
                    if len(parts) >= 4 and len(parts[1]) == 6 and parts[1].isdigit():
                        nm = _norm(parts[3])
                        if nm:
                            result[parts[1]] = nm
            except Exception as _e:
                _debug_log(f"_parse_tdxbjmore error: {_e}")
        data = self.raw_files.get("addedcode_bj.cfg", b"")
        if data:
            try:
                # 格式: seq|old_code|new_code(92xxx)|name(含状态)|date
                for ln in data.decode("gbk", errors="ignore").splitlines():
                    parts = ln.split("|")
                    if len(parts) >= 4 and len(parts[2]) == 6 and parts[2].isdigit():
                        nm = _norm(parts[3])
                        if nm:
                            result[parts[2]] = nm
            except Exception as _e:
                _debug_log(f"_parse_addedcode_bj error: {_e}")

        # ---- pttab.dat（已退市老股，0% 落于当前宇宙，仅兜底不覆盖） ----
        data = self.raw_files.get("pttab.dat", b"")
        if data and include_profile:
            try:
                for ln in data.decode("gbk", errors="ignore").splitlines():
                    parts = ln.split(",")
                    if len(parts) >= 3 and len(parts[1]) == 6 and parts[1].isdigit():
                        nm = _norm(parts[2])
                        if nm:
                            result.setdefault(parts[1], nm)  # 退市老名仅作兜底
            except Exception as _e:
                _debug_log(f"_parse_pttab error: {_e}")

        # ---- 最高优先: tdxpkmore.cfg（新股/特色，名称最新，覆盖一切） ----
        data = self.raw_files.get("tdxpkmore.cfg", b"")
        if data:
            try:
                for ln in data.decode("gbk", errors="ignore").splitlines():
                    parts = ln.split("|")
                    if len(parts) >= 3 and len(parts[1]) == 6 and parts[1].isdigit():
                        nm = _norm(parts[2])
                        if nm:
                            result[parts[1]] = nm
            except Exception as _e:
                _debug_log(f"_parse_tdxpkmore error: {_e}")

        return result

    # ── V14.2 新增：tdxchain.cfg 概念/产业链节点 ──

    @property
    def concept_chain(self) -> Dict[str, List[str]]:
        """tdxchain.cfg 概念/产业链节点（V15.1 重写）。

        用途：替代 `em_hot_concept()` 中同花顺热榜 HTTP 调用（仅静态匹配部分）。
        返回: {概念名称: [股票代码列表]}

        V15.1 重要修正：tdxchain.cfg 实际只有 80 行，格式为 `板块代码|chain_id|产业链名称`，
        并不包含成分股。本函数重写为「板块代码 → 名称」映射（反向也支持），
        成分股请改用 tdx_get_belong_boards()。
        """
        if self._concept_chain is None:
            self._concept_chain = self._parse_tdxchain()
        return self._concept_chain

    def _parse_tdxchain(self) -> Dict[str, List[str]]:
        """解析 tdxchain.cfg（V15.1 重写为板块代码→名称映射）。

        实测格式：每行 `880506|CYL00210|新基建-5G`（3 列）
        - parts[0] = 板块代码（6位数字）
        - parts[1] = 产业链节点 ID
        - parts[2] = 产业链名称

        返回：{产业链名称: [板块代码]}，兼容原 V14.2 API（外层是 dict 而非 list）
        """
        data = self.raw_files.get("tdxchain.cfg", b"")
        if not data:
            return {}
        result: Dict[str, List[str]] = {}
        try:
            text = data.decode("gbk", errors="ignore")
            for line in text.splitlines():
                line = line.strip()
                if not line or "|" not in line:
                    continue
                parts = line.split("|")
                if len(parts) < 3:
                    continue
                code = parts[0].strip()
                name = parts[2].strip()
                if not code or not name:
                    continue
                # 反向索引：name -> [code]（兼容原 API 格式）
                if name not in result:
                    result[name] = []
                result[name].append(code)
        except Exception as e:
            _debug_log(f"_parse_tdxchain error: {e}")
        return result

    def get_concept_stocks(self, concept_name: str) -> List[str]:
        """获取概念/产业链名称下的板块代码列表（V15.1 重写）。

        注意：tdxchain.cfg 不含成分股，本函数返回的是"产业链名称对应的板块代码列表"，
        真正的"股票代码列表"请改用 tdx_get_belong_boards()（TDX 协议）。
        """
        if concept_name in self.concept_chain:
            return self.concept_chain[concept_name]
        for k, v in self.concept_chain.items():
            if concept_name in k:
                return v
        return []

    def get_stock_concepts(self, code: str) -> List[str]:
        """获取股票所属概念/产业链名称（V15.1 重写）。

        注意：tdxchain.cfg 不含成分股，本函数无法反查"股票→概念"。
        如需查询个股所属概念，请改用 tdx_get_belong_boards()（TDX 协议）。
        本函数保留仅为向后兼容，永远返回空列表。
        """
        return []

    # ── V14.2 新增：neednote.dat 调休补班日 ──

    @property
    def neednote_holidays(self) -> List[str]:
        """官方休市日列表（YYYYMMDD 格式，V14.2 新增）。

        用途：作为 stock_calendar.holidays 字典的补充，覆盖未来日期。
        数据源：neednote.dat 的 RecentCFETSHoliday 段。
        """
        if self._neednote_holidays is None:
            self._neednote_holidays, self._neednote_jyweek = self._parse_neednote()
        return self._neednote_holidays

    @property
    def neednote_jyweek(self) -> List[str]:
        """官方调休补班日列表（YYYYMMDD 格式，V14.2 新增）。

        用途：作为 stock_calendar.workdays 字典的补充。
        数据源：neednote.dat 的 RecentCFETSJYWeek 段。
        """
        if self._neednote_jyweek is None:
            self._neednote_holidays, self._neednote_jyweek = self._parse_neednote()
        return self._neednote_jyweek

    def _parse_neednote(self) -> tuple:
        """解析 neednote.dat（INI 格式：RecentCFETSHoliday + RecentCFETSJYWeek）。

        返回: ([休市日列表], [调休补班日列表])
        """
        holidays: List[str] = []
        jyweek: List[str] = []
        data = self.raw_files.get("neednote.dat", b"")
        if not data:
            return holidays, jyweek
        try:
            text = data.decode("gbk", errors="ignore")
            current_section = ""
            for line in text.splitlines():
                line = line.strip()
                if not line:
                    continue
                if line.startswith("[") and line.endswith("]"):
                    current_section = line[1:-1].strip()
                    continue
                if current_section == "RecentCFETSHoliday":
                    # 格式：YYYYMMDD 或 YYYYMMDD=日期名
                    date_part = line.split("=")[0].split("|")[0].strip()
                    if date_part.isdigit() and len(date_part) == 8:
                        holidays.append(date_part)
                elif current_section == "RecentCFETSJYWeek":
                    date_part = line.split("=")[0].split("|")[0].strip()
                    if date_part.isdigit() and len(date_part) == 8:
                        jyweek.append(date_part)
        except Exception as e:
            _debug_log(f"_parse_neednote error: {e}")
        return holidays, jyweek

    # ── V14.2 新增：brkseat.dat 龙虎榜席位 ──

    @property
    def brk_seat(self) -> Dict[str, str]:
        """龙虎榜营业部席位代码→名称（V14.2 新增）。

        用途：增强 seat_db.py，补充官方权威席位数据。
        """
        if self._brk_seat is None:
            self._brk_seat = self._parse_brkseat()
        return self._brk_seat

    def _parse_brkseat(self) -> Dict[str, str]:
        """解析 brkseat.dat（Pipe 格式：席位代码|营业部名称）。"""
        data = self.raw_files.get("brkseat.dat", b"")
        if not data:
            return {}
        result: Dict[str, str] = {}
        try:
            text = data.decode("gbk", errors="ignore")
            for line in text.splitlines():
                line = line.strip()
                if not line or "|" not in line:
                    continue
                parts = line.split("|", 1)
                if len(parts) == 2:
                    code = parts[0].strip()
                    name = parts[1].strip()
                    if code and name:
                        result[code] = name
        except Exception as e:
            _debug_log(f"_parse_brkseat error: {e}")
        return result

    # ── V14.2 增强：pttab.dat 特别标签（红筹/AH/概念）──

    @property
    def special_tags(self) -> Dict[str, List[str]]:
        """特别标签（红筹股/AH股/概念标的 等，V14.2 新增）。

        返回: {标签名: [股票代码列表]}
        """
        if self._special_tags is None:
            self._special_tags = self._parse_special_tags()
        return self._special_tags

    def _parse_special_tags(self) -> Dict[str, List[str]]:
        """解析 pttab.dat 完整版（V14.2 扩展：含红筹/AH/概念 等特别标签）。

        区别于 delisted_stocks（仅退市股），本方法解析全部特别标签。
        """
        data = self.raw_files.get("pttab.dat", b"")
        if not data:
            return {}
        result: Dict[str, List[str]] = {}
        try:
            text = data.decode("gbk", errors="ignore")
            for line in text.splitlines():
                line = line.strip()
                if not line or "|" not in line:
                    continue
                # 格式：标签|代码1,代码2,代码3...
                parts = line.split("|", 1)
                if len(parts) != 2:
                    continue
                tag = parts[0].strip()
                members = [m.strip()[-6:] for m in parts[1].split(",") if m.strip()]
                members = [m for m in members if m.isdigit() and len(m) == 6]
                if tag and members:
                    result.setdefault(tag, []).extend(members)
        except Exception as e:
            _debug_log(f"_parse_special_tags error: {e}")
        return result

    # ── spblock 大板块 ──

    @property
    def sp_blocks(self) -> Dict[str, List[str]]:
        if self._sp_blocks is None:
            self._sp_blocks = self._parse_spblock()
        return self._sp_blocks

    def _parse_spblock(self) -> Dict[str, List[str]]:
        data = self.raw_files.get("spblock.dat", b"")
        if not data:
            return {}
        text = data.decode("gbk", errors="ignore")
        blocks: Dict[str, List[str]] = {}
        current_name = ""
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            if line.startswith("#"):
                current_name = line[1:].strip()
                blocks[current_name] = []
            elif current_name:
                code = line.strip()
                if len(code) >= 6:
                    # spblock.dat 中代码是7位（首字节是市场代码：0深/1沪/2北）
                    # 转换为标准6位代码
                    code = code[-6:]
                if code:
                    blocks[current_name].append(code)
        return blocks

    def get_sp_block(self, name: str) -> List[str]:
        """获取指定大板块的成分股列表。支持模糊匹配（包含子串）。"""
        if name in self.sp_blocks:
            return self.sp_blocks[name]
        for k, v in self.sp_blocks.items():
            if name in k:
                return v
        return []

    def list_sp_blocks(self) -> List[tuple]:
        """列出所有大板块 (名称, 成分股数)。"""
        return [(k, len(v)) for k, v in self.sp_blocks.items()]

    # ── 申万行业 ──

    @property
    def sw_industries(self) -> Dict[str, str]:
        if self._sw_industries is None:
            self._sw_industries = self._parse_sw_industries()
        return self._sw_industries

    def _parse_sw_industries(self) -> Dict[str, str]:
        """从 tdxzs3.cfg 提取申万行业（类型12）。
        返回: {板块代码: 板块名称}
        """
        data = self.raw_files.get("tdxzs3.cfg", b"")
        if not data:
            return {}
        text = data.decode("gbk", errors="ignore")
        result: Dict[str, str] = {}
        for line in text.splitlines():
            parts = line.split("|")
            if len(parts) >= 3 and parts[2] == "12":
                name = parts[0].strip()
                code = parts[1].strip()
                if code:
                    result[code] = name
        return result

    # ── 行业映射表（所有类型） ──

    @property
    def industry_map(self) -> Dict[str, str]:
        if self._industry_map is None:
            self._industry_map = self._parse_industry_map()
        return self._industry_map

    def _parse_industry_map(self) -> Dict[str, str]:
        """从 tdxzs3.cfg 提取所有板块的 代码→名称 映射。"""
        data = self.raw_files.get("tdxzs3.cfg", b"")
        if not data:
            return {}
        text = data.decode("gbk", errors="ignore")
        result: Dict[str, str] = {}
        for line in text.splitlines():
            parts = line.split("|")
            if len(parts) >= 2:
                name = parts[0].strip()
                code = parts[1].strip()
                if code and name:
                    result[code] = name
        return result

    # ── 节假日 ──

    @property
    def holidays(self) -> List[str]:
        if self._holidays is None:
            self._holidays = self._parse_holidays()
        return self._holidays

    def _parse_holidays(self) -> List[str]:
        """从 needini.dat 解析节假日列表（格式：Y{n}=YYYY,MMDD,MMDD,...）。

        注意：中国节假日每年由国务院假日办发布，zhb中未来年份数据是预设值，不可信。
        因此只提取当前年份和前一年的数据，未来年份数据丢弃。
        """
        data = self.raw_files.get("needini.dat", b"")
        if not data:
            return []
        text = data.decode("gbk", errors="ignore")
        result: List[str] = []

        current_year = datetime.now().year
        trustable_years = {current_year - 1, current_year}

        for line in text.splitlines():
            line = line.strip()
            if line.startswith("Y") and "=" in line:
                parts = line.split("=")
                if len(parts) >= 2:
                    values = parts[1].split(",")
                    if values:
                        try:
                            year = int(values[0])
                            if year not in trustable_years:
                                continue
                            for v in values[1:]:
                                v = v.strip()
                                if len(v) == 4:
                                    date_str = f"{year}{v}"
                                    try:
                                        datetime.strptime(date_str, "%Y%m%d")
                                        result.append(date_str)
                                    except ValueError:
                                        pass
                        except ValueError:
                            continue
        return sorted(set(result))

    # ── tdxstat 全市场统计快照 ──

    @property
    def stock_stats(self) -> Dict[str, Dict[str, Any]]:
        """全市场个股统计快照 {code: {字段名: 值}}。"""
        if self._stock_stats is None:
            content = self.raw_files.get("tdxstat.cfg", b"")
            self._stock_stats = _zhb_parse_load("tdxstat", self.date, content)
            if self._stock_stats is None:
                self._stock_stats = self._parse_tdxstat()
                _zhb_parse_save("tdxstat", self.date, content, self._stock_stats)
        return self._stock_stats

    def _parse_tdxstat(self) -> Dict[str, Dict[str, Any]]:
        """解析 tdxstat.cfg（35字段，7938只股票）。

        字段映射（基于injoyai/tdx开源仓库源码验证 + 实盘比对）：
            [0]  market          市场代码 (0=SZ, 1=SH)
            [1]  code            股票代码
            [2]  unknown_2       贝塔系数(Beta, 60日) ★V17.4.22(2026-09-24)晋级L2候选: ihelp.dat L63官方定义+慢变特征实证(自相关0.91); 列[2]=通达信官方BetaValue已定案(✅)
            [3]  pe_ttm          市盈率(TTM) ★V17.4.22(2026-09-24)实证修正: 原误标 pe_dynamic; tdxstat[3] 对 fuyao pe_ttm 20/20、对 TDX 实时TTM(000858:20.67≈20.87)精确吻合
            [4]  date            数据日期
            [5]  streak_days     连涨连跌天数(正=连涨,负=连跌)
            [6]  change_pct      今日涨跌幅(%)
            [7]  change_pct_1d   昨日涨跌幅(%)
            [8]  change_pct_2d   前日涨跌幅(%)
            [9]  pe_lyr          市盈率(静态/LYR) ★V17.4.22(2026-09-24)实证修正: 原误标 pe_ttm; tdxstat[9] 对 TDX 实时静态PE(000858:30.20≈30.49)吻合, 既非TTM亦非MRQ
            [10] dividend_yield  股息率(%)
            [11] free_ltgb       自由流通股本(万股) ★2026-08-04官方TdxQuant确认
            [12] unseal_date     新股开板日(YYYYMMDD) ★V16.2.18破解：2016+新股
                 上市后首次不再涨停的日期。东财f189(上市日)交叉验证：
                 差值=连板交易日数（001203大中矿业10天=8交易日✓、300750宁德8交易日✓、
                 24样本18/24精确、余差1天为节假日近似）。老股为空。
            [13] board_count     上市连板数(交易日) ★V16.2.18破解：开板日-上市日间
                 交易日数（18/24精确匹配Col12-f189；300750=8连板✓ 001223首日开板=0✓）
            [14] net_profit_kcf  扣非净利润(万元) ★2026-08-03联网确认(东财KCFJCXSYJLR 14/14匹配)
            [15] employee_count  员工人数
            [16] rd_input_fee    研发费用（万元；三季报样本为累计口径） ★2026-08-04官方TdxQuant确认
            [17] change_20k_bar  近20根日K线涨跌幅(含当日, 交易日口径) ★V16.2.18修正
                 (injoyai 130日日线核验MAE0.23；原误标change_20d)
            [18] change_20d      20日涨跌幅 ★V16.3 O28修正：实为"截至T-1的20根K线"
                 (K线缓存926只对照中位差0.93；非日历20日——c20相关仅0.37排除)
            [19] change_60k_bar  近60根日K线涨跌幅(含当日, 交易日口径) ★V16.2.18修正
                 (injoyai核验MAE≈0；原误标change_60d)
            [20] change_60d      60日涨跌幅 ★V16.3 O28修正：实为"截至T-1的60根K线"
                 (K线缓存926只对照中位差1.28；原V16.2.18"日历60日"为误判——
                 c60相关仅0.25排除；change_60d key 已改读本列)
            [21] change_ytd      年初至今涨跌幅(%)
            [22] shape_value     短期形态|中期形态|长期形态 三档复合码 ★V17.4.24(2026-09-24) L1铁证:
                  文件中以整数存储、前导零剥离(如'70900'='07|09|00'); 补零后三档全落 00-14,
                  越界 0/312768; 档3=00 ⇒ 日线长度<240根占99.78%、档2=00 ⇒ <120根占98.92%;
                  与 ihelp.dat #FUNC_ABCol L92-94(短期=近60天/中期=近120天/长期=近240-500天)逐档对齐。
                  00 = 该周期数据不足; 空值占 2.41%; 档位逐日重算(非慢变标签)
            [23] zt_type_code    短线多空形态/异动状态码(2026-09-22 全市场定案: 26 码, 高位20/31/70/95→大涨涨停、
                  低位21/51/61/71/2/6→偏空大跌、码0=中性基准; 同值组当日涨幅区间高度一致; 非个股基本面)
                  ★V17.4.24(2026-09-24) 40包全量重核为 29 码(熵2.522bit):
                  0/1/2/5/6/10/11/20/21/31/32/33/50/51/52/60/61/70/71/80/81/90/91/92/93/94/95/96/97;
                  方向轴铁证——(10L,10L+1)成看多/看空对(5日涨幅正比例 20=1.000/21=.000, 50=1.000/51=.000,
                  80=.978/81=.000, 1=.919/2=.085, 5=.947/6=.055); 已验锚点 95=一字板涨停(振幅0)、
                  52=缩量横盘(振幅0.016/换手11)、70/71=高换手涨跌族(换手125/150)、94/96=巨量暴涨/暴跌(换手249/214);
                  证伪: 非板型码、非涨停事件码([23]=0 含263个涨停样本)、不由单一特征决定(仅ma_order增益0.405bit)。
                  🔴 治理护栏: 维持「禁作定案语义」(TdxW.exe CShortCutPage 词表与数值码映射待定)
            [24] cash_reserve_wan  合并表现金类金额（万元；已核非银行为货币资金，银行为现金及存放中央银行款项 + 存放同业款项）
            [25] pre_receive_zj  合同负债(万元) ★2026-11-09保留期ZHB样本与万科2026年三季报交叉核验；键名为历史兼容名称
            [26] unknown_26      年涨停天 YearZTDay ★V17.4.24(2026-09-24) 升 L1 定案:
                  窗口 = 个股自身最近 243 个交易日(含当日, 含一字板); ihelp.dat L64官方定义
                  「近一年内的涨停次数(不包括未开板的涨停)」——「未开板」= 未开板次新股(#FUNC_TDXStatZS L432),
                  非全部一字板(排除全部一字板反而劣化 0.9068→0.8078)。
                  最终: 全量 0.9077 / |Δ|≤1 0.9853 / 比值中位 1.000000; 40采集日逐日 0.8866-0.9179。
                  板块: 科创板0.9615 / 创业板0.9526 / 沪主板0.8870 / 深主板0.8333 / 北交所1.0000。
                  ★V17.0(2026-08-14)排除行业/省份: 全市场按tdxhy行业分组组内同值率
                  仅1%(4/303,均=0)——行业/细分行业在 tdxhy.cfg(T/X码), 不在数值表
            [27] change_5k_bar   近5根K线涨跌幅(交易日口径,%)
            [28] change_5d       近5日涨跌幅(日历日口径,%)
            [29] change_10k_bar  近10根K线涨跌幅(交易日口径,%)
            [30] change_10d      近10日涨跌幅(日历日口径,%)
            [31] zt_streak_cycle  几天(『几天几板』结构之"几天") ★V17.4.24(2026-09-24) L1结构铁证:
                  ihelp.dat #FUNC_GpJyValue L66「几天几板: 按第一次封板后三个交易日内又出现封板
                  进行统计来计算几天几板」; 三者齐全 8469 样本违反 [33]≤[32]≤[31] 的 0 例(0.0000)。
                  非空 14253(与[32]同步), Top组合(几天,几板,连板)=(1,1,1)首板/(2,2,2)2连板/(5,2,1)
            [32] zt_count         几板(『几天几板』结构之"几板"; 官方 LastZTHzNum) ★V17.4.24 L1结构铁证:
                  违反 [33]≤[32]≤[31] 的 0 例/8469样本; 分布 0:4680 1:2499 2:665 3:289 4:148 5:75
            [33] zt_lianban       ✅ 连板天(当前连续涨停天数) ★V17.4.24 L1结构铁证: 违反
                  [33]≤[32]≤[31] 的 0 例/8469样本; 分布 0:5552 1:2350 2:353 3:118 4:56。
                  ⚠️ 口径修正: 仅当前处于涨停时填充, 其余为**空**(非0); 空值 5784/14253
            [34] other_qy_jzc    其他权益工具(万元) ★2026-11-09保留期ZHB样本与平安银行2026年三季报交叉核验；键名为历史兼容名称
        """
        data = self.raw_files.get("tdxstat.cfg", b"")
        if not data:
            return {}
        text = data.decode("gbk", errors="ignore")
        result: Dict[str, Dict[str, Any]] = {}
        for line in text.splitlines():
            parts = line.split("|")
            if len(parts) < 5:
                continue
            code = parts[1].strip()
            if not code:
                continue

            result[code] = {
                "market": _safe_cast(parts, 0, int),
                "code": code,
                "pe_ttm": _safe_cast(parts, 3, float),  # ★V17.4.22 修正: [3]=TTM(原误标 pe_dynamic)
                "date": parts[4].strip() if len(parts) > 4 else "",
                "streak_days": _safe_cast(parts, 5, int),
                "change_pct": _safe_cast(parts, 6, float),
                "change_pct_1d": _safe_cast(parts, 7, float),
                "change_pct_2d": _safe_cast(parts, 8, float),
                "pe_lyr": _safe_cast(parts, 9, float),  # ★V17.4.22 修正: [9]=静态LYR(原误标 pe_ttm)
                "dividend_yield": _safe_cast(parts, 10, float),
                # V16.2.18: Col[12]=新股开板日/Col[13]=上市连板数（东财f189交叉破解）
                "unseal_date": parts[12].strip() if len(parts) > 12 else "",
                "board_count": _safe_cast(parts, 13, int),
                "employee_count": _safe_cast(parts, 15, int),
                # 注: 以下 key 名沿用历史(语义见 docstring V16.2.18 修正):
                #   change_20d 实为 Col[18] 20日涨跌幅（原误标30d）
                #   change_30d 实为 Col[18] 20日涨跌幅（key 历史名, 值与 change_20d 相同）
                #   change_60d 当前映射 Col[20]；历史解析键 change_60d_alt 已退出
                #   Col[19] 近60根K线涨跌幅由 change_60k_bar 输出，不能再标成 change_60d
                #   change_ytd 实为 Col[21] YTD ✓
                "change_20d": _safe_cast(parts, 18, float),
                "change_30d": _safe_cast(parts, 18, float),
                "change_60d": _safe_cast(parts, 20, float),
                "change_ytd": _safe_cast(parts, 21, float),
                # V16.2.18 新增: 交易日口径 K 线周期涨跌幅（injoyai 130日日线核验）
                "change_20k_bar": _safe_cast(parts, 17, float),
                "change_60k_bar": _safe_cast(parts, 19, float),
                # V16.3 O28: K线缓存精确对照（926只, baidu_kline_full）——
                #   Col[18] ≈ 截至T-1的20根K线（中位差0.93, 非日历20日）
                #   Col[20] ≈ 截至T-1的60根K线（中位差1.28, 非日历60日）
                #   原 V16.2.18 "60日日历口径" 为误判（c60 相关仅0.25 排除）
                #   → change_60d 已改读 Col[20]（原误读 Col[19]）
                # V16.0: Col[14] = 扣非净利润(万元)，2026-08-03 联网核实
                # （14/14 公司与东财 KCFJCXSYJLR 比值=1.000，含亏损公司）
                "net_profit_kcf": _safe_cast(parts, 14, float),
                # [24] 的非银行样本与 2026 三季报合并表「货币资金」按万元逐值吻合。
                # 银行两家中报/三季报为合并表现金及存放中央银行款项 + 存放同业款项；非现金等价物。
                "cash_reserve_wan": _safe_cast(parts, 24, float),
                "change_5k_bar": _safe_cast(parts, 27, float),
                "change_5d": _safe_cast(parts, 28, float),
                "change_10k_bar": _safe_cast(parts, 29, float),
                "change_10d": _safe_cast(parts, 30, float),
                # TDX 扩展接口字段对照（见 docs/field_verification/research/20261108_zhb_tdxstat_contract_alignment.md）：
                #   [31]=LastStartZT（“几天”统计天数；窗口边界未公开）
                #   [32]=LastZTHzNum（“几板”统计数；精确口径未公开）
                #   [33]=EverZTCount（连板天）
                "zt_streak_cycle": _safe_cast(parts, 31, int),
                "zt_count": _safe_cast(parts, 32, int),
                "zt_lianban": _safe_cast(parts, 33, int),
                # V17.2.7(2026-09-12) 补抽 8 个历史遗漏列(原 docstring 已定义但解析器未抽取):
                #   Col[2]=unknown_2(BetaValue 贝塔系数；官方未说明周期/基准) / Col[11]=free_ltgb(自由流通股本万股,官方确认)
                #   Col[16]=rd_input_fee(研发费用，万元，不等同研发投入总额) / Col[22]=shape_value(个股形态/板块代码,官方L1)
                #   Col[23]=zt_type_code(当日行情类型分档码) / Col[25]=pre_receive_zj(合同负债万元; 历史兼容键名)
                #   Col[26]=unknown_26(YearZTDay 年涨停天数) / Col[34]=other_qy_jzc(其他权益工具万元; 历史兼容键名)
                "unknown_2": _safe_cast(parts, 2, float),
                "free_ltgb": _safe_cast(parts, 11, float),
                "rd_input_fee": _safe_cast(parts, 16, float),
                "shape_value": parts[22].strip() if len(parts) > 22 else "",
                "zt_type_code": _safe_cast(parts, 23, int),
                "pre_receive_zj": _safe_cast(parts, 25, float),
                "unknown_26": _safe_cast(parts, 26, int),
                "other_qy_jzc": _safe_cast(parts, 34, float),
            }
        return result

    def get_stock_stat(self, code: str) -> Optional[Dict[str, Any]]:
        """获取指定股票的统计快照。"""
        return self.stock_stats.get(code)

    # ── tdxstat2 资金流向+板块归属 ──

    @property
    def stock_stats2(self) -> Dict[str, Dict[str, Any]]:
        """全市场资金流向+板块归属 {code: {字段名: 值}}。"""
        if self._stock_stats2 is None:
            content = self.raw_files.get("tdxstat2.cfg", b"")
            self._stock_stats2 = _zhb_parse_load("tdxstat2", self.date, content)
            if self._stock_stats2 is None:
                self._stock_stats2 = self._parse_tdxstat2()
                _zhb_parse_save("tdxstat2", self.date, content, self._stock_stats2)
        return self._stock_stats2

    def _parse_tdxstat2(self) -> Dict[str, Dict[str, Any]]:
        """解析 tdxstat2.cfg（21字段，7938只股票）。

        字段映射（基于injoyai/tdx开源仓库源码验证 + 实盘比对 + 双日Delta验证）：
            [0]  market              市场代码
            [1]  code                股票代码
            [2]  date                数据日期
            [3]  amount              今日总成交额(万元)
            [4]  zt_seal_amount      ✅ T日涨跌停封单额(万元, 涨停为正/跌停为负) ★V17.0.5 全市场铁证
            [5]  amount_1d           昨日总成交额(万元)
            [6]  zt_seal_amount_1d   ✅ T-1 日封单额(Col[4] 滞后值)
            [7]  amount_2d           前日总成交额(万元)
            [8]  zt_seal_amount_2d   ✅ T-2 日封单额(Col[4] 二次滞后)
            [9]  bid_volume          ⚠️ V17.0(2026-08-14)实锤: **早盘竞价量(手)**——[9]×开盘价≈[14] 15/17 铁证
                                     (键名 main_net_buy_hands 历史遗留, 非主力净买入量)
            [10] bid_volume_1d       昨日早盘竞价量(手) — 同上, 键名历史遗留
            [11] change_mtd          ✅ **本月至今累积涨跌幅%**(基准=上月末最后交易日收盘价)
                                     ★V17.0.5 铁证(2026-08-22, docs/field_verification/20260822/cross_analysis.md):
                                     19/20 股×7 包全精确(误差≤±0.015pp); Col11(8/3)≡chg(8/3)(基准=上月末收盘);
                                     7/31 值属 7 月窗口=月度重置实锤; 原"近5根K线(r=1.0)"与"近5日复利"均证伪
                                     (键名 change_5k_bar 历史遗留, 已改名; 注意与 tdxstat Col[27] change_5k_bar 是不同字段)
            [12] change_250k_bar 近250根K线涨跌幅(年线) ★V16.3 O28破解(K线缓存k250 r=0.973)
            [13] tday_special_board  T日特色板块归属（V16.2.17 重新定性，见下）
            [14] open_amount        ⚠️ V17.0(2026-08-14)实锤: **开盘金额=集合竞价成交额(万元)**, 非主力净流入!
                                      (19/19 恒正+占比0.06-4.84%<5% 铁证; 通达信表头"开盘金额"定义; OpenAmo 同值)
                                      键名 main_net_buy_amount 为历史遗留, 语义=开盘金额(竞价额)
            [15] open_amount_1d    昨日开盘金额(竞价额, 万元) — 同上, 键名 main_net_buy_amount_1d 历史遗留
            [16] ipo_price           IPO发行价(元)
            [17] high_52w            52周最高价
            [18] low_52w             52周最低价
            [19] change_30k_bar     30 个收盘价样本涨跌幅，基准 C[t-29]
            [20] change_30k_bar_ref 相对 C[t-30] 收盘价的累计涨跌幅

        历史注释曾将 [9]/[14] 误判为主力净买入。2026-11-08 复核确认：它们分别是
        开盘集合竞价成交量（手）和成交额（万元）；[10]/[15] 是前一交易日的对应值。
        证据与单位核验见 docs/field_verification/adjudications/20261108_zhb_tdxstat2_fields.md。

        V16.2.17 Col[13] 重新定性（原注释"行业板块代码"为误标）：
            [13] 实为通达信 **T日"特色板块"归属**（动态条件板块），非行业代码。证据：
            - 值域: 31%空 + 57%为8805-8809段特色板块（微盘股880823/高分红股880526/
              近已解禁880898/业绩预降880843/一带一路880594…）+ 仅12%为881申万行业
            - 板块性质: 成员按当日条件筛选（880823微盘股197只成交额全部≤2.93亿，
              中位0.35亿，无一>5亿 → 严格符合"微盘"条件）
            - 变化与不全: 归属随T日条件变化（市值/事件/概念维度）；每只仅取一个板块
              （该股实际属多个板块，此处只列其一）→ 故出现变化/不全现象
            - 结论: 不可用于行业聚合。行业请用 is_industry_code() 过滤后的
              881申万行业段，或东财 datacenter 申万二级映射（get_em_industry_map_v2）

        V16.2.18 补充（3天Delta + injoyai官方源码 + 东财f189交叉）：
            [4]/[6]/[8] V16.2.18"资金分档"推测已被 V17.0.5 全市场验证取代:
                  三列为**同一封单额字段的三日滚动滞后序列**(col4@T≡col6@T+1≡col8@T+2,
                  16 包全市场 1434/1434 精确相等 0 失败; 涨停为正/跌停为负, 符号 100% 一致)。
                  命中率 90-96%(漏报=尾盘炸板/新股首日), ST ±5% 涨停亦正确带符号。
            [19] 30 个收盘价样本涨跌幅，100*(C[t]/C[t-29]-1)
                 （2026-11-09：20 股×5 数据日，95/100 组与东财前复权日K误差≤0.01pp）
            [20] 以 C[t-30] 为基准的累计涨跌幅，100*(C[t]/C[t-30]-1)
                 （2026-11-09：20 股×5 数据日，95/100 组与东财前复权日K误差≤0.01pp）
                 两列各有 5 组 600825 例外，原因未定；证据见 docs/field_verification/adjudications/20261109_zhb_tdxstat2_30bar_formula.md。
        """
        data = self.raw_files.get("tdxstat2.cfg", b"")
        if not data:
            return {}
        text = data.decode("gbk", errors="ignore")
        result: Dict[str, Dict[str, Any]] = {}
        for line in text.splitlines():
            parts = line.split("|")
            if len(parts) < 5:
                continue
            code = parts[1].strip()
            if not code:
                continue

            result[code] = {
                "market": _safe_cast(parts, 0, int),
                "code": code,
                "date": parts[2].strip() if len(parts) > 2 else "",
                "amount": _safe_cast(parts, 3, float),
                # V17.0.5(2026-08-22) 封单额三日滚动全市场铁证(cross_analysis.md Part A):
                #   col4@T ≡ col6@T+1 ≡ col8@T+2 (1434/1434 精确相等);
                #   涨停为正/跌停为负(符号 100% 一致); 单位万元
                "zt_seal_amount": _safe_cast(parts, 4, float),
                "zt_seal_amount_1d": _safe_cast(parts, 6, float),
                "zt_seal_amount_2d": _safe_cast(parts, 8, float),
                "amount_1d": _safe_cast(parts, 5, float),
                "amount_2d": _safe_cast(parts, 7, float),
                "main_net_buy_hands": _safe_cast(parts, 9, float),
                "main_net_buy_hands_1d": _safe_cast(parts, 10, float),
                "industry_code": parts[13].strip() if len(parts) > 13 else "",
                "main_net_buy_amount": _safe_cast(parts, 14, float),
                "main_net_buy_amount_1d": _safe_cast(parts, 15, float),
                "ipo_price": _safe_cast(parts, 16, float),
                "high_52w": _safe_cast(parts, 17, float),
                "low_52w": _safe_cast(parts, 18, float),
                # V16.3 O28: K线缓存精确对照（926只, baidu_kline_full）——
                #   Col[12] = 近250根K线涨跌幅（年线，k250 r=0.973；原 D2 疑"YTD"为巧合，
                #             c250 r=0.68 / k120 r=0.72 均不及）
                #   Col[19] = 30 个收盘价样本收益，基准 C[t-29]
                #   Col[20] = 收盘价相对 C[t-30] 的收益；2026-11-09 日K复算各 95/100 命中
                #   600825 各有 5 个未解释偏差；证据见 docs/field_verification/adjudications/20261109_zhb_tdxstat2_30bar_formula.md
                # V17.0.5: Col[11] 改名 change_5k_bar→change_mtd(本月至今累积涨跌幅%,
                #   基准=上月末收盘; 原"近5根K线"解证伪——与 tdxstat Col[27] 实测中位差 6pp;
                #   全市场 19 股×7 包铁证见 docs/field_verification/20260822/cross_analysis.md)
                "change_mtd": _safe_cast(parts, 11, float),
                "change_250k_bar": _safe_cast(parts, 12, float),
                "change_30k_bar": _safe_cast(parts, 19, float),
                "change_30k_bar_ref": _safe_cast(parts, 20, float),
            }
        return result

    def get_stock_stat2(self, code: str) -> Optional[Dict[str, Any]]:
        """获取指定股票的成交额、开盘竞价数据、统计指标和关联板块代码。"""
        return self.stock_stats2.get(code)

    def get_industry_code(self, code: str) -> str:
        """获取股票的 T 日特色板块归属代码（V16.2.17：原"行业板块代码"为误标，非行业）。"""
        s2 = self.stock_stats2.get(code)
        if s2:
            industry_code = s2.get("industry_code")
            return "" if industry_code is None else str(industry_code)
        return ""

    # ── tipinfo 财报日历 ──

    @property
    def tip_info(self) -> Dict[str, Dict[str, Any]]:
        """财报日历 {code: {字段名: 值}}。"""
        if self._tip_info is None:
            self._tip_info = self._parse_tipinfo()
        return self._tip_info

    def _parse_tipinfo(self) -> Dict[str, Dict[str, Any]]:
        """解析 tipinfo.dat（22字段，5609只股票）。

        字段映射（按原始列位置解析；语义证据见 field_registry.json）：

            [0]  market           市场代码
            [1]  code             股票代码
            [2]  report_period    财报报告期截止日 (YYYYMMDD)
            [3]  eps              报告期累计每股收益 (元/股；基本/稀释/扣非口径未区分)
            [4]  disclose_date    财报预约披露日 (YYYYMMDD；不代表实际公告时间)
            [5]  zt_date_recent   近2年最近涨停板日期（通达信官方 ZTDate_Recent）
            [7]  suspend_major_event_date 重大事项停牌起始日（原样保留 YYYYMMDD）
            [11] forecast_date_recent 最新业绩预告发布日（通达信官方 NoticeDate_Recent）
            [12] forecast_type    业绩预告类型代码（保留原始字符串；完整码表未知）
            [10] dt_date_recent  最近跌停日（DTDate_Recent；2026-09-23 主数据 zhb_20260921.zip 解析实锤: 600519=20181029/000001=20150119/000002=20241009/000858=20200716/300750=空 全中；Gemini 终局候选值一致）
            [8]  shareholder_change_date 股东持股变动关联日期；可为交易日、区间截止日或协议签署日
            [9]  shareholder_change_shares_wan 股东持股变动数量(万股；正值增持/转入，负值减持/转出)
            [13] unlock_date      限售股上市流通/解禁事件日（YYYYMMDD；“最新”或未来事件的选取规则未核实）
            [14] unlock_shares_wan 对应限售股上市流通数量（万股；样本按 0.01 万股精度）
            [19] hg_date          最近回购预案日（通达信官方 RecentHGDate；不代表实际公告时间）
            [20] hg_amount_yi     回购预案金额上限(亿元；TdxW 二进制提示 `回购预案:上限%.2f亿元`；不声明公开字段码映射）
            [21] equity_incentive_date 股权激励预案/草案公告日（通达信官方 RecentIncentDate）
        """
        data = self.raw_files.get("tipinfo.dat", b"")
        if not data:
            return {}
        text = data.decode("gbk", errors="ignore")
        result: Dict[str, Dict[str, Any]] = {}
        for line in text.splitlines():
            parts = line.split("|")
            if len(parts) < 5:
                continue
            code = parts[1].strip()
            if not code:
                continue

            rec: Dict[str, Any] = {
                "code": code,
                "report_period": parts[2].strip() if len(parts) > 2 else "",
                "eps": _safe_cast(parts, 3, float),
                "disclose_date": parts[4].strip() if len(parts) > 4 else "",
                "zt_date_recent": parts[5].strip() if len(parts) > 5 else "",
                "suspend_major_event_date": parts[7].strip() if len(parts) > 7 else "",
                "dt_date_recent": parts[10].strip() if len(parts) > 10 else "",
                "forecast_date_recent": parts[11].strip() if len(parts) > 11 else "",
                "forecast_type": parts[12].strip() if len(parts) > 12 else "",
                "shareholder_change_date": parts[8].strip() if len(parts) > 8 else "",
                "shareholder_change_shares_wan": _safe_cast(parts, 9, float),
            }
            # 解禁族（Gemini 20260921 + 字典实例互证；非空才挂，避免噪声）
            if len(parts) > 14:
                rec["unlock_date"] = parts[13].strip()
                rec["unlock_shares_wan"] = _safe_cast(parts, 14, float)
            # 回购预案族（field_dict §3 Col[19]/[20]，TdxW 串池 `回购预案:上限%.2f亿元` 实锤；非空才挂避免噪声）
            if len(parts) > 20:
                rec["hg_date"] = parts[19].strip()
                rec["hg_amount_yi"] = _safe_cast(parts, 20, float)
            # 股权激励预案日期（同源已验证原始列 [21]；官方语义参考 RecentIncentDate）
            if len(parts) > 21:
                rec["equity_incentive_date"] = parts[21].strip()
            result[code] = rec
        return result

    def get_tip_info(self, code: str) -> Optional[Dict[str, Any]]:
        """获取指定股票的财报、公告、停牌日期、涨跌停及股东持股变动信息。"""
        return self.tip_info.get(code)

    # ── xgsg 新股申购 ──

    @property
    def ipo_list(self) -> List[Dict[str, Any]]:
        """新股申购日历列表。"""
        if self._ipo_list is None:
            self._ipo_list = self._parse_xgsg()
        return self._ipo_list

    def _parse_xgsg(self) -> List[Dict[str, Any]]:
        """解析 xgsg.cfg（新股申购日历）。

        字段映射：
            [0]  type            类型 (0=申购, 1=上市, 2=已上市)
            [1]  code            股票代码
            [2]  date            申购/上市日期
            [3]  issue_price     发行价
            [4]  issue_volume    发行量(万股)
            [5]  online_volume   上网发行量(万股)
            [8]  listing_date    上市日期（有披露时）
            [14] name            股票名称
            [15] buy_price       申购价
            [16] list_price      上市价
        """
        data = self.raw_files.get("xgsg.cfg", b"")
        if not data:
            return []
        text = data.decode("gbk", errors="ignore")
        result: List[Dict[str, Any]] = []
        for line in text.splitlines():
            parts = line.split("|")
            if len(parts) < 5:
                continue

            result.append(
                {
                    "type": _safe_cast(parts, 0, int),
                    "code": parts[1].strip(),
                    "date": parts[2].strip(),
                    "issue_price": _safe_cast(parts, 3, float),
                    "issue_volume": _safe_cast(parts, 4, float),
                    "online_volume": _safe_cast(parts, 5, float),
                    "listing_date": parts[8].strip() if len(parts) > 8 else "",
                    "name": parts[14].strip() if len(parts) > 14 else "",
                    "buy_price": _safe_cast(parts, 15, float),
                    "list_price": _safe_cast(parts, 16, float),
                }
            )
        return result

    # ── tdxahrate A+H股比价 ──

    @property
    def ah_stocks(self) -> List[Dict[str, str]]:
        """A+H股列表。"""
        if self._ah_stocks is None:
            self._ah_stocks = self._parse_ahrate()
        return self._ah_stocks

    def _parse_ahrate(self) -> List[Dict[str, str]]:
        """解析 tdxahrate.cfg（A+H股比价）。

        格式: A股名称|A股代码|H股代码|类型
        """
        data = self.raw_files.get("tdxahrate.cfg", b"")
        if not data:
            return []
        text = data.decode("gbk", errors="ignore")
        result: List[Dict[str, str]] = []
        for line in text.splitlines():
            parts = line.split("|")
            if len(parts) >= 3:
                result.append(
                    {
                        "name": parts[0].strip(),
                        "a_code": parts[1].strip(),
                        "h_code": parts[2].strip(),
                    }
                )
        return result

    # ── brkcomp 券商名称表 ──

    @property
    def brokers(self) -> Dict[str, str]:
        """券商ID→简称映射。"""
        if self._brokers is None:
            self._brokers = self._parse_brokers()
        return self._brokers

    def _parse_brokers(self) -> Dict[str, str]:
        """解析 brkcomp.dat（券商名称表）。

        格式: 券商ID|简称|全称
        """
        data = self.raw_files.get("brkcomp.dat", b"")
        if not data:
            return {}
        text = data.decode("gbk", errors="ignore")
        result: Dict[str, str] = {}
        for line in text.splitlines():
            parts = line.split("|")
            if len(parts) >= 2:
                broker_id = parts[0].strip()
                short_name = parts[1].strip()
                if broker_id:
                    result[broker_id] = short_name
        return result

    def get_broker_name(self, broker_id: str) -> str:
        """获取券商简称。"""
        return self.brokers.get(broker_id, broker_id)

    # ── 证监会行业分类（incon.dat）──

    @property
    def csrc_industries(self) -> Dict[str, str]:
        """证监会行业分类 {代码: 名称}。"""
        if self._csrc_industries is None:
            self._csrc_industries = self._parse_csrc_industries()
        return self._csrc_industries

    def _parse_csrc_industries(self) -> Dict[str, str]:
        """解析 incon.dat（证监会行业分类，3703行）。

        格式: 行业代码|行业名称|门类代码|门类名称
        门类: A-农林牧渔, B-采矿业, C-制造业, ... S-综合
        """
        data = self.raw_files.get("incon.dat", b"")
        if not data:
            return {}
        text = data.decode("gbk", errors="ignore")
        result: Dict[str, str] = {}
        for line in text.splitlines():
            parts = line.split("|")
            if len(parts) >= 2:
                code = parts[0].strip()
                name = parts[1].strip()
                if code:
                    result[code] = name
        return result

    # ── 中概股ADR（tdxadr.cfg）──

    @property
    def adr_stocks(self) -> List[Dict[str, str]]:
        """中概股ADR列表。"""
        if self._adr_stocks is None:
            self._adr_stocks = self._parse_adr()
        return self._adr_stocks

    def _parse_adr(self) -> List[Dict[str, str]]:
        """解析 tdxadr.cfg（中概股ADR，30只）。

        格式: A股代码|A股名称|ADR代码|ADR名称
        """
        data = self.raw_files.get("tdxadr.cfg", b"")
        if not data:
            return []
        text = data.decode("gbk", errors="ignore")
        result: List[Dict[str, str]] = []
        for line in text.splitlines():
            parts = line.split("|")
            if len(parts) >= 4:
                result.append(
                    {
                        "a_code": parts[0].strip(),
                        "a_name": parts[1].strip(),
                        "adr_code": parts[2].strip(),
                        "adr_name": parts[3].strip(),
                    }
                )
        return result

    # ── 可转债（othersg.cfg）──

    @property
    def convertible_bonds(self) -> List[Dict[str, Any]]:
        """可转债列表。"""
        if self._convertible_bonds is None:
            self._convertible_bonds = self._parse_convertible_bonds()
        return self._convertible_bonds

    def _parse_convertible_bonds(self) -> List[Dict[str, Any]]:
        """解析 othersg.cfg（可转债信息）。"""
        data = self.raw_files.get("othersg.cfg", b"")
        if not data:
            return []
        text = data.decode("gbk", errors="ignore")
        result: List[Dict[str, Any]] = []
        for line in text.splitlines():
            parts = line.split("|")
            if len(parts) >= 2:
                result.append(
                    {
                        "code": parts[0].strip(),
                        "name": parts[1].strip() if len(parts) > 1 else "",
                    }
                )
        return result

    # ── 退市股票对照表（pttab.dat）──

    @property
    def delisted_stocks(self) -> Dict[str, str]:
        """退市股票代码→名称映射。"""
        if self._delisted_stocks is None:
            self._delisted_stocks = self._parse_delisted()
        return self._delisted_stocks

    def _parse_delisted(self) -> Dict[str, str]:
        """解析 pttab.dat（股票代码对照表，含退市股）。

        V16.4.1: 实测分隔符为逗号(样本 '0,000003,深金田A')——原用 "|" 恒解析失败,
        退市股映射从未生效; 与 _build_unified_name_map 同源同分隔符。
        """
        data = self.raw_files.get("pttab.dat", b"")
        if not data:
            return {}
        text = data.decode("gbk", errors="ignore")
        result: Dict[str, str] = {}
        for line in text.splitlines():
            parts = line.split(",")
            if len(parts) >= 3:
                code = parts[1].strip()
                name = parts[2].strip()
                if code:
                    result[code] = name
        return result

    # ── 数据新鲜度 ──

    def is_fresh(self, max_delay_days: int = 3) -> bool:
        """检查数据是否新鲜（延迟不超过 max_delay_days 个交易日）。"""
        if not self.date or max_delay_days < 0:
            return False
        try:
            data_date = datetime.strptime(self.date, "%Y%m%d").date()
            # 延迟按 A 股实际交易日计算；周末、节假日及调休补班周末不增加年龄。
            # 仅依赖 stock_calendar 的本地纯函数，避免在 get_zhb 下载路径形成循环。
            from stock_common.stock_calendar import trading_day_age

            delay = trading_day_age(data_date, datetime.now())
            return 0 <= delay <= max_delay_days
        except (TypeError, ValueError, NotImplementedError):
            return False

    # ── V17.3.1 ZHB 重排查落实: hqrule.dat 交易规则 ──
    @property
    def trading_rules(self) -> Dict[str, Any]:
        """交易规则 {KEY: VALUE}（涨跌停阈值/板块涨跌幅等，来自 hqrule.dat）。

        V17.3.1(2026-09-19) ZHB 深度重排查: 该文件此前完全未被项目读取。
        实测含 SHGTDayMax/SZGTDayMax(沪/深股通每日限额)、CYBZDRatio=0.20(创业板±20%)
        等规则，可替代/补充硬编码的涨跌停阈值，使项目读取动态化。
        """
        if self._trading_rules is None:
            self._trading_rules = self._parse_hqrule()
        return self._trading_rules

    def _parse_hqrule(self) -> Dict[str, Any]:
        """解析 hqrule.dat（INI 风格: [RULE] 段 + KEY=VALUE 行）。"""
        data = self.raw_files.get("hqrule.dat", b"")
        if not data:
            return {}
        rules: Dict[str, Any] = {}
        try:
            for line in data.decode("gbk", errors="ignore").splitlines():
                line = line.strip()
                if not line or line.startswith("[") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k, v = k.strip(), v.strip()
                try:
                    rules[k] = int(v)
                except ValueError:
                    try:
                        rules[k] = float(v)
                    except ValueError:
                        rules[k] = v
            _debug_log(f"_parse_hqrule: {len(rules)} rules")
        except Exception as _e:
            _debug_log(f"_parse_hqrule error: {_e}")
        return rules

    # ── V17.3.1 ZHB 深度重排查落实（2026-09-19）：此前未解析的 A 股相关文件 ──

    @property
    def index_names(self) -> Dict[str, str]:
        """跨市场指数代码→名称字典（来自 ilong.dat，907 条，含 A 股/港股/美股/板块指数）。

        V17.3.1(2026-09-19) ZHB 重排查落实: 项目此前无离线指数字典，本文件为**补充**。
        结构: 管道分隔 `市场|指数代码|?|名称[|说明]`，名称优先取第4字段，空则取第5字段。
        """
        if self._index_names is None:
            self._index_names = self._parse_ilong()
        return self._index_names

    def _parse_ilong(self) -> Dict[str, str]:
        """解析 ilong.dat，返回 {指数代码: 指数名称}。"""
        data = self.raw_files.get("ilong.dat", b"")
        if not data:
            return {}
        result: Dict[str, str] = {}
        try:
            for line in data.decode("gbk", errors="ignore").splitlines():
                parts = line.split("|")
                if len(parts) < 4:
                    continue
                code = parts[1].strip()
                if not code:
                    continue
                name = parts[3].strip() or (parts[4].strip() if len(parts) >= 5 else "")
                if name:
                    result[code] = name
            _debug_log(f"_parse_ilong: {len(result)} index names")
        except Exception as _e:
            _debug_log(f"_parse_ilong error: {_e}")
        return result

    @property
    def block_short_names(self) -> Dict[str, str]:
        """板块全称→简称映射（来自 tdxbk.cfg，58 条）。用于 spblock 板块展示富化。

        V17.3.1(2026-09-19) ZHB 重排查落实: 此前未解析。spblock.dat 仅含板块全称，
        本文件提供 简称↔全称 对照，零风险补充展示层。
        """
        if self._block_short_names is None:
            self._block_short_names = self._parse_tdxbk()
        return self._block_short_names

    def _parse_tdxbk(self) -> Dict[str, str]:
        """解析 tdxbk.cfg（管道分隔 `id|简称|全称|flag`），返回 {全称: 简称}。"""
        data = self.raw_files.get("tdxbk.cfg", b"")
        if not data:
            return {}
        result: Dict[str, str] = {}
        try:
            for line in data.decode("gbk", errors="ignore").splitlines():
                parts = line.split("|")
                if len(parts) >= 4:
                    short = parts[1].strip()
                    full = parts[2].strip()
                    if full and short:
                        result[full] = short
            _debug_log(f"_parse_tdxbk: {len(result)} block name maps")
        except Exception as _e:
            _debug_log(f"_parse_tdxbk error: {_e}")
        return result

    @property
    def bj_stock_metadata(self) -> Dict[str, Dict[str, Any]]:
        """北交所股票元数据（合并 addedcode_bj.cfg + tdxbjmore.cfg）。

        返回 {920代码: {old_code, name, status, list_date, category, flag}}。
        V17.3.1(2026-09-19) ZHB 重排查落实: tdxstat 全市场快照已含北交所 920 代码，
        本文件为**元数据补充**（老三板/新三板→北交所映射、切换状态、上市日、精选层分类）。
        """
        if self._bj_stock_metadata is None:
            self._bj_stock_metadata = self._parse_bj_metadata()
        return self._bj_stock_metadata

    def _parse_bj_metadata(self) -> Dict[str, Dict[str, Any]]:
        """解析 addedcode_bj.cfg（44|老代码|920代码|名称(已切换/已转板)|上市日）
        与 tdxbjmore.cfg（44|920代码|分类|名称|flag|），合并为 920 代码索引的元数据。"""
        result: Dict[str, Dict[str, Any]] = {}
        data1 = self.raw_files.get("addedcode_bj.cfg", b"")
        if data1:
            try:
                for line in data1.decode("gbk", errors="ignore").splitlines():
                    if "," in line and "|" not in line:  # 跳过首行汇总头
                        continue
                    parts = line.split("|")
                    if len(parts) < 5:
                        continue
                    old_code = parts[1].strip()
                    new_code = parts[2].strip()
                    name_field = parts[3].strip()
                    list_date = parts[4].strip()
                    status = ""
                    for s in ("已切换", "已转板"):
                        if s in name_field:
                            status = s
                            break
                    name = name_field.replace("(已切换)", "").replace("(已转板)", "").strip()
                    if new_code:
                        result.setdefault(new_code, {})
                        result[new_code].update(
                            {
                                "old_code": old_code,
                                "name": name,
                                "status": status,
                                "list_date": list_date,
                            }
                        )
                _debug_log(f"_parse_bj_metadata(addedcode_bj): {len(result)} entries")
            except Exception as _e:
                _debug_log(f"_parse_bj_metadata(addedcode_bj) error: {_e}")
        data2 = self.raw_files.get("tdxbjmore.cfg", b"")
        if data2:
            try:
                for line in data2.decode("gbk", errors="ignore").splitlines():
                    parts = line.split("|")
                    if len(parts) < 5:
                        continue
                    new_code = parts[1].strip()
                    category = parts[2].strip()
                    name = parts[3].strip()
                    flag = parts[4].strip()
                    if new_code:
                        entry = result.setdefault(new_code, {})
                        entry["category"] = category
                        entry.setdefault("name", name)
                        entry["flag"] = flag
                _debug_log(f"_parse_bj_metadata(tdxbjmore): merged, total {len(result)}")
            except Exception as _e:
                _debug_log(f"_parse_bj_metadata(tdxbjmore) error: {_e}")
        return result

    @property
    def concept_tree(self) -> Dict[str, Dict[str, Any]]:
        """题材概念分类树（来自 tend_std.cfg，100 组，每组若干概念）。

        返回 {组ID: {"parent": 父类名, "concepts": [概念名...]}}。
        V17.3.1(2026-09-19) ZHB 重排查落实: 此前未解析，提供概念→分类层级的离线字典，
        补充概念板块的层级展示。注意 tend_std 每组含 Num=N 标明真实概念数，
        其后 Name(N+1)..Name(2N) 为通达信冗余重复条目，已按 Num 截断。
        """
        if self._concept_tree is None:
            self._concept_tree = self._parse_tend_std()
        return self._concept_tree

    def _parse_tend_std(self) -> Dict[str, Dict[str, Any]]:
        """解析 tend_std.cfg 概念分类树。

        结构: [GROUPxx] 段 + Num=N(真实概念数) + Name01..NameN(概念) + ParentName=父类，
        其后 Name(N+1)..Name(2N) 与 Title/ItemAttribute 为冗余重复，按 Num 截断。
        返回 {组ID: {"parent": 父类名, "concepts": [概念名...]}}。
        """
        data = self.raw_files.get("tend_std.cfg", b"")
        if not data:
            return {}
        result: Dict[str, Dict[str, Any]] = {}
        current: Optional[str] = None
        cur_num = 0
        try:
            for line in data.decode("gbk", errors="ignore").splitlines():
                line = line.strip()
                if not line:
                    continue
                if line.startswith("[") and line.endswith("]"):
                    current = line[1:-1].strip()
                    result[current] = {"parent": "", "concepts": []}
                    cur_num = 0
                    continue
                if current is None:
                    continue
                if line.startswith("Num="):
                    try:
                        cur_num = int(line.split("=", 1)[1].strip())
                    except ValueError:
                        cur_num = 0
                    continue
                if line.startswith("ParentName="):
                    result[current]["parent"] = line.split("=", 1)[1].strip()
                    continue
                if line.startswith("Name") and "=" in line:
                    key, val = line.split("=", 1)
                    val = val.strip()
                    if not val:
                        continue
                    try:
                        idx = int(key[4:])
                    except ValueError:
                        idx = 0
                    if cur_num and idx > cur_num:
                        continue  # 冗余重复条目，跳过
                    result[current]["concepts"].append(val)
            _debug_log(f"_parse_tend_std: {len(result)} groups")
        except Exception as _e:
            _debug_log(f"_parse_tend_std error: {_e}")
        return result

    @property
    def pinyin_codes(self) -> Dict[str, str]:
        """股票拼音助记码→代码字典（来自 hspy.dat，22 条，格式 市场|代码|拼音码）。

        用于按拼音快速检索个股。V17.3.1(2026-09-19) ZHB 重排查落实:
        此前误判为沪深港通标的，实测为通达信拼音助记码（如 ZJGH→002839 张家港行、
        DSL→603233 大参林）。项目此前无拼音检索字典，本文件为**补充**（非冗余，
        现有 hsgt_flow/hsgt_macro_flow 仅含沪深港通资金流，非标的基础清单）。
        """
        if self._pinyin_codes is None:
            self._pinyin_codes = self._parse_hspy()
        return self._pinyin_codes

    def _parse_hspy(self) -> Dict[str, str]:
        """解析 hspy.dat（管道分隔 `市场|代码|拼音助记码`），返回 {拼音码: 代码}。"""
        data = self.raw_files.get("hspy.dat", b"")
        if not data:
            return {}
        result: Dict[str, str] = {}
        try:
            for line in data.decode("utf-8", errors="ignore").splitlines():
                parts = line.split("|")
                if len(parts) >= 3:
                    code = parts[1].strip()
                    py = parts[2].strip()
                    if code and py:
                        result[py] = code
            _debug_log(f"_parse_hspy: {len(result)} pinyin codes")
        except Exception as _e:
            _debug_log(f"_parse_hspy error: {_e}")
        return result


# ═══════════════════════════════════════


def _download_zhb_zip() -> Optional[bytes]:
    """从通达信服务器下载 zhb.zip 原始二进制数据。

    当前顺序：优先用 eltdx 下载并校验 ZIP；失败或 ZIP 无效时，逐台尝试
    easy_tdx 主机，再以 from_best_host 兜底。所有引擎失败时返回 None；
    mootdx/pytdx 已退出运行路径。
    """
    filename = "zhb.zip"

    # ── 首选: eltdx (Rust 内核 0x06B9 下载 ZHB, V17.3.1 P0 实施) ──
    try:
        from core.eltdx_adapter import download_eltdx_report_file

        _debug_log("zhb: trying eltdx download (0x06B9)")
        data = download_eltdx_report_file(filename)
        if data and len(data) > 0:
            try:
                with zipfile.ZipFile(io.BytesIO(data)):
                    pass
                _debug_log(f"zhb: eltdx downloaded {len(data)} bytes")
                return data
            except zipfile.BadZipFile:
                _debug_log("zhb: eltdx returned invalid zip, falling back to easy_tdx")
    except Exception as _e:
        _debug_log(f"zhb: eltdx download error: {_e}")

    # ── 兜底: easy_tdx（实测可用主机逐台尝试 + from_best_host 兜底）──
    try:
        from easy_tdx.client import TdxClient

        for ip, port in _ZHB_HOSTS[:3]:
            try:
                _debug_log(f"zhb: easy_tdx trying {ip}:{port}")
                c = TdxClient(host=ip, port=port, auto_reconnect=False)
                c.connect()
                try:
                    data = c.get_report_file(filename)
                finally:
                    try:
                        c.close()
                    except Exception:
                        pass
                if data and len(data) > 0:
                    try:
                        with zipfile.ZipFile(io.BytesIO(data)):
                            pass
                        _debug_log(f"zhb: easy_tdx downloaded {len(data)} bytes from {ip}")
                        return data
                    except zipfile.BadZipFile:
                        _debug_log(f"zhb: easy_tdx invalid zip from {ip}, trying next")
                        continue
            except Exception as e:
                _debug_log(f"zhb: easy_tdx error from {ip}: {e}")
                continue
        # easy_tdx 健康分选台兜底（52 候选服务器）
        try:
            _debug_log("zhb: easy_tdx from_best_host fallback")
            with TdxClient.from_best_host() as c:
                data = c.get_report_file(filename)
            if data and len(data) > 0:
                with zipfile.ZipFile(io.BytesIO(data)):
                    pass
                _debug_log(f"zhb: easy_tdx from_best_host downloaded {len(data)} bytes")
                return data
        except Exception as e:
            _debug_log(f"zhb: easy_tdx from_best_host error: {e}")
    except ImportError:
        _debug_log("zhb: easy_tdx not available")
    except Exception as e:
        _debug_log(f"zhb: easy_tdx download error: {e}")

    # V17.3.x: mootdx/pytdx 已退役（停止维护、且同样受 2026-09 静态握手空包影响）。
    # 仅剩 eltdx(主) + easy_tdx(兜底) 双引擎。
    _debug_log("zhb: 所有下载引擎均失败")
    return None


# ═══════════════════════════════════════
# 解析 zhb.zip
# ═══════════════════════════════════════


def _zhb_filename_data_date(filename: Optional[str]) -> str:
    """从缓存文件名 ``zhb_YYYYMMDD.zip`` 提取并校验数据日期。"""
    if not filename:
        return ""
    basename = os.path.basename(filename)
    if not basename.startswith("zhb_") or not basename.endswith(".zip"):
        return ""
    date_str = basename[4:-4]
    if len(date_str) != 8 or not date_str.isascii() or not date_str.isdigit():
        return ""
    try:
        datetime.strptime(date_str, "%Y%m%d")
    except ValueError:
        return ""
    return date_str


def _parse_zhb_data(data: bytes, *, filename: Optional[str] = None) -> Optional[ZhbData]:
    """解析 ZHB 包；本地命名缓存以文件名日期作为数据日期。"""
    try:
        zhb = ZhbData()
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            for fname in zf.namelist():
                zhb.raw_files[fname] = zf.read(fname)

        # 下载端返回的名称是通用 zhb.zip，首次缓存日期仍需从内容提取。
        # 已缓存文件名 zhb_YYYYMMDD.zip 是稳定的数据日期锚，优先使用该日期。
        source_date = ""
        stat_data = zhb.raw_files.get("tdxstat.cfg", b"")
        if stat_data:
            text = stat_data.decode("gbk", errors="ignore")
            first_line = text.splitlines()[0] if text.splitlines() else ""
            parts = first_line.split("|")
            if len(parts) >= 5:
                candidate_date = parts[4].strip()
                if (
                    len(candidate_date) == 8
                    and candidate_date.isascii()
                    and candidate_date.isdigit()
                ):
                    try:
                        datetime.strptime(candidate_date, "%Y%m%d")
                    except ValueError:
                        pass
                    else:
                        source_date = candidate_date

        filename_date = _zhb_filename_data_date(filename)
        if filename_date:
            zhb.date = filename_date
            if source_date and source_date != filename_date:
                _debug_log(
                    f"zhb: filename date {filename_date} differs from tdxstat date "
                    f"{source_date}; using filename date"
                )
        else:
            zhb.date = source_date
        if not zhb.date:
            _debug_log("zhb: rejected package without a valid filename or tdxstat.cfg data date")
            return None

        return zhb
    except Exception as e:
        _debug_log(f"zhb: parse error: {e}")
        return None


# ═══════════════════════════════════════
# 缓存管理
# ═══════════════════════════════════════


def _ensure_cache_dir() -> None:
    if not os.path.exists(_ZHB_CACHE_DIR):
        os.makedirs(_ZHB_CACHE_DIR, exist_ok=True)


def _get_cache_path(date_str: str) -> str:
    return os.path.join(_ZHB_CACHE_DIR, f"zhb_{date_str}.zip")


def read_local_zhb_stat_tables(
    day: date, *, with_valuation: bool = False
) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    """Read the two statistics tables from one exact-date cached package."""
    from scripts.capture_retention import MIN_CAPTURE_DATE

    if day < MIN_CAPTURE_DATE:
        return {}, {}
    key = day.strftime("%Y%m%d")
    archive = ZhbData()
    archive.date = key
    try:
        with zipfile.ZipFile(_get_cache_path(key)) as package:
            archive.raw_files["tdxstat2.cfg"] = package.read("tdxstat2.cfg")
            if with_valuation and "tdxstat.cfg" in package.namelist():
                archive.raw_files["tdxstat.cfg"] = package.read("tdxstat.cfg")
    except (OSError, KeyError, RuntimeError, zipfile.BadZipFile) as exc:
        _debug_log(f"zhb: cannot read local statistics for {key}: {type(exc).__name__}")
        return {}, {}
    return archive._parse_tdxstat(), archive._parse_tdxstat2()


def _save_to_cache(date_str: str, data: bytes) -> None:
    _ensure_cache_dir()
    tmp_path = _get_cache_path(date_str) + ".tmp"
    final_path = _get_cache_path(date_str)
    try:
        with open(tmp_path, "wb") as f:
            f.write(data)
        os.replace(tmp_path, final_path)
    except Exception as e:
        _debug_log(f"zhb: save cache failed: {e}")
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except Exception:
                pass


# ═══════════════════════════════════════
# 对外主接口
# ═══════════════════════════════════════

_ZH_B_DOWNLOAD_MARK = os.path.join(os.path.dirname(_ZHB_CACHE_DIR), "zhb", ".last_download")

# V17.3.1 节流重构: 令牌文件由"日历日"改为记录"服务端返回的包数据日期"(YYYYMMDD)。
# 抑制重下的判定由 blanket "今日是否已尝试" 改为: 今日已成功拉取 且 服务端返回包日期
# == 本地包日期(服务端确未前进) 才抑制; 但若本地落后于最近交易日(本地<最近交易日,
# 说明市场已有更新而服务端T+1新包尚未被我们拾取), 则仅冷却期内抑制, 期满后重新拉取,
# 以拾取当日中途发布的新包——修复原"今日已尝试"锁死到次日的缺陷。
_ZHB_REPROBE_COOLDOWN_SEC = 3 * 3600  # 落后时最多每3小时重探一次, 避免对陈旧服务端高频轰炸


def _zhb_last_server_date() -> str:
    """读取令牌文件: 上次成功下载时服务端返回的包数据日期(YYYYMMDD); 无/非法则返回空串。

    校验 8 位纯数字, 使旧版遗留的"日历日"标记(如 20260919)被安全忽略,
    触发一次重新拉取后自愈为真实服务端数据日期。
    """
    try:
        if os.path.exists(_ZH_B_DOWNLOAD_MARK):
            _mark = open(_ZH_B_DOWNLOAD_MARK, encoding="utf-8").read().strip()
            if len(_mark) == 8 and _mark.isdigit():
                return _mark
    except Exception:
        pass
    return ""


def _zhb_last_tried_ts() -> float:
    """上次成功下载的时间戳(用于冷却判定)。"""
    try:
        if os.path.exists(_ZH_B_DOWNLOAD_MARK):
            return os.path.getmtime(_ZH_B_DOWNLOAD_MARK)
    except Exception:
        pass
    return 0.0


def _zhb_mark_server_date(server_date: str) -> None:
    """写入令牌文件: 记录本次成功下载时服务端返回的包数据日期。"""
    try:
        with open(_ZH_B_DOWNLOAD_MARK, "w", encoding="utf-8") as f:
            f.write(server_date or "")
    except Exception:
        pass


def _zhb_needs_download(local_date: str, zhb_local=None) -> bool:
    """V17.3.1 节流重构: 仅当"今日已拉取 且 服务端返回日期==本地日期"才抑制重下,
    而非 blanket 每日一次; 落后于最近交易日时引入重探冷却, 使同日新包可被拾取。

    修复 V16.4.0"本地 zip 优先"不检查日期的缺陷(本地有任何旧包就永不下新包)。
    拿不准时保守返回 True(触发下载, 下载失败自然回落本地缓存, 无害)。

    关键判定:
      1. 本地已与最近交易日持平(local>=最近交易日) 且 服务端返回日期==本地 → 抑制(服务端确未更新)。
      2. 本地落后于最近交易日 且 服务端返回日期==本地(陈旧服务端尚未发布新包) →
         冷却期内抑制, 期满(_ZHB_REPROBE_COOLDOWN_SEC)后返回 True 重新拉取, 拾取同日新包。
      3. 其他(未拉取过 / 服务端日期!=本地) → 走本地<最近交易日 判定。

    递归修复沿用 V16.4.1: 使用本地包自身节假日表(zhb_local.holidays)计算最近交易日,
    零外部依赖、零递归。
    """
    _behind = True
    try:
        from datetime import date as _date, timedelta as _td

        _local = _date(int(local_date[:4]), int(local_date[4:6]), int(local_date[6:8]))
        _holidays = set(zhb_local.holidays) if zhb_local is not None else set()
        _candidate = _date.today()
        for _ in range(30):
            if _candidate.weekday() <= 4 and _candidate.strftime("%Y%m%d") not in _holidays:
                break
            _candidate -= _td(days=1)
        _behind = _local < _candidate
    except Exception:
        _behind = True  # 兜底: 拿不准就允许下载

    _last = _zhb_last_server_date()
    if _last and _last == local_date:
        # 服务端返回日期==本地 → 服务端确未前进(尚未发布新包)
        if not _behind:
            return False  # 已与最近交易日持平且服务端未更新: 抑制重下
        # 落后于最近交易日: 冷却期内抑制, 期满重探以拾取同日新包
        import time as _t

        if (_t.time() - _zhb_last_tried_ts()) < _ZHB_REPROBE_COOLDOWN_SEC:
            return False
        return True

    return _behind


def get_zhb() -> Optional[ZhbData]:
    """获取 zhb 数据（带缓存）。

    优先内存缓存 → 文件缓存(仅当日新鲜) → 在线下载
    下载失败返回 None（调用方需降级处理）。

    V16.4.1: 文件缓存分支增加日期新鲜度检查——本地包缺最近交易日时
    继续走下载分支(原 V16.4.0 本地优先不检查日期,永不更新)。

    V10.0 新增：
        - 进程安全文件锁（防止多进程同时下载）
        - 磁盘空间保护（空间不足时只读取已有缓存）
    """
    global _zhb_memory_cache

    # 内存缓存命中
    with _zhb_cache_lock:
        if _zhb_memory_cache is not None:
            return _zhb_memory_cache

    # 检查磁盘空间
    can_write_cache = _check_disk_space()
    if not can_write_cache:
        _debug_log("zhb: disk space unavailable; loading existing cache only")

    # V16.4.0: 本地最新 zip 优先（启动 24s→秒开）——下载降为"本地无/过期"兜底
    # V16.4.1: 加日期新鲜度检查(_zhb_needs_download),过期则走下载分支
    try:
        _ensure_cache_dir()
        _cached = sorted(
            [f for f in os.listdir(_ZHB_CACHE_DIR) if f.endswith(".zip")],
            reverse=True,
        )
        if _cached:
            try:
                cached_path = os.path.join(_ZHB_CACHE_DIR, _cached[0])
                _zhb_local = _parse_zhb_data(open(cached_path, "rb").read(), filename=_cached[0])
                if _zhb_local and not _zhb_needs_download(_zhb_local.date, _zhb_local):
                    with _zhb_cache_lock:
                        _zhb_memory_cache = _zhb_local
                    return _zhb_local
            except Exception:
                pass
    except Exception:
        pass

    # 获取文件锁（进程安全）
    if not can_write_cache:
        pass  # Fall through to the cached archive without downloading.
    elif not _acquire_file_lock(timeout=30.0):
        _debug_log("zhb: failed to acquire file lock, loading from cache")
    else:
        try:
            # 尝试从服务器下载（拿到的数据日期可能是昨天或更早）
            # L4: _download_zhb_zip 内部已处理网络错误，但未预期异常（如 MemoryError）
            # 会冒泡到调用方——外层捕获后降级到缓存路径
            try:
                data = _download_zhb_zip()
            except Exception as _e:
                _debug_log(f"zhb: download unexpected error: {_e}")
                data = None

            if data:
                zhb = _parse_zhb_data(data)
                if zhb:
                    _save_to_cache(zhb.date, data)
                    # V17.3.1 节流重构: 仅"下载+解析成功"才记录服务端返回的数据日期(令牌文件)——
                    # 失败不记录,当天后续运行可重试(实测下载主机间歇性失败,
                    # 失败即记录会让当天一直吃旧包); 记录的是数据日期而非日历日,
                    # 配合 _zhb_needs_download 实现"服务端==本地才抑制 + 落后重探冷却"
                    _zhb_mark_server_date(zhb.date)
                    with _zhb_cache_lock:
                        _zhb_memory_cache = zhb
                    return zhb
        finally:
            _release_file_lock()

    # 下载失败，尝试加载最新的缓存文件
    _ensure_cache_dir()
    try:
        cached_files = sorted(
            [f for f in os.listdir(_ZHB_CACHE_DIR) if f.endswith(".zip")],
            reverse=True,
        )
        for fname in cached_files[:3]:  # 试最近的3个
            fpath = os.path.join(_ZHB_CACHE_DIR, fname)
            try:
                with open(fpath, "rb") as f:
                    data = f.read()
                zhb = _parse_zhb_data(data, filename=fname)
                if zhb:
                    _debug_log(f"zhb: using cached {fname}")
                    with _zhb_cache_lock:
                        _zhb_memory_cache = zhb
                    return zhb
            except Exception:
                continue
    except Exception as e:
        _debug_log(f"zhb: load cache fallback failed: {e}")

    return None


def invalidate_cache() -> None:
    """强制失效内存缓存，下次调用重新下载/读取。"""
    global _zhb_memory_cache
    with _zhb_cache_lock:
        _zhb_memory_cache = None


# ═══════════════════════════════════════
# 便捷函数
# ═══════════════════════════════════════


def get_sp_block(name: str) -> List[str]:
    """获取大板块成分股列表（便捷函数）。"""
    zhb = get_zhb()
    if zhb is None:
        return []
    return zhb.get_sp_block(name)


def list_sp_blocks() -> List[tuple]:
    """列出所有大板块（便捷函数）。"""
    zhb = get_zhb()
    if zhb is None:
        return []
    return zhb.list_sp_blocks()


def get_sw_industries() -> Dict[str, str]:
    """获取申万行业列表 {代码: 名称}（便捷函数）。"""
    zhb = get_zhb()
    if zhb is None:
        return {}
    return zhb.sw_industries


def get_industry_map() -> Dict[str, str]:
    """获取行业代码→名称映射（便捷函数）。"""
    zhb = get_zhb()
    if zhb is None:
        return {}
    return zhb.industry_map


def is_industry_code(ic: str) -> bool:
    """V16.2.16: 判断 ZHB 板块代码是否为**行业**（vs 概念/风格/地域）。

    实测 tdxstat2 Col[13] 大量为风格/概念（微盘股 880823/近已解禁 880898/一带一路 880594…），
    只有以下段是行业：
      8803xx/8804xx = 通达信自建行业（880301 煤炭 / 880400 医药 / 880492 元器件）
      881xxx       = 通达信收录的申万版行业（881001 煤炭 / 881218 汽车零部件）
    8800-8802(轮动/地域)、8805-8809(概念/风格) 均非行业。
    """
    if not ic or not isinstance(ic, str) or len(ic) != 6 or not ic.isdigit():
        return False
    return ic.startswith(("8803", "8804", "881"))


# ═══════════════════════════════════════
# 阶段二：B级数据便捷函数
# ═══════════════════════════════════════


def market_stat_snapshot(codes: Optional[List[str]] = None) -> Dict[str, Dict[str, Any]]:
    """全市场（或指定股票）统计快照（tdxstat）。

    Args:
        codes: 股票代码列表，None 表示全市场

    Returns:
        {code: {change_pct, streak_days, pe_ttm, pe_lyr, dividend_yield,
                change_pct_1d, change_pct_2d, change_5d, change_10d, change_20d,
                change_30d, change_60d, change_ytd, cash_reserve_wan, employee_count, ...}}
    """
    zhb = get_zhb()
    if zhb is None:
        return {}
    if codes is None:
        return zhb.stock_stats
    return {c: zhb.stock_stats[c] for c in codes if c in zhb.stock_stats}


def market_stat2_snapshot(codes: Optional[List[str]] = None) -> Dict[str, Dict[str, Any]]:
    """全市场（或指定股票）资金流向+板块归属快照（tdxstat2）。

    Args:
        codes: 股票代码列表，None 表示全市场

    Returns:
        {code: {amount, amount_1d, amount_2d, industry_code, ipo_price,
                high_52w, low_52w, ...}}
    """
    zhb = get_zhb()
    if zhb is None:
        return {}
    if codes is None:
        return zhb.stock_stats2
    return {c: zhb.stock_stats2[c] for c in codes if c in zhb.stock_stats2}


def full_market_snapshot(codes: Optional[List[str]] = None) -> Dict[str, Dict[str, Any]]:
    """全市场合并快照（tdxstat + tdxstat2 合并）。

    Args:
        codes: 股票代码列表，None 表示全市场

    Returns:
        {code: {change_pct, pe_ttm, pe_lyr, amount, industry_code, high_52w, ...}}
    """
    s1 = market_stat_snapshot(codes)
    s2 = market_stat2_snapshot(codes)
    result: Dict[str, Dict[str, Any]] = {}
    for code, stat1 in s1.items():
        merged = dict(stat1)
        if code in s2:
            merged.update(s2[code])
        result[code] = merged
    for code, stat2 in s2.items():
        if code not in result:
            result[code] = dict(stat2)
    return result


def get_stock_stat(code: str) -> Optional[Dict[str, Any]]:
    """获取指定股票的统计快照（便捷函数）。"""
    zhb = get_zhb()
    if zhb is None:
        return None
    return zhb.get_stock_stat(code)


def get_stock_stat2(code: str) -> Optional[Dict[str, Any]]:
    """获取指定股票的成交额、统计指标、52周高低价和关联板块代码。"""
    zhb = get_zhb()
    if zhb is None:
        return None
    return zhb.get_stock_stat2(code)


def get_industry_code(code: str) -> str:
    """获取股票的行业板块代码（便捷函数）。"""
    zhb = get_zhb()
    if zhb is None:
        return ""
    return zhb.get_industry_code(code)


def get_high_52w(code: str) -> Optional[float]:
    """获取52周最高价。"""
    zhb = get_zhb()
    if zhb is None:
        return None
    s2 = zhb.get_stock_stat2(code)
    return s2.get("high_52w") if s2 else None


def get_low_52w(code: str) -> Optional[float]:
    """获取52周最低价。"""
    zhb = get_zhb()
    if zhb is None:
        return None
    s2 = zhb.get_stock_stat2(code)
    return s2.get("low_52w") if s2 else None


def get_dividend_yield(code: str) -> Optional[float]:
    """获取股息率(%)。"""
    zhb = get_zhb()
    if zhb is None:
        return None
    s = zhb.get_stock_stat(code)
    return s.get("dividend_yield") if s else None


def get_streak_days(code: str) -> Optional[int]:
    """获取连涨连跌天数（正=连涨，负=连跌）。"""
    zhb = get_zhb()
    if zhb is None:
        return None
    s = zhb.get_stock_stat(code)
    return s.get("streak_days") if s else None


def get_change_ytd(code: str) -> Optional[float]:
    """获取年初至今涨跌幅(%)。"""
    zhb = get_zhb()
    if zhb is None:
        return None
    s = zhb.get_stock_stat(code)
    return s.get("change_ytd") if s else None


def get_amount_wan(code: str) -> Optional[float]:
    """获取今日成交额(万元)。"""
    zhb = get_zhb()
    if zhb is None:
        return None
    s2 = zhb.get_stock_stat2(code)
    return s2.get("amount") if s2 else None


def get_main_net_buy(code: str) -> Optional[Dict[str, Any]]:
    """获取 ZHB 统计文件中的开盘集合竞价数据（保留历史兼容键名）。

    返回键名 ``main_net_buy_*`` 是历史遗留名；ZHB 对应值实际为竞价量/额，
    不能解释为主力净买入量/主力净流入额。真实资金流向由统一层另行取数。

    Args:
        code: 股票代码

    Returns:
        {
            "main_net_buy_hands": float,       # T日开盘集合竞价成交量(手)
            "main_net_buy_hands_1d": float,    # 前一交易日开盘集合竞价成交量(手)
            "main_net_buy_amount": float,      # T日开盘集合竞价成交额(万元)
            "main_net_buy_amount_1d": float,   # 前一交易日开盘集合竞价成交额(万元)
        }
        None if zhb不可用
    """
    zhb = get_zhb()
    if zhb is None:
        return None
    s2 = zhb.get_stock_stat2(code)
    if s2 is None:
        return None
    return {
        "main_net_buy_hands": s2.get("main_net_buy_hands"),
        "main_net_buy_hands_1d": s2.get("main_net_buy_hands_1d"),
        "main_net_buy_amount": s2.get("main_net_buy_amount"),
        "main_net_buy_amount_1d": s2.get("main_net_buy_amount_1d"),
    }


def is_data_fresh(max_delay_days: int = 3) -> bool:
    """检查zhb数据是否新鲜。"""
    zhb = get_zhb()
    if zhb is None:
        return False
    return zhb.is_fresh(max_delay_days)


# ═══════════════════════════════════════
# 阶段三：辅助数据便捷函数
# ═══════════════════════════════════════


def get_tip_info(code: str) -> Optional[Dict[str, Any]]:
    """获取指定股票的财报日历与股东持股变动信息（便捷函数）。"""
    zhb = get_zhb()
    if zhb is None:
        return None
    return zhb.get_tip_info(code)


def get_ipo_list() -> List[Dict[str, Any]]:
    """获取新股申购日历（便捷函数）。"""
    zhb = get_zhb()
    if zhb is None:
        return []
    return zhb.ipo_list


def get_ah_stocks() -> List[Dict[str, str]]:
    """获取A+H股列表（便捷函数）。"""
    zhb = get_zhb()
    if zhb is None:
        return []
    return zhb.ah_stocks


def get_broker_name(broker_id: str) -> str:
    """获取券商简称（便捷函数）。"""
    zhb = get_zhb()
    if zhb is None:
        return broker_id
    return zhb.get_broker_name(broker_id)


# ═══════════════════════════════════════
# V10.0 新增便捷函数
# ═══════════════════════════════════════


def get_holidays() -> List[str]:
    """获取节假日列表（1991-2030，便捷函数）。

    返回格式为 YYYYMMDD 字符串列表。
    注意：仅作参考，主用 stock_calendar 模块。
    """
    zhb = get_zhb()
    if zhb is None:
        return []
    return zhb.holidays


def get_csrc_industries() -> Dict[str, str]:
    """获取证监会行业分类 {代码: 名称}（便捷函数）。

    共3703个行业分类，涵盖A-S门类。
    """
    zhb = get_zhb()
    if zhb is None:
        return {}
    return zhb.csrc_industries


def get_adr_stocks() -> List[Dict[str, str]]:
    """获取中概股ADR列表（便捷函数）。

    返回: [{'a_code': A股代码, 'a_name': A股名称, 'adr_code': ADR代码, 'adr_name': ADR名称}, ...]
    """
    zhb = get_zhb()
    if zhb is None:
        return []
    return zhb.adr_stocks


def get_convertible_bonds() -> List[Dict[str, Any]]:
    """获取可转债列表（便捷函数）。"""
    zhb = get_zhb()
    if zhb is None:
        return []
    return zhb.convertible_bonds


def get_delisted_stocks() -> Dict[str, str]:
    """获取退市股票代码→名称映射（便捷函数）。"""
    zhb = get_zhb()
    if zhb is None:
        return {}
    return zhb.delisted_stocks


# ═══════════════════════════════════════
# V10.0 智能日期筛选
# ═══════════════════════════════════════


# ═══════════════════════════════════════════════════════════════
# V14.2 新增便捷函数 - 6 个新 ZHB 数据集
# ═══════════════════════════════════════════════════════════════

# ── V17.3.3 持久化名称缓存（降网主线）──
# 数据来源：通达信 ZHB 离线字典（每日更新，最高优先）+ stock_cache 磁盘持久化
# （网络取到的正确名写回，后续免重复联网）。
_NAME_PERSIST_CATEGORY = "stock_name_persist"
_NAME_PERSIST_TTL = 180 * 86400  # 名称长寿命，180 天自然刷新


def _lookup_name_persist(code: str) -> Optional[str]:
    """查持久化名称缓存（stock_cache SQLite，跨进程）。零网络。"""
    try:
        from core.stock_cache import get_cache

        return get_cache(_NAME_PERSIST_CATEGORY, "name", code)
    except Exception:
        return None


def normalize_persistent_name(raw: str) -> str:
    """归一化为「持久主体名」：保留 ST/*ST 风险标记，剥离单日装饰前缀(N/C/XD/XR/DR/S)。

    V17.3.3(2026-09-19) 降网缓存关键修正：网络实时名常带临时前缀（如除息日
    'XD贵州茅台'、上市首日 'N新洁能'），若原样缓存会污染 180 天。
    依据 stock_common.sc_utils.parse_stock_name 的权威约定——名称主体永久不变、
    ST/*ST 为持久风险信号不可忽略、N/C/XD/XR/DR/S 为临时前缀须剥离。
    用于缓存写回与来源标签比对，确保缓存名稳定且不含单日噪声。
    """
    s = (raw or "").strip()
    if not s:
        return ""
    st_prefix = ""
    if s.startswith("*ST"):
        st_prefix = "*ST"
        s = s[3:]
    elif s.startswith("ST"):
        st_prefix = "ST"
        s = s[2:]
    # 临时前缀：长前缀优先（XD/XR/DR > N/C/S），仅当其后仍有正文
    for pfx in ("XD", "XR", "DR", "N", "C", "S"):
        if s.startswith(pfx) and len(s) > len(pfx):
            s = s[len(pfx) :]
            break
    s = s.strip()
    return (st_prefix + s) if st_prefix else s


_ZHB_NAME_MEMBERS = (
    "profile.dat",
    "relation.dat",
    "othersg.cfg",
    "xgsg.cfg",
    "tdxbjmore.cfg",
    "addedcode_bj.cfg",
    "pttab.dat",
    "tdxpkmore.cfg",
)


@lru_cache(maxsize=3)
def _read_local_zhb_names(path: str, identity: tuple[int, ...]) -> Optional[Dict[str, str]]:
    """Parse only the name sources, once per unchanged archive."""
    archive = ZhbData()
    try:
        with zipfile.ZipFile(path) as package:
            members = set(package.namelist())
            for name in _ZHB_NAME_MEMBERS:
                if name in members:
                    archive.raw_files[name] = package.read(name)
    except (OSError, EOFError, RuntimeError, NotImplementedError, zipfile.BadZipFile, zlib.error):
        return None
    return archive.stock_name_map


def get_stock_name_from_zhb_offline_only(code: str) -> Optional[str]:
    """Look up a name in retained memory/archives without the refresh path."""
    from scripts.capture_retention import MIN_CAPTURE_DATE

    floor = MIN_CAPTURE_DATE.strftime("%Y%m%d")
    with _zhb_cache_lock:
        memory = _zhb_memory_cache
    if memory is not None and memory.date >= floor:
        return memory.get_stock_name(code)

    try:
        filenames = sorted(os.listdir(_ZHB_CACHE_DIR), reverse=True)
    except OSError:
        return None

    attempts = 0
    for filename in filenames:
        if _zhb_filename_data_date(filename) < floor:
            continue
        path = os.path.join(_ZHB_CACHE_DIR, filename)
        try:
            st = os.stat(path)
        except OSError:
            continue
        if not stat.S_ISREG(st.st_mode):
            continue
        identity = (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns)
        names = _read_local_zhb_names(path, identity)
        if names is not None:
            return names.get(code)
        attempts += 1
        if attempts >= 3:  # Same bounded fallback as get_zhb().
            break
    return None


def cache_stock_name_from_network(code: str, name: str) -> None:
    """网络取到正确名后写回持久化缓存（仅补充 ZHB 离线缺失部分）。

    V17.3.3(2026-09-19) 降网主线：盘中/盘后联网取到的 name，写回磁盘缓存，
    使盘前/T+1/重复查询直接命中本地，避免重复联网。
    ZHB 离线已有该名的，永远用 ZHB（每日最新），不写缓存避免冗余/旧名残留。
    """
    if not name:
        return
    # 守卫：ZHB 离线已有 → 跳过（用 ZHB 即可，含缓存已命中情形）
    if get_stock_name_from_zhb_offline_only(code):
        return
    # 归一化：剥离分红/次新等单日装饰前缀，保留 ST/*ST；避免污染缓存
    persist = normalize_persistent_name(name)
    if not persist:
        return
    try:
        from core.stock_cache import set_cache

        set_cache(_NAME_PERSIST_CATEGORY, "name", persist, _NAME_PERSIST_TTL, code)
    except Exception:
        pass


def get_stock_name_from_zhb(code: str) -> Optional[str]:
    """从 ZHB 获取股票简称（V14.2 新增，替代东财 HTTP code_to_name）。

    零网络优先链（V17.3.3 增强）：ZHB 离线合并字典（每日更新，最高优先）
        → 持久化磁盘缓存（网络取到的名写回，跨进程）。
    都不命中返回 None（上层走实时行情网络兜底）。所有调用方
    （data_provider/tdx_client）自动受益。

    Args:
        code: 6位股票代码

    Returns:
        股票简称（中文），无数据时返回 None
    """
    # 1. ZHB 离线合并字典（最高优先，每日更新）
    offline = get_stock_name_from_zhb_offline_only(code)
    if offline:
        return offline
    # 2. 持久化磁盘缓存（网络取到的名写回，跨进程）
    return _lookup_name_persist(code)


def get_stock_concepts_from_zhb(code: str) -> List[str]:
    """获取股票所属 ZHB 概念/产业链节点（V14.2 新增）。

    Args:
        code: 6位股票代码

    Returns:
        概念名称列表（无数据时返回空列表）
    """
    zhb = get_zhb()
    if zhb is None:
        return []
    return zhb.get_stock_concepts(code)


def get_zhb_official_holidays() -> List[str]:
    """获取 ZHB neednote.dat 官方休市日列表（V14.2 新增）。

    返回格式: ["20260101", "20260218", ...]（YYYYMMDD 字符串）
    用作 stock_calendar.holidays 字典的补充，覆盖未来日期。
    """
    zhb = get_zhb()
    if zhb is None:
        return []
    return zhb.neednote_holidays


def get_zhb_official_jyweek() -> List[str]:
    """获取 ZHB neednote.dat 官方调休补班日列表（V14.2 新增）。

    返回格式: ["20260131", "20260214", ...]（YYYYMMDD 字符串）
    用作 stock_calendar.workdays 字典的补充。
    """
    zhb = get_zhb()
    if zhb is None:
        return []
    return zhb.neednote_jyweek


def get_special_tags_from_zhb() -> Dict[str, List[str]]:
    """获取 ZHB 特别标签（红筹/AH/概念 等，V14.2 新增）。

    返回: {标签名: [股票代码列表]}
    """
    zhb = get_zhb()
    if zhb is None:
        return {}
    return zhb.special_tags


# ═══════════════════════════════════════
# V17.3.1 ZHB 深度重排查落实（2026-09-19）：新增文件访问入口
# ═══════════════════════════════════════


def get_index_names_from_zhb() -> Dict[str, str]:
    """获取跨市场指数代码→名称字典（ilong.dat）。"""
    zhb = get_zhb()
    if zhb is None:
        return {}
    return zhb.index_names


def get_block_short_names_from_zhb() -> Dict[str, str]:
    """获取板块全称→简称映射（tdxbk.cfg）。"""
    zhb = get_zhb()
    if zhb is None:
        return {}
    return zhb.block_short_names


def get_bj_stock_metadata_from_zhb() -> Dict[str, Dict[str, Any]]:
    """获取北交所股票元数据（addedcode_bj.cfg + tdxbjmore.cfg 合并）。"""
    zhb = get_zhb()
    if zhb is None:
        return {}
    return zhb.bj_stock_metadata


def get_concept_tree_from_zhb() -> Dict[str, Dict[str, Any]]:
    """获取题材概念分类树（tend_std.cfg），返回 {组ID: {"parent": 父类, "concepts": [...]}}。"""
    zhb = get_zhb()
    if zhb is None:
        return {}
    return zhb.concept_tree


def get_pinyin_codes_from_zhb() -> Dict[str, str]:
    """获取股票拼音助记码→代码字典（hspy.dat）。"""
    zhb = get_zhb()
    if zhb is None:
        return {}
    return zhb.pinyin_codes
