from scripts.capture_em_recovery import EastmoneyCaptureRecovery
from scripts.capture_field_probe import _request_is_rate_limited


def test_transport_recovery_is_bounded_and_success_resets_streak():
    sleeps = []
    policy = EastmoneyCaptureRecovery(_request_is_rate_limited, sleeps.append)
    failure = {"kind": "connection_error", "attempts": 1}
    for _ in range(2):
        policy.observe(failure)
        assert policy.before_request() is None
    policy.observe({}, success=True)
    for _ in range(3):
        policy.observe(failure)
    assert policy.before_request() is None
    assert sleeps == [45.0]
    for _ in range(3):
        policy.observe(failure)
    assert policy.before_request() is not None
    assert sleeps == [45.0]


def test_explicit_or_local_protection_is_terminal():
    for kind in ("http_403", "http_429", "provider_cooldown", "circuit_open"):
        sleeps = []
        policy = EastmoneyCaptureRecovery(_request_is_rate_limited, sleeps.append)
        policy.observe({"kind": kind})
        assert policy.before_request() is not None
        assert not sleeps


def test_dns_preflight_does_not_count_as_remote_failure():
    policy = EastmoneyCaptureRecovery(_request_is_rate_limited, lambda _: None)
    policy.observe({"kind": "connection_error", "attempts": 0})
    assert policy.failures == 0
