# 未知字段轮转第 135 轮（2026-12-10）

## 本轮范围

按最新 `AGENTS.md` 重新确认工作区和项目状态。开始时工作区无未提交改动，本地 `master` 相对 `origin/master` 领先 13 个提交；本轮继续本地提交，不推送远端。没有运行采集、补采或真实行情请求；只审查保留期内既有 raw、代码、来源登记及公开文档。

先复核 2026-10-15 至 2026-12-08 的 KPL 历史来源标签与 `market_sources` 当前采集路径，再围绕可定位到新证据的未验证身份处理一批，不重复已无新证据的语义猜测。

## 裁决与来源路径修正

扫描 112 条未验证的 `开盘啦(kpl)` 旧身份后，9 条在保留 raw 中命中精确当前路径：

- `DTJS`、`SZJS`、`XDJS`、`bl`、`q_zrcs`、`qscln`、`circulation_value` 各自唯一对应一个当前 `market_sources` KPL 路径。七条对应字段已在 `市场源(market_sources)` 精确身份下验证；本轮只关闭复合采集标签造成的重复旧身份，不新增语义、独立源或 `mappings`。
- `list` 唯一落到 `MoodNumCount` 响应的对象容器；其子键各自登记，容器本身不作为业务指标。
- `time` 唯一落到 `stock_changes_8201[].time`。实现直接请求 Eastmoney Push2EX `getAllStockChanges`，不是 KPL 字段。同步把 `capture_catalog.py` 的该子接口提供方标为 `Eastmoney Push2EX / confirmed`；适配器生成的 `date` 仍明确不作为来源日期证据。

其余 103 条在保留期 raw 中无命中。仅凭缺席不能证明字段已下线，全部保持 `unverified`，等待新路径或接口证据。

完整裁决、字段逐项对应与来源资料边界见[身份和路径裁决](../adjudications/20261210_kpl_legacy_alias_path_resolution.md)。112 条字段的全量扫描见[扫描表](20261210_kpl_legacy_alias_scan.csv)；逐归档精确路径、阶段、类型和 raw/meta 哈希见[路径审计表](20261210_kpl_legacy_alias_path_audit.csv)。

## 样本与日期资格

扫描范围为 2026-10-15 至 2026-12-08 的 49 个日期目录，其中 32 个有 `raw_market_sources.json`，且都存在 `meta.json`、目录日与 `meta.data_date` 一致。30 份来源状态为 `ok`、数据阶段为 `closed`；另 2 份 `partial`，排除在路径唯一性与值对照之外。审计表同时保留采集阶段，采集在盘前、盘中或非交易日只用于响应结构核验。

七个业务键在合格 `MoodNumCount` 响应中 29/29 与同响应归一输出逐值相同；精选板块 `circulation_value` 与同记录 `raw_columns.col_10` 的 500/500 项逐值相同。这只证明当前采集映射和旧身份的唯一承接路径；KPL `MoodNumCount` 没有来源实际日期证据的批次不被用来推断数据日、建立行情样本或增加独立日期数。已验证语义仍以既有来源内裁决为准。

## 注册表与生成文档

- `开盘啦(kpl)` 9 条旧身份标为 `disproved / retired_legacy_path`，保留原状态快照和逐条证据。日常未验证路径由 316 减至 307；全 registry 的 `unverified` 由 436 减至 427，`disproved` 由 410 增至 419。
- 复核发现 `field_registry.json.meta.source_field_stats` 仍保留第 134 轮前的计数：该轮六条身份已从未验证转为退役，但 meta 未同步。差异精确对应 `color/status/turnover/value` 四条原 aggregate scope 和 `errcode/info` 两条原 single-source scope。本轮按 `source_fields` 重算 meta 并一并修正；九条新裁决后各统计与记录逐项一致。
- 字段注册表投影和 `field_dict.md`、`unknown_fields.md`、`source_repository_map.md`、`field_metadata_gaps.md`、`field_aggregate_review.md` 已重建。元数据缺口 137 条、历史来源路径 144 条保持独立统计。
- 根版本从 `17.9.5` 升至 `17.9.6`，更新 `CHANGELOG.md`。

## 验收

`.\scripts\run_offline_checks.ps1` 完整离线验收通过：

- Python 语法检查（336 个文件）、mypy（305 个源文件）、Black（317 个文件）均通过。
- AxData 新鲜度、数据访问边界（26 个生产脚本）、同步检查、canonical contract 和 Registry parity 均通过；数据访问与同步检查无 hard fail 或 warning。
- 离线测试：1,945 passed、1 skipped、52 deselected、12 subtests passed，用时 566.88 秒；无失败。
- 本轮最终 `git diff --check` 与证据文件 SHA-256 复核在提交前完成。
