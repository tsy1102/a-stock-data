from __future__ import annotations

import json
import os
import shutil
import tempfile
from pathlib import Path
from typing import Any

from scripts.capture_retention import MIN_CAPTURE_DATE


def recover_report_publication(root: Path, *, apply: bool = False) -> list[str]:
    """Inspect or restore an interrupted publication. Keep backups for review."""
    root = root.resolve()
    marker = root / ".collision-publication.json"
    manifest = json.loads(marker.read_text(encoding="utf-8"))
    name = manifest.get("workspace")
    if (
        not isinstance(name, str)
        or Path(name).name != name
        or not name.startswith(".collision-recovery-")
    ):
        raise ValueError("invalid recovery workspace")
    workspace = (root / name).resolve()
    if workspace.parent != root or not workspace.is_dir():
        raise ValueError("recovery workspace is outside publication root or missing")
    if manifest.get("phase") == "preparing":
        # No destination is replaced before the complete manifest is written.
        if apply:
            marker.unlink()
        return []
    names, existing = manifest.get("files"), manifest.get("existing")
    if not isinstance(names, list) or not isinstance(existing, list):
        raise ValueError("invalid recovery manifest")
    if (
        not all(isinstance(n, str) for n in names + existing)
        or len(set(names)) != len(names)
        or not set(existing) <= set(names)
    ):
        raise ValueError("invalid recovery paths")
    paths = [(root / n).resolve() for n in names]
    if any(p == root or not p.is_relative_to(root) for p in paths) or len(set(paths)) != len(paths):
        raise ValueError("recovery path outside publication root or duplicated")
    for index, name in enumerate(names):
        if name in existing and not (workspace / f"{index}.previous").is_file():
            raise ValueError(f"missing recovery backup: {name}")
    if apply:
        for index, (name, path) in enumerate(zip(names, paths)):
            if name in existing:
                staged = workspace / f"{index}.restore"
                shutil.copy2(workspace / f"{index}.previous", staged)
                os.replace(staged, path)
            else:
                path.unlink(missing_ok=True)
        marker.unlink()
    return names


def publish_report_files(
    files: dict[Path, str | bytes | Path], *, publication_root: Path | None = None
) -> None:
    """Stage a report generation and roll back replacements on write failure."""
    if not files:
        return
    parent = publication_root or next(iter(files)).parent
    root = parent.resolve()
    targets = {path.resolve(): path.resolve().relative_to(root).as_posix() for path in files}
    if len(set(targets.values())) != len(files):
        raise ValueError("publication paths must be unique")
    marker = parent / ".collision-publication.json"
    if marker.exists():
        raise OSError(f"interrupted report publication; inspect {marker}")
    workspace = Path(tempfile.mkdtemp(prefix=".collision-recovery-", dir=parent))
    swapped: list[Path] = []
    existing: set[Path] = set()
    own_marker = False
    keep = False
    try:
        for index, (path, content) in enumerate(files.items()):
            staged = workspace / f"{index}.next"
            if isinstance(content, Path):
                shutil.copyfile(content, staged)
            elif isinstance(content, bytes):
                staged.write_bytes(content)
            else:
                staged.write_text(content, encoding="utf-8")
        with marker.open("x", encoding="utf-8") as stream:
            own_marker = True
            json.dump({"workspace": workspace.name, "phase": "preparing"}, stream)
        for index, path in enumerate(files):
            if path.exists():
                shutil.copy2(path, workspace / f"{index}.previous")
                existing.add(path)
        complete_marker = workspace / "manifest.next"
        complete_marker.write_text(
            json.dumps(
                {
                    "workspace": workspace.name,
                    "files": list(targets.values()),
                    "existing": [targets[p.resolve()] for p in existing],
                }
            ),
            encoding="utf-8",
        )
        os.replace(complete_marker, marker)
        for index, path in enumerate(files):
            os.replace(workspace / f"{index}.next", path)
            swapped.append(path)
    except BaseException:
        try:
            for path in reversed(swapped):
                if path in existing:
                    index = list(files).index(path)
                    rollback = workspace / f"{index}.rollback"
                    shutil.copy2(workspace / f"{index}.previous", rollback)
                    os.replace(rollback, path)
                else:
                    path.unlink(missing_ok=True)
        except OSError:
            keep = True
            raise
        raise
    finally:
        if not keep:
            if own_marker:
                marker.unlink(missing_ok=True)
            shutil.rmtree(workspace)


