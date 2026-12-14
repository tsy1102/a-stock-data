# 东财 IPO 第 195 轮来源内核验

日期：2026-12-14。范围为东财 `RPTA_APP_IPOAPPLY` 已保存响应中的 5 条待核路径：`TYPE`、`NETFLOWIN`、`OFFLINE_PLACING_UPPER`、`START_DATE`、`CONTINUOUS_N1WORD_NUM`。没有运行项目采集或补采；仅使用保存的响应、项目取数路径和公开的东方财富页面/发行公告。IPO 事件日期按事件核验，不把页面查看日、文件写入日或运行自然日当作来源业务日期。

## 样本和完整路径

- [第 191 轮保存响应](../research/20261214_eventdc_ipo_market_types_response_round191.json) SHA-256：`6b2cc1f946a6bb8c7e108c17581b46069333ccaa8f7460cdb8adc6a2d9248e32`。共 100 行、100 个不同证券代码。
- 项目 [`_events.py`](../../../stock_common/sc_datasource/_events.py) 的 `ipo_calendar_recent()` 调用 `RPTA_APP_IPOAPPLY`；[原始响应清单](../research/20261214_eventdc_ipo_candidate_inventory_round195.csv)保留 5 个目标和同记录比较键，逐字段全量审计见 [TYPE 审计](../research/20261214_eventdc_ipo_type_audit_round195.csv)、[网下发行量审计](../research/20261214_eventdc_ipo_offline_placing_audit_round195.csv)及[上市日资金流审计](../research/20261214_eventdc_ipo_listing_netflow_audit_round195.csv)。
- 响应没有可用的 HTTP `Date` 或 IPO 列表统一 `as_of_date`。本轮只对稳定的发行事件字段和明确的上市事件日作语义核对；没有将这些记录送入行情日频碰撞。

## 定案路径

### `ipo_calendar[].TYPE`：东财 IPO 市场组代码

保存响应的 100/100 条均有 `TYPE`，仅出现 `001` 与 `002`。与同记录已核实的 `TRADE_MARKET` 全量交叉后，`001` 对应上海证券交易所 20 条和深圳证券交易所 27 条；`002` 对应北京证券交易所 53 条，100/100 无反例。代码只表示所见样本中的沪深/北交所分组，不能据此区分沪深或板块，也不宣称完整枚举。

