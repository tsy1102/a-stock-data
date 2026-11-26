# -*- coding: utf-8 -*-
"""tests/core/test_core_blob_cache.py — V17.0.15 通用对象磁盘缓存

审查背景（Request H：统一层 / 缓存层复核）：
  `em_get`（sc_network.py）只有**令牌桶限流 + 熔断**，**没有任何数据缓存**。
  V17.0.14 把 CYQ 接到东财 push2 kline 后，全仓扫描时 sht/med/lng 各调一次
  `get_cyq_distribution` → **3N 次东财请求**；而 push2 系是**连接级风控**
  （RemoteDisconnected 可能是 Push2 IP 限流信号，冷却按当前共享保护策略执行），会影响同族行情接口。

  故 V17.0.15 在 sc_kline_cache 增加一对类型无关的 `get_cached_blob` /
  `set_cached_blob`（复用交易日过期 / LRU 500MB / 原子写 / 锁），CYQ 走这对接口。

本文件验证**缓存层机制本身**（不依赖网络）：
  1. 往返一致性（内建标量和容器）
  2. 命名空间隔离（CYQ 与 D 不串）
  3. TTL 过期失效
  4. 损坏文件 → None（不抛异常，调用方回退网络）
  5. 写入失败静默（不可 pickle 对象不阻塞主流程）
  6. 原子写（不残留 .pkl.tmp）
"""

from __future__ import annotations

import os
import pickle
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from stock_common import sc_kline_cache as kc


def _write_pickle_marker(marker_path: str) -> None:
    """Test-only pickle reducer target; unsafe unpickling would create a marker."""
    Path(marker_path).write_text("executed", encoding="utf-8")


class _ExecutablePayload:
    def __init__(self, marker_path: str) -> None:
        self.marker_path = marker_path

    def __reduce__(self):
        return _write_pickle_marker, (self.marker_path,)


class _TempBlobCache(unittest.TestCase):
    """把缓存目录临时指向 tmp_path，避免污染真实 cache/kline/。

    注意：`_cache_path` 每次调用都会走 `_get_cache_dir()`，因此 patch
    `_get_cache_dir` 即可整体重定向，无需改模块常量。
    """

    def setUp(self):
        import tempfile
        from unittest.mock import patch

        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp_dir = self._tmp.name
        _patcher = patch.object(
            kc, "_get_cache_dir", lambda: __import__("pathlib").Path(self.tmp_dir)
        )
        _patcher.start()
        self.addCleanup(_patcher.stop)


class TestBlobRoundTrip(_TempBlobCache):
    """1. 任意可 pickle 对象的往返一致性。"""

    def test_dict_roundtrip(self):
        payload = {
            "benefit_pct": 62.5,
            "avg_cost": 11.83,
            "cost_90_low": 9.1,
            "cost_90_high": 14.7,
            "concentration_90": 0.235,
            "source": "eastmoney_kline_f61",
        }
        self.assertIsNone(kc.get_cached_blob("CYQ", "600519", 240))
        kc.set_cached_blob("CYQ", "600519", 240, payload)
        self.assertEqual(kc.get_cached_blob("CYQ", "600519", 240), payload)

    def test_list_and_scalar_roundtrip(self):
        kc.set_cached_blob("PAT", "000001", 60, ["bullish_engulfing", "hammer"])
        self.assertEqual(kc.get_cached_blob("PAT", "000001", 60), ["bullish_engulfing", "hammer"])
        kc.set_cached_blob("SCALAR", "000002", 1, 3.14159)
        self.assertEqual(kc.get_cached_blob("SCALAR", "000002", 1), 3.14159)

    def test_miss_returns_none(self):
        self.assertIsNone(kc.get_cached_blob("CYQ", "999999", 240))


