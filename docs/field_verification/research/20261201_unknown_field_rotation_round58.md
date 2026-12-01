# 未知字段轮动第 58 轮：东财 `reports` 混合附录来源路径纠正

## 目标

检查待破解队列中来源为 `reports`、原始章节为 `12.9.2 其他接口实测发现` 的全部路径。该小节标题过宽，容易把其他接口字段误当成 reportapi 字段；本轮审查全部被该映射影响的身份，不只抽看龙虎榜字段。

## 采集链路和保留期审计

当前 `collect_reports()` 逐股调用 `get_reports()`，适配器请求 Eastmoney `report/list`，将响应的 `data` 记录直接返回并保存为 `raw_reports.json`。这条链路没有把其他端点的记录合并到 `reports`。

从 [`MIN_CAPTURE_DATE`](../../../scripts/capture_retention.py) 起，检查所有含 `raw_reports.json` 的保留目录，并逐批要求目录名等于 `meta.data_date`、`meta.sources.reports.ok` 为真、raw 含 `stocks` 对象。保留范围共有 42 个数据目录，其中 26 个含 `raw_reports.json`；26/26 均通过资格检查，递归扫描 **10,301 条响应记录**。对受影响的 39 个完整 token 扫描每条记录的完整对象树：

- 作为对象键：0 次；
- 作为精确字符串值：0 次；
- 不合格批次：0。

逐批 raw/meta SHA-256、响应记录数和日期列于[reports 批次清单](20261201_r58_reports_batch_manifest.csv)；39 个 token 的原状态、所属混合小节分组、键/值命中计数及其他 raw 中的结构路径线索列于[逐路径审计](20261201_r58_reports_scope_audit.csv)，摘要见[机器可读审计](20261201_r58_reports_scope_audit.json)。这些样本只用于来源路径结构审计，不据此推断字段值日期或业务语义。

## 根因和范围

`docs/field_source_reference.md` 的 §12.9.2 实际包含多个加粗的接口分组：

| 混合小节分组 | 错误登记到 `reports` 的路径数 |
|:--|--:|
| push2ex 涨停池 | 2 |
| DataCenter 龙虎榜 | 12 |
| DataCenter 两融 | 6 |
| 同花顺热榜 | 4 |
| 财联社 | 8 |
| 巨潮公告 | 7 |
| **合计** | **39** |

原 `SECTION_MAP` 把整个 §12.9.2 映射到 `reports`，并错误注释该节含完整 reportapi 51 字段表。实际 reportapi 字段表位于 §12.8.4.1。用相同解析器模拟修正映射后，`reports` 历史注册集合从 101 个 token 减到 62 个，精确移除上述 39 个；没有新增 token，其他来源集合没有变化。

对上述完整 `(source, code path)` 身份，报告源的保留期响应没有任何键或精确值证据。部分同名 token 在其他 raw 中确实以不同完整路径出现，例如 LHB 字段位于 `market_sources.dragon_tiger_today[]`、财联社字段位于 `telegraph[]`；这些位置只说明名字在别的响应路径出现，不构成别名、来源等价、释义转移或跨源映射。第 39 条中未在当前归档出现的 token，也不因本次裁决获得其他来源语义。

## 裁定与修改

将且仅将这 39 个 `reports::TOKEN` 精确身份标记为 `disproved`、`status_resolution: not_field_schema_token`。保留它们的来源记录、原状态/释义快照和本轮审计证据；清空当前错误身份上的 canonical、meaning、unit，使外部接口分组中的简短说明不再被看成 reportapi 语义。不创建任何跨源 mapping。

同时完成以下闭环：

1. 移除 `reports` 与 Push2 `stock/get` 的 SECTION_MAP 对混合 §12.9.2 的宽泛映射；reportapi 仍从 §12.8.4 与 §12.8.4.1 登记。
2. 同步 registry 的 `reports.section_patterns`，并重建兼容聚合及字典生成视图。
3. Registry parity 对基线外保留的 `not_field_schema_token` 记录也强制要求完整决定、理由、证据路径和原状态快照；无证据时失败。
4. 兼容聚合视图不再把已裁决的非字段身份当成真实字段来源，逐源 `source_fields` 仍保留审计记录。

parity 检查还发现两条 2026-11-16 已裁定的 TDX 斜杠分隔清单身份虽然已退出破解队列，但注册表缺少结构化 `adjudication_evidence` 和原状态快照。本轮依照既有裁决说明及 19 批、380 个 `finance_info` 对象审计，为这两条记录补齐证据元数据；不改变原裁决、37 个单字段成员状态或本轮 39 条 `reports` 身份范围。

## 当日采集状态

2026-12-01 08:40 已有一次完整采集，目标数据日 2026-11-30。本轮没有重跑采集。Eastmoney 日 K、资金流、Ulist 和 Push2EX 部分请求受无 HTTP 响应的远端断连或同源冷却影响，部分未发请求；按 [`DAILY_RUNBOOK.md`](../DAILY_RUNBOOK.md) 的端点/家族冷却规则不通过人工补采绕过，故这些失败不能作为本轮字段语义证据。`reports` 本身的历史样本结构审计独立于这些失败来源。

## 验收

注册表投影、历史字段基线、字典生成、完整 parity 与离线验收全部通过。Parity 基线为 2,133 个字段、2,750 个来源路径、356 个多源字段；46 条未验证候选仍留在待核队列。`run_offline_checks.ps1` 的离线测试结果为 1,746 passed、1 skipped、52 deselected、12 subtests passed。

本轮使日常来源未验证路径从 486 降至 **451**，全部来源未验证路径从 606 降至 **571**；总注册来源路径为 2,916，其中日常路径 2,772、历史路径 144。39 条移除身份中，35 条原为未验证，4 条（`amount`、`tshare`、`brief`、`hot_rank_chg`）曾因混合附录状态被误标 verified，现已正确退出字段队列。这里清理的是错误的字段身份，不是 39 项业务语义破解；本轮没有把其他源的同名字段释义移入主字典。

原始采集归档和历史碰撞报告均未改写。

## 证据摘要文件摘要

- manifest 规范 LF SHA-256：`51685057d2b934e0c395c9e39e504a6fc8e8858b9241ed52db91ab339a270f34`
- path audit 规范 LF SHA-256：`e88974f4c1d3caf3fe4e07c46c7b528f63cf124ac936825b6bc13a393ae17f59`
- JSON summary 规范 LF SHA-256：`1e0d3a519c4b9e427cf7cd4a6049f4383b731e156af454152cf22a83b3758249`
