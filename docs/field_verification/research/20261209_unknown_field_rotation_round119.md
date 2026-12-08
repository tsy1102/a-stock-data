# 未知字段轮转第 119 轮（2026-12-09）

## 本轮结论

将旧路径 `开盘啦(kpl)::amplitude` 作为来源身份歧义的历史裸路径退役，状态改为 `disproved / retired_legacy_path`。这是路径身份清理，不是振幅释义定案；本轮不修改两个精确 KPL amplitude 身份，也不创建映射。待破解字段从 332 条降至 331 条。

裁决依据、适用范围和保留项见[身份退役记录](../adjudications/20261209_kpl_amplitude_legacy_identity.md)；逐目录路径和哈希见[归档审计表](20261209_kpl_amplitude_alias_path_audit.csv)。本轮只使用 2026-10-15 起保留的本地档案和当前静态代码，没有发起采集、补采或行情请求。

## 采集时点复核

- 归档扫描识别出 17 个来源文件在交易时段采集。虽然部分 `meta` 的 `data_market_phase` 标为 `closed`，[`collision_dates.py`](../../../scripts/collision_dates.py) 按逐源实际采集时间重新判相；盘中样本会被跳过，不进入收盘碰撞输入。历史 capture metadata 的声明值不能覆盖实际时间。
- 2026-12-09 00:50–01:23 的归档属于盘前运行，目录目标数据日为 2026-12-08；其时点与数据日分别记录，不能误读为 12-09 盘中行情。Push2 重试状态为 failed、20/20 失败，没有有效响应日期；不得用于碰撞。
- 2026-12-08 报告在 15:19 生成，早于 12-09 盘前重试；该重试没有进入这份报告。后续重复重试没有必要，遇到来源失败应保留失败证据并停止该来源的无新证据重试。本轮不运行补采。

## 版本与队列

- 版本：`17.8.96`
- 当前待破解字段：`331`
- `unverified` 源路径总数：`451`；其中并非所有记录都属于当前日常破解队列，队列口径以生成的 `docs/unknown_fields.md` 为准。

## 验收

- `scripts/registry_parity.py`：PASS；native 与 field matrix parity 均通过。
- `scripts/gen_field_matrix.py --check`：PASS；矩阵与生成结果一致，内容未变。
- `scripts/run_offline_checks.ps1`：PASS；语法、mypy、Black、架构/同步/registry 检查全部通过；离线测试 1,860 passed、1 skipped、52 deselected、12 subtests passed。
- 未运行 real_network 用例，未执行采集或补采。
