# Fuyao REST 路由组件误登记为字段路径（2026-11-27）

## 裁决范围

只处理 `同花顺-fuyao` 下 5 个未知身份：`fund`、`historical`、`managers`、`news`、`prices`。不裁决对应端点的业务响应字段、值、日期或跨源关系。

## 官方目录与留存样本核验

同花顺 Fuyao 官方完整 API 目录在 Chrome 中将每个精确 token 用作 REST URL 路径组件；具体端点见[官方目录摘录](../research/20261127_fuyao_route_component_tokens_official_excerpt.md)。端点文档把路由与响应对象、业务字段分开描述。

按项目保留边界 `MIN_CAPTURE_DATE=2026-10-15`，核验 25 个成功 Fuyao 采集批次，共 500 条股票记录。对每批 `raw_fuyao.json` 完整 JSON 树递归扫描五个 token 的精确对象键与字符串值，均为 0 次；不使用子串匹配。逐批 raw/meta 规范 LF SHA-256、日期、来源状态及扫描结果见[CSV 审计](../research/20261127_fuyao_route_component_token_audit.csv)和[机器可读清单](../research/20261127_fuyao_route_component_token_audit.json)。

## 注册表处置

将五个精确身份标记为 `disproved` / `not_field_schema_token` 并移出默认未知队列，保留原状态快照及引用历史。不创建业务释义、单位或 `mappings`；将来若采集这些端点，响应字段须按真实完整路径分别登记与核验。
