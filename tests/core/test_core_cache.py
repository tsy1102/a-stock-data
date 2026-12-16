"""test_cache.py — 统一缓存层 (stock_cache) 单元测试。

重点测试：
  - set_cache / get_cache 基本读写
  - TTL 过期行为
  - invalidate_category / invalidate_prefix
  - cached 装饰器
  - cache_stats
  - STOCK_NOCACHE=1 环境变量禁用
"""

from __future__ import annotations

import json
import os
import sqlite3
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest


def test_set_get_cache_basic(tmp_path, monkeypatch):
    """set_cache → get_cache 读取同一值。"""
    import core.stock_cache as sc

    # 把缓存 DB 指到临时目录
    fake_cache_db = tmp_path / "stock_cache.db"
    monkeypatch.setattr(sc, "_CACHE_DB", str(fake_cache_db))
    # 重置 DB 连接
    monkeypatch.setattr(sc, "_db", None)
    # 清除禁用
    monkeypatch.setattr(sc, "_DISABLE_CACHE", False)

    sc.set_cache("basic", "test_func", {"value": 42}, 3600, "code-001")
    result = sc.get_cache("basic", "test_func", "code-001")
    assert result == {"value": 42}


def test_get_cache_missing_returns_none(tmp_path, monkeypatch):
    """未写入的数据应返回 None。"""
    import core.stock_cache as sc

    fake_cache_db = tmp_path / "stock_cache.db"
    monkeypatch.setattr(sc, "_CACHE_DB", str(fake_cache_db))
    monkeypatch.setattr(sc, "_db", None)
    monkeypatch.setattr(sc, "_DISABLE_CACHE", False)

    assert sc.get_cache("nonexist", "nothing") is None


def test_cache_ttl_expiry(tmp_path, monkeypatch):
    """TTL 过期后应返回 None。"""
    import core.stock_cache as sc

    fake_cache_db = tmp_path / "stock_cache.db"
    monkeypatch.setattr(sc, "_CACHE_DB", str(fake_cache_db))
    monkeypatch.setattr(sc, "_db", None)
    monkeypatch.setattr(sc, "_DISABLE_CACHE", False)

    _fake_time = [1000.0]
    monkeypatch.setattr(time, "time", lambda: _fake_time[0])

    sc.set_cache("ttl_test", "short_lived", {"data": "expired"}, 10)  # 10 秒 TTL
    assert sc.get_cache("ttl_test", "short_lived") == {"data": "expired"}

    # 模拟时间流逝到过期后
    _fake_time[0] = 1011.0  # 11 秒后，已过期
    assert sc.get_cache("ttl_test", "short_lived") is None


def test_invalidate_category(tmp_path, monkeypatch):
    """按分类批量删除（V12.1+ 自动同步清空 L1 内存缓存）。"""
    import core.stock_cache as sc

    fake_cache_db = tmp_path / "stock_cache.db"
    monkeypatch.setattr(sc, "_CACHE_DB", str(fake_cache_db))
    monkeypatch.setattr(sc, "_db", None)
    monkeypatch.setattr(sc, "_DISABLE_CACHE", False)

    sc.set_cache("cat_A", "f1", {"v": 1}, 3600, "code-1")
    sc.set_cache("cat_A", "f2", {"v": 2}, 3600, "code-2")
    sc.set_cache("cat_B", "f3", {"v": 3}, 3600, "code-3")

    deleted = sc.invalidate_category("cat_A")
    assert deleted >= 2  # 删除数应至少 2

    # V12.1: invalidate_category 已自动同步清空 L1，无需手动 _L1_CACHE.clear()

    # A 类应读不到
    assert sc.get_cache("cat_A", "f1", "code-1") is None
    assert sc.get_cache("cat_A", "f2", "code-2") is None
    # B 类应完好
    assert sc.get_cache("cat_B", "f3", "code-3") == {"v": 3}


