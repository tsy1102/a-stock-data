# Fuyao 深层 REST 路由被误登记为字段路径（2026-11-27）

## 裁决范围

只处理 `同花顺-fuyao` 下 5 个未知身份：`diagnostics/detail`、`holders/detail`、`meta/tickers/list`、`meta/tickers/search`、`offerings/list`。不裁决这些端点的业务字段、值、日期或跨源关系。

## 官方目录与留存样本核验

同花顺 Fuyao 官方在线 API 目录把这五项列作 REST 端点，逐项对应关系见[官方目录摘录](../research/20261127_fuyao_nested_route_tokens_official_excerpt.md)。其中三个基金路径尾段按官方 `/api/fund/` 域前缀补全，两个 `meta/tickers/*` 路径按 `/api/` 补全；端点文档另行描述响应对象与业务字段。

按项目保留边界 `MIN_CAPTURE_DATE=2026-10-15`，核验 25 个成功 Fuyao 采集批次，共 500 条股票记录。对每批 `raw_fuyao.json` 完整 JSON 树递归扫描五个 token 的精确对象键与字符串值，均为 0 次；不使用子串匹配，不把未采集端点的响应推断为已审数据。逐批 raw/meta 规范 LF SHA-256、日期和来源状态见[CSV 审计](../research/20261127_fuyao_nested_route_token_audit.csv)及[机器可读清单](../research/20261127_fuyao_nested_route_token_audit.json)。

## 注册表处置

将五个精确身份标记为 `disproved` / `not_field_schema_token` 并移出默认未知队列，保留原状态快照及引用历史。不创建业务释义、单位或 `mappings`；将来若采集这些端点，响应字段须按真实完整路径重新登记与核验。
