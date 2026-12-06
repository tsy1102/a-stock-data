# 未知字段轮动第 77 轮：KPH 板块排行映射边界

复核日期：2026-12-07。来源族为 KPH；本轮只审阅已保存的 Levistock 参考探针，不请求 KPH 或东财接口。

## 样本与映射链

保留的五个 `kph_sector_ranking` 探针日期为 2026-10-15、10-28、11-06、11-19 和 12-02。每批各取 50 条，均记录 Levistock 分发版本 `0.1.8`、`request_count=1` 与 `date_basis=requested_trade_date`，合计 250 条。样本日期是请求参数日期；返回行没有单独的业务日期字段，所以不把它们作为来源实际日期已锚定的跨源碰撞证据。

项目历史逐行审计表记录的关系为：

| 检查 | 结果 | 可支持的结论 |
|:--|--:|:--|
| `amount == stock_count` | 250/250 | 两个适配器输出位置恒等，不能据此把 `stock_count` 释为成分股数 |
| `stock_count < 0` | 120/250 | 直接否定“非负成分股计数”的旧猜测；真实语义仍未知 |
| `buy_amount + sell_amount == net_inflow_5d` | 250/250 | 存在稳定代数关系，但不能区分买卖额的统计窗口，也不能证明五日口径 |
| `buy_amount + sell_amount == net_inflow` | 0/250 | `net_inflow` 不能由这组简单和式解释 |
| `change_pct == change_pct2` | 250/250 | 固定版适配器两个输出列相等；不证明上游原始列的中文定义 |

审计 CSV：[KPH 板块排行逐行关系](20261207_kph_sector_rank_relations.csv)，SHA-256：`5a3fde385a12f767ee373c65e49cb2d500cd6892288eed64e5993a8a0011a3e9`。

Levistock 仓库[当前适配器源码](https://github.com/fleetinglife/levistock/blob/main/levistock/sector/sector_ranking_kph.py)将返回数组位置 `[0..11]`、`[17]`、`[18]` 映射成 `plate_id`、`amount`、`change_pct`、资金字段、`stock_count` 和 `change_pct2`；其 `_parse_plate` 只保留映射位置，其他数组位置不会出现在适配器结果中。[仓库 README](https://github.com/fleetinglife/levistock/blob/main/README.md)也用同一套适配器名称给出字段说明。因此，README 与源码说明的是 Levistock 对位置字段的解释，不是 KPH 官方逐列契约；两者不构成相互独立的证据。

项目 `source_lineage.json` 将 `开盘红(Levistock适配)` 归入 KPH 来源族，并明确 Levistock 是客户端参考，不是第二个独立源；KPH 官方接口字段对应关系仍待核实。现存探针保存的是已重命名的适配器输出，未保留本接口未经包装的完整数组行。故本轮不把字段名、数组下标、同响应恒等式或其他来源的同名字段升级为官方语义。

## 目标处理

以下精确 KPH 运行时目标仍为 `unverified`，只将重复碰撞暂缓；没有改主字典含义、单位、映射或状态，也没有把 KPH 与 KPL、东财或通达信合并：

- `kph.stock_count`：已有 250 行计数反例，等待官方列定义或能与来源板块成分数独立核实的证据。
- `kph.buy_amount`、`kph.sell_amount`、`kph.net_inflow`、`kph.net_inflow_5d`：等待官方定义的统计方向、窗口和单位，或带来源日期的未包装原始行与可复算时间序列。
- `kph.avg_change`：等待 KPH 同日成分股清单及个股涨幅，以检验简单平均、市值加权或其他计算口径，或等待精确官方字段定义。

目标审阅台账将按以上精确路径和重开条件暂停重复尝试。字段仍在未知字典中；本轮没有新语义定案。日常未验证路径仍为 380，状态冲突仍为 4。

## 东财冷却与补采

本轮重新核对了本项目 `stock_common/sc_network.py` 的风险组和异常处理：主 Push2/Push2His（含编号镜像）、Push2Delay、Push2EX 分组限速，分别为 0.25、1.0、0.6 RPS；此外仍有东财全局最小间隔。HTTP 429 按 `Retry-After` 或同组退避，连续 3 次 403 才熔断；无 HTTP 状态的远端断连只对同一主机组固定冷却 5 分钟，不递增；DNS/TLS 不算封禁。因此，规则按主机组和错误类别区分，但同一 Push2Delay 主机的不同 URL 确实共用无状态断连冷却。

联网复核到 AKShare 维护仓库的[限流说明](https://github.com/akfamily/akshare/blob/main/docs/faq.md#faq-eastmoney-ratelimit)：其将 Push2 `RemoteDisconnected` 描述为可能的 IP 级临时限制，称行情、历史 K 线、板块、资金流共用这类行情服务器，首次恢复通常约 5 分钟，等待期间重复请求可能延长限制；数据中心/F10 则使用其他服务器。这是第三方维护者的经验说明，不是东财发布的配额，也不能单独证明 Push2Delay、Push2EX 与 Push2 的集群关系。[东财法律声明](https://about.eastmoney.com/home/legal)也未公布匿名行情接口配额，只要求避免不合理或不成比例的高负载。公开证据因此支持保留短暂主机级保护，并不支持把同主机 URL 改为各自独立冷却。

针对目标日 2026-12-04，Push2Delay 的 `/stock/get`、`/ulist.np/get`、`/clist/get` 均已有冷却自然到期后的首请求，结果仍为无状态断连；没有出现能证明 5 分钟误拦的独立样本。最近历史成功只能说明接口曾经可用。当前补发同目标日请求既不能重现已经结束的冷却窗口，也只会重复请求同一主机，故不单独补采、不清除状态、不调低冷却。Push2EX 的分页缺口属于另一条故障线，不能归因于 Push2Delay 的冷却，也应先依据已有分页证据单独修正。

本轮没有向东财发送请求、没有修改东财节奏或熔断规则。未来若正常采集证据显示不同主机风险组被错误地相互抑制，或接口在无冷却状态下持续异常，再按该主机组复审；不为制造活跃冷却窗口对照而绕过保护。
