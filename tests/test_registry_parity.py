import copy
import csv
import gzip
import hashlib
import json
from datetime import date
from pathlib import Path

from scripts import registry_parity
from scripts.evidence_hash import text_file_sha256_candidates


def test_eltdx_scheme_label_is_not_an_unknown_response_path():
    verification_root = Path(registry_parity.REPO_ROOT) / "docs" / "field_verification"
    registry = json.loads((verification_root / "field_registry.json").read_text(encoding="utf-8"))
    row = next(
        item
        for item in registry["source_fields"]
        if item["source"] == "TDX-eltdx(适配层)" and item["code"] == "eltdx"
    )

    assert row["status"] == "disproved"
    assert row["status_resolution"] == "not_field_schema_token"
    assert row["canonical"] == row["meaning"] == row["unit"] == ""
    assert row["superseded_status_evidence"]["status"] == "unverified"
    evidence = row["adjudication_evidence"]
    assert evidence["id"] == "tdx-eltdx-scheme-token-20261208"
    assert evidence["successful_closed_sample_count"] == 4
    assert evidence["sample_data_dates"] == [
        "20261110",
        "20261124",
        "20261130",
        "20261202",
    ]

    audit_path = verification_root / "research" / "20261208_eltdx_scheme_token_audit.csv"
    assert (
        hashlib.sha256(audit_path.read_bytes()).hexdigest()
        == evidence["structured_evidence_sha256"]
    )
    with audit_path.open(encoding="utf-8-sig", newline="") as handle:
        audit_rows = list(csv.DictReader(handle))
    assert len(audit_rows) == 4
    assert all(
        item["exact_object_key_hits"] == "0"
        and item["exact_value_hits"] == "1"
        and item["value_paths"] == "$.scheme=1"
        and not item["key_paths"]
        for item in audit_rows
    )


def test_source_contract_history_superseded_by_empirical_is_validated_without_replay():
    source_contract = {
        "authority": "Official API contract",
        "revision": "2026-12-01",
        "path": "quote/field",
        "locator": "Response field description",
        "url": "https://example.org/api",
    }
    decision = {
        "id": "contract-1",
        "action": "verify_source_contract",
        "previous_status": "unverified",
        "previous_status_resolution": "registry_status_only_single_source",
        "previous": {"canonical": "metric", "meaning": "旧定义", "unit": "元"},
        "canonical": "metric",
        "meaning": "已核实定义",
        "unit": "元",
        "rationale": "Official response contract.",
        "source_contract": source_contract,
    }
    document = {
        "reviewer": "Reviewer",
        "reviewed_on": "2026-12-01",
    }
    adjudication = {
        "id": "contract-1",
        "action": "verify_source_contract",
        "status": "verified",
        "reviewer": "Reviewer",
        "reviewed_on": "2026-12-01",
        "decision_file": "adjudications/review.json",
        "evidence_basis": "authoritative_source_contract",
        "previous_status": "unverified",
        "status_resolution_change": {
            "before": "registry_status_only_single_source",
            "after": "verified_by_source_contract",
        },
        "metadata_change": {
            "before": {"canonical": "metric", "meaning": "旧定义", "unit": "元"},
            "after": {"canonical": "metric", "meaning": "已核实定义", "unit": "元"},
        },
        "rationale": "Official response contract.",
        "source_contract": source_contract,
    }
    empirical = {
        "id": "empirical-1",
        "action": "verify_empirical_source_semantics",
        "status": "verified",
        "evidence_basis": "empirical_source_field_semantics",
    }
    row = {
        "status": "verified",
        "status_resolution": "verified_by_empirical_addendum",
        "status_evidence": {
            "evidence_basis": "empirical_source_field_semantics",
            "evidence_level": "E3",
            "adjudication_ids": ["empirical-1"],
        },
    }
    history = [adjudication, empirical]

    assert registry_parity._source_contract_entry_superseded_by_empirical(
        row, history, 0, adjudication
    )
    assert registry_parity._source_contract_history_matches_decision(
        adjudication, decision, document, "adjudications/review.json"
    )
    tampered = copy.deepcopy(adjudication)
    tampered["rationale"] = "Changed after review."
    assert not registry_parity._source_contract_history_matches_decision(
        tampered, decision, document, "adjudications/review.json"
    )


def test_compatibility_projection_excludes_adjudicated_non_field_identities():
    source_records = [
        {"source": "tdx", "code": "real.value", "status": "verified"},
        {
            "source": "reports",
            "code": "route-token",
            "status": "disproved",
            "status_resolution": "not_field_schema_token",
        },
    ]
    valid_registry = {"fields": registry_parity.fra.build_aggregate_fields(source_records)}

    assert registry_parity._compatibility_projection_issues(valid_registry, source_records) == []

    stale_registry = {
        "fields": valid_registry["fields"] + [{"code": "route-token", "sources": ["reports"]}]
    }
    assert registry_parity._compatibility_projection_issues(stale_registry, source_records)


def test_financial_comparison_group_label_is_not_a_field_matrix_key():
    assert registry_parity.gm.clean_field("**上年同期财务比较值**") == ""
    assert registry_parity.gm.clean_field("Gemini 历史清单（19 项）") == ""
    assert registry_parity.gm.clean_field("历史清单未列出的其余 18 项") == ""


def test_field_matrix_renders_registered_sources_missing_from_static_order():
    rendered = registry_parity.gm.render(
        {"cctv_news_broadcast_edition_date": {"央视网(新闻联播)"}},
        records=1,
    )

    assert "**央视网(新闻联播)（1）**：cctv_news_broadcast_edition_date" in rendered


def test_field_matrix_treats_eltdx_adapter_as_the_same_source_family(monkeypatch):
    monkeypatch.setattr(
        registry_parity.gm,
        "build_matrix_from_md",
        lambda: ({"finance.value": {"TDX-eltdx"}}, 1),
    )

    problems = registry_parity.check_field_matrix(
        {"field_matrix": {"finance.value": ["TDX-eltdx", "TDX-eltdx(适配层)"]}}
    )

    assert problems == []


def test_field_matrix_treats_cls_runtime_identity_as_its_display_family(monkeypatch):
    monkeypatch.setattr(
        registry_parity.gm,
        "build_matrix_from_md",
        lambda: ({"sector.value": {"财联社"}}, 1),
    )

    problems = registry_parity.check_field_matrix(
        {"field_matrix": {"sector.value": ["财联社(cls)"]}}
    )

    assert problems == []


def test_empirical_replay_compares_matrix_in_the_dedicated_projection_gate():
    replayed = {"source_fields": [{"code": "value"}], "field_matrix": {"value": ["source-a"]}}
    current = {"source_fields": [{"code": "value"}], "field_matrix": {}}

    assert registry_parity._registry_replay_matches_except_field_matrix(replayed, current)
    current["source_fields"][0]["code"] = "changed"
    assert not registry_parity._registry_replay_matches_except_field_matrix(replayed, current)


def test_field_matrix_accepts_a_reviewed_historical_projection_removal(monkeypatch):
    monkeypatch.setattr(
        registry_parity.gm,
        "build_matrix_from_md",
        lambda: (
            {
                "eps_deduct_ttm(f108)": {"同花顺-fuyao"},
                "eps_ttm(f108)": {"东财-push2(stock/get)"},
            },
            2,
        ),
    )

    problems = registry_parity.check_field_matrix(
        {"field_matrix": {"eps_ttm(f108)": ["东财-push2(stock/get)"]}},
        removals={"eps_deduct_ttm(f108)": {"同花顺-fuyao"}},
        source_records=[{"source": "东财-push2(stock/get)", "canonical": "eps_ttm(f108)"}],
    )

    assert problems == []


def test_field_matrix_rejects_a_removal_with_an_active_source_field(monkeypatch):
    monkeypatch.setattr(
        registry_parity.gm,
        "build_matrix_from_md",
        lambda: ({"eps_deduct_ttm(f108)": {"同花顺-fuyao"}}, 1),
    )

    problems = registry_parity.check_field_matrix(
        {"field_matrix": {}},
        removals={"eps_deduct_ttm(f108)": {"同花顺-fuyao"}},
        source_records=[{"source": "同花顺-fuyao", "canonical": "eps_deduct_ttm(f108)"}],
    )

    assert any("仍有活动源字段支持" in problem for problem in problems)


def test_field_matrix_rejects_a_removal_outside_the_historical_baseline(monkeypatch):
    monkeypatch.setattr(
        registry_parity.gm,
        "build_matrix_from_md",
        lambda: ({"known.value": {"source-a"}}, 1),
    )

    problems = registry_parity.check_field_matrix(
        {"field_matrix": {"known.value": ["source-a"]}},
        removals={"unknown.value": {"source-b"}},
    )

    assert any("不在历史基线" in problem for problem in problems)


def test_field_matrix_accepts_a_reviewed_withdrawal_of_a_prior_addendum(monkeypatch):
    monkeypatch.setattr(registry_parity.gm, "build_matrix_from_md", lambda: ({}, 0))

    problems = registry_parity.check_field_matrix(
        {"field_matrix": {}},
        removals={"metric": {"source-a"}},
        reviewed_removals={"metric": {"source-a"}},
    )

    assert problems == []


def test_empirical_semantics_withdrawal_removals_are_replayed(monkeypatch, tmp_path):
    verification_root = tmp_path / "docs" / "field_verification"
    adjudication_dir = verification_root / "adjudications"
    adjudication_dir.mkdir(parents=True)
    evidence_path = adjudication_dir / "withdrawal.md"
    evidence_path.write_text("# Reviewed withdrawal\n", encoding="utf-8")
    evidence_digest = next(iter(text_file_sha256_candidates(evidence_path)))
    decision_path = adjudication_dir / "withdrawal.json"
    decision_path.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "report": {
                    "path": "adjudications/withdrawal.md",
                    "sha256": evidence_digest,
                },
                "field_status_corrections": [
                    {
                        "identity": "source-a::legacy_metric",
                        "previous": {
                            "source": "source-a",
                            "code": "legacy_metric",
                            "canonical": "metric",
                            "status": "verified",
                            "status_resolution": "verified_by_empirical_addendum",
                        },
                        "restored_status": "unverified",
                        "restored_status_resolution": "status_missing",
                    }
                ],
                "matrix_projection_removals": [{"canonical": "metric", "source": "source-a"}],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    row = {
        "source": "source-a",
        "code": "legacy_metric",
        "canonical": "",
        "meaning": "",
        "unit": "",
        "status": "unverified",
        "status_resolution": "status_missing",
        "adjudications": [
            {
                "id": "withdrawal-1",
                "action": "withdraw_empirical_source_semantics",
                "status": "withdrawn",
                "decision_file": "adjudications/withdrawal.json",
                "evidence_file": "adjudications/withdrawal.md",
                "evidence_sha256": evidence_digest,
                "restored_status": "unverified",
                "restored_status_resolution": "status_missing",
            }
        ],
    }
    monkeypatch.setattr(registry_parity, "REPO_ROOT", str(tmp_path))

    removals, problems = registry_parity._validated_empirical_semantics_withdrawals(
        {"source_fields": [row]}, [row]
    )

    assert problems == []
    assert removals == {"metric": {"source-a"}}

    verified_evidence = adjudication_dir / "verification.md"
    verified_evidence.write_text("# New verified semantics\n", encoding="utf-8")
    verified_digest = next(iter(text_file_sha256_candidates(verified_evidence)))
    row["status"] = "verified"
    row["status_resolution"] = "verified_by_empirical_addendum"
    row["status_evidence"] = {
        "adjudication_ids": ["verification-2"],
        "evidence_file": "adjudications/verification.md",
        "evidence_sha256": verified_digest,
    }
    row["adjudications"].append(
        {
            "id": "verification-2",
            "action": "verify_empirical_source_semantics",
            "status": "verified",
            "evidence_file": "adjudications/verification.md",
            "evidence_sha256": verified_digest,
        }
    )

    removals, problems = registry_parity._validated_empirical_semantics_withdrawals(
        {"source_fields": [row]}, [row]
    )

    assert problems == []
    assert removals == {"metric": {"source-a"}}


def test_later_verified_evidence_restores_only_its_own_matrix_projection(monkeypatch, tmp_path):
    verification_root = tmp_path / "docs" / "field_verification"
    adjudication_dir = verification_root / "adjudications"
    adjudication_dir.mkdir(parents=True)
    evidence = adjudication_dir / "withdrawal.md"
    evidence.write_text("Reviewed withdrawal", encoding="utf-8")
    digest = next(iter(text_file_sha256_candidates(evidence)))
    decision = adjudication_dir / "withdrawal.json"
    decision.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "report": {"path": "adjudications/withdrawal.md", "sha256": digest},
                "field_status_corrections": [
                    {
                        "identity": "source-a::field",
                        "previous": {
                            "source": "source-a",
                            "code": "field",
                            "canonical": "metric",
                            "status": "verified",
                            "status_resolution": "verified_by_empirical_addendum",
                        },
                        "restored_status": "unverified",
                        "restored_status_resolution": "status_missing",
                    }
                ],
                "matrix_projection_removals": [{"canonical": "metric", "source": "source-a"}],
            }
        ),
        encoding="utf-8",
    )
    row = {
        "source": "source-a",
        "code": "field",
        "canonical": "metric",
        "status": "verified",
        "status_resolution": "verified_by_empirical_addendum",
        "status_evidence": {
            "adjudication_ids": ["new"],
            "evidence_file": "new.md",
            "evidence_sha256": "new-digest",
        },
        "adjudications": [
            {
                "id": "old",
                "action": "withdraw_empirical_source_semantics",
                "status": "withdrawn",
                "decision_file": "adjudications/withdrawal.json",
                "evidence_file": "adjudications/withdrawal.md",
                "evidence_sha256": digest,
                "restored_status": "unverified",
                "restored_status_resolution": "status_missing",
            },
            {
                "id": "new",
                "action": "verify_empirical_source_semantics",
                "status": "verified",
                "evidence_file": "new.md",
                "evidence_sha256": "new-digest",
            },
        ],
    }
    monkeypatch.setattr(registry_parity, "REPO_ROOT", str(tmp_path))
    removals, problems = registry_parity._validated_empirical_semantics_withdrawals({}, [row])
    assert problems == []
    assert removals == {}
    row["status_evidence"]["adjudication_ids"] = []
    removals, problems = registry_parity._validated_empirical_semantics_withdrawals({}, [row])
    assert problems
    assert removals == {"metric": {"source-a"}}


def test_empirical_semantics_withdrawals_have_reviewed_matrix_removals():
    registry = registry_parity.fra.load_registry()

    removals, problems = registry_parity._validated_empirical_semantics_withdrawals(
        registry, registry["source_fields"]
    )

    assert problems == []
    assert removals == {
        "float_market_value": {"开盘红(Levistock适配)"},
        "main_inflow": {
            "开盘红",
            "开盘红(Levistock适配)",
            "开盘啦(kpl_limit_up_detail)",
        },
        "seal_amount": {
            "开盘红(Levistock适配)",
            "开盘啦(kpl_limit_up_detail)",
        },
        "amount": {"开盘红(Levistock适配)"},
        "max_seal": {"开盘红", "开盘啦(kpl_limit_up_detail)"},
        "turnover_real": {
            "开盘红",
            "开盘红(Levistock适配)",
            "开盘啦(kpl_limit_up_detail)",
        },
    }


def test_kpl_semantic_withdrawals_restore_unknowns_and_allow_source_local_evidence():
    registry = registry_parity.fra.load_registry()
    expected_codes = {"zt_time", "max_seal", "seal_amount", "main_inflow", "turnover_real"}
    rows = {
        row["code"]: row
        for row in registry["source_fields"]
        if row.get("source") == "开盘啦(kpl_limit_up_detail)" and row.get("code") in expected_codes
    }

    assert set(rows) == expected_codes
    assert rows["main_inflow"]["status"] == "verified"
    assert rows["main_inflow"]["canonical"] == "kpl_limit_up_stock_net_inflow"
    assert rows["zt_time"]["status"] == "verified"
    assert rows["zt_time"]["canonical"] == "kpl_limit_up_event_time"
    assert rows["zt_time"]["unit"] == "Unix 秒"
    assert rows["zt_time"]["adjudications"][-1]["id"] == (
        "20261211-kpl-zt-time-evidence-refresh-round145"
    )
    assert rows["seal_amount"]["status"] == "verified"
    assert rows["seal_amount"]["canonical"] == "kpl_limit_up_seal_amount"
    assert rows["seal_amount"]["unit"] == "元"
    assert rows["turnover_real"]["status"] == "verified"
    assert rows["turnover_real"]["canonical"] == "kpl_limit_up_turnover_rate_pct"
    assert rows["turnover_real"]["unit"] == "%"
    assert rows["max_seal"]["status"] == "verified"
    assert rows["max_seal"]["canonical"] == "kpl_limit_up_max_seal_amount"
    assert rows["max_seal"]["unit"] == "元"
    unresolved_codes = expected_codes - {
        "main_inflow",
        "zt_time",
        "seal_amount",
        "turnover_real",
        "max_seal",
    }
    assert all(rows[code]["status"] == "unverified" for code in unresolved_codes)
    assert all(
        rows[code]["status_resolution"] == "historical_meaning_withdrawn_unresolved"
        for code in unresolved_codes
    )
    assert all(
        not rows[code].get("canonical") and not rows[code].get("meaning")
        for code in unresolved_codes
    )


def test_kpl_amount_anchor_remains_independently_verified():
    registry = registry_parity.fra.load_registry()
    row = next(
        row
        for row in registry["source_fields"]
        if row.get("source") == "开盘啦(kpl_limit_up_detail)" and row.get("code") == "amount"
    )

    assert row["status"] == "verified"
    assert row["canonical"] == "amount"
    assert "KPL DailyLimitPerformance" in row["meaning"]
    assert "KPH" not in row["meaning"]


def test_strict_parity_count_target_keeps_missing_pairs_visible():
    expected = {("source-a", "field-a"), ("source-b", "field-b")}
    missing = {("source-a", "field-a")}

    assert registry_parity._pairs_for_count_check(expected, missing, None) == expected
    assert registry_parity._pairs_for_count_check(expected, missing, missing) == expected - missing


