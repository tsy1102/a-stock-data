from concurrent.futures import ThreadPoolExecutor
import signal
from types import SimpleNamespace

from core import tdx_client


def test_tdx_bar_timeout_from_worker_uses_thread_fallback_when_signals_exist(monkeypatch):
    # Exercise a POSIX capability set even on the usual Windows test host.
    monkeypatch.setattr(signal, "SIGALRM", 14, raising=False)
    monkeypatch.setattr(signal, "ITIMER_REAL", 0, raising=False)

    def not_from_worker(*_args):
        raise ValueError("signals only work in the main thread")

    monkeypatch.setattr(signal, "signal", not_from_worker)
    monkeypatch.setattr(signal, "setitimer", not_from_worker, raising=False)
    fake_client = SimpleNamespace(bars=lambda **kwargs: kwargs)

    with ThreadPoolExecutor(1) as pool:
        result = pool.submit(tdx_client._tdx_bars_with_timeout, fake_client, "600519", 9, 12)
        assert result.result(timeout=3) == {
            "symbol": "600519",
            "frequency": 9,
            "start": 0,
            "offset": 12,
        }
