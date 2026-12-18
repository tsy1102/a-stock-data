import csv
import hashlib
import json

from scripts import collision_target_reviews as target_reviews


def _review(evidence_path, evidence_content, *, field_id="ulist239.f63", status="deferred"):
    evidence_path.write_bytes(evidence_content)
    return {
        "field_id": field_id,
        "status": status,
        "reviewed_on": "2026-12-03",
        "rationale": "Repeated analysis produced no discriminating evidence.",
        "evidence_refs": [
            {
                "path": "research.md",
                "sha256": hashlib.sha256(evidence_content).hexdigest(),
            }
        ],
        "reopen_when": ["A new exact source contract is documented."],
    }


def test_current_evidence_defers_only_exact_target(tmp_path):
    evidence = tmp_path / "research.md"
    review = _review(evidence, b"reviewed evidence")
    ledger = tmp_path / "reviews.json"
    ledger.write_text(json.dumps({"schema_version": 1, "reviews": [review]}), encoding="utf-8")

    loaded, warnings, usable = target_reviews.load_reviews(ledger, repository_root=tmp_path)
    active, deferred = target_reviews.filter_targets(["ulist239.f63", "push2.f63"], loaded)

    assert usable is True
    assert warnings == []
    assert active == ["push2.f63"]
    assert [row["field_id"] for row in deferred] == ["ulist239.f63"]


def test_changed_evidence_reopens_target_and_reports_warning(tmp_path):
    evidence = tmp_path / "research.md"
    review = _review(evidence, b"reviewed evidence")
    evidence.write_bytes(b"new evidence added")
    ledger = tmp_path / "reviews.json"
    ledger.write_text(json.dumps({"schema_version": 1, "reviews": [review]}), encoding="utf-8")

    loaded, warnings, usable = target_reviews.load_reviews(ledger, repository_root=tmp_path)
    active, deferred = target_reviews.filter_targets(["ulist239.f63"], loaded)

    assert usable is True
    assert len(warnings) == 1
    assert active == ["ulist239.f63"]
    assert deferred == []


def test_explicitly_reactivated_target_is_not_deferred(tmp_path):
    evidence = tmp_path / "research.md"
    review = _review(evidence, b"reviewed evidence", status="active")
    ledger = tmp_path / "reviews.json"
    ledger.write_text(json.dumps({"schema_version": 1, "reviews": [review]}), encoding="utf-8")

    loaded, warnings, usable = target_reviews.load_reviews(ledger, repository_root=tmp_path)
    active, deferred = target_reviews.filter_targets(["ulist239.f63"], loaded)

    assert usable is True
    assert warnings == []
    assert active == ["ulist239.f63"]
    assert deferred == []


def test_invalid_ledger_fails_open_without_suppressing_targets(tmp_path):
    ledger = tmp_path / "reviews.json"
    ledger.write_text('{"schema_version": 99, "reviews": []}', encoding="utf-8")

    loaded, warnings, usable = target_reviews.load_reviews(ledger, repository_root=tmp_path)
    active, deferred = target_reviews.filter_targets(["ulist239.f63"], loaded)

    assert usable is False
    assert warnings
    assert active == ["ulist239.f63"]
    assert deferred == []


def test_repository_review_ledger_defers_its_evidenced_target():
    loaded, warnings, usable = target_reviews.load_reviews()
    active, deferred = target_reviews.filter_targets(["ulist239.f63"], loaded)

    assert usable is True
    assert warnings == []
    assert active == []
    assert [review["field_id"] for review in deferred] == ["ulist239.f63"]


def test_repository_review_ledger_does_not_keep_verified_fields_active():
    loaded, warnings, usable = target_reviews.load_reviews()
    registry_path = target_reviews.VERIFY_DIR / "field_registry.json"
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    verified = {
        (row["source"], row["code"])
        for row in registry["source_fields"]
        if row["status"] == "verified"
    }
    active_verified = []
    for field_id, review in loaded.items():
        if review["status"] != "active" or "::" not in field_id:
            continue
        source, code = field_id.split("::", 1)
        if (source, code) in verified:
            active_verified.append(field_id)

    assert usable is True
    assert warnings == []
    assert active_verified == []


