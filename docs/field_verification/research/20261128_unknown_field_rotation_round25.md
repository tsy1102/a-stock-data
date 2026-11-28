# 未知字段轮动第 25 轮：KPL 精选板块 `vol_ratio`

## 本轮破解

依据同一 KPL 精选板块响应的原始行、项目适配器和公开接口样例，将以下两条精确来源路径完成来源内定案：

- `市场源(market_sources)::vol_ratio`：KPL 精选板块榜单的板块量比值；项目适配器把响应 `row[9]` 映射到该字段。
- `市场源(market_sources)::col_09`：同一响应的第 9 项（零基）原始列别名。

保留期 25 个非空批次、500 行、127 个板块代码中，归一化 `vol_ratio`、`raw_columns.col_09`、`__raw_row__[9]` 逐行 500/500 完全相等。另 1 个目录没有精选板块响应而排除。逐行审计、逐批 raw/meta 哈希和适配器文件哈希见[来源内证据报告](../adjudications/20261128_kpl_plate_vol_ratio_semantics.md)、[审计 CSV](20261128_kpl_plate_vol_ratio_audit.csv)及[批次清单](20261128_kpl_plate_vol_ratio_manifest.csv)。

公开 KPL 接口逆向资料的 `RealRankingInfo / ZhiShuRanking / ZSType=7` 样例将第 9 项标作“量比”；`w44 / 5.23.0.4` 样例仍在该位置标注“量比”。这不是官方 API 字段合同，因此定案只限该接口的字段标签/角色，不补造公式、参照时段、板块聚合方法、来源数据日或跨源关系。开盘啦官方文章页通过 Chrome 直访时无正文并自动跳回首页，官网首页也没有该榜单字段表，所以不把搜索索引摘要用作官方定义。逐页访问和第三方页面证据等级见[网页核验记录](../adjudications/public_web/20261128_kpl_plate_vol_ratio.md)。

机器裁决仅更新上述两条 `市场源(market_sources)` 路径，已重生成字段治理视图；未修改同名的 KPL 个股、KPH、TDX 或 Levistock 字段，没有增加跨源映射。

## 队列变化

- 日常未验证字段：567 → 565。
- 全部来源未验证字段：687 → 685。
- 来源内已验证路径：1,941 → 1,943。
- 聚合歧义组 204、聚合定义不完整组 141、状态冲突 5 均未变化。`vol_ratio` 在其他来源的记录仍需独立研究；本轮只让已核实的两条精确 KPL 路径退出未知队列。

## 验收与提交

初次全量验收发现 registry parity 测试中的固定预期集合未纳入本轮新定案的两条来源路径；同步更新该测试的 verified 路径、样本数和待核数预期后，定向用例通过。随后 `scripts/run_offline_checks.ps1` 全量通过：302 个 Python 文件语法检查、279 个源码文件 mypy、285 个文件格式检查、数据访问/字典同步/canonical contract/registry parity 闸门通过；离线测试 1,714 passed、1 skipped、52 deselected、12 subtests passed。`git diff --check` 通过。本轮改动本地提交，不推送远端。
