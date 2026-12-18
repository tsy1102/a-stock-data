# 历史裸字段的接口范围复核

本轮退役 `Levistock历史未归属::market_cap`、`Levistock历史未归属::turnover_rate` 和 `开盘啦(kpl)::Theme` 三条无法唯一定位的历史身份。这里的退役只针对旧裸身份，保留实际接口的字段与既有语义裁决。

## 依据

| 旧身份 | 历史证据 | 范围 |
| --- | --- | --- |
| `market_cap` | §12.10.4 的 `net_inflow / market_cap` 与 §12.10.7 的 `turnover_rate / market_cap` | 前者是开盘红涨停复盘章节，后者是板块排行；固定版本客户端将排行槽 `[10]` 映射为此名。两者对象和市值口径不能互换。 |
| `turnover_rate` | §12.10.4 的 `turnover / turnover_rate` 与 §12.10.7 的 `turnover_rate / market_cap` | 前者涉及涨停复盘，后者是板块排行客户端槽 `[9]`。现有 KPH HisDaBanList 的个股换手率裁决只适用于该路径。 |
| `Theme` | §12.17.1 同时出现 `Theme/InfoBKR` 接口名与 `Index/NewGetList` 响应字段 | 接口控制器名称和响应键不可作为同一字段身份；保留首页响应键的待核线索。 |

历史参考章节及固定版本客户端来源见[接口归属清单](../research/20261218_interface_attribution/README.md)和[逐项结构审计脚本](../../../scripts/audit_ambiguous_legacy_interfaces.py)。该脚本复查章节原文和客户端槽位。KPH 排行的历史探针只有请求日，不能据此认定来源实际数据日。现有 KPH 个股记录的裁决见[来源内核验](../research/20261215_unknown_field_rotation_round207.md)。

KPL 首页与题材接口在[历史文档](../../field_source_reference.md)有不同路径。旧 `开盘啦(kpl)` 只对应复合采集器，缺少原请求和逐项响应证据，不能把首页键升级为唯一来源或语义。本轮不建立跨来源映射，不改变采集与日期规则。
