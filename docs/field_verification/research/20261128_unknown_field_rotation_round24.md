# 未知字段轮动第 24 轮：KPL `MoodNumCount` 成交额原始键

## 本轮结论

为主字典中仍处于未知状态的两条精确身份补齐来源内语义和原始路径证据：

- `市场源(market_sources)::qscln`：KPL `MoodNumCount.list.qscln`，该响应对应市场日的全市场成交金额，原始整数单位为万元。
- `市场源(market_sources)::q_zrcs`：KPL `MoodNumCount.list.q_zrcs`，该响应对应市场日前一交易日的全市场成交金额，原始整数单位为万元。

这两项的归一化输出 `total_amount_wan` / `prev_amount_wan` 在 2026-11-27 已完成来源内实证；本轮补齐的是未知队列中的精确 raw 键身份。保留期 25 个完整响应的 raw→适配映射两项均 25/25 相等；其中 8 个批次有独立日期见证并用于语义核对。17 个日期未独立确认的批次只用于路径和值映射检查，未拿目录日期替代来源日。完整裁决和误差边界见[实证报告](../adjudications/20261128_kpl_moodnumcount_amount_raw_alias_evidence.md)、[机器决定](../adjudications/20261128_kpl_moodnumcount_amount_raw_alias.json)及[逐批审计 CSV](20261128_kpl_moodnumcount_amount_raw_alias_audit.csv)。

本轮不把相同短代码的 `开盘啦(kpl)`、`开盘红(Levistock适配)` 记录自动定案，不新增跨源映射、来源谱系或日期规则。官方 KPL 网页提供的是市场量能功能语境，不是私有 API 的键级 schema。2026-11-27 对照的变化额仍有 1.263 亿元未解释差异，原样保留。

实证材料记录的 `stock_common/sc_kpl.py` SHA-256 是原始路径审计时的文件快照；之后只在函数 docstring 增加了本裁决链接，未改动适配执行逻辑。

## 队列变化

- 日常未知字段：569 → 567；全部来源未验证：689 → 687；来源内已验证路径：1,939 → 1,941。
- 聚合审查中的歧义组 202 → 204，未完成组 143 → 141。两个 KPL 原始键已有来源内释义，但同码的 KPH、Levistock 等来源仍未决，聚合层因此将相应组明确列为歧义；没有新增跨源映射。
- 日常状态冲突保持 5。其余同名来源和未验证路径不因本轮结论而退出破解队列。

## 验收

`scripts/run_offline_checks.ps1` 全量通过：语法检查 302 个文件、mypy 279 个源文件、Black 检查 285 个文件；数据访问、分字典同步、canonical contract 和 registry 双重 parity 均通过，245 项来源语义裁决无问题；离线测试为 1,714 passed、1 skipped、52 deselected、12 个子测试通过（471.88 秒）。定向 registry parity 模块 43/43 通过。证据文件与逐批审计 CSV 的规范 LF SHA-256 均与机器裁决、审计记录一致；`git diff --check` 通过。本轮本地提交，不推送远端。
