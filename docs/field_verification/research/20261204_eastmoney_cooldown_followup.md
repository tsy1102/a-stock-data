# 2026-12-04 东财冷却与单源补采复核

## 核验范围

- 目标数据日：2026-12-03；补采运行日：2026-12-04，盘前。
- 仅复核 `em_fund_flow`（Push2Delay）及其冷却行为；不重试其他东财接口。
- 复核当前 `sc_network`、限流测试、当日归档和共享冷却状态，并参考 AKShare 的东财限流 FAQ 与 Push2/Push2Delay 故障记录。

## 冷却结论

- Push2 主机别名按主机组限速；Push2Delay、Push2EX 分别独立限速。东财还有跨进程全局间隔。
- 无 HTTP 状态的 `RemoteDisconnected` 只冷却发生断连的规范化主机组 5 分钟，不跨主机扩大、不递增；明确 HTTP 429 才按 Push2 家族共享，并尊重 `Retry-After`。同家族在 24 小时内再次收到 429 时按 3 倍递增、上限 20 小时；这是项目的保守运维上限，不是东财公布的冷却承诺。403 在同主机组连续 3 次后本地冷却。
- Push2 冷却状态显示 Push2Delay 本地 5 分钟冷却于北京时间约 08:00:33 到期；08:46:19 的单源补采通过冷却门槛后仍收到 `RemoteDisconnected`，无 HTTP 状态码。20 只股票中仅 1 次实际请求，其余 19 只因新断连而跳过。该证据不支持放宽冷却或立即继续重试；它说明失败发生在请求阶段，而不是过期冷却拦截。
- AKShare FAQ 将 Push2 的无响应断连列作临时 IP 限流表现，并建议首次等待约 5 分钟、等待时不要重复调用；另有公开问题记录显示主 Push2 不可用时 Push2Delay 曾可用。这支持保留“弱断连按主机隔离、明确 429 家族共享”的区别，但不是东财官方速率承诺。

## 补采数据保护

补采前 `raw_em_fund_flow.json` 有 19 条数据记录和 1 个既有错误项。失败的 `--only em_fund_flow` 曾将旧数据快照替换为 1 个错误项与 19 个跳过项。已归档尝试副本至本机忽略目录 `.tmp/capture_retry/20261203/20261204_push2delay_followup/after_attempt/`，并按补采前 SHA-256 恢复正式 raw 和 `meta.json`。该现象促成 `--only` 失败质量回退保护与回归测试；原有好样本得到保留。

## 外部参考

- [AKShare：东方财富行情接口 RemoteDisconnected 或限流](https://github.com/akfamily/akshare/blob/main/docs/faq.md#faq-eastmoney-ratelimit)
- [AKShare issue #7230：Push2 断开而 Push2Delay 可用](https://github.com/akfamily/akshare/issues/7230)
