"""Date domains, trading-session validation, and deterministic snapshot selection.

Capture folder names are keyed by the requested data date. Source as-of dates,
per-source capture times, and event dates remain separate evidence and are
validated independently for the generic and topic-specific collision analyzers.
"""

from __future__ import annotations

import json
import os
import re
import sys
import importlib
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Iterable

_package_prefix = f"{__package__}." if __package__ else ""
_retention_module = importlib.import_module(f"{_package_prefix}capture_retention")
_capture_store_module = importlib.import_module(f"{_package_prefix}raw_capture_store")
MIN_CAPTURE_DATE = _retention_module.MIN_CAPTURE_DATE
raw_capture_sources = _capture_store_module.raw_capture_sources
read_capture_json = _capture_store_module.read_capture_json
SZSE_ETF_DATE_BASIS = "szse_current_scale_column_header"

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

TRADING = "trading"
CALENDAR = "calendar"
CHINA_TIMEZONE = timezone(timedelta(hours=8))
EVENT_SOURCES = frozenset(
    {
        "cninfo",
        "reports",
        "research_sina",
        "news_wscn_cctv",
        "sse_e_interaction",
        "cls",
    }
)
EXCLUDED_MARKET_DATES = frozenset({"20260814"})
_FOLDER_RE = re.compile(r"^\d{8}$")
_DATE_KEYS = {
    "news_wscn_cctv": ("date", "publish_date", "publishDate", "pubDate", "time"),
    "reports": ("publishDate", "publish_date", "pubDate", "date"),
    "research_sina": ("publishDate", "publish_date", "pubDate", "reportDate", "date"),
    "cninfo": (
        "announcementTime",
        "announcement_time",
        "announcementDate",
        "publishDate",
        "pubDate",
        "date",
    ),
    "sse_e_interaction": ("answer_time", "answerTime", "question_time", "questionTime", "date"),
    "cls": ("pub_time", "pubTime", "ctime", "datetime", "date", "time"),
}


class CalendarResolutionError(RuntimeError):
    """Raised when a market date cannot safely be classified as a session."""


@dataclass(frozen=True)
class CaptureFolder:
    name: str
    path: str
    folder_date: date
    capture_date: date
    market_date: date | None
    meta: dict[str, Any]
    market_date_origin: str
    warnings: tuple[str, ...] = ()
    data_date_matches_folder: bool = True


@dataclass(frozen=True)
class FolderWindow:
    folders: tuple[CaptureFolder, ...]
    market_folders: frozenset[str]
    event_folders: frozenset[str]
    trading_dates: tuple[str, ...]
    event_start: date
    event_end: date
    warnings: tuple[str, ...] = ()


def date_origin_rank(origin: str) -> int:
    """Rank date evidence before comparing snapshot coverage."""
    if origin in {
        "source_as_of",
        "record_as_of_date",
        "record.trade_date",
        "record.as_of_date",
        "record.timestamp",
        "response.trade_date",
        "audited_batch_value_date_witness",
    }:
        return 3
    return {"meta_data_date": 2, "folder_inferred": 1}.get(origin, 0)


@dataclass(frozen=True)
class Snapshot:
    source: str
    domain: str
    sample_date: date
    capture_date: date
    folder: str
    path: str
    document: dict[str, Any]
    meta: dict[str, Any]
    phase: str
    status: str
    record_count: int
    captured_at: datetime | None
    date_origin: str
    batch_date_witness: dict[str, Any] | None = None

    @property
    def day_key(self) -> str:
        prefix = "C" if self.domain == CALENDAR else "T"
        return f"{prefix}:{self.sample_date:%Y%m%d}"

    @property
    def rank(self) -> tuple[int, int, int, int, str, str]:
        status_rank = {"ok": 3, "partial": 2, "unknown": 1}.get(self.status, 0)
        phase_rank = {"closed": 2, "unknown": 1, "intraday": 0, "calendar": 2}.get(self.phase, 1)
        origin_rank = date_origin_rank(self.date_origin)
        captured = self.captured_at.isoformat(timespec="seconds") if self.captured_at else ""
        return phase_rank, origin_rank, status_rank, self.record_count, captured, self.folder


