# 市场源旧 KPL 相关路径身份退役

日期：2026-12-09。仅退役 `市场源(market_sources)::max_seal`、`::seal_amount` 和 `::turnover_real`，不对任何数值口径、单位、数据日期或跨源关系作裁决。

- 本地扫描从保留起点 2026-10-15 至 2026-12-08 的 32 棵完整 `raw_market_sources.json` 对象树，递归进入对象和数组。三个键各自在根级及完整树均出现 0 次。32 个目录均与 `meta.data_date` 相符，已审计阶段均为 `closed`（30 份 `ok`、2 份 `partial`，保留部分成功文件仅用于路径佐证）。其中 31 对 raw/meta SHA-256 与[第 116 轮证据](../research/20261208_market_sources_zt_time_identity_audit.csv)匹配；新增目录直接使用当前元数据。见[逐份路径与哈希 CSV](../research/20261209_round124_market_source_paths.csv)。
- 生产采集调用在 [capture_field_probe.py:2134](../../../scripts/capture_field_probe.py#L2134) 显式关闭 `include_kpl_detail`；同一文件 [:925–929](../../../scripts/capture_field_probe.py#L925) 的兼容分支只会把可选采集结果写入 `kpl_limit_up_detail` 容器，而不是写出上述根级键。独立的 `kpl` 采集仍由 [:1616](../../../scripts/capture_field_probe.py#L1616) 调度，采集器将字段保存在按股票分组的 `stocks` 内。
- [sc_kpl.py:368–375](../../../stock_common/sc_kpl.py#L368) 的解析器仍保留同名字段，归属于已有的独立 `开盘啦(kpl_limit_up_detail)` 身份，[来源裁决](20261118_kpl_source_identity_correction.md)及既有测试不变。这不是别名；不迁移解释或映射，尤其不改变 W8 收盘封单金额结论。
- 每个退役条目的历史状态和证据保存在 `superseded_status_evidence`。未调用接口、刷新缓存、读取保留期外 raw 或改写采集数据。
