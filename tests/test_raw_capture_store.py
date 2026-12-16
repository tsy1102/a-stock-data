from __future__ import annotations

import zipfile
from pathlib import Path

import pytest

from scripts import raw_capture_store as store


@pytest.fixture
def capture_roots(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    project_root = tmp_path / "project"
    field_root = project_root / "docs" / "field_verification"
    archive_path = project_root / ".archive" / "field_verification_raw_cold.zip"
    field_root.mkdir(parents=True)
    monkeypatch.setattr(store, "PROJECT_ROOT", project_root)
    monkeypatch.setattr(store, "FIELD_VERIFICATION_ROOT", field_root)
    monkeypatch.setattr(store, "ARCHIVE_PATH", archive_path)
    return project_root, field_root


def test_read_capture_json_rejects_existing_pre_retention_file(
    capture_roots: tuple[Path, Path],
) -> None:
    _, field_root = capture_roots
    old_path = field_root / "20261014" / "raw_push2.json"
    old_path.parent.mkdir()
    old_path.write_text('{"secret": "old sample"}', encoding="utf-8")

    with pytest.raises(FileNotFoundError, match="before retention floor 20261015"):
        store.read_capture_json(old_path)


def test_read_capture_json_does_not_fall_back_to_pre_retention_archive_member(
    capture_roots: tuple[Path, Path],
) -> None:
    project_root, _ = capture_roots
    store.ARCHIVE_PATH.parent.mkdir()
    with zipfile.ZipFile(store.ARCHIVE_PATH, "w") as archive:
        archive.writestr(
            "docs/field_verification/20261014/raw_push2.json",
            '{"secret": "old sample"}',
        )
    old_path = project_root / "docs" / "field_verification" / "20261014" / "raw_push2.json"

    with pytest.raises(FileNotFoundError, match="before retention floor 20261015"):
        store.read_capture_json(old_path)


def test_retained_capture_is_read_from_working_tree(
    capture_roots: tuple[Path, Path],
) -> None:
    _, field_root = capture_roots
    retained_path = field_root / "20261015" / "raw_push2.json"
    retained_path.parent.mkdir()
    retained_path.write_text('{"ok": true}', encoding="utf-8")

    assert store.read_capture_json(retained_path) == {"ok": True}


def test_retained_capture_can_be_read_from_archive(
    capture_roots: tuple[Path, Path],
) -> None:
    project_root, field_root = capture_roots
    folder = field_root / "20261015"
    folder.mkdir()
    store.ARCHIVE_PATH.parent.mkdir()
    with zipfile.ZipFile(store.ARCHIVE_PATH, "w") as archive:
        archive.writestr(
            "docs/field_verification/20261015/raw_push2.json",
            '{"ok": true}',
        )
    archived_path = project_root / "docs" / "field_verification" / "20261015" / "raw_push2.json"

    assert store.read_capture_json(archived_path) == {"ok": True}
    assert store.raw_capture_sources(folder) == {"push2"}


def test_pre_retention_folder_cannot_be_listed_or_materialized(
    capture_roots: tuple[Path, Path],
) -> None:
    _, field_root = capture_roots
    old_folder = field_root / "20261014"
    old_folder.mkdir()
    (old_folder / "raw_push2.json").write_text("{}", encoding="utf-8")

    with pytest.raises(FileNotFoundError, match="before retention floor 20261015"):
        store.raw_capture_sources(old_folder)
    with pytest.raises(FileNotFoundError, match="before retention floor 20261015"):
        store.materialize_capture_folder(old_folder)


def test_cold_archive_directory_index_is_reused_and_invalidated(capture_roots) -> None:
    _, field_root = capture_roots
    folders = [field_root / day for day in ("20261015", "20261016")]
    for folder in folders:
        folder.mkdir()
    store.ARCHIVE_PATH.parent.mkdir()

    def write_archive(path, source):
        with zipfile.ZipFile(path, "w") as archive:
            for folder in folders:
                archive.writestr(f"docs/field_verification/{folder.name}/raw_{source}.json", "{}")

    write_archive(store.ARCHIVE_PATH, "push2")
    store._archive_index.cache_clear()
    assert store.raw_capture_sources(folders[0]) == {"push2"}
    assert store.raw_capture_sources(folders[1]) == {"push2"}
    assert store._archive_index.cache_info().misses == 1

    replacement = store.ARCHIVE_PATH.with_name("updated.zip")
    write_archive(replacement, "datacenter")
    replacement.replace(store.ARCHIVE_PATH)
    assert store.raw_capture_sources(folders[0]) == {"datacenter"}
    assert store._archive_index.cache_info().misses == 2
    assert store.materialize_capture_folder(folders[1]) == 1
    assert (folders[1] / "raw_datacenter.json").read_text(encoding="utf-8") == "{}"


def test_interrupted_publication_blocks_metadata_and_raw_reads(capture_roots) -> None:
    _, field_root = capture_roots
    folder = field_root / "20261015"
    folder.mkdir()
    raw = folder / "raw_push2.json"
    raw.write_text("{}", encoding="utf-8")
    (folder / store.CAPTURE_PUBLICATION_MARKER).write_text("{}", encoding="utf-8")

    with pytest.raises(OSError, match="incomplete capture publication"):
        store.raw_capture_sources(folder)
    with pytest.raises(OSError, match="incomplete capture publication"):
        store.read_capture_json(raw)


def test_publication_rolls_back_raw_and_leaves_old_meta_on_replace_failure(
    capture_roots, monkeypatch
) -> None:
    from scripts import capture_archive

    _, field_root = capture_roots
    folder = field_root / "20261015"
    folder.mkdir()
    raw = folder / "raw_push2.json"
    meta = folder / "meta.json"
    raw.write_text('{"old": true}', encoding="utf-8")
    meta.write_text('{"old": true}', encoding="utf-8")
    replace = capture_archive.os.replace

    def reject_meta(source, target):
        if Path(target) == meta and Path(source).name == "meta.json.next":
            raise OSError("metadata replace failed")
        replace(source, target)

    monkeypatch.setattr(capture_archive.os, "replace", reject_meta)
    with pytest.raises(OSError, match="metadata replace failed"):
        capture_archive.publish_capture_snapshots(
            folder, {"raw_push2.json": {"new": True}, "raw_sina.json": {"new": True}}, {"new": True}
        )

    assert raw.read_text(encoding="utf-8") == '{"old": true}'
    assert meta.read_text(encoding="utf-8") == '{"old": true}'
    assert not (folder / "raw_sina.json").exists()
    assert not (folder / store.CAPTURE_PUBLICATION_MARKER).exists()


def test_capture_recovery_validates_then_restores(tmp_path):
    import json

    from scripts import capture_archive

    workspace = tmp_path / ".capture-recovery-test"
    workspace.mkdir()
    (workspace / "raw_x.json.previous").write_text("old", encoding="utf-8")
    (tmp_path / "raw_x.json").write_text("new", encoding="utf-8")
    (tmp_path / "meta.json").write_text("new", encoding="utf-8")
    marker = tmp_path / ".capture-publication.json"
    marker.write_text(
        json.dumps(
            {
                "workspace": workspace.name,
                "files": ["raw_x.json", "meta.json"],
                "existing": ["raw_x.json"],
            }
        ),
        encoding="utf-8",
    )
    assert capture_archive.recover_capture_publication(tmp_path) == ["raw_x.json", "meta.json"]
    capture_archive.recover_capture_publication(tmp_path, apply=True)
    assert (tmp_path / "raw_x.json").read_text(encoding="utf-8") == "old"
    assert not (tmp_path / "meta.json").exists()
    assert not marker.exists()
