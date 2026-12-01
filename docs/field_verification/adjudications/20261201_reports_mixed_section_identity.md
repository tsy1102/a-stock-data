# 东财 reportapi 混合附录路径裁定

裁定日期：2026-12-01

## 裁定范围

仅裁定 `reports` 来源下、历史上由 `docs/field_source_reference.md` §12.9.2 宽泛映射产生的 39 个完整路径身份。逐项 token 与原状态见[逐路径审计表](../research/20261201_r58_reports_scope_audit.csv)。

## 结论

§12.9.2 是多个接口的小节汇总，分组涵盖 push2ex 涨停池、DataCenter 龙虎榜与两融、同花顺热榜、财联社及巨潮公告。它不是东财 reportapi 的字段表；reportapi 的字段表位于 §12.8.4.1。当前 `reports` 采集链路请求 `report/list` 并透传其响应，没有把这些独立接口的结果并入 `reports`。

在采集保留边界内，26 个目录和 `meta.data_date` 一致且 `reports` 来源成功的批次共含 10,301 条响应记录。39 个 token 在 `reports` 响应对象树中作为键和精确字符串值的命中均为 0。该证据否定的是精确身份 `(reports, 完整 token)`；相同 token 在其他来源或完整路径中的含义不因此改变。

故将这 39 个身份标为 `disproved / not_field_schema_token`，从 `reports` 的破解目标与兼容聚合字段视图中排除；保留逐源审计记录、旧状态快照和证据引用。不创建跨源映射，不据此修改采集行为或其他来源身份。逐批样本资格、raw/meta 哈希和键/值命中统计见[批次清单](../research/20261201_r58_reports_batch_manifest.csv)及[机器可读摘要](../research/20261201_r58_reports_scope_audit.json)。
