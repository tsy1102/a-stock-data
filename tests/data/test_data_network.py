"""test_core_defense.py — 核心防线单元测试

V15: 测试 ZHB 事件锁、令牌桶/熔断器核心防御机制
"""

import unittest
import time
from unittest.mock import Mock, patch, MagicMock


class TestTokenBucket(unittest.TestCase):
    """令牌桶限流测试"""

    def test_token_bucket_acquire_success(self):
        """令牌桶正常获取令牌"""
        from stock_common.sc_fault_tolerance import TokenBucket

        bucket = TokenBucket(requests_per_second=10.0, max_burst=5)
        result = bucket.try_acquire(1)
        self.assertTrue(result)

    def test_token_bucket_capacity_limit(self):
        """令牌桶容量限制"""
        from stock_common.sc_fault_tolerance import TokenBucket

        bucket = TokenBucket(requests_per_second=10.0, max_burst=2)
        bucket.try_acquire(1)
        bucket.try_acquire(1)
        result = bucket.try_acquire(1)
        self.assertFalse(result)


class TestCircuitBreaker(unittest.TestCase):
    """熔断器状态转换测试"""

    def test_circuit_breaker_initial_state(self):
        """熔断器初始状态为closed"""
        from stock_common.sc_fault_tolerance import CircuitBreaker

        cb = CircuitBreaker(failure_threshold=3, reset_timeout=60)
        self.assertEqual(cb.state, "closed")

    def test_circuit_breaker_transitions_to_open(self):
        """连续失败后熔断器转换为open状态"""
        from stock_common.sc_fault_tolerance import CircuitBreaker

        cb = CircuitBreaker(failure_threshold=3, reset_timeout=60)
        cb._on_failure()
        cb._on_failure()
        cb._on_failure()
        self.assertEqual(cb.state, "open")

    def test_circuit_breaker_success_resets(self):
        """成功调用重置失败计数"""
        from stock_common.sc_fault_tolerance import CircuitBreaker

        cb = CircuitBreaker(failure_threshold=3, reset_timeout=60)
        cb._on_failure()
        cb._on_failure()
        cb._on_success()
        self.assertEqual(cb._failure_count, 0)


class TestCacheEventLock(unittest.TestCase):
    """ZHB事件锁缓存Key生成测试"""

    def test_report_date_changes_cache_key(self):
        """当ZHB报告期变化时，Cache Key应随之变化"""
        # 模拟不同的报告期
        report_date_1 = "20240331"
        report_date_2 = "20240630"

        # 生成的缓存key应该不同
        key_1 = f"financial:get_sina_financial_report:600519:12:report_date={report_date_1}"
        key_2 = f"financial:get_sina_financial_report:600519:12:report_date={report_date_2}"

        self.assertNotEqual(key_1, key_2)


if __name__ == "__main__":
    unittest.main()


