# 2026-12-05 CLS 市场涨跌停家数字段实证

## 裁决范围

本轮只处理 `市场源(market_sources)` 中两个精确路径：

- `cls_market_emotion.up_down_dis.up_num`
- `cls_market_emotion.up_down_dis.down_num`

字段身份以完整路径为准。`market_sources` 是复合采集容器；本裁决不改变其整体来源身份，不把 CLS 与 KPL、KPH 或其他提供方合并，也不创建 `mappings`。

## 实际路径、响应和样本资格

项目 `stock_common/sc_datasource/_misc.py::get_cls_market_emotion()` 调用固定版本的 `levistock.market_emotion_cls()`，将其非空响应字典放入 `raw_market_sources.json#/cls_market_emotion`。`scripts/capture_catalog.py` 将这一单元登记为 `market_sources.cls_market_emotion`，provider hint 为 CLS、`identity_status=unconfirmed`。Levistock 固定提交的[接口实现](https://github.com/fleetinglife/levistock/blob/808d8187a6dd2a781dc51efeb1581f35d68e66c7/levistock/market/market_emotion_cls.py)把 `up_num`、`down_num` 分别描述为涨停家数、跌停家数，并把 `up_down_dis` 从接口响应中原样返回。该第三方包装实现用于定位接口和候选标签，不当作财联社官方 API 字段契约。

按 `scripts/capture_retention.py::MIN_CAPTURE_DATE=2026-10-15` 检查 31 个归档目录：29 个 CLS 单元为该次实际调用且成功的响应；另 2 个目录只补采其他 `selected_units`，里面保留的 CLS 内容不是该次新观测，故不计入。29 条有效响应中两个字段均为非负整数；`up_num` 在 29/29 条中不小于同响应 `up_ratio_num`，相等 6 次，差值范围 0–9。原始值、逐源状态、实际调用范围、字段完整路径及 raw/meta SHA-256 见[保留期路径审计表](../research/20261205_market_sources_up_down_dis_leaf_audit.csv)。

CLS 响应没有 `source_as_of_date`。11 个日期锚定响应采用人工逐批见证：同一 `cls_market_emotion` 响应中的 `up_ratio_num`、`up_open_num`、`up_ratio` 与财联社同日文章所列涨停数、封板未遂数、封板率一致。前 7 个见证（11 月 16–19、24–26 日）及哈希规则见[既有 CLS 收盘样本审计](20261127_cls_market_emotion_semantics_evidence.md)；12 月 1–4 日的三个锚值也分别与[12 月 1 日](https://api3.cls.cn/share/article/2549539?app=&os=ios&sv=848)、[12 月 2 日](https://api3.cls.cn/share/article/2550672?app=&os=web&sv=879)、[12 月 3 日](https://api3.cls.cn/share/article/2551962?app=&os=CailianpressWeb&sv=859)、[12 月 4 日涨停分析](https://api3.cls.cn/share/article/2553070?app=&os=android&sv=873)吻合。日期只用于这些具体响应的人工值见证，不产生通用日期继承规则。

## 同日公开值对照

下表中的官方文章均来自财联社。`up_ratio_num` 在 11 个日期均与文章公开的涨停数相等；`up_num` 的数值差异不按舍入处理，也不与 `up_ratio_num` 合并。原始批次时间和逐批哈希可从上方审计表按日期复算。

| 数据日 | `up_num` | `up_ratio_num` | 财联社文章涨停数 | `up_num` 差值 | `down_num` | 同日文章跌停数或表述 | 官方文章 |
|:--|--:|--:|--:|--:|--:|:--|:--|
| 2026-11-16 | 33 | 32 | 32 | +1 | 63 | — | [涨停分析](https://api3.cls.cn/share/article/2535371?app=&os=ios&sv=810) |
| 2026-11-17 | 37 | 37 | 37 | 0 | 77 | — | [涨停分析](https://m.cls.cn/detail/2536520) |
| 2026-11-18 | 43 | 41 | 41 | +2 | 45 | — | [涨停分析](https://www.cls.cn/detail/2537800) |
| 2026-11-19 | 26 | 23 | 23 | +3 | 72 | 超过 70 只跌停 | [收盘复盘](https://api3.cls.cn/share/article/2539096?app=&os=CailianpressWeb&sv=828) |
| 2026-11-24 | 64 | 55 | 55 | +9 | 4 | 4 | [焦点复盘](https://api3.cls.cn/share/article/2543050?app=&os=CailianpressWeb&sv=849) |
| 2026-11-25 | 57 | 51 | 51 | +6 | 44 | — | [涨停分析](https://api3.cls.cn/share/article/2544033?app=&os=CailianpressWeb&sv=836) |
| 2026-11-26 | 68 | 65 | 65 | +3 | 8 | — | [涨停分析](https://m.cls.cn/detail/2545297) |
| 2026-12-01 | 72 | 65 | 65 | +7 | 18 | 18 | [焦点复盘](https://api3.cls.cn/share/article/2549672?app=&os=android&sv=817) |
| 2026-12-02 | 89 | 85 | 85 | +4 | 1 | — | [涨停分析](https://api3.cls.cn/share/article/2550672?app=&os=web&sv=879) |
| 2026-12-03 | 92 | 88 | 88 | +4 | 15 | 跌停家数升至两位数 | [连板股分析](https://api3.cls.cn/share/article/2551962?app=&os=CailianpressWeb&sv=859) |
| 2026-12-04 | 39 | 37 | 37 | +2 | 62 | 60 | [涨停分析](https://api3.cls.cn/share/article/2553070?app=&os=android&sv=873)、[连板股分析](https://api3.cls.cn/share/article/2553133?app=&os=ioses&sv=842) |

## 裁定与明确边界

- `up_num`：确认其为该 CLS 映射情绪响应中报告的涨停证券家数，单位“只”。11/11 个日期见证均满足 `up_num >=` 财联社文章与同响应 `up_ratio_num` 的公开值；其中 1 次相等、10 次高 1–9 只。这足以确认字段角色，但不证明差额来自 ST、退市股、板块范围或其他特定过滤；该响应的筛选条件及计算时点仍未知。因此保留它与 `up_ratio_num` 的独立 canonical，不作字段合并或数值替换。
- `down_num`：候选角色是该 CLS 映射响应中的跌停证券家数。11/24 的 4/4 与 12/1 的 18/18 同日公开值完全一致；11/19 的 72 与“超过 70 只”、12/3 的 15 与“两位数”表述相容。但 12/4 raw 为 62、财联社文章为 60，差值 2；这是整数差异，不能按舍入解释。尚无证据确定双方的证券全集和过滤范围相同，也无法解释这 2 只差额，因此本轮不更新该字段，保留 `unverified`。
- 本轮只定案 `up_num` 的响应内字段角色，不确认财联社底层 API 契约、提供方身份、全市场证券全集、特殊证券处理或刷新时点；不建立通用 `source_as_of_date`。`down_num` 在取得同一统计范围的官方逐股清单、明确接口字段定义或可解释 12/4 差异的新证据前暂缓，不重复用相同的聚合计数反复碰撞。两个路径均不映射到 KPL、KPH、东财或其他接口的同名/相似字段。

因此，主字典仅将 `up_num` 从未知队列移出，并在释义中保留计数范围差异；`down_num` 继续保持未知。没有将公开页面计数冒充为底层 API 的精确过滤规范。
