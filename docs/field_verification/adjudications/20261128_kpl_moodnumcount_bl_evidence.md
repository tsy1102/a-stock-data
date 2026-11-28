# KPL MoodNumCount `bl` 来源内实证

## 裁决范围与结论

精确身份为 `市场源(market_sources)::kpl_up_down.broken_ratio`，对应开盘啦 `MoodNumCount` 响应 `list.bl`。它与 `市场源(market_sources)::kpl_broken_ratio.broken_ratio` 是不同端点、不同含义：后者来自 `RiseFallAnalysis.info[0][4]`，表示涨停破板率；前者不表示破板率。

**决定：**在本项目当前固定适配器版本 `VerSion=5.23.0.4` / `apiv=w44` 下，将 `MoodNumCount.list.bl` 定案为全市场成交金额相对前一交易日的百分比变动，复算关系为 `(qscln / q_zrcs - 1) × 100`，结果以百分数表示、保留两位小数。本结论不宣称开盘啦已公开 `bl` 的字段契约或公式，也不外推到其他接口版本。

## 请求路径与本地映射

项目 [`stock_common/sc_kpl.py`](../../../stock_common/sc_kpl.py) 的 `_base()` 固定使用 `VerSion=5.23.0.4`、`apiv=w44`；`get_kpl_up_down()` 请求 `a=MoodNumCount`、`c=MarketMood`，并将 `list.bl` 原样数值映射到 `kpl_up_down.broken_ratio`，同时将 `list.qscln`、`list.q_zrcs` 映射到 `total_amount_wan`、`prev_amount_wan`。后两条精确路径已由 [`20261127_kpl_turnover_amounts_evidence.md`](20261127_kpl_turnover_amounts_evidence.md) 独立核验为当前成交金额、前一交易日成交金额，单位均为万元。

## 保留样本逐批公式复核

按 [`scripts/capture_retention.py`](../../../scripts/capture_retention.py) 的 `MIN_CAPTURE_DATE=2026-10-15`，检查了 2026-10-16 至 2026-11-27 间所有可用的完整 `MoodNumCount` 原始响应，共 25 个批次。每批 `meta.sources.kpl.status` 均为 `ok`，`qscln`、`q_zrcs`、`bl` 均存在且分母非零。用同一响应的两个已核成交额逐批计算 `(qscln / q_zrcs - 1) × 100`，再按百分数保留两位小数，25/25 与原始 `bl` 完全相等；没有项目样本反例。该关系是同一响应的来源内复算，不依赖不同接口之间的日期继承或行情对撞。

每批归档并未保存独立的请求参数快照，因此不能从 raw/meta 文件逐批读取 API 版本。仓库历史显示项目在 2026-08-14 将 KPL 请求固定为 `w44` / `5.23.0.4`，该设置早于本次使用的全部样本日期，期间至当前没有另一处版本覆盖。故历史批次按当时项目适配器版本归属；这是由仓库代码历史支持的版本范围，不是每批 raw 内的版本字段。

逐批原值、复算值、误差、数据日元数据及 `raw_market_sources.json` / `meta.json` SHA-256 见[25 批审计表](../research/20261128_kpl_moodnumcount_bl_formula_audit.csv)。该 CSV 的 SHA-256 为 `3fc5be5909ad263e48379ccc27454912b4887f4d7bc8fcedd802a9758bd08a95`。本报告最新批次 `20261127` 的原始 `bl=52.14`；对应 raw SHA-256 为 `76aaaded01009ed7b2efa970fa7245eedd9320a03017c56aece2f5d4a86e4f89`，meta SHA-256 为 `3984c0a532489f31071fb5027cc6b4033fe999b322e34ffd1b2fb91d35b7175b`。

## 最新批次的公开数据交叉核对

2026-11-27 的同一 KPL 响应给出 `qscln=201757268`、`q_zrcs=132614638`，按已经核验的“万元”单位折算分别为 20175.7268 亿元与 13261.4638 亿元，增量为 6914.2630 亿元，复算变化率为 52.14%。中国证券报 2026-11-28 报道称 11 月 27 日 A 股成交额为 2.02 万亿元、较前一交易日增加 6913 亿元，并给出上涨 5382 只、下跌 181 只；与该批 KPL 的成交额量级、增量及 `rise_num=5382` / `fall_num=181` 相符。报纸金额是亿元整数级概述，与 KPL 值仍差 1.263 亿元；保留该差异，不称为精确相等或舍入机制已证实。[中国证券报原文](https://epaper.cs.com.cn/zgzqb/html/2026-11/28/nw.D110000zgzqb_20261128_1-A03.htm)

## 跨版本矛盾与结论边界

社区接口记录展示了一条旧版请求 `apiv=w43` / `VerSion=5.22.0.2` 的 `MoodNumCount` 示例：`qscln=137018971`、`q_zrcs=130451698`、`bl=7.65`。前两值按本报告公式得到约 5.03%，与示例 `bl` 不符。该记录不是开盘啦官方字段契约，也没有附原始响应、数据日或可校验的响应哈希；它所记录的版本又不同于本项目当前固定使用的 `w44` / `5.23.0.4`。因此将其作为真实保留样本外的**跨版本冲突线索**保留，不把它隐藏或归因于版本变化；本裁决只覆盖本项目实际使用且已审计的 `w44` 版本。若升级 API/App 版本，必须重跑该路径的样本复核。[社区 KPL `MoodNumCount` 接口记录](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.md)

该结论只确认此完整来源路径的经验语义，不建立跨源 `mappings`，不把 `bl` 与 KPL 涨停破板率合并，也不声称其公式由开盘啦官方公布。
