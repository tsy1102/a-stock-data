# 未知字段轮动第 26 轮：CLS 两市成交额

## 本轮破解

本轮核对 `市场源(market_sources)` 中 CLS 子响应的两条精确路径：

- `shsz_balance`：财联社市场情绪响应中的沪深两市成交额文本，收盘样本以“万亿”表示。
- `shsz_balance_change_px`：沪深两市成交额相对上一交易日的有符号变化金额文本；正值表示放量，负值表示缩量，样本单位为亿元。`px` 后缀不代表价格或百分比。

项目通过 `get_cls_market_emotion()` 调用 `levistock.market_emotion_cls()`，将其非空字典写入 `raw_market_sources.json → cls_market_emotion`。逐源注册仍使用复合来源名 `市场源(market_sources)`；本轮只裁决 CLS 子响应的两个完整路径，不把同一采集容器内的 KPL/KPH 分支当作同一接口。

按 `MIN_CAPTURE_DATE=2026-10-15` 扫描到 26 个非空收盘响应批次，并逐一对应财联社同日收盘报道。成交额 26/26 在原始显示精度内吻合：24 个金额数值精确相等；11 月 10 日 `1.5万亿` 对 `1.49万亿`、11 月 18 日 `1.37万亿` 对正文精确值 `13695.63亿元`，分别落在接口显示精度半步长内。成交额变化的方向和金额 26/26 精确吻合。逐批报告页面、接口值、精度残差、来源元数据及 raw/meta SHA-256 见[来源内实证报告](../adjudications/20261128_cls_shsz_turnover_semantics.md)和[逐批审计表](20261128_cls_shsz_turnover_sample_audit.csv)。

### 日期、采集状态与替代解释

- CLS 响应没有提供来源实际数据日；`meta.source_as_of_dates` 中也没有 `market_sources` 日期。官方文章日期及逐项值只用于这些具体批次的人工见证，不由目录名或采集运行日自动推导来源日期，不新增日期继承规则。
- 26 个父 `market_sources` 批次中，25 个状态为 `ok`，1 个为 `partial`。唯一 partial 的错误路径是 `kpl_sentiment.__error__`；CLS 子树及两个目标字段仍存在，不能误报成 CLS 采集失败或字段缺失。
- 同批 `preview_balance` 与 `shsz_balance`、`preview_balance_change_px` 与 `shsz_balance_change_px` 分别 26/26 同值。Levistock 上游将 preview 字段描述为“今日预测量能”及“预测量能较上日变化”。现有 26 批全部为收盘阶段，不能区分盘中预测值与收盘实值；这两条路径保留未知，且不与成交额字段合并。
- 财联社收盘文章提供的是页面/报道层证据，并非 CLS 接口 schema；本轮不声称已还原精确计算公式、盘中刷新行为或交易所清单细节，也不建立跨源映射。

## 队列变化

- 日常未知字段：565 → 563。
- 全部来源未验证路径：685 → 683。
- 来源内已验证路径：1,943 → 1,945。
- 聚合歧义 204、聚合定义不完整 141、状态冲突 5 均未变化。
- `preview_balance` 与 `preview_balance_change_px` 仍在未知队列中。

## 验收

字段 registry 已由裁决工具更新，`field_dict.md`、`field_matrix.md`、`unknown_fields.md`、`field_aggregate_review.md` 等视图已重生成。`scripts/run_offline_checks.ps1` 全量离线验收通过：语法 302 文件、mypy 279 文件、Black 285 文件均通过，AxData 摘要/数据访问闭包/字典同步/规范契约/registry parity 均通过；离线测试 1,715 passed、1 skipped、52 deselected、12 subtests passed。`git diff --check` 及本地提交结果在提交前完成并核验。
