# 2026-11-27 开盘啦 RiseFallAnalysis 自然涨停与曾跌停字段定案

## 裁决范围

只裁决 `市场源(market_sources)::zt_natural` 和 `::dt_ever`。两者的精确原始响应路径为 `raw_market_sources.kpl_broken_ratio.__raw_response__.info[0][2]` 与 `[3]`；适配器分别归一化为 `market_sources.kpl_broken_ratio.zt_natural` 与 `.dt_ever`。它们是 `market_sources` 聚合容器中的 KPL `RiseFallAnalysis` 子接口字段，不代表整个容器的来源身份。本轮未运行采集，也未将同源字段映射到其他来源。

## 官方产品定义与接口位置核对

- 开盘啦[官方市场情绪说明](https://www.kaipanla.com/article/37451)（网页访问：2026-11-27 03:23 Asia/Shanghai；文章发布于 2025-04-29）说明，“市场情绪”的当日股票列表分为竞价、涨停、炸板、跌停、自然涨停（非一字板）和曾跌停等类别，并说明各类别数量用于对比。该页面是产品功能定义，不是 `RiseFallAnalysis` 的官方 API 键级 schema；它没有披露曾跌停类别的纳入窗口、筛选阈值或完整证券名单。
- 项目 [`get_kpl_broken_ratio()`](../../../stock_common/sc_kpl.py) 请求 `RiseFallAnalysis` / `HomeDingPan`，将 `info[0][2]`、`info[0][3]` 分别归一化为 `zt_natural`、`dt_ever`；[`capture_field_probe.py`](../../../scripts/capture_field_probe.py) 将原始响应保存在 `market_sources.kpl_broken_ratio`。
- 社区[接口逆向文档](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.md#L590-L640)记录了与项目相同的 KPL `apphwshhq`、`a=RiseFallAnalysis`、`c=HomeDingPan` 路径，并把位置 2/3 标注为自然涨停/曾跌停。它不是开盘啦官方契约，只作为独立客户端对位置映射的技术交叉核对；字段语义仍以开盘啦官方产品分类和项目保留 raw 一并判断，不把社区注释称作官方字段定义。

## 保留样本审计

按 [`MIN_CAPTURE_DATE`](../../../scripts/capture_retention.py)（2026-10-15）扫描已有归档，没有发起新采集。共有 25 个目录保存 `raw_market_sources.json`；其中 24 批含成功且完整的 `RiseFallAnalysis.__raw_response__.info[0]`，覆盖 24 个不同响应日期标签（2026-10-16 至 2026-11-26）。2026-10-15 旧格式没有原始响应数组，排除在位置映射比较之外。

[逐批审计 CSV](../research/20261127_kpl_natural_ever_down_audit.csv)保存每批 `raw_market_sources.json` 与 `meta.json` 的 SHA-256；CSV 规范 LF SHA-256：`d98bd5e31ca18d5170bfb61a19b76b21153896d2968ebce2d3c07d2ebf2a226f`。结果：

| 核对项 | 结果 |
|:---|---:|
| `zt_natural` 归一化值与 `info[0][2]` 一致 | 24/24 |
| `dt_ever` 归一化值与 `info[0][3]` 一致 | 24/24 |
| 两字段均为非负整数 | 各 24/24 |
| `zt_natural` 不大于同批总涨停数 `zt` | 24/24 |
| 响应日期标签与同批 `meta.data_date` 文本相符 | 24/24 |

响应日期仅作为同一响应的标签一致性检查，不据此确认 `as_of_date`，也不向其他端点继承日期。样本验证的是项目确实按稳定位置保存两个数值且未出现反例；它本身不独立决定位置的业务标签。

## 定案结论与边界

- `市场源(market_sources)::zt_natural`：KPL `RiseFallAnalysis` 市场情绪当日股票列表中“自然涨停（非一字板）”类别的股票数；单位“只”。
- `市场源(market_sources)::dt_ever`：KPL `RiseFallAnalysis` 市场情绪当日股票列表中“曾跌停”类别的股票数；单位“只”。不扩展解释其具体触及时段、计入窗口、价格阈值或筛选规则，因为公开资料没有给出这些算法细节。
- 两项均是来源内语义定案，E3 只是 registry 兼容证据标记；不要求跨源 L1/L1-U，不新增 `mappings`，也不把数值相同的其他接口自动认作同义。
- 裁决不改变采集、报告口径、缓存、日期策略或个股名单。名单级筛选算法仍属未披露范围；若未来出现与官方类别直接冲突的留存证据，应按完整来源路径复核。
