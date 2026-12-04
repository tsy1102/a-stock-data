# 2026-12-04 开盘红 KPH `flat` 平盘计数字段来源内实证

本裁决只处理 `开盘红(Levistock适配)::flat`。它确认精确适配路径返回平盘股票计数，不确认 KPH 官方 API 字段契约、完整统计总体或其他来源的等价字段。

## 裁决

| 精确来源路径 | 释义 | 单位 | 结果 |
|---|---|---|---|
| `开盘红(Levistock适配)::flat` | 开盘红 KPH `market_emotion_kph` 返回的平盘股票计数；仅确认此精确适配路径的字段角色，不定义 KPH 官方字段契约、统计证券范围或判平阈值。 | 只 | `verified_by_empirical_addendum`，E3 来源内实证 |

不建立 `mappings`，不把 Levistock 登记为独立数据源，不合并 KPH 与 KPL，也不将公开页面纳入项目的同源碰撞配对。

## 字段映射与样本

- 项目固定依赖 `levistock==0.1.8`。已安装包装文件 `levistock/market/market_emotion_kph.py` 的 SHA-256 为 `61374A7D68F057C59DD16F5B66D9055348C8622CF8676F03C4301AD81A8820B6`。该文件将 `info.get("0", 0)` 转为输出键 `flat`，文档标签为“平盘股票数”。这是第三方包装层映射，不是开盘红官方 API schema。
- 保留期内有三条 `market_emotion_kph` 历史请求记录，精确请求路径、raw/meta/validation 哈希和日期资格见[逐批审计 CSV](../research/20261128_kph_market_emotion_counts_audit.csv)。KPH 响应没有可用于确认来源实际数据日的 `as_of_date`；三条记录均为 `request_parameter_match`，可用于请求日期对齐的语义核验，但 `eligible_for_date_comparison=false`，不作为正式交易日碰撞样本。

| 请求日期 | KPH `flat` | 同日公开页面 | 公开数值 | 对照 |
|---|---:|---|---:|---|
| 2026-10-23 | 137 | [RXData 市场统计](https://www.rxdata.vip/stats/2026-10-23) | 平盘 137 | 相同。该页同时报告 5572 只纳入统计；只比较平盘计数，不据此认定总体相同。 |
| 2026-11-04 | 125 | [东方财富财富号作者复盘](https://caifuhao.eastmoney.com/news/20261104200856312176810) | 平盘 125 | 相同。该内容是作者发布的复盘，不是东方财富官方字段定义。 |
| 2026-11-17 | 128 | [打板客网市场分布](https://www.dabanke.com/index-20261117.html) | 平盘 128 | 相同。该页标注沪深京 A 股、含 ST 收盘数据；未证明其总体与 KPH 完全相同。 |

三次请求对齐样本均与各自页面的“平盘”计数精确相同；0 个反例。样本原始值、公开证据 URL 和此前发现的其他字段差异均保留在逐批审计 CSV 中。这里的精确相同支持 `flat` 的字段角色，不证明两侧使用相同证券总体、同一零变动阈值或相同 ST/停牌处理。

## 证据边界

- 已查阅[开盘红官网](https://kaipanhong.com/)及固定版本的[Levistock 文档](https://pypi.org/project/levistock/0.1.8/)。官网没有找到 `market_emotion_kph` 的键级 API 字典；第三方包装文档及本地代码只用作接口路径和输出键定位。三个公共页面提供同日公开统计，不是 KPH 官方合同，也不是官方统计说明。
- KPH 样本的实际数据日期、市场/证券总体、平盘阈值、北交所范围、ST 与停牌处理、页面刷新时间均未由 KPH 响应确认。不得把请求日当作实际来源数据日，不得据此建立 KPH 与其他平台间的等价或映射。
- 裁决只把精确路径从未知语义移出破解目标。`sjdt`、`stdt`、`stzt`、涨跌幅分布、金额和情绪文字等路径不在本次范围内，继续按各自的证据状态处理。