def parse_date(value: Any) -> date | None:
    """Parse supported compact, ISO-date, or ISO-datetime representations."""
    if isinstance(value, datetime):
        if value.tzinfo is not None:
            return value.astimezone(timezone(timedelta(hours=8))).date()
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        if not float(value).is_integer():
            return None
        value = str(int(value))
    if not isinstance(value, str):
        return None
    text = value.strip()
    if not text:
        return None
    if text.isdigit() and len(text) in {10, 13, 16, 19}:
        scale = {10: 1, 13: 1_000, 16: 1_000_000, 19: 1_000_000_000}[len(text)]
        try:
            utc_value = datetime.fromtimestamp(int(text) / scale, tz=timezone.utc)
            china_time = utc_value.astimezone(timezone(timedelta(hours=8)))
            return china_time.date()
        except (OverflowError, OSError, ValueError):
            return None
    try:
        timestamp = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        pass
    else:
        if timestamp.tzinfo is not None:
            timestamp = timestamp.astimezone(timezone(timedelta(hours=8)))
        return timestamp.date()
    if re.fullmatch(r"\d{8}", text):
        try:
            return datetime.strptime(text, "%Y%m%d").date()
        except ValueError:
            return None
    match = re.search(r"(?<!\d)(\d{4})[-/]?(\d{2})[-/]?(\d{2})(?!\d)", text)
    if match is None:
        return None
    try:
        return date(*(int(part) for part in match.groups()))
    except ValueError:
        return None


def is_trading_session(day: date) -> bool:
    """Use the checked-in exchange calendar without refreshing market data."""
    try:
        from stock_common.stock_calendar import is_trading_day

        return bool(is_trading_day(day))
    except Exception as exc:
        raise CalendarResolutionError(f"交易日历无法判定 {day.isoformat()}: {exc}") from exc


def previous_trading_session(
    day: date, checker: Callable[[date], bool] | None = None, max_days: int = 370
) -> date:
    """Return the closest valid market session strictly before ``day``."""
    is_session = checker or is_trading_session
    candidate = day - timedelta(days=1)
    for _ in range(max_days):
        if is_session(candidate):
            return candidate
        candidate -= timedelta(days=1)
    raise CalendarResolutionError(f"{day.isoformat()} 前 {max_days} 日没有可确认的交易日")


def market_window_end_for_report(
    report_date: date,
    now: datetime | None = None,
    checker: Callable[[date], bool] | None = None,
) -> date:
    """Resolve the latest completed market session without changing report/event dates.

    A past explicit report date is treated as an end-of-day historical cutoff. For
    the current or a future report date, the market window ends at the latest
    session closed by the current Asia/Shanghai clock.
    """
    is_session = checker or is_trading_session
    current = now or datetime.now(CHINA_TIMEZONE)
    if current.tzinfo is None:
        current = current.replace(tzinfo=CHINA_TIMEZONE)
    else:
        current = current.astimezone(CHINA_TIMEZONE)
    current = current.replace(tzinfo=None)

    if report_date < current.date():
        anchor = report_date
        include_anchor = True
    else:
        anchor = min(report_date, current.date())
        include_anchor = current.time() >= time(15, 0)

    if include_anchor and is_session(anchor):
        return anchor
    return previous_trading_session(anchor, is_session)


def _read_json(path: str) -> dict[str, Any] | None:
    try:
        value = read_capture_json(path)
    except (OSError, UnicodeError, json.JSONDecodeError):
        return None
    return value if isinstance(value, dict) else None


def _capture_datetime(meta: dict[str, Any], source: str | None = None) -> datetime | None:
    """Return an exact source capture time; run-wide timestamps are not source times."""
    if source is None:
        return None
    source_map = meta.get("sources")
    source_entry = source_map.get(source) if isinstance(source_map, dict) else None
    if not isinstance(source_entry, dict):
        return None
    for key in ("source_capture_started_at", "captured_at", "run_datetime"):
        value = source_entry.get(key)
        if isinstance(value, str):
            try:
                parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            except ValueError:
                continue
            if parsed.tzinfo is not None:
                parsed = parsed.astimezone(timezone(timedelta(hours=8))).replace(tzinfo=None)
            return parsed
    return None


