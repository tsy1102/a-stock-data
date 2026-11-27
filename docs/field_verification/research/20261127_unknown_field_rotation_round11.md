# 未知字段轮动第 11 轮：KPL `broken_ratio` 完整路径拆分

## 本轮结果

第 10 轮将 `市场源(market_sources)::broken_ratio` 留作待核，因为相同裸叶名同时来自开盘啦两个不同接口。本轮核对 11/27 收盘后的新采集及 10/15 起保留期归档，按完整路径拆分后完成其中一项来源内定案：

- `市场源(market_sources)::kpl_broken_ratio.broken_ratio`：定案为开盘啦 `RiseFallAnalysis.info[0][4]` 的涨停破板率，单位 `%`。25 个完整响应均满足 `broken_num / (zt + broken_num) × 100` 按接口显示精度四舍五入，25/25 无反例。开盘啦官方文章确认“涨停破板率”是其短线情绪指标；官方资料没有公布私有接口的具体键级契约或公式。公式因此只记录为样本归纳，不冒称官方计算规则。
- `市场源(market_sources)::kpl_up_down.broken_ratio`：对应 `MoodNumCount.list.bl`，仍未定案。25 个本地 raw 快照中的 `bl` 均与两项成交金额的变化率公式相符，但社区接口文档的一个无日期样例与该公式不符；样例缺少可复核 raw/meta、日期和版本，矛盾无法排除。
- 旧的裸身份 `市场源(market_sources)::broken_ratio`：证明它不是当前 `raw_market_sources` 中一个可区分的顶层字段，而是两个完整端点路径的歧义历史身份。按 `retired_legacy_path` 退出默认破解，并保留历史 parity；没有将其中一条路径的释义转移给另一条。

官方产品说明：[跟“情绪大师”学看盘，精准拿捏市场节奏](https://www.kaipanla.com/article/39873)；[判断市场情绪的指标股用法](https://www.kaipanla.com/article/37451)。社区维护的 [KPL 接口说明](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.md)只作接口参数及数组位置线索，不视为官方字段契约。逐响应 raw/meta 哈希及公式复算见[来源内实证记录](../adjudications/20261127_kpl_broken_ratio_evidence.md)和[机器裁决](../adjudications/20261127_kpl_broken_ratio.json)。

## 采集和日期边界

11/27 收盘后执行了一次全量采集。该日 RiseFallAnalysis 返回 `zt=417`、`broken_num=41`、比率 `8.95197`、响应日期标签 `2026-11-27`；计算结果 `41 / (417 + 41) × 100 = 8.951965...%`，按响应精度四舍五入为 `8.95197%`。日期字段仅作为响应内标签记录；本轮不建立新 `as_of_date` 规则，不用自然日、目录名或运行时间代替来源实际日期。

25 个样本都含成功的 RiseFallAnalysis 原始响应，且 `meta.data_date`、目录日期和响应日期标签一致。8 个已启用子接口观测的批次均记录为已调用且 `ok`；较早 17 批没有子接口级调用元数据，只用其保留 raw 中的响应内容复算。个别 `market_sources` 聚合批次状态为 `partial` 时，不据此否认仍含完整成功 KPL 子响应。

## 队列与影响

日常来源未验证字段仍为 **594**，状态冲突 **5**、候选 **1**；全 registry 未验证字段仍为 **714**。数量净值不变是因为一条已证实的 `RiseFallAnalysis` 路径移出破解队列，同时新增并保留一条精确的 `MoodNumCount.bl` 未决路径。状态更准确：RiseFallAnalysis 路径已验证，裸叶名已退役，`bl` 仍待核。

本轮只修改字段登记、生成视图、研究材料和适配器说明；未改变采集请求、限流、缓存、日期资格、报告业务逻辑或跨源映射。未再次请求 KPL 或东财接口，也未推送远端。
