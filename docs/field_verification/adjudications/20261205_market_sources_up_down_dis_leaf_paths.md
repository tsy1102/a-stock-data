# 2026-12-05 CLS 涨跌停与停牌计数路径核验

## 裁决

本轮只处理 `市场源(market_sources)` 中未限定的 `up_num`、`down_num`、`suspend_num` 三个旧身份，以及保留期内实际 CLS 响应中的精确路径；三个完整路径均保持 `unverified`，不在本轮定案语义。

1. 退役三条无前缀旧身份。保留其原状态快照；它们不是 `market_sources` 根级字段。
2. 注册以下完整运行路径，保持空 canonical、空释义和 `unverified`：
   - `cls_market_emotion.up_down_dis.up_num`
   - `cls_market_emotion.up_down_dis.down_num`
   - `cls_market_emotion.up_down_dis.suspend_num`
3. 上游包装仓库分别将这些键解释为涨停家数、跌停家数、停牌家数；这只是候选释义线索。`up_num` 对照公开涨停数出现多个差异，`down_num` 亦有同日差异，项目证据规则不允许忽略这些反例来定案。字段统计范围、过滤规则和日期仍待核。
4. 不创建 CLS 与 KPL、KPH 或其他公司的跨源 `mappings`。本轮只校正 `market_sources` 内的路径身份。

## 接口和路径证据

项目 `get_cls_market_emotion()` 调用 `levistock.market_emotion_cls()`，并保留其非空响应；归档路径为 `raw_market_sources.json#/cls_market_emotion`。`capture_catalog.py` 将此采集单元标为 `market_sources.cls_market_emotion`。`docs/axdata_interface_crosswalk.json` 固定的 Levistock 源码引用指向 commit `808d8187a6dd2a781dc51efeb1581f35d68e66c7`。

该版本的第三方包装说明将 `up_down_dis.up_num` 标为“涨停家数”、`down_num` 标为“跌停家数”、`suspend_num` 标为“停牌家数”，并调用财联社行情情绪接口 `https://x-quote.cls.cn/v2/quote/a/stock/emotion`。这是包装仓库对实际接口响应的字段说明，不是财联社发布的底层 API 契约；因此只用它帮助辨认字段角色，不据此扩展统计口径。

按 `scripts/capture_retention.py` 的 `MIN_CAPTURE_DATE=2026-10-15`，审查有完整 `meta.json` 和 `raw_market_sources.json` 的 31 个归档目录。29 个目录中 CLS 单元被实际调用且 `up_down_dis.status=true`；另外 2 个为只采其他 `selected_units` 的补采目录，旧 CLS 响应被保留但不是该次新观测，故排除。29 个合格样本中三个目标字段都为非负整数，且各字段在 CLS 子树内恰好出现一次。对全 raw 搜索同名叶字段，观测到的唯一完整路径均是对应的 `cls_market_emotion.up_down_dis.*`；根级裸路径没有被观测到。

逐目录的 `data_date`、`capture_date`、来源采集时点、单元状态、字段值及 raw/meta SHA-256 见[结构化路径审计](../research/20261205_market_sources_up_down_dis_leaf_audit.csv)。该表的目录日期只作归档定位；除单独有同日证据的响应外，不据目录名推断来源实际数据日。

## 候选释义线索和口径边界

### `up_num`（待验证）

Levistock 文档把这个键称为涨停家数，但财联社 2026-12-04 涨停分析公布 37 股，同批响应的 `up_num=39`。同一响应的 `up_ratio_num=37`、`up_open_num=27`、`up_ratio=58.00%` 与官方文章对应。此前 7 个逐日锚定批次中，`up_num` 与文章涨停数只有 1 次相同；其他批次分别相差 1–9。故不能直接以同响应 `up_ratio_num` 或文章计数解释 `up_num`。特殊证券、板块范围、过滤规则和接口字段角色的关系都未被现有证据证实，保持未知。

### `down_num`（待验证）

第三方包装说明将此精确键描述为跌停家数。2026-12-04 财联社盘面报道记载 60 股跌停，而同批响应 `down_num=62`。这不能作为相同统计口径的正向验证。差值对应的证券、ST/退市范围、统计时间均未知，故保留未验证。

### `suspend_num`

29 个成功 CLS 响应中的值为 3–11，呈非恒定整数；第三方包装说明将其描述为停牌家数。但本轮没有获得与同日、同证券范围匹配的官方交易所停牌总表，故仍未验证，也不尝试用 `flat_num + suspend_num` 等式反推停牌统计口径。

## 日期与证据限制

CLS 情绪接口没有暴露 `source_as_of_date`。在 2026-12-04 这条响应中，已经验证的同响应 `up_ratio_num`、`up_open_num`、`up_ratio` 与财联社 12-04 收盘文章吻合，故该条响应只作为 12-04 的定向值见证。其他 28 个路径样本保留为响应结构和类型审计，不据自然日、目录名、采集时点或无关来源数据继承来源日期。七个 11-16 至 11-26 的比较日期沿用已有同响应官方锚证据；不把它们推广成接口的普遍日期规则。

本轮不改采集路由、频率、缓存、限流或日期策略。外部公开资料：[Levistock 固定版本接口实现与字段说明](https://github.com/fleetinglife/levistock/blob/808d8187a6dd2a781dc51efeb1581f35d68e66c7/levistock/market/market_emotion_cls.py)、[财联社 12 月 4 日涨停分析](https://api3.cls.cn/share/article/2553070?app=&os=CailianpressWeb&sv=877)、[财联社 12 月 4 日盘面直播（含 60 股跌停报道）](https://api3.cls.cn/share/subject/1103?os=android&sv=860)。