def test_invalidate_category_clears_older_contract_versions(tmp_path, monkeypatch):
    import core.stock_cache as sc

    fake_cache_db = tmp_path / "stock_cache.db"
    monkeypatch.setattr(sc, "_CACHE_DB", str(fake_cache_db))
    monkeypatch.setattr(sc, "_db", None)
    monkeypatch.setattr(sc, "_DISABLE_CACHE", False)

    sc.set_cache("cat_A", "current", {"v": 1}, 3600, "code-1")
    now = time.time()
    with sc._db_lock:
        db = sc._get_db()
        db.execute(
            "INSERT INTO cache_entries "
            "(key, value, created_at, expires_at, hit_count, last_accessed, prev_value, verified) "
            "VALUES (?, ?, ?, ?, 0, ?, NULL, 0)",
            ("v2:cat_A:legacy:code-2", b'{"v":2}', now, now + 3600, now),
        )
        db.commit()

    assert sc.invalidate_category("cat_A") == 2
    assert sc.get_cache("cat_A", "current", "code-1") is None
    with sc._db_lock:
        db = sc._get_db()
        assert (
            db.execute(
                "SELECT 1 FROM cache_entries WHERE key=?", ("v2:cat_A:legacy:code-2",)
            ).fetchone()
            is None
        )


def test_invalidate_prefix(tmp_path, monkeypatch):
    """按 key 前缀批量删除（V12.1+ 自动同步清空 L1 内存缓存）。"""
    import core.stock_cache as sc

    fake_cache_db = tmp_path / "stock_cache.db"
    monkeypatch.setattr(sc, "_CACHE_DB", str(fake_cache_db))
    monkeypatch.setattr(sc, "_db", None)
    monkeypatch.setattr(sc, "_DISABLE_CACHE", False)

    sc.set_cache("prefix_a", "f1", {"v": 1}, 3600)
    sc.set_cache("prefix_a", "f2", {"v": 2}, 3600, "x")
    sc.set_cache("other", "f3", {"v": 3}, 3600)

    # invalidate_prefix 匹配的是原始 key 前缀
    # key 格式为 "category:func_name[_arg1[_arg2]...]"（见 _build_key）
    deleted = sc.invalidate_prefix("prefix_a:")
    assert deleted >= 2

    # V12.1: invalidate_prefix 已自动同步清空 L1，无需手动 _L1_CACHE.clear()

    assert sc.get_cache("prefix_a", "f1") is None
    assert sc.get_cache("other", "f3") == {"v": 3}


def test_cache_stats(tmp_path, monkeypatch):
    """cache_stats 应返回 dict 且含 total_entries 字段。"""
    import core.stock_cache as sc

    fake_cache_db = tmp_path / "stock_cache.db"
    monkeypatch.setattr(sc, "_CACHE_DB", str(fake_cache_db))
    monkeypatch.setattr(sc, "_db", None)
    monkeypatch.setattr(sc, "_DISABLE_CACHE", False)

    sc.set_cache("stats_test", "f1", {"x": 1}, 3600)
    sc.set_cache("stats_test", "f2", {"x": 2}, 3600)
    sc.set_cache("stats_expired", "f1", {"x": 3}, -1)
    sc.set_cache("stats_test", "long_key", {"x": 4}, 3600, "x" * 250)

    stats = sc.cache_stats()
    assert isinstance(stats, dict)
    assert "total_entries" in stats
    assert stats["total_entries"] >= 2
    assert "db_size_bytes" in stats
    assert "by_category" in stats
    assert stats["by_category"]["stats_test"]["count"] == 3
    assert "v1" not in stats["by_category"]
    assert "stats_expired" not in stats["by_category"]


