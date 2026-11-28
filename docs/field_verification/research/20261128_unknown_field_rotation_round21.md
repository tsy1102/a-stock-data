# 未知字段轮动第 21 轮：KPL `MoodNumCount.list.bl` 定案

## 本轮结论

精确字段 `市场源(market_sources)::kpl_up_down.broken_ratio` 已依来源内实证定案：项目当前固定的 KPL `MoodNumCount` 请求版本（`VerSion=5.23.0.4` / `apiv=w44`）中，`list.bl` 表示全市场成交金额相对前一交易日的百分比变动，公式为 `(qscln / q_zrcs - 1) × 100`，结果保留两位小数。25 个保留期完整响应 25/25 精确匹配；本轮未创建跨源映射。

同时依据注册表原有 `capture_evidence` 将原始键身份 `市场源(market_sources)::bl` 唯一定位到 `kpl_up_down.__raw_response__.list.bl`，按同一 25 批审计补齐该精确 raw 键的来源内语义；它与规范化字段是同一响应值。与此不同，`开盘啦(kpl)::bl` 是另一个注册表来源身份，本轮没有跨源套用该结论，仍留待逐源核验。

字段含义、误差、公开收盘核对、版本范围及未消除的旧版冲突见[实证裁决](../adjudications/20261128_kpl_moodnumcount_bl_evidence.md)、[规范化路径机器裁决](../adjudications/20261128_kpl_moodnumcount_bl.json)、[原始键裁决](../adjudications/20261128_kpl_bl_raw_alias.json)和[逐批 raw/meta 哈希复算表](20261128_kpl_moodnumcount_bl_formula_audit.csv)。`RiseFallAnalysis.info[0][4]` 的 `kpl_broken_ratio.broken_ratio` 仍是另一个已定案的涨停破板率字段，不能与本路径混用。

社区旧接口记录的 w43 / `5.22.0.2` 示例仍是冲突线索：样例内数值不符合当前公式，但缺少日期、原始响应和哈希；其 API/App 版本与项目当前 w44 / `5.23.0.4` 不同。本轮没有把差异归因于版本变化，定义范围明确限于本项目代码固定的版本。升级 KPL 请求版本时需要重核本字段。

## 数据采集状态

一次性采集运行时间为 2026-11-28 08:00，采集目标交易日为 2026-11-27。东方财富 Push2、K 线、资金流和 `ulist239` 四个主要单元均为 20/20、无错误；缓存/幂等命中未添加新的东财请求，因此没有理由据此调整东财限流。ZHB 当时 20/20 收到的是 `zhb_20261126.zip`，并按来源文件名保留为目标日 11/27 的 stale/partial 状态；第二次尝试须等待三小时冷却结束后再单独核对。

补采结果：2026-11-28 11:02:35 冷却期后仅运行 `--date 20261127 --only zhb`，20/20 收到且无缺失，文件名与 ZHB 实际数据日均为 `zhb_20261127.zip`，最终 `meta.sources.zhb.freshness=current`。东财及其他来源未重跑。补采前的 `raw_zhb.json` 与 `meta.json` 已复制到本地 `.tmp/zhb_retry_backup_20261128_1102/` 供前后核对；成功后的 `meta.json` 是当前权威采集状态。

## 队列变化

- 日常主攻未知来源路径：575 → **573**。
- 全部来源路径 `unverified`：695 → **693**。
- 聚合字段 `unverified`：618 → **617**。
- 逐源 `conflict`：5，未变；聚合 `conflict`：205。
- 本轮退出破解目标：2 条同一 KPL 响应的注册身份（一个规范化完整路径、一个经捕获证据唯一映射的原始键）；主字典生成视图已同步，状态均为 `verified`。`E3` 仍是兼容性证据等级标记，不是待补齐的字段状态，也不阻止这些字段退出未知队列。

## 后续轮动

下一轮转向其他来源和不同证据类型，优先选择保留样本可以补证的候选；若仍调查 `ulist239.f63`，必须带来新的来源契约、独立数值或新样本证据，不能重复既有无结论的对撞。