class TestBlobNamespaceIsolation(_TempBlobCache):
    """2. 命名空间隔离：CYQ / D / PAT 互不串数据。"""

    def test_namespaces_do_not_collide(self):
        kc.set_cached_blob("CYQ", "600519", 240, {"kind": "cyq"})
        kc.set_cached_blob("D", "600519", 240, {"kind": "kline"})
        kc.set_cached_blob("PAT", "600519", 240, {"kind": "pattern"})
        self.assertEqual(kc.get_cached_blob("CYQ", "600519", 240), {"kind": "cyq"})
        self.assertEqual(kc.get_cached_blob("D", "600519", 240), {"kind": "kline"})
        self.assertEqual(kc.get_cached_blob("PAT", "600519", 240), {"kind": "pattern"})

    def test_count_param_is_part_of_key(self):
        kc.set_cached_blob("CYQ", "600519", 120, {"days": 120})
        kc.set_cached_blob("CYQ", "600519", 240, {"days": 240})
        self.assertEqual(kc.get_cached_blob("CYQ", "600519", 120), {"days": 120})
        self.assertEqual(kc.get_cached_blob("CYQ", "600519", 240), {"days": 240})

    def test_blob_does_not_pollute_kline_namespace(self):
        """get_cached_kline 与 get_cached_blob 共用目录但按 (period,code,count) 区分。"""
        kc.set_cached_blob("CYQ", "000651", 240, {"kind": "cyq"})
        # 同一 code/count 但 period="D" 的 K 线槽位应仍为空
        self.assertIsNone(kc.get_cached_kline("D", "000651", 240))


class TestKlineCacheShape(_TempBlobCache):
    """K 线入口拒绝与 (keys, rows) 契约不符的缓存对象。"""

    def test_invalid_payload_shape_returns_none(self):
        path = kc._cache_path("D", "000652", 240)
        with path.open("wb") as cache_file:
            pickle.dump({"kind": "not-kline"}, cache_file)
        self.assertIsNone(kc.get_cached_kline("D", "000652", 240))


class TestBlobTTL(_TempBlobCache):
    """3. 按交易日绝对过期时间失效，并保留休市期间有效项。"""

    def test_expired_entry_returns_none_and_is_deleted(self):
        from unittest.mock import patch

        now = 1_000_000.0
        with (
            patch.object(kc.time, "time", return_value=now),
            patch.object(kc, "_cache_expiry", return_value=now + 10),
        ):
            kc.set_cached_blob("CYQ", "600036", 240, {"v": 1})
        p = kc._cache_path("CYQ", "600036", 240)
        self.assertTrue(p.exists())
        with patch.object(kc.time, "time", return_value=now + 11):
            self.assertIsNone(kc.get_cached_blob("CYQ", "600036", 240))
        self.assertFalse(p.exists(), "过期文件应被主动删除，而不是留在盘上占 LRU 额度")

    def test_clear_expired_keeps_valid_long_weekend_entry(self):
        from unittest.mock import patch

        written_at = 1_000_000.0
        now = written_at + (3 * 86400)
        expiry = written_at + (4 * 86400)
        with (
            patch.object(kc.time, "time", return_value=written_at),
            patch.object(kc, "_cache_expiry", return_value=expiry),
        ):
            kc.set_cached_blob("CYQ", "600036", 240, {"v": 1})
        path = kc._cache_path("CYQ", "600036", 240)
        os.utime(path, (written_at, written_at))

        with patch.object(kc.time, "time", return_value=now):
            self.assertEqual(kc.clear_expired(), 0)
            self.assertEqual(kc.get_cached_blob("CYQ", "600036", 240), {"v": 1})
        self.assertTrue(path.exists())

    def test_clear_expired_removes_entry_after_market_expiry(self):
        from unittest.mock import patch

        written_at = 1_000_000.0
        now = written_at + kc.CACHE_TTL_SECONDS + 30
        with (
            patch.object(kc.time, "time", return_value=written_at),
            patch.object(kc, "_cache_expiry", return_value=written_at + 10),
        ):
            kc.set_cached_blob("CYQ", "600036", 240, {"v": 1})
        path = kc._cache_path("CYQ", "600036", 240)
        os.utime(path, (written_at, written_at))

        with patch.object(kc.time, "time", return_value=now):
            self.assertEqual(kc.clear_expired(), 1)
        self.assertFalse(path.exists())

    def test_fresh_entry_survives(self):
        kc.set_cached_blob("CYQ", "600036", 240, {"v": 1})
        self.assertEqual(kc.get_cached_blob("CYQ", "600036", 240), {"v": 1})

    def test_schema_version_is_in_filename(self):
        """V16.2: 键含 schema 版本——升级后旧结构缓存自动失效而非静默复用。"""
        from pathlib import Path

        kc.set_cached_blob("CYQ", "600030", 240, {"v": 1})
        names = [f.name for f in Path(self.tmp_dir).glob("*.pkl")]
        self.assertTrue(any(kc._KLINE_CACHE_SCHEMA_VERSION in n for n in names), names)


