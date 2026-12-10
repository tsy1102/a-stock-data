# KPL max_seal 精确接口路径复核（第 146 轮）

## 结论

本轮不定案 `开盘啦(kpl_limit_up_detail)::max_seal`，继续保留 `unverified`。公开资料提供了“最大封单”这一强语义线索，但其历史请求路由与项目实际路由不完全相同；仅凭接口名相同，不能把 row[7] 的释义直接套到项目的请求路径。日常未知路径数保持 320。

## 已核实事实

1. 开盘啦官方产品说明表示，完整连板梯队可比较涨停时间、封单和主力净额，并以封单金额作为涨停强弱观察项（[官方产品说明](https://www.kaipanla.com/article/39873)）；官方复盘说明也将涨停封单列入复盘指标（[官方复盘说明](https://www.kaipanla.com/article/35181)）。官方页面没有给出 DailyLimitPerformance 的数组列号、最大封单单位或统计时段。
2. LowellLee/kpl 的公开逆向资料记载历史请求使用 apphis.longhuvip.com、a=DailyLimitPerformance、c=HisHomeDingPan，并在响应示例中标 row[6] 为封单、row[7] 为最大封单（[KPL 接口文档](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.md#L1398-L1449)）。它是非官方客户端/逆向文档，只能提供接口线索，不能单独当作 KPL 官方合同。
3. 项目适配器 [get_kpl_limit_up_detail](../../../stock_common/sc_kpl.py) 使用 a=DailyLimitPerformance；有 date 时选择 host=his，但请求参数仍设 c=HomeDingPan。该路由与公开逆向文档的 c=HisHomeDingPan 不一致。当前代码和保留 raw 没有记录服务端完整请求 URL，因而不能仅凭 2456 条响应反推 c 参数在服务端是否等价。
4. 复用 R145 已逐批校验的保留期 KPL 数据：32 个来源日、2456 条记录、1291 只股票。2426 条保留原始行副本的记录中，项目 row[7]/raw_columns.col_07 与归一化 max_seal 逐值相同；另外 30 条没有原始行副本，不能用于位置映射校验。全体记录均满足 max_seal >= seal_amount，其中 3 条相等。这些结果证明项目提取一致、数值关系合理，但自身不能证明 row[7] 的业务含义。
5. 2026-12-04 长华集团有一条同产品 KPL W8 路线的同日同股值与 row[29] 最大封单金额相同，为 13,241,534 元。它是同提供方路线线索，单例不足以确认当前 DailyLimitPerformance 路由字段语义或接口可替代性。
6. Tushare 的 KPL 汇总字段表把 limit_order 与 lu_limit_order 分别标为封单、最大封单（[字段表](https://github.com/waditu-tushare/tushare-skill/blob/master/references/%E6%95%B0%E6%8D%AE%E6%8E%A5%E5%8F%A3/%E8%82%A1%E7%A5%A8%E6%95%B0%E6%8D%AE/%E6%89%93%E6%9D%BF%E4%B8%93%E9%A2%98%E6%95%B0%E6%8D%AE/%E6%A6%9C%E5%8D%95%E6%95%B0%E6%8D%AE%EF%BC%88%E5%BC%80%E7%9B%98%E5%95%A6%EF%BC%89.md#L190-L216)）。该汇总接口不是独立数据源，也没有证明它与项目的 host/c 参数完全对应，只作为术语旁证。

## 样本资格与证据边界

样本仍限于项目保留边界之后的 2026-10-15 至 2026-12-08；逐来源日的 as_of_date、raw_kpl.trade_date、raw_kpl.capture_date、状态和文件哈希见[第 145 轮采集清单](20261211_kpl_seal_amount_capture_manifest_round145.csv)。逐条值与 raw 位置副本见[第 145 轮样本表](20261211_kpl_seal_amount_samples_round145.csv)，SHA-256：57d2279e368bdfbc15aa948f6ab04b30e4029c8029a8a548ceb1cbece91d9728。本轮没有运行采集，也没有把盘中或跨来源数据加入样本。

| 核验项 | 结果 |
|:--|--:|
| 合格 KPL 来源日 | 32 / 32 |
| 记录数 / 不同股票 | 2,456 / 1,291 |
| 原始 row 副本中 row[7]、col_07 与 max_seal 一致 | 2,426 / 2,426 |
| max_seal 小于同记录 seal_amount | 0 |
| max_seal 等于 seal_amount | 3 |
| 同产品 W8 同股同日重合 | 1 条 |

## 后续核验条件

- 先确认历史采集实际使用的 host、c、a、参数组合；将项目的 host=his、c=HomeDingPan 与资料中的 apphis、c=HisHomeDingPan 做同路由验证。不能因 a 相同就默认响应字段映射相同。
- 取得针对项目实际路由的 KPL 资料/可见页面标签，或经授权进行低频、可审计的同路由对照，确认 row[7] 对应最大封单以及金额单位后，再决定是否定案。统计时窗和算法可以继续标为未知，不必阻碍稳定字段角色定案。
- 在路由差异未查明前，不改采集参数，不以 KPH、东财或汇总接口的值作为独立碰撞锚。

本轮仅更新研究记录与待审队列，不改主字典字段状态或采集代码。