def test_registry_source_review_matches_runtime_alias_without_crossing_providers():
    review = {
        "field_id": "开盘红::market_cap",
        "status": "deferred",
        "reviewed_on": "2026-12-11",
    }

    active, deferred = target_reviews.filter_targets(
        ["kph.market_cap", "kpl.market_cap"],
        {review["field_id"]: review},
    )

    assert active == ["kpl.market_cap"]
    assert [row["field_id"] for row in deferred] == ["开盘红::market_cap"]


def test_kpl_raw_column_review_matches_its_named_runtime_alias():
    review = {
        "field_id": "开盘啦(kpl_limit_up_detail)::max_seal",
        "status": "deferred",
        "reviewed_on": "2026-12-11",
    }

    active, deferred = target_reviews.filter_targets(
        ["kpl.raw_columns.col_07", "kpl.max_seal"],
        {review["field_id"]: review},
    )

    assert active == []
    assert [row["field_id"] for row in deferred] == [review["field_id"]]


def test_newer_active_alias_review_reopens_deferred_identity():
    deferred = {
        "field_id": "开盘啦(kpl_limit_up_detail)::max_seal",
        "status": "deferred",
        "reviewed_on": "2026-12-10",
    }
    active_review = {
        "field_id": "kpl.max_seal",
        "status": "active",
        "reviewed_on": "2026-12-11",
    }

    active, deferred_rows = target_reviews.filter_targets(
        ["kpl.raw_columns.col_07"],
        {deferred["field_id"]: deferred, active_review["field_id"]: active_review},
    )

    assert active == ["kpl.raw_columns.col_07"]
    assert deferred_rows == []


def test_repository_reviews_cover_runtime_aliases_for_recently_deferred_fields():
    loaded, warnings, usable = target_reviews.load_reviews()
    targets = [
        "kpl.max_seal",
        "kpl.raw_columns.col_07",
        "kpl.raw_columns.col_14",
    ]

    active, deferred = target_reviews.filter_targets(targets, loaded)

    assert usable is True
    assert warnings == []
    assert active == ["kpl.max_seal", "kpl.raw_columns.col_07", "kpl.raw_columns.col_14"]
    assert deferred == []


def test_repository_reviews_defer_retired_and_unattributed_legacy_fields():
    loaded, warnings, usable = target_reviews.load_reviews()
    registry_path = target_reviews.VERIFY_DIR / "field_registry.json"
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    legacy_sources = {"FTShare", "Levistock历史未归属"}
    targets = [
        f"{row['source']}::{row['code']}"
        for row in registry["source_fields"]
        if row["status"] == "unverified" and row["source"] in legacy_sources
    ]

    active, deferred = target_reviews.filter_targets(targets, loaded)

    assert usable is True
    assert warnings == []
    assert len(targets) == 111
    assert active == []
    assert {row["field_id"] for row in deferred} == set(targets)
    assert all(
        any(
            reference["path"]
            == "docs/field_verification/research/20261214_unknown_field_rotation_round202.md"
            for reference in loaded[field_id]["evidence_refs"]
        )
        for field_id in targets
    )


def test_repository_zhb_tipinfo_deferrals_match_runtime_branch_paths():
    loaded, warnings, usable = target_reviews.load_reviews()
    targets = ["zhb.tipinfo.[17]", "zhb.tipinfo.[18]"]

    active, deferred = target_reviews.filter_targets(targets, loaded)

    assert usable is True
    assert warnings == []
    assert active == []
    assert {row["field_id"] for row in deferred} == {
        "ZHB-tipinfo::[17]",
        "ZHB-tipinfo::[18]",
    }


