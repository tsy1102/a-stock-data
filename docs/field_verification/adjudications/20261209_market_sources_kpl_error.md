# market_sources `kpl_error` 历史项目诊断路径

复核日期：2026-12-09。范围限于 `市场源(market_sources)::kpl_error` 的根层标量。

- Git 历史 `26779833`（2026-09-30）删除了旧版 `scripts/capture_field_probe.py::collect_market_sources()` 的 `except Exception as e: out["kpl_error"] = str(e)[:200]`。代码直接对本地捕获的异常取字符串并截前 200 字符，不透传任何上游响应键。
- 现版 [采集器](../../../scripts/capture_field_probe.py)按子接口分别保存结果和诊断；不再写旧根键。[完整性提取器](../../../scripts/audit_field_completeness.py)从市场源根层列表记录和子对象键提取字段，会跳过根层字符串标量。因此现版不会将该精确输出视为业务字段。
- 从 2026-10-15 保留边界开始，登记 32 组有 raw/meta 的市场源目录。只读取目标日期一致、来源成功、明确收盘阶段且逐源采集当日 15:00 或之后的 2 份 raw；递归扫描对象键，不进入 `__source_meta__`，精确 `kpl_error` 路径为零。其余 raw 未用于判断。这个扫描仅核实结构，不推断来源日期，不作为行情碰撞。
- [逐批结构审计](../research/20261209_r123_kpl_error_audit.csv) SHA-256：`e2d7cf5e162bbfd97bdadde48341dcec694e819d43af0b5168ccd9e63614da94`。

精确身份设为 `disproved / project_derived_capture_output`，表示它是项目自己的旧诊断而非上游业务字段；不更改采集行为、原始数据或其他路径，不建立跨源映射。
