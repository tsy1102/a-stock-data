# 未知字段轮转第 187 轮：东财 Push2EX `limit_fund` 来源内复核

日期：2026-12-14

目标：清理 `东财-push2ex::limit_fund` 的过期跨提供方证据，并核实字段语义与单位。

结果：重建本字段来源内定案依据；未增加字段映射；修正 Push2EX 采集状态说明。

## 结论

`limit_fund` 是东财 Push2EX 涨停股池记录中的封单金额，原始单位为元。东财客户端字段指南将“封单额”解释为涨跌停股票买一价或卖一价对应的未成交委托金额。2026-11-26 的 65 条 Push2EX 涨停记录与同日公开收盘表按证券代码及“元转万元、保留两位小数”逐条吻合，65/65。这个结论适用于该接口路径及已验证的收盘样本，不延伸到盘中刷新算法。

字段语义、逐股数值与限制见[来源内证据](../adjudications/20261214_push2ex_limit_fund_semantics_evidence.md)、[结构化证据撤回记录](../adjudications/20261214_push2ex_limit_fund_evidence_withdrawal.json)、[E3 实证决定](../adjudications/20261214_push2ex_limit_fund_empirical_semantics.json)及[逐条公开值对照](../adjudications/public_web/20261214_push2ex_limit_fund_samples.csv)。

## 证据路径

1. 项目适配器 `_parse_limit_pool()` 将 Push2EX 响应键 `fund` 映射为 `limit_fund`；`_fetch_limit_up_pool_snapshot()` 请求 `getTopicZTPool`，校验响应对象、返回代码、`data.pool`、`data.tc` 和分页完整性。来源路径登记为 `push2ex.limit_up_pool`。
2. [东方财富客户端字段指南](https://caifuhao.eastmoney.com/news/20250317112600821419080)明示“封单额”的含义。它是产品字段说明，不是该 API 的完整 schema。
3. [2026-11-26 公开收盘表](https://finance.eastmoney.com/a/202611263940655093.html)于当日收盘后发布，标注来源为证券时报网/数据宝。65 条补采记录逐代码命中，`limit_fund / 10000` 按页面显示精度四舍五入至 0.01 万元后与“封单资金（万元）”一致。最大舍入边界差为 0.005 万元。逐条原值、公开值及差值均保存在 CSV 中。
4. 公开表不被当作东财 API schema，也不把显示到 0.01 万股的封单量用来反算接口金额；该精度不足。没有拿 KPL/KPH 或任何其他提供方做碰撞。

证据说明文件去除行尾空格后 SHA-256 为 `72dd7eafafdf1c431c710e64e8fa0b26cc1d101045efbc913d206d8b7022963b`；撤回决定、E3 决定及活动注册表均引用这一哈希。

## 补采时点及历史空观测

原 2026-11-26 目录记录在北京时间 16:43:57 收盘后取得空列表，单元状态为 `empty`、错误数为 0。原 raw SHA-256 为 `AA2E1D94425EBC62536A329AB26F5FC6916EC54263ACC11E5C442473D86801CF`。来源级 `ok` 不能覆盖单元级 `empty`。原归档没有保存 HTTP 响应信封、声明条数或网络请求计数，因而不能确定上游当时确实返回零条、数据尚未刷新，或旧采集链路未保留足够诊断；本轮不把可能性写成已证实根因。

在北京时间 2026-12-14 01:57:29（非盘中时段）仅对 `20261126` 的 `push2ex.limit_up_pool` 做了一次定向历史补采，没有运行全量采集或再次尝试。接口声明 65 条、返回 65 条、单页完整；补采 raw SHA-256 为 `C8EE71A29184202A6C1325A1A5E5AB6B1E58C4F9473F46B01C3CEE13110869B8`。公开表的同日代码与金额命中，因此来源实际数据日记为 `20261126`。本地元数据哈希由补采前 `3C0CB251534BC38EFE501965F39CB6107C477C6AC6B09A46E10FFEA51D093425` 更新为 `6602963AE906DD1C04EE8400B1E594C5D021315266A1DC94FF66D4761A9F434F`；随后将本次已校验适配器的 `status_basis` 更正为准确说明，元数据哈希成为 `0786D0BB5A34CE7D0F1420E3E7CA033B2D450198CEF6ACA32C6583A4CA4F0827`。

历史空结果仍作为空观测保留。后续采集状态说明已修正：Push2EX 涨停、跌停和炸板池均说明其响应信封及声明条数由适配器校验；网络缓存层是否实际发出 wire request 仍不由该证据层保证。没有因这次历史空值放宽限流，也没有发起盘中补采。

## 注册表与队列

- 旧裁决 `20261020-push2ex-limit-fund-kpl-seal-amount` 仅依赖 Eastmoney 与 KPL 跨提供方数值碰撞；按当前血缘/碰撞规则撤回其活动证据资格，历史记录保留。
- 依据来源路径、客户端定义和收盘逐值证据，重新验证 `canonical=seal_amount`，单位为元；未添加 KPL/KPH 映射，未作接口替代或停采判断。
- 本字段在本轮开始前已不属于未知队列；本轮是修正旧证据来源后重新确认，不计作新增破解字段。
- 日常未知字段数仍为 **347**，完整注册表未知字段数仍为 **467**。

## 本轮改动与验证

- 注册表生成视图已通过 `registry_parity.py` 的 native、projection 和 field-matrix parity。
- 更正 `scripts/capture_unit_evidence.py` 中 Push2EX 涨停池的 `status_basis`，并在 `tests/test_capture_field_probe.py` 加入覆盖；历史空样本的根因保持未定。
- 完整验收首跑暴露 11 条目标暂缓测试因 CLS `int/list` 保存的完整注册表哈希过期而失败。核实其字段记录未变后，仅刷新这两条证据引用哈希并补充第 187 轮原因，字段仍为 `unverified/deferred`。
- 首跑另有一条 CLS 样本审计测试把目录级 `run_datetime` 当成 `market_sources` 的来源采集时间；本轮 Push2EX 定向补采合法更新了目录级元数据，但没有改动 CLS raw 或其来源级元数据。修正测试为核验来源级时间，同时要求目录级时间变化必须有 `selected_units` 补采记录；不放宽来源日期或样本资格。
- 修复后相关定向回归通过：19 passed；`git diff --check` 通过。
- 完整离线验收通过：Python 语法 337 文件，mypy 306 文件，Black 318 文件（0 项需格式化）；AxData 摘要、数据访问边界、字典同步、canonical contract、registry 双重 parity 全部通过；离线测试 1,990 passed、1 skipped、52 deselected、12 subtests passed（803.96 秒）。未运行真实联网测试。
- 本轮版本号：`17.9.58`。本轮完成后仅本地提交，不推送远端。