def test_cached_decorator_sync(tmp_path, monkeypatch):
    """@cached 装饰器 - 二次调用应走缓存。"""
    import core.stock_cache as sc

    fake_cache_db = tmp_path / "stock_cache.db"
    monkeypatch.setattr(sc, "_CACHE_DB", str(fake_cache_db))
    monkeypatch.setattr(sc, "_db", None)
    monkeypatch.setattr(sc, "_DISABLE_CACHE", False)

    call_count = [0]

    @sc.cached(category="decorator_test", ttl_seconds=3600)
    def compute_value(code: str):
        call_count[0] += 1
        return {"code": code, "price": 42.0}

    # 首次调用
    r1 = compute_value("600519")
    assert r1["price"] == 42.0
    assert call_count[0] == 1

    # 二次调用应走缓存（函数不再被调用）
    r2 = compute_value("600519")
    assert r2["price"] == 42.0
    assert call_count[0] == 1  # 函数未被重新调用


def test_disable_cache_via_env(tmp_path, monkeypatch):
    """STOCK_NOCACHE=1 应禁用所有缓存。"""
    import core.stock_cache as sc

    fake_cache_db = tmp_path / "stock_cache.db"
    monkeypatch.setattr(sc, "_CACHE_DB", str(fake_cache_db))
    monkeypatch.setattr(sc, "_db", None)
    monkeypatch.setattr(sc, "_DISABLE_CACHE", True)  # 模拟环境变量

    sc.set_cache("disabled_test", "f1", {"v": 1}, 3600)
    assert sc.get_cache("disabled_test", "f1") is None


def test_empty_value_not_written(tmp_path, monkeypatch):
    """None / 空 list / 空 dict 不应被写入缓存。"""
    import core.stock_cache as sc

    fake_cache_db = tmp_path / "stock_cache.db"
    monkeypatch.setattr(sc, "_CACHE_DB", str(fake_cache_db))
    monkeypatch.setattr(sc, "_db", None)
    monkeypatch.setattr(sc, "_DISABLE_CACHE", False)

    sc.set_cache("empty_test", "f1", None, 3600)
    sc.set_cache("empty_test", "f2", [], 3600)
    sc.set_cache("empty_test", "f3", {}, 3600)

    assert sc.get_cache("empty_test", "f1") is None
    assert sc.get_cache("empty_test", "f2") is None
    assert sc.get_cache("empty_test", "f3") is None


def test_build_key(tmp_path, monkeypatch):
    """_build_key 应根据参数生成稳定的 key。"""
    import core.stock_cache as sc

    k1 = sc._build_key("cat", "func", "600519")
    k2 = sc._build_key("cat", "func", "600519")
    k3 = sc._build_key("cat", "func", "000001")

    assert k1 == k2
    assert k1 != k3
    assert isinstance(k1, str) and len(k1) > 0


def test_build_key_long_arguments_keep_contract_version(monkeypatch):
    import core.stock_cache as sc

    monkeypatch.setattr(sc, "CACHE_CONTRACT_VERSION", "v1")
    old_key = sc._build_key("cat", "func", "x" * 250)
    monkeypatch.setattr(sc, "CACHE_CONTRACT_VERSION", "v2")
    new_key = sc._build_key("cat", "func", "x" * 250)

    assert old_key.startswith("v1:cat:func:")
    assert new_key.startswith("v2:cat:func:")
    assert old_key != new_key


def test_zhb_cross_verify_key_version_is_scoped_to_affected_categories():
    import core.stock_cache as sc

    for category in sc._ZHB_CROSS_VERIFY_CATEGORIES:
        assert sc._build_key(category, "fetch", "600519").endswith(
            f":{sc._ZHB_CROSS_VERIFY_KEY_VERSION}"
        )
    assert sc._build_key("basic", "fetch", "600519") == "v1:basic:fetch:600519"


