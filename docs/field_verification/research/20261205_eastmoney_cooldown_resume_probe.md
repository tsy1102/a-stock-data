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
