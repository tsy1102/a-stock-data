# 未知字段轮动第 44 轮：KPL 响应码与东财 Push2EX 空结果核验

## 本轮范围

- 使用当前保留边界 `2026-10-15` 之后的采集归档。今天是周日 `2026-11-29`，目标数据日为最近交易日 `2026-11-27`。
- 核验 KPL `market_sources` 响应信封中的 `errcode`，并对东财 Push2EX 跌停池做一次缓存绕过后的单元补采。
- 修复 Push2EX 跌停池/炸板池把传输失败、响应错误或截断数据折叠为空列表并缓存的问题；不改限流值，不建立跨源映射。

## 当日采集与东财复核

`docs/field_verification/20261127/meta.json` 显示项目采集自然日为 `2026-11-29`，目录目标数据日为 `2026-11-27`。当日 `market_sources` 全量采集未重跑：既有成功单元按同数据日幂等保留，仅 `market_sources.dragon_tiger_today` 在 06:09 更新；ZHB 最新文件日期仍为 `2026-11-27`。同目录的顶层 `run_datetime/end` 记录最近一次定向运行 10:29；这不改写 `market_sources` 自身 06:09 的采集时间。时间归属分别由逐单元证据记录。

Push2EX 跌停池 10:29 的首次定向调用命中过期策略缓存，不能证明当时真的发出网络请求。为避免将缓存误当联网核验，本轮在当前 PowerShell 进程内临时设置 `STOCK_NOCACHE=1`，仅运行 `push2ex.limit_down_pool` 一次。适配器取得 **HTTP 200、`rc=0`、`data.tc=0`、空 `pool`**，完整性检查通过，状态记为有效空响应；`as_of_date` 仍为空，因为端点未回显来源实际日期。单元元数据保存了返回码、声明/返回数量、页数和采集时间，但底层网络请求数未埋点，因此缓存绕过和实际 HTTP 响应来自本轮执行记录，不能从 `logical_call_count` 单独推出。

该响应没有 DNS 失败、HTTP 限流或本地 Push2 冷却证据，不能归因于 IP 封禁。公开二手复盘对 11 月 27 日跌停数有 0/1 的冲突记录（[Agu](https://agu-app.com/daily/2026-11-27)、[连板网](https://lianban.net/days/2026-11-27.html)）；这些来源既非东财接口契约，也不足以推翻本次官方接口的完整零数量响应。本轮不再对该数据日重复请求。

## 代码修复

- 跌停池和炸板池现在按 `data.tc` 顺序取完所有分页，验证各页总量一致、证券代码非空且不重复，并校验完整返回数量。
- 明确的 `rc=205` 无记录和 `rc=0/data.tc=0/pool=[]` 是有效空结果；HTTP/JSON/协议错误、缺字段、页数不足、重复代码、总数变化及限页未完成均记为失败。
- 失败快照不进入缓存；完整快照使用新缓存类别。采集器将失败记为 `failed`，不再把错误误报为 `empty`。
- 单元状态依据改为说明适配器验证过 HTTP/响应信封/总量，同时明确此层仍无法区分缓存命中和真实 wire request。

定向回归：`tests/data/test_data_limit_pool_reporting.py` 20 项通过；`tests/test_capture_field_probe.py` 114 项通过。完整离线验收在本轮结束前运行。

## 字段裁决：`市场源(market_sources)::errcode`

裁决身份为 `市场源(market_sources)::errcode`，精确路径限定为：

- `kpl_sentiment.__raw_response__.errcode`
- `kpl_up_down.__raw_response__.errcode`
- `kpl_broken_ratio.__raw_response__.errcode`

`stock_common/sc_kpl.py` 的 `_include_raw_response` 和三种解析器都以字符串 `"0"` 作为成功条件；缺失或非 `"0"` 会进入错误处理。保留期后 26 个顶层归档中，75 个完整目标响应有 74 个字符串 `"0"`、1 个缺少 `errcode`、0 个已观察非零值；存在值时嵌套原始值与扁平采集路径一致。另有 3 个包装对象无完整原始响应，不参与值比较。

结论仅将该路径登记为 **KPL 上游 JSON 响应信封错误码**，确认当前适配器使用方式；不推断未观察到的非零代码表、不作行情释义、日期推断或跨源映射。证据见[裁决证据](../adjudications/20261129_kpl_response_errcode_evidence.md)、[机器决定](../adjudications/20261129_kpl_response_errcode_decision.json)、[原始样本清单](20261129_kpl_errcode_manifest.csv)和[逐路径样本](20261129_kpl_errcode_samples.csv)。

日常待破解数 `503→502`，全部来源未验证数 `623→622`。注册表更新了该身份及生成视图。

## R44 后全历史碰撞与轮转结论

R44 后以 `collide.py --all` 重跑当前注册表，覆盖 2026-10-15 至 2026-11-27 的 29 个有效交易日、1,398 个字段和 1,851,984 条样本值。没有 L1、L1-C 或 L4 候选；86 条主动方法候选全部围绕已反复研究的 `ulist239.f63`，本次没有新的区分证据。另有 7 个可变 `market_sources` 路径被准确分流到来源血缘缺口：`big_order_300w_net`、`circulation_value`、`pe_next`、`pe_now`、`speed`、`total_value`、`value`。这 7 项是复合来源身份未细化导致无法进入独立锚对撞，不代表字段值恒定或已经有语义结论。恒定/空值低信息队列另有 118 项。

全历史输出见 [`20261129_collision_report.md`](../20261129/after_r44/20261129_collision_report.md) 和对应 JSON。下一轮应先按具体 `market_sources.<unit>` 核实这 7 项的接口来源和公开字段证据；`ulist239.f63` 暂不重复消耗轮次，除非出现新的辨别证据或新采集变化。
