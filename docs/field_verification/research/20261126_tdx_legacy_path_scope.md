# TDX 历史基线路径范围审计

复核日期：2026-11-26。本记录只处理 `TDX(双命名源)` 历史完整性基线中的 24 个路径；不推断它们在任何上游协议中永远不存在，也不把同名的其他来源字段合并进来。

## 裁定

将以下精确来源路径登记为 `archive_only`：

`active1`、`active2`、`ask_vol1`–`ask_vol5`、`bid_vol1`–`bid_vol5`、`cur_vol`、`decimal_point`、`open_amount`、`server_time`、`trading_status`、`unknown_2`、`unknown_3`、`unknown_5`、`unknown_6`、`unknown_7`、`unknown_8`、`vol`。

这是对当前运行时字段范围的裁定，不删除历史基线或旧研究，也不改变其他来源的同名字段身份。它们从当前 parity 预期中排除，因为保留期内当前 TDX 采集路径没有观察到这些精确 code path。

## 证据

- `scripts/audit_field_completeness.py` 从字段参考文档构建的 `TDX(双命名源)` 历史基线共有 196 个 token；这 24 个 token 仍属于该基线，但没有对应的当前 `source_fields` 记录。
- 当前采集器 `scripts/capture_tcp_collectors.py::collect_tdx` 将 `tdx_get_quote_raw()` 的返回值保存在 `stocks.*.quote_raw`，并另行生成 `quote_full` 与 `finance_info`。`core/tdx_client.py::tdx_get_quote_raw` 返回 TDX adapter 行情行，不混入 ZHB/Tencent 回退值。
- 对 `data_date=20261125` 的保留期 `raw_tdx.json` 做了递归完整路径审计：20 条证券记录都有 `quote_raw`；上列 24 个精确名称在整个 TDX raw 中各出现 0 次。样本原文件 SHA-256 为 `dd587918619496e3d6729ce52ca889ac7a929c192883afe52e869add4ca24274`。逐字段计数及原文件路径见[审计表](20261126_tdx_legacy_scope_audit.csv)。
- 采集器代码和留存样本共同限定了本次结论范围：这些是历史参考基线身份，不是当前 TDX 探针实际产生的路径。若未来采集重新出现某个精确路径，应以新样本和代码审计重新评估，不继承本次排除结论。

## 机器清单

[`registry_parity_scope.json`](../registry_parity_scope.json) 为上述每条精确路径登记了 `archive_only`、原因和证据文件。该清单只影响历史 parity 的当前范围，不会删除或改写注册表中的其他字段。