def _source_capture_date(meta: dict[str, Any], source: str, fallback: date) -> date:
    source_map = meta.get("sources")
    source_entry = source_map.get(source) if isinstance(source_map, dict) else None
    if isinstance(source_entry, dict):
        explicit = parse_date(source_entry.get("source_capture_date"))
        if explicit is not None:
            return explicit
    captured = _capture_datetime(meta, source)
    if captured is not None:
        return captured.date()
    # Legacy run metadata may retain a natural capture date, but it cannot
    # establish an exact source request time or rank snapshots by time.
    for key in ("run_datetime", "end", "start", "capture_date", "run_date"):
        global_date = parse_date(meta.get(key))
        if global_date is not None:
            return global_date
    return fallback


def _folder_event_capture_dates(folder: CaptureFolder) -> set[date]:
    source_map = folder.meta.get("sources")
    dates = {
        _source_capture_date(folder.meta, source, folder.capture_date)
        for source in EVENT_SOURCES
        if isinstance(source_map, dict) and isinstance(source_map.get(source), dict)
    }
    return dates or {folder.capture_date}


def discover_capture_folders(
    data_dir: str, checker: Callable[[date], bool] | None = None
) -> tuple[list[CaptureFolder], list[str]]:
    """List dated capture folders, ignoring date-named report and empty directories."""
    is_session = checker or is_trading_session
    folders: list[CaptureFolder] = []
    warnings: list[str] = []
    try:
        names = sorted(os.listdir(data_dir))
    except OSError as exc:
        raise OSError(f"无法读取采集目录 {data_dir}: {exc}") from exc

    for name in names:
        path = os.path.join(data_dir, name)
        if not os.path.isdir(path):
            continue
        if (Path(path) / ".capture-publication.json").exists():
            warnings.append(f"{name}: 采集发布未完成，须检查恢复清单后再使用")
            continue
        if not _FOLDER_RE.fullmatch(name):
            if name.startswith("20") and any(
                filename.startswith("raw_") and filename.endswith(".json")
                for filename in os.listdir(path)
            ):
                warnings.append(f"非标准日期目录已跳过: {name}")
            continue
        folder_day = parse_date(name)
        if folder_day is None:
            warnings.append(f"无效日期目录已跳过: {name}")
            continue
        if folder_day < MIN_CAPTURE_DATE:
            continue

        meta_path = os.path.join(path, "meta.json")
        raw_files = [
            filename
            for filename in os.listdir(path)
            if filename.startswith("raw_")
            and filename.endswith(".json")
            and os.path.isfile(os.path.join(path, filename))
        ]
        if not os.path.isfile(meta_path) and not raw_files:
            warnings.append(f"{name}: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过")
            continue
        meta = _read_json(meta_path) if os.path.isfile(meta_path) else {}
        local_warnings: list[str] = []
        if os.path.isfile(meta_path) and meta is None:
            local_warnings.append(f"{name}: meta.json 无法解析")
            meta = {}
        if not isinstance(meta, dict):
            meta = {}

        raw_capture = meta.get("capture_date")
        capture_day = parse_date(raw_capture)
        if raw_capture not in (None, "") and capture_day is None:
            local_warnings.append(f"{name}: meta.capture_date 格式无效，尝试 run_date")
        if capture_day is None:
            capture_day = parse_date(meta.get("run_date")) or folder_day
        explicit_data_date = meta.get("data_date")
        data_date_matches_folder = True
        if explicit_data_date not in (None, ""):
            explicit_folder_day = parse_date(explicit_data_date)
            data_date_matches_folder = explicit_folder_day == folder_day
            if not data_date_matches_folder:
                local_warnings.append(
                    f"{name}: 目录名与 meta.data_date 不一致 "
                    f"(目录={folder_day:%Y%m%d}, meta={explicit_data_date!r})；快照跳过"
                )
        if meta.get("data_date_domain") == CALENDAR:
            market_day = None
            origin = "calendar_only"
        elif explicit_data_date not in (None, ""):
            market_day = parse_date(explicit_data_date)
            origin = "meta_data_date"
            if market_day is None:
                local_warnings.append(f"{name}: meta.data_date 格式无效，行情快照将跳过")
            elif not data_date_matches_folder:
                market_day = None
                origin = "directory_data_date_mismatch"
            else:
                try:
                    valid = is_session(market_day)
                except CalendarResolutionError as exc:
                    local_warnings.append(f"{name}: {exc}，行情快照将跳过")
                    market_day = None
                else:
                    if not valid:
                        local_warnings.append(
                            f"{name}: 显式 data_date {market_day:%Y%m%d} 不是交易日，行情快照将跳过"
                        )
                        market_day = None
        else:
            try:
                if is_session(folder_day):
                    market_day = folder_day
                    origin = "folder_date"
                else:
                    market_day = None
                    origin = "nontrading_folder"
                    local_warnings.append(
                        f"{name}: 无 meta.data_date 的非交易日目录不符合数据日命名规则；"
                        "行情快照跳过，不按运行日推断"
                    )
            except CalendarResolutionError as exc:
                market_day = None
                origin = "invalid"
                local_warnings.append(f"{name}: {exc}，行情快照将跳过")

        folders.append(
            CaptureFolder(
                name=name,
                path=path,
                folder_date=folder_day,
                capture_date=capture_day,
                market_date=market_day,
                meta=meta,
                market_date_origin=origin,
                warnings=tuple(local_warnings),
                data_date_matches_folder=data_date_matches_folder,
            )
        )
        warnings.extend(local_warnings)
    return folders, warnings


