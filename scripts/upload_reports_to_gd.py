#!/usr/bin/env python3
"""upload_reports_to_gd.py — 补传 reports/ 全部未上传文件到 Google Drive(V16.4.1)

复用 gd_uploader 的完整 GD 逻辑(init_gd/文件夹规则/上传), 差异点:
  已存在(网盘同名文件) → 跳过, 只上传缺失文件。

规则(与 gd_uploader 一致):
  - {code}_{type}_{ts}.md 与 {code}_{type}_research_{ts}.md → 股票子文件夹「{code}-名」
  - get_val_report_*.md / get_mak_report_*.md 及其研究版 → 类型文件夹 val/mak

用法:
  python scripts/upload_reports_to_gd.py [--dry-run] [--dir reports]
"""

import sys, os, re, argparse

for _s in (sys.stdout, sys.stderr):
    if _s is not None and hasattr(_s, "reconfigure"):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

_STOCK_RE = re.compile(
    r"^(\d{6})_(?:(?:sht|med|lng)_\d{8}_\d{4}\.(?:md|txt)"
    r"|(?:sht|med|lng)_research_\d{8}_\d{6}_\d{6}\.md)$"
)
_TYPE_RE = re.compile(
    r"^get_(val|mak)_(?:report_\d{8}_\d{4}\.(?:md|txt)" r"|research_report_\d{8}_\d{6}_\d{6}\.md)$"
)


def _get_stock_name_map():
    """ZHB 全市场代码→名称；实际上传时才允许刷新本地过期数据。"""
    try:
        from core.zhb_client import get_zhb

        zhb = get_zhb()
        if zhb is not None:
            return zhb.unified_name_map or {}
    except Exception:
        pass
    return {}


def list_all_files(drive, folder_id):
    """列出文件夹内全部文件名(分页)。"""
    names = set()
    page_token = None
    while True:
        resp = (
            drive.files()
            .list(
                q=f"'{folder_id}' in parents and mimeType!='application/vnd.google-apps.folder' and trashed=false",
                fields="nextPageToken, files(name)",
                pageSize=200,
                pageToken=page_token,
            )
            .execute()
        )
        names.update(f["name"] for f in resp.get("files", []))
        page_token = resp.get("nextPageToken")
        if not page_token:
            break
    return names


def list_child_folders(drive, parent_id):
    """列出父文件夹下的全部子文件夹 {name: id}(分页)。"""
    folders = {}
    page_token = None
    while True:
        resp = (
            drive.files()
            .list(
                q=f"'{parent_id}' in parents and mimeType='application/vnd.google-apps.folder' and trashed=false",
                fields="nextPageToken, files(id, name)",
                pageSize=100,
                pageToken=page_token,
            )
            .execute()
        )
        for f in resp.get("files", []):
            folders[f["name"]] = f["id"]
        page_token = resp.get("nextPageToken")
        if not page_token:
            break
    return folders


