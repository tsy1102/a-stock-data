# Eastmoney 龙虎榜上榜后表现字段证据（Round 42）

## 范围与来源

- 上游接口：`RPT_DAILYBILLBOARD_DETAILSNEW`，经项目适配器 `stock_common.sc_datasource._eastmoney.eastmoney_datacenter` 查询。
- 补样请求范围：2026-10-15 至 2026-10-20，含首尾；实际返回日期 `2026-10-15, 2026-10-16, 2026-10-19, 2026-10-20`。
- 采集时间：`2026-11-29T07:53:17+08:00`（北京时间）。
- 原始行数：294；逐日期行数：`{"2026-10-15": 66, "2026-10-16": 66, "2026-10-19": 80, "2026-10-20": 82}`。一只证券可能因多条上榜原因有多行。
- 原始样本：[`20261129_eastmoney_lhb_followup_rows_20261015_20261020.json`](../research/20261129_eastmoney_lhb_followup_rows_20261015_20261020.json)；SHA-256 `720edccb1f3cf42d120603180f2ab4a0b7fdd7a1a19f3bfc8da467a7abbd5d31`。请求范围从保留边界 2026-10-15 起，没有使用更早样本。
- 网络状态：通过项目 `eastmoney_datacenter` 适配器；端点全局节流为 1 请求/秒。适配器不暴露重试次数，故这里只记录查询调用，不宣称底层 wire attempt 数。

## 可定案字段

东方财富官方龙虎榜详情页在扩展表头明确列出“上榜后1日、上榜后2日、上榜后5日、上榜后10日”；页面同一表头同时给出上榜日、收盘价、涨跌幅等基准上下文。该批 `RPT_DAILYBILLBOARD_DETAILSNEW` 返回记录中，相应完整路径 `dragon_tiger_today[].D1_CLOSE_ADJCHRATE`、`D2_CLOSE_ADJCHRATE`、`D5_CLOSE_ADJCHRATE`、`D10_CLOSE_ADJCHRATE` 均出现非空实数，覆盖分别为 286/294、286/294、286/294、279/294。

结合字段名 `CLOSE_ADJCHRATE`、官方页面期限列及接口响应路径，四项登记为东方财富龙虎榜“上榜后第 N 日收盘复权涨跌幅表现值”，单位 `%`。本结论只确认来源字段角色、期限和量纲；没有声称独立重算复权基准或收益公式。官方页面：[每日龙虎榜详情](https://data.eastmoney.com/Stock/tradedetail.html)。另一个公开实现对同一报告名列出 D1/D2/D5/D10 接口字段，可作协议线索而非独立权威：[adata 东财数据实现](https://gitextract.com/1nchaos/adata)。

## 仍未裁决

- `D20_CLOSE_ADJCHRATE` 与 `D30_CLOSE_ADJCHRATE` 在本样本分别有 279/294 和 126/294 个非空值，但官方页面可见表头只展示 1/2/5/10 日。没有找到足以将 D20/D30 与官方展示字段精确绑定的东方财富一手定义，继续保持未知。
- `BUY_RATIO` / `SELL_RATIO`：本批及 11/27 样本中，与 `BILLBOARD_BUY_AMT` / `BILLBOARD_SELL_AMT` 除以 `ACCUM_AMOUNT` 的简单比例并非逐行稳定吻合，也不等于龙虎榜成交额比例。保留未知，不把部分吻合写成公式定案。
- `BUY_SEAT` / `SELL_SEAT`：值为多位数字编码；`BUY_SEAT_NEW` / `SELL_SEAT_NEW` 分别与旧键在本批 294/294 行文本化后相等，但未找到编码各位含义或官方数据字典。相等只能作为关系线索，四条路径均继续未知。

## 日期资格

行级 `TRADE_DATE` 是龙虎榜上榜/事件日期；后续表现期限从该事件日向后计。补样响应日由记录字段核实，不以请求时间或本地目录替代。对 2026-11-27 当前批次，六个后续表现字段均为空是因为未来观察窗口尚未成熟，不将空值解释为恒空字段。
