# 2026-11-29 KPL 精选板块 Type=1 字段来源内语义核验

## 裁决范围

本轮核验 `市场源(market_sources)` 中六组精选板块 Type=1 字段及其原始列别名：

| 规范字段 | 原始列 | 接口逆向文档标签 | 本轮确认范围 |
|---|---:|---|---|
| `speed` | `col_04` / `row[4]` | 涨速 | 精选板块涨速指标；不确认计算窗口、单位或刷新时点 |
| `circulation_value` | `col_10` / `row[10]` | 流通值 | 精选板块流通市值字段；不确认单位、成分汇总算法或日期 |
| `big_order_300w_net` | `col_12` / `row[12]` | 300万大单净额 | 精选板块 300 万大单净额字段；不确认分类/聚合算法、单位或日期 |
| `total_value` | `col_13` / `row[13]` | 总市值 | 精选板块总市值字段；不确认单位、成分汇总算法或日期 |
| `pe_now` | `col_15` / `row[15]` | 今PE | 精选板块“今 PE”字段；不确认静态、动态或 TTM 口径及预测期 |
| `pe_next` | `col_16` / `row[16]` | 明PE | 精选板块“明 PE”字段；不确认预测口径、预测期或算法 |

结论仅针对当前接口 `RealRankingInfo / ZhiShuRanking / ZSType=7 / Type=1` 的上述完整路径。每个 `col_NN` 是其对应规范字段在同一响应行中的原始槽位别名。没有建立跨来源映射，也没有把结论推广到 KPL Type=5 历史区间、KPL 个股、KPH、其他 `market_sources` 子接口或其他来源。

## 上游标签及项目解析映射

- 项目适配器 [`get_kpl_plate_strength()`](../../../stock_common/sc_kpl.py) 请求 `a=RealRankingInfo`、`c=ZhiShuRanking`、`ZSType=7`、`Type=1`。其解析器将 `row[4]`、`row[10]`、`row[12]`、`row[13]`、`row[15]`、`row[16]` 分别写入 `speed`、`circulation_value`、`big_order_300w_net`、`total_value`、`pe_now`、`pe_next`；原始采集保留 `raw_columns.col_NN` 与 `__raw_row__`。
- 固定提交 [LowellLee/kpl `KPL接口.md`](https://github.com/LowellLee/kpl/blob/f6338a0aa0c0743c0a4f696f75bec452ccbff647/KPL%E6%8E%A5%E5%8F%A3.md#L1002-L1037) 将同一精选板块 `RealRankingInfo` 接口的列 `[4]` 标为“涨速”、`[10]` 标为“流通值”、`[12]` 标为“300万大单净额”、`[13]` 标为“总市值”、`[15]` 标为“今PE”、`[16]` 标为“明PE”。同仓库固定提交的[解析器](https://github.com/LowellLee/kpl/blob/f6338a0aa0c0743c0a4f696f75bec452ccbff647/kpl_client.py#L1499-L1552) 在 `_parse_sector_rows()` 中把对应原始槽位映射到 `speed_pct`、`circ_mv`、`big_order_net`、`total_mv`、`pe_today`、`pe_next`。
- 上述仓库将其材料描述为开盘啦私有 API 的逆向文档，不是开盘啦官方字段合同。开盘啦官方文章将“强度”描述为结合板块权重股、涨停数、人气、成交额和市场情绪的综合指标，并提到区间强度/净额/成交额，但没有定义本轮六列的 API 槽位或算法，见[官方产品说明](https://www.kaipanla.com/article/38493)。官方关于“机构增仓”的说明称其随季度财报数据更新，但这不能用于推定本轮 PE、市值或涨速字段的来源日期，见[官方机构增仓说明](https://www.kaipanla.com/article/42063)。因此，注册表只记录有限的来源内标签/角色，不把逆向文档表述成官方合同。

## 保留样本及逐行审计

按 [`capture_retention.py`](../../../scripts/capture_retention.py) 的保留边界 `2026-10-15` 检查 26 个日期目录：25 个批次各含 20 条精选板块 Type=1 记录，共 500 行、127 个不同板块代码；`2026-10-15` 目录没有目标行，故排除。逐行使用十进制定值比较原始 `__raw_row__[index]`、`raw_columns.col_NN` 与适配器规范化字段，结果如下：

| 核对关系 | 比较数 | 完全相等 | 不一致/缺失 |
|---|---:|---:|---:|
| `row[4]` = `col_04` = `speed` | 500 | 500 | 0 |
| `row[10]` = `col_10` = `circulation_value` | 500 | 500 | 0 |
| `row[12]` = `col_12` = `big_order_300w_net` | 500 | 500 | 0 |
| `row[13]` = `col_13` = `total_value` | 500 | 500 | 0 |
| `row[15]` = `col_15` = `pe_now` | 500 | 500 | 0 |
| `row[16]` = `col_16` = `pe_next` | 500 | 500 | 0 |

逐行值、批次和 adapter 文件 SHA-256 分别记录于[字段审计 CSV](../research/20261129_kpl_plate_type1_columns_audit.csv)、[批次哈希清单](../research/20261129_kpl_plate_type1_columns_manifest.csv)及[汇总统计](../research/20261129_kpl_plate_type1_columns_summary.csv)。25 个非空批次共 500 行全部参与比较；该 KPL 接口没有独立 `as_of_date`，所以这些批次只用于相同响应的路径/解析别名审计，不作为 25 个独立行情数据日，也不从目录日期或采集时间推断字段观测日期。

字段单位没有被本轮资料明确写出，故字典单位留空。金额单位、涨速百分数口径及 PE 是静态/动态/TTM/预测口径，都不作推断。批次值的变化范围用于排除简单恒定占位，但不代替槽位标签与来源日期证据。

## `col_11` 保持未知

同一接口的 `row[11]` 在逆向接口示例中出现数值 `2.66`，但没有字段注释；对应第三方解析器仍命名为 `field_12`，并把“大单净额占比”列为未确认猜测。该仓库另处出现的“净成占比”没有绑定到本接口的第 11 槽，不能据此移植语义。本轮 500 条留存值中 `col_11` 有 360 个不同值，范围为 `-4.25` 至 `10.98`，因此它不是恒定占位；但与 `change_pct` 的相关性（Pearson `r=0.8912`）既不构成逐值恒等，也不能区分比例、强度变换或共同趋势。尝试的主力净额/成交额及 300 万大单净额/成交额比例均未得到可定案的稳定映射。继续保留 `col_11` 未验证，并列为后续目标；不因名称猜测或相关性停止破解。

## 适配器快照与复核边界

样本审计时 `stock_common/sc_kpl.py` SHA-256 为 `46740f4cf1e25bc2c881e12ca22626af56f8b9c335211e219a02749b21f23a55`。本裁决只改变字段注册状态和生成视图，不更改采集请求、解析器、缓存或限流行为。任何 Type=5 槽位、其他板块端点、原始单位、PE 详细口径、公式及来源数据日期均需独立证据，不由本次裁决继承。
