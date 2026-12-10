# KPL `seal_amount` 来源内定案（第 145 轮）

## 结论

将精确路径 `开盘啦(kpl_limit_up_detail)::seal_amount` 定义为 KPL `DailyLimitPerformance` 个股涨停明细中的**封单金额**，单位元。KPL 官方产品说明将“封单金额”列为连板梯队的重要观察项；保留期样本与同产品 W8 路线存在 1 条同股同日精确重合，支持金额单位。官方没有公布该历史接口的具体采样时点或封单统计口径，因此本轮不将它限定为收盘快照，也不推断订单簿算法。

规范名为 `kpl_limit_up_seal_amount`，只属于 KPL 来源路径，不和 KPH、东财或任何其他来源建立字段映射。

## 日期资格与完整样本

只使用保留期 `2026-10-15` 至 `2026-12-08` 的 KPL raw/meta 归档。32 个目录的来源 `as_of_date`、`raw_kpl.trade_date`、`raw_kpl.capture_date` 均与目录数据日相同；来源状态均为 `status=ok`、`ok=true`，存在 `n_error` 时其值均为 0。元数据未提供 `n_error` 的旧版目录为：2026-10-19；这些目录仍要求状态 `ok`、`ok=true` 且三处来源日期一致，因此按该版本实际提供的字段判定资格。此细节修正了 R144 报告将 `n_error=0` 概括为每批均有显式计数的表述。逐批文件哈希见[采集清单](20261211_kpl_seal_amount_capture_manifest_round145.csv)。

| 检查 | 结果 |
|:--|--:|
| 合格 KPL 来源日 | 32 / 32 |
| 字段记录 / 不同股票 | 2456 / 1291 |
| `seal_amount` 为正数 | 2456 / 2456 |
| `max_seal >= seal_amount`（样本一致性，不是独立语义定义） | 2456 / 2456 |
| 与原始 `__raw_row__[6]`、`raw_columns.col_06` 逐值对应 | 2426 / 2426 条有位置副本的记录 |
| `zt_time` 北京日期与来源数据日一致 | 2456 / 2456 |
| 同产品 KPL W8 `row[28]` 精确重合 | 1 条 |

所有 2,456 条 `seal_amount` 均大于 0，且均不超过同一行的 `max_seal`；两项只是样本内部一致性，不单独证明字段含义。有原始位置副本的 2,426 条记录中，`row[6]`、`col_06` 与归一化值完全一致；其余 30 条仍参与数值与日期统计，但历史副本未保留原始位置数组。

唯一同产品路线重合为 2026-12-04 的 605018 长华集团：KPL DailyLimitPerformance `seal_amount`、KPL W8 的 `row[28]` / 已核定 `close_seal_amount` 均为 13,241,534；该日 `max_seal` 同时与 W8 `row[29]` 相同。它是路线旁证，**不是独立来源样本，也不证明两个接口整体可替代**。完整逐股数据与原值列见[样本表](20261211_kpl_seal_amount_samples_round145.csv)，SHA-256：`57d2279e368bdfbc15aa948f6ab04b30e4029c8029a8a548ceb1cbece91d9728`；采集清单 SHA-256：`c9ad1ec389cdc2d847bdae3134d0d51f9e58afbe96369fe7b88830b33163d554`。前轮 W8 封单裁决及逐行审计见[第 139 轮研究](20261210_unknown_field_rotation_round139.md)、[W8 审计 CSV](20261210_kpl_w8_seal_fields_round139.csv)，其 SHA-256 为 `90065fdc3b6ac51255cb216979ae81fdbabdbe03067df478fc4a043dd2c71ddd`。

## 官方产品语义与路径

开盘啦官方《跟“情绪大师”学看盘，精准拿捏市场节奏》说明“点击更多查看完整的连板梯队”后，可横向比较各梯队涨停板的“涨停时间、封单、主力净额”，并明确说“封单金额越大”是观察涨停板强度的要素，见[官方产品说明](https://www.kaipanla.com/article/39873)。另一篇官方《复盘啦》说明也将“涨停封单”列入涨停股复盘指标，见[官方复盘说明](https://www.kaipanla.com/article/35181)。这些材料给出 KPL 产品层的明确中文语义，但**不是公开 API 字段号或单位合同**。

项目适配器 [`get_kpl_limit_up_detail`](../../../stock_common/sc_kpl.py) 请求 `a=DailyLimitPerformance`，并将响应 `row[6]` 映射为 `seal_amount`、`row[7]` 映射为 `max_seal`。全量保留样本均为正的数值封单，且不超过同一响应的最大封单字段；有原始行副本时 `row[6]` 和 `col_06` 与 `seal_amount` 精确对应。唯一同日同股 KPL W8 重合的封单金额以人民币元表示并精确匹配，提供单位的同产品实证旁证。结合官方产品标签、精确适配路径和全量样本的一致性，足以定案为 KPL 封单金额；但不把第三方位置表或同路线单例当成官方 API 合同。

## 定案边界

- 仅确认 `开盘啦(kpl_limit_up_detail)::seal_amount` 的产品字段角色和单位；不创建跨来源映射。
- 不推断数值是盘中实时、首次封板、收盘快照或其他具体采样时点；官方公开资料没有说明。
- 不把 `max_seal` 与本字段合并。它仍是未验证字段；`seal_amount <= max_seal` 仅保留为未来判别线索。
- 不改变采集、限流、缓存或报告输出。
- 没有运行采集；使用保留的 raw/meta、先前 KPL W8 研究和公开官方网页。