def test_unscoped_retired_path_outside_baseline_requires_audit_and_is_excluded(monkeypatch):
    evidence_paths = {
        "docs/field_verification/path_retirement.md",
        "core/adapter.py",
    }
    monkeypatch.setattr(
        registry_parity,
        "_repo_file_exists",
        lambda path: path in evidence_paths,
    )
    row = {
        "source": "source-a",
        "code": "legacy-leaf",
        "status": "disproved",
        "status_resolution": "retired_legacy_path",
        "adjudication_evidence": {
            "decision": "disproved",
            "decision_note": "docs/field_verification/path_retirement.md",
            "reason": "The current serializer emits only the fully qualified path.",
            "evidence_files": ["core/adapter.py", "docs/field_verification/path_retirement.md"],
        },
        "superseded_status_evidence": {"status": "unverified"},
    }

    pairs, problems = registry_parity._validated_non_field_schema_pairs(
        [row], {("source-a", "historical-field")}
    )

    assert pairs == {("source-a", "legacy-leaf")}
    assert problems == []


def test_unscoped_retired_path_rejects_missing_evidence_file(monkeypatch):
    monkeypatch.setattr(registry_parity, "_repo_file_exists", lambda _: False)
    row = {
        "source": "source-a",
        "code": "legacy-leaf",
        "status": "disproved",
        "status_resolution": "retired_legacy_path",
        "adjudication_evidence": {
            "decision": "disproved",
            "decision_note": "docs/field_verification/missing.md",
            "reason": "The current serializer emits only the fully qualified path.",
            "evidence_files": ["core/adapter.py"],
        },
        "superseded_status_evidence": {"status": "unverified"},
    }

    pairs, problems = registry_parity._validated_non_field_schema_pairs([row], set())

    assert pairs == set()
    assert any("证据文件" in problem for problem in problems)


def test_retired_path_in_baseline_remains_in_historical_parity():
    row = {
        "source": "source-a",
        "code": "historical-field",
        "status": "disproved",
        "status_resolution": "retired_legacy_path",
    }

    pairs, problems = registry_parity._validated_non_field_schema_pairs(
        [row], {("source-a", "historical-field")}
    )

    assert pairs == set()
    assert problems == []


def test_non_field_token_in_baseline_stays_in_historical_parity_with_audit(monkeypatch):
    evidence_paths = {
        "docs/field_verification/non_field_token.md",
        "scripts/capture_reports.py",
    }
    monkeypatch.setattr(
        registry_parity,
        "_repo_file_exists",
        lambda path: path in evidence_paths,
    )
    row = {
        "source": "source-a",
        "code": "market-enum-value",
        "status": "disproved",
        "status_resolution": "not_field_schema_token",
        "adjudication_evidence": {
            "decision": "disproved",
            "decision_note": "docs/field_verification/non_field_token.md",
            "reason": "The token appears only as a scalar value, not an object key.",
            "evidence_files": [
                "docs/field_verification/non_field_token.md",
                "scripts/capture_reports.py",
            ],
        },
        "superseded_status_evidence": {"status": "unverified"},
    }

    excluded_pairs, problems = registry_parity._validated_non_field_schema_pairs(
        [row], {("source-a", "market-enum-value")}
    )

    assert excluded_pairs == set()
    assert problems == []


def test_non_field_token_in_baseline_requires_auditable_decision(monkeypatch):
    monkeypatch.setattr(registry_parity, "_repo_file_exists", lambda _: False)
    row = {
        "source": "source-a",
        "code": "market-enum-value",
        "status": "disproved",
        "status_resolution": "not_field_schema_token",
        "adjudication_evidence": {
            "decision": "disproved",
            "decision_note": "docs/field_verification/missing.md",
            "reason": "The token is only a scalar value.",
            "evidence_files": ["scripts/capture_reports.py"],
        },
        "superseded_status_evidence": {"status": "unverified"},
    }

    excluded_pairs, problems = registry_parity._validated_non_field_schema_pairs(
        [row], {("source-a", "market-enum-value")}
    )

    assert excluded_pairs == set()
    assert any("非字段 token" in problem for problem in problems)


def test_non_field_token_outside_baseline_requires_auditable_decision(monkeypatch):
    evidence_paths = {
        "docs/field_verification/non_field_token.md",
        "scripts/capture_reports.py",
    }
    monkeypatch.setattr(
        registry_parity,
        "_repo_file_exists",
        lambda path: path in evidence_paths,
    )
    row = {
        "source": "source-a",
        "code": "misattributed-field",
        "status": "disproved",
        "status_resolution": "not_field_schema_token",
        "adjudication_evidence": {
            "decision": "disproved",
            "decision_note": "docs/field_verification/non_field_token.md",
            "reason": "The exact path is not emitted by this source.",
            "evidence_files": [
                "docs/field_verification/non_field_token.md",
                "scripts/capture_reports.py",
            ],
        },
        "superseded_status_evidence": {"status": "unverified"},
    }

    excluded_pairs, problems = registry_parity._validated_non_field_schema_pairs([row], set())

    assert excluded_pairs == {("source-a", "misattributed-field")}
    assert problems == []


def test_non_field_token_outside_baseline_rejects_missing_evidence(monkeypatch):
    monkeypatch.setattr(registry_parity, "_repo_file_exists", lambda _: False)
    row = {
        "source": "source-a",
        "code": "misattributed-field",
        "status": "disproved",
        "status_resolution": "not_field_schema_token",
        "adjudication_evidence": {
            "decision": "disproved",
            "decision_note": "docs/field_verification/missing.md",
            "reason": "The exact path is not emitted by this source.",
            "evidence_files": ["scripts/capture_reports.py"],
        },
        "superseded_status_evidence": {"status": "unverified"},
    }

    excluded_pairs, problems = registry_parity._validated_non_field_schema_pairs([row], set())

    assert excluded_pairs == set()
    assert any("非字段 token" in problem for problem in problems)


def test_collector_output_container_requires_auditable_decision(monkeypatch):
    evidence_paths = {
        "docs/field_verification/collector_container.md",
        "scripts/capture_catalog.py",
    }
    monkeypatch.setattr(
        registry_parity,
        "_repo_file_exists",
        lambda path: path in evidence_paths,
    )
    row = {
        "source": "source-a",
        "code": "pool_rows",
        "status": "disproved",
        "status_resolution": "collector_output_container",
        "adjudication_evidence": {
            "decision": "disproved",
            "decision_note": "docs/field_verification/collector_container.md",
            "reason": "The path is a collector output list container, not a row field.",
            "evidence_files": [
                "docs/field_verification/collector_container.md",
                "scripts/capture_catalog.py",
            ],
        },
        "superseded_status_evidence": {"status": "unverified"},
    }

    pairs, problems = registry_parity._validated_non_field_schema_pairs([row], set())

    assert pairs == {("source-a", "pool_rows")}
    assert problems == []


def test_collector_output_container_in_baseline_stays_in_native_parity(monkeypatch):
    evidence_paths = {
        "docs/field_verification/collector_container.md",
        "scripts/capture_catalog.py",
    }
    monkeypatch.setattr(
        registry_parity,
        "_repo_file_exists",
        lambda path: path in evidence_paths,
    )
    row = {
        "source": "source-a",
        "code": "pool_rows",
        "status": "disproved",
        "status_resolution": "collector_output_container",
        "adjudication_evidence": {
            "decision": "disproved",
            "decision_note": "docs/field_verification/collector_container.md",
            "reason": "The path is a collector output list container, not a row field.",
            "evidence_files": [
                "docs/field_verification/collector_container.md",
                "scripts/capture_catalog.py",
            ],
        },
        "superseded_status_evidence": {"status": "unverified"},
    }

    excluded_pairs, problems = registry_parity._validated_non_field_schema_pairs(
        [row], {("source-a", "pool_rows")}
    )

    assert excluded_pairs == set()
    assert problems == []


def test_collector_output_container_rejects_missing_evidence(monkeypatch):
    monkeypatch.setattr(registry_parity, "_repo_file_exists", lambda _: False)
    row = {
        "source": "source-a",
        "code": "pool_rows",
        "status": "disproved",
        "status_resolution": "collector_output_container",
        "adjudication_evidence": {
            "decision": "disproved",
            "decision_note": "docs/field_verification/missing.md",
            "reason": "The path is a collector output list container.",
            "evidence_files": ["scripts/capture_catalog.py"],
        },
        "superseded_status_evidence": {"status": "unverified"},
    }

    pairs, problems = registry_parity._validated_non_field_schema_pairs([row], set())

    assert pairs == set()
    assert any("采集容器路径" in problem for problem in problems)


def test_collector_output_container_in_baseline_still_requires_evidence(monkeypatch):
    monkeypatch.setattr(registry_parity, "_repo_file_exists", lambda _: False)
    row = {
        "source": "source-a",
        "code": "pool_rows",
        "status": "disproved",
        "status_resolution": "collector_output_container",
        "adjudication_evidence": {
            "decision": "disproved",
            "decision_note": "docs/field_verification/missing.md",
            "reason": "The path is a collector output list container.",
            "evidence_files": ["scripts/capture_catalog.py"],
        },
        "superseded_status_evidence": {"status": "unverified"},
    }

    excluded_pairs, problems = registry_parity._validated_non_field_schema_pairs(
        [row], {("source-a", "pool_rows")}
    )

    assert excluded_pairs == set()
    assert any("采集容器路径" in problem for problem in problems)


def test_capture_output_classifications_require_evidence_and_leave_unknown_queue(monkeypatch):
    evidence_paths = {
        "docs/field_verification/capture_output_provenance.md",
        "scripts/capture_field_probe.py",
    }
    monkeypatch.setattr(
        registry_parity,
        "_repo_file_exists",
        lambda path: path in evidence_paths,
    )
    for resolution in (
        "project_derived_capture_output",
        "mixed_source_capture_passthrough",
    ):
        row = {
            "source": "source-a",
            "code": f"field-{resolution}",
            "status": "disproved",
            "status_resolution": resolution,
            "adjudication_evidence": {
                "decision": "disproved",
                "decision_note": "docs/field_verification/capture_output_provenance.md",
                "reason": "The exact source path is a project-derived or mixed-source capture output.",
                "evidence_files": [
                    "docs/field_verification/capture_output_provenance.md",
                    "scripts/capture_field_probe.py",
                ],
            },
            "superseded_status_evidence": {"status": "unverified"},
        }
        excluded_pairs, problems = registry_parity._validated_non_field_schema_pairs([row], set())
        assert excluded_pairs == {("source-a", row["code"])}
        assert problems == []


def test_capture_output_classifications_in_baseline_still_require_evidence(monkeypatch):
    monkeypatch.setattr(registry_parity, "_repo_file_exists", lambda _: False)
    for resolution in (
        "project_derived_capture_output",
        "mixed_source_capture_passthrough",
    ):
        row = {
            "source": "source-a",
            "code": "historical-field",
            "status": "disproved",
            "status_resolution": resolution,
            "adjudication_evidence": {
                "decision": "disproved",
                "decision_note": "docs/field_verification/missing.md",
                "reason": "The source path is not a native provider field.",
                "evidence_files": ["scripts/capture_field_probe.py"],
            },
            "superseded_status_evidence": {"status": "unverified"},
        }
        excluded_pairs, problems = registry_parity._validated_non_field_schema_pairs(
            [row], {("source-a", "historical-field")}
        )
        assert excluded_pairs == set()
        assert any("证据文件" in problem for problem in problems)


def test_native_parity_remains_strict_without_accepted_debt():
    expected = {("source-a", "field-a"), ("source-b", "field-b")}
    actual = {("source-b", "field-b")}

    missing, extra, problems, warnings = registry_parity._native_pair_problems(expected, actual)

    assert missing == {("source-a", "field-a")}
    assert extra == set()
    assert any("registry 缺 1" in problem for problem in problems)
    assert warnings == []


def test_native_parity_accepts_declared_missing_pairs():
    expected = {("source-a", "field-a"), ("source-b", "field-b")}
    actual = {("source-b", "field-b")}
    accepted = {("source-a", "field-a")}

    missing, extra, problems, warnings = registry_parity._native_pair_problems(
        expected, actual, accepted
    )

    assert missing == accepted
    assert extra == set()
    assert problems == []
    assert warnings == []


def test_native_parity_allows_a_shrinking_accepted_delta_with_warning():
    expected = {("source-a", "field-a"), ("source-b", "field-b")}
    actual = expected
    accepted = {("source-a", "field-a"), ("source-b", "field-b")}

    missing, extra, problems, warnings = registry_parity._native_pair_problems(
        expected, actual, accepted
    )

    assert missing == set()
    assert extra == set()
    assert problems == []
    assert any("已补齐" in warning for warning in warnings)


def test_native_parity_rejects_an_unlisted_new_missing_pair():
    expected = {
        ("source-a", "field-a"),
        ("source-b", "field-b"),
        ("source-c", "field-c"),
    }
    actual = {("source-b", "field-b")}
    accepted = {("source-a", "field-a")}

    _, _, problems, _ = registry_parity._native_pair_problems(expected, actual, accepted)

    assert any("未登记的新缺失配对" in problem for problem in problems)


def test_native_parity_warns_when_resolved_debt_remains_in_manifest():
    expected = {("source-a", "field-a"), ("source-b", "field-b")}
    actual = expected
    accepted = {("source-a", "field-a")}

    _, _, problems, warnings = registry_parity._native_pair_problems(expected, actual, accepted)

    assert problems == []
    assert any("已补齐" in warning for warning in warnings)


def test_native_parity_rejects_a_manifest_pair_removed_from_the_baseline():
    expected = {("source-b", "field-b")}
    actual = expected
    accepted = {("source-a", "field-a")}

    _, _, problems, _ = registry_parity._native_pair_problems(expected, actual, accepted)

    assert any("不再属于基线" in problem for problem in problems)


def test_native_parity_never_accepts_extra_registry_pairs():
    expected = {("source-a", "field-a"), ("source-b", "field-b")}
    actual = {("source-b", "field-b"), ("source-c", "field-c")}
    accepted = {("source-a", "field-a")}

    _, extra, problems, _ = registry_parity._native_pair_problems(expected, actual, accepted)

    assert extra == {("source-c", "field-c")}
    assert any("registry 多出" in problem for problem in problems)


def test_accepted_debt_manifest_rejects_duplicate_pairs():
    manifest = {
        "schema_version": 1,
        "debt_id": "DEBT-020",
        "reason": "pending cross-check",
        "review_trigger": "cross-check complete",
        "accepted_missing_pairs": [
            {"source": "source-a", "code": "field-a"},
            {"source": "source-a", "code": "field-a"},
        ],
    }

    pairs, problems = registry_parity._validate_accepted_debt_manifest(manifest)

    assert pairs is None
    assert any("重复配对" in problem for problem in problems)


def test_scope_manifest_accepts_archive_only_and_captured_context_entries():
    manifest = {
        "schema_version": 1,
        "purpose": "Test source-scope distinctions.",
        "entries": [
            {
                "source": "source-a",
                "code": "archived-field",
                "disposition": "archive_only",
                "reason": "Archived protocol is outside runtime scope.",
                "evidence_files": ["docs/example.md"],
                "capture_path": None,
            },
            {
                "source": "source-b",
                "code": "context-tags",
                "disposition": "captured_context",
                "reason": "Kept in raw context but excluded from cracking registry.",
                "evidence_files": ["docs/example.md"],
                "capture_path": "raw.json:market.items[*].tags",
            },
        ],
    }

    entries, problems = registry_parity._validate_scope_manifest(manifest)

    assert problems == []
    assert entries is not None
    assert set(entries) == {("source-a", "archived-field"), ("source-b", "context-tags")}


def test_scope_manifest_rejects_duplicate_pairs_and_invalid_runtime_contract():
    entry = {
        "source": "source-a",
        "code": "field-a",
        "disposition": "archive_only",
        "reason": "Explicitly archival.",
        "evidence_files": ["docs/example.md"],
        "capture_path": None,
    }
    manifest = {
        "schema_version": 1,
        "purpose": "Test duplicate checking.",
        "entries": [entry, dict(entry)],
    }

    entries, problems = registry_parity._validate_scope_manifest(manifest)

    assert entries is None
    assert any("重复配对" in problem for problem in problems)

    invalid_context = dict(entry, disposition="captured_context")
    entries, problems = registry_parity._validate_scope_manifest(
        {"schema_version": 1, "purpose": "Test path requirement.", "entries": [invalid_context]}
    )

    assert entries is None
    assert any("必须声明 capture_path" in problem for problem in problems)


def test_baseline_e3_addendum_can_supply_a_matrix_projection(monkeypatch):
    source = "TDX(双命名源)"
    code = "rise_speed"
    record = {
        "source": source,
        "code": code,
        "canonical": "rise_speed",
        "meaning": "涨速百分比指标",
        "unit": "%",
        "status": "verified",
    }
    declaration = {
        "source": source,
        "code": code,
        "canonical": "rise_speed",
        "meaning": "涨速百分比指标",
        "unit": "%",
        "evidence_level": "E3",
        "evidence_file": "docs/field_verification/example.md",
        "matrix_field": "rise_speed",
        "matrix_source": source,
    }
    monkeypatch.setattr(registry_parity, "_repo_file_exists", lambda _path: True)

    pairs, matrix, problems = registry_parity._validated_addenda(
        {"sources": [{"name": source}], "source_field_addenda": [declaration]},
        [record],
        {(source, code)},
    )

    assert problems == []
    assert pairs == set()
    assert matrix == {"rise_speed": {source}}


def test_manual_adjudication_addendum_projects_baseline_and_declares_new_path(monkeypatch):
    source = "TDX(双命名源)"
    row = {
        "source": source,
        "code": "guding_zichan",
        "canonical": "gudingzichan",
        "status": "verified",
        "status_resolution": "manual_collision_adjudication",
    }
    monkeypatch.setattr(registry_parity, "_validate_adjudicated_row", lambda *_args: True)

    pairs, matrix, problems = registry_parity._validated_adjudication_addenda(
        {}, [row], {(source, "guding_zichan")}, set()
    )

    assert problems == []
    assert pairs == set()
    assert matrix == {"gudingzichan": {source}}

    new_row = dict(row, code="new_native_path", canonical="new_canonical")
    pairs, matrix, problems = registry_parity._validated_adjudication_addenda(
        {}, [new_row], set(), set()
    )

    assert problems == []
    assert pairs == {(source, "new_native_path")}
    assert matrix == {"new_canonical": {source}}


