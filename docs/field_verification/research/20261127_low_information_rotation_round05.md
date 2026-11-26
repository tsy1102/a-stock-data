# 2026-11-27 未知字段低信息轮换第 5 轮

## 本轮结论

- 本轮只分析保留期采集样本和公开资料，不触发新的生产采集。
- `开盘啦(kpl)::LBstatus` 在保留期全部 `raw_kpl.json` 中均无实际值。第三方接口样例中的 `LBstatus: 首板` 仍只是候选，未与本项目采集到的接口响应建立同路径对应；保持未知，等待出现该结构的有效样本。
- `reports::orgType` 与 `reports::emIndustryCode` 按字段全名扫描 2026-10-15 至 2026-11-26 的 24 个 `raw_reports.json`：共有 9,451 条研报记录，覆盖 23 个非空采集日。`orgType` 9,451/9,451 均为字面值 `white`；`emIndustryCode` 9,451/9,451 均为空。不同采集日可能重复返回同一研报，行数不是独立证券或独立报告数。
- 最新保留碰撞报告已将 `reports.orgType` 识别为恒值、将 `reports.emIndustryCode` 识别为全空。本轮扩大时间和记录覆盖后没有发现变化值，也没有找到足以解释其精确含义的官方字段契约；按低信息字段规则暂缓普通碰撞，不把 `white` 猜成机构类型，也不把空列定为永久无用。
- 本轮没有可定案字段；注册表、主字典和采集行为不变。未验证字段仍为 **661**，状态冲突仍为 **5**。

## 可复核证据

- 采集窗口起点以 [`capture_retention.py`](../../../scripts/capture_retention.py) 的 `MIN_CAPTURE_DATE` 为准；字段样本来自 [2026-11-26 `raw_reports.json`](../20261126/raw_reports.json) 及保留窗口内同名文件。研报采集端点见 [`_financials.py`](../../../stock_common/sc_datasource/_financials.py) 的 `reportapi.eastmoney.com/report/list` 请求。
- [2026-11-26 碰撞报告](../20261126/crack_round07_postcapture/20261126_collision_report.md) 已分别将这两条路径列为 `constant_value` 与 `all_missing_or_blank`。本轮重新逐文件读取原始 JSON，记录计数为 24 个文件、9,451 条研报记录、23 个非空数据日，解析错误为 0。
- `LBstatus` 的公开线索见[第三方 KPL 字段表](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.tables.md#L1144-L1159)和[开盘啦 API 研究记录](https://github.com/Rainynitesky/kaipanla-data-parser/blob/main/README.md#L309-L313)。两者不是开盘啦官方 schema；保留期 `raw_kpl.json` 未命中 `LBstatus`，不能用第三方同名字段替代项目精确路径证据。

## 后续轮换条件

- `LBstatus`：只有出现包含该键的实际 KPL 采集响应，并能确认请求接口、记录对象和证券样本后，才恢复字段碰撞。
- `orgType`：只有出现非 `white` 的有效值或官方页面/接口代码解释其用途，才恢复语义判断。
- `emIndustryCode`：只有出现非空值并能与同记录的行业代码/名称字段做逐条核对，才恢复语义判断。
- 以上条件未满足前，这三项不占用常规破解轮次；不改变其 `unverified` 状态。

## 回归结果

- `scripts/run_offline_checks.ps1`：通过。Python 语法 302 个文件、Mypy 279 个源文件、Black 285 个文件、数据访问/同步/canonical contract/registry parity 闸门全部通过；离线测试 **1,698 passed、1 skipped、52 deselected、12 subtests passed**。
- 仓库无 `pyproject.toml` `[build-system]`、`setup.py` 或 `setup.cfg`，没有独立 Python 发行包构建目标；本轮无代码行为变更。
