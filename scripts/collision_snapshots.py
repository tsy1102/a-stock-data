from __future__ import annotations

import hashlib
import json
import math
import re
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone

from scripts.collision_dates import (
    CALENDAR,
    TRADING,
    CalendarResolutionError,
    _phase,
    date_origin_rank,
    event_record_date,
    is_calendar_event_source,
    is_trading_session,
    parse_date,
    record_source_as_of_date,
    record_source_date_basis_unverified,
    sample_date_key,
)
from scripts.capture_catalog import CAPTURE_UNIT_CATALOG
from scripts.context_policy import CONTEXT_ONLY_SOURCES, CONTEXT_RECORD_PATHS
from scripts.date_utils import normalize_unix_seconds_date
from scripts.zhb_record_dates import zhb_field_date_qualified

_EVENT_DC_TRACE_FIELDS = frozenset({"source", "source_url", "fetched_at"})
_UNQUALIFIED_QUOTE_FIELDS = frozenset({"event_dc.ipo_calendar[].NEWEST_PRICE"})
_KPH_LADDER_SOURCE_RELATION = CAPTURE_UNIT_CATALOG["market_sources.kph_limit_ladder"][
    "source_relation"
]
_CHINA_TIMEZONE = timezone(timedelta(hours=8))


def _push2ex_runtime_pairs(pairs, path_prefix):
    """Keep the primary pool compatible; isolate other endpoint fields."""
    if not path_prefix or path_prefix == "limit_up_pool[]":
        return pairs
    branch = path_prefix.removesuffix("[]")
    prefix = "push2ex."
    result = []
    for fid, value in pairs:
        leaf = fid.removeprefix(prefix)
        # These names are emitted only by the yesterday-pool adapter.
        if branch == "yesterday_limit_pool" and leaf in {
            "y_first_seal",
            "y_limit_count",
            "yfbt",
            "ylbc",
            "amplitude_pct",
            "speed",
        }:
            # Registered adapter aliases documented in 20261127_push2ex_runtime_alias_mapping.
            result.append((fid, value))
        else:
            result.append((f"{prefix}{branch}.{leaf}", value))
    return result


def _capture_unit_for_field(snapshot, field_id, path_prefix=None):
    """Find the most specific catalogued capture unit that owns one raw path."""
    prefix = f"{snapshot.source}."
    if not field_id.startswith(prefix):
        return None, None
    field_parts = field_id[len(prefix) :].split(".")
    if snapshot.source == "push2ex" and path_prefix:
        branch = path_prefix.removesuffix("[]")
        if field_parts[0] != branch:
            field_parts = [branch, *field_parts]
    if snapshot.source == "fuyao" and field_parts:
        # Stock records are flattened without the raw stocks/code envelope.
        if field_parts[0] in {
            "snapshot",
            "valuation",
            "auction_final",
            "fin_indicators",
            "fin_report",
        }:
            field_parts = ["stocks", "*", *field_parts]
        elif field_parts[0] == "financials":
            field_parts = ["stocks", "*", *field_parts]
    units = snapshot.meta.get("capture_units")
    if not isinstance(units, dict):
        return None, None
    matches = []
    for unit_id, record in units.items():
        if not isinstance(record, dict) or record.get("collector") != snapshot.source:
            continue
        spec = CAPTURE_UNIT_CATALOG.get(unit_id)
        if not isinstance(spec, dict):
            continue
        for output_path in spec.get("output_paths", []):
            pattern = tuple(str(part) for part in output_path)
            if len(field_parts) < len(pattern):
                continue
            matches_path = all(
                expected == "*" or actual.removesuffix("[]") == expected.removesuffix("[]")
                for actual, expected in zip(field_parts, pattern)
            )
            if matches_path:
                specificity = (sum(part != "*" for part in pattern), len(pattern))
                matches.append((specificity, unit_id, record))
    if not matches:
        return None, None
    _, unit_id, record = max(matches, key=lambda item: item[0])
    return unit_id, record


def _capture_unit_timestamp(value):
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        # Earlier Windows captures used unpadded slash-separated dates.
        try:
            parsed = datetime.strptime(value.strip(), "%Y/%m/%d %H:%M:%S")
        except ValueError:
            return None
    if parsed.tzinfo is not None:
        return parsed.astimezone(_CHINA_TIMEZONE).replace(tzinfo=None)
    return parsed


def _field_capture_metadata(snapshot, field_id, sample_day, fallback_phase, path_prefix=None):
    unit_id, unit = _capture_unit_for_field(snapshot, field_id, path_prefix)
    if unit is None:
        source_entry = snapshot.meta.get("sources", {}).get(snapshot.source, {})
        if isinstance(source_entry, dict) and source_entry.get("capture_scope") == "selected_units":
            # The source timestamp belongs to the last partial refresh. It says
            # nothing about an unmatched sibling path.
            return (
                None,
                snapshot.capture_date,
                "unknown",
                "unknown",
                {"capture_unit_status": "unmatched_selected_units"},
            )
        return snapshot.captured_at, snapshot.capture_date, fallback_phase, snapshot.status, {}
    captured_at = _capture_unit_timestamp(unit.get("collector_started_at"))
    if captured_at is not None:
        capture_day = captured_at.date()
        phase = _phase(
            {
                "sources": {
                    snapshot.source: {
                        "source_capture_started_at": captured_at.isoformat(sep=" "),
                        "source_capture_date": capture_day.strftime("%Y%m%d"),
                        "data_market_phase": unit.get("market_phase"),
                    }
                }
            },
            capture_day,
            sample_day,
            snapshot.domain == CALENDAR,
            snapshot.source,
        )
    else:
        capture_day = snapshot.capture_date
        phase = "calendar" if snapshot.domain == CALENDAR else "unknown"
    unit_day = parse_date(unit.get("source_as_of_date"))
    if unit_day is not None and unit_day != sample_day and snapshot.domain != CALENDAR:
        phase = "unknown"
    unit_status = unit.get("status")
    status = (
        unit_status if unit_status in {"ok", "partial", "failed", "empty", "skipped"} else "unknown"
    )
    provenance = {
        "capture_unit": unit_id,
        "capture_unit_status": unit_status,
    }
    return captured_at, capture_day, phase, status, provenance


