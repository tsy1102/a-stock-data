# 2026-12-06 第 70 轮未知字段轮动记录

## 本轮结论

本轮完成 12 月 6 日默认采集后的全历史碰撞、东财冷却复核，以及财联社 `market_degree` 来源内定案。采集运行自然日为 2026-12-06（周日），目标行情数据日为最近已完成交易日 2026-12-04。运行日、目标目录日和来源实际数据日分别核查；本次无响应的 Eastmoney 路径不生成来源实际数据日，也不进入正式碰撞。

### 东财冷却与单独补采裁决

- `stock_common/sc_network.py` 按规范化主机组独立隔离 Push2/Push2His、Push2Delay、Push2EX；DataCenter 等其他 Eastmoney 主机不继承 Push2 冷却。各组仍受 Eastmoney 全局最小请求间隔约束，组内速率分别为 0.25、1.0、0.6 RPS。
- 冷却条件按错误信号区分：无 HTTP 状态的远端断连只暂停该主机组 5 分钟且不升级；HTTP 429 遵从 `Retry-After`，无该头时按同组重复信号退避；同组连续 3 次 HTTP 403 才触发冷却。断连暂停不是永久熔断，也不代表确认 IP 封禁。
- 默认补缺批次于 20:36 左右运行，未使用 `--overwrite`。`push2` 的 Push2Delay `/stock/get` 有 1 次真实 `RemoteDisconnected`，其余 19 只请求前跳过；`em_kline_f61` 的 Push2/His 组也有 1 次真实断连、19 项本地跳过。`em_fund_flow` 的 20 只均未发出请求（`attempts=0`），因为同一 Push2Delay 组已进入保护；`clist` 的 3 项也均为请求前拦截。`push2ex` 已实际请求，但分页停在 0/57 行，是响应/分页缺口，不是冷却拦截。全批没有 HTTP 403/429。
- 当天 Push2Delay 的 `/stock/get`、`/ulist.np/get`、`/clist/get` 均已有冷却自然到期后放行的真实首请求，三条都收到无状态断连。`em_fund_flow` 的同目标数据日冷却到期后真实请求也有失败记录；当前未请求不应被统计成接口实际失败。历史 Ulist/Slist 及其他 Eastmoney 路线有完整或部分成功样本，说明各接口表现不同且未永久停源，但这些成功不是同一活动冷却窗口内的兄弟路径证据。
- 20:59 检查持久状态时，Push2Delay 与主 Push2 在本轮断连后产生的 5 分钟冷却均已自然到期；没有手动清除状态。公开 AKShare FAQ 将实时行情、历史 K 线、板块和资金流列为可能共享 Push2/IP 限制的路线，并建议等待约 5 分钟且等待期间不要重复请求；东方财富官网要求避免不合理或不成比例的高负载，但没有公布匿名接口的精确配额。上述资料支持短时主机组保护，不能证明此次断连一定是 IP 封禁。
- **决定：不按 URL 路径放开同一 Push2 主机组，不缩短 5 分钟断连冷却；不对 2026-12-04 目标日追加东财单接口补采。**理由是 Push2Delay 三条相关路径已经分别有冷却到期后的真实测试，资金流同日也有真实失败记录；再请求预期新增证据很少且会重复访问。Push2EX 分页问题另行按返回结构诊断，不调整其冷却策略。此结论只说明当前证据不足以证明冷却过严，不代表所有接口未来都会失败。完整逐阶段证据见[东财冷却复核记录](20261206_eastmoney_cooldown_review.md)。

### 全历史碰撞

碰撞器读取保留期 2026-10-15 至 2026-12-04 的 34 个交易日、1,356 条路径和 2,185,941 个样本值。报告为完整状态，未发现新候选或已登记关系复验；报告 `target_count=0` 表示本轮候选过滤没有可进入自动碰撞的目标，不代表未知字段已清零。报告见[全历史碰撞结果](../20261206/post_capture_2038/20261206_collision_report.md)。

### 新字段定案：财联社 `market_degree`

- 目标为精确来源身份 `市场源(market_sources)::market_degree`，raw 路径 `cls_market_emotion.market_degree`。适配器调用固定版 Levistock 0.1.8 客户端并原样保留该键；客户端的“0–100 市场热度”仅作线索，不当作财联社官方量表契约。
- 保留期 31 个含该路径的观察全部是整数字符串，范围 7–99；因响应没有业务日期，只用同响应涨停统计逐值匹配并锚定三个日期：2026-11-17（22）、11-27（99）、12-04（8）。三个数值分别与财联社官方文章中的市场情绪低迷/升温/低迷描述相符，3/3 命中、无反例。其余 28 条仅用于路径、类型和观察范围，不伪装成日期合格样本。
- 定案只确认它是财联社市场热度/情绪程度评分，单位记“分”。公式、正式分值范围/阈值、组成指标及刷新时点未确认；不创建跨源 mapping，也不推导其他来源同名字段。
- 证据与完整逐批哈希见[裁决备忘录](../adjudications/20261206_cls_market_degree.md)、[机器可读决定](../adjudications/20261206_cls_market_degree.json)和[31 批样本清单](../adjudications/20261206_cls_market_degree_samples.csv)。官方锚点：[11 月 17 日复盘](https://api3.cls.cn/share/article/2536694?app=&os=CailianpressWeb&sv=863)、[11 月 27 日涨停分析](https://api3.cls.cn/share/article/2546643?app=&os=andr&sv=842)、[11 月 27 日市场回顾](https://api3.cls.cn/share/article/2546497?os=CailianpressWeb&sv=831)、[12 月 4 日涨停分析](https://api3.cls.cn/share/article/2553070?app=&os=CailianpressWeb&sv=866)、[12 月 4 日 14 点快评](https://api3.cls.cn/share/article/2552979?app=&os=web&sv=877)。

## 本轮破解进度

- 新定案：1 个字段（CLS `market_degree`）。
- 碰撞新候选：0。
- 日常未验证路径：386 → 385；状态冲突：4（不变）。

## 验证与版本

应用 `apply_collision_adjudications.py` 后重生成主字典相关视图。完整离线验收通过：Python 语法 322 个文件、mypy 297 个文件、Black 303 个文件；AxData 摘要、数据访问、字典同步、canonical contract、registry 双重 parity 均通过；离线测试 1,853 passed、1 skipped、52 个 `real_network` 用例按默认策略排除、12 个子测试通过（577.85 秒）。`git diff --check` 通过。版本号升至 17.8.48；按任务约束只做本地提交，不推送远端。
