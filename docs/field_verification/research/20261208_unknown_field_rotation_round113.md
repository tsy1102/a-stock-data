# 未知字段轮动第 113 轮：KPL 涨跌计数归一化输出

日期：2026-12-08

## 核查与结果

本轮只查阅本地保留的 raw、逐源采集元数据、适配器代码和官方静态产品说明；没有运行采集、补采、健康探测、接口试探或缓存刷新。

主字典中 `市场源(market_sources)::zt_num` 与 `::dt_num` 仍未验证，但相应的原始键 `::ZTJS` 与 `::DTJS` 已有来源内定案。`get_kpl_up_down()` 将两个原始键分别转为整数并写入 `kpl_up_down.zt_num` / `kpl_up_down.dt_num`。本轮沿用原始键已核验的计数语义，只补齐归一化字段的定义，不建立跨源映射。

采集时点审计排除了把事后全局运行时间当作逐源时间的做法：25 个成功保留响应中，8 个有精确 `market_sources.kpl_up_down.collector_started_at`，均为北京时间 15:00 后；原始 `ZTJS`→`zt_num` 与 `DTJS`→`dt_num` 各 8/8 相等。另 17 个没有逐接口时刻，全部排除。8 个合格记录的 `source_as_of_date` 均为空，所以没有把请求目标日、目录日或其他端点日期当作 MoodNumCount 实际数据日。逐条证据与哈希见[审计表](20261208_market_sources_kpl_up_down_normalization_audit.csv)。

## 本轮改动

- `市场源(market_sources)::zt_num` 定为 `kpl_market_limit_up_count`，单位“只”。
- `市场源(market_sources)::dt_num` 定为 `kpl_rise_fall_limit_down_stock_count`，单位“只”。
- 应用裁决工具重生成主字典视图；未改采集代码、来源血缘、日期策略、缓存、限流或 raw 数据。
- 日常未知字段由 337 条降至 335 条。

## 验证

- 裁决预览与应用：`scripts/apply_collision_adjudications.py` 成功，新增 2 条来源内语义定案、0 条跨源映射。
- `scripts/run_offline_checks.ps1`：通过。语法 322 个文件、mypy 297 个源文件、Black 303 个文件、数据访问/字典同步/Canonical contract/registry parity 均通过；离线测试 1,860 passed、1 skipped、52 deselected、12 subtests passed，用时 625.04 秒。
- 版本从 17.8.89 升至 17.8.90；本轮未推送远端。

## 边界

这次证明的是同一 KPL 响应中已核验原始计数到项目归一化输出的转换关系。官方说明支持产品层的涨跌家数和涨停/跌停类别，但不发布该私有 API 的键级 schema。证券范围、特殊证券处理、精确刷新时点和来源实际数据日期仍未确认；若未来需要这些结论，应先取得满足时段和来源日期规则的新证据。
