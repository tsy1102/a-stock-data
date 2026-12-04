# 2026-12-04 东财冷却与单源补采复核

## 核验范围

- 目标数据日：2026-12-03；补采运行日：2026-12-04，盘前。
- 仅复核 `em_fund_flow`（Push2Delay）及其冷却行为；不重试其他东财接口。
- 复核当前 `sc_network`、限流测试、当日归档和共享冷却状态，并参考 AKShare 的东财限流 FAQ 与 Push2/Push2Delay 故障记录。

## 冷却结论

- Push2 主机别名按主机组限速；Push2Delay、Push2EX 分别独立限速。东财还有跨进程全局间隔。
- 无 HTTP 状态的 `RemoteDisconnected` 只冷却发生断连的规范化主机组 5 分钟，不跨主机扩大、不递增。重新检查后，明确 HTTP 429 也按规范化主机组独立冷却：Push2 主域别名共组，Push2Delay 与 Push2EX 各自独立，并尊重 `Retry-After`；同一主机组 24 小时内重复 429 才按 3 倍递增、上限 20 小时。此前把三组 HTTP 429 共享，是从 AKShare 对 Push2 行情服务器整体限流的描述外推，缺少 Push2Delay/Push2EX 在 429 下共享封禁的直接证据，现已缩小范围。403 在同主机组连续 3 次后本地冷却。
- Push2 冷却状态显示 Push2Delay 本地 5 分钟冷却于北京时间约 08:00:33 到期；08:46:19 的单源补采通过冷却门槛后仍收到 `RemoteDisconnected`，无 HTTP 状态码。20 只股票中仅 1 次实际请求，其余 19 只因新断连而跳过。该证据不支持放宽冷却或立即继续重试；它说明失败发生在请求阶段，而不是过期冷却拦截。
- AKShare FAQ 将 Push2 的无响应断连列作临时 IP 限流表现，并建议首次等待约 5 分钟、等待时不要重复调用；公开问题记录显示主 Push2 断连时 Push2Delay 曾可用。FAQ 未明确各不同主机在收到 HTTP 429 后是否共享冷却，issue 也不是 429 证据；因此保留每主机冷却和全东财总限流，不把弱断连或 429 自动扩大到 Push2Delay/Push2EX。此范围判断是基于证据边界的项目策略，不是东财官方配额说明。

## 补采数据保护

补采前 `raw_em_fund_flow.json` 有 19 条数据记录和 1 个既有错误项。失败的 `--only em_fund_flow` 曾将旧数据快照替换为 1 个错误项与 19 个跳过项。已归档尝试副本至本机忽略目录 `.tmp/capture_retry/20261203/20261204_push2delay_followup/after_attempt/`，并按补采前 SHA-256 恢复正式 raw 和 `meta.json`。该现象促成 `--only` 失败质量回退保护与回归测试；原有好样本得到保留。

## 外部参考

- [AKShare：东方财富行情接口 RemoteDisconnected 或限流](https://github.com/akfamily/akshare/blob/main/docs/faq.md#faq-eastmoney-ratelimit)
- [AKShare issue #7230：Push2 断开而 Push2Delay 可用](https://github.com/akfamily/akshare/issues/7230)

## 后续单源补采与 429 范围再审

- 12:04 对此前被冷却门槛拦截、实际请求次数为 0 的 `em_kline_f61` 做一次单源补采。Push2 主机组冷却已自然到期；严格使用历史结束日 `20261203`，未改用 Push2Delay/Push2EX 探测或绕过冷却。20/20 只返回 150 条日 K，所有股票最后一条日期均为 2026-12-03，0 错误，耗时 76.5 秒。补采前 raw 只有 20 条错误占位，无有效 K 线；正式 raw/meta 已经质量保护后更新。
- 该次成功只证明主机组冷却到期后本条历史日 K 路径可完整请求，不证明所有 Push2 路线都会恢复，也不改变弱断连 5 分钟策略。今日 `em_fund_flow` 已在 08:46 经一次真实单源补采，仍收到无状态断连；按每来源/数据日一次规约不重复发送。Push2EX 当前失败为 0/15 行分页，不是 403/429 或冷却拦截，按稳定空响应线索留待代码/接口核查，不再请求。
- 冷却审查后仅修改 429 的持久状态作用范围，未提高任何 RPS、未增加重试、未降低服务器提供的 `Retry-After`，也未删除已有有效冷却。`push2` 主域/历史域/编号别名仍共用主机风险组；`push2delay`、`push2ex` 的新 429 冷却分开。旧版共享状态 `eastmoney_push2` 在自然到期前仍被读取，兼容后不再写入共享范围。
