# 未知字段轮动第 100 轮：排除 ELTDX 采集器诊断键

## 范围

只审查 `TDX-eltdx(适配层)::snapshot_error` 的来源归属。全程只读项目代码、注册表和保留期本地 raw/meta；没有采集、补采、健康检查或接口请求，也没有使用盘中数据。

## 证据与裁决

采集器只在 ELTDX A 股批量快照请求抛异常时，按固定文本和本地异常内容写入根层 `snapshot_error`，然后转逐股回退。它不是 ELTDX 响应字段。完整性审计只从逐股 `stocks` 与 `global_helpers` 提取 ELTDX 字段，不会把这个根层诊断加入来源字段集合。

对保留期 31 组 raw/meta 做递归结构审计：30 组来源成功且数据日与目录匹配；1 组 `20261201` 来源失败并排除出成功样本。全部 raw 中 `snapshot_error` 精确键路径出现 0 次，成功样本中也为 0 次。逐批 SHA-256 和状态见[审计清单](../adjudications/20261208_eltdx_snapshot_error_capture_diagnostic_audit.csv)。

据可追踪的采集器赋值路径，将该身份标记为 `disproved / project_derived_capture_output`。此裁决只说明它是项目生成的诊断元数据，不是提供方字段；不表示采集器出错，也不删除 raw 诊断。

## 本轮结果

- 日常未知字段：360 → **359**。
- 注册表 `source_fields.status=unverified`：480 → **479**；状态冲突仍为 **4**。
- 没有主字典业务字段获得新释义；本轮清理的是一个误登记的项目诊断路径。
- `shortline_error` 和其他未确认 ELTDX 路径保持原状态，不从一个诊断键的证据外推。

详细裁决见 [`snapshot_error` 采集诊断路径纠正](../adjudications/20261208_eltdx_snapshot_error_capture_diagnostic.md)。
