# 2026-11-26 开盘啦精选板块主力买卖字段来源内核验

## 精确路径与结论

本裁决仅覆盖项目适配器的开盘啦精选板块 `RealRankingInfo` 响应（`c=ZhiShuRanking`、`ZSType=7`）及同一行中的归一化字段和原始别名：

- `市场源(market_sources)::main_buy` ↔ `raw_columns.col_07` ↔ `__raw_row__[7]`
- `市场源(market_sources)::main_sell` ↔ `raw_columns.col_08` ↔ `__raw_row__[8]`

**结论：**`main_buy` 是该精选板块行的主力买入项；`main_sell` 是主力卖出项，原始响应按负数记录。两者都对应资金金额，但原始单位未公开，注册表单位留空。不得把该定义推广到开盘啦个股榜单、其他板块接口或其他 `market_sources` 子接口。

## 字段映射与公开产品语义

- 项目适配器 [`stock_common/sc_kpl.py`](../../../stock_common/sc_kpl.py) 的 `get_kpl_plate_strength()` 请求 `RealRankingInfo` / `ZhiShuRanking` / `ZSType=7`，将 `row[7]` 与 `row[8]` 分别映射为 `main_buy` 与 `main_sell`，并在 `capture_raw=True` 时保留原始数组及 `raw_columns.col_07/col_08`。
- 开盘啦官方文章[如何用「开盘啦」看懂每一轮行情](https://www.kaipanla.com/article/39810)把精选板块强度、资金净额与资金流向作为板块分析指标；官方[盘后复盘教程](https://www.kaipanla.com/article/42661)也说明按板块观察区间净额。官方资料支持这些值属于精选板块资金指标，但没有发布 `RealRankingInfo` 原始数组列号或原始单位。
- 第三方逆向资料 [KPL 接口说明](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.md)在与项目相同的接口及参数示例中，把数组位置 7、8 标为“主买”“主卖”；其 [接口实现](https://github.com/LowellLee/kpl/blob/master/kpl_client.py)也将 `r[7]`、`r[8]` 分别映射为 `main_buy`、`main_sell`。该资料仅作原始列的次级定位证据，结论还要求项目适配器映射、逐行原始样本和净额算术关系同时成立，不单独据此定案。
- 前一项同源裁决已将 `main_inflow` 确认为精选板块主力净额。该裁决不定义买卖项；本次只用 `main_inflow` 作为同一响应内的算术校验值，不建立跨源映射。

## 留存样本复核

按 [`scripts/capture_retention.py`](../../../scripts/capture_retention.py) 的保留边界，从 24 个归档中核查 23 个含精选板块响应的原始文件，共 460 行、126 个板块代码。目录名不作来源实际数据日证据。逐行审计见[原始行审计 CSV](../research/20261126_kpl_sector_net_audit.csv)，输入路径及 SHA-256 见[原始文件清单](../research/20261126_kpl_sector_net_manifest.csv)。

| 校验 | 样本数 | 命中 | 反例/排除 |
|---|---:|---:|---:|
| `main_buy`、`raw_columns.col_07`、`__raw_row__[7]` 相等 | 460 | 460 | 0 |
| `main_sell`、`raw_columns.col_08`、`__raw_row__[8]` 相等 | 460 | 460 | 0 |
| 信息行 `main_inflow = main_buy + main_sell` | 452 | 452 | 0 |

452 条信息行的 `main_buy` 均为正、`main_sell` 均为负；另 8 行三值全零，作为占位行保留列映射核对，不用于语义算术判断。该关系验证的是同一接口中的资金买卖分项与净额关系；不代表交易所原始逐笔资金，不确认资金分档算法，也不证明跨来源等价。

## 裁决边界

- 只定案以上精确 `market_sources` 路径；`main_buy/main_sell` 的另一接口或另一来源身份不继承本结论。
- 原始单位、统计算法、更新时间和是否与其他来源的买卖资金等价均未确认。
- `col_07/col_08` 是同一原始行的存档别名，不是额外的独立观测，也不形成 `mappings`。