def test_zhb_cross_verify_key_does_not_reuse_legacy_cache(tmp_path, monkeypatch):
    import core.stock_cache as sc

    monkeypatch.setattr(sc, "_CACHE_DB", str(tmp_path / "stock_cache.db"))
    monkeypatch.setattr(sc, "_db", None)
    monkeypatch.setattr(sc, "_DISABLE_CACHE", False)
    sc._l1_clear()

    now = time.time()
    legacy_key = f"{sc.CACHE_CONTRACT_VERSION}:f10_financial:fetch:600519"
    with sc._db_lock:
        db = sc._get_db()
        db.execute(
            "INSERT INTO cache_entries "
            "(key, value, created_at, expires_at, hit_count, last_accessed, prev_value, verified) "
            "VALUES (?, ?, ?, ?, 0, ?, NULL, 0)",
            (legacy_key, b'{"old":true}', now, now + 3600, now),
        )
        db.commit()

    assert sc.get_cache("f10_financial", "fetch", "600519") is None


def test_cross_verify_with_zhb_returns_unknown_when_reference_read_fails(monkeypatch):
    import stock_common
    import core.stock_cache as sc

    def fail_read(_code):
        raise OSError("local ZHB snapshot unavailable")

    monkeypatch.setattr(stock_common, "get_zhb_single_stock_data", fail_read)

    assert sc._cross_verify_with_zhb("600519", {"pe_ttm": 10}) is None


def test_cross_verify_with_zhb_distinguishes_missing_match_and_mismatch(monkeypatch):
    import stock_common
    import core.stock_cache as sc

    monkeypatch.setattr(stock_common, "get_zhb_single_stock_data", lambda _code: {})
    assert sc._cross_verify_with_zhb("600519", {"pe_ttm": 10}) is None

    monkeypatch.setattr(
        stock_common,
        "get_zhb_single_stock_data",
        lambda _code: {"pe_ttm": 10, "pb": 2},
    )
    assert sc._cross_verify_with_zhb("600519", {"pe_ttm": 10, "pb": 2}) is True
    assert sc._cross_verify_with_zhb("600519", {"pe_ttm": 30, "pb": 2}) is False


def test_set_cache_caps_ttl_when_zhb_reference_is_unavailable(tmp_path, monkeypatch):
    import core.stock_cache as sc

    monkeypatch.setattr(sc, "_CACHE_DB", str(tmp_path / "stock_cache.db"))
    monkeypatch.setattr(sc, "_db", None)
    monkeypatch.setattr(sc, "_DISABLE_CACHE", False)
    monkeypatch.setattr(sc, "_cross_verify_with_zhb", lambda *_args: None)
    monkeypatch.setattr(sc.time, "time", lambda: 1000.0)
    sc._l1_clear()

    sc.set_cache("f10_financial", "fetch", {"value": 1}, 86400, "600519")
    key = sc._build_key("f10_financial", "fetch", "600519")
    with sc._db_lock:
        row = (
            sc._get_db()
            .execute("SELECT created_at, expires_at FROM cache_entries WHERE key=?", (key,))
            .fetchone()
        )

    assert row == (1000.0, 1000.0 + sc._ZHB_UNVERIFIED_CACHE_TTL_SECONDS)
    assert sc.get_cache("f10_financial", "fetch", "600519") == {"value": 1}


def test_cache_key_category_supports_versioned_and_legacy_keys():
    import core.stock_cache as sc

    assert sc._cache_key_category("v1:financial:fn:hash") == "financial"
    assert sc._cache_key_category("financial:fn:hash") == "financial"


