# 东方财富 IPO 未知字段定案证据（第 180 轮）

核验日期：2026-12-13。范围：东财-event_dc(IPO发行记录) 的 ipo_calendar[] 未知字段 79 条。结论仅适用于该精确来源与完整路径；不建立跨来源映射，也不判断其他提供方或接口替代关系。

## 来源路径与样本边界

项目路径为 stock_common/sc_datasource/_events.py::ipo_calendar_recent() -> RPTA_APP_IPOAPPLY columns=ALL -> 每行原键透传到 raw_event_dc.ipo_calendar[].FIELD。保留的 2026-12-08 raw_event_dc.json SHA-256：87f30513c4a9133dbb7ae518b0a142188304723c757a7a259f642981102de614；其中 IPO 数组保留了完整响应路径。当前 79 个目标路径均已出现在保留路径清单中。

2026-12-13 对东方财富公开 RPTA_APP_IPOAPPLY 执行了一次只读研究查询，返回近期 40 条 IPO 记录；查询记录时间（UTC）：2026-12-13T06:30:02.552048+00:00；临时完整响应 SHA-256：dec10b52289bc5ac34a513f84f51fe1587db50c03aad449f81d2289070d4b1db。响应没有写入正式采集目录，不声明为正式来源数据日，也不进入日频行情碰撞。40 行均含全部 79 个目标字段键；空值是响应值，不是请求或路径缺失。IPO 字段按申购、审核或发行事件日期解释，不继承查询自然日或目录数据日。

同一东方财富数据中心的 IPO 详情、日程、中签号及北交所 reportName 只用于同提供方路径核对，不视为独立提供方或跨源证据。逐条比较见[交叉核对表](../research/20261213_eventdc_ipo_semantic_crosschecks_round180.csv)，完整 79 条字段覆盖及未决原因见[字段处置表](../research/20261213_eventdc_ipo_field_disposition_round180.csv)。交叉核对 CSV SHA-256：e018d76e2e4b0b3f6c241ba66c9cf248ba2f8c69b60f4f383262cc9d8eb6d641；字段处置表 SHA-256：a7be6c587d3a86c6cc3a8c829cd42c1b5c038374a67aa85a0ca4a56db563b0de。

## 官方依据

