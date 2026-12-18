"""Qualify ZHB market branches against their own row dates."""

from __future__ import annotations

from datetime import datetime
from typing import Any


def _compact_day(value: Any) -> str | None:
    if not isinstance(value, str) or len(value) != 8 or not value.isascii() or not value.isdigit():
        return None
    try:
        datetime.strptime(value, "%Y%m%d")
    except ValueError:
        return None
    return value


def zhb_branch_date_qualified(record: dict[str, Any], branch: str, package_date: Any) -> bool:
    """Only the dated statistics branches inherit a matching package date."""
    if branch not in {"stat", "stat2", "full"}:
        return True
    expected = _compact_day(package_date)
    if expected is None:
        return False
    branches = ("stat", "stat2") if branch == "full" else (branch,)
    return all(
        isinstance(record.get(key), dict) and _compact_day(record[key].get("date")) == expected
        for key in branches
    )


def zhb_field_date_qualified(record: dict[str, Any], field_id: str, package_date: Any) -> bool:
    prefix = "zhb."
    if not field_id.startswith(prefix):
        return True
    branch = field_id[len(prefix) :].partition(".")[0]
    return zhb_branch_date_qualified(record, branch, package_date)
