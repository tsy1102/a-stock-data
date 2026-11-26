# 上证 e 互动提问者、问题与回复文本路径定案

## 裁决范围

仅确认 `沪深交易所::sse_e_interaction[].asker`、`question`、`answer` 三个精确运行路径。它们此前出现在保留期采集 raw 中，但尚未登记为逐源字段。此裁决只确认上证 e 互动页面中的显示角色，不建立跨源映射、不推断来源日期，也不把平台承载的上市公司回复说成上交所自己的意见。

本轮碰撞输入为 [`20261127_collision_report.json`](../20261127/crack_round08/20261127_collision_report.json)，SHA-256 `d0b4aa5444e83810623bc79591b43fc47bd0b86250d42760dcd09da18101fba7`；`report_completeness.status=complete`，`candidate_triage.targets` 将 `asker`、`question`、`answer`、`question_time` 列为尚未映射的精确运行路径。

## 官方来源与项目路径

- 上交所官方[上证 e 互动使用手册](https://sns.sseinfo.com/resources/files/help.pdf)说明平台提供投资者提问、上市公司回复等互动功能；上交所[规范运作指引](https://www.sse.com.cn/lawandrules/sselawsrules2025/stocks/mainipo/c/c_20260424_10816605.shtml)要求上市公司关注平台咨询并及时回复。
- 项目适配器 [`stock_common/sc_datasource/_sse_e_interaction.py`](../../../stock_common/sc_datasource/_sse_e_interaction.py) 固定访问官方 `sns.sseinfo.com`。`_sse_parse_feed()` 将问题块与 `m_qa` 回复块分开解析：`asker` 取问题区用户链接的 `title`，`question` 取问题区 `m_feed_txt`，`answer` 取回复区 `m_feed_txt`。该结构与 raw 中的 `sse_e_interaction[].<field>` 是一一对应的运行路径。
- 本轮在 Chrome 打开并确认了两条官方详情页的最终 URL、页面标题“上证e互动”和页面内容，核验时间为 **2026-11-27 03:50–03:54（Asia/Shanghai）**：
  - [条目 1803865（茶花股份，603615）](https://sns.sseinfo.com/qadetail.do?weiboId=1803865)：页面的提问者显示名、问题文本和公司回复文本均与同数据日 raw 对应条目一致；页面展示的问题时间为 2026-11-04 13:09，回答时间显示为“昨天 16:40”，与 raw 标准化后的 2026-11-26 16:40 一致。
  - [条目 1813230（汇宇制药，688553）](https://sns.sseinfo.com/qadetail.do?weiboId=1813230)：提问者显示名、问题文本和公司回复文本均与 raw 对应条目一致；回答时间显示为“昨天 16:40”，与 raw 的 2026-11-26 16:40 一致。

因此只定案 `asker` 为“上证 e 互动条目中提问者的页面显示名”，`question` 为“投资者在该条目提交的问题文本”，`answer` 为“该条目中上市公司的回复文本”。`asker` 的页面值可能是匿名账号名，不代表已验证的真实身份；`answer` 是上市公司发布在平台的回复，不是交易所意见。

## 保留的反例与待核项

条目 1813230 的时间字段不一致：官方页面在核验时显示“昨天 11:27”，按页面访问日换算为 2026-11-26 11:27；同一条保留 raw 的 `question_time` 为 2026-11-26 11:47，相差 20 分钟。采集器记录该批于 2026-11-26 16:47:52 开始采集。当前不能判断是页面显示发生变化、官方页面时间语义不同，还是解析/样本环节有误，因此不登记或定案 `question_time`，也不把两条样本的时间标签一致当成全量验证。已验证的 `answer_time` 保持原定义和状态。

## 保留期样本审计

[`research/20261127_sse_e_interaction_fields_audit.json`](../research/20261127_sse_e_interaction_fields_audit.json) 审计了保留起点 2026-10-15 至最新目录 2026-11-26 的 25 份 `raw_sse_e_interaction.json`：共 252 条行观测、242 个不同条目 ID；`asker`、`question`、`question_time`、`answer`、`answer_time` 均在 252/252 条行中非空。行观测含跨日重复条目，不能视作 252 个独立样本。审计保留样本 ID、时间、文本 SHA-256 和输入 raw 哈希，不复制整段问答文本。审计文件规范 LF SHA-256：`008b0eee31ab61cc69f15b11570ae67edd1135e8141ff10dfe8a02944bca80bd`。
