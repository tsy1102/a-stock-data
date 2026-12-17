# KPL 涨停明细历史路由核验

项目历史请求原来向 `apphis.longhuvip.com` 的 `DailyLimitPerformance` 传 `c=HomeDingPan`。2026-12-17 对 2026-12-04、11-26、11-24 各请求一次，该参数均返回 1020 且无明细。保持其他参数不变，改用 `c=HisHomeDingPan` 后三次均返回 0 和明细。ISO 日期与紧凑日期均在 12-04 返回成功。

将历史响应与保留的同日 KPL 数据按股票代码连接，三个日期共 103 条记录。涨停时间、封单、最大封单、主力净额、成交额及换手率六项均逐值一致。逐行值见[对照表](20261217_kpl_historical_route_audit.csv)，请求参数、响应码和原始归档哈希见[审计摘要](20261217_kpl_historical_route_audit.json)。原始归档日期取自文件内的 `trade_date`，同时记录 `capture_date`；这些比较核实路由与提取的一致性。

此证据支持历史查询使用 `HisHomeDingPan`，实时请求继续使用 `HomeDingPan`。它没有证明最大封单的计算窗口，也没有改变其他字段的定案状态。公开逆向资料仅作路由线索，历史接口的实际响应与保留数据承担本次核验。
