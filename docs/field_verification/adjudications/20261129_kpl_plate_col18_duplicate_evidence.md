# 开盘啦精选板块 `col_18` 来源内实证

## 裁决范围

目标为注册表精确身份 `市场源(market_sources)::col_18`，捕获路径限定为 `kpl_plate_strength.[*].raw_columns.col_18`。本结论只覆盖项目当前 `stock_common.get_kpl_plate_strength` 的默认 `Type=1` 精选板块采集路径；不推广到同一私有接口的历史 `Type=5` 区间查询，不建立跨源映射。

项目适配器在 `stock_common/sc_kpl.py::get_kpl_plate_strength` 中固定请求 `a=RealRankingInfo`、`c=ZhiShuRanking`、`ZSType=7`、`Type=1`，将原始 `row[3]` 写入 `change_pct`，并将原始数组各位置保留在 `raw_columns`。因此 `raw_columns.col_18` 对应同一条响应的 `row[18]`，`change_pct` 对应 `row[3]`。

## 保留归档逐行核验

只读检查了保留边界 `2026-10-15` 之后的 `raw_market_sources.json`：26 个目录中，25 个目录各有 20 条 `kpl_plate_strength` 记录；`2026-10-15` 目录没有该单元记录。对 500 条记录逐行比较 `raw_columns.col_18` 与解析后的 `change_pct`，使用十进制数值精确相等比较，结果 **500/500 匹配、0 反例、0 缺失**。其中 479 个不同的 `col_18` 数值，包含正值、负值和零，排除了恒定占位值造成的伪匹配。唯一的词面差异是零值在原数组中为 `0`、解析字段为 `0.0`；二者十进制数值相等，没有使用舍入容差。

采集目录只用于定位响应批次，不作为 25 个独立来源数据日。较早归档的来源 `as_of_date` 未确认；本结论来自同一条响应内原始槽位与解析字段的直接逐行对应，不推断这些批次的实际行情日期。`20261127/meta.json` 当前记录 `kpl_plate_strength` 在 `2026-11-27T16:50:51+08:00` 开始采集、`market_phase=closed`、`source_as_of_date=null`；顶层元数据后来因同目录其他单元补采而更新，逐单元时间仍保持原值。

证据文件：

- 500 行逐记录审计：[`20261129_kpl_raw_columns_17_18_audit.csv`](../research/20261129_kpl_raw_columns_17_18_audit.csv)
- 26 批 raw/meta 哈希及记录数清单：[`20261129_kpl_raw_columns_17_18_manifest.csv`](../research/20261129_kpl_raw_columns_17_18_manifest.csv)
- 采集运行时间、市场阶段和来源日期字段审计：[`20261129_kpl_raw_columns_17_18_capture_timing.csv`](../research/20261129_kpl_raw_columns_17_18_capture_timing.csv)

## 请求模式边界复核

为检验第三方把末两列描述为“收盘强度/收盘涨幅”的说法，2026-11-29 通过项目 `sc_kpl._post("his", ...)` 和既有来源限流，对 KPL 历史 `Type=5` 接口各请求一次 2026-11-27 的两个时段。两次都返回 `errcode="0"`、`Day=["2026-11-27"]` 和 60 条 19 列记录；没有重试。

| 请求 | `col_17` 与同响应 `col_02` | `col_18` 与同响应 `col_03` | 同日盘后快照交叉核对 |
|---|---:|---:|---|
| `RStart=0925, REnd=0930`（12:14:23.683–12:14:23.981 +08:00） | 0/60 相等 | 60/60 相等 | 12 个共有板块中，`col_17` 与 11/27 盘后 `strength` 相同 9/12；`col_18` 与盘后 `change_pct` 相同 0/12 |
| `RStart=1455, REnd=1500`（12:16:46.269–12:16:46.584 +08:00） | 0/60 相等 | 0/60 相等 | 17 个共有板块中，`col_17` 与盘后 `strength` 相同 13/17；`col_18` 与盘后 `change_pct` 相同 0/17 |

两次 `Type=5` 查询有 30 个相同板块代码：`col_17` 在 30/30 记录中保持相同，而 `col_18` 在 0/30 记录中保持相同。`col_18` 随 `RStart/REnd` 改变，说明该历史区间接口上下文中的含义不能直接等同于盘后快照；项目生产采集固定 `Type=1`，故这些 `Type=5` 行不计入上述 500 行裁决样本。逐行时段结果见 [`0925–0930 查询`](../research/20261129_kpl_plate_strength_0925_0930_history_probe.csv)和[`1455–1500 查询`](../research/20261129_kpl_plate_strength_1455_1500_history_probe.csv)。

这一边界检查只表明 Type=5 与 Type=1 是不同的响应模式；Type=5 的 `col_17` 差异不能反证生产 Type=1 中的逐行重复关系。对 Type=1 的 `col_17` 另有独立的 500 行审定记录，见 [`20261129_kpl_plate_col17_strength_evidence.md`](20261129_kpl_plate_col17_strength_evidence.md)。KPL 官方产品文章说明“板块强度”是综合指标，但没有公开 `RealRankingInfo` 数组槽位映射；第三方私有接口仓库只作为解析线索，不能代替官方契约。见[开盘啦官方产品说明](https://www.kaipanla.com/article/38493)、[第三方 KPL 接口记录](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.md)和[第三方解析代码](https://github.com/LowellLee/kpl/blob/master/kpl_client.py)。

## 结论

在项目现用的 `Type=1` KPL 精选板块采集路径中，`col_18` 是同一响应 `col_03`（已登记为 `change_pct`）的重复原始输出槽，数值语义为该响应当前口径下的板块涨跌幅。定义不声称其单位、计算窗口或来源日期契约；特别不称其为历史 `Type=5` 查询的收盘涨幅。500 条保留响应均支持该结论，无反例。故可将精确路径 `市场源(market_sources)::col_18` 来源内定案为 `change_pct`。

本证据仅裁决 `col_18`。`col_17` 的 Type=1 来源内重复关系由前述独立证据限定并裁决；此处 Type=5 边界数据不用于扩大或推翻该决定。