def test_repository_market_sources_kpl_col11_deferral_matches_raw_runtime_path():
    loaded, warnings, usable = target_reviews.load_reviews()
    targets = [
        "market_sources.kpl_plate_strength[].raw_columns.col_11",
        "market_sources.kpl_plate_strength[].raw_columns.col_12",
    ]

    active, deferred = target_reviews.filter_targets(targets, loaded)

    assert usable is True
    assert warnings == []
    assert active == ["market_sources.kpl_plate_strength[].raw_columns.col_12"]
    assert [row["field_id"] for row in deferred] == ["市场源(market_sources)::col_11"]


def test_repository_w8_reviews_match_exact_registry_identities():
    loaded, warnings, usable = target_reviews.load_reviews()
    fields = [
        "开盘啦(kpl_w8)::big_order_net_3m",
        "开盘啦(kpl_w8)::inst_increase_q1",
        "开盘啦(kpl_w8)::lead_count",
        "开盘啦(kpl_w8)::popularity_rank_chg",
        "开盘啦(kpl_w8)::popularity_value",
        "开盘啦(kpl_w8)::speed",
    ]

    active, deferred = target_reviews.filter_targets(fields, loaded)

    assert usable is True
    assert warnings == []
    assert active == []
    assert {row["field_id"] for row in deferred} == set(fields)


def test_round164_kpl_legacy_unhit_fields_are_deferred_exactly():
    reconciliation_path = (
        target_reviews.VERIFY_DIR
        / "research"
        / "20261212_kpl_legacy_unhit_reconciliation_round164.csv"
    )
    with reconciliation_path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    historical_ids = [row["field_id"] for row in rows]
    registry = json.loads((target_reviews.VERIFY_DIR / "field_registry.json").read_text("utf-8"))
    retired = {
        row["identity"]
        for row in registry["source_fields"]
        if row.get("status_resolution") == "retired_legacy_path"
    }
    field_ids = [field_id for field_id in historical_ids if field_id not in retired]
    loaded, warnings, usable = target_reviews.load_reviews()
    active, deferred = target_reviews.filter_targets(field_ids, loaded)

    assert len(historical_ids) == len(set(historical_ids)) == 103
    assert set(historical_ids) - set(field_ids) == {
        "开盘啦(kpl)::" + code
        for code in (
            "Theme",
            "cur_price",
            "description",
            "fall_count",
            "fields",
            "limit_down_count",
            "limit_up_broken_count",
            "limit_up_count",
            "market_temperature",
            "prod_name",
            "rise_count",
            "yesterday_limit_up_avg_pcp",
            "FAIL",
            "Money",
            "PidType",
            "PlateID",
            "Tur",
            "Vol",
            "apiv",
        )
    }
    assert all(row["current_status"] == "unverified" for row in rows)
    assert all(
        row["prior_scan_disposition"] == "no_retained_raw_hit_keep_unverified" for row in rows
    )
    assert usable is True
    assert warnings == []
    assert active == []
    assert {row["field_id"] for row in deferred} == set(field_ids)


def test_round165_sina_slot36_stays_deferred_after_candidate_comparison():
    comparison_path = (
        target_reviews.VERIFY_DIR
        / "research"
        / "20261212_sina_slot36_share_count_hypothesis_round165.csv"
    )
    with comparison_path.open("r", encoding="utf-8", newline="") as handle:
        comparisons = list(csv.DictReader(handle))

    loaded, warnings, usable = target_reviews.load_reviews()
    active, deferred = target_reviews.filter_targets(["新浪(hq.sinajs)::[36]"], loaded)

    assert {row["code"] for row in comparisons} == {"920118", "920508"}
    assert all(
        row["slot_36"] != row["total_shares"] and row["slot_36"] != row["unrestricted_shares"]
        for row in comparisons
    )
    assert usable is True
    assert warnings == []
    assert active == []
    assert [row["field_id"] for row in deferred] == ["新浪(hq.sinajs)::[36]"]
    assert deferred[0]["reviewed_on"] == "2026-12-12"
    assert "不能排除股本语义或定案" in deferred[0]["rationale"]
    assert any(
        reference["path"]
        == "docs/field_verification/research/20261212_unknown_field_rotation_round165.md"
        for reference in deferred[0]["evidence_refs"]
    )


