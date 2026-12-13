import json

import pytest

from scripts import public_web_adjudications as adjudications

SOURCE = "东财-push2(stock/get)"
PUSH2EX_SOURCE = "东财-push2ex"
EVENT_DC_IPO_SOURCE = "东财-event_dc(IPO发行记录)"
URLS = [
    "https://data.eastmoney.com/zjlx/000001.html",
    "https://data.eastmoney.com/zjlx/000002.html",
]


def _write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")


def _raw_payload(date_index):
    stocks = {}
    for index in range(1, 6):
        buy = "-" if index == 1 else index * 100 + date_index
        sell = index * 17 + date_index
        buy_value = 0 if buy == "-" else buy
        stocks[f"00000{index}"] = {"data": {"f147": buy, "f148": sell, "f149": buy_value - sell}}
    return {"stocks": stocks}


def test_public_page_observation_uses_exact_source_to_raw_file_route(tmp_path):
    sample_path = tmp_path / "docs" / "field_verification" / "20261109" / "raw_ulist239.json"
    _write_json(sample_path, {"stocks": {"600519": {"data": {"f45": 123.45}}}})

    assert (
        adjudications._raw_value(
            tmp_path,
            "东财-ulist239(np/get)",
            "20261109/raw_ulist239.json",
            "600519",
            "f45",
        )
        == 123.45
    )
    with pytest.raises(ValueError, match="must reference an archived raw_ulist239.json"):
        adjudications._raw_value(
            tmp_path,
            "东财-ulist239(np/get)",
            "20261109/raw_push2.json",
            "600519",
            "f45",
        )


def test_eventdc_ipo_public_observation_uses_exact_full_path_and_security_key(tmp_path):
    sample_path = tmp_path / "docs" / "field_verification" / "20261208" / "raw_event_dc.json"
    _write_json(
        sample_path,
        {
            "ipo_calendar": [
                {
                    "SECURITY_CODE": "000001",
                    "SECURITY_NAME_FULL": "平安银行股份有限公司",
                },
                {
                    "SECURITY_CODE": "000002",
                    "SECURITY_NAME_FULL": "万科企业股份有限公司",
                },
            ],
            "convertible_bonds": [
                {"SECURITY_CODE": "000001", "SECURITY_NAME_FULL": "wrong collection"}
            ],
        },
    )

    assert (
        adjudications._raw_value(
            tmp_path,
            EVENT_DC_IPO_SOURCE,
            "20261208/raw_event_dc.json",
            "000001",
            "ipo_calendar[].SECURITY_NAME_FULL",
        )
        == "平安银行股份有限公司"
    )
    with pytest.raises(ValueError, match=r"exact ipo_calendar\[\]\.FIELD path"):
        adjudications._raw_value(
            tmp_path,
            EVENT_DC_IPO_SOURCE,
            "20261208/raw_event_dc.json",
            "000001",
            "convertible_bonds[].SECURITY_NAME_FULL",
        )
    with pytest.raises(ValueError, match="must occur exactly once"):
        adjudications._raw_value(
            tmp_path,
            EVENT_DC_IPO_SOURCE,
            "20261208/raw_event_dc.json",
            "000003",
            "ipo_calendar[].SECURITY_NAME_FULL",
        )


def test_exchange_public_observation_resolves_branch_qualified_etf_fields(tmp_path):
    sample_path = tmp_path / "docs" / "field_verification" / "20261117" / "raw_etf.json"
    _write_json(
        sample_path,
        {
            "etf_sh": [{"code": "510001", "date": "2026-11-17"}],
            "etf_sz": [
                {"code": "158000", "listing_date": "2026-08-26"},
                {"code": "158001", "listing_date": "2026-08-27"},
            ],
        },
    )

    assert (
        adjudications._raw_value(
            tmp_path,
            "沪深交易所",
            "20261117/raw_etf.json",
            "158000",
            "etf_sz.listing_date",
        )
        == "2026-08-26"
    )
    with pytest.raises(ValueError, match="full etf_sh/etf_sz field path"):
        adjudications._raw_value(
            tmp_path,
            "沪深交易所",
            "20261117/raw_etf.json",
            "158000",
            "listing_date",
        )


def test_exchange_public_observation_host_allowlist_is_scoped_to_official_domains(tmp_path):
    lineage_path = tmp_path / "docs" / "field_verification" / "source_lineage.json"
    _write_json(
        lineage_path,
        {
            "sources": {
                "沪深交易所": {
                    "provider": "沪深交易所",
                    "independence_status": "confirmed",
                }
            }
        },
    )

    adjudications._validate_official_provider_urls(
        "沪深交易所", ["https://www.szse.cn/market/product/list/all/index.html"], tmp_path
    )
    with pytest.raises(ValueError, match="allowlisted official"):
        adjudications._validate_official_provider_urls(
            "沪深交易所", ["https://szse.example/market/product/list"], tmp_path
        )


def test_push2ex_public_observation_reads_catalogued_yesterday_pool(tmp_path):
    sample_path = tmp_path / "docs" / "field_verification" / "20261114" / "raw_push2ex.json"
    _write_json(
        sample_path,
        {
            "yesterday_limit_pool": [
                {"code": "000001", "y_first_seal": "093000", "y_limit_count": 2}
            ]
        },
    )

    assert (
        adjudications._raw_value(
            tmp_path,
            PUSH2EX_SOURCE,
            "20261114/raw_push2ex.json",
            "000001",
            "y_first_seal",
            "yesterday_limit_pool",
        )
        == "093000"
    )


def test_push2ex_upstream_public_observation_requires_exact_catalogued_alias(tmp_path):
    sample_path = tmp_path / "docs" / "field_verification" / "20261127" / "raw_push2ex.json"
    _write_json(
        sample_path,
        {
            "yesterday_limit_pool": [
                {"code": "000158", "y_first_seal": "100439", "y_limit_count": 1.0}
            ]
        },
    )

    assert (
        adjudications._raw_value(
            tmp_path,
            PUSH2EX_SOURCE,
            "20261127/raw_push2ex.json",
            "000158",
            "yfbt",
            raw_collection="yesterday_limit_pool",
            capture_field_code="y_first_seal",
        )
        == "100439"
    )
    with pytest.raises(ValueError, match="requires its catalogued capture_field_code"):
        adjudications._raw_value(
            tmp_path,
            PUSH2EX_SOURCE,
            "20261127/raw_push2ex.json",
            "000158",
            "yfbt",
            raw_collection="yesterday_limit_pool",
        )
    with pytest.raises(ValueError, match="not the catalogued mapping"):
        adjudications._raw_value(
            tmp_path,
            PUSH2EX_SOURCE,
            "20261127/raw_push2ex.json",
            "000158",
            "yfbt",
            raw_collection="yesterday_limit_pool",
            capture_field_code="y_limit_count",
        )


