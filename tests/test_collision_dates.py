import json
from datetime import date, datetime, timezone
from pathlib import Path
import pytest

from scripts import collision_dates


def test_raw_source_date_precedes_metadata_and_directory_date():
    meta = {
        "data_date": "20261216",
        "sources": {"push2": {"as_of_date": "20261216"}},
        "source_as_of_dates": {"push2": "20261216"},
    }
    assert collision_dates._source_as_of(meta, {"trade_date": "20261215"}, "push2") == (
        "20261215",
        "source_as_of",
    )
    assert collision_dates._source_as_of({"data_date": "20261216"}, {}, "push2") == (
        "20261216",
        "meta_data_date",
    )
    assert collision_dates.date_origin_rank("meta_data_date") < collision_dates.date_origin_rank(
        "source_as_of"
    )


@pytest.mark.parametrize("source", ["fuyao", "market_sources"])
def test_composite_query_dates_do_not_confirm_sibling_fields(source):
    meta = {
        "data_date": "20261218",
        "sources": {source: {"as_of_date": "20261218"}},
        "source_as_of_dates": {source: "20261218"},
    }
    document = {"trade_date": "20261218", "probe_trading_day": "20261218"}
    assert collision_dates._source_as_of(meta, document, source) == ("20261218", "meta_data_date")


@pytest.fixture(autouse=True)
def _allow_historical_dates_in_date_normalization_tests(monkeypatch):
    monkeypatch.setattr(collision_dates, "MIN_CAPTURE_DATE", date(2026, 8, 1))


