# 未知字段轮动第 80 轮：W8 窄语义定案、最新采集复核与东财冷却审查

复核日期：2026-12-07。运行自然日为 12 月 7 日（北京时间）；盘前目标数据日为上一个已完成交易日 12 月 4 日。目录日、运行时刻和来源实际日期分开核验；参考仓库样本仅作接口研究，不作为碰撞语义证据。

## 本轮定案

- 对 `开盘啦(kpl_w8)::limit_pattern_text` 完成来源内窄范围定案：字段表示涨停板阶段/梯队的文本标签；当前仅观察到 `首板`。保留两份 W8 样本，合计 50 个股票-请求日观察、27 个股票代码；49 个空值不算反例，唯一非空值与开盘啦官网使用的“首板/连板”“一板/二板/三板”梯队术语一致。
- W8 `[23]` 到名称的索引映射来自第三方 `kaipanla-data-parser` 文档，不是官方 API schema。故不推断完整枚举、N 日统计窗口、非连续涨停统计或计算公式，也不建立任何跨提供方映射。
- 注册表经 `apply_collision_adjudications.py` 预览并显式应用，生成主字典与视图。全库日常 `unverified` 路径从 380 减至 379；`conflict` 仍为 4。映射数未增加。
- 证据与结构化决定：[语义证据](../adjudications/20261207_kpl_w8_limit_pattern_text_evidence.md)、[决定 JSON](../adjudications/20261207_kpl_w8_limit_pattern_text.json)、[同步后的主字典](../../field_dict.md)、[未知字段队列](../../unknown_fields.md)。

## 最新采集与东财冷却复核

- 08:41 的完整参考仓库采集：目标数据日 2026-12-04；AxData 257 个接口，项目网关调用 1,133 次；125 collected、13 partial、2 failed、3 blocked_interface、3 blocked_missing_parameters、8 blocked_source、102 not_applicable、1 unsupported_stream。efinance 18 条路线中 12 sampled、3 partial、3 provider_cooldown。该研究层状态不等于生产 raw 状态或字段日期资格。
- 08:41 对 Push2Delay `/stock/get` 和 Push2His 分别真实发出首请求，两者都 `RemoteDisconnected`；各自其余 19 股请求前被本地冷却跳过，没有 HTTP 403/429。Push2EX 的 0/57 是独立分页响应缺口。
- 09:13 对 `push2, em_fund_flow, em_kline_f61, clist, push2ex` 进行一次受限单源补采。Push2Delay 与 Push2His 自然等待后各真实请求一次，仍断连；其余同组样本是本地跳过。Push2EX 仍为 0/57。今天不再补采同一来源/数据日。
- 5 分钟无状态断连保护没有过长的证据：距离首轮约 32 分钟后再次请求仍失败。主 Push2 与 Push2His 共用 0.25 RPS 风险组，确实使 efinance 主 Push2 路由本轮被本地跳过，但没有同一活跃窗口内兄弟主机成功的记录。第三方 AKShare 说明其 Push2 实时/历史/板块/资金流接口存在共享 IP 风险，建议首次等待约 5 分钟；这不是东财官方承诺。保留现状，不缩短、不绕过、不继续重复请求。Push2Delay（1.0 RPS）、Push2EX（0.6 RPS）和其他东财主机继续分组运行，并受全局间隔控制。
- 修正了 `RemoteDisconnected` 被业务日志统一称为“上游风控冷却”的误导措辞；现在按无状态断连、HTTP 429、连续 403 分别记录证据类别。该修改不改变路由、时长、限流或重试策略。详见[东财冷却审查](20261207_eastmoney_cooldown_scope_review.md)。

## 本轮碰撞与历史复核

在字段注册表更新后重新运行 7 日窗口和全保留期窗口：

| 窗口 | 交易日 | 字段/样本值 | 来源覆盖 | 主攻目标 | L1 / L1-C / L4 | 诊断 | 结构状态 |
|:--|--:|--:|--:|--:|--:|--:|:--|
| 最近 7 日 | 7 | 1,216 / 564,778 | 32 个来源 | 0 | 0 / 0 / 0 | 198 | complete |
| 全保留期 | 34 | 1,356 / 2,185,941 | 32 个来源 | 0 | 0 / 0 / 0 | 667 | complete |

两份报告的候选审阅状态均为 `no_candidates`，结构完整性为 `complete`。零主攻目标表示当前合格历史窗口没有可比较的未验证对，不代表 379 条未验证字段已经破解。7 日与全历史详细 Markdown 报告分别见[7 日报告](../20261207/round80/20261207_collision_report.md)和[全保留期报告](../20261207/all_round80/20261207_collision_report.md)；机器 JSON 按项目忽略规则保留本地，不提交。

Round 79 曾建议继续查 TDX-eltdx 财务字段；核对当前 registry 后纠正该方向：相关 TDX 字段已有来源内裁决，不能再作为未知目标重复破解。下一轮按来源逐条筛选仍未验证且具有官方页面/历史信息值的字段，优先寻找能补足具体语义证据的 KPL W8 字段；低信息路径继续等待有效变化。

## 变更与验证

- 修改业务错误日志文案并增加一条防误导回归测试；更新 KPL W8 字段释义、冷却证据记录与版本记录。
- 按仓库规约运行完整离线验收、检查 registry parity 和 `git diff --check`；结果写入本轮提交说明。
- 本轮只本地提交，遵从目标规约不推送远端。