def test_push2ex_public_observation_corrects_combined_unverified_metadata(tmp_path):
    verification = tmp_path / "docs" / "field_verification"
    source_file = "20261127/raw_push2ex.json"
    official_url = "https://quote.eastmoney.com/ztb/detail#type=zrzt"
    sample_rows = [
        {"code": "000158", "y_first_seal": "100439", "y_limit_count": 1.0},
        {"code": "000530", "y_first_seal": "112318", "y_limit_count": 1.0},
        {"code": "002144", "y_first_seal": "094218", "y_limit_count": 2.0},
    ]
    _write_json(verification / source_file, {"yesterday_limit_pool": sample_rows})
    _write_json(
        verification / "source_lineage.json",
        {
            "sources": {
                PUSH2EX_SOURCE: {
                    "provider": "Eastmoney",
                    "independence_status": "confirmed",
                    "runtime_aliases": ["push2ex"],
                }
            }
        },
    )

    decisions = []
    for code, canonical, meaning, unit, capture_code in (
        (
            "yfbt",
            "yesterday_seal_time",
            "上一交易日封板时间；官网标签未区分首次或最终封板。",
            "HHMMSS",
            "y_first_seal",
        ),
        (
            "ylbc",
            "yesterday_consecutive_limit_up_count",
            "上一交易日连板数；首板记 1，N 连板记 N。",
            "板",
            "y_limit_count",
        ),
    ):
        observations = []
        for row in sample_rows:
            if code == "yfbt":
                raw_value = row[capture_code]
                display_value = (
                    f"{raw_value.zfill(6)[:2]}:{raw_value.zfill(6)[2:4]}:{raw_value.zfill(6)[4:6]}"
                )
                page_metric = "昨日涨停股池 > 昨日封板时间"
                observation = {
                    "raw_value": raw_value,
                    "display_value": display_value,
                    "display_unit": "HHMMSS",
                    "value_transform": "hhmmss",
                    "display_text": display_value,
                }
            else:
                raw_value = row[capture_code]
                display_value = int(raw_value)
                page_metric = "昨日涨停股池 > 昨日连板数"
                observation = {
                    "raw_value": raw_value,
                    "display_value": display_value,
                    "display_increment": 1,
                    "display_unit": "板",
                    "display_text": "首板" if display_value == 1 else f"{display_value}连板",
                }
            observations.append(
                {
                    "stock_code": row["code"],
                    "data_date": "20261127",
                    "page_data_date": "20261126",
                    "source_file": source_file,
                    "raw_collection": "yesterday_limit_pool",
                    "capture_field_code": capture_code,
                    **observation,
                    "page_url": official_url,
                    "page_metric": page_metric,
                    "missing_as_zero": False,
                }
            )
        decisions.append(
            {
                "id": f"20261127-push2ex-{code}",
                "action": "verify_public_web_observation",
                "verification_mode": "correct_existing_unverified",
                "target": {"source": PUSH2EX_SOURCE, "code": code},
                "previous_status": "unverified",
                "previous_status_resolution": "registry_status_only_single_source",
                "previous": {
                    "canonical": "yfbt / ylbc",
                    "meaning": "昨日首次封板时间 / 昨日连板数",
                    "unit": "HHMMSS / 板",
                },
                "previous_attribute_conflicts": {},
                "canonical": canonical,
                "meaning": meaning,
                "unit": unit,
                "rationale": (
                    "2026-11-27 东方财富官方昨日涨停股池页面的 65 条证券记录与该接口归档逐股匹配；"
                    "本决定抽取三只不同股票逐值复核。页面选择日为 2026-11-27，昨日字段对应前一交易日 "
                    "2026-11-26。上游键通过 CAPTURE_UNIT_CATALOG 中的精确映射与项目采集键对照。"
                ),
                "external_evidence": [official_url],
                "page_observations": observations,
            }
        )

    evidence_relative = "adjudications/public_web/20261127_push2ex_yesterday_fields.md"
    evidence_path = verification / evidence_relative
    evidence_path.parent.mkdir(parents=True, exist_ok=True)
    evidence_lines = ["# Push2EX yesterday pool public page observations"]
    for decision in decisions:
        code = decision["target"]["code"]
        for observation in decision["page_observations"]:
            normalized = {
                **observation,
                "display_value": str(observation["display_value"]),
            }
            if "display_increment" in normalized:
                normalized["display_increment"] = str(normalized["display_increment"])
            evidence_lines.append(
                adjudications._observation_evidence_line(PUSH2EX_SOURCE, code, normalized)
            )
    evidence_path.write_text("\n".join(evidence_lines) + "\n", encoding="utf-8")

    decision_relative = "adjudications/public_web/20261127_push2ex_yesterday_fields.json"
    document = {
        "schema_version": 1,
        "evidence_basis": "public_web_observation",
        "reviewer": "Codex evidence review",
        "reviewed_on": "2026-11-27",
        "evidence_file": evidence_relative,
        "formula_validation": None,
        "formula_validations": [],
        "decisions": decisions,
    }
    _write_json(verification / decision_relative, document)
    registry = {
        "source_fields": [
            {
                "source": PUSH2EX_SOURCE,
                "code": decision["target"]["code"],
                **decision["previous"],
                "status": "unverified",
                "status_resolution": "registry_status_only_single_source",
                "status_evidence": {
                    "reference_statuses": [],
                    "registry_aggregate_status": "unverified",
                    "values": ["unverified"],
                },
                "reference_evidence": [],
                "attribute_conflicts": {},
                "adjudications": [],
            }
            for decision in decisions
        ],
        "fields": [],
        "mappings": [],
    }

    updated, stats = adjudications.apply_public_web_observation_adjudications(
        registry, document, decision_relative, tmp_path
    )
    records = {row["code"]: row for row in updated["source_fields"]}
    assert records["yfbt"]["canonical"] == "yesterday_seal_time"
    assert records["ylbc"]["canonical"] == "yesterday_consecutive_limit_up_count"
    assert all(row["status"] == "verified" for row in records.values())
    assert stats["metadata_resolved"] == 2
    assert stats["mappings_added"] == 0
    assert adjudications.validate_registry_adjudications(updated, tmp_path) == []

    invalid_document = json.loads(json.dumps(document))
    invalid_document["decisions"][0]["page_observations"][0]["page_data_date"] = "20260230"
    with pytest.raises(ValueError, match="page_data_date must be YYYYMMDD"):
        adjudications.apply_public_web_observation_adjudications(
            registry, invalid_document, decision_relative, tmp_path
        )


