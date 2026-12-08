# 市场源 stock_changes_8201 输出容器裁决

日期：2026-12-08

## 裁决

精确身份 `市场源(market_sources)::stock_changes_8201` 不是上游业务字段，而是项目采集输出容器。状态调整为 `disproved / collector_output_container`，该根路径不再属于默认待破解目标；生成的状态索引仍保留这条已标记为容器的审计记录。

## 证据链

- `scripts/capture_catalog.py` 将 `market_sources.stock_changes_8201` 登记为 `stock_common.get_stock_changes(8201)` 采集单元，`output_paths` 精确为 `stock_changes_8201`。
- `scripts/capture_field_probe.py` 调用适配器后，将返回值写入 `stock_changes_8201` 根路径。
- `stock_common/sc_datasource/_quotes.py` 中 `get_stock_changes` 返回记录列表；每条记录由适配器构造成 `code`、`name`、`market`、`time`、`change_pct`、`price`、`change_type`、`date` 八个键。
- `scripts/capture_unit_evidence.py` 递归遍历对象与列表，将记录内字段规范化为 `stock_changes_8201.[].<field>`；`scripts/audit_capture_unit_history.py` 的历史审计记录 13 次逐接口调用，其中 9 次成功且非空、4 次为空。空响应不用于判断记录结构。
- 对 9 个成功非空样本逐项核对目录日与 `meta.data_date`、来源和单元成功状态、错误/跳过数、采集时间、raw 行数、单元记录数、输出路径及 8 个子路径。9 次采集均发生在盘后或非交易日，原始时间戳和 raw/meta SHA-256 见[结构审计清单](../research/20261208_r115_stock_changes_8201_container_audit.csv)。共核验 24,348 条记录；每条记录均包含这八个键。
- 这批证据的 `source_as_of_date` 未确认。目录日和请求数据日只作审计索引；本裁决不使用它们推断来源实际日期，也不参与行情值碰撞。

- 现有字段完整性审计对 market_sources 的非空列表逐行汇总记录字典键，不把列表根路径当作业务字段；精确的列表项路径由 capture_unit_evidence.py 递归审计生成。
## 边界

只排除 `stock_changes_8201` 这一容器根身份。八个子字段仍按各自来源路径和现有状态独立管理；本裁决不定义它们的业务语义，不建立跨源映射，不改变采集接口、频率、路由、缓存、限流或日期策略。未请求网页或行情接口，也未补采数据。

## 可复核代码

- [采集单元目录](../../../scripts/capture_catalog.py)
- [采集调用点](../../../scripts/capture_field_probe.py)
- [适配器返回结构](../../../stock_common/sc_datasource/_quotes.py)
- [递归路径审计](../../../scripts/capture_unit_evidence.py)
- [历史单元审计](../../../scripts/audit_capture_unit_history.py)
- [采集完整性审计](../../../scripts/audit_field_completeness.py)
- [字段完整性审计测试](../../../tests/test_audit_field_completeness_inputs.py)
- [裁决规则](../ADJUDICATION_WORKFLOW.md)
