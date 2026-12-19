import json
import multiprocessing
import os
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from unittest.mock import Mock

import pytest

from stock_common import sc_network, sc_network_limits


@pytest.fixture(autouse=True)
def _mute_business_logs(monkeypatch):
    """Network policy tests must not append mock cooldown events to project logs."""
    monkeypatch.setattr(sc_network, "_biz_logger", Mock())


class _ImmediateAwaitable:
    def __init__(self, value):
        self.value = value

    def __await__(self):
        if False:
            yield None
        return self.value


def _immediate_to_thread(func, *args, **kwargs):
    return _ImmediateAwaitable(func(*args, **kwargs))


def _run_coroutine_without_event_loop(coroutine):
    try:
        coroutine.send(None)
    except StopIteration as result:
        return result.value
    raise AssertionError("coroutine unexpectedly yielded during the mocked async gate")


def _run_em_group_gate_process(
    lock_file, start_event, result_queue, group_key, global_interval, group_interval
):
    from stock_common import sc_network as worker_network

    if not start_event.wait(10):
        result_queue.put(("error", "start event timed out"))
        return
    started = time.monotonic()
    worker_network._network_limits.process_rate_limit_wait(
        lock_file,
        global_interval,
        group_key,
        group_interval,
        file_lock_acquire=worker_network._file_lock_acquire,
        file_lock_release=worker_network._file_lock_release,
        debug_log=worker_network._debug_log,
        os_module=os,
        open_file=open,
        time_module=time,
    )
    result_queue.put(("ok", started, time.monotonic()))


