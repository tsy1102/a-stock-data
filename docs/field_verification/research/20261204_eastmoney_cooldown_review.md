# 2026-12-04 东财冷却与单接口补采复核

## 结论

当前没有“全东财熔断”。Push2 主域别名、Push2Delay、Push2EX、DataCenter 等按规范化主机组分别维护限速和冷却；所有东财 HTTP 请求另受共享的跨进程总间隔限制。各组的请求速率不同，但 `RemoteDisconnected` 的本地基础冷却目前统一为 5 分钟；明确 HTTP 429 按实际响应主机组处理，遵守 `Retry-After`，同组重复 429 才递增；连续 3 次 HTTP 403 也只影响对应组。

现有证据不支持缩短 5 分钟或按 URL 路径拆分弱断连冷却。被挡住的请求不是远端拒绝，而是 0 次请求的本地保护；实际发出的 Push2Delay 请求仍收到远端断连。Push2Delay 的 `/ulist.np/get` 曾成功，`/stock/get` 的资金流字段路径随后失败，说明同一主机的不同路径可有不同可用性。主机级 5 分钟保护确实会短暂挡住同主机其他路径，但尚无证据证明在一个路径断连后立即继续调用同主机其他路径安全；按路径放行可能绕过 IP/服务端级限流。下一次正常采集在冷却自然到期后复验即可。

## 冷却与来源证据

`stock_common/sc_network.py` 的 `_DOMAIN_LIMITS` 和规范化组逻辑显示：Push2 主组约 0.25 RPS、Push2Delay 1.0 RPS、Push2EX 0.6 RPS、DataCenter 1.0 RPS；东财请求共享跨进程总间隔。断连计时按组独立，不扩散成全站暂停。当前代码不将无状态断连升级为小时级封禁。

| 北京时间 / 路由 | 原始证据 | 判断 |
| --- | --- | --- |
| 04:14 `ulist239` | Push2Delay `/api/qt/ulist.np/get`，20/20 成功，`f297=20261203` | Push2Delay 在当日早间可用。 |
| 05:42、08:46 `em_fund_flow` | Push2Delay 资金流路径先返回 13 股后断连；一次单源补采的首个实际请求再次断连，其余 19 股跳过 | 两次是真实请求级断连；并非 5 分钟本地冷却造成。细节见[盘前冷却复核](20261204_eastmoney_cooldown_followup.md)。 |
| 12:04 `em_kline_f61` | Push2His 历史 K 线补采 20/20，每股 150 条，最后日期均为 2026-12-03 | Push2 主组冷却到期后，此历史路由正常；不能代表所有 Push2 路由。 |
| 17:00:45 `push2` 完整采集 | `raw_push2.json` 中首只股票 600519 的错误文本明确显示 Push2Delay 与 Push2 各发出 1 次请求，并分别收到 `RemoteDisconnected`；其余 19 股为 `attempts=0` | 两个主机组各有一次真实远端断连。`error_diagnostics` 按股票记录计数，因此显示 1 条 `peer_disconnect`，不代表只有一个底层 HTTP 请求。没有 HTTP 429。 |
| 17:02:41 `em_kline_f61`、`em_fund_flow` | `meta.json` 显示 `attempts=0` / `provider_cooldown` | 本地保护跳过；不能当作新远端失败。 |
| 17:43:51 `ulist239` | 同一 `push2delay.eastmoney.com` 主机的 `/api/qt/ulist.np/get`，20/20 成功，20 条 `f297=20261204` | 主机冷却到期后该路径可用；距 17:00 断连约 43 分钟，不能证明 5 分钟后即可恢复。 |
| 19:00:30 `em_fund_flow` 单源补采 | 已备份既有 raw/meta；固定 Push2Delay `/api/qt/stock/get` 的首个真实请求再次 `RemoteDisconnected`，其余 19 股在本轮暂停 | 不是冷却门槛误拦截。现有 raw 记录此次 1 次真实错误与 19 次跳过，没有成功资金流值或可确认来源日期；按每来源/数据日一次规约不再重试。 |
| 17:02 全量 `DataCenter` / `Push2EX` | DataCenter 20/20 成功；Push2EX 多数接口可用，跌停池报告 `0/57` 分页完整性错误 | 与 Push2 / Push2Delay 的冷却状态独立。 |

## 是否调整冷却

东方财富法律声明要求避免对网站及系统施加不合理或不成比例的高负载，但没有公布这些接口的安全 RPS 或统一恢复时间。[东方财富法律声明](https://about.eastmoney.com/home/legal) 因此，项目参数是保守工程策略，不是东财官方配额。

AKShare 当前 FAQ 对 Push2 行情服务器的经验说明是：首次临时限制一般约 5 分钟；等待期间不要重复调用，反复请求可能使恢复时间延长至 15 分钟以上。它是第三方客户端的经验，不是东财对本项目的承诺；不过它不支持降低当前短暂停火。[AKShare 限流 FAQ](https://github.com/akfamily/akshare/blob/main/docs/faq.md#faq-eastmoney-ratelimit) 公开故障记录也有 Push2 断连而 Push2Delay 可用的案例，支持将两者分别处理，但不是各端点有独立配额的证明。[AKShare issue #7230](https://github.com/akfamily/akshare/issues/7230)

HTTP 429 标准允许限流按单个资源、服务器或服务器组实施，并允许服务端提供 `Retry-After`；这说明客户端应尊重服务端提示，但不能据此推断东财具体采用哪一层级。[RFC 6585 §4](https://www.rfc-editor.org/rfc/rfc6585.html#section-4)

本轮因此保留相同的 5 分钟断连基线、分组时钟和当前速率，不向同组立即重试，也不把一个组的冷却扩展到全部东财。当前证据表明真实远端断连仍会在冷却到期后发生；把 5 分钟缩短并不能解决根因，只会增加重复请求的可能。若要验证具体恢复时长，应等待后续正常采集自然复验，不为测 5 分钟阈值而主动试探。

## 路由代码检查

发现 `stock_common/sc_datasource/_eastmoney.py::_em_fflow_request` 对 `_hosts[0:2]` 直接调用 `random.shuffle`。Python 切片会创建新列表，所以重排结果被丢弃，资金流标准适配器实际一直固定先请求 Push2Delay，与代码注释声称的两组轮换不符。已修正为先打乱前两主机的副本再写回，并增加离线单元回归；此改动只恢复原定的 Push2Delay / Push2His 首选轮换，不更改冷却、重试、全局节奏或采集器固定路径。

## 本轮单源补采处置

按用户授权和每日运行规约，仅对收盘目标日 `20261204` 的 `em_fund_flow` 做一次单源补采。补采前已把现有 `raw_em_fund_flow.json` 和 `meta.json` 复制到本地忽略目录；补采后只得到一次真实远端断连和 19 次本地跳过，无成功值可用于碰撞。此来源缺少可据以认定本批业务日期的响应日期字段，因此不会作为正式日期碰撞样本。本次不再补采、不把盘中或错误样本混入历史数据。