def test_cached_single_flight_holds_lock_through_cache_write(tmp_path, monkeypatch):
    import core.stock_cache as sc

    fake_cache_db = tmp_path / "stock_cache.db"
    monkeypatch.setattr(sc, "_CACHE_DB", str(fake_cache_db))
    monkeypatch.setattr(sc, "_db", None)
    monkeypatch.setattr(sc, "_DISABLE_CACHE", False)

    write_started = threading.Event()
    allow_write = threading.Event()
    second_initial_miss = threading.Event()
    call_count = [0]
    get_count = [0]
    get_count_lock = threading.Lock()
    original_get_cache = sc.get_cache
    original_set_cache = sc.set_cache

    def observed_get_cache(*args, **kwargs):
        result = original_get_cache(*args, **kwargs)
        with get_count_lock:
            get_count[0] += 1
            if get_count[0] == 3:
                second_initial_miss.set()
        return result

    def paused_set_cache(*args, **kwargs):
        write_started.set()
        if not allow_write.wait(timeout=5):
            raise TimeoutError("test did not release the cache writer")
        return original_set_cache(*args, **kwargs)

    monkeypatch.setattr(sc, "get_cache", observed_get_cache)
    monkeypatch.setattr(sc, "set_cache", paused_set_cache)

    @sc.cached(category="single_flight", ttl_seconds=3600)
    def fetch(code: str):
        call_count[0] += 1
        return {"code": code, "value": 42}

    with ThreadPoolExecutor(max_workers=2) as executor:
        first = executor.submit(fetch, "600519")
        assert write_started.wait(timeout=5)
        second = executor.submit(fetch, "600519")
        assert second_initial_miss.wait(timeout=5)
        allow_write.set()
        assert first.result(timeout=5) == {"code": "600519", "value": 42}
        assert second.result(timeout=5) == {"code": "600519", "value": 42}

    assert call_count[0] == 1


class FakeDateTime:
    """模拟 datetime：now() 返回固定时刻，combine 委托真实 datetime。"""

    def __init__(self, target):
        from datetime import datetime as _real

        self._real = _real
        self._target = target

    def now(self):
        return self._target

    def combine(self, *args, **kwargs):
        return self._real.combine(*args, **kwargs)


@pytest.mark.parametrize(
    "fake_time, expect_date",
    [
        # 工作日 8:15 → 数据日=上一交易日 → 今天 9:30 过期
        ("2026-12-04 08:15:00", "2026-12-04"),
        # 工作日 9:00 → 同上（9:30 分界前）
        ("2026-12-04 09:00:00", "2026-12-04"),
        # 工作日 9:30 → 数据日=今天 → 下个交易日 9:30 过期
        ("2026-12-04 09:30:00", "2026-12-07"),
        # V16.3 O29 回归：周六 9:15 非交易日 → 下个交易日 9:30（原 bug：立即过期）
        ("2026-12-05 09:15:00", "2026-12-07"),
        # 国庆 9:00 非交易日 → 下个交易日 9:30（原 bug 同样命中）
        ("2026-10-01 09:00:00", "2026-10-08"),
    ],
)
def test_calc_trading_day_expiry(tmp_path, monkeypatch, fake_time, expect_date):
    """V16.3 O29 回归：_calc_trading_day_expiry 的 9:30 分界 + 非交易日不过期。

    同时冻结 datetime.now() 与 time.time()，避免用例随运行日期变化而触发
    "expires_at 必须大于 now"安全检查的 +24h 兜底。本例只验证分界逻辑。
    """
    from datetime import datetime as real_dt

    import core.stock_cache as sc

    fake = FakeDateTime(real_dt.strptime(fake_time, "%Y-%m-%d %H:%M:%S"))
    monkeypatch.setattr(sc, "datetime", fake)

    class FakeTime:
        @staticmethod
        def time():
            return fake._target.timestamp()

    monkeypatch.setattr(sc, "time", FakeTime)

    expiry = sc._calc_trading_day_expiry()
    expire_dt = real_dt.fromtimestamp(expiry)
    assert expire_dt.strftime("%Y-%m-%d %H:%M") == f"{expect_date} 09:30"


