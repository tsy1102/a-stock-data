# 未知字段轮动第 17 轮：碰撞目标范围校准

审计日：2026-11-28。第 16 轮新来源契约登记后，重新碰撞时发现报告把多个运行时路径统一计作 `unverified` 主攻目标。本轮追到选择器逻辑根因、修正默认筛选并重跑七日窗口；没有写入新的字段语义。

## 1. 根因与修复

- `scripts/collision_registry_context.py` 之前只排除了 `verified` 和 `disproved` 身份。只要运行样本路径未映射到注册表，或 registry 状态为 `candidate` / `conflict`，路径就会被 `is_verified() == False` 当成未知目标。
- 这造成“未验证主字典目标”计数混入未登记运行路径和冲突字段，实际对撞也为这些路径生成 L4/相关性噪音。
- 现在默认左侧目标必须由 `field_registry.json.source_fields` 中精确登记为 `unverified` 的身份映射到运行路径。未登记路径仍留在来源覆盖诊断；`candidate` / `conflict` 留在各自复核队列，不计入主字典未知字段目标。ZHB 合并视图按既有规则保留“至少一个拥有者仍为 unverified”的目标特例；全体拥有者已解决时仍排除。
- 更新 `collision_rules.py` 及其生成镜像，并增加真实 registry 回归用例，覆盖 `ulist239.f63`、冲突 `ulist239.f145`、未登记 IPO/KPL 路径、派生 `st_list.price` 和 ZHB 多拥有者视图。

## 2. 原报告的身份复核与最终碰撞

首版报告列出的 7 个运行路径重新映射后，只有 `东财-ulist239(np/get)::f63` 是主字典的精确 `unverified` 目标。其余分类为：

- `东财-ulist239(np/get)::f145`：registry 状态为 `conflict`，不是未验证目标。
- `kpl.raw_columns.col_02`、`event_dc.ipo_calendar[].PE_TTM`：只有运行样本路径，没有对应的精确未验证 registry 身份。
- `st_list.price`、`st_list.pct_change`、`st_list.st_type`：项目路由/派生输出，不是独立的主字典上游字段身份。

应用修复后的最终报告为[2026-11-28 七日碰撞报告](../20261128/round17_registry_scope/20261128_collision_report.md)：读取 6 个采集目录、7 个有效交易日、1,391 个字段和 434,268 条样本值；精确未验证主攻目标为 1，L1、L1-C、L4 均为 0。唯一目标 `ulist239.f63` 有 47 条相关性方法线索，全部来自 2026-11-27 单日，没有共享股票留出验证，不构成语义证据。此前 2026-11-27 的专项审计已排除“开盘金额”直译和固定倍率；本轮没有重算旧候选，也没有新定案。

本轮日常未验证来源路径仍为 576 条，冲突仍为 5 条；筛选修复不改变 registry 计数。完整碰撞 JSON 为可重建的本地采样产物，按 `.gitignore` 不入库，Markdown 摘要入库。

## 3. 轮动边界复核

- 截图中六个 `finance_batch[]` 拼音路径当前均已在主注册表验证。前两项虽与旧 ELTDX 拼音标签冲突，但已有 2026-11-11/13 的适配器槽位、历史值迁移和发行人三季报对照记录；本轮不把已验证字段重新加入目标。其余四项同样各有来源内证据。精确范围见[截图字段证据索引](../adjudications/20261113_tdx_image_finance_fields_evidence.md)。
- `东财-push2(stock/get)::f153/f154` 仍是未验证身份，但保留样本分别恒为 3/4，按低信息规则不进入数值碰撞；`f152` 的官方格式器契约不外推到它们。要重启须有非恒值样本或字段专属官方定义。
- `ulist239.f63` 当前没有新日期或新型证据，继续轮转到其他已登记未验证路径；不得把本轮空候选解释为字段已破解。

## 4. 回归

- `tests/test_collide.py`：72 项通过。
- `scripts/run_offline_checks.ps1`：完整离线验收通过；语法、类型、格式、数据访问边界、同步闸门、canonical contract、registry parity 均通过，测试为 1,714 passed、1 skipped、52 deselected、12 subtests passed（457.18 秒）。52 个 `real_network` 用例按规约未执行。
- `git diff --check`：通过；本轮只做本地提交，不推送远端。
