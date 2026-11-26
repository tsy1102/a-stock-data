# Fuyao 接口路由 token 误登记为字段路径（2026-11-27）

## 裁决范围

只复核 `同花顺-fuyao` 下 8 个当前待破解身份：`calendar`、`catalog`、`constituents`、`dump`、`fund/market/snapshot`、`list`、`search`、`valuations`。不审定这些端点响应中的任何业务字段、值或跨源关系。

## 官方目录与项目归档核验

同花顺 Fuyao 官方完整目录于 2026-11-27 在线核验（HTTP 200），将这 8 个 token 明确用于 REST 路由或路由命名空间；逐项路由见[官方目录摘录](../research/20261127_fuyao_route_tokens_official_excerpt.md)。官方文档将接口路由与响应对象分开描述，列表/快照端点返回 `data.item[]` 等记录容器，dump 端点返回下载信息；这 8 个路由 token 不是这些响应记录的字段。

保留边界 `MIN_CAPTURE_DATE=2026-10-15` 起，校验 25 个 `raw_fuyao.json` / `meta.json` 批次：每个目录 `meta.data_date` 与目录日期一致，Fuyao 状态为成功，每批有 20 条股票记录，共 500 条。完整 raw JSON 树中逐一精确扫描 8 个 token 的对象键和字符串值；每个 token 均为 0 次。扫描不做子串匹配，不据此声称项目覆盖了未采集的接口响应。逐批结果与 raw/meta 规范 LF SHA-256 见[CSV 审计](../research/20261127_fuyao_route_token_audit.csv)和[机器可读清单](../research/20261127_fuyao_route_token_audit.json)。

## 注册表处置

将 8 个精确身份标记为 `disproved` / `not_field_schema_token`，并移出默认未知字段队列。保留原始状态快照、来源路径与证据引用；不创建字段释义、单位或 `mappings`。若未来采集相关接口，必须将实际响应中的字段按完整路径另行登记和核验。
