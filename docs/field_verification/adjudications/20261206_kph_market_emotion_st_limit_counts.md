# 2026-12-06 开盘红 KPH 涨跌停 ST 拆分字段来源内实证

复核人：Codex；复核日期：2026-12-06。

## 裁决范围

只核验精确来源 `开盘红(Levistock适配)` 的 `market_emotion_kph` 字段 `sjdt`、`stzt`、`stdt`。`开盘啦 KPL`、聚合来源 `市场源(market_sources)` 的同名键均为独立路径，不纳入本裁决；不新增跨源映射。

项目固定依赖 `levistock==0.1.8`。本机安装文件 `levistock/market/market_emotion_kph.py` 的 SHA-256 为 `61374A7D68F057C59DD16F5B66D9055348C8622CF8676F03C4301AD81A8820B6`。该包装代码将 KPH 响应 `info.SJDT`、`info.STZT`、`info.STDT` 映射到同名返回键，并分别标注为“实际跌停（非 ST）”“ST 涨停”“ST 跌停”。[固定版本字段表](https://pypi.org/project/levistock/0.1.8/)与包装代码都属于第三方客户端资料，不是开盘红官方 API schema。开盘红官网公开的[市场情绪产品介绍](https://www.kaipanhong.com/article/39873)说明该功能综合涨跌家数、市场量能、涨停表现、大幅回撤和权重表现，但没有定义这些 API 键。

## 保留样本与一致性

保留边界 `MIN_CAPTURE_DATE=2026-10-15` 之后，此精确 KPH 路径有 3 个成功历史请求样本。三个样本均记录为 `request_parameter_match`、允许请求日期对齐比较，但不允许来源日期比较；响应没有独立回显 `as_of_date`。因此这里的日期仅标作请求日期，不把请求日期当作来源实际数据日，也不把这些数据提升为正式日期合格碰撞样本。

| 请求日期 | `zt` | `sjzt` | `stzt` | `dt` | `sjdt` | `stdt` | 样本检查 |
|:--|--:|--:|--:|--:|--:|--:|:--|
| 2026-10-23 | 84 | 82 | 2 | 7 | 6 | 1 | `zt=sjzt+stzt`；`dt=sjdt+stdt` |
| 2026-11-04 | 121 | 118 | 3 | 10 | 10 | 0 | 两个拆分关系均成立 |
| 2026-11-17 | 37 | 37 | 0 | 77 | 67 | 10 | 两个拆分关系均成立 |

三批的 raw、validation 与 meta SHA-256 均在[留存 KPH 计数审计表](../research/20261128_kph_market_emotion_counts_audit.csv)逐行登记，并在本次复算时与文件字节核对一致。`stzt` 还可由此前已定案的 KPH `zt` 与 `sjzt` 求差，三个样本的残差均与原始 `stzt` 相同。对于 `sjdt`/`stdt`，三批只证明两个字段值共同构成 KPH `dt` 总数；拆分角色来自固定版客户端标签及响应键映射，方程本身不独立证明 ST 识别方式。

## 定案结论与边界

| 完整来源路径 | 定案含义 | 单位 |
|:--|:--|:--|
| `开盘红(Levistock适配)::sjdt` | KPH `market_emotion_kph` 返回的非 ST 跌停股票计数 | 只 |
| `开盘红(Levistock适配)::stzt` | KPH `market_emotion_kph` 返回的 ST 涨停股票计数 | 只 |
| `开盘红(Levistock适配)::stdt` | KPH `market_emotion_kph` 返回的 ST 跌停股票计数 | 只 |

这是对 KPH 精确字段角色的来源内定案，证据强度为第三方固定版字段说明、原始响应键映射和三批来源内总数拆分一致性；没有找到开盘红公开 API 键级 schema，也没有获得逐股票 ST/涨跌停名单来独立复算各子计数。定案不宣称证券全集、ST 分类名单与调整时点、涨跌停规则、统计时点、官方业务公式或与其他平台的数值等价。`KPL` 与 KPH 不同源，不因代码相似或总数关系建立映射。

机器决定见同目录 `20261206_kph_market_emotion_st_limit_counts.json`；三批原始数据及哈希见[审计 CSV](../research/20261128_kph_market_emotion_counts_audit.csv)。