def partition_historical_findings(state: dict[str, Any]) -> dict[str, Any]:
    """Keep old observations as read-only history, outside the active working set."""
    findings = state.get("findings", {})
    history = state.setdefault("historical_findings", {})
    if not isinstance(findings, dict) or not isinstance(history, dict):
        raise ValueError("collision state findings/history must be objects")
    cutoff = MIN_CAPTURE_DATE.strftime("%Y%m%d")
    for key, finding in list(findings.items()):
        if not isinstance(finding, dict):
            continue
        last_seen = str(finding.get("last_seen") or "").replace("-", "")
        if len(last_seen) == 8 and last_seen.isdigit() and last_seen < cutoff:
            # Preserve any previous archived version instead of losing evidence.
            if key in history and history[key] != finding:
                continue
            history[key] = finding
            del findings[key]
        elif finding.get("status") == "confirmed" and finding.get("in_registry") is False:
            # Preserve the prior label without treating it as a current decision.
            finding["previous_status"] = "confirmed"
            finding["status"] = "repeated"
    if not history:
        state.pop("historical_findings", None)
    return state


def load_state(state_path: str | Path) -> dict[str, Any]:
    marker = Path(state_path).parent / ".collision-publication.json"
    if marker.exists():
        return {
            "version": 2,
            "findings": {},
            "read_error": True,
            "warnings": [f"碰撞发布未完成，须先检查恢复清单: {marker}"],
        }
    if os.path.exists(state_path):
        try:
            with open(state_path, encoding="utf-8") as handle:
                state = json.load(handle)
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            return {
                "version": 2,
                "findings": {},
                "warnings": [f"state 读取失败，未覆盖原文件: {exc}"],
                "read_error": True,
            }
        if not isinstance(state, dict):
            return {
                "version": 2,
                "findings": {},
                "warnings": ["state 顶层不是对象，未覆盖原文件"],
                "read_error": True,
            }
        if not isinstance(state.get("findings", {}), dict):
            return {
                "version": 2,
                "findings": {},
                "warnings": ["state.findings 格式无效，未覆盖原文件"],
                "read_error": True,
            }
        version = state.get("version", 1)
        if not isinstance(version, int) or version > 2:
            return {
                "version": 2,
                "findings": {},
                "warnings": [f"collision_state 版本 {version!r} 不受支持，未覆盖原文件"],
                "read_error": True,
            }
        if version < 2:
            old_findings = state.get("findings", {})
            migrated = {
                "version": 2,
                "findings": {},
                "legacy_findings_v1": old_findings,
                "legacy_state_version": version,
                "warnings": [
                    f"collision_state v{version} 已归档到 legacy_findings_v1；旧 L1 不再自动视为当前确认"
                ],
            }
            return migrated
        state.setdefault("findings", {})
        state.setdefault("warnings", [])
        return state
    return {"version": 2, "findings": {}, "warnings": []}


def save_state(state_path: str | Path, st: dict[str, Any]) -> None:
    destination = Path(state_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=destination.parent,
            prefix=f".{destination.name}.",
            suffix=".tmp",
            delete=False,
        ) as handle:
            temporary_path = Path(handle.name)
            json.dump(st, handle, ensure_ascii=False, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary_path, destination)
    except Exception:
        if temporary_path is not None:
            try:
                temporary_path.unlink(missing_ok=True)
            except OSError:
                pass
        raise


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Inspect interrupted collision publication")
    parser.add_argument("root", type=Path, help="collision publication directory")
    parser.add_argument("--restore", action="store_true", help="restore previous files")
    args = parser.parse_args()
    for filename in recover_report_publication(args.root, apply=args.restore):
        print(filename)
    print("Restored; backups retained." if args.restore else "Preview only.")
