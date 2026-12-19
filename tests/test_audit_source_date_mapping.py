import json
from datetime import date

import pytest

from scripts import audit_source_date_mapping as audit


@pytest.mark.parametrize("source", ["fuyao", "market_sources"])
def test_composite_source_dates_are_not_endpoint_evidence(source):
    assert audit._source_date({"as_of_date": "20261218"}, {source: "20261218"}, source) == (
        None,
        "composite_unit_date_required",
    )


def _write_meta(folder, *, capture_date, data_date, source_dates, source_capture_dates=None):
    folder.mkdir()
    meta = {
        "capture_date": capture_date,
        "data_date": data_date,
        "market_phase": "closed",
        "sources": {
            source: {
                "status": "ok",
                "as_of_date": source_date,
                **(
                    {"source_capture_date": source_capture_dates[source]}
                    if source_capture_dates and source in source_capture_dates
                    else {}
                ),
            }
            for source, source_date in source_dates.items()
        },
    }
    (folder / "meta.json").write_text(json.dumps(meta), encoding="utf-8")


def test_audit_reads_only_retained_metadata_and_reports_source_offsets(tmp_path):
    _write_meta(
        tmp_path / "20261014",
        capture_date="20261014",
        data_date="20261014",
        source_dates={"source_a": "20261014"},
    )
    _write_meta(
        tmp_path / "20261016",
        capture_date="20261018",
        data_date="20261016",
        source_dates={"source_a": "20261016", "source_b": "20261014"},
    )
    _write_meta(
        tmp_path / "20261019",
        capture_date="20261019",
        data_date="20261019",
        source_dates={"source_a": "20261019", "source_b": "20261016"},
    )
    _write_meta(
        tmp_path / "20261020",
        capture_date="20261020",
        data_date="20261020",
        source_dates={"source_a": "20261020", "source_b": None},
    )

    observations, diagnostics = audit.collect_observations(tmp_path)
    summary = audit.summarize_observations(observations)

    assert len(observations) == 4
    assert {row["folder"] for row in observations} == {
        "20261016",
        "20261019",
        "20261020",
    }
    assert any("早于保留起点" in item for item in diagnostics)
    source_a = next(item for item in summary["sources"] if item["source"] == "source_a")
    source_b = next(item for item in summary["sources"] if item["source"] == "source_b")
    assert source_a["observed_pattern"] == "repeated_offset_observed_not_contract"
    assert source_b["observed_pattern"] == "insufficient_observations"
    assert source_b["source_minus_data_calendar_days"] == {-3: 1}


def test_audit_never_accepts_a_start_before_retention_boundary(tmp_path):
    with pytest.raises(ValueError, match="不能早于样本保留边界"):
        audit.collect_observations(tmp_path, date(2026, 10, 14))


def test_audit_reports_per_source_capture_date_and_keeps_legacy_fallback(tmp_path):
    _write_meta(
        tmp_path / "20261016",
        capture_date="20261018",
        data_date="20261016",
        source_dates={"source_a": "20261016", "source_b": "20261017"},
        source_capture_dates={"source_a": "20261017"},
    )

    observations, _ = audit.collect_observations(tmp_path)
    by_source = {row["source"]: row for row in observations}

    assert by_source["source_a"]["source_capture_date"] == "20261017"
    assert by_source["source_a"]["source_capture_date_basis"] == "sources.source_capture_date"
    assert by_source["source_a"]["source_minus_source_capture_calendar_days"] == -1
    assert by_source["source_b"]["source_capture_date"] == "20261018"
    assert by_source["source_b"]["source_capture_date_basis"] == "meta.capture_date_fallback"
    assert by_source["source_b"]["source_minus_source_capture_calendar_days"] == -1


def test_summary_calls_offsets_observed_not_a_source_contract():
    summary = audit.summarize_observations(
        [
            {
                "source": "stable",
                "source_minus_data_calendar_days": 0,
                "source_minus_capture_calendar_days": 0,
                "source_minus_source_capture_calendar_days": 0,
            },
            {
                "source": "stable",
                "source_minus_data_calendar_days": 0,
                "source_minus_capture_calendar_days": 0,
                "source_minus_source_capture_calendar_days": 0,
            },
            {
                "source": "stable",
                "source_minus_data_calendar_days": 0,
                "source_minus_capture_calendar_days": 0,
                "source_minus_source_capture_calendar_days": 0,
            },
        ]
    )

    assert summary["sources"][0]["observed_pattern"] == "repeated_offset_observed_not_contract"


def test_audit_skips_corrupt_or_mismatched_metadata_and_reads_utf8_bom(tmp_path):
    broken = tmp_path / "20261208"
    broken.mkdir()
    (broken / "meta.json").write_bytes(bytes((255,)))
    _write_meta(
        tmp_path / "20261209",
        capture_date="20261209",
        data_date="20261208",
        source_dates={"wrong": "20261208"},
    )
    _write_meta(
        tmp_path / "20261210",
        capture_date="20261210",
        data_date="20261210",
        source_dates={"valid": "20261210"},
    )
    valid = tmp_path / "20261210" / "meta.json"
    valid.write_text(valid.read_text(encoding="utf-8"), encoding="utf-8-sig")

    observations, diagnostics = audit.collect_observations(tmp_path)

    assert [row["source"] for row in observations] == ["valid"]
    assert any("20261208: meta.json 无法读取" in item for item in diagnostics)
    assert any("20261209: 目录日期与 meta.data_date=20261208 不符" in item for item in diagnostics)


def test_audit_distinguishes_requested_window_from_retention(tmp_path):
    _write_meta(
        tmp_path / "20261209",
        capture_date="20261209",
        data_date="20261209",
        source_dates={"old": "20261014", "recent": "20261207", "current": "20261209"},
    )

    observations, diagnostics = audit.collect_observations(tmp_path, date(2026, 12, 8))

    assert [row["source"] for row in observations] == ["current"]
    assert any("保留起点" in item and "old=1" in item for item in diagnostics)
    assert any("所选审计起点" in item and "recent=1" in item for item in diagnostics)
