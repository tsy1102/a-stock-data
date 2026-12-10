# KPL `main_inflow` 来源内定案（第 143 轮）

## 结论

将精确路径 `开盘啦(kpl_limit_up_detail)::main_inflow` 定义为 **KPL `DailyLimitPerformance` 个股涨停明细中的主力净额**，单位为人民币元；同一记录满足 `main_inflow = main_buy + main_sell`，卖出分量以负值表示。规范身份采用来源限定名 `kpl_limit_up_stock_net_inflow`，不建立与 KPH、东财或其他提供方的字段映射，也不据此认定接口可替代。

本次修复的是 R142 因跨提供方证据被撤回后，未重新评估 KPL 同接口来源内证据的缺口。R142 的撤回仍然有效：先前 KPH 数值相等不作为本次定案依据。

## 样本资格与覆盖

仅读取保留边界 `2026-10-15` 之后的 32 个 KPL 归档目录（最晚 `2026-12-08`）。每个目录同时满足 `meta.json.sources.kpl.status=ok`、`n_error=0`，且 `meta.json.sources.kpl.as_of_date`、`raw_kpl.json.trade_date`、`raw_kpl.json.capture_date` 与目录数据日完全一致。没有用运行自然日或目录名单独推断来源数据日。逐文件 raw/meta SHA-256 见 [采集清单](20261211_kpl_main_inflow_capture_manifest_round143.csv)。

| 检查 | 结果 |
|:--|--:|
| 来源日期合格的归档 / 唯一来源交易日 | 32 / 32 |
| 个股记录 | 2456 |
| 不同股票代码 | 1291 |
| `main_inflow = main_buy + main_sell` | 2456/2456 精确相等 |
| 其中净额非零记录 | 2430，全部满足等式 |
| 全零净额记录 | 26，只作为覆盖记录、不单独证明语义 |
| `main_buy >= 0` 且 `main_sell <= 0` | 2456/2456 |
| 含完整原始行及 `raw_columns.col_08` 的记录 | 2426/2456 |
| `__raw_row__[8]` 与 `main_inflow` 逐值一致 | 2426/2426 |
| `raw_columns.col_08` 与 `main_inflow` 逐值一致 | 2426/2426 |

明细见 [逐股逐日审计表](20261211_kpl_main_inflow_samples_round143.csv)，SHA-256：`37a6d4caddd8f2d0ceb692dce5334b92eeb3713f69dabb210fa529be0d60e4a7`；归档清单 SHA-256：`4877091d59228d3a281d0d72e0daf81eabcab8990116686cd6c0272988732dd6`。原始 API 路径由项目适配器映射：[`get_kpl_limit_up_detail`](../../../stock_common/sc_kpl.py) 将同一 KPL 响应行 `row[8]` 保存为 `main_inflow`，并保留 `raw_columns.col_08` 与 `__raw_row__`。无原始位置副本的 30 条旧记录只参与归一字段算术校验，没有计入 raw 路径映射校验。

## 官方标签与同接口来源内证据

开盘啦官网首页的“市场风口”股票表并列展示“主力净额、主力买入、主力卖出”，见 [开盘啦行情页](https://www.kaipanla.com/page)。官网复盘说明也把涨停时间、涨停原因、封单与主力净额列为涨停股复盘信息，见[官方复盘啦说明](https://www.kaipanla.com/article/35181)。这些页面给出的是 KPL 产品术语，不是 `DailyLimitPerformance` 的数组字段合同；本次不把它们单独当作 API 路径证明。

组成字段 `main_buy`、`main_sell` 已由此前 KPL 来源内裁决确认：其完整路径、符号方向和元单位见[2026-11-18 裁决](../adjudications/20261118_kpl_main_buy_sell_empirical_semantics.md)。本轮对撤回后仍为未验证的精确 `main_inflow` 路径，独立检查了同一 `DailyLimitPerformance` 记录：32 个来源日期的 2,456 行均与已验证的买入、卖出分量精确守恒，2,430 条非零记录无反例；有原始留档的记录又逐行确认 `row[8]`、`col_08` 与规范路径一致。结合官网对同一产品“主力净额”这一标签，足以确认该列是主力净额，不需要借 KPH 的数值或第三方跨源对撞。

## 定案边界

- 仅定案 `开盘啦(kpl_limit_up_detail)::main_inflow` 的业务角色和人民币元单位。
- 不推断 KPL 内部“主力”分类阈值、交易主体分类算法或资金计算细节。
- 不建立与 KPH `net_inflow`、KPL 其他接口、东财或第三方仓库的映射；不改变采集路由、频率和限流。
- 官网产品页为展示标签证据；第三方字段表没有参与本轮判断。
