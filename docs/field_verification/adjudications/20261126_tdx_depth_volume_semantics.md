# TDX 原始五档委托量字段定案（2026-11-26）

## 结论

对 `TDX(双命名源)` 的精确字段 `bid_vol1..bid_vol5`、`ask_vol1..ask_vol5` 完成来源内释义定案，并纳入逐源主字典。字段分别表示买一至买五档买盘委托量、卖一至卖五档卖盘委托量；单位登记为“手”。此次仅确认这十条精确路径的含义和已观察单位，不创建腾讯跨来源映射。

## 证据链

1. **官方语义。** [通达信量化平台批量行情快照文档](https://help.tdx.com.cn/quant/docs/markdown/mindoc-1hjbidnohpjn4/mindoc-1hlir5r0t9hgc.html) 将 `Buyv` 和 `Sellv` 定义为分别包含五档的买盘量、卖盘量；该文档没有声明单位，也没有直接列出 Easy-TDX 原始 TCP 响应中的 `bid_vol1` 等键名。
2. **实际采集路径。** `core/tdx_client.py::tdx_get_quote_raw` 返回 TDX adapter 的 `client.quotes(...).iloc[0].to_dict()` 原始字段行；`scripts/source_lineage_api.py` 只去除外层 `quote_raw.` 包装，并保留字段名。因此这里核验的是 `tdx.quote_raw.<field>` 的精确采集路径。2026-11-24 留存 raw 的五档键名与项目固定 Easy-TDX 1.20.8 解码输出一致。固定 wheel 的 `easy_tdx/commands/security_quotes.py` 将 `bv1..bv5` 解码为 `bid_vol1..bid_vol5`，将 `av1..av5` 解码为 `ask_vol1..ask_vol5`；`easy_tdx/models/quote.py` 将它们分别归入买盘和卖盘五档。此客户端代码只用于追踪原始键名映射，不被当作通达信官方字段定义。
3. **完整同日样本。** 2026-11-24 的 TDX 批次于 20:12:27 收盘后采集，20/20 证券返回成功。TDX 该批没有自带 `as_of_date`；其 `quote_raw.price` 全量价格向量经[批次日期见证审计](../research/20261126_tdx_quote_batch_date_witness.md)唯一匹配腾讯 2026-11-24 来源日，且等于按实际采集时点和交易日历算出的最近完成交易日。腾讯每条记录的 `[30]` 时间戳和来源日期元数据均为 2026-11-24。
4. **逐档值核验。** 对同批 20 只证券的十个字段与腾讯已验证的同档字段逐值比较，200/200 组全部精确一致，无反例。买盘档位依次对应腾讯 `[10]`、`[12]`、`[14]`、`[16]`、`[18]`；卖盘档位对应 `[20]`、`[22]`、`[24]`、`[26]`、`[28]`。所有对应腾讯路径的注册表单位均为“手”，因此将本批 TDX 值的观察单位定为“手”；通达信官方文档本身未写单位。

逐股原值及精确比较标记见[样本 CSV](../research/20261126_tdx_depth_volume_semantics_samples.csv)，机器可读输入路径、raw/meta 哈希、官方定义、固定解码器版本和各字段样本计数见[审计 JSON](../research/20261126_tdx_depth_volume_semantics.json)。新增注册表决定见[结构化裁决](20261126_tdx_depth_volume_semantics.json)。

## 范围与限制

- 这是一条来源内释义定案路径：官方接口定义解释五档买卖量，固定解码路径说明采集键名，完整同日逐股样本验证档位和值单位；不要求该字段先达到跨来源 L1 多日统计门槛。
- 只有一批留存样本包含 `bid_vol1..bid_vol5` / `ask_vol1..ask_vol5` 这组名称。此次不声称其跨日刷新行为、不证明其他 TDX adapter 路径永远使用相同命名，也不将 `quote_full`、ELTDX 的不同字段路径自动视作别名。
- 200 组精确对应支持字段语义，但单日样本不足以单独建立跨来源 `mappings`；因此未登记 TDX 与腾讯的字段映射。后续若需合并采集或比较来源，仍按跨来源映射规则积累独立数据日证据。
- 官方 TDX 文档不声明这些原始 TCP 键名或单位；键名解码依赖项目固定 Easy-TDX 1.20.8，单位“手”依赖对应腾讯已验证路径在本批 20/20 精确值相同。该范围已记录在裁决和机器审计文件中。