def _collision_value(value, *, include_structured=False):
    """Convert JSON source values into stable values the pair matcher can compare."""
    if value is None:
        return None
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, (int, float, str)):
        return value
    if include_structured and isinstance(value, (list, dict)):
        try:
            return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        except (TypeError, ValueError):
            return None
    return None


def _flatten(
    rec,
    source,
    scheme,
    code,
    date,
    out,
    *,
    include_structured_values=False,
    path_prefix=None,
    eligible_ineligible_subpaths=(),
):
    """把单只股票的原始记录扁平化为 (fid, value) 列表，写入 out。"""
    if not isinstance(rec, dict):
        return
    if rec.get("__error__") or "__skipped__" in rec:
        return
    field_prefix = f"{source}.{path_prefix}." if path_prefix else f"{source}."
    eligible_ineligible_subpaths = set(eligible_ineligible_subpaths)

    # 形态 A：fN 字典（ulist239 / push2_full / push2）
    data = rec.get("data")
    if isinstance(data, dict) and any(
        (isinstance(k, str) and (k.startswith("f") and k[1:].isdigit())) for k in data
    ):
        for k, v in data.items():
            if not isinstance(k, str) or k.startswith("__"):
                continue
            value = _collision_value(v, include_structured=include_structured_values)
            if value is not None:
                out.append((f"{field_prefix}{k}", value))
        return

    # 形态 B：位置列表（tencent / sina）
    flds = rec.get("fields")
    if isinstance(flds, list):
        for i, v in enumerate(flds):
            value = _collision_value(v, include_structured=include_structured_values)
            if value is not None:
                out.append(
                    (f"{source}.{path_prefix}[{i}]" if path_prefix else f"{source}[{i}]", value)
                )
        return

    # 形态 C：嵌套名典 / 标量（zhb full/stat/stat2/tipinfo、tdx quote_full/finance_info、fuyao *、…）
    for sub, subv in rec.items():
        if (
            not isinstance(sub, str)
            or sub.startswith("__")
            or (source == "event_dc" and sub in _EVENT_DC_TRACE_FIELDS)
            or (source == "clist" and sub == "_board_type")
            or sub
            in (
                "scheme",
                "n_fields",
                "url",
                "host",
                "secid",
                "zhb_date",
                "__error__",
                "__skipped__",
                "__source_meta__",
                "auction_snapshot_meta",
            )
        ):
            continue
        if isinstance(subv, dict):
            source_meta = subv.get("__source_meta__")
            subpath = f"{path_prefix}.{sub}" if path_prefix else sub
            if (
                isinstance(source_meta, dict)
                and source_meta.get("collision_eligible") is False
                and subpath not in eligible_ineligible_subpaths
            ):
                continue
            if source == "market_sources" and path_prefix == "cls_market_emotion":
                _flatten_market_source_mapping(subv, f"{field_prefix}{sub}", out)
                continue
            for k, v in subv.items():
                if not isinstance(k, str) or k.startswith("__"):
                    continue
                value = _collision_value(v, include_structured=include_structured_values)
                if value is not None:
                    out.append((f"{field_prefix}{sub}.{k}", value))
        else:
            value = _collision_value(subv, include_structured=include_structured_values)
            if value is not None:
                out.append((f"{field_prefix}{sub}", value))


def _flatten_market_source_mapping(value, path, out):
    """Preserve every leaf path in the nested CLS market-emotion response."""
    if not isinstance(value, dict):
        return
    for key, nested in value.items():
        if not isinstance(key, str) or key.startswith("__"):
            continue
        full_path = f"{path}.{key}"
        if isinstance(nested, dict):
            _flatten_market_source_mapping(nested, full_path, out)
            continue
        normalized = _collision_value(nested)
        if normalized is not None:
            out.append((full_path, normalized))


def _is_ftshare_limit_up_record(source, container_code):
    return source == "ftshare" and str(container_code).startswith(
        "__market_limit_up_pool_yesterday_"
    )


def _ftshare_limit_up_trade_date(source, container_code, record):
    if not _is_ftshare_limit_up_record(source, container_code) or not isinstance(record, dict):
        return None
    return parse_date(record.get("trade_date"))


def _record_code(record, container_code, source=None):
    raw_code = (
        record.get("zqdm")
        or record.get("f12")
        or record.get("code")
        or record.get("stockCode")
        or record.get("stock_code")
        or record.get("SECURITY_CODE")
        or record.get("ticker")
        or record.get("symbol")
    )
    code = str(raw_code or container_code)
    if source == "ftshare_rest":
        match = re.fullmatch(r"(?i)(\d{6})(?:\.(?:xshg|xshe|bjse|sh|sz|bj))?", code)
        if match:
            return match.group(1)
    if source == "ftshare" and _is_ftshare_limit_up_record(source, container_code):
        match = re.fullmatch(r"(?i)(\d{6})(?:\.[a-z]+)?", code)
        if match:
            return match.group(1)
    return code


def _without_context_records(doc, source):
    """Return a shallow copy with context-only record paths removed."""
    paths = CONTEXT_RECORD_PATHS.get(source, [])
    if not paths or not isinstance(doc, dict):
        return doc, []
    sanitized = dict(doc)
    excluded = []
    for path in paths:
        node = sanitized
        for part in path[:-1]:
            child = node.get(part) if isinstance(node, dict) else None
            if not isinstance(child, dict):
                node = None
                break
            child_copy = dict(child)
            node[part] = child_copy
            node = child_copy
        if not isinstance(node, dict) or path[-1] not in node:
            continue
        value = node.pop(path[-1])
        count = len(value) if isinstance(value, (dict, list)) else int(value is not None)
        excluded.append((".".join(path), count))
    return sanitized, excluded


