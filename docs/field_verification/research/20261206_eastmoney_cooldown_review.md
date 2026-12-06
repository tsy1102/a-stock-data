# 东方财富冷却范围复核（2026-12-06）

## 结论

截至 2026-12-06 14:42，保留现行 5 分钟无状态断连暂停和主机风险组边界，不按 URL 拆分 Push2Delay。Push2/Push2His、Push2Delay、Push2EX 是分开的本地组；同一主机的不同接口路径共享该组冷却。13:54 完整采集后，Push2Delay `/stock/get` 首请求实际 `RemoteDisconnected`，资金流与 clist 被请求前冷却拦截；14:42 冷却自然到期后，对不同路径 `/ulist.np/get` 发出一个合并 20 股的项目网关请求，仍收到无 HTTP 状态的 `RemoteDisconnected`，0 条记录、无 403/429。今日没有接口在活跃冷却期内被额外探测，也没有把未发送请求记为上游失败。5 分钟时长没有证据表明过长；主机级范围确实会暂时挡住兄弟路径，但当前证据不足以证明 URL 级拆分会安全地提高成功率。此次失败也不能单独证明 IP 封禁。本数据日停止进一步东财补采。

同主机不同接口确有不同的成功/失败表现。现行 5 分钟规则在主机组内会暂时挡住兄弟路径，这是一个保守的本地请求保护范围；但已有记录显示，同一数据日等待冷却到期后，资金流、K 线和 `clist` 的真实首请求仍然断连。没有观测到同一故障时段内、冷却尚未到期而兄弟接口成功的证据，尚不足以证明拆成 URL 级会提高成功率。

## 2026-12-06 例行采集

北京时间 01:45–01:48 运行默认采集。运行自然日为 2026-12-06（周日），目标数据日按交易日历为 2026-12-04；没有使用 `--overwrite`。采集器只重试不完整来源，并按原有全局/主机组限流串行执行。ZHB 在 08:00 前按运行卡跳过；目录内原始 ZHB 仍记录 `as_of_date=2026-12-03`，不能作为 12-04 当日 ZHB 样本。

东财结果：

| 路线 | 本轮实际状态 | 解释 |
|:--|:--|:--|
| `push2`（首路由 Push2Delay） | 首个真实请求收到 `RemoteDisconnected`；后续 19 股请求被本地主机组保护跳过 | 只有 1 次实际请求，不是 20 次上游失败；无 HTTP 状态码 |
| `em_kline_f61`（`push2his`） | 首个真实请求收到 `RemoteDisconnected`；后续 19 股请求被主 Push2 组保护跳过 | 该路由规范化到主 Push2 主机组 |
| `em_fund_flow` | `attempts=0`，因 Push2Delay 组刚触发冷却而未请求 | 不能把本轮状态解释为该接口实际失败；12-05 冷却到期后的独立首请求已有真实断连记录 |
| `clist` | `attempts=0`，Push2Delay 与主 Push2 备用路由均被本地冷却挡住 | 不能把本轮状态解释为上游返回失败；12-05 冷却到期后该路径的真实请求已有断连记录 |
| `push2ex` | 请求已发出，但涨停/跌停池分页停在 0/57 | 独立接口问题，不由冷却解释；无 403/429 |

例行采集的 257 条 AxData 接口清单记录 1,040 次项目网关调用；04:13 和 08:17 两次定向续采分别增加 15 与 2 次项目网关调用，当前摘要累计为 1,057 次。efinance 18 条路线状态为 12 条 `sampled`、3 条 `partial`、2 条 `provider_cooldown`、1 条 `failed`。参考仓库采样用于接口和字段研究，不进入正式碰撞，也不以路线状态推断字段日期或语义。机器记录见[接口状态摘要](../20261204/reference_repository_capture_summary.json)与[逐请求样本](../20261204/reference_repository_capture.jsonl.gz)。

## 冷却组与限速核对

`stock_common/sc_network.py` 按规范化主机组隔离：`push2` / `push2his` 主域及其别名共组；`push2delay.eastmoney.com` 和 `push2ex.eastmoney.com` 分别独立。所有东财主机另受全局最小请求间隔约束，主 Push2、Push2Delay、Push2EX 的组内速率分别为 0.25、1.0、0.6 RPS。

