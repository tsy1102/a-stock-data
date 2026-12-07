# KPL W8 `limit_pattern_text` 来源内语义核验（2026-12-07）

## 核验对象

- 精确来源：`开盘啦(kpl_w8)`。
- 精确路径：`data.list[*][23]`，对应注册表路径 `limit_pattern_text`。
- 适配器：`stock_common/sc_datasource/_pools.py::kpl_get_stock_list_w8()`；请求 `apphis.longhuvip.com` 的 `ZhiShuStockList_W8`。
- 路径到字段名的索引关系见 [`field_source_reference.md` §12.21.1](../../field_source_reference.md#12211-zhishustocklist_w8-个股详情完整-63-字段定义表最有价值的发现)。该位置表来自第三方 `kaipanla-data-parser` README 与 `crawler_batch.py` 的交叉整理，不当作开盘啦官方 API schema。

## 保留样本

| 请求日期 | 行数/唯一股票数 | `[23]` 非空值 | 判断 |
|:--|--:|:--|:--|
| 2026-11-20 | 23 / 23 | 无 | 空值不作为语义反例 |
| 2026-12-04 | 27 / 27 | `605018` 长华集团 = `首板` | 唯一有信息量的文本观测 |

原始响应分别保存在[11 月 20 日样本](../research/20261205_kpl_w8_20261120_sample.json)和[12 月 4 日样本](../research/20261205_kpl_w8_20261204_sample.json)。两批合计 50 个股票-请求日观察、27 个不同股票代码；49 个空值被排除在语义比较之外，不把空值解释成“非涨停”或某个枚举值。唯一非空值没有冲突。

## 官方产品语义对照

开盘啦官网产品文章直接使用“首板还是连板”“一板、二板及三板”等板型/梯队术语，并举出“5 连板”和“4 只首板”的示例：[《判断市场情绪的指标股用法！》](https://www.kaipanla.com/article/37451)、[《盘后教程：如何让复盘更有条理？》](https://www.kaipanla.com/article/42661)。因此 W8 样本中的 `首板` 与开盘啦公开产品所用的涨停梯队/板型标签相符。

## 裁决范围

确认 `limit_pattern_text` 是开盘啦 W8 中描述个股涨停板阶段/梯队的文本标签。证据只覆盖已观察到的 `首板` 标签；不确认完整枚举、不推导“N 天 M 板”的统计窗口或服务端计算公式，也不声明该字段冻结在请求日期。此裁决仅确认 `开盘啦(kpl_w8)` 来源内语义，不建立 KPL 与 KPH、东财或其他来源的字段映射。
