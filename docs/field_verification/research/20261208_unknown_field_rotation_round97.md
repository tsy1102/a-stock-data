# 未知字段轮动第 97 轮：移除 `reports::OTHER` 路径残留

## 审计结果

- 只读检查保留期内 30 份 `reports` 成功归档，覆盖 12,001 条研报记录；raw/meta 日期、来源成功状态、20/20 样本覆盖与错误状态均通过核对。
- `OTHER` 对象键命中 0；精确值命中 58，均为 `reports.market` 的标量值，分布在 29 个归档批次中。重复 raw 内容没有被计作独立语义样本。
- `reports::OTHER` 从未知字段标记为 `disproved / not_field_schema_token`，仅排除该路径，不推断 `market` 字段语义。
- `reports::SH600519` 没有键/值命中，仍未验证；`orgType` 恒为 `white`、`emIndustryCode` 恒空，也没有足以区分含义的新证据，保持未验证并轮换目标。
- 日常未知字段由 362 条降至 361 条。无采集、补采、探测或动态接口访问。

证据见[裁决记录](../adjudications/20261208_reports_other_nonfield_path.md)、[逐批清单](20261208_reports_other_path_manifest.csv)和[完整扫描](20261208_reports_other_path_audit.json)。完整离线验收 `scripts/run_offline_checks.ps1` 全部通过：1858 passed、1 skipped、52 deselected、12 subtests passed（591.07 秒）。本轮版本升至 17.8.75，仅本地提交，不推送。
