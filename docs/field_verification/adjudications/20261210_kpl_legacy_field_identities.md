# KPL 旧 `code` 与 `vol_ratio` 身份退役（2026-12-10）

## 裁决

将旧身份 `开盘啦(kpl)::code` 与 `开盘啦(kpl)::vol_ratio` 标为 `disproved / retired_legacy_path`，移出默认破解队列。两条都是挂在复合 `market_sources` 容器上的未限定历史标签，不能唯一对应各自的完整接口路径。本裁决只退役旧身份，不否定任何具体响应值或字段释义，不建立别名、字段映射或跨来源关系；KPL 明细、精选板块和 W8 路径均独立保留。

## 来源身份复核

- [`source_lineage.json`](../source_lineage.json) 中，历史来源名 `开盘啦(kpl)` 的运行别名是 `market_sources`，说明它不是专用 KPL 接口身份。当前 `DailyLimitPerformance` 的精确来源是 `开盘啦(kpl_limit_up_detail)`，运行别名为 `kpl`；W8 是单独的研究路径 `开盘啦(kpl_w8)`。
- 第 131 轮把 W8 的 `code` 裁决错误地写到了 `开盘啦(kpl)::code`。2026-12-06 的[来源身份更正](20261206_kpl_w8_source_identity_correction.md)已把 W8 证据限定在 `开盘啦(kpl_w8)`，并恢复旧 `kpl::code` 为未验证。当前注册表仍残留 2026-12-05 的错误 E3 历史项，缺少显式撤回事件；本次在审计台账中补记撤回，保留原项供追溯。

## `code` 路径证据

- 保留期内 32 份 `raw_market_sources.json` 完整树共观察到 72,858 个 `code` 叶值，分布在五条完整路径。结论只使用 30 份 `closed/ok` 归档：五条路径都出现，共 71,091 个叶值，分别为 `stock_changes_8201[].code` 62,309、`plate_rotation_matrix.plates[].cells[].code` 5,600、`kph_limit_ladder[].code` 2,322、`kpl_plate_strength[].code` 580、`plate_rotation_top[].code` 280；未发现根级 `code` 路径。另有 2 份 `closed/partial` 归档，路径计数留在审计表但不用于结论。路径分属不同业务接口且含 KPH 路径，不能解释为一个 KPL 字段。32 个目录的 `meta.data_date` 均与目录日期一致。逐归档日期、阶段、状态及 raw/meta SHA-256 见[完整路径审计表](../research/20261210_kpl_legacy_code_path_audit.csv)，SHA-256：`F6BBAEDB5F1E0EFE82FF8853882C2C755B44B40B1E2589FFE31FB342FDFEEA19`。
- 当前独立 KPL 明细归档中，31 份新格式保存 `stocks.*.__identity__.code`：2,426/2,426 个值均为六位数字，且与股票键和原始响应行首列逐条一致；2026-10-15 的 30 条旧格式没有显式身份块，作为结构旧样本排除。所有 32 份记录的 `raw.trade_date` 与 `meta.sources.kpl.as_of_date` 一致，来源状态均为 `ok`。逐日时间、计数和 raw/meta SHA-256 见[KPL 明细身份清单](../research/20261210_kpl_limit_up_detail_identity_manifest.csv)，SHA-256：`2D9216E140F1645C3E4918DBC7A369C963E06A2DA4287AEC784EE67C672598C3`。
- `DailyLimitPerformance` 归档的身份属于 `开盘啦(kpl_limit_up_detail)`，采集器将其放入 `__identity__`，不属于可碰撞业务指标；它不是旧 `开盘啦(kpl)::code` 的唯一继承路径。`开盘啦(kpl_w8)::code` 已有独立 verified 裁决，也不转移给旧身份。

## `vol_ratio` 路径证据

- 32 份 `raw_market_sources.json` 完整树中没有根级 `vol_ratio`；该叶值只出现在 `market_sources::kpl_plate_strength[].vol_ratio`。25 份 `closed/ok` 归档有 500 个值；另有 1 份 `closed/partial` 归档的 20 个值不用于结论。它是板块路径，不据此确认旧 `开盘啦(kpl)::vol_ratio` 的对象范围或端点归属。逐归档路径和哈希同见[完整路径审计表](../research/20261210_kpl_legacy_code_path_audit.csv)。
- 2026-11-28 的来源内实证只确认 `市场源(market_sources)::vol_ratio` 对应 `kpl_plate_strength[*].vol_ratio` / `raw_columns.col_09`，且只适用于精选板块 `RealRankingInfo / ZhiShuRanking / ZSType=7 / Type=1`。该证据明确不推广到旧 `开盘啦(kpl)::vol_ratio`、KPL 个股路径或其他端点。
- 当前历史采集请求使用 `Type=5`，采集元数据注明 `collision_eligible=false`，并将 Type=1 释义排除在外；当前历史响应只保留代码、名称及 raw 列。W8 的 `开盘啦(kpl_w8)::vol_ratio` 另有独立个股级来源内定案。两个精确端点的语义和范围均不转移到旧裸路径。
- 因而旧 `kpl::vol_ratio` 没有唯一继承路径：一个是已验证的板块量比响应路径，另一个是独立的 W8 个股量比路径；路径身份和统计范围不同。只退役旧歧义身份，不改两个精确身份的状态。

## 状态与边界

两条旧身份原为 `unverified / aggregate_status_scope_unresolved`。其原状态、元数据及兼容聚合快照完整保存在 `field_registry.json.source_fields[].superseded_status_evidence`。`kpl::code` 的 W8 E3 历史项保留，并补充 `retract_misattributed_source_evidence` 事件。

本次不改采集器、来源矩阵、碰撞数据、字段语义或任何其他 `code` / `vol_ratio` 路径；不读保留期前样本，不运行采集。
