# 2026-11-27 开盘啦 RiseFallAnalysis 计数字段来源内定案

## 裁决范围

只裁决 `市场源(market_sources)::zt`、`::dt` 与 `::broken_num`。它们在采集文件中的精确子路径分别是 `raw_market_sources.kpl_broken_ratio.zt`、`.dt` 与 `.broken_num`；本次不把结论推广到 `market_sources` 的其他子接口，也不把聚合容器登记为独立数据源。

本轮没有运行采集。样本仅取 [`MIN_CAPTURE_DATE`](../../../scripts/capture_retention.py)（2026-10-15）及之后已留存归档。字段逐批审计及 raw/meta SHA-256 见[审计 CSV](../research/20261127_kpl_rise_fall_count_audit.csv)，规范 LF SHA-256：`f684e5ae615c775731f4a24af7aab4173cf1fc5462348eee1c9d8064bba3e996`。

## 来源路径与官方产品证据

- [`stock_common/sc_kpl.py`](../../../stock_common/sc_kpl.py) 的 `get_kpl_broken_ratio()` 请求 KPL `RiseFallAnalysis`（`a=RiseFallAnalysis`、`c=HomeDingPan`），把响应 `info[0]` 的位置 `[0]`、`[1]`、`[5]` 分别解析为 `zt`、`dt`、`broken_num`；[`capture_field_probe.py`](../../../scripts/capture_field_probe.py) 将该结果写到 `market_sources.kpl_broken_ratio`。
- 开盘啦[官方市场情绪说明](https://www.kaipanla.com/article/37451)（访问：2026-11-27 02:36 Asia/Shanghai）说明“市场情绪”的股票列表包含“涨停”“炸板”“跌停”等类别，并明确展示涨停数、跌停数和炸板数的比较示例。该官方说明支持产品层类别语义，但没有公布 `RiseFallAnalysis` 的 API 键级 schema、各类别筛选阈值或接口列位置；列位置来自本项目适配器，不能描述成官方 API 文档。
- 项目 `source_lineage.json` 将 `市场源(market_sources)` 定义为聚合采集容器。本次只针对 `kpl_broken_ratio` 这一 KPL 子接口下的字段，未推断其他 `market_sources` 路径的提供方或含义，也未创建跨源 `mappings`。

## 留存样本与结果

保留期内有 25 个目录包含 `raw_market_sources.json`。其中 24 批有成功且可复核的 `RiseFallAnalysis.__raw_response__.info[0]`，日期标签各不相同，覆盖 2026-10-16 至 2026-11-26；2026-10-15 的旧格式只有归一化结果，没有 raw response，故排除。24/24 响应日期文本与对应 `meta.data_date` 一致；该字段仍是响应日期标签，不作为 `as_of_date` 或其他端点的日期继承锚。

| 路径字段 | 响应位置 | 关键留存核对 | 定案含义 | 单位 |
|---|---:|---|---|---|
| `zt` | `info[0][0]` | 归一化值与 raw 位置 24/24 相同；与同批 KPL `kpl_up_down.zt_num`、`raw_kpl.row_count` 均 24/24 相同；与 `kpl_sentiment.ztjs` 在成功的 23/24 批相同，另一批该端点失败而非反例 | KPL `RiseFallAnalysis` 对应市场当日涨停股票数 | 只 |
| `dt` | `info[0][1]` | 归一化值与 raw 位置 24/24 相同；与同批 KPL `kpl_up_down.dt_num` 24/24 相同 | KPL `RiseFallAnalysis` 对应市场当日跌停股票数 | 只 |
| `broken_num` | `info[0][5]` | 归一化值与 raw 位置 24/24 相同；其作为炸板类别计数与官方“炸板”列表及计数说明相符 | KPL 市场情绪中“炸板”类别的股票数；官方资料未披露类别纳入阈值，结论不延伸到具体筛选算法 | 只 |

`info[0][4]` 的 `broken_ratio` 在 24/24 批次满足 `ROUND_HALF_UP(broken_num / (zt + broken_num) × 100, 4)`。这支持该接口比例与“封住涨停数 + 炸板数”的关系，但当前注册表的裸码 `市场源(market_sources)::broken_ratio` 不能安全定案：原始输出还存在另一个同名路径 `kpl_up_down.broken_ratio`，24/24 数值均不相等（例如 2026-11-26 分别为 30.8511 与 -4.79）。须先把注册身份拆为完整子路径，再对比例字段单独定案；本次不将它的公式写入比例字段元数据，也不将两个同名路径合并。

## 更新边界与剩余缺口

- 已将三个精确注册字段定为来源内语义；未建立跨源映射，未改采集、报告、日期策略或缓存行为。
- `zt_natural`、`dt_ever` 虽与官方页面的“自然涨停（非一字板）”“曾跌停”分类名称相符，但当前留存样本缺少逐股完整名单或同日官方计数对照，保持未验证。
- `broken_ratio` 的公式关系有 24/24 复算证据，但因同一聚合源下存在两个语义不同的同名响应路径，完整 code path 未拆分前不得定案。
- 适配器目前没有将该接口计数并入五大报告；本轮只完善字段字典和证据，不改变报告口径。