def select_folder_window(
    folders: Iterable[CaptureFolder],
    window: int,
    report_date: date,
    all_history: bool = False,
    excluded_trading_dates: set[str] | frozenset[str] = frozenset(),
    market_window_end: date | None = None,
) -> FolderWindow:
    """Select completed market sessions and a separate report-date event window.

    The market window is derived from the exchange calendar, not from whichever
    capture folders happen to exist. Missing capture dates stay visible instead
    of being silently replaced by older sessions. ``report_date`` continues to
    anchor the natural-day event window; ``market_window_end`` bounds market data.
    """
    market_cutoff = market_window_end or report_date
    all_folders = tuple(folders)
    event_dates_by_folder = {
        folder.name: _folder_event_capture_dates(folder) for folder in all_folders
    }
    warnings = [
        f"{folder.name}: 行情数据日 {folder.market_date:%Y%m%d} 晚于行情窗口截止日 "
        f"{market_cutoff:%Y%m%d}，行情快照不纳入本轮"
        for folder in all_folders
        if folder.market_date is not None and folder.market_date > market_cutoff
    ]
    is_excluded = lambda day: day.strftime("%Y%m%d") in excluded_trading_dates
    warnings.extend(
        f"{folder.name}: 行情数据日 {folder.market_date:%Y%m%d} 属于配置的异常日，行情快照排除"
        for folder in all_folders
        if folder.market_date is not None and is_excluded(folder.market_date)
    )
    if all_history:
        market_dates = sorted(
            {
                folder.market_date
                for folder in all_folders
                if folder.market_date
                and folder.market_date <= market_cutoff
                and not is_excluded(folder.market_date)
            }
        )
        market_names = frozenset(
            folder.name for folder in all_folders if folder.market_date in market_dates
        )
        historical_event_dates = [
            day for days in event_dates_by_folder.values() for day in days if day <= report_date
        ]
        event_names = frozenset(
            name
            for name, days in event_dates_by_folder.items()
            if any(day <= report_date for day in days)
        )
        event_start = min(historical_event_dates, default=report_date)
    else:
        n = max(1, int(window))
        available_market_dates = {
            folder.market_date
            for folder in all_folders
            if folder.market_date
            and folder.market_date <= market_cutoff
            and not is_excluded(folder.market_date)
        }
        market_dates_descending: list[date] = []
        cursor = market_cutoff
        while cursor >= MIN_CAPTURE_DATE and len(market_dates_descending) < n:
            if not is_excluded(cursor) and is_trading_session(cursor):
                market_dates_descending.append(cursor)
            cursor -= timedelta(days=1)
        market_dates = sorted(market_dates_descending)
        if len(market_dates) < n:
            warnings.append(
                f"保留起点 {MIN_CAPTURE_DATE:%Y%m%d} 至行情窗口截止日 "
                f"{market_cutoff:%Y%m%d} 仅有 {len(market_dates)} 个"
                f"可用交易日，少于请求的 {n} 日"
            )
        warnings.extend(
            f"行情窗口交易日 {missing_date:%Y%m%d} 无对应采集目录；"
            "不会用更早交易日补位，需结合其他采集目录的来源日期检查实际覆盖"
            for missing_date in market_dates
            if missing_date not in available_market_dates
        )
        event_start = report_date - timedelta(days=n - 1)
        market_names = frozenset(
            folder.name for folder in all_folders if folder.market_date in market_dates
        )
        event_names = frozenset(
            name
            for name, days in event_dates_by_folder.items()
            if any(event_start <= day <= report_date for day in days)
        )
    chosen = tuple(
        folder
        for folder in all_folders
        if folder.name in market_names or folder.name in event_names
    )
    return FolderWindow(
        folders=chosen,
        market_folders=market_names,
        event_folders=event_names,
        trading_dates=tuple(day.strftime("%Y%m%d") for day in market_dates),
        event_start=event_start,
        event_end=report_date,
        warnings=tuple(warnings),
    )