@pytest.mark.parametrize(
    ("status", "resolution", "conflicts"),
    [
        ("verified", "matched", {}),
        ("unverified", "aggregate_status_scope_unresolved", {}),
        ("unverified", "registry_status_only_single_source", {"meaning": ["a", "b"]}),
    ],
)
def test_correct_existing_unverified_rejects_verified_aggregate_or_conflicted_rows(
    status, resolution, conflicts
):
    previous = {
        "canonical": "old_name",
        "meaning": "旧的完整释义",
        "unit": "旧单位",
    }
    after = {"canonical": "new_name", "meaning": "修正后的释义", "unit": "新单位"}
    row = {
        "code": "raw_code",
        "status": status,
        "status_resolution": resolution,
        **previous,
        "attribute_conflicts": conflicts,
    }
    decision = {
        "verification_mode": "correct_existing_unverified",
        "previous_status": status,
        "previous_status_resolution": resolution,
        "previous": previous,
        "previous_attribute_conflicts": conflicts,
    }

    with pytest.raises(
        ValueError, match="requires an unverified single-source field without conflicts"
    ):
        adjudications._validate_prior_state(row, decision, after)


def test_push2ex_observation_supports_exact_paths_and_formatted_times(tmp_path):
    verification = tmp_path / "docs" / "field_verification"
    source_file = "20261112/raw_push2ex.json"
    sample_path = verification / source_file
    rows = [
        {
            "code": "000001",
            "name": "测试甲",
            "turnover_rate": 0.9817042947,
            "first_limit_time": "92500",
        },
        {
            "code": "000002",
            "name": "测试乙",
            "turnover_rate": 1.2345,
            "first_limit_time": "93001",
        },
    ]
    _write_json(
        sample_path,
        {"limit_up_pool": rows, "limit_broken_pool": [], "limit_down_pool": []},
    )
    _write_json(
        verification / "source_lineage.json",
        {
            "sources": {
                PUSH2EX_SOURCE: {
                    "provider": "Eastmoney",
                    "independence_status": "confirmed",
                    "runtime_aliases": ["push2ex"],
                }
            }
        },
    )

    url = "https://quote.eastmoney.com/ztb/detail"
    observations = []
    time_rows = []
    turnover_rows = []
    code_rows = []
    name_rows = []
    for item, display_time, display_turnover in zip(
        rows, ("09:25:00", "09:30:01"), (0.98, 1.23), strict=True
    ):
        time_rows.append(
            {
                "stock_code": item["code"],
                "data_date": "20261112",
                "source_file": source_file,
                "raw_collection": "limit_up_pool",
                "raw_value": item["first_limit_time"],
                "display_value": display_time,
                "display_unit": "HHMMSS",
                "value_transform": "hhmmss",
                "page_url": url,
                "page_metric": "涨停股池 > 首次封板时间",
                "display_text": display_time,
                "missing_as_zero": False,
            }
        )
        turnover_rows.append(
            {
                "stock_code": item["code"],
                "data_date": "20261112",
                "source_file": source_file,
                "raw_collection": "limit_up_pool",
                "raw_value": item["turnover_rate"],
                "display_value": display_turnover,
                "display_increment": 0.01,
                "display_unit": "%",
                "page_url": url,
                "page_metric": "涨停股池 > 换手率",
                "display_text": f"{display_turnover:.2f}%",
                "missing_as_zero": False,
            }
        )
        for field_code, display_value, metric, target_rows in (
            ("code", item["code"], "涨停股池 > 代码", code_rows),
            ("name", item["name"], "涨停股池 > 名称", name_rows),
        ):
            target_rows.append(
                {
                    "stock_code": item["code"],
                    "data_date": "20261112",
                    "source_file": source_file,
                    "raw_collection": "limit_up_pool",
                    "raw_value": item[field_code],
                    "display_value": display_value,
                    "display_unit": "",
                    "value_transform": "exact_text",
                    "page_url": url,
                    "page_metric": metric,
                    "display_text": display_value,
                    "missing_as_zero": False,
                }
            )

    for code, canonical, meaning, unit, status_resolution, page_rows in (
        (
            "code",
            "stock_code",
            "六位 A 股证券代码字符串，对应官方涨停股池“代码”列。",
            "",
            "aggregate_status_scope_unresolved",
            code_rows,
        ),
        (
            "name",
            "stock_name",
            "东财涨停股池记录对应的证券简称，对应官方页面“名称”列。",
            "",
            "aggregate_status_scope_unresolved",
            name_rows,
        ),
        (
            "first_limit_time",
            "limit_pool_first_seal_time",
            "涨停股池当日首次封板时间；原始值按 HHMMSS 编码，官网显示为 HH:mm:ss。",
            "HHMMSS",
            "registry_status_only_single_source",
            time_rows,
        ),
        (
            "turnover_rate",
            "limit_pool_turnover_rate",
            "涨停股池显示的换手率，官网单位为百分比。",
            "%",
            "aggregate_status_scope_unresolved",
            turnover_rows,
        ),
    ):
        decision = {
            "id": f"20261114-push2ex-{code}",
            "action": "verify_public_web_observation",
            "verification_mode": "resolve_placeholders",
            "target": {"source": PUSH2EX_SOURCE, "code": code},
            "previous_status": "unverified",
            "previous_status_resolution": status_resolution,
            "previous": {"canonical": "", "meaning": "", "unit": ""},
            "previous_attribute_conflicts": {},
            "canonical": canonical,
            "meaning": meaning,
            "unit": unit,
            "rationale": "同一来源数据日两只股票的官网显示值与归档原始路径逐值对应。",
            "external_evidence": [url],
            "page_observations": page_rows,
        }
        observations.append(decision)

    evidence_file = "adjudications/public_web/20261114_push2ex_observations.md"
    evidence_path = verification / evidence_file
    evidence_path.parent.mkdir(parents=True, exist_ok=True)
    evidence_lines = ["# Push2EX official page observations"]
    for decision in observations:
        for observation in decision["page_observations"]:
            normalized = {
                **observation,
                "display_value": str(observation["display_value"]),
            }
            if "display_increment" in observation:
                normalized["display_increment"] = str(observation["display_increment"])
            evidence_lines.append(
                adjudications._observation_evidence_line(
                    PUSH2EX_SOURCE, decision["target"]["code"], normalized
                )
            )
    evidence_path.write_text("\n".join(evidence_lines) + "\n", encoding="utf-8")
    decision_path = "adjudications/public_web/20261114_push2ex_observations.json"
    document = {
        "schema_version": 1,
        "evidence_basis": "public_web_observation",
        "reviewer": "test reviewer",
        "reviewed_on": "2026-11-14",
        "evidence_file": evidence_file,
        "formula_validation": None,
        "formula_validations": [],
        "decisions": observations,
    }

    registry = {
        "source_fields": [
            {
                "source": PUSH2EX_SOURCE,
                "code": decision["target"]["code"],
                "canonical": "",
                "meaning": "",
                "unit": "",
                "status": "unverified",
                "status_resolution": decision["previous_status_resolution"],
                "status_evidence": {
                    "reference_statuses": [],
                    "registry_aggregate_status": "unverified",
                    "values": ["unverified"],
                },
                "reference_evidence": [],
                "attribute_conflicts": {},
                "attribute_ambiguities": {},
                "adjudications": [],
            }
            for decision in observations
        ],
        "fields": [],
        "mappings": [],
    }

    updated, stats = adjudications.apply_public_web_observation_adjudications(
        registry, document, decision_path, tmp_path
    )

    records = {row["code"]: row for row in updated["source_fields"]}
    assert records["code"]["status"] == "verified"
    assert records["name"]["status"] == "verified"
    assert records["first_limit_time"]["status"] == "verified"
    assert records["turnover_rate"]["status"] == "verified"
    assert stats["public_web_observation_verified"] == 4
    assert updated["mappings"] == []
    _write_json(tmp_path / "docs" / "field_verification" / decision_path, document)
    assert adjudications.validate_registry_adjudications(updated, tmp_path) == []

    invalid_document = json.loads(json.dumps(document))
    invalid_time = next(
        decision
        for decision in invalid_document["decisions"]
        if decision["target"]["code"] == "first_limit_time"
    )["page_observations"][0]
    invalid_time["display_value"] = "09:25:01"
    invalid_time["display_text"] = "09:25:01"
    with pytest.raises(ValueError, match="differs from the hhmmss transform"):
        adjudications.apply_public_web_observation_adjudications(
            registry, invalid_document, decision_path, tmp_path
        )


