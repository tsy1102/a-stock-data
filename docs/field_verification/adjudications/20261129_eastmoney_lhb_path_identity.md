# `market_sources` 龙虎榜路径身份审计（2026-11-29）

## 裁决

- `市场源(market_sources)::dragon_tiger_today` 是 `market_sources.dragon_tiger_today` 的**列表容器**，不是一个业务字段。当前采集器把 `eastmoney_datacenter(RPT_DAILYBILLBOARD_DETAILSNEW)` 的 50 条原始记录保存于该数组，行字段身份必须限定为 `dragon_tiger_today[].<FIELD>`。
- `市场源(market_sources)::trade_date` 是项目派生的**请求日期输出**，不是接口响应字段。`capture_field_probe.py` 先用 `_last_completed_trading_day()` 得到请求日并赋给 `out["trade_date"]`，再以该日期构造 `TRADE_DATE` 过滤器。它不能替代来源实际日期；行级 `TRADE_DATE` 才是本响应记录的上榜日。
- 原注册表的 39 个未限定大写叶名均退役为 `retired_legacy_path`，各自指向唯一采集路径 `dragon_tiger_today[].FIELD`。只退役旧身份，不改写原始档案、不合并字段、不创建映射。新完整路径依照字段语义另行验证或保留待核。
- `source_lineage.json` 中 `market_sources` 仍是多源混合容器，`independence_family` 继续为未确认；本结论仅确认龙虎榜这个精确采集单元由 Eastmoney Data Center 提供。

## 路径与保留期核查

- 扫描 `scripts/capture_retention.py` 设定边界 `2026-10-15` 之后全部 **26** 个 `raw_market_sources.json` / `meta.json` 目录。精确单元 `market_sources.dragon_tiger_today` 的元数据状态分布：`ok=1`、`skipped=7`、未登记=18；缺失或 skipped 只表示该批次未产生可用的单元响应，不解释为字段值为空。
- 只有 `20261127` 目录有实际行数据：50 行、全部 39 个 observed response keys 均出现于唯一完整路径 `dragon_tiger_today[].<FIELD>`；其他已扫描响应中未找到这 39 个键的另一条路径。逐文件出现位置、键/非空计数与 raw SHA-256 见[精确路径出现清单](../research/20261129_market_sources_lhb_registry_path_occurrences.csv)；逐目录采集单元状态与 raw/meta 哈希见[目录库存](../research/20261129_market_sources_lhb_path_inventory.csv)。
- `raw_market_sources.json` SHA-256：`e46aa0b81cc6337c2c5e56cde8efe884eaa84d47387909ff5404cb7387b1ba13`；`meta.json` SHA-256：`0e864d791e8bb578ce7e55d2e533f81420c56eb46aed2b428bd3ef08831ac2f3`；精确路径出现清单 SHA-256：`d5b1897f3613ff9aae381243d4ee699e410644bb1a41b89f0f1adc152a505384`；目录库存 SHA-256：`2162177ed85d7f3a3e64c62526c6b17522b9479c7ccae749bf0e629707d2191f`。
- 当前 raw 顶层 `trade_date` 是 `2026-11-27`；raw 中 `dragon_tiger_today` 为 50 条对象。采集单元元数据记录请求日 `2026-11-27`、采集时点 `2026-11-29T06:09:32+08:00`、状态 `ok`，行级 `TRADE_DATE` 的唯一值为 `2026-11-27 00:00:00`。请求日与行日期本批相同，但日期资格以行值及公开页面数据日期核验。

## 精确字段清单

- `dragon_tiger_today[].ACCUM_AMOUNT`
- `dragon_tiger_today[].BILLBOARD_BUY_AMT`
- `dragon_tiger_today[].BILLBOARD_DEAL_AMT`
- `dragon_tiger_today[].BILLBOARD_NET_AMT`
- `dragon_tiger_today[].BILLBOARD_SELL_AMT`
- `dragon_tiger_today[].BUY_RATIO`
- `dragon_tiger_today[].BUY_SEAT`
- `dragon_tiger_today[].BUY_SEAT_NEW`
- `dragon_tiger_today[].CHANGE_RATE`
- `dragon_tiger_today[].CHANGE_TYPE`
- `dragon_tiger_today[].CLOSE_PRICE`
- `dragon_tiger_today[].D10_CLOSE_ADJCHRATE`
- `dragon_tiger_today[].D1_CLOSE_ADJCHRATE`
- `dragon_tiger_today[].D20_CLOSE_ADJCHRATE`
- `dragon_tiger_today[].D2_CLOSE_ADJCHRATE`
- `dragon_tiger_today[].D30_CLOSE_ADJCHRATE`
- `dragon_tiger_today[].D5_CLOSE_ADJCHRATE`
- `dragon_tiger_today[].DEAL_AMOUNT_RATIO`
- `dragon_tiger_today[].DEAL_NET_RATIO`
- `dragon_tiger_today[].EXPLAIN`
- `dragon_tiger_today[].EXPLANATION`
- `dragon_tiger_today[].FREE_MARKET_CAP`
- `dragon_tiger_today[].MARKET`
- `dragon_tiger_today[].NET_BS_AMT`
- `dragon_tiger_today[].SECUCODE`
- `dragon_tiger_today[].SECURITY_CODE`
- `dragon_tiger_today[].SECURITY_INNER_CODE`
- `dragon_tiger_today[].SECURITY_NAME_ABBR`
- `dragon_tiger_today[].SECURITY_TYPE_CODE`
- `dragon_tiger_today[].SELL_RATIO`
- `dragon_tiger_today[].SELL_SEAT`
- `dragon_tiger_today[].SELL_SEAT_NEW`
- `dragon_tiger_today[].SUM_BUY_AMT`
- `dragon_tiger_today[].SUM_SELL_AMT`
- `dragon_tiger_today[].TRADE_DATE`
- `dragon_tiger_today[].TRADE_ID`
- `dragon_tiger_today[].TRADE_MARKET`
- `dragon_tiger_today[].TRADE_MARKET_CODE`
- `dragon_tiger_today[].TURNOVERRATE`

## 可复核实现位置

- `scripts/capture_field_probe.py::_collect_market`：用 `_last_completed_trading_day()` 生成根级 `trade_date`，再调用东财数据中心并把结果写入 `dragon_tiger_today`。
- `scripts/capture_catalog.py::CAPTURE_UNIT_CATALOG["market_sources.dragon_tiger_today"]`：登记接口 `stock_common.eastmoney_datacenter(RPT_DAILYBILLBOARD_DETAILSNEW)`、输出容器路径与行级日期契约。
- `stock_common/sc_datasource/_eastmoney.py::eastmoney_datacenter`：统一封装东方财富 Data Center；请求 URL 为 `https://datacenter-web.eastmoney.com/api/data/v1/get`。
- 历史归档中的单元身份曾记录为 `unconfirmed`；本次通过采集器函数、固定 reportName、官方页面列和同日页面样本确认精确单元身份，并更新 catalog 供后续采集留档。不会回写旧 `meta.json`。
