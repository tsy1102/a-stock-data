# 未知字段轮转第 132 轮：修复 Ulist 来源状态误冲突

日期：2026-12-10；版本：17.9.3。

## 项目复核

- 第 131 轮提交后工作区干净；当前 `master` 为 `25c0c9a`，比 `origin/master` 超前 10 个提交。用户已更新的项目规则包含在该基线中；本轮未发现其他未提交改动。
- 重新核查了字段注册表、生成器、逐源字段参考、状态迁移逻辑、注册表 parity 和历史未知队列。发现 `extract_registry.py` 未识别 `⚠️` 待破解标记，导致当前字段表状态与旧注册表参考快照不一致。

## 本轮修复

四个东财 Ulist 路径的旧 `status_conflict` 都来自把多 endpoint 兼容聚合 `verified` 与 Ulist 当前 `⚠️` 状态直接比较：

| 完整路径 | 修正后状态 | 处置 |
|:--|:--|:--|
| `东财-ulist239(np/get)::f137` | `unverified` | 暂缓重复扫描，等待精确 Ulist 契约或可逐值核验的新样本 |
| `东财-ulist239(np/get)::f140` | `unverified` | 当前参考记录指出 20 股样本全空；不把恒空推为无效字段，等待新非空样本或契约 |
| `东财-ulist239(np/get)::f141` | `unverified` | 同号 Push2 路径不作释义；等待新非空样本或 Ulist 精确契约 |
| `东财-ulist239(np/get)::f145` | `unverified` | 按参考记录保留异索引边界，不继承其他 endpoint 的同号定义 |

修复包括：识别 `⚠` 为未验证状态；新增只匹配“旧记录为 status_conflict、当前逐源参考为 unverified、旧汇总包含多个来源”的审计修复流程；重提取四条路径的当前参考证据并保留旧投影快照；重建兼容聚合与字段视图。四条路径在 `collision_target_reviews.json` 中暂缓至出现新证据，仍保留在主字典未知字段数中。

本轮只修正状态范围和过期参考投影，不定字段含义或单位、不变更来源血缘/接口映射、不运行采集。完整状态证据及原始文件哈希见[状态范围裁决](../adjudications/20261210_source_scope_status_resolution.md)。

## 队列结果

- 日常未验证路径：**324**；candidate：0；conflict：0；disproved：402；verified 但元数据不足以作锚：137；历史路径：144。
- 本轮没有新的字段语义定案；4 条从错误的冲突分类恢复为 `unverified` 并暂缓，其他未知记录未改。
- 下一轮跳过这 4 条，直至其 `reopen_when` 条件满足；从剩余未知路径继续破解。

## 验收

- 定向回归：`test_cracking_targets_require_exact_unverified_registry_identity` 通过（1 passed）。该用例随精确路径恢复为 `unverified` 更新：Ulist `f145` 保留在来源级候选集合中，随后由有证据的目标审阅流程暂缓；其他 endpoint 的聚合 `verified` 不再把它从未知路径中误排除。
- 首轮完整离线验收发现上述旧断言与来源级状态规则冲突；修正测试后重新完整验收通过。`run_offline_checks.ps1`：语法 336 文件、mypy 305 目标、Black 317 文件、AxData 摘要、数据访问收口、字典同步、Canonical 契约、Registry parity 全部通过；离线测试 **1944 passed, 1 skipped, 52 deselected, 12 subtests passed**（746.25 秒）。
- `git diff --check`、证据 SHA-256 和状态投影均通过。无采集或联网请求。
