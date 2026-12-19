"""Daily, rate-limited samples for pinned interface-reference repositories.

The output is exploratory evidence. It is deliberately kept outside the field
collision and registry write paths.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import threading
from typing import Any, Callable, Mapping
from urllib.error import URLError

from scripts.axdata_crosswalk_summary import read_summary
from scripts.reference_field_semantics import reference_semantic_warnings
from stock_common.levistock_contracts import QUARANTINED_AXDATA_INTERFACES

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CROSSWALK_PATH = PROJECT_ROOT / "docs" / "axdata_interface_crosswalk.json"
CROSSWALK_SUMMARY_PATH = PROJECT_ROOT / "docs" / "axdata_interface_crosswalk_summary.json"
CAPTURE_FILENAME = "reference_repository_capture.jsonl.gz"
PARTIAL_FILENAME = ".reference_repository_capture.jsonl.partial"
SUMMARY_FILENAME = "reference_repository_capture_summary.json"
SAMPLE_CODE_LIMIT = 20
PAGE_LIMIT = 100
DATE_LOOKBACK_DAYS = 90
CAPTURE_SCHEMA_VERSION = 2

LIMIT_UP_PROJECT_FIELDS = {
    "symbol": "code",
    "name": "name",
    "last_price": "price",
    "change_pct": "change_pct",
    "amount": "amount",
    "float_market_value": "circulating_value",
    "turnover_rate": "turnover_rate",
    "first_limit_time": "first_limit_time",
    "last_limit_time": "last_limit_time",
    "continuous_count": "limit_count",
    "open_times": "broken_count",
    "main_inflow": "limit_fund",
    "sector": "sector",
}


def _limit_up_project_coverage(
    data_date: str, market_phase: str, project_capture: Mapping[str, Any] | None
) -> dict[str, Any] | None:
    """Qualify a complete same-run Push2EX response for AxData route reuse."""
    if not isinstance(project_capture, Mapping):
        return None
    raw = project_capture.get("push2ex")
    units = project_capture.get("capture_units")
    unit = units.get("push2ex.limit_up_pool") if isinstance(units, Mapping) else None
    if not isinstance(raw, Mapping) or not isinstance(unit, Mapping):
        return None
    params = unit.get("request_parameters")
    rows = raw.get("limit_up_pool")
    if (
        unit.get("status") != "ok"
        or unit.get("interface_id") != "https://push2ex.eastmoney.com/getTopicZTPool"
        or re.sub(r"\D", "", str(unit.get("requested_data_date") or ""))
        != re.sub(r"\D", "", data_date)
        or unit.get("market_phase") != market_phase
        or not isinstance(params, Mapping)
        or params.get("complete") is not True
        or re.sub(r"\D", "", str(params.get("date_str") or "")) != re.sub(r"\D", "", data_date)
        or not isinstance(rows, list)
        or not rows
        or params.get("declared_total") != len(rows)
        or params.get("returned_total") != len(rows)
    ):
        return None
    codes = set()
    for row in rows:
        if not isinstance(row, Mapping) or not set(LIMIT_UP_PROJECT_FIELDS.values()) <= row.keys():
            return None
        evidence = row.get("__source_meta__")
        if (
            not isinstance(evidence, Mapping)
            or not {"limit_price_raw", "market_code_raw", "zt_days_raw", "zt_count_raw"}
            <= evidence.keys()
            or evidence.get("limit_price_scale") != 1000
            or evidence.get("missing_route_fields") != []
        ):
            return None
        # A metadata key can exist with a null or malformed value in old archives.
        # Such rows cannot cover an additional route that needs those fields.
        for key in ("limit_price_raw", "market_code_raw", "zt_days_raw", "zt_count_raw"):
            value = evidence[key]
            try:
                number = float(value)
            except (TypeError, ValueError, OverflowError):
                return None
            if isinstance(value, bool) or not math.isfinite(number) or number < 0:
                return None
            if key == "limit_price_raw" and number <= 0:
                return None
            if key != "limit_price_raw" and not number.is_integer():
                return None
        code = row.get("code")
        if not isinstance(code, str) or not re.fullmatch(r"\d{6}", code) or code in codes:
            return None
        codes.add(code)
    return {
        "status": "covered_by_project_raw",
        "scope": "market_scope",
        "reason": "same endpoint and request date; common fields matched in retained multi-day samples",
        "project_raw": "raw_push2ex.json",
        "project_path": "limit_up_pool",
        "project_field_mapping": LIMIT_UP_PROJECT_FIELDS,
        "project_additional_field_mapping": {
            "limit_price": "__source_meta__.limit_price_raw",
            "market_code": "__source_meta__.market_code_raw",
            "zt_days": "__source_meta__.zt_days_raw",
            "zt_count": "__source_meta__.zt_count_raw",
        },
        "normalization": {
            "last_price": "project price / 1000",
            "limit_price": "project __source_meta__.limit_price_raw / 1000, rounded to 4 decimals",
            "zt_days_and_count": "parse integer from the corresponding raw zttj values",
            "exchange_and_instrument_id": "derived from market_code and symbol by AxData",
            "limit_times": "HHMMSS zero padding",
        },
        "record_count": len(rows),
        "requests_added": 0,
        "independent_source_evidence": False,
        "date_qualification": "request date only; response does not echo the business date",
    }


def _json_sha256(value: Any) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _capture_archive_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def _read_capture_archive(path: Path) -> list[dict[str, Any]]:
    """Read and validate every JSONL row so a truncated archive cannot look complete."""
    events: list[dict[str, Any]] = []
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            try:
                event = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"invalid capture JSONL at line {line_number}") from exc
            if not isinstance(event, dict):
                raise ValueError(f"capture row {line_number} is not an object")
            events.append(event)
    return events


def _archive_matches_manifest(
    path: Path, summary: Mapping[str, Any], *, pool_codes_sha256: str
) -> bool:
    if not path.is_file() or summary.get("schema_version") != CAPTURE_SCHEMA_VERSION:
        return False
    try:
        if summary.get("capture_sha256") != _capture_archive_sha256(path):
            return False
        if summary.get("pool_codes_sha256") != pool_codes_sha256:
            return False
        events = _read_capture_archive(path)
    except (OSError, EOFError, gzip.BadGzipFile, UnicodeDecodeError, ValueError):
        return False
    return len(events) == summary.get("archive_event_count")


def _restore_partial_requests(
    *,
    final_path: Path,
    partial_path: Path,
    data_date: str,
    market_phase: str,
    pool_codes_sha256: str,
    crosswalk_sha256: str,
) -> bool:
    """Prepend reusable final request events without discarding a newer partial run."""
    if not final_path.is_file():
        return False
    try:
        archive_events = _read_capture_archive(final_path)
    except (OSError, EOFError, gzip.BadGzipFile, UnicodeDecodeError, ValueError):
        return False

    def request_identity(event: Mapping[str, Any]) -> str:
        return json.dumps(
            [
                event.get(key)
                for key in (
                    "kind",
                    "interface_id",
                    "event_id",
                    "code",
                    "url",
                    "method",
                    "params",
                    "body",
                )
            ],
            ensure_ascii=True,
            sort_keys=True,
            default=str,
        )

    present = set()
    if partial_path.is_file():
        with partial_path.open(encoding="utf-8") as stream:
            for line in stream:
                try:
                    event = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(event, dict) and event.get("kind") in {"request", "efinance_request"}:
                    present.add(request_identity(event))
    reusable = [
        event
        for event in archive_events
        if event.get("kind") in {"request", "efinance_request"}
        and str(event.get("interface_id") or "") not in QUARANTINED_AXDATA_INTERFACES
        and event.get("data_date") == data_date
        and event.get("market_phase") == market_phase
        and event.get("pool_codes_sha256") == pool_codes_sha256
        and event.get("crosswalk_sha256", crosswalk_sha256) == crosswalk_sha256
        and request_identity(event) not in present
    ]
    if not reusable:
        return True
    partial_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = partial_path.with_name(f".{partial_path.name}.tmp")
    with temporary.open("wb") as target:
        for event in reusable:
            identity = request_identity(event)
            if identity in present:
                continue
            present.add(identity)
            event = {**event, "crosswalk_sha256": crosswalk_sha256}
            row = json.dumps(event, ensure_ascii=False, separators=(",", ":"))
            target.write((row + "\n").encode("utf-8"))
        if partial_path.is_file():
            with partial_path.open("rb") as source:
                while chunk := source.read(1024 * 1024):
                    target.write(chunk)
    temporary.replace(partial_path)
    return True


def _quarantine_stale_partial(
    partial_path: Path,
    *,
    data_date: str,
    market_phase: str,
    pool_codes_sha256: str,
    crosswalk_sha256: str,
) -> None:
    """Keep only current-scope events active; retain mismatched or malformed rows separately."""
    if not partial_path.is_file():
        return
    active: list[bytes] = []
    stale: list[bytes] = []
    with partial_path.open("rb") as stream:
        for raw_line in stream:
            try:
                event = json.loads(raw_line)
            except (UnicodeDecodeError, json.JSONDecodeError):
                stale.append(raw_line)
                continue
            if (
                isinstance(event, dict)
                and str(event.get("interface_id") or "") not in QUARANTINED_AXDATA_INTERFACES
                and event.get("data_date") == data_date
                and event.get("market_phase") == market_phase
                and event.get("pool_codes_sha256") == pool_codes_sha256
                and event.get("crosswalk_sha256") == crosswalk_sha256
            ):
                active.append(raw_line)
            else:
                stale.append(raw_line)
    if stale:
        stamp = datetime.now().astimezone().strftime("%Y%m%dT%H%M%S%f%z")
        stale_path = partial_path.with_name(f"{partial_path.name}.stale-{stamp}")
        with stale_path.open("xb") as stream:
            stream.writelines(stale)
    temporary = partial_path.with_name(f".{partial_path.name}.tmp")
    with temporary.open("wb") as stream:
        stream.writelines(active)
    temporary.replace(partial_path)


NON_STOCK_PREFIXES = (
    "bond_",
    "fund_",
    "futures_",
    "fx_",
    "option_",
    "etf_",
    "index_",
    "macro_",
)
NON_STOCK_CATEGORY_TOKENS = ("债券", "基金", "期货", "期权", "外汇", "指数")

DYNAMIC_PARAMETERS: dict[str, tuple[str, tuple[str, ...]]] = {
    "plate_code": (
        "cls_sector_industry",
        ("plate_code", "sector_code", "board_code", "code", "thscode", "板块代码", "概念代码"),
    ),
    "sector_code": (
        "eastmoney_stock_sector_belong",
        ("sector_code", "plate_code", "board_code", "code", "f12", "板块代码", "行业代码"),
    ),
    "plate_id": (
        "kph_sector_ranking",
        ("plate_id", "sector_id", "board_id", "code", "板块ID", "板块代码"),
    ),
    "concept_code": (
        "concept_related_boards_tdx",
        ("concept_code", "board_code", "code", "板块代码", "概念代码"),
    ),
    "url": (
        "cninfo_announcements",
        ("url", "download_url", "downloadurl", "pdf_url", "file_url", "公告链接"),
    ),
    "question_id": (
        "stock_irm_cninfo",
        ("question_id", "questionid", "id", "问题编号", "问题ID"),
    ),
}

# These AxData routes use a stock-code selector named `symbol` or `stock`.
# The same parameter names are also used for non-code selectors elsewhere, so
# keep the mapping scoped to exact interface IDs.
STOCK_CODE_PARAMETER_NAMES: dict[str, str] = {
    "stock_financial_report_sina": "stock",
    "stock_intraday_sina": "symbol",
    "stock_restricted_release_queue_sina": "symbol",
}

# These interfaces accept a comma-separated stock-code list. Batch the daily
# pool into one upstream request and derive coverage from returned records.
BATCH_STOCK_CODE_FIELDS: dict[str, tuple[str, ...]] = {
    # The exchange adapter downloads complete exchange listings and filters locally.
    "stock_basic_info_exchange": ("code", "symbol", "instrument_id"),
    # AxData maps this interface to Eastmoney Push2Delay ulist.np/get (up to 100 codes).
    "eastmoney_stock_realtime_snapshot": ("symbol", "instrument_id"),
}
BATCH_STOCK_CODE_INTERFACES = frozenset(BATCH_STOCK_CODE_FIELDS)

KPH_SECTOR_IDS_ROUTE = "kph_sector_ranking_ids_only"

_RATE_LIMIT_MARKERS = (
    "403",
    "429",
    "forbidden",
    "too many requests",
    "rate limit",
    "rate_limited",
    "cooldown",
    "banned",
    "ban detected",
)


class _ReferenceRequestError(URLError):
    def __init__(self, reason: str, *, status_code: int | None = None) -> None:
        super().__init__(reason)
        self.status_code = status_code


class _ResponseHeaders(dict[str, str]):
    def get_content_charset(self) -> str | None:
        content_type = self.get("Content-Type", self.get("content-type", ""))
        match = re.search(r"charset\s*=\s*['\"]?([^; '\"]+)", content_type, re.I)
        return match.group(1) if match else None


class _UrllibCompatibleResponse:
    """Small urllib response facade around the project requests.Response."""

    def __init__(self, response: Any) -> None:
        self._content = bytes(response.content)
        self._offset = 0
        self.status = int(response.status_code)
        self.code = self.status
        self.url = str(response.url)
        self.headers = _ResponseHeaders(
            {str(key): str(value) for key, value in response.headers.items()}
        )

    def read(self, size: int = -1) -> bytes:
        if size is None or size < 0:
            value = self._content[self._offset :]
            self._offset = len(self._content)
            return value
        value = self._content[self._offset : self._offset + size]
        self._offset += len(value)
        return value

    def getcode(self) -> int:
        return self.status

    def close(self) -> None:
        self._offset = len(self._content)

    def __enter__(self) -> _UrllibCompatibleResponse:
        return self

    def __exit__(self, *_args: object) -> None:
        self.close()


class _ProjectNetworkGateway:
    """Serialize each provider's HTTP calls through the project's limiter."""

    def __init__(self, data_date: str | None = None) -> None:
        self._locks: dict[str, threading.Lock] = defaultdict(threading.Lock)
        self.request_counts: Counter[str] = Counter()
        self.data_date = data_date

    @staticmethod
    def _request_parts(request: Any) -> tuple[str, str, dict[str, str], Any]:
        if isinstance(request, str):
            return request, "GET", {}, None
        url = str(getattr(request, "full_url", "") or getattr(request, "url", ""))
        method = str(request.get_method()) if hasattr(request, "get_method") else "GET"
        headers = dict(request.header_items()) if hasattr(request, "header_items") else {}
        data = getattr(request, "data", None)
        if not url:
            raise _ReferenceRequestError("request has no URL")
        return url, method, headers, data

    def opener(self, source_code: str) -> Callable[..., _UrllibCompatibleResponse]:
        def _open(request: Any, timeout: Any = 15.0) -> _UrllibCompatibleResponse:
            url, method, headers, data = self._request_parts(request)
            response = self.request(
                source_code,
                url,
                headers=headers,
                timeout=timeout,
                method=method,
                data=data,
            )
            return _UrllibCompatibleResponse(response)

        return _open

    def request(
        self,
        source_code: str,
        url: str,
        *,
        params: Mapping[str, Any] | None = None,
        headers: Mapping[str, str] | None = None,
        timeout: Any = 15.0,
        method: str = "GET",
        data: Any = None,
    ) -> Any:
        import stock_common.sc_network as sc_network
        from scripts.capture_phase import (
            capture_request_window,
            daily_capture_eligibility,
            latest_completed_session,
        )

        def check_window() -> None:
            if self.data_date:
                reason = daily_capture_eligibility(
                    datetime.now(timezone(timedelta(hours=8))),
                    self.data_date.replace("-", ""),
                    latest_completed_session,
                )
                if reason:
                    raise _ReferenceRequestError(f"reference capture deferred: {reason}")

        with self._locks[source_code]:
            check_window()
            if source_code == "kph":
                sc_network._kph_wait_process_interval()
                check_window()
            error: dict[str, Any] = {}
            token = None
            if self.data_date:
                token = capture_request_window.set(
                    (
                        self.data_date.replace("-", ""),
                        False,
                        False,
                        lambda: datetime.now(timezone(timedelta(hours=8))),
                    )
                )
            try:
                response = sc_network._quick_request(
                    url,
                    params=dict(params) if params is not None else None,
                    headers=dict(headers) if headers is not None else None,
                    timeout=timeout,
                    max_retries=1,
                    data=data,
                    method=method,
                    verify=True,
                    error_out=error,
                )
            finally:
                if token is not None:
                    capture_request_window.reset(token)
            self.request_counts[source_code] += 1
        if response is None:
            message = str(
                error.get("message") or error.get("kind") or "request returned no response"
            )
            status_code = error.get("status_code") or error.get("http_status")
            try:
                status_code = int(status_code) if status_code is not None else None
            except (TypeError, ValueError):
                status_code = None
            raise _ReferenceRequestError(
                f"{message} (HTTP {status_code})" if status_code else message,
                status_code=status_code,
            )
        status_code = int(getattr(response, "status_code", 0) or 0)
        if status_code >= 400:
            raise _ReferenceRequestError(f"HTTP {status_code}", status_code=status_code)
        return response


def _date_key(value: Any) -> str:
    digits = re.sub(r"\D", "", str(value or ""))
    if len(digits) < 8:
        raise ValueError(f"invalid data date: {value!r}")
    parsed = datetime.strptime(digits[:8], "%Y%m%d").date()
    return parsed.isoformat()


def _load_crosswalk() -> tuple[dict[str, Any], str, str]:
    raw = CROSSWALK_PATH.read_bytes()
    crosswalk = json.loads(raw.decode("utf-8"))
    if not isinstance(crosswalk, dict) or not isinstance(crosswalk.get("interfaces"), list):
        raise ValueError("AxData interface crosswalk is malformed")
    summary = read_summary(CROSSWALK_SUMMARY_PATH)
    digest = hashlib.sha256(raw).hexdigest()
    if summary is None or summary.get("source_sha256") != digest:
        raise ValueError("AxData interface crosswalk summary is stale")
    return crosswalk, digest, str(summary.get("source_basis_sha256") or "")


def _pool_codes(pool: list[dict[str, Any]]) -> list[str]:
    result: list[str] = []
    for item in pool:
        code = str(item.get("code") or "").strip()
        if re.fullmatch(r"\d{6}", code) and code not in result:
            result.append(code)
    return result[:SAMPLE_CODE_LIMIT]


def _parameter_schema(interface: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    parameters = interface.get("parameters")
    return {
        str(item.get("name")): dict(item)
        for item in parameters or []
        if isinstance(item, Mapping) and item.get("name")
    }


def _stock_code_parameter_name(interface: Mapping[str, Any]) -> str | None:
    schema = _parameter_schema(interface)
    if "code" in schema:
        return "code"
    interface_id = str(interface.get("interface_id") or "")
    parameter = STOCK_CODE_PARAMETER_NAMES.get(interface_id)
    return parameter if parameter in schema else None


def _returned_batch_stock_codes(
    interface_id: str,
    records: list[dict[str, Any]],
    requested_codes: list[str],
) -> list[str]:
    """Return requested codes identifiable in a batch response."""
    fields = BATCH_STOCK_CODE_FIELDS.get(interface_id, ())
    requested = set(requested_codes)
    returned: set[str] = set()
    for record in records:
        for field in fields:
            value = str(record.get(field) or "").strip().upper()
            if "." in value:
                value = value.split(".", 1)[0]
            if re.fullmatch(r"\d{6}", value) and value in requested:
                returned.add(value)
    return [code for code in requested_codes if code in returned]


def _stock_symbol(code: str) -> str:
    """Format an A-share code as Sina expects it for symbol-named stock APIs."""
    if code.startswith(("4", "8", "92")):
        market = "bj"
    elif code.startswith(("5", "6", "9")):
        market = "sh"
    else:
        market = "sz"
    return f"{market}{code}"


def _scope(interface: Mapping[str, Any]) -> tuple[str, str | None]:
    interface_id = str(interface.get("interface_id") or "")
    source_code = str(interface.get("source_code") or "")
    category = str(interface.get("category") or "")
    if interface.get("catalog_kind") == "stream":
        return "unsupported_stream", "stream APIs are not sampled as daily stock records"
    if source_code == "tdx_ext" or interface_id.startswith(NON_STOCK_PREFIXES):
        return (
            "not_applicable_to_stock_pool",
            "interface targets non-A-share instruments or macro data",
        )
    if any(token in category for token in NON_STOCK_CATEGORY_TOKENS):
        return "not_applicable_to_stock_pool", f"category {category!r} is outside the A-share pool"
    if _stock_code_parameter_name(interface) is not None:
        return "stock_pool", None
    return "market_scope", None


def _as_int(value: Any, default: int) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _base_params(
    interface: Mapping[str, Any], code: str | None, data_date: str
) -> tuple[dict[str, Any], list[str]]:
    schema = _parameter_schema(interface)
    parsed_date = datetime.strptime(data_date, "%Y-%m-%d").date()
    start_date = (parsed_date - timedelta(days=DATE_LOOKBACK_DAYS)).strftime("%Y%m%d")
    end_date = parsed_date.strftime("%Y%m%d")
    params: dict[str, Any] = {}
    unresolved: list[str] = []
    stock_code_parameter = _stock_code_parameter_name(interface)
    interface_id = str(interface.get("interface_id") or "")
    for name, item in schema.items():
        if interface_id == "stock_historical_list_exchange" and name in {
            "start_date",
            "end_date",
        }:
            # AxData accepts either one trade_date or a start/end interval.
            # For a daily sample, send one explicit date to avoid conflicting selectors.
            continue
        if (
            interface_id.startswith("stock_kline_")
            and interface_id.endswith("_tdx")
            and name == "anchor_date"
        ):
            # TDX's anchor_date applies to every K-line interval only for fixed_qfq.
            # Check the schema default even when anchor_date precedes adjust in the schema.
            adjust_item = schema.get("adjust", {})
            default_adjust = (
                adjust_item.get("default") if isinstance(adjust_item, Mapping) else None
            )
            if params.get("adjust", default_adjust) != "fixed_qfq":
                continue
        required = item.get("required") is True
        default = item.get("default")
        kind = str(item.get("type") or "").lower()
        value: Any = default
        if name == stock_code_parameter and code:
            value = _stock_symbol(code) if name in {"stock", "symbol"} else code
        elif name in {"trade_date", "date", "stats_date", "anchor_date"}:
            value = parsed_date.isoformat() if kind == "date" else end_date
        elif name == "start_date":
            value = start_date
        elif name == "end_date":
            value = end_date
        elif name == "limit":
            value = min(PAGE_LIMIT, max(1, _as_int(item.get("maximum"), PAGE_LIMIT)))
        elif name == "page":
            value = 1
        elif name == "offset":
            value = 0
        elif name in {"count", "days", "minutes", "seconds"} and required:
            value = 5 if name in {"days", "minutes", "seconds"} else PAGE_LIMIT
        if name in DYNAMIC_PARAMETERS and required and (value is None or value == ""):
            unresolved.append(name)
            continue
        if value is not None and value != "":
            params[name] = value
        elif required:
            unresolved.append(name)
    return params, sorted(set(unresolved))


def _normalized_key(value: Any) -> str:
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]", "", str(value).lower())


def _candidate_values(
    records: list[dict[str, Any]], keys: tuple[str, ...], parameter: str
) -> list[str]:
    wanted = {_normalized_key(key) for key in keys}
    values: list[str] = []

    def visit(value: Any, depth: int = 0) -> None:
        if depth > 4:
            return
        if isinstance(value, Mapping):
            for key, item in value.items():
                if _normalized_key(key) in wanted and item not in (None, ""):
                    text = str(item).strip()
                    if parameter == "url" and not text.lower().startswith(("http://", "https://")):
                        continue
                    if text not in values:
                        values.append(text)
                if isinstance(item, (Mapping, list, tuple)):
                    visit(item, depth + 1)
        elif isinstance(value, (list, tuple)):
            for item in value:
                visit(item, depth + 1)

    visit(records)
    return values


def _rate_limited(error: str | None, status_code: int | None = None) -> bool:
    if status_code in {403, 429}:
        return True
    message = str(error or "").lower()
    return any(marker in message for marker in _RATE_LIMIT_MARKERS)


def _local_provider_cooldown(error: str | None, status_code: int | None = None) -> bool:
    """Identify a pre-request local cooldown, distinct from an upstream 403/429."""
    if status_code in {403, 429}:
        return False
    message = str(error or "").lower()
    return "provider_cooldown" in message or "cooldown_remaining_seconds" in message


def _persistent_rate_limit(error: str | None, status_code: int | None = None) -> bool:
    """Whether a failed request should remain stopped when a capture resumes.

    A locally reported provider cooldown is temporary state, not a new upstream
    response. Re-check it through the network client on resume so expired
    cooldowns do not suppress the source for the rest of the data date.
    """
    if status_code in {403, 429}:
        return True
    if _local_provider_cooldown(error, status_code):
        return False
    return _rate_limited(error, status_code)


def _interface_scoped_failure(error: BaseException) -> bool:
    """Identify deterministic validation or parsing errors confined to one interface."""
    return type(error).__name__ in {
        "SourceRequestValidationError",
        "SourceAdapterError",
    }


class _DailyReferenceCapture:
    def __init__(
        self,
        *,
        out_dir: Path,
        data_date: str,
        market_phase: str,
        interfaces: list[dict[str, Any]],
        crosswalk_sha256: str,
        requester: Callable[[str, dict[str, Any], str], list[dict[str, Any]]] | None,
        only_sources: set[str] | None = None,
        only_interface_ids: set[str] | None = None,
        only_efinance_routes: set[str] | None = None,
        previous_summary: Mapping[str, Any] | None = None,
        project_capture: Mapping[str, Any] | None = None,
        pool_codes_sha256: str | None = None,
        progress: Callable[[str], None] | None = None,
    ) -> None:
        self.out_dir = out_dir
        self.data_date = data_date
        self.market_phase = market_phase
        self.interfaces = {str(item["interface_id"]): item for item in interfaces}
        # The quarantined ranking may still provide its documented plate ID.
        if "kph_sector_ranking" in self.interfaces:
            self.interfaces[KPH_SECTOR_IDS_ROUTE] = {
                "interface_id": KPH_SECTOR_IDS_ROUTE,
                "source_code": "kph",
            }
        self.requester = requester
        self.only_sources = only_sources
        self.only_efinance_routes = only_efinance_routes
        self.only_interface_ids = (
            set()
            if only_efinance_routes is not None and only_interface_ids is None
            else only_interface_ids
        )
        self.previous_summary = dict(previous_summary or {})
        self.project_capture = project_capture
        self.pool_codes_sha256 = pool_codes_sha256
        self.progress = progress
        self.gateway = _ProjectNetworkGateway(data_date)
        self.crosswalk_sha256 = crosswalk_sha256
        self.pool_codes: list[str] = []
        self.run_id = datetime.now().astimezone().isoformat(timespec="microseconds")
        self.partial_path = out_dir / PARTIAL_FILENAME
        self.final_path = out_dir / CAPTURE_FILENAME
        self.summary_path = out_dir / SUMMARY_FILENAME
        self.provider_adapters: dict[str, Any] = {}
        self.request_cache: dict[str, dict[str, Any]] = {}
        self.source_fail_streak: Counter[str] = Counter()
        self.interface_fail_streak: Counter[str] = Counter()
        self.stopped_sources: dict[str, str] = {}
        self.stopped_interfaces: dict[str, str] = {}
        self.interface_events: dict[str, list[dict[str, Any]]] = defaultdict(list)
        self.efinance_events: list[dict[str, Any]] = []
        self.efinance_request_cache: dict[str, dict[str, Any]] = {}
        self.efinance_summaries: list[dict[str, Any]] = []
        self.efinance_fail_streak: Counter[str] = Counter()
        self._load_partial()

    @staticmethod
    def _cache_key(interface_id: str, params: Mapping[str, Any]) -> str:
        return (
            f"{interface_id}|{json.dumps(params, ensure_ascii=True, sort_keys=True, default=str)}"
        )

    def _load_partial(self) -> None:
        if not self.partial_path.exists():
            return
        try:
            with self.partial_path.open("r", encoding="utf-8") as stream:
                for line in stream:
                    try:
                        event = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if not isinstance(event, dict):
                        continue
                    if event.get("data_date") != self.data_date:
                        continue
                    if event.get("market_phase") != self.market_phase:
                        continue
                    if event.get("crosswalk_sha256") != self.crosswalk_sha256:
                        continue
                    if (
                        self.pool_codes_sha256 is not None
                        and event.get("pool_codes_sha256") != self.pool_codes_sha256
                    ):
                        continue
                    if event.get("kind") == "efinance_request":
                        event_id = str(event.get("event_id") or "")
                        if event_id:
                            from scripts.efinance_reference_capture import (
                                _efinance_request_cache_key,
                            )

                            event_key = _efinance_request_cache_key(
                                event_id=event_id,
                                code=event.get("code"),
                                url=str(event.get("url") or ""),
                                method=str(event.get("method") or "GET"),
                                params=event.get("params"),
                                body=event.get("body"),
                            )
                            self.efinance_request_cache[event_key] = event
                            self.efinance_events.append(event)
                        # Eastmoney endpoint cooldowns are enforced by sc_network at
                        # endpoint/risk-group scope. A prior Push2Delay event must not
                        # suppress independent DataCenter, Push2EX or other Eastmoney routes.
                        continue
                    if event.get("kind") != "request":
                        continue
                    interface_id = str(event.get("interface_id") or "")
                    if interface_id in QUARANTINED_AXDATA_INTERFACES:
                        continue
                    params = event.get("params")
                    if not interface_id or not isinstance(params, dict):
                        continue
                    key = self._cache_key(interface_id, params)
                    self.request_cache[key] = event
                    self.interface_events[interface_id].append(event)
                    source = str(event.get("source_code") or "")
                    if (
                        source
                        and source != "eastmoney"
                        and _persistent_rate_limit(
                            str(event.get("error") or ""), event.get("status_code")
                        )
                    ):
                        self.stopped_sources.setdefault(
                            source, str(event.get("error") or "prior rate-limit block")
                        )
        except OSError:
            return

    def _append(self, event: dict[str, Any]) -> None:
        self.out_dir.mkdir(parents=True, exist_ok=True)
        event.setdefault("data_date", self.data_date)
        event.setdefault("market_phase", self.market_phase)
        event.setdefault("crosswalk_sha256", self.crosswalk_sha256)
        if self.pool_codes_sha256 is not None:
            event.setdefault("pool_codes_sha256", self.pool_codes_sha256)
        with self.partial_path.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps(event, ensure_ascii=False, separators=(",", ":"), default=str))
            stream.write("\n")
            stream.flush()

    def _provider_adapter(self, source_code: str) -> Any:
        if source_code in self.provider_adapters:
            return self.provider_adapters[source_code]
        from axdata_core.source_adapter_factory import adapter_for_source_code

        if source_code == "tdx":
            options: dict[str, Any] = {
                "source_server_count": 1,
                "connections_per_server": 1,
                "pool_size": 1,
                "f10_workers": 1,
                "f10_topic_workers": 1,
                "f10_topic_refill_workers": 1,
                "f10_topic_refill_rounds": 1,
            }
        else:
            options = {"opener": self.gateway.opener(source_code)}
        adapter = adapter_for_source_code(source_code, options=options)
        self.provider_adapters[source_code] = adapter
        return adapter

    def _execute_request(
        self,
        interface_id: str,
        params: dict[str, Any],
        code: str | None,
        *,
        dependency_for: str | None = None,
    ) -> dict[str, Any]:
        interface = self.interfaces[interface_id]
        source_code = str(interface.get("source_code") or "unknown")
        interface_stop_key = f"{source_code}:{interface_id}"
        key = self._cache_key(interface_id, params)
        existing = self.request_cache.get(key)
        if existing and (
            existing.get("status") in {"ok", "ok_empty"} or existing.get("run_id") == self.run_id
        ):
            return existing
        if source_code in self.stopped_sources:
            event: dict[str, Any] = {
                "kind": "request",
                "interface_id": interface_id,
                "source_code": source_code,
                "code": code,
                "params": params,
                "status": "blocked_source",
                "error": self.stopped_sources[source_code],
                "records": [],
                "record_count": 0,
                "dependency_for": dependency_for,
                "requests_added": 0,
                "run_id": self.run_id,
                "data_date": self.data_date,
                "market_phase": self.market_phase,
            }
            self._append(event)
            self.interface_events[interface_id].append(event)
            self.request_cache[key] = event
            return event
        if interface_stop_key in self.stopped_interfaces:
            event = {
                "kind": "request",
                "interface_id": interface_id,
                "source_code": source_code,
                "code": code,
                "params": params,
                "status": "blocked_interface",
                "error": self.stopped_interfaces[interface_stop_key],
                "records": [],
                "record_count": 0,
                "dependency_for": dependency_for,
                "requests_added": 0,
                "run_id": self.run_id,
                "data_date": self.data_date,
                "market_phase": self.market_phase,
            }
            self._append(event)
            self.interface_events[interface_id].append(event)
            self.request_cache[key] = event
            return event

        started = datetime.now().astimezone().isoformat(timespec="seconds")
        request_count_before = self.gateway.request_counts[source_code]
        error: str | None = None
        status_code: int | None = None
        records: list[dict[str, Any]] = []
        response_meta: dict[str, Any] = {}
        try:
            if interface_id in QUARANTINED_AXDATA_INTERFACES:
                from stock_common.sc_datasource._axdata import SourceRequestValidationError

                raise SourceRequestValidationError(QUARANTINED_AXDATA_INTERFACES[interface_id])
            if self.requester is not None:
                upstream_id = (
                    "kph_sector_ranking" if interface_id == KPH_SECTOR_IDS_ROUTE else interface_id
                )
                records = self.requester(upstream_id, params, source_code)
            else:
                if source_code == "tdx":
                    import stock_common.sc_network as sc_network
                    from core.config import TDX_MIN_INTERVAL

                    sc_network._tdx_wait_process_interval(TDX_MIN_INTERVAL)
                from stock_common.sc_datasource._axdata import get_axdata_records

                provider_adapter = self._provider_adapter(source_code)
                if interface_id == KPH_SECTOR_IDS_ROUTE:
                    records = provider_adapter.request("kph_sector_ranking", params)
                else:
                    records = get_axdata_records(
                        interface_id, params=params, adapter=provider_adapter
                    )
                meta = getattr(provider_adapter, "last_meta", None)
                if isinstance(meta, dict):
                    response_meta = dict(meta)
            if interface_id == KPH_SECTOR_IDS_ROUTE:
                records = [
                    {"plate_id": str(row["plate_id"])}
                    for row in records
                    if isinstance(row, Mapping)
                    and re.fullmatch(r"\d{6}", str(row.get("plate_id") or ""))
                ]
            status = "ok" if records else "ok_empty"
            self.interface_fail_streak[interface_stop_key] = 0
            self.source_fail_streak[source_code] = 0
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"[:500]
            status_code = getattr(exc, "status_code", None)
            status = (
                "provider_cooldown"
                if _local_provider_cooldown(error, status_code)
                else "rate_limited" if _rate_limited(error, status_code) else "failed"
            )
            if status in {"rate_limited", "provider_cooldown"}:
                if source_code == "eastmoney":
                    self.stopped_interfaces[interface_stop_key] = error
                else:
                    self.stopped_sources[source_code] = error
            elif source_code == "eastmoney" or _interface_scoped_failure(exc):
                self.interface_fail_streak[interface_stop_key] += 1
                if source_code != "eastmoney":
                    # Endpoint-local failures break a consecutive provider outage streak.
                    self.source_fail_streak[source_code] = 0
                if self.interface_fail_streak[interface_stop_key] >= 3:
                    self.stopped_interfaces[interface_stop_key] = (
                        "three consecutive interface-scoped failures; interface sampling stopped"
                    )
            else:
                self.source_fail_streak[source_code] += 1
                if self.source_fail_streak[source_code] >= 3:
                    self.stopped_sources[source_code] = (
                        "three consecutive provider failures; source sampling stopped"
                    )
        finished = datetime.now().astimezone().isoformat(timespec="seconds")
        event = {
            "kind": "request",
            "interface_id": interface_id,
            "source_code": source_code,
            "code": code,
            "params": params,
            "status": status,
            "status_code": status_code,
            "error": error,
            "record_count": len(records),
            "records": records,
            "response_meta": response_meta,
            "semantic_warnings": reference_semantic_warnings(interface_id),
            "request_started_at": started,
            "request_finished_at": finished,
            "requests_added": self.gateway.request_counts[source_code] - request_count_before,
            "dependency_for": dependency_for,
            "data_date": self.data_date,
            "market_phase": self.market_phase,
            "run_id": self.run_id,
        }
        self._append(event)
        self.interface_events[interface_id].append(event)
        self.request_cache[key] = event
        return event

    def _dependency_values(self, parameter: str, code: str | None) -> list[str]:
        spec = DYNAMIC_PARAMETERS.get(parameter)
        if spec is None:
            return []
        producer_id, candidate_keys = spec
        if parameter == "plate_id" and producer_id == "kph_sector_ranking":
            producer_id = KPH_SECTOR_IDS_ROUTE
        producer = self.interfaces.get(producer_id)
        if producer is None:
            return []
        producer_source = str(producer.get("source_code") or "")
        if producer_source in self.stopped_sources:
            return []
        if producer_id == KPH_SECTOR_IDS_ROUTE:
            unresolved: list[str]
            producer_params, unresolved = {
                "trade_date": self.data_date,
                "sector_type": "selected",
            }, []
        else:
            producer_params, unresolved = _base_params(producer, code, self.data_date)
        if unresolved:
            return []
        event = self._execute_request(
            producer_id, producer_params, code, dependency_for=f"parameter:{parameter}"
        )
        if event.get("status") not in {"ok", "ok_empty"}:
            return []
        values = _candidate_values(event.get("records", []), candidate_keys, parameter)
        return values[:SAMPLE_CODE_LIMIT]

    def _make_params(
        self,
        interface: dict[str, Any],
        code: str | None,
    ) -> tuple[dict[str, Any], str | None]:
        params, unresolved = _base_params(interface, code, self.data_date)
        for parameter in list(unresolved):
            values = self._dependency_values(parameter, code)
            if values:
                params[parameter] = values[0]
                unresolved.remove(parameter)
        if unresolved:
            return params, ",".join(unresolved)
        return params, None

    def _capture_interface(self, interface: dict[str, Any]) -> dict[str, Any]:
        interface_id = str(interface.get("interface_id") or "")
        source_code = str(interface.get("source_code") or "unknown")
        if interface_id in QUARANTINED_AXDATA_INTERFACES:
            return {
                "interface_id": interface_id,
                "source_code": source_code,
                "status": "quarantined",
                "reason": QUARANTINED_AXDATA_INTERFACES[interface_id],
                "requests_added": 0,
                "sampled_codes": [],
            }
        scope, reason = _scope(interface)
        if scope != "stock_pool" and scope != "market_scope":
            return {
                "interface_id": interface_id,
                "source_code": source_code,
                "scope": scope,
                "status": scope,
                "reason": reason,
                "requests_added": 0,
                "sampled_codes": [],
            }
        schema = _parameter_schema(interface)
        has_stock_code = _stock_code_parameter_name(interface) is not None
        required_dynamic = [
            name
            for name, item in schema.items()
            if name in DYNAMIC_PARAMETERS
            and item.get("required") is True
            and item.get("default") in (None, "")
        ]
        plans: list[tuple[str | None, dict[str, Any], list[str], list[str]]] = []
        if has_stock_code and interface_id in BATCH_STOCK_CODE_INTERFACES:
            parameter = _stock_code_parameter_name(interface)
            assert parameter is not None
            codes = self.pool_codes[:SAMPLE_CODE_LIMIT]
            params, missing_text = self._make_params(interface, codes[0] if codes else None)
            params[parameter] = ",".join(codes)
            plans.append(
                (
                    None,
                    params,
                    missing_text.split(",") if missing_text else [],
                    codes,
                )
            )
        elif has_stock_code:
            for stock_code in self.pool_codes:
                params, missing_text = self._make_params(interface, stock_code)
                plans.append(
                    (
                        stock_code,
                        params,
                        missing_text.split(",") if missing_text else [],
                        [stock_code],
                    )
                )
        elif required_dynamic:
            parameter = required_dynamic[0]
            producer_id = DYNAMIC_PARAMETERS[parameter][0]
            producer = self.interfaces.get(producer_id, {})
            producer_is_stock_scoped = _stock_code_parameter_name(producer) is not None
            contexts: list[str | None] = (
                list(self.pool_codes) if producer_is_stock_scoped else [None]
            )
            seen_values: dict[str, int] = {}
            for context in contexts:
                values = self._dependency_values(parameter, context)
                values = values[:1] if producer_is_stock_scoped else values[:SAMPLE_CODE_LIMIT]
                if not values:
                    params, unresolved_parameters = _base_params(interface, None, self.data_date)
                    unresolved_parameters = sorted(set(unresolved_parameters or [parameter]))
                    plans.append(
                        (
                            context,
                            params,
                            unresolved_parameters,
                            [context] if context else [],
                        )
                    )
                    continue
                for value in values:
                    if value in seen_values:
                        if context:
                            plans[seen_values[value]][3].append(context)
                        continue
                    params, unresolved_parameters = _base_params(interface, None, self.data_date)
                    params[parameter] = value
                    dynamic_missing_parameters = [
                        name for name in unresolved_parameters if name != parameter
                    ]
                    for other in required_dynamic[1:]:
                        other_values = self._dependency_values(other, context)
                        if other_values:
                            params[other] = other_values[0]
                        else:
                            dynamic_missing_parameters.append(other)
                    plans.append(
                        (
                            context,
                            params,
                            sorted(set(dynamic_missing_parameters)),
                            [context] if context else [],
                        )
                    )
                    seen_values[value] = len(plans) - 1
                    if not producer_is_stock_scoped and len(plans) >= SAMPLE_CODE_LIMIT:
                        break
                if not producer_is_stock_scoped and len(plans) >= SAMPLE_CODE_LIMIT:
                    break
            if not plans:
                params, unresolved_parameters = _base_params(interface, None, self.data_date)
                plans.append((None, params, sorted(set(unresolved_parameters)), []))
        else:
            params, unresolved_parameters = _base_params(interface, None, self.data_date)
            plans.append((None, params, sorted(set(unresolved_parameters)), []))
        before_requests = sum(self.gateway.request_counts.values())
        statuses: list[str] = []
        sampled_codes: list[str] = []
        batch_missing_codes: list[str] = []
        attempts: list[dict[str, Any]] = []
        missing_parameters: dict[str, int] = Counter()
        for planned_code, params, missing_parameters_for_request, covered_codes in plans:
            missing = ",".join(missing_parameters_for_request)
            if missing:
                event: dict[str, Any] = {
                    "kind": "request",
                    "interface_id": interface_id,
                    "source_code": source_code,
                    "code": planned_code,
                    "params": params,
                    "status": "blocked_missing_parameters",
                    "error": f"unresolved_required_parameters:{missing}",
                    "records": [],
                    "record_count": 0,
                    "requests_added": 0,
                    "data_date": self.data_date,
                    "market_phase": self.market_phase,
                }
                self._append(event)
                self.interface_events[interface_id].append(event)
                attempts.append(event)
                statuses.append(str(event["status"]))
                missing_parameters[missing] += 1
                continue
            event = self._execute_request(interface_id, params, planned_code)
            attempts.append(event)
            statuses.append(str(event.get("status") or "failed"))
            if event.get("status") in {"ok", "ok_empty"}:
                if interface_id in BATCH_STOCK_CODE_INTERFACES:
                    matched_codes = _returned_batch_stock_codes(
                        interface_id,
                        event.get("records") or [],
                        covered_codes,
                    )
                    sampled_codes.extend(matched_codes)
                    batch_missing_codes.extend(
                        code for code in covered_codes if code not in set(matched_codes)
                    )
                else:
                    sampled_codes.extend(covered_codes)
            if (
                source_code in self.stopped_sources
                or f"{source_code}:{interface_id}" in self.stopped_interfaces
            ):
                # Stop only the relevant provider or endpoint scope after repeated failure.
                break
        successful = sum(status in {"ok", "ok_empty"} for status in statuses)
        if statuses and successful == len(plans):
            status = "collected"
        elif successful:
            status = "partial"
        elif any(item == "blocked_missing_parameters" for item in statuses):
            status = "blocked_missing_parameters"
        elif source_code in self.stopped_sources:
            status = "blocked_source"
        elif f"{source_code}:{interface_id}" in self.stopped_interfaces:
            status = "blocked_interface"
        else:
            status = "failed"
        if batch_missing_codes and status == "collected":
            status = "partial"
        target_codes = list(self.pool_codes) if has_stock_code or required_dynamic else []
        successful_codes = set(sampled_codes)
        prior = next(
            (
                item
                for item in self.previous_summary.get("interfaces", [])
                if isinstance(item, dict) and item.get("interface_id") == interface_id
            ),
            {},
        )
        last_success = self.data_date if successful else prior.get("last_success_data_date")
        attempt_counts = dict(Counter(str(event.get("status") or "unknown") for event in attempts))
        return {
            "interface_id": interface_id,
            "source_code": source_code,
            "category": interface.get("category"),
            "display_name_zh": interface.get("display_name_zh"),
            "scope": scope,
            "status": status,
            "planned_codes": target_codes,
            "sampled_codes": list(dict.fromkeys(sampled_codes)),
            "missing_codes": [code for code in target_codes if code not in successful_codes],
            "attempt_status_counts": attempt_counts,
            "not_requested_reason": (
                "provider_or_interface_stopped" if len(attempts) < len(plans) else None
            ),
            "last_success_data_date": last_success,
            "retry_after": next(
                (
                    event.get("response_meta", {}).get("retry_after")
                    for event in reversed(attempts)
                    if isinstance(event.get("response_meta"), dict)
                    and event["response_meta"].get("retry_after") is not None
                ),
                None,
            ),
            "sampling_basis": (
                "batched_stock_code_filter"
                if interface_id in BATCH_STOCK_CODE_INTERFACES
                else (
                    "direct_stock_code"
                    if has_stock_code
                    else "stock_derived_selector" if required_dynamic else "market_scope"
                )
            ),
            "target_stock_count": len(self.pool_codes) if has_stock_code or required_dynamic else 0,
            "planned_request_count": len(plans),
            "successful_request_count": successful,
            "missing_parameter_counts": dict(missing_parameters),
            "requests_added": sum(self.gateway.request_counts.values()) - before_requests,
            "request_count_scope": "project_gateway_calls; excludes provider-internal retries and TDX adapter socket calls",
            "date_qualification": "exploratory_only; verify actual source dates before collision use",
        }

    def run(self) -> dict[str, Any]:
        self.out_dir.mkdir(parents=True, exist_ok=True)
        interfaces = [
            item
            for key, item in self.interfaces.items()
            if isinstance(item, dict) and key != KPH_SECTOR_IDS_ROUTE
        ]
        previous_interfaces = {
            str(item.get("interface_id")): item
            for item in self.previous_summary.get("interfaces", [])
            if isinstance(item, dict) and item.get("interface_id")
        }
        interface_summaries: list[dict[str, Any]] = []
        for index, interface in enumerate(interfaces, start=1):
            interface_id = str(interface.get("interface_id") or "")
            source_code = str(interface.get("source_code") or "unknown")
            if (
                self.only_interface_ids is not None and interface_id not in self.only_interface_ids
            ) or (self.only_sources is not None and source_code not in self.only_sources):
                interface_summaries.append(
                    previous_interfaces.get(
                        interface_id,
                        {
                            "interface_id": interface_id,
                            "source_code": source_code,
                            "status": "not_run_in_targeted_resume",
                        },
                    )
                )
            else:
                coverage = None
                if (
                    interface_id == "eastmoney_limit_up_pool"
                    and self.only_interface_ids is None
                    and self.only_sources is None
                    and self.only_efinance_routes is None
                ):
                    coverage = _limit_up_project_coverage(
                        self.data_date, self.market_phase, self.project_capture
                    )
                if coverage is not None:
                    interface_summaries.append(
                        {"interface_id": interface_id, "source_code": source_code, **coverage}
                    )
                else:
                    interface_summaries.append(self._capture_interface(interface))
            if self.progress is not None and (index % 10 == 0 or index == len(interfaces)):
                self.progress(f"参考接口采样 {index}/{len(interfaces)}，最近接口 {interface_id}")
        if self.only_efinance_routes is not None or (
            self.only_interface_ids is None
            and (self.only_sources is None or "eastmoney" in self.only_sources)
        ):
            try:
                from scripts.efinance_reference_capture import capture_efinance_interfaces

                if self.progress is not None:
                    self.progress("参考接口采样进入 efinance 阶段")
                self.efinance_summaries = capture_efinance_interfaces(
                    self, only_functions=self.only_efinance_routes
                )
            except Exception as exc:
                self.efinance_summaries = [
                    {
                        "status": "failed_open",
                        "error": f"{type(exc).__name__}: {exc}"[:300],
                    }
                ]
        else:
            self.efinance_summaries = [
                item
                for item in self.previous_summary.get("efinance_routes", [])
                if isinstance(item, dict)
            ]
        self._finalize(interface_summaries)
        counts = Counter(row.get("status", "unknown") for row in interface_summaries)
        status = (
            "complete"
            if all(
                row.get("status")
                in {
                    "collected",
                    "covered_by_project_raw",
                    "not_applicable_to_stock_pool",
                    "unsupported_stream",
                    "quarantined",
                }
                for row in interface_summaries
            )
            and all(
                row.get("status")
                in {
                    "sampled",
                    "sampled_via_axdata_same_endpoint_path",
                    "covered_by_project_raw",
                    "not_applicable_to_stock_pool",
                }
                for row in self.efinance_summaries
            )
            else "partial"
        )
        source_counts: Counter[str] = Counter()
        for events in self.interface_events.values():
            for event in events:
                source_counts[str(event.get("source_code") or "unknown")] += int(
                    event.get("requests_added", 0) or 0
                )
        for event in self.efinance_events:
            source_counts["eastmoney"] += int(event.get("requests_added", 0) or 0)
        return {
            "status": status,
            "file": self.final_path.name,
            "summary_file": self.summary_path.name,
            "inventory_count": len(interface_summaries),
            "interface_status_counts": dict(sorted(counts.items())),
            "efinance_route_count": len(self.efinance_summaries),
            "efinance_status_counts": dict(
                sorted(
                    Counter(row.get("status", "unknown") for row in self.efinance_summaries).items()
                )
            ),
            "gateway_observed_call_count": sum(
                int(event.get("requests_added", 0) or 0)
                for events in self.interface_events.values()
                for event in events
            )
            + sum(int(event.get("requests_added", 0) or 0) for event in self.efinance_events),
            "request_count_scope": "project gateway calls; excludes provider-internal retries and TDX adapter socket calls",
            "request_count_by_source": dict(sorted(source_counts.items())),
            "efinance_routes": self.efinance_summaries,
            "source_stop_reasons": self.stopped_sources,
            "interface_stop_reasons": self.stopped_interfaces,
            "collision_candidate_pairs_added": 0,
            "registry_changes": 0,
        }

    def _finalize(self, summaries: list[dict[str, Any]]) -> None:
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.partial_path.touch(exist_ok=True)
        temporary = self.final_path.with_name(f".{self.final_path.name}.tmp")
        with self.partial_path.open("rb") as source, temporary.open("wb") as raw_target:
            with gzip.GzipFile(fileobj=raw_target, mode="wb", mtime=0) as compressed:
                for line in source:
                    event = json.loads(line)
                    if event.get("kind") not in {"interface_summary", "efinance_summary"}:
                        compressed.write(line.rstrip(b"\r\n") + b"\n")
                for kind, rows in (
                    ("interface_summary", summaries),
                    ("efinance_summary", self.efinance_summaries),
                ):
                    for summary in rows:
                        event = {
                            "kind": kind,
                            **summary,
                            "data_date": self.data_date,
                            "market_phase": self.market_phase,
                            "pool_codes_sha256": self.pool_codes_sha256,
                            "crosswalk_sha256": self.crosswalk_sha256,
                        }
                        compressed.write(
                            (
                                json.dumps(event, ensure_ascii=False, separators=(",", ":")) + "\n"
                            ).encode("utf-8")
                        )
        archive_events = _read_capture_archive(temporary)
        complete = all(
            summary.get("status")
            in {
                "collected",
                "covered_by_project_raw",
                "not_applicable_to_stock_pool",
                "unsupported_stream",
                "quarantined",
            }
            for summary in summaries
        ) and all(
            summary.get("status")
            in {
                "sampled",
                "sampled_via_axdata_same_endpoint_path",
                "covered_by_project_raw",
                "not_applicable_to_stock_pool",
            }
            for summary in self.efinance_summaries
        )
        capture_summary = {
            "schema_version": CAPTURE_SCHEMA_VERSION,
            "status": "complete" if complete else "partial",
            "data_date": self.data_date,
            "market_phase": self.market_phase,
            "captured_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "capture_scope": (
                "targeted_resume"
                if self.only_sources is not None
                or self.only_interface_ids is not None
                or self.only_efinance_routes is not None
                else "full_inventory"
            ),
            "resumed_sources": sorted(self.only_sources) if self.only_sources is not None else [],
            "resumed_interface_ids": (
                sorted(self.only_interface_ids) if self.only_interface_ids is not None else []
            ),
            "resumed_efinance_routes": (
                sorted(self.only_efinance_routes) if self.only_efinance_routes is not None else []
            ),
            "crosswalk_sha256": self.crosswalk_sha256,
            "pool_codes_sha256": self.pool_codes_sha256,
            "capture_sha256": _capture_archive_sha256(temporary),
            "archive_event_count": len(archive_events),
            "interface_count": len(summaries),
            "interface_status_counts": dict(
                sorted(Counter(row.get("status", "unknown") for row in summaries).items())
            ),
            "efinance_route_count": len(self.efinance_summaries),
            "efinance_status_counts": dict(
                sorted(
                    Counter(row.get("status", "unknown") for row in self.efinance_summaries).items()
                )
            ),
            "gateway_observed_call_count": sum(
                int(event.get("requests_added", 0) or 0)
                for events in self.interface_events.values()
                for event in events
            )
            + sum(int(event.get("requests_added", 0) or 0) for event in self.efinance_events),
            "request_count_scope": "project gateway calls; excludes provider-internal retries and TDX adapter socket calls",
            "source_stop_reasons": self.stopped_sources,
            "interface_stop_reasons": self.stopped_interfaces,
            "interfaces": summaries,
            "efinance_routes": self.efinance_summaries,
            "policy": (
                "AxData/efinance are interface-reference clients, not independent providers. "
                "Samples are exploratory and cannot create collision pairs, registry promotions, "
                "or collection suppression without source-date qualification and review."
            ),
        }
        from scripts.collision_state import publish_report_files

        try:
            publish_report_files(
                {
                    self.final_path: temporary,
                    self.summary_path: json.dumps(capture_summary, ensure_ascii=False, indent=2),
                },
                publication_root=self.out_dir,
            )
        finally:
            temporary.unlink(missing_ok=True)
        self.partial_path.unlink(missing_ok=True)


def capture_daily_reference_interfaces(
    *,
    out_dir: str | Path,
    data_date: str,
    market_phase: str,
    pool: list[dict[str, Any]],
    requester: Callable[[str, dict[str, Any], str], list[dict[str, Any]]] | None = None,
    only_sources: set[str] | None = None,
    only_interface_ids: set[str] | None = None,
    only_efinance_routes: set[str] | None = None,
    project_capture: Mapping[str, Any] | None = None,
    progress: Callable[[str], None] | None = None,
) -> dict[str, Any]:
    """Capture each applicable AxData interface for the complete A-share pool.

    This is invoked only by full daily captures. Selective ``--only`` and
    ``--only-unit`` runs keep their requested network scope.
    """
    target_date = _date_key(data_date)
    output_dir = Path(out_dir)
    if requester is None:
        from scripts.capture_phase import daily_capture_eligibility, latest_completed_session

        reason = daily_capture_eligibility(
            datetime.now(timezone(timedelta(hours=8))),
            target_date.replace("-", ""),
            latest_completed_session,
        )
        if reason:
            return {"status": "deferred", "reason": reason, "gateway_observed_call_count": 0}
    if (output_dir / ".collision-publication.json").exists():
        return {"status": "failed", "reason": "interrupted_publication_requires_recovery"}
    final_path = output_dir / CAPTURE_FILENAME
    summary_path = output_dir / SUMMARY_FILENAME
    try:
        crosswalk, digest, _basis_digest = _load_crosswalk()
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        return {"status": "failed", "reason": f"crosswalk_invalid:{type(exc).__name__}: {exc}"}
    codes = _pool_codes(pool)
    if not codes:
        return {"status": "failed", "reason": "no_valid_six_digit_stock_codes"}
    pool_digest = _json_sha256(codes)
    partial_path = output_dir / PARTIAL_FILENAME
    _quarantine_stale_partial(
        partial_path,
        data_date=target_date,
        market_phase=market_phase,
        pool_codes_sha256=pool_digest,
        crosswalk_sha256=digest,
    )
    previous_summary: dict[str, Any] = {}
    archive_valid = False
    if final_path.exists() and summary_path.exists():
        try:
            previous = json.loads(summary_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            previous = {}
        if (
            previous.get("data_date") == target_date
            and previous.get("crosswalk_sha256") == digest
            and previous.get("market_phase") == market_phase
            and previous.get("pool_codes_sha256") == pool_digest
            and _archive_matches_manifest(final_path, previous, pool_codes_sha256=pool_digest)
        ):
            previous_summary = previous
            archive_valid = True
        if (
            archive_valid
            and previous_summary.get("data_date") == target_date
            and previous_summary.get("crosswalk_sha256") == digest
            and previous_summary.get("market_phase") == market_phase
            and previous_summary.get("status") == "complete"
            and previous_summary.get("capture_scope") == "full_inventory"
            and all(
                item.get("status") == "quarantined"
                for item in previous_summary.get("interfaces", [])
                if isinstance(item, dict)
                and str(item.get("interface_id") or "") in QUARANTINED_AXDATA_INTERFACES
            )
            and not (partial_path.is_file() and partial_path.stat().st_size > 0)
            and only_sources is None
            and only_interface_ids is None
            and only_efinance_routes is None
        ):
            return {
                "status": "already_captured",
                "file": final_path.name,
                "summary_file": summary_path.name,
                "inventory_count": previous_summary.get("interface_count", 0),
                "interface_status_counts": previous_summary.get("interface_status_counts", {}),
                "efinance_route_count": len(previous_summary.get("efinance_routes", [])),
                "efinance_status_counts": previous_summary.get("efinance_status_counts", {}),
                "gateway_observed_call_count": 0,
                "request_count_scope": previous_summary.get("request_count_scope"),
                "collision_candidate_pairs_added": 0,
                "registry_changes": 0,
            }
        if archive_valid:
            _restore_partial_requests(
                final_path=final_path,
                partial_path=partial_path,
                data_date=target_date,
                market_phase=market_phase,
                pool_codes_sha256=pool_digest,
                crosswalk_sha256=digest,
            )
    interfaces = [item for item in crosswalk.get("interfaces", []) if isinstance(item, dict)]
    capture = _DailyReferenceCapture(
        out_dir=output_dir,
        data_date=target_date,
        market_phase=market_phase,
        interfaces=interfaces,
        crosswalk_sha256=digest,
        requester=requester,
        only_sources=only_sources,
        only_interface_ids=only_interface_ids,
        only_efinance_routes=only_efinance_routes,
        previous_summary=previous_summary,
        project_capture=project_capture,
        pool_codes_sha256=pool_digest,
        progress=progress,
    )
    capture.pool_codes = codes
    result = capture.run()
    result["target_codes"] = codes
    result["crosswalk_sha256"] = digest
    return result


__all__ = ["capture_daily_reference_interfaces"]
