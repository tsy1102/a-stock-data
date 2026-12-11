# 未知字段轮转第 148 轮：排除 market_sources::reason

日期：2026-12-11

## 结果

- 对 市场源(market_sources)::reason 完成保留期内完整 raw/meta 路径审计：32 批归档、29 批满足成功与零错误资格；合格响应中 reason 键与精确字符串值均命中 0 次。
- 5 次 raw 键命中只来自采集器写入的 __source_meta__.levistock_daily_candidate.reason；其余同名元数据命中与上游响应路径隔离。
- 将精确身份标为 disproved / not_field_schema_token，未影响其他来源的 reason 字段。默认未知字段数从 320 减为 319。
- 未破解字段语义；本轮解决的是一条误登记的非字段路径。未运行采集或补采。

详细审计见[裁决报告](../adjudications/20261211_market_sources_reason_nonfield_path.md)、[裁决 JSON](../adjudications/20261211_market_sources_reason_nonfield_path.json)、[逐批清单](20261211_market_sources_reason_manifest_round148.csv)及[结构审计摘要](20261211_market_sources_reason_audit_round148.json)。
