# 2026-12-08 东财 reportapi 方法名路径审计

- 审计日期：2026-12-08
- 精确来源：`reports`
- 保留边界：`2026-10-15`
- 对象：`reports::get_reports`、`reports::get_industry_reports`

## 结论

这两个字符串是项目适配器方法名，不是 `reports` 采集结果中的字段路径。它们从未知字段队列移除并登记为 `disproved / not_field_schema_token`；不为它们补写业务释义、单位或来源映射，也不否定对应适配器方法的存在。

## 代码路径

[`collect_reports()`](../../../scripts/capture_context_collectors.py#L252) 调用 `stock_common.get_reports()`，并把其返回列表写入 `stocks.<code>`。[`get_reports()`](../../../stock_common/sc_datasource/_financials.py#L134) 请求 Eastmoney `report/list` 的 `qType=0`，从响应的 `data` 取研报行并直接 `all_records.extend(rows)`，没有把函数名插入数据对象。[`get_industry_reports()`](../../../stock_common/sc_datasource/_industry.py#L32) 是另一个 `qType=1` 方法；当前 [`collect_reports()`](../../../scripts/capture_context_collectors.py#L252) 不调用它。方法本身及未来采集 qType=1 的可能性不在本次裁决范围内；若接入采集，须按实际响应键另行登记字段。

## 保留期结构审计

只读取 `2026-10-15` 起的归档。30 个含 `raw_reports.json` 的批次全部通过结构资格检查：目录日期与 `meta.data_date` 一致、`reports` 状态成功、20/20 股票记录返回、无报告端点错误，raw 中有 20 个证券键。对 12,001 条研报记录的完整对象树递归扫描，两个目标字符串均为 **0 次对象键、0 次精确字符串值**。30 个批次包含 22 种 raw 内容哈希；本结论仅判断对象路径身份，不把重复 raw 内容当作独立日期或数值样本。

逐批 raw/meta 哈希、成功状态、覆盖数、采集元数据、扫描命中和排除情况见[清单](../research/20261208_reports_method_path_manifest.csv)；可机读审计与修改前字段状态快照见[JSON 审计](../research/20261208_reports_method_path_audit.json)。旧批次缺少逐源采集时间时，只用于结构路径判断，不据此推断研报值的数据日或作数值碰撞。

## 精确裁决

| 精确路径 | 修改前 | 结论 |
|:--|:--|:--|
| `reports::get_reports` | `unverified / registry_status_only_single_source` | 适配器函数名，不是响应字段键 |
| `reports::get_industry_reports` | `unverified / registry_status_only_single_source` | 适配器函数名，不是响应字段键 |

注册表保留两条逐源记录、原状态快照和本次裁决证据，以维持审计与 parity；未知字段日常队列减少 2 条。`reports::orgType`、`reports::emIndustryCode`、`reports::SH600519` 及其他路径不受本裁决影响。

本轮没有运行采集、补采、健康探测或动态接口请求。
