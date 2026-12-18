"""Public AxData request adapter used by project collectors.

AxData is an interface aggregation framework, so callers must name the
interface and its actual upstream family. Requests through this wrapper are
read-only, uncached, and never retried here.
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence

from stock_common.levistock_contracts import QUARANTINED_AXDATA_INTERFACES


class SourceRequestValidationError(ValueError):
    """An interface cannot safely be requested under its current contract."""


def get_axdata_records(
    interface: str,
    *,
    params: Mapping[str, Any] | None = None,
    fields: str | Sequence[str] | None = None,
    adapter: Any | None = None,
) -> list[dict[str, Any]]:
    """Return one normalized AxData response without persistence or retries.

    ``adapter`` is an optional AxData request adapter injection point. It lets
    the reference-interface sampler route every child HTTP request through the
    project's shared limiter and TLS policy without changing normal callers.
    """
    if not isinstance(interface, str) or not interface.strip():
        raise ValueError("AxData interface must be a non-empty string")
    if interface in QUARANTINED_AXDATA_INTERFACES:
        raise SourceRequestValidationError(
            f"quarantined AxData interface {interface}: {QUARANTINED_AXDATA_INTERFACES[interface]}"
        )

    from axdata_core import request_interface

    response = request_interface(
        interface,
        params=params,
        fields=fields,
        persist=False,
        adapter=adapter,
    )
    records = getattr(response, "records", None)
    if not isinstance(records, list):
        raise TypeError(f"AxData {interface} response records must be a list")
    if any(not isinstance(record, dict) for record in records):
        raise TypeError(f"AxData {interface} response contains a non-object record")
    if interface in {
        "kph_sector_constituents_history",
        "kph_limit_up_history",
        "kph_limit_down_history",
        "kph_wind_vane_history",
        "kph_limit_ladder",
        "kph_limit_resumption_history",
    }:
        # AxData's prefix parser can classify 920xxx as Shanghai before checking BSE.
        from ._kph import _identity_from_symbol

        records = [
            (
                {**record, **_identity_from_symbol(str(record["symbol"]))}
                if isinstance(record.get("symbol"), str) and record["symbol"].startswith("92")
                else record
            )
            for record in records
        ]
    return records


__all__ = ["get_axdata_records"]