# ═══════════════════════════════════════════════════════════
# V17.0.26: make_valid_if 边界回归（off-by-one 静默缺陷）
# ═══════════════════════════════════════════════════════════
@pytest.mark.parametrize(
    "value,min_size,expect",
    [
        # min_size=0（默认）：只拒绝空容器
        ([], 0, False),
        ([{"a": 1}], 0, True),
        ({}, 0, False),
        ({"a": 1}, 0, True),
        # min_size=1：语义 = 「最少需要 1 条」→ 恰好 1 条**必须**有效
        #   （V17.0.26 前实现为 len<=min_size 拒绝，使 1 条记录永不入缓存，
        #    与全部调用点注释「至少 1 只股票才缓存」不符）
        ([], 1, False),
        ([{"a": 1}], 1, True),
        ({"a": 1}, 1, True),
        # min_size=2：1 条不足，2 条有效
        ([{"a": 1}], 2, False),
        ([{"a": 1}, {"a": 2}], 2, True),
        # None 恒定拒绝
        (None, 0, False),
    ],
)
def test_make_valid_if_min_size_boundary(value, min_size, expect):
    """min_size=N 语义必须是「至少 N 条」，而非「至少 N+1 条」。"""
    import core.stock_cache as sc

    validator = sc.make_valid_if(check_zeros=False, min_size=min_size)
    assert (
        validator(value) is expect
    ), f"make_valid_if(min_size={min_size})({value!r}) 应返回 {expect}"


def test_make_valid_if_rejects_all_zero_dict():
    """check_zeros=True 时全零 dict 仍须拒绝（保持原语义）。"""
    import core.stock_cache as sc

    v = sc.make_valid_if()
    assert v({"a": 0, "b": 0}) is False
    assert v({"a": 1, "b": 0}) is False  # 含任一 0 即拒绝（V15.2 原语义，不改变）
    assert v({"a": 1, "b": 2}) is True


def test_cached_evicts_invalid_entry_without_deleting_prefix_sibling(tmp_path, monkeypatch):
    import core.stock_cache as sc

    fake_cache_db = tmp_path / "stock_cache.db"
    monkeypatch.setattr(sc, "_CACHE_DB", str(fake_cache_db))
    monkeypatch.setattr(sc, "_db", None)
    monkeypatch.setattr(sc, "_DISABLE_CACHE", False)

    sc.set_cache("validator_test", "fetch", {"valid": False}, 3600, "600519")
    sc.set_cache("validator_test", "fetch", {"valid": "sibling"}, 3600, "6005191")
    calls = []

    @sc.cached(
        category="validator_test",
        ttl_seconds=3600,
        valid_if=lambda value: isinstance(value, dict) and value.get("valid") is True,
    )
    def fetch(code: str):
        calls.append(code)
        return {"valid": True, "code": code}

    result = fetch("600519")

    assert result == {"valid": True, "code": "600519"}
    assert calls == ["600519"]
    assert sc.get_cache("validator_test", "fetch", "600519") == result
    assert sc.get_cache("validator_test", "fetch", "6005191") == {"valid": "sibling"}


@pytest.mark.parametrize(
    ("third", "expected"),
    [
        ("new", {"label": "new"}),
        ("old", None),
    ],
)
def test_cross_verify_compares_consecutive_cache_observations(
    tmp_path, monkeypatch, third, expected
):
    import core.stock_cache as sc

    monkeypatch.setattr(sc, "_CACHE_DB", str(tmp_path / "cross_verify.db"))
    monkeypatch.setattr(sc, "_db", None)
    monkeypatch.setattr(sc, "_DISABLE_CACHE", False)
    category, function = "verify_consecutive_test", "lookup"
    sc.set_cache(category, function, {"label": "old"}, 1000, cross_verify=True)
    sc.set_cache(category, function, {"label": "new"}, 1000, cross_verify=True)
    assert sc.get_cache(category, function, cross_verify=True) is None

    sc.set_cache(category, function, {"label": third}, 1000, cross_verify=True)
    assert sc.get_cache(category, function, cross_verify=True) == expected
    sc._l1_clear()
    assert sc.get_cache(category, function, cross_verify=True) == expected


