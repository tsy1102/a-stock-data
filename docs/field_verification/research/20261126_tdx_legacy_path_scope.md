# TDX 历史基线路径范围与 adapter 覆盖审计

复核日期：2026-11-26。本记录审计 `TDX(双命名源)` 历史完整性基线中的 24 个完整路径，区分当前 ELTDX 主 adapter、Easy-TDX 备用 adapter、历史 raw 观察和注册表语义状态；不把同名字段跨来源合并。

## 裁定

- `bid_vol1..bid_vol5`、`ask_vol1..ask_vol5` 已通过固定 Easy-TDX 解码路径、官方五档概念和逐股样本定案，现已登记，不再列入 parity 范围例外。
- `vol`、`cur_vol`、`unknown_3`、`open_amount`、`server_time`、`trading_status`、`active1` 已按精确 TDX adapter 输出契约登记为来源内已验证字段。其结构化决定见[来源契约裁决](../adjudications/20261126_tdx_fallback_quote_source_contract.json)，逐股样本见[审计 JSON](20261126_tdx_fallback_quote_semantics.json)和[样本 CSV](20261126_tdx_fallback_quote_semantics_samples.csv)。这些决定不建立跨源映射。
- `active2` 在该批 20/20 证券中与 `active1` 逐值完全相等，且 `active1` 有 20 个不同值；现登记为同源尾部镜像别名，用于退出重复破解目标。ELTDX 仅把它列为可选旧版尾字段，没有独立语义说明；此结论只覆盖一个完整批次，不定义状态码或多日协议行为。逐股值和 raw/meta 哈希见[镜像审计 JSON](20261126_tdx_active2_header_mirror_audit.json)及[CSV](20261126_tdx_active2_header_mirror_audit.csv)。未来若出现反例须复核别名。
- 本记录首次形成时，`decimal_point`、`unknown_2`、`unknown_5..unknown_8` 在 2026-11-24 保留 raw 中实际出现，均以 `captured_runtime` 保留在 parity 范围清单；当时的语义状态是未决或低信息。后续裁决状态见本文末尾更新。

## Adapter 与样本证据

- 当前 `core/tdx_client.py::_get_verified_adapter()` 优先选择 ELTDX，失败才使用 Easy-TDX。2026-11-26 `raw_tdx.json` 行结构属于 ELTDX adapter 的精简快照字段集；24 个旧基线路径在该批中均未出现。
- 按 `MIN_CAPTURE_DATE=2026-10-15` 扫描保留期 25 个含 `raw_tdx.json` 的目录，只有 2026-11-24 批次出现旧式 Easy-TDX 行结构；该批 20/20 行均含旧字段。其他 24 批未观察到这 24 个精确路径。逐批 raw/meta 哈希与字段计数见[机器审计 JSON](20261126_tdx_legacy_batch_audit.json)，逐字段覆盖见[汇总 CSV](20261126_tdx_legacy_scope_audit.csv)。
- 2026-11-24 `raw_tdx.json` 中 20 条 `quote_raw` 记录包含 Easy-TDX 旧解码器特有的 `pre_close`、`vol`、`cur_vol`、`unknown_3`、`server_time`、`trading_status` 等列。该批 `meta.json` 未保存 adapter ID，因此实际 backend 不能当作已记录事实；将其归为 Easy-TDX fallback，是根据行结构与固定 adapter 实现作出的可复核推断。
- 2026-11-24 的 TDX、ELTDX、Tencent 三个来源均成功采满 20/20。腾讯 `[30]` 行时间戳唯一指向 2026-11-24；收盘价格向量对 TDX 与 ELTDX 分别为 20/20 精确吻合。两个 TDX client 解码同一数据族，只用于路径与解码器交叉核验，不作为独立供应商证据。
- 在 20 只股票中，`quote_raw.vol == quote_snapshot.total_hand`、`cur_vol == current_hand`、`unknown_3 == open_amount_raw`、`unknown_3 * 100 == open_amount_yuan`、`open_amount == open_amount_yuan` 均为 20/20 精确相等。`open_amount` 与不同 ELTDX `shortline.open_amount` 仅 2/20 相等，故不混为同一个正式撮合指标。
- `server_time` 20/20 符合 `HH:MM:SS.mmm`，但只表示日内时间，不提供日期或时区。`trading_status` 20/20 是整数，但样本没有 `0x8020` 停牌码；该码定义依据固定解码器文档。`active1` 的记录头字段身份由 ELTDX v3.3.2 0x053e LegacyQuote 表与 Easy-TDX `<B6sH` 解析路径互证；其具体状态取值规则仍未知，且不同于 ELTDX `realtime_rank.active1`。
- 契约参考限定为固定版本的 [Easy-TDX SecurityQuote 字段说明](https://github.com/yanwei99521/easy-tdx/blob/41e56376fafa3abae0f6538f271eafd6af26d27f/README.md)、[解码器](https://github.com/yanwei99521/easy-tdx/blob/41e56376fafa3abae0f6538f271eafd6af26d27f/src/easy_tdx/commands/security_quotes.py)与[输出模型](https://github.com/yanwei99521/easy-tdx/blob/41e56376fafa3abae0f6538f271eafd6af26d27f/src/easy_tdx/models/quote.py)；这些是第三方 decoder 的精确输出定义，不称作通达信官方原生字段表。`active1` 另由 [ELTDX v3.3.2 旧版批量行情契约](https://github.com/electkismet/eltdx/blob/v3.3.2/docs/methods/7709-%E6%97%A7%E7%89%88%E6%89%B9%E9%87%8F%E8%A1%8C%E6%83%85.md)核对。

## 注册表范围清单

本记录首次形成时，[`registry_parity_scope.json`](../registry_parity_scope.json) 保留六个已采集但语义未决/低信息的旧路径为 `captured_runtime`，并保留原有 Fuyao 上下文标签。逐路径、逐批计数见[范围审计 CSV](20261126_tdx_legacy_scope_audit.csv)。该清单不删除历史身份，也不声称当前 ELTDX 主 adapter 输出这些字段；当前数量见下方后续更新。

## 后续采集边界

从下一次采集起，每只证券的 `stocks.<code>.__source_meta__.tdx_adapter` 会保存 `adapter_id`、adapter 类、distribution 和可用版本号。该元数据只记录实际调用 backend，不是行情字段，不参与碰撞，也不推断来源日期。旧批次缺少此信息时继续明确标为 adapter 归属推断，不回写伪造的运行事实。

## 后续裁决更新（2026-11-26）

[TDX unknown_2 来源契约裁决](../adjudications/20261126_tdx_unknown2_source_contract.md) 已确认 TDX(双命名源)::unknown_2 的固定 Easy-TDX 输出含义。原审计中列出的 6 条未决/低信息路径减少为 5 条：decimal_point、unknown_5 至 unknown_8；本字段从 registry_parity_scope.json 移除并进入逐源字段注册表。历史样本中 19/20 为 0、唯一非零 -2；当前 ELTDX 主 adapter 仍不输出该旧路径。
