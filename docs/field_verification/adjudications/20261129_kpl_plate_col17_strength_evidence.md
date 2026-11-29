# 开盘啦精选板块 `col_17` 来源内重复字段核验

## 裁决范围

目标为注册表精确身份 `市场源(market_sources)::col_17`，对应采集证据路径 `kpl_plate_strength.[*].raw_columns.col_17`。本裁决限于项目当前 `stock_common/sc_kpl.py::get_kpl_plate_strength` 使用的 `RealRankingInfo / ZhiShuRanking / ZSType=7 / Type=1` 精选板块采集响应；不推广到 `Type=5` 历史区间响应，不建立跨源映射，也不推断来源实际行情日期、强度算法或单位。

## 保留响应逐行核对

在 2026-10-15 保留边界之后，检查了 26 个归档目录中的 KPL 精选板块响应：2026-10-15 目录没有记录，其余 25 批各有 20 条响应，共 500 条。逐行将 `raw_columns.col_17`、同一记录解析字段 `strength` 和原始 `raw_columns.col_02` 转为十进制数值精确比较：

- `col_17 == strength`：500/500；0 反例、0 缺失。
- `col_17 == raw_columns.col_02`：500/500；0 反例、0 缺失。
- `col_17` 有 475 个不同值，属于变化字段，不是恒值占位。

25 批采集运行阶段分布为盘后 11、非交易日 5、盘前 5、上午盘中 2、下午盘中 1、午休 1。所有批次的 `source_as_of_date` 均为空；阶段和采集目录只说明请求发生时点，不作为来源数据日。裁决依据是每一条响应内原始槽位与解析字段的直接相等关系，不把 25 个目录计作 25 个独立数据日。

逐记录和元数据证据见：

- 500 行对照：[`20261129_kpl_raw_columns_17_18_audit.csv`](../research/20261129_kpl_raw_columns_17_18_audit.csv)
- raw/meta 哈希与批次记录数：[`20261129_kpl_raw_columns_17_18_manifest.csv`](../research/20261129_kpl_raw_columns_17_18_manifest.csv)
- 运行时点、市场阶段和来源日期字段：[`20261129_kpl_raw_columns_17_18_capture_timing.csv`](../research/20261129_kpl_raw_columns_17_18_capture_timing.csv)

## Type=5 边界

2026-11-29 为排查历史查询差异，按项目现有 KPL 限流各执行一次 2026-11-27 `Type=5` 历史时段查询（09:25–09:30 与 14:55–15:00）。两份响应均返回 60 条记录；在两个区间中，`col_17` 与该历史响应自己的 `col_02` 均不相等。两次查询有 30 个共同板块代码，其中 `col_17` 跨区间相同 30/30，但该现象不能把 Type=5 槽位映射到 Type=1 的强度字段。查询时段和数值见 [`09:25–09:30`](../research/20261129_kpl_plate_strength_0925_0930_history_probe.csv)及[`14:55–15:00`](../research/20261129_kpl_plate_strength_1455_1500_history_probe.csv)。

公开资料没有给出该私有响应的官方数组槽位契约。第三方解析代码将 Type=1 row[17] 标为带问号的 `strength_close`，只能作为待核线索；开盘啦公开的产品说明仅解释板块强度概念，并未列出接口槽位。因此，本裁决不采用第三方命名作为依据，而以当前生产 Type=1 响应的 500 条同记录直接对应为依据，严格限定结论路径。见[开盘啦产品说明](https://www.kaipanla.com/article/38493)、[第三方接口记录](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.md)和[第三方解析代码](https://github.com/LowellLee/kpl/blob/master/kpl_client.py)。

## 结论

在项目当前 Type=1 精选板块响应中，`raw_columns.col_17` 是已解析字段 `strength`（原始 row[2]）的逐记录重复输出槽，500/500 精确相等，且不同采集运行阶段均观察到相同关系。将注册表精确身份 `市场源(market_sources)::col_17` 定案为 `strength`。这不表示所有 KPL API 模式中的位置 17 都与强度同义；尤其不延伸到 Type=5 历史区间查询。
