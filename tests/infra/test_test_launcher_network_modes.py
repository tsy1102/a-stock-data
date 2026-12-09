"""Regression coverage for the PowerShell test entry-point's network modes."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PWSH = shutil.which("pwsh")


@pytest.fixture
def test_launcher(tmp_path):
    if not PWSH:
        pytest.skip("PowerShell 7 not installed")
    root = tmp_path / "checkout with spaces"
    scripts = root / "scripts"
    scripts.mkdir(parents=True)
    (root / "pyproject.toml").touch()
    (root / "tests").mkdir()
    (root / "tests" / "example.py").touch()
    runner = scripts / "run_tests.ps1"
    shutil.copyfile(ROOT / "scripts" / runner.name, runner)
    (scripts / "run_with_system_python.ps1").write_text(
        """
[pscustomobject]@{
    arguments = @($args)
    real = $env:REAL_NETWORK
    ci = $env:CI_RUN_REAL_NETWORK
} | ConvertTo-Json -Compress
exit 0
""",
        encoding="utf-8",
    )

    def invoke(arguments):
        script = (
            f"& './checkout with spaces/scripts/run_tests.ps1' {arguments}; "
            "$code = $LASTEXITCODE; "
            "Write-Output ('ENV:' + $env:REAL_NETWORK + ':' + $env:CI_RUN_REAL_NETWORK); "
            "exit $code"
        )
        return subprocess.run(
            [PWSH, "-NoProfile", "-Command", script],
            cwd=tmp_path,
            env={**os.environ, "REAL_NETWORK": "1", "CI_RUN_REAL_NETWORK": "1"},
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
            check=False,
        )

    return invoke


@pytest.mark.parametrize(
    "arguments",
    [
        "",
        "-Mode skip_real -ExtraArgs @('--maxfail=1')",
        "-Mode expression -Expression example",
        "-Mode module -Path 'tests/example.py'",
        "-Mode real",
    ],
)
def test_launcher_controls_network_selection(test_launcher, arguments):
    result = test_launcher(arguments)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = result.stdout.splitlines()
    invocation = next(json.loads(line) for line in lines if line.startswith("{"))
    real = arguments == "-Mode real"
    assert invocation["arguments"][-2:] == [
        "-m",
        "real_network" if real else "not real_network",
    ]
    assert invocation["real"] == ("1" if real else "0")
    assert invocation["ci"] == "0"
    assert "ENV:1:1" in lines


def test_launcher_rejects_competing_marker_selection(test_launcher):
    result = test_launcher("-Mode skip_real -ExtraArgs @('-m', 'real_network')")
    assert result.returncode == 1
    assert "ENV:1:1" in result.stdout
    assert not any(line.startswith("{") for line in result.stdout.splitlines())


def test_python_launcher_restores_environment_after_child_failure(tmp_path):
    if not PWSH or sys.version_info[:2] != (3, 12):
        pytest.skip("PowerShell 7 and Python 3.12 are required")
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    runner = "run_with_system_python.ps1"
    shutil.copyfile(ROOT / "scripts" / runner, scripts / runner)
    env_names = ("PATH", "TEMP", "TMP", "TMPDIR")
    (tmp_path / "probe.py").write_text(
        "import json, os\n"
        f"print(json.dumps([os.environ[name] for name in {env_names[1:]!r}]))\n"
        "raise SystemExit(17)\n",
        encoding="utf-8",
    )
    command = """
$names = @('PATH', 'TEMP', 'TMP', 'TMPDIR')
$before = @($names | ForEach-Object { [Environment]::GetEnvironmentVariable($_, 'Process') })
& ./scripts/run_with_system_python.ps1 ./probe.py
$code = $LASTEXITCODE
$after = @($names | ForEach-Object { [Environment]::GetEnvironmentVariable($_, 'Process') })
Write-Output ('RESTORED:' + (($before | ConvertTo-Json -Compress) -ceq ($after | ConvertTo-Json -Compress)))
exit $code
"""
    result = subprocess.run(
        [PWSH, "-NoProfile", "-Command", command],
        cwd=tmp_path,
        env={**os.environ, "SYSTEM_PYTHON_EXE": sys.executable},
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
        check=False,
    )
    assert result.returncode == 17, result.stdout + result.stderr
    lines = result.stdout.splitlines()
    assert "RESTORED:True" in lines
    assert json.loads(lines[0]) == [str(tmp_path / ".tmp")] * 3


@pytest.mark.parametrize(
    ("entry", "python_script"),
    [
        ("run_with_system_python.bat", None),
        ("upload_reports_to_gd.bat", "upload_reports_to_gd.py"),
    ],
)
def test_cmd_compatibility_launchers_forward_arguments(tmp_path, entry, python_script):
    if not PWSH or os.name != "nt":
        pytest.skip("Windows and PowerShell 7 are required")
    scripts = tmp_path / "project with spaces" / "scripts"
    scripts.mkdir(parents=True)
    wrapper = scripts / entry
    shutil.copyfile(ROOT / "scripts" / entry, wrapper)
    (scripts / "run_with_system_python.ps1").write_text(
        """
[Console]::OutputEncoding = [Text.Encoding]::UTF8
ConvertTo-Json -InputObject @($args) -Compress
exit 17
""",
        encoding="utf-8",
    )
    result = subprocess.run(
        f'cmd.exe /d /s /c ""{wrapper}" --dry-run --dir "local reports""',
        cwd=tmp_path,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
        check=False,
    )
    assert result.returncode == 17, result.stdout + result.stderr
    expected = ["--dry-run", "--dir", "local reports"]
    if python_script:
        expected.insert(0, str(scripts / python_script))
    assert json.loads(result.stdout) == expected
