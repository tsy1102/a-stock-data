# 2026-12-06 CLS `market_degree` 来源内实证

复核人：Codex；范围：注册表字段 `市场源(market_sources)::market_degree`，仅对应 CLS 情绪响应中的精确路径 `raw_market_sources.json#/cls_market_emotion/market_degree`。本裁决不定义复合来源 `market_sources` 的其他分支，不创建跨来源映射，也不建立通用日期继承规则。

## 接口路径与字段映射

项目适配器 [`get_cls_market_emotion()`](../../../stock_common/sc_datasource/_misc.py) 调用固定版本 `levistock==0.1.8` 的 `market_emotion_cls()`，将返回对象保存到 `cls_market_emotion`。锁定客户端文档列出接口 `https://x-quote.cls.cn/v2/quote/a/stock/emotion`，并将响应字段 `market_degree` 标注为市场热度（0–100）；客户端实现读取响应体的同名键并原样返回，没有在本项目内换算或重命名该值。客户端文档只证明包装层的字段映射和标签，不视为财联社公开的正式量表契约。

原始样本的 `__source_meta__.cls_market_emotion` 标明 `provider_family=cls`、`adapter=levistock.market_emotion_cls`、`date_domain=trading_day`、`date_evidence=response_only`。扫描保留起点 `2026-10-15` 之后的 31 个采集目录，精确键 `cls_market_emotion.market_degree` 每个目录均出现一次；31 个值均为整数字符串，观察范围 7–99，共 25 个不同值。逐目录 raw/meta SHA-256、采集单元状态、同响应统计及路径出现数列于[完整样本清单](20261206_cls_market_degree_samples.csv)。

31 个目录是归档观察数，不等同于 31 个已确认独立的 CLS 数据日期。CLS 情绪响应未提供可用的来源日期；目录名和采集时间不用于给该字段定日期。只有下表三个响应批次，通过同一响应内已核实的涨停统计与财联社同日官方内容一致而获得日期见证。三个批次的 `market_sources.cls_market_emotion` 采集单元均记录 `status=ok`、`error_count=0`、36 个观察路径。

## 日期合格的官方交叉核验

| 官方数据日期 | 本地采集批次 | `market_degree` | 同一 CLS 响应内涨停数 / 封板未遂数 / 封板率 | 财联社官方同日背景 |
|---|---|---:|---|---|
| 2026-11-17 | `20261117` | 22 | 37 / 20 / 65.00% | 财联社收盘报道列出相同三项统计，并描述短线情绪处于冰点附近。[官方报道](https://api3.cls.cn/share/article/2536694?app=&os=CailianpressWeb&sv=863) |
| 2026-11-27 | `20261127` | 99 | 417 / 49 / 89.00% | 财联社涨停分析列出相同三项统计；同日财联社复盘描述市场反弹、情绪升温。[涨停分析](https://api3.cls.cn/share/article/2546643?app=&os=andr&sv=842)、[同日复盘](https://api3.cls.cn/share/article/2546497?os=CailianpressWeb&sv=831) |
| 2026-12-04 | `20261204` | 8 | 37 / 27 / 58.00% | 财联社盘面直播列出相同三项统计；当日 14 点快评描述市场情绪低迷、炸板率超过 50%。[官方盘面直播](https://api3.cls.cn/share/subject/1103?os=android&sv=851)、[官方快评](https://api3.cls.cn/share/article/2552979?app=&os=web&sv=877) |

三条日期见证均来自同一条 CLS 情绪响应：其伴随统计可以逐值匹配同一交易日的财联社官方发布，故只为这三个精确响应确认数据日期。分值 22 与低迷/冰点语境一致，99 与升温语境一致，8 与低迷语境一致；在全部三个日期合格比较中均支持“市场情绪/热度程度评分”这一基本角色，没有反例。网页文章没有披露 `market_degree` 的具体数值，故这些证据确认的是字段角色和方向，不是分值的精确算法。

## 定案范围与未决细节

将 `market_degree` 定义为：**财联社市场情绪响应中的市场热度/情绪程度评分，原始值以整数字符串返回；评分单位记为“分”。** 固定版本 Levistock 0.1.8 将其标签描述为 0–100，但这只是第三方客户端说明；本次没有找到财联社对该键的公开字段表、正式量表边界或计算公式。31 个保留期观察值为 7–99，不证明 0 和 100 是实际边界，也不据此推定分档阈值、组成因子、统计证券全集或刷新时点。上述算法细节继续未决，不影响基本字段角色定案。

正式比较集为三条有官方同日日期见证的响应：`comparison_count=3`、`matched_count=3`、`counterexample_count=0`。另 28 条归档值用于类型、路径与取值分布审计，但没有在本证据中获得同等级的逐条官方日期/语境见证，因此不冒充独立日期比较。该结论仅适用于 `cls_market_emotion.market_degree`；不把它等同于其他提供方的同名字段，不将不同提供方合并，也不据此确认接口间可替代关系。
