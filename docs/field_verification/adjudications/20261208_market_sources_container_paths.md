# market_sources 两条输出路径裁决

裁决日期：2026-12-08。范围仅为 `市场源(market_sources)::source` 和 `市场源(market_sources)::plates`；本记录不处理其他来源的同名键。

## 结论

- `market_sources::source` → `disproved / project_derived_capture_output`。精确输出路径是 `plate_rotation_matrix.source`。`get_plate_rotation_matrix(source=...)` 把调用参数 `source` 原样写入返回对象；HTTP 请求将同一参数作为 `from` 发送。因此这是项目生成的模式标签，不是上游独立字段。13 个合格盘后样本均为字符串 `kaipan`。
- `market_sources::plates` → `disproved / collector_output_container`。精确输出路径是 `plate_rotation_matrix.plates`，由适配器把解析出的板块行组装为列表；该路径是记录容器，不是独立业务指标。13 个合格盘后样本均为数组。容器中的 `rank`、`cells` 及其子键不在本裁决范围内。

两条结论只排除这两个精确注册身份，不删除或改写 raw，不移除采集器输出，也不改变 TDX-eltdx 的 `source`、财联社的 `plates` 或其他来源的同名路径。`from=kaipan` 是请求模式标记；本裁决不据此确认底层数据提供方，也不把开盘啦与开盘红合并。

## 证据边界

按 [`scripts/capture_retention.py`](../../../scripts/capture_retention.py) 的 `MIN_CAPTURE_DATE=2026-10-15`，核对 31 个同时有 `raw_market_sources.json` 和 `meta.json` 的保留期目录及元数据。所有目录名均与 `meta.data_date` 一致。合格样本必须同时满足：实际 `capture_market_phase=closed`、`market_sources` 状态成功、来源数据相位为 `closed`。因此只有 13 个 raw 文件进入结构判断：

`20261015, 20261019, 20261020, 20261028, 20261029, 20261102, 20261103, 20261104, 20261105, 20261110, 20261124, 20261130, 20261202`。

其余 18 个目录因盘前、盘中、非交易日运行或来源状态为 partial 而排除。初步探索曾按来源数据相位筛选，发现其中包含盘中、盘前运行；该范围已撤回。最终结构裁决只依赖上述 13 个盘后 raw，清单对其余目录仅保留筛选所需的 meta 状态与文件标识，不将它们的 raw 结构用于决定。13 个样本中，10 个旧版 `meta.json` 只记录聚合 `market_sources` 成功状态，另 3 个新版记录含 `market_sources.plate_rotation_matrix` 单元级成功状态；该元数据范围差异在清单中逐条标出。逐目录状态、采集相位、合格样本的路径类型及 raw/meta SHA-256 见[结构审计清单](../research/20261208_market_sources_path_inventory.csv)。审计仅核对 JSON 结构与代码血缘，不比较行情数值、不推断来源实际数据日，也不把目录日期当作 `plate_rotation_matrix` 的 `as_of_date`。

在 13 个合格盘后 raw 中（排除 `__source_meta__` 元数据树），键名 `source` 和 `plates` 均只出现于上述两个完整路径；`plate_rotation_matrix.source` 为标量且值均为 `kaipan`，`plate_rotation_matrix.plates` 为数组。

## 代码路径

- [`stock_common/sc_plate_rot.py`](../../../stock_common/sc_plate_rot.py)：`get_plate_rotation_matrix()` 向 `https://v.duanxianxia.com/api/getPlateRotatData` 发送 `from=source`；它从响应 HTML 解析日期和板块行，并返回 `{dates, source, plates}`，其中 `source` 是传入参数，`plates` 是本地构造的列表。
- [`scripts/capture_catalog.py`](../../../scripts/capture_catalog.py)：登记 `market_sources.plate_rotation_matrix`，当前 `identity_status=unconfirmed`。本裁决不改变来源身份状态。
- [`scripts/audit_field_completeness.py`](../../../scripts/audit_field_completeness.py)：聚合器从输出对象键名提取候选；路径级审计补足了叶键注册缺少容器上下文的问题。
- [`scripts/capture_field_probe.py`](../../../scripts/capture_field_probe.py)：记录该采集输出路径。

## 注册表变更

将两个精确记录设为 `disproved`，分别使用 `project_derived_capture_output` 和 `collector_output_container`，并保存旧状态快照、结构化清单与代码证据。其他来源、其他完整路径和容器子字段保持原状态。完成投影重建后，日常未知字段由 356 条降至 354 条；该变化是排除两个非业务候选，不代表新增两个业务语义定案。
