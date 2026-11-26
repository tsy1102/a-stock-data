# 东方财富研报响应值误登记路径审计

- 裁决日期：2026-11-26
- 精确来源：`reports`（完整身份按 `(source, code path)`）
- 保留边界：`2026-10-15` 起

## 问题与范围

注册表将若干看起来像字段的字符串列为 `reports` 未知路径。需要区分它们是否真是响应对象键，或只是某个响应字段承载的值。本次只审查下表五个候选和一个负向对照；不解释 `market`、`orgType`、`infoCode` 的业务语义，也不把本审计用作数值碰撞或日期定案。

## 采集链路

[`collect_reports`](../../../scripts/capture_context_collectors.py) 调用项目适配器 `get_reports`。适配器请求 Eastmoney `report/list`，从 HTTP JSON 的 `data` 取记录并直接追加到返回列表；采集器将这些记录放入 `raw_reports.json`，没有把候选字符串转换成对象键。这里的 raw 指采集归档所保存的适配器记录，不代表未经过 HTTP/JSON 解包的网络报文。

## 保留期结构审计

逐目录检查所有含 `raw_reports.json` 的采集日期目录：目录日期不得早于 `MIN_CAPTURE_DATE`；`meta.json.data_date` 必须与目录名一致；`meta.sources.reports.ok` 必须为 `true`；若来源元数据登记了文件名，须与 raw 文件一致；raw 结构须含有效的 `stocks` 对象。共发现 24 个批次，24 个均符合条件；没有读取保留起点前的 raw、ZHB 包或解析缓存。所有合格批次的 raw/meta SHA-256、日期、来源状态和记录数列在[逐批清单](../research/20261126_reports_nonfield_tokens_manifest.csv)。

对 9,451 条适配器记录递归扫描完整对象树，区分对象键与标量字符串值，并记录值所在父键。结果如下：

| 注册路径 | 对象键出现次数 | 值出现次数 | 唯一值父键 | 裁决 |
| --- | ---: | ---: | --- | --- |
| `reports::AP202608211828244348` | 0 | 21 | `infoCode` | 非独立字段路径 |
| `reports::BEIJING` | 0 | 331 | `market` | 非独立字段路径 |
| `reports::SHANGHAI` | 0 | 4,076 | `market` | 非独立字段路径 |
| `reports::SHENZHEN` | 0 | 4,998 | `market` | 非独立字段路径 |
| `reports::white` | 0 | 9,451 | `orgType` | 非独立字段路径 |
| `reports::SH600519`（对照） | 0 | 0 | 无 | 无保留期证据，维持未验证 |

逐路径汇总见[结构审计 CSV](../research/20261126_reports_nonfield_tokens_audit.csv)，机器可读的状态快照与审计摘要见[JSON](../research/20261126_reports_nonfield_tokens_audit.json)。值出现次数彼此可能重叠，不代表独立证券数或独立日期样本数；24 个目录也不据此视为 24 个已确认的来源实际数据日。

## 裁决

将以下五个精确身份标记为 `disproved`、`status_resolution: not_field_schema_token`，并从未知字段主攻队列移除：`reports::AP202608211828244348`、`reports::BEIJING`、`reports::SHANGHAI`、`reports::SHENZHEN`、`reports::white`。证据只说明它们在本项目保留期的适配器记录中是其他字段的标量值、不是独立对象键；不将它们解释为已确认的公告代码、市场分类或机构类型，不创建映射，也不改变父字段状态。

`reports::SH600519` 在这 24 个合格批次的键和值扫描中均未出现，因此没有足够的保留期证据证明它是值残留或非字段路径；保持 `unverified`，后续若有新样本再核。其他 `reports` 未知路径完全不受本裁决影响。

## 证据文件

- [逐批 raw/meta 哈希和资格清单](../research/20261126_reports_nonfield_tokens_manifest.csv)
- [候选路径键/值计数](../research/20261126_reports_nonfield_tokens_audit.csv)
- [候选状态快照与审计摘要](../research/20261126_reports_nonfield_tokens_audit.json)
- [`collect_reports` 采集器](../../../scripts/capture_context_collectors.py)
- [`get_reports` 适配器](../../../stock_common/sc_datasource/_financials.py)