def test_legacy_field_semantics_decision_validates_exact_paths_and_report_hash(tmp_path):
    report_relative = "20261106/report.json.gz"
    report_path = tmp_path / report_relative
    report_path.parent.mkdir(parents=True)
    report_bytes = b'{"schema_version":3,"candidate":"stored evidence"}'
    report_path.write_bytes(gzip.compress(report_bytes))
    report_digest = hashlib.sha256(report_bytes).hexdigest()
    assert registry_parity._read_report_text(report_path) == report_bytes.decode("utf-8")
    source = "TDX(双命名源)"
    code = "price"
    identity = f"{source}::{code}"
    runtime_path = "tdx.quote_raw.price"
    days = ["T:20261102", "T:20261103"]
    evidence = {
        "n_days": 2,
        "n_pairs_per_independent_anchor": 2,
        "overall_hit_per_independent_anchor": 1.0,
        "distinct_days": days,
        "candidate_ids": ["sina-candidate", "tencent-candidate"],
        "duplicate_candidate_ids": [],
        "evidence_sources": ["tdx", "sina", "tencent"],
        "tdx_source_date_status": "date_unconfirmed",
        "same_day_mapping_adjudicated": False,
    }
    supporting_pairs = [
        {"left": runtime_path, "right": "sina[3]"},
        {"left": runtime_path, "right": "tencent[3]"},
    ]
    adjudication = {
        "id": "legacy-price-decision",
        "status": "verified",
        "level": "E3",
        "reviewed_on": "2026-11-06",
        "report": report_relative,
        "candidate": {
            "left": runtime_path,
            "right": "sina[3]",
            "supporting_pairs": supporting_pairs,
        },
        "evidence": evidence,
        "external_evidence": ["https://example.com/tdx", "https://example.com/quote"],
    }
    plan = {
        "schema_version": 1,
        "review_date": "2026-11-06",
        "source": source,
        "scope": {"tdx_source_date_status": "date_unconfirmed"},
        "candidate_report": {"path": report_relative, "uncompressed_sha256": report_digest},
        "findings": [
            {
                "identity": identity,
                "runtime_path": runtime_path,
                "canonical": "price",
                "meaning": "现价",
                "unit": "元",
                "candidate_evidence": [
                    {
                        "candidate_id": "sina-candidate",
                        "left": runtime_path,
                        "right": "sina[3]",
                        "n_pairs": 2,
                        "n_days": 2,
                        "overall_hit": 1.0,
                        "distinct_days": days,
                        "anchor_basis": "independent_source",
                        "source_independence_confirmed": True,
                        "left_date_status": "date_unconfirmed",
                        "right_date_status": "source_date_confirmed",
                        "disposition": "accepted_for_adjudication",
                    },
                    {
                        "candidate_id": "tencent-candidate",
                        "left": runtime_path,
                        "right": "tencent[3]",
                        "n_pairs": 2,
                        "n_days": 2,
                        "overall_hit": 1.0,
                        "distinct_days": days,
                        "anchor_basis": "independent_source",
                        "source_independence_confirmed": True,
                        "left_date_status": "date_unconfirmed",
                        "right_date_status": "source_date_confirmed",
                        "disposition": "accepted_for_adjudication",
                    },
                ],
                "evidence_summary": {
                    "independent_anchor_sources": ["新浪(hq.sinajs)", "腾讯(qt.gtimg)"],
                    "each_source_pairs": 2,
                    "distinct_dates": 2,
                    "exact_pairs_per_anchor": 2,
                    "temporal_alignment": "date_unconfirmed",
                    "decision_scope": "source field semantics only; no cross-source mapping row",
                },
            }
        ],
        "public_documentation": [
            {"url": "https://example.com/tdx"},
            {"url": "https://example.com/quote"},
        ],
        "adjudication": {
            "source_semantics": "verified",
            "cross_source_same_day_mapping": "not_adjudicated",
            "mapping_rows_added": 0,
        },
    }
    row = {"canonical": "price", "meaning": "现价", "unit": "元"}
    problems = []

    assert registry_parity._validate_legacy_field_semantics_adjudication(
        (source, code),
        row,
        adjudication,
        "legacy-price-decision",
        report_relative,
        plan,
        tmp_path,
        problems,
    )
    assert problems == []

    plan["adjudication"]["mapping_rows_added"] = 1
    problems = []
    assert not registry_parity._validate_legacy_field_semantics_adjudication(
        (source, code),
        row,
        adjudication,
        "legacy-price-decision",
        report_relative,
        plan,
        tmp_path,
        problems,
    )
    assert any("越过日期/映射边界" in problem for problem in problems)


def test_repository_scope_manifest_contains_only_current_baseline_pairs():
    entries, problems = registry_parity._load_scope_manifest(registry_parity.SCOPE_MANIFEST)

    assert problems == []
    assert entries is not None
    expected = {
        ("同花顺-fuyao", "tags"),
        *{
            ("TDX(双命名源)", code)
            for code in {
                "decimal_point",
                "unknown_5",
                "unknown_6",
                "unknown_7",
                "unknown_8",
            }
        },
    }
    assert set(entries) == expected

    base = registry_parity.afc.registered_field_sets()
    baseline_pairs = {(source, code) for source, codes in base.items() for code in codes}
    assert set(entries) <= baseline_pairs

    with open(registry_parity.REGISTRY, encoding="utf-8") as handle:
        registry = registry_parity.json.load(handle)
    tdx_unknown2_records = [
        record
        for record in registry_parity.fra.source_field_records(registry)
        if record["source"] == "TDX(双命名源)" and record["code"] == "unknown_2"
    ]
    assert len(tdx_unknown2_records) == 1
    tdx_unknown2 = tdx_unknown2_records[0]
    assert tdx_unknown2["status"] == "verified"
    assert tdx_unknown2["status_resolution"] == "verified_by_source_contract"
    assert any(
        item.get("id") == "20261126-tdx-unknown-2-fallback-contract"
        and item.get("evidence_basis") == "authoritative_source_contract"
        for item in tdx_unknown2.get("adjudications", [])
    )
    current_pairs = {
        (record["source"], record["code"])
        for record in registry_parity.fra.source_field_records(registry)
    }
    assert set(entries).isdisjoint(current_pairs)
    assert entries[("同花顺-fuyao", "tags")]["disposition"] == "captured_context"
    assert entries[("同花顺-fuyao", "tags")]["capture_path"] == (
        "raw_fuyao.json:market.short_term_benchmark[*].tags"
    )
    captured_runtime = {
        pair for pair, entry in entries.items() if entry["disposition"] == "captured_runtime"
    }
    assert captured_runtime == expected - {("同花顺-fuyao", "tags")}
    for pair in captured_runtime:
        assert entries[pair]["capture_path"] == (f"raw_tdx.json:stocks.*.quote_raw.{pair[1]}")
        assert any(
            path.endswith("20261126_tdx_legacy_path_scope.md")
            for path in entries[pair]["evidence_files"]
        )
    assert not any(entry["disposition"] == "archive_only" for entry in entries.values())


def test_repository_parity_classifies_all_nonbaseline_paths(capsys):
    assert registry_parity.main([]) == 0

    output = capsys.readouterr().out
    # Counts change as current fields are adjudicated; main() verifies them
    # against the registry-derived baseline and projections.
    assert "parity[native]: registry-core(" in output
    assert "parity[unverified-candidates]: PASS " in output
    assert "parity[adjudicated-non-fields]: PASS " in output
    assert "parity[source-contract-adjudications]: PASS " in output
    assert "parity[adjudication-addenda]: PASS " in output
    assert "parity[capture-path-addenda]: PASS " in output
    assert "parity[field_matrix]: PASS" in output


