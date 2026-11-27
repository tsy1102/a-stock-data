# Fuyao H1 ROA 摘要别名路径来源审计

复核日期：2026-11-27。今天只执行了一次用户明确授权的字段采集；盘前运行，目标数据日为 2026-11-26。采集结束后，ZHB 文件名和解析日期均确认数据日为 2026-11-26；Fuyao 来源状态 `ok`，`as_of_date=2026-11-26`。本次不把运行自然日当作财报报告期。

## 裁决

将 `同花顺-fuyao::roa` 从待破解队列移出，标记为 `disproved` / `project_derived_capture_output`。该裁决否定的是“`roa` 是 Fuyao 上游独立键”的路径身份；保留该项目输出的明确语义，并将 `canonical` 指向实际上游完整字段 `profitability.total_assets_net_ratio`：

- 项目输出路径：`market.h1_indicators.<code>.roa`。
- 实际 Fuyao 响应字段路径：`data.abilities[]` 中 `ability=profitability`、`indicators[]` 中 `index_id=total_assets_net_ratio` 的 `value`；项目适配器解析为 `profitability.total_assets_net_ratio`。
- 上游字段释义：总资产收益率，单位 `%`（百分数值）。
- `roa` 是该上游值的项目 H1 摘要别名，不是第二个 Fuyao 字段；不创建跨源 `mappings`，不改变采集路由。

## 官方契约与实现映射

[Fuyao 官方财务指标文档](https://fuyao.aicubes.cn/docs/api-reference/financial-indicators/) 定义 `GET /api/a-share/financials/indicators`，说明指标按 `data.abilities[]` 的 `ability` 分组，并以 `index_id` / `value` 表示指标及原值。在 `profitability` 表中，页面明确列出 `total_assets_net_ratio` 为“总资产收益率”；通用数值规则规定百分比类指标按百分数值表达。Chrome 实际核验记录：页面标题“财务指标数据 | 同花顺金融数据API”，访问时间 `2026-11-27T09:27+08:00`。

项目解析器 [`stock_common/sc_fuyao.py`](../../../stock_common/sc_fuyao.py) 的 `get_fuyao_fin_indicators()` 按响应 `ability` 与 `index_id` 生成 `{ability: {index_id: value}}`，不转换该值。采集器 [`scripts/capture_verified_collectors.py`](../../../scripts/capture_verified_collectors.py) 在年度 `-2` 财报期请求中读取 `profitability.get("total_assets_net_ratio")`，直接赋给 `market.h1_indicators[code]["roa"]`。现存完整路径的释义和 2026H1 财报核验另见[总资产指标来源契约裁决](20261114_fuyao_asset_metrics_source_contract_evidence.md)。

## 保留样本和路径审计

审计遵守保留边界 `2026-10-15`，没有读取更早的 raw、ZHB 包或解析缓存。逐批容器/日期/状态及 raw/meta 规范 LF SHA-256 见[输出路径清单](../research/20261127_fuyao_roa_output_path_inventory.csv)；逐股票、逐行上游字段与项目别名值见[样本清单](../research/20261127_fuyao_roa_alias_samples.csv)。

- 保留期内含 `raw_fuyao.json` 的 25 个目录，Fuyao 状态 25/25 为 `ok`；每批 `as_of_date` 均与该目录 `meta.data_date` 一致。
- `20261015` 批次的 H1 哨兵未就绪，摘要无值；其余 24 个不同来源数据日各有 20 只证券，合计 480 条非空 `roa` 别名观察。
- 480/480 的 `fin_report` 为 `2026-2`；480/480 的 `market.h1_indicators.<code>.roa` 与同一 Fuyao 归档中 `stocks.<code>.fin_indicators.profitability.total_assets_net_ratio` 逐字符串完全相等。缺少上游值 0，失配 0。
- 24 个数据日是同一份 2026H1 报告期的重复快照，能验证项目的字段复制和序列化路径，不是 24 个独立报告期，也不用于声称跨源独立性。
- 最新 `20261126` 批次有 20/20 行，来源状态正常，报告期仍是 `2026-2`；盘前采集的运行日为 11 月 27 日，不改变财报报告期。

CSV 规范 LF SHA-256：

- 输出路径清单：`59a5fa3d7e7b5266f523494a5753e10e73737e8ee7c99587fe3770cbf20f9787`
- 逐股票样本：`07b71085e33b3e358dd31f5bf6fcd4c3a15c58bfe9643a106b8e2e96b2da0fa0`

## 结论边界

这是字段路径血缘裁决，不撤销上游 `profitability.total_assets_net_ratio` 已有的官方释义或 2026H1 财报实证；不把“项目生成输出路径”误称为官方接口字段；也不因 480 行重复快照虚增独立样本日数。原始采集证据、来源内完整路径定案及旧状态快照均保留。
