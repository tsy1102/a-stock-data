# 字段契约与历史核验资料

本目录保存上游契约、字段样本和交叉核验资料。这里的接口数、字段数和样本数是对应研究时的快照，不代表当前运行状态；逐源字段身份和状态以[field_registry.json](../field_verification/field_registry.json)为准。

## 资料索引

| 来源或主题 | 资料 |
|:---|:---|
| 东方财富 Push2 / Ulist | [push2_verify.md](push2_verify.md)、[ulist_verify.md](ulist_verify.md)、[ulist_push2_align.md](ulist_push2_align.md) |
| 腾讯 | [tencent_verify.md](tencent_verify.md) |
| 同花顺 | [thsdk_field_verify.md](thsdk_field_verify.md)、[ths_tableheader_ids.md](ths_tableheader_ids.md) |
| 通达信 / ZHB | [tdx_func_fields.md](tdx_func_fields.md)、[tdx_headers_definition.md](tdx_headers_definition.md)、[tdxhy_x_names.md](tdxhy_x_names.md)、[zhb_verify.md](zhb_verify.md) |
| Fuyao、AxData、FTShare、Levistock、ELTDX | 各来源对应的 *_verify.md 和契约文件 |
| KPH / KPL | [kph_kpl_history_verify.md](kph_kpl_history_verify.md) |
| 跨源与样本 | [cross_source_align.md](cross_source_align.md)、[client_fields_enum.md](client_fields_enum.md)、[samples_verify.md](samples_verify.md) |
| 东方财富官网与网络 | [eastmoney_website_anchor.md](eastmoney_website_anchor.md)、[em_indicators.md](em_indicators.md)、[network_servers.md](network_servers.md) |

data/ 子目录保存这些附录使用的配置和历史复测数据。新增资料时同步检查此索引和 [docs/README.md](../README.md)；不要以历史样本数量推断当前接口状态。