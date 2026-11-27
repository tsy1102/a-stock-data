# ELTDX 实时排行请求元数据与 Helper 名次定案（2026-11-27）

## 裁决

本轮将三个 ELTDX 适配层字段按 Helper 返回契约定案：

| 字段 | 定义 | 项目保存路径 |
| --- | --- | --- |
| `category` | 实时排行请求的股票分类回显值；项目默认请求沪深 A 股 | `global_helpers.realtime_rank.category` |
| `sort_by` | 实时排行请求的排序字段回显值；项目默认按涨幅排序 | `global_helpers.realtime_rank.sort_by` |
| `rank` | 实时排行行或题材强度排行行在各自结果序列中的 1 起始名次 | `global_helpers.realtime_rank.rows[].rank`、`global_helpers.theme_strength_rank.rows[].rank` |

`category` 与 `sort_by` 是 Helper 查询参数回显，不是股票的业务分类/行情指标；`rank` 是 ELTDX Helper 生成的行序号，不是 0x054b 原始行情字段。上游固定版本文档分别说明[实时榜单 Helper](https://github.com/electkismet/eltdx/blob/646c7a5d53cae3c243a1d6b705188fe9880a3e03/docs/helpers/%E5%AE%9E%E6%97%B6%E6%A6%9C%E5%8D%95.md)、[题材强度排行 Helper](https://github.com/electkismet/eltdx/blob/646c7a5d53cae3c243a1d6b705188fe9880a3e03/docs/helpers/%E9%A2%98%E6%9D%90%E5%BC%BA%E5%BA%A6%E6%8E%92%E8%A1%8C.md)及其[固定源码](https://github.com/electkismet/eltdx/blob/646c7a5d53cae3c243a1d6b705188fe9880a3e03/src/eltdx/helpers/core.py)。revision 为 ELTDX v3.3.2 commit `646c7a5d53cae3c243a1d6b705188fe9880a3e03`。

## 契约与路径

- `RealtimeRankTable.category` 和 `RealtimeRankTable.sort_by` 是 `realtime_rank()` 输入参数的回显。项目不传覆盖参数，使用上游默认分类“沪深A股”和排序字段“涨幅”；文档将“涨幅”对应到服务端排序编号 `0x000e`。
- `RealtimeRankRow.rank` 由 Helper 按结果行数递增生成；`ThemeStrengthRow.rank` 由 `enumerate(..., 1)` 从 1 开始生成。`stock_theme_strength_rank()` 是 `theme_strength_rank()` 的直接别名，不增加第三种名次语义。
- 项目 `scripts/capture_tcp_collectors.py::collect_eltdx()` 直接调用 `client.helpers.realtime_rank()` 和 `client.helpers.theme_strength_rank()`。dataclass 通过 `_jfy()` 递归序列化，因此参数回显与行名次分别落入表格和 `rows[]` 路径。

## 保留样本审计

按 [`scripts/capture_retention.py`](../../../scripts/capture_retention.py) 的 2026-10-15 保留边界，并要求 ELTDX `status=ok`、正整数 `n_expected` 且 `n_received == n_expected`，共选得 24 个完整批次。24 批实时排行都返回 80 行；`category` 与 `sort_by` 分别在 24/24 批次记录默认值“沪深A股”和“涨幅”；1,920 个 realtime rank 值在 24/24 批次均从 1 连续递增。题材强度排行有 15 个非空批次、470 行，名次序列 15/15 均从 1 连续递增。逐批 raw/meta SHA-256 与计数见[结构化审计文件](../research/20261127_eltdx_realtime_rank_parameters_and_rank_audit.json)。

2026-10-19 元数据缺少有效 `n_expected` 与 `n_received`，未纳入审计。目录名仅为归档日期，本裁决不将其作为来源实际数据日，不做跨源数值碰撞，也不外推到未被当前 Helper 调用的 ELTDX 接口。

## 注册表变更

使用来源契约裁决更新 `TDX-eltdx(适配层)::category`、`::sort_by` 和 `::rank` 为 `verified`。不新增跨源 `mappings`，不更改采集逻辑；未定案数量与冲突数量见[本轮研究记录](../research/20261127_unknown_field_rotation_round07.md)。