class TestBlobRobustness(_TempBlobCache):
    """4-6. 鲁棒性：损坏文件 / 不可 pickle / 原子写。"""

    def test_corrupted_file_returns_none(self):
        p = kc._cache_path("CYQ", "601318", 240)
        p.write_bytes(b"\x00\x01not-a-pickle\xff")
        # 不得抛异常——调用方要能回退到网络请求
        self.assertIsNone(kc.get_cached_blob("CYQ", "601318", 240))

    def test_global_reducer_payload_is_rejected_without_execution(self):
        marker = Path(self.tmp_dir) / "pickle-executed.txt"
        path = kc._cache_path("CYQ", "601318", 240)
        malicious_entry = {
            kc._CACHE_ENVELOPE_KEY: kc._KLINE_CACHE_SCHEMA_VERSION,
            "expires_at": 4_000_000_000.0,
            "payload": _ExecutablePayload(str(marker)),
        }
        path.write_bytes(pickle.dumps(malicious_entry, protocol=pickle.HIGHEST_PROTOCOL))

        self.assertIsNone(kc.get_cached_blob("CYQ", "601318", 240))
        self.assertFalse(marker.exists(), "cache reader must not invoke pickle globals")

    def test_cache_keys_reject_path_and_glob_syntax(self):
        invalid_keys = [
            ("D", r"..\..\..\outside", 1),
            ("D", "600519/../../outside", 1),
            ("CYQ*", "600519", 240),
            ("D", "600519", -1),
            ("D", "600519", True),
        ]
        for key in invalid_keys:
            with self.subTest(key=key), self.assertRaises(ValueError):
                kc._cache_path(*key)

    def test_clear_rejects_glob_in_namespace(self):
        with self.assertRaises(ValueError):
            kc.clear_kline_cache("CYQ*")

    def test_unpicklable_object_does_not_raise(self):
        """写入失败必须静默（缓存是优化，不能阻塞主流程）。"""
        kc.set_cached_blob("CYQ", "601318", 240, lambda: None)  # lambda 不可 pickle
        self.assertIsNone(kc.get_cached_blob("CYQ", "601318", 240))

    def test_no_tmp_files_left_after_success(self):
        from pathlib import Path

        kc.set_cached_blob("CYQ", "600887", 240, {"v": 1})
        leftovers = list(Path(self.tmp_dir).glob("*.tmp"))
        self.assertEqual(leftovers, [], f"原子写应只留 .pkl，不应残留 {leftovers}")

    def test_clear_by_namespace(self):
        kc.set_cached_blob("CYQ", "000001", 240, {"v": 1})
        kc.set_cached_blob("CYQ", "000002", 240, {"v": 1})
        kc.set_cached_blob("PAT", "000001", 60, {"v": 1})
        cleared = kc.clear_kline_cache("CYQ")
        self.assertEqual(cleared, 2)
        self.assertIsNone(kc.get_cached_blob("CYQ", "000001", 240))
        self.assertEqual(kc.get_cached_blob("PAT", "000001", 60), {"v": 1})

    def test_blob_api_is_exported(self):
        self.assertIn("get_cached_blob", kc.__all__)
        self.assertIn("set_cached_blob", kc.__all__)


if __name__ == "__main__":
    unittest.main()