def test_cache_l1_promotion_keeps_absolute_sqlite_expiry(tmp_path, monkeypatch):
    import core.stock_cache as sc

    monkeypatch.setattr(sc, "_CACHE_DB", str(tmp_path / "absolute_expiry.db"))
    monkeypatch.setattr(sc, "_db", None)
    monkeypatch.setattr(sc, "_DISABLE_CACHE", False)
    now = [1000.0]
    monkeypatch.setattr(time, "time", lambda: now[0])
    category, function = "absolute_expiry_test", "lookup"
    expected = {"label": "fresh until 1010"}
    sc.set_cache(category, function, expected, 10)
    sc._l1_clear()
    real_loads = json.loads

    def delayed_loads(*args, **kwargs):
        now[0] = 1009.0
        return real_loads(*args, **kwargs)

    monkeypatch.setattr(json, "loads", delayed_loads)
    assert sc.get_cache(category, function) == expected
    monkeypatch.setattr(json, "loads", real_loads)
    now[0] = 1011.0
    assert sc.get_cache(category, function) is None


@pytest.mark.parametrize("mutation", ["replace", "invalidate"])
def test_slow_sqlite_decode_does_not_promote_a_superseded_snapshot(tmp_path, monkeypatch, mutation):
    import core.stock_cache as sc

    monkeypatch.setattr(sc, "_CACHE_DB", str(tmp_path / "promotion.db"))
    monkeypatch.setattr(sc, "_db", None)
    monkeypatch.setattr(sc, "_DISABLE_CACHE", False)
    category, function = "promotion_race_test", "lookup"
    old = {"label": "old"}
    new = {"label": "new"}
    sc.set_cache(category, function, old, 1000)
    sc._l1_clear()
    decoder_started = threading.Event()
    allow_decoder = threading.Event()
    real_loads = json.loads

    def delayed_loads(payload, *args, **kwargs):
        if threading.current_thread() is not threading.main_thread() and '"old"' in payload:
            decoder_started.set()
            assert allow_decoder.wait(timeout=10)
        return real_loads(payload, *args, **kwargs)

    monkeypatch.setattr(json, "loads", delayed_loads)
    with ThreadPoolExecutor(1) as pool:
        in_flight = pool.submit(sc.get_cache, category, function)
        try:
            assert decoder_started.wait(timeout=10)
            if mutation == "replace":
                sc.set_cache(category, function, new, 1000)
            else:
                assert sc.invalidate_category(category) == 1
        finally:
            allow_decoder.set()
        # The earlier read began before the mutation and may return its snapshot.
        assert in_flight.result(timeout=10) == old
    assert sc.get_cache(category, function) == (new if mutation == "replace" else None)


def test_scoped_invalidation_keeps_unrelated_l1_and_treats_glob_as_literal(tmp_path, monkeypatch):
    import core.stock_cache as sc

    monkeypatch.setattr(sc, "_CACHE_DB", str(tmp_path / "scope.db"))
    monkeypatch.setattr(sc, "_db", None)
    monkeypatch.setattr(sc, "_DISABLE_CACHE", False)
    scoped = "scope[*?]"
    sibling = "scope-any-other"
    sc.set_cache(scoped, "fetch", {"label": "remove me"}, 3600, "first")
    sc.set_cache(scoped, "fetch", {"label": "keep me"}, 3600, "second")
    sc.set_cache(sibling, "fetch", {"label": "keep sibling"}, 3600, "first")

    assert sc.invalidate_category(scoped, "first") == 1
    assert sc.get_cache(scoped, "fetch", "first") is None
    second = sc._build_key(scoped, "fetch", "second")
    other = sc._build_key(sibling, "fetch", "first")
    assert sc._l1_get(second) == {"label": "keep me"}
    assert sc._l1_get(other) == {"label": "keep sibling"}
    assert sc.invalidate_prefix(scoped + ":fetch:") == 1
    assert sc._l1_get(second) is None
    assert sc._l1_get(other) == {"label": "keep sibling"}


