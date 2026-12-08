# Eastmoney em_fund_flow 字段范围纠正（2026-12-08）

## 裁决

将 `东财-资金流(em_fund_flow)` 下的 15 个误归属注册身份 `f48`、`f51`–`f57`、`f62`、`f66`、`f69`、`f72`、`f75`、`f78`、`f84` 标记为 `disproved / retired_legacy_path`，并从默认未知字段队列退出。

这项裁决只针对精确身份 `(东财-资金流(em_fund_flow), fNN)`。它说明这些代码不是该采集器的字段路径，不对相同代码在其他东财端点的含义、状态或有效性作判断，也不建立跨源映射。

## 根因与实现

`scripts/audit_field_completeness.py` 曾把 Push2 通用参考章节映射到 `em_fund_flow`，并从章节全文收集所有 `fNN`，因此把不属于资金流采集请求的代码误列为该源候选。采集器 `scripts/capture_http_collectors.py::collect_em_fund_flow` 的 `fields` 参数现由 `scripts/capture_catalog.py::EM_FUND_FLOW_FIELDS` 统一生成，范围固定为 `f135`–`f149`；完整性审计现在对该来源应用同一字段范围。

主字典 `docs/field_source_reference.md` §12.3.4 的资金流表覆盖 `f135`–`f149`。其中提及的其他 Push2 章节是接口背景和比较说明，不会扩展 `em_fund_flow` 的请求字段。

## 原始结构证据

只核验了四份来源级状态为 `ok`、`data_market_phase=closed` 且 20 只股票记录齐全的保留样本。每份文件的 20 条成功记录均恰含 `f135`–`f149`，不含上述 15 个代码。没有比较字段数值，没有推断 `as_of_date`，也没有使用盘中或失败样本。原始 JSON 与 `meta.json` 的 SHA-256、采集时刻、逐条记录数见[结构样本清单](../research/20261208_em_fund_flow_scope_samples.csv)。

当前字段范围还由 `tests/infra/test_field_completeness_scopes.py::test_eastmoney_flow_daykline_fields_do_not_pollute_stock_get_identity` 覆盖；主字典抽取的 native-token 基线保持 `1629 / 2179 / 333`。

## 注册表处理

- 精确保留每条旧记录的状态快照与历史原始元数据，写入 `superseded_status_evidence`。
- 逐条记录 `disproved / retired_legacy_path`，理由指向本审计及结构样本清单；不删除历史身份记录。
- 不修改 `field_matrix`，也不修改其他来源下同短码记录、活动映射、原始采集文件或来源路由。
- 重新生成兼容聚合和未知字段视图，再运行注册表 parity、同步检查、目标测试与完整离线验收。
