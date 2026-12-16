"""The Drive backfill preview uses local input only."""

import sys
from types import SimpleNamespace

import pytest

from scripts import upload_reports_to_gd as upload


def _unexpected(*args, **kwargs):
    pytest.fail("local-only report scan attempted a data or Drive call")


def test_dry_run_lists_regular_files_without_zhb_or_drive(tmp_path, monkeypatch, capsys):
    stock_report = "600000_sht_20261208_0930.md"
    type_report = "get_val_report_20261208_0930.md"
    fake_report = "600001_sht_20261208_0930.md"
    (tmp_path / stock_report).touch()
    (tmp_path / type_report).touch()
    (tmp_path / fake_report).mkdir()
    monkeypatch.setattr(upload, "_get_stock_name_map", _unexpected)
    monkeypatch.setitem(sys.modules, "core.gd_uploader", SimpleNamespace(init_gd=_unexpected))
    monkeypatch.setattr(sys, "argv", ["upload", "--dir", str(tmp_path), "--dry-run"])

    upload.main()

    out = capsys.readouterr().out
    assert stock_report in out
    assert type_report in out
    assert fake_report not in out
    assert "2" in out


def test_missing_directory_is_a_usage_error(tmp_path, monkeypatch, capsys):
    missing = tmp_path / "missing"
    monkeypatch.setattr(sys, "argv", ["upload", "--dir", str(missing), "--dry-run"])

    with pytest.raises(SystemExit) as error:
        upload.main()

    assert error.value.code == 2
    assert str(missing) in capsys.readouterr().err


def test_unrecognized_files_do_not_initialize_drive(tmp_path, monkeypatch):
    (tmp_path / "summary.md").touch()
    monkeypatch.setattr(upload, "_get_stock_name_map", _unexpected)
    monkeypatch.setitem(sys.modules, "core.gd_uploader", SimpleNamespace(init_gd=_unexpected))
    monkeypatch.setattr(sys, "argv", ["upload", "--dir", str(tmp_path)])

    upload.main()


def test_drive_initialization_failure_returns_retryable_failure(tmp_path, monkeypatch):
    (tmp_path / "get_val_report_20261208_0930.md").touch()
    monkeypatch.setitem(
        sys.modules,
        "core.gd_uploader",
        SimpleNamespace(
            init_gd=lambda _root: (None, False, None, True),
            cleanup_gd_proxy=lambda _was_set: None,
        ),
    )
    monkeypatch.setattr(sys, "argv", ["upload", "--dir", str(tmp_path)])

    assert upload.main() == 1