def test_round166_sina_option_quote_paths_resolve_from_official_contract():
    expected_labels = {
        "新浪(扩展API)::bid_vol": ("买量", "1"),
        "新浪(扩展API)::bid": ("买价", "0.2592"),
        "新浪(扩展API)::last": ("最新价", "0.2611"),
        "新浪(扩展API)::ask": ("卖价", "0.2636"),
        "新浪(扩展API)::ask_vol": ("卖量", "1"),
    }
    comparison_path = (
        target_reviews.VERIFY_DIR / "research" / "20261212_sina_option_quote_columns_round166.csv"
    )
    with comparison_path.open("r", encoding="utf-8", newline="") as handle:
        observations = {row["field_id"]: row for row in csv.DictReader(handle)}

    field_ids = list(expected_labels)
    loaded, warnings, usable = target_reviews.load_reviews()
    active, deferred = target_reviews.filter_targets(field_ids, loaded)

    assert set(observations) == set(expected_labels)
    for field_id, (label, value) in expected_labels.items():
        row = observations[field_id]
        assert row["official_page_label"] == label
        assert row["page_value"] == value
        assert row["source_data_date"] == "2026-12-11"
        assert row["project_raw_value"] == "not_available"
        assert row["path_mapping"] == "not_verified"
        assert row["status"] == "inconclusive"

    assert usable is True
    assert warnings == []
    assert active == field_ids
    assert deferred == []
    registry = json.loads((target_reviews.VERIFY_DIR / "field_registry.json").read_text("utf-8"))
    records = {r["code"]: r for r in registry["source_fields"] if r["source"] == "新浪(扩展API)"}
    for index, code in enumerate(("bid_vol", "bid", "last", "ask", "ask_vol")):
        record = records[code]
        assert record["status"] == "verified"
        assert record["status_resolution"] == "verified_by_source_contract"
        decision = next(
            a for a in record["adjudications"] if a["id"] == f"20261218-sina-option-{code}"
        )
        assert decision["source_contract"]["path"] == f"optionCommon20191223.js: CON_OP[{index}]"
        assert "未采集期权" in record["meaning"]


def test_round167_zhb_tipinfo_empty_columns_stay_deferred_until_new_evidence():
    audit_path = (
        target_reviews.VERIFY_DIR
        / "research"
        / "20261212_zhb_tipinfo_17_18_low_information_round167.csv"
    )
    with audit_path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    assert len(rows) == 36
    assert rows[0]["archive_date"] == "20261015"
    assert rows[-1]["archive_date"] == "20261207"
    assert sum(int(row["rows"]) for row in rows) == 203625
    assert all(row["column_count_distribution"] == "22:" + row["rows"] for row in rows)
    assert all(row["unique_codes"] == row["rows"] for row in rows)
    assert all(row["duplicate_codes"] == "0" for row in rows)
    assert all(row["col_17_nonblank"] == "0" for row in rows)
    assert all(row["col_18_nonblank"] == "0" for row in rows)
    assert all(len(row["archive_sha256"]) == 64 for row in rows)

    field_ids = ["ZHB-tipinfo::[17]", "ZHB-tipinfo::[18]"]
    loaded, warnings, usable = target_reviews.load_reviews()
    active, deferred = target_reviews.filter_targets(field_ids, loaded)

    assert usable is True
    assert warnings == []
    assert active == []
    assert {row["field_id"] for row in deferred} == set(field_ids)
    assert all(row["reviewed_on"] == "2026-12-12" for row in deferred)
    assert all("恒空" in row["rationale"] for row in deferred)
    assert all(
        any(
            reference["path"]
            == "docs/field_verification/research/20261212_unknown_field_rotation_round167.md"
            for reference in row["evidence_refs"]
        )
        for row in deferred
    )