def test_source_contract_adjudications_are_validated_and_counted_separately():
    registry = registry_parity.fra.load_registry()
    records = registry_parity.fra.source_field_records(registry)
    records_by_pair = {(row["source"], row["code"]): row for row in records}
    base = registry_parity.afc.registered_field_sets()
    base_pairs = {(source, code) for source, codes in base.items() for code in codes}
    e3_pairs, _, _ = registry_parity._validated_addenda(registry, records, base_pairs)
    contract_pairs, _, _ = registry_parity._validated_contract_addenda(
        registry, records, base_pairs
    )
    observation_pairs, _, _ = registry_parity._validated_observation_addenda(
        registry, records, base_pairs
    )
    declared_pairs = e3_pairs | contract_pairs | observation_pairs

    pairs, matrix, matrix_removals, problems = (
        registry_parity._validated_source_contract_adjudications(
            registry, records, base_pairs, declared_pairs
        )
    )

    assert problems == []
    # Includes existing ELTDX paths, four new limit_ladder outputs, Eastmoney
    # IPO par value, issue shares, TOTAL_ISSUE_NUM alias, fundraising total, MAIN_BUSINESS, issue price,
    # AVERAGE_PRICE return basis, ISSUE_WAY_EXPLAIN, planned fundraising target,
    # event dates, quoted prices,
    # first-day/subscription and semantic fields, plus convertible-bond quote/issue/approval-year/execution
    # fields, plus separate Sina research-list, SSE ETF and
    # CCTV News Broadcast, SZSE ETF scale date, SSE/SZSE ETF shares paths,
    # and Fuyao's distinct auction/open price response fields; zhuying_shouru
    # uses an empirical correction. CLS telegraph level retains its original
    # contract adjudication in history, while its current metadata state is the
    # separately validated empirical addendum. The latest TDX batch adds 16
    # FinanceInfo alias contracts, ten official TQ field contracts plus the
    # ErrorId sample-key decision, and eight API-scoped Date contracts. This
    # count is the validator's active source-contract projection. The
    # CNINFO announcement date/title plus ID/attachment paths add four entries.
    # The 2026-11-26 ELTDX realtime_rank batches add five state/time/amount paths
    # and three scaled raw metric paths from CategoryQuoteRecord. The same-day
    # quote and Kline audits add price_delta_raw and volume_raw contracts.
    # The active projection counts only additions outside the historical
    # baseline. Contract actions on baseline rows are still validated below,
    # but are not counted as addenda.
    # Includes the 2026-11-26 SZSE ETF investment-category contract.
    # The 2026-11-27 SSE e-interaction source-contract review adds the asker,
    # question, and company-answer text paths.
    # The 2026-12-13 Eastmoney event_dc reviews add 21 IPO/convertible-bond
    # paths, then 5 and 27 convertible-bond details, plus 37 IPO fields in
    # round 180.
    # The 2026-11-27 ELTDX metadata review adds category and sort_by; rank is
    # already included in the historical baseline.
    # The ELTDX CategoryQuoteRecord raw-metadata review adds five paths.
    # The 2026-11-28 volume-path review adds three exact QuoteLevel/TradeTick paths.
    # The 2026-11-28 ELTDX realtime-rank review adds CategoryQuoteRecord.tail_raw.
    # The ELTDX market-stat review adds the exact KlineSeries.raw_payload path.
    # The 2026-12-04 plate-cell date decision registers one exact adapter output path.
    # The 2026-12-06 ELTDX F10 source-contract review adds 13 exact response/news paths.
    # The 2026-12-06 F10 request/news review adds five exact paths.
    # The 2026-12-08 CNInfo contract review verifies the announcement type-name path.
    # The 2026-12-11 CLS sector-route review adds nine exact paths beyond the baseline.
    # Rounds 181-183 add three IPO classification paths and one market-qualified identity path.
    assert len(pairs) == 399
    assert ("东财-event_dc(IPO发行记录)", "ipo_calendar[].CONTINUOUS_1WORD_PX") in pairs
    assert matrix_removals["catalyst"] == {"财联社"}
    assert {
        ("TDX-eltdx(适配层)", "quote_snapshot.buy_levels[].volume"),
        ("TDX-eltdx(适配层)", "quote_snapshot.sell_levels[].volume"),
        ("TDX-eltdx(适配层)", "TradeTick.volume"),
    } <= pairs
    assert {
        ("沪深交易所", code)
        for code in (
            "sse_e_interaction[].asker",
            "sse_e_interaction[].question",
            "sse_e_interaction[].answer",
        )
    } <= pairs
    assert ("TDX-eltdx(适配层)", "volume_raw") in pairs
    assert {
        code
        for source, code in pairs
        if source == "同花顺-fuyao" and code.startswith("auction_final.")
    } == {
        "auction_final.auction_pct",
        "auction_final.auction_price",
        "auction_final.open_price",
        "auction_final.last_price",
        "auction_final.pre_close_price",
        "auction_final.auction_amount",
        "auction_final.auction_volume",
        "auction_final.auction_unmatched",
        "auction_final.auction_turnover_pct",
        "auction_final.auction_yesterday_ratio_pct",
        "auction_final.auction_volume_ratio",
        "auction_final.float_market_cap",
    }
    cls_level = records_by_pair[("财联社(cls)", "level")]
    assert cls_level["status"] == "verified"
    assert cls_level["status_resolution"] == "verified_by_empirical_addendum"
    assert cls_level["canonical"] == "cls_telegraph_display_level_code"
    assert cls_level["unit"] == "代码"
    assert any(
        item.get("id") == "20261121-cls-telegraph-level-display-code"
        for item in cls_level["adjudications"]
    )
    assert registry["field_matrix"]["cls_telegraph_display_level_code"] == ["财联社(cls)"]
    reports_level = records_by_pair[("reports", "level")]
    assert reports_level["status"] == "disproved"
    assert reports_level["status_resolution"] == "not_field_schema_token"
    assert reports_level["canonical"] == ""
    assert reports_level["meaning"] == ""
    assert reports_level["unit"] == ""
    assert "财联社(cls)" not in registry["field_matrix"].get("level", [])
    issue_way_explanation = records_by_pair[
        ("东财-event_dc(IPO发行记录)", "ipo_calendar[].ISSUE_WAY_EXPLAIN")
    ]
    assert issue_way_explanation["status"] == "verified"
    assert issue_way_explanation["status_resolution"] == "verified_by_source_contract"
    assert issue_way_explanation["canonical"] == "ipo_issue_way_explanation"
    assert matrix["ipo_issue_way_explanation"] == {"东财-event_dc(IPO发行记录)"}
    ipo_total_raise_funds = records_by_pair[
        ("东财-event_dc(IPO发行记录)", "ipo_calendar[].TOTAL_RAISE_FUNDS")
    ]
    assert ipo_total_raise_funds["status"] == "verified"
    assert ipo_total_raise_funds["status_resolution"] == "verified_by_source_contract"
    assert ipo_total_raise_funds["canonical"] == "ipo_actual_fundraising_total_yi_cny"
    ipo_predict_raise_funds = records_by_pair[
        ("东财-event_dc(IPO发行记录)", "ipo_calendar[].PREDICT_RAISE_FUNDS")
    ]
    assert ipo_predict_raise_funds["status"] == "verified"
    assert ipo_predict_raise_funds["status_resolution"] == "verified_by_source_contract"
    assert ipo_predict_raise_funds["canonical"] == "ipo_planned_fundraising_target_yi_cny"
    assert ipo_predict_raise_funds["unit"] == "亿元"
    assert matrix["ipo_planned_fundraising_target_yi_cny"] == {"东财-event_dc(IPO发行记录)"}
    assert ipo_total_raise_funds["unit"] == "亿元"
    assert matrix["ipo_actual_fundraising_total_yi_cny"] == {"东财-event_dc(IPO发行记录)"}
    assert any(
        item.get("id") == "20261121-eventdc-ipo-total-raise-funds"
        for item in ipo_total_raise_funds["adjudications"]
    )
    ipo_main_business = records_by_pair[
        ("东财-event_dc(IPO发行记录)", "ipo_calendar[].MAIN_BUSINESS")
    ]
    assert ipo_main_business["status"] == "verified"
    assert ipo_main_business["status_resolution"] == "verified_by_source_contract"
    assert ipo_main_business["canonical"] == "ipo_record_main_business_description"
    assert matrix["ipo_record_main_business_description"] == {"东财-event_dc(IPO发行记录)"}
    auction_price = records_by_pair[("同花顺-fuyao", "auction_final.auction_price")]
    auction_open_price = records_by_pair[("同花顺-fuyao", "auction_final.open_price")]
    assert auction_price["status"] == "verified"
    assert auction_price["status_resolution"] == "verified_by_source_contract"
    assert auction_price["meaning"] == "竞价价格。"
    assert auction_open_price["status"] == "verified"
    assert auction_open_price["status_resolution"] == "verified_by_source_contract"
    assert auction_open_price["meaning"] == "开盘价。"
    assert matrix["auction_final.auction_price"] == {"同花顺-fuyao"}
    assert matrix["auction_final.open_price"] == {"同花顺-fuyao"}

    retired_auction_price = records_by_pair[("同花顺-fuyao", "auction.auction_price")]
    assert retired_auction_price["status"] == "disproved"
    assert retired_auction_price["status_resolution"] == "retired_legacy_path"
    assert retired_auction_price["canonical"] == "auction_final.auction_price"
    assert not any(
        mapping.get("to") == {"source": "fuyao", "code": "auction_price"}
        and (
            mapping.get("from", {}).get("source"),
            mapping.get("from", {}).get("code"),
        )
        in {
            ("sina", "[1]"),
            ("tencent", "[5]"),
            ("ulist239", "f17"),
            ("push2_full", "f46"),
            ("push2", "f46"),
        }
        for mapping in registry["mappings"]
    )
    assert ("东财-event_dc(IPO发行记录)", "ipo_calendar[].PAR_VALUE") in pairs
    assert matrix["ipo_record_par_value"] == {"东财-event_dc(IPO发行记录)"}
    assert ("东财-event_dc(IPO发行记录)", "ipo_calendar[].APPLY_DATE") in pairs
    assert matrix["ipo_record_subscription_date"] == {"东财-event_dc(IPO发行记录)"}
    assert ("东财-event_dc(IPO发行记录)", "ipo_calendar[].LISTING_DATE") in pairs
    assert matrix["ipo_record_listing_date"] == {"东财-event_dc(IPO发行记录)"}
    assert ("东财-event_dc(IPO发行记录)", "ipo_calendar[].ISSUE_NUM") in pairs
    assert matrix["ipo_total_issue_shares_wan"] == {"东财-event_dc(IPO发行记录)"}
    assert ("东财-event_dc(IPO发行记录)", "ipo_calendar[].ISSUE_PRICE") in pairs
    assert matrix["ipo_issue_price_per_share"] == {"东财-event_dc(IPO发行记录)"}
    assert ("东财-event_dc(IPO发行记录)", "ipo_calendar[].LATELY_PRICE") in pairs
    assert matrix["ipo_record_latest_price"] == {"东财-event_dc(IPO发行记录)"}
    assert ("东财-event_dc(IPO发行记录)", "ipo_calendar[].CLOSE_PRICE") in pairs
    assert matrix["ipo_record_first_day_close_price"] == {"东财-event_dc(IPO发行记录)"}
    for code, canonical in (
        ("ipo_calendar[].AFTER_ISSUE_PE", "ipo_record_after_issue_pe"),
        ("ipo_calendar[].INDUSTRY_PE_NEW", "ipo_record_industry_pe"),
        ("ipo_calendar[].TOTAL_CHANGE", "ipo_record_total_gain_pct"),
        ("ipo_calendar[].PROFIT", "ipo_record_per_sign_profit_yuan"),
    ):
        assert ("东财-event_dc(IPO发行记录)", code) in pairs
        assert matrix[canonical] == {"东财-event_dc(IPO发行记录)"}
    convertible_source = "东财-event_dc(可转债列表)"
    convertible_decisions = {
        "convertible_bonds[].BOND_START_DATE": "20261120-eventdc-convertible-lottery-number-date",
        "convertible_bonds[].SECURITY_START_DATE": "20261120-eventdc-convertible-equity-registration-date",
        "convertible_bonds[].RATING": "20261120-eventdc-convertible-credit-rating",
        "convertible_bonds[].ONLINE_GENERAL_AAU": "20261120-eventdc-convertible-online-subscription-limit",
        "convertible_bonds[].ONLINE_GENERAL_LWR": "20261120-eventdc-convertible-online-lottery-win-rate",
        "convertible_bonds[].FIRST_PROFIT": "20261120-eventdc-convertible-profit-per-lot",
        "convertible_bonds[].FIRST_PER_PREPLACING": "20261120-eventdc-convertible-priority-placement-per-share",
        "convertible_bonds[].SECURITY_CODE": "20261213-eventdc-cb-security-code",
        "convertible_bonds[].SECURITY_NAME_ABBR": "20261213-eventdc-cb-bond-short-name",
        "convertible_bonds[].PUBLIC_START_DATE": "20261213-eventdc-cb-subscription-date",
        "convertible_bonds[].CORRECODE": "20261213-eventdc-cb-subscription-code",
        "convertible_bonds[].LISTING_DATE": "20261213-eventdc-cb-listing-date",
        "convertible_bonds[].CORRECODEO": "20261213-eventdc-cb-original-holder-placement-code",
        "convertible_bonds[].CORRECODE_NAME_ABBR": "20261213-eventdc-cb-subscription-short-name",
        "convertible_bonds[].CORRECODE_NAME_ABBRO": "20261213-eventdc-cb-original-holder-placement-short-name",
        "convertible_bonds[].CEASE_DATE": "20261213-eventdc-cb-interest-cease-date",
        "convertible_bonds[].EXPIRE_DATE": "20261213-eventdc-cb-maturity-date",
        "convertible_bonds[].TRANSFER_START_DATE": "20261213-eventdc-cb-conversion-start-date",
        "convertible_bonds[].TRANSFER_END_DATE": "20261213-eventdc-cb-conversion-end-date",
        "convertible_bonds[].VALUE_DATE": "20261213-eventdc-cb-issue-interest-start-date",
        "convertible_bonds[].INTEREST_RATE_EXPLAIN": "20261213-eventdc-cb-coupon-rate-schedule",
        "convertible_bonds[].ISSUE_OBJECT": "20261213-eventdc-cb-issue-investor-eligibility",
        "convertible_bonds[].ISSUE_PRICE": "20261213-eventdc-cb-issue-price",
        "convertible_bonds[].IS_REDEEM": "20261213-eventdc-cb-redemption-clause-presence-flag",
        "convertible_bonds[].IS_SELLBACK": "20261213-eventdc-cb-resale-clause-presence-flag",
        "convertible_bonds[].NOTICE_DATE_HS": "20261213-eventdc-cb-latest-resale-notice-date",
        "convertible_bonds[].PARAM_NAME": "20261213-eventdc-cb-issue-distribution-method",
        "convertible_bonds[].PARTY_NAME": "20261213-eventdc-cb-rating-agency-name",
        "convertible_bonds[].PAR_VALUE": "20261213-eventdc-cb-face-value",
        "convertible_bonds[].PAY_INTEREST_DAY": "20261213-eventdc-cb-annual-coupon-payment-month-day",
        "convertible_bonds[].PUBLIC_START_DATE_HOURS": "20261213-eventdc-cb-subscription-cutoff-datetime",
        "convertible_bonds[].REDEEM_CLAUSE": "20261213-eventdc-cb-redemption-clause-text",
        "convertible_bonds[].REMARK": "20261213-eventdc-cb-issue-remark",
        "convertible_bonds[].RESALE_CLAUSE": "20261213-eventdc-cb-resale-clause-text",
        "convertible_bonds[].SECUCODE": "20261213-eventdc-cb-security-code-with-exchange-suffix",
        "convertible_bonds[].TRADE_MARKET": "20261213-eventdc-cb-trade-market-code",
        "convertible_bonds[].CASHFLOW_DATE": "20261213-eventdc-cb-next-coupon-payment-date",
        "convertible_bonds[].IB_START_DATE": "20261213-eventdc-cb-current-accrual-period-start-date",
        "convertible_bonds[].IB_END_DATE": "20261213-eventdc-cb-current-accrual-period-end-date",
    }
    for code, decision_id in convertible_decisions.items():
        row = records_by_pair[(convertible_source, code)]
        assert row["status"] == "verified"
        assert row["status_resolution"] == "verified_by_source_contract"
        assert row["status_evidence"]["source_contract_adjudication_ids"] == [decision_id]
    sina_research_row = records_by_pair[("新浪(研报列表)", "date")]
    assert sina_research_row["status"] == "verified"
    assert sina_research_row["status_resolution"] == "verified_by_source_contract"
    assert sina_research_row["canonical"] == "sina_research_report_publication_date"
    assert sina_research_row["status_evidence"]["source_contract_adjudication_ids"] == [
        "20261120-sina-research-report-publication-date"
    ]
    assert matrix["sina_research_report_publication_date"] == {"新浪(研报列表)"}
    sse_etf_date = records_by_pair[("沪深交易所", "etf_sh.date")]
    assert sse_etf_date["status"] == "verified"
    assert sse_etf_date["status_resolution"] == "verified_by_source_contract"
    assert sse_etf_date["canonical"] == "sse_etf_scale_statistics_date"
    assert sse_etf_date["status_evidence"]["source_contract_adjudication_ids"] == [
        "20261120-sse-etf-scale-statistics-date"
    ]
    assert matrix["sse_etf_scale_statistics_date"] == {"沪深交易所"}
    szse_etf_date = records_by_pair[("沪深交易所", "etf_sz.date")]
    assert szse_etf_date["status"] == "verified"
    assert szse_etf_date["status_resolution"] == "verified_by_source_contract"
    assert szse_etf_date["canonical"] == "szse_etf_current_scale_measurement_date"
    assert szse_etf_date["status_evidence"]["source_contract_adjudication_ids"] == [
        "20261120-szse-etf-current-scale-measurement-date"
    ]
    assert matrix["szse_etf_current_scale_measurement_date"] == {"沪深交易所"}
    for code, canonical, decision_id in (
        (
            "etf_sh.shares_10k",
            "sse_etf_total_shares_10k",
            "20261121-sse-etf-total-shares",
        ),
        (
            "etf_sz.shares_10k",
            "szse_etf_current_scale_shares_10k",
            "20261121-szse-etf-current-scale-shares",
        ),
    ):
        row = records_by_pair[("沪深交易所", code)]
        assert row["status"] == "verified"
        assert row["status_resolution"] == "verified_by_source_contract"
        assert row["canonical"] == canonical
        assert row["unit"] == "万份"
        assert row["status_evidence"]["source_contract_adjudication_ids"] == [decision_id]
        assert matrix[canonical] == {"沪深交易所"}
    cctv_date = records_by_pair[("央视网(新闻联播)", "date")]
    assert cctv_date["status"] == "verified"
    assert cctv_date["status_resolution"] == "verified_by_source_contract"
    assert cctv_date["canonical"] == "cctv_news_broadcast_edition_date"
    assert cctv_date["status_evidence"]["source_contract_adjudication_ids"] == [
        "20261120-cctv-news-broadcast-edition-date"
    ]
    assert matrix["cctv_news_broadcast_edition_date"] == {"央视网(新闻联播)"}
    assert ("TDX(双命名源)", "Zgb") in pairs
    assert ("TDX(双命名源)", "Ltgb") in pairs
    bid2 = records_by_pair[("TDX(双命名源)", "bid2")]
    assert bid2["status_resolution"] == "verified_by_source_contract"
    assert bid2["status_evidence"]["source_contract_adjudication_ids"]
    assert ("TDX(双命名源)", "bid2") not in pairs
    assert ("同花顺-fuyao", "auction_final.auction_pct") in pairs
    assert matrix["auction_final.auction_pct"] == {"同花顺-fuyao"}
    assert ("同花顺-fuyao", "growth.total_assets_growth_ratio") in pairs
    assert ("同花顺-fuyao", "profitability.total_assets_net_ratio") in pairs
    assert ("同花顺-fuyao", "profitability.index_deduct_weighted_avg_roe") in pairs
    assert ("TDX-eltdx(适配层)", "limit_ladder.target_trade_date") in pairs
    assert ("TDX-eltdx(适配层)", "limit_ladder.previous_trade_date") in pairs
    assert ("TDX-eltdx(适配层)", "limit_ladder.stats_date") in pairs
    for code in (
        "limit_ladder.limit_board_text",
        "limit_ladder.limit_stat_days",
        "limit_ladder.limit_up_count_in_stat_days",
        "limit_ladder.prev2_seal_amount",
    ):
        assert ("TDX-eltdx(适配层)", code) in pairs
    for path in (
        "finance_batch[].gu_dong_ren_shu_raw_float",
        "finance_batch[].zhu_ying_shou_ru_raw_float",
        "finance_batch[].ying_ye_li_run_raw_float",
        "finance_batch[].zong_xian_jin_liu_raw_float",
    ):
        assert registry["field_matrix"][path] == ["TDX-eltdx"]
    for path in ("active1", "active2", "server_time_raw", "amount_raw", "open_amount_raw"):
        assert ("TDX-eltdx(适配层)", path) in pairs
        assert matrix[path] == {"TDX-eltdx(适配层)"}
        assert registry["field_matrix"][path] == ["TDX-eltdx"]
    assert matrix["growth.total_assets_growth_ratio"] == {"同花顺-fuyao"}
    assert matrix["profitability.total_assets_net_ratio"] == {"同花顺-fuyao"}

    kline_source = "TDX-eltdx(适配层)"
    kline_decision_ids = {
        "period_raw": "20261115-eltdx-kline-period-raw-source-contract",
        "period_param_raw": "20261115-eltdx-kline-period-param-raw-source-contract",
        "period_name": "20261115-eltdx-kline-period-name-source-contract",
        "start": "20261115-eltdx-kline-start-source-contract",
        "request_count": "20261115-eltdx-kline-request-count-source-contract",
        "adjust_mode_raw": "20261115-eltdx-kline-adjust-mode-raw-source-contract",
        "adjust_mode": "20261115-eltdx-kline-adjust-mode-source-contract",
        "anchor_date_raw": "20261115-eltdx-kline-anchor-date-raw-source-contract",
        "anchor_date": "20261115-eltdx-kline-anchor-date-source-contract",
    }
    records_by_pair = {(row["source"], row["code"]): row for row in records}
    ipo_source = "东财-event_dc(IPO发行记录)"
    ipo_decision_ids = {
        "ipo_calendar[].OPEN_PRICE": "20261120-eventdc-ipo-open-price",
        "ipo_calendar[].LD_OPEN_PREMIUM": "20261120-eventdc-ipo-ld-open-premium",
        "ipo_calendar[].LD_CLOSE_CHANGE": "20261120-eventdc-ipo-ld-close-change",
        "ipo_calendar[].TURNOVERRATE": "20261120-eventdc-ipo-turnoverrate",
        "ipo_calendar[].LD_HIGH_CHANG": "20261120-eventdc-ipo-ld-high-chang",
        "ipo_calendar[].LD_AVERAGE_PRICE": "20261120-eventdc-ipo-ld-average-price",
        "ipo_calendar[].OPEN_DATE": "20261120-eventdc-ipo-open-date",
        "ipo_calendar[].OPEN_AVERAGE_PRICE": "20261120-eventdc-ipo-open-average-price",
        "ipo_calendar[].CONTINUOUS_1WORD_NUM": "20261120-eventdc-ipo-continuous-1word-num",
        "ipo_calendar[].INFO_CODE": "20261120-eventdc-ipo-info-code",
        "ipo_calendar[].IS_REGISTRATION": "20261120-eventdc-ipo-is-registration",
        "ipo_calendar[].ONLINE_ISSUE_NUM": "20261120-eventdc-ipo-online-issue-num",
        "ipo_calendar[].TOP_APPLY_MARKETCAP": "20261120-eventdc-ipo-top-apply-marketcap",
        "ipo_calendar[].ONLINE_APPLY_UPPER": "20261120-eventdc-ipo-online-apply-upper",
        "ipo_calendar[].BALLOT_NUM_DATE": "20261120-eventdc-ipo-ballot-num-date",
        "ipo_calendar[].BALLOT_PAY_DATE": "20261120-eventdc-ipo-ballot-pay-date",
        "ipo_calendar[].ONLINE_ISSUE_LWR": "20261120-eventdc-ipo-online-issue-lwr",
        "ipo_calendar[].INITIAL_MULTIPLE": "20261120-eventdc-ipo-initial-multiple",
        "ipo_calendar[].OFFLINE_EP_OBJECT": "20261120-eventdc-ipo-offline-ep-object",
        "ipo_calendar[].AFTER_ISSUE_PE": "20261120-eventdc-ipo-after-issue-pe",
        "ipo_calendar[].INDUSTRY_PE_NEW": "20261120-eventdc-ipo-industry-pe-new",
        "ipo_calendar[].TOTAL_CHANGE": "20261120-eventdc-ipo-total-change",
        "ipo_calendar[].PROFIT": "20261120-eventdc-ipo-profit",
    }
    for code, decision_id in ipo_decision_ids.items():
        row = records_by_pair[(ipo_source, code)]
        assert row["status"] == "verified"
        assert row["status_resolution"] == "verified_by_source_contract"
        assert row["status_evidence"]["source_contract_adjudication_ids"] == [decision_id]

    trade_tick_source = "TDX-eltdx(适配层)"
    trade_tick_decision_ids = {
        "index": "eltdx-trade-tick-index-20261116",
        "time_minutes": "eltdx-trade-tick-time-minutes-20261116",
        "time_label": "eltdx-trade-tick-time-label-20261116",
    }
    for code, decision_id in trade_tick_decision_ids.items():
        row = records_by_pair[(trade_tick_source, code)]
        assert row["status"] == "verified"
        assert row["status_resolution"] == "verified_by_source_contract"
        assert row["status_evidence"]["source_contract_adjudication_ids"] == [decision_id]

    for code, decision_id in kline_decision_ids.items():
        row = records_by_pair[(kline_source, code)]
        assert row["status"] == "verified"
        assert row["status_resolution"] == "verified_by_source_contract"
        assert row["status_evidence"]["source_contract_adjudication_ids"] == [decision_id]

    assert (kline_source, "anchor_date") in pairs
    assert (kline_source, "anchor_date_raw") in pairs
    assert matrix["profitability.index_deduct_weighted_avg_roe"] == {"同花顺-fuyao"}
    for path in (
        "solvency.current_ratio",
        "solvency.quick_ratio",
        "solvency.cash_ratio",
        "solvency.earned_interest_multiple",
        "operation.long_term_debt_equity_ratio",
        "operation.total_assets_turnover_ratio",
        "operation.inventory_turnover_ratio",
        "operation.current_assets_turnover_ratio",
        "operation.receive_account_turnover_ratio",
        "cash-flow.cash_operating_index",
        "cash-flow.operating_cash_flow_net_divide_income",
        "cash-flow.net_profit_cash_content",
        "cash-flow.cash_meet_invest_ratio",
    ):
        assert ("同花顺-fuyao", path) in pairs
        assert matrix[path] == {"同花顺-fuyao"}
    assert "finance_batch[].fa_qi_ren_fa_ren_gu_raw_float" not in matrix
    assert "finance_batch[].fa_ren_gu_raw_float" not in matrix


def test_fuyao_leaf_path_followup_retires_only_unqualified_identities():
    registry = registry_parity.fra.load_registry()
    records = {
        (row["source"], row["code"]): row
        for row in registry_parity.fra.source_field_records(registry)
    }
    retired_paths = {
        "auction_pct": "auction_final.auction_pct",
        "pb_mrq": "valuation.pb_mrq",
        "pcf_ttm": "valuation.pcf_ttm",
        "price_change": "snapshot.price_change",
        "price_change_ratio_pct": "snapshot.price_change_ratio_pct",
        "ps_ttm": "valuation.ps_ttm",
        "turnover": "snapshot.turnover",
        "volume": "snapshot.volume",
    }

    target = records[("同花顺-fuyao", "auction_final.auction_pct")]
    assert target["status"] == "verified"
    assert target["status_resolution"] == "verified_by_source_contract"
    assert target["unit"] == "%"

    for legacy_path, full_path in retired_paths.items():
        record = records[("同花顺-fuyao", legacy_path)]
        assert record["status"] == "disproved"
        assert record["status_resolution"] == "retired_legacy_path"
        assert record["canonical"] == full_path
        assert isinstance(record.get("superseded_status_evidence"), dict)
        assert record["adjudication_evidence"]["decision"] == "disproved"


def test_ftshare_empirical_observation_is_not_required_to_have_official_contract_addendum():
    registry = registry_parity.fra.load_registry()
    records = registry_parity.fra.source_field_records(registry)
    base = registry_parity.afc.registered_field_sets()
    base_pairs = {(source, code) for source, codes in base.items() for code in codes}

    contract_pairs, _, contract_problems = registry_parity._validated_contract_addenda(
        registry, records, base_pairs
    )
    observation_pairs, _, observation_problems = registry_parity._validated_observation_addenda(
        registry, records, base_pairs
    )

    pair = ("FTShare REST", "symbol_id")
    assert contract_problems == []
    assert observation_problems == []
    assert pair not in contract_pairs
    assert pair in observation_pairs

    missing_official_contract = copy.deepcopy(registry)
    missing_official_contract["source_contract_addenda"] = [
        item
        for item in missing_official_contract["source_contract_addenda"]
        if (item["source"], item["code"]) != ("FTShare REST", "symbol")
    ]
    _, _, contract_problems = registry_parity._validated_contract_addenda(
        missing_official_contract,
        registry_parity.fra.source_field_records(missing_official_contract),
        base_pairs,
    )
    assert any("FTShare REST::symbol 缺少官方契约补录" in problem for problem in contract_problems)

    tampered = copy.deepcopy(registry)
    row = next(
        field for field in tampered["source_fields"] if (field["source"], field["code"]) == pair
    )
    row["status_evidence"]["evidence_level"] = "E2"
    row["status_evidence"]["adjudication_ids"] = None
    _, _, tampered_problems = registry_parity._validated_observation_addenda(
        tampered, registry_parity.fra.source_field_records(tampered), base_pairs
    )
    assert any("单次观测字段不能标记为已验证" in problem for problem in tampered_problems)


