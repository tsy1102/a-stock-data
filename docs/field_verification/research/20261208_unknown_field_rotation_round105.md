# 未知字段轮动第 105 轮：裁决市场源包装路径

复核日期：2026-12-08。未运行采集、补采、健康探测或行情接口请求。仅审计保留期 raw/meta、采集代码和注册表。

## 范围与样本资格

本轮核查 `市场源(market_sources)::source` 与 `::plates` 两个未验证身份。核对 `MIN_CAPTURE_DATE=2026-10-15` 后有 raw 与 meta 的 31 个目录；样本必须同时满足目录名等于 `meta.data_date`、实际 `capture_market_phase=closed`、市场源成功和来源数据相位为 `closed`。初步探索曾按来源数据相位筛选，误纳入盘中、盘前运行的归档；发现运行相位不符后撤回该筛选结果，最终只用 13 个盘后 raw 判定结构。其余 18 个目录只读取筛选所需 meta，不将其 raw 结构用于本轮裁决。10 个旧格式 meta 只记录聚合 `market_sources` 成功状态，3 个新格式 meta 另有 `plate_rotation_matrix` 单元级成功状态。逐样本相位、状态、路径类型与文件哈希见[路径清单](20261208_market_sources_path_inventory.csv)。本轮未将目录日期解释为来源 `as_of_date`。

## 代码与路径结论

`stock_common/sc_plate_rot.py::get_plate_rotation_matrix()` 把请求参数 `source` 作为 HTTP `from` 参数，并在适配器返回对象中原样写回 `plate_rotation_matrix.source`；它不是上游独立字段。适配器解析 HTML 后逐行组装 `out` 列表并返回为 `plate_rotation_matrix.plates`；这是对象容器，不是独立业务指标。13 个合格盘后 raw 中（排除 `__source_meta__`），这两个叶键均只出现在各自上述完整路径；`source` 均为标量 `kaipan`，`plates` 均为数组。

`from=kaipan` 只是请求模式，不能单独证明底层数据提供方。本轮不改变采集目录中的 `identity_status=unconfirmed`，不将开盘啦与开盘红合并；不处理 `plates` 容器内的子字段，也不处理 TDX-eltdx 的 `source`、财联社的 `plates`。

## 裁决和剩余目标

- `市场源(market_sources)::source`：`disproved / project_derived_capture_output`，理由是请求参数回显。
- `市场源(market_sources)::plates`：`disproved / collector_output_container`，理由是列表容器。
- 不删除 raw 或采集器输出，不创建跨源映射；同步更新注册表、未知字段视图与来源参考文档。
- 日常未知字段由 356 条降至 **354 条**。本轮没有新增业务语义定案；退出队列的是两个非业务候选。

## 验收

`scripts/registry_parity.py`、`scripts/verify_sync_check.py` 与 `scripts/run_offline_checks.ps1` 均通过；完整离线验收包含 1,858 passed、1 skipped、52 deselected、12 个 subtests passed。`git diff --check` 通过。验收未运行 `real_network` 测试或任何采集流程。