def test_round168_latest_zhb_sample_keeps_tipinfo_columns_low_information():
    audit_path = (
        target_reviews.VERIFY_DIR / "research" / "20261212_zhb_tipinfo_latest_sample_round168.csv"
    )
    with audit_path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    assert len(rows) == 1
    row = rows[0]
    assert row["archive_date"] == "20261211"
    assert row["rows"] == "5660"
    assert row["column_count_distribution"] == "22:5660"
    assert row["unique_codes"] == "5660"
    assert row["duplicate_codes"] == "0"
    assert row["col_17_nonblank"] == "0"
    assert row["col_18_nonblank"] == "0"
    assert row["capture_data_date"] == "20261211"
    assert row["capture_market_phase"] == "non_trading_day"
    assert row["source_as_of_date"] == row["raw_zhb_date"] == "20261211"
    assert row["source_status"] == "ok"
    assert row["freshness_status"] == "current"
    assert row["n_expected"] == row["n_received"] == "20"
    assert row["n_error"] == row["n_missing_stocks"] == "0"
    assert len(row["archive_sha256"]) == len(row["raw_zhb_sha256"]) == 64

    field_ids = ["ZHB-tipinfo::[17]", "ZHB-tipinfo::[18]"]
    loaded, warnings, usable = target_reviews.load_reviews()
    active, deferred = target_reviews.filter_targets(field_ids, loaded)

    assert usable is True
    assert warnings == []
    assert active == []
    assert {review["field_id"] for review in deferred} == set(field_ids)
    assert all("2026-12-11" in review["rationale"] for review in deferred)
    assert all(
        any(
            reference["path"]
            == "docs/field_verification/research/20261212_unknown_field_rotation_round168.md"
            for reference in review["evidence_refs"]
        )
        for review in deferred
    )


