# Eastmoney fflow dayline / Ulist239 对照复核（2026-12-05）

## 样本与接口范围

- `get_history_bill` 直连 `push2his.eastmoney.com/api/qt/stock/fflow/daykline/get`，请求 `fields2=f51,...,f63`，20/20 股票成功。
- `get_today_bill` 直连 `push2.eastmoney.com/api/qt/stock/fflow/kline/get`，20/20 股票成功；所有分钟行均为 6 列（f51–f56），不将其套用为日线 schema。
- 请求时间（北京时间）：历史日线 2026-12-05T18:37:57+08:00 至 2026-12-05T18:39:14+08:00；分钟线 2026-12-05T18:39:14+08:00 至 2026-12-05T18:40:34+08:00。
- 日线分别取 2026-12-03 与 2026-12-04；各日期 20/20 个证券的逐记录 `f297` 与 Ulist 目标日一致。
- 日线字段匹配：520/520 精确相等；反例：0；每个 f51–f63 字段、每个日期均 20/20。
- Ulist f184 与 dayline f57 精确匹配 40/40；在同一行 f184 与 Ulist f8 不同 40/40，排除“换手率”标签。
- 这是同一家东方财富的不同接口路径交叉印证，不是独立提供方证据，也不证明接口可互换。

## 字段映射

| 日线 f 字段 | klines 列索引 | Ulist239 字段 | 释义 | 单位 | 12/03 | 12/04 |
|:--|--:|:--|:--|:--:|--:|--:|
| f51 | 0 | f297 | 日期/交易日 | YYYY-MM-DD | 20/20 | 20/20 |
| f52 | 1 | f62 | 主力净流入额 | 元 | 20/20 | 20/20 |
| f53 | 2 | f84 | 小单净流入额 | 元 | 20/20 | 20/20 |
| f54 | 3 | f78 | 中单净流入额 | 元 | 20/20 | 20/20 |
| f55 | 4 | f72 | 大单净流入额 | 元 | 20/20 | 20/20 |
| f56 | 5 | f66 | 超大单净流入额 | 元 | 20/20 | 20/20 |
| f57 | 6 | f184 | 主力净占比（官方页面称主力净比） | % | 20/20 | 20/20 |
| f58 | 7 | f87 | 小单净占比 | % | 20/20 | 20/20 |
| f59 | 8 | f81 | 中单净占比 | % | 20/20 | 20/20 |
| f60 | 9 | f75 | 大单净占比 | % | 20/20 | 20/20 |
| f61 | 10 | f69 | 超大单净占比 | % | 20/20 | 20/20 |
| f62 | 11 | f2 | 收盘价 | 元/股 | 20/20 | 20/20 |
| f63 | 12 | f3 | 涨跌幅 | % | 20/20 | 20/20 |

## 证据文件 SHA-256

| 文件 | SHA-256 |
|:--|:--|
| `docs/field_verification/20261204/reference_repository_capture.jsonl.gz` | `8a8f08b7d40af43aab797bda7d160435a71ce3106e5762c84172f8672ae796e4` |
| `docs/field_verification/20261204/reference_repository_capture_summary.json` | `ece62201ec54c8a79ce91781b859f749ac8b005e372e03ce4fb10e59002b29de` |
| `docs/field_verification/20261203/raw_ulist239.json` | `6c48814877789a3e08642c43eaf787e6ab3709bfa8f5fe3fd7fd4165093fcdfb` |
| `docs/field_verification/20261203/meta.json` | `3ddfa2b67ec7d99c0a6e5fc1bc5324a44e62cf9b969d2a9c4546379e9677c7f6` |
| `docs/field_verification/20261204/raw_ulist239.json` | `bc212804280d22b493182ec81dcbb81974fd31d8855fe8ee9c52146e39d99a13` |
| `docs/field_verification/20261204/meta.json` | `d296bbb3704d03af835ef46f5f24c9b7ac5f76376341ab490740bbfecf298b0d` |

## 释义依据与边界

- [东方财富个股资金流向官方页面](https://data.eastmoney.com/zjlx/600519.html)将“主力净流入”与“主力净比”并列展示；历史表含日期、收盘价、涨跌幅及各单类别净额/净占比。f57 与 Ulist f184 在 40/40 对齐样本中数值精确相等。
- 项目参考资料 [`docs/field_source_reference.md` §12.8.2](../../field_source_reference.md) 已确认日线 endpoint 与 `/stock/get` 是不同路径；本次扩展的是该日线端点的直接回包证据。
- 未把 minute `/fflow/kline/get` 的 6 列结构外推至 daily `/fflow/daykline/get`；所有结论严格限于记录的 endpoint、日期和样本。
