import json

import pytest

from scripts import field_registry_api as registry_api
from scripts import source_lineage_api as lineage_api


def test_lineage_covers_registered_sources_and_runtime_aliases():
    registry = registry_api.load_registry()
    lineage = lineage_api.load_source_lineage(registry=registry)

    assert set(lineage["sources"]) == {record["name"] for record in registry["sources"]}
    assert all(
        alias in lineage["runtime_sources"] for alias in lineage["source_aliases"].values() if alias
    )
    assert all(
        not record["anchor_eligible"] or record["independence_status"] == "confirmed"
        for record in lineage["sources"].values()
    )
    assert lineage["source_aliases"]["levistock(ftshare)"] is None
    assert lineage_api.runtime_aliases_for_source("levistock(ftshare)", lineage) == []


def test_repository_evidence_and_dialog_confirmation_are_separate_states():
    lineage = lineage_api.load_source_lineage()
    confirmed = {
        source
        for source, record in lineage["sources"].items()
        if record.get("dialog_confirmation", {}).get("status") == "confirmed"
    }

    assert confirmed == {
        "开盘啦(kpl_limit_up_detail)",
        "同花顺-fuyao",
        "TDX(双命名源)",
        "ZHB-tdxstat",
        "ZHB-tdxstat2",
        "ZHB-tipinfo",
        "TDX-eltdx(适配层)",
        "Levistock历史未归属",
        "开盘红(Levistock适配)",
        "东财-push2(stock/get)",
        "东财-资金流(em_fund_flow)",
        "东财-ulist239(np/get)",
        "东财-push2ex",
        "东财-datacenter(英文键)",
        "东财-slist",
        "东财-clist",
        "腾讯(qt.gtimg)",
        "新浪(hq.sinajs)",
        "新浪(扩展API)",
        "AxData",
        "FTShare",
        "东财-push2_full",
        "财联社(cls)",
        "东财-em_kline_f61",
        "东财-热榜(em_hot)",
        "开盘啦(kpl)",
        "开盘啦(kpl_w8)",
    }
    assert all(
        lineage["sources"][source]["repository_mapping_status"] == "confirmed"
        for source in confirmed
    )
    pending = {
        source
        for source, record in lineage["sources"].items()
        if record.get("dialog_confirmation", {}).get("status") == "pending"
    }
    assert pending == {
        "reports",
        "巨潮(cninfo)",
        "市场源(market_sources)",
        "开盘红",
        "新浪(研报列表)",
        "沪深交易所",
        "百度(baidu)",
        "央视网(新闻联播)",
    }
    assert lineage["project_reference"]["url"] == "https://github.com/simonlin1212/a-stock-data"
    assert lineage["sources"]["AxData"]["anchor_eligible"] is False
    assert lineage["sources"]["AxData"]["independence_status"] == "unconfirmed"
    assert lineage["sources"]["Levistock历史未归属"]["runtime_aliases"] == []
    assert lineage["sources"]["Levistock历史未归属"]["anchor_eligible"] is False
    assert lineage["sources"]["开盘红(Levistock适配)"]["runtime_aliases"] == ["kph"]
    assert (
        "不代表它托管 ZHB 缓存" in lineage["sources"]["ZHB-tipinfo"]["dialog_confirmation"]["note"]
    )


def test_confirmed_dialog_relation_requires_date_note_and_https_repository(tmp_path):
    malformed = tmp_path / "lineage.json"
    lineage = {
        "schema_version": 1,
        "source_aliases": {"source": None},
        "runtime_sources": {},
        "sources": {
            "source": {
                "runtime_aliases": [],
                "independence_family": None,
                "independence_status": "unconfirmed",
                "anchor_eligible": False,
                "repository_mapping_status": "unconfirmed",
                "repositories": [
                    {"url": "https://github.com/example/repo", "status": "unconfirmed"}
                ],
                "dialog_confirmation": {
                    "status": "confirmed",
                    "confirmed_on": "2026-13-40",
                    "note": "confirmed by user",
                },
            }
        },
    }
    malformed.write_text(json.dumps(lineage), encoding="utf-8")

    with pytest.raises(ValueError, match="YYYY-MM-DD"):
        lineage_api.load_source_lineage(path=str(malformed))