def is_calendar_event_source(source: str) -> bool:
    return source in EVENT_SOURCES


def event_record_date(source: str, record: dict[str, Any]) -> date | None:
    """Extract the natural publication/event date for a known event source."""
    keys = _DATE_KEYS.get(source, ())
    pending: list[dict[str, Any]] = [record]
    seen: set[int] = set()
    while pending:
        current = pending.pop(0)
        if id(current) in seen:
            continue
        seen.add(id(current))
        for key in keys:
            if key in current:
                parsed = parse_date(current[key])
                if parsed is not None:
                    return parsed
        for value in current.values():
            if isinstance(value, dict):
                pending.append(value)
    return None


def _source_status(meta: dict[str, Any], source: str) -> str:
    sources = meta.get("sources")
    value = sources.get(source) if isinstance(sources, dict) else None
    if not isinstance(value, dict):
        return "unknown"
    status = str(value.get("status") or "").lower()
    if status in {"ok", "partial", "failed", "unwired", "deprecated", "no_key"}:
        return status
    if value.get("ok") is True:
        return "ok"
    if value.get("ok") is False:
        return "failed"
    return "unknown"


def _record_count(document: dict[str, Any]) -> int:
    metadata_keys = {
        "scheme",
        "field_meta",
        "source",
        "source_url",
        "fetched_at",
        "__error__",
        "__skipped__",
        "__source_meta__",
        "auction_snapshot_meta",
    }

    def count_node(value: Any) -> int:
        if isinstance(value, list):
            return sum(count_node(item) for item in value if isinstance(item, (dict, list)))
        if not isinstance(value, dict) or value.get("__error__") or "__skipped__" in value:
            return 0
        children = [
            item
            for key, item in value.items()
            if key not in metadata_keys and isinstance(item, (dict, list))
        ]
        nested_count = sum(count_node(item) for item in children)
        if nested_count:
            return nested_count
        return int(
            any(
                key not in metadata_keys and not isinstance(item, (dict, list))
                for key, item in value.items()
            )
        )

    return count_node(document)


def _source_as_of(meta: dict[str, Any], document: dict[str, Any], source: str) -> Any:
    if source == "etf":
        # The adapter combines two exchanges with independent data dates:
        # SSE's archived day and SZSE's latest snapshot. Resolve ETF dates per row.
        return None, "record_as_of_date"
    if source == "zhb":
        if document.get("zhb_date"):
            return document["zhb_date"], "source_as_of"
        return None, "missing_zhb_as_of"
    if source in {"fuyao", "market_sources"}:
        # The top-level probe/query date and legacy source as_of_date may belong
        # to only one endpoint. Individual units or records must supply proof.
        if meta.get("data_date"):
            return meta["data_date"], "meta_data_date"
        return None, "folder_inferred"
    source_meta = meta.get("sources")
    one_source = source_meta.get(source) if isinstance(source_meta, dict) else None
    raw_day = next(
        (
            document[key]
            for key in ("as_of_date", "asof_date", "trade_date", "tradeDate")
            if document.get(key)
        ),
        None,
    )
    if raw_day is not None:
        return raw_day, "source_as_of"
    if isinstance(one_source, dict):
        for key in ("as_of_date", "trade_date"):
            if one_source.get(key):
                return one_source[key], "source_as_of"
    source_dates = meta.get("source_as_of_dates")
    if isinstance(source_dates, dict) and source_dates.get(source):
        return source_dates[source], "source_as_of"
    for key in ("data_date",):
        if document.get(key):
            return document[key], "meta_data_date"
    if meta.get("data_date"):
        return meta["data_date"], "meta_data_date"
    return None, "folder_inferred"


