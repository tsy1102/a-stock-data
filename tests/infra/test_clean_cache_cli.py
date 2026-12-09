"""Cache cleanup validates scope before executing and previews without deletion."""

import sys

import pytest

from scripts import clean_cache


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        ([], "clear-all"),
        (["--expired"], "clear-expired"),
        (["--stats"], "stats"),
        (
            ["--category", "financial", "--pattern", "600519"],
            "clear --category financial --pattern 600519",
        ),
    ],
)
def test_dry_run_previews_selected_command(arguments, expected, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["clean_cache", "--dry-run", *arguments])
    monkeypatch.setattr(
        clean_cache, "_run_stock_cache", lambda _: pytest.fail("dry-run invoked cache CLI")
    )
    assert clean_cache.main() == 0
    assert f"python -m core.stock_cache {expected}" in capsys.readouterr().out


@pytest.mark.parametrize(
    "arguments",
    [
        ["--expired", "--category", "financial", "--yes"],
        ["--stats", "--expired", "--yes"],
        ["--pattern", "600519", "--dry-run"],
    ],
)
def test_cleanup_rejects_ambiguous_scope(arguments, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["clean_cache", *arguments])
    monkeypatch.setattr(
        clean_cache, "_run_stock_cache", lambda _: pytest.fail("invalid scope invoked cache CLI")
    )
    with pytest.raises(SystemExit) as error:
        clean_cache.main()
    assert error.value.code == 2
