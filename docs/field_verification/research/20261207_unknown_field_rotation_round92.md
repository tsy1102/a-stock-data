# 2026-12-07 第 92 轮市场源 KPH sign 路径核验

## 本轮范围

上一轮清理后，`市场源(market_sources)::sign` 仍是唯一引用开盘红 KPH `market_emotion_kph` 章节的未验证同类路径。其含义栏有“市场人气判断文字”，但当前状态仍是 `aggregate_status_scope_unresolved`。本轮只核实这条精确身份是否属于 `raw_market_sources` 生产路径，不重新定义 `sign` 的业务语义。

本轮未运行采集、健康探测或行情联网请求；只读取保留期内归档、注册表和采集代码。

## 路径证据

- 保留期内 31 份 `raw_market_sources.json` 均为收盘快照，目录日期与 `meta.data_date` 31/31 一致；来源总体状态 29 份 `ok`、2 份 `partial`。递归扫描每份 JSON 的全部对象键，`sign` 出现 0 次。
- 另有 4 份 `kph_market_emotion` 候选归档，日期为 2026-10-23、11-04、11-17、11-30。4/4 均为 `observed`、`provider_family=kph`、`request_count=1`，候选日期与目录和 meta 一致，采集阶段为 `closed`；字段均位于独立 `levistock_candidate_raw.json::payload.sign`。
- 当前 `market_sources` 的 KPH 生产目录项是 `kph_limit_ladder`，而 `levistock_daily_probe.py` 将 `kph_market_emotion` 明确作为独立 KPH 候选存档，不写入 `raw_market_sources`。主字典中 `开盘红(Levistock适配)::sign` 已 verified，本轮不修改该记录。

逐批路径、状态、日期校验和 raw/meta SHA-256 见[结构化审计表](20261207_market_sources_sign_path_audit.csv)。候选请求日期仅用于确认样本存储归属，不推断来源实际数据日，不用于数值碰撞。

## 裁决与结果

- 将 `市场源(market_sources)::sign` 从 `unverified / aggregate_status_scope_unresolved` 改为 `disproved / retired_legacy_path`，保留原状态快照和原始参考证据。该结论只退役错误挂在聚合生产源下的身份，不否定 KPH 的 `sign` 字段。
- 未新增语义定案、跨源映射或采集行为；KPH 与 KPL 仍各自独立。
- 全注册表 `unverified` 由 484 降至 483，`disproved` 由 362 增至 363；日常未知字段由 364 降至 363，冲突仍为 4。
- 版本由 `17.8.69` 升至 `17.8.70`。