def _record_containers(doc, source=None, include_context=False):
    """Return supported stock, record, and market-level record containers."""
    containers = []
    stocks = doc.get("stocks")
    if isinstance(stocks, dict):
        containers.append(stocks)
        if source and is_calendar_event_source(source):
            for stock_code, stock_record in stocks.items():
                if isinstance(stock_record, list):
                    containers.append(
                        {
                            f"{stock_code}#event{index}": record
                            for index, record in enumerate(stock_record)
                            if isinstance(record, dict)
                        }
                    )
                elif isinstance(stock_record, dict):
                    for key in ("records", "items", "announcements", "reports", "news"):
                        nested = stock_record.get(key)
                        if isinstance(nested, list):
                            containers.append(
                                {
                                    f"{stock_code}#{key}{index}": record
                                    for index, record in enumerate(nested)
                                    if isinstance(record, dict)
                                }
                            )
    records = doc.get("records")
    if isinstance(records, dict):
        containers.append(records)
    elif isinstance(records, list):
        containers.append({f"__{i}": value for i, value in enumerate(records)})
    for key, value in doc.items():
        if key in (
            "__source_meta__",
            "scheme",
            "field_meta",
            "zhb_date",
            "stocks",
            "records",
            "auction_snapshot_meta",
            # These composite market sources have their own date and path
            # contracts below. Do not flatten them into bare leaf names.
            "plate_rotation_matrix",
            "plate_rotation_top",
        ):
            continue
        if source == "clist" and key == "by_type":
            # by_type carries collector pagination counts, not market records.
            continue
        if source == "market_sources" and key == "kph_limit_ladder":
            # The composite capture date is only the request date for this
            # endpoint. Preserve its collection path so callers can qualify
            # each row by the verified limit_time event timestamp.
            continue
        if source == "market_sources" and key == "dragon_tiger_today":
            # This context-only Eastmoney endpoint has a row-level TRADE_DATE.
            # Keep it path-qualified in _record_containers_with_paths instead
            # of merging its leaf keys into the mixed market_sources namespace.
            continue
        if source == "ftshare" and key == "market":
            continue
        if source == "fuyao" and key == "market":
            # Fuyao market snapshots have endpoint-specific response dates and
            # field paths. Keep them out of the generic, undated market scope.
            continue
        if (
            isinstance(value, dict)
            and value
            and all(isinstance(item, (dict, list)) for item in value.values())
        ):
            containers.append(value)
        elif isinstance(value, list) and value and all(isinstance(item, dict) for item in value):
            containers.append({f"__{i}": item for i, item in enumerate(value)})
    if include_context and source == "ftshare":
        market = doc.get("market")
        records = market.get("limit_up_pool_yesterday") if isinstance(market, dict) else None
        if isinstance(records, list):
            containers.append(
                {
                    f"__market_limit_up_pool_yesterday_{index}": record
                    for index, record in enumerate(records)
                    if isinstance(record, dict)
                }
            )
    return containers


