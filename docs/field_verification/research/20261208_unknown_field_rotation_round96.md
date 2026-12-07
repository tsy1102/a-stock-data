# 未知字段轮动第 96 轮：剔除 reportapi 方法名路径

本轮只读核查保留期内的 `reports` raw/meta 与本地适配器代码，没有采集或补采。

## 结果

- 复核 `reports::get_reports` 与 `reports::get_industry_reports` 两个未验证路径。
- 保留期内 30 个成功完整批次、12,001 条研报记录；两字符串在 raw 对象键及精确字符串值中的命中均为 0。
- 源码确认二者是 Python 适配器方法名；`collect_reports()` 只调用 `get_reports()`，将返回行列表放在 `stocks.<code>`。qType=1 的 `get_industry_reports()` 并非当前 raw 中的数据字段。
- 两条路径标记为 `disproved / not_field_schema_token`，保留原状态快照；不改写方法定义或 qType=1 未来接口契约。
- 主字典日常未知字段从 364 条降至 362 条；其他未验证字段未变化。

逐批证据见[定案记录](../adjudications/20261208_reports_method_path_tokens.md)、[扫描摘要](20261208_reports_method_path_audit.json)和[raw/meta 清单](20261208_reports_method_path_manifest.csv)。全量离线验收通过后，本轮本地提交，不推送远端。
