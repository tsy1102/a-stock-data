# 2026-12-05 CLS `down_num` 来源内语义复核

## 裁决范围

只复核 `市场源(market_sources)` 的完整路径 `cls_market_emotion.up_down_dis.down_num`。本裁决确认该路径所表达的计数角色，不确认 `market_sources` 整体来源身份、CLS API 的官方字段契约或精确统计全集；不建立跨源 `mappings`。

## 运行路径与保留期样本

项目 `stock_common/sc_datasource/_misc.py::get_cls_market_emotion()` 调用固定版本 `levistock.market_emotion_cls()`，将响应放入 `raw_market_sources.json#/cls_market_emotion`；`scripts/capture_catalog.py` 将其登记为 `market_sources.cls_market_emotion`，provider hint 为 CLS、身份状态仍为 `unconfirmed`。锁定版 [Levistock 实现](https://github.com/fleetinglife/levistock/blob/808d8187a6dd2a781dc51efeb1581f35d68e66c7/levistock/market/market_emotion_cls.py)将原始 `up_down_dis` 对象返回，并把 `down_num` 描述为“跌停家数”。这证明包装层对返回键的映射与候选释义，不冒充 CLS 官方 API 文档。

依 `MIN_CAPTURE_DATE=2026-10-15` 审计 31 个有归档目录的日期，排除 2 个仅补采其他单元、未新采 CLS 的目录；剩余 29 个 CLS 子单元均有本次成功响应，精确路径只出现一次。29/29 值均为非负整数（含 0），没有类型或路径反例。逐日原始值、实际调用资格及 raw/meta SHA-256 见[保留期路径审计表](../research/20261205_market_sources_up_down_dis_leaf_audit.csv)。

CLS 响应未提供来源实际日期。表中日期仅通过同一 `cls_market_emotion` 响应的 `up_ratio_num`、`up_open_num`、`up_ratio` 与财联社同日公开文章交叉见证；不据此建立全局日期继承规则。

## 同日公开计数核对

| 数据日 | 本地 `down_num` | 财联社公开值 | 额外公开核对 |
|:--|--:|:--:|:--|
| 2026-11-19 | 72 | 超过 70 只 | — |
| 2026-11-24 | 4 | 4 | — |
| 2026-12-01 | 18 | 18 | — |
| 2026-12-03 | 15 | 跌停家数升至两位数 | — |
| 2026-12-04 | 62 | 60 | 中新经纬经新浪财经刊载、量化竞价网及金融界各报 62 |

12/04 的 62 与财联社文章 60 不相等，不能归因于舍入。本地同一响应中 `up_num=39`、`up_ratio_num=37`，财联社同日文章报道 37 只涨停；中新经纬的同日收盘报道为 39 涨停、62 跌停，量化竞价网也明确报 62 跌停并写明其限价样本口径为非 ST、非 N/C。金融界报道同为 39 涨停、62 跌停。这些独立公开计数与 raw 的 39/62 一致，说明 60/62 是公开统计口径差异，不能仅凭 60 否定 `down_num` 的跌停证券计数角色；但现有证据不能识别两只差额对应的证券或具体筛选规则。

公开页面：财联社 [2026-12-04 连板股分析](https://api3.cls.cn/share/article/2553133?app=&os=ioses&sv=842)；中新经纬经新浪财经转载的[当日收盘报道](https://cj.sina.com.cn/articles/view/5993531560/1653e08a802001qu52)；量化竞价网[当日收评](https://www.jingjiaquant.com/daily-comments/2026-12-04)；金融界[涨跌停分析](https://m.jrj.com.cn/madapter/finance/2026/12/04160159384374.shtml)。财联社 11/19、11/24、12/1、12/3 的对应文章及逐批值见前一份 [CLS 涨跌停计数字段证据](20261205_cls_market_limit_counts.md)。

## 定案与边界

确认 `cls_market_emotion.up_down_dis.down_num` 表示该 CLS 映射情绪响应所报告的跌停证券家数，单位“只”，canonical 为 `cls_market_emotion_down_limit_count`。结论依据是完整响应路径、锁定包装代码中对原始键的明确标签、29 个保留期观测均为计数值，以及多个日期的财联社公开统计锚；12/04 的 raw 62 另获三份同日公开统计支持。

12/04 财联社文章报 60、其他来源报 62 的差异如实保留为统计范围未决，不称其为舍入，也不推定 ST、退市股、板块或其他过滤条件。该剩余口径问题不影响“响应报告跌停证券家数”这一字段角色；如需确认精确全集，仍需对应日逐证券清单或接口方明确契约。此结论不确认底层 API 的官方性、提供方身份或普遍数据日期，不与 `up_num`、`up_ratio_num` 或其他来源字段合并。
