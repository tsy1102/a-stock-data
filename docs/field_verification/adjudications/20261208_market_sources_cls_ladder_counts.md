# CLS 涨停梯队 count 路径定案与旧裸身份退役（2026-12-08）

## 范围

仅审阅 `市场源(market_sources)` 中 CLS 映射的 `cls_market_emotion.limit_up_board`。这不是与 KPL、KPH、TDX 或其他提供方的跨源碰撞；“财联社”官方文章仅作为 CLS 这组本地响应的同提供方公开值见证。没有采集、补采、健康探测、行情接口请求或缓存刷新。

## 路径与身份审计

按 [`scripts/capture_retention.py`](../../../scripts/capture_retention.py) 的保留下限 `2026-10-15`，扫描了全部 31 份保留期 `raw_market_sources.json` 及对应 `meta.json`。目录名与 `meta.data_date` 31/31 相符。对完整 JSON 树递归查找叶键 `count`：根级裸路径 `count` 为 0/31；实际观察到的完整路径恰为下列四条，没有第五种 `market_sources` count 路径：

- `cls_market_emotion.limit_up_board.一板.count`
- `cls_market_emotion.limit_up_board.二板.count`
- `cls_market_emotion.limit_up_board.三板.count`
- `cls_market_emotion.limit_up_board.高度板.count`

31 份 raw 的路径、值、状态、采集单元时间及 raw/meta SHA-256 见[完整路径清单](../research/20261208_market_sources_count_path_inventory.csv)。值均是非负整数字符串。该清单证明路径歧义和序列化形态；旧批次的值本身不用于语义定案。

因此，历史 `市场源(market_sources)::count` 是没有唯一含义的裸叶名。它不能任选一个梯队作为承接项，按 `disproved / retired_legacy_path` 退役，含义中列出四条拆分路径并保留原状态快照。该裁决只处理 market_sources 的精确身份；`reports::count`、`同花顺-fuyao::count` 等其他来源记录不作修改。

## 盘后语义样本

语义核验只使用 7 个有精确 CLS 子接口 `collector_started_at`、子接口状态为 `ok` 且采集时间在北京时间 15:00 后的响应批次：2026-11-16 至 11-19、11-24 至 11-26。七批的 `source_as_of_date` 均为空；请求数据日、目录名、全局 `run_datetime` 和同批其他接口日期均未被当作来源日期。各批次只因四组计数与同日财联社文章中的涨停总数、连板总数逐值吻合，作为这七个特定批次的日期和值见证，不建立通用日期继承规则。逐批时间、分组原值、两个加总、文章 URL 及 raw/meta 哈希见[七批盘后核验表](../research/20261208_cls_ladder_count_sample_audit.csv)。

七批中，一板/二板/三板/高度板计数和分别为 `32/37/41/23/55/51/65`，逐批等于响应 `up_ratio_num` 和文章公布的全市场涨停股数（7/7）；排除一板后的分组和为 `11/6/8/5/30/14/14`，逐批等于文章公布的连板股数（7/7），无反例。财联社 11 月 16 日、17 日和 19 日文章可直接复核总涨停数及连板数；其余四篇文章链接、逐值及对应采集批次见核验表和[既有 CLS 市场情绪证据](20261127_cls_market_emotion_semantics_evidence.md)。

## 四条路径的结论

四个 `count` 的共同已证范围是：它表示 CLS 涨停梯队响应中、由父路径所标记分组的股票家数，单位“只”。按各自分组标签分别登记为：

| 完整路径 | 定案分组 | canonical |
|:--|:--|:--|
| `cls_market_emotion.limit_up_board.一板.count` | “一板”组股票家数 | `cls_market_limit_up_ladder_one_board_group_stock_count` |
| `cls_market_emotion.limit_up_board.二板.count` | “二板”组股票家数 | `cls_market_limit_up_ladder_two_board_group_stock_count` |
| `cls_market_emotion.limit_up_board.三板.count` | “三板”组股票家数 | `cls_market_limit_up_ladder_three_board_group_stock_count` |
| `cls_market_emotion.limit_up_board.高度板.count` | “高度板”组股票家数 | `cls_market_limit_up_ladder_height_board_group_stock_count` |

财联社公开产品介绍称其“涨停梯队”模块按连板高度排列全天涨停股，支持这些分组属于梯队家数统计。公开资料与现有样本均未证实各组的精确连板门槛、特殊证券筛选以及组间是否严格互斥；“高度板”的具体边界也未确认。字典只记录已证实的分组计数角色，不扩写算法细节。CLS 子接口的来源身份仍按既有 registry 标记为未确认，不创建跨源 mappings。

## 来源与公开材料

项目将固定版本 `levistock==0.1.8` 的 `market_emotion_cls()` 原样保存在 `raw_market_sources.json#/cls_market_emotion`；精确路径与父对象既有裁决见[CLS 市场情绪证据](20261127_cls_market_emotion_semantics_evidence.md)。财联社公开资料：

- [涨停梯队产品介绍](https://www.cls.cn/detail/2064813)
- [11 月 16 日涨停分析](https://api3.cls.cn/share/article/2535371?app=&os=ios&sv=810)
- [11 月 17 日涨停分析](https://m.cls.cn/detail/2536520)
- [11 月 18 日涨停分析](https://www.cls.cn/detail/2537800)
- [11 月 19 日涨停分析](https://api3.cls.cn/share/article/2538902?app=&os=android&sv=869)
- [11 月 24 日涨停分析](https://www.cls.cn/detail/2542843)
- [11 月 25 日涨停分析](https://api3.cls.cn/share/article/2544033?app=&os=CailianpressWeb&sv=835)
- [11 月 26 日涨停分析](https://m.cls.cn/detail/2545297)

## 实施与回归边界

- 将裸 `市场源(market_sources)::count` 作为歧义历史路径退役；保留 `superseded_status_evidence` 和注册表 parity 身份。
- 将上述四条完整运行路径分别登记、分别定案；不把一组释义复制成其他提供方的映射。
- 不更改采集行为、来源日期、缓存、限流、其他 `count` 身份或历史 raw。
