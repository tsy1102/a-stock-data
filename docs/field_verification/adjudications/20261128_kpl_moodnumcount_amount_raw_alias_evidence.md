# KPL MoodNumCount 成交额原始键来源内实证

## 裁决范围

本轮只裁决 `市场源(market_sources)::qscln` 与 `市场源(market_sources)::q_zrcs` 两条精确注册路径。它们对应 `raw_market_sources.json` 的 `kpl_up_down.__raw_response__.list.qscln` 和 `list.q_zrcs`；项目 `stock_common/sc_kpl.py::get_kpl_up_down()` 将值分别原样映射到已定案的 `total_amount_wan`、`prev_amount_wan`。这轮补齐的是原始键身份及其在主字典中的状态，不重复建立字段关系，也不把开盘啦 KPL 键套到开盘红 KPH 或其他同名来源。

当前适配器固定请求 KPL `MoodNumCount` / `MarketMood`，版本为 `VerSion=5.23.0.4`、`apiv=w44`。开盘啦官网将“市场量能”列为市场情绪组成部分，并说明该产品以盘中量能预测沪深总成交额；页面没有公布 `qscln` 或 `q_zrcs` 的 API 键级契约，故它只支持产品语境，不作为字段键的直接定义。[开盘啦官方产品说明](https://www.kaipanla.com/article/39873)

## 留存原始响应与适配映射

依据 `scripts/capture_retention.py::MIN_CAPTURE_DATE`（2026-10-15），扫描了 26 个有 `raw_market_sources.json` 和 `meta.json` 的日期目录。2026-10-15 旧格式归档只保存归一化数值，没有 `MoodNumCount` 原始 `list`，不参与精确路径核验；2026-10-16 至 2026-11-27 共 25 个 `errcode=0` 的完整原始响应。

25/25 响应中，`list.qscln` 与适配值 `total_amount_wan` 完全相等，`list.q_zrcs` 与 `prev_amount_wan` 完全相等。没有缺键或映射反例。2026-10-26 的 `meta.sources.market_sources.status` 为 `partial`，但该批次 `MoodNumCount.errcode=0`，两个原始键和适配值完整，因此纳入；其他子单元的部分状态不被误作本端点失败。逐批路径、值、状态、数据日见证及 raw/meta SHA-256 见[审计 CSV](../research/20261128_kpl_moodnumcount_amount_raw_alias_audit.csv)。

## 语义证据与日期边界

同一响应没有自身日期字段，不给 `MoodNumCount` 登记 `as_of_date`，也不以目录名或运行日代替来源日。前一轮成交额实证已从 25 个原始响应中选出 7 个有独立日期见证的批次：当日 `qscln` 与公开沪深及北交所成交额逐日相符，`q_zrcs` 在 7/7 样本中均与前一交易日成交额对应；其中 5 项等于相邻 KPL `qscln`，另 2 项与公开前一交易日总额接近。原始差值及来源链接保留在[前轮逐值证据](20261127_kpl_turnover_amounts_evidence.md)。这 7 个日期之外的 17 个完整响应只用于核实原始键到适配值的精确映射，不作为来源日期或语义对照样本。

本轮再以 2026-11-27 响应作为第 8 个有独立日期见证的批次：`SZJS=5382`、`XDJS=181` 与 11 月 28 日中国证券报对 11 月 27 日收盘的公开值相同；该报道还称当日 A 股成交额为 2.02 万亿元、较前一交易日增加 6913 亿元。[中国证券报报道](https://epaper.cs.com.cn/zgzqb/html/2026-11/28/nw.D110000zgzqb_20261128_1-A03.htm)

该批原始值为 `qscln=201757268`、`q_zrcs=132614638`，按万单位换算分别为 20175.7268 亿元和 13261.4638 亿元，二者之差为 6914.2630 亿元。`qscln` 与报道的 2.02 万亿元在报道精度上相符；差额与报道的 6913 亿元相差 1.263 亿元，原因未查明，保留为残差，不称作精确相等或已证实的舍入误差。

`q_zrcs` 所指的前一交易日为 2026-11-26。东方财富转载的央广财经报道给出当日沪深成交额 6133.33 亿元与 7040.44 亿元，合计 13173.77 亿元；北交所日报另列北交所成交额 87.69 亿元。公开数相加为 13261.46 亿元，KPL 值为 13261.4638 亿元，相差 0.0038 亿元；按公开资料显示到 0.01 亿元的精度展示时一致，保留原始差异。[东方财富/央广财经报道](https://finance.eastmoney.com/a/202611263940646151.html)；[北交所 11 月 26 日日报](https://stock.stockstar.com/JC2026112700006247.shtml)

中国证券报同日报道的涨停家数为 426，而项目同日 KPL `ZTJS` 为 417。该差异说明公开统计对证券范围或统计口径未必完全一致；本轮只用上涨/下跌计数共同核实第 8 批的日期，不据此宣称所有市场类别的统计口径完全相同。

## 裁决结论

| 注册身份 | 规范名 | 来源内含义 | 单位 | 语义对照 |
| --- | --- | --- | --- | --- |
| `市场源(market_sources)::qscln` | `kpl_market_total_turnover_amount` | KPL `MoodNumCount.list.qscln` 表示其响应对应市场日的全市场成交金额。样本与公开沪深及北交所成交额合计吻合；具体证券全集、市场板块纳入范围和细分交易类别未由 API 键级契约确认。 | 万元（原始整数） | 8/8 有独立日期见证的样本支持；另有 25/25 原始键到适配值完全相等。 |
| `市场源(market_sources)::q_zrcs` | `kpl_previous_session_market_total_turnover_amount` | KPL `MoodNumCount.list.q_zrcs` 表示该响应对应市场日前一交易日的全市场成交金额。已核样本的前一交易日金额关系成立；精确证券范围和服务端更新时点未确认。 | 万元（原始整数） | 8/8 有独立日期见证的样本支持；另有 25/25 原始键到适配值完全相等。 |

上述定义仅适用于 `市场源(market_sources)` 下 capture evidence 指向的 KPL 原始路径。它们不将 `开盘啦(kpl)::qscln/q_zrcs` 或 `开盘红(Levistock适配)::qscln/q_zrcs` 定为同义字段，不创建跨源 `mappings`，不更新来源谱系、采集路由、缓存或日期策略，也不把任何目录日推广成 `MoodNumCount` 的通用来源日期规则。

## 审计与复核

- 原始键到适配值：`qscln` 25/25，`q_zrcs` 25/25；缺键、失败响应与旧格式归档已区分。
- 日期合格语义对照：8 批；17 个未获独立日期见证的完整响应不用于语义比较，1 个 2026-10-15 旧格式归档没有原始响应；无反例。
- 第 8 批公开金额的未解释残差：成交额变化 1.263 亿元；前一交易日对照 0.0038 亿元。两者均保留，不改变适用范围。
- CSV 规范 LF SHA-256：`81aa73a82985d8900fac4de77c5fd2d9bd503a511ca9d546d4fb1d47c9cdefa9`。
- 核对的适配器文件 `stock_common/sc_kpl.py` SHA-256：`5d1d1e8c161ab9534cb66b08e0ae8a938531e28ec1017600661dc12712445b7b`。
