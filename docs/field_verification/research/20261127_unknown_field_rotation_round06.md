# 未知字段轮动第 6 轮：ELTDX 实时排行证券名称

## 本轮结论

依据固定 ELTDX v3.3.2 Helper 文档与源码，确认 `TDX-eltdx(适配层)::name` 是 `RealtimeRankRow.name`：Helper 将 `0x054b` 分类行情记录与证券代码表结合，按该行 `full_code` 补入证券名称。项目保存路径为 `global_helpers.realtime_rank.rows[].name`。这是适配层输出字段，不代表 `0x054b` 原始协议直接提供 `name`，也不建立跨源映射。

固定源码 revision 为 commit `646c7a5d53cae3c243a1d6b705188fe9880a3e03`。裁决记录见 [`adjudications/20261127_eltdx_realtime_rank_name.md`](../adjudications/20261127_eltdx_realtime_rank_name.md) 与[结构化决定](../adjudications/20261127_eltdx_realtime_rank_name.json)。

## 样本和边界

- 使用 2026-10-15 保留边界之后的批次；要求 ELTDX 状态为 `ok`、`n_expected` 是正整数且 `n_received == n_expected`。
- 24 个合格批次各包含 80 条排行记录，合计 1,920 条；精确路径的名称键在 1,920/1,920 条存在且为非空字符串。
- 2026-10-19 缺少有效 `n_expected` 和 `n_received`，排除。逐批 raw/meta SHA-256、路径计数及排除明细见[机器审计文件](20261127_eltdx_realtime_rank_name_audit.json)。
- 文件夹日期只标识采集归档目录；本轮不以它推断排行响应的来源实际数据日，也未把样本用于跨源数值碰撞。

## 队列变化

注册表中该字段从 `unverified` 更新为 `verified_by_source_contract`。日常来源路径未验证数从 609 降到 608，状态冲突仍为 5。其他来源同名字段、`rank`、`category`、`sort_by` 以及 `market_stat_880005.raw_payload` 均未在本轮变更；它们需要按各自完整路径和契约单独审查。

## 下一轮方向

继续从完整来源路径出发，优先检查有固定版本 Helper/model 契约且在保留样本中有稳定结构对应的 TDX-eltdx 字段。只对已确认可唯一定位的字段提交语义裁决；恒定值、缺值或仅名称相似仍作为低信息线索，不当作字段语义证据。
