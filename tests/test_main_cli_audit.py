"""Offline checks for the CLI's no-work and child cancellation behavior."""

import asyncio
import sys
import time
from types import SimpleNamespace

import pytest

import main


@pytest.mark.parametrize(
    ("arguments", "status"),
    [
        ([], 0),
        (["--ful"], 2),
        (["--ful", "600519"], 2),
        (["--sht", "not-a-code"], 2),
        (["--all"], 2),
    ],
)
def test_cli_no_runnable_work_returns_correct_status(arguments, status, monkeypatch, capsys):
    def no_output_directory(_):
        pytest.fail("a no-work invocation need not create an output directory")

    monkeypatch.setattr(sys, "argv", ["main.py", *arguments])
    monkeypatch.setattr(main, "ensure_output_dir", no_output_directory)
    monkeypatch.setattr(main, "check_dependencies", lambda: pytest.fail("unneeded preflight"))
    with pytest.raises(SystemExit) as error:
        main.main()
    assert error.value.code == status
    output = capsys.readouterr().out
    assert "没有可运行的脚本" in output
    if "--ful" in arguments:
        assert "已下线" in output


def test_help_does_not_recommend_retired_ful(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["main.py", "--help"])
    monkeypatch.setattr(main, "check_dependencies", lambda: pytest.fail("unneeded preflight"))
    with pytest.raises(SystemExit) as error:
        main.main()
    assert error.value.code == 0
    output = capsys.readouterr().out
    assert "python main.py --ful" not in output
    assert "已下线" in output


def test_cli_checks_runtime_dependencies_before_executing_reports(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["main.py", "--sht", "600519"])

    def missing_dependency():
        raise SystemExit(1)

    monkeypatch.setattr(main, "check_dependencies", missing_dependency)
    monkeypatch.setattr(
        main, "ensure_output_dir", lambda _: pytest.fail("preflight must happen before work")
    )
    with pytest.raises(SystemExit) as error:
        main.main()
    assert error.value.code == 1


def test_cancelled_report_is_killed_and_reaped_without_swallowing_cancellation(
    tmp_path, monkeypatch
):
    script = tmp_path / "report.py"
    script.touch()
    monkeypatch.setattr(main, "_SCRIPT_DIR", str(tmp_path))

    class FakeProcess:
        stdout = None
        returncode = None

        def __init__(self):
            self.awaiting_exit = asyncio.Event()
            self.stopped = asyncio.Event()
            self.kill_count = 0
            self.reaped = False

        async def wait(self):
            self.awaiting_exit.set()
            await self.stopped.wait()
            self.reaped = True
            return self.returncode

        def kill(self):
            self.kill_count += 1
            self.returncode = 1
            self.stopped.set()

    async def run():
        child = FakeProcess()

        async def spawn(*args, **kwargs):
            return child

        monkeypatch.setattr(main.asyncio, "create_subprocess_exec", spawn)
        task = asyncio.create_task(
            main._run_script_async(script.name, [], str(tmp_path), True, "test")
        )
        await asyncio.wait_for(child.awaiting_exit.wait(), timeout=1)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        assert child.kill_count == 1
        assert child.reaped

    asyncio.run(run())


def test_report_streams_a_subprocess_line_larger_than_the_pipe_reader_limit(
    tmp_path, monkeypatch, capsys
):
    script = tmp_path / "report.py"
    script.write_text(
        "import sys\n"
        "payload = b'x' * 8191 + chr(0x4E2D).encode() * 30000 + bytes((13, 10))\n"
        "sys.stdout.buffer.write(payload)\n"
        "sys.stdout.flush()\n"
        "raise SystemExit(7)\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(main, "_SCRIPT_DIR", str(tmp_path))
    expected = "x" * 8191 + "中" * 30000

    def no_wall_clock():
        pytest.fail("report activity must not depend on wall-clock changes")

    monkeypatch.setattr(main, "time", SimpleNamespace(time=no_wall_clock, monotonic=time.monotonic))
    result = asyncio.run(main._run_script_async(script.name, [], str(tmp_path), True, "test"))
    assert result[1] == 7
    assert result[2] >= 0
    assert expected + "\n" in capsys.readouterr().out


def test_report_idle_watchdog_uses_monotonic_clock_and_reaps_process(tmp_path, monkeypatch):
    script = tmp_path / "silent.py"
    script.touch()
    monkeypatch.setattr(main, "_SCRIPT_DIR", str(tmp_path))
    stamps = iter([20.0, 21.0, 922.0, 923.0])
    monkeypatch.setattr(main, "time", SimpleNamespace(monotonic=lambda: next(stamps)))

    class SilentProcess:
        stdout = None
        returncode = None
        waited = False

        async def wait(self):
            self.waited = True
            return self.returncode

        def kill(self):
            self.returncode = 1

    process = SilentProcess()

    async def spawn(*args, **kwargs):
        return process

    monkeypatch.setattr(main.asyncio, "create_subprocess_exec", spawn)
    result = asyncio.run(main._run_script_async(script.name, [], str(tmp_path), True, "test"))
    assert result == (script.name, -1, 903.0, "test")
    assert process.waited
