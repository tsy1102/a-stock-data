# `market_sources::amplitude` 与 `market_sources::sector` 旧根路径身份裁决

裁决日期：2026-12-12。范围仅为 `市场源(market_sources)::amplitude` 与 `市场源(market_sources)::sector`。

## 结论

`market_sources` 是多源聚合容器。按项目保留边界扫描 32 份 `raw_market_sources.json`：32 份 raw/meta 哈希均唯一且目录名与 `meta.data_date` 相符；其中 29 份来源状态为 `ok`、`n_error=0` 的完整归档进入缺席判断。其余 3 份分别为错误计数缺失或来源 partial，不用于完整样本结论。

29 份完整响应树均不存在 `amplitude` 或 `sector` 根键，也不存在这两个精确叶名的任何上游响应路径或项目来源元数据路径。审计没有读取字段值，没有对撞数值，也没有根据目录、自然日或全局运行时刻推断来源实际数据日。

因此只将两个精确聚合身份标为 `disproved / retired_legacy_path`，保留裁决前状态快照。它们是历史遗留的未限定根路径身份，不能唯一映射到某一个底层来源字段。本裁决不转移释义、不指定 canonical、不创建跨源映射，也不修改任何提供方自己的同名路径。

## 来源边界

`FTShare REST::amplitude`、`开盘啦(kpl_limit_up_detail)::amplitude`、`开盘啦(kpl_w8)::amplitude` 和 `东财-push2ex::sector` 仍是各自独立登记的来源身份；其状态、含义、采集路由及映射均不受本裁决影响。不能因为它们与旧聚合代码同名而将语义套用到 `market_sources`。

## 可复核材料

- [第 163 轮研究记录](../research/20261212_unknown_field_rotation_round163.md)
- [逐批 raw/meta 路径清单](../research/20261212_market_sources_legacy_root_paths_round163.csv)
- [结构审计 JSON](../research/20261212_market_sources_legacy_root_paths_audit_round163.json)
- 来源谱系：[`source_lineage.json`](../source_lineage.json)
- 路径完整性实现：[`audit_field_completeness.py`](../../../scripts/audit_field_completeness.py)

本轮没有采集或补采，没有启动联网测试，也没有根据盘中历史记录执行行情碰撞。
