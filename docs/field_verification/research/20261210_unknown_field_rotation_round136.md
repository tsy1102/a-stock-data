# 未知字段轮转第 136 轮（2026-12-10）

## 本轮范围

在 R135 本地提交后，工作区干净，`master` 相对 `origin/master` 领先 14 个提交。按来源家族独立检查 `东财-push2(stock/get)` 的 50 条未验证字段；不把同号 Ulist、通达信、同花顺或其他来源当作自动碰撞对象。本轮没有运行采集器、补采或 Push2 网络请求。

## 日期合格的 raw 覆盖

只使用 `2026-10-15` 保留边界后的归档。7 个批次的 `meta.data_date` 与目录名相同，Push2 子来源状态为 `ok`、来源阶段为 `closed`；每批 20 条证券记录，且每条记录的同响应 `f86` 时间戳转换到北京时间后都等于该批 `data_date`，合计 140 个有效证券日记录。`f86` 的同行日期资格按[日期策略](../temporal_policy.json)判定。

样本日为 `20261106`、`20261109`、`20261110`、`20261117`、`20261118`、`20261127`、`20261130`。前 6 个来源响应于该交易日收盘后取得；`20261106` 批次在 11 月 8 日周日采集，但同响应 `f86` 证明返回值日期仍为 11 月 6 日。部分目录的根级 `run_datetime` 和 `capture_market_phase` 属于后续追加运行，不能覆盖原 `sources.push2.source_capture_started_at`；本审计按子来源状态、来源采集时刻、逐行 `f86` 和 `data_date` 判定资格，没有把根级运行时点替代成来源日期。

逐批 raw/meta 规范 LF SHA-256 和运行/来源时点见[样本清单](20261210_push2_stock_get_sample_manifest_round136.csv)。50 个字段的覆盖数、非空数和观测值见[字段覆盖表](20261210_push2_stock_get_unknown_fields_round136.csv)。

## 字段结果与处理

采集器明确请求 `stock/get` 的 `f1`–`f250`（[`capture_catalog.py`](../../../scripts/capture_catalog.py) 的 `EM_FULL_FIELDS` 与 [`capture_http_collectors.py`](../../../scripts/capture_http_collectors.py) 的 `collect_push2()`）。在 140 条合格响应记录中：

- 40 个未验证路径没有返回键。没有观察到不等于字段不存在、已退役或具有某种含义；保持注册表 `unverified`，仅在目标台账中搁置重复碰撞，等待精确来源字段或官方定义出现。
- 其余 10 个路径 (`f106`、`f114`、`f115`、`f123`、`f124`、`f125`、`f134`、`f153`、`f154`、`f199`) 均为 140/140 存在且每字段仅有一个恒定值。这 10 个目标已在 12 月 8 日登记搁置；本轮确认没有出现新变化，不重复创建条目，也不从恒值猜义。
- 未发现足以识别字段语义、单位或业务日期的反例或官方路径定义，未更新主字典字段含义、状态或采集逻辑。当前 raw 响应均成功，现有证据不表明采集器发生错误；它只证明这批响应没有包含那 40 个键。

网上可找到对 Push2 常见 `f` 编号的第三方汇总，但其覆盖 `clist/ulist/stock` 多条路线，不是东财对本项目 `stock/get` 的第一方字段契约；本轮不将其用于定案。[第三方通用字段速查](https://github.com/jackwener/OpenCLI/blob/main/skills/opencli-adapter-author/references/field-conventions.md)仅作为路线线索。

40 条没有合格响应值的精确身份已加入 `collision_target_reviews.json`，重开条件为出现符合日期资格的同路径非空 raw，或取得绑定到精确 `stock/get` 路径的第一方定义及可核对值。它们仍计入未知字段总数，不从注册表移除。

## 队列与版本

- 日常未验证字段仍为 307；candidate 0、conflict 0、disproved 419。东财 `stock/get` 未验证字段仍为 50，其中 40 条目标已搁置、10 条此前已搁置。
- 本轮没有语义定案，未知字段数量不变；通过精确日期证据筛除没有 raw 支撑的重复碰撞目标。
- 根版本从 `17.9.6` 升至 `17.9.7`，更新 `CHANGELOG.md`。

## 验收

完整离线验收 `.\scripts\run_offline_checks.ps1` 通过：

- Python 语法检查 336 个文件、mypy 305 个源文件、Black 检查 317 个文件均通过。
- AxData 摘要新鲜度、26 个生产脚本的数据访问闸门、同步检查、canonical contract、Registry parity 均通过；数据访问及同步无 hard fail/warning。
- 离线测试：1,945 passed、1 skipped、52 deselected、12 subtests passed，用时 565.11 秒；无失败。
- 目标搁置台账读取 130 条、无证据哈希警告；新加的 40 个 `push2.f*` 均被过滤为 deferred。
- 提交前 `git diff --check` 与证据哈希复核通过；提交钩子结果另记于最终提交状态。
