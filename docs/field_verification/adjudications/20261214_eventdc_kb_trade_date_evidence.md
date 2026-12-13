# 东财 IPO `KB_TRADE_DATE` 来源内定案证据（第 190 轮）

复核日期：2026-12-14。目标仅限 `东财-event_dc(IPO发行记录)::ipo_calendar[].KB_TRADE_DATE`。本结论限定于上市后前五个交易日不设价格涨跌幅限制的现行新股规则样本，不把该语义无条件外推到所有历史 IPO。

## 接口和实时样本

项目适配器 `stock_common/sc_datasource/_events.py::ipo_calendar_recent()` 调用东方财富数据中心 `RPTA_APP_IPOAPPLY`。本轮复用 2026-12-14 00:34:04（北京时间）保存的东方财富官方实时响应，不重新采集；响应服务器日期为 `Sun, 13 Dec 2026 16:34:04 GMT`。完整未删行响应 SHA-256：`86cab7b48eec3c49a9f7d2c68d85f1af6b2395031f169a169163e4977c895660`，见[原始响应](../research/20261214_eventdc_ipo_live_date_crosscheck_response_round186.json)。

该响应共 100 行；`KB_TRADE_DATE` 非空 44 行，分别覆盖上交所科创板 13 条、上交所主板 6 条、深交所创业板 17 条和深交所主板 8 条。非空值对应的 44 行 `LISTING_DATE` 均非空，`OPEN_DATE` 均为空。逐行原始值和接口字段见[实时交叉核验表](../research/20261214_eventdc_ipo_live_date_crosscheck_round186.csv)，SHA-256：`d2bd2814c94f6c626cbdc3b3dee67cc2ba0f023683498f1d46d01c04d67547a9`。

## 日期关系和官方规则

- 逐行按项目纯本地 A 股交易日历 `stock_common.stock_calendar.add_trading_days(LISTING_DATE, 5)` 计算。该函数从上市日之后数 5 个交易日，不把周末补班日当作证券交易日。
- 44/44 个计算日期与响应 `KB_TRADE_DATE` 完全相同；没有反例。完整逐行计算和板块标签见[44 条交易日偏移审计表](../research/20261214_eventdc_kb_trade_date_sessions_round190.csv)，SHA-256：`e5b5de91b88c77e257abf7c376d9ada00ee1a23ac2e1d5fd8356d4be179f5826`。
- 44 条上市日期覆盖 2026-04-24 至 2026-12-02。2026-07-06 之前，沪深两所当时有效的 2023 年交易规则均规定 IPO 上市后前 5 个交易日不实行价格涨跌幅限制；7 月 6 日起，两所 2026 年修订规则继续保留该五日安排。分别见[上交所 2023 年规则（已被后续版本取代，适用于前段样本）](https://www.sse.com.cn/lawandrules/sselawsrules2025/repeal/rules/c/c_20250612_10824490.shtml)、[深交所 2023 年官方问答](https://www.szse.cn/www/investor/knowledge/qa/t20230509_600303.html)、[上交所 2026 年现行规则](https://www.sse.com.cn/lawandrules/sselawsrules2025/stocks/exchange/c/c_20260424_10816482.shtml)和[深交所 2026 年规则发布通知及规则正文](https://www.szse.cn/lawrules/rule/trade/current/t20260424_620190.html)（[规则 PDF，第 3.3.15 条](https://docs.static.szse.cn/www/lawrules/rule/stock/trade/W020260424690713155663.pdf)）。
- 2026 年交易日按两所官方休市安排核对。特别是 9 月 30 日上市的 001246：10 月 1—7 日休市、10 月 8 日恢复交易，10 月 10 日虽为调休工作日但证券市场周末休市；10 月 8、9、12、13、14 日为上市后 5 个交易日，因此 `KB_TRADE_DATE=2026-10-14`，不是简单加 5 个自然日。见[上交所 2026 年休市安排](https://big5.sse.com.cn/site/cht/www.sse.com.cn/disclosure/dealinstruc/closed/?from=timeline&isappinstalled=0)和[深交所 2026 年休市通知](https://www.szse.cn/www/disclosure/notice/general/t20260917_622911.html)。

两所规则共同解释了当前制度样本中的完整关系：上市日及随后 4 个交易日是前五个无涨跌幅限制交易日，`LISTING_DATE` 后第 5 个交易日是上市后第 6 个交易日，也是首个适用涨跌幅限制的交易日。44 条样本均满足此关系，支持将当前制度下的 `KB_TRADE_DATE` 解释为该日期。

## 与 `OPEN_DATE` 的区分及历史边界

- 本轮 44 条新股记录中，`KB_TRADE_DATE` 有值而 `OPEN_DATE` 全空；两者不是同一响应字段。东方财富新股详情页第一方脚本把 `OPEN_DATE` 标作“开板日期”，相关脚本审查和哈希见[第 186 轮证据](20261214_eventdc_ipo_apply_market_evidence.md)。因此不得把本轮定案改写成“开板日”。
- 留存的 2026-12-08 event_dc 样本另有 20 条 1991—1995 年 IPO 记录；20/20 的 `LISTING_DATE`、`OPEN_DATE`、`KB_TRADE_DATE` 三者相等。该历史现象与当前五日规则样本不同，现有证据未解释不同发行制度下该字段的生成逻辑。本轮不把当前制度的“上市日后第 5 个交易日”公式推广到这些早期记录；其历史解释仍需按当期制度单独核查。样本见[保留原始响应](../20261208/raw_event_dc.json)。
- 东方财富公开资料未找到把字段名 `KB_TRADE_DATE` 直接绑定到官方中文释义的版本化字段表。本次是官方 endpoint 数值、两所正式交易规则和逐行交易日关系的来源内实证定案，不声称发现了该字段的独立官方 schema。

## 裁决范围

**规范释义：** 在本轮验证的现行五日无价格涨跌幅限制 IPO 制度记录中，`KB_TRADE_DATE` 表示上市后的第 6 个 A 股交易日，即首个适用价格涨跌幅限制的交易日。它不等于详情页的 `OPEN_DATE`“开板日期”。早期历史 IPO 的字段解释不由本轮推定。

本轮没有运行采集或补采，没有使用盘中样本；日期推算仅调用本地交易日历函数。
