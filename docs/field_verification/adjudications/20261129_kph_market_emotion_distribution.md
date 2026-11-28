# 开盘红 KPH 市场涨跌区间计数分布来源内实证

核验日期：2026-11-29。目标仅为 `开盘红(Levistock适配)::rise_dist` 与 `::fall_dist` 两条精确路径。机器决定见同目录 JSON；逐批区间值、已验证总数及原始样本哈希见[三批审计表](../research/20261129_kph_market_emotion_distribution_audit.csv)，规范 LF SHA-256：`065775ddd7d11fc25469a58645b752558a34e42ab267a788f3439f39824700a2`。公开网页核验及 Chrome 阻断记录见[网页记录](public_web/20261129_kph_market_emotion_distribution.md)。

## 定案结论

| 完整来源路径 | 定案含义 | 单位 |
|---|---|---|
| `开盘红(Levistock适配)::rise_dist` | KPH `market_emotion_kph` 适配器输出的上涨区间计数映射；每个上游正向区间键对应的值为该区间股票数。保留响应中分箱计数之和等于同响应已验证的上涨总数减去涨停数。 | 只/区间 |
| `开盘红(Levistock适配)::fall_dist` | KPH `market_emotion_kph` 适配器输出的下跌区间计数映射；每个上游负向区间键对应的值为该区间股票数。保留响应中分箱计数之和等于同响应已验证的下跌总数减去跌停数。 | 只/区间 |

这是两条 KPH 适配器路径的来源内有限语义定案，不建立跨源 `mappings`，也不把释义推广至 `市场源(market_sources)::rise_dist/fall_dist` 或开盘啦 KPL。已确认的是“正向/负向区间分组的股票计数映射”这一角色；**未确认**精确区间上下界、数字键是否代表涨跌幅百分点、端点是否含边、ST/特殊证券处理、完整证券全集和统计时点。不得把键 `1..10` / `-1..-10` 直接解释成具体百分比区间。

## 精确路径与适配器映射

- 项目 `requirements.txt` 固定 `levistock==0.1.8`；项目候选探针将 `kph_market_emotion` 归入 KPH 来源族，调用 `levistock.market.market_emotion_kph.market_emotion_kph(date=data_date)`，原始候选输出独立保存在 `levistock_candidate_raw.json`。
- 已安装固定版本的 `levistock/market/market_emotion_kph.py` SHA-256 为 `61374a7d68f057c59dd16f5b66d9055348c8622cf8676f03c4301ad81a8820b6`。该适配器把 KPH 响应 `info["1"]` 至 `info["10"]` 复制为 `rise_dist` 的整数键/计数，把 `info["-1"]` 至 `info["-10"]` 复制为 `fall_dist`；同一函数把 `SZJS/XDJS/ZT/DT` 映射为 `rise_num/fall_num/zt/dt`。这证明的是本项目登记的 Levistock 输出路径及其实现，不是 KPH 官方 API 契约。
- 固定版本的[Levistock 0.1.8 字段文档](https://pypi.org/project/levistock/0.1.8/)将两项分别标为“各涨幅区间股票数”和“各跌幅区间股票数”，并展示正向 `1..10`、负向 `-1..-10` 的键形状。该文档属于第三方适配器资料，只作字段角色线索；它没有给出精确区间边界，也不能冒充 KPH 官方 schema。

## 保留样本与来源内闭环

按 [`scripts/capture_retention.py`](../../../scripts/capture_retention.py) 的 `MIN_CAPTURE_DATE=2026-10-15`，本次只使用 2026-10-23、2026-11-04、2026-11-17 三个留存请求样本；未使用 10-15 前任何 raw、ZHB 或缓存。逐批区间值、请求时刻和 raw SHA-256 见审计 CSV。

| 请求数据日（非来源日期声明） | `sum(rise_dist)` + `zt` = `rise_num` | `sum(fall_dist)` + `dt` = `fall_num` |
|---|---:|---:|
| 2026-10-23 | 4,442 + 84 = 4,526 | 900 + 7 = 907 |
| 2026-11-04 | 4,546 + 121 = 4,667 | 769 + 10 = 779 |
| 2026-11-17 | 1,289 + 37 = 1,326 | 4,042 + 77 = 4,119 |

两项等式在 3/3 响应中均为整数精确相等，且每个映射值均为非负整数；右侧总数及涨跌停数使用已于第 28 轮定案的同源路径。分箱总量与对应涨跌股票总数扣除涨跌停后的余数完全闭合，支持两映射按涨跌方向分组计数的有限释义。比较在单个响应内部完成，不依赖把请求日认作来源实际数据日。

## 日期、来源与未决边界

- 三个 KPH 候选响应均没有回显 `as_of_date`。审计表中的日期是请求日期，`captured_at` 是采集时刻；两者均不是来源实际数据日。本结论不确认行情数据日期，不建立日期锚，也不把这些样本用于跨源日频碰撞。
- KPH 官网的[快速入门索引](https://kaipanhong.com/quick-start/1)、[APP 介绍](https://www.kaipanhong.com/download-app)和[盘后教程](https://www.kaipanhong.com/article/42661)提供产品背景，但没有检索到 `market_emotion_kph` 键级 API 字典或分箱定义。Chrome 标签页元数据虽确认了 KPH 官网快速入门页，但本轮自动化读取失败；错误和实际使用的网页工具记录见网页核验文件。没有将开盘啦 KPL 页面或其数据套用于 KPH。
- `市场源(market_sources)::rise_dist/fall_dist` 在保留期 raw 中没有对应值证据，且短代码相同不代表来源身份相同；两条路径继续 `unverified`。不得从 KPH 候选输出推定它们是同一字段。

## 证据文件

- [三批原始区间值、精确加总与 raw 哈希](../research/20261129_kph_market_emotion_distribution_audit.csv)
- [公开网页核验与 Chrome 自动化阻断记录](public_web/20261129_kph_market_emotion_distribution.md)
- [开盘红官网](https://kaipanhong.com/)（仅用于来源产品身份，不提供本字段契约）
- [Levistock 0.1.8 固定版本字段文档](https://pypi.org/project/levistock/0.1.8/)（第三方适配器资料，非 KPH 官方契约）
