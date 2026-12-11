# `market_sources::sector_code` 旧路径身份裁决

日期：2026-12-11。裁决范围仅为 `市场源(market_sources)::sector_code`。

历史聚合采集器曾把 KPL `get_kpl_limit_up_detail()` 返回值放进 `market_sources` 输出；当前生产入口显式关闭聚合支路中的 KPL 明细采集，并由独立 `kpl` 采集器请求该明细。保留期内 30 个成功的 `raw_market_sources.json` 完整树中没有 `sector_code` 或旧 `kpl_limit_up_detail` 路径；2 个 partial 批次不用于缺席结论。当前 32 个 KPL 批次均成功，来源交易日由 KPL 行 `zt_time` 得出，并与 raw、目录和 meta 来源日相符。

因此仅将旧的未限定聚合身份标为 `disproved / retired_legacy_path`，保留裁决前状态快照，并指向当前同一 KPL 明细的 `开盘啦(kpl_limit_up_detail)::sector_code`。这不否定当前字段语义，不表示 KPL 路径本身已退役，也不创建跨提供方映射。

来源内语义证据、逐批路径扫描和精确数据日期核对见[第 150 轮研究报告](../research/20261211_market_sources_sector_code_round150.md)、[逐批清单](../research/20261211_market_sources_sector_code_manifest_round150.csv)及[结构审计](../research/20261211_market_sources_sector_code_audit_round150.json)。
