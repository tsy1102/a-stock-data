# 2026-11-27 CLS 市场情绪字段来源内实证证据

复核人：Codex evidence review；复核日期：2026-11-27；范围：`市场源(market_sources)` 的 `cls_market_emotion` 精确响应路径；仅核验 `up_ratio_num`、`up_open_num`、`up_ratio`、`limit_up_board`。

## 路径与来源范围

[`stock_common/sc_datasource/_misc.py`](../../../stock_common/sc_datasource/_misc.py) 的 `get_cls_market_emotion()` 调用 `levistock.market_emotion_cls()`，返回其非空字典；[`docs/levistock_source_reconciliation_20261010.md`](../../levistock_source_reconciliation_20261010.md) 将该方法追溯至财联社 `x-quote.cls.cn` 市场情绪接口，归档路径为 `raw_market_sources.json → cls_market_emotion`。本裁决只适用于这四个精确路径，不改 `市场源(market_sources)` 的复合来源身份，不建立跨源映射。

按 [`scripts/capture_retention.py`](../../../scripts/capture_retention.py) 的 `MIN_CAPTURE_DATE=2026-10-15` 扫描保留样本，找到 7 个成功且非空的 `cls_market_emotion` 批次：2026-11-16 至 11-19、11-24 至 11-26。七份 `meta.json` 均记 `status=ok`、`identity_status=unconfirmed`、`source_as_of_date=null`。接口没有响应日期；目录名、请求目标日、运行时点和 `market_phase` 均未单独用作来源日期证据。以下只为这七个具体批次建立人工值见证：响应中的涨停数、封板未遂数和封板率三元组与财联社同日收盘文章完全吻合。不得外推为自动日期规则或用于其他批次/端点。

## 七个批次的完整比较

文章中的“连板股总数”一并用于核对梯队计数。公开文章的标示日期和发布时点取自文章正文；批次目录仅作为本地样本定位符。

