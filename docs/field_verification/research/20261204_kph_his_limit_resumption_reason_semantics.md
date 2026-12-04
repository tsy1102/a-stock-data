# KPH `HisLimitResumption` 涨停原因槽位拆分与定案

核验日期：2026-12-04。样本数据日：2026-11-26。

## 定案结论

同一 KPH `GetPlateInfo_w38/HisLimitResumption` 响应的 `StockList` 每行有两个不同的涨停原因槽位，应登记为两个独立字段：

| 完整路径 | 规范名 | 定案含义 | 单位 |
|:--|:--|:--|:--|
| `GetPlateInfo_w38.HisLimitResumption.list[].StockList[][16]` | `reason_short` | 涨停原因简短标签文本 | — |
| `GetPlateInfo_w38.HisLimitResumption.list[].StockList[][17]` | `reason_detail` | 涨停原因详细说明文本 | — |

历史裸身份 `开盘红(Levistock适配)::reason` 未限定接口和数组槽位，不能唯一代表上述任一字段，故标记为 `disproved / retired_legacy_path`；其原状态与定义保存在注册表 `superseded_status_evidence`。退役不影响其他来源的 `reason` 字段，也不创建字段映射。

## 证据与样本

- 保存的 KPH 官方历史接口解析响应顶层 `date=2026-11-26`、`errcode=0`、`nums.ZT=68`；14 个板块组共 68 条记录，证券代码 68/68 唯一，每行均为 20 个槽位。每行 `[6]` 时间戳换算后均为 2026-11-26。响应 SHA-256：`4c93597d6dd88249c618c62e0ac5841d11f8844523e13a81607a1e10d2266041`。
- 对保存的完整响应递归检查对象键，`reason` 对象键为 0；旧裸名无法映射到一个独立对象字段。`StockList` 是 20 槽位的位置数组，短、详细内容分别位于 `[16]`、`[17]`。
- 固定版本 Levistock 0.1.8 的 [`get_his_limit_resumption` 包装源码](https://github.com/fleetinglife/levistock/blob/808d8187a6dd2a781dc51efeb1581f35d68e66c7/levistock/stock/stock_fupanla_kph.py#L646-L699)将 `[16]` 标为“涨停原因简短标签”、`[17]` 标为“涨停原因详细文字”。该第三方文档只定位数组槽位，不当作 KPH 官方 API schema。
- KPH 官方[《功能介绍：复盘啦》](https://www.kaipanhong.com/article/40387)说明“涨停原因”模块展示个股驱动逻辑、题材与利好。这确认产品语境，但未公开 API 键级定义；字段角色由该语境、固定槽位说明和同一官方接口完整样本共同核实。
- 68/68 条 `[16]` 均为非空简短标签，共 37 种；68/68 条 `[17]` 均为非空文本，68 条内容各异，长度 68–386 个 Unicode 字符，均值 193.074。短标签常见“化工”“机器人概念”等；详细槽位为明显更长的说明段落。结构化逐行审计见[样本 CSV](20261204_kph_his_limit_resumption_reason_samples.csv)及[统计摘要](20261204_kph_his_limit_resumption_reason_summary.json)。
- 官方端点一次完整响应、请求参数、固定客户端哈希和原始样本哈希见[既有证据清单](20261127_kph_his_limit_resumption_20261126_manifest.json)。本轮复用该归档，没有再次请求 KPH。

## 来源边界

- 只定案 `开盘红(Levistock适配)` 下的 `GetPlateInfo_w38/HisLimitResumption` 两个槽位；不外推到 KPH 的 `get_zttt`、`HisDaBanList`，不使用开盘啦 KPL，也不跨来源聚合。
- 项目自有 `开盘红` 采集器的 `HisHomeDingPan/HisDaBanList` 是另一条接口路径，其 `reason` 输出不作为本次证据；区别见[此前路径审计](20261124_kph_his_daban_list_tag_count_audit.md)。
- 本次只确认字段所承载的文本角色，不验证详细说明中每条公司事实的准确性，也不声称短标签是完整题材分类或固定码表。