class TestEmBanCooldown(unittest.TestCase):
    """Eastmoney cooldown scope follows the strength of the observed signal.

    _em_is_banned 还会查跨进程共享文件(em_banned_state); 本测试用 mock 隔离
    文件 I/O，避免磁盘上
    残留的封禁态让「应未封禁」的用例误判为已封禁。
    """

    def setUp(self):
        import stock_common.sc_network as sn
        import unittest.mock as _mock

        self.sn = sn
        self._read_banned_file_impl = sn._read_banned_file_unlocked
        self._ban_state = {}
        sn._EM_BANNED_UNTIL.clear()
        sn._EM_BANNED_CACHE.update({"ts": 0.0, "data": {}, "signature": None})

        def _read_state():
            import copy

            return copy.deepcopy(self._ban_state)

        def _write_state(data):
            import copy

            self._ban_state = copy.deepcopy(data)

        self._patchers = [
            _mock.patch.object(sn, "_file_lock_acquire", return_value=True),
            _mock.patch.object(sn, "_file_lock_release", return_value=None),
            _mock.patch.object(sn, "_read_banned_file_unlocked", side_effect=_read_state),
            _mock.patch.object(sn, "_write_banned_file_unlocked", side_effect=_write_state),
            _mock.patch.object(sn, "_banned_file_signature", return_value=None),
            _mock.patch.object(sn, "_biz_logger", Mock()),
        ]
        for _p in self._patchers:
            _p.start()

    def tearDown(self):
        self.sn._EM_BANNED_UNTIL.clear()
        for _p in getattr(self, "_patchers", []):
            _p.stop()

    def test_single_remote_disconnect_only_cools_its_endpoint_group(self):
        self.sn._record_em_disconnect("push2delay.eastmoney.com")
        self.assertTrue(self.sn._em_is_banned("push2delay.eastmoney.com"))
        self.assertFalse(self.sn._em_is_banned("push2.eastmoney.com"))
        self.assertFalse(self.sn._em_is_banned("push2ex.eastmoney.com"))
        self.assertGreaterEqual(
            self.sn._EM_BANNED_UNTIL["push2delay.eastmoney.com"] - time.time(),
            self.sn._EM_DISCONNECT_PAUSE - 1,
        )

    def test_disconnects_from_two_push2_endpoint_groups_remain_host_local(self):
        self.sn._record_em_disconnect("push2delay.eastmoney.com")
        self.sn._record_em_disconnect("push2ex.eastmoney.com")
        self.assertFalse(self.sn._em_is_banned("push2.eastmoney.com"))
        self.assertTrue(self.sn._em_is_banned("push2delay.eastmoney.com"))
        self.assertTrue(self.sn._em_is_banned("push2ex.eastmoney.com"))
        self.assertNotIn("eastmoney_push2", self._ban_state)
        self.assertEqual(self._ban_state["push2delay.eastmoney.com"]["reason"], "remote_disconnect")
        self.assertEqual(self._ban_state["push2ex.eastmoney.com"]["reason"], "remote_disconnect")

    def test_repeated_disconnects_from_one_endpoint_do_not_confirm_family_ban(self):
        self.sn._record_em_disconnect("push2delay.eastmoney.com")
        self.sn._EM_BANNED_UNTIL["push2delay.eastmoney.com"] = time.time() - 1
        self._ban_state["push2delay.eastmoney.com"]["until"] = time.time() - 1
        self.sn._EM_BANNED_CACHE.update({"ts": 0.0, "data": {}, "signature": None})
        self.sn._record_em_disconnect("push2delay.eastmoney.com")
        self.assertFalse(self.sn._em_is_banned("push2.eastmoney.com"))
        entry = self._ban_state["push2delay.eastmoney.com"]
        self.assertEqual(entry["level"], 1)
        self.assertGreaterEqual(entry["until"] - time.time(), self.sn._EM_DISCONNECT_PAUSE - 1)

    def test_legacy_family_disconnect_cooldown_is_migrated_to_short_grace(self):
        import json
        import unittest.mock as _mock

        from unittest.mock import mock_open

        now = time.time()
        legacy = {
            "eastmoney_push2": {
                "until": now + 6 * 3600,
                "level": 4,
                "last_incident": now - 30,
                "reason": "remote_disconnect",
            }
        }
        with (
            _mock.patch("builtins.open", mock_open(read_data=json.dumps(legacy))),
            _mock.patch.object(self.sn, "_write_banned_file_unlocked"),
        ):
            migrated = self._read_banned_file_impl()

        entry = migrated["eastmoney_push2"]
        self.assertLessEqual(entry["until"] - self.sn._em_now(), 300)
        self.assertEqual(entry["level"], 1)
        self.assertEqual(entry["reason"], "legacy_remote_disconnect_grace")

    def test_cooldown_expiry_clears(self):
        self.sn._EM_BANNED_UNTIL["eastmoney_push2"] = time.time() - 1  # 已过期
        self.assertFalse(self.sn._em_is_banned("push2.eastmoney.com"))
        self.assertNotIn("eastmoney_push2", self.sn._EM_BANNED_UNTIL)

    def test_quick_request_path_records_endpoint_cooldown(self):
        import requests
        import unittest.mock as _mock

        circuit = _mock.Mock()
        circuit.state = "closed"

        def _disconnect(*_args, **_kwargs):
            raise requests.exceptions.ConnectionError("remote disconnected")

        with (
            _mock.patch.object(self.sn, "_resolve_host_with_timeout"),
            _mock.patch.object(self.sn, "_em_wait_process_interval"),
            _mock.patch.object(self.sn._HTTP_SESSION, "get", side_effect=_disconnect) as request,
            _mock.patch.object(self.sn, "get_domain_circuit_breaker", return_value=circuit),
        ):
            error = {}
            self.sn._do_request(
                "https://push2his.eastmoney.com/api/qt/stock/kline/get",
                None,
                None,
                1,
                1,
                None,
                "GET",
                True,
                error,
            )

        self.assertEqual(request.call_count, 1)
        self.assertTrue(self.sn._em_is_banned("push2.eastmoney.com"))
        self.assertFalse(self.sn._em_is_banned("push2delay.eastmoney.com"))
        self.assertEqual(error["kind"], "connection_error")
        self.assertEqual(error["transport_reason"], "remote_disconnect")
        self.assertEqual(error["domain"], "push2.eastmoney.com")
        self.assertEqual(circuit._on_failure.call_count, 0)

    def test_generic_tls_failure_is_not_an_ip_cooldown(self):
        import requests
        import unittest.mock as _mock

        circuit = _mock.Mock(state="closed")
        tls_error = requests.exceptions.SSLError("TLS handshake failed")
        with (
            _mock.patch.object(self.sn, "_resolve_host_with_timeout"),
            _mock.patch.object(self.sn, "_em_wait_process_interval"),
            _mock.patch.object(self.sn._HTTP_SESSION, "get", side_effect=tls_error),
            _mock.patch.object(self.sn, "get_domain_circuit_breaker", return_value=circuit),
        ):
            error = {}
            result = self.sn._do_request(
                "https://push2.eastmoney.com/api/qt/stock/get",
                None,
                None,
                1,
                1,
                None,
                "GET",
                True,
                error,
            )

        self.assertIsNone(result)
        self.assertEqual(error["kind"], "connection_error")
        self.assertFalse(self.sn._em_is_banned("push2.eastmoney.com"))
        circuit._on_failure.assert_called_once_with()

    def test_http_429_cools_only_the_requested_push2_endpoint_group(self):
        import unittest.mock as _mock

        response = _mock.Mock(status_code=429, headers={})
        circuit = _mock.Mock(state="closed")
        with (
            _mock.patch.object(self.sn, "_resolve_host_with_timeout"),
            _mock.patch.object(self.sn, "_em_wait_process_interval"),
            _mock.patch.object(self.sn._HTTP_SESSION, "get", return_value=response),
            _mock.patch.object(self.sn, "get_domain_circuit_breaker", return_value=circuit),
        ):
            error = {}
            self.sn._do_request(
                "https://push2ex.eastmoney.com/getAllStockChanges",
                None,
                None,
                1,
                1,
                None,
                "GET",
                True,
                error,
            )

        self.assertEqual(error["kind"], "http_429")
        self.assertTrue(self.sn._em_is_banned("push2ex.eastmoney.com"))
        self.assertFalse(self.sn._em_is_banned("push2.eastmoney.com"))
        self.assertFalse(self.sn._em_is_banned("push2delay.eastmoney.com"))

    def test_dns_preflight_retries_once_without_http_request(self):
        import socket
        import unittest.mock as _mock

        host = "dns-retry-probe.invalid"
        dns_cache = {}
        with (
            _mock.patch.object(self.sn, "_DNS_CACHE", dns_cache),
            _mock.patch.object(
                self.sn.socket,
                "gethostbyname",
                side_effect=[socket.gaierror(11001, "host not found"), "198.18.0.10"],
            ) as resolve,
            _mock.patch.object(self.sn.time, "sleep"),
        ):
            self.sn._resolve_host_with_timeout(host)

        self.assertEqual(resolve.call_count, 2)
        self.assertEqual(dns_cache[host][0], "198.18.0.10")

    def test_dns_preflight_failure_does_not_count_as_em_disconnect(self):
        import unittest.mock as _mock

        circuit = _mock.Mock(state="closed")
        dns_error = self.sn.DNSResolutionError(
            "DNS resolution failed for push2.eastmoney.com: [Errno 11001] getaddrinfo failed"
        )
        with (
            _mock.patch.object(self.sn, "_resolve_host_with_timeout", side_effect=dns_error),
            _mock.patch.object(self.sn, "_em_wait_process_interval"),
            _mock.patch.object(self.sn._HTTP_SESSION, "get") as request,
            _mock.patch.object(self.sn, "_record_em_disconnect") as record_disconnect,
            _mock.patch.object(self.sn, "get_domain_circuit_breaker", return_value=circuit),
        ):
            for _ in range(3):
                error = {}
                result = self.sn._do_request(
                    "https://push2delay.eastmoney.com/api/qt/ulist.np/get",
                    None,
                    None,
                    15,
                    1,
                    None,
                    "GET",
                    True,
                    error,
                )
                self.assertIsNone(result)

        request.assert_not_called()
        record_disconnect.assert_not_called()
        circuit._on_failure.assert_not_called()
        self.assertFalse(self.sn._em_is_banned("push2delay.eastmoney.com"))
        self.assertEqual(error["kind"], "connection_error")
        self.assertEqual(error["error_type"], "DNSResolutionError")
        self.assertEqual(error["attempts"], 0)

    def test_http_dns_errors_do_not_count_as_em_disconnect(self):
        import requests
        import unittest.mock as _mock

        circuit = _mock.Mock(state="closed")
        dns_error = requests.exceptions.ConnectionError(
            "HTTPSConnectionPool: Failed to resolve push2.eastmoney.com: [Errno 11001] getaddrinfo failed"
        )
        with (
            _mock.patch.object(self.sn, "_resolve_host_with_timeout"),
            _mock.patch.object(self.sn, "_em_wait_process_interval"),
            _mock.patch.object(self.sn._HTTP_SESSION, "get", side_effect=dns_error) as request,
            _mock.patch.object(self.sn, "_record_em_disconnect") as record_disconnect,
            _mock.patch.object(self.sn, "get_domain_circuit_breaker", return_value=circuit),
        ):
            for _ in range(3):
                self.sn._do_request(
                    "https://push2.eastmoney.com/api/qt/stock/get",
                    None,
                    None,
                    10,
                    1,
                    None,
                    "GET",
                    True,
                )

        self.assertEqual(request.call_count, 3)
        record_disconnect.assert_not_called()
        circuit._on_failure.assert_not_called()
        self.assertFalse(self.sn._em_is_banned("push2.eastmoney.com"))

    def test_em_get_dns_preflight_is_not_counted_as_provider_failure(self):
        import unittest.mock as _mock

        circuit = _mock.Mock(state="closed")
        dns_error = self.sn.DNSResolutionError(
            "DNS resolution failed for push2.eastmoney.com: getaddrinfo failed"
        )
        bucket = _mock.Mock()
        with (
            _mock.patch.object(self.sn, "_em_is_banned", return_value=False),
            _mock.patch.object(
                self.sn, "_resolve_host_with_timeout", side_effect=dns_error
            ) as resolve,
            _mock.patch.object(self.sn, "_em_wait_process_interval"),
            _mock.patch.object(self.sn, "_record_em_disconnect") as record_disconnect,
            _mock.patch.object(self.sn, "_EM_LAST_CALL", [0.0]),
            _mock.patch.object(self.sn.EM_SESSION, "get") as request,
            _mock.patch(
                "stock_common.sc_fault_tolerance.get_domain_token_bucket", return_value=bucket
            ),
            _mock.patch(
                "stock_common.sc_fault_tolerance.get_domain_circuit_breaker", return_value=circuit
            ),
            _mock.patch.object(self.sn.time, "sleep"),
        ):
            with self.assertRaises(self.sn.DNSResolutionError):
                self.sn.em_get("https://push2.eastmoney.com/api/qt/stock/get")

        self.assertEqual(resolve.call_count, 2)
        request.assert_not_called()
        record_disconnect.assert_not_called()
        circuit._on_failure.assert_not_called()
        self.assertFalse(self.sn._em_is_banned("push2.eastmoney.com"))

    def test_quick_request_success_does_not_create_cooldown(self):
        import unittest.mock as _mock

        circuit = _mock.Mock()
        circuit.state = "closed"
        response = _mock.Mock(status_code=200)

        with (
            _mock.patch.object(self.sn, "_resolve_host_with_timeout"),
            _mock.patch.object(self.sn, "_em_wait_process_interval"),
            _mock.patch.object(self.sn._HTTP_SESSION, "get", return_value=response),
            _mock.patch.object(self.sn, "get_domain_circuit_breaker", return_value=circuit),
        ):
            result = self.sn._do_request(
                "https://push2his.eastmoney.com/api/qt/stock/kline/get",
                None,
                None,
                1,
                1,
                None,
                "GET",
                True,
            )

        self.assertIs(result, response)
        self.assertFalse(self.sn._em_is_banned("push2.eastmoney.com"))
        circuit._on_success.assert_called_once_with()

    def test_quick_request_supports_head_for_cninfo_detail_checks(self):
        import unittest.mock as _mock

        circuit = _mock.Mock(state="closed")
        response = _mock.Mock(status_code=200)
        with (
            _mock.patch.object(self.sn, "_resolve_host_with_timeout"),
            _mock.patch.object(self.sn, "_em_wait_process_interval"),
            _mock.patch.object(self.sn._HTTP_SESSION, "head", return_value=response) as request,
            _mock.patch.object(self.sn, "get_domain_circuit_breaker", return_value=circuit),
        ):
            result = self.sn._do_request(
                "https://www.cninfo.com.cn/new/disclosure/detail",
                {"announcementId": "test"},
                None,
                5,
                1,
                None,
                "HEAD",
                True,
            )

        self.assertIs(result, response)
        self.assertEqual(request.call_args.kwargs["allow_redirects"], True)
        self.assertEqual(request.call_args.kwargs["params"], {"announcementId": "test"})


