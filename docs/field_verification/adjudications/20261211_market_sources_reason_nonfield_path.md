# 2026-12-11 market_sources::reason 非字段路径核验

- 精确来源身份：市场源(market_sources)::reason
- 保留边界：2026-10-15 起
- 裁决类型：响应路径结构审计；不定来源语义或日期

## 结论

reason 不是 market_sources 的上游响应字段。保留期内找到 32 个含 raw_market_sources.json 的采集目录；全部目录名与对应 meta.data_date 一致。按 market_sources.ok=true、status=ok、n_error=0 且无响应错误标记筛选后，29 批为合格完整样本，raw 哈希互不重复。完整响应树中，合格样本的 reason 响应键命中数和精确标量值命中数均为 0。

32 批 raw 中仅有 5 次同名键命中，且每次都在项目元数据路径 $.__source_meta__.levistock_daily_candidate.reason。没有 raw 标量值等于字符串 reason。详细逐批状态、目录日期、meta 日期、错误标记及 raw/meta SHA-256 见[逐批清单](../research/20261211_market_sources_reason_manifest_round148.csv)；扫描摘要和命中路径见[结构审计 JSON](../research/20261211_market_sources_reason_audit_round148.json)。

## 采集器写入链路

[levistock_daily_probe.py](../../../scripts/levistock_daily_probe.py#L259) 在本地探针资格、包版本、锁及请求处理分支中生成 reason 状态文本，并将其写入返回的探针结果。主采集器将去除 payload 后的探针元数据写入 meta.levistock_daily_candidate，同时放入 raw 的 __source_meta__.levistock_daily_candidate，见 [capture_field_probe.py](../../../scripts/capture_field_probe.py#L2146)。异常分支也在本地生成 reason，不会透传上游响应键。归档采集器采用同一方式写入快照元数据，见 [capture_archive.py](../../../scripts/capture_archive.py#L383)。

扫描到的 meta.json 中，$.levistock_daily_candidate.reason 有 7 批；$.sources.market_sources.reason 为 0。meta.json 另有 38 个字符串值 reason，全部位于 AxData KPH 历史接口的项目生成 unresolved_fields 元数据列表中，不在 raw 响应树。所有逐批 meta 哈希已记录在清单。market_sources 在来源谱系中是多源聚合容器，不是独立上游提供方；不把这些元数据迁移成任何具体提供方字段。

3 批不计入合格样本：2026-10-19 缺少 n_error 计数；2026-10-26 的 $.kpl_sentiment.__error__ 为 TLS EOF；2026-12-02 的 $.kpl_plate_strength.__error__ 为适配器空响应。排除批次仍完整扫描，但不用于成功端点的否定证据。

## 精确裁决

保留裁决前 unverified / aggregate_status_scope_unresolved 快照，将且仅将 市场源(market_sources)::reason 标为 disproved / not_field_schema_token，从默认未知字段队列移除。不填入字段含义或单位，不新增映射；reason 在其他提供方、接口或项目元数据中的同名记录保持原状。此次只作结构身份判断，没有采集、补采或数值碰撞，也不推断 as_of_date。
