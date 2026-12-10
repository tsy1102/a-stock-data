# 未知字段轮转第 142 轮：KPH 历史涨停复盘路线字段对照

核验日期：2026-12-10。目标数据日：2026-11-26。范围为开盘红 KPH `GetPlateInfo_w38/HisLimitResumption` 的 `StockList` 数组。

## 本轮结论

将五个完整槽位登记并按同提供方路线证据定案：

| 完整来源路径 | 规范名 | 定案释义 | 单位 | 证据范围 |
|:--|:--|:--|:--|:--|
| `GetPlateInfo_w38.HisLimitResumption.list[].StockList[][8]` | `seal_amount` | KPH 历史涨停记录的封单量 | 未确认 | 同日 KPH 直连接口 58/58 逐股精确一致 |
| `GetPlateInfo_w38.HisLimitResumption.list[].StockList[][12]` | `main_inflow` | KPH 历史涨停记录的主力净流入金额；计算口径未确认 | 元 | 同日 KPH 直连接口 58/58 逐股精确一致 |
| `GetPlateInfo_w38.HisLimitResumption.list[].StockList[][13]` | `amount` | KPH 历史涨停记录的成交额 | 元 | 同日 KPH 直连接口 58/58 逐股精确一致 |
| `GetPlateInfo_w38.HisLimitResumption.list[].StockList[][14]` | `turnover_real` | KPH 历史涨停记录的实际换手率；分母及统计时点未确认 | `%` | 同日 KPH 直连接口 58/58 逐股精确一致 |
| `GetPlateInfo_w38.HisLimitResumption.list[].StockList[][15]` | `float_market_value` | KPH 历史涨停记录的流通市值 | 元 | 同日 KPH 直连接口 58/58 逐股精确一致 |

这些字段只确认 `HisLimitResumption` 槽位与 KPH 自有 `HisHomeDingPan/HisDaBanList` 路线中已验证字段的对应关系。它不证明两个接口覆盖相同、可以互相替代或应当停采；这些接口仍是两条独立路线。值比较严格限制在 KPH 提供方族，不使用 KPL、TDX、同花顺或东财样本。第三方 AxData 字段表只作路由和标签参考，不被表述成 KPH 官方 API schema。

## 日期与样本资格

- 保存的 KPH `HisLimitResumption` 响应声明 `date=2026-11-26`、`errcode=0`；14 个分组共 68 条记录，股票代码唯一，数组宽度均为 20。逐行 `[6]` 时间戳转北京时间后 68/68 落在 `2026-11-26`。
- 请求清单记录历史接口请求日期为 `2026-11-26`，响应日期相同；响应由 Levistock 包装器在 2026-11-27 05:30 保存。该时间是样本保存时间，不代替业务数据日。
- 项目自有 KPH raw 的 `requested_trade_date`、`trade_date` 与 `meta.sources.kph.as_of_date` 均为 `2026-11-26`，采集阶段为 `closed`。按完整证券代码与同一来源数据日配对，58 条有合格记录，另 10 条没有对照记录并排除，不算反例。
- 五个位置对 58 条配对记录逐一使用 Decimal 比较，全部精确相等；5 项均为 58/58，反例为 0。逐行原值、对照值、资格和所有 20 个槽位见[样本审计表](20261210_kph_hlr_route_slot_audit_round142.csv)。保存响应、请求清单、项目 KPH raw/meta 的哈希见[结构化摘要](20261210_kph_hlr_route_slot_summary_round142.json)。

## 其余低信息槽位

归档的这一完整响应中，`[2]`、`[4]`、`[5]`、`[7]` 均为 0（各 68/68）；`[3]` 和 `[19]` 均为空（各 68/68）。这只能说明本样本没有可比较的信息，不能证明它们是无效字段或永久占位符。将这些完整路径登记为未验证并暂缓碰撞；待新 KPH 日期样本出现非零/非空值或 KPH 第一方资料给出精确槽位定义时重开。

`[18]` 在 68 条中为 0 的有 30 条、为 1 的有 38 条。它不是简单的“首板标志”：49 条“首板”记录中 28 条为 1、21 条为 0；19 条其他板型中也同时出现 0 和 1。其他 KPL 端点/爬虫给出的同索引猜测不适用于本 KPH 接口，暂缓该路径，等待 KPH 自身字段协议、产品明细对照或可区分语义的多日样本。

本响应中 `[6]`、`[9]`、`[10]`、`[11]`、`[16]`、`[17]` 已分别由既有研究登记为涨停时间、板型标签、板数、题材标签、简短原因和详细原因；本轮不重复定案。索引 `[0]`、`[1]` 是证券代码和名称，不列为业务未知字段。

## 清理的历史歧义身份

`开盘红(Levistock适配)` 下的旧裸身份 `open_time`、`seal_amount`、`seal_money`、`net_inflow`、`turnover` 把同一复盘章节内的多个候选位置合并记录。完整响应实际是定宽数组，已明确拆分为 `[6]/[7]`、`[8]`、`[12]/[15]`、`[13]/[14]` 等不同路径。旧裸身份按 `disproved / retired_legacy_path` 退出目标队列，原元数据保存在注册表快照；五个新业务位置按上表独立登记。退役只处理不精确的旧身份，不证伪任何新路径或其他 KPH 接口字段。

## 公开资料与边界

- 开盘红官网[《功能介绍：复盘啦》](https://www.kaipanhong.com/article/40387)描述涨停天梯按涨停高度和日内涨停时间组织，并说明涨停原因与题材语境；页面没有发布本 API 的槽位表。
- 开盘红官网的[另一篇产品文章](https://www.kaipanhong.com/article/39873)提到涨停时间、封单、主力净额和资金净流入，但正文出现“开盘啦市场情绪”的品牌表述。它只作弱产品语境线索，不用来确定 KPH API 槽位、单位或算法。
- AxData 的[KPH 历史涨停接口文档](https://electkismet.github.io/AxData/interfaces/kph_limit_up_history.html)把另一条 KPH 历史涨停接口的结果命名为 `seal_amount`、`net_inflow`、`turnover`、`turnover_rate`、`market_cap`。该文档用于核对客户端路线标签；本轮对应关系仍由项目 KPH 同日样本精确比较建立，不据此宣称其标签是 KPH 官方 schema。
- 路线是否可合并、停采或降频仍需另审接口覆盖、更新频率、日期规则和失败行为；本轮不调整采集器，也没有真实请求或补采 KPH。
