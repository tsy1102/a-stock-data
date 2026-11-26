# KPH `HisLimitResumption` `themes` 来源内实证

核验日期：2026-11-27。目标响应数据日：2026-11-26。

## 定案结论

`开盘红(Levistock适配)::themes` 是 KPH 历史涨停复盘记录关联的题材/概念标签文本。此结论限定于 `GetPlateInfo_w38/HisLimitResumption` 的完整响应，不代表官方公布了键级 schema，也不建立与 KPL 或其他来源的字段映射。

## 精确路径与官方语境

固定 Levistock 0.1.8 的 `get_his_limit_resumption()` 请求 `apphis.kaipanhong.com` 的 `GetPlateInfo_w38/HisLimitResumption`，原样返回 KPH JSON。其固定源码将 `StockList[*][11]` 标注为“所属概念”；该第三方包装说明只用于定位数组槽位。项目注册身份仍是精确路径 `开盘红(Levistock适配)::themes`。

开盘红官方[《功能介绍：复盘啦》](https://www.kaipanhong.com/article/40387)将“涨停原因”列为复盘啦模块，并说明该模块帮助查看涨停背后的题材与利好。官方页面确认产品语境，但没有发布本 API 的字段键级定义。样本中的值如“化工、农业”“机器人概念、汽车零部件”是与个股记录配套的题材/概念标签文本；本结论不判断标签覆盖完整性或筛选算法。

## 日期与完整样本

- 复用本轮已保存的 KPH 官方端点解析响应；本轮没有再次联网请求。原始解码响应、一次请求参数和响应状态见[响应及其证据清单](20261127_kph_his_limit_resumption_20261126_manifest.json)。
- 顶层 `date` 为 `2026-11-26`，`errcode` 为 `0`，`nums.ZT=68`；14 个板块组共 68 条股票记录，证券代码唯一。
- 逐行按源码定位的 `StockList[*][6]` Unix 秒时间戳换算北京时间，68/68 均为响应数据日。68/68 的 `[11]` 值均为非空字符串，共有 60 种不同文本；没有缺失、重复证券或日期排除项。

全体记录的题材值、板块与日期审计见[逐行 CSV](20261127_kph_his_limit_resumption_themes_samples.csv)。保存响应的 SHA-256 为 `4c93597d6dd88249c618c62e0ac5841d11f8844523e13a81607a1e10d2266041`；CSV 规范 LF SHA-256 为 `4da9b1a5286bce0b218dc02a19f73e7800e19a806b8ba1d3267933494db84e21`。CSV 仅记录此次核验所需的题材槽位，不复制完整响应。

## 证据边界

- KPH 官网未公开此 API 的键级 schema；`[11]` 的“所属概念”映射来自与已安装版本文件哈希相同的 Levistock 0.1.8 包装源码，并由完整 KPH 响应中的非空标签样本核验。
- 本字段只确认标签文本角色，不确认标签所用概念库、更新时间、排序或成员覆盖规则。
- 不使用 KPL 样本，不外推到其他 KPH 端点，不建立跨源映射。