@pytest.mark.parametrize(
    ("field_code", "transform", "unit", "component_index"),
    [
        ("zt_continuous", "fraction_numerator", "板", 0),
        ("zt_days", "fraction_denominator", "天", 1),
    ],
)
def test_push2ex_fraction_component_observation_is_exact(
    tmp_path, field_code, transform, unit, component_index
):
    verification = tmp_path / "docs" / "field_verification"
    source_file = "20261112/raw_push2ex.json"
    url = "https://quote.eastmoney.com/ztb/detail"
    rows = [
        {"code": "000001", "zt_continuous": 5, "zt_days": 8},
        {"code": "000002", "zt_continuous": 2, "zt_days": 2},
    ]
    _write_json(verification / source_file, {"limit_up_pool": rows})
    _write_json(
        verification / "source_lineage.json",
        {
            "sources": {
                PUSH2EX_SOURCE: {
                    "provider": "Eastmoney",
                    "independence_status": "confirmed",
                    "runtime_aliases": ["push2ex"],
                }
            }
        },
    )

    page_observations = []
    for row in rows:
        fraction = f"{row['zt_continuous']}/{row['zt_days']}"
        component = int(fraction.split("/")[component_index])
        page_observations.append(
            {
                "stock_code": row["code"],
                "data_date": "20261112",
                "source_file": source_file,
                "raw_collection": "limit_up_pool",
                "raw_value": row[field_code],
                "display_value": component,
                "display_unit": "",
                "value_transform": transform,
                "page_url": url,
                "page_metric": "涨停股池 > 涨停统计",
                "display_text": fraction,
                "missing_as_zero": False,
            }
        )

    evidence_file = "adjudications/public_web/fraction_evidence.md"
    evidence_path = verification / evidence_file
    evidence_path.parent.mkdir(parents=True, exist_ok=True)
    evidence_lines = ["# Push2EX fraction component observations"]
    for observation in page_observations:
        normalized = {**observation, "display_value": str(observation["display_value"])}
        evidence_lines.append(
            adjudications._observation_evidence_line(PUSH2EX_SOURCE, field_code, normalized)
        )
    evidence_path.write_text("\n".join(evidence_lines) + "\n", encoding="utf-8")

    previous_resolution = "registry_status_only_single_source"
    decision = {
        "id": f"fraction-{field_code}",
        "action": "verify_public_web_observation",
        "verification_mode": "resolve_placeholders",
        "target": {"source": PUSH2EX_SOURCE, "code": field_code},
        "previous_status": "unverified",
        "previous_status_resolution": previous_resolution,
        "previous": {"canonical": "", "meaning": "", "unit": ""},
        "previous_attribute_conflicts": {},
        "canonical": f"test_{field_code}",
        "meaning": "测试统计分量含义。",
        "unit": unit,
        "rationale": "同一数据日的官方涨停统计分量与归档原始值逐项一致。",
        "external_evidence": [url],
        "page_observations": page_observations,
    }
    document = {
        "schema_version": 1,
        "evidence_basis": "public_web_observation",
        "reviewer": "test reviewer",
        "reviewed_on": "2026-11-14",
        "evidence_file": evidence_file,
        "formula_validation": None,
        "formula_validations": [],
        "decisions": [decision],
    }
    registry = {
        "source_fields": [
            {
                "source": PUSH2EX_SOURCE,
                "code": field_code,
                "canonical": "",
                "meaning": "",
                "unit": "",
                "status": "unverified",
                "status_resolution": previous_resolution,
                "status_evidence": {
                    "reference_statuses": [],
                    "registry_aggregate_status": "unverified",
                    "values": ["unverified"],
                },
                "reference_evidence": [],
                "attribute_conflicts": {},
                "attribute_ambiguities": {},
                "adjudications": [],
            }
        ],
        "fields": [],
        "mappings": [],
    }

    updated, stats = adjudications.apply_public_web_observation_adjudications(
        registry, document, "adjudications/public_web/fraction.json", tmp_path
    )
    record = updated["source_fields"][0]
    assert record["status"] == "verified"
    assert record["unit"] == unit
    assert stats["public_web_observation_verified"] == 1

    invalid_document = json.loads(json.dumps(document))
    invalid_observation = invalid_document["decisions"][0]["page_observations"][0]
    invalid_observation["display_value"] += 1
    with pytest.raises(ValueError, match="fraction component differs"):
        adjudications.apply_public_web_observation_adjudications(
            registry, invalid_document, "adjudications/public_web/fraction.json", tmp_path
        )