def _record_containers_with_paths(doc, source=None, include_context=False):
    """Return record containers with their top-level collection path when relevant."""
    if source == "push2ex":
        branches = ("limit_up_pool", "limit_down_pool", "limit_broken_pool", "yesterday_limit_pool")
        containers = []
        for branch in branches:
            rows = doc.get(branch) if isinstance(doc, dict) else None
            if isinstance(rows, list):
                containers.append(
                    (
                        branch + "[]",
                        {
                            f"__{branch}_{i}": row
                            for i, row in enumerate(rows)
                            if isinstance(row, dict)
                        },
                    )
                )
        residual = {k: v for k, v in doc.items() if k not in branches}
        containers.extend(
            (None, item) for item in _record_containers(residual, source, include_context)
        )
        return containers
    if source == "event_dc":
        collection_paths = ("ipo_calendar", "convertible_bonds")
        containers = []
        for collection_path in collection_paths:
            records = doc.get(collection_path) if isinstance(doc, dict) else None
            if isinstance(records, list):
                containers.append(
                    (
                        f"{collection_path}[]",
                        {
                            f"__{collection_path}_{index}": record
                            for index, record in enumerate(records)
                            if isinstance(record, dict)
                        },
                    )
                )
        residual = (
            {key: value for key, value in doc.items() if key not in collection_paths}
            if isinstance(doc, dict)
            else {}
        )
        containers.extend(
            (None, container) for container in _record_containers(residual, source, include_context)
        )
        return containers
    if source == "etf":
        containers = []
        for branch in ("etf_sh", "etf_sz"):
            records = doc.get(branch) if isinstance(doc, dict) else None
            if isinstance(records, list):
                containers.append(
                    (
                        branch,
                        {
                            f"__{branch}_{index}": record
                            for index, record in enumerate(records)
                            if isinstance(record, dict)
                        },
                    )
                )
        return containers
    if source == "market_sources":
        containers = []
        cls_market_emotion = doc.get("cls_market_emotion") if isinstance(doc, dict) else None
        if isinstance(cls_market_emotion, dict):
            containers.append(
                (
                    "cls_market_emotion",
                    {"__cls_market_emotion": cls_market_emotion},
                )
            )
        matrix = doc.get("plate_rotation_matrix") if isinstance(doc, dict) else None
        matrix_plates = matrix.get("plates") if isinstance(matrix, dict) else None
        if isinstance(matrix_plates, list):
            matrix_cells = {}
            for plate_index, plate in enumerate(matrix_plates):
                cells = plate.get("cells") if isinstance(plate, dict) else None
                if not isinstance(cells, list):
                    continue
                for cell_index, cell in enumerate(cells):
                    if isinstance(cell, dict):
                        matrix_cells[f"__plate_rotation_matrix_{plate_index}_{cell_index}"] = cell
            if matrix_cells:
                containers.append(("plate_rotation_matrix.plates[].cells[]", matrix_cells))
        ladder = doc.get("kph_limit_ladder") if isinstance(doc, dict) else None
        if isinstance(ladder, list):
            containers.append(
                (
                    "kph_limit_ladder",
                    {
                        f"__kph_limit_ladder_{index}": record
                        for index, record in enumerate(ladder)
                        if isinstance(record, dict)
                    },
                )
            )
        # These branches belong to different KPL endpoints. Keep their names
        # in the field identity even when they share a stock, date, or leaf.
        for branch in ("kpl_plate_strength", "stock_changes_8201"):
            records = doc.get(branch) if isinstance(doc, dict) else None
            if isinstance(records, list):
                containers.append(
                    (
                        f"{branch}[]",
                        {
                            f"__{branch}_{index}": record
                            for index, record in enumerate(records)
                            if isinstance(record, dict)
                        },
                    )
                )
        # KPL statistics are object responses. Preserve their endpoint paths
        # just like list responses so same-named metrics cannot collapse.
        for branch in ("kpl_sentiment", "kpl_up_down", "kpl_broken_ratio"):
            record = doc.get(branch) if isinstance(doc, dict) else None
            if isinstance(record, dict):
                containers.append((branch, {f"__{branch}": record}))
            elif isinstance(record, list):
                containers.append(
                    (
                        f"{branch}[]",
                        {
                            f"__{branch}_{index}": item
                            for index, item in enumerate(record)
                            if isinstance(item, dict)
                        },
                    )
                )
        dragon_tiger = doc.get("dragon_tiger_today") if isinstance(doc, dict) else None
        if include_context and isinstance(dragon_tiger, list):
            containers.append(
                (
                    "dragon_tiger_today[]",
                    {
                        f"__dragon_tiger_today_{index}": record
                        for index, record in enumerate(dragon_tiger)
                        if isinstance(record, dict)
                    },
                )
            )
        qualified_branches = {
            "cls_market_emotion",
            "kpl_sentiment",
            "kpl_up_down",
            "kpl_broken_ratio",
            "kpl_plate_strength",
            "stock_changes_8201",
        }
        residual = {key: value for key, value in doc.items() if key not in qualified_branches}
        containers.extend(
            (None, container) for container in _record_containers(residual, source, include_context)
        )
        return containers
    if source == "fuyao":
        residual = {key: value for key, value in doc.items() if key != "market"}
        containers = [
            (None, container)
            for container in _record_containers(residual, source, include_context=False)
        ]
        market = doc.get("market") if isinstance(doc, dict) else None
        benchmark = market.get("short_term_benchmark") if isinstance(market, dict) else None
        if isinstance(benchmark, list):
            containers.append(
                (
                    "market.short_term_benchmark[]",
                    {
                        f"__short_term_benchmark_{index}": record
                        for index, record in enumerate(benchmark)
                        if isinstance(record, dict)
                    },
                )
            )
        if not include_context:
            return containers
        if not isinstance(market, dict):
            return containers
        dragon = market.get("dragon_tiger")
        if isinstance(dragon, dict):
            for collection in ("stock_items", "hot_money_items"):
                records = dragon.get(collection)
                if isinstance(records, list):
                    containers.append(
                        (
                            f"market.dragon_tiger.{collection}[]",
                            {
                                f"__dragon_tiger_{collection}_{index}": record
                                for index, record in enumerate(records)
                                if isinstance(record, dict)
                            },
                        )
                    )
                    if collection == "hot_money_items":
                        row_records = {}
                        for outer, item in enumerate(records):
                            rows = item.get("rows") if isinstance(item, dict) else None
                            if not isinstance(rows, list):
                                continue
                            for inner, row in enumerate(rows):
                                if isinstance(row, dict):
                                    row_records[
                                        f"__dragon_tiger_hot_money_rows_{outer}_{inner}"
                                    ] = row
                        if row_records:
                            containers.append(
                                (
                                    "market.dragon_tiger.hot_money_items[].rows[]",
                                    row_records,
                                )
                            )
        elif isinstance(dragon, list):
            # Compatibility with retained pre-fix captures. They have no
            # echoed response date and therefore remain folder-dated only.
            containers.append(
                (
                    "market.dragon_tiger[]",
                    {
                        f"__dragon_tiger_legacy_{index}": record
                        for index, record in enumerate(dragon)
                        if isinstance(record, dict)
                    },
                )
            )
        hot_list = market.get("hot_list_hour")
        if isinstance(hot_list, list):
            containers.append(
                (
                    "market.hot_list_hour[]",
                    {
                        f"__hot_list_hour_{index}": record
                        for index, record in enumerate(hot_list)
                        if isinstance(record, dict)
                    },
                )
            )
        return containers
    if source == "ftshare":
        containers = [(None, container) for container in _record_containers(doc, source, False)]
        market = doc.get("market") if isinstance(doc, dict) else None
        rows = market.get("limit_up_pool_yesterday") if isinstance(market, dict) else None
        if include_context and isinstance(rows, list):
            containers.append(
                (
                    "market.limit_up_pool_yesterday[]",
                    {
                        f"__market_limit_up_pool_yesterday_{index}": row
                        for index, row in enumerate(rows)
                        if isinstance(row, dict)
                    },
                )
            )
        return containers
    return [(None, container) for container in _record_containers(doc, source, include_context)]


def _kph_ladder_record_date(source, path_prefix, record):
    """Resolve one KPH ladder row's event date from its Unix-second timestamp."""
    if source != "market_sources" or path_prefix != "kph_limit_ladder":
        return None
    value = record.get("limit_time") if isinstance(record, dict) else None
    # The verified field unit is Unix seconds. Do not reinterpret compact
    # HHMMSS values or silently accept a different timestamp precision.
    normalized = normalize_unix_seconds_date(value)
    return parse_date(normalized)


def _event_identity(source, record, container_code, entity_code):
    """Use a shared title fingerprint or a source-scoped fallback event id."""
    title = next(
        (
            record.get(key)
            for key in ("title", "announcementTitle", "announcement_title", "headline", "question")
            if record.get(key) not in (None, "")
        ),
        None,
    )
    if title is not None:
        normalized_title = re.sub(r"\s+", " ", str(title)).strip().casefold()
        if normalized_title:
            fingerprint = hashlib.sha256(normalized_title.encode("utf-8")).hexdigest()[:20]
            return f"shared:{entity_code}:{fingerprint}"
    source_id = (
        record.get("id")
        or record.get("announcementId")
        or record.get("reportId")
        or record.get("question_id")
        or record.get("answer_id")
        or container_code
    )
    return f"source:{source}:{source_id}"


