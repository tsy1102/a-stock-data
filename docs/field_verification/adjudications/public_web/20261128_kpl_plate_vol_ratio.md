# 2026-11-28 KPL 精选板块 `vol_ratio` 网页核验记录

## 候选与来源身份

- 精确注册身份：`市场源(market_sources)::vol_ratio`。
- 采集子接口：`market_sources.kpl_plate_strength`；`capture_catalog.py` 将其标为 `provider_hint=KPL`、`identity_status=unconfirmed`。总来源 `market_sources` 是多源聚合包装；本记录只讨论此 KPL 子接口，不把整个运行来源等同于 KPL，也不改写来源谱系。
- 项目接口实现：[`get_kpl_plate_strength()`](../../../../stock_common/sc_kpl.py) 使用 `RealRankingInfo`、`ZhiShuRanking`、`ZSType=7`、`Type=1`，把响应 `row[9]` 映射为 `vol_ratio`。
- 候选解释：该列是开盘啦精选板块榜单的板块量比指标。
- 主要替代解释：`vol_ratio` 是项目/第三方解析器的命名，可能只表示某个未公开算法的比率项；板块成分聚合口径、比较时段与“个股量比”或“竞价量比”可能不同。
- 区分条件：需要开盘啦官网或官方接口资料明确将此精确榜单及响应列标为板块量比；确定计算公式还需该接口的分母、时间窗或聚合规则。当前官方网页未满足这些条件。

## 官方页面检查

Chrome 页面均核对了完整 HTTPS URL、标题和实际可见内容：

| 页面 | 访问时间（北京时间） | 可见结果 | 对本字段的证据状态 |
|---|---|---|---|
| [开盘啦文章 `/article/39128`](https://www.kaipanla.com/article/39128) | 2026-11-28 14:15 左右 | 页面标题为“开盘啦”，正文为“暂无数据，5 秒后自动跳转回首页”；随后回到官网首页。 | `blocked`；没有可复核的板块字段标签或值。未使用搜索索引摘要作为字段定义。 |
| [开盘啦官网首页](https://www.kaipanla.com/) | 2026-11-28 14:15:39 | 页面标题为“开盘啦”，可见快速入门、最新资讯、下载和公司信息；未见精选板块榜单字段表。 | `inconclusive`；不能确认 `RealRankingInfo` 的列名、row[9] 或计算公式。 |

访问时间为 Chrome 页面观察时的本地时间记录；GitHub 页面在随后 14:18–14:20 左右打开。没有登录、调用私有账户数据或操作产品功能。

## 第三方接口资料（次级证据）

- [LowellLee/kpl 接口说明](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.md)列出精选板块 `RealRankingInfo`、`c=ZhiShuRanking`、`ZSType=7` 响应样例，并把数组第 9 项标为“量比”。该页面为公开逆向资料，不是开盘啦官方接口合同。
- [LowellLee/kpl 表格抓包记录](https://github.com/LowellLee/kpl/blob/f6338a0aa0c0743c0a4f696f75bec452ccbff647/KPL%E6%8E%A5%E5%8F%A3.tables.md)中 w44 / 5.23.0.4 请求示例的参数含 `a=RealRankingInfo`、`c=ZhiShuRanking`、`ZSType=7`；响应样例第 9 项为 `2.42`，并标作“量比”。该样例主机是 `apphwshhq.longhuvip.com`，与项目使用的 `apphq.longhuvip.com` 不同，故只作同类 KPL 接口位置线索。
- 同仓库 [`kpl_client.py`](https://github.com/LowellLee/kpl/blob/master/kpl_client.py) 的精选板块解析器把 `r[9]` 命名为 `vol_ratio`。它和前两项均为同一第三方仓库材料，不能冒充独立官方确认。

对比项目留存 raw 的[逐行审计](../research/20261128_kpl_plate_vol_ratio_audit.csv)：保留边界后的 25 个非空批次、500 条记录中，适配值 `vol_ratio`、原始别名 `raw_columns.col_09` 与 `__raw_row__[9]` 为 500/500 完全相等。这证明项目解析映射稳定；它不是 500 个独立外部标签命中或 500 个已确认来源交易日。

## 结论范围

公开网页核验结果为：官方网页 `blocked` / `inconclusive`；第三方资料为次级位置/标签线索。结合项目同响应解析和 500 条留存路径审计，可作来源内、精确路径的 E3 标签/角色定案，但不得表述成官方 API 契约。登记“开盘啦精选板块榜单的板块量比值”，不确认计算公式、分母、参照窗口、板块聚合方式、刷新口径或来源数据日期；不套用另一功能的竞价量比公式，不创建跨源映射。
