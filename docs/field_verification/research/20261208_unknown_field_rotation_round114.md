# 未知字段轮动第 114 轮：CLS 涨停梯队分组计数

日期：2026-12-08；版本：17.8.91。

## 本轮结果

- 全量递归扫描保留期 31 份 `raw_market_sources.json`，证明历史裸身份 `市场源(market_sources)::count` 没有唯一运行路径：根级 `count` 为 0/31，叶名只出现在 CLS 梯队四条完整路径。仅退役该歧义身份，保留原注册表状态快照；未影响 `reports::count`、`同花顺-fuyao::count` 等其他来源。
- 四条完整路径分别定案为 CLS 涨停梯队“一板”“二板”“三板”“高度板”分组股票家数，单位“只”。七个精确的 CLS 子接口采集时刻均在北京时间 15:00 后，状态为 `ok`；四组和 7/7 等于同响应涨停数及财联社同日文章的涨停总数，除一板外的和 7/7 等于文章的连板股数，无反例。
- 七批 `source_as_of_date` 均为空。文章值仅为这七批的人工日期/数值见证；未把请求日、目录日或全局运行时间扩展成通用日期规则。精确分组边界、特殊证券过滤和组间集合关系未定案；不创建跨源 mapping。
- 路径清单覆盖 31 个保留期 raw；语义样本表含逐接口时间、状态、计数、CLS文章链接及 raw/meta SHA-256。见[路径盘点](20261208_market_sources_count_path_inventory.csv)、[七批样本核验](20261208_cls_ladder_count_sample_audit.csv)和[裁决说明](../adjudications/20261208_market_sources_cls_ladder_counts.md)。

## 采集时点复核

本轮没有运行采集、补采、健康探测、行情接口请求或缓存刷新。另对近期操作及当前碰撞器作离线核查：2026-12-07 09:13 的续采在盘前、目标数据日为 12-04，但结果失败或部分失败，未产生合格新增收盘样本；由于当前破解任务只授权使用已有材料，这次续采本不应由代理自行发起。12-07 13:09 的 Push2Delay 健康探测发生在盘中，是执行错误；无有效响应，未写入 raw/meta 或碰撞证据。当前全历史碰撞报告列出的 12 个历史盘中来源批次均被排除出收盘输入，采集时段未知样本为 0。此审计不把既有盘中操作当作本轮字段证据。

## 验证

- 裁决工具完成 4 条完整路径的来源内实证定案；歧义裸路径按 `retired_legacy_path` 处理。
- 注册表派生视图已重生成；`field_dict.md`、`field_matrix.md`、`unknown_fields.md` 和聚合审阅视图同步更新。日常未知字段从 335 条降至 334 条。
- 本地版本由 17.8.90 升至 17.8.91；仅计划本地提交，不推送远端。
- 定向回归 `test_capture_evidence_preserves_adjudicated_status_and_traceability`：1 passed。
- `scripts/run_offline_checks.ps1` 完整离线验收通过：语法 322 文件、mypy 297 文件、Black 303 文件均通过；数据访问、字典同步、canonical contract 与注册表 parity 均通过；离线测试 1860 passed、1 skipped、52 deselected、12 subtests passed（594.05 秒）。
- `git diff --check` 通过；仅报告已有文件的 CRLF/LF 转换提示，不影响检查结果。
