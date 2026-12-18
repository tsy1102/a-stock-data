from io import BytesIO
from types import SimpleNamespace
import zipfile

import pytest

import core.zhb_client as zhb


def test_low_disk_preserves_all_zhb_archives_and_skips_download(tmp_path, monkeypatch):
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("tdxstat.cfg", b"a|b|c|d|20261103")
    paths = [tmp_path / f"zhb_{day}.zip" for day in ("20261102", "20261103")]
    for path in paths:
        path.write_bytes(buffer.getvalue())

    monkeypatch.setattr(zhb, "_ZHB_CACHE_DIR", str(tmp_path))
    monkeypatch.setattr(zhb, "_zhb_memory_cache", None)
    monkeypatch.setattr("shutil.disk_usage", lambda _path: SimpleNamespace(free=0))
    monkeypatch.setattr(zhb, "_zhb_needs_download", lambda *_args: True)

    def unexpected_download():
        pytest.fail("low disk space must not start a download")

    monkeypatch.setattr(zhb, "_download_zhb_zip", unexpected_download)
    result = zhb.get_zhb()

    assert result is not None and result.date == "20261103"
    assert all(path.read_bytes() == buffer.getvalue() for path in paths)


def test_disk_check_uses_existing_parent_for_new_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(zhb, "_ZHB_CACHE_DIR", str(tmp_path / "new" / "zhb"))
    seen = []

    def disk_usage(path):
        seen.append(path)
        return SimpleNamespace(free=1000 * 1024 * 1024)

    monkeypatch.setattr("shutil.disk_usage", disk_usage)
    assert zhb._check_disk_space()
    assert seen == [str(tmp_path)]


def test_disk_check_failure_disables_download(tmp_path, monkeypatch):
    monkeypatch.setattr(zhb, "_ZHB_CACHE_DIR", str(tmp_path))

    def disk_usage(_path):
        raise OSError("unavailable")

    monkeypatch.setattr("shutil.disk_usage", disk_usage)
    assert not zhb._check_disk_space()