- 一次无 HTTP 响应的远端断连只暂停触发它的主机组 5 分钟，不按 URL 路径分组，也不递增冷却时长。
- 429 遵从 `Retry-After`；没有该头时使用 5 分钟初始冷却，并按同一主机组的重复信号退避，上限 20 小时。
- 同一主机组连续 3 次 403 才触发对应冷却；DNS/TLS 失败不计作已封禁，也不跨组升级。
- 新采集开始前，12-05 写入的 Push2、Push2Delay 冷却状态均已自然到期。12-06 本轮收到断连后，新状态短暂拦截同组请求，说明保护器不是永久停源。

历史资料中，Push2Delay 的 `ulist239` 曾在 20 只样本上成功；同主机资金流路径在其他批次可成功部分样本，也曾在冷却到期后首请求断连。它说明路由表现随接口和时段变化，但并不能证明活动弱断连冷却内继续请求兄弟路径是安全的。12-05 的冷却到期续采与失败证据见[补采复验记录](20261205_eastmoney_cooldown_resume_probe.md)。

东方财富[法律声明](https://about.eastmoney.com/home/legal)要求避免不合理或不成比例的访问负载，没有公布这些匿名行情接口的精确数值配额。[AKShare 的东财限流说明](https://github.com/akfamily/akshare/blob/main/docs/faq.md#faq-eastmoney-ratelimit)属于第三方经验记录，报告 Push2 行情、K 线、板块和资金流可能受到 IP 级限制，并建议在恢复窗口内避免重复请求；它支持保守暂停作为风险控制依据，但不能证明本次断连就是 IP 封禁。

## 首轮复核时的补采决定（01:48）

截至 01:48 的阶段判断是不再对 2026-12-04 的 `push2`、K 线、资金流、`clist` 或 `push2ex` 进行单独重试：前四者在 12-05 已有冷却到期后的真实首请求记录，结果没有产生可用数据；12-06 例行采集也已再次触发主 Push2/Push2Delay 断连。04:13 收到用户重新提出的接口粒度疑问后，按冷却自然到期状态补采了一个参考接口，具体结果见下节。Push2EX 的 0/57 属分页响应问题，需有新的接口证据后再单独定位。不得把本地跳过统计成上游封禁或真实失败。

## 2026-12-06 04:13 冷却到期后的单接口补采

用户指出 Push2Delay 的不同接口曾正常，要求重新判断冷却范围并考虑单独补采。检查持久状态时，01:46 左右由例行采集写入的 Push2 与 Push2Delay 5 分钟冷却均已自然到期；未清除状态或绕过限流。只续采 `eastmoney_stock_realtime_snapshot`，沿用原 20 只股票池和 `_ProjectNetworkGateway`，目标数据日仍是 `2026-12-04`。其他路线不在本次范围内。

- **实际运行主机与静态清单不同。** AxData 静态清单记载 `push2.eastmoney.com`，但 13 条成功事件的 `response_meta.source_url` 均为 `https://push2delay.eastmoney.com/api/qt/ulist.np/get`。因此本次实测的 AxData 路线与项目 `ulist239` 使用同一 Push2Delay URL；本次不把静态目录中的主机声明误当成运行时实际主机。
- **结果为部分成功。** 20 只计划样本中，前 13 只成功；第 14 只 `920118` 的真实请求收到无 HTTP 状态的 `RemoteDisconnected`；下一只 `920508` 在请求前因刚开启的 Push2Delay 冷却被跳过；余下 5 只随该接口停止而未请求。汇总为 15 次项目网关调用、13 条成功、1 次真实断连和 1 次本地冷却跳过；没有 403/429。接口状态记为 `partial`，不重试剩余 7 只。
- **与项目 Ulist 样本逐字段比对。** 将 13 条成功记录与同数据日项目 `raw_ulist239.json` 的 20 股快照比较，13/13 股票代码和名称一致；`last_price/f2`、`change_pct/f3`、`change/f4`、`volume/f5`、`amount/f6`、`amplitude/f7`、`turnover_rate/f8`、`pe_ttm/f9`、`volume_ratio/f10`、`high/f15`、`low/f16`、`open/f17`、`pre_close/f18`、`total_market_value/f20`、`float_market_value/f21`、`pb/f23` 共 16 组值全部精确相同。该接口样本仍未提供独立业务日期锚，因此只作为探索和接口映射证据，不进入正式碰撞或定案。
- **对冷却策略的判断。** 这证明 Push2Delay 冷却到期后，`ulist.np/get` 能恢复并返回与项目路线一致的数据；不能证明 5 分钟冷却过长，因为没有在冷却窗口内发请求，也没有测得该窗口中兄弟路径的成功情况。另一方面，恢复后 13 次连续单股调用仍在第 14 次真实断连，支持断连后停止同主机后续流量作为风险控制，但没有证明兄弟路径在该窗口内是否仍可用。当前不缩短 5 分钟、不改为 URL 路径级豁免；一次样本也不足以把断连归因于 1.0 RPS 或确认 IP 封禁。
- **采集效率修正。** AxData 固定版本的适配器源码确认，`eastmoney_stock_realtime_snapshot` 的 `code` 参数支持逗号分隔代码，并可在一次 Ulist 请求中最多传 100 只；返回记录带有 `symbol`/`instrument_id`。参考采集器已改为把 20 股池合并成 1 次请求，并按返回代码记录实际覆盖，短响应会标成 `partial` 并列出缺失代码，避免空响应或部分响应被误记为覆盖 20 股。该变更仅改善后续采集请求数，不代表 04:13 的旧式逐股请求可安全重放，因此不再对本批剩余 7 股做第三次同数据日补采。

## 2026-12-06 08:17 Push2 `/stock/get` 冷却后单路线续采

用户要求重新核查东财冷却是否过严，并考虑单独补采。此前 efinance `get_base_info` 的 20 个样本均为请求前本地冷却跳过；检查持久冷却状态时，已记录的 Push2、Push2Delay 和兼容共享冷却均已到期。为区分“过期状态误拦截”与“远端仍断连”，只续采 `get_base_info`，请求 URL 为 `http://push2.eastmoney.com/api/qt/stock/get`，沿用 20 只股票池、Push2 0.25 RPS 与东财全局限流。

- 首个 `600519` 请求已实际发出，远端在 08:17 关闭连接，错误为 `RemoteDisconnected`，没有 HTTP 状态码。保护器随后对该 Push2 风险组开启 5 分钟冷却；剩余 19 只在请求前被跳过。路线汇总为 `failed`、0 个成功样本、19 个冷却跳过、0 个 HTTP 403/429。
- 因首请求获准发出，已过期冷却没有误挡本次首请求。错误发生在远端无响应，不能据此认定 IP 封禁；该结果也没有测试冷却有效期内其他 URL 是否可以成功。
- 08:17 阶段先停止该数据日东财续采。之后因用户继续要求核查，09:39 对项目 `push2` 路线单独进行了一次受控验证，结果见下节；当前不再重试本数据日。保留按主机风险组的 5 分钟弱断连保护；没有同一故障窗口内“冷却挡住的兄弟路径随后成功”的证据支持 URL 级豁免。不同接口和主机的成功/失败差异仍按各自原始请求记录判断，不把一个路由结果外推到整个东财。


## 2026-12-06 09:39 项目 Push2Delay `/stock/get` 单路线复验

09:39:24 开始对项目 `push2` 来源做一次单源验证，目标数据日仍为 `2026-12-04`，沿用原 20 股样本池和网络网关。采集前的持久冷却已到期；未清理或绕过冷却状态。实际首请求发往 `push2delay.eastmoney.com` 的 `/api/qt/stock/get`：

- `600519` 请求被实际放行，远端关闭连接，抛出 `RemoteDisconnected: Remote end closed connection without response`；无 HTTP 状态码。
- 其余 19 股在准入阶段被 Push2Delay 主机组保护跳过；没有切到 Push2 主域备用路由，没有额外上游尝试。
- `meta.json` 将来源汇总为 `failed`、20/20 错误，但 `error_diagnostics` 明确拆分为 `client_attempted=1`、`not_attempted=19`，类别分别为 `peer_disconnect=1`、`suppressed_before_request=19`。无 403/429。该来源汇总不能解读为 20 次真实失败。

这次结果确认过期冷却没有阻挡首请求，但上游仍在首个真实请求时断开连接。它不证明 IP 被封，也没有测试冷却窗口内其他路径的可用性。由于失败请求已触发新冷却且没有新数据增益，本数据日停止进一步补采；保留现行 5 分钟主机组保护、Push2Delay 与主 Push2/Push2His 分组及东财全局限速。若后续要降低冷却范围，应等待同一时间窗内可比较的真实兄弟路径证据，而不是重复请求已断连路线。

## 2026-12-06 13:54 完整采集与 14:42 单接口复核

13:54 的完整采集只续采不完整来源，目标数据日仍是 2026-12-04。网络结果按真实请求与本地拦截拆分如下：

| 接口 | 真实请求 | 请求前拦截/结果 | 判读 |
|:---|---:|:---|:---|
| 项目 `push2`（Push2Delay `/stock/get`） | 1 次，首股 `RemoteDisconnected` | 19 只在请求前被同组冷却跳过 | 不是 20 次上游失败，无 403/429 |
| `em_kline_f61`（Push2 主机组） | 1 次，`RemoteDisconnected` | 采集器随后停止同组 | 主 Push2 家族实际断连 |
| `em_fund_flow`（Push2Delay `/stock/get` 同路径） | 0 次 | 1 项本地冷却拦截 | 与 `push2` 是同 URL 路线的不同字段集合，不能当作独立实测失败 |
| `clist`（Push2Delay `/clist/get`） | 0 次 | 3 类板块请求均在请求前被拦截 | 不同 URL 受同一 Push2Delay 主机组保护；本轮无实测结果 |
| `push2ex` | 请求已发出 | 分页 0/57 | 空分页问题，与冷却无关 |

同次全接口参考采样的 efinance 18 条路线为 12 条 `sampled`、3 条 `partial`、3 条 `provider_cooldown`。`get_history_bill`、`get_today_bill`、`get_belong_board` 各覆盖 20/20；`get_deal_detail` 与 `get_latest_ndays_quote` 各有 4 个成功样本后断连；`get_quote_history_single`、`get_base_info`、`get_latest_quote` 被本地冷却拦截。后 3 条是未发请求，不代表接口本身失败。参考采样只作接口和字段研究，不进入正式碰撞。

14:42 时，Push2Delay 和主 Push2 的持久冷却已自然到期；状态文件仍保留过期记录，但 `until` 已早于当前时间，未手动清除或绕过。为区分主机冷却与不同 URL 的可用性，只对此前被拦截的 `eastmoney_stock_realtime_snapshot` 做一次定向续采：使用 Push2Delay `ulist.np/get`，20 个代码合成一项批量请求。该调用在 14:42:16–14:42:17 收到 `RemoteDisconnected`，HTTP 状态为空，0 条记录；项目网关调用数增加 1。接口摘要状态为 `failed`，采样日期资格仍为 `exploratory_only`，不进入正式碰撞。失败后 Push2Delay 组重新开启 5 分钟冷却，不再对该数据日补采。机器记录见同目录 [`meta.json`](../20261204/meta.json)、[接口状态摘要](../20261204/reference_repository_capture_summary.json)和[逐请求样本](../20261204/reference_repository_capture.jsonl.gz)。

本轮说明两个不同层面的事实：不同 URL 的历史成功/失败表现确实不同，且 Push2Delay 一次断连会暂时阻止同一主机的兄弟路径；但 `ulist.np/get` 在冷却到期后仍真实断连，没有得到“该冷却挡住了一个当时可用路径”的证据。项目速率仍按主 Push2 0.25 RPS、Push2Delay 1.0 RPS、Push2EX 0.6 RPS 分开，东财全局间隔另行生效。第三方 AKShare 当前 FAQ 将实时行情、历史 K 线、板块和资金流列为可能共享 Push2 IP 风险的接口，并建议等待约 5 分钟且等待期间不要重复请求；这不是东财官方配额合同。[RFC 6585 §7.2](https://www.rfc-editor.org/rfc/rfc6585.html#section-7.2)说明限流服务端可以直接丢弃连接而不返回 429。因此保留 5 分钟主机组保护，暂不按 URL 拆分；后续若新数据日积累出可比较的兄弟接口证据，再评估粒度。参考资料：[AKShare 东财限流 FAQ](https://github.com/akfamily/akshare/blob/main/docs/faq.md#faq-eastmoney-ratelimit)、[东方财富法律声明](https://about.eastmoney.com/home/legal)。
