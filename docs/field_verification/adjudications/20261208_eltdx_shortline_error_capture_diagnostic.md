# ELTDX `shortline_error` 历史采集诊断路径纠正

复核日期：2026-12-08。只处理精确身份 `TDX-eltdx(适配层)::shortline_error`，不扩展到其他短线字段或来源。

## 结论

`shortline_error` 曾是项目探测器在批量短线请求异常时自行生成的根层错误诊断，不是 ELTDX 上游响应字段。将该精确身份从未知字段队列移除，登记为 `disproved / project_derived_capture_output`。这不表示异常消息或采集行为无效，也不影响当前逐股记录中的 `stocks[*].shortline.__error__`。

## 代码来源

- Git 历史提交 `8d3de03ae0f2c0ef612fec91e4dd4e6f4ef2b8c0`（2026-09-18）修改了 `scripts/capture_field_probe.py::collect_eltdx()`：旧实现捕获 `client.helpers.shortline_indicators(ecodes)` 的本地异常后，写入 `out["shortline_error"] = f"batch failed, fallback per-code: {str(_e)[:120]}"`，随后逐股回退。提交中的差异显示该批量异常分支及根层赋值被移除，改为逐股请求。
- 当前 [`capture_field_probe.py`](../../../scripts/capture_field_probe.py) 将 ELTDX 采集委托给 `capture_tcp_collectors.collect_eltdx()`；当前实现只把短线结果或错误标记写入对应股票记录下的 `shortline`。本轮全项目代码检索未发现根层 `shortline_error` 赋值。
- [`audit_field_completeness.py`](../../../scripts/audit_field_completeness.py) 的 `_eltdx_capture_paths()` 从逐股记录和 `global_helpers` 提取来源响应路径，不把采集器根层诊断当作字段。

## 保留期结构证据

复用[第 100 轮逐批结构审计](20261208_eltdx_snapshot_error_capture_diagnostic_audit.csv)：审计覆盖 2026-10-15 至 2026-12-04 的 31 组 `raw_eltdx.json` / `meta.json`；目录目标日与 `meta.data_date` 均匹配，30 组来源状态为 `ok`，1 组为 `failed`。31 份 raw 的完整递归键路径中均未出现 `shortline_error`；成功的 30 组也全部缺少该根路径。CSV 同时留存逐批 raw/meta SHA-256。该证据只用于确认采集结构和路径归属，不用于行情数值碰撞或来源日期推断。

审计 CSV SHA-256：`c1f4ca7142958d0393803fca9955e4fe6dff7102f6b5d6d6083752de9378ae08`。

## 边界

- 不把当前逐股 `shortline.__error__` 或 `__skipped__` 标记一并排除；它们具有不同的完整路径。
- 不修改采集器、API 路由、原始归档或任何其他 ELTDX / TDX 字段。
- 本轮没有联网采集、补采或探测请求；不读取保留起点前的 raw、ZHB 包或解析缓存。
