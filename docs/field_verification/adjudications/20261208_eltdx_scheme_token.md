# 2026-12-08 ELTDX `eltdx` 裸路径核验

## 结论

`TDX-eltdx(适配层)::eltdx` 不是 ELTDX 响应字段路径。它只以项目写入的来源体系标记值出现：`scripts/capture_catalog.py` 将 `SOURCE_SCHEME["eltdx"]` 定义为 `"eltdx"`，`scripts/capture_field_probe.py` 随后把该值写入 raw 根键 `scheme`。因此只将这个精确裸路径标记为 `disproved / not_field_schema_token` 并移出待破解队列；不删除 `scheme` 元数据、不改变来源路由，也不影响其他来源中名为 `eltdx` 的路径。

## 样本与资格

按 [`scripts/capture_retention.py`](../../../scripts/capture_retention.py) 的保留边界 `2026-10-15`，检查了 49 个数据目录的元数据。只打开同时满足目录日期等于 `meta.data_date`、根级 `capture_market_phase=closed`、`sources.eltdx.status=ok`、来源级 `data_market_phase=closed`，且来源实际采集时刻在收盘后的 4 份 raw：

`20261110, 20261124, 20261130, 20261202`。

其余 45 个目录因缺少 raw/meta、来源阶段元数据不足，或运行阶段/来源状态不符合条件而排除；未读取这些目录的 raw。四份合格样本的 ELTDX 实际采集时刻均在当日 20:00 后。逐批 raw/meta SHA-256、状态、路径命中与排除统计见[结构审计表](../research/20261208_eltdx_scheme_token_audit.csv)。

对四份完整 raw 树（包括根级项目元数据）递归检查后，键名 `eltdx` 命中 0 次；精确字符串值命中 4 次，且每份样本各有 1 次、全部位于 `$.scheme`。来源日期 `as_of_date` 未确认，所以这些样本只用于路径归属审计，不作为数值碰撞或日期证据。

## 代码血缘

- [`scripts/capture_catalog.py`](../../../scripts/capture_catalog.py) 将 `eltdx` 来源的 scheme 常量设为 `eltdx`。
- [`scripts/capture_field_probe.py`](../../../scripts/capture_field_probe.py) 在保存前执行 `data["scheme"] = _scheme`；这是项目添加的审计元数据。
- [`scripts/capture_tcp_collectors.py`](../../../scripts/capture_tcp_collectors.py) 的 `collect_eltdx()` 返回 `stocks` 与 `global_helpers` 数据，不能据此把 scheme 常量解释成 ELTDX 上游业务字段。
- [`docs/field_verification/ADJUDICATION_WORKFLOW.md`](../ADJUDICATION_WORKFLOW.md) 要求对疑似值 token 同时核对完整 raw 树中的键和值，并区分项目元数据与上游字段。本轮按此口径处理。

## 其余 ELTDX 裸名

本轮没有给 `Count`、`key`、`relatecolumn`、`token`、`value` 猜义或变更状态。它们的注册身份缺少足够的完整响应路径；其中 `relatecolumn` 虽列在固定版 F10 新闻字段说明中，但仅凭字段名不足以说明其业务语义，且当前 `collect_eltdx()` 不采集该 F10 新闻响应。待有路径明确的新证据后再继续。

## 执行边界

本轮只读取合格本地归档和本地固定版本代码/文档；没有运行采集器、补采、健康检查、行情试探或联网请求。没有推断 `as_of_date`，也没有把盘前、盘中或非交易日材料用于收盘碰撞。