def test_push2ex_fraction_component_rejects_malformed_display_text(tmp_path):
    verification = tmp_path / "docs" / "field_verification"
    source_file = "20261112/raw_push2ex.json"
    _write_json(
        verification / source_file,
        {
            "limit_up_pool": [
                {"code": "000001", "zt_continuous": 5, "zt_days": 8},
                {"code": "000002", "zt_continuous": 2, "zt_days": 2},
            ]
        },
    )
    _write_json(
        verification / "source_lineage.json",
        {
            "sources": {
                PUSH2EX_SOURCE: {
                    "provider": "Eastmoney",
                    "independence_status": "confirmed",
                    "runtime_aliases": ["push2ex"],
                }
            }
        },
    )
    observation = {
        "stock_code": "000001",
        "data_date": "20261112",
        "source_file": source_file,
        "raw_collection": "limit_up_pool",
        "raw_value": 5,
        "display_value": 5,
        "display_unit": "",
        "value_transform": "fraction_numerator",
        "page_url": URLS[0],
        "page_metric": "涨停股池 > 涨停统计",
        "display_text": "5天/8板",
        "missing_as_zero": False,
    }
    second_observation = {
        **observation,
        "stock_code": "000002",
        "raw_value": 2,
        "display_value": 2,
        "display_text": "2/2",
    }
    with pytest.raises(ValueError, match="displayed integer pair X/Y"):
        adjudications._validate_observations(
            {
                "target": {"source": PUSH2EX_SOURCE, "code": "zt_continuous"},
                "unit": "板",
                "external_evidence": [URLS[0]],
                "page_observations": [observation, second_observation],
            },
            tmp_path,
            "",
        )


def _registry():
    records = []
    for code in ("f147", "f148", "f149"):
        conflict = {"canonical": [code, f"legacy-{code}"]}
        status = "conflict" if code == "f149" else "verified"
        resolution = "status_conflict" if code == "f149" else "matched"
        status_evidence = {
            "reference_statuses": ["verified"],
            "registry_aggregate_status": "unverified" if code == "f149" else "verified",
            "values": ["verified", "unverified"] if code == "f149" else ["verified"],
        }
        records.append(
            {
                "source": SOURCE,
                "code": code,
                "canonical": "",
                "meaning": "待破解",
                "unit": "元",
                "status": status,
                "status_resolution": resolution,
                "status_evidence": status_evidence,
                "reference_evidence": [{"status": "verified"}],
                "attribute_conflicts": conflict,
                "attribute_ambiguities": {},
                "adjudications": [],
            }
        )
    return {"source_fields": records, "fields": [], "mappings": []}


def _decision(code, meaning, canonical, url, page_label, obs):
    return {
        "id": f"20261109-{code}",
        "action": "verify_public_web_observation",
        "target": {"source": SOURCE, "code": code},
        "previous_status": "conflict" if code == "f149" else "verified",
        "previous_status_resolution": "status_conflict" if code == "f149" else "matched",
        "previous": {"canonical": "", "meaning": "待破解", "unit": "元"},
        "previous_attribute_conflicts": {"canonical": [code, f"legacy-{code}"]},
        "canonical": canonical,
        "meaning": meaning,
        "unit": "元",
        "rationale": "同日官方页面标签与至少两只股票的原始字段值对应；保留数据公式由多日样本复核。",
        "external_evidence": [url],
        "page_observations": obs,
    }


