# 未知字段轮动第 117 轮：核查 `开盘啦(kpl)::Date` 的接口范围

日期：2026-12-09；版本：17.8.94。

## 结论

`开盘啦(kpl)::Date` 继续保持 `unverified`，本轮不写入主字典释义、不添加映射，也不把它从破解队列移除。注册身份没有限定接口和父路径，现有证据同时表明：KPL 的某些历史接口把 `Date` 用作请求参数；另一未接入项目的新闻接口则在响应中返回嵌套的 `Date` 键。不能把前一种用法套到整个 KPL 来源，也不能将后一种语义直接赋给未限定的注册身份。

本轮不修改 `TDX(双命名源)::Date` 或其他来源的同名日期字段。

## 证据

- 对保留期内按日归档的 `raw_kpl.json` 与 `raw_market_sources.json` 做完整 JSON 结构扫描，共 64 份，状态为 `ok` 的 62 份、`partial` 的 2 份；目录名与 `meta.data_date` 全部一致。响应树中没有精确对象键 `Date`，也没有值为字符串 `Date` 的节点。逐份 raw/meta SHA-256、来源状态、采集阶段和路径命中结果见[审计表](20261209_kpl_date_response_path_audit.csv)。扫描只回答路径是否出现，不比较字段值、不推断来源实际数据日，也不构成日期敏感碰撞。保留边界前的备份目录未纳入。
- 项目当前采集器的 KPL `get_kpl_plate_strength()` 历史模式（`Type=5`）把 `Date` 放入请求参数，并读取响应 `Day`。[`capture_field_probe.py`](../../../scripts/capture_field_probe.py) 只将请求日、响应 `Day` 及其日期校验写入 `__source_meta__`；该历史接口标为 `collision_eligible: false`。[对应测试](../../../tests/data/test_data_kpl.py) 验证请求参数 `Date`、响应 `Day`，并拒绝日期不匹配的响应。该实现只能说明此接口的 `Date` 是请求参数，不能代表其他 KPL 接口。
- LowellLee 的 [KPL 私有接口文档](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.md#L907-L914) 将 `MorningBiddingList` 历史请求 URL 中的 `Date` 用作查询参数，并说明响应字段与实时接口相同。该仓库同一文档的 [GetTopList 新闻响应示例](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.md#L2170-L2189) 则包含 `List[].Date` 和 `List[].Detail[].Date` 两条响应路径。此文档是第三方维护的私有接口记录，检索日期为 2026-12-09，不视作官方字段契约。
- 当前项目代码与采集清单没有 `GetTopList` 接口调用；因此新闻接口中的两个 `Date` 路径没有本项目 raw 样本可验证。外部文档提供的是进一步定位路径的线索，不足以单独确认字段业务含义或日期口径。

## 处理与后续

- `Date` 仍在日常未知字段队列，计数保持 332；本轮新增的是接口范围证据，不是字段定案。
- 不把 12 月 9 日盘前采集当作数值碰撞证据。此次结论来自本地适配器/测试、响应结构审计和静态接口文档；盘前 KPL `Type=5` 样本自身也被采集器标为不参与字段碰撞。
- 下一步要继续核实，须先把候选绑定到确切接口和完整父路径，再取得对应接口的合格响应。至少应区分新闻列表的 `List[].Date` 与新闻详情的 `List[].Detail[].Date`，核查它们各自表示的业务日期；不能仅凭同名键将它们合并。
- 未发起新的采集、补采、接口探测或缓存刷新；未修改字段注册表、采集代码或来源路由。

## 验证

- `scripts/run_offline_checks.ps1`：通过，退出码 0；Python 语法（322 个文件）、mypy（297 个源文件）、Black（303 个文件）、AxData 摘要、数据访问边界、字典同步、canonical contract 和 registry parity 均通过。
- 离线测试：`1860 passed, 1 skipped, 52 deselected, 12 subtests passed`，耗时 586.24 秒；按项目规则排除 `real_network`。
- `git diff --check`：通过。
