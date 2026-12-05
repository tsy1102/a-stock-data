# KPL W8 来源身份与字段定案更正（2026-12-06）

## 裁决结论

`ZhiShuStockList_W8` 是项目适配器直接请求 `apphis.longhuvip.com` 的 KPL 个股接口，不能继续登记在 `开盘啦(kpl)` 的聚合历史标签下。现将其精确登记为 `开盘啦(kpl_w8)`：同属 KPL 产品族，不建立日常运行别名，不进入每日采集碰撞输入，不具备官方锚资格。`开盘啦(kpl)` 继续表示历史 `market_sources` 聚合标签及其他未精确到 W8 的记录；`开盘啦(kpl_limit_up_detail)` 仍表示独立的 DailyLimitPerformance 个股明细接口。

字段路径迁移按完整路径处理。W8 独有的 29 条旧路径移至 `开盘啦(kpl_w8)`；`amplitude`、`code`、`vol_ratio` 仍保留在通用 KPL 身份，同时另建 W8 路径；`Day` 是 W8 响应顶层日期标签，另建 W8 路径并保留既有 KPL 市场情绪日期路径。W8 对应的 4 个同名项不被合并或互相继承状态。旧 `kpl::code` 的状态恢复为未验证，因为原验证只针对 W8。

同时删除误从 KPL 交叉说明中抽取的 `kpl::f162`、`kpl::f163` 伪路径；它们是东方财富字段编号，不是 W8 响应键。修正 10 条既有 KPL 涨停明细补录的矩阵显示来源，使其指向精确来源 `开盘啦(kpl_limit_up_detail)`，与 2026-11-18 来源身份更正一致。

W8 共有 33 条当前登记字段路径。其中 12 条按精确来源路径重新核验为 verified：既有核心字段 7 条、PE 3 条、现价 1 条，以及新核实的响应日期 `Day` 1 条。其余 21 条保持 unverified；不把三方字段表单独当作官方接口契约，也不因此生成 KPL 与 KPH、东财或其他提供方的映射或替代关系。

## 日期字段 `Day`

保留的两份 W8 原始响应均于 2026-12-05 采集，但请求参数 `Date` 不同：一份请求 `2026-11-20`，响应 `Day=2026-11-20`；另一份请求 `2026-12-04`，响应 `Day=2026-12-04`。因此将精确路径 `开盘啦(kpl_w8)::Day` 定义为“W8 响应标示的目标数据日期，与请求 `Date` 参数一致”，单位 `YYYY-MM-DD`。此定义区分数据目标日与采集自然日；它不单独证明响应中每个业务值的逐字段日期契约。

证据：[`2026-11-20 W8 原始样本`](../research/20261205_kpl_w8_20261120_sample.json)、[`2026-12-04 W8 原始样本`](../research/20261205_kpl_w8_20261204_sample.json)。两份样本记录的采集时刻、请求日期和响应日期均可直接核对。

## 来源与字段证据

- 项目请求入口：[`kpl_get_stock_list_w8()`](../../../stock_common/sc_datasource/_pools.py)，主机 `apphis.longhuvip.com`，动作 `ZhiShuStockList_W8`，响应列表为 `data.list`。
- 开盘啦官网首页列示价格、涨跌幅、主力净额、主力买入、主力卖出、实际流通和风口概念等产品字段：[开盘啦官网](https://www.kaipanla.com/page)。该页面证明产品标签，不被扩大解释成 W8 的键级 API schema。
- 12 月 4 日 W8 样本的逐字段审计见[字段审计 CSV](../research/20261205_kpl_w8_20261204_field_audit.csv)；原核心字段研究见[12 月 5 日裁决](20261205_kpl_w8_core_fields.md)。

| 路径组 | 比较 | 命中 | 反例 | 适用边界 |
|:--|--:|--:|--:|:--|
| `code`、`name`、`board_tag`、`change_pct`、`main_buy`、`main_sell` | 27 条 W8 行；仅 605018 与同日 KPL DailyLimitPerformance 重叠 | 重叠证券 1/1；官方产品标签与原始响应角色一致 | 0 | 26 条非重叠行不计为跨接口命中；不证明两接口可替代 |
| `main_net` | 同日 W8 27 行，核验 `main_buy + main_sell` | 27/27 精确成立 | 0 | 卖出额为负；只证明该样本中的算术关系 |
| `pe_dynamic`、`pe_ttm`、`pe_static` | 2026-11-20 的 23 只股票，分别与 Eastmoney `f162`、`f164`、`f163` 比较；容差 0.01 | 各 23/23 | 0 | 官方东财估值定义提供语义锚；数值近似独立记录，不声称 KPL 官方键级 schema |
| `price` | 同一 23 只股票，与 Eastmoney `f43` 比较 | 23/23 精确相等 | 0 | 只确认现价与元单位，不外推至其他采集时段 |
| `Day` | 两个不同请求 `Date`，响应标签各自与请求值比较 | 2/2 | 0 | 只确认 W8 响应日期标签与请求参数对应，不替代逐字段数据日期校验 |

结构化的来源内实证裁决见[决定文件](20261206_kpl_w8_corrected_empirical_semantics.json)。所有字段均限定在 `开盘啦(kpl_w8)` 的精确路径。

## 未决路径

下列 21 条 W8 路径仍为 `unverified`，没有仅凭拼音、三方 README 或近似名称定案：

`actual_float_mv`、`amount`、`amplitude`、`big_order_net_3m`、`circ_mv`、`close_seal_amount`、`inst_increase_q1`、`lead_count`、`limit_pattern_text`、`max_seal_amount`、`net_flow_ratio`、`pb`、`period_change`、`popularity_rank_chg`、`popularity_value`、`real_turnover_rate`、`sell_flow_ratio`、`speed`、`total_mv`、`turnover_pct`、`vol_ratio`。

同名 `amplitude`、`vol_ratio` 的通用 KPL 路径仍是独立未验证记录。后续只在出现新的官方标签、同数据日公开页面数值或可重复公式证据时再推进；既有样本不足时轮换到其他字段，不重复空转。

## 字典与运行边界

- 注册表新增 `开盘啦(kpl_w8)` 的研究来源身份和 33 条字段路径；它没有 `runtime_aliases`，因此不影响生产采集或每日碰撞输入。
- 规范 `source_lineage.json` 将 W8 与 `开盘啦(kpl_limit_up_detail)` 放在同一 KPL 产品族，但保留不同接口身份。它与 KPH、东方财富等来源保持独立。
- 重新生成字段字典、未知字段队列和字段矩阵；状态统计以生成后的 `docs/unknown_fields.md` 为准。
- 本轮不请求新采集、不重放东财接口。保留现有 11 月 20 日与 12 月 4 日 W8 研究样本及其来源记录。
