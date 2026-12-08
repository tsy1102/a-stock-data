# 未知字段轮动第 116 轮：退役过期的 `market_sources::zt_time` 路径

日期：2026-12-08；版本：17.8.93。

## 结论

将 `市场源(market_sources)::zt_time` 从日常破解队列中退役，状态标记为 `disproved / retired_legacy_path`。这只否定该旧来源路径当前仍是 `market_sources` 运行字段的身份，不解释或转移字段语义，也不建立 KPL、KPH 或其他来源映射。

## 路径与证据

- 对保留起点 `2026-10-15` 至最新归档 `2026-12-04` 的 31 份 `raw_market_sources.json` 递归扫描完整 JSON 树。31 个目录的 `meta.data_date` 均与目录名一致；raw/meta 哈希与既有同批来源路径审计逐项匹配。29 份 `market_sources` 状态为 `ok`，2 份为 `partial`；31 份已审计阶段均为 `closed`。
- 31 份完整对象树中均未出现键名 `zt_time`，根级精确路径出现次数为 0，整树出现次数也为 0。逐份日期、状态和哈希见[路径审计 CSV](20261208_market_sources_zt_time_identity_audit.csv)。
- 当前 [`capture_catalog.py`](../../../scripts/capture_catalog.py) 中 `market_sources` 子接口没有输出根级 `zt_time`。KPL 涨停明细由单独的 `kpl_limit_up_detail` 采集单元输出；[`sc_kpl.py`](../../../stock_common/sc_kpl.py) 将该接口的 `row[4]` 解析为 `zt_time`，并由来源映射与测试登记在精确身份 `开盘啦(kpl_limit_up_detail)::zt_time`。该身份保持原状态，不用来证明旧 `market_sources` 路径的语义。
- 2026-10-14 旧报告中出现的样本均早于当前保留边界，未用于本轮结构扫描、碰撞或字段语义结论。来源实际数据日未确认；本轮只审查采集输出路径，不做数值碰撞或日期推断。

## 修改范围

- 仅退役 `市场源(market_sources)::zt_time` 这一精确旧路径，保留其原始状态快照与历史来源记录。
- 不修改 `开盘啦(kpl_limit_up_detail)::zt_time`，不修改采集路由、字段语义、日期策略或缓存，不添加跨源 `mappings`。
- 日常待破解字段由 333 条降至 332 条；全注册表字段路径数不变。
- 本轮只使用本地历史文件，没有运行采集、补采、健康探测、接口请求或缓存刷新；不使用盘中样本。

## 验证

- `scripts/run_offline_checks.ps1`：通过，退出码 0；语法、mypy、black、AxData 摘要、数据访问边界、同步检查、规范契约及 registry parity 均通过。
- 离线测试：`1860 passed, 1 skipped, 52 deselected, 12 subtests passed`，耗时 593.73 秒；按项目规则排除 `real_network`。
- `gen_field_dict.py --check`、`gen_field_matrix.py --check`、`registry_parity.py` 和 `git diff --check` 均通过。