def test_round184_eventdc_constant_ipo_fields_reopen_only_when_values_change():
    audit_path = (
        target_reviews.VERIFY_DIR / "research" / "20261213_eventdc_ipo_low_information_round184.csv"
    )
    manifest_path = (
        target_reviews.VERIFY_DIR / "research" / "20261213_eventdc_ipo_raw_manifest_round184.csv"
    )
    reopen_audit_path = (
        target_reviews.VERIFY_DIR
        / "research"
        / "20261214_eventdc_ipo_deferred_reopen_audit_round192.csv"
    )
    with audit_path.open("r", encoding="utf-8", newline="") as handle:
        audit_rows = list(csv.DictReader(handle))
    with manifest_path.open("r", encoding="utf-8", newline="") as handle:
        manifest_rows = list(csv.DictReader(handle))
    with reopen_audit_path.open("r", encoding="utf-8", newline="") as handle:
        reopen_audit_rows = list(csv.DictReader(handle))

    assert len(audit_rows) == 38
    assert len(manifest_rows) == 31
    assert min(row["capture_directory_date"] for row in manifest_rows) == "2026-10-15"
    assert max(row["capture_directory_date"] for row in manifest_rows) == "2026-12-08"
    assert sum(int(row["ipo_row_count"]) for row in manifest_rows) == 600
    assert all(len(row["source_file_sha256"]) == 64 for row in manifest_rows)
    empty_capture = [row for row in manifest_rows if row["ipo_row_count"] == "0"]
    assert len(empty_capture) == 1
    assert empty_capture[0]["capture_directory"] == "20261015"
    assert empty_capture[0]["event_dc_status"] == "ok"
    assert empty_capture[0]["event_dc_received"] == "20"
    assert empty_capture[0]["event_dc_as_of_date"] == ""
    eligible_phases = {"closed", "pre_open", "non_trading_day"}
    assert sum(row["capture_market_phase"] in eligible_phases for row in manifest_rows) == 26
    assert sum(row["capture_market_phase"] not in eligible_phases for row in manifest_rows) == 5
    assert all(
        row["eligible_capture_count"] == "26"
        and row["excluded_intraday_capture_count"] == "5"
        and row["response_row_count"] == "500"
        and row["path_present_count"] == "500"
        and row["path_missing_count"] == "0"
        for row in audit_rows
    )

    low_information_classes = {
        "constant_empty",
        "constant_zero",
        "zero_empty_only",
        "constant_nonzero_or_category",
    }
    low_information = [
        row for row in audit_rows if row["classification"] in low_information_classes
    ]
    variable = [row for row in audit_rows if row["classification"] == "variable_or_mixed"]
    assert len(low_information) == 29
    assert len(variable) == 9
    current_oneword_num = next(
        row for row in audit_rows if row["code"] == "ipo_calendar[].CURRENT_ONEWORD_NUM"
    )
    assert current_oneword_num["classification"] == "variable_or_mixed"
    assert json.loads(current_oneword_num["observed_value_counts_json"]) == [
        {"value": 0, "count": 497},
        {"value": 8210, "count": 3},
    ]
    open_change_rate = next(
        row for row in audit_rows if row["code"] == "ipo_calendar[].OPEN_CHANGERATE"
    )
    assert open_change_rate["classification"] == "zero_empty_only"
    assert json.loads(open_change_rate["observed_value_counts_json"]) == [
        {"value": 0, "count": 497},
        {"value": None, "count": 3},
    ]

    field_ids = [row["field_id"] for row in audit_rows]
    expected_deferred = {row["field_id"] for row in low_information}
    reopened = {
        "东财-event_dc(IPO发行记录)::ipo_calendar[].MARKET_TYPE",
        "东财-event_dc(IPO发行记录)::ipo_calendar[].MARKET_TYPE_NEW",
    }
    round192_reopened = {
        row["field_id"] for row in reopen_audit_rows if row["decision"] == "reopen"
    }
    round193_deferred = {"东财-event_dc(IPO发行记录)::ipo_calendar[].IS_PROFIT"}
    assert len(reopen_audit_rows) == 27
    assert len(round192_reopened) == 17
    assert "东财-event_dc(IPO发行记录)::ipo_calendar[].TYPE" in round192_reopened
    assert all(row["decision"] in {"reopen", "stay_deferred"} for row in reopen_audit_rows)
    reopened |= round192_reopened
    expected_deferred -= reopened
    reopened -= round193_deferred
    expected_deferred |= round193_deferred
    round195_deferred = {
        "东财-event_dc(IPO发行记录)::ipo_calendar[].START_DATE",
        "东财-event_dc(IPO发行记录)::ipo_calendar[].CONTINUOUS_N1WORD_NUM",
    }
    reopened -= round195_deferred
    expected_deferred |= round195_deferred
    round196_deferred = {
        "event_dc.ipo_calendar[].CURRENT_ONEWORD_NUM",
        "event_dc.ipo_calendar[].PE_TTM",
    }
    field_ids.extend(round196_deferred)
    expected_deferred |= round196_deferred
    round198_deferred = {
        "东财-event_dc(IPO发行记录)::ipo_calendar[].IS_CALENDAR_DATA",
    }
    reopened -= round198_deferred
    expected_deferred |= round198_deferred
    round199_verified = {
        "东财-event_dc(IPO发行记录)::ipo_calendar[].IS_1YEAR",
        "东财-event_dc(IPO发行记录)::ipo_calendar[].IS_1YEAR_APPLY",
        "东财-event_dc(IPO发行记录)::ipo_calendar[].IS_REGISTRATION_NEW",
    }
    previously_verified_ipo_reviews = {
        "东财-event_dc(IPO发行记录)::ipo_calendar[].BVPS",
        "东财-event_dc(IPO发行记录)::ipo_calendar[].INDUSTRY_CODE",
        "东财-event_dc(IPO发行记录)::ipo_calendar[].MARKET_TYPE",
        "东财-event_dc(IPO发行记录)::ipo_calendar[].MARKET_TYPE_NEW",
        "东财-event_dc(IPO发行记录)::ipo_calendar[].NETFLOWIN",
        "东财-event_dc(IPO发行记录)::ipo_calendar[].OFFFLINE_INITIAL_MULTIPLE",
        "东财-event_dc(IPO发行记录)::ipo_calendar[].OFFFLINE_INITIAL_MULTIPLE_BJ",
        "东财-event_dc(IPO发行记录)::ipo_calendar[].OFFLINE_PLACING_UPPER",
        "东财-event_dc(IPO发行记录)::ipo_calendar[].PREDICT_ONFUND_UPPER",
        "东财-event_dc(IPO发行记录)::ipo_calendar[].REGISTERED_TYPE",
        "东财-event_dc(IPO发行记录)::ipo_calendar[].TYPE",
    }
    resolved_ipo_reviews = (
        round199_verified
        | previously_verified_ipo_reviews
        | {
            "东财-event_dc(IPO发行记录)::ipo_calendar[].SECURITY_INNER_CODE",
            "东财-event_dc(IPO发行记录)::ipo_calendar[].ORG_CODE",
        }
    )
    round199_deferred = {
        "东财-event_dc(IPO发行记录)::ipo_calendar[].STAR_SIGN",
    }
    reopened -= resolved_ipo_reviews
    reopened -= round199_deferred
    expected_deferred -= resolved_ipo_reviews
    expected_deferred |= round199_deferred
    round201_deferred = set()
    reopened -= round201_deferred
    expected_deferred |= round201_deferred
    field_ids = [field_id for field_id in field_ids if field_id not in resolved_ipo_reviews]
    loaded, warnings, usable = target_reviews.load_reviews()
    active, deferred = target_reviews.filter_targets(field_ids, loaded)

    assert usable is True
    assert warnings == []
    assert not (resolved_ipo_reviews & set(loaded))
    expected_active = {row["field_id"] for row in variable} | reopened
    expected_active -= {
        "东财-event_dc(IPO发行记录)::ipo_calendar[].CURRENT_ONEWORD_NUM",
        "东财-event_dc(IPO发行记录)::ipo_calendar[].PE_TTM",
        "东财-event_dc(IPO发行记录)::ipo_calendar[].IS_CALENDAR_DATA",
        *resolved_ipo_reviews,
        *round201_deferred,
    }
    assert set(active) == expected_active
    assert {row["field_id"] for row in deferred} == expected_deferred
    historical_deferred = (
        expected_deferred
        - round193_deferred
        - round195_deferred
        - round196_deferred
        - round198_deferred
        - round199_deferred
        - round201_deferred
    )
    assert all(loaded[field_id]["reviewed_on"] == "2026-12-13" for field_id in historical_deferred)
    assert all(
        "只说明本轮缺少区分力" in loaded[field_id]["rationale"] for field_id in historical_deferred
    )
    assert all(len(loaded[field_id]["reopen_when"]) == 2 for field_id in expected_deferred)
    assert all(
        "重跑完整字段分布审计并更新证据文件哈希" in loaded[field_id]["reopen_when"][1]
        for field_id in historical_deferred
    )
    assert all(
        any(
            reference["path"]
            == audit_path.relative_to(target_reviews.VERIFY_DIR.parents[1]).as_posix()
            for reference in loaded[field_id]["evidence_refs"]
        )
        and any(
            reference["path"]
            == manifest_path.relative_to(target_reviews.VERIFY_DIR.parents[1]).as_posix()
            for reference in loaded[field_id]["evidence_refs"]
        )
        for field_id in historical_deferred
    )
    assert all(loaded[field_id]["status"] == "active" for field_id in reopened)
    assert all(loaded[field_id]["reviewed_on"] == "2026-12-14" for field_id in reopened)
    assert all(loaded[field_id]["status"] == "deferred" for field_id in round195_deferred)
    assert all(loaded[field_id]["reviewed_on"] == "2026-12-14" for field_id in round195_deferred)
    assert all(loaded[field_id]["status"] == "deferred" for field_id in round196_deferred)
    assert all(loaded[field_id]["reviewed_on"] == "2026-12-14" for field_id in round196_deferred)
    assert all(loaded[field_id]["status"] == "deferred" for field_id in round198_deferred)
    assert all(loaded[field_id]["reviewed_on"] == "2026-12-14" for field_id in round198_deferred)
    assert all(
        any(
            reference["path"]
            == "docs/field_verification/research/20261214_unknown_field_rotation_round201.md"
            for reference in loaded[field_id]["evidence_refs"]
        )
        for field_id in round201_deferred
    )
    calendar_data_review = loaded[next(iter(round198_deferred))]
    assert "920097" in calendar_data_review["rationale"]
    assert any(
        reference["path"]
        == "docs/field_verification/adjudications/20261214_eventdc_ipo_flags_evidence_round199.md"
        for reference in calendar_data_review["evidence_refs"]
    )
    assert "IS_CALENDAR_DATA" in calendar_data_review["rationale"]
    star_sign_review = loaded[next(iter(round199_deferred))]
    assert star_sign_review["status"] == "deferred"
    assert star_sign_review["reviewed_on"] == "2026-12-14"
    assert "9条值2" in star_sign_review["rationale"]
    assert "科创板标记" in star_sign_review["rationale"]
    assert any(
        "仅增加值2/3的同分布样本不重开" in condition
        for condition in star_sign_review["reopen_when"]
    )
    assert any(
        reference["path"]
        == "docs/field_verification/adjudications/20261214_eventdc_ipo_flags_evidence_round199.md"
        for reference in star_sign_review["evidence_refs"]
    )
    assert all(
        any(
            reference["path"]
            == "docs/field_verification/adjudications/20261214_eventdc_ipo_round195_evidence.md"
            for reference in loaded[field_id]["evidence_refs"]
        )
        for field_id in round195_deferred
    )
    is_profit = loaded[next(iter(round193_deferred))]
    assert is_profit["status"] == "deferred"
    assert is_profit["reviewed_on"] == "2026-12-14"
    assert "尚未盈利" in is_profit["rationale"]
    assert any(
        reference["path"]
        == "docs/field_verification/adjudications/20261214_eventdc_ipo_industry_registered_type_evidence_round193.md"
        for reference in is_profit["evidence_refs"]
    )
    round191_reopened = {
        "东财-event_dc(IPO发行记录)::ipo_calendar[].MARKET_TYPE",
        "东财-event_dc(IPO发行记录)::ipo_calendar[].MARKET_TYPE_NEW",
    }
    assert round191_reopened <= previously_verified_ipo_reviews
    assert not (round191_reopened & set(loaded))
    assert all(
        any(
            reference["path"]
            == reopen_audit_path.relative_to(target_reviews.VERIFY_DIR.parents[1]).as_posix()
            for reference in loaded[field_id]["evidence_refs"]
        )
        for field_id in round192_reopened
        - round198_deferred
        - resolved_ipo_reviews
        - round199_deferred
    )


def test_evidence_accepts_text_line_endings_but_reopens_on_content_change(tmp_path):
    evidence = tmp_path / "evidence.md"
    evidence.write_bytes(b"first\nsecond\n")
    reference = {"path": "evidence.md", "sha256": hashlib.sha256(evidence.read_bytes()).hexdigest()}
    evidence.write_bytes(b"first\r\nsecond\r\n")
    assert target_reviews._evidence_is_current(reference, tmp_path)
    evidence.write_bytes(b"first\r\nchanged\r\n")
    assert not target_reviews._evidence_is_current(reference, tmp_path)
