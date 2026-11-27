# 未知字段轮动第 8 轮：ELTDX 分类行情原始字段

## 本轮结论

用固定 ELTDX v3.3.2 `CategoryQuoteRecord` 契约核对五条 ELTDX 适配层路径，确认它们是原始值或扩展字节字段。来源契约只解释适配层字段角色；不把结果描述成通达信原生协议完整释义，也不猜解原始编码的隐藏业务含义。

裁定字段为 `neg_price_raw`、`after_outer_raw`、`status_or_sort_raw`、`extra_pair_raw` 和 `extra_meta_raw`。结构化决定与字段限制见[裁决记录](../adjudications/20261127_eltdx_realtime_rank_raw_metadata.md)和[机器决定](../adjudications/20261127_eltdx_realtime_rank_raw_metadata.json)。

## 样本与边界

- 24 个合格批次、每批 80 条实时排行原始记录，共 1,920 条。每条的五条字段路径均存在且非空；逐批 raw/meta 哈希、类型、不同值数与示例见[审计 JSON](20261127_eltdx_realtime_rank_raw_metadata_audit.json)。
- `neg_price_raw`、`after_outer_raw`、`status_or_sort_raw` 的结构为整数；前者 1,287 个不同值，后两者分别 27 和 272 个不同值。名称和相邻字段关系不作为数值解码证据。
- `extra_pair_raw` 与 `extra_meta_raw` 在全样本分别为 10/24 字节的全零值。恒零只表明本窗口信息量低；字段角色来自固定上游模型契约，不推断内部字段或业务有效性。
- 2026-10-19 批次缺少有效的 `n_expected` / `n_received`，不纳入样本。采集目录日期不用于推断来源实际数据日。
- `tail_raw` 在同一来源内对应两个不同模型对象和完整路径，本轮不将其合并成单一字段身份。

## 队列变化

日常来源 `unverified` 路径从 605 降至 600；状态冲突保持 5，候选保持 1。parity 中独立统计的未验证候选为 95 条，口径不同，不与 600 相加。没有改动采集代码或跨源映射。

## 下一轮

离开 ELTDX 这一组，按字段轮动转查其他来源的官方接口契约与近期采集证据；优先选择能够精确映射到来源完整路径、且不是低信息占位值的候选。未出现新证据时记录未决理由后切换，不重复同一候选的无效碰撞。
