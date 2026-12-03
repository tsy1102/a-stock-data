# 2026-12-03 复合市场采集器 KPL `day` 字段核验

## 裁决范围

本次仅核验 `市场源(market_sources)::day`。同名的 `同花顺-fuyao::day` 是另一条独立来源记录，不纳入本次结论；不建立跨源映射，也不将日期标签登记为来源实际数据日或日期继承锚。

`capture_catalog.py` 将 `market_sources.kpl_sentiment` 单独登记为 `stock_common.get_kpl_market_sentiment`，输出容器为 `kpl_sentiment`。`collect_market_sources()` 对该适配器开启 raw 响应留存；`stock_common/sc_kpl.py` 从 `ChangeStatistics.info[0].Day` 读取原始值，并将其原样复制为 `kpl_sentiment.day`。适配器文档和既有 KPL 裁决均将此值限定为响应日期标签，不代表 `as_of_date`。

## 保留样本核查

审计范围为 `MIN_CAPTURE_DATE=2026-10-15` 至 2026-12-03，30 个同时具备 `meta.json` 和 `raw_market_sources.json` 的保留目录；目录日期均与 `meta.data_date` 一致。审计逐个遍历完整 JSON 树，并保存 raw/meta SHA-256，详见[逐目录路径审计表](../research/20261203_market_sources_day_path_audit.csv)。该表 SHA-256：`0e14162051a3b44c1e22ea560dd0caacab7c26d6563cac42863d19e36259bd20`。

| 检查项 | 结果 |
| --- | ---: |
| 根级 `day` / `Day` 路径 | 0 / 30 |
| 归一化 `kpl_sentiment.day` 路径 | 29 / 30 |
| 原始 `kpl_sentiment.__raw_response__.info[0].Day` 路径 | 28 / 30 |
| 原始 `Day` 与归一化 `day` 同批比对 | 28 / 28 相等 |
| 反例 | 0 |

排除的两个目录有明确原因：2026-10-15 保留归一化值但没有原始响应留存；2026-10-26 的市场采集为 partial，KPL 情绪接口未返回可比较值。较早 18 个目录没有子接口级状态元数据；它们只有在原始响应路径和值实际存在时才参与对比。较新的 12 个带子接口状态记录均为 `ok`。

小写路径全集只有 `kpl_sentiment.day`，原始大写路径全集只有 `kpl_sentiment.__raw_response__.info.[0].Day`；完整路径树中没有 `market_sources.day` 或根级 `Day`。本结论依赖同一响应内的精确代码映射与样本对比，不以目录日期代替业务日期。

## 定案

`市场源(market_sources)::day` 表示 KPL `ChangeStatistics` 响应附带的统计日期标签（`YYYY-MM-DD`），由原始 `info[0].Day` 原样复制到归一化路径 `kpl_sentiment.day`。它只确认响应返回的日期文本，不单独证明数据所对应的交易日，不作为来源 `as_of_date`，也不向同文件的其他字段继承日期。

此结论仅针对 `market_sources.kpl_sentiment.day`。不改变 `同花顺-fuyao::day`，不推断市场源整体的单一提供方身份，不修改采集路由、缓存或 `temporal_policy.json`。KPL `Day` 的来源内日期标签边界沿用[既有 KPL 裁决](20261124_kpl_market_sentiment_fields.md)和[复合采集器路径裁决](20261127_market_sources_kpl_mirrors.md)。

## 复核路径

- [`scripts/capture_catalog.py`](../../../scripts/capture_catalog.py)：子接口身份及输出容器。
- [`scripts/capture_field_probe.py`](../../../scripts/capture_field_probe.py)：独立调用与 raw 留存。
- [`stock_common/sc_kpl.py`](../../../stock_common/sc_kpl.py)：原始 `Day` 到归一化 `day` 的直接复制。
- [逐目录路径与 SHA-256 审计表](../research/20261203_market_sources_day_path_audit.csv)。
- [KPL 来源内日期标签裁决](20261124_kpl_market_sentiment_fields.md)。
- [复合采集器 KPL 路径裁决](20261127_market_sources_kpl_mirrors.md)。
