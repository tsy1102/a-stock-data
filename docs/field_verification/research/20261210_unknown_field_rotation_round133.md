# 未知字段轮转第 133 轮（2026-12-10）

## 本轮范围

按更新后的 `AGENTS.md` 和字段裁决流程重新审查当前项目状态，复核 KPL 来源身份、保留期内采集归档、注册表中的历史裁决以及当前破解队列。执行的是历史证据审查；本轮未运行采集，也未修改任何 raw 或 ZHB 样本。

开始时工作区没有用户未提交改动；本地 `master` 相对 `origin/master` 领先 11 个提交。本轮只形成新的本地提交，不推送远端。

## 裁决

将两条含义不唯一的旧身份 `开盘啦(kpl)::code`、`开盘啦(kpl)::vol_ratio` 标记为 `disproved / retired_legacy_path`，从默认破解队列移出。这里否定的是历史身份的唯一性，不是任一具体业务字段或取值。

- `开盘啦(kpl)` 在来源血缘表中指向复合 `market_sources` 容器。32 份保留期归档中，30 份 `closed/ok` 的五条 `code` 完整路径共有 71,091 个叶值；其中包含 KPH 路径，没有根级 `code`。两份 `closed/partial` 归档不用于裁决。按旧裸名无法选择唯一 KPL 字段。
- 独立 `DailyLimitPerformance` 路径以 `开盘啦(kpl_limit_up_detail)` 登记。31 份新格式归档共 2,426 个显式身份代码，全部为六位代码，并与证券键和 raw 响应首列逐项一致；2026-10-15 的 30 条旧格式记录缺少显式身份块，不用于该项验证。此身份不能反向证明旧裸 `kpl::code` 的唯一含义。
- 聚合响应中的 `vol_ratio` 只定位到 `kpl_plate_strength[].vol_ratio` 板块路径。已有的来源内裁决仅适用于精选板块 `RealRankingInfo / ZhiShuRanking / ZSType=7 / Type=1`；它不适用于历史采集的 `Type=5`，也不适用于独立的 W8 个股路径。因此不把任何现有量比释义转移给旧裸名。
- 注册表保留旧 `kpl::code` 的原始错误 E3 项，并补记其误归属证据撤回；`kpl_w8::code`、`kpl_w8::vol_ratio`、KPL 明细与精选板块的精确路径各自保持原状态。

逐归档路径、状态、日期和 SHA-256 见[完整路径审计表](20261210_kpl_legacy_code_path_audit.csv)；KPL 明细身份逐日清单见[身份清单](20261210_kpl_limit_up_detail_identity_manifest.csv)。裁决记录及哈希见[身份裁决](../adjudications/20261210_kpl_legacy_field_identities.md)。

## 暂缓字段

`开盘啦(kpl_w8)::lead_count` 保持 `unverified`。W8 样本数值变化不能单独确认“领涨”的计数对象、时间窗口或范围；现有官网产品介绍和第三方其他接口文档均未把该术语精确绑定到 W8 字段路径。已登记可重启条件，当前两份样本没有新增可证伪证据前不重复扫描。详见[未决字段复查](20261210_kpl_unresolved_fields_followup.md)。

## 队列变化

- 日常来源路径：2,823 条；其中 `unverified` 322、`candidate` 0、`conflict` 0、`disproved` 404。
- 另有 137 条 `verified` 路径的释义或单位元数据不完整，以及 144 条历史来源路径；这些数字与日常未验证队列分别统计。
- 日常未验证路径从 324 条减至 322 条，减少的是两条退役旧身份；本轮没有新增字段释义定案。

## 验收

- `scripts/run_offline_checks.ps1`：通过。Python 语法检查 336 个文件；mypy 检查 305 个源文件无问题；Black 检查 317 个文件、0 项格式错误；数据访问、字典同步、canonical contract 与注册表双重 parity 闸门均通过。
- 离线测试：1,944 passed、1 skipped、52 deselected、12 subtests passed；0 失败。真实联网测试未运行。
- `git diff --check`：通过。

本轮仅形成本地提交，不推送远端。
