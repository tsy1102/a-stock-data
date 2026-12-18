# 字段聚合歧义与待拆分复核

> 本文由 `field_registry.json.source_fields` 生成。逐源完整路径记录是权威定义；本文只揭示按短 code 聚合时无法安全呈现的差异。
> `aggregation_status` 只描述兼容聚合视图，不会改写逐源 `status`。疑似合并文本由分隔符启发式识别，仅供人工检查，不自动拆字段或定案。
> 本文统计的定义缺口仅限列出的复核组；单来源或全空的定义缺口仍见 [元数据缺口](field_metadata_gaps.md) 与 [未知字段队列](unknown_fields.md)。

> 聚合歧义 205 个 code；聚合定义不完整 74 个 code；疑似合并文本 996 条逐源记录。

## 同码聚合存在差异或定义缺口

### `Day` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 市场源(market_sources) · `Day` | kpl_market_sentiment_response_date | ChangeStatistics 响应附带的统计日期标签（YYYY-MM-DD）。它只确认该端点返回的日期文本，不单独证明来源实际数据日或可用作日期继承锚。 | — | `verified` |
| 开盘啦(kpl) · `Day` | kpl_market_sentiment_response_date | ChangeStatistics 响应附带的统计日期标签（YYYY-MM-DD）。它只确认该端点返回的日期文本，不单独证明来源实际数据日或可用作日期继承锚。 | — | `verified` |
| 开盘啦(kpl_w8) · `Day` | w8_response_data_date | W8 响应标示的目标数据日期，与请求 Date 参数一致；不代表自然采集日。 | YYYY-MM-DD | `verified` |

### `Name` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `Name` | Name | 证券名称 | — | `verified` |
| 开盘啦(kpl) · `Name` | — | — | — | `unverified` |

### `[0]` — ambiguous

聚合问题：canonical_incomplete；meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[0]` | [0] | 市场代码 | — | `verified` |
| ZHB-tdxstat2 · `[0]` | [0] | 市场代码 | 0`=深, `1`=沪, `2`=京 | `verified` |
| ZHB-tipinfo · `[0]` | [0] | 市场代码 | 0`=深, `1`=沪, `2`=京 | `verified` |
| 新浪(hq.sinajs) · `[0]` | [0] | 股票名称 | - | `verified` |
| 腾讯(qt.gtimg) · `[0]` | — | 市场标识（交易所） | - | `verified` |

### `[10]` — ambiguous

聚合问题：meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[10]` | [10] | 股息率 (%) = 官方 DYRatio | — | `verified` |
| ZHB-tdxstat2 · `[10]` | [10] | 前一交易日开盘集合竞价成交量 | 手 | `verified` |
| ZHB-tipinfo · `[10]` | [10] | 官方 DTDate_Recent | — | `verified` |
| 新浪(hq.sinajs) · `[10]` | [10] | 买一量 | 股 | `verified` |
| 腾讯(qt.gtimg) · `[10]` | [10] | 买1量 | 手 | `verified` |

### `[11]` — ambiguous

聚合问题：meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[11]` | [11] | 自由流通股本 FreeLtgb（万股） | — | `verified` |
| ZHB-tdxstat2 · `[11]` | [11] | 本月至今累积涨跌幅 %（Month-to-Date，基准=上月末最后交易日收盘价） | float | `verified` |
| ZHB-tipinfo · `[11]` | [11] | 最新业绩预告发布日 | — | `verified` |
| 新浪(hq.sinajs) · `[11]` | [11] | 买一价（与同一响应的 [6] 竞买报价逐值重复） | 元 | `verified` |
| 腾讯(qt.gtimg) · `[11]` | [11] | 买二价 | 元 | `verified` |

### `[12]` — ambiguous

聚合问题：meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[12]` | [12] | 新股开板日 (YYYYMMDD) | — | `verified` |
| ZHB-tdxstat2 · `[12]` | [12] | 近250根K线涨跌幅(年线) | float | `verified` |
| ZHB-tipinfo · `[12]` | [12] | 业绩预告类型代码 | — | `verified` |
| 新浪(hq.sinajs) · `[12]` | [12] | 买二档委托数量；是单一数量槽，不含买二报价。 | 股 | `verified` |
| 腾讯(qt.gtimg) · `[12]` | [12] | 买2量 | 手 | `verified` |

### `[13]` — ambiguous

聚合问题：meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[13]` | [13] | 上市连板数（交易日） | — | `verified` |
| ZHB-tdxstat2 · `[13]` | [13] | 通达信板块归属(881=行业板块稳定 / 880=概念·风格板块动态) | 6位字符串 | `verified` |
| ZHB-tipinfo · `[13]` | [13] | 对应限售股解禁/上市流通事件的日期，原始格式为 YYYYMMDD。两项发行人公告样本确认其为事件日期；多事件时的选取规则尚未确认。 | 日期（YYYYMMDD） | `verified` |
| 新浪(hq.sinajs) · `[13]` | [13] | 买二价 | 元 | `verified` |
| 腾讯(qt.gtimg) · `[13]` | [13] | 买三价 | 元 | `verified` |

### `[14]` — ambiguous

聚合问题：meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[14]` | [14] | 扣除非经常性损益的归母净利润；三季报证据对应年初至报告期末累计口径。 | 万元 | `verified` |
| ZHB-tdxstat2 · `[14]` | [14] | 当日开盘集合竞价成交额 | 万元 | `verified` |
| ZHB-tipinfo · `[14]` | [14] | 对应限售股上市流通事件的股份数量，单位万股。两个公告样本均与事件总数量吻合，ZHB 值按 0.01 万股粒度保留；多事件或分项数量的选取规则尚未确认。 | 万股 | `verified` |
| 新浪(hq.sinajs) · `[14]` | [14] | 买三档委托数量 | 股 | `verified` |
| 腾讯(qt.gtimg) · `[14]` | [14] | 买3量 | 手 | `verified` |

### `[15]` — ambiguous

聚合问题：meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[15]` | [15] | 员工总人数 (人) = 官方 StaffNum | — | `verified` |
| ZHB-tdxstat2 · `[15]` | [15] | 前一交易日开盘集合竞价成交额 | 万元 | `verified` |
| ZHB-tipinfo · `[15]` | [15] | (老)增发事件日期 | — | `verified` |
| 新浪(hq.sinajs) · `[15]` | [15] | 买三价 | 元 | `verified` |
| 腾讯(qt.gtimg) · `[15]` | [15] | 买四价 | 元 | `verified` |

### `[16]` — ambiguous

聚合问题：meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[16]` | [16] | 研发费用；三季报证据对应年初至报告期末利润表累计金额，不等于全部研发投入。 | 万元 | `verified` |
| ZHB-tdxstat2 · `[16]` | [16] | IPO 发行价 = 官方 IPO_Price | 元 | `verified` |
| ZHB-tipinfo · `[16]` | [16] | (老)增发募集金额(万元) | — | `verified` |
| 新浪(hq.sinajs) · `[16]` | [16] | 买四档委托数量 | 股 | `verified` |
| 腾讯(qt.gtimg) · `[16]` | [16] | 买4量 | 手 | `verified` |

### `[17]` — ambiguous

聚合问题：meaning_differs；source_statuses_differ；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[17]` | [17] | 近20根K线涨跌幅(含当日) | — | `verified` |
| ZHB-tdxstat2 · `[17]` | [17] | 52周最高价 = 官方 HisHigh | 元 | `verified` |
| ZHB-tipinfo · `[17]` | [17] | 业务语义未知（保留期样本恒空，低信息暂缓） | — | `unverified` |
| 新浪(hq.sinajs) · `[17]` | [17] | 买四价 | 元 | `verified` |
| 腾讯(qt.gtimg) · `[17]` | [17] | 买五价 | 元 | `verified` |

### `[18]` — ambiguous

聚合问题：meaning_differs；source_statuses_differ；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[18]` | [18] | 截至T-1的20根K线涨跌幅 | — | `verified` |
| ZHB-tdxstat2 · `[18]` | [18] | 52周最低价 = 官方 HisLow | 元 | `verified` |
| ZHB-tipinfo · `[18]` | [18] | 业务语义未知（保留期样本恒空，低信息暂缓） | — | `unverified` |
| 新浪(hq.sinajs) · `[18]` | [18] | 买五档委托数量 | 股 | `verified` |
| 腾讯(qt.gtimg) · `[18]` | [18] | 买5量 | 手 | `verified` |

### `[19]` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[19]` | [19] | ✅ 近60根K线涨跌幅 | — | `verified` |
| ZHB-tdxstat2 · `[19]` | [19] | 近30根K线涨跌幅(含噪) | float | `verified` |
| ZHB-tipinfo · `[19]` | [19] | 最近回购预案日 = TDX 官方 RecentHGDate | YYYYMMDD | `verified` |
| 新浪(hq.sinajs) · `[19]` | [19] | 买五价 | 元 | `verified` |
| 腾讯(qt.gtimg) · `[19]` | [19]-[28] | 卖一~卖五 价/量 | 元/手 | `verified` |

### `[1]` — ambiguous

聚合问题：meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[1]` | [1] | 股票代码 | — | `verified` |
| ZHB-tdxstat2 · `[1]` | [1] | 股票代码 | 6位字符串 | `verified` |
| ZHB-tipinfo · `[1]` | [1] | 股票代码 | 6位字符串 | `verified` |
| 新浪(hq.sinajs) · `[1]` | [1] | 开盘价 | 元 | `verified` |
| 腾讯(qt.gtimg) · `[1]` | [1] | 股票名称 | - | `verified` |

### `[20]` — ambiguous

聚合问题：meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[20]` | [20] | 截至T-1的60根K线涨跌幅 | — | `verified` |
| ZHB-tdxstat2 · `[20]` | [20] | 近30根K线涨跌幅(更纯) | float | `verified` |
| ZHB-tipinfo · `[20]` | [20] | 回购预案金额上限(亿元) = TdxW 二进制提示 `回购预案:上限%.2f亿元` | 亿元 | `verified` |
| 新浪(hq.sinajs) · `[20]` | [20] | 卖一量 | 股 | `verified` |
| 腾讯(qt.gtimg) · `[20]` | [20] | 卖1量 | 手 | `verified` |

### `[21]` — ambiguous

聚合问题：meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[21]` | [21] | 年初至今涨跌幅 (YTD %) | — | `verified` |
| ZHB-tipinfo · `[21]` | [21] | 股权激励预案/草案公告日 | — | `verified` |
| 新浪(hq.sinajs) · `[21]` | [21] | 卖一价（与 [7] 竞卖价重复） | 元 | `verified` |
| 腾讯(qt.gtimg) · `[21]` | [21] | 卖二价 | 元 | `verified` |

### `[22]` — ambiguous

聚合问题：meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[22]` | [22] | 形态/板块代码 ShapeValue | — | `verified` |
| 新浪(hq.sinajs) · `[22]` | [22] | 卖二档委托数量 | 股 | `verified` |
| 腾讯(qt.gtimg) · `[22]` | [22] | 卖二档委托数量 | 手 | `verified` |

### `[23]` — ambiguous

聚合问题：meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[23]` | [23] | 待破解 | — | `verified` |
| 新浪(hq.sinajs) · `[23]` | [23] | 卖二价 | 元 | `verified` |
| 腾讯(qt.gtimg) · `[23]` | [23] | 卖三价 | 元 | `verified` |

### `[24]` — ambiguous

聚合问题：meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[24]` | [24] | 合并资产负债表口径：已核非银行样本为货币资金；已核银行样本为现金及存放中央银行款项与存放同业款项之和（非现金及现金等价物）。 | 万元 | `verified` |
| 新浪(hq.sinajs) · `[24]` | [24] | 卖三档委托数量 | 股 | `verified` |
| 腾讯(qt.gtimg) · `[24]` | [24] | 卖三档委托数量 | 手 | `verified` |

### `[25]` — ambiguous

聚合问题：meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[25]` | [25] | 合同负债（万元） | 万元 | `verified` |
| 新浪(hq.sinajs) · `[25]` | [25] | 卖三价 | 元 | `verified` |
| 腾讯(qt.gtimg) · `[25]` | [25] | 卖四价 | 元 | `verified` |

### `[26]` — ambiguous

聚合问题：meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[26]` | [26] | 年内涨停天数 YearZTDay | — | `verified` |
| 新浪(hq.sinajs) · `[26]` | [26] | 卖四档委托数量 | 股 | `verified` |
| 腾讯(qt.gtimg) · `[26]` | [26] | 卖四档委托数量 | 手 | `verified` |

### `[27]` — ambiguous

聚合问题：meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[27]` | [27] | 近 5 根K线涨跌幅 (%) | — | `verified` |
| 新浪(hq.sinajs) · `[27]` | [27] | 卖四价 | 元 | `verified` |
| 腾讯(qt.gtimg) · `[27]` | [27] | 卖五价 | 元 | `verified` |

### `[28]` — ambiguous

聚合问题：meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[28]` | [28] | 近 5 日涨跌幅 (%) | — | `verified` |
| 新浪(hq.sinajs) · `[28]` | [28] | 卖五档委托数量 | 股 | `verified` |
| 腾讯(qt.gtimg) · `[28]` | [28] | 卖五档委托数量 | 手 | `verified` |

### `[29]` — ambiguous

聚合问题：canonical_incomplete；meaning_differs；source_statuses_differ；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[29]` | [29] | 近 10 根K线涨跌幅 (%) | — | `verified` |
| 新浪(hq.sinajs) · `[29]` | [29] | 卖五价 | 元 | `verified` |
| 腾讯(qt.gtimg) · `[29]` | — | 最近逐笔成交 | - | `unverified` |

### `[2]` — ambiguous

聚合问题：meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[2]` | [2] | BetaValue（Beta 系数） | — | `verified` |
| ZHB-tdxstat2 · `[2]` | [2] | 数据日期 | YYYYMMDD | `verified` |
| ZHB-tipinfo · `[2]` | [2] | 财报报告期截止日 | YYYYMMDD | `verified` |
| 新浪(hq.sinajs) · `[2]` | [2] | 新浪即时报价的前收基准价；普通交易日为上一交易日收盘，已核现金分红除息日为除息参考价，并非上一交易日实际收盘。 | 元 | `verified` |
| 腾讯(qt.gtimg) · `[2]` | [2] | 股票代码 | - | `verified` |

### `[30]` — ambiguous

聚合问题：meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[30]` | [30] | 近 10 日涨跌幅 (%) | — | `verified` |
| 新浪(hq.sinajs) · `[30]` | [30] | 日期 | YYYY-MM-DD | `verified` |
| 腾讯(qt.gtimg) · `[30]` | [30] | 时间戳 | YYYYMMDDHHMMSS | `verified` |

### `[31]` — ambiguous

聚合问题：meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[31]` | [31] | “几天几板”统计中的天数（通达信 LastStartZT，官方接口说明为“几天”；精确窗口边界未公开） | 天 | `verified` |
| 新浪(hq.sinajs) · `[31]` | [31] | 时间 | HH:MM:SS | `verified` |
| 腾讯(qt.gtimg) · `[31]` | [31] | 涨跌额：最新价减前收基准价；已核现金分红除息日使用除息参考价。 | 元 | `verified` |

### `[32]` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[32]` | [32] | “几天几板”统计中的涨停板数（通达信 LastZTHzNum，官方接口说明为“几板”；精确统计口径未公开） | 板 | `verified` |
| 新浪(hq.sinajs) · `[32]` | quote_trading_status_code | 新浪实时行情交易状态码。本次保留样本中 00 表示常规交易状态（439/439 条均有正成交量）；03 表示停牌（唯一样本与发行人停牌公告、独立行情标记一致）。只确认已观察的 00、03，不外推未观察代码。 | - | `verified` |
| 腾讯(qt.gtimg) · `[32]` | [32] | 涨跌幅：以即时报价前收基准价为分母；已核现金分红除息日使用除息参考价。 | % | `verified` |

### `[33]` — ambiguous

聚合问题：meaning_differs；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[33]` | [33] | 连板数 | — | `verified` |
| 新浪(hq.sinajs) · `[33]` | [33] | — | — | `unverified` |
| 腾讯(qt.gtimg) · `[33]` | [33] | 最高价 | 元 | `verified` |

### `[34]` — ambiguous

聚合问题：meaning_differs；source_statuses_differ；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[34]` | [34] | 其他权益工具（万元） | 万元 | `verified` |
| 新浪(hq.sinajs) · `[34]` | [34] | 待破解 | - | `unverified` |
| 腾讯(qt.gtimg) · `[34]` | [34] | 最低价 | 元 | `verified` |

### `[35]` — ambiguous

聚合问题：meaning_differs；source_statuses_differ；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 新浪(hq.sinajs) · `[35]` | [35] | 待破解 | - | `unverified` |
| 腾讯(qt.gtimg) · `[35]` | [35] | 价格/量/额 汇总 | - | `verified` |

### `[36]` — ambiguous

聚合问题：meaning_differs；source_statuses_differ；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 新浪(hq.sinajs) · `[36]` | [36] | 待破解 | - | `unverified` |
| 腾讯(qt.gtimg) · `[36]` | [36] | 成交量；已核沪市科创板样本为股，其他已核沪深 A 股样本为整手量，不能统一按手换算。 | 科创板已核样本：股；其他已核沪深 A 股：手 | `verified` |

### `[37]` — ambiguous

聚合问题：meaning_differs；source_statuses_differ；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 新浪(hq.sinajs) · `[37]` | [37] | 待破解 | - | `unverified` |
| 腾讯(qt.gtimg) · `[37]` | [37] | 成交额（万元·取整） | 万元 | `verified` |

### `[38]` — ambiguous

聚合问题：meaning_differs；source_statuses_differ；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 新浪(hq.sinajs) · `[38]` | [38] | 待破解 | - | `unverified` |
| 腾讯(qt.gtimg) · `[38]` | [38] | 换手率% | % | `verified` |

### `[3]` — ambiguous

聚合问题：meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[3]` | [3] | 市盈率（TTM） | — | `verified` |
| ZHB-tdxstat2 · `[3]` | [3] | T 日总成交额 | 万元 | `verified` |
| ZHB-tipinfo · `[3]` | [3] | 报告期累计每股收益（基本/稀释/扣非口径未区分） | 元/股 | `verified` |
| 新浪(hq.sinajs) · `[3]` | [3] | 现价 | 元 | `verified` |
| 腾讯(qt.gtimg) · `[3]` | [3] | 现价 | 元 | `verified` |

### `[4]` — ambiguous

聚合问题：meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[4]` | [4] | 数据快照日期 | — | `verified` |
| ZHB-tdxstat2 · `[4]` | [4] | 当日涨跌停封单额（涨停为正，跌停为负） | 万元 | `verified` |
| ZHB-tipinfo · `[4]` | [4] | 财报预约披露日 | YYYYMMDD | `verified` |
| 新浪(hq.sinajs) · `[4]` | [4] | 最高价 | 元 | `verified` |
| 腾讯(qt.gtimg) · `[4]` | [4] | 腾讯即时报价的前收基准价；普通交易日为上一交易日收盘，已核现金分红除息日为除息参考价，并非上一交易日实际收盘。 | 元 | `verified` |

### `[5]` — ambiguous

聚合问题：meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[5]` | [5] | 连涨/连跌天数 | — | `verified` |
| ZHB-tdxstat2 · `[5]` | [5] | 昨日成交额 | 万元 | `verified` |
| ZHB-tipinfo · `[5]` | [5] | 近2年最近涨停板日期 = TDX 官方 ZTDate_Recent | YYYYMMDD | `verified` |
| 新浪(hq.sinajs) · `[5]` | [5] | 最低价 | 元 | `verified` |
| 腾讯(qt.gtimg) · `[5]` | [5] | 开盘价 | 元 | `verified` |

### `[6]` — ambiguous

聚合问题：meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[6]` | [6] | T 日涨跌幅 (%) | — | `verified` |
| ZHB-tdxstat2 · `[6]` | [6] | 前一交易日涨跌停封单额（涨停为正，跌停为负） | 万元 | `verified` |
| ZHB-tipinfo · `[6]` | [6] | 近 2 年最近龙虎榜日期（通达信 TopDate_Recent） | — | `verified` |
| 新浪(hq.sinajs) · `[6]` | [6] | 买一价 | 元 | `verified` |
| 腾讯(qt.gtimg) · `[6]` | [6] | 成交量；已核沪市科创板样本为股，其他已核沪深 A 股样本为整手量，不能统一按手换算。 | 科创板已核样本：股；其他已核沪深 A 股：手 | `verified` |

### `[7]` — ambiguous

聚合问题：meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[7]` | [7] | T-1 日涨跌幅 (%) | — | `verified` |
| ZHB-tdxstat2 · `[7]` | [7] | 前日成交额 | 万元 | `verified` |
| ZHB-tipinfo · `[7]` | [7] | 重大事项停牌起始日 | — | `verified` |
| 新浪(hq.sinajs) · `[7]` | [7] | 卖一价 | 元 | `verified` |
| 腾讯(qt.gtimg) · `[7]` | [7] | 外盘成交量 | 手 | `verified` |

### `[8]` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[8]` | [8] | T-2 日涨跌幅 (%) | — | `verified` |
| ZHB-tdxstat2 · `[8]` | [8] | 前第二交易日涨跌停封单额（涨停为正，跌停为负） | 万元 | `verified` |
| ZHB-tipinfo · `[8]` | tipinfo.shareholder_change_date | 股东持股变动记录关联日期；可为交易日、区间截止日或权益变动协议签署日 | YYYYMMDD | `verified` |
| 新浪(hq.sinajs) · `[8]` | [8] | 成交量 | 股 | `verified` |
| 腾讯(qt.gtimg) · `[8]` | [8] | 内盘成交量 | 手 | `verified` |

### `[9]` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat · `[9]` | [9] | 市盈率（静态/LYR） | — | `verified` |
| ZHB-tdxstat2 · `[9]` | [9] | 当日开盘集合竞价成交量 | 手 | `verified` |
| ZHB-tipinfo · `[9]` | tipinfo.shareholder_change_shares_wan | 股东持股变动数量；正值为增持/转入，负值为减持/转出 | 万股 | `verified` |
| 新浪(hq.sinajs) · `[9]` | [9] | 成交额 | 元 | `verified` |
| 腾讯(qt.gtimg) · `[9]` | [9]-[18] | 买一~买五 价/量 | 元/手 | `verified` |

### `active1` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `active1` | quote_record_header_status | 旧版行情记录头部状态原始值 | — | `verified` |
| TDX-eltdx(适配层) · `active1` | active1 | 分类行情记录中的活跃序号（原样保留；具体取值规则未公开） | 协议原始整数 | `verified` |

### `active2` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `active2` | quote_record_header_status | 旧版行情记录头部状态原始值 | — | `verified` |
| TDX-eltdx(适配层) · `active2` | active2 | 分类行情记录中的状态序号（原样保留；具体取值规则未公开） | 协议原始整数 | `verified` |

### `amount` — ambiguous

聚合问题：meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `amount` | amount | 成交额 | 元 | `verified` |
| TDX-eltdx(适配层) · `amount` | amount | 实时行情快照截至该时点的累计成交额；收盘样本与同一数据日 K 线成交额一致。 | 元 | `verified` |
| ZHB-tdxstat2 · `amount` | amount | T日总成交额 | 万元 | `verified` |
| 东财-push2ex · `amount` | amount | 成交额 | 元 | `verified` |
| 市场源(market_sources) · `amount` | amount | 成交额 | — | `verified` |
| 开盘啦(kpl_limit_up_detail) · `amount` | amount | 开盘啦 KPL DailyLimitPerformance 当日成交额；原值为人民币元。 | 元 | `verified` |
| 开盘啦(kpl_w8) · `amount` | amount | 该请求数据日的个股成交额 | 元 | `verified` |

### `amount_1d` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat2 · `amount_1d` | amount_1d | 前一交易日总成交额 | 万元 | `verified` |
| 同花顺-fuyao · `amount_1d` | — | — | — | `unverified` |

### `amount_2d` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat2 · `amount_2d` | amount_2d | 前第二交易日总成交额 | 万元 | `verified` |
| 同花顺-fuyao · `amount_2d` | — | — | — | `unverified` |

### `amplitude` — ambiguous

聚合问题：canonical_incomplete；meaning_differs；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| FTShare REST · `amplitude` | amplitude | 价格振幅 | — | `verified` |
| 同花顺-fuyao · `amplitude` | — | — | — | `unverified` |
| 开盘啦(kpl_limit_up_detail) · `amplitude` | amplitude | 当日振幅=(当日最高价-最低价)/前一交易日收盘价×100% | % | `verified` |
| 开盘啦(kpl_w8) · `amplitude` | amplitude | 该请求数据日的日振幅=(当日最高价－最低价)÷前收盘价×100%。 | % | `verified` |

### `amplitude_pct` — ambiguous

聚合问题：meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `amplitude_pct` | amplitude_pct | 振幅，按（最高价－最低价）÷前收盘价×100 计算（AxData TDX 快照模型语义，不证明当前项目采集路径） | % | `verified` |
| 东财-push2ex · `amplitude_pct` | amplitude_pct | 振幅；项目适配器输出键，对应 Eastmoney Push2EX 响应字段 zf。 | % | `verified` |

### `ask1` — ambiguous

聚合问题：meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `ask1` | ask1 | 卖一价 | 元 | `verified` |
| TDX-eltdx(适配层) · `ask1` | ask1 | 卖一价格 | — | `verified` |

### `ask_vol1` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `ask_vol1` | ask1_vol | 卖1档卖盘委托量 | 手 | `verified` |
| TDX-eltdx(适配层) · `ask_vol1` | ask_vol1 | 卖一委托量 | — | `verified` |

### `bid` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 开盘啦(kpl) · `bid` | — | — | — | `unverified` |
| 新浪(扩展API) · `bid` | sina_option_bid | 新浪期权 CON_OP 原始响应第 1 列（从 0 开始）对应买一价。仅确认期权参考字段角色，项目股票池未采集期权；不推定原始单位或比例。 | — | `verified` |

### `bid1` — ambiguous

聚合问题：meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `bid1` | bid1 | 买一价 | 元 | `verified` |
| TDX-eltdx(适配层) · `bid1` | bid1 | 买一价格 | — | `verified` |

### `bid_vol1` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `bid_vol1` | bid1_vol | 买1档买盘委托量 | 手 | `verified` |
| TDX-eltdx(适配层) · `bid_vol1` | bid_vol1 | 买一委托量 | — | `verified` |

### `change` — ambiguous

聚合问题：meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| FTShare REST · `change` | change | 价格涨跌额 | 元/股 | `verified` |
| TDX(双命名源) · `change` | change | 涨跌额，按最新价减前收盘价计算（AxData TDX 快照模型语义，不证明当前项目采集路径） | — | `verified` |
| 同花顺-fuyao · `change` | change | 当日涨跌幅，小数形式。 | 比例（小数） | `verified` |

### `change_pct` — ambiguous

聚合问题：meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `change_pct` | change_pct | 涨跌幅，按（最新价－前收盘价）÷前收盘价×100 计算（AxData TDX 快照模型语义，不证明当前项目采集路径） | % | `verified` |
| TDX-eltdx(适配层) · `change_pct` | change_pct | 涨跌幅 | % | `verified` |
| ZHB-tdxstat · `change_pct` | change_pct | 当日涨跌幅 | % | `verified` |
| 东财-push2ex · `change_pct` | change_pct | 当日涨跌幅（百分比）；接口原始值保留比 KPL col_22 更多的小数位，三个有效日期 271 组对照均在 0.02 个百分点内，按两位小数四舍五入后相等。 | % | `verified` |
| 市场源(market_sources) · `change_pct` | change_pct | 涨跌幅 | — | `verified` |
| 开盘啦(kpl_w8) · `change_pct` | change_pct | 涨跌幅 | % | `verified` |

### `change_rate` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| FTShare REST · `change_rate` | change_rate | 日涨跌幅；0.03 表示 3% | 比率 | `verified` |
| 东财-热榜(em_hot) · `change_rate` | latest / change_rate | 现价 / 涨跌幅 | — | `verified` |

### `close` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| FTShare REST · `close` | close | 收盘价/最新价 | 元/股 | `verified` |
| TDX-eltdx(适配层) · `close` | close | 日K收盘价 | 元 | `verified` |
| 东财-热榜(em_hot) · `close` | close / zhangdie | 收盘价 / 涨跌额 | — | `verified` |

### `code` — ambiguous

聚合问题：canonical_differs；canonical_incomplete；meaning_differs；meaning_incomplete；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `code` | code | 股票代码 | 6位字符串 | `verified` |
| ZHB-tdxstat · `code` | code | 代码 | - | `verified` |
| ZHB-tdxstat2 · `code` | code | 代码 | - | `verified` |
| ZHB-tipinfo · `code` | code | 股票代码 | 6位字符串 | `verified` |
| 东财-push2ex · `code` | stock_code | 六位 A 股证券代码字符串，对应东方财富官方涨停股池“代码”列。 | — | `verified` |
| 东财-热榜(em_hot) · `code` | — | — | — | `verified` |
| 巨潮(cninfo) · `code` | code | 问答所属的六位股票代码 | 6位字符串 | `verified` |
| 市场源(market_sources) · `code` | code | 股票代码 | — | `verified` |
| 开盘啦(kpl_w8) · `code` | code | 股票代码 | — | `verified` |

### `content` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 开盘啦(kpl) · `content` | — | — | — | `unverified` |
| 财联社(cls) · `content` | content | 正文 | — | `verified` |

### `count` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| reports · `count` | count | 该股近 30 日滚动研报发布总篇数 | — | `verified` |
| 同花顺-fuyao · `count` | dragon_tiger.count | 龙虎榜响应中的上游记录数；同一股票可能因同时出现在当日榜和三日榜而重复计数。 | 条 | `verified` |

### `date` — ambiguous

聚合问题：canonical_differs；canonical_incomplete；meaning_differs；meaning_incomplete；source_statuses_differ；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `date` | event_date | TDX XDXR（0x000f）权息/股本变迁事件日期；不是采集日期。现有契约未进一步区分公告日、股权登记日或除权除息日。 | - | `verified` |
| ZHB-tdxstat · `date` | date | 统计日期 | - | `verified` |
| ZHB-tdxstat2 · `date` | date | 统计日期 | - | `verified` |
| 同花顺-fuyao · `date` | — | — | — | `unverified` |
| 央视网(新闻联播) · `date` | cctv_news_broadcast_edition_date | 央视网《新闻联播》按日栏目页所对应的节目期次日期。它不表示单条新闻的事件日、单条报道的独立发布时间或本次采集日。 | YYYY-MM-DD | `verified` |
| 巨潮(cninfo) · `date` | announcement_publish_date | 巨潮公告发布日期；项目将官方 announcementTime 毫秒时间戳按本地时区转换为 YYYY-MM-DD。不是采集目录日期。 | — | `verified` |
| 市场源(market_sources) · `date` | date | 日期 | — | `verified` |
| 开盘啦(kpl) · `date` | kpl_market_broken_ratio_response_date | RiseFallAnalysis 响应附带的统计日期标签（YYYY-MM-DD）；不单独证明该来源的实际数据日契约。 | — | `verified` |
| 新浪(研报列表) · `date` | sina_research_report_publication_date | 新浪财经机构研报列表记录中标为“发布日期”的日期。它表示研报发布日期，不等同于财报报告期、报告正文所述事件日或本次列表响应的更新时间。 | 日期 | `verified` |

### `day` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 同花顺-fuyao · `day` | — | — | — | `unverified` |
| 市场源(market_sources) · `day` | kpl_market_sentiment_response_date | KPL ChangeStatistics 响应附带的统计日期标签（YYYY-MM-DD），由原始 info[0].Day 原样复制到归一化路径 kpl_sentiment.day。它只确认该端点返回的日期文本，不单独证明来源实际数据日，不作为 as_of_date 或日期继承锚。 | — | `verified` |

### `dt` — ambiguous

聚合问题：canonical_differs；meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 市场源(market_sources) · `dt` | kpl_rise_fall_limit_down_stock_count | KPL RiseFallAnalysis 的市场当日跌停股票数；精确响应路径为 kpl_broken_ratio.__raw_response__.info[0][1]。与同批 MoodNumCount.DTJS 对应的 dt_num 24/24 相同。 | 只 | `verified` |
| 开盘红(Levistock适配) · `dt` | kph_market_limit_down_stock_count | 开盘红 KPH market_emotion_kph 返回的跌停股票总数。保留样本满足 dt = sjdt + stdt；具体证券全集和跌停判定口径未公开。 | 只 | `verified` |

### `eps` — ambiguous

聚合问题：canonical_differs；meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `eps` | eps_raw | 每股收益原始值（上游契约及现有可区分样本未确认基本/稀释子口径、报告期选择规则或小数精度/舍入规则） | 元/股 | `verified` |
| ZHB-tipinfo · `eps` | eps | 报告期累计每股收益（基本/稀释/扣非口径未区分） | 元/股 | `verified` |

### `eps_raw` — ambiguous

聚合问题：meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `eps_raw` | eps_raw | 每股收益原始值 | 元/股 | `verified` |
| TDX-eltdx(适配层) · `eps_raw` | eps_raw | 每股收益原始值；样本对应最近已披露报告期的年初至报告期末累计值，接口未区分基本与稀释口径 | 元/股 | `verified` |

### `f1` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f1` | eastmoney_stock_get_f1 | 东方财富 stock/get 官方前端盘口展示字段：买十价。仅适用于提供相应深度的行情；响应缺失不代表零。 | — | `verified` |
| 东财-ulist239(np/get) · `f1` | quote_price_precision_digits | 该证券实时行情报价的显示小数位数；在 fltt=1 响应中用于将价格整数还原为 fltt=2 报价。 | 位（小数位数） | `verified` |

### `f10` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f10` | eastmoney_stock_get_f10 | 东方财富个股行情 stock/get：量比。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | — | `verified` |
| 东财-ulist239(np/get) · `f10` | f10 | — | — | `verified` |

### `f100` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f100` | — | — | — | `unverified` |
| 东财-ulist239(np/get) · `f100` | f100 | 所属行业名称 | — | `verified` |

### `f102` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f102` | — | — | — | `unverified` |
| 东财-ulist239(np/get) · `f102` | f102 | 所属地域板块 | — | `verified` |

### `f103` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f103` | ocf_ttm(f103) | 经营活动现金流量净额 TTM：上年全年 + 本年最新报告期年初至今 − 上年同期年初至今；合并现金流口径。 | 元 | `verified` |
| 东财-ulist239(np/get) · `f103` | f103 | 所属概念列表 | — | `verified` |

### `f104` — ambiguous

聚合问题：canonical_differs；canonical_incomplete；meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f104` | f104 / f105 | 上涨 / 下跌家数 | — | `verified` |
| 东财-push2(stock/get) · `f104` | — | 营业总收入 TTM | 元 | `verified` |
| 东财-ulist239(np/get) · `f104` | eastmoney_ulist_f104 | 东方财富 ulist.np/get 指数行情展示的上涨家数。该标签适用于市场广度记录；个股响应中的缺省或占位值不代表该股家数。 | 家 | `verified` |

### `f105` — ambiguous

聚合问题：canonical_differs；canonical_incomplete；meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f105` | f104 / f105 | 上涨 / 下跌家数 | — | `verified` |
| 东财-push2(stock/get) · `f105` | — | 归母净利润 最新报告期 | 元 | `verified` |
| 东财-ulist239(np/get) · `f105` | eastmoney_ulist_f105 | 东方财富 ulist.np/get 指数行情展示的下跌家数。该标签适用于市场广度记录；个股响应中的缺省或占位值不代表该股家数。 | 家 | `verified` |

### `f106` — ambiguous

聚合问题：canonical_differs；meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f106` | eastmoney_stock_get_f106 | 东方财富 stock/get 展示的平盘家数。仅适用于相应证券或指数类型，普通个股的占位值不表示零。 | 家 | `verified` |
| 东财-ulist239(np/get) · `f106` | eastmoney_ulist_f106 | 东方财富 ulist.np/get 指数行情展示的平盘家数。该标签适用于市场广度记录；个股响应中的缺省或占位值不代表该股家数。 | 家 | `verified` |

### `f107` — incomplete

聚合问题：meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f107` | f107 | 市场标记（布尔 0/1，北交=0） | - | `verified` |
| 东财-ulist239(np/get) · `f107` | f107 | — | — | `unverified` |

### `f108` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f108` | eps_ttm(f108) | 归母净利润 TTM 按当前总股本折算的每股收益；TTM 归母净利润 = 上年度全年归母净利润 + 本年度最新报告期年初至今归母净利润 - 上年度同期年初至今归母净利润，分母为 Push2 f84 当前总股本。不是扣非 EPS，也不推断法定基本/稀释 EPS 的加权平均股数口径。 | 元/股 | `verified` |
| 东财-ulist239(np/get) · `f108` | eastmoney_ulist_instrument_f108 | 东方财富 ulist.np/get 官方行情中心展示的持仓量。仅适用于对应证券或板块类型；普通个股样本缺失或占位不表示零。 | — | `verified` |

### `f109` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f109` | f109 / f160 | 涨跌幅 | % | `verified` |
| 东财-push2(stock/get) · `f109` | net_profit_annual(f109) | 归母净利润 最新年报 | 元 | `verified` |
| 东财-ulist239(np/get) · `f109` | change_5d | 5日涨跌幅 | % | `verified` |

### `f110` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f110` | f110 | 市场标记（布尔 0/1，北交=0） | - | `verified` |
| 东财-ulist239(np/get) · `f110` | change_20d | 20日涨跌幅 | % | `verified` |

### `f111` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f111` | f111 | 板级枚举 | - | `verified` |
| 东财-ulist239(np/get) · `f111` | registration_system_listing_bitmask | 东方财富 ulist.np/get 返回的证券上市制度标记位掩码。保留样本支持 bit17（131072）表示注册制试点/注册制板块上市批次，bit19（524288）表示注册制改革前进入当前上市板块的存量批次。该定义描述 Eastmoney 当前证券分类中的上市批次标记，不等同于发行人最早一次公开发行所经历的审批方式；920508 殷图网联先在新三板精选层挂牌、后平移至北交所，是此边界的实例。bit10、bit21、bit3、bit6、bit11、bit18 等其他观察位含义未定。未观察 2023-04 全面注册制后沪深主板新 IPO，不外推 bit17 在该类证券中的编码。 | — | `verified` |

### `f112` — ambiguous

聚合问题：meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f112` | f112 | 板级枚举 | - | `verified` |
| 东财-ulist239(np/get) · `f112` | f112 | 每股收益 EPS | — | `verified` |

### `f113` — ambiguous

聚合问题：canonical_differs；meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f113` | net_assets_per_share | 每股净资产（官方行情字段标签；本轮没有有效数值样本，单位与数值口径未核） | — | `verified` |
| 东财-ulist239(np/get) · `f113` | f113 | 每股净资产 BPS | — | `verified` |

### `f114` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f114` | eastmoney_stock_get_f114 | 东方财富 stock/get 官方前端展示的下跌家数。家数适用于市场或板块广度记录，个股占位不代表家数；相对涨跌幅的比较指数选择规则未确认。 | 家 | `verified` |
| 东财-ulist239(np/get) · `f114` | f114 | 市盈率(静态/年报 LYR) | — | `verified` |

### `f115` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f115` | eastmoney_stock_get_f115 | 东方财富 stock/get 官方前端展示的平盘家数。家数适用于市场或板块广度记录，个股占位不代表家数；相对涨跌幅的比较指数选择规则未确认。 | 家 | `verified` |
| 东财-ulist239(np/get) · `f115` | f115 | 市盈率（TTM） | — | `verified` |

### `f116` — incomplete

聚合问题：meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f116` | f116 | 总市值 | 元 | `verified` |
| 东财-ulist239(np/get) · `f116` | f116 | — | — | `unverified` |

### `f117` — incomplete

聚合问题：meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f117` | f117 | 流通市值 | 元 | `verified` |
| 东财-ulist239(np/get) · `f117` | f117 | — | — | `unverified` |

### `f118` — incomplete

聚合问题：meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f118` | f118 | 市场/板块状态标记（≡ ulist:f107） | - | `verified` |
| 东财-ulist239(np/get) · `f118` | f118 | — | — | `unverified` |

### `f119` — incomplete

聚合问题：meaning_incomplete；source_statuses_differ；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f119` | f119 | — | — | `verified` |
| 东财-ulist239(np/get) · `f119` | f119 | — | — | `unverified` |

### `f12` — ambiguous

聚合问题：meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f12` | f12 | 板块代码 | — | `verified` |
| 东财-push2(stock/get) · `f12` | f12 | 买五量 | — | `verified` |
| 东财-slist · `f12` | f12 | BK 板块代码 | — | `verified` |
| 东财-ulist239(np/get) · `f12` | f12 | 股票代码 | - | `verified` |

### `f120` — incomplete

聚合问题：meaning_incomplete；source_statuses_differ；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f120` | f120 | — | — | `verified` |
| 东财-ulist239(np/get) · `f120` | f120 | — | — | `unverified` |

### `f121` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f121` | f121 | 资金流衍生指标 | - | `verified` |
| 东财-ulist239(np/get) · `f121` | — | — | — | `unverified` |

### `f122` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f122` | f122 | 年初至今涨跌幅(%)（YTD, 前复权） | % | `verified` |
| 东财-ulist239(np/get) · `f122` | — | — | — | `unverified` |

### `f123` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f123` | eastmoney_stock_get_f123 | 东方财富 stock/get 官方前端展示的相对大盘指数1月涨跌幅。具体比较指数及窗口计算规则未确认。 | % | `verified` |
| 东财-ulist239(np/get) · `f123` | f123 | — | — | `unverified` |

### `f124` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f124` | eastmoney_stock_get_f124 | 东方财富 stock/get 官方前端展示的相对大盘指数3月涨跌幅。具体比较指数及窗口计算规则未确认。 | % | `verified` |
| 东财-ulist239(np/get) · `f124` | f124 | 行情更新时间戳 | Unix 秒 | `verified` |

### `f125` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f125` | eastmoney_stock_get_f125 | 东方财富 stock/get 官方前端展示的相对大盘指数52周涨跌幅。具体比较指数及窗口计算规则未确认。 | % | `verified` |
| 东财-ulist239(np/get) · `f125` | f125 | — | — | `unverified` |

### `f126` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f126` | eastmoney_stock_get_dividend_yield | 东方财富分红融资页定义的股息率：经调整后的最近四个季度分红总额相对于最近一个交易日总市值 | % | `verified` |
| 东财-ulist239(np/get) · `f126` | f126 | — | — | `unverified` |

### `f127` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f127` | f127 | 行业名称 | - | `verified` |
| 东财-ulist239(np/get) · `f127` | change_3d | 3日涨跌幅 | % | `verified` |

### `f128` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f128` | f128 | 板块领涨股名称 | - | `verified` |
| 东财-push2(stock/get) · `f128` | f128 | 地域板块名称 | - | `verified` |
| 东财-slist · `f128` | f128 | 板块龙头股名 | — | `verified` |
| 东财-ulist239(np/get) · `f128` | eastmoney_ulist_board_f128 | 东方财富 ulist.np/get 板块行情中的板块领涨股名称。该角色仅适用于板块记录；个股记录的空值或占位符不表示股票身份。 | — | `verified` |

### `f129` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f129` | eastmoney_quote_concept_theme_labels | 逗号分隔的个股概念 / 题材标签列表；是 `stock/get` 路径含义，不套用 `ulist239::f129` 的净利率释义。 | 逗号分隔文本（解析后为字符串数组） | `verified` |
| 东财-ulist239(np/get) · `f129` | f129 | 净利率 | — | `verified` |

### `f13` — ambiguous

聚合问题：meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f13` | f13 | 板块行情路由前缀代码；与板块代码 f12 组合生成东方财富官方行情页路径，f14 为板块名称。保留样本的 f13 均为 90；完整代码表与其他板块类别的取值未核实。 | — | `verified` |
| 东财-push2(stock/get) · `f13` | f13 | 买四价 | — | `verified` |
| 东财-ulist239(np/get) · `f13` | f13 | 市场标志：本项目 A 股样本中沪市=1，非沪市=0（含深市、北交）；保留期样本与 f27 同值。 | — | `verified` |

### `f130` — ambiguous

聚合问题：canonical_differs；meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f130` | price_to_sales_ttm | 市销率 TTM（官方行情字段标签；分母组成和计算时点未由本轮数值样本验证） | — | `verified` |
| 东财-ulist239(np/get) · `f130` | f130 | 毛利率 | — | `verified` |

### `f132` — ambiguous

聚合问题：canonical_differs；meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f132` | total_operating_revenue_ttm | 总营业收入 TTM（官方行情字段标签；单位、财报期映射和计算口径未由本轮数值样本验证） | — | `verified` |
| 东财-ulist239(np/get) · `f132` | f132 | 总资产 | — | `verified` |

### `f133` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f133` | dividend_yield | 股息率（官方行情字段标签；原始数值缩放及股息计算口径未由本轮数值样本验证） | — | `verified` |
| 东财-ulist239(np/get) · `f133` | dividend_yield_lfy_observed | 股息率（%）；在本次保留的善水科技、万华化学、贵州茅台样本中，数值符合最近已实施完整年度现金分红/当日价格的 LFY-like 口径。东方财富整体算法会按分红期切换 TTM/LFY 并可含预案；特别股利及切换条件未由本字段样本充分确认。 | % | `verified` |

### `f134` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f134` | eastmoney_stock_get_f134 | 东方财富 stock/get 展示的行业板块的成分股数。仅适用于相应证券或指数类型，普通个股的占位值不表示零。 | 只 | `verified` |
| 东财-ulist239(np/get) · `f134` | f134 | — | — | `unverified` |

### `f135` — ambiguous

聚合问题：canonical_differs；meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f135` | fund_main_buy | 东方财富个股资金流分类口径下，当日主力类别买入金额；留存可比较样本均满足 f135 = 超大单买入 f138 + 大单买入 f141。该值描述东方财富分类结果，不代表特定账户或真实机构身份。 | 元 | `verified` |
| 东财-ulist239(np/get) · `f135` | ulist239_total_equity_consolidated | 所有者权益合计（合并口径，含少数股东权益） | 元 | `verified` |
| 东财-资金流(em_fund_flow) · `f135` | fund_main_buy | 东方财富个股资金流分类口径下，当日主力类别买入金额；留存可比较样本均满足 f135 = 超大单买入 f138 + 大单买入 f141。该值描述东方财富分类结果，不代表特定账户或真实机构身份。 | 元 | `verified` |

### `f136` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f136` | f136 | 板块领涨股涨跌幅 | % | `verified` |
| 东财-push2(stock/get) · `f136` | fund_main_sell | 东方财富个股资金流分类口径下，当日主力类别卖出金额；留存可比较样本均满足 f136 = 超大单卖出 f139 + 大单卖出 f142。该值描述东方财富分类结果，不代表特定账户或真实机构身份。 | 元 | `verified` |
| 东财-ulist239(np/get) · `f136` | eastmoney_ulist_f136 | 东方财富 ulist.np/get 行情中心板块领涨股涨跌幅。仅适用于板块展示记录，普通个股为空时不解释为个股涨跌幅。 | % | `verified` |
| 东财-资金流(em_fund_flow) · `f136` | fund_main_sell | 东方财富个股资金流分类口径下，当日主力类别卖出金额；留存可比较样本均满足 f136 = 超大单卖出 f139 + 大单卖出 f142。该值描述东方财富分类结果，不代表特定账户或真实机构身份。 | 元 | `verified` |

### `f137` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f137` | fund_main_today | 主力资金净流入金额（当日）；与超大单和大单净流入之和一致，不表示投资者账户身份。 | 元 | `verified` |
| 东财-ulist239(np/get) · `f137` | f137 | — | — | `unverified` |
| 东财-资金流(em_fund_flow) · `f137` | fund_main_today | 主力资金净流入金额（当日）；与超大单和大单净流入之和一致，不表示投资者账户身份。 | 元 | `verified` |

### `f138` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f138` | fund_super_buy | 东方财富“超大单”类别资金流入金额（当日，按该页面的资金流分类口径；不代表账户身份）。 | 元 | `verified` |
| 东财-ulist239(np/get) · `f138` | — | — | — | `unverified` |
| 东财-资金流(em_fund_flow) · `f138` | fund_super_buy | 东方财富“超大单”类别资金流入金额（当日，按该页面的资金流分类口径；不代表账户身份）。 | 元 | `verified` |

### `f139` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f139` | fund_super_sell | 东方财富“超大单”类别资金流出金额（当日，按该页面的资金流分类口径；不代表账户身份）。 | 元 | `verified` |
| 东财-ulist239(np/get) · `f139` | listing_board_type | 证券上市板块类型代码；本次日期合格 A 股样本中 2=主板、5=创业板、32=科创板、80=北交所。仅确认四种已观测枚举，不声称完整码表；该值不代表交易所市场号。 | - | `verified` |
| 东财-资金流(em_fund_flow) · `f139` | fund_super_sell | 东方财富“超大单”类别资金流出金额（当日，按该页面的资金流分类口径；不代表账户身份）。 | 元 | `verified` |

### `f14` — ambiguous

聚合问题：meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f14` | f14 | 板块名称 | — | `verified` |
| 东财-slist · `f14` | f14 | 板块名称 | — | `verified` |
| 东财-ulist239(np/get) · `f14` | f14 | 股票名称 | - | `verified` |

### `f140` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f140` | f140 | 板块领涨股代码 | - | `verified` |
| 东财-push2(stock/get) · `f140` | fund_super_today | 东方财富“超大单”类别资金净流入金额（当日；不表示账户身份）。 | 元 | `verified` |
| 东财-slist · `f140` | f140 | 板块龙头股代码 | — | `verified` |
| 东财-ulist239(np/get) · `f140` | eastmoney_ulist_board_f140 | 东方财富 ulist.np/get 板块行情中的板块领涨股证券代码。该角色仅适用于板块记录；个股记录的空值或占位符不表示股票身份。 | — | `verified` |
| 东财-资金流(em_fund_flow) · `f140` | fund_super_today | 东方财富“超大单”类别资金净流入金额（当日；不表示账户身份）。 | 元 | `verified` |

### `f141` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f141` | clist_leader_stock_market_id | 领涨股票的市场编号；与 f140 股票代码组合成东方财富 unify/r/{market}.{code} 行情路由。 | 市场编号 | `verified` |
| 东财-push2(stock/get) · `f141` | fund_large_buy | 东方财富“大单”类别资金流入金额（当日，按该页面的资金流分类口径；不代表账户身份）。 | 元 | `verified` |
| 东财-slist · `f141` | f141 | 板块龙头股的东财 secid 市场前缀，与同记录 f140 龙头股代码配套；0 表示深市或北交所，1 表示沪市；无龙头代码时返回 -。 | — | `verified` |
| 东财-ulist239(np/get) · `f141` | eastmoney_ulist_board_f141 | 东方财富 ulist.np/get 板块行情中的板块领涨股市场标识。该角色仅适用于板块记录；个股记录的空值或占位符不表示股票身份。 | — | `verified` |
| 东财-资金流(em_fund_flow) · `f141` | fund_large_buy | 东方财富“大单”类别资金流入金额（当日，按该页面的资金流分类口径；不代表账户身份）。 | 元 | `verified` |

### `f142` — ambiguous

聚合问题：canonical_differs；meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f142` | fund_large_sell | 东方财富个股资金流分类口径下，当日大单类别卖出金额；由大单买入 f141 减大单净流入 f143 反推，并经留存可比较样本逐项复算。该值描述东方财富分类结果，不代表特定账户或真实机构身份。 | 元 | `verified` |
| 东财-ulist239(np/get) · `f142` | f142 | 买二价 | 元 | `verified` |
| 东财-资金流(em_fund_flow) · `f142` | fund_large_sell | 东方财富个股资金流分类口径下，当日大单类别卖出金额；由大单买入 f141 减大单净流入 f143 反推，并经留存可比较样本逐项复算。该值描述东方财富分类结果，不代表特定账户或真实机构身份。 | 元 | `verified` |

### `f143` — ambiguous

聚合问题：canonical_differs；meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f143` | fund_large_today | 东方财富个股资金流历史表“大单净流入/净额”对应的当日金额；按东方财富资金分类口径解释，不代表特定账户或真实机构身份。 | 元 | `verified` |
| 东财-ulist239(np/get) · `f143` | f143 | 卖二价 | 元 | `verified` |
| 东财-资金流(em_fund_flow) · `f143` | fund_large_today | 东方财富个股资金流历史表“大单净流入/净额”对应的当日金额；按东方财富资金分类口径解释，不代表特定账户或真实机构身份。 | 元 | `verified` |

### `f144` — ambiguous

聚合问题：canonical_differs；meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f144` | fund_mid_buy | 东方财富个股资金流分类口径下，当日中单类别流入/买入金额；此分类不表示投资者账户身份。 | 元 | `verified` |
| 东财-ulist239(np/get) · `f144` | f144 | 最新价/现价 | 元 | `verified` |
| 东财-资金流(em_fund_flow) · `f144` | fund_mid_buy | 东方财富个股资金流分类口径下，当日中单类别流入/买入金额；此分类不表示投资者账户身份。 | 元 | `verified` |

### `f145` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f145` | fund_mid_sell | 东方财富个股资金流分类口径下，当日中单类别流出/卖出金额；此分类不表示投资者账户身份。 | 元 | `verified` |
| 东财-ulist239(np/get) · `f145` | f145 | — | — | `unverified` |
| 东财-资金流(em_fund_flow) · `f145` | fund_mid_sell | 东方财富个股资金流分类口径下，当日中单类别流出/卖出金额；此分类不表示投资者账户身份。 | 元 | `verified` |

### `f146` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f146` | fund_mid_today | 东方财富个股资金流分类口径下，当日中单净流入金额，等于中单流入减中单流出；此分类不表示投资者账户身份。 | 元 | `verified` |
| 东财-ulist239(np/get) · `f146` | f146 | 所属行业领涨股代码 | - | `verified` |
| 东财-资金流(em_fund_flow) · `f146` | fund_mid_today | 东方财富个股资金流分类口径下，当日中单净流入金额，等于中单流入减中单流出；此分类不表示投资者账户身份。 | 元 | `verified` |

### `f147` — ambiguous

聚合问题：canonical_differs；meaning_differs；meaning_incomplete；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f147` | fund_small_buy | 小单类别的资金流入金额，不表示投资者账户身份 | 元 | `verified` |
| 东财-ulist239(np/get) · `f147` | f147 | — | — | `verified` |
| 东财-资金流(em_fund_flow) · `f147` | fund_small_buy | 小单类别的资金流入金额，不表示投资者账户身份。 | 元 | `verified` |

### `f148` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f148` | fund_small_sell | 小单类别的资金流出金额，不表示投资者账户身份 | 元 | `verified` |
| 东财-ulist239(np/get) · `f148` | security_eligibility_bitmask | 东方财富 ulist.np/get 返回的证券资格标志位掩码。当前证据确认 bit6（64）表示交易所融资融券标的资格，bit9（512）表示沪股通下一北向交易日可买可卖资格，bit10（1024）表示深股通下一北向交易日可买可卖资格。bit0 与未观察到的其他位含义未定；这些资格标记不代表特定券商或投资者账户的实际可交易性。 | — | `verified` |
| 东财-资金流(em_fund_flow) · `f148` | fund_small_sell | 小单类别的资金流出金额，不表示投资者账户身份。 | 元 | `verified` |

### `f149` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f149` | fund_small_today | 小单类别资金净流入金额，等于流入金额减流出金额 | 元 | `verified` |
| 东财-ulist239(np/get) · `f149` | ulist239_change_6_intervals_pct | 相对前第六个交易日收盘价的累计涨跌幅（六个交易间隔）；观测值以百分数表示。 | % | `verified` |
| 东财-资金流(em_fund_flow) · `f149` | fund_small_today | 小单类别资金净流入金额，等于流入金额减流出金额。 | 元 | `verified` |

### `f15` — ambiguous

聚合问题：meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f15` | f15 | 买三价 | — | `verified` |
| 东财-ulist239(np/get) · `f15` | f15 | 最高价 | 元 | `verified` |

### `f153` — incomplete

聚合问题：meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f153` | f153 | — | — | `unverified` |
| 东财-ulist239(np/get) · `f153` | f153 | 最新已发布报告期的季度序号（如 2=中报、3=三季报；不含年份、报告期末日期或公告披露日期） | 季度序号 | `verified` |

### `f154` — incomplete

聚合问题：meaning_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f154` | f154 | — | — | `unverified` |
| 东财-ulist239(np/get) · `f154` | f154 | — | — | `unverified` |

### `f160` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f160` | f109 / f160 | 涨跌幅 | % | `verified` |
| 东财-push2(stock/get) · `f160` | eps_annual(f160) | 上年度归母净利润按最新总股本折算的每股金额（不同于年报披露基本每股收益） | 元/股 | `verified` |
| 东财-ulist239(np/get) · `f160` | change_10d | 10日涨跌幅 | % | `verified` |

### `f161` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f161` | eastmoney_stock_get_inner_volume | 内盘成交量 | 手 | `verified` |
| 东财-ulist239(np/get) · `f161` | f161 | — | — | `verified` |

### `f162` — incomplete

聚合问题：meaning_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f162` | f162 | — | — | `verified` |
| 东财-ulist239(np/get) · `f162` | f162 | — | — | `verified` |

### `f163` — incomplete

聚合问题：meaning_incomplete；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f163` | f163 | 静态市盈率（总市值/上年度净利润） | 倍 | `verified` |
| 东财-ulist239(np/get) · `f163` | f163 | — | — | `verified` |

### `f164` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f164` | f164 / f165 | 主力净额 | 元/% | `verified` |
| 东财-push2(stock/get) · `f164` | f164 | — | — | `verified` |
| 东财-ulist239(np/get) · `f164` | f164 | — | — | `verified` |

### `f165` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f165` | f164 / f165 | 主力净额 | 元/% | `verified` |
| 东财-push2(stock/get) · `f165` | f165 | — | — | `verified` |
| 东财-ulist239(np/get) · `f165` | f165 | — | — | `verified` |

### `f166` — incomplete

聚合问题：meaning_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f166` | f166 | — | — | `verified` |
| 东财-ulist239(np/get) · `f166` | f166 | — | — | `verified` |

### `f167` — incomplete

聚合问题：meaning_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f167` | f167 | — | — | `verified` |
| 东财-ulist239(np/get) · `f167` | f167 | — | — | `verified` |

### `f168` — incomplete

聚合问题：meaning_incomplete；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f168` | f168 | 换手率% | % | `verified` |
| 东财-ulist239(np/get) · `f168` | f168 | — | — | `verified` |

### `f169` — incomplete

聚合问题：meaning_incomplete；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f169` | f169 | 涨跌额 | 元 | `verified` |
| 东财-ulist239(np/get) · `f169` | f169 | — | — | `verified` |

### `f17` — ambiguous

聚合问题：meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f17` | f17 | 买二价 | — | `verified` |
| 东财-ulist239(np/get) · `f17` | f17 | 开盘价 | 元 | `verified` |

### `f170` — incomplete

聚合问题：meaning_incomplete；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f170` | f170 | 涨跌幅 | % | `verified` |
| 东财-ulist239(np/get) · `f170` | f170 | — | — | `verified` |

### `f171` — incomplete

聚合问题：meaning_incomplete；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f171` | f171 | 振幅% | % | `verified` |
| 东财-ulist239(np/get) · `f171` | f171 | — | — | `verified` |

### `f172` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f172` | small_order_net_amount_5d | 5日小单净额（官方行情字段标签；五日窗口、正负方向和计量单位未由本轮数值样本验证） | — | `verified` |
| 东财-ulist239(np/get) · `f172` | f172 | — | — | `verified` |

### `f173` — incomplete

聚合问题：meaning_incomplete；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f173` | f173 | 加权净资产收益率（最新报告期 %） | % | `verified` |
| 东财-ulist239(np/get) · `f173` | f173 | — | — | `verified` |

### `f174` — ambiguous

聚合问题：canonical_differs；meaning_differs；meaning_incomplete；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f174` | f174 / f175 | 主力净额 | 元/% | `verified` |
| 东财-push2(stock/get) · `f174` | f174 | 52周滚动最高价 | 元 | `verified` |
| 东财-ulist239(np/get) · `f174` | f174 | — | — | `verified` |

### `f175` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f175` | f174 / f175 | 主力净额 | 元/% | `verified` |
| 东财-push2(stock/get) · `f175` | f175 | — | — | `verified` |
| 东财-ulist239(np/get) · `f175` | f175 | — | — | `verified` |

### `f176` — incomplete

聚合问题：meaning_incomplete；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f176` | f176 | 按最新报告期年初至期末累计营收年化的市销率；在已观察到的季度中，按 f116 总市值 ÷ (f183 × 4 / q) 计算，q 为最新报告期季度序号。当前实证覆盖 Q2、Q3，不等同市销率 TTM，也不外推 Q1、Q4。发行人报告样本确认了 f183 对应的报告期累计营收，但本定义不统一各行业财报中的具体行项目名称。 | 倍 | `verified` |
| 东财-ulist239(np/get) · `f176` | f176 | — | — | `verified` |

### `f177` — incomplete

聚合问题：meaning_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f177` | f177 | — | — | `verified` |
| 东财-ulist239(np/get) · `f177` | f177 | — | — | `verified` |

### `f178` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f178` | fund_main_flow_daily_history_5d | Push2 stock/get 返回的 5 条带日期主力资金净流入日记录数组；每项 date（YYYY-MM-DD）为该项数据日期，mainNetAmt 为对应日期的主力资金净流入金额（元）。数组日期按新到旧排列。保留样本中最新日期均早于同记录 f86 响应日期；576 条可与同证券同日期 Push2 f137 对照的记录全部精确相等（214 个去重证券-日期对，0 反例）。 | 数组（mainNetAmt：元；date：YYYY-MM-DD） | `verified` |
| 东财-ulist239(np/get) · `f178` | f178 | — | — | `verified` |

### `f179` — incomplete

聚合问题：meaning_incomplete；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f179` | f179 | 现价 | 元 | `verified` |
| 东财-ulist239(np/get) · `f179` | f179 | — | — | `verified` |

### `f18` — ambiguous

聚合问题：meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f18` | f18 | 买二量 | — | `verified` |
| 东财-ulist239(np/get) · `f18` | f18 | 昨收盘 | 元 | `verified` |

### `f180` — incomplete

聚合问题：meaning_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f180` | f180 | — | — | `verified` |
| 东财-ulist239(np/get) · `f180` | f180 | — | — | `verified` |

### `f181` — incomplete

聚合问题：meaning_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f181` | f181 | — | — | `verified` |
| 东财-ulist239(np/get) · `f181` | f181 | — | — | `verified` |

### `f182` — incomplete

聚合问题：meaning_incomplete；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f182` | f182 | 市场类型枚举 | - | `verified` |
| 东财-ulist239(np/get) · `f182` | f182 | — | — | `verified` |

### `f183` — incomplete

聚合问题：meaning_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f183` | f183 | — | — | `verified` |
| 东财-ulist239(np/get) · `f183` | f183 | — | — | `verified` |

### `f184` — incomplete

聚合问题：meaning_incomplete；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f184` | f184 | 主力净占比 | % | `verified` |
| 东财-push2(stock/get) · `f184` | f184 | — | — | `verified` |
| 东财-ulist239(np/get) · `f184` | f184 | 主力净占比 | % | `verified` |

### `f185` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f185` | f185 | — | — | `verified` |
| 东财-ulist239(np/get) · `f185` | H 股上一香港交易日收盘价 | 该 A 股记录关联 H 股证券的上一香港交易日正式收盘价。它与同日 Push2 f250 对齐；价格内容日期是上一港股交易日，不是同一行观测日。 | HKD/股 | `verified` |

### `f186` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f186` | f186 | — | — | `verified` |
| 东财-ulist239(np/get) · `f186` | H 股最新价 | 该 A 股记录关联 H 股证券的最新成交/行情价。盘中为最新行情价；收盘后样本等于当日收盘价。 | HKD/股 | `verified` |

### `f187` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f187` | f187 | — | — | `verified` |
| 东财-ulist239(np/get) · `f187` | H 股当日涨跌幅 | 该 A 股记录关联 H 股证券的当日涨跌幅。收盘样本中按 (f186 / f185 - 1) × 100 计算并四舍五入到两位小数。 | % | `verified` |

### `f188` — incomplete

聚合问题：meaning_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f188` | f188 | — | — | `verified` |
| 东财-ulist239(np/get) · `f188` | f188 | — | — | `verified` |

### `f189` — incomplete

聚合问题：meaning_incomplete；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f189` | f189 | 上市日期 | YYYY-MM-DD | `verified` |
| 东财-ulist239(np/get) · `f189` | f189 | — | — | `verified` |

### `f19` — incomplete

聚合问题：meaning_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f19` | f19 | 买入价或买一价 | — | `verified` |
| 东财-ulist239(np/get) · `f19` | f19 | — | — | `verified` |

### `f190` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f190` | f190 | 每股未分配利润 | 元/股 | `verified` |
| 东财-ulist239(np/get) · `f190` | H股关联A股价格缩放位数 | 东方财富行情中心把 f190 用作 f186（H股对应的A股最新价）的十进制缩放/显示精度参数：官方前端在 fltt=1 价格值场景中按 f186 / 10^f190 还原并显示 f190 位小数。项目采集使用 fltt=2，留存的 f186 已为小数形式，不应重复缩放。该字段不是 H 股股数。 | — | `verified` |

### `f191` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f191` | f191 | 委比 | % | `verified` |
| 东财-ulist239(np/get) · `f191` | h_share_code | A 股记录所关联 H 股证券的代码。当前经核对样本为 601288 对应 01288；结论仅适用于东财 Ulist239 该完整来源路径。 | — | `verified` |

### `f192` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f192` | f192 | 委差 | 手 | `verified` |
| 东财-ulist239(np/get) · `f192` | h_share_market_code | A 股记录所关联 H 股证券的东方财富 secid 市场编号。当前经核对样本为 116，对应 secid 116.01288 中的港股市场前缀；该字段是市场编号，不是 A+H 布尔标记。结论仅适用于东财 Ulist239 该完整来源路径及已观察到的编号。 | — | `verified` |

### `f193` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f193` | f193 | — | — | `verified` |
| 东财-ulist239(np/get) · `f193` | h_share_name | A 股记录所关联 H 股证券的简称。当前经核对样本为农业银行；结论仅适用于东财 Ulist239 该完整来源路径。 | — | `verified` |

### `f194` — incomplete

聚合问题：meaning_incomplete；source_statuses_differ；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f194` | f194 | — | — | `verified` |
| 东财-ulist239(np/get) · `f194` | f194 | — | — | `unverified` |

### `f195` — incomplete

聚合问题：meaning_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f195` | f195 | — | — | `verified` |
| 东财-ulist239(np/get) · `f195` | f195 | — | — | `verified` |

### `f196` — incomplete

聚合问题：meaning_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f196` | f196 | — | — | `verified` |
| 东财-ulist239(np/get) · `f196` | f196 | — | — | `verified` |

### `f197` — incomplete

聚合问题：meaning_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f197` | f197 | — | — | `verified` |
| 东财-ulist239(np/get) · `f197` | f197 | — | — | `verified` |

### `f199` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f199` | eastmoney_stock_get_f199 | 东方财富 stock/get 展示的AB股比价。仅适用于相应证券或指数类型，普通个股的占位值不表示零。 | — | `verified` |
| 东财-ulist239(np/get) · `f199` | f199 | — | — | `verified` |

### `f2` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f2` | clist_board_current_index_value | 东方财富板块排行记录的当前板块指数值。 | 点 | `verified` |
| 东财-push2(stock/get) · `f2` | eastmoney_stock_get_f2 | 东方财富个股行情 stock/get：最新价。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | — | `verified` |
| 东财-ulist239(np/get) · `f2` | f2 | 现价 | 元 | `verified` |

### `f207` — ambiguous

聚合问题：canonical_differs；meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f207` | clist_loser_stock_name | 东方财富板块排行中领跌股票简称。 | — | `verified` |
| 东财-ulist239(np/get) · `f207` | eastmoney_ulist_board_f207 | 东方财富 ulist.np/get 板块行情中的板块领跌股名称。该角色仅适用于板块记录；个股记录的空值或占位符不表示股票身份。 | — | `verified` |

### `f208` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f208` | clist_loser_stock_code | 领跌股票的证券代码；与 f207 名称和 f209 市场编号组成同一领跌股票链接。 | 证券代码 | `verified` |
| 东财-ulist239(np/get) · `f208` | eastmoney_ulist_board_f208 | 东方财富 ulist.np/get 板块行情中的板块领跌股证券代码。该角色仅适用于板块记录；个股记录的空值或占位符不表示股票身份。 | — | `verified` |

### `f209` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f209` | clist_loser_stock_market_id | 领跌股票的市场编号；与 f208 股票代码组合成东方财富 unify/r/{market}.{code} 行情路由。 | 市场编号 | `verified` |
| 东财-ulist239(np/get) · `f209` | eastmoney_ulist_board_f209 | 东方财富 ulist.np/get 板块行情中的板块领跌股市场标识。该角色仅适用于板块记录；个股记录的空值或占位符不表示股票身份。 | — | `verified` |

### `f216` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f216` | — | — | — | `unverified` |
| 东财-ulist239(np/get) · `f216` | eastmoney_ulist_adr_f216 | 东方财富 ulist.np/get 行情中心展示 ADR 相关价格时使用的十进制缩放位数，作为 f219、f217、f220 的格式化参数。仅确认该展示用途，普通个股的 0 或缺失不能据此认定 ADR 价格。 | 位小数 | `verified` |

### `f23` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f23` | eastmoney_stock_get_f23 | 东方财富个股行情 stock/get：市净率。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | — | `verified` |
| 东财-ulist239(np/get) · `f23` | f23 | 市净率 PB | 倍 | `verified` |

### `f24` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f24` | eastmoney_stock_get_f24 | 东方财富 stock/get 官方前端盘口展示字段：卖九量。仅适用于提供相应深度的行情；响应缺失不代表零。 | — | `verified` |
| 东财-ulist239(np/get) · `f24` | f24 | — | — | `verified` |

### `f25` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f25` | eastmoney_stock_get_f25 | 东方财富 stock/get 官方前端盘口展示字段：卖八价。仅适用于提供相应深度的行情；响应缺失不代表零。 | — | `verified` |
| 东财-ulist239(np/get) · `f25` | f25 | — | — | `verified` |

### `f250` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f250` | H 股上一香港交易日收盘价 | 该 A 股记录关联 H 股证券的上一香港交易日正式收盘价。此字段所指价格日期早于同一记录行的行情观测日期；同一行的已验证 Push2 f86 只确认观测日期。 | HKD/股 | `verified` |
| 东财-ulist239(np/get) · `f250` | eastmoney_ulist_instrument_f250 | 东方财富 ulist.np/get 官方行情中心展示的期权折溢价率。仅适用于对应证券或板块类型；普通个股样本缺失或占位不表示零。 | % | `verified` |

### `f26` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f26` | eastmoney_stock_get_f26 | 东方财富 stock/get 官方前端盘口展示字段：卖八量。仅适用于提供相应深度的行情；响应缺失不代表零。 | — | `verified` |
| 东财-ulist239(np/get) · `f26` | f26 | — | — | `verified` |

### `f27` — ambiguous

聚合问题：canonical_differs；meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f27` | eastmoney_stock_get_f27 | 东方财富 stock/get 官方前端盘口展示字段：卖七价。仅适用于提供相应深度的行情；响应缺失不代表零。 | — | `verified` |
| 东财-ulist239(np/get) · `f27` | f27 | 市场标志：本项目 A 股样本中沪市=1，非沪市=0（含深市、北交）；与同源 f13 为实证别名。 | — | `verified` |

### `f29` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f29` | eastmoney_stock_get_f29 | 东方财富 stock/get 官方前端盘口展示字段：卖六价。仅适用于提供相应深度的行情；响应缺失不代表零。 | — | `verified` |
| 东财-ulist239(np/get) · `f29` | f29 | — | — | `verified` |

### `f3` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f3` | f3 | 涨跌幅 | — | `verified` |
| 东财-push2(stock/get) · `f3` | eastmoney_stock_get_f3 | 东方财富个股行情 stock/get：涨跌幅；官网按证券类型亦有 BP 展示，单位依展示上下文。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | — | `verified` |
| 东财-slist · `f3` | f3 | 板块当日涨跌幅 | — | `verified` |
| 东财-ulist239(np/get) · `f3` | f3 | 涨跌幅 | % | `verified` |

### `f37` — incomplete

聚合问题：meaning_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f37` | f37 | 卖二价 | — | `verified` |
| 东财-ulist239(np/get) · `f37` | f37 | — | — | `verified` |

### `f38` — incomplete

聚合问题：meaning_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f38` | f38 | 卖二量 | — | `verified` |
| 东财-ulist239(np/get) · `f38` | f38 | — | — | `verified` |

### `f39` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f39` | f39 | 卖出价或卖一价 | — | `verified` |
| 东财-ulist239(np/get) · `f39` | liutongguben | 流通股本 | 股 | `verified` |

### `f4` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f4` | clist_board_change_amount | 东方财富板块指数相对前收的涨跌额。 | 点 | `verified` |
| 东财-push2(stock/get) · `f4` | eastmoney_stock_get_f4 | 东方财富个股行情 stock/get：涨跌额。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | — | `verified` |
| 东财-ulist239(np/get) · `f4` | f4 | 涨跌额 | 元 | `verified` |

### `f40` — incomplete

聚合问题：meaning_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f40` | f40 | 卖一量 | — | `verified` |
| 东财-ulist239(np/get) · `f40` | f40 | — | — | `verified` |

### `f41` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f41` | — | — | — | `unverified` |
| 东财-ulist239(np/get) · `f41` | f41 | — | — | `verified` |

### `f43` — incomplete

聚合问题：meaning_incomplete；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f43` | f43 | 现价 | 元 | `verified` |
| 东财-ulist239(np/get) · `f43` | f43 | — | — | `verified` |

### `f44` — ambiguous

聚合问题：canonical_differs；meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f44` | f44 | 最高价 | 元 | `verified` |
| 东财-ulist239(np/get) · `f44` | lirunzonghe | 利润总额 | 元 | `verified` |

### `f45` — ambiguous

聚合问题：canonical_differs；meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f45` | f45 | 最低价 | 元 | `verified` |
| 东财-ulist239(np/get) · `f45` | latest_report_parent_net_profit_ytd | 最新已披露定期报告中归属于上市公司股东的净利润，按年初至报告期末累计。 | 元 | `verified` |

### `f46` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f46` | f46 | 开盘价 | 元 | `verified` |
| 东财-ulist239(np/get) · `f46` | ulist239_parent_net_profit_yoy_growth_pct | 归属于母公司股东的净利润同比增长率（东方财富财报展示口径；亏损基期算法另行保留） | % | `verified` |

### `f47` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f47` | f47 | 成交量 | 手 | `verified` |
| 东财-ulist239(np/get) · `f47` | weifenlirun | 未分配利润 | 元 | `verified` |

### `f48` — incomplete

聚合问题：meaning_incomplete；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f48` | f48 | 成交额 | 元 | `verified` |
| 东财-ulist239(np/get) · `f48` | f48 | — | — | `verified` |

### `f49` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f49` | eastmoney_stock_get_outer_volume | 外盘成交量 | 手 | `verified` |
| 东财-ulist239(np/get) · `f49` | ulist239_sales_gross_margin_report_period_pct | 报告期销售毛利率（东方财富财报展示口径；单位为%；本次 2026-09-30 样本对应年初至 9 月累计报告期） | % | `verified` |

### `f50` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f50` | f50 | 量比 | - | `verified` |
| 东财-ulist239(np/get) · `f50` | zongzichan | 总资产 | 元 | `verified` |

### `f51` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-em_kline_f61 · `f51` | f51 | 日期 | YYYY-MM-DD | `verified` |
| 东财-push2(stock/get) · `f51` | f51 | 涨停价 | 元 | `verified` |
| 东财-ulist239(np/get) · `f51` | liudongzichan | 流动资产 | 元 | `verified` |

### `f52` — ambiguous

聚合问题：canonical_differs；meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-em_kline_f61 · `f52` | f52 | 开盘价 | 元 | `verified` |
| 东财-push2(stock/get) · `f52` | f52 | 跌停价 | 元 | `verified` |
| 东财-ulist239(np/get) · `f52` | gudingzichan | 固定资产 | 元 | `verified` |

### `f53` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-em_kline_f61 · `f53` | f53 | 收盘价 | 元 | `verified` |
| 东财-push2(stock/get) · `f53` | — | — | — | `unverified` |
| 东财-ulist239(np/get) · `f53` | f53 | — | — | `verified` |

### `f54` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-em_kline_f61 · `f54` | f54 | 最高价 | 元 | `verified` |
| 东财-push2(stock/get) · `f54` | — | — | — | `unverified` |
| 东财-ulist239(np/get) · `f54` | f54 | — | — | `verified` |

### `f55` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-em_kline_f61 · `f55` | f55 | 最低价 | 元 | `verified` |
| 东财-push2(stock/get) · `f55` | f55 | 基本每股收益计算值（最新报告期归母净利润/最新总股本） | 元/股 | `verified` |
| 东财-ulist239(np/get) · `f55` | liudongfuzhai | 流动负债 | 元 | `verified` |

### `f56` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-em_kline_f61 · `f56` | f56 | 成交量 | 手 | `verified` |
| 东财-push2(stock/get) · `f56` | — | — | — | `unverified` |
| 东财-ulist239(np/get) · `f56` | f56 | — | — | `verified` |

### `f57` — ambiguous

聚合问题：meaning_differs；meaning_incomplete；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-em_kline_f61 · `f57` | f57 | 成交额 | 元 | `verified` |
| 东财-push2(stock/get) · `f57` | f57 | 股票代码 | - | `verified` |
| 东财-ulist239(np/get) · `f57` | f57 | — | — | `verified` |

### `f58` — ambiguous

聚合问题：meaning_differs；meaning_incomplete；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-em_kline_f61 · `f58` | f58 | 振幅% | % | `verified` |
| 东财-push2(stock/get) · `f58` | f58 | 股票名称 | - | `verified` |
| 东财-ulist239(np/get) · `f58` | f58 | — | — | `verified` |

### `f59` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-em_kline_f61 · `f59` | f59 | 涨跌幅 | % | `verified` |
| 东财-push2(stock/get) · `f59` | quote_price_precision_digits | 该证券实时行情报价的显示小数位数；在 fltt=1 响应中用于将价格整数还原为 fltt=2 报价。 | 位（小数位数） | `verified` |
| 东财-ulist239(np/get) · `f59` | parent_equity_to_total_assets_ratio | 报告期末合并资产负债表中归属于母公司股东（或所有者）权益占总资产的比例；按 TOTAL_PARENT_EQUITY ÷ TOTAL_ASSETS × 100 计算。 | % | `verified` |

### `f60` — ambiguous

聚合问题：canonical_differs；meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-em_kline_f61 · `f60` | f60 | 涨跌额 | 元 | `verified` |
| 东财-push2(stock/get) · `f60` | f60 | 昨收盘 | 元 | `verified` |
| 东财-ulist239(np/get) · `f60` | zibengongjijin | 资本公积金 | 元 | `verified` |

### `f61` — incomplete

聚合问题：meaning_incomplete；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-em_kline_f61 · `f61` | f61 | 换手率% | % | `verified` |
| 东财-ulist239(np/get) · `f61` | f61 | — | — | `verified` |

### `f62` — ambiguous

聚合问题：meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f62` | f62 | 主力净流入额 | 元 | `verified` |
| 东财-push2(stock/get) · `f62` | f62 | 最新已发布报告期的季度序号（如 2=中报、3=三季报；不含年份） | 季度序号 | `verified` |
| 东财-ulist239(np/get) · `f62` | f62 | 主力净流入额 | 元 | `verified` |

### `f64` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f64` | — | — | — | `unverified` |
| 东财-ulist239(np/get) · `f64` | f64 | — | — | `verified` |

### `f65` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f65` | — | — | — | `unverified` |
| 东财-ulist239(np/get) · `f65` | f65 | — | — | `verified` |

### `f66` — ambiguous

聚合问题：canonical_differs；meaning_differs；meaning_incomplete；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f66` | f66 / f72 / f78 / f84 | 超大/大/中/小单净额 | 元 | `verified` |
| 东财-push2(stock/get) · `f66` | eastmoney_stock_get_f66 | 东方财富个股行情 stock/get：超大单净流入。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | — | `verified` |
| 东财-ulist239(np/get) · `f66` | f66 | — | — | `verified` |

### `f69` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f69` | eastmoney_stock_get_f69 | 东方财富个股行情 stock/get：超大单净占比。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | % | `verified` |
| 东财-ulist239(np/get) · `f69` | f69 | — | — | `verified` |

### `f7` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f7` | eastmoney_stock_get_f7 | 东方财富 stock/get 官方前端盘口展示字段：买七价。仅适用于提供相应深度的行情；响应缺失不代表零。 | — | `verified` |
| 东财-ulist239(np/get) · `f7` | f7 | — | — | `verified` |

### `f70` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f70` | — | — | — | `unverified` |
| 东财-ulist239(np/get) · `f70` | f70 | — | — | `verified` |

### `f71` — incomplete

聚合问题：meaning_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f71` | f71 | — | — | `verified` |
| 东财-ulist239(np/get) · `f71` | f71 | — | — | `verified` |

### `f72` — ambiguous

聚合问题：canonical_differs；meaning_differs；meaning_incomplete；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f72` | f66 / f72 / f78 / f84 | 超大/大/中/小单净额 | 元 | `verified` |
| 东财-push2(stock/get) · `f72` | eastmoney_stock_get_f72 | 东方财富个股行情 stock/get：大单净流入。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | — | `verified` |
| 东财-ulist239(np/get) · `f72` | f72 | — | — | `verified` |

### `f73` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f73` | — | — | — | `unverified` |
| 东财-ulist239(np/get) · `f73` | f73 | — | — | `verified` |

### `f74` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f74` | — | — | — | `unverified` |
| 东财-ulist239(np/get) · `f74` | f74 | — | — | `verified` |

### `f75` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f75` | eastmoney_stock_get_f75 | 东方财富个股行情 stock/get：大单净占比。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | % | `verified` |
| 东财-ulist239(np/get) · `f75` | f75 | — | — | `verified` |

### `f76` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f76` | — | — | — | `unverified` |
| 东财-ulist239(np/get) · `f76` | fund_mid_buy | 东方财富个股资金流分类口径下，当日中单类别流入/买入金额；此分类不表示投资者账户身份。 | 元 | `verified` |

### `f77` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f77` | — | — | — | `unverified` |
| 东财-ulist239(np/get) · `f77` | fund_mid_sell | 东方财富个股资金流分类口径下，当日中单类别流出/卖出金额；此分类不表示投资者账户身份。 | 元 | `verified` |

### `f78` — ambiguous

聚合问题：canonical_differs；meaning_differs；meaning_incomplete；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f78` | f66 / f72 / f78 / f84 | 超大/大/中/小单净额 | 元 | `verified` |
| 东财-push2(stock/get) · `f78` | f78 | — | — | `verified` |
| 东财-ulist239(np/get) · `f78` | fund_mid_today | 东方财富个股资金流分类口径下，当日中单净流入金额，等于中单流入减中单流出；此分类不表示投资者账户身份。 | 元 | `verified` |

### `f8` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f8` | eastmoney_stock_get_f8 | 东方财富个股行情 stock/get：换手率。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | % | `verified` |
| 东财-ulist239(np/get) · `f8` | f8 | — | — | `verified` |

### `f80` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f80` | stock_trading_session_intervals | 该证券当日宽泛交易时段区间列表。源值为 JSON 数组，每项 `b` / `e` 是北京时间 YYYYMMDDHHmm；区间覆盖交易会话，下午区间包含收盘集合竞价，不等同于连续竞价分段。 | 数组；时间戳格式 YYYYMMDDHHmm（北京时间） | `verified` |
| 东财-ulist239(np/get) · `f80` | f80 | — | — | `verified` |

### `f81` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f81` | eastmoney_stock_get_f81 | 东方财富个股行情 stock/get：中单净占比。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | % | `verified` |
| 东财-ulist239(np/get) · `f81` | f81 | — | — | `verified` |

### `f82` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f82` | — | — | — | `unverified` |
| 东财-ulist239(np/get) · `f82` | f82 | — | — | `verified` |

### `f83` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f83` | — | — | — | `unverified` |
| 东财-ulist239(np/get) · `f83` | f83 | — | — | `verified` |

### `f84` — ambiguous

聚合问题：canonical_differs；meaning_differs；meaning_incomplete；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-clist · `f84` | f66 / f72 / f78 / f84 | 超大/大/中/小单净额 | 元 | `verified` |
| 东财-push2(stock/get) · `f84` | f84 | 总股本 | 股→万股 | `verified` |
| 东财-ulist239(np/get) · `f84` | f84 | — | — | `verified` |

### `f85` — incomplete

聚合问题：meaning_incomplete；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f85` | f85 | 流通股本 | 股→万股 | `verified` |
| 东财-ulist239(np/get) · `f85` | f85 | — | — | `verified` |

### `f86` — incomplete

聚合问题：meaning_incomplete；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f86` | f86 | 当日收盘/最后行情时间戳 | Unix 秒 | `verified` |
| 东财-ulist239(np/get) · `f86` | f86 | — | — | `verified` |

### `f87` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f87` | eastmoney_stock_get_f87 | 东方财富个股行情 stock/get：小单净占比。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | % | `verified` |
| 东财-ulist239(np/get) · `f87` | f87 | — | — | `verified` |

### `f9` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f9` | eastmoney_stock_get_f9 | 东方财富个股行情 stock/get：市盈率；官方前端分别提供动态市盈率和市盈率 TTM 展示，适用市场规则未确认。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | — | `verified` |
| 东财-ulist239(np/get) · `f9` | f9 | 市盈率（动态/最新报告期年化） | 倍 | `verified` |

### `f92` — incomplete

聚合问题：meaning_incomplete；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2(stock/get) · `f92` | f92 | 每股净资产计算值（最新公告归母股东权益剔除其他权益工具后/最新总股本） | 元/股 | `verified` |
| 东财-ulist239(np/get) · `f92` | f92 | — | — | `verified` |

### `first_limit_time` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2ex · `first_limit_time` | limit_pool_first_seal_time | 东财涨停股池个股当日首次封板时间；项目原值为 HHMMSS 数字字符串，左补零后格式化为页面显示的 HH:MM:SS。 | HHMMSS | `verified` |
| 同花顺-fuyao · `first_limit_time` | first_limit_time | 首次与最后跌停时间，上海时区 `HH:mm`。 | HH:mm | `verified` |

### `high` — ambiguous

聚合问题：canonical_incomplete；meaning_differs；meaning_incomplete；source_statuses_differ；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| FTShare REST · `high` | high | 最高价 | 元/股 | `verified` |
| TDX(双命名源) · `high` | high | 最高价 | 元 | `verified` |
| TDX-eltdx(适配层) · `high` | high | 日K最高价 | 元 | `verified` |
| 同花顺-fuyao · `high` | — | — | — | `unverified` |

### `ipo_date` — ambiguous

聚合问题：unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `ipo_date` | ipo_date | 上市日期 | YYYYMMDD | `verified` |
| TDX-eltdx(适配层) · `ipo_date` | ipo_date | 上市日期 | 日期字符串（样本格式 YYYY-MM-DD） | `verified` |

### `is_new` — ambiguous

聚合问题：meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-热榜(em_hot) · `is_new` | is_new | 是否新股 | — | `verified` |
| 同花顺-fuyao · `is_new` | is_new | 是否未开板新股，仅展示。 | 布尔值 | `verified` |

### `jing_li_run_raw_float` — ambiguous

聚合问题：meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `jing_li_run_raw_float` | jing_li_run_raw_float | 净利润原始值 | 千元 | `verified` |
| TDX-eltdx(适配层) · `jing_li_run_raw_float` | jing_li_run_raw_float | 归属于上市公司股东的净利润原始值；样本对应报告期累计值 | 千元 | `verified` |

### `last_limit_time` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2ex · `last_limit_time` | limit_pool_last_seal_time | 东财涨停股池个股当日最后封板时间；项目原值为 HHMMSS 数字字符串，左补零后格式化为页面显示的 HH:MM:SS。 | HHMMSS | `verified` |
| 同花顺-fuyao · `last_limit_time` | last_limit_time | 首次与最后跌停时间，上海时区 `HH:mm`。 | HH:mm | `verified` |

### `last_price` — ambiguous

聚合问题：meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `last_price` | last_price | 最新价或最新值（AxData TDX 实时快照模型语义；不表示当前项目采集路径） | — | `verified` |
| TDX-eltdx(适配层) · `last_price` | last_price | 最新价 / 现价 | — | `verified` |

### `limit_count` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2ex · `limit_count` | limit_up_streak_count | 当前连续涨停板数（当前连板数）；与同数据日 KPL col_15 的三个有效日期 271 组对照逐值相等。11 月 5 日次日回查存在集合和值差异，已单独记录且不计入正证据。 | 板 | `verified` |
| 市场源(market_sources) · `limit_count` | limit_count | 连板数 | — | `verified` |
| 开盘红 · `limit_count` | limit_count | 开盘红 KPH HisDaBanList 连板标签中的板数分量：首板=1、N连板=N、N天M板=M；N天M板窗口算法未确认。 | 板 | `verified` |
| 开盘红(Levistock适配) · `limit_count` | limit_count | 开盘红 KPH HisLimitResumption 中与涨停板描述配套的板数值：“首板”=1、“N连板”=N、“N天M板”=M。N天M板 中的 M 是该标签所表示的板数，不据此称为当前连续连板高度；窗口算法未确认。 | 板 | `verified` |

### `limit_tag` — ambiguous

聚合问题：meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 开盘红 · `limit_tag` | limit_tag | 开盘红 KPH HisDaBanList 涨停记录的板型描述文本；已观察到首板、N连板和N天M板，不推断 N天M板的统计窗口算法。 | — | `verified` |
| 开盘红(Levistock适配) · `limit_tag` | limit_tag | 开盘红 KPH HisLimitResumption 响应中的涨停板描述文本；样本形式为“首板”“N连板”“N天M板”。只确认已观察到的标签形式，不推断 N天M板 的统计窗口算法。 | — | `verified` |

### `limit_time` — ambiguous

聚合问题：meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 市场源(market_sources) · `limit_time` | limit_time | 涨停时间；值为 Unix 秒时间戳。首次封板或末次封板口径未由本证据单独确认。 | Unix 秒 | `verified` |
| 开盘红 · `limit_time` | limit_time | 开盘红 KPH HisDaBanList 涨停时间，原始值为 Unix 秒；不区分首次封板、末次封板或其他展示口径。 | Unix 秒 | `verified` |
| 开盘红(Levistock适配) · `limit_time` | limit_time | 涨停时间；值为 Unix 秒时间戳。首次封板或末次封板口径未由本证据单独确认。 | Unix 秒 | `verified` |

### `low` — ambiguous

聚合问题：canonical_incomplete；meaning_differs；meaning_incomplete；source_statuses_differ；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| FTShare REST · `low` | low | 最低价 | 元/股 | `verified` |
| TDX(双命名源) · `low` | low | 最低价 | 元 | `verified` |
| TDX-eltdx(适配层) · `low` | low | 日K最低价 | 元 | `verified` |
| 同花顺-fuyao · `low` | — | — | — | `unverified` |

### `main_buy` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 市场源(market_sources) · `main_buy` | kpl_sector_main_buy | 开盘啦精选板块实时榜中的主力买入金额，对应响应数组 row[7]；保留样本值均为正。底层金额单位未确认。 | — | `verified` |
| 开盘啦(kpl_limit_up_detail) · `main_buy` | main_buy | 主力买入额 | 元 | `verified` |
| 开盘啦(kpl_w8) · `main_buy` | main_buy | 主力买入额 | 元 | `verified` |

### `main_inflow` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 市场源(market_sources) · `main_inflow` | kpl_sector_main_net | 开盘啦精选板块实时排名主力净额；正值表示净流入，负值表示净流出。底层金额单位未确认。 | — | `verified` |
| 开盘啦(kpl_limit_up_detail) · `main_inflow` | kpl_limit_up_stock_net_inflow | KPL DailyLimitPerformance 个股涨停明细中的主力净额；同一记录等于主力买入额与主力卖出额之和，卖出分量以负值表示。 | 元 | `verified` |

### `main_net_buy_hands` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat2 · `main_net_buy_hands` | [9] | 当日开盘集合竞价成交量；历史兼容键，不表示主力净买入手数。 | 手 | `verified` |
| 同花顺-fuyao · `main_net_buy_hands` | — | — | — | `unverified` |

### `main_sell` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 市场源(market_sources) · `main_sell` | kpl_sector_main_sell | 开盘啦精选板块实时榜中的主力卖出金额，对应响应数组 row[8]；保留样本的原始响应值均为负。底层金额单位未确认。 | — | `verified` |
| 开盘啦(kpl_limit_up_detail) · `main_sell` | main_sell | 主力卖出额（负值表示卖出流出） | 元 | `verified` |
| 开盘啦(kpl_w8) · `main_sell` | main_sell | 主力卖出额（卖出流出以负值表示） | 元 | `verified` |

### `market` — ambiguous

聚合问题：meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `market` | market | 市场代码 | 0=深/1=沪/2=京 | `verified` |
| ZHB-tdxstat · `market` | market | 市场 | - | `verified` |
| ZHB-tdxstat2 · `market` | market | 市场 | - | `verified` |
| reports · `market` | market | 交易所 | — | `verified` |
| 东财-热榜(em_hot) · `market` | market | 市场 | — | `verified` |
| 市场源(market_sources) · `market` | market | 市场 | — | `verified` |

### `market_cap` — ambiguous

聚合问题：canonical_differs；meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| FTShare REST · `market_cap` | market_cap | 总市值 | 元 | `verified` |
| 开盘红 · `market_cap` | kph_limit_up_float_market_value | 开盘红 KPH HisDaBanList 涨停记录的流通市值金额，单位元。与同日收盘价推得的股数跨日稳定，接近自由流通股本；具体股本筛选口径未确认，不等同于通达信自由流通市值。 | 元 | `verified` |

### `name` — ambiguous

聚合问题：canonical_differs；canonical_incomplete；meaning_differs；meaning_incomplete；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| FTShare REST · `name` | name | 证券名称 | — | `verified` |
| TDX-eltdx(适配层) · `name` | name | 实时排行行的证券名称；ELTDX RealtimeRank helper 按同一行 full_code 从证券代码表补入，序列化路径为 global_helpers.realtime_rank.rows[].name | — | `verified` |
| 东财-push2ex · `name` | stock_name | 东财涨停股池记录对应的证券简称，对应东方财富官方页面“名称”列。 | — | `verified` |
| 东财-热榜(em_hot) · `name` | — | — | — | `verified` |
| 同花顺-fuyao · `name` | name | A股证券显示名称；官方涨跌停池与竞价接口称股票简称/名称，估值快照称本地 A 股代码表中的股票名称。 | — | `verified` |
| 市场源(market_sources) · `name` | name | 股票名称 | — | `verified` |
| 开盘啦(kpl_w8) · `name` | name | 股票名称 | — | `verified` |

### `open` — ambiguous

聚合问题：canonical_differs；canonical_incomplete；meaning_differs；meaning_incomplete；source_statuses_differ；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| FTShare REST · `open` | open | 开盘价 | 元/股 | `verified` |
| TDX(双命名源) · `open` | open | 开盘价 | 元 | `verified` |
| TDX-eltdx(适配层) · `open` | open | 日K开盘价 | 元 | `verified` |
| 同花顺-fuyao · `open` | — | — | — | `unverified` |
| 新浪(扩展API) · `open` | sina_option_open | 新浪期权 CON_OP 原始响应第 9 列（从 0 开始）对应开盘价。仅确认期权参考字段角色，项目股票池未采集期权；不推定原始单位或比例。 | — | `verified` |

### `open_amount` — ambiguous

聚合问题：meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `open_amount` | open_amount | 个股集合竞价成交金额快照值 | 元 | `verified` |
| TDX-eltdx(适配层) · `open_amount` | open_amount | 开盘金额 | 元 | `verified` |

### `pct` — ambiguous

聚合问题：canonical_differs；meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-热榜(em_hot) · `pct` | pct | 涨跌幅 | % | `verified` |
| 财联社(cls) · `pct` | cls_telegraph_related_security_change_pct | 财联社电报关联证券的日涨跌幅，按百分数原值返回（例如 9.98 表示 9.98%）。来源接口未提供逐响应 as_of_date；本裁决不把文章时间、采集时间或目录数据日用作该字段日期，三个指数日终差异仍未解释。 | % | `verified` |

### `pe_ttm` — ambiguous

聚合问题：meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| FTShare REST · `pe_ttm` | pe_ttm | 滚动市盈率（TTM） | — | `verified` |
| TDX-eltdx(适配层) · `pe_ttm` | pe_ttm | 滚动市盈率 | 倍 | `verified` |
| ZHB-tdxstat · `pe_ttm` | pe_ttm | 市盈率（TTM） | 倍 | `verified` |
| 开盘啦(kpl_w8) · `pe_ttm` | pe_ttm | 滚动市盈率（PE TTM）：最新价 ÷ 最近四个季度每股收益。 | 倍 | `verified` |

### `pre_close_price` — ambiguous

聚合问题：meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX-eltdx(适配层) · `pre_close_price` | pre_close_price | 昨收价 | — | `verified` |
| 同花顺-fuyao · `pre_close_price` | pre_close_price | 集合竞价快照中的前收盘价。 | — | `verified` |

### `prev_close` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| FTShare REST · `prev_close` | prev_close | 前收盘价 | 元/股 | `verified` |
| 新浪(扩展API) · `prev_close` | sina_option_prev_close | 新浪期权 CON_OP 原始响应第 8 列（从 0 开始）对应昨收价。仅确认期权参考字段角色，项目股票池未采集期权；不推定原始单位或比例。 | — | `verified` |

### `price` — ambiguous

聚合问题：meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `price` | price | 现价 | 元 | `verified` |
| TDX-eltdx(适配层) · `price` | price | 实时行情快照最新价；收盘阶段与该数据日收盘价一致。 | 元 | `verified` |
| 东财-push2ex · `price` | price | 现价；接口原始数值以 0.001 元为单位，除以 1,000 后与同数据日 KPL col_21 的三个有效日期 271 组对照逐值相等。 | 0.001元 | `verified` |
| 东财-热榜(em_hot) · `price` | price | 现价 | 元 | `verified` |
| 市场源(market_sources) · `price` | price | 现价 | — | `verified` |
| 开盘啦(kpl_w8) · `price` | price | 现价 | 元 | `verified` |

### `q_zrcs` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 市场源(market_sources) · `q_zrcs` | kpl_previous_session_market_total_turnover_amount | KPL MoodNumCount.list.q_zrcs 返回该响应对应市场日前一交易日的全市场成交金额。8个有独立来源日期见证的保留批次均支持该关系；原始整数按万元解释。部分相邻批次间以同一 KPL 源的前一日 qscln 对照，公开金额对照的差异按原显示精度保留，不推断未验证的证券范围或残差成因。 | 万元（MoodNumCount 原始整数） | `verified` |
| 开盘红(Levistock适配) · `q_zrcs` | 前一交易日沪深两市合计成交额 | 固定 Levistock 0.1.8 KPH 适配输出中，对应请求交易日之前一个 A 股交易日的沪深两市合计成交额；保留样本与公开统计对应，不含北交所成交额。“前一日”按交易日历，不按自然日减一天。观察到的原始响应整数单位为万元。样本只支持请求日期对齐的语义核验，不证明 KPH 独立来源实际数据日。 | 万元（KPH 原始响应值） | `verified` |

### `qscln` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 市场源(market_sources) · `qscln` | kpl_market_total_turnover_amount | KPL MoodNumCount.list.qscln 返回的全市场成交金额。8个有独立来源日期见证的保留批次与公开收盘成交额支持该释义；原始整数按万元解释。历史样本最大差异为1.3967亿元（2026-11-18，相对差异0.01012%），原因未查明并保留为来源口径或精度残差。2026-11-27公开披露精度较粗，原始值与披露量级相符，不称作精确相等。结论不外推到更细证券类别范围。 | 万元（MoodNumCount 原始整数） | `verified` |
| 开盘红(Levistock适配) · `qscln` | 沪深两市合计成交额 | 固定 Levistock 0.1.8 KPH 适配输出中，对应请求交易日的沪深两市合计成交额；保留样本与公开统计对应，不含北交所成交额。观察到的原始响应整数单位为万元。该结论不确认开盘红官方 API schema、字段底层来源、独立来源实际数据日或未观察到的市场类别口径。 | 万元（KPH 原始响应值） | `verified` |

### `rank` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX-eltdx(适配层) · `rank` | rank | 实时排行行或题材强度排行行在各自结果序列中的 1 起始名次 | — | `verified` |
| 东财-热榜(em_hot) · `rank` | rank | 人气排名 | - | `verified` |
| 同花顺-fuyao · `rank` | fuyao.hot_list_hour.rank | 同花顺 Fuyao `/api/a-share/special-data/hot-stock-list` 响应 `data.item[]` 的当前榜单名次；本项目调用 `period=hour`，释义仅适用于该小时榜路径，不与其他来源的 `rank` 建立映射。 | 名次 | `verified` |
| 市场源(market_sources) · `rank` | rank | 排名 | — | `verified` |

### `reason` — ambiguous

聚合问题：canonical_differs；meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-热榜(em_hot) · `reason` | reason | 题材归因 | — | `verified` |
| 开盘红 · `reason` | limit_up_reason | 开盘红 KPH HisDaBanList 涨停记录关联的原因文本；只确认来源内展示角色，不推断原因生成算法或与其他来源文本等价。 | — | `verified` |

### `rise_speed` — ambiguous

聚合问题：meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `rise_speed` | rise_speed | 涨速百分比指标；具体计算窗口及与官方协议槽位的对应关系未确认（AxData TDX 快照模型语义，不证明当前项目采集路径） | % | `verified` |
| TDX-eltdx(适配层) · `rise_speed` | rise_speed | 涨速指标 | — | `verified` |

### `seal_amount` — ambiguous

聚合问题：canonical_differs；meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX-eltdx(适配层) · `seal_amount` | seal_amount | 当前买一档挂单金额；不代表涨停总封单金额 | 元 | `verified` |
| 开盘啦(kpl_limit_up_detail) · `seal_amount` | kpl_limit_up_seal_amount | KPL DailyLimitPerformance 个股涨停明细中的封单金额；单位为人民币元。该历史接口的具体采样时点和封单统计口径未公开。 | 元 | `verified` |
| 开盘红 · `seal_amount` | seal_amount | 开盘红 KPH HisDaBanList 涨停记录的封单金额，单位元。与同股同日通达信封单额高度接近；具体计算时点和残差原因未确认。 | 元 | `verified` |

### `seal_money` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 同花顺-fuyao · `seal_money` | seal_money | 当前封单额，单位元。 | 元 | `verified` |
| 开盘红 · `seal_money` | — | — | — | `unverified` |

### `speed` — ambiguous

聚合问题：canonical_differs；meaning_differs；source_statuses_differ；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2ex · `speed` | speed | 涨速；项目适配器输出键，对应 Eastmoney Push2EX 响应字段 zs。 | % | `verified` |
| 市场源(market_sources) · `speed` | kpl_sector_speed | 开盘啦精选板块 Type=1 的涨速字段；接口逆向文档将同一响应 row[4] 标为该标签，本项目适配器将此槽位映射至 speed。具体统计窗口、计算公式、单位及刷新时点未确认。 | — | `verified` |
| 开盘啦(kpl_w8) · `speed` | speed | 涨速 | — | `unverified` |

### `stock_count` — ambiguous

聚合问题：canonical_differs；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 同花顺-fuyao · `stock_count` | dragon_tiger.stock_count | 龙虎榜记录涉及的去重股票数量。 | 只 | `verified` |
| 开盘红(Levistock适配) · `stock_count` | stock_count | — | — | `unverified` |

### `stock_name` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 同花顺-fuyao · `stock_name` | stock_name | 个股异动分析记录关联的股票名称。 | — | `verified` |
| 开盘啦(kpl) · `stock_name` | — | — | — | `unverified` |

### `themes` — ambiguous

聚合问题：meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 开盘红 · `themes` | themes | 开盘红 KPH HisDaBanList 涨停记录关联的题材/概念标签文本；不推断标签覆盖、排序或更新规则。 | — | `verified` |
| 开盘红(Levistock适配) · `themes` | themes | 开盘红 KPH HisLimitResumption 涨停记录关联的题材/概念标签文本；只确认标签角色，不推断概念库、更新时间、排序或成员覆盖规则。 | — | `verified` |

### `time` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX-eltdx(适配层) · `time` | time | 日K时间戳；按上海时区记录，本批样本时间为15:00 | ISO 8601 日期时间（Asia/Shanghai） | `verified` |
| 东财-热榜(em_hot) · `time` | time | 分钟时间点 | — | `verified` |
| 市场源(market_sources) · `time` | time | 时间 | — | `verified` |
| 财联社(cls) · `time` | cls_telegraph_publish_time | 财联社电报页面展示的发布时间。采集器将 CLS roll_data[].ctime（Unix 秒）格式化为 YYYY-MM-DD HH:MM:SS。当前主机按东八区输出。正文事件时间和采集开始时间另行记录。时间文本不代表采集目录目标数据日。 | 东八区本地日期时间文本（YYYY-MM-DD HH:MM:SS） | `verified` |

### `title` — ambiguous

聚合问题：canonical_differs；meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX-eltdx(适配层) · `title` | eltdx_f10_news_announcement_title | ELTDX v3.3.2 F10 新闻和公告记录的标题文本；公告字段表明确将 title 定义为标题，新闻记录字段表亦包含该路径。 | — | `verified` |
| reports · `title` | title | 研报标题 | — | `verified` |
| 巨潮(cninfo) · `title` | announcement_title | 巨潮公告标题文本；项目清理上游标题中的 HTML 标签后输出。 | — | `verified` |
| 财联社(cls) · `title` | title / brief | 标题 / 摘要 | — | `verified` |

### `total_shares` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `total_shares` | total_shares | 总股本；由 zong_gu_ben_raw_float（万股）乘 10000 得到 | 股 | `verified` |
| 开盘啦(kpl) · `total_shares` | — | — | — | `unverified` |

### `total_value` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 东财-push2ex · `total_value` | push2ex.total_market_value | A股总市值；按总股本乘该涨停/跌停/炸板池记录的A股现价计算，输出单位元。 | 元 | `verified` |
| 市场源(market_sources) · `total_value` | kpl_sector_total_value | 开盘啦精选板块 Type=1 的总市值字段；接口逆向文档将同一响应 row[13] 标为该标签，本项目适配器将此槽位映射至 total_value。成分范围、汇总算法、单位及来源数据日期未确认。 | — | `verified` |

### `trade_date` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX-eltdx(适配层) · `trade_date` | trade_date | 连板天梯及题材强度结果对应的目标交易日；由 ShortlineIndicatorTable.target_trade_date 派生，题材强度 Helper 继承该日期 | 日期 | `verified` |
| 同花顺-fuyao · `trade_date` | dragon_tiger.trade_date | 接口实际查询并返回的 A 股交易日；优先作为该龙虎榜响应自身的业务日期。 | 交易日 | `verified` |

### `turnover` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| FTShare REST · `turnover` | turnover | 成交额 | 元 | `verified` |
| 开盘红 · `turnover` | amount | 开盘红 KPH HisDaBanList 单只证券当日成交额，单位人民币元。与同日通达信成交额高度接近；残差原因未确认，不表示来源可替代。 | 元 | `verified` |
| 新浪(扩展API) · `turnover` | turnover | 换手率原始值（万分比；换算为百分数时原值除以100） | 万分比 | `verified` |

### `turnover_rate` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| FTShare REST · `turnover_rate` | turnover_rate | 换手率 | — | `verified` |
| 东财-push2ex · `turnover_rate` | limit_pool_turnover_rate | 东财涨停股池个股当日换手率；官方页面值以百分比显示。本裁决只确认该来源路径对应官方涨停池“换手率”列，不推断自由流通或其他计算口径。 | % | `verified` |
| 东财-热榜(em_hot) · `turnover_rate` | turnover_rate | 换手率% | — | `verified` |
| 开盘红 · `turnover_rate` | kph_limit_up_turnover_rate_pct | 开盘红 KPH HisDaBanList 涨停记录的换手率，数值单位为百分比。结合该记录市值与收盘价推算成交量与公开数据接近；具体分母和统计细节未确认。 | % | `verified` |

### `type` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 巨潮(cninfo) · `type` | announcement_type_name | 巨潮公告类型名称字段，对应官方公告响应 announcements[].announcementTypeName。上游为 null 时项目输出空字符串；不代表 announcementType 编码字段。 | — | `verified` |
| 新浪(研报列表) · `type` | sina_research_report_category | 新浪研报列表中“报告类型”列的分类文本。 | 分类文本 | `verified` |

### `updated_date` — ambiguous

聚合问题：meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `updated_date` | updated_date | 财报更新日期 | YYYYMMDD | `verified` |
| TDX-eltdx(适配层) · `updated_date` | updated_date | 财务数据更新日期 | 日期字符串（样本格式 YYYY-MM-DD） | `verified` |

### `vol` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `vol` | vol | 行情快照累计成交量（总成交量） | 手 | `verified` |
| 开盘啦(kpl) · `vol` | — | — | — | `unverified` |

### `vol_ratio` — ambiguous

聚合问题：canonical_differs；meaning_differs；unit_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 市场源(market_sources) · `vol_ratio` | kpl_sector_volume_ratio | 开盘啦精选板块榜单的板块量比值。精确接口为 RealRankingInfo / ZhiShuRanking / ZSType=7，项目适配器将响应 row[9] 映射至 vol_ratio。具体计算公式、参照时段、板块聚合方式和来源数据日期未确认。 | 比值（无量纲；公式未公开） | `verified` |
| 开盘啦(kpl_w8) · `vol_ratio` | vol_ratio | 该请求数据日的盘后量比，无量纲；合格样本符合当日成交量÷前五个交易日平均日成交量，未证明盘中折算。 | — | `verified` |

### `volume` — ambiguous

聚合问题：meaning_differs；unit_incomplete；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| FTShare REST · `volume` | volume | 成交量 | 股 | `verified` |
| TDX(双命名源) · `volume` | volume | 成交量，按 AxData TDX 快照模型的源端行情口径返回；不表示当前项目采集路径 | — | `verified` |

### `zong_zi_chan_raw_float` — ambiguous

聚合问题：meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| TDX(双命名源) · `zong_zi_chan_raw_float` | zong_zi_chan_raw_float | 总资产原始值 | 千元 | `verified` |
| TDX-eltdx(适配层) · `zong_zi_chan_raw_float` | zong_zi_chan_raw_float | 总资产原始值；样本对应季报资产总计 | 千元 | `verified` |

### `zt` — ambiguous

聚合问题：canonical_differs；meaning_differs；聚合状态：`conflict`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| 市场源(market_sources) · `zt` | kpl_rise_fall_limit_up_stock_count | KPL RiseFallAnalysis 的市场当日涨停股票数；精确响应路径为 kpl_broken_ratio.__raw_response__.info[0][0]。与同批 MoodNumCount 计数及项目涨停明细行数 24/24 相同。 | 只 | `verified` |
| 开盘红(Levistock适配) · `zt` | kph_market_limit_up_stock_count | 开盘红 KPH market_emotion_kph 返回的涨停股票总数。保留样本满足 zt = sjzt + stzt；具体证券全集和涨停判定口径未公开。 | 只 | `verified` |

### `zt_seal_amount_1d` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat2 · `zt_seal_amount_1d` | [6] | 前一交易日涨跌停封单额；涨停为正、跌停为负。 | 万元 | `verified` |
| 同花顺-fuyao · `zt_seal_amount_1d` | — | — | — | `unverified` |

### `zt_seal_amount_2d` — incomplete

聚合问题：canonical_incomplete；meaning_incomplete；source_statuses_differ；unit_incomplete；聚合状态：`unverified`。

| 来源身份 | 规范名 | 含义 | 单位 | 逐源状态 |
|:--|:--|:--|:--|:--|
| ZHB-tdxstat2 · `zt_seal_amount_2d` | [8] | 前第二交易日涨跌停封单额；涨停为正、跌停为负。 | 万元 | `verified` |
| 同花顺-fuyao · `zt_seal_amount_2d` | — | — | — | `unverified` |

## 疑似合并文本（启发式候选）

下列规范名或含义包含 `/`、`+`、`、`、分号、`或` 或 `兼`。分隔符可能只是正常描述格式，需结合原始路径和证据判断。

| 来源身份 | 完整 code path | 规范名 | 含义 | 状态 |
|:--|:--|:--|:--|:--|
| AxData | `data.auction_prev_volume_ratio` | data.auction_prev_volume_ratio | 今日开盘成交量 / 昨开盘成交量 | `verified` |
| AxData | `data.exchange` | data.exchange | AxData 交易所代码（SSE / SZSE / BSE） | `verified` |
| AxData | `data.free_float_shares` | data.free_float_shares | 流通股本 Z / 自由流通股本口径 | `verified` |
| AxData | `data.open_prev_amount_ratio` | data.open_prev_amount_ratio | 开盘金额 / 昨成交额 × 100 | `verified` |
| AxData | `data.open_prev_seal_ratio` | data.open_prev_seal_ratio | 开盘金额 / 昨封单额 × 100 | `verified` |
| AxData | `data.open_turnover_z` | data.open_turnover_z | 开盘成交量 / 流通股本 Z 口径 | `verified` |
| AxData | `data.open_volume_hand` | data.open_volume_hand | 按开盘金额 / 开盘价 / 100 估算的开盘成交量 | `verified` |
| AxData | `data.open_volume_ratio` | data.open_volume_ratio | 开盘成交量 / 近 5 个完整交易日平均每分钟成交量 | `verified` |
| AxData | `data.prev_seal_amount` | data.prev_seal_amount | 昨封单额；负值通常表示昨日收盘跌停封单 | `verified` |
| AxData | `data.seal_prev_ratio` | data.seal_prev_ratio | 当前封单额 / 昨封单额 | `verified` |
| AxData | `data.seal_to_amount_ratio` | data.seal_to_amount_ratio | 封单额 / 当前成交额 | `verified` |
| AxData | `data.seal_to_float_ratio` | data.seal_to_float_ratio | 封单额 / 流通市值 Z × 100 | `verified` |
| AxData | `data.stats_date` | data.stats_date | 历史统计分母日期，来自 tdxstat / tdxstat2 | `verified` |
| FTShare REST | `change_rate` | change_rate | 日涨跌幅；0.03 表示 3% | `verified` |
| FTShare REST | `close` | close | 收盘价/最新价 | `verified` |
| FTShare REST | `symbol_id` | symbol_id | FTShare A股行情列表返回中的六位证券代码字符串；与同一记录 symbol 去除交易所后缀后的数字部分相同。结论限于该接口及已观察 A 股样本，不推定为跨接口通用证券 ID。 | `verified` |
| TDX(双命名源) | `ErrorId` | ErrorId | get_stock_info 官方样例响应中的 ErrorId 键；示例值为 0，完整错误码表及成功/失败映射未说明 | `verified` |
| TDX(双命名源) | `Inside` | Inside | 内盘；板块指数时表示跌停家数 | `verified` |
| TDX(双命名源) | `IsT0Fund` | IsT0Fund | 是否是 T+0 基金 | `verified` |
| TDX(双命名源) | `JZC` | JZC | 净资产/股东权益 | `verified` |
| TDX(双命名源) | `More_YJL` | More_YJL | ETF/LOF 溢价率 | `verified` |
| TDX(双命名源) | `Outside` | Outside | 外盘；板块指数时表示涨停家数 | `verified` |
| TDX(双命名源) | `ShapeValue` | ShapeValue | 短期形态+中期形态+长期形态编号 | `verified` |
| TDX(双命名源) | `Yield` | Yield | 应计利息(债券)/占款天数(回购) | `verified` |
| TDX(双命名源) | `amount_wan` | amount_wan | TDX 行情快照成交金额；由原始 amount 以元计值除以 10000 得到，输出单位为万元。 | `verified` |
| TDX(双命名源) | `average_price` | average_price | 均价；源端有值时返回（AxData TDX 实时快照模型语义；不表示当前项目采集路径） | `verified` |
| TDX(双命名源) | `b_vol` | b_vol | 外盘成交量（主动买入侧）；板块指数时表示涨停家数。 | `verified` |
| TDX(双命名源) | `baoliu2` | report_period_end_month | 财务记录对应的报告期末月份；本轮实测 6 对应 2026-06-30、9 对应 2026-09-30，其他月份和年份未验证 | `verified` |
| TDX(双命名源) | `category_name` | category_name | ELTDX CapitalChangeRecord 中 XDXR 事件类别的可读名称；与 category_raw/category 类别编号区分。具体类别码表不在本次确认范围内。 | `verified` |
| TDX(双命名源) | `change_amt` | change_amt | TDX 行情快照涨跌额，即最新价减昨收价；价格单位为元/股。 | `verified` |
| TDX(双命名源) | `circulating_shares` | circulating_shares | 流通股本；由 liu_tong_gu_ben_raw_float（万股）乘 10000 得到 | `verified` |
| TDX(双命名源) | `date` | event_date | TDX XDXR（0x000f）权息/股本变迁事件日期；不是采集日期。现有契约未进一步区分公告日、股权登记日或除权除息日。 | `verified` |
| TDX(双命名源) | `dividend_history.bonus_ratio` | rights_issue_ratio | 配股股数与原股数之比；旧兼容键名 bonus_ratio 实际映射到 peigu，不是送股比例。 | `verified` |
| TDX(双命名源) | `dividend_history.bonus_rmb` | cash_dividend_per_share | 现金派息金额；项目适配器已按每股归一。 | `verified` |
| TDX(双命名源) | `dividend_history.date` | dividend_event_date | TDX XDXR 权息/股本变迁事件日期；现有契约未进一步限定公告日、登记日或除权除息日。 | `verified` |
| TDX(双命名源) | `dividend_history.transfer_ratio` | stock_bonus_transfer_ratio | 每股对应的送转股数；上游键 songzhuangu，不缩窄为单独转增。 | `verified` |
| TDX(双命名源) | `eps` | eps_raw | 每股收益原始值（上游契约及现有可区分样本未确认基本/稀释子口径、报告期选择规则或小数精度/舍入规则） | `verified` |
| TDX(双命名源) | `get_gpjy_value.<GPxx>[].Date` | get_gpjy_value.<GPxx>[].Date | 个股交易/事件指标序列记录日期 | `verified` |
| TDX(双命名源) | `get_market_data.Date` | get_market_data.Date | K线记录日期；具体粒度由 period 指定 | `verified` |
| TDX(双命名源) | `gudongrenshu` | gudongrenshu | 股东户数；样本对应发行人报告期末普通股股东总数，按来源计数口径记录。 | `verified` |
| TDX(双命名源) | `inside_volume` | inside_volume | 内盘量（指数场景为跌停家数；AxData TDX 快照模型路径，官方概念为 Inside） | `verified` |
| TDX(双命名源) | `ipodate` | ipodate | ipo_date 的无下划线兼容别名，表示证券上市日期；不是报告或采集日期。 | `verified` |
| TDX(双命名源) | `jing_zichan` | jingzichan | 净资产 / 股东权益 | `verified` |
| TDX(双命名源) | `jingzichan` | jingzichan | 净资产 / 股东权益 | `verified` |
| TDX(双命名源) | `last_price` | last_price | 最新价或最新值（AxData TDX 实时快照模型语义；不表示当前项目采集路径） | `verified` |
| TDX(双命名源) | `net_profit_yuan` | net_profit_yuan | 净利润金额；由 jing_li_run_raw_float（千元）乘 1000 得到 | `verified` |
| TDX(双命名源) | `outside_volume` | outside_volume | 外盘量（指数场景为涨停家数；AxData TDX 快照模型路径，官方概念为 Outside） | `verified` |
| TDX(双命名源) | `pre_close` | pre_close | 前收盘价或上一期值（AxData TDX 实时快照模型语义；不表示当前项目采集路径） | `verified` |
| TDX(双命名源) | `reserve2` | report_period_end_month | 财务记录对应的报告期末月份；本轮实测 6 对应 2026-06-30、9 对应 2026-09-30，其他月份和年份未验证 | `verified` |
| TDX(双命名源) | `rise_speed` | rise_speed | 涨速百分比指标；具体计算窗口及与官方协议槽位的对应关系未确认（AxData TDX 快照模型语义，不证明当前项目采集路径） | `verified` |
| TDX(双命名源) | `s_vol` | s_vol | 内盘成交量（主动卖出侧）；板块指数时表示跌停家数。 | `verified` |
| TDX(双命名源) | `total_assets_yuan` | total_assets_yuan | 总资产金额；由 zong_zi_chan_raw_float（千元）乘 1000 得到 | `verified` |
| TDX(双命名源) | `total_shares` | total_shares | 总股本；由 zong_gu_ben_raw_float（万股）乘 10000 得到 | `verified` |
| TDX(双命名源) | `trading_status` | trading_status | 行情记录交易状态标志（0x8020 表示停牌；其他值表示正常交易或集合竞价） | `verified` |
| TDX(双命名源) | `unknown_2` | unknown_2 | 个股行情快照中的舍入残差（约为 0）；指数行情快照中的集合竞价成交金额/100 | `verified` |
| TDX(双命名源) | `unknown_3` | unknown_3 | 个股集合竞价成交金额原始解码值（金额/100）；指数场景为负值或无意义 | `verified` |
| TDX(双命名源) | `updateddate` | updateddate | updated_date 的无下划线兼容别名，表示该证券财务记录的更新日期；不等同报告期末、公告披露日、采集日或来源级数据日期。 | `verified` |
| TDX(双命名源) | `volume` | volume | 成交量，按 AxData TDX 快照模型的源端行情口径返回；不表示当前项目采集路径 | `verified` |
| TDX(双命名源) | `vzangsu` | vzangsu | 量涨速（官方未说明单位、计算窗口和算法） | `verified` |
| TDX(双命名源) | `zhuying_lirun` | zhuyinglirun | 营业成本；当前实证范围为非金融发行人合并利润表 2026 年第三季度年初至报告期末值。 | `verified` |
| TDX(双命名源) | `zhuying_shouru` | zhuyingshouru | 主营收入槽位；样本对应合并利润表“营业收入”行，不对应“营业总收入”合计。 | `verified` |
| TDX(双命名源) | `zhuyinglirun` | zhuyinglirun | 营业成本；当前实证范围为非金融发行人合并利润表 2026 年第三季度年初至报告期末值。 | `verified` |
| TDX(双命名源) | `zhuyinglyrun` | zhuyinglyrun | 财务输出值对应发行人合并利润表“营业成本”；当前官方报告核验样本为 2026 年第三季度年初至报告期末值。 | `verified` |
| TDX(双命名源) | `zhuyingshouru` | zhuyingshouru | 主营收入槽位；样本对应合并利润表“营业收入”行，不对应“营业总收入”合计。 | `verified` |
| TDX(双命名源) | `zongxianjinliu` | zongxianjinliu | 经营、投资、筹资活动产生的现金流量净额之和；不含汇率变动对现金及现金等价物的影响。 | `verified` |
| TDX-eltdx(适配层) | `ColName` | eltdx_f10_raw_column_names | ELTDX v3.3.2 F10 ResultSet 原始响应中的列名数组；数组元素为表格字段名，客户端据此生成 columns。 | `verified` |
| TDX-eltdx(适配层) | `Content` | eltdx_f10_raw_result_rows | ELTDX v3.3.2 F10 ResultSet 原始响应的行数据数组；每个元素对应一行表格内容，不表示新闻正文。 | `verified` |
| TDX-eltdx(适配层) | `ErrorCode` | eltdx_f10_raw_error_code | ELTDX v3.3.2 F10 原始响应中的服务端错误码；客户端将其解析为 error_code，0 或缺省对应成功状态。 | `verified` |
| TDX-eltdx(适配层) | `ResultSetKey` | eltdx_f10_result_set_raw_key | ELTDX v3.3.2 F10 原始结果表的标识键；客户端映射到 F10ResultSet.key，缺失时生成 table0、table1 等本地键。 | `verified` |
| TDX-eltdx(适配层) | `TradeTick.volume` | trade_tick_volume | ELTDX TradeTick 模型中的原始数量属性；真实成交记录中表示成交量，竞价快照记录中不赋予竞价成交量语义。当前项目采集器未采集 TradeTick。 | `verified` |
| TDX-eltdx(适配层) | `action` | eltdx_f10_cache_list_request_action | ELTDX v3.3.2 新闻/公告/路演缓存列表请求体中的操作字段；文档示例值为 get，不代表新闻事件动作或业务状态。 | `verified` |
| TDX-eltdx(适配层) | `active1` | active1 | 分类行情记录中的活跃序号（原样保留；具体取值规则未公开） | `verified` |
| TDX-eltdx(适配层) | `active2` | active2 | 分类行情记录中的状态序号（原样保留；具体取值规则未公开） | `verified` |
| TDX-eltdx(适配层) | `adjust_mode` | adjust_mode | SDK 规范化的K线复权模式：none（不复权）、qfq（前复权）、hfq（后复权）、fixed_qfq（定点前复权）、fixed_hfq（定点后复权）。 | `verified` |
| TDX-eltdx(适配层) | `adjust_mode_raw` | adjust_mode_raw | K线复权模式的底层编号：0 不复权、1 前复权、2 后复权、3 定点前复权、4 定点后复权。 | `verified` |
| TDX-eltdx(适配层) | `after_outer_raw` | after_outer_raw | 0x054b CategoryQuoteRecord 中 outer_disc 之后的保留协议原始整数；上游未公开其业务含义。 | `verified` |
| TDX-eltdx(适配层) | `amount` | amount | 实时行情快照截至该时点的累计成交额；收盘样本与同一数据日 K 线成交额一致。 | `verified` |
| TDX-eltdx(适配层) | `amount_raw` | amount_raw | 分类行情成交额的 compact-float 原始编码；不同于解析后的 amount，原始值不直接表示元金额 | `verified` |
| TDX-eltdx(适配层) | `anchor_date` | anchor_date | 定点复权使用的锚定日期；仅 fixed_qfq 或 fixed_hfq 模式需要。 | `verified` |
| TDX-eltdx(适配层) | `anchor_date_raw` | anchor_date_raw | 定点复权日期的底层原始值；0 表示未使用。官方字段手册未说明非零值的具体编码格式。 | `verified` |
| TDX-eltdx(适配层) | `auction_matched_volume` | auction_matched_volume | 成交明细模型中的竞价匹配量占位字段，固定为 None；实际竞价匹配量由 auctions.series 的 AuctionPoint.matched_volume 提供 | `verified` |
| TDX-eltdx(适配层) | `auction_unmatched_signed_volume` | auction_unmatched_signed_volume | 成交明细模型中的带符号竞价未匹配量占位字段，固定为 None；实际未匹配量由 auctions.series 返回 | `verified` |
| TDX-eltdx(适配层) | `bao_liu_2_raw_float` | bao_liu_2_raw_float | 上游保留字段 2；未公开业务语义 | `verified` |
| TDX-eltdx(适配层) | `bin` | eltdx_f10_cache_list_request_bin | ELTDX v3.3.2 新闻、公告和路演缓存列表请求体中的 bin 参数；固定版文档示例值为字符串“1”，文档和客户端未定义该参数的后端功能含义。 | `verified` |
| TDX-eltdx(适配层) | `chang_qi_fu_zhai_raw_float` | chang_qi_fu_zhai_raw_float | 少数股东权益原始值（合并资产负债表口径；最近一期财务数据） | `verified` |
| TDX-eltdx(适配层) | `columns` | eltdx_f10_result_set_columns | ELTDX v3.3.2 F10ResultSet 中的原生列名序列；通常由服务端 ColName 解析得到，供行值定位。 | `verified` |
| TDX-eltdx(适配层) | `depth` | depth | 盘口强弱 / 盘口深度口径指标 | `verified` |
| TDX-eltdx(适配层) | `eltdx_opening_rush` | eltdx_opening_rush | 通达信实时行情中的开盘抢筹幅度；经 ELTDX opening_rush 字段投影，单位为百分比；具体算法及正负值业务解释未公开 | `verified` |
| TDX-eltdx(适配层) | `eltdx_seal_amount` | eltdx_seal_amount | 当前买一金额；仅已封板时解释为涨停封单额 | `verified` |
| TDX-eltdx(适配层) | `eltdx_seal_to_float_ratio` | eltdx_seal_to_float_ratio | 当前买一金额占自由流通市值Z比；仅已封板时解释为封板强度 | `verified` |
| TDX-eltdx(适配层) | `eps_raw` | eps_raw | 每股收益原始值；样本对应最近已披露报告期的年初至报告期末累计值，接口未区分基本与稀释口径 | `verified` |
| TDX-eltdx(适配层) | `error_code` | eltdx_f10_response_error_code | ELTDX v3.3.2 F10Response 中解析后的服务端 ErrorCode；类型为整数或 None，0 或 None 表示客户端判定成功。 | `verified` |
| TDX-eltdx(适配层) | `event_kind` | event_kind | 成交记录事件分类标签：trade、auction_snapshot 或 opening_match | `verified` |
| TDX-eltdx(适配层) | `extra_meta_raw` | extra_meta_raw | 0x054b CategoryQuoteRecord 中长度为 24 字节的扩展原始字节；内部子字段定义未公开。 | `verified` |
| TDX-eltdx(适配层) | `extra_pair_raw` | extra_pair_raw | 0x054b CategoryQuoteRecord 中长度为 10 字节的附加字段组原始字节；内部子字段定义未公开。 | `verified` |
| TDX-eltdx(适配层) | `finance_batch[].zhu_ying_li_run_raw_float` | finance_batch[].zhu_ying_li_run_raw_float | 营业成本原始值（保留样本对应报告营业成本；上游标签“主营利润”冲突） | `verified` |
| TDX-eltdx(适配层) | `finance_batch[].zong_xian_jin_liu_raw_float` | finance_batch[].zong_xian_jin_liu_raw_float | 总现金流（经营、投资、筹资活动净额之和，不含汇率影响） | `verified` |
| TDX-eltdx(适配层) | `finance_info_raw` | finance_info_raw | 0x0010 财务基础信息记录的原始主体；解码后为 136 字节，JSON 中以十六进制字符串保存 | `verified` |
| TDX-eltdx(适配层) | `gu_dong_ren_shu_raw_float` | gu_dong_ren_shu_raw_float | 股东人数（按股东账户计；具体有效报告期以来源记录为准） | `verified` |
| TDX-eltdx(适配层) | `guo_jia_gu_raw_float` | guo_jia_gu_raw_float | 国家股原始值（与发起人法人股、法人股为不同股本分类） | `verified` |
| TDX-eltdx(适配层) | `hitCache` | eltdx_f10_mg_hk_page2_cache_marker | ELTDX v3.3.2 仅对美股、港股 F10 使用的 page2 网关响应缓存标记；固定版客户端注释说明该网关提供服务端二级缓存，并记录响应键 HitCache/hitCache:true。此结论不扩展到 A 股 static 网关。 | `verified` |
| TDX-eltdx(适配层) | `index` | index | ELTDX v3.3.2 TradeTick 当前返回页内的成交记录序号；与 absolute_index 的服务端全局序号区分。 | `verified` |
| TDX-eltdx(适配层) | `ipo_date_raw` | ipo_date_raw | 上市日期原始整数；YYYYMMDD 编码，不是采集来源数据日 | `verified` |
| TDX-eltdx(适配层) | `issue_date` | eltdx_f10_news_announcement_issue_date | ELTDX v3.3.2 F10 新闻/公告缓存记录的发布日期/发布时间字段；公告表文档标为发布日期。它不是财报报告期，也不据此推定其他业务事件日期。 | `verified` |
| TDX-eltdx(适配层) | `jing_li_run_raw_float` | jing_li_run_raw_float | 归属于上市公司股东的净利润原始值；样本对应报告期累计值 | `verified` |
| TDX-eltdx(适配层) | `last_close_price_milli` | last_close_price_milli | 前一根K线收盘价的千分之一元值；返回序列首条无前收盘字段 | `verified` |
| TDX-eltdx(适配层) | `last_price` | last_price | 最新价 / 现价 | `verified` |
| TDX-eltdx(适配层) | `leader_code` | leader_code | Helper 在目标交易日选出的该题材最高连板成分股完整证券代码；同高度时遵循连板天梯的封单金额降序、完整代码升序顺序。 | `verified` |
| TDX-eltdx(适配层) | `li_run_zong_he_raw_float` | li_run_zong_he_raw_float | 利润总额原始值；样本对应报告期累计值 | `verified` |
| TDX-eltdx(适配层) | `limit_ladder.alignment_status` | limit_ladder.alignment_status | 统计资源日期与目标交易日的对齐状态；v3.3.2 文档列举 same_day、previous_trading_day 等枚举值。 | `verified` |
| TDX-eltdx(适配层) | `limit_ladder.beta_60d` | limit_ladder.beta_60d | 近 60 日 Beta；相对 TDX 统计资源使用的市场基准，具体基准未公开 | `verified` |
| TDX-eltdx(适配层) | `limit_ladder.exchange` | limit_ladder.exchange | 该证券的交易所市场前缀代码；当前留存审计样本见 sh、sz。 | `verified` |
| TDX-eltdx(适配层) | `limit_ladder.float_market_value` | limit_ladder.float_market_value | 普通流通市值；普通流通股本乘当前行情价 | `verified` |
| TDX-eltdx(适配层) | `limit_ladder.float_shares` | limit_ladder.float_shares | 普通流通股本；财务快照口径 | `verified` |
| TDX-eltdx(适配层) | `limit_ladder.free_float_market_value` | limit_ladder.free_float_market_value | 自由流通市值；自由流通股本乘当前行情价 | `verified` |
| TDX-eltdx(适配层) | `limit_ladder.free_float_shares` | limit_ladder.free_float_shares | 自由流通股本；TDX 自由流通口径 | `verified` |
| TDX-eltdx(适配层) | `limit_ladder.ladder_level` | limit_ladder.ladder_level | 当前连续封住涨停的板数；仅 limit_status=sealed 时有值 | `verified` |
| TDX-eltdx(适配层) | `limit_ladder.limit_board_text` | limit_ladder.limit_board_text | 统计窗口天数与窗口内涨停次数构成的“几天几板”文本；统计资源日期为上一交易日且目标交易日封板时，展示会计入目标日 | `verified` |
| TDX-eltdx(适配层) | `limit_ladder.limit_stat_days` | limit_ladder.limit_stat_days | “几天几板”统计所用的窗口长度；ELTDX 从 tdxstat.cfg 直接读取 | `verified` |
| TDX-eltdx(适配层) | `limit_ladder.limit_up_count_in_stat_days` | limit_ladder.limit_up_count_in_stat_days | 涨停统计窗口内记录的涨停次数，是“几天几板”中的板数；ELTDX 从 tdxstat.cfg 直接读取 | `verified` |
| TDX-eltdx(适配层) | `limit_ladder.limit_up_streak_days` | limit_ladder.limit_up_streak_days | 统计文件日期记录的连续涨停天数原值；不自动把目标交易日计入。 | `verified` |
| TDX-eltdx(适配层) | `limit_ladder.open_prev_seal_ratio` | limit_ladder.open_prev_seal_ratio | 目标交易日 09:25 竞价成交金额 / 上一实际交易日统计资源记录的封单金额 × 100；返回百分比并保留分母符号。 | `verified` |
| TDX-eltdx(适配层) | `limit_ladder.open_turnover_z` | limit_ladder.open_turnover_z | 09:25 竞价成交量占自由流通股本 Z 的比例；Z 为自由流通口径 | `verified` |
| TDX-eltdx(适配层) | `limit_ladder.open_volume_ratio` | limit_ladder.open_volume_ratio | 开盘成交量相对最近 5 个完整交易日平均每分钟成交量的倍数；需至少 5 根完整日 K | `verified` |
| TDX-eltdx(适配层) | `limit_ladder.pe_ttm` | limit_ladder.pe_ttm | 滚动市盈率；当前估值相对最近 12 个月利润的倍数 | `verified` |
| TDX-eltdx(适配层) | `limit_ladder.prev2_seal_amount` | limit_ladder.prev2_seal_amount | 目标交易日前第二个实际交易日统计资源记录的涨停封单金额；按交易日对齐 tdxstat2.cfg | `verified` |
| TDX-eltdx(适配层) | `limit_ladder.prev_seal_amount` | limit_ladder.prev_seal_amount | 上一实际交易日统计资源记录的封单金额原值；上游文档称为昨日涨停封单金额。原值可带符号；负值方向语义未由文档解释。 | `verified` |
| TDX-eltdx(适配层) | `limit_ladder.seal_amount` | limit_ladder.seal_amount | 当前买一金额；封板时解释为封单额 | `verified` |
| TDX-eltdx(适配层) | `limit_ladder.seal_prev_ratio` | limit_ladder.seal_prev_ratio | 当前买一金额 / 上一实际交易日统计资源记录的封单金额；以倍数返回并保留分母符号，解读为封单强度时须同时确认当前已封板。 | `verified` |
| TDX-eltdx(适配层) | `limit_ladder.seal_to_amount_ratio` | limit_ladder.seal_to_amount_ratio | 当前买一金额相对当日成交额的倍数；只有已封板时才按封单成交额比解释 | `verified` |
| TDX-eltdx(适配层) | `limit_ladder.seal_to_float_ratio` | limit_ladder.seal_to_float_ratio | 当前买一金额占自由流通市值 Z 的比例；Z 为自由流通口径，只有已封板时才按封流比解释 | `verified` |
| TDX-eltdx(适配层) | `limit_ladder.year_limit_up_days` | limit_ladder.year_limit_up_days | 截至统计文件日期记录的当年累计涨停天数；统计文件日期落后目标日时不包含目标日新增结果 | `verified` |
| TDX-eltdx(适配层) | `limit_or_count_raw` | limit_or_count_raw | ELTDX v3.3.2 AuctionSeries 客户端返回对象中的数量参数原始值。官方字段表只确认其为数量参数，真实返回样例值为 500；该值是请求参数还是服务端返回数量上限、以及具体单位均未进一步定义。 | `verified` |
| TDX-eltdx(适配层) | `limit_up_count` | limit_up_count | Helper 返回的目标交易日内，本次请求股票池中已封涨停且关联该题材的股票数；不含仅触板股票，也不是全市场计数。 | `verified` |
| TDX-eltdx(适配层) | `locked_amount` | locked_amount | 买一档挂单金额；按 bid1 × bid_vol1 × 100 计算，不等同涨停总封单金额 | `verified` |
| TDX-eltdx(适配层) | `mode_or_selector_raw` | mode_or_selector_raw | ELTDX v3.3.2 AuctionSeries 客户端返回对象中的模式/选择器原始参数。官方字段表仅定义其参数角色，真实返回样例值为 3；具体模式枚举及其业务含义未定义。 | `verified` |
| TDX-eltdx(适配层) | `name` | name | 实时排行行的证券名称；ELTDX RealtimeRank helper 按同一行 full_code 从证券代码表补入，序列化路径为 global_helpers.realtime_rank.rows[].name | `verified` |
| TDX-eltdx(适配层) | `neg_price_raw` | neg_price_raw | 0x054b CategoryQuoteRecord 中的负现价口径原始值。上游只标注其原始字段角色，未给出转换公式；不能将原值直接当作已解出的现价或负现价。 | `verified` |
| TDX-eltdx(适配层) | `open_amount_raw` | open_amount_raw | 分类行情开盘金额原始值；编码转换方式与金额单位未公开 | `verified` |
| TDX-eltdx(适配层) | `open_delta_raw` | open_delta_raw | 日K开盘价相对前一根收盘价的协议差分值；返回序列首条无前收盘基准时以开盘价为基值 | `verified` |
| TDX-eltdx(适配层) | `opening_rush` | opening_rush | 开盘抢筹指标；算法及正负方向口径未公开 | `verified` |
| TDX-eltdx(适配层) | `opening_rush_raw` | opening_rush_raw | 分类行情开盘抢筹指标的原始整数编码；raw/100 为解析后的百分比值；算法和方向含义未公开 | `verified` |
| TDX-eltdx(适配层) | `order_count` | order_count | 成交明细中的原始笔数字段；集合竞价快照不赋予其未匹配量含义 | `verified` |
| TDX-eltdx(适配层) | `period_name` | period_name | ELTDX SDK 规范化后的K线周期名称，例如 day、1m。 | `verified` |
| TDX-eltdx(适配层) | `period_param_raw` | period_param_raw | K线周期的底层参数；固定周期通常为 1，扩展周期中的 N 表示 N 分钟、N 日或 N 秒。 | `verified` |
| TDX-eltdx(适配层) | `period_raw` | period_raw | K线周期的底层类型编号；需与 period_param_raw 配对解释，例如 4/1 表示日K、8/N 表示 N 分钟扩展周期。 | `verified` |
| TDX-eltdx(适配层) | `points` | points | ELTDX v3.3.2 AuctionSeries 中按响应顺序保存的集合竞价过程点列表，每项为 AuctionPoint；其中即使出现 09:25 时点，也表示竞价过程快照，不等于 09:25 正式开盘撮合。 | `verified` |
| TDX-eltdx(适配层) | `price` | price | 实时行情快照最新价；收盘阶段与该数据日收盘价一致。 | `verified` |
| TDX-eltdx(适配层) | `price_acc_raw` | price_acc_raw | ELTDX v3.3.2 TradeTick 单条成交记录的价格原始编码。仅对沪市 110/113/118、深市 123/127/128 可转债，按千分之一元编码，解码价为 price_acc_raw / 1000，且 price_milli 与原值相同；不将该换算外推到其他证券品种。 | `verified` |
| TDX-eltdx(适配层) | `price_milli` | price_milli | ELTDX v3.3.2 TradeTick 成交价格的千分值；通常 price = price_milli / 1000。 | `verified` |
| TDX-eltdx(适配层) | `qsid` | eltdx_f10_cache_list_request_qsid | ELTDX v3.3.2 新闻、公告和路演缓存列表请求体中的 qsid 参数；客户端默认值为 tdx，文档未解释该参数的后端语义。 | `verified` |
| TDX-eltdx(适配层) | `rank` | rank | 实时排行行或题材强度排行行在各自结果序列中的 1 起始名次 | `verified` |
| TDX-eltdx(适配层) | `realtime_rank.rows[].raw.tail_raw` | realtime_rank.rows[].raw.tail_raw | 0x054b CategoryQuoteRecord 的扩展原始字段；固定版上游仅说明其为扩展原始内容，未公开业务含义或解码方式。 | `verified` |
| TDX-eltdx(适配层) | `rec_id` | eltdx_f10_news_record_id | ELTDX v3.3.2 F10 新闻/公告缓存记录的记录标识符；不据此声称其跨 Entry 全局唯一。 | `verified` |
| TDX-eltdx(适配层) | `redistime` | eltdx_f10_news_distribution_time | ELTDX v3.3.2 F10 新闻/公告缓存记录的入库/分发时间；示例为时间字符串，且与 issue_date 分列。 | `verified` |
| TDX-eltdx(适配层) | `request_count` | request_count | K线请求条数元数据；单页结果记录请求条数，自动分页合并结果将其更新为合并后的K线总条数。 | `verified` |
| TDX-eltdx(适配层) | `reserved_zero` | reserved_zero | ELTDX v3.3.2 TradeTick 成交记录的协议尾部字段，可能为 None；固定版文档未说明其是否恒为零或具有何种独立业务含义。 | `verified` |
| TDX-eltdx(适配层) | `rise_speed_raw` | rise_speed_raw | 分类行情涨速指标的原始整数编码；raw/100 为同记录解析值；计算窗口和解析值单位未公开 | `verified` |
| TDX-eltdx(适配层) | `row_cells` | eltdx_f10_result_set_row_cells | ELTDX v3.3.2 F10ResultSet 的逐行单元格序列；每个单元格保留列名、原始值和列位置，以处理重复列名。 | `verified` |
| TDX-eltdx(适配层) | `seal_amount` | seal_amount | 当前买一档挂单金额；不代表涨停总封单金额 | `verified` |
| TDX-eltdx(适配层) | `server_time_raw` | server_time_raw | 分类行情记录的服务器行情时间原始值；编码格式、时区和日期口径未公开 | `verified` |
| TDX-eltdx(适配层) | `short_turnover_raw` | short_turnover_raw | 分类行情短周期换手指标的原始整数编码；raw/100 为同记录解析值；短周期定义、计算窗口、分母和解析值单位未公开 | `verified` |
| TDX-eltdx(适配层) | `shortline.beta_60d` | shortline.beta_60d | 近 60 日 Beta；相对 TDX 统计资源使用的市场基准，具体基准未公开 | `verified` |
| TDX-eltdx(适配层) | `shortline.ladder_level` | shortline.ladder_level | 当前连续封住涨停的板数；仅 limit_status=sealed 时有值 | `verified` |
| TDX-eltdx(适配层) | `shortline.limit_board_text` | shortline.limit_board_text | 统计窗口天数与窗口内涨停次数构成的“几天几板”文本；统计资源日期为上一交易日且目标交易日封板时，展示会计入目标日 | `verified` |
| TDX-eltdx(适配层) | `shortline.open_prev_seal_ratio` | shortline.open_prev_seal_ratio | 开盘额/昨封单额比 | `verified` |
| TDX-eltdx(适配层) | `shortline.open_turnover_z` | shortline.open_turnover_z | 09:25 竞价成交量占自由流通股本 Z 的比例；Z 为自由流通口径 | `verified` |
| TDX-eltdx(适配层) | `shortline.open_volume_ratio` | shortline.open_volume_ratio | 开盘成交量相对最近 5 个完整交易日平均每分钟成交量的倍数；需至少 5 根完整日 K | `verified` |
| TDX-eltdx(适配层) | `shortline.pe_ttm` | shortline.pe_ttm | 滚动市盈率；当前估值相对最近 12 个月利润的倍数 | `verified` |
| TDX-eltdx(适配层) | `shortline.prev2_seal_amount` | shortline.prev2_seal_amount | 目标交易日前第二个实际交易日统计资源记录的涨停封单金额；按交易日对齐 tdxstat2.cfg | `verified` |
| TDX-eltdx(适配层) | `shortline.seal_prev_ratio` | shortline.seal_prev_ratio | 封单/前封单比 | `verified` |
| TDX-eltdx(适配层) | `shortline.seal_to_amount_ratio` | shortline.seal_to_amount_ratio | 当前买一金额相对当日成交额的倍数；只有已封板时才按封单成交额比解释 | `verified` |
| TDX-eltdx(适配层) | `shortline.seal_to_float_ratio` | shortline.seal_to_float_ratio | 当前买一金额占自由流通市值 Z 的比例；Z 为自由流通口径，只有已封板时才按封流比解释 | `verified` |
| TDX-eltdx(适配层) | `shortline.year_limit_up_days` | shortline.year_limit_up_days | 截至统计文件日期记录的当年累计涨停天数；统计文件日期落后目标日时不包含目标日新增结果 | `verified` |
| TDX-eltdx(适配层) | `shui_hou_li_run_raw_float` | shui_hou_li_run_raw_float | 税后利润原始值；保留样本对应合并利润表的净利润行 | `verified` |
| TDX-eltdx(适配层) | `side` | side | 成交方向或状态标签：buy、sell、neutral 或状态名；完整数值状态码映射未确认 | `verified` |
| TDX-eltdx(适配层) | `source` | eltdx_f10_news_announcement_source_label | ELTDX v3.3.2 F10 新闻和公告记录中的来源标签；公告字段表将 source 定义为来源，样例值“交易所”。 | `verified` |
| TDX-eltdx(适配层) | `start_raw` | start_raw | ELTDX v3.3.2 AuctionSeries 客户端返回对象中的起始参数原始值。官方字段表只确认其为起始参数，真实返回样例值为 0；参数单位、范围及是否表示记录偏移未定义。 | `verified` |
| TDX-eltdx(适配层) | `status_or_sort_raw` | status_or_sort_raw | 0x054b CategoryQuoteRecord 中状态/排序辅助原始码，模型类型为 16 位无符号整数；枚举定义与业务规则未公开。 | `verified` |
| TDX-eltdx(适配层) | `status_raw` | status_raw | 成交明细方向或状态的原始值；具体状态码映射未在本裁决中扩展 | `verified` |
| TDX-eltdx(适配层) | `tableid` | eltdx_f10_news_source_table_id | ELTDX v3.3.2 F10 新闻/公告缓存记录中的来源表标识；保留上游字符串，不扩展解释其内部编码。 | `verified` |
| TDX-eltdx(适配层) | `time` | time | 日K时间戳；按上海时区记录，本批样本时间为15:00 | `verified` |
| TDX-eltdx(适配层) | `time_label` | time_label | ELTDX v3.3.2 TradeTick 的成交时间文本；09:25 正式撮合接口中固定为 09:25。该字段不含来源日期。 | `verified` |
| TDX-eltdx(适配层) | `time_minutes` | time_minutes | ELTDX v3.3.2 TradeTick 的分钟数时间属性，与 time_label 一同描述逐笔记录时间；文档未明确分钟起算基准或 wire 编码。 | `verified` |
| TDX-eltdx(适配层) | `title` | eltdx_f10_news_announcement_title | ELTDX v3.3.2 F10 新闻和公告记录的标题文本；公告字段表明确将 title 定义为标题，新闻记录字段表亦包含该路径。 | `verified` |
| TDX-eltdx(适配层) | `topic_id` | topic_id | 题材 ID；由参与聚合股票的 F10 题材关系提供，可为空；ID 缺失时 Helper 回退到题材名称作为分组键。 | `verified` |
| TDX-eltdx(适配层) | `topic_name` | topic_name | 题材名称；取自参与聚合股票的 F10 题材关系，作为聚合组的可读名称。 | `verified` |
| TDX-eltdx(适配层) | `total_seal_amount` | total_seal_amount | Helper 返回的目标交易日内，本次请求股票池中该题材封板成分股当前买一金额之和；单股金额缺失按 0，聚合值保留 6 位小数。共享题材股票会计入各自题材。 | `verified` |
| TDX-eltdx(适配层) | `tou_zi_shou_yu_raw_float` | tou_zi_shou_yu_raw_float | 投资收益；样本值对应报告期累计金额 | `verified` |
| TDX-eltdx(适配层) | `trade_date` | trade_date | 连板天梯及题材强度结果对应的目标交易日；由 ShortlineIndicatorTable.target_trade_date 派生，题材强度 Helper 继承该日期 | `verified` |
| TDX-eltdx(适配层) | `trade_datetime` | trade_datetime | ELTDX v3.3.2 TradeTick 的成交事件时间。历史 0x0fc6 接口按指定交易日返回成交时间；当日 0x0fc5 原始响应不带日期，因此 TradePage.trading_date 为空，trade_datetime 可为 None。它表示事件时间，不是采集时间，也不能单独代表来源数据日。文档未注明时区。 | `verified` |
| TDX-eltdx(适配层) | `trading_date` | trading_date | ELTDX v3.3.2 AuctionSeries 的历史请求日期元数据；当日请求返回 None。该字段记录请求日期角色，不证明服务器实际返回值对应的来源数据日，也不表示采集运行日期或事件日期。 | `verified` |
| TDX-eltdx(适配层) | `unknown_tail_raw` | unknown_tail_raw | ELTDX v3.3.2 TradeTick 成交记录的协议尾部字段，可能为 None；固定版文档未解释该尾部原始值的具体编码或业务含义。 | `verified` |
| TDX-eltdx(适配层) | `updated_date_raw` | updated_date_raw | 财务数据更新日期原始整数；YYYYMMDD 编码，不是采集来源数据日 | `verified` |
| TDX-eltdx(适配层) | `volume_wire_value` | volume_wire_value | 协议解码后的成交量值；普通A股单位为股，已验证的可转债品种单位为手 | `verified` |
| TDX-eltdx(适配层) | `zhu_ying_li_run_raw_float` | zhu_ying_li_run_raw_float | 营业成本原始值（保留样本对应报告营业成本；上游标签“主营利润”冲突） | `verified` |
| TDX-eltdx(适配层) | `zong_xian_jin_liu_raw_float` | zong_xian_jin_liu_raw_float | 总现金流；样本中对应经营、投资、筹资三类活动净现金流量之和，不含汇率变动影响 | `verified` |
| TDX-eltdx(适配层) | `zong_zi_chan_raw_float` | zong_zi_chan_raw_float | 总资产原始值；样本对应季报资产总计 | `verified` |
| ZHB-tdxstat | `[14]` | [14] | 扣除非经常性损益的归母净利润；三季报证据对应年初至报告期末累计口径。 | `verified` |
| ZHB-tdxstat | `[16]` | [16] | 研发费用；三季报证据对应年初至报告期末利润表累计金额，不等于全部研发投入。 | `verified` |
| ZHB-tdxstat | `[22]` | [22] | 形态/板块代码 ShapeValue | `verified` |
| ZHB-tdxstat | `[24]` | [24] | 合并资产负债表口径：已核非银行样本为货币资金；已核银行样本为现金及存放中央银行款项与存放同业款项之和（非现金及现金等价物）。 | `verified` |
| ZHB-tdxstat | `[31]` | [31] | “几天几板”统计中的天数（通达信 LastStartZT，官方接口说明为“几天”；精确窗口边界未公开） | `verified` |
| ZHB-tdxstat | `[32]` | [32] | “几天几板”统计中的涨停板数（通达信 LastZTHzNum，官方接口说明为“几板”；精确统计口径未公开） | `verified` |
| ZHB-tdxstat | `[5]` | [5] | 连涨/连跌天数 | `verified` |
| ZHB-tdxstat | `[9]` | [9] | 市盈率（静态/LYR） | `verified` |
| ZHB-tdxstat | `change_30d` | change_20d | 与同来源同路径 change_20d 完全重复的历史兼容键，不是独立的 30 日涨跌幅 | `disproved` |
| ZHB-tdxstat | `change_pct_1d` | change_pct_1d | 记录行情日（stat.date）之前第一个有效交易日的涨跌幅；当所指向的行情日为已核现金分红除息日时，使用除息参考价而非上一交易日的实际收盘价。 | `verified` |
| ZHB-tdxstat | `change_pct_2d` | change_pct_2d | 记录行情日（stat.date）之前第二个有效交易日的涨跌幅；当所指向的行情日为已核现金分红除息日时，使用除息参考价而非上一交易日的实际收盘价。 | `verified` |
| ZHB-tdxstat | `change_ytd` | change_ytd | 年初至今涨跌幅（YTD，%）；历史对照支持该字段类别，但复权基准未证实与其他来源相同。 | `verified` |
| ZHB-tdxstat | `pe_lyr` | pe_lyr | 静态市盈率（LYR/上一完整年度业绩口径）；180 组、9 个来源日期与已验证静态 PE 参照相符，最大差 0.006 倍；精度差异不证明跨源逐值相同。 | `verified` |
| ZHB-tdxstat | `stat.cash_reserve_wan` | stat.cash_reserve_wan | 合并资产负债表口径：已核非银行样本为货币资金；已核银行样本为现金及存放中央银行款项与存放同业款项之和（非现金及现金等价物）。 | `verified` |
| ZHB-tdxstat | `stat.change_30d` | stat.change_20d | 与同来源同路径 stat.change_20d 完全重复的历史兼容键，不是独立的 30 日涨跌幅 | `disproved` |
| ZHB-tdxstat | `stat.change_pct` | stat.change_pct | 记录行情日（stat.date）的涨跌幅；当该记录行情日为已核现金分红除息日时，使用除息参考价而非上一交易日的实际收盘价。 | `verified` |
| ZHB-tdxstat | `stat.change_pct_1d` | stat.change_pct_1d | 记录行情日（stat.date）之前第一个有效交易日的涨跌幅；当所指向的行情日为已核现金分红除息日时，使用除息参考价而非上一交易日的实际收盘价。 | `verified` |
| ZHB-tdxstat | `stat.change_pct_2d` | stat.change_pct_2d | 记录行情日（stat.date）之前第二个有效交易日的涨跌幅；当所指向的行情日为已核现金分红除息日时，使用除息参考价而非上一交易日的实际收盘价。 | `verified` |
| ZHB-tdxstat | `stat.net_profit_kcf` | stat.net_profit_kcf | 扣除非经常性损益的归母净利润；三季报证据对应年初至报告期末累计口径。 | `verified` |
| ZHB-tdxstat | `stat.other_qy_jzc` | stat.other_qy_jzc | 其他权益工具；直接读取原始 [34]，保留历史兼容键。 | `verified` |
| ZHB-tdxstat | `stat.pre_receive_zj` | stat.pre_receive_zj | 合同负债；直接读取原始 [25]，保留历史兼容键。 | `verified` |
| ZHB-tdxstat | `stat.rd_input_fee` | stat.rd_input_fee | 研发费用；三季报证据对应年初至报告期末利润表累计金额，不等于全部研发投入。 | `verified` |
| ZHB-tdxstat | `stat.streak_days` | stat.streak_days | 连涨/连跌天数（正值为连涨，负值为连跌） | `verified` |
| ZHB-tdxstat | `stat.zt_type_code` | stat.zt_type_code | 行情状态/涨跌强度分档码 | `verified` |
| ZHB-tdxstat | `streak_days` | streak_days | 连涨/连跌天数（正值为连涨，负值为连跌） | `verified` |
| ZHB-tdxstat2 | `[13]` | [13] | 通达信板块归属(881=行业板块稳定 / 880=概念·风格板块动态) | `verified` |
| ZHB-tdxstat2 | `change_250k_bar` | change_250d_return | 近250根日K线滚动涨跌幅；复权方式、窗口端点和细部基准未确认跨源一致。 | `verified` |
| ZHB-tdxstat2 | `change_30k_bar` | change_30d_return | 30 个收盘价样本的累计涨跌幅，以目标数据日之前第 29 根日 K 收盘价为基准：100 × (C[t] / C[t-29] - 1)；前复权公开日 K 对照 95/100 组误差不超过 0.01 个百分点，600825 的五组偏差未解释。 | `verified` |
| ZHB-tdxstat2 | `change_30k_bar_ref` | change_30bar_lag30_return | 目标数据日收盘价相对之前第 30 根日 K 收盘价的累计涨跌幅：100 × (C[t] / C[t-30] - 1)；前复权公开日 K 对照 95/100 组误差不超过 0.01 个百分点，600825 的五组偏差未解释。 | `verified` |
| ZHB-tdxstat2 | `high_52w` | stat2.high_52w | 52周最高价；full.high_52w 是 stat2.high_52w 的直接合并别名。 | `verified` |
| ZHB-tdxstat2 | `industry_code` | tdx_board_code | 当日通达信板块归属代码；样本包含行业类与主题/风格类板块，不是行业专属代码。 | `verified` |
| ZHB-tdxstat2 | `main_net_buy_amount` | [14] | 当日开盘集合竞价成交额；历史兼容键，不表示主力净流入额。 | `verified` |
| ZHB-tdxstat2 | `main_net_buy_amount_1d` | [15] | 前一交易日开盘集合竞价成交额；历史兼容键，不表示主力净流入额。 | `verified` |
| ZHB-tdxstat2 | `main_net_buy_hands` | [9] | 当日开盘集合竞价成交量；历史兼容键，不表示主力净买入手数。 | `verified` |
| ZHB-tdxstat2 | `main_net_buy_hands_1d` | [10] | 前一交易日开盘集合竞价成交量；历史兼容键，不表示主力净买入手数。 | `verified` |
| ZHB-tdxstat2 | `stat2.change_250k_bar` | change_250d_return | 近250根日K线滚动涨跌幅；复权方式、窗口端点和细部基准未确认跨源一致。 | `verified` |
| ZHB-tdxstat2 | `stat2.change_30k_bar` | change_30d_return | 30 个收盘价样本的累计涨跌幅，以目标数据日之前第 29 根日 K 收盘价为基准：100 × (C[t] / C[t-29] - 1)；前复权公开日 K 对照 95/100 组误差不超过 0.01 个百分点，600825 的五组偏差未解释。 | `verified` |
| ZHB-tdxstat2 | `stat2.change_30k_bar_ref` | change_30bar_lag30_return | 目标数据日收盘价相对之前第 30 根日 K 收盘价的累计涨跌幅：100 × (C[t] / C[t-30] - 1)；前复权公开日 K 对照 95/100 组误差不超过 0.01 个百分点，600825 的五组偏差未解释。 | `verified` |
| ZHB-tdxstat2 | `stat2.industry_code` | tdx_board_code | 当日通达信板块归属代码；样本包含行业类与主题/风格类板块，不是行业专属代码。 | `verified` |
| ZHB-tdxstat2 | `stat2.main_net_buy_amount` | [14] | 当日开盘集合竞价成交额；历史兼容键，不表示主力净流入额。 | `verified` |
| ZHB-tdxstat2 | `stat2.main_net_buy_amount_1d` | [15] | 前一交易日开盘集合竞价成交额；历史兼容键，不表示主力净流入额。 | `verified` |
| ZHB-tdxstat2 | `stat2.main_net_buy_hands` | [9] | 当日开盘集合竞价成交量；历史兼容键，不表示主力净买入手数。 | `verified` |
| ZHB-tdxstat2 | `stat2.main_net_buy_hands_1d` | [10] | 前一交易日开盘集合竞价成交量；历史兼容键，不表示主力净买入手数。 | `verified` |
| ZHB-tdxstat2 | `stat2.zt_seal_amount` | [4] | 当日涨跌停封单额；涨停为正、跌停为负。 | `verified` |
| ZHB-tdxstat2 | `stat2.zt_seal_amount_1d` | [6] | 前一交易日涨跌停封单额；涨停为正、跌停为负。 | `verified` |
| ZHB-tdxstat2 | `stat2.zt_seal_amount_2d` | [8] | 前第二交易日涨跌停封单额；涨停为正、跌停为负。 | `verified` |
| ZHB-tdxstat2 | `zt_seal_amount` | [4] | 当日涨跌停封单额；涨停为正、跌停为负。 | `verified` |
| ZHB-tdxstat2 | `zt_seal_amount_1d` | [6] | 前一交易日涨跌停封单额；涨停为正、跌停为负。 | `verified` |
| ZHB-tdxstat2 | `zt_seal_amount_2d` | [8] | 前第二交易日涨跌停封单额；涨停为正、跌停为负。 | `verified` |
| ZHB-tipinfo | `[13]` | [13] | 对应限售股解禁/上市流通事件的日期，原始格式为 YYYYMMDD。两项发行人公告样本确认其为事件日期；多事件时的选取规则尚未确认。 | `verified` |
| ZHB-tipinfo | `[14]` | [14] | 对应限售股上市流通事件的股份数量，单位万股。两个公告样本均与事件总数量吻合，ZHB 值按 0.01 万股粒度保留；多事件或分项数量的选取规则尚未确认。 | `verified` |
| ZHB-tipinfo | `[21]` | [21] | 股权激励预案/草案公告日 | `verified` |
| ZHB-tipinfo | `[3]` | [3] | 报告期累计每股收益（基本/稀释/扣非口径未区分） | `verified` |
| ZHB-tipinfo | `[8]` | tipinfo.shareholder_change_date | 股东持股变动记录关联日期；可为交易日、区间截止日或权益变动协议签署日 | `verified` |
| ZHB-tipinfo | `[9]` | tipinfo.shareholder_change_shares_wan | 股东持股变动数量；正值为增持/转入，负值为减持/转出 | `verified` |
| ZHB-tipinfo | `div_amount` | shareholder_change_shares_wan | 股东持股变动数量；正值为增持/转入，负值为减持/转出 | `disproved` |
| ZHB-tipinfo | `div_date` | shareholder_change_date | 股东持股变动记录关联日期；可为交易日、区间截止日或权益变动协议签署日 | `disproved` |
| ZHB-tipinfo | `eps` | eps | 报告期累计每股收益（基本/稀释/扣非口径未区分） | `verified` |
| ZHB-tipinfo | `equity_incentive_date` | equity_incentive_date | 股权激励预案/草案公告日 | `verified` |
| ZHB-tipinfo | `shareholder_change_date` | shareholder_change_date | 股东持股变动记录关联日期；可为交易日、区间截止日或权益变动协议签署日 | `verified` |
| ZHB-tipinfo | `shareholder_change_shares_wan` | shareholder_change_shares_wan | 股东持股变动数量；正值为增持/转入，负值为减持/转出 | `verified` |
| ZHB-tipinfo | `tipinfo.div_amount` | tipinfo.shareholder_change_shares_wan | 股东持股变动数量；正值为增持/转入，负值为减持/转出 | `disproved` |
| ZHB-tipinfo | `tipinfo.div_date` | tipinfo.shareholder_change_date | 股东持股变动记录关联日期；可为交易日、区间截止日或权益变动协议签署日 | `disproved` |
| ZHB-tipinfo | `tipinfo.equity_incentive_date` | tipinfo.equity_incentive_date | 股权激励预案/草案公告日 | `verified` |
| ZHB-tipinfo | `tipinfo.shareholder_change_date` | tipinfo.shareholder_change_date | 股东持股变动记录关联日期；可为交易日、区间截止日或权益变动协议签署日 | `verified` |
| ZHB-tipinfo | `tipinfo.shareholder_change_shares_wan` | tipinfo.shareholder_change_shares_wan | 股东持股变动数量；正值为增持/转入，负值为减持/转出 | `verified` |
| reports | `NextTwoYear` | predictThisYearEps / NextYear / NextTwoYear | 今年/明年/后年 EPS 预测 | `verified` |
| reports | `NextYear` | predictThisYearEps / NextYear / NextTwoYear | 今年/明年/后年 EPS 预测 | `verified` |
| reports | `actualLastTwoYearEps` | actualLastYearEps | 保留期内全部非空样本与同条 actualLastYearEps 完全重复；不能作为独立的前两年实际 EPS 字段（当前接口响应行为） | `disproved` |
| reports | `actualLastYearEps` | 上一年度实际每股收益 | 东方财富 report/list 研报记录中对应报告发布日期之前一完整会计年度的实际 EPS，单位元/股。该字段为东方财富研报口径；不等同发行人按加权平均普通股数披露的法定基本/稀释 EPS。股本变化可能导致历史每股值采用不同分母；本裁决不确认统一分母算法。 | `verified` |
| reports | `attachSize` | 研报 PDF 附件大小 | 东方财富研报记录所链接 PDF 附件的大小；当前接口整数值等于所测 PDF Content-Length 字节数除以 1,024 后向下取整。 | `verified` |
| reports | `attachType` | 研报附件类型代码 | 东方财富 report/list 研报记录中的附件类型代码。保留样本只观察到代码 0；三条按股票和 infoCode 精确绑定的东方财富详情页均链接至 PDF 原文，支持本样本中 0 对应 PDF 附件。其他未观察或未解码的代码不作推断。 | `verified` |
| reports | `author` | report_author_id_name_list | 研报作者列表；每项由作者 ID 和姓名组成，原始格式为“ID.姓名”。 | `verified` |
| reports | `column` | column | 东方财富个股研报栏目代码；保留样本观测 11 个代码，其中 002004003 对应新股研报栏目；其余代码释义未扩展。 | `verified` |
| reports | `emRatingCode` | emRatingCode | 东财统一评级类别代码；与同记录 emRatingName 关联，完整代码表未知。 | `verified` |
| reports | `emRatingValue` | emRatingValue | 东财研报 API 统一评级的数值档位；本次留存样本观察到 1=持有、2=增持、3=买入，不推断未观察到的其他数值。 | `verified` |
| reports | `encodeUrl` | 研报详情页路由参数值 | 东方财富 report/list 个股研报记录中，用于定位同一研报正文详情页、并与官网详情页 URL 的 encodeUrl 查询参数逐值相同的字符串。不是 PDF 下载标识或片段；不推断 token 内部编码方式、有效期或生成规则，也不外推至其他研报接口。 | `verified` |
| reports | `indvAimPriceL` | 研报目标价区间下限 | 东方财富 report/list 研报记录中目标价或合理估值区间的下端点；若报告仅给出单一目标价，接口可表现为 L=T。该字段不代表当前股价或分析师目标价共识。 | `verified` |
| reports | `indvAimPriceT` | 研报目标价区间上限 | 东方财富 report/list 研报记录中目标价或合理估值区间的上端点；若报告仅给出单一目标价，接口可表现为 L=T。该字段不代表当前股价或分析师目标价共识。 | `verified` |
| reports | `indvIsNew` | indvIsNew | 东财个股研报的新股研报栏目标记；观测到 002=新股研报（column=002004003）、001=其他个股研报栏目；空值保持缺失，不外推未观察的代码。 | `verified` |
| reports | `newIssuePrice` | 首次公开发行价格 | 该股票首次公开发行（IPO）的发行价格；逐值对应东方财富 F10 ISSUE_PRICE。 | `verified` |
| reports | `newListingDate` | 上市日期 | 该股票在交易所上市交易的日期；逐值对应东方财富 F10 LISTING_DATE。空值表示 reportapi 记录未返回日期，不表示股票没有上市。 | `verified` |
| reports | `newPeIssueA` | 首次公开发行市盈率 | 该股票首次公开发行时的发行市盈率；逐值对应东方财富 F10 AFTER_ISSUE_PE。 | `verified` |
| reports | `predictNextTwoYearPe` | predictNextTwoYearPe | 东方财富 report/list 研报记录中，currentYear 后第 2 年的预测市盈率。 | `verified` |
| reports | `predictNextYearPe` | predictNextYearPe | 东方财富 report/list 研报记录中，currentYear 后第 1 年的预测市盈率。 | `verified` |
| reports | `predictThisYearPe` | predictThisYearPe | 东方财富 report/list 研报记录中，与响应 currentYear 同年度的预测市盈率。 | `verified` |
| reports | `sRatingCode` | sRatingCode | 机构原始评级类别代码；须结合机构和同记录 sRatingName 解释，未确立跨机构代码表。 | `verified` |
| 东财-clist | `f104` | f104 / f105 | 上涨 / 下跌家数 | `verified` |
| 东财-clist | `f105` | f104 / f105 | 上涨 / 下跌家数 | `verified` |
| 东财-clist | `f109` | f109 / f160 | 涨跌幅 | `verified` |
| 东财-clist | `f13` | f13 | 板块行情路由前缀代码；与板块代码 f12 组合生成东方财富官方行情页路径，f14 为板块名称。保留样本的 f13 均为 90；完整代码表与其他板块类别的取值未核实。 | `verified` |
| 东财-clist | `f141` | clist_leader_stock_market_id | 领涨股票的市场编号；与 f140 股票代码组合成东方财富 unify/r/{market}.{code} 行情路由。 | `verified` |
| 东财-clist | `f160` | f109 / f160 | 涨跌幅 | `verified` |
| 东财-clist | `f164` | f164 / f165 | 主力净额 | `verified` |
| 东财-clist | `f165` | f164 / f165 | 主力净额 | `verified` |
| 东财-clist | `f174` | f174 / f175 | 主力净额 | `verified` |
| 东财-clist | `f175` | f174 / f175 | 主力净额 | `verified` |
| 东财-clist | `f208` | clist_loser_stock_code | 领跌股票的证券代码；与 f207 名称和 f209 市场编号组成同一领跌股票链接。 | `verified` |
| 东财-clist | `f209` | clist_loser_stock_market_id | 领跌股票的市场编号；与 f208 股票代码组合成东方财富 unify/r/{market}.{code} 行情路由。 | `verified` |
| 东财-clist | `f257` | clist.f257 | 板块 3 日/5 日统计行关联证券简称；东方财富页面脚本将 f257 映射为 zdname。脚本未公开关联对象选择规则，不据此称为领涨股。 | `verified` |
| 东财-clist | `f258` | clist.f258 | 板块 3 日/5 日统计行中与 f257 关联的六位证券代码；东方财富页面脚本将 f258 映射为 zdcode。脚本未公开关联对象选择规则。 | `verified` |
| 东财-clist | `f259` | clist_associated_security_market_id | 同一板块统计行中与 f258 证券代码对应的东方财富行情路由市场编号；本批观察到 0 与 1，未观察值不作外推。 | `verified` |
| 东财-clist | `f66` | f66 / f72 / f78 / f84 | 超大/大/中/小单净额 | `verified` |
| 东财-clist | `f72` | f66 / f72 / f78 / f84 | 超大/大/中/小单净额 | `verified` |
| 东财-clist | `f78` | f66 / f72 / f78 / f84 | 超大/大/中/小单净额 | `verified` |
| 东财-clist | `f84` | f66 / f72 / f78 / f84 | 超大/大/中/小单净额 | `verified` |
| 东财-datacenter(英文键) | `BILLBOARD_BUY_AMT` | BILLBOARD_BUY_AMT / SELL_AMT | 买入/卖出资 | `verified` |
| 东财-datacenter(英文键) | `BUY` | BUY / SELL | 买入额 / 卖出额 | `verified` |
| 东财-datacenter(英文键) | `BUYER_NAME` | BUYER_NAME / SELLER_NAME | 买方 / 卖方营业部 | `verified` |
| 东财-datacenter(英文键) | `CHANGE_RATE` | CLOSE_PRICE / CHANGE_RATE | 收盘价 / 涨跌幅 | `verified` |
| 东财-datacenter(英文键) | `DEAL_PRICE` | DEAL_PRICE / CLOSE_PRICE | 成交价 / 收盘价 | `verified` |
| 东财-datacenter(英文键) | `HOLDER_TOTAL_NUM` | shareholder_account_count | 股东户数；统计截止日由同一响应的 END_DATE 指定。 | `verified` |
| 东财-datacenter(英文键) | `RQCHL` | RQMCL / RQCHL | 融券卖出 / 偿还量 | `verified` |
| 东财-datacenter(英文键) | `RQMCL` | RQMCL / RQCHL | 融券卖出 / 偿还量 | `verified` |
| 东财-datacenter(英文键) | `RZCHE` | RZMRE / RZCHE | 融资买入 / 偿还额 | `verified` |
| 东财-datacenter(英文键) | `RZMRE` | RZMRE / RZCHE | 融资买入 / 偿还额 | `verified` |
| 东财-datacenter(英文键) | `SECURITY_CODE` | SECURITY_CODE / SECURITY_NAME_ABBR | 代码 / 名称 | `verified` |
| 东财-datacenter(英文键) | `SECURITY_NAME_ABBR` | SECURITY_CODE / SECURITY_NAME_ABBR | 代码 / 名称 | `verified` |
| 东财-datacenter(英文键) | `SELL` | BUY / SELL | 买入额 / 卖出额 | `verified` |
| 东财-datacenter(英文键) | `SELLER_NAME` | BUYER_NAME / SELLER_NAME | 买方 / 卖方营业部 | `verified` |
| 东财-datacenter(英文键) | `SELL_AMT` | BILLBOARD_BUY_AMT / SELL_AMT | 买入/卖出资 | `verified` |
| 东财-datacenter(英文键) | `block_trade.amount` | block_trade_amount | 大宗交易成交金额；页面按万元显示，接口适配器输出元。 | `verified` |
| 东财-datacenter(英文键) | `block_trade.vol` | block_trade_volume | 大宗交易成交股数；页面按万股显示，接口适配器输出股。 | `verified` |
| 东财-datacenter(英文键) | `holder_fetch_em.date` | holder_report_date | 股东户数统计截止日；是报告期截止日期，不是采集日。 | `verified` |
| 东财-datacenter(英文键) | `margin_trading.date` | margin_trade_date | 融资融券交易明细所属交易日；取原始 DATE 的前 10 位，不是采集运行日。 | `verified` |
| 东财-datacenter(英文键) | `northbound_hold.hold_ratio` | northbound_hold.hold_ratio | 北向持股比例（当前接口样本优先键为 FREE_SHARES_RATIO；回退键命中时分母口径随实际上游键确定），数值为百分数刻度。 | `verified` |
| 东财-em_kline_f61 | `dktotal` | daily_kline_record_count | Eastmoney 日 K 查询结果中，服务端报告的可用历史日 K 记录总数。结论限于项目当前请求：klt=101（日线）、fqt=0（不复权）、未传 beg、end=20500101、lmt=150；不等于本次返回 klines 数量，也不外推为上市以来全部交易日数或其他请求参数下的总记录数。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].AFTER_ISSUE_PE` | ipo_record_after_issue_pe | 该 IPO 记录的发行市盈率。官方新股页在原始值存在时直接使用该值显示；原始值为空时页面可回退到预测值。此定义只适用于原始字段，不包括页面回退计算值。具体估值时点未由该字段模板说明。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].AMPLITUDE` | ipo_first_day_amplitude_pct | 该 IPO 证券上市首日振幅；以 `(首日最高价 - 首日最低价) / 前收 × 100` 对照首日 K 线，6/6 在 0.005 个百分点内吻合。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].APPLY_AMT_UPPER` | eastmoney_ipo_online_max_subscription_funds_10k | 网上申购资金上限，原始单位万元；由申购上限股数乘发行价后换算。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].APPLY_DATE` | ipo_record_subscription_date | 该 IPO 记录所列的申购日期，是发行事件日期；不是采集日、来源数据日或上市日期。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].APPLY_DATE_NUM` | eastmoney_ipo_apply_date_relative_day_code | 东方财富 IPO 接口按响应参照日计算的申购日期相对天数编码：申购日在参照日之后时为相差自然日数；申购日为当天或已过去时为 10000 加已过自然日数。该动态值不是日期、业务数据日、来源实际数据日或抓取新鲜度标记。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ASSIGN_DATE` | eastmoney_ipo_online_placement_ratio_notice_date | 网上中签率/配售比例公告日期，是发行流程事件日期。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].AVERAGE_PRICE` | ipo_yield_price_reference_yuan | IPO_YIELD 使用的价格基准。6 只跨 2023–2026 年、沪深不同板块样本中，均匹配上市后第 5 个交易日成交量加权均价，绝对误差不超过 0.0018 元；它不同于首日 LD_AVERAGE_PRICE、开板日 OPEN_AVERAGE_PRICE，也不是 TOTAL_CHANGE 的基价。当前只把第五交易日口径限定到已核样本，不外推所有历史发行制度。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].BALLOT_NUM` | eastmoney_ipo_winning_number_text | 网上发行中签号码文本，按末位数位数分组列出；不是中签数量或投资者个人中签结果。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].BALLOT_PAY_DATE` | ipo_subscription_payment_date | 该 IPO 记录对应发行安排中需缴纳申购/中签认购款的日期；日期随发行制度变化，不能统一假设等于申购日或 T+2。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].BOARD_CODE` | eastmoney_board_code_suffix | 东方财富 IPO 记录关联的东财板块行情代码的数字后缀。原始字段值按十进制文本表示；左补零至四位并加 `BK` 前缀后，构成 `BKxxxx` 官方板块页代码。本轮确认代码格式与已观察映射，不据此确认代码目录完整性、板块归属的跨时点不变性，也不等同于其他市场/行业字段。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].BVPS` | eastmoney_ipo_preissue_net_assets_per_share | 东方财富 RPTA_APP_IPOAPPLY IPO 记录中的发行人发行前每股净资产。已核对样本均按发行人归属于母公司所有者权益除以本次发行前总股本计算，报告截止期采用招股披露中的财务报告期；不应将 REVIEW_DATE 或 APPLY_DATE 当作该指标报告期。此结论仅覆盖已核对的发行记录，不推断全部历史记录的报告期选择或追溯调整规则。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].CHANGE` | ipo_latest_quote_change_yuan | IPO 列表所列的最新报价涨跌额；5 条同股同日可比样本与官方最新报价变化值一致。 对未核明的来源实际报价日不外推为采集目标数据日。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].CHANGE_RATE` | ipo_latest_quote_change_rate_pct | IPO 列表所列的最新报价涨跌幅；5 条同股同日可比样本与官方最新报价涨幅值一致。 对未核明的来源实际报价日不外推为采集目标数据日。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].CLOSE_PRICE` | ipo_record_first_day_close_price | 该证券上市首日收盘价；不是当前最新价或发行价。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].CONTINUOUS_1WORD_NUM` | ipo_consecutive_one_word_board_count | 该 IPO 记录对应股票连续一字板数；东方财富页面不对注册制 IPO 统计此指标，空值不得解释为零。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].CONTINUOUS_ONEWORD_NUM` | eastmoney_ipo_consecutive_one_word_board_count_numeric | 东财 IPO 连续一字板数量的数值型字段。非空样本与官网展示的数量一致；缺失不代表零，完整计数规则未确认。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].DEC_SUMFINA` | ipo_gross_funds_raised_native_unit | IPO 募集资金总额。两份发行人正式文件与接口值经单位换算后吻合；另有 420/500 条记录与 ISSUE_PRICE × ISSUE_NUM（万股）按市场原生单位折算相符。其余 80 条差异未逐项归因，不视为公式反例。沪深以亿元计，北交所以元计。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].EACHBALLOT_SHARES` | ipo_lottery_lot_shares | 中一签对应的获配股数；与 MZYQ_PAY_FUND / ISSUE_PRICE 的反算在 343 条可比记录中一致。按发行板块/时期保留实际股数，不假设所有历史签号都固定为 500 股。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].FREECAP_AVG_LOWER` | eastmoney_ipo_offline_min_market_value | 网下申购需配市值门槛金额；目标原始单位为元，页面以万元展示。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].INDUSTRY_CODE` | eastmoney_ipo_industry_classification_code | 东方财富 RPTA_APP_IPOAPPLY IPO 记录中的所属行业大类代码数字部分；当前观察到的代码与该记录的 INDUSTRY_NAME 及 GB/T 4754—2017 大类相符。结论仅覆盖本批已观察代码，不扩展到其他分类版本或其他来源。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].INDUSTRY_PE` | ipo_legacy_industry_pe | IPO 记录中的参考行业市盈率；在 20 条历史记录中与已核的 INDUSTRY_PE_NEW 数值 20/20 一致，但本结论限于该历史接口样本，不外推到当前发行制度或其他市场。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].INDUSTRY_PE_RATIO` | eastmoney_ipo_industry_pe_ratio | 东方财富 IPO 页面列出的行业市盈率参考值；不推断计算窗口、基准日或公式。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].INFO_CODE` | ipo_prospectus_document_code | 东方财富用于构造该 IPO 记录招股说明书/意向书 PDF 链接的文档代码。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].IPO_YIELD` | ipo_yield_pct | IPO 价格基准收益率，按 `(AVERAGE_PRICE / ISSUE_PRICE - 1) × 100`；样本中 AVERAGE_PRICE 是该字段自己的收益价格基准，不与 TOTAL_CHANGE 混用。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ISSUE_NUM` | ipo_total_issue_shares_wan | 该 IPO 发行记录的发行总股数，官方页面以万股显示；不是网上发行数量或发行后总股本。历史记录可能存在取整、截断或旧数据差异，万科样本与正式股数折算结果相差约 0.31%。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ISSUE_PRICE` | ipo_issue_price_per_share | 该 IPO 发行记录的每股发行价格，不是上市首日价格或当前价格。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ISSUE_WAY` | eastmoney_ipo_issue_methods | IPO 发行方式组合文本，可包含战略配售、网下询价配售、网上定价发行等多项。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ISSUE_WAY_EXPLAIN` | ipo_issue_way_explanation | 该 IPO 发行记录中对发行方式的文字说明；它与 ISSUE_WAY（发行方式类型）是不同字段。当前保留样本观察到“历史遗留”“本地发行”“认购证”等说明值。本结论确认字段角色，不表示完整发行流程分类，也不穷尽所有可能取值。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].IS_1YEAR` | IPO上市日期近一年标志 | 东方财富 RPTA_APP_IPOAPPLY 单条 IPO 记录的上市日期近一年窗口标志。观测值 1 表示记录进入该接口的近一年上市日期窗口，0 表示未进入。以 2026-12-14 盘后取得的 2025 年样本按 LISTING_DATE >= 2025-12-14 比较为 100/100 一致，2022 年控制样本为 100/100 窗口外；引用的 2026 年样本中97条有上市日期且均为1。精确边界、服务端参考时点及上市日期为空时的处理规则未证实；不得把它解释为精确滚动365日公式或上市日期本身。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].IS_1YEAR_APPLY` | IPO申购日期近一年标志 | 东方财富 RPTA_APP_IPOAPPLY 单条 IPO 记录的申购日期近一年窗口标志。观测值 1 表示 APPLY_DATE 落入接口采用的近一年记录窗口，0 表示窗口外。2022年旧记录为0、2026年近期记录为1；2025年样本从2025-11-28的0转为2025-12-05的1。按2026-12-14严格滚动365日边界比较，2025年有7条边界附近记录不一致；按2025-12-01月初边界比较，该批100条均一致，但样本未覆盖12月1日至4日。因此确认按申购日期划分近一年窗口的字段角色，不确认精确起算日、滚动/日历月算法或服务端参考时点。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].IS_BALLOT_NUM` | eastmoney_ipo_has_published_ballot_numbers | 是否已有网上中签号码记录；1 表示官方中签号码数据存在，不代表投资者个人中签。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].IS_REGISTRATION` | ipo_registration_system_flag | 东方财富用于区分注册制与审批制页面展示分支的标记；1 表示注册制，0 表示非注册制分支。未确认其它可能编码。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].IS_REGISTRATION_NEW` | IPO发行注册制标志 | 东方财富 RPTA_APP_IPOAPPLY 单条 IPO 记录的发行制度标志。观测值1表示注册制发行，观测值0表示核准制发行。2022年观察到注册制试点板块取1、全面实行注册制前沪深主板取0；2025和2026样本覆盖的全市场 IPO 记录取1。只定义已观察编码，不外推未观察值，也不据此断言2023年过渡批次的精确切换边界。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].IS_RISKWARNING` | ipo_risk_warning_flag | 东方财富 IPO 记录中的风险警示标记（0/1）。保留样本中值 1 均对应 *ST 记录；深交所规则将 *ST 定义为退市风险警示标识、将 ST 定义为其他风险警示标识。样本未含纯 ST 记录，不外推该枚举情形。该字段没有单独来源日期，不以 UP_DATE 或采集目录日作为状态生效日。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].KB_TRADE_DATE` | eastmoney_ipo_first_price_limit_trade_date | 对于上市后前五个交易日不实行价格涨跌幅限制的新股记录，东方财富 IPO 接口的 `KB_TRADE_DATE` 表示上市日之后第 5 个 A 股交易日（上市后第 6 个交易日），即按相应交易所规则开始适用价格涨跌幅限制的首个交易日。本结论适用于本轮验证的 2026 年沪深主板、创业板和科创板记录；不外推到更早发行制度的历史记录，也不等同于 `OPEN_DATE`“开板日期”。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].LATELY_PRICE` | ipo_record_latest_price | 东方财富新股申购页所列的该证券最新价；响应没有给出此价格自身的来源实际日期，不得自动解释为目录目标数据日的收盘价。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].LD_CLOSE_CHANGE` | ipo_first_day_close_change_pct | 该 IPO 记录对应股票上市首日收盘价相对于发行价的涨幅；留存样本符合 (CLOSE_PRICE / ISSUE_PRICE - 1) × 100，不等同于基于成交均价的 TOTAL_CHANGE。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].LD_HIGH_CHANG` | ipo_first_day_high_change_pct | 该 IPO 记录对应股票上市首日最高涨幅；本次不推断其详细基准价公式。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].LD_OPEN_PREMIUM` | ipo_first_day_open_premium_pct | 该 IPO 记录对应股票上市首日开盘价相对于发行价的溢价率；留存样本符合 (OPEN_PRICE / ISSUE_PRICE - 1) × 100。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].LIMIT_UP_PRICE` | ipo_reference_limit_price_yuan | RPTA_APP_IPOAPPLY 提供的发行价 1.44 倍参考价；在 343 条沪深记录中等于 `ISSUE_PRICE × 1.44`。这不是注册制新股上市前五个交易日的法定涨跌幅上限，不能用于当日涨停价判断。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].LISTING_DATE` | ipo_record_listing_date | 该 IPO 记录所列的上市日期，是证券开始上市交易的业务日期；不是申购日期或采集日期。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].MAIN_BUSINESS` | ipo_record_main_business_description | IPO 发行记录附带的发行人主营业务文字描述。与 BUSINESS_SCOPE（经营范围）为不同字段。RPTA_APP_IPOAPPLY 未单独提供该文本的更新时间或有效日期；不能据目录目标数据日或采集自然日推断其为 IPO 时点或当前时点的经营状态，也不推断其历史版本或更新机制。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].MARKET` | eastmoney_ipo_exchange_board_label | 东方财富该 IPO 记录给出的交易所及板块名称字符串，例如上交所主板、上交所科创板、深交所主板和深交所创业板。空值保持空；本结论不确认完整板块枚举、空值原因或代码映射，且不等同于 TRADE_MARKET、TRADE_MARKET_CODE、TRADE_MARKET_CST、MARKET_TYPE、MARKET_TYPE_NEW 或 BOARD_CODE。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].MARKET_TYPE` | eastmoney_ipo_market_type_coarse_label | 东方财富 RPTA_APP_IPOAPPLY IPO 记录中的粗粒度市场分类标签。本批 100 条记录分别以“北交所”“科创板”“非科创板”标记，按类别保留北交所、科创板并将其余沪深主板/创业板记录归入非科创板。它不是精确交易所或板块名称，也不等同于 MARKET、TRADE_MARKET、TRADE_MARKET_CODE 或其他来源的同名字段。样本未证明完整枚举。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].MARKET_TYPE_NEW` | eastmoney_ipo_market_type_new_label | 东方财富 RPTA_APP_IPOAPPLY IPO 记录中的来源内市场类别标签。本批 100 条记录观察到“北交所”“创业板注册制”“科创板”“上交所其他”“深交所其他”五种原始值。它们是东财接口的分类字符串，不是精确板块名称或外部官方板块编码；其中“深交所其他”同时对应深交所创业板和深交所主板，不能解释为单一板块。完整枚举及分类生成规则尚未确认。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].MZYQ_PAY_FUND` | ipo_lottery_payment_amount_yuan | IPO 中签后每签应缴金额；等于发行价乘以每签获配股数，343/343 复算吻合。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].NETFLOWIN` | eastmoney_ipo_listing_day_main_net_inflow_yuan | 东方财富 IPO 记录对应证券在上市日的主力资金净流入金额，原始单位人民币元。事件日期应与同记录 LISTING_DATE 对齐；不是采集运行日或当前行情值。已核样本显示，东方财富历史资金流页面以 0.01 亿元精度展示该值。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].NETSUMFINA` | ipo_net_funds_raised_native_unit | IPO 募集资金净额。两份发行人正式招股说明书金额与接口值经单位换算后吻合；单位随市场：沪深亿元、北交所元。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].NEWEST_PRICE` | eastmoney_ipo_latest_price | 东财 IPO 记录中由行情 f2 补充的证券最新价。官网北交所最新价列使用该字段，无行情可为空或短横线；未确认报价的独立交易日期。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].OD_HIGH_CHANGE` | ipo_first_day_high_change_pct | 同一 IPO 发行记录中的首日最高涨幅历史字段；20 条历史记录中与官方页面已标注的 LD_HIGH_CHANG 20/20 一致。该同路径关系限于现有历史记录，未见现代记录，不外推字段版本。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].OFFLINE_PLACING_UPPER` | eastmoney_ipo_pre_adjustment_offline_initial_shares | 东方财富 IPO 记录中的网下初始发行股数，单位股。现有官方发行公告对照表明，该值保留依据初始战略配售方案形成的网下初始量；若最终战略配售低于初始计划，回拨至网下的差额不会反映在此字段中。因此它不等于战略配售调整后的网下初始发行量，也不等于网上网下回拨后的最终网下配售量。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].OFFLINE_PLACING__DATE` | eastmoney_ipo_offline_placement_date | 网下配售日期；保留来源路径中的双下划线。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].OFFLINE_VAP_RATIO` | eastmoney_ipo_offline_placement_ratio | 网下配售比例/中签率；原始值使用百分数百分点，不是 0 到 1 比例。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ONLINE_APPLY_LOWER` | eastmoney_ipo_online_min_subscription_shares | 北交所网上申购最低股数/一个申购单位的股数。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ONLINE_APPLY_PRICE` | eastmoney_ipo_online_application_price_after_inquiry | 发行人与联席主承销商根据初步询价结果提供给网上投资者申报的价格；东方财富明确说明这不是最终发行价，发行价确定后会更新。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ONLINE_FUND_UPPER` | eastmoney_ipo_online_max_subscription_funds | 网上申购资金上限，原始单位元；等于申购上限股数乘发行价。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ONLINE_ISSUE_NUM` | ipo_online_issue_shares | 该 IPO 记录对应网上发行的股票数量；原始接口单位为股，东方财富列表按万股显示。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ONLINE_ISSUE_RATIO` | eastmoney_ipo_online_placement_ratio | 网上配售比例/中签率的百分数百分点值。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ONLINE_VA_SHARES` | eastmoney_ipo_online_valid_shares_board_unit | 网上有效申购股数；此接口按板块保存不同单位：北交所为股，沪深为万股。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].OPEN_DATE` | ipo_open_board_date | 该 IPO 记录对应股票的开板日期，不等同于上市日期；早期样本相同仅源于上市首日开板。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ORG_CODE` | eastmoney_ipo_organization_code | 东财 IPO 记录关联的机构标识文本。与同提供方估值响应的 20 个重叠证券一致，机构调研响应亦有代码与发行人全称的对应；不推断编码生成规则或法律组织机构代码。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ORG_TYPE` | ipo_record_bank_stock_classification | IPO 发行记录返回的银行股/非银行股分类文本。当前保留样本的值分别为“银行股”和“非银行股”。只确认该路径提供这类分类文字；东方财富未公开分类规则，不据此断言公司的法律组织形式、行业分类体系或未观察到的其他枚举。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ORIG_TRANSFER_NUM` | eastmoney_ipo_existing_shares_transferred | 东财 IPO 记录中的老股转让数量。与同提供方新股详情报告同名字段一致，发行人披露的万股换算后与原值吻合；空值不等于零。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].PAGE_PREDICT_PE1` | eastmoney_ipo_page_predicted_issue_pe_1 | 东方财富新股页返回的预测发行市盈率1；第一方页面将它作为PE情景1的优先输入，字段为空时才回退到 PREDICT_* 候选。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].PAGE_PREDICT_PE2` | eastmoney_ipo_page_predicted_issue_pe_2 | 东方财富新股页返回的预测发行市盈率2；第一方页面将它作为PE情景2的优先输入，字段为空时才回退到 PREDICT_* 候选。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].PAGE_PREDICT_PE3` | eastmoney_ipo_page_predicted_issue_pe_3 | 东方财富新股页返回的预测发行市盈率3；第一方页面将它作为PE情景3的优先输入，字段为空时才回退到 PREDICT_* 候选。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].PAGE_PREDICT_PRICE1` | eastmoney_ipo_page_predicted_issue_price_1 | 东方财富新股页返回的预测发行价格1；第一方页面将它作为价格情景1的优先输入，字段为空时才回退到 PREDICT_* 候选。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].PAGE_PREDICT_PRICE2` | eastmoney_ipo_page_predicted_issue_price_2 | 东方财富新股页返回的预测发行价格2；第一方页面将它作为价格情景2的优先输入，字段为空时才回退到 PREDICT_* 候选。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].PAGE_PREDICT_PRICE3` | eastmoney_ipo_page_predicted_issue_price_3 | 东方财富新股页返回的预测发行价格3；第一方页面将它作为价格情景3的优先输入，字段为空时才回退到 PREDICT_* 候选。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].PAR_VALUE` | ipo_record_par_value | 该 IPO/发行历史记录对应普通股的每股面值；这是发行记录属性，不保证等于当前每股面值。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].PREDICT_ISSUE_PE` | eastmoney_ipo_predicted_issue_pe_candidate_2 | 东方财富新股页预测发行市盈率情景2输入字段；第一方 getPriceAndPe() 将它作为市盈率2。估值细节未公开。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].PREDICT_ISSUE_PRICE` | eastmoney_ipo_predicted_issue_price_candidate_2 | 东方财富新股页预测发行价情景2输入字段；第一方 getPriceAndPe() 将它作为价格2。它是预估候选，不是最终发行价；精确计算条件未公开。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].PREDICT_ISSUE_PRICE1` | ipo_issue_price_prediction_candidate_1_yuan | 东方财富 IPO 发行价预测的候选价格 1；第一方详情页脚本将 PREDICT_ISSUE_PRICE1 读作价格1并纳入预测价格候选逻辑，不是实际发行价 ISSUE_PRICE。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].PREDICT_ISSUE_PRICE2` | eastmoney_ipo_predicted_issue_price_candidate_3 | 东方财富新股页预测发行价情景3输入字段；第一方 getPriceAndPe() 将它作为价格3，页面提示该情景按22.99倍发行市盈率估算。它不是最终发行价。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].PREDICT_ONAPPLY_UPPER` | eastmoney_ipo_predicted_online_application_upper_shares | 未上市 IPO 的网上申购上限预测股数；官方页面仅在 ONLINE_APPLY_UPPER 缺值或为0时用它回退显示。它是预测值，可能不同于后来公布的申购上限。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].PREDICT_ONFUND_UPPER` | ipo_predicted_top_subscription_market_value_yuan | 东方财富 RPTA_APP_IPOAPPLY IPO 记录中网上顶格申购所需配售市值的预测金额，原始单位为人民币元。第一方页面只在尚未上市且实际 TOP_APPLY_MARKETCAP 为空或为0时将其作为预测回退，预测可能不同于后续实际公布的申购上限和市值；折算成万元时除以10000。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].PREDICT_PE` | eastmoney_ipo_predicted_issue_pe_candidate_1 | 东方财富新股页预测发行市盈率情景1输入字段；第一方 getPriceAndPe() 将它作为市盈率1。估值细节未公开。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].PREDICT_PE_THREE` | eastmoney_ipo_predicted_issue_pe_candidate_3 | 东方财富新股页预测发行市盈率情景3输入字段；第一方 getPriceAndPe() 将它作为市盈率3。当前近期样本20/20非空值为22.99，页面将其用于22.99倍情景。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].PREDICT_RAISE_FUNDS` | ipo_planned_fundraising_target_yi_cny | 东方财富 IPO 发行记录中的募资计划预测目标，单位为亿元。七个不同 IPO 事件的值与发行人招股文件所列拟投入募集资金或募资需求总额按万元换算为亿元后精确相等。它不等同于发行价乘发行股数得出的发行募集总额，不等同于扣除发行费用后的实际净额，也不保证代表发行完成后最新调整的募投预算。计划可在发行过程中调整；不以采集自然日或目录目标数据日推断方案版本时间。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].PRICE_WAY` | eastmoney_ipo_pricing_method | 该 IPO 的定价方式类别/文本，例如直接定价；不是发行价格。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].PROFIT` | ipo_record_per_sign_profit_yuan | 每中一签的获利金额。注册制个股按上市首日成交均价相对发行价计算；审批制个股按上市日期以外第一个非一字板交易日的成交均价计算。每签股数不跨板块、年代固定化。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].RECOMMEND_ORG` | ipo_sponsor_recommendation_org | IPO 保荐/推荐机构名称；两份发行人招股书锚点一致，并保留证券机构后续更名的法人连续性说明。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].REGISTERED_TYPE` | eastmoney_ipo_registered_board_type_code | 东方财富 RPTA_APP_IPOAPPLY IPO 记录中的注册板块分类代码；本批已观察代码1对应科创板、2对应创业板。该结论仅覆盖33条非空记录和两个已见代码，不推断完整枚举。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].REVIEW_DATE` | eastmoney_ipo_review_date | 该发行人 IPO 上市委审议日期，是发行审核事件日期，不是采集日或行情数据日。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].SECUCODE` | eastmoney_ipo_market_qualified_security_code | 东方财富 IPO 记录中用于证券行情跳转的带市场后缀证券代码。第一方 xglist.js 在证券代码链接格式化器中从 SECUCODE 提取市场后缀，并与 SECURITY_CODE 拼接生成东方财富行情页地址。2026-12-08 留存样本 20/20 均与 SECURITY_CODE 数字段一致，实见格式为六位证券代码加 .SZ。该字段与 TRADE_MARKET_CODE 不等同；未观察市场后缀不在本次结论范围内。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].SECURITY_INNER_CODE` | eastmoney_ipo_internal_security_code | 东财 IPO 发行记录携带的证券内部标识文本。与东财龙虎榜在可对照的 7 个证券上内部码及市场代码一致；未确认完整编码规则或长期稳定性。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].SECURITY_NAME` | eastmoney_ipo_security_name | IPO 证券简称；本路径对应官方新股表的简称字段。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].SECURITY_NAME_ABBR` | eastmoney_ipo_security_short_name | IPO 证券简称；不等同发行人法定全称。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].SECURITY_NAME_FULL` | eastmoney_ipo_issuer_full_company_name | IPO 发行记录中对应上市公司的中文全称，对应东方财富个股资料“公司概况 > 基本资料 > 公司名称”；不是证券简称。当前结论确认字段角色及样本当前展示值，不代表 IPO 发生时的历史名称或历史更名时间。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].SECURITY_TYPE_CODE` | eastmoney_ipo_security_type_code | 东财 IPO 记录中的证券类型/类别代码。东方财富新股页第一方 xglist.js 用该字段筛选证券类别；本批留存样本 20/20 为 058001001。此定义确认字段角色和已观察取值，不扩展未观察代码的完整枚举。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].SELECT_LISTING_DATE` | eastmoney_ipo_selected_listing_date | 东方财富新股页用于北交所 IPO 展示的选定上市日期；第一方前端在北交所记录中以该字段替代 LISTING_DATE 显示。其选择规则未公开。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].START_DATE` | eastmoney_ipo_online_subscription_payment_date | 东财 IPO 日程记录的网上申购缴款日期，具体适用历史发行制度；不等同于中签结果公告日。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].STAR_SIGN` | eastmoney_ipo_star_growth_layer_category | 东财 IPO 记录中的科创成长层分类标志。已核对的存量成长层样本为 1，新注册成长层样本为 2，已调出样本为 3。3 也见于其他板块，不代表该证券曾进入成长层；空值表示未提供。未确认服务端刷新时点。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].TCHANGE_RATE` | ipo_issue_price_to_latest_price_change_pct | 接口最新价 TNEW_PRICE 相对发行价 ISSUE_PRICE 的涨幅，按 `(TNEW_PRICE / ISSUE_PRICE - 1) × 100`。接口没有在此字段内明确最新价自身的来源实际日期；未核日期时不得将其作为目标日行情。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].TNEW_PRICE` | ipo_latest_price_yuan | 东方财富 IPO 列表所列的该证券最新价；6 股逐股核验均与截至 2026-11-20 的最新日 K 收盘价一致。响应的更新日期不等于价格来源日期；仍按最新报价字段保留日期资格限制。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].TOTAL_CHANGE` | ipo_record_total_gain_pct | 东方财富新股页定义的 IPO 涨幅：注册制个股按上市首日成交均价相对发行价计算；审批制个股按上市日期以外第一个非一字板交易日的成交均价相对发行价计算。参照交易日依发行制度而异，不等同于统一的首日收盘涨幅。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].TOTAL_RAISE_FUNDS` | ipo_actual_fundraising_total_yi_cny | 东方财富 IPO 发行记录中标注的实际募集资金总额，单位为亿元；这是平台报告值，历史个例可能与发行人原始公告存在精度差异。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].TOTAL_SHARES` | ipo_total_share_capital_after_issue_shares | IPO 后总股本/总股本数量，单位为股；不是本次发行数量。三份发行人招股书锚点均与接口一致，含超额配售前口径。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].TRADE_MARKET` | eastmoney_ipo_listing_venue | 该 IPO 证券对应的上市地点或交易所名称。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].TRADE_MARKET_CODE` | eastmoney_ipo_trade_market_code | 东财 IPO 记录中的交易市场/板块分类代码。东方财富新股页第一方 xglist.js 用该字段筛选市场/板块，并与 SECURITY_CODE 组合生成带市场前缀的行情代码。本批留存样本 20/20 的 TRADE_MARKET 为深圳证券交易所，代码 069001002001 出现 19 次、069001002005 出现 1 次；后者样本的 MARKET 标为深交所风险警示板。该定义确认字段角色及所见取值，不代表完整代码表。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].TRADE_MARKET_CST` | eastmoney_ipo_trade_market_segment_code | 东方财富 IPO 记录中用于新股页市场板块筛选的分类代码。第一方 xglist.js 将 0101、0102、0201、0202 分别用于沪市主板、科创板、深市主板、创业板筛选；其中 `mkt=szb` 对应 `TRADE_MARKET_CST=0201`。2026-12-08 留存样本 20/20 为 0201，19 条 MARKET 为深交所主板，1 条为深交所风险警示板。该字段表示页面筛选的主板块分类，不等同于 TRADE_MARKET_CODE 或 MARKET，也不扩展未观察代码的完整枚举。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].TYPE` | eastmoney_ipo_market_group_code | 东方财富 RPTA_APP_IPOAPPLY IPO 记录中的市场组代码。在第 191 轮 100 条唯一证券记录中，001 对应上海或深圳证券交易所，002 对应北京证券交易所；该字段不区分沪深、板块或具体上市地点。仅确认已观察的两个编码，不推断完整枚举。 | `verified` |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].UNDERWRITER_ORG` | ipo_underwriter_org_list | IPO 承销机构名称列表；可包含主承销商与联席主承销商，不保证等于单一保荐人。两份发行人招股书锚点一致，保留多机构列表和机构更名沿革。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].ACTUAL_ISSUE_SCALE` | convertible_bond_issue_scale | 可转债初始发行规模/债券发行总额（发行面值合计）；不是当前剩余规模，也不表示扣除发行费用后的净募集资金。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].BOND_COMBINE_CODE` | eastmoney_convertible_bond_combine_code | 东财可转债列表中债券记录携带的组合标识文本。保留期 505 个不同证券与该标识一一对应；编码构造规则及跨接口稳定性未确认。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].BOND_EXPIRE` | convertible_bond_term_years | 东方财富详情页标注的可转债存续期限（年）。提前终止或赎回后，该值可短于募集说明书原始约定期限；蓝思转债样本为2.1671年，正式募集说明书原始约定为6年。该字段不是剩余期限或到期日期。保留样本显示其与起息日至有效终止期间接近，但统一年化和终止日取值规则未公开。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].BOND_START_DATE` | convertible_bond_lottery_number_publication_date | 东方财富可转债申购列表中以 `BOND_START_DATE` 绑定到“中签号发布日”的日期字段。该页面定义它为中签号码发布日；它不同于申购日期、股权登记日和上市时间。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].CASHFLOW_DATE` | convertible_bond_next_coupon_payment_date | 下一计划付息日期，不是实际付款到账日；实际支付可在付息日之后。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].CEASE_DATE` | convertible_bond_interest_cease_date | 可转债停止计息的日期；不与到期日合并。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].CORRECODE` | convertible_bond_subscription_code | 该可转债发行申购使用的代码，官网以 data-field=CORRECODE 绑定列名“申购代码”；不是债券交易代码或正股代码。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].CORRECODEO` | convertible_bond_priority_placement_subscription_code | 原股东优先配售使用的认购代码；不同于网上申购代码。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].COUPON_IR` | bond_coupon_rate_current_interest_year_pct | 按采样时点所处计息年度从原票面利率表选出的票面利率，数值单位为百分比（例如2表示2.0%）。计息年度以起息日VALUE_DATE的周年日切换。提前赎回或退市记录仍可能按原利率表继续滚动该值，因此它不证明债券仍存续、当前仍有应付利息，也不是实际收益率或利息金额。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].CURRENT_BOND_PRICE` | convertible_bond_current_market_price | 可转债当前市场价格；当前页面回退字段，仅在 CURRENT_BOND_PRICENEW 为空时显示。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].CURRENT_BOND_PRICENEW` | convertible_bond_current_market_price | 可转债当前市场价格；东方财富详情页在该值非空时优先显示，空时回退至 CURRENT_BOND_PRICE。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].DELIST_DATE` | eastmoney_cb_delisting_date | 该可转债的摘牌/退市日期；第一方页面用它判断记录是否已经退市。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].EXECUTE_PRICE_HS` | convertible_bond_put_execution_price_yuan_per_bond | 东方财富可转债记录中最近一次回售的执行价格，单位为元/张。该字段对应回售事件，不是赎回价格或转股价格。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].EXECUTE_PRICE_SH` | convertible_bond_redemption_execution_price_yuan_per_bond | 东方财富可转债记录中最近一次赎回的执行/兑付价格，单位为元/张。该字段对应赎回事件，不是回售价格或转股价格。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].EXECUTE_REASON_HS` | convertible_bond_execution_reason_code | 东方财富可转债详情页显示的回售/赎回执行原因码：1 满足回售条款；2 满足赎回条件；3 满足附加回售条款；4 强制赎回；5 到期赎回。接口样本另见代码 6，但当前第一方 switch 未定义 6，故 6 仍未定案。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].EXECUTE_REASON_SH` | convertible_bond_execution_reason_code | 东方财富可转债详情页显示的回售/赎回执行原因码：1 满足回售条款；2 满足赎回条件；3 满足附加回售条款；4 强制赎回；5 到期赎回。接口样本另见代码 6，但当前第一方 switch 未定义 6，故 6 仍未定案。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].EXECUTE_START_DATESH` | convertible_bond_redemption_execution_date | 东方财富可转债记录中最近一次赎回执行日/兑付日；不同于赎回公告日、赎回登记日或债券退市日。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].EXPIRE_DATE` | convertible_bond_maturity_date | 可转债合同到期日期；不与止息日合并。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].FIRST_PER_PREPLACING` | convertible_bond_priority_placement_amount_yuan_per_share | 东方财富可转债申购列表中原股东优先配售的每股配售额。页面明确说明适用对象为股权登记日持股的原股东，单位为元/股。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].IB_END_DATE` | convertible_bond_current_accrual_period_end_date | 该记录当前票息计息区间的结束日期；样本中为下一计划付息日前一日。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].IB_START_DATE` | convertible_bond_current_accrual_period_start_date | 该记录当前票息计息区间的开始日期；不是整个债券唯一的起息日。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].INITIAL_TRANSFER_PRICE` | convertible_bond_initial_conversion_price | 发行时确定的初始转股价格；它与可因后续权益分派或修正而变化的当前转股价是不同字段。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].ISSUE_OBJECT` | convertible_bond_issue_investor_eligibility_description | 可转债发行对象及配售、申购范围的说明文本。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].ISSUE_PRICE` | convertible_bond_issue_price_yuan_per_bond | 可转债每张发行价格，单位元/张；与面值字段分开登记。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].ISSUE_TYPE` | convertible_bond_issue_type_code_set | 发行类型代码组合。基于同记录 ISSUE_TYPE 与 PARAM_NAME 的全部出现组合，唯一反推出：1 网上向社会公众投资者发行；2 网下向机构投资者协议发行；4 网上向原 A 股无限售股东优先配售；5 网下向原 A 股有限售股东优先配售。组合顺序不相同，按位置配对是错误的；未观测代码不外推。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].ISSUE_YEAR` | convertible_bond_approval_year | 东方财富可转债详情页将 `ISSUE_YEAR` 绑定到“债券年度”。完整的 500 条保留样本中，5 条字段年度与实际公开发行/申购日期年份不同的记录，均与发行人正式公告中的中国证监会核准批复文号年份一致。因此该字段表示可转债核准年度，不是实际发行、申购或上市年份。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].IS_CONVERT_STOCK` | convertible_bond_conversion_status | 东方财富可转债记录中的当前转股状态标记，原始值为“是/否”。在保留样本中，该状态与同一响应记录的转股开始日、转股结束日及采集观察时点相符；它表示当前是否处于可转股期间，不是债券是否具有转股条款的静态属性。具体盘中切换时刻和接口刷新规则未公开。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].IS_REDEEM` | convertible_bond_redemption_clause_presence_flag | “是”表示该记录对应有赎回条款文本；不表示条款已触发或已执行。未观察到“否”，空值语义不外推。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].IS_SELLBACK` | convertible_bond_resale_clause_presence_flag | “是”表示该记录对应有回售条款文本；不表示条款已触发或已执行。未观察到“否”，空值语义不外推。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].LISTING_DATE` | convertible_bond_listing_date | 该可转债的上市日期字段，官网以 data-field=LISTING_DATE 绑定列名“上市时间”；不代表项目采集日期或接口行情来源实际数据日。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].NOTICE_DATE_HS` | convertible_bond_latest_resale_notice_date | 东方财富可转债详情页显示的最近一次回售公告日期；HS 后缀不表示上海市场。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].ONLINE_GENERAL_AAU` | convertible_bond_online_subscription_limit_thousand_yuan | 东方财富可转债申购列表中的网上申购上限金额。接口原始单位为千元；页面显示时除以 10 换算为万元。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].ONLINE_GENERAL_LWR` | convertible_bond_online_lottery_win_rate_pct | 东方财富可转债申购列表中“中签率”字段，页面以百分比显示至四位小数；接口未提供可确认的来源实际日期。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].PARAM_NAME` | convertible_bond_issue_distribution_method_description | 发行类型/发行方式的描述文本，可能包含多种发行和配售方式。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].PAR_VALUE` | convertible_bond_face_value_yuan_per_bond | 每张可转债的票面面值，单位元/张；与发行价格字段分开登记。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].PAYDAYNEW` | convertible_bond_payday_signed_day_code | 每年付息日的负日号编码：`PAYDAYNEW = -日(PAY_INTEREST_DAY)`。例如 `04-18` 对应 `-18`；它不是 YYYYMMDD 日期，也不是采集日期。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].PAY_INTEREST_DAY` | convertible_bond_annual_coupon_payment_month_day | 计划付息日的月-日部分；不代表采集日期或已到账日。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].PBV_RATIO` | convertible_bond_underlying_stock_pb_ratio | 对应正股的市净率；页面标签为“正股市净率”，未标百分比或其他显示单位。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].PUBLIC_START_DATE` | convertible_bond_subscription_date | 该可转债发行申购日期；官网以 data-field=PUBLIC_START_DATE 绑定列名“申购日期”。它不是项目采集日期、目录目标数据日或行情来源实际数据日。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].PUBLIC_START_DATE_HOURS` | convertible_bond_subscription_cutoff_datetime | 网上申购日期及截止时刻；样本时刻为 15:00，不是采集时间。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].RATING` | convertible_bond_credit_rating | 东方财富可转债申购列表在“信用评级”列显示的评级值；页面未为其指定数值单位。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].REDEEM_CLAUSE` | convertible_bond_redemption_clause_text | 可转债赎回条件、触发规则及执行约定的文本。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].REDEEM_TYPE` | eastmoney_cb_redemption_type | 可转债赎回类型代码：1为部分赎回，2为全部赎回；未由官方脚本枚举的其他代码不外推。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].REMARK` | convertible_bond_issue_remark | 可转债发行事项的备注文本；空值按原样保留。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].RESALE_CLAUSE` | convertible_bond_resale_clause_text | 可转债持有人回售条件、触发规则及执行约定的文本。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].SECUCODE` | eastmoney_convertible_bond_security_code_with_exchange_suffix | 六位债券代码加交易所后缀的东方财富证券标识，如 110003.SH；500 条记录均与 SECURITY_CODE 和市场后缀一致。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].SECURITY_START_DATE` | convertible_bond_equity_registration_date | 东方财富可转债申购列表中以 `SECURITY_START_DATE` 绑定到“股权登记日”的日期字段；不能替代申购日期、上市时间或来源采集日期。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].TRADE_MARKET` | eastmoney_convertible_bond_trade_market_code | 该接口的交易市场代码；样本 CNSESH/CNSESZ 与同记录 .SH/.SZ 后缀逐条匹配，不解释独立 MARKET 字段。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].TRANSFER_END_DATE` | convertible_bond_conversion_end_date | 可转债转股期结束日期；即使与止息日相同仍为独立字段。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].TRANSFER_PREMIUM_RATIO` | convertible_bond_conversion_premium_ratio | 东方财富可转债详情页显示的转股溢价率，按百分比展示。按当前债券现价及转股价值复算，153/154条可比记录吻合到2位小数；113655相差0.01个百分点，原因未确认。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].TRANSFER_START_DATE` | convertible_bond_conversion_start_date | 可转债进入转股期的开始日期；不是发行日或起息日。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].TRANSFER_VALUE` | convertible_bond_conversion_value | 东方财富可转债详情页显示的转股价值。当前样本中与100×正股价/当前转股价按4位小数计算相符；该公式是样本观察，未认定为官网发布的统一算法。 | `verified` |
| 东财-event_dc(可转债列表) | `convertible_bonds[].VALUE_DATE` | convertible_bond_issue_interest_start_date | 债券计息起始日；与本批样本中同值的申购日期语义不同。 | `verified` |
| 东财-push2(stock/get) | `f1` | eastmoney_stock_get_f1 | 东方财富 stock/get 官方前端盘口展示字段：买十价。仅适用于提供相应深度的行情；响应缺失不代表零。 | `verified` |
| 东财-push2(stock/get) | `f10` | eastmoney_stock_get_f10 | 东方财富个股行情 stock/get：量比。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | `verified` |
| 东财-push2(stock/get) | `f103` | ocf_ttm(f103) | 经营活动现金流量净额 TTM：上年全年 + 本年最新报告期年初至今 − 上年同期年初至今；合并现金流口径。 | `verified` |
| 东财-push2(stock/get) | `f106` | eastmoney_stock_get_f106 | 东方财富 stock/get 展示的平盘家数。仅适用于相应证券或指数类型，普通个股的占位值不表示零。 | `verified` |
| 东财-push2(stock/get) | `f107` | f107 | 市场标记（布尔 0/1，北交=0） | `verified` |
| 东财-push2(stock/get) | `f108` | eps_ttm(f108) | 归母净利润 TTM 按当前总股本折算的每股收益；TTM 归母净利润 = 上年度全年归母净利润 + 本年度最新报告期年初至今归母净利润 - 上年度同期年初至今归母净利润，分母为 Push2 f84 当前总股本。不是扣非 EPS，也不推断法定基本/稀释 EPS 的加权平均股数口径。 | `verified` |
| 东财-push2(stock/get) | `f110` | f110 | 市场标记（布尔 0/1，北交=0） | `verified` |
| 东财-push2(stock/get) | `f113` | net_assets_per_share | 每股净资产（官方行情字段标签；本轮没有有效数值样本，单位与数值口径未核） | `verified` |
| 东财-push2(stock/get) | `f114` | eastmoney_stock_get_f114 | 东方财富 stock/get 官方前端展示的下跌家数。家数适用于市场或板块广度记录，个股占位不代表家数；相对涨跌幅的比较指数选择规则未确认。 | `verified` |
| 东财-push2(stock/get) | `f115` | eastmoney_stock_get_f115 | 东方财富 stock/get 官方前端展示的平盘家数。家数适用于市场或板块广度记录，个股占位不代表家数；相对涨跌幅的比较指数选择规则未确认。 | `verified` |
| 东财-push2(stock/get) | `f118` | f118 | 市场/板块状态标记（≡ ulist:f107） | `verified` |
| 东财-push2(stock/get) | `f123` | eastmoney_stock_get_f123 | 东方财富 stock/get 官方前端展示的相对大盘指数1月涨跌幅。具体比较指数及窗口计算规则未确认。 | `verified` |
| 东财-push2(stock/get) | `f124` | eastmoney_stock_get_f124 | 东方财富 stock/get 官方前端展示的相对大盘指数3月涨跌幅。具体比较指数及窗口计算规则未确认。 | `verified` |
| 东财-push2(stock/get) | `f125` | eastmoney_stock_get_f125 | 东方财富 stock/get 官方前端展示的相对大盘指数52周涨跌幅。具体比较指数及窗口计算规则未确认。 | `verified` |
| 东财-push2(stock/get) | `f129` | eastmoney_quote_concept_theme_labels | 逗号分隔的个股概念 / 题材标签列表；是 `stock/get` 路径含义，不套用 `ulist239::f129` 的净利率释义。 | `verified` |
| 东财-push2(stock/get) | `f130` | price_to_sales_ttm | 市销率 TTM（官方行情字段标签；分母组成和计算时点未由本轮数值样本验证） | `verified` |
| 东财-push2(stock/get) | `f131` | f131 | 市现率 PCF_TTM（总市值 / 经营现金流 TTM） | `verified` |
| 东财-push2(stock/get) | `f132` | total_operating_revenue_ttm | 总营业收入 TTM（官方行情字段标签；单位、财报期映射和计算口径未由本轮数值样本验证） | `verified` |
| 东财-push2(stock/get) | `f133` | dividend_yield | 股息率（官方行情字段标签；原始数值缩放及股息计算口径未由本轮数值样本验证） | `verified` |
| 东财-push2(stock/get) | `f134` | eastmoney_stock_get_f134 | 东方财富 stock/get 展示的行业板块的成分股数。仅适用于相应证券或指数类型，普通个股的占位值不表示零。 | `verified` |
| 东财-push2(stock/get) | `f135` | fund_main_buy | 东方财富个股资金流分类口径下，当日主力类别买入金额；留存可比较样本均满足 f135 = 超大单买入 f138 + 大单买入 f141。该值描述东方财富分类结果，不代表特定账户或真实机构身份。 | `verified` |
| 东财-push2(stock/get) | `f136` | fund_main_sell | 东方财富个股资金流分类口径下，当日主力类别卖出金额；留存可比较样本均满足 f136 = 超大单卖出 f139 + 大单卖出 f142。该值描述东方财富分类结果，不代表特定账户或真实机构身份。 | `verified` |
| 东财-push2(stock/get) | `f137` | fund_main_today | 主力资金净流入金额（当日）；与超大单和大单净流入之和一致，不表示投资者账户身份。 | `verified` |
| 东财-push2(stock/get) | `f138` | fund_super_buy | 东方财富“超大单”类别资金流入金额（当日，按该页面的资金流分类口径；不代表账户身份）。 | `verified` |
| 东财-push2(stock/get) | `f139` | fund_super_sell | 东方财富“超大单”类别资金流出金额（当日，按该页面的资金流分类口径；不代表账户身份）。 | `verified` |
| 东财-push2(stock/get) | `f140` | fund_super_today | 东方财富“超大单”类别资金净流入金额（当日；不表示账户身份）。 | `verified` |
| 东财-push2(stock/get) | `f141` | fund_large_buy | 东方财富“大单”类别资金流入金额（当日，按该页面的资金流分类口径；不代表账户身份）。 | `verified` |
| 东财-push2(stock/get) | `f142` | fund_large_sell | 东方财富个股资金流分类口径下，当日大单类别卖出金额；由大单买入 f141 减大单净流入 f143 反推，并经留存可比较样本逐项复算。该值描述东方财富分类结果，不代表特定账户或真实机构身份。 | `verified` |
| 东财-push2(stock/get) | `f143` | fund_large_today | 东方财富个股资金流历史表“大单净流入/净额”对应的当日金额；按东方财富资金分类口径解释，不代表特定账户或真实机构身份。 | `verified` |
| 东财-push2(stock/get) | `f144` | fund_mid_buy | 东方财富个股资金流分类口径下，当日中单类别流入/买入金额；此分类不表示投资者账户身份。 | `verified` |
| 东财-push2(stock/get) | `f145` | fund_mid_sell | 东方财富个股资金流分类口径下，当日中单类别流出/卖出金额；此分类不表示投资者账户身份。 | `verified` |
| 东财-push2(stock/get) | `f146` | fund_mid_today | 东方财富个股资金流分类口径下，当日中单净流入金额，等于中单流入减中单流出；此分类不表示投资者账户身份。 | `verified` |
| 东财-push2(stock/get) | `f152` | 行情百分比/比例缩放位数 | 东方财富官方行情中心把 f152 作为多个涨跌幅、涨速和比例字段的十进制缩放/显示精度参数，而非该指标的数值本身。官方 fltt=1 前端格式器按 e / 10^f152 还原并显示 f152 位；项目采集使用 fltt=2，已转换行情数值不得再次缩放。 | `verified` |
| 东财-push2(stock/get) | `f163` | f163 | 静态市盈率（总市值/上年度净利润） | `verified` |
| 东财-push2(stock/get) | `f172` | small_order_net_amount_5d | 5日小单净额（官方行情字段标签；五日窗口、正负方向和计量单位未由本轮数值样本验证） | `verified` |
| 东财-push2(stock/get) | `f176` | f176 | 按最新报告期年初至期末累计营收年化的市销率；在已观察到的季度中，按 f116 总市值 ÷ (f183 × 4 / q) 计算，q 为最新报告期季度序号。当前实证覆盖 Q2、Q3，不等同市销率 TTM，也不外推 Q1、Q4。发行人报告样本确认了 f183 对应的报告期累计营收，但本定义不统一各行业财报中的具体行项目名称。 | `verified` |
| 东财-push2(stock/get) | `f178` | fund_main_flow_daily_history_5d | Push2 stock/get 返回的 5 条带日期主力资金净流入日记录数组；每项 date（YYYY-MM-DD）为该项数据日期，mainNetAmt 为对应日期的主力资金净流入金额（元）。数组日期按新到旧排列。保留样本中最新日期均早于同记录 f86 响应日期；576 条可与同证券同日期 Push2 f137 对照的记录全部精确相等（214 个去重证券-日期对，0 反例）。 | `verified` |
| 东财-push2(stock/get) | `f19` | f19 | 买入价或买一价 | `verified` |
| 东财-push2(stock/get) | `f199` | eastmoney_stock_get_f199 | 东方财富 stock/get 展示的AB股比价。仅适用于相应证券或指数类型，普通个股的占位值不表示零。 | `verified` |
| 东财-push2(stock/get) | `f2` | eastmoney_stock_get_f2 | 东方财富个股行情 stock/get：最新价。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | `verified` |
| 东财-push2(stock/get) | `f23` | eastmoney_stock_get_f23 | 东方财富个股行情 stock/get：市净率。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | `verified` |
| 东财-push2(stock/get) | `f24` | eastmoney_stock_get_f24 | 东方财富 stock/get 官方前端盘口展示字段：卖九量。仅适用于提供相应深度的行情；响应缺失不代表零。 | `verified` |
| 东财-push2(stock/get) | `f25` | eastmoney_stock_get_f25 | 东方财富 stock/get 官方前端盘口展示字段：卖八价。仅适用于提供相应深度的行情；响应缺失不代表零。 | `verified` |
| 东财-push2(stock/get) | `f250` | H 股上一香港交易日收盘价 | 该 A 股记录关联 H 股证券的上一香港交易日正式收盘价。此字段所指价格日期早于同一记录行的行情观测日期；同一行的已验证 Push2 f86 只确认观测日期。 | `verified` |
| 东财-push2(stock/get) | `f26` | eastmoney_stock_get_f26 | 东方财富 stock/get 官方前端盘口展示字段：卖八量。仅适用于提供相应深度的行情；响应缺失不代表零。 | `verified` |
| 东财-push2(stock/get) | `f27` | eastmoney_stock_get_f27 | 东方财富 stock/get 官方前端盘口展示字段：卖七价。仅适用于提供相应深度的行情；响应缺失不代表零。 | `verified` |
| 东财-push2(stock/get) | `f29` | eastmoney_stock_get_f29 | 东方财富 stock/get 官方前端盘口展示字段：卖六价。仅适用于提供相应深度的行情；响应缺失不代表零。 | `verified` |
| 东财-push2(stock/get) | `f3` | eastmoney_stock_get_f3 | 东方财富个股行情 stock/get：涨跌幅；官网按证券类型亦有 BP 展示，单位依展示上下文。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | `verified` |
| 东财-push2(stock/get) | `f39` | f39 | 卖出价或卖一价 | `verified` |
| 东财-push2(stock/get) | `f4` | eastmoney_stock_get_f4 | 东方财富个股行情 stock/get：涨跌额。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | `verified` |
| 东财-push2(stock/get) | `f55` | f55 | 基本每股收益计算值（最新报告期归母净利润/最新总股本） | `verified` |
| 东财-push2(stock/get) | `f59` | quote_price_precision_digits | 该证券实时行情报价的显示小数位数；在 fltt=1 响应中用于将价格整数还原为 fltt=2 报价。 | `verified` |
| 东财-push2(stock/get) | `f62` | f62 | 最新已发布报告期的季度序号（如 2=中报、3=三季报；不含年份） | `verified` |
| 东财-push2(stock/get) | `f66` | eastmoney_stock_get_f66 | 东方财富个股行情 stock/get：超大单净流入。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | `verified` |
| 东财-push2(stock/get) | `f69` | eastmoney_stock_get_f69 | 东方财富个股行情 stock/get：超大单净占比。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | `verified` |
| 东财-push2(stock/get) | `f7` | eastmoney_stock_get_f7 | 东方财富 stock/get 官方前端盘口展示字段：买七价。仅适用于提供相应深度的行情；响应缺失不代表零。 | `verified` |
| 东财-push2(stock/get) | `f72` | eastmoney_stock_get_f72 | 东方财富个股行情 stock/get：大单净流入。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | `verified` |
| 东财-push2(stock/get) | `f75` | eastmoney_stock_get_f75 | 东方财富个股行情 stock/get：大单净占比。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | `verified` |
| 东财-push2(stock/get) | `f8` | eastmoney_stock_get_f8 | 东方财富个股行情 stock/get：换手率。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | `verified` |
| 东财-push2(stock/get) | `f80` | stock_trading_session_intervals | 该证券当日宽泛交易时段区间列表。源值为 JSON 数组，每项 `b` / `e` 是北京时间 YYYYMMDDHHmm；区间覆盖交易会话，下午区间包含收盘集合竞价，不等同于连续竞价分段。 | `verified` |
| 东财-push2(stock/get) | `f81` | eastmoney_stock_get_f81 | 东方财富个股行情 stock/get：中单净占比。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | `verified` |
| 东财-push2(stock/get) | `f86` | f86 | 当日收盘/最后行情时间戳 | `verified` |
| 东财-push2(stock/get) | `f87` | eastmoney_stock_get_f87 | 东方财富个股行情 stock/get：小单净占比。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | `verified` |
| 东财-push2(stock/get) | `f9` | eastmoney_stock_get_f9 | 东方财富个股行情 stock/get：市盈率；官方前端分别提供动态市盈率和市盈率 TTM 展示，适用市场规则未确认。仅确认官方前端字段角色，未据此推定所有市场的刷新时点或原始缩放。 | `verified` |
| 东财-push2(stock/get) | `f92` | f92 | 每股净资产计算值（最新公告归母股东权益剔除其他权益工具后/最新总股本） | `verified` |
| 东财-push2ex | `amplitude_pct` | amplitude_pct | 振幅；项目适配器输出键，对应 Eastmoney Push2EX 响应字段 zf。 | `verified` |
| 东财-push2ex | `change_pct` | change_pct | 当日涨跌幅（百分比）；接口原始值保留比 KPL col_22 更多的小数位，三个有效日期 271 组对照均在 0.02 个百分点内，按两位小数四舍五入后相等。 | `verified` |
| 东财-push2ex | `circulating_value` | push2ex.tradable_a_market_value | A股流通市值；按非限售流通A股股本乘该涨停/跌停/炸板池记录的A股现价计算，输出单位元；不表示自由流通市值。 | `verified` |
| 东财-push2ex | `first_limit_time` | limit_pool_first_seal_time | 东财涨停股池个股当日首次封板时间；项目原值为 HHMMSS 数字字符串，左补零后格式化为页面显示的 HH:MM:SS。 | `verified` |
| 东财-push2ex | `last_limit_time` | limit_pool_last_seal_time | 东财涨停股池个股当日最后封板时间；项目原值为 HHMMSS 数字字符串，左补零后格式化为页面显示的 HH:MM:SS。 | `verified` |
| 东财-push2ex | `limit_count` | limit_up_streak_count | 当前连续涨停板数（当前连板数）；与同数据日 KPL col_15 的三个有效日期 271 组对照逐值相等。11 月 5 日次日回查存在集合和值差异，已单独记录且不计入正证据。 | `verified` |
| 东财-push2ex | `limit_fund` | seal_amount | 东财 Push2EX 涨停股池记录中的封单金额，单位元；2026-11-26 收盘样本与同日公开表逐值吻合，盘中刷新口径未确认。 | `verified` |
| 东财-push2ex | `price` | price | 现价；接口原始数值以 0.001 元为单位，除以 1,000 后与同数据日 KPL col_21 的三个有效日期 271 组对照逐值相等。 | `verified` |
| 东财-push2ex | `sector` | sector | 涨停池记录中的所属行业板块标签文本；项目直接映射自同源 Push2EX 字段 hybk。 | `verified` |
| 东财-push2ex | `speed` | speed | 涨速；项目适配器输出键，对应 Eastmoney Push2EX 响应字段 zs。 | `verified` |
| 东财-push2ex | `total_value` | push2ex.total_market_value | A股总市值；按总股本乘该涨停/跌停/炸板池记录的A股现价计算，输出单位元。 | `verified` |
| 东财-push2ex | `turnover_rate` | limit_pool_turnover_rate | 东财涨停股池个股当日换手率；官方页面值以百分比显示。本裁决只确认该来源路径对应官方涨停池“换手率”列，不推断自由流通或其他计算口径。 | `verified` |
| 东财-push2ex | `y_first_seal` | yesterday_seal_time | 上一交易日封板时间；官网标签未区分首次或最终封板。 | `verified` |
| 东财-push2ex | `y_limit_count` | yesterday_consecutive_limit_up_count | 上一交易日连板数；首板记 1，N 连板记 N。 | `verified` |
| 东财-push2ex | `yfbt` | yesterday_seal_time | 上一交易日封板时间；官网标签未区分首次或最终封板。 | `verified` |
| 东财-push2ex | `ylbc` | yesterday_consecutive_limit_up_count | 上一交易日连板数；首板记 1，N 连板记 N。 | `verified` |
| 东财-push2ex | `zt_continuous` | limit_up_stat_count | 东财涨停股池“涨停统计”组合中的涨停板次数分量（对应原始 zttj.ct；不等同页面单列的“连板数”；统计窗口及累计规则未公开）。 | `verified` |
| 东财-push2ex | `zt_days` | limit_up_stat_days | 东财涨停股池“涨停统计”组合中的天数分量（对应原始 zttj.days；自然日/交易日口径、起算点及回看窗口未公开）。 | `verified` |
| 东财-push2ex | `zttj.ct` | zttj.days / zttj.ct | N天M板 | `verified` |
| 东财-push2ex | `zttj.days` | zttj.days / zttj.ct | N天M板 | `verified` |
| 东财-slist | `f141` | f141 | 板块龙头股的东财 secid 市场前缀，与同记录 f140 龙头股代码配套；0 表示深市或北交所，1 表示沪市；无龙头代码时返回 -。 | `verified` |
| 东财-ulist239(np/get) | `f1` | quote_price_precision_digits | 该证券实时行情报价的显示小数位数；在 fltt=1 响应中用于将价格整数还原为 fltt=2 报价。 | `verified` |
| 东财-ulist239(np/get) | `f104` | eastmoney_ulist_f104 | 东方财富 ulist.np/get 指数行情展示的上涨家数。该标签适用于市场广度记录；个股响应中的缺省或占位值不代表该股家数。 | `verified` |
| 东财-ulist239(np/get) | `f105` | eastmoney_ulist_f105 | 东方财富 ulist.np/get 指数行情展示的下跌家数。该标签适用于市场广度记录；个股响应中的缺省或占位值不代表该股家数。 | `verified` |
| 东财-ulist239(np/get) | `f106` | eastmoney_ulist_f106 | 东方财富 ulist.np/get 指数行情展示的平盘家数。该标签适用于市场广度记录；个股响应中的缺省或占位值不代表该股家数。 | `verified` |
| 东财-ulist239(np/get) | `f108` | eastmoney_ulist_instrument_f108 | 东方财富 ulist.np/get 官方行情中心展示的持仓量。仅适用于对应证券或板块类型；普通个股样本缺失或占位不表示零。 | `verified` |
| 东财-ulist239(np/get) | `f11` | 5分钟涨跌幅 | 东方财富行情中心官方字段映射定义的5分钟涨跌幅，按百分比展示。精确计算公式、窗口边界及复权细节未由本证据确认。 | `verified` |
| 东财-ulist239(np/get) | `f111` | registration_system_listing_bitmask | 东方财富 ulist.np/get 返回的证券上市制度标记位掩码。保留样本支持 bit17（131072）表示注册制试点/注册制板块上市批次，bit19（524288）表示注册制改革前进入当前上市板块的存量批次。该定义描述 Eastmoney 当前证券分类中的上市批次标记，不等同于发行人最早一次公开发行所经历的审批方式；920508 殷图网联先在新三板精选层挂牌、后平移至北交所，是此边界的实例。bit10、bit21、bit3、bit6、bit11、bit18 等其他观察位含义未定。未观察 2023-04 全面注册制后沪深主板新 IPO，不外推 bit17 在该类证券中的编码。 | `verified` |
| 东财-ulist239(np/get) | `f114` | f114 | 市盈率(静态/年报 LYR) | `verified` |
| 东财-ulist239(np/get) | `f128` | eastmoney_ulist_board_f128 | 东方财富 ulist.np/get 板块行情中的板块领涨股名称。该角色仅适用于板块记录；个股记录的空值或占位符不表示股票身份。 | `verified` |
| 东财-ulist239(np/get) | `f13` | f13 | 市场标志：本项目 A 股样本中沪市=1，非沪市=0（含深市、北交）；保留期样本与 f27 同值。 | `verified` |
| 东财-ulist239(np/get) | `f131` | f131 | 市现率 PCF_TTM（总市值 / 经营现金流 TTM） | `verified` |
| 东财-ulist239(np/get) | `f133` | dividend_yield_lfy_observed | 股息率（%）；在本次保留的善水科技、万华化学、贵州茅台样本中，数值符合最近已实施完整年度现金分红/当日价格的 LFY-like 口径。东方财富整体算法会按分红期切换 TTM/LFY 并可含预案；特别股利及切换条件未由本字段样本充分确认。 | `verified` |
| 东财-ulist239(np/get) | `f136` | eastmoney_ulist_f136 | 东方财富 ulist.np/get 行情中心板块领涨股涨跌幅。仅适用于板块展示记录，普通个股为空时不解释为个股涨跌幅。 | `verified` |
| 东财-ulist239(np/get) | `f139` | listing_board_type | 证券上市板块类型代码；本次日期合格 A 股样本中 2=主板、5=创业板、32=科创板、80=北交所。仅确认四种已观测枚举，不声称完整码表；该值不代表交易所市场号。 | `verified` |
| 东财-ulist239(np/get) | `f140` | eastmoney_ulist_board_f140 | 东方财富 ulist.np/get 板块行情中的板块领涨股证券代码。该角色仅适用于板块记录；个股记录的空值或占位符不表示股票身份。 | `verified` |
| 东财-ulist239(np/get) | `f141` | eastmoney_ulist_board_f141 | 东方财富 ulist.np/get 板块行情中的板块领涨股市场标识。该角色仅适用于板块记录；个股记录的空值或占位符不表示股票身份。 | `verified` |
| 东财-ulist239(np/get) | `f144` | f144 | 最新价/现价 | `verified` |
| 东财-ulist239(np/get) | `f148` | security_eligibility_bitmask | 东方财富 ulist.np/get 返回的证券资格标志位掩码。当前证据确认 bit6（64）表示交易所融资融券标的资格，bit9（512）表示沪股通下一北向交易日可买可卖资格，bit10（1024）表示深股通下一北向交易日可买可卖资格。bit0 与未观察到的其他位含义未定；这些资格标记不代表特定券商或投资者账户的实际可交易性。 | `verified` |
| 东财-ulist239(np/get) | `f149` | ulist239_change_6_intervals_pct | 相对前第六个交易日收盘价的累计涨跌幅（六个交易间隔）；观测值以百分数表示。 | `verified` |
| 东财-ulist239(np/get) | `f152` | 行情百分比/比例缩放位数 | 东方财富官方行情中心把 f152 作为多个涨跌幅、涨速和比例字段的十进制缩放/显示精度参数，而非该指标的数值本身。官方 fltt=1 前端格式器按 e / 10^f152 还原并显示 f152 位；项目采集使用 fltt=2，已转换行情数值不得再次缩放。 | `verified` |
| 东财-ulist239(np/get) | `f153` | f153 | 最新已发布报告期的季度序号（如 2=中报、3=三季报；不含年份、报告期末日期或公告披露日期） | `verified` |
| 东财-ulist239(np/get) | `f185` | H 股上一香港交易日收盘价 | 该 A 股记录关联 H 股证券的上一香港交易日正式收盘价。它与同日 Push2 f250 对齐；价格内容日期是上一港股交易日，不是同一行观测日。 | `verified` |
| 东财-ulist239(np/get) | `f186` | H 股最新价 | 该 A 股记录关联 H 股证券的最新成交/行情价。盘中为最新行情价；收盘后样本等于当日收盘价。 | `verified` |
| 东财-ulist239(np/get) | `f187` | H 股当日涨跌幅 | 该 A 股记录关联 H 股证券的当日涨跌幅。收盘样本中按 (f186 / f185 - 1) × 100 计算并四舍五入到两位小数。 | `verified` |
| 东财-ulist239(np/get) | `f190` | H股关联A股价格缩放位数 | 东方财富行情中心把 f190 用作 f186（H股对应的A股最新价）的十进制缩放/显示精度参数：官方前端在 fltt=1 价格值场景中按 f186 / 10^f190 还原并显示 f190 位小数。项目采集使用 fltt=2，留存的 f186 已为小数形式，不应重复缩放。该字段不是 H 股股数。 | `verified` |
| 东财-ulist239(np/get) | `f191` | h_share_code | A 股记录所关联 H 股证券的代码。当前经核对样本为 601288 对应 01288；结论仅适用于东财 Ulist239 该完整来源路径。 | `verified` |
| 东财-ulist239(np/get) | `f192` | h_share_market_code | A 股记录所关联 H 股证券的东方财富 secid 市场编号。当前经核对样本为 116，对应 secid 116.01288 中的港股市场前缀；该字段是市场编号，不是 A+H 布尔标记。结论仅适用于东财 Ulist239 该完整来源路径及已观察到的编号。 | `verified` |
| 东财-ulist239(np/get) | `f193` | h_share_name | A 股记录所关联 H 股证券的简称。当前经核对样本为农业银行；结论仅适用于东财 Ulist239 该完整来源路径。 | `verified` |
| 东财-ulist239(np/get) | `f204` | eastmoney_ulist_board_f204 | 东方财富 ulist.np/get 板块行情中的板块资金流入最大股名称。该角色仅适用于板块记录；个股记录的空值或占位符不表示股票身份。 | `verified` |
| 东财-ulist239(np/get) | `f205` | eastmoney_ulist_board_f205 | 东方财富 ulist.np/get 板块行情中的板块资金流入最大股证券代码。该角色仅适用于板块记录；个股记录的空值或占位符不表示股票身份。 | `verified` |
| 东财-ulist239(np/get) | `f206` | eastmoney_ulist_board_f206 | 东方财富 ulist.np/get 板块行情中的板块资金流入最大股市场标识。该角色仅适用于板块记录；个股记录的空值或占位符不表示股票身份。 | `verified` |
| 东财-ulist239(np/get) | `f207` | eastmoney_ulist_board_f207 | 东方财富 ulist.np/get 板块行情中的板块领跌股名称。该角色仅适用于板块记录；个股记录的空值或占位符不表示股票身份。 | `verified` |
| 东财-ulist239(np/get) | `f208` | eastmoney_ulist_board_f208 | 东方财富 ulist.np/get 板块行情中的板块领跌股证券代码。该角色仅适用于板块记录；个股记录的空值或占位符不表示股票身份。 | `verified` |
| 东财-ulist239(np/get) | `f209` | eastmoney_ulist_board_f209 | 东方财富 ulist.np/get 板块行情中的板块领跌股市场标识。该角色仅适用于板块记录；个股记录的空值或占位符不表示股票身份。 | `verified` |
| 东财-ulist239(np/get) | `f213` | eastmoney_ulist_instrument_f213 | 东方财富 ulist.np/get 官方行情中心展示的ADR 代码。仅适用于对应证券或板块类型；普通个股样本缺失或占位不表示零。 | `verified` |
| 东财-ulist239(np/get) | `f214` | eastmoney_ulist_adr_f214 | 东方财富 ulist.np/get 行情中心构造 ADR 代码链接时使用的市场标识，和 f213 代码组成 market.code。普通 A 股记录的 -1 或缺失不能解释为有效市场。 | `verified` |
| 东财-ulist239(np/get) | `f216` | eastmoney_ulist_adr_f216 | 东方财富 ulist.np/get 行情中心展示 ADR 相关价格时使用的十进制缩放位数，作为 f219、f217、f220 的格式化参数。仅确认该展示用途，普通个股的 0 或缺失不能据此认定 ADR 价格。 | `verified` |
| 东财-ulist239(np/get) | `f217` | eastmoney_ulist_instrument_f217 | 东方财富 ulist.np/get 官方行情中心展示的ADR 涨跌额。仅适用于对应证券或板块类型；普通个股样本缺失或占位不表示零。 | `verified` |
| 东财-ulist239(np/get) | `f218` | eastmoney_ulist_instrument_f218 | 东方财富 ulist.np/get 官方行情中心展示的ADR 涨跌幅。仅适用于对应证券或板块类型；普通个股样本缺失或占位不表示零。 | `verified` |
| 东财-ulist239(np/get) | `f219` | eastmoney_ulist_instrument_f219 | 东方财富 ulist.np/get 官方行情中心展示的ADR 收市价。仅适用于对应证券或板块类型；普通个股样本缺失或占位不表示零。 | `verified` |
| 东财-ulist239(np/get) | `f22` | 3分钟涨速 | 东方财富金融终端默认行情列表涨速字段对应的3分钟涨速，按百分比展示。精确计算公式、窗口边界及复权细节未由本证据确认。 | `verified` |
| 东财-ulist239(np/get) | `f220` | eastmoney_ulist_instrument_f220 | 东方财富 ulist.np/get 官方行情中心展示的ADR 折合每股港元。仅适用于对应证券或板块类型；普通个股样本缺失或占位不表示零。 | `verified` |
| 东财-ulist239(np/get) | `f221` | report_period_end_date | 财务报告截止日期（报告期末日期），原始值采用 YYYYMMDD；不表示公告日期或采集/行情快照日期。 | `verified` |
| 东财-ulist239(np/get) | `f222` | eastmoney_ulist_instrument_f222 | 东方财富 ulist.np/get 官方行情中心展示的板块领跌股涨跌幅。仅适用于对应证券或板块类型；普通个股样本缺失或占位不表示零。 | `verified` |
| 东财-ulist239(np/get) | `f227` | eastmoney_ulist_instrument_f227 | 东方财富 ulist.np/get 官方行情中心展示的可转债纯债价值。仅适用于对应证券或板块类型；普通个股样本缺失或占位不表示零。 | `verified` |
| 东财-ulist239(np/get) | `f231` | f231 | 有转债标志（0=无/3=有） | `verified` |
| 东财-ulist239(np/get) | `f235` | eastmoney_ulist_instrument_f235 | 东方财富 ulist.np/get 官方行情中心展示的可转债转股价。仅适用于对应证券或板块类型；普通个股样本缺失或占位不表示零。 | `verified` |
| 东财-ulist239(np/get) | `f236` | eastmoney_ulist_instrument_f236 | 东方财富 ulist.np/get 官方行情中心展示的可转债转股价值。仅适用于对应证券或板块类型；普通个股样本缺失或占位不表示零。 | `verified` |
| 东财-ulist239(np/get) | `f237` | eastmoney_ulist_instrument_f237 | 东方财富 ulist.np/get 官方行情中心展示的可转债转股溢价率。仅适用于对应证券或板块类型；普通个股样本缺失或占位不表示零。 | `verified` |
| 东财-ulist239(np/get) | `f238` | eastmoney_ulist_instrument_f238 | 东方财富 ulist.np/get 官方行情中心展示的可转债纯债溢价率。仅适用于对应证券或板块类型；普通个股样本缺失或占位不表示零。 | `verified` |
| 东财-ulist239(np/get) | `f239` | eastmoney_ulist_instrument_f239 | 东方财富 ulist.np/get 官方行情中心展示的可转债回售触发价。仅适用于对应证券或板块类型；普通个股样本缺失或占位不表示零。 | `verified` |
| 东财-ulist239(np/get) | `f240` | eastmoney_ulist_instrument_f240 | 东方财富 ulist.np/get 官方行情中心展示的可转债强赎触发价。仅适用于对应证券或板块类型；普通个股样本缺失或占位不表示零。 | `verified` |
| 东财-ulist239(np/get) | `f241` | eastmoney_ulist_instrument_f241 | 东方财富 ulist.np/get 官方行情中心展示的可转债到期赎回价。仅适用于对应证券或板块类型；普通个股样本缺失或占位不表示零。 | `verified` |
| 东财-ulist239(np/get) | `f242` | eastmoney_ulist_instrument_f242 | 东方财富 ulist.np/get 官方行情中心展示的可转债开始转股日。仅适用于对应证券或板块类型；普通个股样本缺失或占位不表示零。 | `verified` |
| 东财-ulist239(np/get) | `f243` | eastmoney_ulist_instrument_f243 | 东方财富 ulist.np/get 官方行情中心展示的可转债申购日。仅适用于对应证券或板块类型；普通个股样本缺失或占位不表示零。 | `verified` |
| 东财-ulist239(np/get) | `f249` | eastmoney_ulist_instrument_f249 | 东方财富 ulist.np/get 官方行情中心展示的期权隐含波动率。仅适用于对应证券或板块类型；普通个股样本缺失或占位不表示零。 | `verified` |
| 东财-ulist239(np/get) | `f250` | eastmoney_ulist_instrument_f250 | 东方财富 ulist.np/get 官方行情中心展示的期权折溢价率。仅适用于对应证券或板块类型；普通个股样本缺失或占位不表示零。 | `verified` |
| 东财-ulist239(np/get) | `f27` | f27 | 市场标志：本项目 A 股样本中沪市=1，非沪市=0（含深市、北交）；与同源 f13 为实证别名。 | `verified` |
| 东财-ulist239(np/get) | `f28` | eastmoney_ulist_f28 | 东方财富 ulist.np/get 行情中心展示的期货昨结算价。官方行情中心“昨结”列以 f28 为主显示值，另在期货今开价用昨结计算中作为比较基准。普通股票样本为空，不赋予股票昨收价含义。 | `verified` |
| 东财-ulist239(np/get) | `f30` | current_trade_hand_count | 最近一笔成交的手数；实测绝对值对应已验证的现手量，原始正负号编码含义未确认。 | `verified` |
| 东财-ulist239(np/get) | `f46` | ulist239_parent_net_profit_yoy_growth_pct | 归属于母公司股东的净利润同比增长率（东方财富财报展示口径；亏损基期算法另行保留） | `verified` |
| 东财-ulist239(np/get) | `f49` | ulist239_sales_gross_margin_report_period_pct | 报告期销售毛利率（东方财富财报展示口径；单位为%；本次 2026-09-30 样本对应年初至 9 月累计报告期） | `verified` |
| 东财-ulist239(np/get) | `f59` | parent_equity_to_total_assets_ratio | 报告期末合并资产负债表中归属于母公司股东（或所有者）权益占总资产的比例；按 TOTAL_PARENT_EQUITY ÷ TOTAL_ASSETS × 100 计算。 | `verified` |
| 东财-ulist239(np/get) | `f76` | fund_mid_buy | 东方财富个股资金流分类口径下，当日中单类别流入/买入金额；此分类不表示投资者账户身份。 | `verified` |
| 东财-ulist239(np/get) | `f77` | fund_mid_sell | 东方财富个股资金流分类口径下，当日中单类别流出/卖出金额；此分类不表示投资者账户身份。 | `verified` |
| 东财-ulist239(np/get) | `f78` | fund_mid_today | 东方财富个股资金流分类口径下，当日中单净流入金额，等于中单流入减中单流出；此分类不表示投资者账户身份。 | `verified` |
| 东财-ulist239(np/get) | `f9` | f9 | 市盈率（动态/最新报告期年化） | `verified` |
| 东财-热榜(em_hot) | `change_rate` | latest / change_rate | 现价 / 涨跌幅 | `verified` |
| 东财-热榜(em_hot) | `chengjiaoe` | chengjiaoe / chengjiaoliang | 成交额 | `verified` |
| 东财-热榜(em_hot) | `chengjiaoliang` | chengjiaoe / chengjiaoliang | 成交额 | `verified` |
| 东财-热榜(em_hot) | `close` | close / zhangdie | 收盘价 / 涨跌额 | `verified` |
| 东财-热榜(em_hot) | `hgt` | hgt / sgt | 沪/深股通累计净买入 | `verified` |
| 东财-热榜(em_hot) | `huanshou` | zhangfu / huanshou | 涨跌幅% / 换手率% | `verified` |
| 东财-热榜(em_hot) | `latest` | latest / change_rate | 现价 / 涨跌幅 | `verified` |
| 东财-热榜(em_hot) | `order` | order / code / name | 排名 / 代码 / 名称 | `verified` |
| 东财-热榜(em_hot) | `sgt` | hgt / sgt | 沪/深股通累计净买入 | `verified` |
| 东财-热榜(em_hot) | `zhangdie` | close / zhangdie | 收盘价 / 涨跌额 | `verified` |
| 东财-热榜(em_hot) | `zhangfu` | zhangfu / huanshou | 涨跌幅% / 换手率% | `verified` |
| 东财-资金流(em_fund_flow) | `f135` | fund_main_buy | 东方财富个股资金流分类口径下，当日主力类别买入金额；留存可比较样本均满足 f135 = 超大单买入 f138 + 大单买入 f141。该值描述东方财富分类结果，不代表特定账户或真实机构身份。 | `verified` |
| 东财-资金流(em_fund_flow) | `f136` | fund_main_sell | 东方财富个股资金流分类口径下，当日主力类别卖出金额；留存可比较样本均满足 f136 = 超大单卖出 f139 + 大单卖出 f142。该值描述东方财富分类结果，不代表特定账户或真实机构身份。 | `verified` |
| 东财-资金流(em_fund_flow) | `f137` | fund_main_today | 主力资金净流入金额（当日）；与超大单和大单净流入之和一致，不表示投资者账户身份。 | `verified` |
| 东财-资金流(em_fund_flow) | `f138` | fund_super_buy | 东方财富“超大单”类别资金流入金额（当日，按该页面的资金流分类口径；不代表账户身份）。 | `verified` |
| 东财-资金流(em_fund_flow) | `f139` | fund_super_sell | 东方财富“超大单”类别资金流出金额（当日，按该页面的资金流分类口径；不代表账户身份）。 | `verified` |
| 东财-资金流(em_fund_flow) | `f140` | fund_super_today | 东方财富“超大单”类别资金净流入金额（当日；不表示账户身份）。 | `verified` |
| 东财-资金流(em_fund_flow) | `f141` | fund_large_buy | 东方财富“大单”类别资金流入金额（当日，按该页面的资金流分类口径；不代表账户身份）。 | `verified` |
| 东财-资金流(em_fund_flow) | `f142` | fund_large_sell | 东方财富个股资金流分类口径下，当日大单类别卖出金额；由大单买入 f141 减大单净流入 f143 反推，并经留存可比较样本逐项复算。该值描述东方财富分类结果，不代表特定账户或真实机构身份。 | `verified` |
| 东财-资金流(em_fund_flow) | `f143` | fund_large_today | 东方财富个股资金流历史表“大单净流入/净额”对应的当日金额；按东方财富资金分类口径解释，不代表特定账户或真实机构身份。 | `verified` |
| 东财-资金流(em_fund_flow) | `f144` | fund_mid_buy | 东方财富个股资金流分类口径下，当日中单类别流入/买入金额；此分类不表示投资者账户身份。 | `verified` |
| 东财-资金流(em_fund_flow) | `f145` | fund_mid_sell | 东方财富个股资金流分类口径下，当日中单类别流出/卖出金额；此分类不表示投资者账户身份。 | `verified` |
| 东财-资金流(em_fund_flow) | `f146` | fund_mid_today | 东方财富个股资金流分类口径下，当日中单净流入金额，等于中单流入减中单流出；此分类不表示投资者账户身份。 | `verified` |
| 同花顺-fuyao | `asset_type` | fuyao_meta_ticker_asset_type | Fuyao 代码表元信息响应 TickerItem.asset_type 的规范化资产类别；每条记录返回一个叶子类别，如 a-share、a-share-index、fund-etf、futures 或 options。 | `verified` |
| 同花顺-fuyao | `auction_final.auction_volume_ratio` | auction_final.auction_volume_ratio | 竞价量比（官方未说明分母、计算窗口和公式）。 | `verified` |
| 同花顺-fuyao | `basic_eps` | basic_eps | 基本每股收益（元/股）。 | `verified` |
| 同花顺-fuyao | `cash-flow.cash_meet_invest_ratio` | cash-flow.cash_meet_invest_ratio | 现金满足投资比率；官方契约未明确具体数值量纲，本次保留空单位，不作推断。 | `verified` |
| 同花顺-fuyao | `cash-flow.cash_operating_index` | cash-flow.cash_operating_index | 现金营运指数；官方契约未明确具体数值量纲，本次保留空单位，不作推断。 | `verified` |
| 同花顺-fuyao | `cash-flow.net_profit_cash_content` | cash-flow.net_profit_cash_content | 净利润现金含量；官方契约未明确具体数值量纲，本次保留空单位，不作推断。 | `verified` |
| 同花顺-fuyao | `cash-flow.operating_cash_flow_net_divide_income` | cash-flow.operating_cash_flow_net_divide_income | 销售现金比率；接口值按百分数表达。 | `verified` |
| 同花顺-fuyao | `concept_list` | dragon_tiger.stock_items[].concept_list | 龙虎榜股票记录所属概念列表；列表元素为概念名称。 | `verified` |
| 同花顺-fuyao | `continue_day_text` | continue_day_text | 连板文本，例如 `首板`、`5天4板`。 | `verified` |
| 同花顺-fuyao | `count` | dragon_tiger.count | 龙虎榜响应中的上游记录数；同一股票可能因同时出现在当日榜和三日榜而重复计数。 | `verified` |
| 同花顺-fuyao | `currency` | currency | 财务报表金额的币种代码；A 股恒为 CNY。 | `verified` |
| 同花顺-fuyao | `ex_date_ms` | ex_date_ms | 除权除息日，Asia/Shanghai 00:00:00 毫秒 Unix 时间戳。 | `verified` |
| 同花顺-fuyao | `exchange` | fuyao_meta_ticker_exchange_suffix | Fuyao 代码表元信息响应 TickerItem.exchange 的交易所后缀；A 股示例值为 SH，证券交易所后缀包括 SH、SZ、BJ。场外基金可为 null，.OF 不表示交易所。 | `verified` |
| 同花顺-fuyao | `first_seal_time` | first_seal_time | 炸板股票当日首次封板时间，上海时区 HH:mm；上游缺失时为 null。 | `verified` |
| 同花顺-fuyao | `fiscal_period` | fiscal_period | `FY` / `Q1` / `Q2` / `Q3` / `Q4`。 | `verified` |
| 同花顺-fuyao | `growth.calculate_operating_income_yoy_growth_ratio` | growth.calculate_operating_income_yoy_growth_ratio | 该股票所选财报期营业收入相较上年同期的同比增长率；按百分数值返回。2026H1 样本按（本期营业收入－上年同期营业收入）／abs（上年同期营业收入）×100 复算吻合。 | `verified` |
| 同花顺-fuyao | `growth.calculate_operating_profit_yoy_growth_ratio` | growth.calculate_operating_profit_yoy_growth_ratio | 该股票所选财报期营业利润相较上年同期的同比增长率；按百分数值返回。2026H1 样本按（本期营业利润－上年同期营业利润）／abs（上年同期营业利润）×100 复算吻合。 | `verified` |
| 同花顺-fuyao | `growth.calculate_parent_holder_net_profit_yoy_growth_ratio` | growth.calculate_parent_holder_net_profit_yoy_growth_ratio | 该股票所选财报期归属于母公司股东、所有者或上市公司股东的净利润相较上年同期的同比增长率；按百分数值返回。2026H1 样本按（本期归母净利润－上年同期归母净利润）／abs（上年同期归母净利润）×100 复算吻合。 | `verified` |
| 同花顺-fuyao | `growth.fixed_asset_invest_expansion_ratio` | growth.fixed_asset_invest_expansion_ratio | 固定资产账面价值同比变动率，按百分数值返回；2026H1正式报告横向实证支持合并口径固定资产账面价值变化率。具体上游计算和基期修订策略未获接口契约确认。 | `verified` |
| 同花顺-fuyao | `growth.total_assets_growth_ratio` | growth.total_assets_growth_ratio | 总资产增长率；接口值按百分数表达。2026H1样本中按本期末合并总资产相对上期末未调整合并总资产复算；中华企业报告使用调整后比较基数，差异另行保留。 | `verified` |
| 同花顺-fuyao | `hot_money_items` | dragon_tiger.hot_money_items | 游资维度聚合榜单记录列表；仅榜单类型为 hot_money 时填充，普通龙虎榜请求可返回空列表。 | `verified` |
| 同花顺-fuyao | `indicators` | a-share/financials/indicators | 财务能力分组中的指标条目数组容器；每个条目以 index_id 标识指标并以 value 保存对应值，不是单一财务指标。项目适配器读取该数组后展平为 {ability: {index_id: value}}，采集输出路径为 stocks.<ticker>.fin_indicators.<ability>.<index_id>。 | `verified` |
| 同花顺-fuyao | `keyword_list` | keyword_list | 关键词列表；无关键词时返回空数组。 | `verified` |
| 同花顺-fuyao | `last_seal_time` | last_seal_time | 炸板股票当日最后一次封板时间，上海时区 HH:mm；上游缺失时为 null。 | `verified` |
| 同花顺-fuyao | `limit_up_reason` | limit_up_reason | 涨停原因；上游空字符串会标准化为 `null`。 | `verified` |
| 同花顺-fuyao | `name` | name | A股证券显示名称；官方涨跌停池与竞价接口称股票简称/名称，估值快照称本地 A 股代码表中的股票名称。 | `verified` |
| 同花顺-fuyao | `operation.current_assets_turnover_ratio` | operation.current_assets_turnover_ratio | 流动资产周转率；官方文档说明周转率通常按“次”展示。 | `verified` |
| 同花顺-fuyao | `operation.inventory_turnover_ratio` | operation.inventory_turnover_ratio | 存货周转率；官方文档说明周转率通常按“次”展示。 | `verified` |
| 同花顺-fuyao | `operation.long_term_debt_equity_ratio` | operation.long_term_debt_equity_ratio | 长期负债权益比率；官方契约未明确具体数值量纲，本次保留空单位，不作推断。 | `verified` |
| 同花顺-fuyao | `operation.receive_account_turnover_ratio` | operation.receive_account_turnover_ratio | 应收账款周转率；官方文档说明周转率通常按“次”展示。 | `verified` |
| 同花顺-fuyao | `operation.total_assets_turnover_ratio` | operation.total_assets_turnover_ratio | 总资产周转率；官方文档说明周转率通常按“次”展示。 | `verified` |
| 同花顺-fuyao | `pay_dividends_profits_interest_cash` | pay_dividends_profits_interest_cash | 分配股利、利润或偿付利息支付的现金（原币元）。 | `verified` |
| 同花顺-fuyao | `pay_fixed_assets_etc_cash` | pay_fixed_assets_etc_cash | 购建固定资产、无形资产和其他长期资产支付的现金（原币元）。 | `verified` |
| 同花顺-fuyao | `period` | period | 财务报表序列的年报/季报查询类型（annual/quarterly），响应中回显请求参数；不是具体财年或报告期末。 | `verified` |
| 同花顺-fuyao | `period_end_ms` | period_end_ms | 报告期末（Asia/Shanghai 零点毫秒戳）。 | `verified` |
| 同花顺-fuyao | `profitability.index_deduct_weighted_avg_roe` | profitability.index_deduct_weighted_avg_roe | 扣非加权净资产收益率；接口值按百分数表达。 | `verified` |
| 同花顺-fuyao | `profitability.index_weighted_avg_roe` | profitability.index_weighted_avg_roe | 加权平均净资产收益率；接口值按百分数表达。年化与非年化比较按发行人报告明确披露的口径归一。 | `verified` |
| 同花顺-fuyao | `profitability.sale_gross_margin` | profitability.sale_gross_margin | 销售毛利率；可比样本按（合并营业收入－合并营业成本）/合并营业收入×100%复算。 | `verified` |
| 同花顺-fuyao | `profitability.sale_net_interest_ratio` | profitability.sale_net_interest_ratio | 销售净利率；可比样本按合并净利润/合并营业收入×100%复算。 | `verified` |
| 同花顺-fuyao | `profitability.total_assets_net_ratio` | profitability.total_assets_net_ratio | 总资产收益率；接口值按百分数表达。2026H1样本中按当期合并净利润除以本期末与上期末未调整合并总资产的均值复算；该样本关系不外推为所有期间的通用算法。 | `verified` |
| 同花顺-fuyao | `rank` | fuyao.hot_list_hour.rank | 同花顺 Fuyao `/api/a-share/special-data/hot-stock-list` 响应 `data.item[]` 的当前榜单名次；本项目调用 `period=hour`，释义仅适用于该小时榜路径，不与其他来源的 `rank` 建立映射。 | `verified` |
| 同花顺-fuyao | `rank_change` | rank_change | 排名变化，正数表示上升，负数表示下降；上游缺失时为 `null`。 | `verified` |
| 同花顺-fuyao | `rank_trend` | rank_trend | 排名趋势：`up` / `down` / `flat` / `unknown`。 | `verified` |
| 同花顺-fuyao | `report_date_ms` | report_date_ms | 财务报表披露日，即该报表公开披露的日期；不是报告期末 | `verified` |
| 同花顺-fuyao | `solvency.assets_debt_ratio` | solvency.assets_debt_ratio | 资产负债率；可比样本按合并负债合计/合并资产总计×100%复算。 | `verified` |
| 同花顺-fuyao | `solvency.cash_ratio` | solvency.cash_ratio | 现金比率；接口值按百分数表达。 | `verified` |
| 同花顺-fuyao | `solvency.current_ratio` | solvency.current_ratio | 流动比率；官方契约未明确具体数值量纲，本次保留空单位，不作推断。 | `verified` |
| 同花顺-fuyao | `solvency.earned_interest_multiple` | solvency.earned_interest_multiple | 已获利息倍数；官方文档说明已获利息倍数按“倍”展示。 | `verified` |
| 同花顺-fuyao | `solvency.quick_ratio` | solvency.quick_ratio | 速动比率；官方契约未明确具体数值量纲，本次保留空单位，不作推断。 | `verified` |
| 同花顺-fuyao | `timestamp` | dragon_tiger.timestamp | 目标交易日北京时间（Asia/Shanghai）00:00 对应的毫秒时间戳，不是接口抓取时刻。 | `verified` |
| 同花顺-fuyao | `total` | total | 涨跌停池分页结果的总记录条数，来源为 data.pagination.total；不等于当前页采集条数。接口未提供时项目输出为 null。 | `verified` |
| 同花顺-fuyao | `trade_date` | dragon_tiger.trade_date | 接口实际查询并返回的 A 股交易日；优先作为该龙虎榜响应自身的业务日期。 | `verified` |
| 同花顺-fuyao | `turnover_ratio_pct` | turnover_ratio_pct | 换手率，以百分数原值返回。官方契约在 A 股跌停池、涨停炸板池和场内基金行情快照列出该字段；本项目保留 raw 样本只覆盖前两个端点。 | `verified` |
| 同花顺-fuyao | `valuation.pcf_ttm` | valuation.pcf_ttm | 市现率 PCF_TTM（总市值 / 经营现金流 TTM） | `verified` |
| 央视网(新闻联播) | `date` | cctv_news_broadcast_edition_date | 央视网《新闻联播》按日栏目页所对应的节目期次日期。它不表示单条新闻的事件日、单条报道的独立发布时间或本次采集日。 | `verified` |
| 巨潮(cninfo) | `adjunct_url` | announcement_attachment_path | 巨潮公告附件的相对 URL 路径；当前核验样本指向 PDF 文件。 | `verified` |
| 巨潮(cninfo) | `announcement_id` | announcement_id | 巨潮公告记录的标识符；是 ID，不是 URL。 | `verified` |
| 巨潮(cninfo) | `answer` | answer | 上市公司对该问题的回复正文；尚无回复时为空 | `verified` |
| 巨潮(cninfo) | `answerer` | answerer | 回复记录标注的答复主体/作者；尚无回复时为空，不据此推断自然人身份 | `verified` |
| 巨潮(cninfo) | `ask_time` | ask_time | 互动易问答记录的发布时间戳；由 pubDate Unix 毫秒转换为本机本地时区的分钟字符串 | `verified` |
| 巨潮(cninfo) | `date` | announcement_publish_date | 巨潮公告发布日期；项目将官方 announcementTime 毫秒时间戳按本地时区转换为 YYYY-MM-DD。不是采集目录日期。 | `verified` |
| 巨潮(cninfo) | `title` | announcement_title | 巨潮公告标题文本；项目清理上游标题中的 HTML 标签后输出。 | `verified` |
| 巨潮(cninfo) | `type` | announcement_type_name | 巨潮公告类型名称字段，对应官方公告响应 announcements[].announcementTypeName。上游为 null 时项目输出空字符串；不代表 announcementType 编码字段。 | `verified` |
| 市场源(market_sources) | `DTJS` | kpl_rise_fall_limit_down_stock_count | 开盘啦 MoodNumCount.list.DTJS 返回的市场跌停股票家数。项目保留期内 25 个完整响应的原始值均与同次采集中的已定案 KPL RiseFallAnalysis.info[0][1]（kpl_broken_ratio.dt）完全相等。开盘啦官方市场情绪功能将跌停作为独立股票类别。只确认该来源路径的跌停计数角色，不确定证券全集、特殊证券/涨跌幅规则或精确统计时点，也不代表其他来源采用相同口径。 | `verified` |
| 市场源(market_sources) | `Day` | kpl_market_sentiment_response_date | ChangeStatistics 响应附带的统计日期标签（YYYY-MM-DD）。它只确认该端点返回的日期文本，不单独证明来源实际数据日或可用作日期继承锚。 | `verified` |
| 市场源(market_sources) | `SZJS` | kpl_market_rise_stock_count | 开盘啦 MoodNumCount.list.SZJS 返回的市场上涨股票家数。开盘啦官方市场情绪功能包含涨跌家数；项目保留期内 25 个完整响应的原始值均与 get_kpl_up_down() 输出的 rise_num 完全一致，最新 2026-11-27 原始值 5382 与中国证券报当日公开上涨股票数相同。只确认上涨股票计数角色，不确定其证券全集、停牌/平盘及特殊证券处理或精确统计时点。 | `verified` |
| 市场源(market_sources) | `XDJS` | kpl_market_fall_stock_count | 开盘啦 MoodNumCount.list.XDJS 返回的市场下跌股票家数。开盘啦官方市场情绪功能包含涨跌家数；项目保留期内 25 个完整响应的原始值均与 get_kpl_up_down() 输出的 fall_num 完全一致，最新 2026-11-27 原始值 181 与中国证券报当日公开下跌股票数相同。只确认下跌股票计数角色，不确定其证券全集、停牌/平盘及特殊证券处理或精确统计时点。 | `verified` |
| 市场源(market_sources) | `ZTJS` | kpl_market_limit_up_count | MoodNumCount.list.ZTJS 对应的市场当日涨停股票家数；项目归一化字段为 kpl_up_down.zt_num。 | `verified` |
| 市场源(market_sources) | `big_order_300w_net` | kpl_sector_300w_big_order_net | 开盘啦精选板块 Type=1 的300万大单净额字段；接口逆向文档将同一响应 row[12] 标为该标签，本项目适配器将此槽位映射至 big_order_300w_net。订单分类门槛、聚合算法、单位及来源数据日期未确认。 | `verified` |
| 市场源(market_sources) | `bl` | kpl_market_total_turnover_change_pct | KPL MoodNumCount 原始键 list.bl 表示全市场成交金额相对前一交易日的百分比变动，按 (qscln / q_zrcs - 1) × 100 计算并保留两位小数。本记录的 capture_evidence 将该源字段唯一定位到 raw_market_sources.json 的 kpl_up_down.__raw_response__.list.bl；它与规范化路径 kpl_up_down.broken_ratio 是同一响应叶值，不是另一指标。定义限于本项目当前适配器 VerSion=5.23.0.4 / apiv=w44，不外推其他版本。 | `verified` |
| 市场源(market_sources) | `broken_num` | kpl_rise_fall_broken_board_stock_count | KPL RiseFallAnalysis 市场情绪中“炸板”类别的股票数；精确响应路径为 kpl_broken_ratio.__raw_response__.info[0][5]。官方说明支持类别名称和计数角色，但未公开类别筛选阈值。 | `verified` |
| 市场源(market_sources) | `change_type` | change_type | 盘口异动类型请求代码回显。market_sources.stock_changes_8201 采集单元固定回显字符串 8201，项目代码将其标为“火箭发射”；这是查询类别标记，不是上游逐条行情记录独立返回的业务字段。其他 type 代码未由本次证据确认。 | `verified` |
| 市场源(market_sources) | `circulation_value` | kpl_sector_circulation_value | 开盘啦精选板块 Type=1 的流通值（流通市值）字段；接口逆向文档将同一响应 row[10] 标为该标签，本项目适配器将此槽位映射至 circulation_value。成分范围、汇总算法、单位及来源数据日期未确认。 | `verified` |
| 市场源(market_sources) | `cls_market_emotion.limit_up_board.一板.continuous_rate` | cls_market_limit_up_ladder_one_board_promotion_rate | CLS 市场情绪连板梯队中，一板组晋级为二板组的比率。保留期内 7 组日期合格的相邻交易日样本均与次日二板数除以前日一板数相符，最大显示精度差为 0.5 个百分点。具体证券筛选、零分母处理及取整算法未确认。 | `verified` |
| 市场源(market_sources) | `cls_market_emotion.limit_up_board.一板.count` | cls_market_limit_up_ladder_one_board_group_stock_count | CLS 市场情绪响应中，涨停梯队标记为“一板”的分组股票家数。七个日期见证批次的四组 count 总和均等于同响应涨停股数，并与财联社同日文章公布的涨停股数吻合。该分组的精确板数边界、特殊证券筛选和与其他分组的集合关系未确认。 | `verified` |
| 市场源(market_sources) | `cls_market_emotion.limit_up_board.三板.continuous_rate` | cls_market_limit_up_ladder_three_plus_promotion_rate | CLS 市场情绪连板梯队中，前一交易日三板及以上梯队晋级至当日高度板组的比率。保留期内 7 组日期合格的相邻交易日样本均与次日高度板数除以前日三板及高度板数之和相符，最大显示精度差为 0.5 个百分点。具体证券筛选、零分母处理及取整算法未确认。 | `verified` |
| 市场源(market_sources) | `cls_market_emotion.limit_up_board.三板.count` | cls_market_limit_up_ladder_three_board_group_stock_count | CLS 市场情绪响应中，涨停梯队标记为“三板”的分组股票家数。七个日期见证批次的四组 count 总和均等于同响应涨停股数，并与财联社同日文章公布的涨停股数吻合。该分组的精确板数边界、特殊证券筛选和与其他分组的集合关系未确认。 | `verified` |
| 市场源(market_sources) | `cls_market_emotion.limit_up_board.二板.continuous_rate` | cls_market_limit_up_ladder_two_board_promotion_rate | CLS 市场情绪连板梯队中，二板组晋级为三板组的比率。保留期内 7 组日期合格的相邻交易日样本均与次日三板数除以前日二板数相符，最大显示精度差为 0.5 个百分点。具体证券筛选、零分母处理及取整算法未确认。 | `verified` |
| 市场源(market_sources) | `cls_market_emotion.limit_up_board.二板.count` | cls_market_limit_up_ladder_two_board_group_stock_count | CLS 市场情绪响应中，涨停梯队标记为“二板”的分组股票家数。七个日期见证批次的四组 count 总和均等于同响应涨停股数，并与财联社同日文章公布的涨停股数吻合。该分组的精确板数边界、特殊证券筛选和与其他分组的集合关系未确认。 | `verified` |
| 市场源(market_sources) | `cls_market_emotion.limit_up_board.高度板.count` | cls_market_limit_up_ladder_height_board_group_stock_count | CLS 市场情绪响应中，涨停梯队标记为“高度板”的分组股票家数。七个日期见证批次的四组 count 总和均等于同响应涨停股数，并与财联社同日文章公布的涨停股数吻合。该分组的精确板数边界、特殊证券筛选和与其他分组的集合关系未确认。 | `verified` |
| 市场源(market_sources) | `cls_market_emotion.up_down_dis.down_10` | cls_market_emotion_fall_8_10_pct_including_limit_count | CLS 映射市场情绪响应中，跌幅 8–10%（包装层标注含跌停）档的证券家数。固定版本 Levistock 0.1.8 将 down_10 标注为该分布档；29 个合格 CLS 响应中值均为非负整数，五档上涨/下跌计数逐日分别合计等于 rise_num/fall_num。区间边界包含关系、特殊板块涨跌幅阈值及筛选证券全集未确认。 | `verified` |
| 市场源(market_sources) | `cls_market_emotion.up_down_dis.down_2` | cls_market_emotion_fall_0_2_pct_count | CLS 映射市场情绪响应中，跌幅 0–2%档的证券家数。固定版本 Levistock 0.1.8 将 down_2 标注为该分布档；29 个合格 CLS 响应中值均为非负整数，五档上涨/下跌计数逐日分别合计等于 rise_num/fall_num。区间边界包含关系、特殊板块涨跌幅阈值及筛选证券全集未确认。 | `verified` |
| 市场源(market_sources) | `cls_market_emotion.up_down_dis.down_4` | cls_market_emotion_fall_2_4_pct_count | CLS 映射市场情绪响应中，跌幅 2–4%档的证券家数。固定版本 Levistock 0.1.8 将 down_4 标注为该分布档；29 个合格 CLS 响应中值均为非负整数，五档上涨/下跌计数逐日分别合计等于 rise_num/fall_num。区间边界包含关系、特殊板块涨跌幅阈值及筛选证券全集未确认。 | `verified` |
| 市场源(market_sources) | `cls_market_emotion.up_down_dis.down_6` | cls_market_emotion_fall_4_6_pct_count | CLS 映射市场情绪响应中，跌幅 4–6%档的证券家数。固定版本 Levistock 0.1.8 将 down_6 标注为该分布档；29 个合格 CLS 响应中值均为非负整数，五档上涨/下跌计数逐日分别合计等于 rise_num/fall_num。区间边界包含关系、特殊板块涨跌幅阈值及筛选证券全集未确认。 | `verified` |
| 市场源(market_sources) | `cls_market_emotion.up_down_dis.down_8` | cls_market_emotion_fall_6_8_pct_count | CLS 映射市场情绪响应中，跌幅 6–8%档的证券家数。固定版本 Levistock 0.1.8 将 down_8 标注为该分布档；29 个合格 CLS 响应中值均为非负整数，五档上涨/下跌计数逐日分别合计等于 rise_num/fall_num。区间边界包含关系、特殊板块涨跌幅阈值及筛选证券全集未确认。 | `verified` |
| 市场源(market_sources) | `cls_market_emotion.up_down_dis.down_num` | cls_market_emotion_down_limit_count | CLS 映射 market_emotion_cls 情绪响应报告的跌停证券家数，单位为只。29 个保留期内实际成功的精确路径样本均为非负整数。公开同日统计在多个日期支持该计数角色；2026-12-04 raw 为 62，财联社文章为 60，另三份同日公开统计报 62。统计范围差异保留未决，不推定证券全集或过滤条件。 | `verified` |
| 市场源(market_sources) | `cls_market_emotion.up_down_dis.fall_num` | cls_market_emotion_fall_stock_count | CLS-mapped market_emotion_cls 响应中下跌证券家数。保留期 27 个实际成功的 CLS 子接口响应中，该值逐批等于同响应 down_2、down_4、down_6、down_8、down_10 分档之和；2026-12-02 样本值 1598 与界面新闻列出的当日收市下跌家数一致。此定义不确认 provider 身份、证券全集、停牌筛选、跌幅阈值或普遍来源日期。 | `verified` |
| 市场源(market_sources) | `cls_market_emotion.up_down_dis.flat_num` | cls_market_emotion_flat_stock_count | CLS 映射的 market_emotion_cls 响应中，up_down_dis.flat_num 表示的平盘证券家数。该定义确认精确路径的基本字段角色，不确认第三方适配器的官方来源身份、统计证券全集、停牌或 ST 纳入规则、平盘阈值、与 suspend_num 的包含关系或普遍来源日期。 | `verified` |
| 市场源(market_sources) | `cls_market_emotion.up_down_dis.rise_num` | cls_market_emotion_rise_stock_count | CLS-mapped market_emotion_cls 响应中上涨证券家数。保留期 27 个实际成功的 CLS 子接口响应中，该值逐批等于同响应 up_2、up_4、up_6、up_8、up_10 分档之和；2026-12-02 样本值 3803 与界面新闻列出的当日收市上涨家数一致。此定义不确认 provider 身份、证券全集、停牌筛选、涨幅阈值或普遍来源日期。 | `verified` |
| 市场源(market_sources) | `cls_market_emotion.up_down_dis.suspend_num` | cls_market_emotion_suspended_stock_count | CLS 映射的 market_emotion_cls 响应中，up_down_dis.suspend_num 表示停牌证券家数。2026-12-04 日期合格样本为 4，与当日停牌清单的 4 只相符。该结论确认字段的基本计数角色，不确认证券总体、盘中临停是否计入、退市或特殊证券处理规则及接口通用数据日期。 | `verified` |
| 市场源(market_sources) | `cls_market_emotion.up_down_dis.up_10` | cls_market_emotion_rise_8_10_pct_including_limit_count | CLS 映射市场情绪响应中，涨幅 8–10%（包装层标注含涨停）档的证券家数。固定版本 Levistock 0.1.8 将 up_10 标注为该分布档；29 个合格 CLS 响应中值均为非负整数，五档上涨/下跌计数逐日分别合计等于 rise_num/fall_num。区间边界包含关系、特殊板块涨跌幅阈值及筛选证券全集未确认。 | `verified` |
| 市场源(market_sources) | `cls_market_emotion.up_down_dis.up_2` | cls_market_emotion_rise_0_2_pct_count | CLS 映射市场情绪响应中，涨幅 0–2%档的证券家数。固定版本 Levistock 0.1.8 将 up_2 标注为该分布档；29 个合格 CLS 响应中值均为非负整数，五档上涨/下跌计数逐日分别合计等于 rise_num/fall_num。区间边界包含关系、特殊板块涨跌幅阈值及筛选证券全集未确认。 | `verified` |
| 市场源(market_sources) | `cls_market_emotion.up_down_dis.up_4` | cls_market_emotion_rise_2_4_pct_count | CLS 映射市场情绪响应中，涨幅 2–4%档的证券家数。固定版本 Levistock 0.1.8 将 up_4 标注为该分布档；29 个合格 CLS 响应中值均为非负整数，五档上涨/下跌计数逐日分别合计等于 rise_num/fall_num。区间边界包含关系、特殊板块涨跌幅阈值及筛选证券全集未确认。 | `verified` |
| 市场源(market_sources) | `cls_market_emotion.up_down_dis.up_6` | cls_market_emotion_rise_4_6_pct_count | CLS 映射市场情绪响应中，涨幅 4–6%档的证券家数。固定版本 Levistock 0.1.8 将 up_6 标注为该分布档；29 个合格 CLS 响应中值均为非负整数，五档上涨/下跌计数逐日分别合计等于 rise_num/fall_num。区间边界包含关系、特殊板块涨跌幅阈值及筛选证券全集未确认。 | `verified` |
| 市场源(market_sources) | `cls_market_emotion.up_down_dis.up_8` | cls_market_emotion_rise_6_8_pct_count | CLS 映射市场情绪响应中，涨幅 6–8%档的证券家数。固定版本 Levistock 0.1.8 将 up_8 标注为该分布档；29 个合格 CLS 响应中值均为非负整数，五档上涨/下跌计数逐日分别合计等于 rise_num/fall_num。区间边界包含关系、特殊板块涨跌幅阈值及筛选证券全集未确认。 | `verified` |
| 市场源(market_sources) | `cls_market_emotion.up_down_dis.up_num` | cls_market_emotion_up_limit_count | CLS-mapped market_emotion_cls 响应中的涨停证券家数计数，单位为只。保留期 29 个实际成功的精确路径样本均满足 up_num 不小于同响应 up_ratio_num；11 个同日文章锚定样本中，up_num 与财联社文章涨停数相等 1 次，高 1–9 只 10 次。该字段角色不等于 up_ratio_num 或文章中的筛选计数；特殊证券、板块范围和其他过滤规则未确认，不作数值替换或来源间映射。 | `verified` |
| 市场源(market_sources) | `col_02` | kpl_sector_strength_value | 开盘啦精选板块强度综合数值；在 kpl_plate_strength 子接口中，原始 row[2] 与解析后的 strength 同值。该指标用于比较板块强度，具体公式与计量单位未公开。 | `verified` |
| 市场源(market_sources) | `col_03` | change_pct | 板块涨跌幅；在 kpl_plate_strength 子接口中，原始 row[3] 与同记录已登记字段 change_pct 同值。 | `verified` |
| 市场源(market_sources) | `col_04` | kpl_sector_speed | 开盘啦精选板块 Type=1 原始响应 row[4] 槽位；接口逆向文档将该列标为涨速，本项目另以 raw_columns.col_04 保存，并规范化至 speed。具体统计窗口、计算公式、单位及刷新时点未确认。 | `verified` |
| 市场源(market_sources) | `col_05` | amount | 板块成交额；在 kpl_plate_strength 子接口中，原始 row[5] 与同记录已登记字段 amount 同值。金额单位未由本核验确定。 | `verified` |
| 市场源(market_sources) | `col_06` | kpl_sector_main_net | 开盘啦精选板块主力净额的原始列别名；在该接口中为响应数组 row[6]，并逐值映射到同记录 main_inflow。底层金额单位未确认。 | `verified` |
| 市场源(market_sources) | `col_07` | kpl_sector_main_buy | 开盘啦精选板块主力买入项的原始列别名；在该接口中为响应数组 row[7]，逐值映射到同记录 main_buy。单位未确认。 | `verified` |
| 市场源(market_sources) | `col_08` | kpl_sector_main_sell | 开盘啦精选板块主力卖出项的原始列别名；在该接口中为响应数组 row[8]，逐值映射到同记录 main_sell。单位未确认。 | `verified` |
| 市场源(market_sources) | `col_09` | kpl_sector_volume_ratio | 开盘啦精选板块榜单原始响应的板块量比列；精确位置为同一响应数组 row[9]，项目将其规范化命名为 vol_ratio。具体计算公式、参照时段、板块聚合方式和来源数据日期未确认。 | `verified` |
| 市场源(market_sources) | `col_10` | kpl_sector_circulation_value | 开盘啦精选板块 Type=1 原始响应 row[10] 槽位；接口逆向文档将该列标为流通值（流通市值），本项目另以 raw_columns.col_10 保存，并规范化至 circulation_value。成分范围、汇总算法、单位及来源数据日期未确认。 | `verified` |
| 市场源(market_sources) | `col_12` | kpl_sector_300w_big_order_net | 开盘啦精选板块 Type=1 原始响应 row[12] 槽位；接口逆向文档将该列标为300万大单净额，本项目另以 raw_columns.col_12 保存，并规范化至 big_order_300w_net。订单分类门槛、聚合算法、单位及来源数据日期未确认。 | `verified` |
| 市场源(market_sources) | `col_13` | kpl_sector_total_value | 开盘啦精选板块 Type=1 原始响应 row[13] 槽位；接口逆向文档将该列标为总市值，本项目另以 raw_columns.col_13 保存，并规范化至 total_value。成分范围、汇总算法、单位及来源数据日期未确认。 | `verified` |
| 市场源(market_sources) | `col_14` | kpl_sector_institution_position_change_amount | 开盘啦精选板块机构增减仓金额的原始行列；仅在 kpl_plate_strength 子接口中，row[14] 与同记录 institution_add 规范字段完全相等。正值表示增仓，负值表示减仓；具体报告期、原始单位、机构范围和算法未确认。 | `verified` |
| 市场源(market_sources) | `col_15` | kpl_sector_pe_now | 开盘啦精选板块 Type=1 原始响应 row[15] 槽位；接口逆向文档将该列标为今PE，本项目另以 raw_columns.col_15 保存，并规范化至 pe_now。静态/动态/TTM 口径、成分聚合算法、单位及来源数据日期未确认。 | `verified` |
| 市场源(market_sources) | `col_16` | kpl_sector_pe_next | 开盘啦精选板块 Type=1 原始响应 row[16] 槽位；接口逆向文档将该列标为明PE，本项目另以 raw_columns.col_16 保存，并规范化至 pe_next。预测定义与期限、成分聚合算法、单位及来源数据日期未确认。 | `verified` |
| 市场源(market_sources) | `col_17` | strength | 开盘啦精选板块强度；在项目当前 RealRankingInfo 精选板块 Type=1 采集响应中，原始 row[17] 与同记录 row[2]/strength 逐条数值相等，是该响应路径的重复输出槽。此结论不延伸到 Type=5 历史区间查询，不据此确认来源日期、强度算法或单位。 | `verified` |
| 市场源(market_sources) | `col_18` | change_pct | 开盘啦精选板块涨跌幅；在项目当前 RealRankingInfo 精选板块 Type=1 采集响应中，原始 row[18] 与同记录 row[3]（change_pct）逐条数值相等，是该路径的重复输出槽。此结论不延伸到 Type=5 历史区间查询，不据此确认计算窗口或来源日期。 | `verified` |
| 市场源(market_sources) | `dates` | plate_rotation_matrix_date_axis | 短线侠板块轮动矩阵列头的日期标签序列（YYYY-MM-DD），按最新至较早排列；plates[*].cells[i] 对应 dates[i]。只描述该矩阵各列标注的日期，不代表运行自然日或采集目录目标日，也不为同一 market_sources 文件中的其他接口提供来源数据日。 | `verified` |
| 市场源(market_sources) | `day` | kpl_market_sentiment_response_date | KPL ChangeStatistics 响应附带的统计日期标签（YYYY-MM-DD），由原始 info[0].Day 原样复制到归一化路径 kpl_sentiment.day。它只确认该端点返回的日期文本，不单独证明来源实际数据日，不作为 as_of_date 或日期继承锚。 | `verified` |
| 市场源(market_sources) | `df_num` | kpl_market_large_drawdown_stock_count | 开盘啦市场情绪功能中的大幅回撤个股数，用于观察追涨后的亏钱效应。它不是跌停家数；大幅回撤的具体阈值和证券范围未公开。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].ACCUM_AMOUNT` | eastmoney_lhb_security_market_total_amount | 该证券在全市场的当日成交金额；不是全市场所有证券的合计。raw 单位为元，官网以万元显示。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].BILLBOARD_BUY_AMT` | eastmoney_lhb_buy_amount | 该证券龙虎榜买入金额；raw 单位为元，官网以万元显示。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].BILLBOARD_DEAL_AMT` | eastmoney_lhb_deal_amount | 该证券龙虎榜成交金额；raw 单位为元，官网以万元显示。此语义来自对应页面列名，不以买入额加卖出额公式替代。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].BILLBOARD_NET_AMT` | eastmoney_lhb_net_buy_amount | 该证券龙虎榜买入额减卖出额后的净买入金额；raw 单位为元，官网以万元显示。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].BILLBOARD_SELL_AMT` | eastmoney_lhb_sell_amount | 该证券龙虎榜卖出金额；raw 单位为元，官网以万元显示。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].BUY_RATIO` | eastmoney_lhb_top5_buy_turnover_ratio_pct | 龙虎榜买入额前五席位的买入金额占该证券当日全市场成交额的百分比；不等同全部龙虎榜汇总买入额占比。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].BUY_SEAT` | eastmoney_lhb_top5_buy_seat_category_sequence | 龙虎榜买入额前五席位的类别编码序列，按对应侧金额降序、每位对应一席；本轮观察到 3=机构专用席位（OPERATEDEPT_CODE=0），1=其他非零营业部/专用席位。旧键 BUY_SEAT 与文本键 BUY_SEAT_NEW 在 294/294 历史行文本化后相同；只确认已观察编码，不外推未出现的未来代码。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].BUY_SEAT_NEW` | eastmoney_lhb_top5_buy_seat_category_sequence | 龙虎榜买入额前五席位的类别编码序列，按对应侧金额降序、每位对应一席；本轮观察到 3=机构专用席位（OPERATEDEPT_CODE=0），1=其他非零营业部/专用席位。旧键 BUY_SEAT 与文本键 BUY_SEAT_NEW 在 294/294 历史行文本化后相同；只确认已观察编码，不外推未出现的未来代码。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].CHANGE_RATE` | eastmoney_lhb_change_rate_pct | 上榜日证券涨跌幅；官网页面显示为百分数。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].CLOSE_PRICE` | eastmoney_lhb_close_price | 上榜证券在该上榜日的收盘价；普通股票以元/股计，可转债以元/张计。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].D10_CLOSE_ADJCHRATE` | eastmoney_lhb_post_listing_day_10_adjusted_close_change_rate | 东方财富龙虎榜证券上榜后第 10 个交易日的收盘复权涨跌幅表现值。确认期限和来源字段角色；不额外推断复权基准的计算公式。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].D1_CLOSE_ADJCHRATE` | eastmoney_lhb_post_listing_day_1_adjusted_close_change_rate | 东方财富龙虎榜证券上榜后第 1 个交易日的收盘复权涨跌幅表现值。确认期限和来源字段角色；不额外推断复权基准的计算公式。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].D20_CLOSE_ADJCHRATE` | eastmoney_lhb_post_listing_day_20_adjusted_close_change_rate | 东方财富龙虎榜证券“上榜后20日”的收盘复权涨跌幅表现值；本裁决确认页面期限角色和接口值属于同一证券/上榜事件，不推断自然日或交易日的推进实现，也不声称精确复权公式。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].D2_CLOSE_ADJCHRATE` | eastmoney_lhb_post_listing_day_2_adjusted_close_change_rate | 东方财富龙虎榜证券上榜后第 2 个交易日的收盘复权涨跌幅表现值。确认期限和来源字段角色；不额外推断复权基准的计算公式。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].D30_CLOSE_ADJCHRATE` | eastmoney_lhb_post_listing_day_30_adjusted_close_change_rate | 东方财富龙虎榜证券“上榜后30日”的收盘复权涨跌幅表现值；本裁决确认页面期限角色和接口值属于同一证券/上榜事件，不推断自然日或交易日的推进实现，也不声称精确复权公式。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].D5_CLOSE_ADJCHRATE` | eastmoney_lhb_post_listing_day_5_adjusted_close_change_rate | 东方财富龙虎榜证券上榜后第 5 个交易日的收盘复权涨跌幅表现值。确认期限和来源字段角色；不额外推断复权基准的计算公式。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].DEAL_AMOUNT_RATIO` | eastmoney_lhb_deal_amount_to_market_turnover_pct | 龙虎榜成交额占该证券当日全市场成交额的百分比；本批 50/50 符合龙虎榜成交额/市场总成交额×100。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].DEAL_NET_RATIO` | eastmoney_lhb_net_amount_to_market_turnover_pct | 龙虎榜净买入额占该证券当日全市场成交额的百分比；本批 50/50 符合净额/市场总成交额×100。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].EXPLAIN` | eastmoney_lhb_analysis_text | 龙虎榜记录的“解读”文案；它是分析/席位解读文本，不是法定上榜条件。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].EXPLANATION` | eastmoney_lhb_listing_reason_text | 龙虎榜证券的上榜原因/触发条件文字；与官网“上榜原因”列对应。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].FREE_MARKET_CAP` | eastmoney_lhb_float_market_cap | 上榜证券流通市值；raw 单位为元，官网以亿元显示。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].MARKET` | eastmoney_lhb_market_abbreviation | 证券所在交易所简称。本批仅观察到 SH、SZ、BJ，并与 SECUCODE 后缀及板块名称相容；不把本样本当作完整市场代码表。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].NET_BS_AMT` | eastmoney_lhb_net_buy_amount | 与同一响应行 `BILLBOARD_NET_AMT` 逐值相同的净买金额别名字段；保留原始键名，不建立跨源映射。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].SECUCODE` | eastmoney_lhb_market_suffixed_security_code | Eastmoney 市场后缀证券代码；本批 50/50 等于 SECURITY_CODE + "." + MARKET。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].SECURITY_CODE` | eastmoney_lhb_security_code | 上榜证券的六位证券代码；与官网页面“代码”列对应。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].SECURITY_INNER_CODE` | eastmoney_lhb_internal_security_code | Eastmoney 龙虎榜记录携带的证券内部标识；本批对 46 个不同证券代码保持单值映射，未见一个内部标识对应多个证券。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].SECURITY_NAME_ABBR` | eastmoney_lhb_security_name | 上榜证券简称；与官网页面“名称”列对应。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].SECURITY_TYPE_CODE` | eastmoney_lhb_security_type_code | 证券类别代码。本批 058001001 对应普通股票记录，060 对应可转债记录；此裁决不发布完整证券类别码表。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].SELL_RATIO` | eastmoney_lhb_top5_sell_turnover_ratio_pct | 龙虎榜卖出额前五席位的卖出金额占该证券当日全市场成交额的百分比；不等同全部龙虎榜汇总卖出额占比。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].SELL_SEAT` | eastmoney_lhb_top5_sell_seat_category_sequence | 龙虎榜卖出额前五席位的类别编码序列，按对应侧金额降序、每位对应一席；本轮观察到 3=机构专用席位（OPERATEDEPT_CODE=0），1=其他非零营业部/专用席位。旧键 SELL_SEAT 与文本键 SELL_SEAT_NEW 在 294/294 历史行文本化后相同；只确认已观察编码，不外推未出现的未来代码。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].SELL_SEAT_NEW` | eastmoney_lhb_top5_sell_seat_category_sequence | 龙虎榜卖出额前五席位的类别编码序列，按对应侧金额降序、每位对应一席；本轮观察到 3=机构专用席位（OPERATEDEPT_CODE=0），1=其他非零营业部/专用席位。旧键 SELL_SEAT 与文本键 SELL_SEAT_NEW 在 294/294 历史行文本化后相同；只确认已观察编码，不外推未出现的未来代码。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].SUM_BUY_AMT` | eastmoney_lhb_buy_amount | 与同一响应行 `BILLBOARD_BUY_AMT` 逐值相同的买入金额别名字段；保留原始键名，不建立跨源映射。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].SUM_SELL_AMT` | eastmoney_lhb_sell_amount | 与同一响应行 `BILLBOARD_SELL_AMT` 逐值相同的卖出金额别名字段；保留原始键名，不建立跨源映射。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].TRADE_DATE` | eastmoney_lhb_listing_date | 龙虎榜上榜日期（行级事件日期）；本字段表示该证券上榜日期，不等同采集运行日期或目录日期。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].TRADE_ID` | eastmoney_lhb_record_id | 接口返回的龙虎榜记录标识。本批 50 条记录各有不同 TRADE_ID；不把其数值大小解释为交易金额、时间或业务排序。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].TRADE_MARKET` | eastmoney_lhb_market_segment_name | 上榜证券的交易所/板块名称。该名称与同响应 TRADE_MARKET_CODE 配对；本批观察到 7 种标签。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].TRADE_MARKET_CODE` | eastmoney_lhb_market_segment_code | 上榜证券的交易所/板块分类代码；同响应 TRADE_MARKET_CODE 与 TRADE_MARKET 在本批 7 组一一对应，完整未来代码表仍未知。 | `verified` |
| 市场源(market_sources) | `dragon_tiger_today[].TURNOVERRATE` | eastmoney_lhb_turnover_rate_pct | 上榜证券当日换手率；官网以百分数显示。可转债样本无值，不能把缺失转为零。 | `verified` |
| 市场源(market_sources) | `dt` | kpl_rise_fall_limit_down_stock_count | KPL RiseFallAnalysis 的市场当日跌停股票数；精确响应路径为 kpl_broken_ratio.__raw_response__.info[0][1]。与同批 MoodNumCount.DTJS 对应的 dt_num 24/24 相同。 | `verified` |
| 市场源(market_sources) | `dt_ever` | kpl_rise_fall_ever_limit_down_count | KPL RiseFallAnalysis 市场情绪当日股票列表中“曾跌停”类别的股票数；不推断该类别的精确触及窗口、筛选阈值或名单规则。 | `verified` |
| 市场源(market_sources) | `dt_num` | kpl_rise_fall_limit_down_stock_count | 开盘啦 MoodNumCount.list.DTJS 跌停股票家数的整数归一化输出。项目适配器路径为 kpl_up_down.dt_num；不据此确认证券全集、特殊证券处理、精确刷新时点或来源实际数据日期。 | `verified` |
| 市场源(market_sources) | `errcode` | kpl_response_error_code | 开盘啦上游 JSON 响应信封中的错误码。当前适配器以字符串 "0" 作为成功条件；缺失或非 "0" 进入错误处理分支。非零编码的具体含义未确认。 | `verified` |
| 市场源(market_sources) | `institution_add` | kpl_sector_institution_position_change_amount | 开盘啦精选板块按季度报告更新的机构持仓增减金额；正值表示增仓，负值表示减仓。未确认本响应值对应的具体报告期、原始单位、机构范围或汇总算法。 | `verified` |
| 市场源(market_sources) | `kpl_broken_ratio.broken_ratio` | kpl_rise_fall_limit_up_broken_ratio | 开盘啦 RiseFallAnalysis 的涨停破板率。25个保留期原始响应中，info[0][4] 均与 info[0][5] / (info[0][0] + info[0][5]) × 100 按响应显示精度四舍五入后完全一致。开盘啦官方文章将“今日涨停破板率”作为涨停情绪指标；公式是本项目对保留样本的经验归纳，不声称官方公布了计算公式。此结论只适用于精确路径 kpl_broken_ratio.broken_ratio，不外推到 MoodNumCount.bl。 | `verified` |
| 市场源(market_sources) | `kpl_up_down.__raw_response__.list.color` | kpl_moodnumcount_turnover_change_direction_code | 在项目固定请求版本 VerSion=5.23.0.4 / apiv=w44 下，MoodNumCount.list.color 是与同响应 list.bl 对应的方向/颜色码：12 个完整盘后响应中，1 均对应 bl>0（8 批），2 均对应 bl<0（4 批）。这是来源内经验定义，不是官方公布的键级契约；未观察到 bl=0 或其他代码，不定义其映射，也不外推其他接口版本。此码不是独立成交额指标，KPL 响应日期仍未确认。 | `verified` |
| 市场源(market_sources) | `kpl_up_down.broken_ratio` | kpl_market_total_turnover_change_pct | 开盘啦 MoodNumCount.list.bl 在本项目当前适配器请求版本 VerSion=5.23.0.4 / apiv=w44 下表示全市场成交金额相对前一交易日的百分比变动，按 (qscln / q_zrcs - 1) × 100 计算并保留两位小数。项目保留期内 25 个完整同响应批次均精确符合。第三方旧版本 w43 / 5.22.0.2 示例存在无法按此公式解释的值；本定义限于本项目当前固定版本，不声称是开盘啦公开字段契约或跨版本恒定语义。该完整路径不是 RiseFallAnalysis 涨停破板率路径。 | `verified` |
| 市场源(market_sources) | `kpl_up_down.fall_num` | kpl_market_fall_stock_count | 开盘啦 MoodNumCount.list.XDJS 在复合采集器中的适配输出 market_sources.kpl_up_down.fall_num；含义为 KPL 市场下跌股票家数。只确认该完整 KPL 子接口路径的下跌计数角色，不确认证券全集、停牌/平盘处理、特殊证券规则或精确统计时点。 | `verified` |
| 市场源(market_sources) | `kpl_up_down.rise_num` | kpl_market_rise_stock_count | 开盘啦 MoodNumCount.list.SZJS 在复合采集器中的适配输出 market_sources.kpl_up_down.rise_num；含义为 KPL 市场上涨股票家数。只确认该完整 KPL 子接口路径的上涨计数角色，不确认证券全集、停牌/平盘处理、特殊证券规则或精确统计时点。 | `verified` |
| 市场源(market_sources) | `limit_time` | limit_time | 涨停时间；值为 Unix 秒时间戳。首次封板或末次封板口径未由本证据单独确认。 | `verified` |
| 市场源(market_sources) | `limit_up_board` | cls_market_limit_up_ladder | 财联社市场情绪接口返回的涨停梯队结构，含一板、二板、三板、高度板分组的股票数及各组晋级率。7个批次中各组count之和等于同日官方涨停股数，二板及以上count之和等于官方连板股数；相邻样本支持continuous_rate表示梯队晋级率。高度板精确门槛和晋级率精确取整/过滤算法尚未确认。 | `verified` |
| 市场源(market_sources) | `main_buy` | kpl_sector_main_buy | 开盘啦精选板块实时榜中的主力买入金额，对应响应数组 row[7]；保留样本值均为正。底层金额单位未确认。 | `verified` |
| 市场源(market_sources) | `main_inflow` | kpl_sector_main_net | 开盘啦精选板块实时排名主力净额；正值表示净流入，负值表示净流出。底层金额单位未确认。 | `verified` |
| 市场源(market_sources) | `main_sell` | kpl_sector_main_sell | 开盘啦精选板块实时榜中的主力卖出金额，对应响应数组 row[8]；保留样本的原始响应值均为负。底层金额单位未确认。 | `verified` |
| 市场源(market_sources) | `market_degree` | cls_market_emotion_heat_score | 财联社 market_emotion 响应中的市场热度/情绪程度评分，原始路径为 cls_market_emotion.market_degree，原值以整数字符串返回。固定版本 Levistock 0.1.8 的包装文档将其标为 0–100 市场热度，但这不是财联社公开的正式量表。保留期 31 个归档值为 7–99；其中 3 个通过同响应统计锚定到官方日期的样本，分值 22、99、8 分别与财联社同日的低迷、升温、低迷情绪描述一致（3/3）。因此确认其基本角色为市场情绪/热度评分。财联社公开公式、正式分值边界与阈值、组成维度及刷新时点未确认；不外推其他提供方同名字段或普遍来源日期规则。 | `verified` |
| 市场源(market_sources) | `one_word` | one_word | 开盘红 KPH 涨停天梯返回的“大单一字”平台标记；1=是，0=否。仅确认标签和编码，具体金额门槛及判定算法未公开。 | `verified` |
| 市场源(market_sources) | `pe_next` | kpl_sector_pe_next | 开盘啦精选板块 Type=1 的明PE字段；接口逆向文档将同一响应 row[16] 标为该标签，本项目适配器将此槽位映射至 pe_next。预测定义与期限、成分聚合算法、单位及来源数据日期未确认。 | `verified` |
| 市场源(market_sources) | `pe_now` | kpl_sector_pe_now | 开盘啦精选板块 Type=1 的今PE字段；接口逆向文档将同一响应 row[15] 标为该标签，本项目适配器将此槽位映射至 pe_now。静态/动态/TTM 口径、成分聚合算法、单位及来源数据日期未确认。 | `verified` |
| 市场源(market_sources) | `performance` | cls_prev_limit_up_next_day_avg_return | 财联社市场情绪响应中的昨日涨停股次日平均涨跌幅/表现值；精确证券范围、过滤规则和计算口径尚未公开。 | `verified` |
| 市场源(market_sources) | `plate_rotation_matrix.plates[].cells[].color` | duanxianxia_kaipan_plate_strength_display_color | 项目当前 from=kaipan 的板块矩阵中，color 是与同一日期单元格 value 配对的 HTML 显示颜色 token；适配器从 <span style='color:red\|green'> 提取。保留期合格盘后样本中，red 对应 value>0，green 对应 value<0。它说明所见矩阵值的正负显示，不定义强度算法或单位；来源族身份保持未确认。样本未观察到零值或其他颜色。 | `verified` |
| 市场源(market_sources) | `plate_rotation_matrix.plates[].cells[].date` | plate_rotation_matrix_cell_date_label | 板块轮动矩阵单元对应列的日期标签；适配器将同索引 dates[i] 复制为 cells[i].date。它不代表采集运行日、目录目标数据日或 market_sources 整体的来源实际数据日。 | `verified` |
| 市场源(market_sources) | `plate_rotation_matrix.plates[].cells[].value` | duanxianxia_kaipan_plate_strength_score | 短线侠板块轮动矩阵 from=kaipan 模式下的开盘啦精选板块强度分值，用于同一日期的板块强弱比较和排序。开盘啦官方将板块强度说明为由权重股、涨停数量、人气、成交额和市场情绪等多维形成的指标；具体公式与单位未公开。与日期锚定的 KPL Type=5 strength 在两日 18 个重叠板块上排序一致，但原始数值存在差异，故本字段不声明与 KPL strength 逐值等价。 | `verified` |
| 市场源(market_sources) | `popular` | popular | 开盘红 KPH 涨停天梯返回的“有人气”平台标记；1=是，0=否。仅确认标签和编码，具体人气计算/筛选规则未公开；不是数值人气分数或排名。 | `verified` |
| 市场源(market_sources) | `prev_amount_wan` | kpl_previous_session_market_total_turnover_amount | KPL MoodNumCount.list.q_zrcs 返回的前一交易日全市场成交金额。7个来源日期可独立确认的批次均能与其前一交易日公开全市场成交额或相邻 KPL MoodNumCount.list.qscln 对应；两项公开整数成交额与字段值的差异未解释，保留为来源口径或精度残差。原始整数按万元解释。 | `verified` |
| 市场源(market_sources) | `preview_balance` | cls_shsz_forecast_turnover_amount | CLS 市场情绪响应中的当日预测量能/成交额文本；固定版 levistock 0.1.8 将该字段描述为“今日预测量能”。保留期 31 个收盘观察均与同响应的实际成交额字段 shsz_balance 逐字相同，31 条财联社同日收评验证收盘值。盘前/盘中预测值、预测准确率和收敛时点尚未核实。 | `verified` |
| 市场源(market_sources) | `preview_balance_change_px` | cls_shsz_forecast_turnover_change_amount | CLS 市场情绪响应中的预测量能较上一交易日变化额文本；固定版 levistock 0.1.8 将该字段描述为预测量能较上日变化。保留期 31 个收盘观察均与同响应的实际成交额变化字段 shsz_balance_change_px 逐字相同，31 条财联社同日收评验证收盘方向和金额。盘前/盘中预测值、公式及收敛时点尚未核实。 | `verified` |
| 市场源(market_sources) | `profit_ratio` | cls_prev_limit_up_next_day_positive_close_ratio | 财联社市场情绪响应中，昨日涨停股次日收盘上涨的比例；精确证券范围、过滤规则、分母和显示/取整规则尚未公开。 | `verified` |
| 市场源(market_sources) | `q_zrcs` | kpl_previous_session_market_total_turnover_amount | KPL MoodNumCount.list.q_zrcs 返回该响应对应市场日前一交易日的全市场成交金额。8个有独立来源日期见证的保留批次均支持该关系；原始整数按万元解释。部分相邻批次间以同一 KPL 源的前一日 qscln 对照，公开金额对照的差异按原显示精度保留，不推断未验证的证券范围或残差成因。 | `verified` |
| 市场源(market_sources) | `qscln` | kpl_market_total_turnover_amount | KPL MoodNumCount.list.qscln 返回的全市场成交金额。8个有独立来源日期见证的保留批次与公开收盘成交额支持该释义；原始整数按万元解释。历史样本最大差异为1.3967亿元（2026-11-18，相对差异0.01012%），原因未查明并保留为来源口径或精度残差。2026-11-27公开披露精度较粗，原始值与披露量级相符，不称作精确相等。结论不外推到更细证券类别范围。 | `verified` |
| 市场源(market_sources) | `shsz_balance` | cls_shsz_turnover_amount | 财联社市场情绪响应中的沪深两市成交额字段，保留接口原貌的金额文本（本轮收盘样本以“万亿”表示）；26个可用批次均与财联社同日收盘报道的金额相符。 | `verified` |
| 市场源(market_sources) | `shsz_balance_change_px` | cls_shsz_turnover_change_amount | 财联社市场情绪响应中的沪深两市成交额较上一交易日的有符号变化金额文本；正值表示放量，负值表示缩量。 | `verified` |
| 市场源(market_sources) | `speed` | kpl_sector_speed | 开盘啦精选板块 Type=1 的涨速字段；接口逆向文档将同一响应 row[4] 标为该标签，本项目适配器将此槽位映射至 speed。具体统计窗口、计算公式、单位及刷新时点未确认。 | `verified` |
| 市场源(market_sources) | `strength` | kpl_sector_strength_value | 开盘啦精选板块强度综合数值；开盘啦官方说明其由板块权重个股、涨停数量、人气、成交额及市场情绪等多维度综合形成，用于比较板块强度。具体公式与计量单位未公开。 | `verified` |
| 市场源(market_sources) | `strong` | kpl_market_sentiment_score | ChangeStatistics 返回的市场情绪指标分值。21 个成功保留响应均为 0–100 范围内整数；具体公式、归一化方法和刷新规则未公开，不解释为百分比或概率。 | `verified` |
| 市场源(market_sources) | `tip` | kpl_market_sentiment_guidance_text | ChangeStatistics 响应返回的市场情绪指标解释提示文本，说明高于 75 与低于 25 时的观察方向；它是说明文字，不是逐日统计值。 | `verified` |
| 市场源(market_sources) | `total_amount_wan` | kpl_market_total_turnover_amount | KPL MoodNumCount.list.qscln 返回的全市场成交金额。保留期内7个来源日期由同响应涨跌家数与公开收盘数据独立确认的批次，均与公开沪深及北交所成交额合计接近；原始整数按万元解释。最大差异为1.3967亿元（2026-11-18，相对差异0.01012%），原因未查明并保留为来源口径或精度残差。该结论不外推到更细的证券类别范围。 | `verified` |
| 市场源(market_sources) | `total_value` | kpl_sector_total_value | 开盘啦精选板块 Type=1 的总市值字段；接口逆向文档将同一响应 row[13] 标为该标签，本项目适配器将此槽位映射至 total_value。成分范围、汇总算法、单位及来源数据日期未确认。 | `verified` |
| 市场源(market_sources) | `up_open_num` | cls_market_failed_seal_stock_count | 财联社市场情绪接口在全市场收盘统计中所列封板未遂股票数（项目旧注释称“炸板”）；不据此推定该计数的特殊证券过滤规则。 | `verified` |
| 市场源(market_sources) | `up_open_ratio` | cls_prev_limit_up_next_day_high_open_ratio | 财联社市场情绪响应中的昨日涨停股次日高开比例；高开的精确价格条件、证券范围、过滤规则和分母尚未公开。 | `verified` |
| 市场源(market_sources) | `up_ratio` | cls_market_seal_rate_pct | 财联社市场情绪接口的全市场封板率；财联社官方涨停分析明确将该比率标注为不含ST股、退市股。7个批次与同日公布比例吻合，且数值均与涨停数除以涨停数加封板未遂数后的整数百分点一致；精确过滤集合和服务端舍入算法未由接口契约确认。 | `verified` |
| 市场源(market_sources) | `up_ratio_num` | cls_market_limit_up_stock_count | 财联社市场情绪接口在全市场收盘统计中所列涨停股票数；与同日财联社官方涨停分析公布的涨停数在7个可用批次中逐值一致。 | `verified` |
| 市场源(market_sources) | `vol_ratio` | kpl_sector_volume_ratio | 开盘啦精选板块榜单的板块量比值。精确接口为 RealRankingInfo / ZhiShuRanking / ZSType=7，项目适配器将响应 row[9] 映射至 vol_ratio。具体计算公式、参照时段、板块聚合方式和来源数据日期未确认。 | `verified` |
| 市场源(market_sources) | `zt` | kpl_rise_fall_limit_up_stock_count | KPL RiseFallAnalysis 的市场当日涨停股票数；精确响应路径为 kpl_broken_ratio.__raw_response__.info[0][0]。与同批 MoodNumCount 计数及项目涨停明细行数 24/24 相同。 | `verified` |
| 市场源(market_sources) | `zt_natural` | kpl_rise_fall_natural_limit_up_count | KPL RiseFallAnalysis 市场情绪当日股票列表中“自然涨停（非一字板）”类别的股票数；不定义类别的服务端筛选算法。 | `verified` |
| 市场源(market_sources) | `zt_num` | kpl_market_limit_up_count | 开盘啦 MoodNumCount.list.ZTJS 涨停股票家数的整数归一化输出。项目适配器路径为 kpl_up_down.zt_num；不据此确认证券全集、特殊证券处理、精确刷新时点或来源实际数据日期。 | `verified` |
| 开盘啦(kpl) | `Day` | kpl_market_sentiment_response_date | ChangeStatistics 响应附带的统计日期标签（YYYY-MM-DD）。它只确认该端点返回的日期文本，不单独证明来源实际数据日或可用作日期继承锚。 | `verified` |
| 开盘啦(kpl) | `ZTJS` | kpl_market_limit_up_count | MoodNumCount.list.ZTJS 对应的市场当日涨停股票家数；项目归一化字段为 kpl_up_down.zt_num。 | `verified` |
| 开盘啦(kpl) | `date` | kpl_market_broken_ratio_response_date | RiseFallAnalysis 响应附带的统计日期标签（YYYY-MM-DD）；不单独证明该来源的实际数据日契约。 | `verified` |
| 开盘啦(kpl) | `df_num` | kpl_market_large_drawdown_stock_count | 开盘啦市场情绪功能中的大幅回撤个股数，用于观察追涨后的亏钱效应。它不是跌停家数；大幅回撤的具体阈值和证券范围未公开。 | `verified` |
| 开盘啦(kpl) | `strong` | kpl_market_sentiment_score | ChangeStatistics 返回的市场情绪指标分值。21 个成功保留响应均为 0–100 范围内整数；具体公式、归一化方法和刷新规则未公开，不解释为百分比或概率。 | `verified` |
| 开盘啦(kpl) | `tip` | kpl_market_sentiment_guidance_text | ChangeStatistics 响应返回的市场情绪指标解释提示文本，说明高于 75 与低于 25 时的观察方向；它是说明文字，不是逐日统计值。 | `verified` |
| 开盘啦(kpl_limit_up_detail) | `amount` | amount | 开盘啦 KPL DailyLimitPerformance 当日成交额；原值为人民币元。 | `verified` |
| 开盘啦(kpl_limit_up_detail) | `amplitude` | amplitude | 当日振幅=(当日最高价-最低价)/前一交易日收盘价×100% | `verified` |
| 开盘啦(kpl_limit_up_detail) | `main_inflow` | kpl_limit_up_stock_net_inflow | KPL DailyLimitPerformance 个股涨停明细中的主力净额；同一记录等于主力买入额与主力卖出额之和，卖出分量以负值表示。 | `verified` |
| 开盘啦(kpl_limit_up_detail) | `raw_columns.col_15` | limit_up_streak_count | 当前连续涨停板数（当前连板数）；不是 N 天 M 板标签中的窗口涨停次数 M | `verified` |
| 开盘啦(kpl_limit_up_detail) | `raw_columns.col_16` | has_intraday_limit_up_break | 涨停个股在当日是否曾发生炸板的二值状态标记（1=东财官方涨停股池“炸板次数”>0，0=炸板次数=0）。2026-11-12、11-16、11-17 三个完整数据日全量逐股对照 106/106 命中；不代表炸板次数或具体时点，也不等同于进入东财“炸板股池”。开盘啦未公开该原始列标签，这是实证释义，不是 KPL 官方接口契约。 | `verified` |
| 开盘啦(kpl_limit_up_detail) | `raw_columns.col_17` | amplitude | 当日振幅=(当日最高价-最低价)/前一交易日收盘价×100% | `verified` |
| 开盘啦(kpl_limit_up_detail) | `raw_columns.col_18` | kpl_limit_up_sequence_label | 开盘啦涨停表现列表的描述性板数标签；保留样本非空值均形如 `N天M板` 或 `N连板`。这只是 KPL 自身的文字标签，不与 KPH 的 limit_tag/limit_count 建立等价。 | `verified` |
| 开盘啦(kpl_limit_up_detail) | `raw_columns.col_19` | sector_code | 开盘啦 KPL DailyLimitPerformance 涨停明细 row[19] 的板块代码；具体分类体系与层级未由官方接口文档确认。 | `verified` |
| 开盘啦(kpl_limit_up_detail) | `raw_columns.col_20` | kpl_category_limit_up_stock_count | 同一来源交易日内，按 raw_columns.col_19 分类代码分组后，该代码对应的 KPL DailyLimitPerformance 涨停梯队返回记录数（采集器合并 PidType=1..5 响应）；不确认 col_19 的具体分类体系/层级，也不等同于 KPH 或开盘红的同名计数 | `verified` |
| 开盘啦(kpl_limit_up_detail) | `raw_columns.col_21` | price | 现价（元；数据日收盘后采集时对应当日收盘价） | `verified` |
| 开盘啦(kpl_limit_up_detail) | `seal_amount` | kpl_limit_up_seal_amount | KPL DailyLimitPerformance 个股涨停明细中的封单金额；单位为人民币元。该历史接口的具体采样时点和封单统计口径未公开。 | `verified` |
| 开盘啦(kpl_limit_up_detail) | `turnover_real` | kpl_limit_up_turnover_rate_pct | 开盘啦 KPL DailyLimitPerformance 涨停记录的换手率，单位百分比。来源标签及同股同日样本支持该角色；具体股本筛选和更新时间未确认，不等同于其他接口的换手率。 | `verified` |
| 开盘啦(kpl_limit_up_detail) | `zt_time` | kpl_limit_up_event_time | KPL DailyLimitPerformance 个股涨停明细所记录的涨停时间；原值为 Unix 秒，按北京时间 UTC+8 显示。首次触板/最终封板选点规则未公开。 | `verified` |
| 开盘啦(kpl_w8) | `Day` | w8_response_data_date | W8 响应标示的目标数据日期，与请求 Date 参数一致；不代表自然采集日。 | `verified` |
| 开盘啦(kpl_w8) | `actual_float_mv` | actual_float_mv | 开盘啦 W8 按其自身口径统计的实际流通市值，单位元；历史样本支持其由收盘价乘以该来源纳入的实际流通股数形成。股东纳入/排除规则及股本更新时点未确认，不等同于已验证的交易所指数自由流通量口径。 | `verified` |
| 开盘啦(kpl_w8) | `board_tag` | board_tag | 个股所属题材/概念标签列表 | `verified` |
| 开盘啦(kpl_w8) | `circ_mv` | circ_mv | 该请求数据日的流通市值，即当日收盘价 × 当日非限售普通股数量；接口以整数元返回，尾数处理规则未确认。 | `verified` |
| 开盘啦(kpl_w8) | `close_seal_amount` | close_seal_amount | 该历史 W8 Type=0 请求数据日的收盘封单金额，单位元；留存样本中正值与收盘仍封在涨停价相符。具体采样时点、收盘集合竞价期间的快照规则未公开。 | `verified` |
| 开盘啦(kpl_w8) | `limit_pattern_text` | limit_pattern_text | 涨停板阶段/梯队文本标签（如“首板”“连板”）；不确认 N 日统计窗口或完整取值。 | `verified` |
| 开盘啦(kpl_w8) | `main_net` | main_net | 主力净额（主力买入额 + 主力卖出额；卖出额为负值） | `verified` |
| 开盘啦(kpl_w8) | `max_seal_amount` | max_seal_amount | 该历史 W8 Type=0 请求数据日的个股日内最大封单金额，单位元；不同于收盘封单金额。峰值采样频率、观察窗口和服务端聚合细节未公开。 | `verified` |
| 开盘啦(kpl_w8) | `net_flow_ratio` | net_flow_ratio | 净流占比 = 同条 W8 记录 main_net / 同条 W8 记录 actual_float_mv × 100%；按百分数保留两位小数。此裁决确认公式关系，不确认 actual_float_mv 位置 [10] 的经济口径。 | `verified` |
| 开盘啦(kpl_w8) | `period_change` | period_change | 该 Type=0 全日历史请求数据日的开盘至收盘涨跌幅，按 (收盘价÷当日开盘价－1)×100% 表示；其他区间或盘中刷新口径未确认。 | `verified` |
| 开盘啦(kpl_w8) | `real_turnover_rate` | real_turnover_rate | 该请求数据日以开盘啦口径实际流通股数为分母的换手率，单位百分比；实际流通股东筛选、尾数处理和盘中算法未公开。 | `verified` |
| 开盘啦(kpl_w8) | `sell_flow_ratio` | sell_flow_ratio | 卖流占比 = −同条 W8 记录 main_sell / 同条 W8 记录 actual_float_mv × 100%；按百分数保留两位小数。此裁决确认公式关系，不确认 actual_float_mv 位置 [10] 的经济口径。 | `verified` |
| 开盘啦(kpl_w8) | `total_mv` | total_mv | 该请求数据日的总市值，按当日收盘价 × 已发行总股本计算；接口返回整数元，尾数处理规则未确认。 | `verified` |
| 开盘啦(kpl_w8) | `turnover_pct` | turnover_pct | 该请求数据日以普通流通股数为分母的换手率，单位百分比；该结论不外推到盘中更新与精确舍入规则。 | `verified` |
| 开盘啦(kpl_w8) | `vol_ratio` | vol_ratio | 该请求数据日的盘后量比，无量纲；合格样本符合当日成交量÷前五个交易日平均日成交量，未证明盘中折算。 | `verified` |
| 开盘红 | `industry_id` | industry_id | 开盘红 KPH HisDaBanList 涨停记录关联的内部分类/板块 ID。观测到的值对应行业类及题材/概念类板块；完整分类体系、层级和目录未公开。本释义不表示它属于任何外部标准行业体系，也不表示与 get_zttt.plate_code 逐条等价。 | `verified` |
| 开盘红 | `industry_limit_up_count` | kph_industry_limit_up_count | 按开盘红接口自身 industry_id 分类关联的当日涨停股票家数。统计集合及行业分类体系未公开；部分值不等于本接口当前完整分页响应内该分类的记录数，不外推为全市场完整行业总数。 | `verified` |
| 开盘红 | `limit_count` | limit_count | 开盘红 KPH HisDaBanList 连板标签中的板数分量：首板=1、N连板=N、N天M板=M；N天M板窗口算法未确认。 | `verified` |
| 开盘红 | `limit_tag` | limit_tag | 开盘红 KPH HisDaBanList 涨停记录的板型描述文本；已观察到首板、N连板和N天M板，不推断 N天M板的统计窗口算法。 | `verified` |
| 开盘红 | `limit_time` | limit_time | 开盘红 KPH HisDaBanList 涨停时间，原始值为 Unix 秒；不区分首次封板、末次封板或其他展示口径。 | `verified` |
| 开盘红 | `market_cap` | kph_limit_up_float_market_value | 开盘红 KPH HisDaBanList 涨停记录的流通市值金额，单位元。与同日收盘价推得的股数跨日稳定，接近自由流通股本；具体股本筛选口径未确认，不等同于通达信自由流通市值。 | `verified` |
| 开盘红 | `open_time` | — | 开板时间；AxData 0.1.4 将原始 row[7] 映射为时间戳；370 组样本均为 0，暂无非零值核验 | `unverified` |
| 开盘红 | `reason` | limit_up_reason | 开盘红 KPH HisDaBanList 涨停记录关联的原因文本；只确认来源内展示角色，不推断原因生成算法或与其他来源文本等价。 | `verified` |
| 开盘红 | `seal_amount` | seal_amount | 开盘红 KPH HisDaBanList 涨停记录的封单金额，单位元。与同股同日通达信封单额高度接近；具体计算时点和残差原因未确认。 | `verified` |
| 开盘红 | `themes` | themes | 开盘红 KPH HisDaBanList 涨停记录关联的题材/概念标签文本；不推断标签覆盖、排序或更新规则。 | `verified` |
| 开盘红 | `turnover` | amount | 开盘红 KPH HisDaBanList 单只证券当日成交额，单位人民币元。与同日通达信成交额高度接近；残差原因未确认，不表示来源可替代。 | `verified` |
| 开盘红 | `turnover_rate` | kph_limit_up_turnover_rate_pct | 开盘红 KPH HisDaBanList 涨停记录的换手率，数值单位为百分比。结合该记录市值与收盘价推算成交量与公开数据接近；具体分母和统计细节未确认。 | `verified` |
| 开盘红(Levistock适配) | `GetPlateInfo_w38.HisLimitResumption.list[].StockList[][16]` | reason_short | 开盘红 KPH HisLimitResumption 历史涨停记录中的简短原因标签文本；只确认文本角色，不推断分类全集、排序或事实准确性。 | `verified` |
| 开盘红(Levistock适配) | `GetPlateInfo_w38.HisLimitResumption.list[].StockList[][17]` | reason_detail | 开盘红 KPH HisLimitResumption 历史涨停记录中的详细原因说明文本；只确认文本角色，不表示说明中的事实已逐条核实。 | `verified` |
| 开盘红(Levistock适配) | `GetPlateInfo_w38.HisLimitResumption.list[].StockList[][6]` | limit_time | 涨停时间；原始值是 Unix 秒时间戳。仅确认时间指标与时间戳表示，不区分首次封板、末次封板或其他平台展示口径。 | `verified` |
| 开盘红(Levistock适配) | `buy_amount` | buy_amount / sell_amount | 待破解 | `unverified` |
| 开盘红(Levistock适配) | `dt` | kph_market_limit_down_stock_count | 开盘红 KPH market_emotion_kph 返回的跌停股票总数。保留样本满足 dt = sjdt + stdt；具体证券全集和跌停判定口径未公开。 | `verified` |
| 开盘红(Levistock适配) | `fall_dist` | kph_market_fall_interval_stock_count_distribution | 开盘红 KPH market_emotion_kph 适配器输出的下跌区间计数映射；每个上游负向区间键对应的值为该区间股票数。三批保留响应的分箱计数之和均等于同响应已验证的下跌总数减去跌停数。精确区间边界、键是否表示跌幅百分点、证券全集、特殊证券处理及统计时点未由 KPH 官方资料确认；不将整数键解释为具体百分比区间。 | `verified` |
| 开盘红(Levistock适配) | `flat` | kph_market_flat_stock_count | 开盘红 KPH market_emotion_kph 返回的平盘股票计数；仅确认此精确适配路径的字段角色，不定义 KPH 官方字段契约、统计证券范围或判平阈值。 | `verified` |
| 开盘红(Levistock适配) | `industry_id` | industry_id | 开盘红 KPH HisDaBanList 涨停记录关联的内部分类/板块 ID。观测到的值对应行业类及题材/概念类板块；完整分类体系、层级和目录未公开。本释义不表示它属于任何外部标准行业体系，也不表示与 get_zttt.plate_code 逐条等价。 | `verified` |
| 开盘红(Levistock适配) | `industry_zt` | kph_industry_limit_up_count | 按开盘红接口自身 industry_id 分类关联的当日涨停股票家数。统计集合及行业分类体系未公开；部分值不等于本接口当前完整分页响应内该分类的记录数，不外推为全市场完整行业总数。 | `verified` |
| 开盘红(Levistock适配) | `limit_count` | limit_count | 开盘红 KPH HisLimitResumption 中与涨停板描述配套的板数值：“首板”=1、“N连板”=N、“N天M板”=M。N天M板 中的 M 是该标签所表示的板数，不据此称为当前连续连板高度；窗口算法未确认。 | `verified` |
| 开盘红(Levistock适配) | `limit_tag` | limit_tag | 开盘红 KPH HisLimitResumption 响应中的涨停板描述文本；样本形式为“首板”“N连板”“N天M板”。只确认已观察到的标签形式，不推断 N天M板 的统计窗口算法。 | `verified` |
| 开盘红(Levistock适配) | `limit_time` | limit_time | 涨停时间；值为 Unix 秒时间戳。首次封板或末次封板口径未由本证据单独确认。 | `verified` |
| 开盘红(Levistock适配) | `q_zrcs` | 前一交易日沪深两市合计成交额 | 固定 Levistock 0.1.8 KPH 适配输出中，对应请求交易日之前一个 A 股交易日的沪深两市合计成交额；保留样本与公开统计对应，不含北交所成交额。“前一日”按交易日历，不按自然日减一天。观察到的原始响应整数单位为万元。样本只支持请求日期对齐的语义核验，不证明 KPH 独立来源实际数据日。 | `verified` |
| 开盘红(Levistock适配) | `qscln` | 沪深两市合计成交额 | 固定 Levistock 0.1.8 KPH 适配输出中，对应请求交易日的沪深两市合计成交额；保留样本与公开统计对应，不含北交所成交额。观察到的原始响应整数单位为万元。该结论不确认开盘红官方 API schema、字段底层来源、独立来源实际数据日或未观察到的市场类别口径。 | `verified` |
| 开盘红(Levistock适配) | `rise_dist` | kph_market_rise_interval_stock_count_distribution | 开盘红 KPH market_emotion_kph 适配器输出的上涨区间计数映射；每个上游正向区间键对应的值为该区间股票数。三批保留响应的分箱计数之和均等于同响应已验证的上涨总数减去涨停数。精确区间边界、键是否表示涨幅百分点、证券全集、特殊证券处理及统计时点未由 KPH 官方资料确认；不将整数键解释为具体百分比区间。 | `verified` |
| 开盘红(Levistock适配) | `s_zrcs` | 前一交易日沪市成交额 | 固定 Levistock 0.1.8 KPH 适配输出中，对应请求交易日之前一个 A 股交易日的沪市成交额；“前一日”按交易日历，不按自然日减一天。观察到的原始响应整数单位为万元。样本只支持请求日期对齐的语义核验，不证明 KPH 独立来源实际数据日。 | `verified` |
| 开盘红(Levistock适配) | `sell_amount` | buy_amount / sell_amount | 待破解 | `unverified` |
| 开盘红(Levistock适配) | `sign` | kph_market_popularity_assessment_text | 开盘红 KPH market_emotion_kph 返回的市场人气判断文字标签；保留样本出现“市场人气高涨”“市场人气一般”“市场人气低迷”。仅确认此精确适配路径的文字标签角色，不定义标签阈值、算法、统计范围或来源实际数据日。 | `verified` |
| 开盘红(Levistock适配) | `sjdt` | kph_market_non_st_limit_down_stock_count | 开盘红 KPH market_emotion_kph 返回的非 ST 跌停股票计数。保留的三批样本中与 stdt 共同构成 dt；仅确认 KPH 路径字段角色，不确认证券全集、ST 识别规则或跌停判定细则。 | `verified` |
| 开盘红(Levistock适配) | `sjzt` | kph_market_non_st_limit_up_stock_count | 开盘红 KPH market_emotion_kph 返回的非 ST 涨停股票数；这是 KPH 路径的范围限定释义，不推断 ST 名单生成规则或其他来源的统计全集。 | `verified` |
| 开盘红(Levistock适配) | `stdt` | kph_market_st_limit_down_stock_count | 开盘红 KPH market_emotion_kph 返回的 ST 跌停股票计数。保留的三批样本中与 sjdt 共同构成 dt；仅确认 KPH 路径字段角色，不确认证券全集、ST 识别规则或跌停判定细则。 | `verified` |
| 开盘红(Levistock适配) | `stzt` | kph_market_st_limit_up_stock_count | 开盘红 KPH market_emotion_kph 返回的 ST 涨停股票计数。保留的三批样本中与已定案 sjzt 相加等于 zt；仅确认 KPH 路径字段角色，不确认 ST 识别规则或涨停判定细则。 | `verified` |
| 开盘红(Levistock适配) | `szln` | 沪市成交额 | 固定 Levistock 0.1.8 KPH 适配输出中，对应请求交易日的沪市成交额；观察到的原始响应整数单位为万元。该结论不确认开盘红官方 API schema、字段底层来源、独立来源实际数据日或更细的统计范围。 | `verified` |
| 开盘红(Levistock适配) | `themes` | themes | 开盘红 KPH HisLimitResumption 涨停记录关联的题材/概念标签文本；只确认标签角色，不推断概念库、更新时间、排序或成员覆盖规则。 | `verified` |
| 开盘红(Levistock适配) | `zt` | kph_market_limit_up_stock_count | 开盘红 KPH market_emotion_kph 返回的涨停股票总数。保留样本满足 zt = sjzt + stzt；具体证券全集和涨停判定口径未公开。 | `verified` |
| 新浪(hq.sinajs) | `[12]` | [12] | 买二档委托数量；是单一数量槽，不含买二报价。 | `verified` |
| 新浪(hq.sinajs) | `[2]` | [2] | 新浪即时报价的前收基准价；普通交易日为上一交易日收盘，已核现金分红除息日为除息参考价，并非上一交易日实际收盘。 | `verified` |
| 新浪(hq.sinajs) | `[32]` | quote_trading_status_code | 新浪实时行情交易状态码。本次保留样本中 00 表示常规交易状态（439/439 条均有正成交量）；03 表示停牌（唯一样本与发行人停牌公告、独立行情标记一致）。只确认已观察的 00、03，不外推未观察代码。 | `verified` |
| 新浪(扩展API) | `ask` | sina_option_ask | 新浪期权 CON_OP 原始响应第 3 列（从 0 开始）对应卖一价。仅确认期权参考字段角色，项目股票池未采集期权；不推定原始单位或比例。 | `verified` |
| 新浪(扩展API) | `ask_vol` | sina_option_ask_vol | 新浪期权 CON_OP 原始响应第 4 列（从 0 开始）对应卖一量。仅确认期权参考字段角色，项目股票池未采集期权；不推定原始单位或比例。 | `verified` |
| 新浪(扩展API) | `bid` | sina_option_bid | 新浪期权 CON_OP 原始响应第 1 列（从 0 开始）对应买一价。仅确认期权参考字段角色，项目股票池未采集期权；不推定原始单位或比例。 | `verified` |
| 新浪(扩展API) | `bid_vol` | sina_option_bid_vol | 新浪期权 CON_OP 原始响应第 0 列（从 0 开始）对应买一量。仅确认期权参考字段角色，项目股票池未采集期权；不推定原始单位或比例。 | `verified` |
| 新浪(扩展API) | `delta` | sina_option_delta | 新浪期权 CON_SO 原始响应第 5 列（从 0 开始）对应Delta。仅确认期权参考字段角色，项目股票池未采集期权；不推定原始单位或比例。 | `verified` |
| 新浪(扩展API) | `gamma` | sina_option_gamma | 新浪期权 CON_SO 原始响应第 6 列（从 0 开始）对应Gamma。仅确认期权参考字段角色，项目股票池未采集期权；不推定原始单位或比例。 | `verified` |
| 新浪(扩展API) | `item_tongbi` | item_tongbi | 同一报表项目相对上年同期的变动率，以小数比例表示；例如 0.01959 表示增长 1.959%。空字符串表示没有可用同比值，数值 0 表示同比变化为 0。 | `verified` |
| 新浪(扩展API) | `item_value` | item_value | 指定报表类别、报告期及主体口径下的财务报表科目值，与同一行的 item_field / item_title 绑定；不同科目的量纲不统一。已核实金额项目以人民币元存档，基本每股收益以元/股存档。空字符串用于无科目代码的分组行，null 表示缺值，均不是数值 0。 | `verified` |
| 新浪(扩展API) | `iv` | sina_option_iv | 新浪期权 CON_SO 原始响应第 9 列（从 0 开始）对应隐含波动率。仅确认期权参考字段角色，项目股票池未采集期权；不推定原始单位或比例。 | `verified` |
| 新浪(扩展API) | `last` | sina_option_last | 新浪期权 CON_OP 原始响应第 2 列（从 0 开始）对应最新价。仅确认期权参考字段角色，项目股票池未采集期权；不推定原始单位或比例。 | `verified` |
| 新浪(扩展API) | `limit_down` | sina_option_limit_down | 新浪期权 CON_OP 原始响应第 11 列（从 0 开始）对应跌停价。仅确认期权参考字段角色，项目股票池未采集期权；不推定原始单位或比例。 | `verified` |
| 新浪(扩展API) | `limit_up` | sina_option_limit_up | 新浪期权 CON_OP 原始响应第 10 列（从 0 开始）对应涨停价。仅确认期权参考字段角色，项目股票池未采集期权；不推定原始单位或比例。 | `verified` |
| 新浪(扩展API) | `netamount` | netamount | 个股资金流记录中的净流入金额原始值（元；新浪帮助页展示单位为万元） | `verified` |
| 新浪(扩展API) | `open` | sina_option_open | 新浪期权 CON_OP 原始响应第 9 列（从 0 开始）对应开盘价。仅确认期权参考字段角色，项目股票池未采集期权；不推定原始单位或比例。 | `verified` |
| 新浪(扩展API) | `open_interest` | sina_option_open_interest | 新浪期权 CON_OP 原始响应第 5 列（从 0 开始）对应持仓量。仅确认期权参考字段角色，项目股票池未采集期权；不推定原始单位或比例。 | `verified` |
| 新浪(扩展API) | `prev_close` | sina_option_prev_close | 新浪期权 CON_OP 原始响应第 8 列（从 0 开始）对应昨收价。仅确认期权参考字段角色，项目股票池未采集期权；不推定原始单位或比例。 | `verified` |
| 新浪(扩展API) | `strike` | sina_option_strike | 新浪期权 CON_OP 原始响应第 7 列（从 0 开始）对应行权价。仅确认期权参考字段角色，项目股票池未采集期权；不推定原始单位或比例。 | `verified` |
| 新浪(扩展API) | `theory` | sina_option_theory | 新浪期权 CON_SO 原始响应第 15 列（从 0 开始）对应理论价值。仅确认期权参考字段角色，项目股票池未采集期权；不推定原始单位或比例。 | `verified` |
| 新浪(扩展API) | `theta` | sina_option_theta | 新浪期权 CON_SO 原始响应第 7 列（从 0 开始）对应Theta。仅确认期权参考字段角色，项目股票池未采集期权；不推定原始单位或比例。 | `verified` |
| 新浪(扩展API) | `trade` | trade | 个股资金流记录中 opendate 对应行的行情价格快照（元/股）；不能默认视为官方收盘价 | `verified` |
| 新浪(扩展API) | `turnover` | turnover | 换手率原始值（万分比；换算为百分数时原值除以100） | `verified` |
| 新浪(扩展API) | `vega` | sina_option_vega | 新浪期权 CON_SO 原始响应第 8 列（从 0 开始）对应Vega。仅确认期权参考字段角色，项目股票池未采集期权；不推定原始单位或比例。 | `verified` |
| 新浪(研报列表) | `date` | sina_research_report_publication_date | 新浪财经机构研报列表记录中标为“发布日期”的日期。它表示研报发布日期，不等同于财报报告期、报告正文所述事件日或本次列表响应的更新时间。 | `verified` |
| 新浪(研报列表) | `report_id` | sina_research_report_id | 新浪研报详情页 URL `/rptid/{id}/` 中的数字报告标识。 | `verified` |
| 沪深交易所 | `etf_sh.date` | sse_etf_scale_statistics_date | 上交所 ETF 规模统计记录中对应的统计日期（接口原始字段 STAT_DATE）。它是来源数据日期，不是目录目标数据日或采集运行日。 | `verified` |
| 沪深交易所 | `etf_sh.etf_type` | sse_etf_subcategory | 上交所 ETF 细分类型，由上交所 `ETF_TYPE` 原值提供；保留官方分类文本，不压缩成单市/跨市/跨境规则。 | `verified` |
| 沪深交易所 | `etf_sz.date` | szse_etf_current_scale_measurement_date | 深交所 ETF 列表中“当前规模（万份）”数值对应的统计日期，由官方列元数据 metadata.cols.dqgm 标题括号中的日期确定；不是列表页面日期、采集运行日或目录目标数据日。 | `verified` |
| 沪深交易所 | `etf_sz.fund_category` | szse_etf_investment_category | 深交所基金列表中 ETF 记录的投资类别，由官方响应字段 `tzlb` 提供；保留交易所返回的类别文本。该字段不同于同一响应的 `jjlb` 基金类别，也不同于上交所 ETF_TYPE 细分类型。 | `verified` |
| 沪深交易所 | `etf_sz.listing_date` | szse_etf_listing_date | 深交所基金列表中，该基金在深圳证券交易所开始上市交易的日期；不是基金合同生效日、募集成立日或公告日。 | `verified` |
| 沪深交易所 | `etf_sz.shares_10k` | szse_etf_current_scale_shares_10k | 深交所 ETF 列表“当前规模（万份）”列所报的 ETF 基金份额数值，由每条记录 dqgm 列的展示数值解析。该列对应日期由同一响应 metadata.cols.dqgm 标题中的括号日期确定；官方说明 T 日晚间更新的 T 日规模仅供参考，以 T+1 日早间更新的 T 日规模为准。此定义仅适用于 etf_sz 分支。 | `verified` |
| 沪深交易所 | `sse_e_interaction[].answer` | sse_e_interaction_company_reply_text | 上证 e 互动条目中上市公司的回复正文；指上市公司发布在平台上的回复，不代表上交所意见。 | `verified` |
| 沪深交易所 | `sse_e_interaction[].answer_time` | sse_e_interaction_answer_time | 上证 e 互动条目中上市公司回答的显示时间；仅在存在回答块时有值，项目解析后输出标准化时间。 | `verified` |
| 沪深交易所 | `sse_e_interaction[].asker` | sse_e_interaction_questioner_display_name | 上证 e 互动条目中提问者的页面显示名；平台可能使用匿名账号名，不代表已核实的真实身份。 | `verified` |
| 沪深交易所 | `zqdm` | zqdm / zqjc | 代码 / 简称 | `verified` |
| 沪深交易所 | `zqjc` | zqdm / zqjc | 代码 / 简称 | `verified` |
| 百度(baidu) | `ma10avgprice` | close_sma_10d | 当前及此前9条日K线的 close 值简单算术平均；字段显示精度为0.01元/股，半分钱边界舍入规则未核实。 | `verified` |
| 百度(baidu) | `ma20avgprice` | close_sma_20d | 当前及此前19条日K线的 close 值简单算术平均；字段显示精度为0.01元/股，半分钱边界舍入规则未核实。 | `verified` |
| 百度(baidu) | `ma5avgprice` | close_sma_5d | 当前及此前4条日K线的 close 值简单算术平均；字段显示精度为0.01元/股，半分钱边界舍入规则未核实。 | `verified` |
| 腾讯(qt.gtimg) | `[19]` | [19]-[28] | 卖一~卖五 价/量 | `verified` |
| 腾讯(qt.gtimg) | `[31]` | [31] | 涨跌额：最新价减前收基准价；已核现金分红除息日使用除息参考价。 | `verified` |
| 腾讯(qt.gtimg) | `[32]` | [32] | 涨跌幅：以即时报价前收基准价为分母；已核现金分红除息日使用除息参考价。 | `verified` |
| 腾讯(qt.gtimg) | `[35]` | [35] | 价格/量/额 汇总 | `verified` |
| 腾讯(qt.gtimg) | `[36]` | [36] | 成交量；已核沪市科创板样本为股，其他已核沪深 A 股样本为整手量，不能统一按手换算。 | `verified` |
| 腾讯(qt.gtimg) | `[4]` | [4] | 腾讯即时报价的前收基准价；普通交易日为上一交易日收盘，已核现金分红除息日为除息参考价，并非上一交易日实际收盘。 | `verified` |
| 腾讯(qt.gtimg) | `[53]` | [53] | 市盈率(静态/年报 LYR) | `verified` |
| 腾讯(qt.gtimg) | `[62]` | [62] | 年初至今涨跌幅(YTD, 前复权)（≡ push2 f122 / ulist f25 同源同值） | `verified` |
| 腾讯(qt.gtimg) | `[6]` | [6] | 成交量；已核沪市科创板样本为股，其他已核沪深 A 股样本为整手量，不能统一按手换算。 | `verified` |
| 腾讯(qt.gtimg) | `[71]` | [71] | 近60交易日涨跌幅(前复权)（≡ push2 f121 / ulist f24 同值 84-86%） | `verified` |
| 腾讯(qt.gtimg) | `[84]` | [84] | 状态码(2026-08-15 20股破译): W=未盈利(688553)/U=同股不同权(688327 UW)/Y=科创板(688 全部)/D/F/N=交易状态(沪市恒定); 深市=空; 北交所920=NBFND | `verified` |
| 腾讯(qt.gtimg) | `[86]` | [86] 竞价失衡方向信号 | 方向级的收盘竞价失衡信号：在保留期内359条有信息样本中，[86]的正负号均与同条[3]-[85]同向。该关系与交易所公开的竞价参考价及未匹配量机制相容，但不证明[86]的数值就是未匹配量。尚未确认买卖侧、精确算法、单位、具体竞价阶段或腾讯官方字段标签。 | `verified` |
| 腾讯(qt.gtimg) | `[87]` | [87] 科创板标记 | 科创板相关标记；本次 18 个来源日中，3 只上交所公告确认的科创板样本均为 100，15 只非 688 对照证券均为空。上交所融资融券标的贵州茅台在相同来源日均为空，不支持通用两融资格标记解释。未证实腾讯官方字段契约、完整市场全集规则或其他枚举值。 | `verified` |
| 腾讯(qt.gtimg) | `[9]` | [9]-[18] | 买一~买五 价/量 | `verified` |
| 财联社(cls) | `brief` | title / brief | 标题 / 摘要 | `verified` |
| 财联社(cls) | `get_sector_heat[].cur_heat` | get_sector_heat[].cur_heat | 财联社板块热度接口提供的当前热度数值；用于当前榜单排序。计算公式和公开物理量纲未见披露。 | `verified` |
| 财联社(cls) | `get_sector_rotation[].plates` | get_sector_rotation[].plates | 该交易日接口返回的板块轮动条目列表；保留期逐日条数为 5–10，并非固定十条。 | `verified` |
| 财联社(cls) | `get_sector_rotation[].plates[].change` | get_sector_rotation[].plates[].change | 该板块当日涨跌幅；数值按百分数表示（例如 2.38 表示 2.38%），正负号表示涨跌方向。 | `verified` |
| 财联社(cls) | `level` | cls_telegraph_display_level_code | 财联社电报记录的网页展示等级代码。当前官方电报页对 A、B 使用红色文本，对 A 额外加粗；其他值走默认文本样式。官方页面脚本没有给出完整代码全集、代码业务名称、重要性排序或分类判定规则。 | `verified` |
| 财联社(cls) | `market_wind_cls[].catalyst` | market_wind_cls[].catalyst | 财联社当日风口板块的解释文本，呈现行业、政策、企业动态等驱动线索；属于财联社编辑解读，不代表已独立证实的因果关系。 | `verified` |
| 财联社(cls) | `pct` | cls_telegraph_related_security_change_pct | 财联社电报关联证券的日涨跌幅，按百分数原值返回（例如 9.98 表示 9.98%）。来源接口未提供逐响应 as_of_date；本裁决不把文章时间、采集时间或目录数据日用作该字段日期，三个指数日终差异仍未解释。 | `verified` |
| 财联社(cls) | `stock_list` | cls_telegraph_related_stocks | 财联社电报记录附加的关联证券列表，每项含证券代码和名称；`pct` 子路径已确认表示关联证券日涨跌幅、单位为百分数，但来源逐响应 as_of_date 仍未确认，不得用文章时间、采集时间或目录数据日替代。空列表仅表示该记录未返回关联项，不据此推断正文没有提及证券。 | `verified` |
| 财联社(cls) | `subjects` | cls_telegraph_subjects | 财联社电报条目关联的主题/题材标签列表；每项含官方主题 ID 与名称。该裁决不外推完整分类体系或标签互斥规则。 | `verified` |
| 财联社(cls) | `telegraph.[*].stock_list.[*].code` | cls_telegraph_related_stock_code | 电报关联股票的代码文本，含来源原样市场前缀或后缀；不重新格式化。 | `verified` |
| 财联社(cls) | `telegraph.[*].stock_list.[*].name` | cls_telegraph_related_stock_name | 电报关联股票的显示名称，由关联股票对象提供；不等于专题名或发行人法律全称。 | `verified` |
| 财联社(cls) | `telegraph.[*].subjects.[*].id` | cls_telegraph_subject_id | 该电报关联的财联社专题编号，原样取 subject_id；不是电报稿件号。 | `verified` |
| 财联社(cls) | `telegraph.[*].subjects.[*].name` | cls_telegraph_subject_name | 该电报关联的财联社专题显示名，来自 subject_name；不是关联股票名。 | `verified` |
| 财联社(cls) | `title` | title / brief | 标题 / 摘要 | `verified` |
