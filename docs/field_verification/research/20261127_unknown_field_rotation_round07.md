# 未知字段轮动第 7 轮：ELTDX 实时排行参数与名次

## 本轮结论

按固定 ELTDX v3.3.2 Helper 契约和项目实际调用路径，定案三项：

- `TDX-eltdx(适配层)::category`：实时排行请求分类参数的回显值。项目使用默认分类“沪深 A 股”。
- `TDX-eltdx(适配层)::sort_by`：实时排行请求排序字段的回显值。项目使用默认排序“涨幅”，上游文档将其映射到服务端编号 `0x000e`。
- `TDX-eltdx(适配层)::rank`：实时排行行或题材强度排行行在各自返回序列中的 1 起始名次。固定 Helper 实现分别用 `len(rows) + 1` 和 `enumerate(..., 1)` 生成。`stock_theme_strength_rank` 是 `theme_strength_rank` 的直接别名，不构成第三种 rank 语义。

这些结论属于 ELTDX Helper 输出契约。`category` / `sort_by` 是查询参数回显，`rank` 是 Helper 生成的序号；均不是 0x054b 原始行情字段，不新增跨源映射。详见[裁决记录](../adjudications/20261127_eltdx_realtime_rank_metadata.md)和[机器决定](../adjudications/20261127_eltdx_realtime_rank_metadata.json)。

## 样本证据

- 依据 2026-10-15 保留边界，按 ELTDX `status=ok`、正整数 `n_expected` 且 `n_received == n_expected` 选出 24 个完整批次。
- 实时排行 24 批均为“沪深A股 / 涨幅”，每批 80 行；1,920 条 rank 在 24/24 批次均从 1 连续递增。
- 题材强度排行在 15 个批次有非空表，共 470 行；15/15 批次的 rank 序列从 1 连续递增。
- 历史 `stock_theme_strength_rank` 别名路径有 10 个非空批次、310 行；上游固定源码将其实现为 `theme_strength_rank` 的直接别名，按同一模型语义审计，不当作独立来源或独立排名规则。
- 2026-10-19 的 `status=ok` 元数据缺少有效 `n_expected` 和 `n_received`，排除。逐批 raw/meta SHA-256、路径覆盖和序列审计见[机器审计文件](20261127_eltdx_realtime_rank_parameters_and_rank_audit.json)。

样本只验证项目保存的回显值与行序结构；归档目录日期不作为来源实际数据日，不用于跨源碰撞或推断实时排行日期。

## 队列变化

`category`、`sort_by`、`rank` 三条来源身份更新为 `verified_by_source_contract`。日常来源路径未验证数从 608 降至 605，状态冲突仍为 5。没有改动采集逻辑或其他来源的同名路径。
