# 2026-12-05 Eastmoney 冷却复验

## 范围

针对 2026-12-04 全量批次中 Eastmoney 的失败接口，在上一轮请求后的冷却时间已充分经过后，对 `push2`、`em_kline_f61`、`em_fund_flow`、`push2ex` 做了一次受限补采。命令：

```powershell
.\scripts\run_with_system_python.ps1 scripts\capture_field_probe.py --date 20261204 --only 'push2,em_kline_f61,em_fund_flow,push2ex'
```

没有使用 `--overwrite`；目标数据日仍是 2026-12-04，周六运行日为 2026-12-05。补采结果及所读本地 raw/meta 文件的 SHA-256 见[机器可读清单](20261205_eastmoney_cooldown_resume_probe.csv)。本机 raw/meta 按 `.gitignore` 规则保留在 `docs/field_verification/20261204/`，不纳入 Git。

## 观察到的结果

| 接口 | 2026-12-04 原批次 | 2026-12-05 01:16 补采 | 结论 |
|:---|:---|:---|:---|
| Push2 / Push2Delay | 17:00 首股对 Push2Delay 与主 Push2 的请求都收到 `RemoteDisconnected`；之后其余 19 股在本地冷却中未发请求 | 再次真实请求后仍断连；之后同组请求按冷却跳过 | 不是冷却挡住首个请求；远端/传输仍在断开 |
| Push2 历史 K 线 | 主 Push2 主机组冷却中，未发请求 | 同组冷却中跳过 | 与主 Push2 使用同一主机风险组，按组暂停符合配置 |
| 个股资金流 | 19:00 重新真实请求 Push2Delay 后仍断连，其余 19 股跳过 | Push2Delay 已因前一 `push2` 首次请求的断连进入冷却，未重复请求 | 与 Push2 共用同一 Push2Delay 主机组；19:00 的实际尝试证明 17:00 的 5 分钟冷却已到期 |
| Push2EX | `limit_down_pool` 分页结果 0/57 | 仍为 0/57 | 独立失败；错误不是冷却、403 或 429 |
| `slist` | 21:50 20/20 成功 | 未补采 | 同日不同接口可用性不同，不能用其成功证明 Push2Delay 已恢复 |

本轮没有观察到 HTTP 403 或 429。日志仅能证明连接被远端关闭，无法据此确认是 IP 封禁、服务端主动断连或中间网络传输问题；不将其定性为已确认封禁。

## 冷却规则核对与决定

`stock_common/sc_network.py` 将 Push2 主域及 `push2his` 主机别名归为同一主机组；Push2Delay 和 Push2EX 各自独立。三组仍受统一总速率上限约束。无状态断连只触发该主机组 5 分钟冷却，且不升级指数时长；HTTP 429 按 `Retry-After`，连续 HTTP 403 达到阈值后才冷却相应主机组。相关离线回归包括 `test_push2_delay_cooldown_allows_primary_host_fallback`、`test_eastmoney_cooldown_is_scoped_to_the_failed_interface`、`test_resume_keeps_eastmoney_cooldown_at_endpoint_scope`。

因此，当前证据不支持“5 分钟冷却过长，导致接口一直没请求”的判断：冷却过期后脚本确实重新请求，但首个请求仍断连。对同一主机组在单次断连后暂停剩余股票，避免将一次失败放大成 20 次密集请求；保留此保护，不缩短冷却、不以其他 Eastmoney 接口成功为由绕过冷却。Push2EX 的 0/57 应按分页/接口响应问题另行定位，不能通过调整 cooldown 解决。

本次补采没有取得新的股票字段值，未增加碰撞样本，因此不重跑全历史碰撞，也不变更主字典。再次补采应等到有新的网络/接口证据或新的交易数据日；不能在同一断连状态下重复试探。

## 2026-12-05 01:38 独立路径复验

针对“一个 Push2Delay 接口失败是否不应挡住同主机其他接口”的疑问，在先前 01:16 请求后的冷却已过期后，仅补采此前被冷却跳过的 `em_kline_f61` 与 `clist`，仍使用目标数据日 `20261204`，没有加速、并发或绕过熔断：