def test_source_contract_parity_rejects_registry_adjudication_tampering():
    registry = copy.deepcopy(registry_parity.fra.load_registry())
    records = registry_parity.fra.source_field_records(registry)
    target = next(
        row for row in records if row["source"] == "TDX(双命名源)" and row["code"] == "bid2"
    )
    target["adjudications"][0]["rationale"] = "tampered"

    _, _, _, problems = registry_parity._validated_source_contract_adjudications(
        registry, registry_parity.fra.source_field_records(registry), set(), set()
    )

    assert any("注册表定案记录与决策文件不一致" in problem for problem in problems)


def test_adjudication_plan_validates_target_source_and_allows_runtime_alias_paths():
    pair = ("开盘啦(kpl_limit_up_detail)", "zt_time")
    target = {"source": pair[0], "code": pair[1]}
    candidate = {"left": "kpl.raw_columns.col_04", "right": "kph.limit_time"}
    adjudication = {
        "id": "review-1",
        "candidate": candidate,
        "reviewed_on": "2026-10-23",
        "target": target,
    }
    plan = {
        "report": "20261023/20261023_collision_report.json",
        "reviewed_on": "2026-10-23",
        "decisions": [
            {
                "id": "review-1",
                "action": "verify",
                "candidate": candidate,
                "target": target,
            }
        ],
    }
    problems = []

    matched = registry_parity._match_adjudication_plan(
        pair,
        adjudication,
        "review-1",
        "20261023/20261023_collision_report.json",
        plan,
        problems,
    )

    assert matched == candidate
    assert problems == []


def test_adjudication_plan_rejects_candidate_from_a_different_source():
    pair = ("另一来源", "[11]")
    candidate = {"left": "sina.[11]", "right": "tdx.quote_raw.bid1"}
    adjudication = {
        "id": "review-2",
        "candidate": candidate,
        "reviewed_on": "2026-10-23",
    }
    plan = {
        "report": "20261023/report.json",
        "reviewed_on": "2026-10-23",
        "decisions": [
            {
                "id": "review-2",
                "action": "verify",
                "candidate": candidate,
                "target": {"source": "新浪(hq.sinajs)", "code": "[11]"},
            }
        ],
    }
    problems = []

    matched = registry_parity._match_adjudication_plan(
        pair, adjudication, "review-2", "20261023/report.json", plan, problems
    )

    assert matched is None
    assert any("目标身份" in problem for problem in problems)


