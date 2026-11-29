# 未知字段轮动第 43 轮：东方财富龙虎榜买卖比例、席位编码与 D20/D30

## 本轮目标与边界

承接第 42 轮遗留的 8 个精确路径：`BUY_RATIO`、`SELL_RATIO`、`BUY_SEAT`、`SELL_SEAT`、`BUY_SEAT_NEW`、`SELL_SEAT_NEW`、`D20_CLOSE_ADJCHRATE`、`D30_CLOSE_ADJCHRATE`。所有结论限定于 `市场源(market_sources)::dragon_tiger_today[]`，不建立跨来源映射，也不改变采集配置。

本轮使用 11 月 27 日目标数据日的 50 行采集样本、保留期内 2026-10-15 至 10-20 的 294 行历史主表、通过项目 Eastmoney 适配器取得的买卖席位与营业部明细，以及东方财富官方页面。请求与原始行、哈希、比例计算、逐席样本和历史摘要见[接口样本 JSON](20261129_eastmoney_lhb_ratio_seat_horizon_api_samples.json)、[比例审计](20261129_eastmoney_lhb_ratio_seat_audit.csv)、[逐席审计](20261129_eastmoney_lhb_seat_positions_audit.csv)及[裁决证据](../adjudications/20261129_eastmoney_lhb_ratio_seat_horizon_evidence.md)。

## 裁决结果

- `BUY_RATIO` / `SELL_RATIO`：限定为龙虎榜买入/卖出金额前五席位金额占该证券全日成交额的百分比，不是龙虎榜所有席位的合计占比。2026-10-15 的两只股票中，五个 `TOTAL_BUYRIO` / `TOTAL_SELLRIO` 合计乘 100、以及对应五席金额除以同响应 `ACCUM_AMOUNT` 再乘 100，均与主表字段吻合；四项逐事件比较均命中，最大误差小于 `1e-8` 个百分点。只裁决来源字段语义，不生成跨源映射。
- `BUY_SEAT` / `SELL_SEAT`：确认是按买入/卖出金额排序的前五席位类别编码序列，每一位对应一个席位。两只股票的 20 个席位逐位复现主表编码。样本中 `OPERATEDEPT_CODE=0` 且名称为“机构专用”的席位编码为 `3`；观察到的非零营业部/席位代码对应 `1`。只确认观察到的编码关系，不声称完整代码表，也不推断未观察代码。
- `BUY_SEAT_NEW` / `SELL_SEAT_NEW`：与对应旧键在 294/294 条历史行和当前采集 50/50 行中转成文本后相同；因此是相同五位编码序列的文本序列化变体，不另造字段含义。旧/新字段分别保留来源路径，但共享同一 canonical。
- `D20_CLOSE_ADJCHRATE` / `D30_CLOSE_ADJCHRATE`：东方财富官方营业部历史交易明细页列有“上榜后20日”和“上榜后30日”；同证券、同上榜日的营业部明细 4 行与主表 D20/D30 值分别 4/4 相同，表明这些是上榜事件层面的后续表现值，不随席位变化。历史主表分别有 279 和 126 个非空观测。只确认官方期限角色和接口值的事件层级；不推断该期限按自然日还是交易日推进，不宣称具体复权公式或基准。

官方页面：[东方财富龙虎榜详情](https://data.eastmoney.com/Stock/tradedetail.html)展示每日龙虎榜表及上榜后 1/2/5/10 日列；[东方财富营业部历史交易明细](https://data.eastmoney.com/stock/lhb/yyb/10003165.html)展示营业部明细及上榜后 1/2/3/5/10/20/30 日列。D20/D30 的官方期限依据来自后者，未把其页面列误说成个股详情主表的可见字段。

## 主字典同步与剩余未知

使用 `empirical_source_semantics` 裁决入口将上述 8 条精确路径写为 `verified`，并重生成 registry 派生视图。历史别名字段不建立 `mappings`，也不把单源语义扩展成其他来源的字段映射。

| 统计 | 第 42 轮后 | 第 43 轮后 |
| --- | ---: | ---: |
| 本轮龙虎榜未知路径 | 8 | 0 |
| 日常来源 `unverified` | 511 | 503 |
| 全来源 `unverified` | 631 | 623 |

剩余 503 条日常来源未知路径继续按轮动策略探索；本轮不把 D20/D30 的期限实现细节或席位数字的完整代码表伪装成已知事实。

## 验收与提交

- 裁决预览和应用均通过，8 条路径全部写入 `verified`；原生路径及聚合 registry parity 通过。
- 完整离线验收通过：语法 302 文件、mypy 279 文件、Black 285 文件、数据访问/字典同步/canonical contract 全部通过；离线测试 1,720 passed、1 skipped、52 个 `real_network` 用例按规约排除、12 subtests passed。
- 本轮研究、逐条证据、裁决、生成视图和本报告作为同一批次本地提交；按当前目标不推送远端。