def test_unconfirmed_and_unknown_runtime_sources_have_no_independence_family():
    lineage = lineage_api.load_source_lineage()

    assert lineage_api.runtime_family("market_sources", lineage) is None
    assert lineage_api.runtime_family("not-registered", lineage) is None


def test_runtime_alias_resolution_includes_non_anchor_sources():
    lineage = lineage_api.load_source_lineage()

    aliases = lineage_api.runtime_aliases_for_source("开盘啦(kpl)", lineage)

    assert aliases == ["market_sources"]
    assert lineage_api.source_aliases("开盘啦(kpl)", lineage) == []


def test_kph_and_kpl_remain_distinct_products_and_runtime_source_families():
    lineage = lineage_api.load_source_lineage()
    sources = lineage["sources"]

    kph = sources["开盘红"]
    kpl = sources["开盘啦(kpl_limit_up_detail)"]
    legacy_kpl_label = sources["开盘啦(kpl)"]
    kpl_w8 = sources["开盘啦(kpl_w8)"]

    assert lineage_api.source_aliases("开盘红", lineage) == ["kph"]
    assert lineage_api.source_aliases("开盘啦(kpl_limit_up_detail)", lineage) == ["kpl"]
    assert lineage_api.source_aliases("开盘啦(kpl)", lineage) == []
    assert lineage_api.runtime_aliases_for_source("开盘啦(kpl_w8)", lineage) == []
    assert lineage_api.source_aliases("开盘啦(kpl_w8)", lineage) == []
    assert kpl_w8["independence_family"] == "kpl"
    assert not kpl_w8["anchor_eligible"]
    assert lineage_api.runtime_family("kph", lineage) == "kph"
    assert lineage_api.runtime_family("kpl", lineage) == "kpl"
    assert lineage_api.runtime_family("kph", lineage) != lineage_api.runtime_family("kpl", lineage)
    assert lineage_api.runtime_family("market_sources", lineage) is None
    assert "kaipanhong.com" in kph["anchor_note"]
    assert "apphis.kaipanhong.com" in kph["anchor_note"]
    assert "kaipanla.com" in kpl["anchor_note"]
    assert "apphis.longhuvip.com" in kpl["anchor_note"]
    assert "market_sources" in legacy_kpl_label["anchor_note"]


def test_collision_scope_keeps_provider_clients_separate_from_cross_provider_pairs():
    lineage = lineage_api.load_source_lineage()

    assert lineage_api.collision_pair_scope("tdx", "eltdx", lineage) == (
        "same_provider_non_contract"
    )
    assert (
        lineage_api.collision_pair_scope("tdx", "eltdx", lineage, contract_anchor=True)
        == "same_provider_contract"
    )
    assert (
        lineage_api.collision_pair_scope("tdx", "fuyao", lineage, contract_anchor=True)
        == "different_provider_family"
    )
    assert (
        lineage_api.collision_pair_scope("kph", "kpl", lineage, contract_anchor=True)
        == "different_provider_family"
    )
    assert (
        lineage_api.collision_pair_scope(
            "market_sources", "market_sources", lineage, contract_anchor=True
        )
        == "same_runtime_contract"
    )
    assert (
        lineage_api.collision_pair_scope("market_sources", "kpl", lineage, contract_anchor=True)
        == "unconfirmed_provider"
    )


def test_sina_research_listing_has_its_own_runtime_identity_within_sina_family():
    lineage = lineage_api.load_source_lineage()

    research = lineage["sources"]["新浪(研报列表)"]
    extension = lineage["sources"]["新浪(扩展API)"]

    assert lineage_api.runtime_aliases_for_source("新浪(研报列表)", lineage) == ["research_sina"]
    assert lineage_api.runtime_aliases_for_source("新浪(扩展API)", lineage) == ["sina_extended"]
    assert lineage_api.runtime_family("research_sina", lineage) == "sina"
    assert lineage_api.runtime_family("sina_extended", lineage) == "sina"
    assert research["runtime_aliases"] != extension["runtime_aliases"]
    assert research["anchor_eligible"] is False