| 接口 | 首个请求 | 后续行为 | 结果 |
|:---|:---|:---|:---|
| `em_kline_f61` (`push2his` K 线) | 01:38:55 真实发出，`RemoteDisconnected` | 15 个后续股票按主 Push2 风险组冷却跳过 | 无响应、无 `as_of_date`，未增加数据 |
| `clist` (`push2delay /api/qt/clist/get`) | 01:39:12 真实发出首个板块请求，`RemoteDisconnected` | 后两类板块请求被 Push2Delay 冷却跳过；主 Push2 回退域刚由 K 线请求触发冷却 | 无响应、无 `as_of_date`，未增加数据 |

这说明 01:16 之后的缺口不能只归因于“冷却挡住了不同路径”：冷却过期后对这两个不同接口的首个真实请求仍然断连。原始错误保留了上次连接异常作为上下文，诊断器因此曾把 `clist` 的 3 个错误都算成远端断连；实际 `attempts=1` 仅 1 项，其余 2 项为 `attempts=0` 的本地跳过。现已修正分类优先级，并按原始 raw 离线重算 meta：`peer_disconnect=1`、`suppressed_before_request=2`。这次修正只改诊断，不改变请求或冷却决策。

外部限流资料没有找到东方财富对这些匿名接口公开的正式配额。AKShare 的[东方财富限流故障说明](https://github.com/akfamily/akshare/blob/main/docs/faq.md#faq-eastmoney-ratelimit)是第三方项目的实测记录：Push2 行情、历史 K 线、板块和资金流接口可能因 IP 请求频率被连接层拒绝，首次通常约 5 分钟恢复，并建议等待期间不要重复请求。它不能证明本机这次断连一定是 IP 封禁，但支持保留当前 5 分钟主机组保护。此次没有 403/429，故仍不能定性为已确认封禁。

补采 raw/meta 的当前 SHA-256 及分类摘要见[机器可读清单](20261205_eastmoney_cooldown_resume_probe.csv)；没有执行碰撞，因为两条路径均未取得新字段值。

## 2026-12-05 09:31（北京时间）冷却状态与后续证据复核

再次按实现、逐源 meta 和持久状态核对冷却是否误伤：

- 实现按规范化主机组隔离：`push2` 与 `push2his` 共组；`push2delay`、`push2ex` 分组独立。单次无 HTTP 响应的远端断连仅令发生问题的组暂停 5 分钟、不递增；429 遵从 `Retry-After` 并按同组重复信号退避；连续 3 次 403 才暂停该组。所有东财域仍受全局约 1.1–1.3 秒请求间隔；Push2 家族、Push2Delay、Push2EX 的本地组速率分别为 0.25、1.0、0.6 RPS。
- 12/04 的 `slist` 在 21:50 对 20 只股票成功；其后 12/05 04:41 的 `push2` 真实请求仍断连，后续 19 只本地跳过；04:42 的 `em_fund_flow` 被 Push2Delay 组冷却挡在请求前；07:44 的 `em_kline_f61` 首个真实请求仍断连，后续 15 项被跳过。不同路径成功/失败并存，但失败路径在冷却到期后真实重请求仍失败，因此没有证据表明较短冷却会提高成功率。
- 09:31 检查 `.tmp/a_stock_data_v7/em_banned_state`：Push2Delay 本地冷却已于 06:24 到期，主 Push2 组已于 07:49 到期；兼容用的旧 `eastmoney_push2` 状态也已于 12/04 01:34 到期。当前没有本地活动冷却。条目原因均为 `remote_disconnect`，本批没有 HTTP 403/429，不能把它们称为已确认 IP 封禁。
- `sc_network` 的瞬时断连保护并未跨组停掉 Push2Delay 或 Push2EX。把同一主机下的 URL 路径再拆成独立冷却，会在缺少上游独立限额或同一时段成功证据时继续向同一风险组发请求；公开的 [AKShare 限流说明](https://github.com/akfamily/akshare/blob/main/docs/faq.md#faq-eastmoney-ratelimit)也把实时行情、历史 K 线、板块和资金流列为可能共同受 IP 限制的 Push2 行情接口。东方财富[法律声明](https://about.eastmoney.com/home/legal)要求避免不合理或不成比例的请求负载，但没有给这些匿名接口公布数值配额。
- 所以不缩短 5 分钟弱断连保护、不按 URL 路径拆组，也不再对 2026-12-04 同一数据日做东财补采：已经有冷却后首请求复验仍失败的证据；本地保护现已过期，再请求只会增加重复负载。下一交易日由正常采集作首个复验；若首请求仍断连，仅暂停该组并让独立组继续。

本轮用 `scripts/run_tests.ps1` 定向执行 403、429、弱断连隔离用例：6 项通过，未修改冷却实现或限速数值。

## 2026-12-05 11:52 clist 补采与即时镜像回退复核

用户指出 Push2Delay 的不同接口过去有成功记录，要求重新判断冷却范围，并考虑单独补采。核对持久状态后，Push2Delay 与主 Push2 的旧冷却都已自然到期；此前 04:42 的 `clist` 三类请求均为 `attempts=0`，没有实际请求。于是只对原数据日 `20261204` 单独运行一次 `--only clist`，请求节奏仍由现有全局/主机组限流器控制。

本次首个 `industry` 请求先访问 `push2delay.eastmoney.com/api/qt/clist/get`，收到无 HTTP 状态的 `RemoteDisconnected`；采集器随后立即向 `push2.eastmoney.com` 发出同路径回退请求，也收到 `RemoteDisconnected`。两个主机组各产生一次新的 5 分钟弱断连冷却；`concept`、`area` 后续请求在本地被跳过。共发出 2 次 HTTP 请求、成功记录为 0；没有 403/429，不能据此确认 IP 封禁。逐请求和哈希证据见[机器可读记录](../20261204/eastmoney_cooldown_20261204/20261205_push2delay_clist_retry.json)。失败补采没有提供可用字段样本，正式 `raw_clist.json` 与 `meta.json` 已恢复到补采前 SHA-256。

这次复验显示，5 分钟冷却到期后首个请求确实被放行；影响采集安全的额外请求来自采集器在真实断连后立即切换另一镜像主机。原 `error_diagnostics` 按三个分类路径归组，首类只展示 Push2Delay 主机，未反映同一错误串中的第二次主机请求；本次独立记录保留了两次实际请求数。此前 `ulist239` 与 `slist` 的成功、其他 Push2 路径的失败，说明接口表现可以不同，但不证明同一故障请求后立即切换主机是安全的。

因此不缩短 5 分钟弱断连冷却，也不合并 Push2、Push2Delay、Push2EX 的本地主机组。修正 `push2 stock/get`、`clist/get`、`slist/get` 采集器：只有 DNS 预检明确失败且 `attempts=0`（HTTP 请求尚未发出）时，才允许另一个未冷却 Push2 主机承接一次请求；DNS 不累计采集器连续失败熔断。已发出请求后的断连、403/429、其他传输错误和本地冷却都不触发跨主机即时回退；其他独立来源仍按各自正常采集顺序继续。AKShare 的[东财限流 FAQ](https://github.com/akfamily/akshare/blob/main/docs/faq.md#faq-eastmoney-ratelimit)将实时行情、历史 K 线、板块和资金流列为可能共同受 IP 限制的 Push2 路线，并建议限流等待期间不要重复请求；东方财富[法律声明](https://about.eastmoney.com/home/legal)也要求避免给其网站及网络造成不合理或不成比例的负载。两者都没有公布匿名接口的正式速率合同。

不再对 `20261204` 的 `clist` 或其他已实际断连的 Push2 路线重复补采；本次没有新增碰撞样本。

## 2026-12-05 18:37 efinance 冷却跳过路线续采

为回应“不同东财接口此前可用，是否被共享冷却误伤”，先确认上次本地 Push2 冷却约 11:57 已到期，再按固定 20 股样本只续采此前标记为 `provider_cooldown`、没有真正发出请求的 7 条 efinance 路线；未重跑 257 接口全集，也未触碰此前真实断连的 `get_quote_history_single`。目标数据日仍为 `20261204`，所有请求串行通过项目网关。续采前归档已备份至本机 `.tmp/capture_retry/20261204/20261205T1834/`。

| 路线 | 风险主机 | 结果 |
|:---|:---|:---|
| `get_history_bill` | `push2his` / Push2 主机组 | 20/20 请求成功 |
| `get_today_bill` | `push2` / Push2 主机组 | 20/20 请求成功 |
| `get_base_info` | `push2` / Push2 主机组 | 首只股票的真实请求 `RemoteDisconnected`；其余 19 只在本地冷却中跳过 |
| `get_deal_detail`、`get_latest_quote`、`get_latest_ndays_quote`、`get_belong_board` | Push2 主机组 | 均在请求前被共享主机组冷却拦截；没有新的 HTTP 响应 |

本轮新增日志有 40 个成功响应、1 个真实远端断连；其余路线状态是本地 `provider_cooldown`，不是 HTTP 封禁响应。没有 403、429 或 HTTP 状态码。`history_bill` 与 `today_bill` 在同一轮各自覆盖 20 只股票，证明冷却到期后两个路径能够恢复；随后 `stock/get` 的单次断连触发 Push2 主机组 5 分钟保护，组内其他路径没有被继续探测。该结果说明接口表现有差异，但不能证明路径间限流配额彼此独立，也不能证明最后一次断连是 IP 封禁。

逐行检查了这两条成功路线的响应日期：`history_bill` 的 20 只股票均返回 100 条日线，末行日期均为 `2026-12-04`；`today_bill` 的 20 只股票均返回 240 条分钟记录，时间范围均为 `2026-12-04 09:31` 至 `15:00`。因此这两组样本的实际业务日确认为目标交易日 `20261204`。它们仍是参考接口探索记录；按运行卡当前规则，不直接混入正式碰撞输入，后续可用于接口字段映射与独立研究。

公开资料仍没有找到东财对这些匿名接口公布的正式数值配额。第三方 AKShare 当前 FAQ 记录了 Push2 行情服务器在短时间请求较多时可能按来源 IP 临时拒绝连接，并建议等待恢复；其接口元数据也将 97 条 Push2 路线归入同一 `eastmoney_push2` 限流分类。这支持把共享风险组用于真实断连后的短暂保护，但不是东财官方限流合同。东方财富[法律声明](https://about.eastmoney.com/home/legal)仅要求避免不合理或不成比例的负载，没有给出数值速率或路径级冷却规则。

结论：**5 分钟冷却时长没有证据表明过长；共享 Push2 风险组会在首个真实断连后暂时跳过同组路径，但这是有外部限流经验支持的保守保护。**保持 `push2`/`push2his` 共组，Push2Delay 与 Push2EX 继续按独立主机组管理；不在同一数据日再次探测该组。当前失败来自单路径首请求断连，而不是冷却到期后仍拒绝所有请求。两批成功响应的业务日已逐行核实，但仍按运行卡保留为参考接口探索样本，不直接进入正式碰撞或定案。

机器可读的逐接口状态仍在 [`20261204/reference_repository_capture_summary.json`](../20261204/reference_repository_capture_summary.json)，完整请求/响应日志在 [`20261204/reference_repository_capture.jsonl.gz`](../20261204/reference_repository_capture.jsonl.gz)。本轮采集后两文件 SHA-256：summary `ECE62201EC54C8A79CE91781B859F749AC8B005E372E03CE4FB10E59002B29DE`；gzip `8A8F08B7D40AF43AAB797BDA7D160435A71CE3106E5762C84172F8672AE796E4`。

## 2026-12-05 19:03 Push2Delay 核心采集单源续采

12/04 全量批次的核心采集器 `em_fund_flow` 使用 `push2delay.eastmoney.com/api/qt/stock/get`，当时 20 只股票全部在本地冷却前被挡住，`attempts=0`。Push2Delay 冷却于 11:57 到期后，为验证“冷却是否阻止接口恢复”，仅按运行卡单独续采该源一次：

```powershell
.\scripts\run_with_system_python.ps1 scripts\capture_field_probe.py --date 20261204 --only em_fund_flow
```

19:03:41 的首只股票请求被真实发出（`attempts=1`），随后收到无 HTTP 状态的 `RemoteDisconnected`；采集器将同组余下 19 只标记为跳过，没有成功样本。无 HTTP 403/429。该结果证明旧 `provider_cooldown` 已到期且首请求获准执行；当前缺口在于 Push2Delay 路线仍远端断连，而不是 5 分钟冷却持续挡住请求。它仍不能单独证明 IP 封禁。

按运行卡，因本次补采无成功值，正式 `raw_em_fund_flow.json` 与 `meta.json` 已恢复到补采前 SHA-256：raw `6CE5B58BE732086D54997821FD94FF614889AEDEEFE6F806291CCAFAD2059A5E`；meta `D296BBB3704D03AF835EF46F5F24C9B7AC5F76376341AB490740BBFECF298B0D`。尝试结果仅留在本机 `.tmp/capture_retry/20261204/20261205T1900/attempted_em_fund_flow/`，本轮不再对该数据日补采。

同轮代码审查还发现生产 `_em_fflow_request` 在 `em_get` 返回本地冷却/403/429 的 `None`，或遇到非 DNS 异常后仍会继续尝试其他主机，与运行卡的断连保护不符。已收敛为仅首主机明确 DNS 解析失败时允许一次备用主机；本地冷却、403/429、远端断连及其他传输错误立即停止。定向回归 6 项通过；修改后的 `scripts/run_offline_checks.ps1` 全量验收通过：1846 passed、1 skipped、52 deselected、12 subtests passed（540.48 秒），包含语法、mypy、Black、架构/同步/registry parity 和离线测试。

## 接口粒度复核与是否继续补采

复核用户对“Push2Delay 等接口此前可用、接口冷却规则不同”的疑问后，区分冷却时长、错误类型和作用范围：

- 新冷却按规范化主机风险组记录：`push2delay`、`push2ex` 独立；`push2` 与 `push2his` 目前归入一个 Push2 组。所有 Eastmoney 主机另受全局节流。HTTP 429 遵从 `Retry-After` 并可按同组重复信号退避；连续 3 次 403 才冷却组；一次无 HTTP 状态断连只暂停该组 5 分钟且不递增。因此不同响应类型、不同主机组确有不同处置，5 分钟不是持续扩大或跨整个东财域的熔断。
- 保留样本证明同一域名的路径表现可以不同：12/04 Ulist239 `ulist.np/get` 为 20/20；Push2Delay `/stock/get` 在 19:03:41 实际请求后断连；Push2Delay `/clist/get` 在 11:52 实际请求后断连。其余请求前跳过数不算独立失败。这些结果证明可用性随接口路径变化，但没有证明各 URL 有独立的上游 IP 限额或冷却时长。
- 12/05 18:37 对此前请求前被冷却跳过的 efinance 路线做过一次定向续采：Push2His `/fflow/daykline/get` 20/20、Push2 `/fflow/kline/get` 20/20；随后 Push2 `/stock/get` 首个真实请求断连，组内其他路线按保护策略跳过。此结果支持按独立主机组补采，不支持在同组真实断连后立刻逐 URL 继续发请求。
- 公开的[东方财富法律声明](https://about.eastmoney.com/home/disclaimer)没有公布这些匿名接口的分路径配额；[AKShare 限流 FAQ](https://github.com/akfamily/akshare/blob/main/docs/faq.md#faq-eastmoney-ratelimit)是第三方运行经验，报告 Push2 行情、历史 K 线、板块和资金流可能共享来源 IP 限制，首次通常约 5 分钟后恢复，并建议暂停期间不要重复请求。该资料支持保留弱断连 5 分钟保护，但不能证明本次错误就是 IP 封禁，也不能替代东财官方合同。

**阶段结论（截至 19:03）：**5 分钟弱断连时长没有证据表明过长；按 URL 拆分冷却当时也缺少上游配额或冷却期后其他路径成功的证据，因此不改冷却实现。12/04 的 `/stock/get` 与 `/clist/get` 已各自真实尝试一次；当时先停止该数据日补采。用户进一步指出此前请求前被跳过的路线可能值得分别恢复，后续于 22:02 和 22:08 按冷却期到期后的证据继续复核，见下节。

## 2026-12-05 22:02 与 22:08 冷却后路线补采

用户再次指出不同 Push2 路线曾分别成功，要求复核冷却范围并考虑单独补采。先确认上一轮 `/stock/get` 弱断连产生的 Push2 冷却于北京时间 22:07:30 到期；续采仅选择此前 `attempts=0` 的 efinance 路线，不重试已真实断连的 `/stock/get`，沿用项目串行限速。

| 运行时间 | 路线与结果 | 实际请求情况 |
|:---|:---|:---|
| 22:02 | `get_deal_detail`，`/stock/details/get` | 前 4 只成功；第 5 只 `000678` 在 22:02:26–22:02:30 收到 `RemoteDisconnected`；其余 15 只在本地冷却中未发请求。 |
| 22:02 | `get_latest_quote`、`get_latest_ndays_quote`、`get_belong_board` | 均在同一 Push2 家族冷却中被跳过，没有 HTTP 请求。 |
| 22:08 | `get_latest_quote`，`/ulist.np/get` | 冷却过期后发出一次完整 20 股批量请求并成功。 |
| 22:08 | `get_latest_ndays_quote`，`push2his /trends2/get` | 前 4 只成功；第 5 只 `000678` 在 22:08:39–22:08:43 收到 `RemoteDisconnected`；余下 15 只未发请求。 |
| 22:08 | `get_belong_board`，`push2 /slist/get` | 因刚发生的 Push2 家族断连而被冷却跳过；本轮没有实际请求。该数据日项目自身 `raw_slist.json` 已有 20/20 成功记录。 |

两次续采均没有 HTTP 状态码，也没有 403/429。失败应记录为无状态传输断连，不能断言为 IP 封禁。**这次实测不支持缩短 5 分钟弱断连保护：**冷却到期后 Ulist 路线成功恢复；随后另一路线在低速请求中又出现真实断连。它也不能证明 Push2/Push2His 的上游限额必然完全相同，但 AKShare 的公开运行说明将 Push2 行情、历史、板块、资金流描述为可能共享 IP 限制；东财未公开匿名端点配额。仅凭先后路线不同不足以改成 URL 级冷却，否则真实断连后会在同一出口继续对同一 Push2 家族发请求。

因此维持现状：`push2` 与 `push2his` 共用弱断连保护；`push2delay` 与 `push2ex` 仍各自独立，所有东财域另受总节流。没有把未执行请求记成接口失败；不再对 2026-12-04 的 Push2 家族进行补采。eFinance 路线样本仍属参考仓库探索数据，且 `details/get` 只返回日内时分秒，未携带可独立确认的完整业务日期，本轮不把这些样本并入正式碰撞或字段定案。原始请求与结果保存在同日 `reference_repository_capture.jsonl.gz` 及其摘要中。

## 2026-12-05 23:46 Push2/Slist 冷却后补采

用户再次提出不同东财接口的冷却应分别评估。检查持久状态时，Push2 组已于 22:13:44 到期，Push2Delay 组已于 19:08:42 到期；此前 `get_belong_board` 的 20 个样本都是本地 `provider_cooldown` 跳过，未发出 HTTP 请求。为补全这条未尝试的参考路线，只对 2026-12-04 数据日执行一次 efinance `get_belong_board`（Push2 `/api/qt/slist/get`），沿用当前 20 股池与风险组/全局限流。

23:46:24 至 23:47:41，20 个唯一股票代码各发出 1 次请求，均为非空 JSON 响应，采集器状态 `ok`，共增加 20 次可观测网关调用；每个响应含 9–33 条板块记录，未见 403、429、断连或本地跳过。eFinance 参考路线从 11 条完整 `sampled` 增至 12 条；整体仍为 12 条 `sampled`、4 条 `partial`、2 条 `failed`，AxData 的 257 项汇总状态不变。采样器状态见同目录 `reference_repository_capture_summary.json`，逐请求原文见 `reference_repository_capture.jsonl.gz`。这批仍是探索性参考样本，不增加碰撞候选或注册表定案，也不据此确认该接口的来源数据日。

此端点返回的是所属板块行，而非重复返回被查询的股票代码；例如响应记录里的 `f12` 是板块代码、`f14` 是板块名称、`f140` 是板块领涨股代码。因此摘要中的 `matched_stock_count=0` / `unmatched_codes` 20 不能解释为漏采；本次请求覆盖以 `successful_stock_request_count=20`、`missing_request_codes=[]` 和 20 个非空 payload 为准。这是摘要字段匹配口径与该端点响应形状不一致，不是冷却或取数失败。

**决定：**这次结果说明 Push2/Slist 在冷却到期后可以正常恢复；它没有测试在冷却有效期内继续请求是否安全，也不能证明 Push2 与 Push2His 的上游限额相互独立。保持 5 分钟弱断连保护、Push2/Push2His 共享组及 Push2Delay/Push2EX 独立组，不缩短时长、不按 URL 拆组；不再对 2026-12-04 已实际断连的 Push2 路线重试。东财[法律声明](https://about.eastmoney.com/home/disclaimer)要求避免不合理或不成比例负载，但没有给匿名接口公布数值配额；[RFC 6585](https://www.rfc-editor.org/rfc/rfc6585.html#section-7.2)说明服务端可以在限流时直接丢弃连接而不发 429；AKShare 的[限流 FAQ](https://github.com/akfamily/akshare/blob/main/docs/faq.md#faq-eastmoney-ratelimit)属于第三方运行经验，不能证明本次断连就是 IP 封禁。
