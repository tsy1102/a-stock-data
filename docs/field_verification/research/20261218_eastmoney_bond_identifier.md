# 东财可转债组合标识来源内核验

项目的 convertible_bonds() 透传 RPT_BOND_CB_LIST 响应，采集保留 BOND_COMBINE_CODE 原键。公开的[第三方字段说明](https://github.com/HanShuheng/bond-calendar-reminder-skill/blob/main/references/eastmoney-bond-fields.md)将其称为东财内部组合编码；[另一客户端字段表](https://github.com/jackluson/akshare-cb/blob/main/docs/interfaces/BondZhCovRecord.md)也称债券组合代码。这些名称仅作线索。

逐行检查保留期 34 个非空 raw_event_dc.json 的 convertible_bonds，共 17,000 行，505 个不同 SECUCODE。BOND_COMBINE_CODE 均非空，每个 SECUCODE 对应唯一组合代码，反向也唯一，无反例。重复采集行不视为独立证券。按原始响应中 SECUCODE 分组并反向分组即可复核。例 110002.SH 对应 08040500001SZZ。字段为债券记录携带的组合标识文本，不能据此还原编码规则或认定可替代证券交易代码。没有认定它为交易所标准代码或数据日期。
