# 未知字段轮动第 112 轮：修复 CLS 市场情绪嵌套路径提取

日期：2026-12-08

## 发现

`market_sources` 是多源聚合归档。CLS 市场情绪响应保存在 `cls_market_emotion` 下，其中 `limit_up_board` 还有梯队名、计数和晋级率等多层嵌套。碰撞加载器此前没有为这个混合标量/对象结构建立记录容器，且通用扁平化只展开一层，导致注册表精确路径 `cls_market_emotion.limit_up_board.高度板.continuous_rate` 未进入运行字段索引。

这不是盘中补采问题，也不能用跨来源值来填补。项目已有的保留期审计记录该路径在 26 个目录均为 `-`，属于低信息占位；本轮只修复路径可见性，不推断“高度板”的边界或晋级率定义。未知字段队列仍为 337 条，不更新注册表状态。

## 修改范围

- 为 `cls_market_emotion` 建立带完整端点路径的记录容器，并递归展开其中的字典叶值。
- 增加回归测试，确保深层 `continuous_rate` 和 `count` 保留完整路径及原值，不再落成无来源限定的裸叶字段。
- 未修改采集器、历史 raw、日期策略或来源映射；本轮没有采集、补采、健康探测、行情 API 请求或缓存刷新。

## 验证

- 定向快照回归：`tests/test_collision_snapshots.py` 13 项通过。
- `scripts/run_offline_checks.ps1`：通过；语法 322 个文件、类型检查 297 个源文件、Black 303 个文件、AxData 摘要、数据访问、字典同步、canonical contract、registry parity 均通过；离线测试 1,860 passed、1 skipped、52 deselected、12 subtests passed，用时 602.41 秒。
- `git diff --check` 在提交前通过。
- 未新增字段定案；日常未知字段保持 337 条。
