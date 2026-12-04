# Sina `net_amount` 响应路径排除

**裁决日期：** 2026-12-05

**精确身份：** `新浪(扩展API)::net_amount`

**处置：** `disproved` / `not_field_schema_token`

## 核验范围

本裁决只判断 `net_amount` 是否为项目当前 Sina 扩展采集器保存的上游响应路径。它不解释该金额的业务语义、单位或数据日期，也不改变其他来源的同名字段。`docs/field_source_reference.md` 将 Sina 响应名 `netamount` 列有项目映射名 `net_amount`；该映射说明予以保留，本裁决只排除另一个独立 raw 路径 `新浪(扩展API)::net_amount`。

## 代码与样本证据

- 裁决前的 `scripts/capture_catalog.py` 将 `net_amount` 列入 `SINA_UNRESOLVED_FIELD_CODES`；`scripts/capture_http_collectors.py` 只把该列表写入项目生成的 `__source_meta__.unresolved_registry_codes.codes`。当前代码已将此无效占位码从未决列表移除；采集器没有把 `net_amount` 赋值为股票字段。
- `stock_common/sc_datasource/_eastmoney.py::get_sina_stock_fund_flow_raw` 返回 Sina MoneyFlow JSON 数组原值；`collect_sina` 将原行保存在 `money_flow`，并只从其中提升已登记的 `opendate`、`trade`、`netamount`、`turnover`。三类财报也按原响应树保留。
- 按 `scripts/capture_retention.py` 的保留起点 2026-10-15，扫描有 `raw_sina_extended.json` 的 29 个目录，日期为 2026-10-19 至 2026-12-04。29 个目录名与 `meta.data_date` 一致，Sina 元数据均为 `status=ok` 且 `ok=true`；每份 raw 均有 20 个股票记录、`fzb/lrb/llb` 财报容器和非空资金流记录，完整 raw 树内无 `__error__` 或 `__skipped__` 标记。28 份 meta 明列 20/20 收到且 `n_error=0`；最早的 2026-10-19 meta 尚无这些计数列，但 raw 有 20 条记录并通过同样的结构检查。逐批 raw/meta 哈希和检查值见[归档清单](../research/20261205_sina_net_amount_archive_manifest.csv)。
- 对上述 29 份完整 JSON 树递归检查所有对象键及精确字符串值：`net_amount` 作为对象键 **0 次**；它作为字符串值 **29 次**，每次都只出现在项目元数据路径 `$.__source_meta__.unresolved_registry_codes.codes[2]`。真实响应键 `netamount` 作为对象键共 **1,160 次**（每批 40 次：20 条资金流行及 20 个提升字段）。全树逐批审计和 raw/meta SHA-256 见[机器可读审计](../research/20261205_sina_net_amount_full_tree_audit.json)。

审计 JSON 的规范 LF SHA-256：`d204c427fddc8fe3ef27fa058f75200237a87f76edbd99a043559ceaafd36c07`。归档清单的规范 LF SHA-256：`e5201d2b650c7a69737cb54fab5c06af9fd47f1cbde18dde4697fd88b98de1a7`。

## 结论与边界

`net_amount` 在当前 Sina 扩展采集归档中是采集器自写的待核登记码，不是上游响应键；证据足以从该来源的未知字段路径队列中排除。将该精确身份标为 `disproved / not_field_schema_token`，保留原状态快照和裁决证据；不创建字段别名或跨源映射。

`新浪(扩展API)::netamount` 仍是独立的已验证响应路径，定义和单位不变。本次不使用日期值或数值碰撞，因此不作来源实际数据日推断，也不改动历史 raw、ZHB、缓存或业务字段映射。