def _inputs(root):
    verification = root / "docs" / "field_verification"
    _write_json(
        verification / "source_lineage.json",
        {
            "sources": {
                SOURCE: {
                    "provider": "Eastmoney",
                    "independence_status": "confirmed",
                    "runtime_aliases": ["push2"],
                }
            }
        },
    )
    source_files = []
    numeric_samples = numeric_matches = dash_samples = dash_matches = 0
    for date_index, date_name in enumerate(("20261104", "20261105", "20261106"), start=1):
        relative = f"{date_name}/raw_push2.json"
        _write_json(verification / relative, _raw_payload(date_index))
        source_files.append(relative)
        for code, values in _raw_payload(date_index)["stocks"].items():
            data = values["data"]
            if data["f147"] == "-":
                dash_samples += 1
                dash_matches += int(data["f149"] == -data["f148"])
            else:
                numeric_samples += 1
                numeric_matches += int(data["f149"] == data["f147"] - data["f148"])

    observations = {}
    fields = {
        "f147": ("fund_small_buy", "小单买入金额", "小单 / 流入"),
        "f148": ("fund_small_sell", "小单卖出金额", "小单 / 流出"),
        "f149": ("fund_small_today", "小单净流入金额", "小单净流入"),
    }
    pages = [
        {"stock_code": "000001", "page_value": None, "page_text": None, "display_increment": 1},
        {"stock_code": "000002", "page_value": None, "page_text": None, "display_increment": 1},
    ]
    date_path = "20261106/raw_push2.json"
    latest = json.loads((verification / date_path).read_text(encoding="utf-8"))["stocks"]
    for field_code, (canonical, meaning, metric) in fields.items():
        page_rows = []
        for index, sample in enumerate(pages):
            stock_code = sample["stock_code"]
            raw_value = latest[stock_code]["data"][field_code]
            display_value = 0 if raw_value == "-" else raw_value
            display_text = str(display_value)
            page_rows.append(
                {
                    "stock_code": stock_code,
                    "data_date": "20261106",
                    "source_file": date_path,
                    "raw_value": raw_value,
                    "display_value": display_value,
                    "display_increment": sample["display_increment"],
                    "display_unit": "元",
                    "page_url": URLS[index],
                    "page_metric": metric,
                    "display_text": display_text,
                    "missing_as_zero": raw_value == "-",
                }
            )
        decision = _decision(field_code, meaning, canonical, URLS[0], metric, page_rows)
        decision["external_evidence"] = URLS
        observations[field_code] = decision

    memo_path = "adjudications/public_web/20261109_public_web_research.md"
    memo = verification / memo_path
    memo.parent.mkdir(parents=True, exist_ok=True)
    evidence_lines = ["# Official page observation evidence"]
    for code, decision in observations.items():
        evidence_lines.append(f"## {SOURCE}::{code}")
        for url in URLS:
            evidence_lines.append(url)
        for row in decision["page_observations"]:
            evidence_lines.extend(
                [row["stock_code"], row["data_date"], row["page_metric"], row["display_text"]]
            )
            normalized = {
                **row,
                "display_value": str(row["display_value"]),
                "display_increment": str(row["display_increment"]),
            }
            evidence_lines.append(
                adjudications._observation_evidence_line(SOURCE, code, normalized)
            )
    memo.write_text("\n".join(evidence_lines) + "\n", encoding="utf-8")
    formula = {
        "target_code": "f149",
        "left_code": "f147",
        "right_code": "f148",
        "operator": "-",
        "source_files": source_files,
        "numeric_samples": numeric_samples,
        "numeric_matches": numeric_matches,
        "dash_samples": dash_samples,
        "dash_matches": dash_matches,
        "distinct_dates": len(source_files),
        "distinct_stocks": 5,
    }
    reverse_formula = {
        "target_code": "f148",
        "left_code": "f147",
        "right_code": "f149",
        "operator": "-",
        "source_files": source_files,
        "numeric_samples": numeric_samples,
        "numeric_matches": numeric_matches,
        "dash_samples": dash_samples,
        "dash_matches": dash_matches,
        "distinct_dates": len(source_files),
        "distinct_stocks": 5,
    }
    document = {
        "schema_version": 1,
        "evidence_basis": "public_web_observation",
        "reviewer": "test reviewer",
        "reviewed_on": "2026-11-09",
        "evidence_file": memo_path,
        "formula_validation": formula,
        "formula_validations": [reverse_formula],
        "decisions": list(observations.values()),
    }
    decision_path = "adjudications/public_web/20261109_push2_fund_flow.json"
    _write_json(verification / decision_path, document)
    return _registry(), document, decision_path, memo_path


def test_public_page_observations_resolve_source_semantics_without_cross_source_mapping(tmp_path):
    registry, document, decision_path, _ = _inputs(tmp_path)

    updated, stats = adjudications.apply_public_web_observation_adjudications(
        registry, document, decision_path, tmp_path
    )

    records = {row["code"]: row for row in updated["source_fields"]}
    assert records["f147"]["canonical"] == "fund_small_buy"
    assert records["f148"]["canonical"] == "fund_small_sell"
    assert records["f149"]["canonical"] == "fund_small_today"
    assert all(row["status"] == "verified" for row in records.values())
    assert all(
        row["status_resolution"] == "verified_by_public_web_observation" for row in records.values()
    )
    assert all(row["attribute_conflicts"] == {} for row in records.values())
    assert updated["mappings"] == []
    assert stats["public_web_observation_verified"] == 3
    assert stats["status_conflicts_resolved"] == 1
    assert stats["mappings_added"] == 0


def test_public_page_observation_can_confirm_existing_metadata_without_changing_it(tmp_path):
    registry, document, decision_path, _ = _inputs(tmp_path)
    row = next(item for item in registry["source_fields"] if item["code"] == "f147")
    metadata = {
        "canonical": "fund_small_buy",
        "meaning": "小单买入金额",
        "unit": "元",
    }
    row.update(
        {
            **metadata,
            "status": "unverified",
            "status_resolution": "registry_status_only_single_source",
            "attribute_conflicts": {},
            "reference_evidence": [{"status": "unverified"}],
        }
    )
    row["status_evidence"].update(
        {
            "reference_statuses": ["unverified"],
            "registry_aggregate_status": "unverified",
            "values": ["unverified"],
        }
    )
    decision = next(item for item in document["decisions"] if item["target"]["code"] == "f147")
    decision.update(
        {
            "verification_mode": "confirm_existing",
            "previous_status": "unverified",
            "previous_status_resolution": "registry_status_only_single_source",
            "previous": metadata.copy(),
            "previous_attribute_conflicts": {},
            **metadata,
        }
    )
    _write_json(tmp_path / "docs" / "field_verification" / decision_path, document)

    updated, stats = adjudications.apply_public_web_observation_adjudications(
        registry, document, decision_path, tmp_path
    )
    confirmed = next(item for item in updated["source_fields"] if item["code"] == "f147")
    record = confirmed["adjudications"][-1]
    assert {key: confirmed[key] for key in metadata} == metadata
    assert confirmed["status"] == "verified"
    assert confirmed["status_resolution"] == "verified_by_public_web_observation"
    assert record["verification_mode"] == "confirm_existing"
    assert record["metadata_change"] == {"before": metadata, "after": metadata}
    assert stats["metadata_confirmed"] == 1
    assert stats["metadata_resolved"] == 2
    assert adjudications.validate_registry_adjudications(updated, tmp_path) == []

    repeated, repeat_stats = adjudications.apply_public_web_observation_adjudications(
        updated, document, decision_path, tmp_path
    )
    assert repeated == updated
    assert repeat_stats["already_applied"] == 3

    record["verification_mode"] = "resolve_placeholders"
    assert any(
        "registry public-page adjudication differs from decision metadata" in problem
        for problem in adjudications.validate_registry_adjudications(updated, tmp_path)
    )


def test_public_page_observation_confirm_existing_rejects_metadata_changes(tmp_path):
    registry, document, decision_path, _ = _inputs(tmp_path)
    row = next(item for item in registry["source_fields"] if item["code"] == "f147")
    metadata = {
        "canonical": "fund_small_buy",
        "meaning": "小单买入金额",
        "unit": "元",
    }
    row.update(
        {
            **metadata,
            "status": "unverified",
            "status_resolution": "registry_status_only_single_source",
            "attribute_conflicts": {},
            "reference_evidence": [{"status": "unverified"}],
        }
    )
    decision = next(item for item in document["decisions"] if item["target"]["code"] == "f147")
    decision.update(
        {
            "verification_mode": "confirm_existing",
            "previous_status": "unverified",
            "previous_status_resolution": "registry_status_only_single_source",
            "previous": metadata.copy(),
            "previous_attribute_conflicts": {},
            **metadata,
        }
    )
    decision["meaning"] = "不同含义"
    _write_json(tmp_path / "docs" / "field_verification" / decision_path, document)

    with pytest.raises(ValueError, match="requires unchanged canonical, meaning, and unit"):
        adjudications.apply_public_web_observation_adjudications(
            registry, document, decision_path, tmp_path
        )


