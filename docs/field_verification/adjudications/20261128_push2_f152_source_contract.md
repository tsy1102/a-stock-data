# Eastmoney `stock/get::f152` 官方格式器契约裁决

核验日期：2026-11-28。目标为精确路径 `东财-push2(stock/get)::f152`。本裁决撤销该路径的候选状态；不恢复历史 `f152 ↔ ulist::f1` 关系，也不建立跨接口映射。

## 官方前端证据

东方财富官方个股行情页加载 [官方 `vendor.js`](https://quote.eastmoney.com/newstatic/build/vendor.js)。本次核验版本为 2026-11-28 获取的 UTF-8 内容，SHA-256：`504cabef35a0f41ceb8ab4905c911ad317f47e36eabf82e3775bed30acc6d683`。

- 官方行情格式映射模块（bundle module 3144）将 `f152` 放入涨跌幅等 `QuoteItem` 的字段列表，并把响应中的 `f152` 传入数值格式器。
- 官方行情请求模块（bundle module 3317）从同一 `QuoteItem` 字段映射生成 `fields`，请求 `api/qt/stock/get`，再使用该映射格式化响应。因此这里的 `f152` 来自 `stock/get` 响应字段本身，不是由项目推测的别名。
- 格式器在精度参数 `t > 0` 时以 `e / 10^t` 生成显示值，并显示 `t` 位小数。`f152` 因而是被这些行情指标共用的十进制缩放/显示精度参数，不是涨跌幅、涨速或其他独立业务数值。

项目 [`collect_push2`](../../../scripts/capture_http_collectors.py) 请求东方财富 `api/qt/stock/get`，使用 `fltt=2` 并原样保存响应 `data`。因此项目 raw 中行情数值已由接口按 `fltt=2` 处理，不应再按 `f152` 手工缩放。

## 项目留存样本

样本汇总见 [`20261128_push2_f152_capture_samples.csv`](../research/20261128_push2_f152_capture_samples.csv)。按 `scripts/capture_retention.py` 的 `MIN_CAPTURE_DATE=2026-10-15` 筛选后，10 个 `push2` 成功批次包含 200 条证券记录，`f152` 为 200/200 存在且均为 `2`。CSV 记录各批 raw 与 meta 的 SHA-256，便于核对本地留存证据。

这些采集目录证明项目精确路径及字段值存在；因来源未提供可用于本项的逐字段实际数据日，且样本值恒定，本项语义依据是官方前端契约，样本不被称为 10 个独立来源交易日，也不单独用于推定语义或日期资格。

## 裁决范围

`东财-push2(stock/get)::f152` 定案为 **行情百分比/比例缩放位数**，单位留空。含义与同为东方财富官方格式参数的 `东财-ulist239(np/get)::f152` 一致，但两条完整路径仍分别按各自接口登记；本决定不创建 `mappings`，也不恢复此前被 B 股样本否定的 `stock/get::f152 ↔ ulist::f1` 关系。`f153`、`f154` 不因本结论自动定案。