| 财联社文章日期 | 本地批次索引 / meta 运行时间 | raw：涨停数 / 封板未遂 / 封板率 | CLS 文章：涨停数 / 封板未遂 / 封板率 / 连板股数 | 梯队 `一/二/三/高` 计数 | `raw_market_sources.json` SHA-256 | `meta.json` SHA-256 | 官方文章 |
|---|---|---|---|---|---|---|---|
| 2026-11-16 | `20261116` / 2026-11-17 14:17:24 | 32 / 16 / 67.00% | 32 / 16 / 67% / 11 | 21 / 8 / 2 / 1 | `9aea7ab90ee8bd806b2f02a4f41e692f593e92b8950f5fdd1c5928a4ad83bd4a` | `720411ce4f47dcdb0a317ba1b9f8ae8ab0c3e919131962625fd7ab6ede2fe788` | [11月16日涨停分析](https://api3.cls.cn/share/article/2535371?app=&os=ios&sv=810) |
| 2026-11-17 | `20261117` / 2026-11-18 12:02:17 | 37 / 20 / 65.00% | 37 / 20 / 65% / 6 | 31 / 5 / 1 / 0 | `e24107af74640a2731dca87c7a4c40b5638e5b63fc3123f2141b4e7d50e302f5` | `0660a582d15965fe342d562bdd09fe5f8010c023546caafb075d57969ae4e037` | [11月17日涨停分析](https://m.cls.cn/detail/2536520) |
| 2026-11-18 | `20261118` / 2026-11-19 10:30:55 | 41 / 24 / 63.00% | 41 / 24 / 63% / 8 | 33 / 7 / 0 / 1 | `b3f11928136622b4dc3aef81735216f02eba899ace37c709ddec81d688e09f93` | `445a8339654ea7b01d83a28e159663c2656622a24a3305176be657e3c167f9b0` | [11月18日涨停分析](https://www.cls.cn/detail/2537800) |
| 2026-11-19 | `20261119` / 2026-11-20 08:21:22 | 23 / 24 / 49.00% | 23 / 24 / 49% / 5 | 18 / 2 / 3 / 0 | `db0c148f4107b7ea56fb07de5cf5bb1abd94cdb640132cf4cf2822cf473fe402` | `c33dd40b7f340d0009987b4889f421c6bef8cf543f91b5caff0ce3501f07fe7f` | [11月19日涨停分析](https://api3.cls.cn/share/article/2538902?app=&os=android&sv=869) |
| 2026-11-24 | `20261124` / 2026-11-24 20:24:38 | 55 / 68 / 45.00% | 55 / 68 / 45% / 30 | 25 / 25 / 4 / 1 | `000a44ab566013f770a9a2987f63cb797cb3eb1367ff32d6ee1447ecfee1ca7f` | `01b70b731c686be722703dd6e198502c34178069436307e5ce26b637af02eaf4` | [11月24日涨停分析](https://www.cls.cn/detail/2542843) |
| 2026-11-25 | `20261125` / 2026-11-26 10:09:19 | 51 / 30 / 63.00% | 51 / 30 / 63% / 14 | 37 / 5 / 6 / 3 | `9da27aed9fa57df511b69dc4b98de9be37f75193bf3c2447d282bf547a480991` | `bf663406c0b458a59e3674fd22a390dac02a7127c184037e30562b5c2bdb323a` | [11月25日涨停分析](https://api3.cls.cn/share/article/2544033?app=&os=CailianpressWeb&sv=835) |
| 2026-11-26 | `20261126` / 2026-11-27 09:09:53 | 65 / 29 / 69.00% | 65 / 29 / 69% / 14 | 51 / 8 / 4 / 2 | `3cb20d1981a4fde97a55be4043aaab8716d966eb6e1731661c975c443c1bbd64` | `3c0cb251534bc38efe501965f39cb6107c477c6ac6b09a46e10ffea51d093425` | [11月26日涨停分析](https://m.cls.cn/detail/2545297) |

### 字段结论与范围

- `up_ratio_num`：财联社该市场统计所列涨停股票数；7/7 与同日文章逐值相等，单位“只”。
- `up_open_num`：财联社该市场统计所列封板未遂股票数（项目旧注释称“炸板”）；7/7 与同日文章逐值相等，单位“只”。证据不进一步断言该计数是否排除 ST/退市股。
- `up_ratio`：财联社文章称“封板率”，明确标注该比率不含 ST 股、退市股；raw 7/7 与文章公布的整数百分比相等，单位 `%`。七个样本的数值也都与 `up_ratio_num / (up_ratio_num + up_open_num) × 100` 的整数百分点结果一致（例如 65/(65+29)=69.15%，raw/文章显示 69%）。这支持实测关系，不等于获得服务端精确过滤集合、分母实现或舍入算法的接口契约。
- `limit_up_board`：结构化涨停梯队统计。七份响应中 `一板/二板/三板/高度板` 的 `count` 之和均等于 `up_ratio_num`；其中二板及以上的 `count` 之和均等于 CLS 文章的“连板股总数”。因此对象层级及 `count` 的分组角色有 7/7 外部数据验证。
- `limit_up_board.*.continuous_rate`：相邻可用批次的 5 组转板率数值与前一交易日相应梯队的晋级比例吻合，支持其含义为连板晋级率。11-16 与 11-24 缺少紧邻前一交易日的 CLS 梯队样本，未纳入该项计算。11-17 的一板晋级样本为 1/8=12.5%，接口返回 12%；精确取整/截断方式仍未确定。`高度板` 的精确板数门槛以及各类特殊证券过滤也未由这些样本和文章完整说明；本裁决不声称已还原这些算法细节。

因此，本次定案只确认四个精确路径的字段角色、单位/结构和已经验证的范围；不改变来源身份、不新增映射、不建立全局日期继承、不把未验证的过滤与舍入算法写成事实。比较数为 `up_ratio_num`、`up_open_num`、`up_ratio` 各 7/7；`limit_up_board` 对象与 count 分组为 7/7，晋级率的跨日计算为 5 组可比较批次、0 个语义反例。
