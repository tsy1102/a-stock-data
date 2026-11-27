# 同花顺 Fuyao `close_price` 来源契约裁决

裁决 `同花顺-fuyao::close_price` 为 A 股历史 K 线条目的收盘价。官方 API 将该响应字段明确标为“收盘价”；项目适配器使用 `/api/a-share/prices/historical`，从 `data.item[]` 原样返回字段。

按保留起点 2026-10-15 审计了 26 个 `raw_fuyao.json` 快照，未发现 `close_price` 键。该裁决确认官方字段定义和公开适配器映射，不代表项目日常采集过该路径，也不作为数值碰撞锚。字段单位、默认复权口径、来源日期和更新频率仍未知；没有建立跨源映射。

聚合的 `close_price` 字段还包含 `Levistock历史未归属` 等独立来源身份；本裁决只验证 Fuyao 来源，不会替其他来源定案。

证据：

- [同花顺 Fuyao 官方 API 文档](https://fuyao.aicubes.cn/llms-full.txt)：`GET /api/a-share/prices/historical` 的 `PriceBarItem.close_price` 定义为收盘价。
- [`stock_common/sc_fuyao.py`](../../../stock_common/sc_fuyao.py)：`EP_KLINE` 指向该端点，`get_fuyao_kline` 返回 `_items(_fuyao_raw(...))`。
- [保留期逐批路径审计](../research/20261128_fuyao_close_price_capture_path_audit.csv)：26 个 raw 文件，0 个 `close_price` 键；规范 LF SHA-256 `0b7a19176bd4511b7ec4547f804315d78ee27e2f6ed0a4e1d7c2f2a743f8d577`。
