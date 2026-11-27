# Eastmoney `stock/get::f131` 官方字段契约裁决

核验日期：2026-11-28。目标是精确字段身份 `东财-push2(stock/get)::f131`。本裁决只确认该来源路径的市现率 TTM 语义，不依据字段编号建立与其他接口的等价映射。

## 官方前端映射

东方财富官方个股行情页加载[官方 `vendor.js`](https://quote.eastmoney.com/newstatic/build/vendor.js)。本次取得的 UTF-8 bundle 长度为 388,658 字节，SHA-256 为 `504cabef35a0f41ceb8ab4905c911ad317f47e36eabf82e3775bed30acc6d683`。

- 前端标签表将 `市现率TTM` 标为 QuoteItem 246。
- 同一行情字段映射中，QuoteItem 246 的 `fid` 精确为 `f131`，并直接从行情响应读取 `e.f131`。
- 行情请求函数依据所选 QuoteItem 的 `fid` 生成 `fields`，调用东方财富 `api/qt/stock/get`；因此标签与 wire key `f131` 在官方前端中有直接映射。
- [东方财富官方行情页面](https://quote.eastmoney.com/hk/01339.html)将市现率解释为股票价格与每股现金流量的比率。TTM 标签限定该行情指标的 trailing-twelve-month 口径；字典统一沿用已验证的 PCF_TTM 规范含义和“倍”单位。

项目 [`collect_push2`](../../../scripts/capture_http_collectors.py) 请求同一 `stock/get` 接口，字段范围为 `f1`–`f250`，使用 `fltt=2` 并原样保存响应 `data`。项目字段路径可精确追溯至官方响应键 `f131`。

## 留存样本与日期核验

样本明细见 [`20261128_push2_f131_capture_samples.csv`](../research/20261128_push2_f131_capture_samples.csv)。该审计只读取 [`scripts/capture_retention.py`](../../../scripts/capture_retention.py) 保留起点之后的目录：10 个 `push2` 成功目录、200 条股票记录中 `f131` 键 200/200 存在；180 条值为 `"-"`，20 条值为 `2.0`，只来自北交所证券 `920118` 和 `920508` 在十个目录中的重复观察。占位值不按零处理，重复的两只股票也不算独立语义证据。

Push2 的逐源 `as_of_date` 元数据为空，因此不按目录名推日期。字段 `f86` 已验证为 Unix 秒行情时间戳，并在 [`temporal_policy.json`](../temporal_policy.json) 注册为同一证券、同一 `stock/get` 响应行的日期锚。审计发现 10 个目录各自 20/20 条 `f86` 的北京时间日期唯一，并与该目录数据日一致；碰撞器按逐行见证确认来源日期。该规则支持样本日期资格，不代替 f131 的语义证据。

2026-11-28 的本地碰撞报告覆盖 7 个有效交易日，包含 2026-11-24 的 13 条与 2026-11-27 的 20 条 Push2 `f131` 可用记录。因值大多是合法占位，报告没有生成跨源数值候选；这表示当前碰撞样本缺少有效数值覆盖，不与官方字段映射矛盾。报告：[`20261128_collision_report.json`](../20261128/20261128_eastmoney_f131/20261128_collision_report.json)，SHA-256 `4bd2d8108e214cfe0f303deb1767219039a6bb38f07233409c6e44f9ebd80aa0`。

## 裁决范围

`东财-push2(stock/get)::f131` 定案为 **市现率 PCF_TTM（总市值 / 经营现金流 TTM）**，单位为“倍”。该规范语义与已验证的 `东财-ulist239(np/get)::f131` 一致；两条完整来源路径仍分别登记。此裁决不新建跨接口 `mappings`，不把 `"-"` 解释为零，也不据此改动东财请求频率或采集范围。