def test_public_page_observation_is_idempotent_and_parity_validates_it(tmp_path):
    registry, document, decision_path, _ = _inputs(tmp_path)
    once, _ = adjudications.apply_public_web_observation_adjudications(
        registry, document, decision_path, tmp_path
    )
    twice, stats = adjudications.apply_public_web_observation_adjudications(
        once, document, decision_path, tmp_path
    )

    assert twice == once
    assert stats["already_applied"] == 3
    assert adjudications.validate_registry_adjudications(once, tmp_path) == []
    f148 = next(item for item in once["source_fields"] if item["code"] == "f148")
    f149 = next(item for item in once["source_fields"] if item["code"] == "f149")
    assert f148["adjudications"][-1]["formula_validation"]["target_code"] == "f148"
    assert f149["adjudications"][-1]["formula_validation"]["target_code"] == "f149"


def test_public_page_observation_rejects_raw_sample_mismatch(tmp_path):
    registry, document, decision_path, _ = _inputs(tmp_path)
    document["decisions"][0]["page_observations"][0]["raw_value"] = 999

    with pytest.raises(ValueError, match="differs from archived"):
        adjudications.apply_public_web_observation_adjudications(
            registry, document, decision_path, tmp_path
        )


def test_public_page_observation_rejects_non_https_or_unrounded_match(tmp_path):
    registry, document, decision_path, _ = _inputs(tmp_path)
    document["decisions"][0]["external_evidence"] = ["http://data.example.test/stock"]

    with pytest.raises(ValueError, match="HTTPS"):
        adjudications.apply_public_web_observation_adjudications(
            registry, document, decision_path, tmp_path
        )

    registry, document, decision_path, _ = _inputs(tmp_path / "rounding")
    document["decisions"][0]["page_observations"][1]["display_value"] = 1000
    with pytest.raises(ValueError, match="rounding precision"):
        adjudications.apply_public_web_observation_adjudications(
            registry, document, decision_path, tmp_path / "rounding"
        )


def test_public_page_observation_supports_explicit_unit_conversion_and_parity(tmp_path):
    registry, document, decision_path, memo_path = _inputs(tmp_path)
    document["formula_validation"] = None
    document["formula_validations"] = []
    decision = next(item for item in document["decisions"] if item["target"]["code"] == "f147")
    sample_path = tmp_path / "docs" / "field_verification" / "20261106" / "raw_push2.json"
    payload = json.loads(sample_path.read_text(encoding="utf-8"))
    raw_values = {"000001": 123456789, "000002": 987654321}
    for stock_code, raw_value in raw_values.items():
        payload["stocks"][stock_code]["data"]["f147"] = raw_value
    _write_json(sample_path, payload)

    evidence_lines = []
    for observation in decision["page_observations"]:
        raw_value = raw_values[observation["stock_code"]]
        display_value = "1.2" if observation["stock_code"] == "000001" else "9.9"
        observation.update(
            {
                "raw_value": raw_value,
                "display_value": display_value,
                "display_increment": "0.1",
                "display_unit": "亿元",
                "raw_to_display_factor": "0.00000001",
                "display_text": f"{display_value}亿元",
                "missing_as_zero": False,
            }
        )
        normalized = {
            **observation,
            "display_value": str(adjudications._decimal(display_value, "display_value")),
            "display_increment": str(adjudications._decimal("0.1", "display_increment")),
            "raw_to_display_factor": "0.00000001",
        }
        evidence_lines.append(adjudications._observation_evidence_line(SOURCE, "f147", normalized))

    evidence_path = tmp_path / "docs" / "field_verification" / memo_path
    evidence_path.write_text(
        evidence_path.read_text(encoding="utf-8") + "\n" + "\n".join(evidence_lines),
        encoding="utf-8",
    )
    _write_json(tmp_path / "docs" / "field_verification" / decision_path, document)

    updated, _ = adjudications.apply_public_web_observation_adjudications(
        registry, document, decision_path, tmp_path
    )
    adjudicated = next(item for item in updated["source_fields"] if item["code"] == "f147")
    assert all(
        item["raw_to_display_factor"] == "0.00000001"
        for item in adjudicated["adjudications"][-1]["page_observations"]
    )
    assert adjudications.validate_registry_adjudications(updated, tmp_path) == []


def test_public_page_observation_requires_a_positive_conversion_factor_for_different_units(
    tmp_path,
):
    registry, document, decision_path, _ = _inputs(tmp_path)
    decision = next(item for item in document["decisions"] if item["target"]["code"] == "f147")
    decision["page_observations"][0]["display_unit"] = "亿元"
    with pytest.raises(ValueError, match="require raw_to_display_factor"):
        adjudications.apply_public_web_observation_adjudications(
            registry, document, decision_path, tmp_path
        )

    registry, document, decision_path, _ = _inputs(tmp_path / "nonpositive")
    decision = next(item for item in document["decisions"] if item["target"]["code"] == "f147")
    decision["page_observations"][0]["display_unit"] = "亿元"
    decision["page_observations"][0]["raw_to_display_factor"] = "0"
    with pytest.raises(ValueError, match="must be positive"):
        adjudications.apply_public_web_observation_adjudications(
            registry, document, decision_path, tmp_path / "nonpositive"
        )


def test_public_page_observation_cannot_resolve_meaning_or_unit_conflicts(tmp_path):
    registry, document, decision_path, _ = _inputs(tmp_path)
    record = registry["source_fields"][0]
    record["attribute_conflicts"] = {"meaning": ["小单买入", "买入"]}
    document["decisions"][0]["previous_attribute_conflicts"] = record["attribute_conflicts"]

    with pytest.raises(ValueError, match="cannot resolve meaning or unit conflicts"):
        adjudications.apply_public_web_observation_adjudications(
            registry, document, decision_path, tmp_path
        )