def test_l2_cache_hit_does_not_hold_a_sqlite_write_transaction(tmp_path, monkeypatch):
    import core.stock_cache as sc

    database = tmp_path / "short_read_lock.db"
    monkeypatch.setattr(sc, "_CACHE_DB", str(database))
    monkeypatch.setattr(sc, "_db", None)
    monkeypatch.setattr(sc, "_DISABLE_CACHE", False)
    category, function = "short_read_lock", "lookup"
    sc.set_cache(category, function, {"value": 1}, 3600)
    sc._l1_clear()

    assert sc.get_cache(category, function) == {"value": 1}
    assert sc._get_db().in_transaction is False
    competing = sqlite3.connect(database, timeout=0.07)
    try:
        competing.execute("BEGIN IMMEDIATE")
        competing.rollback()
    finally:
        competing.close()


def test_tencent_batch_cache_serialization_failure_writes_nothing(tmp_path, monkeypatch):
    import core.stock_cache as sc

    database = tmp_path / "atomic_tencent_batch.db"
    monkeypatch.setattr(sc, "_CACHE_DB", str(database))
    monkeypatch.setattr(sc, "_db", None)
    monkeypatch.setattr(sc, "_DISABLE_CACHE", False)
    assert sc.persist_tencent_batch_l2({"600000": {"price": 10.0}}) == 1

    written = sc.persist_tencent_batch_l2(
        {
            "600000": {"price": 11.0},
            "600001": {"price": 12.0, "unserializable": object()},
        }
    )

    assert written == 0
    db = sqlite3.connect(database)
    try:
        rows = db.execute(
            "SELECT value FROM cache_entries WHERE key LIKE '%tencent_batch_v2%' " "ORDER BY key"
        ).fetchall()
    finally:
        db.close()
    assert len(rows) == 1
    assert json.loads(rows[0][0])["price"] == 10.0


def test_quote_batch_cache_serialization_failure_writes_nothing(tmp_path, monkeypatch):
    import core.stock_cache as sc

    database = tmp_path / "atomic_quote_batch.db"
    monkeypatch.setattr(sc, "_CACHE_DB", str(database))
    monkeypatch.setattr(sc, "_db", None)
    monkeypatch.setattr(sc, "_DISABLE_CACHE", False)
    assert sc.persist_quote_batch_l2({"600000": {"price": 10.0}}) == 1

    written = sc.persist_quote_batch_l2(
        {
            "600000": {"price": 11.0},
            "600001": {"price": 12.0, "unserializable": object()},
        }
    )

    assert written == 0
    db = sqlite3.connect(database)
    try:
        rows = db.execute(
            "SELECT value FROM cache_entries WHERE key LIKE '%quote_batch_v2%' " "ORDER BY key"
        ).fetchall()
    finally:
        db.close()
    assert len(rows) == 1
    assert json.loads(rows[0][0])["price"] == 10.0


def test_clear_expired_retains_fresh_l1(tmp_path, monkeypatch):
    import core.stock_cache as sc

    monkeypatch.setattr(sc, "_CACHE_DB", str(tmp_path / "expiry.db"))
    monkeypatch.setattr(sc, "_db", None)
    monkeypatch.setattr(sc, "_DISABLE_CACHE", False)
    now = [1000.0]
    monkeypatch.setattr(time, "time", lambda: now[0])
    sc.set_cache("scope_expiry", "lookup", {"label": "old"}, 10, "old")
    sc.set_cache("scope_expiry", "lookup", {"label": "fresh"}, 100, "fresh")
    now[0] = 1010.0

    assert sc.clear_expired() == 1
    assert sc._l1_get(sc._build_key("scope_expiry", "lookup", "fresh")) == {"label": "fresh"}
    assert sc.get_cache("scope_expiry", "lookup", "old") is None
