# 未知字段轮转第 121 轮（2026-12-09）

## 本轮结论

将 `东财-热榜(em_hot)::hot_rank` 从日常未知字段队列中移出，状态为 `disproved / collector_output_container`。这是采集输出结构分类，不是业务含义定案，也不把东财与同花顺合并。日常待破解字段由 331 条降至 330 条。

重建注册表聚合视图后，同名 `hot_rank` 聚合只包含 `同花顺-fuyao` 已验证路径；不会再把东财的列表容器当作同义字段参与聚合。

## 证据与范围

- `capture_catalog.py` 把 `em_hot` 的输出路径列为 `hot_rank`；`collect_em_hot()` 将 `em_hot_rank(top=50)` 返回值放在该键下。
- `em_hot_rank()` 的返回类型为记录列表 `List[Dict[str, Any]]`；完整性审计从 `hot_rank` 列表项提取键，不把根列表当作上游业务字段。
- 仅有一个通过目录日、meta.data_date、采集日、收盘阶段及来源成功状态核验的保留期结构样本；它的列表为空，因此不用于判断接口成功率、叶字段值或来源数据日。另一份同名归档有采集日期/阶段冲突，排除出 raw 结构证据。逐批依据和文件 SHA-256 见[审计清单](20261209_em_hot_hot_rank_container_audit.csv)。
- 裁决只适用于 `东财-热榜(em_hot)::hot_rank` 根列表。列表项的字段路径独立保留；`同花顺-fuyao::hot_rank` 仍按该来源的官方契约独立维持原状态。

## 采集与碰撞边界

本轮只读本地代码、注册表和现有归档；没有运行采集、补采、健康探测、缓存刷新或实时接口请求。结构分类不使用盘中样本，也不将自然日或目录日当作来源数据日。

## 版本与状态

- 版本：`17.8.98`
- 日常待破解字段：`330`（上一轮 `331`）
- 注册来源路径：`2960`；其中 `unverified` 由 `451` 降至 `450`，`disproved` 由 `393` 增至 `394`。
- 本轮没有确认新的业务语义字段；未改变任何叶字段释义、采集路由、频率、缓存或限流。

## 验收

- `scripts/run_offline_checks.ps1`：PASS。Python 语法 324 文件、mypy 299 文件、Black 305 文件、AxData 摘要、数据访问边界、字典同步、Canonical contract、Registry parity 全部通过。
- 离线测试：1872 passed、1 skipped、52 deselected、12 subtests passed（594.98 秒）。未运行真实联网测试。
- `git diff --check`：通过。
