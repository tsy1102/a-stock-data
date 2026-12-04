# Fuyao 龙虎榜响应路径与官方字段核验（2026-12-04）

## 结论

保留的 Fuyao `dragon_tiger` 原始采集中，九个曾以裸叶名进入字段基线的键都唯一对应到龙虎榜接口响应。现将注册表 `code` 保留为历史基线叶名，并把完整路径写入 `source_fields.path`。这仅精确化同花顺-fuyao 内的字段身份，不建立跨源映射，也不把这个接口的日期传播给其他 Fuyao 单元。

## 证据

- 官方契约镜像 [`fuyao_api_full.md`](../../verify/fuyao_api_full.md) 的“get_a_share_special_data_dragon_tiger_list”段，定义响应 `timestamp`、`board_type`、`trade_date`、`count`、`stock_count`、`stock_items` 和 `hot_money_items`，并定义记录中的 `concept_list`、`org_net_value`、`hot_money_net_value`。当前官方在线文档入口：[龙虎榜 API](https://fuyao.aicubes.cn/docs/mcp/tools/get_a_share_special_data_dragon_tiger_list/)。
- `scripts/capture_catalog.py` 将 `fuyao.dragon_tiger` 登记为独立采集单元；`scripts/capture_verified_collectors.py` 把适配器返回的官方 `data` 对象放入 `market.dragon_tiger`；`stock_common/sc_fuyao.py` 按该官方接口传入查询日期和榜单类型并保留响应结构。
- 对保留期内 31 份 `raw_fuyao.json` 进行完整 JSON 路径扫描。目标叶名只出现在下表路径，没有发现第二个 Fuyao 端点路径或相同叶名的其他上下文。30 份较早采集未包含该单元；唯一路径样本为 2026-12-04，不据此作跨日数值对撞。
- 2026-12-04 18:37:08（北京时间、收盘后）`fuyao.dragon_tiger` 采集状态为 `ok`，20/20 股票。`meta.data_date=20261204`、单元 `as_of_date=2026-12-04`、响应 `trade_date=2026-12-04`。`raw_fuyao.json` SHA-256：`ed767fde92e3c48fbda10e044462e290b1e6ab8e0c72836478b5755a14594f37`；`meta.json` SHA-256：`f022e8af6497ef74de090d6c2a7ac2fd0dc32ed326d2e07bd19efd9367e62a0e`。该哈希适用于当前本机保留证据文件；原始采集文件遵循 `.gitignore`，不加入 Git。

| 基线叶名（注册表 `code`） | 完整来源路径（注册表 `path`） | 2026-12-04 路径观测 | 官方含义 |
|---|---|---:|---|
| `board_type` | `dragon_tiger.board_type` | 1 | 实际榜单类型：`all`、`org` 或 `hot_money` |
| `count` | `dragon_tiger.count` | 1 | 上游记录数；同一股票可同时出现当日榜和 3 日榜 |
| `hot_money_items` | `dragon_tiger.hot_money_items` | 1 个空列表 | 游资维度聚合榜单；`board_type=hot_money` 时填充 |
| `stock_count` | `dragon_tiger.stock_count` | 1 | 股票去重数量 |
| `timestamp` | `dragon_tiger.timestamp` | 1 | 目标交易日 Asia/Shanghai 00:00 的毫秒时间戳 |
| `trade_date` | `dragon_tiger.trade_date` | 1 | 实际查询交易日 |
| `concept_list` | `dragon_tiger.stock_items[].concept_list` | 84 条记录 | 股票所属概念列表，元素含概念名 |
| `org_net_value` | `dragon_tiger.stock_items[].org_net_value` | 48 条记录 | 机构净买入金额，单位元 |
| `hot_money_net_value` | `dragon_tiger.stock_items[].hot_money_net_value` | 73 条记录 | 股票维度游资合计净买入金额，单位元 |

## 注册表处理

`field_registry.json` 的 `source_fields` 保留九个历史基线 `code`，完整来源路径放入 `path`，避免叶名基线缺口或产生重复字典项。各项由独立 `register_source_contract_field` 决策核验；原始输出包装层 `market.dragon_tiger` 仍单独记录为 `collector_output_container`，不把包装层误作官方字段。只有本轮明确观察到的九个字段纳入，不根据接口文档批量推入未采集的其他字段。