def test_adjudication_validation_uses_persisted_decision_without_local_full_report(
    tmp_path: Path,
):
    pair = ("TDX(双命名源)", "amount")
    decision_id = "review-with-local-report"
    report = "20261023/20261023_collision_report.json"
    candidate = {"left": "tdx.quote_raw.amount", "right": "fuyao.snapshot.turnover"}
    target = {"source": pair[0], "code": pair[1]}
    verification_root = tmp_path / "field_verification"
    decision_path = verification_root / "adjudications" / "decision.json"
    decision_path.parent.mkdir(parents=True)
    decision_path.write_text(
        json.dumps(
            {
                "report": report,
                "reviewed_on": "2026-10-23",
                "decisions": [
                    {
                        "id": decision_id,
                        "action": "verify",
                        "candidate": candidate,
                        "target": target,
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    adjudication = {
        "id": decision_id,
        "action": "verify",
        "status": "verified",
        "decision_file": "adjudications/decision.json",
        "report": report,
        "candidate": candidate,
        "reviewed_on": "2026-10-23",
        "evidence": {"n_days": 3, "n_pairs": 60, "evidence_sources": ["tdx", "fuyao"]},
    }
    row = {
        "canonical": "amount",
        "meaning": "成交额",
        "unit": "元",
        "reference_evidence": [
            {
                "adjudication_id": decision_id,
                "status": "verified",
                "canonical": "amount",
                "meaning": "成交额",
                "unit": "元",
            }
        ],
    }
    problems: list[str] = []

    valid = registry_parity._validate_adjudication_record(
        pair, row, adjudication, verification_root, {}, set(), problems
    )

    assert valid
    assert not (verification_root / report).exists()
    assert problems == []


def test_capture_path_manifest_rejects_pre_retention_evidence(tmp_path: Path):
    evidence_path = (
        tmp_path / "docs" / "field_verification" / "20261014" / "raw_market_sources.json"
    )
    evidence_path.parent.mkdir(parents=True)
    evidence_path.write_text(
        json.dumps({"cls_market_emotion": {"market_degree": 1}}), encoding="utf-8"
    )
    source = "市场源(market_sources)"
    code = "cls_market_emotion"
    manifest = {
        "schema_version": 1,
        "purpose": "Reject capture evidence before the retained-data floor.",
        "entries": [
            {
                "source": source,
                "code": code,
                "evidence_file": ("docs/field_verification/20261014/raw_market_sources.json"),
                "capture_path": "/cls_market_emotion",
            }
        ],
    }
    records = [
        {
            "source": source,
            "code": code,
            "status": "verified",
            "status_resolution": "registry_status_only_single_source",
            "canonical": "",
            "meaning": "",
            "unit": "",
            "reference_evidence": [],
        }
    ]

    pairs, problems = registry_parity._validate_capture_path_manifest(
        manifest,
        records,
        {source},
        set(),
        tmp_path,
        date(2026, 10, 15),
    )

    assert pairs == set()
    assert any("早于保留起始日" in problem for problem in problems)


def test_capture_evidence_preserves_adjudicated_status_and_traceability():
    registry = registry_parity.fra.load_registry()
    captured = [row for row in registry["source_fields"] if "capture_evidence" in row]

    assert len(captured) == 214
    expected_unregistered_paths = {
        (
            "财联社(cls)",
            "get_sector_heat[].rank_change",
        ): [
            {
                "file": "docs/field_verification/20261201/levistock_candidate_raw.json",
                "path": "payload[].rank_change",
            }
        ],
        (
            "财联社(cls)",
            "get_sector_heat[].is_new",
        ): [
            {
                "file": "docs/field_verification/20261201/levistock_candidate_raw.json",
                "path": "payload[].is_new",
            }
        ],
        (
            "市场源(market_sources)",
            "cls_market_emotion.limit_up_board.高度板.continuous_rate",
        ): [
            {
                "file": "docs/field_verification/20261127/raw_market_sources.json",
                "path": "cls_market_emotion.limit_up_board.高度板.continuous_rate",
            },
            {
                "file": "docs/field_verification/20261203/raw_market_sources.json",
                "path": "cls_market_emotion.limit_up_board.高度板.continuous_rate",
            },
            {
                "file": "docs/field_verification/20261204/raw_market_sources.json",
                "path": "cls_market_emotion.limit_up_board.高度板.continuous_rate",
            },
        ],
        (
            "市场源(market_sources)",
            "kpl_broken_ratio.__raw_response__.ttag",
        ): [
            {
                "file": "docs/field_verification/20261208/raw_market_sources.json",
                "path": "kpl_broken_ratio.__raw_response__.ttag",
            }
        ],
        (
            "市场源(market_sources)",
            "kpl_sentiment.__raw_response__.ttag",
        ): [
            {
                "file": "docs/field_verification/20261208/raw_market_sources.json",
                "path": "kpl_sentiment.__raw_response__.ttag",
            }
        ],
        (
            "市场源(market_sources)",
            "kpl_up_down.__raw_response__.ttag",
        ): [
            {
                "file": "docs/field_verification/20261208/raw_market_sources.json",
                "path": "kpl_up_down.__raw_response__.ttag",
            }
        ],
        (
            "市场源(market_sources)",
            "cls_market_emotion.up_down_dis.status",
        ): [
            {
                "file": "docs/field_verification/20261015/raw_market_sources.json",
                "path": "cls_market_emotion.up_down_dis.status",
            },
            {
                "file": "docs/field_verification/20261208/raw_market_sources.json",
                "path": "cls_market_emotion.up_down_dis.status",
            },
        ],
        **{
            (
                "开盘红(Levistock适配)",
                f"GetPlateInfo_w38.HisLimitResumption.list[].StockList[][{slot}]",
            ): [
                {
                    "file": "docs/field_verification/research/20261127_kph_his_limit_resumption_20261126_response.json",
                    "path": f"list[].StockList[][{slot}]",
                }
            ]
            for slot in (2, 3, 4, 5, 7, 8, 12, 13, 14, 15, 18, 19)
        },
    }
    unregistered_paths = {
        (row["source"], row["code"])
        for row in captured
        if row["status_resolution"] == "runtime_path_unregistered"
    }
    event_dc_unregistered = {
        (row["source"], row["code"])
        for row in captured
        if row["source"] in {"东财-event_dc(IPO发行记录)", "东财-event_dc(可转债列表)"}
        and row["status_resolution"] == "runtime_path_unregistered"
    }
    # Rounds 181-185 registered five IPO paths; rounds 186-194 registered ten more,
    # Rounds 209 and 210 verified SECURITY_INNER_CODE and ORG_CODE.
    # The 2026-12-17 source contract verifies CONTINUOUS_1WORD_PX;
    # The 2026-12-18 empirical reviews verify STAR_SIGN and NEWEST_PRICE.
    assert sum(source == "东财-event_dc(IPO发行记录)" for source, _ in event_dc_unregistered) == 10
    # BOND_COMBINE_CODE was verified from the retained convertible records.
    assert sum(source == "东财-event_dc(可转债列表)" for source, _ in event_dc_unregistered) == 2
    bond_identifier = next(
        row
        for row in captured
        if row["source"] == "东财-event_dc(可转债列表)"
        and row["code"] == "convertible_bonds[].BOND_COMBINE_CODE"
    )
    assert bond_identifier["status"] == "verified"
    assert bond_identifier["canonical"] == "eastmoney_convertible_bond_combine_code"
    assert bond_identifier["status_resolution"] == "verified_by_empirical_addendum"
    raw_event_dc_path = "docs/field_verification/20261208/raw_event_dc.json"
    expected_all_unregistered_paths = set(expected_unregistered_paths) | event_dc_unregistered
    assert unregistered_paths == expected_all_unregistered_paths
    assert len(captured) - len(unregistered_paths) == 183
    ipo_latest_price = next(
        row
        for row in captured
        if row["source"] == "东财-event_dc(IPO发行记录)"
        and row["code"] == "ipo_calendar[].NEWEST_PRICE"
    )
    assert ipo_latest_price["status_resolution"] == "verified_by_empirical_addendum"
    assert ipo_latest_price["canonical"] == "eastmoney_ipo_latest_price"
    ipo_inner_code = next(
        row
        for row in captured
        if row["source"] == "东财-event_dc(IPO发行记录)"
        and row["code"] == "ipo_calendar[].SECURITY_INNER_CODE"
    )
    assert ipo_inner_code["status"] == "verified"
    assert ipo_inner_code["canonical"] == "eastmoney_ipo_internal_security_code"
    assert ipo_inner_code["status_resolution"] == "verified_by_empirical_addendum"
    ipo_org_code = next(
        row
        for row in captured
        if row["source"] == "东财-event_dc(IPO发行记录)"
        and row["code"] == "ipo_calendar[].ORG_CODE"
    )
    assert ipo_org_code["status"] == "verified"
    assert ipo_org_code["canonical"] == "eastmoney_ipo_organization_code"
    assert ipo_org_code["status_resolution"] == "verified_by_empirical_addendum"
    round199_verified_ipo_flags = {
        "ipo_calendar[].IS_1YEAR": "IPO上市日期近一年标志",
        "ipo_calendar[].IS_1YEAR_APPLY": "IPO申购日期近一年标志",
        "ipo_calendar[].IS_REGISTRATION_NEW": "IPO发行注册制标志",
    }
    for code, canonical in round199_verified_ipo_flags.items():
        row = next(
            row
            for row in captured
            if row["source"] == "东财-event_dc(IPO发行记录)" and row["code"] == code
        )
        assert row["status"] == "verified"
        assert row["status_resolution"] == "verified_by_empirical_addendum"
        assert row["canonical"] == canonical
        assert row["unit"] == "0/1枚举标志；空值表示接口未提供值"
        assert row["capture_evidence"] == [{"file": raw_event_dc_path, "path": code}]
    predicted_top_market_value = next(
        row
        for row in captured
        if row["source"] == "东财-event_dc(IPO发行记录)"
        and row["code"] == "ipo_calendar[].PREDICT_ONFUND_UPPER"
    )
    assert predicted_top_market_value["status"] == "verified"
    assert predicted_top_market_value["status_resolution"] == "verified_by_empirical_addendum"
    assert (
        predicted_top_market_value["canonical"]
        == "ipo_predicted_top_subscription_market_value_yuan"
    )
    assert predicted_top_market_value["unit"] == "元"
    assert predicted_top_market_value["status_evidence"]["adjudication_ids"] == [
        "20261214-eventdc-ipo-predict-onfund-upper-contract",
        "20261214-eventdc-ipo-predict-onfund-upper-yuan",
    ]
    assert predicted_top_market_value["capture_evidence"] == [
        {
            "file": "docs/field_verification/20261208/raw_event_dc.json",
            "path": "ipo_calendar[].PREDICT_ONFUND_UPPER",
        }
    ]
    audit_path = (
        Path(registry_parity.REPO_ROOT)
        / "docs"
        / "field_verification"
        / "research"
        / "20261214_eventdc_ipo_predict_onfund_upper_audit_round194.csv"
    )
    with audit_path.open("r", encoding="utf-8-sig", newline="") as handle:
        predict_onfund_rows = list(csv.DictReader(handle))
    assert len(predict_onfund_rows) == 47
    assert len({row["security_code"] for row in predict_onfund_rows}) == 47
    assert all(
        int(row["predicted_top_market_value_raw_yuan"])
        == int(row["predicted_online_apply_upper_shares"]) * 10
        for row in predict_onfund_rows
    )
    assert sum(row["forecast_matches_current_actual"] == "True" for row in predict_onfund_rows) == 1
    kph_hlr_limit_time = next(
        row
        for row in captured
        if row["source"] == "开盘红(Levistock适配)"
        and row["code"] == "GetPlateInfo_w38.HisLimitResumption.list[].StockList[][6]"
    )
    assert kph_hlr_limit_time["status"] == "verified"
    assert kph_hlr_limit_time["canonical"] == "limit_time"
    assert kph_hlr_limit_time["unit"] == "Unix 秒"
    assert kph_hlr_limit_time["status_resolution"] == "verified_by_empirical_addendum"
    assert kph_hlr_limit_time["capture_evidence"] == [
        {
            "file": "docs/field_verification/research/20261127_kph_his_limit_resumption_20261126_response.json",
            "path": "list[].StockList[][6]",
        }
    ]
    for row in captured:
        if row["status_resolution"] != "runtime_path_unregistered":
            continue
        assert row["status"] == "unverified"
        assert row["canonical"] == row["meaning"] == row["unit"] == ""
        if row["source"] == "东财-event_dc(IPO发行记录)":
            assert row["code"].startswith("ipo_calendar[].")
            assert row["capture_evidence"] == [{"file": raw_event_dc_path, "path": row["code"]}]
        elif row["source"] == "东财-event_dc(可转债列表)":
            assert row["code"].startswith("convertible_bonds[].")
            assert row["capture_evidence"] == [{"file": raw_event_dc_path, "path": row["code"]}]
        else:
            assert (
                row["capture_evidence"] == expected_unregistered_paths[(row["source"], row["code"])]
            )
    expected_cls_ladder_count_paths = {
        f"cls_market_emotion.limit_up_board.{tier}.count"
        for tier in ("一板", "二板", "三板", "高度板")
    }
    cls_ladder_count_rows = [
        row
        for row in captured
        if row["source"] == "市场源(market_sources)"
        and row["code"] in expected_cls_ladder_count_paths
    ]
    assert {row["code"] for row in cls_ladder_count_rows} == expected_cls_ladder_count_paths
    assert all(
        row["status"] == "verified"
        and row["status_resolution"] == "verified_by_empirical_addendum"
        and row["unit"] == "只"
        and len(row["capture_evidence"]) == 7
        for row in cls_ladder_count_rows
    )
    cls_suspend = next(
        row
        for row in captured
        if row["source"] == "市场源(market_sources)"
        and row["code"] == "cls_market_emotion.up_down_dis.suspend_num"
    )
    assert cls_suspend["status"] == "verified"
    assert cls_suspend["status_resolution"] == "verified_by_empirical_addendum"
    assert cls_suspend["canonical"] == "cls_market_emotion_suspended_stock_count"
    assert cls_suspend["unit"] == "只"
    assert cls_suspend["status_evidence"]["adjudication_ids"] == [
        "20261205-market-sources-cls-suspend-num"
    ]
    assert cls_suspend["status_evidence"]["evidence_basis"] == ("empirical_source_field_semantics")
    assert cls_suspend["capture_evidence"] == [
        {
            "file": "docs/field_verification/20261204/raw_market_sources.json",
            "path": "cls_market_emotion.up_down_dis.suspend_num",
        }
    ]
    cls_flat = next(
        row
        for row in captured
        if row["source"] == "市场源(market_sources)"
        and row["code"] == "cls_market_emotion.up_down_dis.flat_num"
    )
    assert cls_flat["status"] == "verified"
    assert cls_flat["status_resolution"] == "verified_by_empirical_addendum"
    assert cls_flat["status_evidence"]["adjudication_ids"] == [
        "20261203-market-sources-cls-flat-num"
    ]
    assert cls_flat["capture_evidence"] == [
        {
            "file": "docs/field_verification/20261202/raw_market_sources.json",
            "path": "cls_market_emotion.up_down_dis.flat_num",
        }
    ]
    matrix_strength = next(
        row
        for row in captured
        if row["source"] == "市场源(market_sources)"
        and row["code"] == "plate_rotation_matrix.plates[].cells[].value"
    )
    assert matrix_strength["status"] == "verified"
    assert matrix_strength["status_resolution"] == "verified_by_empirical_addendum"
    assert matrix_strength["status_evidence"]["evidence_file"] == (
        "research/20261201_unknown_field_rotation_round56.md"
    )
    assert matrix_strength["status_evidence"]["adjudication_ids"] == [
        "20261201-market-sources-matrix-kaipan-strength-score"
    ]
    assert any(
        item.get("id") == "20261201-market-sources-matrix-kaipan-strength-score"
        for item in matrix_strength["adjudications"]
    )
    top_projection = next(
        row
        for row in captured
        if row["source"] == "市场源(market_sources)" and row["code"] == "plate_rotation_top[].value"
    )
    assert top_projection["status"] == "disproved"
    assert top_projection["status_resolution"] == "project_derived_capture_output"
    assert top_projection["canonical"] == "plate_rotation_matrix.plates[].cells[].value"
    assert top_projection["status_evidence"]["evidence_file"] == (
        "docs/field_verification/adjudications/20261129_market_sources_plate_rotation_top_value_provenance.md"
    )
    assert top_projection["superseded_status_evidence"]["previous_status"] == ("unverified")
    assert top_projection["superseded_status_evidence"]["previous_status_resolution"] == (
        "runtime_path_unregistered"
    )
    assert top_projection["capture_evidence"]
    kpl_color = next(
        row
        for row in captured
        if row["source"] == "市场源(market_sources)"
        and row["code"] == "kpl_up_down.__raw_response__.list.color"
    )
    assert kpl_color["status"] == "verified"
    assert kpl_color["canonical"] == "kpl_moodnumcount_turnover_change_direction_code"
    assert kpl_color["status_evidence"]["adjudication_ids"] == [
        "20261208-market-sources-kpl-mood-color-direction"
    ]
    assert kpl_color["capture_evidence"] == [
        {
            "file": "docs/field_verification/20261019/raw_market_sources.json",
            "path": "kpl_up_down.__raw_response__.list.color",
        }
    ]
    matrix_color = next(
        row
        for row in captured
        if row["source"] == "市场源(market_sources)"
        and row["code"] == "plate_rotation_matrix.plates[].cells[].color"
    )
    assert matrix_color["status"] == "verified"
    assert matrix_color["canonical"] == "duanxianxia_kaipan_plate_strength_display_color"
    assert matrix_color["status_evidence"]["adjudication_ids"] == [
        "20261208-market-sources-matrix-color-sign"
    ]
    assert matrix_color["capture_evidence"] == [
        {
            "file": "docs/field_verification/20261019/raw_market_sources.json",
            "path": "plate_rotation_matrix.plates[].cells[].color",
        }
    ]
    top_color = next(
        row
        for row in captured
        if row["source"] == "市场源(market_sources)" and row["code"] == "plate_rotation_top[].color"
    )
    assert top_color["status"] == "disproved"
    assert top_color["status_resolution"] == "project_derived_capture_output"
    assert top_color["canonical"] == "plate_rotation_matrix.plates[].cells[].color"
    assert top_color["superseded_status_evidence"]["status"] == "unverified"
    assert top_color["superseded_status_evidence"]["status_resolution"] == (
        "runtime_path_unregistered"
    )
    assert top_color["capture_evidence"]
    verified = [row for row in captured if row["status"] == "verified"]
    assert {(row["source"], row["code"]) for row in verified} == {
        ("东财-event_dc(可转债列表)", "convertible_bonds[].BOND_COMBINE_CODE"),
        ("东财-event_dc(IPO发行记录)", "ipo_calendar[].NEWEST_PRICE"),
        ("东财-event_dc(IPO发行记录)", "ipo_calendar[].STAR_SIGN"),
        ("东财-event_dc(IPO发行记录)", "ipo_calendar[].CONTINUOUS_1WORD_PX"),
        ("东财-event_dc(IPO发行记录)", "ipo_calendar[].ORIG_TRANSFER_NUM"),
        ("东财-event_dc(IPO发行记录)", "ipo_calendar[].CONTINUOUS_ONEWORD_NUM"),
        ("东财-event_dc(IPO发行记录)", "ipo_calendar[].OPEN_CHANGERATE"),
        ("东财-event_dc(IPO发行记录)", "ipo_calendar[].START_DATE"),
        ("东财-event_dc(IPO发行记录)", "ipo_calendar[].SECURITY_INNER_CODE"),
        ("东财-event_dc(IPO发行记录)", "ipo_calendar[].ORG_CODE"),
        ("东财-event_dc(IPO发行记录)", "ipo_calendar[].IS_1YEAR"),
        ("东财-event_dc(IPO发行记录)", "ipo_calendar[].IS_1YEAR_APPLY"),
        ("东财-event_dc(IPO发行记录)", "ipo_calendar[].IS_REGISTRATION_NEW"),
        ("东财-event_dc(IPO发行记录)", "ipo_calendar[].PREDICT_ONFUND_UPPER"),
        ("东财-event_dc(IPO发行记录)", "ipo_calendar[].OFFFLINE_INITIAL_MULTIPLE"),
        ("东财-event_dc(IPO发行记录)", "ipo_calendar[].OFFFLINE_INITIAL_MULTIPLE_BJ"),
        ("市场源(market_sources)", "Day"),
        ("市场源(market_sources)", "DTJS"),
        ("市场源(market_sources)", "SZJS"),
        ("市场源(market_sources)", "XDJS"),
        ("市场源(market_sources)", "ZTJS"),
        ("市场源(market_sources)", "qscln"),
        ("市场源(market_sources)", "q_zrcs"),
        ("市场源(market_sources)", "bl"),
        ("市场源(market_sources)", "col_02"),
        ("市场源(market_sources)", "col_03"),
        ("市场源(market_sources)", "col_05"),
        ("市场源(market_sources)", "col_06"),
        ("市场源(market_sources)", "col_07"),
        ("市场源(market_sources)", "col_08"),
        ("市场源(market_sources)", "institution_add"),
        ("市场源(market_sources)", "col_14"),
        ("市场源(market_sources)", "col_17"),
        ("市场源(market_sources)", "col_18"),
        ("市场源(market_sources)", "speed"),
        ("市场源(market_sources)", "col_04"),
        ("市场源(market_sources)", "circulation_value"),
        ("市场源(market_sources)", "col_10"),
        ("市场源(market_sources)", "big_order_300w_net"),
        ("市场源(market_sources)", "col_12"),
        ("市场源(market_sources)", "total_value"),
        ("市场源(market_sources)", "col_13"),
        ("市场源(market_sources)", "pe_now"),
        ("市场源(market_sources)", "col_15"),
        ("市场源(market_sources)", "pe_next"),
        ("市场源(market_sources)", "col_16"),
        ("市场源(market_sources)", "vol_ratio"),
        ("市场源(market_sources)", "col_09"),
        ("市场源(market_sources)", "strength"),
        ("市场源(market_sources)", "plate_rotation_matrix.plates[].cells[].value"),
        ("市场源(market_sources)", "kpl_up_down.__raw_response__.list.color"),
        ("市场源(market_sources)", "plate_rotation_matrix.plates[].cells[].color"),
        ("市场源(market_sources)", "cls_market_emotion.up_down_dis.rise_num"),
        ("市场源(market_sources)", "cls_market_emotion.up_down_dis.fall_num"),
        ("市场源(market_sources)", "cls_market_emotion.up_down_dis.suspend_num"),
        ("市场源(market_sources)", "cls_market_emotion.up_down_dis.up_num"),
        ("市场源(market_sources)", "cls_market_emotion.up_down_dis.down_num"),
        ("市场源(market_sources)", "cls_market_emotion.up_down_dis.up_2"),
        ("市场源(market_sources)", "cls_market_emotion.up_down_dis.up_4"),
        ("市场源(market_sources)", "cls_market_emotion.up_down_dis.up_6"),
        ("市场源(market_sources)", "cls_market_emotion.up_down_dis.up_8"),
        ("市场源(market_sources)", "cls_market_emotion.up_down_dis.up_10"),
        ("市场源(market_sources)", "cls_market_emotion.up_down_dis.down_2"),
        ("市场源(market_sources)", "cls_market_emotion.up_down_dis.down_4"),
        ("市场源(market_sources)", "cls_market_emotion.up_down_dis.down_6"),
        ("市场源(market_sources)", "cls_market_emotion.up_down_dis.down_8"),
        ("市场源(market_sources)", "cls_market_emotion.up_down_dis.down_10"),
        ("市场源(market_sources)", "kpl_up_down.rise_num"),
        ("市场源(market_sources)", "kpl_up_down.fall_num"),
        ("市场源(market_sources)", "errcode"),
        ("市场源(market_sources)", "cls_market_emotion.up_down_dis.flat_num"),
        (
            "市场源(market_sources)",
            "cls_market_emotion.limit_up_board.一板.continuous_rate",
        ),
        (
            "市场源(market_sources)",
            "cls_market_emotion.limit_up_board.二板.continuous_rate",
        ),
        (
            "市场源(market_sources)",
            "cls_market_emotion.limit_up_board.三板.continuous_rate",
        ),
        (
            "市场源(market_sources)",
            "cls_market_emotion.limit_up_board.一板.count",
        ),
        (
            "市场源(market_sources)",
            "cls_market_emotion.limit_up_board.二板.count",
        ),
        (
            "市场源(market_sources)",
            "cls_market_emotion.limit_up_board.三板.count",
        ),
        (
            "市场源(market_sources)",
            "cls_market_emotion.limit_up_board.高度板.count",
        ),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].CORRECODE"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].LISTING_DATE"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].PUBLIC_START_DATE"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].SECURITY_CODE"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].SECURITY_NAME_ABBR"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].CORRECODEO"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].CORRECODE_NAME_ABBR"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].CORRECODE_NAME_ABBRO"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].CEASE_DATE"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].EXPIRE_DATE"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].TRANSFER_START_DATE"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].TRANSFER_END_DATE"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].VALUE_DATE"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].INTEREST_RATE_EXPLAIN"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].ISSUE_OBJECT"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].ISSUE_PRICE"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].IS_REDEEM"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].IS_SELLBACK"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].NOTICE_DATE_HS"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].PARAM_NAME"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].PARTY_NAME"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].PAR_VALUE"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].PAY_INTEREST_DAY"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].PUBLIC_START_DATE_HOURS"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].REDEEM_CLAUSE"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].REMARK"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].RESALE_CLAUSE"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].SECUCODE"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].TRADE_MARKET"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].CASHFLOW_DATE"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].IB_START_DATE"),
        ("东财-event_dc(可转债列表)", "convertible_bonds[].IB_END_DATE"),
        ("TDX(双命名源)", "ask1_vol"),
        ("开盘啦(kpl_limit_up_detail)", "amplitude"),
        ("开盘啦(kpl_limit_up_detail)", "main_buy"),
        ("开盘啦(kpl_limit_up_detail)", "main_sell"),
        ("开盘啦(kpl_limit_up_detail)", "raw_columns.col_09"),
        ("开盘啦(kpl_limit_up_detail)", "raw_columns.col_10"),
        ("开盘啦(kpl_limit_up_detail)", "raw_columns.col_13"),
        ("开盘啦(kpl_limit_up_detail)", "raw_columns.col_15"),
        ("开盘啦(kpl_limit_up_detail)", "raw_columns.col_16"),
        ("开盘啦(kpl_limit_up_detail)", "raw_columns.col_17"),
        ("开盘啦(kpl_limit_up_detail)", "raw_columns.col_19"),
        ("开盘啦(kpl_limit_up_detail)", "raw_columns.col_20"),
        ("开盘啦(kpl_limit_up_detail)", "raw_columns.col_21"),
        ("开盘啦(kpl_limit_up_detail)", "raw_columns.col_22"),
        (
            "开盘红(Levistock适配)",
            "GetPlateInfo_w38.HisLimitResumption.list[].StockList[][6]",
        ),
    } | {
        ("东财-event_dc(IPO发行记录)", f"ipo_calendar[].{code}")
        for code in (
            "SECURITY_CODE",
            "SECURITY_NAME",
            "SECURITY_NAME_FULL",
            "BOARD_CODE",
            "APPLY_DATE_NUM",
            "MARKET",
            "TRADE_MARKET",
            "REVIEW_DATE",
            "ISSUE_WAY",
            "PRICE_WAY",
            "INDUSTRY_NAME",
            "INDUSTRY_PE_RATIO",
            "FREECAP_AVG_DATE",
            "FREECAP_AVG_LOWER",
            "TOTAL_APPLY_NUM",
            "ENQUIRY_SHARE_NUM",
            "BALLOT_NUM",
            "OFFLINE_PLACING_NUM",
            "OFFLINE_PLACING__DATE",
            "OFFLINE_VAP_OBJECT",
            "OFFLINE_VAP_RATIO",
            "OFFLINE_VAS_MULTIPLE",
            "OFFLINE_VATS",
            "OFFLINE_VATS_NONUNIT",
            "ONLINE_VA_NUM",
            "ONLINE_VA_SHARES",
            "ONLINE_VASHARES_NONUNIT",
            "ONLINE_ISSUE_DATE",
            "ONLINE_PAY_DATE",
            "ONLINE_REFUND_DATE",
            "RESULT_NOTICE_DATE",
            "ONLINE_ISSUE_RATIO",
            "ONLINE_ES_MULTIPLE",
            "APPLY_AMT_UPPER",
            "ONLINE_FUND_UPPER",
            "IS_BEIJING",
            "IS_BALLOT_NUM",
            "PER_SHARES_INCOME",
            "ONLINE_APPLY_LOWER",
            "ASSIGN_DATE",
            "SECURITY_NAME_ABBR",
            "SECURITY_TYPE_CODE",
            "TRADE_MARKET_CODE",
            "TRADE_MARKET_CST",
            "SECUCODE",
            "KB_TRADE_DATE",
            "BVPS",
            "TYPE",
            "NETFLOWIN",
            "OFFLINE_PLACING_UPPER",
            "MARKET_TYPE",
            "MARKET_TYPE_NEW",
            "INDUSTRY_CODE",
            "REGISTERED_TYPE",
        )
    }
    for code, canonical, adjudication_id, comparison_count in (
        (
            "ipo_calendar[].START_DATE",
            "eastmoney_ipo_online_subscription_payment_date",
            "20261217-eastmoney-ipo-start-date",
            3469,
        ),
        (
            "ipo_calendar[].OPEN_CHANGERATE",
            "eastmoney_ipo_pre_open_board_cumulative_return",
            "20261217-eastmoney-ipo-open-change",
            8,
        ),
        (
            "ipo_calendar[].CONTINUOUS_ONEWORD_NUM",
            "eastmoney_ipo_consecutive_one_word_board_count_numeric",
            "20261217-eastmoney-ipo-oneword-numeric",
            1527,
        ),
        (
            "ipo_calendar[].ORIG_TRANSFER_NUM",
            "eastmoney_ipo_existing_shares_transferred",
            "20261217-eastmoney-ipo-old-shares",
            62,
        ),
        (
            "ipo_calendar[].BOARD_CODE",
            "eastmoney_board_code_suffix",
            "20261214-eventdc-ipo-board-code-suffix",
            20,
        ),
        (
            "ipo_calendar[].APPLY_DATE_NUM",
            "eastmoney_ipo_apply_date_relative_day_code",
            "20261214-eventdc-ipo-apply-date-num-relative-code",
            600,
        ),
        (
            "ipo_calendar[].MARKET",
            "eastmoney_ipo_exchange_board_label",
            "20261214-eventdc-ipo-market-board-label",
            47,
        ),
        (
            "ipo_calendar[].KB_TRADE_DATE",
            "eastmoney_ipo_first_price_limit_trade_date",
            "20261214-eventdc-ipo-kb-trade-date-limit-start",
            44,
        ),
        (
            "ipo_calendar[].MARKET_TYPE",
            "eastmoney_ipo_market_type_coarse_label",
            "20261214-eventdc-ipo-market-type-coarse-label",
            100,
        ),
        (
            "ipo_calendar[].MARKET_TYPE_NEW",
            "eastmoney_ipo_market_type_new_label",
            "20261214-eventdc-ipo-market-type-new-label",
            100,
        ),
        (
            "ipo_calendar[].BVPS",
            "eastmoney_ipo_preissue_net_assets_per_share",
            "20261214-eventdc-ipo-bvps-preissue-net-assets-per-share",
            2,
        ),
        (
            "ipo_calendar[].INDUSTRY_CODE",
            "eastmoney_ipo_industry_classification_code",
            "20261214-eventdc-ipo-industry-classification-code",
            46,
        ),
        (
            "ipo_calendar[].REGISTERED_TYPE",
            "eastmoney_ipo_registered_board_type_code",
            "20261214-eventdc-ipo-registered-board-type-code",
            33,
        ),
        (
            "ipo_calendar[].TYPE",
            "eastmoney_ipo_market_group_code",
            "20261214-eventdc-ipo-type-market-group-code",
            100,
        ),
        (
            "ipo_calendar[].NETFLOWIN",
            "eastmoney_ipo_listing_day_main_net_inflow_yuan",
            "20261214-eventdc-ipo-listing-day-main-net-inflow",
            2,
        ),
        (
            "ipo_calendar[].OFFLINE_PLACING_UPPER",
            "eastmoney_ipo_pre_adjustment_offline_initial_shares",
            "20261214-eventdc-ipo-offline-pre-adjustment-initial-shares",
            2,
        ),
        (
            "ipo_calendar[].OFFFLINE_INITIAL_MULTIPLE",
            "eastmoney_ipo_offline_pre_subscription_effective_multiple",
            "20261214-eastmoney-ipo-offline-pre-subscription-multiple",
            3,
        ),
        (
            "ipo_calendar[].OFFFLINE_INITIAL_MULTIPLE_BJ",
            "eastmoney_ipo_offline_subscription_multiple",
            "20261214-eastmoney-ipo-offline-post-reallocation-multiple-bj",
            3,
        ),
    ):
        row = next(
            item
            for item in verified
            if item["source"] == "东财-event_dc(IPO发行记录)" and item["code"] == code
        )
        assert row["canonical"] == canonical
        assert row["status_resolution"] == "verified_by_empirical_addendum"
        expected_adjudication_ids = {
            "ipo_calendar[].INDUSTRY_CODE": [
                "20261214-eventdc-ipo-industry-code-runtime-path",
                "20261214-eventdc-ipo-industry-classification-code",
            ],
            "ipo_calendar[].REGISTERED_TYPE": [
                "20261214-eventdc-ipo-registered-type-runtime-path",
                "20261214-eventdc-ipo-registered-board-type-code",
            ],
            "ipo_calendar[].TYPE": [
                "20261214-eventdc-ipo-type-runtime-path",
                "20261214-eventdc-ipo-type-market-group-code",
            ],
            "ipo_calendar[].NETFLOWIN": [
                "20261214-eventdc-ipo-netflowin-runtime-path",
                "20261214-eventdc-ipo-listing-day-main-net-inflow",
            ],
            "ipo_calendar[].OFFLINE_PLACING_UPPER": [
                "20261214-eventdc-ipo-offline-upper-runtime-path",
                "20261214-eventdc-ipo-offline-pre-adjustment-initial-shares",
            ],
            "ipo_calendar[].OFFFLINE_INITIAL_MULTIPLE": [
                "20261214-eastmoney-ipo-offline-pre-subscription-multiple",
                "20261214-eastmoney-ipo-offline-pre-multiple-evidence-binding",
            ],
            "ipo_calendar[].OFFFLINE_INITIAL_MULTIPLE_BJ": [
                "20261214-eastmoney-ipo-offline-post-reallocation-multiple-bj",
                "20261214-eastmoney-ipo-offline-post-multiple-evidence-binding",
            ],
        }.get(code, [adjudication_id])
        assert row["status_evidence"]["adjudication_ids"] == expected_adjudication_ids
        if code in {
            "ipo_calendar[].INDUSTRY_CODE",
            "ipo_calendar[].REGISTERED_TYPE",
            "ipo_calendar[].TYPE",
            "ipo_calendar[].NETFLOWIN",
            "ipo_calendar[].OFFLINE_PLACING_UPPER",
        }:
            assert row["status_evidence"]["source_contract_adjudication_ids"] == [
                expected_adjudication_ids[0]
            ]
        assert row["status_evidence"]["evidence_basis"] == "empirical_source_field_semantics"
        assert row["status_evidence"]["sample"]["comparison_count"] == comparison_count
        assert row["capture_evidence"] == [{"file": raw_event_dc_path, "path": code}]
    market_count_decisions = {
        "cls_market_emotion.up_down_dis.rise_num": "cls_market_emotion_rise_stock_count",
        "cls_market_emotion.up_down_dis.fall_num": "cls_market_emotion_fall_stock_count",
        "cls_market_emotion.up_down_dis.flat_num": "cls_market_emotion_flat_stock_count",
        "kpl_up_down.rise_num": "kpl_market_rise_stock_count",
        "kpl_up_down.fall_num": "kpl_market_fall_stock_count",
    }
    for code, canonical in market_count_decisions.items():
        row = next(
            row
            for row in verified
            if row["source"] == "市场源(market_sources)" and row["code"] == code
        )
        assert row["canonical"] == canonical
        assert row["status_resolution"] == "verified_by_empirical_addendum"
        assert row["status_evidence"]["evidence_basis"] == "empirical_source_field_semantics"
        assert row["capture_evidence"] == [
            {
                "file": "docs/field_verification/20261202/raw_market_sources.json",
                "path": code,
            }
        ]
    cls_up_num = next(
        row
        for row in verified
        if row["source"] == "市场源(market_sources)"
        and row["code"] == "cls_market_emotion.up_down_dis.up_num"
    )
    assert cls_up_num["canonical"] == "cls_market_emotion_up_limit_count"
    assert cls_up_num["unit"] == "只"
    assert cls_up_num["status_resolution"] == "verified_by_empirical_addendum"
    assert cls_up_num["status_evidence"]["adjudication_ids"] == [
        "20261205-market-sources-cls-market-emotion-up-num"
    ]
    assert cls_up_num["capture_evidence"] == [
        {
            "file": "docs/field_verification/20261204/raw_market_sources.json",
            "path": "cls_market_emotion.up_down_dis.up_num",
        }
    ]
    cls_down_num = next(
        row
        for row in verified
        if row["source"] == "市场源(market_sources)"
        and row["code"] == "cls_market_emotion.up_down_dis.down_num"
    )
    assert cls_down_num["canonical"] == "cls_market_emotion_down_limit_count"
    assert cls_down_num["unit"] == "只"
    assert cls_down_num["status_resolution"] == "verified_by_empirical_addendum"
    assert cls_down_num["status_evidence"]["adjudication_ids"] == [
        "20261205-market-sources-cls-market-emotion-down-num"
    ]
    assert cls_down_num["capture_evidence"] == [
        {
            "file": "docs/field_verification/20261204/raw_market_sources.json",
            "path": "cls_market_emotion.up_down_dis.down_num",
        }
    ]
    cls_distribution_canonicals = {
        "cls_market_emotion.up_down_dis.up_2": "cls_market_emotion_rise_0_2_pct_count",
        "cls_market_emotion.up_down_dis.up_4": "cls_market_emotion_rise_2_4_pct_count",
        "cls_market_emotion.up_down_dis.up_6": "cls_market_emotion_rise_4_6_pct_count",
        "cls_market_emotion.up_down_dis.up_8": "cls_market_emotion_rise_6_8_pct_count",
        "cls_market_emotion.up_down_dis.up_10": "cls_market_emotion_rise_8_10_pct_including_limit_count",
        "cls_market_emotion.up_down_dis.down_2": "cls_market_emotion_fall_0_2_pct_count",
        "cls_market_emotion.up_down_dis.down_4": "cls_market_emotion_fall_2_4_pct_count",
        "cls_market_emotion.up_down_dis.down_6": "cls_market_emotion_fall_4_6_pct_count",
        "cls_market_emotion.up_down_dis.down_8": "cls_market_emotion_fall_6_8_pct_count",
        "cls_market_emotion.up_down_dis.down_10": "cls_market_emotion_fall_8_10_pct_including_limit_count",
    }
    for code, canonical in cls_distribution_canonicals.items():
        row = next(
            item
            for item in verified
            if item["source"] == "市场源(market_sources)" and item["code"] == code
        )
        assert row["canonical"] == canonical
        assert row["unit"] == "只"
        assert row["status_resolution"] == "verified_by_empirical_addendum"
        assert row["status_evidence"]["evidence_basis"] == "empirical_source_field_semantics"
        assert row["status_evidence"]["sample"]["comparison_count"] == 29
        assert row["status_evidence"]["sample"]["matched_count"] == 29
        assert row["status_evidence"]["sample"]["counterexample_count"] == 0
        assert len(row["capture_evidence"]) == 29
        assert all(item["path"] == code for item in row["capture_evidence"])

        legacy_leaf = code.rsplit(".", 1)[-1]
        legacy = next(
            item
            for item in registry["source_fields"]
            if item["source"] == "市场源(market_sources)" and item["code"] == legacy_leaf
        )
        assert legacy["status"] == "disproved"
        assert legacy["status_resolution"] == "retired_legacy_path"
        assert legacy["canonical"] == canonical
        assert code in legacy["meaning"]

    market_distribution_paths = set(cls_distribution_canonicals)
    market_count_paths = (
        set(market_count_decisions)
        | {
            "rise_num",
            "fall_num",
            "flat",
            "flat_num",
            "cls_market_emotion.up_down_dis.up_num",
            "cls_market_emotion.up_down_dis.down_num",
        }
        | market_distribution_paths
    )
    assert not any(
        isinstance(mapping.get(side), dict)
        and mapping[side].get("source") == "市场源(market_sources)"
        and mapping[side].get("code") in market_count_paths
        for mapping in registry.get("mappings", [])
        for side in ("from", "to")
    )
    kpl_type1_canonicals = {
        "speed": "kpl_sector_speed",
        "col_04": "kpl_sector_speed",
        "circulation_value": "kpl_sector_circulation_value",
        "col_10": "kpl_sector_circulation_value",
        "big_order_300w_net": "kpl_sector_300w_big_order_net",
        "col_12": "kpl_sector_300w_big_order_net",
        "total_value": "kpl_sector_total_value",
        "col_13": "kpl_sector_total_value",
        "pe_now": "kpl_sector_pe_now",
        "col_15": "kpl_sector_pe_now",
        "pe_next": "kpl_sector_pe_next",
        "col_16": "kpl_sector_pe_next",
    }
    kpl_type1_fields = {
        row["code"]: row
        for row in verified
        if row["source"] == "市场源(market_sources)" and row["code"] in kpl_type1_canonicals
    }
    assert set(kpl_type1_fields) == set(kpl_type1_canonicals)
    for code, canonical in kpl_type1_canonicals.items():
        row = kpl_type1_fields[code]
        assert row["canonical"] == canonical
        assert row["unit"] == ""
        assert row["status_resolution"] == "verified_by_empirical_addendum"
        assert row["status_evidence"]["evidence_basis"] == "empirical_source_field_semantics"
        assert row["status_evidence"]["evidence_file"] == (
            "adjudications/20261129_kpl_plate_type1_columns_evidence.md"
        )
        assert row["status_evidence"]["sample"]["comparison_count"] == 500
        assert row["status_evidence"]["sample"]["matched_count"] == 500
        assert row["status_evidence"]["sample"]["counterexample_count"] == 0

    ask1_vol_field = next(row for row in verified if row["code"] == "ask1_vol")
    assert ask1_vol_field["canonical"] == "ask1_vol"
    assert ask1_vol_field["meaning"] == "卖一量"
    assert ask1_vol_field["unit"] == "手"
    assert ask1_vol_field["status_resolution"] == "manual_collision_adjudication"
    assert (
        "historical-recrack-tdx-ask1-vol-20261107"
        in ask1_vol_field["status_evidence"]["adjudication_ids"]
    )
    assert ask1_vol_field["capture_evidence"] == [
        {
            "file": "docs/field_verification/20261016/raw_tdx.json",
            "path": "stocks.[*].quote_raw.ask1_vol",
        }
    ]
    sector_field = next(row for row in verified if row["code"] == "raw_columns.col_19")
    assert sector_field["status_resolution"] == "verified_by_empirical_addendum"
    assert sector_field["canonical"] == "sector_code"
    assert sector_field["status_evidence"]["evidence_file"] == (
        "research/20261211_market_sources_sector_code_round150.md"
    )
    assert sector_field["meaning"] == (
        "开盘啦 KPL DailyLimitPerformance 涨停明细 row[19] 的板块代码；"
        "具体分类体系与层级未由官方接口文档确认。"
    )
    assert sector_field["status_evidence"]["sample"]["comparison_count"] == 2426
    assert sector_field["status_evidence"]["sample"]["matched_count"] == 2426
    assert sector_field["status_evidence"]["sample"]["counterexample_count"] == 0
    actual_float_mv = next(row for row in verified if row["code"] == "raw_columns.col_13")
    assert actual_float_mv["canonical"] == "actual_float_mv"
    assert actual_float_mv["meaning"] == "实际流通市值"
    assert actual_float_mv["unit"] == "元"
    assert actual_float_mv["status_resolution"] == "verified_by_empirical_addendum"
    assert actual_float_mv["status_evidence"]["evidence_file"] == (
        "docs/field_verification/adjudications/20261110_kpl_col13_actual_float_mv.md"
    )
    assert actual_float_mv["capture_evidence"] == [
        {
            "file": "docs/field_verification/20261109/raw_kpl.json",
            "path": "stocks.[*].raw_columns.col_13",
        }
    ]
    category_count = next(row for row in verified if row["code"] == "raw_columns.col_20")
    assert category_count["canonical"] == "kpl_category_limit_up_stock_count"
    assert category_count["meaning"].startswith("同一来源交易日内，按 raw_columns.col_19")
    assert category_count["unit"] == "家"
    assert category_count["status_resolution"] == "verified_by_empirical_addendum"
    assert category_count["status_evidence"]["evidence_file"] == (
        "adjudications/20261116_kpl_col20_category_limit_up_count.md"
    )
    assert category_count["capture_evidence"] == [
        {
            "file": "docs/field_verification/20261016/raw_kpl.json",
            "path": "stocks.[*].raw_columns.col_20",
        }
    ]
    limit_break_flag = next(row for row in verified if row["code"] == "raw_columns.col_16")
    assert limit_break_flag["canonical"] == "has_intraday_limit_up_break"
    assert limit_break_flag["unit"] == "无量纲（0/1）"
    assert limit_break_flag["status_resolution"] == "verified_by_empirical_addendum"
    assert limit_break_flag["capture_evidence"] == [
        {
            "file": "docs/field_verification/20261117/raw_kpl.json",
            "path": "stocks.[*].raw_columns.col_16",
        }
    ]

    market_sources_verified_fields = {
        row["code"]: row for row in verified if row["source"] == "市场源(market_sources)"
    }
    assert set(market_sources_verified_fields) == {
        "Day",
        "DTJS",
        "SZJS",
        "XDJS",
        "ZTJS",
        "cls_market_emotion.limit_up_board.一板.count",
        "cls_market_emotion.limit_up_board.二板.count",
        "cls_market_emotion.limit_up_board.三板.count",
        "cls_market_emotion.limit_up_board.高度板.count",
        "cls_market_emotion.limit_up_board.一板.continuous_rate",
        "cls_market_emotion.limit_up_board.二板.continuous_rate",
        "cls_market_emotion.limit_up_board.三板.continuous_rate",
        "cls_market_emotion.up_down_dis.rise_num",
        "cls_market_emotion.up_down_dis.fall_num",
        "cls_market_emotion.up_down_dis.flat_num",
        "cls_market_emotion.up_down_dis.suspend_num",
        "cls_market_emotion.up_down_dis.up_num",
        "cls_market_emotion.up_down_dis.down_num",
        "cls_market_emotion.up_down_dis.up_2",
        "cls_market_emotion.up_down_dis.up_4",
        "cls_market_emotion.up_down_dis.up_6",
        "cls_market_emotion.up_down_dis.up_8",
        "cls_market_emotion.up_down_dis.up_10",
        "cls_market_emotion.up_down_dis.down_2",
        "cls_market_emotion.up_down_dis.down_4",
        "cls_market_emotion.up_down_dis.down_6",
        "cls_market_emotion.up_down_dis.down_8",
        "cls_market_emotion.up_down_dis.down_10",
        "kpl_up_down.rise_num",
        "kpl_up_down.fall_num",
        "speed",
        "col_04",
        "circulation_value",
        "col_10",
        "big_order_300w_net",
        "col_12",
        "total_value",
        "col_13",
        "pe_now",
        "col_15",
        "pe_next",
        "col_16",
        "bl",
        "strength",
        "col_02",
        "col_03",
        "col_05",
        "col_06",
        "col_07",
        "col_08",
        "institution_add",
        "col_14",
        "col_17",
        "col_18",
        "vol_ratio",
        "col_09",
        "qscln",
        "q_zrcs",
        "errcode",
        "plate_rotation_matrix.plates[].cells[].value",
        "kpl_up_down.__raw_response__.list.color",
        "plate_rotation_matrix.plates[].cells[].color",
    }
    errcode = market_sources_verified_fields["errcode"]
    assert errcode["canonical"] == "kpl_response_error_code"
    assert {(item["file"], item["path"]) for item in errcode["capture_evidence"]} == {
        (
            "docs/field_verification/20261016/raw_market_sources.json",
            "kpl_sentiment.__raw_response__.errcode",
        ),
        (
            "docs/field_verification/20261016/raw_market_sources.json",
            "kpl_up_down.__raw_response__.errcode",
        ),
        (
            "docs/field_verification/20261016/raw_market_sources.json",
            "kpl_broken_ratio.__raw_response__.errcode",
        ),
    }
    for code, path, matched_count in (
        ("Day", "kpl_sentiment.__raw_response__.info.[*].Day", 24),
        ("ZTJS", "kpl_up_down.__raw_response__.list.ZTJS", 25),
    ):
        row = market_sources_verified_fields[code]
        assert row["status_resolution"] == "verified_by_empirical_addendum"
        assert row["status_evidence"]["evidence_file"] == (
            "adjudications/20261127_market_sources_kpl_mirrors.md"
        )
        assert row["status_evidence"]["sample"]["matched_count"] == matched_count
        assert row["capture_evidence"] == [
            {
                "file": "docs/field_verification/20261016/raw_market_sources.json",
                "path": path,
            }
        ]
    for code, path, canonical in (
        (
            "qscln",
            "kpl_up_down.__raw_response__.list.qscln",
            "kpl_market_total_turnover_amount",
        ),
        (
            "q_zrcs",
            "kpl_up_down.__raw_response__.list.q_zrcs",
            "kpl_previous_session_market_total_turnover_amount",
        ),
    ):
        row = market_sources_verified_fields[code]
        assert row["canonical"] == canonical
        assert row["unit"] == "万元（MoodNumCount 原始整数）"
        assert row["status_resolution"] == "verified_by_empirical_addendum"
        assert row["status_evidence"]["evidence_file"] == (
            "adjudications/20261128_kpl_moodnumcount_amount_raw_alias_evidence.md"
        )
        assert row["status_evidence"]["sample"]["comparison_count"] == 8
        assert row["status_evidence"]["sample"]["matched_count"] == 8
        assert row["capture_evidence"] == [
            {
                "file": "docs/field_verification/20261016/raw_market_sources.json",
                "path": path,
            }
        ]
    moodnumcount_bl = market_sources_verified_fields["bl"]
    assert moodnumcount_bl["canonical"] == "kpl_market_total_turnover_change_pct"
    assert moodnumcount_bl["status_resolution"] == "verified_by_empirical_addendum"
    assert moodnumcount_bl["status_evidence"]["evidence_file"] == (
        "adjudications/20261128_kpl_moodnumcount_bl_evidence.md"
    )
    assert moodnumcount_bl["status_evidence"]["sample"]["comparison_count"] == 25
    assert moodnumcount_bl["status_evidence"]["sample"]["matched_count"] == 25
    assert moodnumcount_bl["capture_evidence"] == [
        {
            "file": "docs/field_verification/20261016/raw_market_sources.json",
            "path": "kpl_up_down.__raw_response__.list.bl",
        }
    ]
    for code, path, canonical in (
        (
            "SZJS",
            "kpl_up_down.__raw_response__.list.SZJS",
            "kpl_market_rise_stock_count",
        ),
        (
            "XDJS",
            "kpl_up_down.__raw_response__.list.XDJS",
            "kpl_market_fall_stock_count",
        ),
        (
            "DTJS",
            "kpl_up_down.__raw_response__.list.DTJS",
            "kpl_rise_fall_limit_down_stock_count",
        ),
    ):
        row = market_sources_verified_fields[code]
        assert row["canonical"] == canonical
        assert row["status_resolution"] == "verified_by_empirical_addendum"
        assert row["status_evidence"]["evidence_file"] == (
            "adjudications/20261128_kpl_moodnumcount_counts_evidence.md"
        )
        assert row["status_evidence"]["sample"]["comparison_count"] == 25
        assert row["status_evidence"]["sample"]["matched_count"] == 25
        assert row["capture_evidence"] == [
            {
                "file": "docs/field_verification/20261016/raw_market_sources.json",
                "path": path,
            }
        ]
    expected_kpl_paths = {
        "strength": "kpl_plate_strength.[*].strength",
        "col_02": "kpl_plate_strength.[*].raw_columns.col_02",
        "col_03": "kpl_plate_strength.[*].raw_columns.col_03",
        "col_05": "kpl_plate_strength.[*].raw_columns.col_05",
    }
    for code, path in expected_kpl_paths.items():
        row = market_sources_verified_fields[code]
        assert row["status_resolution"] == "verified_by_empirical_addendum"
        assert row["status_evidence"]["evidence_file"] == (
            "adjudications/20261124_kpl_plate_strength_empirical_semantics.md"
        )
        assert row["status_evidence"]["sample"]["comparison_count"] == 420
        assert row["status_evidence"]["sample"]["matched_count"] == 420
        assert row["capture_evidence"] == [
            {
                "file": "docs/field_verification/20261016/raw_market_sources.json",
                "path": path,
            }
        ]
    for code, path in {
        "vol_ratio": "kpl_plate_strength.[*].vol_ratio",
        "col_09": "kpl_plate_strength.[*].raw_columns.col_09",
    }.items():
        row = market_sources_verified_fields[code]
        assert row["canonical"] == "kpl_sector_volume_ratio"
        assert row["status_resolution"] == "verified_by_empirical_addendum"
        assert row["status_evidence"]["evidence_file"] == (
            "adjudications/20261128_kpl_plate_vol_ratio_semantics.md"
        )
        assert row["status_evidence"]["sample"]["comparison_count"] == 500
        assert row["status_evidence"]["sample"]["matched_count"] == 500
        assert row["capture_evidence"] == [
            {
                "file": "docs/field_verification/20261016/raw_market_sources.json",
                "path": path,
            }
        ]
    for code, canonical in (("col_17", "strength"), ("col_18", "change_pct")):
        row = market_sources_verified_fields[code]
        assert row["canonical"] == canonical
        assert row["status_resolution"] == "verified_by_empirical_addendum"
        assert row["status_evidence"]["sample"]["comparison_count"] == 500
        assert row["status_evidence"]["sample"]["matched_count"] == 500
        assert row["capture_evidence"] == [
            {
                "file": "docs/field_verification/20261016/raw_market_sources.json",
                "path": f"kpl_plate_strength.[*].raw_columns.{code}",
            }
        ]
    assert market_sources_verified_fields["col_17"]["status_evidence"]["evidence_file"] == (
        "adjudications/20261129_kpl_plate_col17_strength_evidence.md"
    )
    assert market_sources_verified_fields["col_18"]["status_evidence"]["evidence_file"] == (
        "adjudications/20261129_kpl_plate_col18_duplicate_evidence.md"
    )

    raw_net_alias = market_sources_verified_fields["col_06"]
    assert raw_net_alias["canonical"] == "kpl_sector_main_net"
    assert raw_net_alias["status_resolution"] == "verified_by_empirical_addendum"
    assert raw_net_alias["status_evidence"]["sample"]["comparison_count"] == 460
    assert raw_net_alias["status_evidence"]["sample"]["matched_count"] == 460
    assert raw_net_alias["capture_evidence"] == [
        {
            "file": "docs/field_verification/20261016/raw_market_sources.json",
            "path": "kpl_plate_strength.[*].raw_columns.col_06",
        }
    ]
    for code in ("col_07", "col_08"):
        row = market_sources_verified_fields[code]
        assert row["status_resolution"] == "verified_by_empirical_addendum"
        assert row["status_evidence"]["evidence_file"] == (
            "adjudications/20261126_kpl_sector_buy_sell_semantics.md"
        )
        assert row["status_evidence"]["sample"]["comparison_count"] == 460
        assert row["status_evidence"]["sample"]["matched_count"] == 460
        assert row["capture_evidence"] == [
            {
                "file": "docs/field_verification/20261016/raw_market_sources.json",
                "path": f"kpl_plate_strength.[*].raw_columns.{code}",
            }
        ]

    for code, path in {
        "institution_add": "kpl_plate_strength.[*].institution_add",
        "col_14": "kpl_plate_strength.[*].raw_columns.col_14",
    }.items():
        row = market_sources_verified_fields[code]
        assert row["canonical"] == "kpl_sector_institution_position_change_amount"
        assert row["unit"] == ""
        assert row["status_resolution"] == "verified_by_empirical_addendum"
        assert row["status_evidence"]["evidence_file"] == (
            "adjudications/20261126_kpl_institution_add_semantics.md"
        )
        assert row["status_evidence"]["sample"]["comparison_count"] == 460
        assert row["status_evidence"]["sample"]["matched_count"] == 460
        assert row["capture_evidence"] == [
            {
                "file": "docs/field_verification/20261016/raw_market_sources.json",
                "path": path,
            }
        ]

    unverified = [row for row in captured if row["status"] == "unverified"]
    expected_unverified = {
        ("财联社(cls)", "get_sector_heat[].is_new"),
        ("财联社(cls)", "get_sector_heat[].rank_change"),
        ("市场源(market_sources)", "col_11"),
        ("市场源(market_sources)", "kpl_broken_ratio.__raw_response__.ttag"),
        ("市场源(market_sources)", "kpl_sentiment.__raw_response__.ttag"),
        ("市场源(market_sources)", "kpl_up_down.__raw_response__.ttag"),
        (
            "市场源(market_sources)",
            "cls_market_emotion.limit_up_board.高度板.continuous_rate",
        ),
        (
            "市场源(market_sources)",
            "cls_market_emotion.up_down_dis.status",
        ),
        *{
            (
                "开盘红(Levistock适配)",
                f"GetPlateInfo_w38.HisLimitResumption.list[].StockList[][{slot}]",
            )
            for slot in (2, 3, 4, 5, 7, 8, 12, 13, 14, 15, 18, 19)
        },
    }
    assert {(row["source"], row["code"]) for row in unverified} == (
        expected_unverified | event_dc_unregistered
    )
    for row in unverified:
        assert row["status"] == "unverified"
        assert not row["canonical"]
        assert not row["meaning"]
        assert not row["unit"]
    for row in captured:
        assert row["capture_evidence"]
        for evidence in row["capture_evidence"]:
            assert set(evidence) == {"file", "path"}
            assert (Path(registry_parity.REPO_ROOT) / evidence["file"]).is_file()


