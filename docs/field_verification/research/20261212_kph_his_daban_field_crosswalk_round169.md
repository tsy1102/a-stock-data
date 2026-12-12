# KPH `HisDaBanList` 五字段路线映射与样本复核（第 169 轮）

核查日期：2026-12-12。范围仅为本项目 `开盘红::market_cap`、`net_inflow`、`seal_amount`、`seal_money`、`turnover_rate` 五个未验证字段，运行路径为 `HisHomeDingPan/HisDaBanList` 涨停历史接口。不开启 KPL、东财、通达信或同花顺的跨提供方数值碰撞。

## 路径映射线索

本项目 [`_kph.py`](../../../stock_common/sc_datasource/_kph.py) 请求 `apphis.kaipanhong.com/w1/api/index.php`，参数包括 `a=HisDaBanList`、`c=HisHomeDingPan`、`Day=<交易日>`，并把响应行的 `[8]`、`[12]`、`[13]`、`[14]`、`[15]`、`[23]` 写入本项目规范化 raw。

两个公开客户端实现与这条请求及位置映射一致：

| 响应行位置 | 客户端字段名 | 客户端文档释义 | 本项目状态 |
|:--|:--|:--|:--|
| `[8]` | `seal_amount` | 封单量；未给明确数量单位 | 未验证 |
| `[12]` | `net_inflow` | 净流入，元 | 未验证 |
| `[13]` | `turnover` | 成交额，元 | 已有独立来源内证据；本记录仅作关系校验 |
| `[14]` | `turnover_rate` | 换手率，百分比数值 | 未验证 |
| `[15]` | `market_cap` | 流通市值，元 | 未验证 |
| `[23]` | `seal_money` | 封单金额，元 | 未验证 |

- 锁定的 AxData 0.1.4 `axdata_core/adapters/kph/request.py` 请求同一 KPH endpoint 并以相同索引解析字段；`axdata_core/sources/kph/catalog.py` 给出以上字段名、中文标签和可用单位。项目依赖固定为 `axdata==0.1.4`。
- Levistock 0.1.8 的 [`stock_daban_his_kph.py`](https://github.com/fleetinglife/levistock/blob/main/levistock/stock/stock_daban_his_kph.py) 同样请求 `HisHomeDingPan/HisDaBanList`，并按相同索引映射。核验的 PyPI sdist SHA-256 为 `467128d385f065932b4fb3b054d1753a6e2a87bf3d2477b23877ee17877d5a00`。
- 这些是两种客户端对同一来源响应的代码级解释，不能冒充 KPH 官方 API 契约或独立数据源；路线映射与业务释义仍须分开审定。

开盘红官方[情绪大师文章](https://www.kaipanhong.com/article/39873)在涨停梯队语境下提到涨停时间、封单和主力净额等产品指标；官方[复盘啦功能介绍](https://www.kaipanhong.com/article/40387)介绍涨停原因和题材。已查到的官方页面没有公开上述 API 行索引与字段标签的逐项对应，也没有给出五字段的精确计算口径。

## 可用于碰撞的样本与数值关系

本轮在北京时间 2026-12-12 22:17（周六非交易时段）只补采 KPH，样本数据日和 `as_of_date` 均为 2026-12-11。采集状态 `ok`，`data_market_phase=closed`，`pagination.complete=true`，两页共 54 条记录、错误数为 0。raw SHA-256：`D72A549A651635B518B19846E4387F519C65ECC12CAC2168ECBBEC954E55EB61`；meta SHA-256：`E8908C0DD5FBADBC441121C991318178EB783ED2107D5257FEC7870DB6D272B8`。

按项目碰撞器的保留期、来源日期、时段、去重和分页完整性规则，当前可用于收盘碰撞的 KPH 样本覆盖 11 个数据日、1,014 个唯一股票日。五个字段在这些记录中均非空。重复采集按同一来源数据日去重，不增加独立日期数；盘中快照及没有 `pagination.complete=true` 的旧样本不计入。

在这 1,014 条合格记录上：

- `market_cap / (turnover × 100 / turnover_rate)` 的中位数为 `1.03564`，范围 `0.99777–1.14252`；797/1,014 条在 ±5% 内，999/1,014 条在 ±10% 内。这支持 `market_cap` 与 `turnover_rate` 和成交额存在稳定关系，但不能单独区分市值口径，也不能证明分母、计算时点或残差来源。
- `abs(net_inflow) / turnover` 中位数为 `0.18060`，最大值为 `0.76908`；比例范围符合金额字段的候选尺度，但本身不能证明净流入的算法定义。
- `seal_money / seal_amount` 中位数为 `5.02019`，范围 `1–1918.37510`。缺少同一 KPH 记录内可确认的价格锚，不能据此确认 `seal_amount` 的数量单位或把比值直接解释成股价。

以上是来源内样本的候选验证，不把数值近似当作精确等价，也没有把差异归因于舍入。

## 结论与下一步

两种客户端对同一路径的映射一致，11 个合格 KPH 数据日提供了新的来源内样本；这足以重新开启本轮针对性审查。它们仍未提供 KPH 官方逐字段契约，样本关系也不能单独消除所有替代口径。因此本记录不写回主字典释义或单位，五个字段继续保持 `unverified`。本轮碰撞结果与暂缓条件见[第 169 轮总结](20261212_unknown_field_rotation_round169.md)。

后续只需核验能改变这五项结论的新证据：KPH 官方 API/页面对精确行索引的定义，或能将官方 KPH 页面上同股同日的字段值逐条对应到该接口 raw 的样本。公式细节若不影响字段所指指标，可作为单独未决口径记录，不得阻止已确认的语义入字典。
