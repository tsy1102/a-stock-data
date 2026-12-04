# 2026-12-04 Fuyao 龙虎榜采集契约与修复

## 官方接口契约

同花顺 Fuyao 官方 REST 端点为 `GET /api/a-share/special-data/dragon-tiger-list`。查询参数是 `date=yyyy-MM-dd` 和 `board_type=all|org|hot_money`；成功响应的 `data` 包含 `trade_date`、`count`、`stock_count`、`stock_items[]` 和 `hot_money_items[]`。其中 `data.trade_date` 是响应确认的实际查询交易日。接口不定义 `trade_date` 请求参数，也没有 `limit` 参数。核验日期为 2026-12-04，见[官方龙虎榜工具页](https://fuyao.aicubes.cn/docs/mcp/tools/get_a_share_special_data_dragon_tiger_list/)。

官方热股榜端点为 `GET /api/a-share/special-data/hot-stock-list`。`period=hour` 选择小时级榜单，响应为 `data.item[]`；字段表将 `rank` 定义为当前排名。项目调用 `get_fuyao_hot_list("hour")`，适配器从 `data.item` 取列表，采集器将返回条目保存到 `market.hot_list_hour[]`。该接口回显的是组装时间戳，不是已确认的行情交易日；本轮只据官方契约定来源内释义，不将其样本当作有来源日期的正式碰撞输入。见[官方热股榜 REST 文档](https://fuyao.aicubes.cn/docs/api-reference/hot-list-data/)（本轮在线核验于 2026-12-04）。

## 旧采集路径缺陷

旧 `get_fuyao_dragon_tiger()` 将 `trade_date` 作为查询参数发送，并通过通用 `_items()` 只提取 `data.item`。龙虎榜实际返回的是 `data.stock_items` / `data.hot_money_items`，所以适配器把真实响应解析成空列表。旧采集器还将结果截断为前 60 条，并把不存在的 `limit=60` 写入采集证据。`collector_invoked=true` 与 `status=empty` 只说明调用过适配器并得到空的归一化结果，不能说明官方接口无数据。

修复新增保留完整信封的 `get_fuyao_dragon_tiger_envelope(date, board_type)`；旧 list 接口改为使用正确参数并返回完整 `stock_items`，保持原调用签名。每日采集保存完整 `data` 对象，不再做 60 条截断；采集证据只记实际发送的 `date` 和 `board_type`。响应 `data.trade_date` 单独写入龙虎榜单元的 `source_as_of_date`。碰撞引擎只允许该响应日期作用于 `stock_items[]`、`hot_money_items[]` 及其 `rows[]`，并拒绝缺日期、未来日期、非交易日或超出窗口的记录；其他 Fuyao 市场路径不继承该日期。

## 修复后样本与字段裁决

2026-12-04 只补采 `fuyao.dragon_tiger` 一个接口单元。目录目标日与响应 `trade_date` 均为 2026-12-04，`board_type=all`，单元状态为 `ok`；响应有 84 条 `stock_items`、76 只去重股票和 0 条 `hot_money_items`。重复的股票行对应不同上榜区间，完整保留，不按唯一股票数截断。最新 `raw_fuyao.json` SHA-256 为 `ed767fde92e3c48fbda10e044462e290b1e6ab8e0c72836478b5755a14594f37`，配套 `meta.json` SHA-256 为 `312e59b7813427e0388df5d3916073aa214d9d766cbaf46bb0f6eda18d39cf82`。

保留期内、Fuyao 来源状态为 `ok` 且 `meta.data_date` 与目录名一致的 `raw_fuyao.json` 全路径扫描，共找到 1 个包含 `rank` 的合格采集批次：`20261204/market.hot_list_hour.[].rank`，30 条整数观测。该批次只用于核实项目路径和样本形态。官方契约已明确该字段释义，因此将 Fuyao 专属路径裁定为 `fuyao.hot_list_hour.rank`，单位“名次”；不创建任何其他来源的映射，也不把小时榜观测日期认作已确认。

项目容器 `market.dragon_tiger` 是 `CAPTURE_UNIT_CATALOG.output_paths` 中的适配器输出路径。龙虎榜上游业务记录位于容器内的 `stock_items[]`、`hot_money_items[]`，故裸路径 `同花顺-fuyao::dragon_tiger` 按 `collector_output_container` 退出字段破解；这一裁定不排除或重命名容器内的任何叶字段。