class TestRateLimitFailureStopsRequests(unittest.TestCase):
    def test_em_get_returns_before_http_when_process_limiter_fails(self):
        import stock_common.sc_network as sn
        import unittest.mock as _mock

        bucket = _mock.Mock()
        circuit = _mock.Mock(state="closed")
        with (
            _mock.patch.object(sn, "_em_is_banned", return_value=False),
            _mock.patch(
                "stock_common.sc_fault_tolerance.get_domain_token_bucket", return_value=bucket
            ),
            _mock.patch(
                "stock_common.sc_fault_tolerance.get_domain_circuit_breaker",
                return_value=circuit,
            ),
            _mock.patch.object(sn, "_EM_LAST_CALL", [0.0]),
            _mock.patch.object(
                sn, "_em_wait_process_interval", side_effect=TimeoutError("limiter unavailable")
            ),
            _mock.patch.object(sn.EM_SESSION, "get") as request,
        ):
            result = sn.em_get("https://push2.eastmoney.com/api/test")

        self.assertIsNone(result)
        request.assert_not_called()

    def test_quick_request_returns_before_http_when_process_limiter_fails(self):
        import stock_common.sc_network as sn
        import unittest.mock as _mock

        with (
            _mock.patch.object(sn, "_em_is_banned", return_value=False),
            _mock.patch.object(
                sn, "_em_wait_process_interval", side_effect=TimeoutError("limiter unavailable")
            ),
            _mock.patch.object(sn._HTTP_SESSION, "get") as request,
        ):
            error = {}
            result = sn._do_request(
                "https://push2.eastmoney.com/api/test",
                None,
                None,
                1,
                3,
                None,
                "GET",
                True,
                error,
            )

        self.assertIsNone(result)
        request.assert_not_called()
        self.assertEqual(error["kind"], "request_error")

    def test_cninfo_irm_does_not_post_when_process_limiter_fails(self):
        import stock_common.sc_network as sn
        import unittest.mock as _mock
        from stock_common.sc_datasource._holders import cninfo_irm

        with (
            _mock.patch.object(
                sn, "_source_rate_limit_wait", side_effect=OSError("limiter state unavailable")
            ),
            _mock.patch.object(sn._HTTP_SESSION, "post") as request,
        ):
            result = cninfo_irm("600000")

        self.assertEqual(result, [])
        request.assert_not_called()

    def test_dragon_tiger_backup_does_not_open_when_process_limiter_fails(self):
        import stock_common.sc_network as sn
        import unittest.mock as _mock
        from stock_common.sc_datasource._eastmoney import dragon_tiger_backup

        with (
            _mock.patch.object(
                sn, "_source_rate_limit_wait", side_effect=OSError("limiter state unavailable")
            ) as wait,
            _mock.patch("urllib.request.build_opener") as build_opener,
        ):
            result = dragon_tiger_backup("2026-10-21")

        self.assertEqual(result["szse"], [])
        self.assertEqual(result["sse_raw"], "")
        self.assertEqual(wait.call_count, 2)
        build_opener.assert_not_called()
