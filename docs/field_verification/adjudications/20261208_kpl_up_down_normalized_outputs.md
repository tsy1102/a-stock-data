# KPL `zt_num` / `dt_num` 归一化输出字段核验

复核日期：2026-12-08。本裁决只确认 `market_sources.kpl_up_down` 中两个归一化输出字段与已核验原始键的关系，以及其继承的计数角色；不确认 `MoodNumCount` 的来源日期、证券全集或市场范围。

## 精确路径和既有语义

`stock_common/sc_kpl.py::get_kpl_up_down()` 保存 `__raw_response__.list` 并执行以下转换：

| 原始响应键 | 归一化输出 | 项目转换 | 继承的 canonical / 含义 |
| --- | --- | --- | --- |
| `kpl_up_down.__raw_response__.list.ZTJS` | `kpl_up_down.zt_num` | `int(lst.get("ZTJS") or 0)` | `kpl_market_limit_up_count`；开盘啦市场情绪端点的涨停股票家数 |
| `kpl_up_down.__raw_response__.list.DTJS` | `kpl_up_down.dt_num` | `int(lst.get("DTJS") or 0)` | `kpl_rise_fall_limit_down_stock_count`；开盘啦市场情绪端点的跌停股票家数 |

原始键的精确来源路径及释义此前已分别在[第 111 轮 KPL 子路径裁决](20261127_market_sources_kpl_mirrors.md)和[MoodNumCount 原始计数裁决](20261128_kpl_moodnumcount_counts_evidence.md)中核验。这里将相同 canonical 和计数单位补到字典中的归一化输出身份，不新增跨源 `mappings`，也不把聚合采集器 `market_sources` 整体定性为单一上游来源。

开盘啦官方产品说明将涨跌家数和涨停表现列为市场情绪组成部分，并将涨停、跌停列为市场情绪股票列表类别：[市场情绪产品说明](https://www.kaipanla.com/article/39873)、[市场情绪指标股说明](https://www.kaipanla.com/article/37451)。这些页面支持产品层的计数角色，不是 `MoodNumCount` 的官方 API 键级 schema；本次也没有把产品说明扩大解释成接口口径或数据日期契约。

## 合格样本与时段检查

仅用本地保留归档，没有发起网络采集、补采、健康探测、缓存刷新或行情接口请求。逐批记录见[审计 CSV](../research/20261208_market_sources_kpl_up_down_normalization_audit.csv)，其中包含 raw/meta 哈希、KPL 子接口自己的 `collector_started_at`、请求目标日、`source_as_of_date`、原始响应状态和转换前后值。

- 原有 25 个成功 `MoodNumCount` raw 响应中，仅 8 批具有精确的 `market_sources.kpl_up_down` 子接口采集时刻；8 批都在北京时间 15:00 后，接口单元状态为 `ok`，原始 `errcode=0`。
- 这 8 批的 `ZTJS → zt_num` 和 `DTJS → dt_num` 均为 8/8 精确相等。
- 其余 17 批没有逐接口采集时刻。虽然全局 `run_datetime` 可见，但按现行规则不以全局时间替代接口时间，故全部排除；更早的 2026-10-15 旧归档没有可用的 `MoodNumCount` 原始键，也不纳入比较。
- 8 批的 `source_as_of_date` 均为空。`requested_data_date` 只表示采集器请求目标，不作为上游实际数据日期；本裁决不把目录日、请求目标日、同文件其他端点的日期标签或事后报告时间继承给 `MoodNumCount`。

本批原始—归一化比较仅用于确认代码映射，没有把重复批次当作独立来源或独立语义证据。两个字段的计数角色沿用已核验原始键的来源内定义；证券范围、交易所覆盖、涨跌幅规则、精确刷新时点和实际数据日期仍未确认。

## 结论

- `市场源(market_sources)::zt_num`：确认是已核验 `ZTJS` 原始计数的整数归一化输出，canonical 为 `kpl_market_limit_up_count`，单位“只”。
- `市场源(market_sources)::dt_num`：确认是已核验 `DTJS` 原始计数的整数归一化输出，canonical 为 `kpl_rise_fall_limit_down_stock_count`，单位“只”。
- 不建立跨来源映射，不修改来源血缘、采集路由、限流、缓存、时效策略或 raw 历史；不将盘中取得的资料用于定案。
