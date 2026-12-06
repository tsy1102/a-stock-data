# 第 66 轮未知字段轮动：W8 资金流比例公式

**日期：** 2026-12-06
**目标来源：** `开盘啦(kpl_w8)`
**证据范围：** 保留的 2026-11-20、2026-12-04 两份 W8 原始响应

## 结论

本轮定案 2 个来源内公式字段：

| 字段 | 公式 | 样本命中 |
|:--|:--|--:|
| `sell_flow_ratio`（[18]） | `-main_sell[12] / actual_float_mv[10] × 100`，按两位小数 ROUND_HALF_UP | 50/50 |
| `net_flow_ratio`（[19]） | `main_net[13] / actual_float_mv[10] × 100`，按两位小数 ROUND_HALF_UP | 50/50 |

50 行样本覆盖 27 只股票，23 只在两个样本日重复出现；两条公式均无反例。`main_net[13] = main_buy[11] + main_sell[12]` 也在 50/50 行成立。以成交额、流通市值或总市值替代分母均不能复现这两列，支持分母位置 `[10]` 的判别。

该裁决只确认比例公式与数组位置关系。`actual_float_mv[10]` 的字段经济含义、单位和日期契约仍未确认；W8 没有公开的逐键官方 schema。开盘啦公开文章中的“大单净额”介绍仅作背景，不能单独证明公式或字段释义。该结果不建立跨来源映射，也不改变 W8 的研究来源生命周期。

证据文件：

- [裁决记录](../adjudications/20261206_kpl_w8_flow_ratio_formulas.md)
- [裁决机器记录](../adjudications/20261206_kpl_w8_flow_ratio_formulas.json)
- [逐行公式审计表](20261206_kpl_w8_flow_ratio_formula_samples.csv)
- 样本 SHA-256：2026-11-20 `ca695dab9f69bb906e384b895a3143267e318d1f65aee0721ffc072f2f6bf625`；2026-12-04 `b4e568cba404dd1ac515c84a586606e22b942af59f46bd6520f1d2a5c43250e5`

使用注册表裁决工具应用两条 `verify_empirical_source_semantics` 决定并重生成视图。W8 未验证字段从 21 降到 19；全项目日常未验证路径从 388 降到 386，状态冲突仍为 4。已 verified 但尚未满足碰撞锚元数据条件的 137 条记录不计入本轮未知数，也未被重新纳入破解目标。

## 东财冷却规则复核

用户指出 Push2Delay 的多个接口过去可以正常工作，要求重新判断冷却是否过严。检查 `stock_common/sc_network.py`、限流回归测试和 12 月 6 日接口实测记录后，维持现状：

- 主 Push2 / Push2His、Push2Delay、Push2EX 使用独立本地风险组；同一风险组内的 URL 路径共享冷却。所有东财主机另受全局速率限制。
- 无 HTTP 状态的远端断连触发当前主机组 5 分钟短暂停；明确 HTTP 429 遵从 `Retry-After`，并按同一主机组重复信号退避；连续 403 的保护也按主机组隔离。
- Push2Delay 等路线历史上曾成功，但冷却自然到期后首个真实请求仍再次断连。没有“冷却尚未到期时同主机兄弟路径成功”的可比证据，因此不能证明拆到 URL 级会提升成功率。
- 本轮没有 403/429，也没有追加东财请求；`RemoteDisconnected` 不足以断定 IP 封禁。完整依据见[东财冷却复核](20261206_eastmoney_cooldown_review.md)。

公开资料交叉核查：东方财富[法律声明](https://about.eastmoney.com/home/legal)要求避免对网站系统和网络造成“不合理或不成比例”的高负载，但没有给出匿名行情接口的具体数值配额。AKShare 当前[东财限流 FAQ](https://github.com/akfamily/akshare/blob/main/docs/faq.md#faq-eastmoney-ratelimit)是第三方运行经验，称 Push2 行情、K 线、板块与资金流可能触发 IP 级暂时拒绝，重复请求会延长恢复时间；数据中心与 F10 使用其他服务器。该说明支持保守暂停和禁止快速重试，但没有公开区分 Push2、Push2Delay、Push2EX 的远端封禁边界，不能据此推断本项目的本地风险组就是东财的实际封禁分组。

## TDX 参考采集漏项与修复

12 月 6 日运行自然日为周日，交易日历对应目标数据日 2026-12-04；业务来源实际日期仍以各自响应为准。ZHB 已在 08:07 取得 12-04 文件并覆盖 20 只样本。随后审查参考仓库采样发现，`stock_kline_minute_tdx` 非 `fixed_qfq` 请求错误带入 `anchor_date`，AxData 在本地参数校验阶段抛出 `SourceRequestValidationError`，`requests_added=0`。采样器把三次同接口参数错误累计为 TDX 整源故障，造成后续 34 条接口记录为 `blocked_source`。

修复内容：

1. 所有 `stock_kline_*_tdx` 接口仅在 `adjust=fixed_qfq` 时发送 `anchor_date`，判断使用 schema 中 `adjust` 默认值，不依赖参数排列顺序。
2. `SourceRequestValidationError` 与 `SourceAdapterError` 按来源加接口计数；同接口连续三次失败只停止该接口。成功响应清零对应接口失败计数。
3. 明确 HTTP 403/429 与本地冷却仍保留来源级保护；其他持续来源故障达到阈值仍停源。东财仍遵守已有主机风险组与限流逻辑。

按原 20 只股票池对 2026-12-04 TDX AxData 参考接口续采，没有重跑正式业务采集，也没有请求东财。结果：61 条接口 `collected`，12 条 `partial`，17 条股票池不适用，1 条流式接口不支持，0 条仍因 `blocked_source` 停止。`stock_kline_minute_tdx` 已恢复采样。12 条部分结果中，11 条未覆盖北交所样本 `920118`、`920508`，另有 `stock_score_summary_tdx` 未覆盖 `600309`；4 条概念接口还记录了 2 个缺失 `concept_code` 的依赖参数。它们属于接口/样本覆盖限制，不再扩大为全 TDX 熔断。

参考采样为研究材料，不作为正式碰撞输入或字段日期证明。摘要报告的 1,057 次项目网关调用不包含 TDX 适配器内部 TCP 请求，不能拿该数值代表 TDX 的线缆访问数。

## 验证与剩余工作

- `tests/test_reference_repository_capture.py`：20 项通过。
- `scripts/run_offline_checks.ps1`：通过；全离线套件 1,853 passed、1 skipped、52 个 `real_network` 用例按默认策略排除、12 个子测试通过。语法、mypy、Black、AxData 摘要、数据访问、字典同步、canonical contract 与 registry parity 均通过。
- 当前主字典日常未验证路径 386，状态冲突 4；W8 仍有 19 条未验证。下一轮优先轮动有可用原始样本且能从同源官方/上游契约直接检验的路径，避免只因参考仓库有字段名就跨源定案。
