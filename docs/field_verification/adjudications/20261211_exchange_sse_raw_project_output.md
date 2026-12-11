# `沪深交易所::sse_raw` 项目输出路径裁决

日期：2026-12-11。精确对象：`沪深交易所::sse_raw`。

将该身份标为 `disproved / project_derived_capture_output`。`_fetch_official_dragon_tiger()` 读取上交所响应键 `fileContents`，再以换行拼接生成本地 `sse_raw`；采集器将这个封装输出写入 `raw_exchange.json`。因此 `sse_raw` 不是上游独立响应键，退出默认未知字段队列。该决定不否定文本输出的排障用途，也不推断空值以外的正文语义。

保留期内仅有 2026-12-04 一批成功、零错误的 `raw_exchange` 归档，且 `sse_raw` 为空字符串；响应日期与 meta 来源日期一致。完整路径、状态、SHA-256 和结构计数见[第 151 轮研究报告](../research/20261211_exchange_sse_raw_round151.md)及[逐批清单](../research/20261211_exchange_sse_raw_manifest_round151.csv)。本裁决只改变这一完整身份；不创建映射，不修改其他来源中的同名路径。
