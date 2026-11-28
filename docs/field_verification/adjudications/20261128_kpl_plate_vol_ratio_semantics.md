# 2026-11-28 KPL 精选板块 `vol_ratio` 来源内语义核验

## 精确身份与结论

本裁决仅覆盖注册表中的两条同一响应路径：

- `市场源(market_sources)::vol_ratio` → `kpl_plate_strength[*].vol_ratio`
- `市场源(market_sources)::col_09` → `kpl_plate_strength[*].raw_columns.col_09` / `__raw_row__[9]`

**结论：**这是开盘啦精选板块榜单的**板块量比值**。`vol_ratio` 是项目将原始响应第 9 列（零基）映射后的名称；`col_09` 是该列的同响应原始别名。原始数值为无量纲比值。上游没有公开此精选板块指标的具体计算公式、参照时段、聚合方式或独立数据日期，因此这些属性继续留空/未确认。

不把此结论推广到 `开盘啦(kpl)::vol_ratio` 个股路径、KPH、竞价量比、其他 KPL 接口或其他 `market_sources` 子接口，不建立跨源 `mappings`，也不增加日期继承规则。

## 响应路径与标签证据

- 项目适配器 [`get_kpl_plate_strength()`](../../../stock_common/sc_kpl.py) 请求 `a=RealRankingInfo`、`c=ZhiShuRanking`、`ZSType=7`、`Type=1`；将 `row[9]` 映射到 `vol_ratio`，并在原始采集模式下保留 `raw_columns.col_09` 和 `__raw_row__[9]`。
- 第三方逆向资料 [KPL 接口说明](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.md)记录精选板块 `RealRankingInfo` / `ZhiShuRanking` / `ZSType=7` 响应样例，并把第 9 项标为“量比”；其 [KPL 接口表格记录](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.tables.md)还收录 `apiv=w44`、`VerSion=5.23.0.4` 请求及第 9 项示例值 `2.42`，注为“量比”。同仓库的[客户端解析器](https://github.com/LowellLee/kpl/blob/master/kpl_client.py)也将该精选板块响应的 `r[9]` 命名为 `vol_ratio`。这是公开逆向/抓包资料，不是开盘啦官方 API 字段合同；精确语义依赖其位置线索、项目适配实现和本项目同响应样本共同限定。
- 已尝试通过 Chrome 直接核对开盘啦官方文章[《聚焦三大数据，洞悉资金主攻方向》](https://www.kaipanla.com/article/39128)，但页面实际显示“暂无数据”并自动跳回首页；官网首页也未提供精选板块字段表。因此，本裁决不把搜索索引摘要当作官方定义，也不引用该文章来定义本字段或其公式。逐页访问结果见[公开网页核验记录](public_web/20261128_kpl_plate_vol_ratio.md)。

## 保留样本审计

按 [`capture_retention.py`](../../../scripts/capture_retention.py) 的保留边界，逐批读取含 `raw_market_sources.json` 与 `meta.json` 的日期目录。25 个非空精选板块响应共 500 行、127 个板块代码，逐行比较结果如下：

| 核验 | 比较数 | 相等 | 缺失 | 不一致 |
|---|---:|---:|---:|---:|
| 归一化 `vol_ratio` = `raw_columns.col_09` = `__raw_row__[9]` | 500 | 500 | 0 | 0 |

另有 1 个保留目录未含精选板块行，因没有目标字段而排除。逐行值见[审计 CSV](../research/20261128_kpl_plate_vol_ratio_audit.csv)，逐批 raw/meta SHA-256、文件大小和来源运行状态见[哈希清单](../research/20261128_kpl_plate_vol_ratio_manifest.csv)。25 个含数据批次的 `market_sources` 来源状态均为 `ok`。

审计时适配器文件 [`stock_common/sc_kpl.py`](../../../stock_common/sc_kpl.py) 的 SHA-256 为 `46740f4cf1e25bc2c881e12ca22626af56f8b9c335211e219a02749b21f23a55`；清单逐批重复记录该实现快照摘要。其后只在 `get_kpl_plate_strength()` 的 docstring 增加本裁决链接，未改动请求或解析逻辑。

`kpl_plate_strength` 响应及其来源元数据没有独立 `as_of_date`。因此 25 个归档批次只用于核对响应位置及适配器同响应别名，不将采集目录名或运行时间当成行情日期，不把批次数量描述成独立来源交易日，也不进行跨源日期碰撞。

## 未确认范围

- 原始量比的分母、回看窗口、精选板块成分加权/汇总方法及盘中刷新口径没有得到接口官方定义，均不写入字典。
- 开盘啦官网直接页面未能提供此字段定义，不作为公式证据。
- `col_09` 与 `vol_ratio` 是同响应同列的别名，不是两项独立观测。
- 同短代码的其他来源路径及聚合含义仍按各自来源身份审核；本裁决不令它们退出破解队列。