东方财富[傲拓科技新股页](https://data.eastmoney.com/xg/xg/detail/688845.html)显示“上市地点：上海证券交易所科创板”；[优邦科技新股页](https://data.eastmoney.com/xg/xg/detail/301639.html)显示深圳证券交易所；[泓毅股份新股页](https://data.eastmoney.com/xg/jxc/920097.html)显示北京证券交易所。它们分别覆盖沪市、深市和北交所。含义仍限定在 `东财-event_dc(IPO发行记录)::ipo_calendar[].TYPE`，不创建跨源映射。

### `ipo_calendar[].NETFLOWIN`：IPO 上市日主力净流入，单位元

响应中 45 条非空记录都有 `LISTING_DATE`，表现为上市事件字段而非抓取时点字段。选取两条可在东方财富历史资金流表按事件日直接核验的记录：

| 证券 | 响应上市日 | 响应 `NETFLOWIN` 原值 | 官方历史表同日“主力净流入” | 舍入核对 |
| --- | --- | ---: | ---: | --- |
| 猎奇智能（301661） | 2026-12-08 | 994,377,482 元 | 9.94 亿元 | 与 994,000,000 元相差 377,482 元，小于显示精度半宽 500,000 元 |
| 粤芯半导体（301660） | 2026-10-13 | 2,188,799,136 元 | 21.89 亿元 | 与 2,189,000,000 元相差 200,864 元，小于显示精度半宽 500,000 元 |

对应的东方财富[猎奇智能历史资金流](https://data.eastmoney.com/zjlx/301661.html)和[粤芯半导体历史资金流](https://data.eastmoney.com/zjlx/301660.html)页面将记录日期明确列为 2026-12-08、2026-10-13，且目标列名为“主力净流入”。页面显示精度是 0.01 亿元，两个原值均按该显示精度正确舍入。两例都与 IPO 响应中的 `LISTING_DATE` 一致。

因此在这一路径中，`NETFLOWIN` 定为 IPO 上市日的东财“主力净流入”金额，原始单位元；不能解释为募集资金净额（猎奇智能发行公告的预计净募集资金为 1,218,428,000 元，与 `NETFLOWIN` 994,377,482 元不同）。本轮只核验了两个独立上市事件的官方历史页面；其余 43 条非空记录列入审计表但未声称逐条外查。BSE/未上市记录中的空值在当前样本中不是运行缺采证据。

### `ipo_calendar[].OFFLINE_PLACING_UPPER`：网下初始发行股数，单位股

响应中 47 条非空记录。发行公告对两种战略配售情况提供了区分样本：

- 优邦科技（301639）[发行公告](https://data.eastmoney.com/notices/detail/301639/AN202612081832492122.html)列明初始战略配售 3,999,999 股、最终战略配售 2,666,666 股，差额 1,333,333 股转回网下。响应 `OFFLINE_PLACING_UPPER` 为 15,866,668 股；公告在战略配售调整后列出的网下初始发行量为 17,200,001 股，恰好等于原值加回 1,333,333 股。响应另列 `OFFLINE_PLACING_NUM=12,399,501`，这是后续最终网下配售量，和该字段不同。
- 猎奇智能（301661）[发行公告](https://data.eastmoney.com/notices/detail/301661/AN202611241832000991.html)列明初始和最终战略配售均为 4,125,000 股，无战略配售回拨；战略配售后、网上网下回拨前的网下初始发行量为 6,737,500 股，与响应 `OFFLINE_PLACING_UPPER=6,737,500` 精确一致。响应最终网下配售量 `OFFLINE_PLACING_NUM=4,812,500`，同样是另一阶段的数量。

两例表明该字段保留的是根据原始发行/战略配售计划形成的网下初始数量：在最终战略配售少于初始计划时，不等于战略配售回拨后的网下初始量；也不等于后续网上网下回拨后的最终网下配售量。47 条全量原值均保留在审计表；官方阶段性对照 2/2 命中，其中 301639 这条差异样本能区分初始与最终战略配售口径。仅确认东财这一完整路径，不推断其他发行制度或未观察枚举。

## 保留未知并停止重复破解

### `ipo_calendar[].START_DATE`

47 条非空、41 个不同日期。当前 47/47 同时等于 `BALLOT_NUM_DATE` 和 `BALLOT_PAY_DATE`；在本样本里这两类发行事件使用同一天，无法判断 `START_DATE` 专指哪一个事件。它与 `APPLY_DATE`、`ASSIGN_DATE` 均不相等，也不能仅凭日期格式、同日关系或其他字段替它定案。

本轮将目标暂缓。只有取得东方财富第一方对该完整字段的事件绑定，或出现 `BALLOT_NUM_DATE` 与 `BALLOT_PAY_DATE` 不同且 `START_DATE` 能唯一命中其中一类的合格样本，才重开。

### `ipo_calendar[].CONTINUOUS_N1WORD_NUM`

33 条非空，31 条为 `5`，另有 `待上市`、`未开板` 各 1 条；33/33 的 `IS_REGISTRATION=1`。与 `CONTINUOUS_1WORD_NUM` 并非可直接互换：31 条 `5` 的另一字段为空，唯一 `待上市` 同值，`未开板` 另一字段为空。东方财富第一方新股列表脚本对 `CONTINUOUS_1WORD_NUM` 的渲染说明不能作为这个不同完整路径的定义。

本轮将目标暂缓。出现非注册制样本、更多可区分的原始类别，或第一方脚本/页面直接将 `CONTINUOUS_N1WORD_NUM` 绑定到具体含义时再重开。当前空值或同值不代表采集遗漏。

## 本轮结论与边界

- 来源内定案 3 条：`TYPE`、`NETFLOWIN`、`OFFLINE_PLACING_UPPER`；均采用项目要求的来源内实证裁决，不建立跨提供方 `mappings`。
- `START_DATE` 与 `CONTINUOUS_N1WORD_NUM` 保持 `unverified` 并进入目标审阅表的 `deferred`，各自带明确的重开条件。未在本轮完成核验的其他未知字段继续按现有队列轮转。
- 所有字段均能在保存的 100 行响应中找到路径，不存在需要通过补采修复的数据缺口。盘中未启动采集或补采。
