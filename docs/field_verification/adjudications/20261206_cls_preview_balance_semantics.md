# 2026-12-06 CLS 预测量能字段来源内实证证据

复核人：Codex；复核日期：2026-12-06；官网核验时间：2026-12-06 Asia/Shanghai。

## 精确路径与上游描述

审查对象是复合来源 `市场源(market_sources)` 中财联社子响应 `raw_market_sources.json → cls_market_emotion` 的两个完整路径：`preview_balance` 和 `preview_balance_change_px`。项目适配器 `get_cls_market_emotion()` 调用锁定依赖 `levistock==0.1.8` 的 `market_emotion_cls()`，底层请求财联社 `https://x-quote.cls.cn/v2/quote/a/stock/emotion`，并把这两个同名响应键原样返回。

固定版本的 [Levistock 实现与字段说明](https://github.com/fleetinglife/levistock/blob/808d8187a6dd2a781dc51efeb1581f35d68e66c7/levistock/market/market_emotion_cls.py)将 `preview_balance` 说明为“今日预测量能”，将 `preview_balance_change_px` 说明为“预测量能较上日变化”；实现分别从响应体同名键读取并原样输出。该仓库是客户端包装层，不是财联社 API 的正式字段合同，因此将其标签作为上游字段释义线索，并用财联社自身的收盘报道和项目响应值验证。旧登记中的“盘前余额/盘前余额变化价”既误把量能写成余额，也把字段限定成盘前，现予纠正。

注册表应用前还审查了矩阵基线：旧的 raw 名称 `preview_balance` 和 `preview_balance_change_px` 分别被矩阵列在 TDX F10 与财联社名下；当前逐源字段注册表中只有 CLS 对应路径，没有相应 TDX 活动字段记录。本裁决把两个 CLS 路径改用精确的 CLS canonical，并从旧 raw 名称下移除 TDX 与 CLS 两组历史投影，改由新 canonical 保留 CLS 来源。此举消除同名导致的跨源聚合，不表示 TDX 与 CLS 同源、对应或可替代，也不否认其他未登记 TDX 数据可能存在。

## 留存样本与逐日官方核对

按 `MIN_CAPTURE_DATE=2026-10-15` 扫描全部 31 份包含两个精确路径的 CLS 原始响应。每份元数据都记录采集市场阶段为 `closed`；两个字段均为原始字符串，并且：

- `preview_balance == shsz_balance`：31/31，逐字符相同；
- `preview_balance_change_px == shsz_balance_change_px`：31/31，逐字符相同；
- 同日财联社官方收盘报道日期锚：31/31。前 26 条报道、显示精度和原始材料已在[成交额字段逐批审计表](../research/20261128_cls_shsz_turnover_sample_audit.csv)留档；新增 11 月 30 日至 12 月 4 日的五条收评也逐项确认成交额与正负变化额：

| 数据日 | `shsz_balance` / 官方收盘成交额 | `shsz_balance_change_px` / 官方变化额 | 财联社同日官方收评 |
|:--|:--|:--|:--|
| 2026-11-30 | 2.32 万亿 | +3239 亿 | [每日收评](https://www.cls.cn/detail/2548337) |
| 2026-12-01 | 1.9 万亿 | -4242 亿 | [收评](https://m.cls.cn/detail/2549443) |
| 2026-12-02 | 1.82 万亿 | -813 亿 | [收评](https://www.cls.cn/detail/2550645) |
| 2026-12-03 | 1.63 万亿 | -1900 亿 | [收评](https://m.cls.cn/detail/2551856) |
| 2026-12-04 | 2.02 万亿 | +3950 亿 | [每日收评](https://api3.cls.cn/share/article/2553224?app=&os=ios&sv=833) |

完整 31 行的采集阶段、目录/运行日期、原始值、官方报告链接及 raw/meta SHA-256 见[本裁决样本清单](20261206_cls_preview_balance_samples.csv)。两项已验证的 `shsz_balance` 字段证据见[2026-11-28 CLS 成交额裁决](20261128_cls_shsz_turnover_semantics.md)。这里只用 CLS 自身收评核对该 CLS 路径，不建立跨提供方映射或接口替代关系。

## 裁决与边界

- `preview_balance`：确认是 CLS 情绪响应中的**当日预测量能/成交额文本**，不是“余额”。保留期 31 个收盘观察均与同响应的实际成交额路径 `shsz_balance` 逐字相同；31 个同日收评也支持该收盘值。单位记录为接口原样显示的“万亿元文本”。
- `preview_balance_change_px`：确认是 CLS 情绪响应中的**预测量能较上一交易日变化额文本**，不是价格字段。保留期 31 个收盘观察均与同响应的实际变化额路径 `shsz_balance_change_px` 逐字相同；31 个同日收评支持变化方向与金额。单位记录为保留符号和原样字符串的“亿元文本”。
- 收盘时相同不表示两个 API 路径可以合并：`preview_*` 与 `shsz_*` 在收盘前可能有不同值和更新过程，本项目没有盘前/盘中样本可比较。故确认其上游预测字段角色及收盘观察，**不确认预测公式、准确率、刷新频率、收盘前何时收敛或可替代性**。
- 财联社响应没有提供可用的来源业务日期；日期由逐日官方收评对照见证，不由目录名、采集运行日或市场阶段推定。本裁决不新建日期继承规则。