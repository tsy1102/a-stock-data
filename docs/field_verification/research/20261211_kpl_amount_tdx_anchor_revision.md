# KPL `amount` 释义收窄复核

复核日期：2026-12-11。仅修订 `开盘啦(kpl_limit_up_detail)::amount` 的文字释义，删除其对 KPH `turnover` 数值关系的依赖；不改状态、规范名、单位，也不建立来源映射。

## 证据

保留期内 12 组 KPL `amount` 与已验证的 `ZHB-tdxstat2::stat2.amount` 同证券、同来源数据日样本，覆盖 9 个交易日、5 只股票。TDX 锚以万元记录，乘 10,000 转为元后比较；最大绝对差 119 元，最大相对差 0.00000678%。差异保留为精度残差，不宣称逐值相等。

原逐行数据及哈希见[通达信成交额锚点审计](../adjudications/20261207_kph_kpl_turnover_tdx_anchor.md)与[机器可复算 CSV](../adjudications/20261207_kph_kpl_turnover_tdx_anchor_samples.csv)。独立官方定义见[通达信 `get_market_snapshot_batch` 文档](https://help.tdx.com.cn/quant/docs/markdown/mindoc-1hjbidnohpjn4/mindoc-1hlir5r0t9hgc.html)：`Amount` 为总成交金额。

## 修订

当前 KPL 释义收窄为“开盘啦 KPL DailyLimitPerformance 当日成交额；原值为人民币元”。数据日配对及单位证据来自 KPL 自身样本与独立 TDX Amount 定义锚，不依赖 KPH `turnover` 对照。该释义不证明 KPL 与 TDX 数据源相同或可替代。