def _write_capture(root: Path, folder: str, meta: dict, source: str, document: dict):
    target = root / folder
    target.mkdir(parents=True, exist_ok=True)
    (target / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    (target / f"raw_{source}.json").write_text(json.dumps(document), encoding="utf-8")


def _write_meta_only_capture(root: Path, folder: str, meta: dict | None = None):
    target = root / folder
    target.mkdir(parents=True, exist_ok=True)
    (target / "meta.json").write_text(json.dumps(meta or {}), encoding="utf-8")
    return target


def test_discovery_skips_folders_before_retention_start(tmp_path, monkeypatch):
    monkeypatch.setattr(collision_dates, "MIN_CAPTURE_DATE", date(2026, 10, 15))
    _write_capture(
        tmp_path,
        "20261014",
        {"data_date": "20261014", "capture_date": "20261014"},
        "push2",
        {"stocks": {"600000": {"data": {"f1": 1}}}},
    )
    _write_capture(
        tmp_path,
        "20261015",
        {"data_date": "20261015", "capture_date": "20261015"},
        "push2",
        {"stocks": {"600000": {"data": {"f1": 1}}}},
    )

    folders, _ = collision_dates.discover_capture_folders(str(tmp_path), _weekday)

    assert [folder.name for folder in folders] == ["20261015"]


def _weekday(day: date) -> bool:
    return day.weekday() < 5 and day not in {
        date(2026, 9, 25),
        date(2026, 9, 26),
        date(2026, 9, 27),
    }


def test_parse_date_accepts_compact_iso_and_timestamp():
    assert collision_dates.parse_date("20260929") == date(2026, 9, 29)
    assert collision_dates.parse_date("2026-09-29T10:30:00") == date(2026, 9, 29)
    utc_epoch_ms = int(datetime(2026, 9, 29, 16, 30, tzinfo=timezone.utc).timestamp() * 1000)
    assert collision_dates.parse_date(utc_epoch_ms) == date(2026, 9, 30)
    assert collision_dates.parse_date("2026-09-29T16:30:00Z") == date(2026, 9, 30)
    assert collision_dates.parse_date(datetime(2026, 9, 29, 16, 30, tzinfo=timezone.utc)) == date(
        2026, 9, 30
    )
    assert collision_dates.parse_date("bad-date") is None


def test_market_window_end_uses_latest_completed_session_in_china_time():
    before_close = datetime(2026, 9, 29, 14, 59)
    at_close_utc = datetime(2026, 9, 29, 7, 0, tzinfo=timezone.utc)
    weekend_morning = datetime(2026, 9, 26, 9, 0)

    assert collision_dates.market_window_end_for_report(
        date(2026, 9, 29), before_close, _weekday
    ) == date(2026, 9, 28)
    assert collision_dates.market_window_end_for_report(
        date(2026, 9, 29), at_close_utc, _weekday
    ) == date(2026, 9, 29)
    assert collision_dates.market_window_end_for_report(
        date(2026, 9, 26), weekend_morning, _weekday
    ) == date(2026, 9, 24)


def test_explicit_historical_report_date_is_a_completed_market_cutoff():
    now = datetime(2026, 9, 29, 9, 0)

    assert collision_dates.market_window_end_for_report(date(2026, 9, 28), now, _weekday) == date(
        2026, 9, 28
    )


def test_record_count_ignores_empty_metadata_but_counts_nested_event_rows():
    assert collision_dates._record_count({"stocks": {}, "scheme": {"name": "empty"}}) == 0
    assert collision_dates._record_count({"cctv_xwlb": [{"date": "2026-09-29"}]}) == 1


def test_record_count_ignores_fuyao_auction_provenance_metadata():
    document = {
        "auction_snapshot_meta": {
            "collision_eligible": False,
            "response_timestamp": "2026-09-29T09:25:00",
            "item_count": 1,
        },
        "stocks": {
            "600000": {
                "auction_final": {
                    "auction_price": 10.2,
                    "__source_meta__": {
                        "collision_eligible": False,
                        "source_data_date": None,
                    },
                }
            }
        },
    }

    assert collision_dates._record_count(document) == 1
    assert collision_dates._record_count({"stocks": document["stocks"]}) == 1


def test_fuyao_sina_batch_date_witness_is_not_used_across_provider_families():
    project_root = Path(__file__).resolve().parents[1]
    data_root = project_root / "docs" / "field_verification"
    folders, _ = collision_dates.discover_capture_folders(str(data_root))
    folder = next(item for item in folders if item.name == "20261119")
    raw_path = Path(folder.path) / "raw_fuyao.json"
    document = json.loads(raw_path.read_text(encoding="utf-8-sig"))

    snapshot, warnings = collision_dates.build_snapshot(folder, "fuyao", str(raw_path), document)

    assert snapshot is not None
    assert not warnings
    assert snapshot.sample_date == date(2026, 11, 19)
    assert snapshot.date_origin == "meta_data_date"
    assert snapshot.batch_date_witness is None

    unpinned_path = Path(folder.path) / "raw_sina.json"
    unpinned_snapshot, _ = collision_dates.build_snapshot(
        folder, "fuyao", str(unpinned_path), document
    )
    assert unpinned_snapshot is not None
    assert unpinned_snapshot.batch_date_witness is None


def test_legacy_weekend_folder_without_data_date_is_not_inferred_as_market_data(tmp_path):
    target = tmp_path / "20260920"
    target.mkdir()
    (target / "raw_push2.json").write_text("{}", encoding="utf-8")
    folders, warnings = collision_dates.discover_capture_folders(str(tmp_path), _weekday)

    assert folders[0].market_date is None
    assert folders[0].capture_date == date(2026, 9, 20)
    assert folders[0].market_date_origin == "nontrading_folder"
    assert any("不按运行日推断" in warning for warning in warnings)
    assert target.is_dir()


def test_discovery_skips_report_only_and_empty_date_directories(tmp_path):
    report_root = tmp_path / "20260929"
    report_root.mkdir()
    report_subdir = report_root / "20260929-postcapture"
    report_subdir.mkdir()
    (report_subdir / "20260929_collision_report.md").write_text("report", encoding="utf-8")
    (tmp_path / "20260930").mkdir()
    _write_meta_only_capture(tmp_path, "20260928")

    folders, warnings = collision_dates.discover_capture_folders(str(tmp_path), _weekday)
    window = collision_dates.select_folder_window(folders, 2, date(2026, 9, 29))

    assert {folder.name for folder in folders} == {"20260928"}
    assert any("20260929" in warning and "报告/空目录" in warning for warning in warnings)
    assert any("20260930" in warning and "报告/空目录" in warning for warning in warnings)
    assert window.trading_dates == ("20260928", "20260929")
    assert any("20260929 无对应采集目录" in warning for warning in window.warnings)


def test_data_date_folder_mismatch_is_rejected_without_inference(tmp_path):
    _write_capture(
        tmp_path,
        "20260929",
        {"data_date": "20260927", "run_date": "20260929"},
        "push2",
        {"stocks": {}},
    )
    folders, warnings = collision_dates.discover_capture_folders(str(tmp_path), _weekday)

    assert folders[0].market_date is None
    assert not folders[0].data_date_matches_folder
    assert any("目录名与 meta.data_date 不一致" in warning for warning in warnings)


def test_explicit_nontrading_data_date_is_rejected(tmp_path):
    _write_capture(
        tmp_path,
        "20260927",
        {"data_date": "20260927", "run_date": "20260928"},
        "push2",
        {"stocks": {"600000": {"data": {"f1": 1}}}},
    )
    folders, warnings = collision_dates.discover_capture_folders(str(tmp_path), _weekday)

    assert folders[0].market_date is None
    assert any("显式 data_date" in warning for warning in warnings)


def test_window_counts_distinct_sessions_and_separate_natural_capture_days(tmp_path):
    for folder in ("20260924", "20260925", "20260926", "20260928", "20260929"):
        _write_meta_only_capture(tmp_path, folder)
    folders, _ = collision_dates.discover_capture_folders(str(tmp_path), _weekday)
    window = collision_dates.select_folder_window(folders, 2, date(2026, 9, 29), all_history=False)

    assert window.trading_dates == ("20260928", "20260929")
    assert window.event_start == date(2026, 9, 28)
    assert window.event_end == date(2026, 9, 29)
    assert {folder.name for folder in window.folders} == {"20260928", "20260929"}


def test_market_window_cutoff_does_not_advance_event_window(tmp_path):
    for folder in ("20260924", "20260928", "20260929"):
        _write_meta_only_capture(tmp_path, folder)
    folders, _ = collision_dates.discover_capture_folders(str(tmp_path), _weekday)

    window = collision_dates.select_folder_window(
        folders,
        2,
        date(2026, 9, 29),
        market_window_end=date(2026, 9, 28),
    )

    assert window.trading_dates == ("20260924", "20260928")
    assert window.market_folders == frozenset({"20260924", "20260928"})
    assert window.event_start == date(2026, 9, 28)
    assert window.event_end == date(2026, 9, 29)


def test_window_does_not_backfill_a_missing_trading_session(tmp_path, monkeypatch):
    for folder in ("20260925", "20260928"):
        _write_meta_only_capture(tmp_path, folder)
    _write_capture(
        tmp_path,
        "20260930",
        {"data_date": "20260930", "capture_date": "20260930", "market_phase": "closed"},
        "push2",
        {"as_of_date": "20260929", "stocks": {"600000": {"data": {"f1": 1}}}},
    )
    folders, _ = collision_dates.discover_capture_folders(str(tmp_path), _weekday)
    monkeypatch.setattr(collision_dates, "is_trading_session", _weekday)

    window = collision_dates.select_folder_window(folders, 3, date(2026, 9, 30))

    assert window.trading_dates == ("20260928", "20260929", "20260930")
    assert window.market_folders == frozenset({"20260928", "20260930"})
    assert "20260925" not in window.market_folders
    assert any("20260929" in warning and "无对应采集目录" in warning for warning in window.warnings)
    snapshots, snapshot_warnings = collision_dates.select_snapshots(
        window.folders,
        allowed_trading_folders=window.market_folders,
        allowed_event_folders=window.event_folders,
        checker=_weekday,
        allowed_trading_dates=frozenset(window.trading_dates),
    )
    assert [(snapshot.sample_date, snapshot.folder) for snapshot in snapshots] == [
        (date(2026, 9, 29), "20260930")
    ]
    assert snapshot_warnings == []


def test_event_window_can_use_later_capture_for_prior_natural_event(tmp_path):
    _write_capture(
        tmp_path,
        "20260929",
        {"data_date": "20260929", "capture_date": "20260930"},
        "news_wscn_cctv",
        {"cctv_xwlb": [{"date": "2026-09-29", "title": "news"}]},
    )
    folders, _ = collision_dates.discover_capture_folders(str(tmp_path), _weekday)
    window = collision_dates.select_folder_window(folders, 2, date(2026, 9, 29), all_history=False)

    assert "20260929" in window.market_folders
    snapshots, warnings = collision_dates.select_snapshots(
        window.folders,
        allowed_trading_folders=window.market_folders,
        allowed_event_folders=window.event_folders,
        allowed_event_window=(window.event_start, window.event_end),
        checker=_weekday,
    )
    assert [snapshot.source for snapshot in snapshots] == ["news_wscn_cctv"]
    assert warnings == []


def test_window_excludes_bad_market_date_but_keeps_calendar_capture(tmp_path):
    for folder in ("20260813", "20260814", "20260817", "20260818", "20260819"):
        _write_meta_only_capture(tmp_path, folder)
    folders, _ = collision_dates.discover_capture_folders(str(tmp_path), _weekday)
    window = collision_dates.select_folder_window(
        folders,
        6,
        date(2026, 8, 19),
        excluded_trading_dates={"20260814"},
    )

    assert "20260814" not in window.trading_dates
    assert "20260814" not in window.market_folders
    assert "20260814" in window.event_folders


def test_all_history_does_not_include_future_market_dates(tmp_path):
    _write_meta_only_capture(tmp_path, "20260928")
    _write_capture(
        tmp_path,
        "20260930",
        {"data_date": "20260930", "capture_date": "20260930"},
        "push2",
        {"stocks": {"600000": {"data": {"f1": 1}}}},
    )
    folders, _ = collision_dates.discover_capture_folders(str(tmp_path), _weekday)
    window = collision_dates.select_folder_window(folders, 7, date(2026, 9, 29), all_history=True)

    assert window.trading_dates == ("20260928",)
    assert "20260930" not in window.market_folders
    assert any("晚于行情窗口截止日" in warning for warning in window.warnings)


def test_snapshot_selector_prefers_closed_complete_duplicate_source_date(tmp_path):
    document_small = {"stocks": {"600000": {"data": {"f1": 1}}}}
    document_complete = {
        "stocks": {
            "600000": {"data": {"f1": 1}},
            "000001": {"data": {"f1": 2}},
        }
    }
    _write_capture(
        tmp_path,
        "20260928",
        {
            "data_date": "20260928",
            "capture_date": "20260928",
            "start": "2026-09-28 10:00:00",
            "market_phase": "intraday",
            "sources": {"push2": {"status": "ok"}},
        },
        "push2",
        document_small,
    )
    _write_capture(
        tmp_path,
        "20260929",
        {
            "data_date": "20260929",
            "capture_date": "20260929",
            "start": "2026-09-29 16:00:00",
            "market_phase": "closed",
            "sources": {"push2": {"status": "ok"}},
        },
        "push2",
        {
            "as_of_date": "20260928",
            **document_complete,
        },
    )
    folders, _ = collision_dates.discover_capture_folders(str(tmp_path), _weekday)
    snapshots, warnings = collision_dates.select_snapshots(folders, checker=_weekday)

    assert len(snapshots) == 1
    assert snapshots[0].folder == "20260929"
    assert snapshots[0].sample_date == date(2026, 9, 28)
    assert any("push2: 采集时刻处于交易时段，排除出收盘碰撞输入" in warning for warning in warnings)


def test_event_sources_in_one_data_folder_use_their_own_capture_dates(tmp_path):
    metadata = {
        "data_date": "20260929",
        "data_date_domain": "calendar",
        "capture_date": "20260930",
        "sources": {
            "news_wscn_cctv": {"source_capture_date": "20260929"},
            "reports": {"source_capture_date": "20260930"},
        },
    }
    _write_capture(
        tmp_path,
        "20260929",
        metadata,
        "news_wscn_cctv",
        {"cctv_xwlb": [{"date": "2026-09-29", "title": "news"}]},
    )
    _write_capture(
        tmp_path,
        "20260929",
        metadata,
        "reports",
        {"reports": [{"publishDate": "2026-09-29", "title": "report"}]},
    )

    folders, _ = collision_dates.discover_capture_folders(str(tmp_path), _weekday)
    window = collision_dates.select_folder_window(folders, 1, date(2026, 9, 29))
    snapshots, warnings = collision_dates.select_snapshots(
        window.folders,
        allowed_event_folders=window.event_folders,
        allowed_event_window=(window.event_start, window.event_end),
    )

    assert [snapshot.source for snapshot in snapshots] == ["news_wscn_cctv"]
    assert any("reports" in warning and "不在本轮自然日窗口" in warning for warning in warnings)


def test_legacy_global_run_time_is_not_treated_as_source_capture_time(tmp_path):
    _write_capture(
        tmp_path,
        "20260928",
        {"data_date": "20260928", "start": "2026-09-28 10:49:53"},
        "push2",
        {"stocks": {"600000": {"data": {"f1": 1}}}},
    )
    folders, _ = collision_dates.discover_capture_folders(str(tmp_path), _weekday)
    snapshots, warnings = collision_dates.select_snapshots(folders, checker=_weekday)

    assert snapshots[0].phase == "unknown"
    assert snapshots[0].captured_at is None
    assert any("时段未知" in warning for warning in warnings)


def test_unknown_market_phase_warns_and_is_not_inferred_closed(tmp_path):
    _write_capture(
        tmp_path,
        "20260928",
        {"data_date": "20260928", "capture_date": "20260928"},
        "push2",
        {"stocks": {"600000": {"data": {"f1": 1}}}},
    )
    folders, _ = collision_dates.discover_capture_folders(str(tmp_path), _weekday)
    snapshots, warnings = collision_dates.select_snapshots(folders, checker=_weekday)

    assert snapshots[0].phase == "unknown"
    assert any("时段未知" in warning for warning in warnings)


def test_source_capture_date_without_time_does_not_inherit_later_folder_phase(tmp_path):
    _write_capture(
        tmp_path,
        "20260928",
        {
            "data_date": "20260928",
            "market_phase": "closed",
            "start": "2026-09-28 16:00:00",
            "sources": {"push2": {"source_capture_date": "20260928"}},
        },
        "push2",
        {"as_of_date": "20260928", "stocks": {"600000": {"data": {"f1": 1}}}},
    )
    folders, _ = collision_dates.discover_capture_folders(str(tmp_path), _weekday)
    snapshots, warnings = collision_dates.select_snapshots(folders, checker=_weekday)

    assert snapshots[0].phase == "unknown"
    assert any("时段未知" in warning for warning in warnings)


def test_capture_time_overrides_conflicting_closed_phase_metadata(tmp_path):
    _write_capture(
        tmp_path,
        "20260928",
        {
            "data_date": "20260928",
            "capture_date": "20260928",
            "start": "2026-09-28 10:00:00",
            "market_phase": "closed",
            "sources": {
                "push2": {
                    "source_capture_date": "20260928",
                    "source_capture_started_at": "2026-09-28 10:00:00",
                    "data_market_phase": "closed",
                }
            },
        },
        "push2",
        {"stocks": {"600000": {"data": {"f1": 1}}}},
    )
    folders, _ = collision_dates.discover_capture_folders(str(tmp_path), _weekday)
    snapshots, warnings = collision_dates.select_snapshots(folders, checker=_weekday)

    assert snapshots == []
    assert any("market_phase=closed 与采集时间矛盾" in warning for warning in warnings)
    assert any("采集时刻处于交易时段，排除出收盘碰撞输入" in warning for warning in warnings)


def test_intraday_capture_of_older_as_of_data_is_excluded(tmp_path):
    _write_capture(
        tmp_path,
        "20260929",
        {
            "data_date": "20260929",
            "capture_date": "20260929",
            "sources": {
                "push2": {
                    "status": "ok",
                    "source_capture_date": "20260929",
                    "source_capture_started_at": "2026-09-29 12:47:00",
                    "data_market_phase": "closed",
                }
            },
        },
        "push2",
        {"as_of_date": "20260928", "stocks": {"600000": {"data": {"f1": 1}}}},
    )
    folders, _ = collision_dates.discover_capture_folders(str(tmp_path), _weekday)
    snapshots, warnings = collision_dates.select_snapshots(folders, checker=_weekday)

    assert snapshots == []
    assert any("采集时刻处于交易时段，排除出收盘碰撞输入" in warning for warning in warnings)


def test_preopen_capture_of_previous_trading_day_remains_closed(tmp_path):
    _write_capture(
        tmp_path,
        "20260929",
        {
            "data_date": "20260929",
            "capture_date": "20260929",
            "sources": {
                "push2": {
                    "status": "ok",
                    "source_capture_date": "20260929",
                    "source_capture_started_at": "2026-09-29 09:13:00",
                    "data_market_phase": "closed",
                }
            },
        },
        "push2",
        {"as_of_date": "20260928", "stocks": {"600000": {"data": {"f1": 1}}}},
    )
    folders, _ = collision_dates.discover_capture_folders(str(tmp_path), _weekday)
    snapshots, _ = collision_dates.select_snapshots(folders, checker=_weekday)

    assert len(snapshots) == 1
    assert snapshots[0].sample_date == date(2026, 9, 28)
    assert snapshots[0].phase == "closed"


def test_older_as_of_without_source_time_is_not_assumed_closed(tmp_path):
    _write_capture(
        tmp_path,
        "20260929",
        {
            "data_date": "20260929",
            "capture_date": "20260929",
            "sources": {
                "push2": {
                    "status": "ok",
                    "source_capture_date": "20260929",
                }
            },
        },
        "push2",
        {"as_of_date": "20260928", "stocks": {"600000": {"data": {"f1": 1}}}},
    )
    folders, _ = collision_dates.discover_capture_folders(str(tmp_path), _weekday)
    snapshots, warnings = collision_dates.select_snapshots(folders, checker=_weekday)

    assert len(snapshots) == 1
    assert snapshots[0].phase == "unknown"
    assert any("采集时段未知" in warning for warning in warnings)


def test_source_as_of_date_after_capture_date_is_skipped(tmp_path):
    _write_capture(
        tmp_path,
        "20260928",
        {"data_date": "20260928", "capture_date": "20260928"},
        "push2",
        {"as_of_date": "20260929", "stocks": {"600000": {"data": {"f1": 1}}}},
    )
    folders, _ = collision_dates.discover_capture_folders(str(tmp_path), _weekday)
    snapshots, warnings = collision_dates.select_snapshots(folders, checker=_weekday)

    assert snapshots == []
    assert any("晚于采集日" in warning for warning in warnings)


def test_source_as_of_date_outside_selected_trading_window_is_skipped(tmp_path):
    _write_capture(
        tmp_path,
        "20260929",
        {
            "data_date": "20260929",
            "capture_date": "20260929",
            "start": "2026-09-29 16:00:00",
            "market_phase": "closed",
        },
        "push2",
        {"as_of_date": "20260928", "stocks": {"600000": {"data": {"f1": 1}}}},
    )
    folders, _ = collision_dates.discover_capture_folders(str(tmp_path), _weekday)

    snapshots, warnings = collision_dates.select_snapshots(
        folders,
        checker=_weekday,
        allowed_trading_dates={"20260929"},
    )

    assert snapshots == []
    assert any("有效交易日 20260928 不在本轮行情交易日窗口" in warning for warning in warnings)


def test_event_record_keeps_natural_date_domain_on_weekend():
    event_day = collision_dates.event_record_date(
        "news_wscn_cctv", {"date": "2026-09-27", "title": "example"}
    )
    assert event_day == date(2026, 9, 27)
    assert collision_dates.sample_date_key(collision_dates.CALENDAR, event_day) == "C:20260927"
    assert collision_dates.sample_date_key(collision_dates.TRADING, event_day) == "T:20260927"