def test_public_page_observation_rejects_unallowlisted_host_and_unlinked_evidence(tmp_path):
    registry, document, decision_path, _ = _inputs(tmp_path)
    document["decisions"][0]["external_evidence"] = ["https://evil.example/stock/000001"]
    with pytest.raises(ValueError, match="allowlisted official"):
        adjudications.apply_public_web_observation_adjudications(
            registry, document, decision_path, tmp_path
        )

    registry, document, decision_path, memo_path = _inputs(tmp_path / "evidence")
    memo = tmp_path / "evidence" / "docs" / "field_verification" / memo_path
    memo.write_text("# Same page values but no structured observation links\n", encoding="utf-8")
    with pytest.raises(ValueError, match="exact structured observation"):
        adjudications.apply_public_web_observation_adjudications(
            registry, document, decision_path, tmp_path / "evidence"
        )


def test_public_page_observation_cannot_change_known_unit_or_hide_bad_conflict_shape(tmp_path):
    registry, document, decision_path, _ = _inputs(tmp_path)
    decision = document["decisions"][0]
    decision["unit"] = "万元"
    evidence_path = tmp_path / "docs" / "field_verification" / document["evidence_file"]
    evidence_lines = []
    for observation in decision["page_observations"]:
        observation["display_unit"] = "万元"
        normalized = {
            **observation,
            "display_value": str(observation["display_value"]),
            "display_increment": str(observation["display_increment"]),
        }
        evidence_lines.append(adjudications._observation_evidence_line(SOURCE, "f147", normalized))
    evidence_path.write_text(
        evidence_path.read_text(encoding="utf-8") + "\n" + "\n".join(evidence_lines),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="cannot overwrite an established unit"):
        adjudications.apply_public_web_observation_adjudications(
            registry, document, decision_path, tmp_path
        )

    registry, document, decision_path, _ = _inputs(tmp_path / "status")
    row = next(item for item in registry["source_fields"] if item["code"] == "f149")
    row["status_evidence"]["values"] = None
    with pytest.raises(ValueError, match="cannot resolve this status conflict"):
        adjudications.apply_public_web_observation_adjudications(
            registry, document, decision_path, tmp_path / "status"
        )


def test_public_page_observation_can_resolve_aggregate_status_conflict_without_attribute_conflict(
    tmp_path,
):
    registry, document, decision_path, _ = _inputs(tmp_path)
    row = next(item for item in registry["source_fields"] if item["code"] == "f149")
    decision = next(item for item in document["decisions"] if item["target"]["code"] == "f149")
    row["attribute_conflicts"] = {}
    decision["previous_attribute_conflicts"] = {}
    _write_json(
        tmp_path / "docs" / "field_verification" / decision_path,
        document,
    )

    updated, stats = adjudications.apply_public_web_observation_adjudications(
        registry, document, decision_path, tmp_path
    )
    resolved = next(item for item in updated["source_fields"] if item["code"] == "f149")
    assert resolved["status"] == "verified"
    assert resolved["attribute_conflicts"] == {}
    assert stats["status_conflicts_resolved"] == 1
    assert adjudications.validate_registry_adjudications(updated, tmp_path) == []


def test_formula_validations_must_match_one_decision_target(tmp_path):
    registry, document, decision_path, _ = _inputs(tmp_path)
    document["formula_validations"].append(document["formula_validations"][0].copy())
    with pytest.raises(ValueError, match="duplicate formula validation target"):
        adjudications.apply_public_web_observation_adjudications(
            registry, document, decision_path, tmp_path
        )

    registry, document, decision_path, _ = _inputs(tmp_path / "unmatched")
    formula = document["formula_validations"][0]
    formula.update(
        {
            "target_code": "f999",
            "left_code": "f148",
            "right_code": "f149",
            "operator": "+",
            "numeric_samples": 15,
            "numeric_matches": 15,
            "dash_samples": 0,
            "dash_matches": 0,
        }
    )
    for source_file in formula["source_files"]:
        sample_path = tmp_path / "unmatched" / "docs" / "field_verification" / source_file
        payload = json.loads(sample_path.read_text(encoding="utf-8"))
        for stock in payload["stocks"].values():
            stock["data"]["f999"] = stock["data"]["f148"] + stock["data"]["f149"]
        _write_json(sample_path, payload)
    with pytest.raises(
        ValueError, match="formula validation target must match exactly one decision"
    ):
        adjudications.apply_public_web_observation_adjudications(
            registry, document, decision_path, tmp_path / "unmatched"
        )


def test_registry_parity_detects_audit_observation_tampering(tmp_path):
    registry, document, decision_path, _ = _inputs(tmp_path)
    updated, _ = adjudications.apply_public_web_observation_adjudications(
        registry, document, decision_path, tmp_path
    )
    f149 = next(item for item in updated["source_fields"] if item["code"] == "f149")
    assert "formula_validation" in f149["adjudications"][-1]
    f147 = next(item for item in updated["source_fields"] if item["code"] == "f147")
    assert "formula_validation" not in f147["adjudications"][-1]
    f147["adjudications"][-1]["page_observations"][0]["display_value"] = "999999"
    assert any(
        "observations differ from decision evidence" in problem
        for problem in adjudications.validate_registry_adjudications(updated, tmp_path)
    )


def test_formula_validation_rejects_empty_sample_files_and_parity_reports_malformed_snapshots(
    tmp_path,
):
    registry, document, decision_path, _ = _inputs(tmp_path)
    empty_sample = "20261107/raw_push2.json"
    _write_json(tmp_path / "docs" / "field_verification" / empty_sample, {"stocks": {}})
    document["formula_validation"]["source_files"].append(empty_sample)
    document["formula_validation"]["distinct_dates"] += 1
    with pytest.raises(ValueError, match="contains no formula rows"):
        adjudications.apply_public_web_observation_adjudications(
            registry, document, decision_path, tmp_path
        )

    registry, document, decision_path, _ = _inputs(tmp_path / "tampered")
    updated, _ = adjudications.apply_public_web_observation_adjudications(
        registry, document, decision_path, tmp_path / "tampered"
    )
    f147 = next(item for item in updated["source_fields"] if item["code"] == "f147")
    f147["adjudications"][-1]["metadata_change"] = "malformed"
    assert any(
        "public-page adjudication invalid" in problem
        for problem in adjudications.validate_registry_adjudications(updated, tmp_path / "tampered")
    )