def record_source_as_of_date(source: str, record: Any) -> date | None:
    """Return an explicit per-record market date for composite source payloads."""
    if source != "etf" or not isinstance(record, dict):
        return None
    if str(record.get("exchange", "")).upper() == "SZ":
        source_meta = record.get("__source_meta__")
        if not isinstance(source_meta, dict) or source_meta.get("date_basis") != (
            SZSE_ETF_DATE_BASIS
        ):
            return None
    return parse_date(record.get("date"))


def record_source_date_basis_unverified(source: str, record: Any) -> bool:
    """Identify parseable SZ ETF page dates that lack the verified measurement-date basis."""
    if (
        source != "etf"
        or not isinstance(record, dict)
        or str(record.get("exchange", "")).upper() != "SZ"
        or parse_date(record.get("date")) is None
    ):
        return False
    source_meta = record.get("__source_meta__")
    return not isinstance(source_meta, dict) or source_meta.get("date_basis") != (
        SZSE_ETF_DATE_BASIS
    )


def _phase(
    meta: dict[str, Any],
    capture_day: date,
    sample_day: date,
    event: bool,
    source: str | None = None,
    session_checker: Callable[[date], bool] = is_trading_session,
) -> str:
    if event:
        return "calendar"
    captured = _capture_datetime(meta, source)
    source_map = meta.get("sources")
    source_entry = source_map.get(source) if source and isinstance(source_map, dict) else None
    source_phase = source_entry.get("data_market_phase") if isinstance(source_entry, dict) else None
    has_source_capture_date = isinstance(source_entry, dict) and bool(
        source_entry.get("source_capture_date")
    )

    # A historical as-of date does not prove that the request itself was
    # made after close. Keep intraday retrievals out of the close-sample path
    # even when they requested an older trading day.
    if captured is not None:
        if time(9, 15) <= captured.time() < time(15, 0):
            try:
                if session_checker(capture_day):
                    return "intraday"
            except CalendarResolutionError:
                return "unknown"
        if sample_day < capture_day:
            return "closed"
        if captured.time() >= time(15, 0):
            return "closed"
        return "unknown"
    value = str(
        source_phase or (None if has_source_capture_date else meta.get("market_phase")) or ""
    ).lower()
    if value in {"closed", "intraday"}:
        return value
    # Do not infer a closed capture phase merely because the returned data is
    # older than its capture date. Without a source timestamp or explicit
    # source phase, the retrieval may have happened during market hours.
    return "unknown"