def test_cctv_news_listing_is_not_mislabeled_as_a_mixed_wscn_source():
    lineage = lineage_api.load_source_lineage()

    cctv = lineage["sources"]["央视网(新闻联播)"]

    assert lineage_api.runtime_aliases_for_source("央视网(新闻联播)", lineage) == ["news_wscn_cctv"]
    assert lineage_api.source_aliases("央视网(新闻联播)", lineage) == []
    assert lineage_api.runtime_family("news_wscn_cctv", lineage) == "cctv"
    assert cctv["independence_status"] == "confirmed"
    assert cctv["anchor_eligible"] is False
    assert "WSCN 宏观日历是独立采集路径" in cctv["anchor_note"]

    # KPH and KPL remain separate products and families after this source addition.
    assert lineage_api.runtime_family("kph", lineage) == "kph"
    assert lineage_api.runtime_family("kpl", lineage) == "kpl"
    assert lineage_api.runtime_family("kph", lineage) != lineage_api.runtime_family("kpl", lineage)


@pytest.mark.parametrize(
    ("alias", "code", "expected"),
    [
        ("tdx", "quote_raw.last_close", "last_close"),
        ("tdx", "quote_raw.open", "open"),
        ("tdx", "quote_raw.amount", "amount"),
        ("tdx", "quote_full.bid1_vol", "bid1_vol"),
        ("tdx", "quote_full.ask1_vol", "ask1_vol"),
        ("tdx", "quote_full.b_vol", "b_vol"),
        ("tdx", "quote_full.s_vol", "s_vol"),
        ("tdx", "quote_full.rise_speed", "rise_speed"),
        ("tdx", "quote_full.price", "quote_full.price"),
        ("tdx", "quote_full.amount_wan", "quote_full.amount_wan"),
        ("tdx", "quote_full.change_pct", "quote_full.change_pct"),
        ("tdx", "finance_info.LYZE", "LYZE"),
        ("kpl", "raw_columns.col_04", "zt_time"),
        ("kpl", "raw_columns.col_06", "seal_amount"),
        ("kpl", "raw_columns.col_07", "max_seal"),
        ("kpl", "raw_columns.col_08", "main_inflow"),
        ("kpl", "raw_columns.col_11", "amount"),
        ("kpl", "raw_columns.col_14", "turnover_real"),
        ("market_sources", "raw_columns.col_11", "raw_columns.col_11"),
        ("sse_e_interaction", "id", "sse_e_interaction[].id"),
        ("sse_e_interaction", "answer_time", "sse_e_interaction[].answer_time"),
        ("zhb", "full.amount", "amount"),
        ("sina", "[9]", "[9]"),
    ],
)
def test_runtime_field_code_normalization_maps_only_known_wrappers(alias, code, expected):
    assert lineage_api.normalize_runtime_field_code(alias, code) == expected


def test_zhb_full_view_leaf_requires_a_known_stat_branch():
    assert (
        lineage_api.zhb_full_view_field_code("ZHB-tdxstat", "stat.change_20k_bar")
        == "change_20k_bar"
    )
    assert lineage_api.zhb_full_view_field_code("ZHB-tdxstat2", "amount") == "amount"
    assert lineage_api.zhb_full_view_field_code("ZHB-tipinfo", "amount") is None
    assert lineage_api.zhb_full_view_field_code("other", "stat.amount") is None


def test_load_lineage_rejects_non_object_json_root(tmp_path):
    malformed = tmp_path / "lineage.json"
    malformed.write_text("[]", encoding="utf-8")

    with pytest.raises(TypeError, match="root must be an object"):
        lineage_api.load_source_lineage(path=str(malformed))
