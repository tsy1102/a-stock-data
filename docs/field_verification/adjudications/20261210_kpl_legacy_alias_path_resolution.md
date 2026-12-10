# KPL 历史裸身份与复合采集路径收敛（2026-12-10）

## 裁决

将以下 9 条旧 `开盘啦(kpl)` 身份从默认破解队列退出：`DTJS`、`SZJS`、`XDJS`、`bl`、`q_zrcs`、`qscln`、`circulation_value`、`list`、`time`。

其中 7 条业务键逐一指向当前 `market_sources` 复合采集中的唯一 KPL 响应路径；它们不是另外 7 条独立采集，也不构成跨提供方映射。`list` 是 KPL 响应对象容器，不是独立指标。`time` 则来自独立的 Eastmoney Push2EX 异动接口，旧 KPL 来源标签错误。

只退役旧来源身份。已登记的 `市场源(market_sources)` 精确字段及其既有语义证据保持不变；不新增 `mappings`，不改采集行为或来源日期规则。

## 来源和路径证据

- [`source_lineage.json`](../source_lineage.json) 将历史标签 `开盘啦(kpl)` 的运行别名指向复合容器 `market_sources`；该标签本身不是一个专用 KPL API 身份。
- [`capture_catalog.py`](../../../scripts/capture_catalog.py) 将 `market_sources.kpl_up_down` 和 `market_sources.kpl_plate_strength` 分别列为 KPL 子接口；[`sc_kpl.py`](../../../stock_common/sc_kpl.py) 中 `get_kpl_up_down()` 请求 `MoodNumCount / MarketMood`，并将原始响应保存在 `__raw_response__`；板块指标由独立的 `get_kpl_plate_strength()` 产生。
- `DTJS`、`SZJS`、`XDJS`、`bl`、`q_zrcs`、`qscln` 在 29 个来源状态为 `ok`、数据阶段为 `closed` 的 `raw_market_sources.json` 批次中，均只出现于 `kpl_up_down.__raw_response__.list.<键>`；该响应中 29/29 批次分别与 `dt_num`、`rise_num`、`fall_num`、`broken_ratio`、`prev_amount_wan`、`total_amount_wan` 完全相等。
- `circulation_value` 在 25 个合格 `raw_market_sources.json` 批次中只出现于 `kpl_plate_strength[].circulation_value`，共 500 条板块记录；500/500 与同一记录 `raw_columns.col_10` 完全相等。
- `list` 在 29 个合格批次中均为对象容器，其子键逐项作为字段登记；容器本身没有独立的指标值或语义。
- `time` 在 27 个合格批次中仅出现于 `stock_changes_8201[].time`，合计 62,309 条异动记录。采集实现 [`_quotes.py`](../../../stock_common/sc_datasource/_quotes.py) 直接请求 `https://push2ex.eastmoney.com/getAllStockChanges`，将 Eastmoney 响应键 `tm` 归一化为 `time`。`date` 则由适配器按 `get_last_trading_day()` 生成，不是上游响应日期；本轮不将它当作 `as_of_date`。

路径与值形状扫描覆盖 2026-10-15 至 2026-12-08 的 49 个日期目录；32 个目录有 `raw_market_sources.json` 且均有 `meta.json`，目录日与 `meta.data_date` 一致。30 份归档为 `ok/closed`，2 份为 `partial` 并排除出路径唯一性与值比较。采集阶段可能是盘前、盘中或非交易日，本审计只用于响应路径和适配关系，不用于行情值碰撞或来源日期推断。

完整逐批路径、值类型、源状态、阶段及 raw/meta SHA-256 见[路径审计表](../research/20261210_kpl_legacy_alias_path_audit.csv)，SHA-256：`3C23E179C7835CD7E39F604C56B0C8D71C7A184397C99860B30AB152AE1A9DF8`。保留期内 112 条 KPL 未验证旧身份的完整扫描见[字段扫描表](../research/20261210_kpl_legacy_alias_scan.csv)，SHA-256：`F1B6934993432A344FAF371DD6FE2E913DF47115DCA2B7CFA6A034D2CB9CFAE6`；原始归档清单见[第 134 轮归档哈希表](../research/20261210_kpl_legacy_field_archive_manifest.csv)，SHA-256：`1655F0113C76A86EB9D78DBC5C749236100CF5B0691A6A979C77567565DF8195`。

## 精确身份与状态边界

| 旧身份 | 当前唯一路径 / 处理 | 说明 |
| --- | --- | --- |
| `开盘啦(kpl)::DTJS` | `市场源(market_sources)::DTJS` | 规范身份的捕获证据定位到 `kpl_up_down.__raw_response__.list.DTJS`；保留跌停家数释义。 |
| `开盘啦(kpl)::SZJS` | `市场源(market_sources)::SZJS` | 定位到 KPL 涨跌家数响应的 `SZJS` 键；保留上涨家数释义。 |
| `开盘啦(kpl)::XDJS` | `市场源(market_sources)::XDJS` | 定位到同响应 `XDJS` 键；保留下跌家数释义。 |
| `开盘啦(kpl)::bl` | `市场源(market_sources)::bl` | 定位到同响应 `bl` 键；保留当前适配器版本范围内的成交金额变化率释义。 |
| `开盘啦(kpl)::q_zrcs` | `市场源(market_sources)::q_zrcs` | 定位到同响应 `q_zrcs` 键；保留前一交易日全市场成交额释义。 |
| `开盘啦(kpl)::qscln` | `市场源(market_sources)::qscln` | 定位到同响应 `qscln` 键；保留全市场成交额释义。 |
| `开盘啦(kpl)::circulation_value` | `市场源(market_sources)::circulation_value` | 定位到 KPL 精选板块 Type=1 路径；流通值释义保留，单位和统计范围仍未确认。 |
| `开盘啦(kpl)::list` | 退役的响应容器身份 | 唯一出现于 `kpl_up_down.__raw_response__.list` 对象；子键独立登记，不把容器作为指标。 |
| `开盘啦(kpl)::time` | 退役的错误 KPL 来源身份 | 当前精确路径是 Eastmoney `stock_changes_8201[].time`；不创建 KPL 到 Eastmoney 的字段映射。 |

七条业务字段的现有精确语义裁决分别见[涨跌家数证据](20261128_kpl_moodnumcount_counts_evidence.md)、[成交额变化率证据](20261128_kpl_moodnumcount_bl_evidence.md)、[成交额原始键证据](20261128_kpl_moodnumcount_amount_raw_alias_evidence.md)及[板块流通值证据](20261129_kpl_plate_type1_columns_evidence.md)。本轮仅用相同接口路径和逐批原值一致性确认旧身份的唯一承接项，不重复裁定字段语义。

公开资料边界：开盘啦[市场情绪说明](https://www.kaipanla.com/article/39873)支持涨跌家数和市场量能属于市场情绪维度，但没有发布私有 API 键级 schema。[第三方 KPL 接口记录](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.md)列出 `MoodNumCount` 响应键和示例注释；其请求版本与项目当前版本不同，仅作为路径/标签线索，不替代上述项目 raw、代码路径及已存的来源内裁决。

## 未解决项

完整扫描的 112 条 KPL 未验证旧身份中，9 条有留存 raw 路径命中并由本裁决处理；其余 103 条在保留期 raw 中没有命中。缺席本身不能证明接口下线或身份无效，因此仍保持 `unverified`，待出现新的采集路径或接口证据后再处理。当前 Eastmoney 异动接口日期仍没有独立响应日期见证；本轮只确认提供方和 `time` 路径来源。