def build_snapshot(
    folder: CaptureFolder,
    source: str,
    path: str,
    document: dict[str, Any],
    checker: Callable[[date], bool] | None = None,
) -> tuple[Snapshot | None, list[str]]:
    """Resolve a raw file's date domain and return its auditable snapshot record."""
    is_session = checker or is_trading_session
    warnings: list[str] = []
    event = is_calendar_event_source(source)
    if not folder.data_date_matches_folder:
        warnings.append(f"{folder.name}/{source}: 目录日期不等于 meta.data_date，快照跳过")
        return None, warnings
    source_capture_day = _source_capture_date(folder.meta, source, folder.capture_date)
    captured = _capture_datetime(folder.meta, source)
    sample_day: date | None
    batch_date_witness = None
    if event:
        sample_day = source_capture_day
        source_map = folder.meta.get("sources")
        source_entry = source_map.get(source) if isinstance(source_map, dict) else None
        origin = (
            str(source_entry.get("source_capture_date_origin") or "source_capture_date")
            if isinstance(source_entry, dict) and source_entry.get("source_capture_date")
            else "folder_inferred"
        )
        domain = CALENDAR
    else:
        raw_day, origin = _source_as_of(folder.meta, document, source)
        if source in {"fuyao", "tdx"}:
            try:
                from scripts import temporal_policy as TP

                batch_date_witness = TP.resolve_audited_batch_value_date_witness(
                    source,
                    folder.name,
                    path,
                    folder.meta,
                    folder.market_date,
                    document,
                )
            except (OSError, TypeError, ValueError) as exc:
                warnings.append(
                    f"{folder.name}/{source}: 已审计批次日期见证未能验证，受限子树保持排除: {exc}"
                )
        if batch_date_witness is not None:
            sample_day = parse_date(batch_date_witness.get("date"))
        else:
            sample_day = parse_date(raw_day) if raw_day is not None else folder.market_date
        if source == "zhb" and raw_day is None:
            warnings.append(f"{folder.name}/zhb: 缺少 zhb_date as-of，快照跳过")
            return None, warnings
        if sample_day is None:
            warnings.append(f"{folder.name}/{source}: 缺少可用行情 as_of_date，快照跳过")
            return None, warnings
        try:
            valid = is_session(sample_day)
        except CalendarResolutionError as exc:
            warnings.append(f"{folder.name}/{source}: {exc}，快照跳过")
            return None, warnings
        if not valid:
            warnings.append(
                f"{folder.name}/{source}: 来源日期 {sample_day:%Y%m%d} 不是交易日，快照跳过"
            )
            return None, warnings
        if sample_day > source_capture_day:
            warnings.append(
                f"{folder.name}/{source}: 来源 as_of_date {sample_day:%Y%m%d} 晚于采集日 "
                f"{source_capture_day:%Y%m%d}，快照跳过"
            )
            return None, warnings
        domain = TRADING

    status = _source_status(folder.meta, source)
    if status in {"failed", "unwired", "deprecated", "no_key"}:
        warnings.append(f"{folder.name}/{source}: 来源状态为 {status}，快照跳过")
        return None, warnings
    if status == "partial":
        warnings.append(f"{folder.name}/{source}: 来源状态为 partial，样本按部分快照参与")

    phase = _phase(folder.meta, source_capture_day, sample_day, event, source, is_session)
    source_map = folder.meta.get("sources")
    source_entry = source_map.get(source) if isinstance(source_map, dict) else None
    declared_phase = str(
        source_entry.get("data_market_phase")
        if isinstance(source_entry, dict) and source_entry.get("data_market_phase")
        else folder.meta.get("market_phase") or ""
    ).lower()
    if (
        not event
        and captured is not None
        and sample_day == source_capture_day
        and declared_phase in {"closed", "intraday"}
    ):
        observed_phase = phase if phase in {"closed", "intraday"} else "unknown"
        if observed_phase != declared_phase:
            warnings.append(
                f"{folder.name}/{source}: market_phase={declared_phase} 与采集时间矛盾，"
                f"按采集时间判为 {observed_phase}"
            )
    if phase == "intraday":
        source_map = folder.meta.get("sources")
        source_entry = source_map.get(source) if isinstance(source_map, dict) else None
        capture_units = folder.meta.get("capture_units")
        has_unit_times = isinstance(capture_units, dict) and any(
            isinstance(unit, dict)
            and unit.get("collector") == source
            and unit.get("collector_started_at")
            for unit in capture_units.values()
        )
        if (
            isinstance(source_entry, dict)
            and source_entry.get("capture_scope") == "selected_units"
            and has_unit_times
        ):
            warnings.append(f"{folder.name}/{source}: 复合来源按接口单元采集时间逐字段判定交易阶段")
            phase = "unknown"
        else:
            warnings.append(f"{folder.name}/{source}: 采集时刻处于交易时段，排除出收盘碰撞输入")
            return None, warnings
    if phase == "unknown":
        warnings.append(f"{folder.name}/{source}: 采集时段未知，保留为候选样本但不计入 L1")

    if document.get("__error__"):
        warnings.append(f"{folder.name}/{source}: 原始文件包含整体错误，快照跳过")
        return None, warnings
    record_count = _record_count(document)
    if record_count == 0:
        warnings.append(f"{folder.name}/{source}: 没有可用记录，快照跳过")
        return None, warnings

    captured_at = captured
    snapshot = Snapshot(
        source=source,
        domain=domain,
        sample_date=sample_day,
        capture_date=source_capture_day,
        folder=folder.name,
        path=path,
        document=document,
        meta=folder.meta,
        phase=phase,
        status=status,
        record_count=record_count,
        captured_at=captured_at,
        date_origin=origin,
        batch_date_witness=batch_date_witness,
    )
    return snapshot, warnings


