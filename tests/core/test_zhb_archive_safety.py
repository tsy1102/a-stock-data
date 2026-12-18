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


def test_same_day_revised_member_does_not_reuse_parsed_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(zhb, "__file__", str(tmp_path / "core" / "zhb_client.py"))
    day = "20261103"
    first, revised = b"first", b"revised"
    zhb._zhb_parse_save("tdxstat", day, first, {"000001": {"value": 1}})
    assert zhb._zhb_parse_load("tdxstat", day, first) == {"000001": {"value": 1}}
    assert zhb._zhb_parse_load("tdxstat", day, revised) is None
    zhb._zhb_parse_save("tdxstat", day, revised, {"000001": {"value": 2}})
    assert zhb._zhb_parse_load("tdxstat", day, revised) == {"000001": {"value": 2}}
    assert zhb._zhb_parse_load("tdxstat", day, first) == {"000001": {"value": 1}}


def test_parsed_cache_concurrent_writes_use_distinct_temporary_files(tmp_path, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor

    monkeypatch.setattr(zhb, "__file__", str(tmp_path / "core" / "zhb_client.py"))
    with ThreadPoolExecutor(max_workers=4) as executor:
        list(
            executor.map(
                lambda _: zhb._zhb_parse_save("tdxstat", "20261103", b"raw", {"x": 1}), range(12)
            )
        )
    assert zhb._zhb_parse_load("tdxstat", "20261103", b"raw") == {"x": 1}
    assert len(list((tmp_path / "cache" / "zhb_parsed").iterdir())) == 1


def test_parsed_properties_bind_to_their_own_member(tmp_path, monkeypatch):
    monkeypatch.setattr(zhb, "__file__", str(tmp_path / "core" / "zhb_client.py"))
    day = "20261103"
    for member in ("tdxstat", "tdxstat2"):
        zhb._zhb_parse_save(member, day, b"old", {"old": True})
    archive = zhb.ZhbData()
    archive.date = day
    archive.raw_files = {"tdxstat.cfg": b"new", "tdxstat2.cfg": b"new"}
    monkeypatch.setattr(archive, "_parse_tdxstat", lambda: {"stat": 1})
    monkeypatch.setattr(archive, "_parse_tdxstat2", lambda: {"stat2": 2})
    assert archive.stock_stats == {"stat": 1}
    assert archive.stock_stats2 == {"stat2": 2}