class _FakeTime:
    def __init__(self, now=1_000.0):
        self.now = now

    def time(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds


def _process_em_slot(lock_file, fake_time, group, global_interval, group_interval):
    return sc_network_limits.process_rate_limit_wait(
        str(lock_file),
        global_interval,
        group,
        group_interval,
        file_lock_acquire=lambda _path, _timeout: True,
        file_lock_release=lambda _path: None,
        debug_log=lambda _message: None,
        os_module=os,
        open_file=open,
        time_module=fake_time,
    )


def test_em_risk_groups_have_distinct_rates_and_primary_alias_group():
    push2_hosts = (
        "push2.eastmoney.com",
        "push2his.eastmoney.com",
        "83.push2.eastmoney.com",
        "1.push2.eastmoney.com",
        "2.push2.eastmoney.com",
    )

    for host in push2_hosts:
        assert sc_network._em_rate_limit_policy(host) == ("push2.eastmoney.com", 0.25)

    assert sc_network._em_rate_limit_policy("push2delay.eastmoney.com") == (
        "push2delay.eastmoney.com",
        1.0,
    )
    assert sc_network._em_rate_limit_policy("push2ex.eastmoney.com") == (
        "push2ex.eastmoney.com",
        0.6,
    )


def test_em_process_scheduler_enforces_global_and_per_group_intervals(tmp_path):
    lock_file = tmp_path / "em_rate_limit"
    fake_time = _FakeTime()

    assert _process_em_slot(lock_file, fake_time, "push2", 0.5, 4.0) == 0.0
    assert _process_em_slot(lock_file, fake_time, "push2delay", 0.5, 1.0) == pytest.approx(0.5)
    assert _process_em_slot(lock_file, fake_time, "push2", 0.5, 4.0) == pytest.approx(3.5)

    state_text = lock_file.read_text(encoding="utf-8")
    assert state_text.startswith("v3|")
    state = json.loads(state_text[3:])
    assert set(state["groups"]) == {"push2", "push2delay"}
    assert state["global_next_allowed"] == pytest.approx(fake_time.now + 0.5)


def test_em_process_scheduler_migrates_v2_global_state(tmp_path):
    lock_file = tmp_path / "em_rate_limit"
    lock_file.write_text("v2|1001.000000000", encoding="utf-8")
    fake_time = _FakeTime()

    waited = _process_em_slot(lock_file, fake_time, "push2ex", 0.3, 1.7)

    assert waited == pytest.approx(1.0)
    assert fake_time.now == pytest.approx(1_001.0)
    assert lock_file.read_text(encoding="utf-8").startswith("v3|")


def test_em_process_scheduler_fails_closed_on_corrupt_state(tmp_path):
    lock_file = tmp_path / "em_rate_limit"
    lock_file.write_text("v3|{broken", encoding="utf-8")
    released = []

    with pytest.raises(ValueError, match="invalid EM rate-limit state JSON"):
        sc_network_limits.process_rate_limit_wait(
            str(lock_file),
            1.2,
            "push2",
            4.0,
            file_lock_acquire=lambda _path, _timeout: True,
            file_lock_release=lambda path: released.append(path),
            debug_log=lambda _message: None,
            os_module=os,
            open_file=open,
            time_module=_FakeTime(),
        )

    assert released == [str(lock_file)]


def test_em_process_scheduler_serializes_same_group_across_processes(tmp_path):
    context = multiprocessing.get_context("spawn")
    start_event = context.Event()
    result_queue = context.Queue()
    lock_file = str(tmp_path / "em_rate_limit")
    processes = [
        context.Process(
            target=_run_em_group_gate_process,
            args=(lock_file, start_event, result_queue, "push2.eastmoney.com", 0.1, 0.2),
        )
        for _ in range(2)
    ]
    for process in processes:
        process.start()
    start_event.set()
    results = [result_queue.get(timeout=15) for _ in processes]
    for process in processes:
        process.join(timeout=15)

    assert all(process.exitcode == 0 for process in processes)
    assert all(result[0] == "ok" for result in results)
    completion_times = sorted(result[2] for result in results)
    assert completion_times[1] - completion_times[0] >= 0.15


def test_em_global_interval_is_shared_across_risk_groups_and_processes(tmp_path):
    context = multiprocessing.get_context("spawn")
    start_event = context.Event()
    result_queue = context.Queue()
    lock_file = str(tmp_path / "em_rate_limit")
    processes = [
        context.Process(
            target=_run_em_group_gate_process,
            args=(lock_file, start_event, result_queue, group, 0.2, 0.0),
        )
        for group in ("push2.eastmoney.com", "push2delay.eastmoney.com")
    ]
    for process in processes:
        process.start()
    start_event.set()
    results = [result_queue.get(timeout=15) for _ in processes]
    for process in processes:
        process.join(timeout=15)

    assert all(process.exitcode == 0 for process in processes)
    assert all(result[0] == "ok" for result in results)
    completion_times = sorted(result[2] for result in results)
    assert completion_times[1] - completion_times[0] >= 0.15


def test_em_403_streak_isolated_by_risk_group(monkeypatch):
    monkeypatch.setattr(sc_network, "_CONSECUTIVE_403", {})

    assert sc_network._record_em_403("push2.eastmoney.com") == 1
    assert sc_network._record_em_403("push2ex.eastmoney.com") == 1
    sc_network._reset_em_403("push2his.eastmoney.com")

    assert sc_network._CONSECUTIVE_403 == {"push2ex.eastmoney.com": 1}


def test_corrupt_cross_process_ban_state_fails_closed(monkeypatch, tmp_path):
    ban_file = tmp_path / "em_banned_state"
    ban_file.write_text("{broken", encoding="utf-8")
    monkeypatch.setattr(sc_network, "_EM_BANNED_FILE", str(ban_file))
    monkeypatch.setattr(sc_network, "_EM_BANNED_LOCK_FILE", str(tmp_path / "em_banned.lock"))
    monkeypatch.setattr(sc_network, "_EM_BANNED_CACHE", {"ts": 0.0, "data": {}})
    monkeypatch.setattr(sc_network, "_EM_BANNED_UNTIL", {})

    assert sc_network._em_is_banned("push2.eastmoney.com") is True


def test_concurrent_primary_push2_alias_429_updates_are_merged(monkeypatch, tmp_path):
    ban_file = tmp_path / "em_banned_state"
    monkeypatch.setattr(sc_network, "_EM_BANNED_FILE", str(ban_file))
    monkeypatch.setattr(sc_network, "_EM_BANNED_LOCK_FILE", str(tmp_path / "em_banned.lock"))
    monkeypatch.setattr(sc_network, "_EM_BANNED_CACHE", {"ts": 0.0, "data": {}, "signature": None})
    monkeypatch.setattr(sc_network, "_EM_BANNED_UNTIL", {})

    with ThreadPoolExecutor(max_workers=2) as pool:

        def _mark_group_throttle(domain):
            return sc_network._mark_em_banned(domain, reason="http_429", use_risk_group_scope=True)

        results = list(
            pool.map(
                _mark_group_throttle,
                ("push2.eastmoney.com", "83.push2.eastmoney.com"),
            )
        )

    assert results == [None, None]
    state = json.loads(ban_file.read_text(encoding="utf-8"))
    assert set(state) == {"push2.eastmoney.com"}
    assert state["push2.eastmoney.com"]["level"] == 1
    assert not list(tmp_path.glob("*.tmp"))


@pytest.mark.parametrize(
    ("throttled_host", "throttled_scope", "unaffected_hosts"),
    [
        (
            "push2.eastmoney.com",
            "push2.eastmoney.com",
            ("push2delay.eastmoney.com", "push2ex.eastmoney.com"),
        ),
        (
            "push2delay.eastmoney.com",
            "push2delay.eastmoney.com",
            ("push2.eastmoney.com", "push2ex.eastmoney.com"),
        ),
        (
            "push2ex.eastmoney.com",
            "push2ex.eastmoney.com",
            ("push2.eastmoney.com", "push2delay.eastmoney.com"),
        ),
    ],
)
def test_http_429_cooldowns_are_isolated_by_endpoint_group(
    monkeypatch, tmp_path, throttled_host, throttled_scope, unaffected_hosts
):
    ban_file = tmp_path / "em_banned_state"
    monkeypatch.setattr(sc_network, "_EM_BANNED_FILE", str(ban_file))
    monkeypatch.setattr(sc_network, "_EM_BANNED_LOCK_FILE", str(tmp_path / "em_banned.lock"))
    monkeypatch.setattr(sc_network, "_EM_BANNED_CACHE", {"ts": 0.0, "data": {}, "signature": None})
    monkeypatch.setattr(sc_network, "_EM_BANNED_UNTIL", {})
    monkeypatch.setattr(sc_network, "_em_now", lambda: 1_000.0)

    sc_network._mark_em_banned(throttled_host, reason="http_429", use_risk_group_scope=True)

    assert sc_network._em_is_banned(throttled_host) is True
    assert all(sc_network._em_is_banned(host) is False for host in unaffected_hosts)
    assert set(json.loads(ban_file.read_text(encoding="utf-8"))) == {throttled_scope}


def test_legacy_shared_429_state_is_honored_until_expiry(monkeypatch, tmp_path):
    ban_file = tmp_path / "em_banned_state"
    ban_file.write_text(
        json.dumps(
            {
                "eastmoney_push2": {
                    "until": 1_300.0,
                    "level": 1,
                    "last_incident": 1_000.0,
                    "reason": "http_429",
                }
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(sc_network, "_EM_BANNED_FILE", str(ban_file))
    monkeypatch.setattr(sc_network, "_EM_BANNED_LOCK_FILE", str(tmp_path / "em_banned.lock"))
    monkeypatch.setattr(sc_network, "_EM_BANNED_CACHE", {"ts": 0.0, "data": {}, "signature": None})
    monkeypatch.setattr(sc_network, "_EM_BANNED_UNTIL", {})
    now = [1_000.0]
    monkeypatch.setattr(sc_network, "_em_now", lambda: now[0])

    assert sc_network._em_is_banned("push2delay.eastmoney.com") is True
    now[0] = 1_301.0
    assert sc_network._em_is_banned("push2delay.eastmoney.com") is False


def test_cooldown_escalates_only_after_previous_pause_expires(monkeypatch, tmp_path):
    ban_file = tmp_path / "em_banned_state"
    monkeypatch.setattr(sc_network, "_EM_BANNED_FILE", str(ban_file))
    monkeypatch.setattr(sc_network, "_EM_BANNED_LOCK_FILE", str(tmp_path / "em_banned.lock"))
    monkeypatch.setattr(sc_network, "_EM_BANNED_CACHE", {"ts": 0.0, "data": {}, "signature": None})
    monkeypatch.setattr(sc_network, "_EM_BANNED_UNTIL", {})
    now = [1_000.0]
    monkeypatch.setattr(sc_network, "_em_now", lambda: now[0])

    sc_network._mark_em_banned("push2.eastmoney.com", reason="http_429", use_risk_group_scope=True)
    state = json.loads(ban_file.read_text(encoding="utf-8"))
    assert state["push2.eastmoney.com"]["level"] == 1
    assert state["push2.eastmoney.com"]["until"] == 1_300.0

    now[0] = 1_001.0
    sc_network._mark_em_banned(
        "push2delay.eastmoney.com", reason="http_429", use_risk_group_scope=True
    )
    state = json.loads(ban_file.read_text(encoding="utf-8"))
    assert state["push2.eastmoney.com"]["level"] == 1
    assert state["push2.eastmoney.com"]["until"] == 1_300.0
    assert state["push2delay.eastmoney.com"]["level"] == 1
    assert set(state) == {"push2.eastmoney.com", "push2delay.eastmoney.com"}

    now[0] = 1_301.0
    sc_network._mark_em_banned(
        "83.push2.eastmoney.com", reason="http_429", use_risk_group_scope=True
    )
    state = json.loads(ban_file.read_text(encoding="utf-8"))
    assert state["push2.eastmoney.com"]["level"] == 2
    assert state["push2.eastmoney.com"]["until"] == 2_201.0
    state["push2.eastmoney.com"].update(
        {"until": now[0] - 1, "level": 10**9, "last_incident": now[0] - 10}
    )
    ban_file.write_text(json.dumps(state), encoding="utf-8")
    now[0] = 1_302.0
    sc_network._mark_em_banned("push2.eastmoney.com", reason="http_429", use_risk_group_scope=True)
    state = json.loads(ban_file.read_text(encoding="utf-8"))
    assert state["push2.eastmoney.com"]["until"] - now[0] == sc_network._EM_COOLDOWN_MAX


def test_cooldown_escalation_does_not_cross_signal_types(monkeypatch, tmp_path):
    ban_file = tmp_path / "em_banned_state"
    monkeypatch.setattr(sc_network, "_EM_BANNED_FILE", str(ban_file))
    monkeypatch.setattr(sc_network, "_EM_BANNED_LOCK_FILE", str(tmp_path / "em_banned.lock"))
    monkeypatch.setattr(sc_network, "_EM_BANNED_CACHE", {"ts": 0.0, "data": {}, "signature": None})
    monkeypatch.setattr(sc_network, "_EM_BANNED_UNTIL", {})
    now = [1_000.0]
    monkeypatch.setattr(sc_network, "_em_now", lambda: now[0])

    sc_network._mark_em_banned("push2.eastmoney.com", reason="http_429", use_risk_group_scope=True)
    now[0] = 1_001.0
    sc_network._mark_em_banned(
        "push2delay.eastmoney.com",
        reason="remote_disconnect",
        escalate=False,
    )

    state = json.loads(ban_file.read_text(encoding="utf-8"))
    assert state["push2.eastmoney.com"]["reason"] == "http_429"
    assert state["push2.eastmoney.com"]["level"] == 1
    assert state["push2.eastmoney.com"]["until"] == 1_300.0
    assert state["push2delay.eastmoney.com"]["reason"] == "remote_disconnect"
    assert state["push2delay.eastmoney.com"]["until"] - now[0] == sc_network._EM_DISCONNECT_PAUSE


def test_remote_disconnects_only_cool_their_normalized_host_group(monkeypatch, tmp_path):
    ban_file = tmp_path / "em_banned_state"
    monkeypatch.setattr(sc_network, "_EM_BANNED_FILE", str(ban_file))
    monkeypatch.setattr(sc_network, "_EM_BANNED_LOCK_FILE", str(tmp_path / "em_banned.lock"))
    monkeypatch.setattr(sc_network, "_EM_BANNED_CACHE", {"ts": 0.0, "data": {}, "signature": None})
    monkeypatch.setattr(sc_network, "_EM_BANNED_UNTIL", {})
    now = [1_000.0]
    monkeypatch.setattr(sc_network, "_em_now", lambda: now[0])

    sc_network._record_em_disconnect("push2.eastmoney.com")
    now[0] = 1_100.0
    sc_network._record_em_disconnect("push2delay.eastmoney.com")
    state = json.loads(ban_file.read_text(encoding="utf-8"))
    assert "eastmoney_push2" not in state
    assert set(state) == {"push2.eastmoney.com", "push2delay.eastmoney.com"}
    assert state["push2.eastmoney.com"]["reason"] == "remote_disconnect"
    assert state["push2delay.eastmoney.com"]["reason"] == "remote_disconnect"
    assert state["push2.eastmoney.com"]["until"] < now[0]
    assert state["push2delay.eastmoney.com"]["until"] - now[0] == sc_network._EM_DISCONNECT_PAUSE


def test_persisted_long_disconnect_family_state_is_migrated_to_fixed_short_pause(
    monkeypatch, tmp_path
):
    ban_file = tmp_path / "em_banned_state"
    now = [10_000.0]
    last_incident = now[0] - 60
    ban_file.write_text(
        json.dumps(
            {
                "eastmoney_push2": {
                    "until": last_incident + 6 * 3600 + 45 * 60,
                    "level": 5,
                    "last_incident": last_incident,
                    "reason": "repeated_remote_disconnect",
                }
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(sc_network, "_EM_BANNED_FILE", str(ban_file))
    monkeypatch.setattr(sc_network, "_em_now", lambda: now[0])

    state = sc_network._read_banned_file_unlocked()

    assert (
        state["eastmoney_push2"]["until"]
        == last_incident + sc_network._EM_LEGACY_REMOTE_DISCONNECT_MAX
    )
    assert state["eastmoney_push2"]["level"] == 1
    assert state["eastmoney_push2"]["reason"] == "repeated_remote_disconnect"
    assert json.loads(ban_file.read_text(encoding="utf-8")) == state


def test_retry_after_seconds_and_http_date_are_parsed_and_used(monkeypatch, tmp_path):
    ban_file = tmp_path / "em_banned_state"
    monkeypatch.setattr(sc_network, "_EM_BANNED_FILE", str(ban_file))
    monkeypatch.setattr(sc_network, "_EM_BANNED_LOCK_FILE", str(tmp_path / "em_banned.lock"))
    monkeypatch.setattr(sc_network, "_EM_BANNED_CACHE", {"ts": 0.0, "data": {}, "signature": None})
    monkeypatch.setattr(sc_network, "_EM_BANNED_UNTIL", {})
    now = datetime(2026, 11, 26, 12, 0, tzinfo=timezone.utc).timestamp()
    monkeypatch.setattr(sc_network, "_em_now", lambda: now)
    retry_at = format_datetime(datetime.fromtimestamp(now + 90, timezone.utc), usegmt=True)

    assert sc_network._parse_retry_after_seconds("45", now=now) == 45.0
    assert sc_network._parse_retry_after_seconds(retry_at, now=now) == 90.0
    assert sc_network._parse_retry_after_seconds("invalid", now=now) is None

    sc_network._mark_em_banned(
        "push2.eastmoney.com",
        reason="http_429",
        use_risk_group_scope=True,
        retry_after=retry_at,
    )
    state = json.loads(ban_file.read_text(encoding="utf-8"))
    assert state["push2.eastmoney.com"]["until"] == now + 90


def test_later_retry_after_extends_an_active_cooldown_without_escalating(monkeypatch, tmp_path):
    ban_file = tmp_path / "em_banned_state"
    monkeypatch.setattr(sc_network, "_EM_BANNED_FILE", str(ban_file))
    monkeypatch.setattr(sc_network, "_EM_BANNED_LOCK_FILE", str(tmp_path / "em_banned.lock"))
    monkeypatch.setattr(sc_network, "_EM_BANNED_CACHE", {"ts": 0.0, "data": {}, "signature": None})
    monkeypatch.setattr(sc_network, "_EM_BANNED_UNTIL", {})
    now = [1_000.0]
    monkeypatch.setattr(sc_network, "_em_now", lambda: now[0])

    sc_network._mark_em_banned("push2.eastmoney.com", reason="http_429", use_risk_group_scope=True)
    now[0] = 1_001.0
    sc_network._mark_em_banned(
        "push2.eastmoney.com",
        reason="http_429",
        use_risk_group_scope=True,
        retry_after="600",
    )

    state = json.loads(ban_file.read_text(encoding="utf-8"))
    assert state["push2.eastmoney.com"]["level"] == 1
    assert state["push2.eastmoney.com"]["until"] == 1_601.0


def test_legacy_push2_timestamps_migrate_with_primary_alias_scope(monkeypatch, tmp_path):
    ban_file = tmp_path / "em_banned_state"
    now = time.time()
    legacy_until = now + 20 * 60 * 60
    ban_file.write_text(
        json.dumps(
            {
                "push2.eastmoney.com": legacy_until,
                "push2delay.eastmoney.com": legacy_until - 30,
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(sc_network, "_EM_BANNED_FILE", str(ban_file))

    state = sc_network._read_banned_file_unlocked()

    assert set(state) == {"eastmoney_push2", "push2delay.eastmoney.com"}
    assert state["eastmoney_push2"]["reason"] == "legacy_timestamp_state"
    assert 0 < state["eastmoney_push2"]["until"] - now <= sc_network._EM_COOLDOWN_BASE + 1
    assert state["push2delay.eastmoney.com"]["reason"] == "legacy_timestamp_state"
    assert 0 < state["push2delay.eastmoney.com"]["until"] - now <= sc_network._EM_COOLDOWN_BASE + 1
    assert json.loads(ban_file.read_text(encoding="utf-8")) == state


def test_three_consecutive_403_cools_only_the_endpoint_group(monkeypatch, tmp_path):
    ban_file = tmp_path / "em_banned_state"
    monkeypatch.setattr(sc_network, "_EM_BANNED_FILE", str(ban_file))
    monkeypatch.setattr(sc_network, "_EM_BANNED_LOCK_FILE", str(tmp_path / "em_banned.lock"))
    monkeypatch.setattr(sc_network, "_EM_BANNED_CACHE", {"ts": 0.0, "data": {}, "signature": None})
    monkeypatch.setattr(sc_network, "_EM_BANNED_UNTIL", {})
    monkeypatch.setattr(sc_network, "_CONSECUTIVE_403", {})

    for _ in range(3):
        sc_network._record_em_403("push2ex.eastmoney.com")

    assert sc_network._em_is_banned("push2ex.eastmoney.com") is True
    assert sc_network._em_is_banned("push2delay.eastmoney.com") is False
    assert sc_network._em_is_banned("push2.eastmoney.com") is False


def test_ban_cache_does_not_pair_old_data_with_new_file_signature(monkeypatch, tmp_path):
    ban_file = tmp_path / "em_banned_state"
    lock_file = tmp_path / "em_banned.lock"
    before = {
        "before": {
            "until": time.time() + 60,
            "level": 1,
            "last_incident": time.time(),
            "reason": "test",
        }
    }
    after = {
        "after-write": {
            "until": time.time() + 90,
            "level": 1,
            "last_incident": time.time(),
            "reason": "test",
        }
    }
    ban_file.write_text(json.dumps(before), encoding="utf-8")
    monkeypatch.setattr(sc_network, "_EM_BANNED_FILE", str(ban_file))
    monkeypatch.setattr(sc_network, "_EM_BANNED_LOCK_FILE", str(lock_file))
    monkeypatch.setattr(sc_network, "_EM_BANNED_CACHE", {"ts": 0.0, "data": {}, "signature": None})
    original_release = sc_network._file_lock_release
    replaced = False

    def release_then_replace(path):
        nonlocal replaced
        original_release(path)
        if path == str(lock_file) and not replaced:
            replaced = True
            ban_file.write_text(json.dumps(after), encoding="utf-8")

    monkeypatch.setattr(sc_network, "_file_lock_release", release_then_replace)

    assert sc_network._load_banned_file() == before
    assert sc_network._load_banned_file() == after


def test_stock_changes_uses_limited_push2ex_transport_with_one_transient_retry(monkeypatch):
    from datetime import date

    from stock_common import stock_calendar
    from stock_common.sc_datasource import _quotes

    calls = []

    def fake_quick_request(*args, **kwargs):
        calls.append((args, kwargs))
        return None

    monkeypatch.setattr(sc_network, "_quick_request", fake_quick_request)
    monkeypatch.setattr(stock_calendar, "get_last_trading_day", lambda: date(2026, 12, 8))

    result = _quotes.get_stock_changes("rate-limit-retry-policy-test")

    assert result == []
    assert len(calls) == 1
    args, kwargs = calls[0]
    assert args[0] == "https://push2ex.eastmoney.com/getAllStockChanges"
    assert kwargs["max_retries"] == 2


def test_em_sync_gate_passes_push2_family_policy(monkeypatch):
    calls = []

    def fake_process_rate_limit_wait(*args, **kwargs):
        calls.append((args, kwargs))
        return 0.0

    monkeypatch.setattr(
        sc_network._network_limits, "process_rate_limit_wait", fake_process_rate_limit_wait
    )

    assert sc_network._em_wait_process_interval("push2his.eastmoney.com") == 0.0

    args, _kwargs = calls[0]
    assert args[2] == "push2.eastmoney.com"
    assert args[3] == pytest.approx(4.0)


def test_em_async_gate_uses_same_risk_group_scheduler(monkeypatch):
    calls = []

    def fake_process_rate_limit_wait(*args, **kwargs):
        calls.append((args, kwargs))
        return 0.0

    monkeypatch.setattr(
        sc_network._network_limits, "process_rate_limit_wait", fake_process_rate_limit_wait
    )
    monkeypatch.setattr(sc_network.asyncio, "to_thread", _immediate_to_thread)

    _run_coroutine_without_event_loop(
        sc_network._em_wait_process_interval_async("push2ex.eastmoney.com")
    )

    assert len(calls) == 1
    args, _kwargs = calls[0]
    assert args[2] == "push2ex.eastmoney.com"
    assert args[3] == pytest.approx(1.0 / 0.6)


@pytest.mark.asyncio
async def test_async_remote_disconnect_stops_retries(monkeypatch):
    import aiohttp
    import asyncio
    from unittest.mock import Mock

    class FailingSession:
        def __init__(self):
            self.calls = 0

        def get(self, *_args, **_kwargs):
            self.calls += 1
            raise aiohttp.ServerDisconnectedError("Server disconnected")

    async def no_sleep(_seconds):
        return None

    session = FailingSession()
    circuit = Mock(state="closed")
    record_disconnect = Mock()
    monkeypatch.setattr(sc_network, "_ensure_async_locks", lambda: None)
    monkeypatch.setattr(sc_network, "_em_async_lock", asyncio.Lock())
    monkeypatch.setattr(sc_network, "_em_async_last_request", 0.0)
    monkeypatch.setattr(sc_network, "_EM_LAST_CALL", [0.0])
    monkeypatch.setattr(sc_network.asyncio, "sleep", no_sleep)
    monkeypatch.setattr(sc_network, "_em_wait_process_interval_async", no_sleep)
    monkeypatch.setattr(sc_network, "_em_is_banned", lambda _domain: False)
    monkeypatch.setattr(sc_network, "_record_em_disconnect", record_disconnect)
    monkeypatch.setattr(sc_network, "get_domain_circuit_breaker", lambda _domain: circuit)

    result = await sc_network._async_quick_request(
        session,
        "https://push2delay.eastmoney.com/api/qt/stock/get",
        max_retries=3,
    )

    assert result is None
    assert session.calls == 1
    record_disconnect.assert_called_once_with("push2delay.eastmoney.com")
    circuit._on_failure.assert_not_called()


@pytest.mark.asyncio
async def test_async_dns_failure_retries_without_ban_or_circuit_failure(monkeypatch):
    import aiohttp
    import asyncio
    import socket
    from unittest.mock import Mock

    class DnsFailure(aiohttp.ClientError):
        def __init__(self):
            super().__init__("connector error")
            self.os_error = socket.gaierror("name or service not known")

    class FailingSession:
        def __init__(self):
            self.calls = 0

        def get(self, *_args, **_kwargs):
            self.calls += 1
            raise DnsFailure()

    async def no_sleep(_seconds):
        return None

    session = FailingSession()
    circuit = Mock(state="closed")
    record_disconnect = Mock()
    monkeypatch.setattr(sc_network, "_ensure_async_locks", lambda: None)
    monkeypatch.setattr(sc_network, "_em_async_lock", asyncio.Lock())
    monkeypatch.setattr(sc_network, "_em_async_last_request", 0.0)
    monkeypatch.setattr(sc_network, "_EM_LAST_CALL", [0.0])
    monkeypatch.setattr(sc_network.asyncio, "sleep", no_sleep)
    monkeypatch.setattr(sc_network, "_em_wait_process_interval_async", no_sleep)
    monkeypatch.setattr(sc_network, "_em_is_banned", lambda _domain: False)
    monkeypatch.setattr(sc_network, "_record_em_disconnect", record_disconnect)
    monkeypatch.setattr(sc_network, "get_domain_circuit_breaker", lambda _domain: circuit)

    result = await sc_network._async_quick_request(
        session,
        "https://push2.eastmoney.com/api/qt/stock/get",
        max_retries=2,
    )

    assert result is None
    assert session.calls == 2
    record_disconnect.assert_not_called()
    circuit._on_failure.assert_not_called()


def test_peer_disconnect_log_does_not_claim_provider_ban(monkeypatch, tmp_path):
    ban_file = tmp_path / "em_banned_state"
    monkeypatch.setattr(sc_network, "_EM_BANNED_FILE", str(ban_file))
    monkeypatch.setattr(sc_network, "_EM_BANNED_LOCK_FILE", str(tmp_path / "em_banned.lock"))
    monkeypatch.setattr(
        sc_network,
        "_EM_BANNED_CACHE",
        {"ts": 0.0, "data": {}, "signature": None},
    )
    monkeypatch.setattr(sc_network, "_EM_BANNED_UNTIL", {})
    monkeypatch.setattr(sc_network, "_em_now", lambda: 1_000.0)

    sc_network._mark_em_banned(
        "push2delay.eastmoney.com",
        reason="remote_disconnect",
        escalate=False,
    )

    message = sc_network._biz_logger.warning.call_args.args[0]
    assert "无 HTTP 状态的远端断连" in message
    assert "本地保护性冷却" in message
    assert "上游风控冷却" not in message
    assert "IP 封禁" not in message


def test_disconnect_wait_does_not_shorten_explicit_rejection(monkeypatch, tmp_path):
    monkeypatch.setattr(sc_network, "_EM_BANNED_FILE", str(tmp_path / "ban"))
    monkeypatch.setattr(sc_network, "_EM_BANNED_LOCK_FILE", str(tmp_path / "lock"))
    monkeypatch.setattr(sc_network, "_EM_BANNED_CACHE", {"ts": 0.0, "data": {}, "signature": None})
    monkeypatch.setattr(sc_network, "_EM_BANNED_UNTIL", {})
    monkeypatch.setattr(sc_network, "_em_now", lambda: 1000.0)
    host = "push2delay.eastmoney.com"
    sc_network._record_em_disconnect(host)
    assert sc_network._em_disconnect_recovery_wait(host) == sc_network._EM_DISCONNECT_PAUSE
    sc_network._mark_em_banned(
        host, reason="http_429", use_risk_group_scope=True, retry_after="600"
    )
    assert sc_network._em_disconnect_recovery_wait(host) is None
    assert sc_network._load_banned_file()[host]["until"] == 1600.0