def main() -> int:
    ap = argparse.ArgumentParser(description="补传 reports/ 未上传文件到 GD")
    ap.add_argument("--dry-run", action="store_true", help="只扫描并输出计划, 不实际上传")
    ap.add_argument("--dir", default=os.path.join(_ROOT, "reports"), help="报告目录")
    args = ap.parse_args()

    reports_dir = args.dir
    try:
        with os.scandir(reports_dir) as entries:
            files = sorted(
                entry.name
                for entry in entries
                if entry.name.endswith((".md", ".txt")) and entry.is_file()
            )
    except OSError as exc:
        ap.error(f"无法读取报告目录 {reports_dir}: {exc}")
    if not files:
        print(f"reports 目录无文件: {reports_dir}")
        return 0

    # 预览只展示本地文件与分类；不访问 ZHB 或 Drive 来解析远端目录。
    name_map = (
        {}
        if args.dry_run or not any(_STOCK_RE.match(fn) for fn in files)
        else _get_stock_name_map()
    )
    targets = {}  # folder_name -> [本地文件名...]
    for fn in files:
        m = _STOCK_RE.match(fn)
        if m:
            code = m.group(1)
            if args.dry_run:
                folder = code
            else:
                from core.gd_uploader import _make_stock_folder_name

                folder = _make_stock_folder_name(code, name_map.get(code, "") or "")
            targets.setdefault(folder, []).append(fn)
            continue
        m = _TYPE_RE.match(fn)
        if m:
            targets.setdefault(m.group(1), []).append(fn)
            continue
        print(f"  ⚠️ 无法识别文件类型, 跳过: {fn}")

    print(f"本地报告 {len(files)} 个, 目标文件夹 {len(targets)} 个:")
    for folder, fns in sorted(targets.items()):
        print(f"  「{folder}」: {len(fns)} 个")

    if not targets:
        return 0

    if args.dry_run:
        print("\n[dry-run] 本地候选（按股票代码或类别分组，未连接 ZHB 或网盘）:")
        for folder, fns in sorted(targets.items()):
            print(f"  「{folder}」: {len(fns)} 个")
            for fn in fns:
                print(f"    📄 本地候选: {fn}")
        total = sum(len(fns) for fns in targets.values())
        print(f"\n[dry-run] 共 {total} 个本地候选；未检查网盘是否已有，未上传")
        return 0

    from core.gd_uploader import init_gd

    drive, proxy_set, root_id, skip_upload = init_gd(_ROOT)
    if not drive or not root_id or skip_upload:
        print("❌ GD 初始化失败或跳过上传")
        if proxy_set:
            from core.gd_uploader import cleanup_gd_proxy

            cleanup_gd_proxy(proxy_set)
        return 1

    from core.gd_uploader import upload_report_to_drive

    # 根下已有子文件夹(避免名称漂移重复建文件夹)
    existing_folders = list_child_folders(drive, root_id)
    print(f"\n网盘根文件夹已存在 {len(existing_folders)} 个子文件夹")

    uploaded, skipped, failed = 0, 0, 0
    for folder, fns in sorted(targets.items()):
        # 定位目标文件夹: 已存在则复用; 否则按前缀匹配(如 {code}-*)或新建
        folder_id = existing_folders.get(folder)
        if folder_id is None:
            code_part = folder.split("-")[0]
            match = [
                fid for fname, fid in existing_folders.items() if fname.startswith(code_part + "-")
            ]
            if match:
                folder_id = match[0]
                folder = [fname for fname, fid in existing_folders.items() if fid == folder_id][0]
        if folder_id is None:
            from core.gd_uploader import retry_get_folder_interactive

            folder_id = retry_get_folder_interactive(drive, folder, root_id, max_auto_retry=3)
            if folder_id:
                existing_folders[folder] = folder_id
        if not folder_id:
            print(f"  ⚠️ 文件夹获取失败, 跳过该组: {folder}")
            failed += len(fns)
            continue

        existing_files = list_all_files(drive, folder_id)
        print(f"\n🚀 「{folder}」: 网盘已有 {len(existing_files)} 个文件")
        for fn in fns:
            local_path = os.path.join(reports_dir, fn)
            if fn in existing_files:
                print(f"  ⏭️ 已存在, 跳过: {fn}")
                skipped += 1
                continue
            try:
                if upload_report_to_drive(drive, local_path, folder_id, fn):
                    print(f"  ✅ 上传成功: {fn}")
                    uploaded += 1
                    existing_files.add(fn)
                else:
                    print(f"  ⚠️ 上传失败: {fn}")
                    failed += 1
            except Exception as e:
                print(f"  ❌ 上传异常 {fn}: {str(e)[:120]}")
                failed += 1

    print(f"\n{'='*50}")
    print(f"完成: 上传 {uploaded} | 跳过(已存在) {skipped} | 失败 {failed}")
    if proxy_set:
        try:
            from core.gd_uploader import cleanup_gd_proxy

            cleanup_gd_proxy(proxy_set)
        except Exception:
            pass
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
