# 未知字段轮动第 98 轮：排除误登记的证券代码格式

- 目标：`reports::SH600519`。
- 保留期内 30 个成功、20/20 覆盖批次扫描 12,001 条研报记录；完整 raw 树中 `SH600519` 对象键/精确字符串值命中均为 0。
- 项目保存的东财接口说明记录请求参数需纯六位证券代码；项目采集器将股票池 `code` 作为 `get_reports` 请求参数，返回行保存在 `stocks.<code>`。raw 中 `600519` 只作为股票容器键及 `stockCode` 值出现。
- 将精确注册身份 `reports::SH600519` 标为 `disproved / not_field_schema_token`，保留原状态快照；日常未知字段从 361 条降至 360 条。此结论只排除错误查询代码路径，不修改接口或其他来源。
- 无补采、盘中探测、动态接口请求；不依据自然日推导来源数据日，不进入盘后数值碰撞。

证据见[裁决](../adjudications/20261208_reports_stock_code_nonfield_path.md)、[逐批清单](20261208_reports_stock_code_path_manifest.csv)和[完整路径审计](20261208_reports_stock_code_path_audit.json)。

完整离线验收 `scripts/run_offline_checks.ps1` 全部通过：1858 passed、1 skipped、52 deselected、12 subtests passed（589.61 秒）。本轮版本升至 17.8.76，仅本地提交，不推送。