def select_snapshots(
    folders: Iterable[CaptureFolder],
    sources: set[str] | None = None,
    allowed_trading_folders: set[str] | frozenset[str] | None = None,
    allowed_event_folders: set[str] | frozenset[str] | None = None,
    checker: Callable[[date], bool] | None = None,
    allowed_trading_dates: set[str] | frozenset[str] | None = None,
    allowed_event_window: tuple[date, date] | None = None,
) -> tuple[list[Snapshot], list[str]]:
    """Load, validate, and deterministically deduplicate per-source snapshots.

    When supplied, ``allowed_trading_dates`` limits market snapshots to the
    effective trading dates selected for the current analysis window. Calendar
    event snapshots continue to use their natural-date window.
    """
    candidates: list[Snapshot] = []
    warnings: list[str] = []
    for folder in folders:
        warnings.extend(folder.warnings)
        try:
            raw_sources = raw_capture_sources(Path(folder.path))
        except OSError as exc:
            warnings.append(f"{folder.name}: 无法列出目录内容: {exc}")
            continue
        meta_sources = folder.meta.get("sources")
        if isinstance(meta_sources, dict):
            for source, info in meta_sources.items():
                if not isinstance(info, dict):
                    continue
                status = str(info.get("status") or "").lower()
                if status in {"failed", "partial"}:
                    warnings.append(f"{folder.name}/{source}: 采集状态 {status}")
                if status in {"ok", "partial"} and source not in raw_sources:
                    warnings.append(f"{folder.name}/{source}: meta 标记 {status} 但 raw 文件缺失")

        for source in sorted(raw_sources):
            if sources is not None and source not in sources:
                continue
            event = is_calendar_event_source(source)
            if (
                event
                and allowed_event_folders is not None
                and folder.name not in allowed_event_folders
                and (allowed_trading_folders is None or folder.name not in allowed_trading_folders)
            ):
                continue
            if (
                not event
                and allowed_trading_folders is not None
                and folder.name not in allowed_trading_folders
            ):
                continue
            path = os.path.join(folder.path, f"raw_{source}.json")
            document = _read_json(path)
            if document is None:
                warnings.append(f"{folder.name}/{source}: raw JSON 无法解析或不是对象")
                continue
            snapshot, problems = build_snapshot(folder, source, path, document, checker)
            warnings.extend(problems)
            if snapshot is not None:
                if snapshot.domain == CALENDAR and allowed_event_window is not None:
                    event_start, event_end = allowed_event_window
                    if not event_start <= snapshot.capture_date <= event_end and (
                        allowed_trading_folders is None
                        or folder.name not in allowed_trading_folders
                    ):
                        warnings.append(
                            f"{folder.name}/{source}: 来源采集日 "
                            f"{snapshot.capture_date:%Y%m%d} 不在本轮自然日窗口，快照跳过"
                        )
                        continue
                if (
                    snapshot.domain == TRADING
                    and allowed_trading_dates is not None
                    and snapshot.sample_date.strftime("%Y%m%d") not in allowed_trading_dates
                ):
                    warnings.append(
                        f"{folder.name}/{source}: 来源有效交易日 "
                        f"{snapshot.sample_date:%Y%m%d} 不在本轮行情交易日窗口，快照跳过"
                    )
                    continue
                candidates.append(snapshot)

    chosen: dict[tuple[str, str, str], Snapshot] = {}
    for snapshot in candidates:
        # Event runs may contain updates on later calendar days; preserve those
        # captures and let record-level event dates drive their sample identity.
        dedupe_date = (
            snapshot.capture_date.strftime("%Y%m%d")
            if snapshot.domain == CALENDAR
            else snapshot.sample_date.strftime("%Y%m%d")
        )
        key = (snapshot.source, snapshot.domain, dedupe_date)
        current = chosen.get(key)
        if current is None or snapshot.rank > current.rank:
            if current is not None:
                warnings.append(
                    f"重复快照 {snapshot.source}/{dedupe_date}: 选择 {snapshot.folder}，"
                    f"忽略 {current.folder}"
                )
            chosen[key] = snapshot
        else:
            warnings.append(
                f"重复快照 {snapshot.source}/{dedupe_date}: 保留 {current.folder}，"
                f"忽略 {snapshot.folder}"
            )
    return (
        sorted(chosen.values(), key=lambda item: (item.source, item.sample_date, item.folder)),
        warnings,
    )


def sample_date_key(domain: str, day: date) -> str:
    """Build a collision key that cannot mix trading and natural calendar days."""
    prefix = "C" if domain == CALENDAR else "T"
    return f"{prefix}:{day:%Y%m%d}"
