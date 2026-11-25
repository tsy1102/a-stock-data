# 2026-11-26 开盘啦精选板块主力净额来源内核验

## 精确路径与结论

注册表字段身份为 `市场源(market_sources)::main_inflow`；本裁决仅限开盘啦精选板块接口 `kpl_plate_strength.[*].main_inflow`，其原始响应位置为 `RealRankingInfo` 行数组第 6 项（从 0 开始），适配器同时保存在 `raw_columns.col_06` 与 `__raw_row__[6]`。不把结论推广到其他 `market_sources` 子接口、`开盘啦(kpl)` 个股字段或历史 Levistock 记录。

**结论：**该精确接口字段表示开盘啦精选板块的主力净额；正值代表净流入，负值代表净流出。底层接口未公开金额单位，本次不填写单位，不推断资金分类算法，也不建立跨源映射。

## 路径和公开产品语义

- 项目适配器 [`stock_common/sc_kpl.py`](../../../stock_common/sc_kpl.py) 的 `get_kpl_plate_strength()` 请求 `a=RealRankingInfo`、`c=ZhiShuRanking`、`ZSType=7`，并将 `row[6]` 写入 `main_inflow`；`capture_raw=True` 同时保留完整数组和 `raw_columns.col_06`。
- 开盘啦官方文章[如何用「开盘啦」看懂每一轮行情](https://www.kaipanla.com/article/39810)将精选板块强度、板块资金流及区间净额作为该产品的板块分析指标；官方文章[盘后教程：如何让复盘更有条理？](https://www.kaipanla.com/article/42661)说明按板块查看区间净额，用于观察资金净流入。二者确认的是官方产品层面的板块净额语义，不是底层 API 字段号合同。
- 第三方公开逆向文档 [LowellLee/kpl：KPL接口.md](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.md)记录同一 `RealRankingInfo` / `ZhiShuRanking` / `ZSType=7` 行结构，并把第 6 项标为板块主力净额。本证据只用来定位待核原始列，不作为官方契约；最终范围由项目适配器、原始列存档、官方产品语义及以下留存样本共同限定。
- 曾检索到的旧官方板块主力净额文章路径当前返回“暂无数据”并跳回首页；本裁决不使用该不可访问页面的缓存内容。官网没有公开可复核的 `RealRankingInfo` 原始列号和单位合同。

## 留存原始样本复核

按 [`scripts/capture_retention.py`](../../../scripts/capture_retention.py) 的 `MIN_CAPTURE_DATE=2026-10-15` 过滤，仅读取边界内的 `raw_market_sources.json`。共检查 24 个归档文件，其中 23 个含精选板块响应，共 460 行、126 个板块代码。目录名只用于定位文件，不作为来源实际数据日；本次结论来自同一响应记录内的字段映射和算术关系，不推断行情日期。

| 检查项 | 比较数 | 命中 | 反例/缺失 |
|---|---:|---:|---:|
| 归一化 `main_inflow/main_buy/main_sell` 与原始数组位置 6/7/8 及 `raw_columns.col_06/07/08` | 460 | 460 | 0 |
| 信息样本中的 `main_inflow = main_buy + main_sell` | 452 | 452 | 0 |
| `col_06` 与同记录 `main_inflow` 完全相等 | 460 | 460 | 0 |

另有 8 行三值均为零，作为无信息占位行纳入原始映射核对，但不用于净额语义的算术判断。其余净额值分布为正 296 行、负 156 行，且主买候选值均非负、主卖候选值均非正；这只是支持净额分解的结构证据，本次不据此定案 `main_buy`、`main_sell` 或 `col_07`、`col_08` 的业务语义。逐行数据见[审计 CSV](../research/20261126_kpl_sector_net_audit.csv)；输入文件及 SHA-256 见[原始文件清单](../research/20261126_kpl_sector_net_manifest.csv)。审计 CSV SHA-256：`444fcd68cbfd5d3851e40c53c6dd34e6d47a6be1d778fd5f59467b2932d718b1`；清单 SHA-256：`4efb09dd2b0f787fc278e57965762ddef72d9ca560a0f307df458740b22fa779`。

## 裁决边界

- 只定案 `市场源(market_sources)::main_inflow` 与其精确原始别名 `市场源(market_sources)::col_06`；不把字段身份扩展到同名的 Levistock 历史记录或 KPL 个股接口。
- `main_buy`、`main_sell`、`col_07`、`col_08` 目前只证实同响应列映射、符号分布及其与净额的算术关系；它们的官网板块字段标签和单位尚无同一路径的直接证据，继续保持未验证。
- 单位、算法、接口更新时点及跨源等价均未由本次证据确认；未创建 `mappings`。