def load_snapshots(
    snapshots,
    store,
    diagnostics,
    event_start=None,
    event_end=None,
    include_context=False,
    excluded_sources=None,
    allowed_trading_dates=None,
    source_relation_store=None,
):
    """Flatten selected source snapshots using domain-qualified sample dates."""
    total = 0
    sample_ranks = {}
    field_capture_cache = {}
    source_relation_sample_ranks = {}
    duplicate_count = 0
    duplicate_examples = []
    undated_event_counts = defaultdict(int)
    future_event_counts = defaultdict(int)
    undated_market_counts = defaultdict(int)
    unverified_market_date_basis_counts = defaultdict(int)
    out_of_window_market_counts = defaultdict(int)
    future_market_counts = defaultdict(int)
    invalid_market_date_counts = defaultdict(int)
    calendar_error_counts = defaultdict(int)
    allowed_trading_dates = (
        {
            day.strftime("%Y%m%d") if isinstance(day, date) else str(day).replace("-", "")
            for day in allowed_trading_dates
        }
        if allowed_trading_dates is not None
        else None
    )
    for snapshot in snapshots:
        if isinstance(excluded_sources, dict) and snapshot.source in excluded_sources:
            identity = excluded_sources[snapshot.source]
            interface_id = identity.get("interface_id") if isinstance(identity, dict) else identity
            diagnostics.append(
                f"{snapshot.folder}/{snapshot.source}: 日常碰撞已排除来源身份 "
                f"{interface_id or (identity.get('status') if isinstance(identity, dict) else 'unknown')}"
            )
            continue
        if snapshot.source in CONTEXT_ONLY_SOURCES and not include_context:
            diagnostics.append(
                f"{snapshot.folder}/{snapshot.source}: 纯市场上下文源已按默认策略排除；"
                "如需研究性碰撞请使用 --include-context"
            )
            continue
        doc = snapshot.document
        if not include_context:
            doc, excluded_context = _without_context_records(doc, snapshot.source)
            for path, count in excluded_context:
                diagnostics.append(
                    f"{snapshot.folder}/{snapshot.source}/{path}: 默认碰撞已排除上下文记录"
                    f"（{count} 条）"
                )
        if snapshot.source == "kph":
            pagination = doc.get("pagination")
            if not isinstance(pagination, dict) or pagination.get("complete") is not True:
                diagnostics.append(
                    f"{snapshot.folder}/kph: KPH 历史碰撞要求 pagination.complete=true；"
                    "旧样本缺少完整分页证明，已排除"
                )
                continue
        scheme = doc.get("scheme")
        source_meta = doc.get("__source_meta__")
        reuse = source_meta.get("route_reuse") if isinstance(source_meta, dict) else None
        reused_codes = (
            set(reuse.get("codes", []))
            if snapshot.source == "em_fund_flow"
            and isinstance(reuse, dict)
            and reuse.get("source") == "push2"
            and isinstance(reuse.get("codes"), list)
            else set()
        )
        if reused_codes:
            diagnostics.append(
                f"{snapshot.folder}/em_fund_flow: {len(reused_codes)} 条复用 push2 的记录"
                "不作为独立碰撞证据"
            )
        auction_meta = doc.get("auction_snapshot_meta")
        if isinstance(auction_meta, dict) and auction_meta.get("collision_eligible") is False:
            batch_witness = snapshot.batch_date_witness
            if isinstance(batch_witness, dict) and batch_witness.get("validated") is True:
                diagnostic = (
                    f"{snapshot.folder}/{snapshot.source}/stocks.*.auction_final: "
                    "来源原始 collision_eligible=false；按已审计批次日期见证仅开放精确竞价子树，"
                    f"date={batch_witness.get('date')}，items={batch_witness.get('item_count')}，"
                    f"evidence={batch_witness.get('evidence_file')}，"
                    "响应组装时间戳不作为数据日期"
                )
            else:
                diagnostic = (
                    f"{snapshot.folder}/{snapshot.source}/stocks.*.auction_final: "
                    f"竞价子树已排除；reason={auction_meta.get('exclusion_reason') or 'unspecified'}，"
                    f"data_status={auction_meta.get('data_status')!r}，"
                    f"source_data_date={auction_meta.get('source_data_date')!r}，"
                    f"source_data_date_basis={auction_meta.get('source_data_date_basis')!r}，"
                    f"response_timestamp={auction_meta.get('response_timestamp')!r}，"
                    f"response_timestamp_date={auction_meta.get('response_timestamp_date')!r}"
                    "（仅响应组装时间，不作为数据日期），"
                    f"记录数={auction_meta.get('item_count', 0)}"
                )
            diagnostics.append(diagnostic)
        kpl_unit_meta = (
            doc.get("__source_meta__", {}).get("kpl_plate_strength")
            if snapshot.source == "market_sources" and isinstance(doc.get("__source_meta__"), dict)
            else None
        )
        has_kpl_rows = bool(doc.get("kpl_plate_strength"))
        if has_kpl_rows and (
            not isinstance(kpl_unit_meta, dict)
            or kpl_unit_meta.get("collision_eligible") is not True
        ):
            reason = (
                kpl_unit_meta.get("collision_exclusion_reason")
                if isinstance(kpl_unit_meta, dict)
                else None
            ) or "历史快照未明确声明符合当前 Type=1 字段语义，默认排除"
            diagnostics.append(
                f"{snapshot.folder}/market_sources/kpl_plate_strength: 已排除正式碰撞；{reason}"
            )
            doc = dict(doc)
            doc.pop("kpl_plate_strength", None)
        if snapshot.source == "market_sources" and doc.get("stock_changes_8201"):
            # The adapter's date is locally generated. It cannot qualify these
            # rows for trading-day collisions without an independent witness.
            diagnostics.append(
                f"{snapshot.folder}/market_sources/stock_changes_8201: "
                "响应无独立业务日期，已排除正式碰撞"
            )
            doc = dict(doc)
            doc.pop("stock_changes_8201", None)
        for path_prefix, container in _record_containers_with_paths(
            doc, snapshot.source, include_context=include_context
        ):
            for container_code, rec in container.items():
                if container_code in reused_codes:
                    continue
                if not isinstance(rec, dict):
                    continue
                sample_day = snapshot.sample_date
                sample_phase = snapshot.phase
                if snapshot.domain == CALENDAR:
                    event_day = event_record_date(snapshot.source, rec)
                    if event_day is None:
                        undated_event_counts[(snapshot.folder, snapshot.source)] += 1
                        continue
                    if event_start is not None and event_day < event_start:
                        continue
                    if event_end is not None and event_day > event_end:
                        future_event_counts[(snapshot.folder, snapshot.source)] += 1
                        continue
                    sample_day = event_day
                    day_key = sample_date_key(CALENDAR, event_day)
                    sample_date_origin = "record.event_date"
                else:
                    ftshare_trade_day = _ftshare_limit_up_trade_date(
                        snapshot.source, container_code, rec
                    )
                    if _is_ftshare_limit_up_record(snapshot.source, container_code):
                        if ftshare_trade_day is None:
                            undated_market_counts[(snapshot.folder, snapshot.source)] += 1
                            continue
                        trade_day_text = ftshare_trade_day.strftime("%Y%m%d")
                        if ftshare_trade_day > snapshot.sample_date or (
                            allowed_trading_dates is not None
                            and trade_day_text not in allowed_trading_dates
                        ):
                            out_of_window_market_counts[(snapshot.folder, snapshot.source)] += 1
                            continue
                        sample_day = ftshare_trade_day
                        day_key = sample_date_key(TRADING, ftshare_trade_day)
                        sample_date_origin = "record.trade_date"
                    elif snapshot.source == "etf":
                        etf_trade_day = record_source_as_of_date(snapshot.source, rec)
                        if etf_trade_day is None:
                            if record_source_date_basis_unverified(snapshot.source, rec):
                                unverified_market_date_basis_counts[
                                    (snapshot.folder, snapshot.source)
                                ] += 1
                            else:
                                undated_market_counts[(snapshot.folder, snapshot.source)] += 1
                            continue
                        if etf_trade_day > snapshot.capture_date:
                            future_market_counts[(snapshot.folder, snapshot.source)] += 1
                            continue
                        etf_trade_day_text = etf_trade_day.strftime("%Y%m%d")
                        if (
                            allowed_trading_dates is not None
                            and etf_trade_day_text not in allowed_trading_dates
                        ):
                            out_of_window_market_counts[(snapshot.folder, snapshot.source)] += 1
                            continue
                        if allowed_trading_dates is None:
                            try:
                                is_session = is_trading_session(etf_trade_day)
                            except CalendarResolutionError:
                                calendar_error_counts[(snapshot.folder, snapshot.source)] += 1
                                continue
                            if not is_session:
                                invalid_market_date_counts[(snapshot.folder, snapshot.source)] += 1
                                continue
                        sample_day = etf_trade_day
                        day_key = sample_date_key(TRADING, etf_trade_day)
                        sample_date_origin = "record.as_of_date"
                        if etf_trade_day < snapshot.capture_date:
                            sample_phase = "closed"
                    else:
                        day_key = snapshot.day_key
                        sample_date_origin = snapshot.date_origin
                    if (
                        snapshot.source == "market_sources"
                        and path_prefix == "plate_rotation_matrix.plates[].cells[]"
                    ):
                        matrix_trade_day = parse_date(rec.get("date"))
                        if matrix_trade_day is None:
                            undated_market_counts[(snapshot.folder, snapshot.source)] += 1
                            continue
                        if matrix_trade_day > snapshot.capture_date:
                            future_market_counts[(snapshot.folder, snapshot.source)] += 1
                            continue
                        matrix_trade_day_text = matrix_trade_day.strftime("%Y%m%d")
                        if (
                            allowed_trading_dates is not None
                            and matrix_trade_day_text not in allowed_trading_dates
                        ):
                            out_of_window_market_counts[(snapshot.folder, snapshot.source)] += 1
                            continue
                        if allowed_trading_dates is None:
                            try:
                                is_session = is_trading_session(matrix_trade_day)
                            except CalendarResolutionError:
                                calendar_error_counts[(snapshot.folder, snapshot.source)] += 1
                                continue
                            if not is_session:
                                invalid_market_date_counts[(snapshot.folder, snapshot.source)] += 1
                                continue
                        sample_day = matrix_trade_day
                        day_key = sample_date_key(TRADING, matrix_trade_day)
                        sample_date_origin = "record.date"
                        if matrix_trade_day < snapshot.capture_date:
                            sample_phase = "closed"
                    elif snapshot.source == "market_sources" and path_prefix == "kph_limit_ladder":
                        kph_ladder_trade_day = _kph_ladder_record_date(
                            snapshot.source, path_prefix, rec
                        )
                        if kph_ladder_trade_day is None:
                            undated_market_counts[(snapshot.folder, snapshot.source)] += 1
                            continue
                        if kph_ladder_trade_day > snapshot.capture_date:
                            future_market_counts[(snapshot.folder, snapshot.source)] += 1
                            continue
                        kph_trade_day_text = kph_ladder_trade_day.strftime("%Y%m%d")
                        if (
                            allowed_trading_dates is not None
                            and kph_trade_day_text not in allowed_trading_dates
                        ):
                            out_of_window_market_counts[(snapshot.folder, snapshot.source)] += 1
                            continue
                        if allowed_trading_dates is None:
                            try:
                                is_session = is_trading_session(kph_ladder_trade_day)
                            except CalendarResolutionError:
                                calendar_error_counts[(snapshot.folder, snapshot.source)] += 1
                                continue
                            if not is_session:
                                invalid_market_date_counts[(snapshot.folder, snapshot.source)] += 1
                                continue
                        sample_day = kph_ladder_trade_day
                        day_key = sample_date_key(TRADING, kph_ladder_trade_day)
                        sample_date_origin = "record.limit_time_unix_seconds"
                        if kph_ladder_trade_day < snapshot.capture_date:
                            sample_phase = "closed"
                    elif (
                        snapshot.source == "market_sources"
                        and path_prefix == "dragon_tiger_today[]"
                    ):
                        lhb_trade_day = parse_date(rec.get("TRADE_DATE"))
                        if lhb_trade_day is None:
                            undated_market_counts[(snapshot.folder, snapshot.source)] += 1
                            continue
                        if lhb_trade_day > snapshot.capture_date:
                            future_market_counts[(snapshot.folder, snapshot.source)] += 1
                            continue
                        lhb_trade_day_text = lhb_trade_day.strftime("%Y%m%d")
                        if (
                            allowed_trading_dates is not None
                            and lhb_trade_day_text not in allowed_trading_dates
                        ):
                            out_of_window_market_counts[(snapshot.folder, snapshot.source)] += 1
                            continue
                        if allowed_trading_dates is None:
                            try:
                                is_session = is_trading_session(lhb_trade_day)
                            except CalendarResolutionError:
                                calendar_error_counts[(snapshot.folder, snapshot.source)] += 1
                                continue
                            if not is_session:
                                invalid_market_date_counts[(snapshot.folder, snapshot.source)] += 1
                                continue
                        sample_day = lhb_trade_day
                        day_key = sample_date_key(TRADING, lhb_trade_day)
                        sample_date_origin = "record.TRADE_DATE"
                        if lhb_trade_day < snapshot.capture_date:
                            sample_phase = "closed"
                    elif (
                        snapshot.source == "fuyao"
                        and isinstance(path_prefix, str)
                        and (
                            path_prefix.startswith("market.dragon_tiger.")
                            or path_prefix == "market.short_term_benchmark[]"
                        )
                    ):
                        if path_prefix == "market.short_term_benchmark[]":
                            units = snapshot.meta.get("capture_units", {})
                            unit = (
                                units.get("fuyao.short_term_benchmark", {})
                                if isinstance(units, dict)
                                else {}
                            )
                            response_trade_day = (
                                parse_date(unit.get("source_as_of_date"))
                                if isinstance(unit, dict)
                                and unit.get("source_as_of_date_basis") == "response.data.date"
                                else None
                            )
                        else:
                            market = snapshot.document.get("market")
                            dragon = (
                                market.get("dragon_tiger") if isinstance(market, dict) else None
                            )
                            response_trade_day = (
                                parse_date(dragon.get("trade_date"))
                                if isinstance(dragon, dict)
                                else None
                            )
                        if response_trade_day is None:
                            undated_market_counts[(snapshot.folder, snapshot.source)] += 1
                            continue
                        if response_trade_day > snapshot.capture_date:
                            future_market_counts[(snapshot.folder, snapshot.source)] += 1
                            continue
                        response_day_text = response_trade_day.strftime("%Y%m%d")
                        if allowed_trading_dates is not None:
                            if response_day_text not in allowed_trading_dates:
                                out_of_window_market_counts[(snapshot.folder, snapshot.source)] += 1
                                continue
                        else:
                            try:
                                is_session = is_trading_session(response_trade_day)
                            except CalendarResolutionError:
                                calendar_error_counts[(snapshot.folder, snapshot.source)] += 1
                                continue
                            if not is_session:
                                invalid_market_date_counts[(snapshot.folder, snapshot.source)] += 1
                                continue
                        sample_day = response_trade_day
                        day_key = sample_date_key(TRADING, response_trade_day)
                        sample_date_origin = (
                            "source_as_of"
                            if path_prefix == "market.short_term_benchmark[]"
                            else "response.trade_date"
                        )
                        if response_trade_day < snapshot.capture_date:
                            sample_phase = "closed"

                raw_code = (
                    rec.get("zqdm")
                    or rec.get("f12")
                    or rec.get("code")
                    or rec.get("stockCode")
                    or rec.get("stock_code")
                    or rec.get("SECURITY_CODE")
                    or rec.get("ticker")
                )
                code = (
                    str(raw_code or container_code)
                    if snapshot.domain == CALENDAR
                    else _record_code(rec, container_code, source=snapshot.source)
                )
                if snapshot.domain == CALENDAR:
                    entity_code = str(raw_code or "")
                    if not entity_code and re.fullmatch(r"\d{6,}", str(container_code)):
                        entity_code = str(container_code)
                    event_id = _event_identity(snapshot.source, rec, container_code, entity_code)
                    code = f"{code}#event:{event_id}"
                pairs = []
                _flatten(
                    rec,
                    snapshot.source,
                    scheme,
                    code,
                    day_key,
                    pairs,
                    include_structured_values=_is_ftshare_limit_up_record(
                        snapshot.source, container_code
                    ),
                    path_prefix=None if snapshot.source == "push2ex" else path_prefix,
                    eligible_ineligible_subpaths=(
                        snapshot.batch_date_witness.get("eligible_subpaths", [])
                        if isinstance(snapshot.batch_date_witness, dict)
                        and snapshot.batch_date_witness.get("validated") is True
                        else ()
                    ),
                )
                if snapshot.source == "push2ex":
                    pairs = _push2ex_runtime_pairs(pairs, path_prefix)
                for fid, value in pairs:
                    if fid in _UNQUALIFIED_QUOTE_FIELDS:
                        # Quote enrichment has no verified per-row trade date.
                        continue
                    if snapshot.source == "zhb" and not zhb_field_date_qualified(
                        rec, fid, doc.get("zhb_date")
                    ):
                        continue
                    field_sample_date_origin = sample_date_origin
                    field_batch_witness = None
                    batch_witness = snapshot.batch_date_witness
                    if isinstance(batch_witness, dict) and batch_witness.get("validated") is True:
                        for eligible_subpath in batch_witness.get("eligible_subpaths", []):
                            if fid.startswith(f"{snapshot.source}.{eligible_subpath}."):
                                field_sample_date_origin = "audited_batch_value_date_witness"
                                field_batch_witness = batch_witness
                                break
                    capture_key = (id(snapshot), fid, sample_day, sample_phase, path_prefix)
                    if capture_key not in field_capture_cache:
                        field_capture_cache[capture_key] = _field_capture_metadata(
                            snapshot, fid, sample_day, sample_phase, path_prefix
                        )
                    (
                        field_captured_at,
                        field_capture_date,
                        field_phase,
                        field_status,
                        capture_unit_provenance,
                    ) = field_capture_cache[capture_key]
                    if capture_unit_provenance.get("capture_unit") and snapshot.domain != CALENDAR:
                        unit = snapshot.meta.get("capture_units", {}).get(
                            capture_unit_provenance["capture_unit"], {}
                        )
                        unit_day = parse_date(unit.get("source_as_of_date"))
                        basis = str(unit.get("source_as_of_date_basis") or "")
                        if unit_day == sample_day and basis.startswith(
                            ("response.", "record.", "validated_response.")
                        ):
                            field_sample_date_origin = "source_as_of"
                        elif field_sample_date_origin == "source_as_of":
                            field_sample_date_origin = "capture_unit_date_unconfirmed"
                    key = (code, day_key)
                    sample_meta = {
                        "phase": field_phase,
                        "source": snapshot.source,
                        "capture_folder": snapshot.folder,
                        "capture_date": field_capture_date.strftime("%Y%m%d"),
                        "as_of_date": sample_day.strftime("%Y%m%d"),
                        "as_of_date_origin": field_sample_date_origin,
                        **(
                            {"audited_batch_date_witness": field_batch_witness}
                            if field_batch_witness is not None
                            else {}
                        ),
                        "captured_at": (
                            field_captured_at.isoformat(timespec="seconds")
                            if field_captured_at
                            else None
                        ),
                        "status": field_status,
                        "domain": snapshot.domain,
                        **capture_unit_provenance,
                    }
                    field_rank = (
                        {"closed": 2, "calendar": 2, "unknown": 1, "intraday": 0}.get(
                            field_phase, 0
                        ),
                        date_origin_rank(field_sample_date_origin),
                        {"ok": 3, "partial": 2, "unknown": 1}.get(field_status, 0),
                        snapshot.record_count,
                        sample_meta["captured_at"] or "",
                        snapshot.folder,
                    )
                    if (
                        source_relation_store is not None
                        and snapshot.source == "market_sources"
                        and path_prefix == "kph_limit_ladder"
                    ):
                        source_relation_alias = _KPH_LADDER_SOURCE_RELATION["runtime_alias"]
                        source_prefix = f"{snapshot.source}.kph_limit_ladder."
                        if fid.startswith(source_prefix):
                            route_fid = f"{source_relation_alias}.{fid[len(source_prefix):]}"
                            route_rank_key = (route_fid, key)
                            previous_route_rank = source_relation_sample_ranks.get(route_rank_key)
                            if previous_route_rank is None or field_rank >= previous_route_rank:
                                route_sample_meta = {
                                    **sample_meta,
                                    "source": source_relation_alias,
                                    "collector_source": snapshot.source,
                                }
                                source_relation_store[route_fid]["vals"][key] = value
                                source_relation_store[route_fid].setdefault("sample_meta", {})[
                                    key
                                ] = route_sample_meta
                                source_relation_store[route_fid]["scheme"] = scheme
                                source_relation_store[route_fid]["src"] = source_relation_alias
                                source_relation_sample_ranks[route_rank_key] = field_rank
                        else:
                            diagnostics.append(
                                f"{snapshot.folder}/{snapshot.source}/kph_limit_ladder: "
                                f"字段身份 {fid} 不符合复合来源前缀，未投影到路线关系视图"
                            )
                    rank_key = (fid, key)
                    previous_rank = sample_ranks.get(rank_key)
                    if previous_rank is not None and field_rank < previous_rank:
                        duplicate_count += 1
                        if len(duplicate_examples) < 10:
                            duplicate_examples.append(f"{fid}/{code}/{day_key}")
                        continue
                    if previous_rank is not None:
                        duplicate_count += 1
                        if len(duplicate_examples) < 10:
                            duplicate_examples.append(f"{fid}/{code}/{day_key}")
                    store[fid]["vals"][key] = value
                    store[fid].setdefault("sample_meta", {})[key] = sample_meta
                    store[fid]["scheme"] = scheme
                    store[fid]["src"] = snapshot.source
                    sample_ranks[rank_key] = field_rank
                    total += 1
    if duplicate_count:
        diagnostics.append(
            f"折叠 {duplicate_count} 条重复字段样本，按快照质量择优；示例: "
            + ", ".join(duplicate_examples)
        )
    for (folder, source), count in sorted(undated_event_counts.items()):
        diagnostics.append(f"{folder}/{source}: {count} 条事件记录缺少可解析的自然日，已跳过")
    for (folder, source), count in sorted(future_event_counts.items()):
        diagnostics.append(f"{folder}/{source}: {count} 条事件记录晚于报告日，已跳过")
    for (folder, source), count in sorted(undated_market_counts.items()):
        diagnostics.append(f"{folder}/{source}: {count} 条市场记录缺少可解析的来源交易日，已跳过")
    for (folder, source), count in sorted(unverified_market_date_basis_counts.items()):
        diagnostics.append(
            f"{folder}/{source}: {count} 条 SZ ETF 记录日期值可解析，但缺少已验证的数据日期依据，已跳过"
        )
    for (folder, source), count in sorted(future_market_counts.items()):
        diagnostics.append(f"{folder}/{source}: {count} 条市场记录的来源日期晚于采集日，已跳过")
    for (folder, source), count in sorted(invalid_market_date_counts.items()):
        diagnostics.append(f"{folder}/{source}: {count} 条市场记录的来源日期不是交易日，已跳过")
    for (folder, source), count in sorted(calendar_error_counts.items()):
        diagnostics.append(
            f"{folder}/{source}: 交易日历无法确认 {count} 条市场记录的来源日期，已跳过"
        )
    for (folder, source), count in sorted(out_of_window_market_counts.items()):
        diagnostics.append(f"{folder}/{source}: {count} 条市场记录不在所选交易日窗口内，已跳过")
    return total
