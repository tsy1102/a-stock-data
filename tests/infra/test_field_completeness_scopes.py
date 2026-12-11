"""Regression tests for Markdown source scoping in the field registry audit."""

import importlib

import pytest


def test_unmapped_sibling_isolated_and_markdown_child_inherits(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend("scripts")
    afc = importlib.import_module("audit_field_completeness")
    dictionary = tmp_path / "field_dict.md"
    dictionary.write_text(
        "### Source A\nparent-token\n#### Child section\nchild-token\n"
        "### Unmapped sibling\nforeign-token\n### Source B\nother-token\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(afc, "DICT", str(dictionary))
    source_by_title = {"Source A": ["A"], "Source B": ["B"]}
    monkeypatch.setattr(afc, "section_to_sources", lambda title: source_by_title.get(title, []))
    monkeypatch.setattr(
        afc,
        "reg_tokens_for_section",
        lambda source, text: {line.strip() for line in text.splitlines() if line.strip()},
    )

    registered = afc.registered_field_sets()

    assert registered["A"] == {"parent-token", "child-token"}
    assert registered["B"] == {"other-token"}
    assert "foreign-token" not in registered["A"]


def test_known_same_level_field_sections_have_explicit_source_maps(monkeypatch):
    monkeypatch.syspath_prepend("scripts")
    afc = importlib.import_module("audit_field_completeness")

    assert afc.section_to_sources("12.8.3.1 datacenter 北向持股 + 两融衍生字段补录") == [
        "东财-datacenter(英文键)"
    ]
    assert "东财-热榜(em_hot)" not in afc.section_to_sources("12.8.12b THS SDK（已退役）")
    assert afc.section_to_sources("12.8.2 东财 push2 历史资金流（120 日，日级）✅") == []
    assert afc.section_to_sources("12.21 开盘啦 App 数据解析工具") == []
    assert afc.section_to_sources("12.17 KPL 开盘啦（longhuvip.com 私有 API）") == ["开盘啦(kpl)"]
    assert afc.section_to_sources("12.21.1 ZhiShuStockList_W8 个股详情完整 63 字段定义表") == [
        "开盘啦(kpl_w8)"
    ]
    gm = importlib.import_module("gen_field_matrix")
    assert (
        gm.sec_to_source("12.21.1 ZhiShuStockList_W8 个股详情完整 63 字段定义表")
        == "开盘啦(kpl_w8)"
    )
    assert gm.sec_to_source("12.17 KPL 开盘啦 longhuvip.com 私有 API") == "开盘啦(kpl)"
    assert gm.sec_to_source("12.17.2 KPL-post 66 接口抓包文档核对") == "开盘啦(kpl)"
    assert gm.sec_to_source("12.4 TDX F10 与 KPL 参考字段交叉说明") == "TDX-0x0010/F10"
    assert afc.section_to_sources("12.8.14 新浪（行情/三表/期权/资金流备胎）") == ["新浪(扩展API)"]
    sina_table = "| field | meaning |\n|:--|:--|\n| ask_vol/ask/last/bid | 盘口价量 |\n"
    assert {"ask_vol", "ask", "last", "bid"} <= afc.reg_tokens_for_section(
        "新浪(扩展API)", sina_table
    )
    kpl_table = (
        "| 索引 | 字段名 | 含义 | 对应项目字段 |\n"
        "|:--:|:--|:--|:--|\n"
        "| [0] | code | 股票代码 | code |\n"
        "| [1] | volRatio | 量比 | volume_ratio(tx49) |\n"
    )
    assert afc.reg_tokens_for_section("开盘啦(kpl)", kpl_table) == {"code", "volRatio"}
    assert afc.reg_tokens_for_section("开盘啦(kpl_w8)", kpl_table) == {"code", "volRatio"}
    kpl_w8_reference_text = """
| 字段名 | 含义 |
|:--|:--|
| Day | 响应数据日期 |
| pe_dynamic | 动态市盈率（push2 f162） |
| pe_static | 静态市盈率（push2 f163） |
"""
    assert afc.reg_tokens_for_section("开盘啦(kpl_w8)", kpl_w8_reference_text) == {
        "Day",
        "pe_dynamic",
        "pe_static",
    }
    eltdx_tokens = afc.reg_tokens_for_section(
        "TDX-eltdx(适配层)",
        "| field |\n|:--|\n| adjust |\n| period |\n| limit_up_price |\n| locked_amount |\n",
    )
    assert {"limit_up_price", "locked_amount"} <= eltdx_tokens
    assert not {"adjust", "period"} & eltdx_tokens

    finance_path = "finance_batch[].fa_qi_ren_fa_ren_gu_raw_float"
    monkeypatch.setitem(afc.RAW_FIELD_KEYS, "TDX-eltdx(适配层)", set())
    finance_table = f"| field | meaning |\n|:--|:--|\n| {finance_path} | 发起人法人股 |\n"
    assert finance_path in afc.reg_tokens_for_section("TDX-eltdx(适配层)", finance_table)
    extractor = importlib.import_module("extract_registry")
    assert extractor.cell_token(finance_path, "TDX-eltdx(适配层)") == finance_path


def test_positional_source_fields_ignore_cross_provider_index_citations(monkeypatch):
    monkeypatch.syspath_prepend("scripts")
    afc = importlib.import_module("audit_field_completeness")
    sina_section = """
| 索引 | 含义 | 验证依据 |
|:--:|:--|:--|
| [33] | 逐笔成交串 | 与腾讯 [58]/[59] 逐值核对 |
| [34]-[38] | 北交所扩展槽 | 暂未解释 |

本段也引用腾讯 [58]/[59]，这些不是新浪字段。
"""
    tencent_section = """
| 索引 | 含义 | 验证依据 |
|:--:|:--|:--|
| [58] | 最新逐笔成交金额 | 与新浪 [33] 逐值核对 |
| [59] | 最新逐笔成交量 | 与新浪 [33] 逐值核对 |
"""
    zhb_section = """
| **[4]** | 日期 | 本地文本提及腾讯 [58] |
"""

    assert afc.reg_tokens_for_section("新浪(hq.sinajs)", sina_section) == {
        f"[{index}]" for index in range(33, 39)
    }
    assert afc.reg_tokens_for_section("腾讯(qt.gtimg)", tencent_section) == {"[58]", "[59]"}
    assert afc.reg_tokens_for_section("ZHB-tipinfo", zhb_section) == {"[4]"}


def test_sina_registry_scope_matches_captured_route_slots():
    import importlib

    afc = importlib.import_module("audit_field_completeness")
    registered = afc.registered_field_sets()
    registry_registered = afc.registry_field_sets()

    assert {f"[{index}]" for index in range(34, 39)} <= registered["新浪(hq.sinajs)"]
    assert not {"[58]", "[59]"} & registered["新浪(hq.sinajs)"]
    assert {"[58]", "[59]"} <= registered["腾讯(qt.gtimg)"]
    assert registry_registered is not None
    assert {f"[{index}]" for index in range(34, 39)} <= registry_registered["新浪(hq.sinajs)"]
    assert not {"[58]", "[59]"} & registry_registered["新浪(hq.sinajs)"]


def test_eastmoney_flow_daykline_fields_do_not_pollute_stock_get_identity(monkeypatch):
    monkeypatch.syspath_prepend("scripts")
    afc = importlib.import_module("audit_field_completeness")

    registered = afc.registered_field_sets()

    assert "f61" not in registered["东财-push2(stock/get)"]
    assert "f63" not in registered["东财-push2(stock/get)"]
    assert "f61" in registered["东财-em_kline_f61"]
    assert registered["东财-资金流(em_fund_flow)"] == {f"f{code}" for code in range(135, 150)}


def test_eastmoney_kline_registry_uses_its_own_fields2_table(monkeypatch):
    monkeypatch.syspath_prepend("scripts")
    afc = importlib.import_module("audit_field_completeness")
    section = """K-line endpoint warning: real-time push2 fields2 f43..f85 reuse codes differently.

| fields2 列 | meaning | unit |
|:---|:---|:---|
| f51 | date | YYYY-MM-DD |
| f59 | change pct | % |
| f61 | turnover | % |

| other endpoint | meaning |
|:---|:---|
| push2 f168 | turnover snapshot |
"""

    assert afc.reg_tokens_for_section("东财-em_kline_f61", section) == {
        "f51",
        "f59",
        "f61",
    }
    assert afc.registered_field_sets()["东财-em_kline_f61"] == {
        f"f{code}" for code in range(51, 62)
    }


def test_tdx_quote_raw_capture_container_is_not_a_registry_field(monkeypatch):
    monkeypatch.syspath_prepend("scripts")
    afc = importlib.import_module("audit_field_completeness")
    monkeypatch.setitem(afc.RAW_FIELD_KEYS, "TDX(双命名源)", {"quote_raw", "price"})
    monkeypatch.setitem(afc.CANON_ALIASES, "TDX(双命名源)", set())

    tokens = afc.reg_tokens_for_section("TDX(双命名源)", "")

    assert tokens == {"price"}


def test_adjudication_level_labels_are_not_registered_as_fields(monkeypatch):
    monkeypatch.syspath_prepend("scripts")
    afc = importlib.import_module("audit_field_completeness")
    table = "| field | meaning |\n|:--|:--|\n| L1 | 定案层级 |\n| L4 | 定案层级 |\n"

    assert afc._table_codes(table) == set()


def test_full_paths_in_mapping_columns_are_not_source_field_identities(monkeypatch):
    monkeypatch.syspath_prepend("scripts")
    afc = importlib.import_module("audit_field_completeness")
    table = (
        "| field | meaning | project mapping |\n"
        "|:--|:--|:--|\n"
        "| finance_batch[].amount | 成交额 | tdx.quote_full.change_pct |\n"
        "| c | 股票代码 | code |\n"
        "| pe | PE | — |\n"
    )

    assert afc._table_codes(table) == {"finance_batch[].amount", "pe"}


def test_levistock_legacy_identity_is_reclassified_without_promoting_archive_only_tokens(
    monkeypatch,
):
    import json
    from collections import Counter
    from pathlib import Path

    monkeypatch.syspath_prepend("scripts")
    afc = importlib.import_module("audit_field_completeness")
    manifest_path = (
        Path(afc.ROOT) / "docs/field_verification/source_identity_reclassifications.json"
    )
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    registered = afc.registered_field_sets()

    expected = {row["code"]: row["to_source"] for row in manifest["mappings"]}
    observed = {
        code: source
        for source, codes in registered.items()
        for code in codes
        if source in manifest["counts"]
    }
    assert observed == expected
    assert Counter(observed.values()) == Counter(manifest["counts"])
    assert manifest["counts_total"] == len(expected) == 177
    assert manifest["archive_only_count"] == len(manifest["archive_only_tokens"]) == 56
    for source in manifest["counts"]:
        assert not set(manifest["archive_only_tokens"]) & registered.get(source, set())
    assert manifest["from_source"] not in registered


def test_extracted_registry_source_metadata_is_unique(monkeypatch):
    monkeypatch.syspath_prepend("scripts")
    extractor = importlib.import_module("extract_registry")

    registry, _stats = extractor.extract()

    source_names = [source["name"] for source in registry["sources"]]
    assert len(source_names) == len(set(source_names))
    assert source_names.count("东财-datacenter(英文键)") == 1
    assert "levistock(ftshare)" not in source_names
    metadata = {source["name"]: source for source in registry["sources"]}
    assert metadata["AxData"]["source_role"] == "framework_reference"
    assert metadata["FTShare"]["source_role"] == "retired_service_endpoint"
    assert metadata["Levistock历史未归属"]["source_role"] == "historical_unattributed"
    assert metadata["开盘红(Levistock适配)"]["source_role"] == "provider_component"
    source_counts = {}
    for row in registry["source_fields"]:
        source_counts[row["source"]] = source_counts.get(row["source"], 0) + 1
    assert source_counts["Levistock历史未归属"] == 129
    assert source_counts["开盘红(Levistock适配)"] == 33
    assert source_counts["FTShare"] == 15
    ftshare_paths = {
        row["code"]: row["path"] for row in registry["source_fields"] if row["source"] == "FTShare"
    }
    for code in (
        "first_limit_up_time",
        "limit_up_break",
        "limit_up_break_count",
        "limit_up_enter",
        "limit_up_price",
        "ready",
        "status",
        "symbol",
        "trade_date",
    ):
        assert ftshare_paths[code] == f"market.limit_up_pool_yesterday[].{code}"


def test_audit_help_does_not_create_a_report(tmp_path, monkeypatch, capsys):
    monkeypatch.syspath_prepend("scripts")
    afc = importlib.import_module("audit_field_completeness")
    monkeypatch.setattr(afc, "ROOT", str(tmp_path))

    with pytest.raises(SystemExit) as exc_info:
        afc.main(["--help"])

    assert exc_info.value.code == 0
    assert "--report-output" in capsys.readouterr().out
    assert not (tmp_path / "docs/field_verification/20260906/completeness_audit.json").exists()


def test_leaf_keys_excludes_capture_metadata_containers(monkeypatch):
    monkeypatch.syspath_prepend("scripts")
    afc = importlib.import_module("audit_field_completeness")
    capture = {
        "stocks": {
            "600519": {
                "auction_final": {
                    "auction_volume": 1200,
                    "__source_meta__": {
                        "auction_phase": "final",
                        "collision_eligible": True,
                        "data_status": "final",
                        "exclusion_reason": None,
                        "expected_trading_day": "2026-10-08",
                    },
                }
            }
        },
        "auction_snapshot_meta": {
            "item_count": 1,
            "requested_stage": "final",
            "response_code": 0,
            "response_timestamp": 1791446066469,
            "source_data_date": "2026-10-08",
        },
    }

    assert afc._leaf_keys(capture) == {"auction_volume"}


def test_capture_envelopes_are_not_registered_as_fields_but_leaf_paths_are_kept():
    import importlib

    afc = importlib.import_module("audit_field_completeness")
    registered = afc.registered_field_sets()
    capture_envelopes = {
        "TDX(双命名源)": {"finance_info", "quote_full"},
        "同花顺-fuyao": {
            "auction_final",
            "balance_q",
            "cashflow_q",
            "dragon_tiger",
            "fin_indicators",
            "income_a",
            "income_q",
            "hot_list_hour",
            "short_term_benchmark",
            "valuation",
        },
        "财联社(cls)": {"telegraph"},
    }

    for source, tokens in capture_envelopes.items():
        assert not tokens & registered.get(source, set())
    assert "quote_full.price" in registered["TDX(双命名源)"]
    assert "valuation.pe_ttm" in registered["同花顺-fuyao"]
    assert {"title", "content", "time"} <= registered["财联社(cls)"]
