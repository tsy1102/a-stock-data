# ELTDX `snapshot_error` 采集诊断路径纠正

复核日期：2026-12-08。仅审查精确身份 `TDX-eltdx(适配层)::snapshot_error`；不改变其他 ELTDX 路径。

## 结论

该路径不是 ELTDX 上游行情字段，而是项目采集器在批量快照请求异常时自行写入的错误诊断。它只说明批量请求失败并进入逐股回退，不携带证券业务数据或可碰撞数值。将精确身份从未知字段队列排除，登记为 `disproved / project_derived_capture_output`；保留错误诊断在采集 raw 中的排障用途。

## 代码路径

- [`scripts/capture_tcp_collectors.py`](../../../scripts/capture_tcp_collectors.py) 的 `collect_eltdx()` 先调用 `client.quotes.get_snapshots(_a, on_missing="skip")`。只有这次调用抛异常时，采集器才执行 `out["snapshot_error"] = "A-share batch failed, fallback per-code: ..."`，随后逐股重试。该字符串由本项目根据本地异常拼装，不是从 ELTDX 响应对象读出的键或值。
- `collect_eltdx()` 的输出按来源名保存为 `raw_eltdx.json`。[`scripts/audit_field_completeness.py`](../../../scripts/audit_field_completeness.py) 的 `_eltdx_capture_paths()` 只遍历 `stocks` 记录和 `global_helpers` 响应，不把 raw 根层采集器诊断当作 ELTDX 字段。
- 旧字段名盘点 [`20261014_alphabetic_field_name_inventory.csv`](../20261014/20261014_alphabetic_field_name_inventory.csv) 仅将 `snapshot_error` 列作名称候选，并没有来源契约或语义证据；不能据候选出现本身认定为上游字段。

## 保留期结构审计

按 [`scripts/capture_retention.py`](../../../scripts/capture_retention.py) 的边界 `2026-10-15`，扫描 31 组 `raw_eltdx.json` / `meta.json`。全部目录的 `meta.data_date` 均与目录名一致；30 组 ELTDX 来源状态为 `ok`，1 组（`20261201`）状态为 `failed`，不作为成功来源样本。对所有 31 份 raw 递归检查精确对象键路径：`snapshot_error` 与 `shortline_error` 均为 0；成功来源的原始采集结构中未出现 `snapshot_error`。没有使用这些文件的行情值做语义或日期碰撞。

逐批 raw/meta SHA-256、来源状态、目录日期和键路径计数见[结构审计 CSV](20261208_eltdx_snapshot_error_capture_diagnostic_audit.csv)。该 CSV 的 SHA-256 为 `c1f4ca7142958d0393803fca9955e4fe6dff7102f6b5d6d6083752de9378ae08`。

## 边界

- 不删除或更改采集器错误诊断；它仍可用于定位快照批量失败。
- 不把 `shortline_error` 一并处理：当前采集代码和保留期 raw 中都没有该路径，但其历史身份来源尚未查清，继续保持未知。
- `Count`、`key`、`value`、`token`、`relatecolumn` 等其他 ELTDX 注册身份不在本次范围内。
- 不建立来源映射，不影响 KPH/KPL、通达信其他接口或同名路径。