- [东方财富 IPO 列表](https://data.eastmoney.com/xg/xg/default.html)及第一方 xglist.js（2026-12-13 核验；SHA-256 001cbfe510009984c8b28151d34c2034f0880335ae154a814c12d70a41a69d78）：字段键、表格列及北交所详情分支。
- [东方财富 301639 IPO 详情](https://data.eastmoney.com/xg/xg/detail/301639.html)：发行/申购日期、网下和网上有效申购、配售、退款及公告标签。
- [东方财富北交所 920097 IPO 详情](https://data.eastmoney.com/xg/jxc/920097.html)：北交所发行、申购、上市地点及每100股获利等字段。
- [东方财富 IPO 上会审核表](https://datapc.eastmoney.com/da/review/)的 HTML 将 item.REVIEW_DATE 绑定到“上会日期”。目标样本 18 条同证券代码与该表精确匹配，另 2 条分别由[联亚药业发行文件](https://disc.static.szse.cn/download/disc/disk03/finalpage/2026-09-24/c0937ef2-ca78-4534-8a5c-a517c25061ab.PDF#page=2)和[深交所 2026 年第 19 次审议会议结果公告](https://reportdocs.static.szse.cn/UpFiles/rasinfodisc1/202604/RAS_202604_2818001EABA3850F2948A2AA6A832D914E9AE3.pdf#page=1)核对。
- [北交所发行规则](https://www.bse.cn/fxrz_list/200018119.html)规定一个网上申购单位为 100 股。

页面没有版本化字段 schema。对页面未说明的更新时点、报告口径或代码表不作推断。

## 定案字段

对下列 37 条路径注册为 verified_by_source_contract。单位和口径限制列在表中；不创建 mappings。

| 字段 | 释义与单位 | 非空样本 | 官方标签/样本依据 |
| --- | --- | ---: | --- |
| SECURITY_CODE | 该 IPO 记录所对应的证券代码，不是申购代码。（单位：无） | 40/40 | 股票代码；40/40 current rows nonempty; the field is also the official detail lookup key. |
| SECURITY_NAME | IPO 证券简称；本路径对应官方新股表的简称字段。（单位：无） | 40/40 | 股票简称；40/40 current rows nonempty. |
| TRADE_MARKET | 该 IPO 证券对应的上市地点或交易所名称。（单位：无） | 40/40 | 上市地点；40/40 nonempty; 20/20 BSE endpoint rows exact. |
| REVIEW_DATE | 该发行人 IPO 上市委审议日期，是发行审核事件日期，不是采集日或行情数据日。（单位：日期字符串） | 20/40 | 上会日期；20/20 target rows; 18 exact same-provider rows and 2 exact SZSE result disclosures. |
| ISSUE_WAY | IPO 发行方式组合文本，可包含战略配售、网下询价配售、网上定价发行等多项。（单位：无） | 20/40 | 发行方式；20/20 comparable detail rows exact; preserves multi-method text. |
| PRICE_WAY | 该 IPO 的定价方式类别/文本，例如直接定价；不是发行价格。（单位：无） | 20/40 | 定价方式；20/20 BSE endpoint rows exact. |
| INDUSTRY_NAME | 东方财富在 IPO 记录中列出的所属行业名称。（单位：无） | 19/40 | 所属行业；19/19 nonempty values exact. |
| INDUSTRY_PE_RATIO | 东方财富 IPO 页面列出的行业市盈率参考值；不推断计算窗口、基准日或公式。（单位：倍） | 19/40 | 行业市盈率；19/19 nonempty values exact; no calculation window inferred. |
| FREECAP_AVG_DATE | 网下申购所用市值的确认日期，是发行事件日期，不是采集日期。（单位：日期字符串） | 20/40 | 网下申购市值确认日；20/20 exact. |
| FREECAP_AVG_LOWER | 网下申购需配市值门槛金额；目标原始单位为元，页面以万元展示。（单位：元） | 20/40 | 网下申购需配市值（万元）；20/20 exact after yuan-to-10,000-yuan conversion. |
| TOTAL_APPLY_NUM | 初步询价累计报价股数，目标响应单位为万股。（单位：万股） | 19/40 | 初步询价累计报价股数（万股）；19/19 exact. |
| ENQUIRY_SHARE_NUM | 与 TOTAL_APPLY_NUM 同一初步询价累计报价股数，以股为单位保存。（单位：股） | 19/40 | 初步询价累计报价股数（万股）；19/19 exact after 10000 multiplier. |
| BALLOT_NUM | 网上发行中签号码文本，按末位数位数分组列出；不是中签数量或投资者个人中签结果。（单位：无） | 18/40 | 中签号；18/18 nonempty values exact after grouping by LASTNUM_TYPE_CODE. |
| OFFLINE_PLACING_NUM | 网下最终配售数量。（单位：股） | 20/40 | 网下配售数量（股）；20/20 exact. |
| OFFLINE_PLACING__DATE | 网下配售日期；保留来源路径中的双下划线。（单位：日期字符串） | 20/40 | 网下配售日期；20/20 exact. |
| OFFLINE_VAP_OBJECT | 网下有效申购户数。（单位：户） | 19/40 | 网下有效申购户数；18/18 nonempty rows exact. |
| OFFLINE_VAP_RATIO | 网下配售比例/中签率；原始值使用百分数百分点，不是 0 到 1 比例。（单位：%（百分数百分点）） | 19/40 | 网下配售中签率（%）；18/18 exact. |
| OFFLINE_VAS_MULTIPLE | 网下有效申购相对于网下配售数量的认购倍数。（单位：倍） | 19/40 | 网下配售认购倍数；18/18 exact. |
| OFFLINE_VATS | 网下有效申购股数，目标原始响应单位为万股。（单位：万股） | 19/40 | 网下有效申购股数（万股）；18/18 exact after 10000 multiplier. |
| OFFLINE_VATS_NONUNIT | 网下有效申购股数，以股为单位保存。（单位：股） | 18/40 | 网下有效申购股数（股）；18/18 exact. |
| ONLINE_VA_NUM | 网上有效申购户数。（单位：户） | 39/40 | 网上有效申购户数；39/39 nonempty rows exact across same-provider comparisons. |
| ONLINE_VA_SHARES | 网上有效申购股数；此接口按板块保存不同单位：北交所为股，沪深为万股。（单位：股（北交所）；万股（沪深）） | 39/40 | 网上有效申购股数；39/39 nonempty rows exact after board-specific unit normalization. |
| ONLINE_VASHARES_NONUNIT | 网上有效申购股数，以股为单位保存。（单位：股） | 19/40 | 网上有效申购股数（股）；19/19 exact. |
| ONLINE_ISSUE_DATE | 网上申购日期，是 IPO 发行流程事件日期。（单位：日期字符串） | 20/40 | 网上申购日；20/20 schedule-event matches. |
| ONLINE_PAY_DATE | 网上申购缴款日期。（单位：日期字符串） | 20/40 | 网上申购缴款日期；20/20 exact. |
| ONLINE_REFUND_DATE | 网上申购退款日期。（单位：日期字符串） | 20/40 | 网上申购资金退款日；20/20 exact. |
| RESULT_NOTICE_DATE | 本次新股发行结果公告日期。（单位：日期字符串） | 20/40 | 发行结果公告日期；20/20 exact. |
| ONLINE_ISSUE_RATIO | 网上配售比例/中签率的百分数百分点值。（单位：%（百分数百分点）） | 20/40 | 网上配售比例（%）；20/20 exact. |
| ONLINE_ES_MULTIPLE | 网上有效申购倍数。（单位：倍） | 39/40 | 网上申购倍数；39/39 nonempty rows; BSE exact, others match ratio relation within published precision. |
| APPLY_AMT_UPPER | 网上申购资金上限，原始单位万元；由申购上限股数乘发行价后换算。（单位：万元） | 20/40 | 网上申购上限资金（万元）；20/20 formula checks within 0.0001万元. |
| ONLINE_FUND_UPPER | 网上申购资金上限，原始单位元；等于申购上限股数乘发行价。（单位：元） | 19/40 | 网上申购上限资金（元）；19/19 formula checks within 0.01元. |
| IS_BEIJING | 是否为北交所 IPO：1 表示北交所，0 表示其他市场。（单位：布尔值（0/1）） | 40/40 | 是否北交所；40/40 exact against first-party market-code branch. |
| IS_BALLOT_NUM | 是否已有网上中签号码记录；1 表示官方中签号码数据存在，不代表投资者个人中签。（单位：布尔值（0/1）） | 20/40 | 是否已公布中签号；20/20 exact against ballot record presence. |
| PER_SHARES_INCOME | 北交所 IPO 每100股对应的获利金额。（单位：元/100股） | 19/40 | 每100股获利（元）；19/19 nonempty rows; official label and values agree. |
| ONLINE_APPLY_LOWER | 北交所网上申购最低股数/一个申购单位的股数。（单位：股） | 20/40 | 网上申购下限/申购单位；20/20 values are 100 shares and match the official rule. |
| ASSIGN_DATE | 网上中签率/配售比例公告日期，是发行流程事件日期。（单位：日期字符串） | 20/40 | 网上中签率公告日；20/20 schedule-event matches. |
| SECURITY_NAME_ABBR | IPO 证券简称；不等同发行人法定全称。（单位：无） | 40/40 | 股票简称；40/40 same-record name matches; 20/20 BSE endpoint rows exact. |

## 单位与日期边界

- ONLINE_VA_SHARES 按板块使用不同原始单位：北交所为股，沪深为万股；ONLINE_VASHARES_NONUNIT 为股。OFFLINE_VATS 为万股，OFFLINE_VATS_NONUNIT 为股。对照时换算，原路径不合并。
- FREECAP_AVG_LOWER 的原始值为元，页面以万元展示；TOTAL_APPLY_NUM 为万股，ENQUIRY_SHARE_NUM 为股。
- ONLINE_ISSUE_RATIO 和 OFFLINE_VAP_RATIO 是百分数百分点值，不能当作 0–1 比例；倍数字段单位为倍。资金上限 APPLY_AMT_UPPER 为万元，ONLINE_FUND_UPPER 为元。
- REVIEW_DATE、申购、缴款、退款、中签率公告、发行结果公告、配售日期都是发行事件日期，不是采集日、目录目标数据日或行情数据日。START_DATE 同日可能出现多个 DATE_TYPE，因此没有拿相同日期填补其他路径。
- IS_BALLOT_NUM 表示是否已有官方中签号码记录，不表示投资者是否中签；IS_BEIJING 仅按第一方脚本的北交所市场分支解释。

## 仍未知

剩余 42 条路径保持 unverified。逐条路径、非空数量和原因见字段处置表。重点包括：

1. 分类/编码路径缺少完整官方代码表，不能由单个市场代码外推。
2. 空值、恒值、低变化字段缺乏信息量，不按名称猜测。
3. KB_TRADE_DATE 的节假日偏移不稳定；START_DATE 在同日关联多个官方事件类型。
4. APPLY_DATE_NUM 可复现为相对更新日的动态排序编码，但基准和官方语义未公开。
5. 两个 OFFFLINE_INITIAL_MULTIPLE 路径各只有一个非空样本，不能确认稳定口径。
6. PREDICT_ONFUND_UPPER 单位有歧义；IS_PROFIT 与利润正负存在反例。

所有目标字段路径均存在于留存 raw 和本次查询响应；本轮没有采集缺口，因此没有补采或运行正式采集。盘中没有采集。
