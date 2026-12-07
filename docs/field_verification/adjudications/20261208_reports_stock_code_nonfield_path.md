# 2026-12-08 `reports::SH600519` 路径核验

- 精确来源路径：`reports::SH600519`
- 保留期：`2026-10-15` 起
- 本轮：响应路径与证券代码格式审计，不作研报字段语义、来源日期或行情定案

## 结论

`SH600519` 不是 `reports` 响应字段路径。保留期内 30 个完整且成功的研报归档、12,001 条响应记录中，该字符串作为对象键和精确字符串值均命中 0 次。`600519` 则按证券身份出现于 `$.stocks.600519` 容器键和记录 `stockCode` 值；两者是股票标识的位置，不是字段定义。

项目保留的东财接口说明记载：`reportapi` 的请求参数 `code` 使用纯六位证券代码，`SH600519` 会静默返回空结果。[采集器](../../../scripts/capture_context_collectors.py#L252)把股票池中的 `p["code"]` 传入 [`get_reports(code)`](../../../stock_common/sc_datasource/_financials.py#L134)；适配器仅将它用作请求参数，并将返回行直接放入 `stocks.<code>`。因此该完整注册身份是错误的查询代码格式，不是响应字段。旧说明可见[东财 reportapi 字段记录](../../field_source_reference.md#L2675)。

## 扫描资格与证据

所有 30 个批次均满足目录日期与 `meta.data_date` 一致、`reports` 状态成功、20/20 股票覆盖、无端点错误；累计扫描 12,001 条记录。raw 内容有 22 种 SHA-256；重复内容不算独立日期证据。逐批 raw/meta 哈希、字段路径命中、证券码位置和元数据见[批次清单](../research/20261208_reports_stock_code_path_manifest.csv)；完整对象树扫描及裁决前快照见[审计 JSON](../research/20261208_reports_stock_code_path_audit.json)。

部分旧批次没有逐源时点元数据。本轮只用它们判断 JSON 响应路径，不将采集目录日期或自然日作为来源实际数据日，也不纳入盘后行情碰撞。全程使用本地归档，无采集、补采、健康探测或动态接口请求。

## 精确裁决

保留 `reports::SH600519` 原 `unverified / registry_status_only_single_source` 快照，将该精确身份标记为 `disproved / not_field_schema_token` 并移出未知队列。该决定不修改请求代码、不改其他 `reports` 字段，也不自动推广到其他来源中的 `SH600519`。
