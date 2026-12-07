# 未知字段轮动第 102 轮：追溯 ELTDX `shortline_error`

## 范围与方法

只复核 `TDX-eltdx(适配层)::shortline_error` 的来源归属。没有运行采集、补采、健康探测或接口请求；没有将盘中样本加入碰撞。依据是项目 Git 历史、当前采集与完整性提取代码，以及第 100 轮已完成的保留期 raw/meta 结构审计。

## 证据与裁决

历史提交 `8d3de03ae0f2c0ef612fec91e4dd4e6f4ef2b8c0`（2026-09-18）明确显示旧版项目探测器 `capture_field_probe.py::collect_eltdx()` 在批量 `shortline_indicators` 异常分支中自行拼接错误文本并写入输出根层 `shortline_error`，随后逐股回退。该字符串来自本地异常，不是对上游响应字段的透传。该批量分支被移除后，当前实现将短线错误放在对应股票的 `shortline` 子树；完整性提取器也只把逐股记录与 `global_helpers` 视为 ELTDX 响应路径。

保留期结构审计覆盖 31 批 raw/meta，其中 30 批来源成功、1 批失败；所有目录名与 `meta.data_date` 一致。完整 raw 递归扫描中，`shortline_error` 精确对象键为 0；30 个成功批次也均为 0。逐批哈希与状态见[结构审计清单](../adjudications/20261208_eltdx_snapshot_error_capture_diagnostic_audit.csv)。该结论是路径归属审查，不把结构日期当作行情数据日证据。

据此将该精确根路径标为 `disproved / project_derived_capture_output`，原未验证状态完整保存在 `superseded_status_evidence`。不把此结果推广到不同的 `stocks[*].shortline.__error__`，也不推断短线指标字段语义。

## 本轮结果

- 日常未知字段：357 → **356**。
- 注册表来源字段 `unverified`：477 → **476**；4 条状态冲突不变。
- 新确认的业务字段语义：0；排除项目历史诊断键：1。
- 版本：17.8.79 → **17.8.80**。