def test_historical_meaning_withdrawal_remains_in_unknown_queue(tmp_path: Path):
    source = "东财-ulist239(np/get)"
    code = "f59"
    unknown_fields = tmp_path / "unknown_fields.md"
    unknown_fields.write_text(f"| {source} | `{code}` | 待核 |\n", encoding="utf-8")
    records = [
        {
            "source": source,
            "code": code,
            "status": "unverified",
            "status_resolution": "historical_meaning_withdrawn_unresolved",
            "canonical": "f59",
            "meaning": "",
            "unit": "",
        }
    ]

    candidates, problems = registry_parity._validated_unverified_candidates(
        set(), {(source, code)}, records, str(unknown_fields)
    )

    assert candidates == {(source, code)}
    assert problems == []


def test_unregistered_runtime_path_remains_in_unknown_queue(tmp_path: Path):
    source = "市场源(market_sources)"
    code = "plate_rotation_matrix.plates[].cells[].value"
    unknown_fields = tmp_path / "unknown_fields.md"
    unknown_fields.write_text(f"| {source} | `{code}` | 待核 |\n", encoding="utf-8")
    records = [
        {
            "source": source,
            "code": code,
            "status": "unverified",
            "status_resolution": "runtime_path_unregistered",
            "canonical": "",
            "meaning": "",
            "unit": "",
        }
    ]

    candidates, problems = registry_parity._validated_unverified_candidates(
        set(), {(source, code)}, records, str(unknown_fields)
    )

    assert candidates == {(source, code)}
    assert problems == []


