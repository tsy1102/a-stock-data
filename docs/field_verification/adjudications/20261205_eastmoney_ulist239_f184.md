# 2026-12-05 东方财富 Ulist239 f184 释义更正

## 裁决

将 `东财-ulist239(np/get)::f184` 从错误的“换手率%”更正为“主力净占比”，单位仍为 `%`。东方财富页面原词为“主力净比”。字段状态、规范码与来源身份不变；本决定不创建跨源映射，也不延伸到其他接口中的同号字段。

## 证据

- 官方页面：[东方财富个股资金流向（600519）](https://data.eastmoney.com/zjlx/600519.html)，资金流图区明确显示“主力净比”。
- 原始路径对照：[全样本对照报告](../research/20261205_eastmoney_daykline_ulist239_crosswalk.md)及[逐行 CSV](../research/20261205_eastmoney_daykline_ulist239_crosswalk.csv)。
- 目标数据日为 2026-12-03、2026-12-04。20 只股票各两日，Ulist239 `f184` 与 Push2His 日资金流 `/api/qt/stock/fflow/daykline/get` 的 `f57` 共 40/40 精确一致；Ulist239 `f184` 与同响应的换手率 `f8` 共 40/40 不同。整份对照覆盖 520 个字段值，520/520 精确吻合，未发现反例。
- 对照报告 SHA-256：`88649CE0AC0EFD7025821E30A811C8EC946C2C2358971C15468520A152604161`。
- CSV SHA-256：`8A3A7984EA4EB84D84EDA31B38E61114F946D5D48C826523DAADCFC6D56FAA6B`。

结论仅针对 `东财-ulist239(np/get)::f184`。采集路径、逐样本值、来源日期与证据哈希均在对照报告中保留。
