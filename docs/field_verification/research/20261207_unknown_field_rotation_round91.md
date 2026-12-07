# 2026-12-07 第 91 轮来源路径与字段归属复核

## 本轮范围

本轮解决 `市场源(market_sources)` 下仍引用开盘红 KPH 文档的 8 条未验证裸路径：`sjzt`、`sjdt`、`stzt`、`stdt`、`szln`、`s_zrcs`、`rise_dist`、`fall_dist`。目标是确认这些键是否属于当前生产 `market_sources` 输出；不重新定案其 KPH 含义，也不比较 KPH 与 KPL 的数值。

同时修正 `市场源(market_sources)::zt`、`::dt`、`::q_zrcs`、`::qscln` 的章节指向。这四条已有的定案均来自 KPL 子接口，旧章节却错误指向 KPH 的 `market_emotion_kph`。

本轮没有运行采集、健康探测或任何联网行情请求；只读取 2026-10-15 保留边界内的已有归档与代码。

## 路径与来源证据

- 当前 `CAPTURE_UNIT_CATALOG` 将生产 KPH 单元登记为 `market_sources.kph_limit_ladder`，适配器为 `levistock.get_zttt`，输出路径是 `kph_limit_ladder`。KPH `market_emotion_kph` 不属于该生产输出单元。
- `scripts/levistock_daily_probe.py` 将 `kph_market_emotion` 作为轮换候选，标记 `provider_family=kph`，并将 payload 独立保存在 `levistock_candidate_raw.json`。候选文件不进入生产碰撞来源。
- 保留期内 31 份 `raw_market_sources.json` 均为收盘阶段，目录日期与 `meta.data_date` 一致；来源总体状态为 29 份 `ok`、2 份 `partial`。对每份完整 JSON 对象树逐键扫描，上述 8 个裸字段名均为 0 次。
- 找到 4 份 KPH 候选归档，数据日为 2026-10-23、11-04、11-17、11-30。4/4 均为 `observed`、`provider_family=kph`、`request_count=1`，数据日与目录和 meta 一致，阶段为 `closed`；8 个目标键均在独立候选 payload 中出现。这里仅用来确认候选字段的存储归属，不以请求日期证明来源实际数据日，不进入数值碰撞。
- KPH 的 8 条精确来源记录 `开盘红(Levistock适配)::...` 已分别为 `verified`，本轮没有改动。KPL 的涨跌停计数和成交额裁决继续由其自身接口证据支持：[`RiseFallAnalysis`](../adjudications/20261127_kpl_rise_fall_counts.md)、[`MoodNumCount`](../adjudications/20261128_kpl_moodnumcount_amount_raw_alias_evidence.md)。

逐批目录、阶段、来源状态、候选类型、精确键路径及 raw/meta SHA-256 见[结构化路径审计表](20261207_market_sources_kph_alias_audit.csv)。审计只说明保存位置和路径，不新增语义、数据日期或来源等价结论。

## 裁决与修改

1. 将 8 条 `市场源(market_sources)` 裸身份由 `unverified / aggregate_status_scope_unresolved` 改为 `disproved / retired_legacy_path`，逐条保留原状态快照及原始参考证据。退役范围仅是这 8 条聚合生产路径，不否定 KPH 精确字段的存在或既有含义；没有新建 `mappings` 或跨源别名。
2. 将 `市场源(market_sources)::zt/dt/q_zrcs/qscln` 的主章节由 KPH `12.10.3` 改指 KPL `12.17`。四项既有语义、状态、来源内证据与原始参考快照未改；KPH 同名字段仍保持独立。
3. 重算 `field_registry.json.meta.source_field_stats`。此前 registry 的状态计数与 `source_fields` 实际状态相差 2 条；本轮按逐源记录重算，避免旧计数继续污染统计。
4. 版本从 `17.8.68` 提升到 `17.8.69`，并同步 `CHANGELOG.md`。

## 结果与待破解数量

- 新语义定案：0；新跨源映射：0。
- 退役误挂在聚合生产源下的历史路径：8 条。
- 已定案 KPL 字段章节来源校正：4 条。
- 日常未知字段：372 → 364；全注册表 `unverified` 状态：492 → 484；`conflict` 仍为 4。
- 本轮只消除有路径/归属证据的错误目标；其余未知字段继续按轮换与证据触发条件推进。
