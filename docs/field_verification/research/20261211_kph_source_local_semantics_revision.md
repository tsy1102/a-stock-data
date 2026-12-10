# KPH 来源内字段释义修订复核

复核日期：2026-12-11。目标是修订三个精确 KPH 字段的描述，去掉历史 KPL 数值对照对字段释义造成的依赖。本次只用项目保留的 KPH 原始样本和独立 TDX 官方成交额锚；不运行采集，不创建跨来源映射。

## limit_tag 与 limit_count

项目解析器 stock_common/sc_datasource/_kph.py 将 KPH HisHomeDingPan/HisDaBanList 响应的 row[9]、row[10] 映射为 开盘红::limit_tag、开盘红::limit_count。保留样本审计覆盖 21 个非空批次、885 条观测，去重后为 723 个唯一来源日-证券记录、551 只证券、17 个来源数据日；162 条重复记录与唯一样本一致。逐条解析 KPH 标签：首板取 1、N 连板取 N、N 天 M 板取 M，723/723 均与同记录 count 相符，0 反例。

本证据确认 KPH 这两个字段的来源内关系和已观察到的标签类别，不确认 N 天 M 板的窗口算法，也不移植到 Levistock 的另一 KPH endpoint 或 KPL。逐行数据及 manifest 见[原审计 CSV](20261124_kph_history_limit_count_audit.csv)和[样本清单](20261124_kph_history_limit_count_manifest.csv)。

## turnover

项目 KPH 路径 开盘红::turnover 与已验证的 ZHB-tdxstat2::stat2.amount 官方定义锚按同证券、同来源日期对齐。TDX Amount 定义为总成交金额；ZHB 单位为万元，比较前乘以 10,000 转成人民币元。KPH 7 条可比记录覆盖 6 个交易日、4 只证券，所有记录都落在金额数量级与成交额角色上；最大绝对差 133 元、最大相对差 0.00000543%。本裁决不把残差归因于舍入，不宣称逐值精确相等，不使用 KPL 数值建立 KPH 字段含义，也不建立 KPH-TDX 映射。

逐样本值、差值及日期见[TDX 锚点审计](../adjudications/20261207_kph_kpl_turnover_tdx_anchor.md)。该审计中 KPL 的 12 条样本不进入本次 KPH 裁决。

## 修订后的来源内定义

| 精确路径 | 修订后的定义 | 单位 | 证据边界 |
|:--|:--|:--|:--|
| 开盘红::limit_tag | KPH HisDaBanList 涨停记录的板型描述文本；已观察到首板、N 连板和 N 天 M 板，不推断 N 天 M 板的统计窗口算法。 | — | KPH 来源内原始响应 |
| 开盘红::limit_count | KPH HisDaBanList 标签中的板数分量：首板=1、N 连板=N、N 天 M 板=M；N 天 M 板窗口算法未确认。 | 板 | KPH 来源内逐条解析和计数核验 |
| 开盘红::turnover | KPH HisDaBanList 单只证券当日成交额。 | 元 | KPH 样本与 TDX 官方 Amount 定义锚；保留微小残差，不作舍入归因 |

本次只收窄旧释义，不改变三个字段的 verified 状态、规范名或单位；它们与 KPL 的活动映射已另行撤回。字段语义确认不表示接口可替代或可停采。
