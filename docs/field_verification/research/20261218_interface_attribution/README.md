# 历史接口归属线索

本清单覆盖上一轮冻结的 214 条历史身份。`attribution.csv` 按旧来源与代码逐条列出文档接口和候选路径，`upstream_evidence.json` 保存固定版本的源码路径、行号、客户端字段表达式与 KPL 响应示例路径。清单用于选择后续核验接口，不能直接替代旧身份与原始响应之间的绑定证据。

| 历史标签 | 文档证据分类 | 条数 |
| --- | --- | ---: |
| Levistock | 多个已记载接口 | 50 |
| Levistock | 单个已记载接口候选 | 35 |
| Levistock | 无直接文档候选 | 26 |
| 开盘啦 | 历史接口表与固定响应示例一致 | 24 |
| 开盘啦 | 固定响应示例含同名路径，历史接口不唯一或未对应 | 3 |
| 开盘啦 | 历史表候选 | 55 |
| 开盘啦 | 多个历史表候选 | 3 |
| 开盘啦 | 无直接文档候选 | 18 |

## 可核查实例

- `TTMPeRate`、`jtPeRate`、`actualcirculation_value` 出现在开盘啦 `GetStockPanKou / StockL2Data` 示例的 `real` 对象中。[固定版本响应示例](https://github.com/LowellLee/kpl/blob/f6338a0aa0c0743c0a4f696f75bec452ccbff647/KPL接口.md)记录的是第三方文档样本，项目历史裸身份没有保存对应请求，故只确认该路径存在于该示例。
- `CQ`、`state`、`state1`、`stateZT` 在同一资料的 `GetKLineDay_W14 / StockLineData` 示例中出现。其业务含义仍需验证，不能将它们归入盘口接口。
- Levistock 的 `first_zt_time` 在 `stock_zt_pool_em` 中由东财 `getTopicZTPool` 的 `fbt` 风格字段 `fbt` 转换而来，具体表达式见清单。`continuous` 同时由财联社风口接口和东财涨停池返回，无法仅凭同名判定旧字段归属。
- `amount` 的候选包含东财行情、板块、涨跌停池、开盘红排行及 FTShare 服务。FTShare 底层提供方仍未确认。候选值相等须结合对象、接口参数及合格日期进一步核对。

Levistock 固定版本为 [808d8187](https://github.com/fleetinglife/levistock/tree/808d8187a6dd2a781dc51efeb1581f35d68e66c7)，KPL 第三方资料固定版本为 [f6338a0a](https://github.com/LowellLee/kpl/tree/f6338a0aa0c0743c0a4f696f75bec452ccbff647)。源码表达式可能是客户端派生或映射，须结合固定版本源码核实。历史表线索与实际响应样例分列，多个接口并列保留。样本缺席和名称相同都不能证明旧身份唯一归属。

运行 `scripts/build_historical_interface_attribution.py --output <文件>` 可从冻结的[历史文档清单](../20261218_source_provenance/document_candidates.csv)和[路径清单](../20261218_source_provenance/paths.csv)重建结果。该过程不请求行情，不改注册表、采集或碰撞规则。

## 开盘啦接口归属复核

[24 条一致线索](kpl_documented_bindings.csv)同时满足历史 §12.17 仅列一个接口、固定版本响应示例含对应路径。18 条属于盘口，6 条属于日 K 线。这里确认的是文档所指的接口范围，项目历史裸身份没有保存请求绑定，尚不能证明项目实际采集过这些路径。示例里 `CQ` 为空、`state` 等为零，路径存在不足以判断业务含义。

`px_change_rate`、`total_turnover` 另有同名 KPL 接口线索，保留多个候选。`last_px` 的其他提供方同名字段仍独立保留。`Time` 在示例中出现，但历史 §12.17 没有将该键绑定到同一接口。其余字段继续按原证据审查。项目内的 KPL 复合容器不能代替这些接口的原始响应。

用 `--bindings-output <文件>` 同时生成一致线索清单。源文档路径和固定版本链接见上文。此清单不修改主字典状态或建立运行时映射。

## 东财涨停池旧别名

使用 `--eastmoney-bindings-output <文件>` 生成[三条东财路径对照](eastmoney_pool_documented_bindings.csv)。固定版本 Levistock 源码与项目解析器均从 `getTopicZTPool` 的 `fbt`、`lbt`、`zbc` 读取对应字段。处理与采集保护见[裁决记录](../../adjudications/20261218_levistock_eastmoney_pool_aliases.md)。

## FTShare 服务契约线索

新增[44 条候选](ftshare_documented_bindings.csv)，按历史镜像的方法与 [FTShare 官方 Skill 固定版本](https://github.com/FTShare-Lab/FTShare-skill/tree/ad4d684bc5486d257fe4263bf9b1aaadf9bddf0f/ftshare-market-data/sub-skills)的接口及返回字段表交叉检查。[证据索引](ftshare_documentary_evidence.json)记录文档路径和内容哈希。运行 `--ftshare-bindings-output <文件>` 可重建清单。

项目三个旧 FTShare 归档均为采集失败，相关市场响应为空。候选仅标识服务契约，底层是否来自东财等提供方尚未确认，字段保持未验证。`pledge_total_ratio` 文档指出当前固定返回零，不能用作数值碰撞依据。
