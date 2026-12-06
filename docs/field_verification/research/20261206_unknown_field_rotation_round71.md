# 2026-12-06 第 71 轮未知字段破解记录

## 本轮范围与结论

先按用户要求重审东财冷却，再使用现有 CLS 历史响应和公开材料破解字段。本轮没有额外触发 Eastmoney 请求；完成两条 CLS 字段定案。自然日为 2026-12-06（周日），最近已完成行情交易日为 2026-12-04。来源日期按官网逐条核验，不由运行日或目录名推定。

## 东财冷却与单独补采判断

- 代码按规范化主机风险组拆分 Push2/Push2His、Push2Delay、Push2EX；DataCenter 等其他 Eastmoney 主机不受 Push2 组冷却。组内速率分别为 0.25、1.0、0.6 RPS，且都遵守东财全局最小间隔。
- 冷却信号并不等同：无 HTTP 状态的断连触发该主机组固定 5 分钟暂停且不升级；429 使用 `Retry-After`，否则按同组重复信号退避；同组连续 3 次 403 才触发暂停。`attempts=0` 或 `suppressed_before_request` 是请求前本地拦截，不算上游失败。
- 12 月 6 日默认采集中，Push2Delay `/stock/get` 与 Push2/His K 线组各有 1 次实际断连，剩余各 19 项在请求前被抑制；资金流 20 项 `attempts=0`，`clist` 三项均在准入阶段抑制；Push2EX 的 0/57 属独立分页/响应缺口。本批没有 403/429。
- 历史成功的接口证明不同路线在不同时间可以成功，但不证明它们在同一活动冷却窗口内可用。12 月 4 日目标日相关的 Push2Delay `/stock/get`、`/ulist.np/get`、`/clist/get` 均有冷却自然到期后的真实首请求，三者分别断连；资金流也有该数据日冷却到期后的真实失败记录。没有证据显示冷却挡住了当时可成功的兄弟接口。
- **决定：不按 URL 拆分 Push2Delay 冷却，不缩短 5 分钟暂停，不对 2026-12-04 数据日再追加单接口请求。**这表示当前证据不足以判定冷却过严，不表示确认出口 IP 被封或任何接口永久不可用。之后应继续按 host、URL、HTTP 状态、实际尝试和请求前拦截分别记录。详见[东财冷却复核记录](20261206_eastmoney_cooldown_review.md)。

## 字段定案：CLS 预测量能

- 精确来源路径为 `市场源(market_sources)::preview_balance` 与 `市场源(market_sources)::preview_balance_change_px`，原始路径位于 `raw_market_sources.json#/cls_market_emotion/`。
- 项目适配器调用 `levistock==0.1.8` 的 `market_emotion_cls()`；锁定版源码从财联社 `x-quote.cls.cn/v2/quote/a/stock/emotion` 响应体同名键原样返回两个字段，并分别将其描述为“今日预测量能”和“预测量能较上日变化”。包装仓库标签不是财联社正式 API 合同，故与 CLS 同日收评和留存原始值交叉验证。
- 保留边界内 31 份有精确路径的收盘响应中，`preview_balance` 与已验证 `shsz_balance` 逐字相同 31/31；变化字段与 `shsz_balance_change_px` 逐字相同 31/31。31 个数据日均链接到 CLS 自身收盘报道并核对成交额及变化额，0 反例。此前 26 日的精度和官方链接见既有审计；11 月 30 日至 12 月 4 日的新增报道见本轮样本表。
- **定案释义：**`preview_balance` 为 CLS 当日预测量能/成交额文本，单位保留为“万亿元文本”；`preview_balance_change_px` 为预测量能较上一交易日的有符号变化额文本，单位为“亿元文本”。旧的“盘前余额/变化价”释义不准确。
- 样本仅覆盖收盘阶段；盘前/盘中预测表现、算法、准确率、刷新频率和收盘前何时收敛未知。收盘时同值不代表字段路径可合并或在收盘前可互换。接口没有有效来源日期，本裁决不创建日期继承规则，不建立跨来源映射。
- 证据：[裁决备忘录](../adjudications/20261206_cls_preview_balance_semantics.md)、[机器可读决定](../adjudications/20261206_cls_preview_balance_semantics.json)、[31 日逐批样本及哈希](../adjudications/20261206_cls_preview_balance_samples.csv)。同日官方收评：[11 月 30 日](https://www.cls.cn/detail/2548337)、[12 月 1 日](https://m.cls.cn/detail/2549443)、[12 月 2 日](https://www.cls.cn/detail/2550645)、[12 月 3 日](https://m.cls.cn/detail/2551856)、[12 月 4 日](https://api3.cls.cn/share/article/2553224?app=&os=ios&sv=833)。

## 本轮破解进度

- 新定案：2 个精确 CLS 字段。
- 新碰撞候选：0；使用历史同响应对照与官方收评，不跨源拼接。
- 日常未验证路径：385 → 383；状态冲突：4（不变）。

## 验证与版本

注册表由 `apply_collision_adjudications.py` 写回，生成视图已重建。修正 parity 顺序下历史投影移除的重放逻辑，并更新对应回归测试；另将 CLS 成交额测试从过时的“预测字段未验证”断言改为核对本轮定案、31 条样本计数及证据哈希。

- 定向回归：2 项 `apply_collision_adjudications` parity 测试通过；CLS 定案/哈希回归测试通过。
- 完整验收：`scripts/run_offline_checks.ps1` 通过；语法 322 文件、mypy 297 源文件、Black 303 文件、数据访问/同步/Canonical contract/Registry parity 全部通过；离线测试 1854 passed、1 skipped、52 deselected、12 subtests passed。
- 首次全量验收发现上述 CLS 测试仍断言未验证，修正后定向与完整验收均通过。

版本更新为 17.8.49；按目标规则仅提交本地，不推送远端。
