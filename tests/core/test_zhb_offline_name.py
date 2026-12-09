import zipfile

import pytest

from core import zhb_client as zhb


@pytest.fixture
def local_archives(tmp_path, monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("offline lookup entered a write or refresh path")

    monkeypatch.setattr(zhb, "_ZHB_CACHE_DIR", str(tmp_path))
    monkeypatch.setattr(zhb, "_zhb_memory_cache", None)
    for name in ("get_zhb", "_ensure_cache_dir", "_acquire_file_lock", "_save_to_cache"):
        monkeypatch.setattr(zhb, name, forbidden)
    zhb._read_local_zhb_names.cache_clear()
    yield tmp_path
    zhb._read_local_zhb_names.cache_clear()


def _name_archive(path, name):
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("pttab.dat", b"x,600000,alternate\n")
        archive.writestr("tdxpkmore.cfg", f"x|600000|{name}\n".encode())
        archive.writestr("unrelated.dat", b"not needed")


def test_offline_name_loads_only_needed_members_once(local_archives, monkeypatch):
    archive = local_archives / "zhb_20261015.zip"
    _name_archive(archive, "authoritative")
    read = zipfile.ZipFile.read
    members = []

    def track_read(self, name, *args, **kwargs):
        members.append(name)
        return read(self, name, *args, **kwargs)

    monkeypatch.setattr(zipfile.ZipFile, "read", track_read)
    assert zhb.get_stock_name_from_zhb_offline_only("600000") == "authoritative"
    assert zhb.get_stock_name_from_zhb_offline_only("000001") is None
    assert members == ["pttab.dat", "tdxpkmore.cfg"]
    assert zhb._zhb_memory_cache is None

    replacement = local_archives / "replacement.zip"
    _name_archive(replacement, "new authoritative")
    replacement.replace(archive)
    assert zhb.get_stock_name_from_zhb_offline_only("600000") == "new authoritative"
    assert members == ["pttab.dat", "tdxpkmore.cfg"] * 2


def test_offline_name_never_opens_pre_retention_zip(local_archives, monkeypatch):
    _name_archive(local_archives / "zhb_20261014.zip", "old")
    stale = zhb.ZhbData()
    stale.date = "20261014"
    stale._unified_name_map = {"600000": "stale memory"}
    monkeypatch.setattr(zhb, "_zhb_memory_cache", stale)

    def forbidden(*args, **kwargs):
        pytest.fail("attempted to open a pre-retention archive")

    monkeypatch.setattr(zhb.zipfile, "ZipFile", forbidden)
    assert zhb.get_stock_name_from_zhb_offline_only("600000") is None


def test_offline_name_prefers_memory_and_skips_corrupt_newest(local_archives, monkeypatch):
    _name_archive(local_archives / "zhb_20261015.zip", "retained")
    (local_archives / "zhb_20261016.zip").write_bytes(b"not a zip")
    assert zhb.get_stock_name_from_zhb_offline_only("600000") == "retained"

    memory = zhb.ZhbData()
    memory.date = "20261016"
    memory._unified_name_map = {"600000": "fresh memory"}
    monkeypatch.setattr(zhb, "_zhb_memory_cache", memory)
    assert zhb.get_stock_name_from_zhb_offline_only("600000") == "fresh memory"
