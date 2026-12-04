# 2026-12-05 CLS `up_down_dis` 旧路径收敛

## 裁决

将旧身份 `市场源(market_sources)::up_down_dis` 标记为 `disproved / retired_legacy_path`。它是未限定容器前缀的历史身份，不是当前 `market_sources` raw 中独立的根路径字段。保留期样本只出现完整路径 `cls_market_emotion.up_down_dis`；该路径是 CLS 响应中的嵌套对象，子字段按完整路径分别登记。

注册表中的 `canonical=cls_market_emotion.up_down_dis` 仅指向唯一完整 raw 路径，不表示业务字段规范化或与其他来源映射。

## 路径与采集审计

- 保留边界按 [`capture_retention.py`](../../../scripts/capture_retention.py) 的 `MIN_CAPTURE_DATE=2026-10-15` 执行；没有读取边界前的 raw、ZHB 包或缓存。
- 对边界内 45 个日期目录检查 `raw_market_sources.json` 与 `meta.json`。其中 31 份有完整日期匹配的 CLS 响应并含 `up_down_dis`；目录名与 `meta.data_date` 一致。
- 31 份中，`market_sources` 总体状态 28 份为 `ok`、3 份为 `partial`。3 份 partial 的错误路径分别是 `kpl_sentiment.__error__` 或 `kpl_plate_strength.__error__`；对应 CLS 对象仍有 13 个键且未报错。
- 递归扫描这 31 份完整响应树：`market_sources` 根级 `up_down_dis` 出现 0 次；`cls_market_emotion.up_down_dis` 出现 31 次，且没有其他父路径。
- 逐批目录日、状态、路径计数及 raw/meta SHA-256 见[结构化审计表](../research/20261205_market_sources_up_down_dis_path_audit.csv)。该审计只确认序列化路径，不把目录日推作 CLS 实际数据日，也不作数值碰撞。

## 调用链和边界

项目适配器 [`get_cls_market_emotion()`](../../../stock_common/sc_datasource/_misc.py) 调用 `levistock.market_emotion_cls()`；[`capture_catalog.py`](../../../scripts/capture_catalog.py) 将该响应保存到 `cls_market_emotion` 单元，原始路径因此为 `raw_market_sources.json::cls_market_emotion.up_down_dis`。归档 `__source_meta__` 将该单元标记为 `provider_family=cls`。Levistock 是第三方适配器文档，不是财联社官方 schema；其说明把 `up_down_dis` 作为字典对象。结论仅限于容器路径身份，不定案对象内未验证字段的语义、单位或日期规则。

2026-12-03 的[市场计数路径裁决](20261203_market_sources_market_count_paths.md)已分别处理 `rise_num`、`fall_num` 和 `flat_num` 等嵌套子路径。本次不改这些状态，不合并 CLS、KPL、KPH 或其他提供方的数据，也不新增 `mappings`。

## 验收记录

- 旧状态快照保存在 `field_registry.json::source_fields[市场源(market_sources)::up_down_dis].superseded_status_evidence`。
- 本次变更后，逐源 `unverified` 路径应为 551 条，`disproved` 为 340 条；日常未知字段队列应由 432 条降至 431 条。
- 重算 `meta.source_field_stats` 时一并修正先前的陈旧计数：Sina `close`/`date` 于 17.8.24 退出后，meta 未同步刷新，曾比 `source_fields` 多计 2 条 `unverified`、少计 2 条 `disproved`。
