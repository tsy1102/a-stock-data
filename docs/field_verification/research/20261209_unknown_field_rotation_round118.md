# 未知字段轮动第 118 轮：暂缓无响应值的 `ulist239::f93`

日期：2026-12-09；版本：17.8.95。

## 结论

`东财-ulist239(np/get)::f93` 继续保持 `unverified`。本轮将该精确路径登记为 `collision_target_reviews.json` 中的 `deferred`，只暂停重复碰撞，不从主字典删除、不标记为非字段，也不接受早期“块内保留空位”的猜测为语义结论。

## 证据

- 采集器在 [`capture_catalog.py`](../../../scripts/capture_catalog.py) 将 Ulist 的基础请求范围设为 `f1-f250`；[`capture_http_collectors.py`](../../../scripts/capture_http_collectors.py) 将该范围用于 Ulist 请求。`f93` 已被明确请求，因此近期响应缺少该路径不是因为采集器字段选择遗漏。
- [`2026-12-08 东财低信息审计`](20261208_eastmoney_low_information_audit.json) 的审计范围仅包含保留期内非盘中 Push2/Ulist 样本。6 个合格批次中，Ulist 每批有 20 条日期锚记录与目标数据日一致，合计 120 个股票日；`f93` 为 0 条观测、120 条缺失。审计没有执行采集。
- 2026-09 的历史轮次曾尝试把 `f90-f95` 当作阶段涨跌幅，后续对撞撤回了该假设；当时只把 `f93` 的“块内空位”作为推测。2026-09-21 对 29 个历史有效日的报告也记录 `f93` 无数据，未能建立字段释义。旧报告只用于确认曾反复尝试，不替代当前保留期样本。
- 静态公开资料未给出精确释义。[OpenCLI 的 Eastmoney 字段参考表](https://github.com/jackwener/OpenCLI/blob/main/skills/opencli-adapter-author/references/field-conventions.md)列出常用字段但未说明 `f93`；[FinShare 的 Eastmoney 适配器](https://github.com/finvfamily/finshare/blob/main/finshare/sources/eastmoney_source.py)在请求字段中包含 `f93`，其解析代码没有提供该字段的业务定义。两者都是第三方实现，不构成第一方契约或定案证据。

## 处理

- 未修改 `field_registry.json`，也未修改采集器、来源路由或请求范围。
- `collision_target_reviews.json` 暂缓这一完整来源路径，直到出现合格非空响应、东方财富第一方精确契约，或能逐值证伪候选语义的独立权威定义。
- 未验证字段数仍为 332；目标暂缓不会把字段从主字典或未知字段队列中删除。
- 本轮没有进行行情采集、补采、健康探测或接口试探。外部查询仅查看静态 GitHub 代码/文档。

## 验证与交付

- `scripts/run_offline_checks.ps1`：通过。Python 语法 322 个文件、mypy 297 个源文件、Black 303 个文件；AxData 摘要、数据访问边界、字典/附录同步、Canonical contract、Registry 双重 parity 均通过。
- 离线测试：`1860 passed, 1 skipped, 52 deselected, 12 subtests passed`，581.20 秒；按项目规则排除 `real_network`。
- `git diff --check`：通过。
- 离线验收自动刷新了 `COLLISION_RULES.md` 的生成日期但规则内容未变；已恢复仅日期的差异，不纳入本轮提交。
- 本轮版本由 `17.8.94` 升至 `17.8.95`；按目标只提交本地，不推送远端。
