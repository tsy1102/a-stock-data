# 排除 Sina `close` / `date` 占位路径

**裁决日期：** 2026-12-05
**精确身份：** `新浪(扩展API)::close`、`新浪(扩展API)::date`
**处置：** 两条路径均为 `disproved` / `not_field_schema_token`

## 裁决边界

本裁决只判定 `close`、`date` 是否为项目当前 Sina 扩展采集器保存的独立上游响应路径。它不否定项目字典中将原始字段映射为业务显示名的做法，不撤销其他来源的同名字段，也不推断采集目录日就是 Sina 实际数据日。Sina 的实际原始字段 `opendate`、`trade`、`netamount`、`turnover` 保持原状态及释义；`opendate → date` 与 `netamount → net_amount` 参考映射不变。

## 代码与样本证据

- 审计前 `scripts/capture_catalog.py` 把 `close`、`date` 放在 `SINA_UNRESOLVED_FIELD_CODES`。`scripts/capture_http_collectors.py` 只将该常量写入项目生成的 `__source_meta__.unresolved_registry_codes.codes`；采集器保留新浪原始资金流记录，并只提升 `opendate`、`trade`、`netamount`、`turnover`。没有代码将 `close` 或 `date` 作为 Sina 股票记录字段赋值。
- 按 [`capture_retention.py`](../../../scripts/capture_retention.py) 的 `MIN_CAPTURE_DATE=2026-10-15`，对保留期内 29 份成功且结构完整的 `raw_sina_extended.json` 递归扫描整棵 JSON 树，覆盖 2026-10-19 至 2026-12-04。每批目录日期与 `meta.data_date` 相符，Sina 来源状态为 `ok`；每批 20 只股票均有 `fzb/lrb/llb` 容器及非空资金流记录，未发现端点错误或跳过标记。逐批 raw/meta 哈希和质量检查见[归档清单](../research/20261205_sina_close_date_archive_manifest.csv)。
- `close`、`date` 均为对象键 **0 次**；各自的 29 次字符串值命中全部只位于项目自写的 `$.__source_meta__.unresolved_registry_codes.codes[0]` 或 `[1]`。完整键/值路径扫描见[机器可读审计](../research/20261205_sina_close_date_full_tree_audit.json)。该审计的规范 LF SHA-256 为 `840c7d341996710c83b48518b69f5475b79e16c81d6a27dd7b3656b038e8f606`；归档清单为 `44b07cc0670bebc9aba47422ddd548c7c4672cff8eb058b645c3802501e94752`。
- 当前注册表中的 `新浪(扩展API)::close` 与 `::date` 都是 `unverified / aggregate_status_scope_unresolved`，而汇总状态 `verified` 来自包含多个来源的同名聚合记录，不构成 Sina 精确路径证据。相反，Sina 原始路径 `trade` 与 `opendate` 已分别登记核验。新浪[官方资金流帮助页](https://finance.sina.com.cn/temp/guest4377.shtml)将个股排行中的值称为“最新价”，说明页面每 5 分钟更新并提示各服务商计算方法和统计时间差异；项目已有 2026-11-10 来源契约裁决进一步确认 `trade` 是行情价格快照，不能默认视为官方收盘价。因此已同步修正参考表中陈旧的 `trade → close / 收盘价` 标签，保留原始名 `trade`。

## 结论

对每个精确来源路径分别将 `新浪(扩展API)::close`、`新浪(扩展API)::date` 标记为 `disproved / not_field_schema_token`，保存原状态和聚合快照，并从默认未知字段队列排除；采集器不再把这两个项目自写占位码放进“未决字段”元数据。未知字段从 434 条减至 432 条。

此处只有结构路径结论。没有使用 `close/date` 的值作业务日期或收盘价对照，也没有将 Sina 数据与其他提供方做跨源字段认定。未来若 raw 中出现 `close` 或 `date` 作为实际对象键，应以新的完整路径样本重新登记，不受本裁决阻止。