def test_cls_shsz_turnover_semantics_are_registered_with_hashed_samples():
    registry = registry_parity.fra.load_registry()
    source = "市场源(market_sources)"
    fields = {(row["source"], row["code"]): row for row in registry["source_fields"]}
    evidence_rel = "docs/field_verification/adjudications/20261128_cls_shsz_turnover_semantics.md"
    evidence_path = Path(registry_parity.REPO_ROOT) / evidence_rel
    evidence_bytes = evidence_path.read_bytes()
    evidence_hash = hashlib.sha256(
        evidence_bytes.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    ).hexdigest()

    expected = {
        "shsz_balance": (
            "cls_shsz_turnover_amount",
            "万亿元文本（保留接口原始字符串）",
        ),
        "shsz_balance_change_px": (
            "cls_shsz_turnover_change_amount",
            "亿元文本（保留正负号和接口原始字符串）",
        ),
    }
    for code, (canonical, unit) in expected.items():
        row = fields[(source, code)]
        assert row["status"] == "verified"
        assert row["status_resolution"] == "verified_by_empirical_addendum"
        assert row["canonical"] == canonical
        assert row["unit"] == unit
        assert row["status_evidence"]["evidence_file"] == evidence_rel.removeprefix(
            "docs/field_verification/"
        )
        assert row["status_evidence"]["evidence_sha256"] == evidence_hash
        assert row["status_evidence"]["sample"]["comparison_count"] == 26
        assert row["status_evidence"]["sample"]["matched_count"] == 26
        assert row["status_evidence"]["sample"]["counterexample_count"] == 0

    preview_evidence_rel = (
        "docs/field_verification/adjudications/" "20261206_cls_preview_balance_semantics.md"
    )
    preview_evidence_path = Path(registry_parity.REPO_ROOT) / preview_evidence_rel
    preview_evidence_hash = hashlib.sha256(
        preview_evidence_path.read_bytes().replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    ).hexdigest()
    preview_expected = {
        "preview_balance": (
            "cls_shsz_forecast_turnover_amount",
            "万亿元文本（保留接口原始字符串）",
        ),
        "preview_balance_change_px": (
            "cls_shsz_forecast_turnover_change_amount",
            "亿元文本（保留正负号和接口原始字符串）",
        ),
    }
    for code, (canonical, unit) in preview_expected.items():
        row = fields[(source, code)]
        assert row["status"] == "verified"
        assert row["status_resolution"] == "verified_by_empirical_addendum"
        assert row["canonical"] == canonical
        assert row["unit"] == unit
        assert row["status_evidence"]["evidence_file"] == preview_evidence_rel.removeprefix(
            "docs/field_verification/"
        )
        assert row["status_evidence"]["evidence_sha256"] == preview_evidence_hash
        assert row["status_evidence"]["sample"]["comparison_count"] == 31
        assert row["status_evidence"]["sample"]["matched_count"] == 31
        assert row["status_evidence"]["sample"]["counterexample_count"] == 0

    audit_path = Path(registry_parity.REPO_ROOT) / (
        "docs/field_verification/research/20261128_cls_shsz_turnover_sample_audit.csv"
    )
    with audit_path.open(encoding="utf-8", newline="") as handle:
        audit_rows = list(csv.DictReader(handle))
    assert len(audit_rows) == 26
    assert all(row["change_exact_match"] == "true" for row in audit_rows)
    assert all(
        row["amount_comparison"] in {"exact_value", "within_raw_display_rounding_half_step"}
        for row in audit_rows
    )
    append_audit_path = Path(registry_parity.REPO_ROOT) / (
        "docs/field_verification/research/20261129_market_sources_raw_append_audit.json"
    )
    append_audit = json.loads(append_audit_path.read_text(encoding="utf-8"))
    for row in audit_rows:
        sample_dir = Path(registry_parity.REPO_ROOT) / "docs/field_verification" / row["folder"]
        raw_hash = hashlib.sha256((sample_dir / "raw_market_sources.json").read_bytes()).hexdigest()
        current_meta = json.loads((sample_dir / "meta.json").read_text(encoding="utf-8"))
        market_source = (current_meta.get("sources") or {}).get("market_sources") or {}
        # meta.json is intentionally gitignored and its derived validation sections may
        # be refreshed after this audit. Keep audit-time values as provenance and check
        # the live sidecar independently when a reviewed additive capture supersedes it.
        assert len(row["meta_sha256"]) == 64
        assert all(char in "0123456789abcdef" for char in row["meta_sha256"])
        if row["folder"] == append_audit["capture_directory"].removeprefix(
            "docs/field_verification/"
        ):
            assert row["raw_sha256"] == append_audit["baseline_raw_sha256"]
            assert raw_hash == append_audit["current_raw_sha256"]
            assert append_audit["pre_existing_source_data_branches_unchanged"] is True
            assert append_audit["new_response_path"] == "dragon_tiger_today[]"
            assert append_audit["new_response_row_count"] == 50
            assert append_audit["new_derived_root_path"] == "trade_date"
            assert append_audit["new_derived_root_value"] in {"2026-11-27", "20261127"}

            baseline_context = append_audit["baseline_metadata_context"]
            baseline_source = baseline_context["market_sources"]
            historical_meta_values = {
                "metadata_data_date": baseline_context.get("data_date") or "",
                "run_capture_date": baseline_context.get("capture_date") or "",
                "run_datetime": baseline_context.get("run_datetime") or "",
                "market_phase": baseline_source.get("data_market_phase")
                or baseline_context.get("market_phase")
                or "",
                "market_source_status": baseline_source.get("status") or "",
                "market_source_capture_date": baseline_source.get("source_capture_date") or "",
                "market_source_capture_started_at": baseline_source.get("source_capture_started_at")
                or "",
                "market_source_as_of_date": baseline_source.get("as_of_date") or "",
            }
            assert all(row[key] == value for key, value in historical_meta_values.items())

            current_context = append_audit["current_metadata_context"]
            current_source = current_context["market_sources"]
            current_meta_values = {
                "data_date": current_meta.get("data_date") or "",
                "capture_date": current_meta.get("capture_date") or "",
                "run_date": current_meta.get("run_date") or "",
                "run_datetime": current_meta.get("run_datetime") or "",
                "market_phase": current_meta.get("market_phase") or "",
                "market_source_status": market_source.get("status") or "",
                "market_source_capture_date": market_source.get("source_capture_date") or "",
                "market_source_capture_started_at": market_source.get("source_capture_started_at")
                or "",
                "market_source_as_of_date": market_source.get("as_of_date"),
                "market_source_data_market_phase": market_source.get("data_market_phase") or "",
                "market_source_n_error": market_source.get("n_error"),
            }
            expected_current_meta_values = {
                "data_date": current_context.get("data_date"),
                "capture_date": current_context.get("capture_date"),
                "run_date": current_context.get("run_date"),
                "run_datetime": current_context.get("run_datetime"),
                "market_phase": current_context.get("market_phase"),
                "market_source_status": current_source.get("status"),
                "market_source_capture_date": current_source.get("source_capture_date"),
                "market_source_capture_started_at": current_source.get("source_capture_started_at"),
                "market_source_as_of_date": current_source.get("as_of_date"),
                "market_source_data_market_phase": current_source.get("data_market_phase"),
                "market_source_n_error": current_source.get("n_error"),
            }
            assert current_meta_values == expected_current_meta_values

            raw_payload = json.loads((sample_dir / "raw_market_sources.json").read_text())
            for branch, expected_branch_hash in append_audit[
                "unchanged_branch_canonical_json_sha256"
            ].items():
                canonical_branch = json.dumps(
                    raw_payload[branch],
                    ensure_ascii=False,
                    sort_keys=True,
                    separators=(",", ":"),
                ).encode("utf-8")
                assert hashlib.sha256(canonical_branch).hexdigest() == expected_branch_hash
        else:
            assert row["raw_sha256"] == raw_hash
            current_meta_values = {
                "metadata_data_date": current_meta.get("data_date") or "",
                "market_phase": market_source.get("data_market_phase")
                or current_meta.get("market_phase")
                or "",
                "market_source_status": market_source.get("status") or "",
                "market_source_capture_date": market_source.get("source_capture_date") or "",
                "market_source_capture_started_at": market_source.get("source_capture_started_at")
                or "",
                "market_source_as_of_date": market_source.get("as_of_date") or "",
            }
            assert all(row[key] == value for key, value in current_meta_values.items())
            # A later selected-unit supplement can advance capture-wide timestamps
            # without refreshing market_sources. Its source-specific timestamps are
            # the authority for this source-local audit.
            capture_context_changed = (current_meta.get("capture_date") or "") != row[
                "run_capture_date"
            ] or (current_meta.get("run_datetime") or "") != row["run_datetime"]
            if capture_context_changed:
                assert any(
                    isinstance(source_entry, dict)
                    and source_entry.get("capture_scope") == "selected_units"
                    for source_entry in (current_meta.get("sources") or {}).values()
                )
            else:
                assert row["run_capture_date"] == (current_meta.get("capture_date") or "")
                assert row["run_datetime"] == (current_meta.get("run_datetime") or "")


def test_market_sources_sector_code_legacy_path_retires_to_current_kpl_route():
    registry = registry_parity.fra.load_registry()
    rows = {
        (row["source"], row["code"]): row
        for row in registry_parity.fra.source_field_records(registry)
    }
    legacy = rows[("市场源(market_sources)", "sector_code")]
    current = rows[("开盘啦(kpl_limit_up_detail)", "raw_columns.col_19")]

    assert legacy["status"] == "disproved"
    assert legacy["status_resolution"] == "retired_legacy_path"
    assert legacy["canonical"] == "sector_code"
    assert "开盘啦(kpl_limit_up_detail)::sector_code" in legacy["meaning"]
    assert legacy["superseded_status_evidence"]["status"] == "unverified"
    evidence = legacy["adjudication_evidence"]
    assert evidence["decision"] == "disproved"
    assert evidence["sample_floor"] == "2026-10-15"
    assert evidence["eligible_batch_count"] == 30
    assert evidence["raw_batch_count"] == 32
    assert all(Path(path).is_file() for path in evidence["evidence_files"])
    assert Path(evidence["decision_note"]).is_file()

    assert current["status"] == "verified"
    assert current["canonical"] == "sector_code"
    assert "KPL DailyLimitPerformance" in current["meaning"]
    assert current["status_evidence"]["evidence_basis"] == "empirical_source_field_semantics"
    assert current["status_evidence"]["evidence_file"] == (
        "research/20261211_market_sources_sector_code_round150.md"
    )
    assert current["status_evidence"]["sample"]["comparison_count"] == 2426
    assert current["status_evidence"]["sample"]["sample_trade_dates"][-1] == "2026-12-08"
