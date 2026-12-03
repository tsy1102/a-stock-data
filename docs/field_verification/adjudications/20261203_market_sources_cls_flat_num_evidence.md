# 2026-12-03 CLS 平盘计数路径核验

## 裁决范围

只核验 `市场源(market_sources)::cls_market_emotion.up_down_dis.flat_num` 的来源内基本含义和单位。该结论针对精确字段路径，不确认 `market_sources` 内其他子接口，也不建立跨源映射。

## 路径与适配器

- [`capture_catalog.py`](../../../scripts/capture_catalog.py) 将该子接口登记为 `levistock.market_emotion_cls`，`provider_hint=CLS`，但 `identity_status=unconfirmed`。以下称“CLS 映射响应”，不把提示值写成已确认的来源谱系。
- 项目固定依赖 `levistock==0.1.8`。该版本的 `market_emotion_cls.py` 文档把 `up_down_dis.flat_num` 标为“持平家数”；实现从 `https://x-quote.cls.cn/v2/quote/a/stock/emotion` 读取响应，并把 `body.up_down_dis` 原样放入返回对象。项目适配器 `get_cls_market_emotion()` 直接返回该对象，没有重命名或数值换算。安装文件 SHA-256：`c805eb58822b2f7d5bbb758b29cace12eb77b84c20e28f3253cb67c9a0aca0a6`。
- Levistock 是项目使用的第三方客户端，不是财联社接口规范；其文档可解释客户端标注，不能单独证明官方契约、来源身份或统计口径。

## 样本与公开核对

保留起点 [`MIN_CAPTURE_DATE`](../../../scripts/capture_retention.py) 为 `2026-10-15`。逐一审查该日期起、同时留有 `meta.json` 和 `raw_market_sources.json` 的 30 个归档目录，并校验审计表中每对文件的 SHA-256。28 个目录包含本轮确实调用且成功的 `market_sources.cls_market_emotion` 响应；另 2 个目录只补采了其他 `market_sources` 单元，CLS 分支是旧 raw 副本，故不计作新响应。逐目录原值、类型、子接口状态、运行时点、排除理由及哈希见[完整审计表](../research/20261203_market_sources_cls_flat_num_audit.csv)。

28 个合格响应的精确路径均为非负整数，值在 27 至 223 之间并有 25 个不同值。这支持该叶字段是计数值，而非日期、比例或恒定占位符；28 条记录是响应快照数，不等于 28 个已确认的来源实际数据日。样本的 `source_as_of_date` 未形成通用确认，目录日期不作为字段日期证据。

2026-11-04 闭市样本于北京时间 18:23:03 采集，原始路径值为 `flat_num=126`。财联社官方网页于 18:36 发布的当日收市报道明确写有“另有126只平盘”，数值与该响应一致。[财联社当日收市报道](https://api3.cls.cn/share/article/2525278?app=&os=CailianpressWeb&sv=850)。这是一个精确的同日公开观测，不是 API 字段规范，也不证明其他日期的来源日期。

2026-12-02 曾出现本项目 `flat_num=174`、`suspend_num=7`，而一份其他口径的公开统计报告平盘 181；`174+7=181` 只能作为线索。由于该统计的上涨数也与本项目值相差 2，且证券范围未对齐，本裁决不判断停牌是否被计入，也不据此定义统计全集或平盘阈值。

## 裁决与边界

将该字段定为“CLS 映射的 `market_emotion_cls` 响应中，`up_down_dis.flat_num` 表示的平盘证券家数”，单位为“只”。依据是客户端对精确响应路径的说明、项目的原样路径映射、保留响应中的非负整数计数，以及财联社官方报道的一次同日逐值吻合。该结论足以确认基本字段角色，不要求用未对齐的 Wind 合计口径解释停牌处理。

本裁决**不**确认：第三方适配器的提供方身份、统计证券全集、停牌或 ST 纳入规则、平盘阈值、`suspend_num` 与 `flat_num` 的包含关系、任一批次的一般 `source_as_of_date`，也不证明与 KPL、KPH 或其他来源等价。后续若要确认这些更细口径，需要独立的 CLS 接口契约或可区分替代解释的新样本。

## 参考实现

- [Levistock `market_emotion_cls.py`](https://github.com/fleetinglife/levistock/blob/main/levistock/market/market_emotion_cls.py)：第三方客户端的接口路径、字段说明和返回映射。
- [财联社 2026-11-04 收市报道](https://api3.cls.cn/share/article/2525278?app=&os=CailianpressWeb&sv=850)：当日平盘数量公开观测。
