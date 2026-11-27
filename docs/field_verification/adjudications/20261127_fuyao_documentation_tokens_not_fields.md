# Fuyao 官方文档词项不是采集字段路径（2026-11-27）

## 裁决范围

只处理 `同花顺-fuyao` 下 14 个精确根路径身份：`companies`、`diagnostics`、`dividends`、`drawdowns`、`experience`、`holders`、`meta`、`nav`、`offerings`、`performance`、`profile`、`returns`、`tickers`、`snake_case`。不裁决对应端点的业务字段、单位、数据日期或跨源关系。

## 官方文档与保留样本

官方 API 文档把其中 13 个词用作 REST 路由组件/路由组；`snake_case` 是说明字段命名风格的文档术语，不是响应字段名。逐页依据见[官方文档摘录](../research/20261127_fuyao_documentation_tokens_official_excerpt.md)。

按项目保留边界 `MIN_CAPTURE_DATE=2026-10-15`，核验 25 个 Fuyao 成功采集批次，共 500 条股票记录。对每批完整 `raw_fuyao.json` 树递归扫描上述 14 个 token 的精确对象键和字符串值，均为 0 次；未作子串匹配。逐批 raw/meta 规范 LF SHA-256、采集目录日期、来源成功状态和扫描结果见[审计 CSV](../research/20261127_fuyao_documentation_token_audit.csv)及[机器可读清单](../research/20261127_fuyao_documentation_token_audit.json)。

## 注册表处置

将 14 个精确身份标记为 `disproved` / `not_field_schema_token` 并移出默认未知队列，保留原状态快照及引用历史。不创建业务释义、单位或 `mappings`。本裁决不把未采集的基金接口字段加入当前采集字典；将来若项目接入这些接口，必须按真实完整响应路径另行登记和核验。
