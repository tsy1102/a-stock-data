# 未知字段轮动第 37 轮：开盘啦精选板块 `pe_now` / `pe_next`

## 核验对象与样本边界

本轮将 `市场源(market_sources)::pe_now` 与 `::pe_next` 作为一对字段核验；两条完整路径在 `field_registry.json` 中均为 `unverified`，现有 `meaning`、单位和规范名为空。项目适配器 `stock_common/sc_kpl.py::get_kpl_plate_strength` 请求开盘啦 `RealRankingInfo`、`ZSType=7`，把原始响应 `row[15]` 与 `row[16]` 分别解析到这两个路径，并在 `capture_raw` 下保留整行和原列。

按 `scripts/capture_retention.py::MIN_CAPTURE_DATE` 的边界，审计 2026-10-15 起 25 个含精选板块响应的留存目录，共 500 行、127 个不同板块代码，每个响应 20 行。逐条十进制定点比较结果：

| 检查 | 结果 | 说明 |
|:--|--:|:--|
| `pe_now` = 同行 `raw_columns.col_15` = `__raw_row__[15]` | 500/500 | 解析位置和值完全对应 |
| `pe_next` = 同行 `raw_columns.col_16` = `__raw_row__[16]` | 500/500 | 解析位置和值完全对应 |
| 两字段非空 | 各 500/500 | 已观测行均有数值 |
| 两字段非零 | 各 462/500 | 另有 38 行两字段同时为零 |
| 两字段相同 | 38/500 | 相等仅出现在两值均为零的行 |
| 非零成对值中 `pe_next < pe_now` / `>` / `=` | 422 / 40 / 0（共 462） | 字段不是同值别名；方向关系也不是恒定的 |

逐行值见[500 行字段与原始槽位审计](20261129_kpl_plate_pe_pair_samples.csv)，每个批次的目标目录日、采集元数据状态以及 raw/meta 哈希见[批次清单](20261129_kpl_plate_pe_pair_capture_manifest.csv)。25 批均未提供 `source_as_of_date`。目录日、自然采集日和请求发生时间不能替代来源实际日期，因此本轮不把这些目录当成 25 个已确认行情日，不与其他来源的每日估值做逐日碰撞，也不以历史数值变化反推 PE 更新频率。

规范 LF SHA-256：样本表 `e87db9a703d472d77daedb5d1a454e562acb944fa005c6adda917e3d32eac47d`；批次清单 `bbc33b1d6400e6389b2515b573b52cd3639cae179175e3ad847153384e80dc9c`。摘要由 `scripts/evidence_hash.py` 计算。

## 官方资料与第三方线索

- [开盘啦官方区间强度说明](https://www.kaipanla.com/article/38493)和[官方行情教程](https://www.kaipanla.com/article/39810)说明了精选板块、板块强度和题材库等产品功能，但没有定义本接口 `RealRankingInfo` 的 PE 列、算法、报告期或统计单位。对官网以“今PE”“明PE”和“市盈率”等关键词检索，也未找到字段级 API 契约。
- [第三方 KPL 接口表](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.tables.md#L774-L799)给出同一 `RealRankingInfo` / `ZSType=7` 19 列响应样例，并把零基索引 15、16（第 16、17 个位置）标为“今PE”“明PE”。同仓库的[客户端映射](https://github.com/LowellLee/kpl/blob/master/kpl_client.py#L1499-L1552)将 `r[15]` / `r[16]` 命名为 `pe_today` / `pe_next`。这为本项目的列位置提供了直接的第三方逆向线索，但两份文件属于同一个仓库，不能按两份独立来源累计证据，也不是开盘啦官方接口契约。
- 第三方标签支持“今 PE / 明 PE”的候选释义。其“明”具体指下一年度、预测年度还是其他统计期，PE 是个股 PE 的聚合、整体法、算术平均或其他口径，如何处理亏损/无 PE 成分，字段单位和更新时间，都没有得到官方定义或可独立复核的样本解释。38 个双零记录只能说明响应中该对槽位同时返回 0，不能据此宣称官方把 0 定义为空值。

## 裁决与后续

现有证据足以确认项目解析路径精确对应原始响应第 15、16 列，并且这两个列值在样本中不是同一字段；第三方资料强烈提示其显示标签为“今 PE”和“明 PE”。但缺少官方字段定义或能将该标签及统计口径绑定到原响应列的官方页面证据。故本轮不把候选标签升级为来源契约，不填写主字典释义/单位，不建立映射，也不改采集代码；两个路径继续为 `unverified`。全局未知数保持日常 547、全来源 667。

已检查官方精选板块/行情介绍，没有找到这对 PE 列的定义。本候选暂不重复轮转；若后续取得开盘啦官方字段表、官方应用页面中同时展示板块代码与这两项 PE 的可核查观测，或可追溯的正式口径材料，再按来源内定案流程重审。下一轮切换到其他尚未研究且证据可区分的路径。

## 本轮验收中发现的证据校验问题

第一次完整离线验收在 CLS 两市成交额裁决的历史样本测试处失败：审计表保存的 2026-11-27 `meta.json` 快照哈希为 `080c8d…cf7d`，当前忽略文件的哈希为 `87e38a…fda9`。该批 `raw_market_sources.json` 哈希仍与审计表一致；审计表中的目标数据日、运行日期/时间、行情阶段、CLS 状态、来源采集日期/时刻及来源日期等 8 项定案相关元数据，在 26 个批次均与当前 `meta.json` 一致。`meta.json` 被 `.gitignore` 排除，包含后续可刷新的派生验证信息，因此整文件哈希不能作为当前文件永久不变的断言。

已将 `tests/test_registry_parity.py` 中这项检查改为：保留并验证审计时的 64 位 SHA-256 记录格式；对原始响应仍要求整文件哈希完全一致；对当前元数据逐项验证影响样本资格的 8 个稳定值。未重写 CLS 裁决证据、注册表或历史哈希。修正后的定向用例 `test_cls_shsz_turnover_semantics_are_registered_with_hashed_samples` 通过；完整 `scripts/run_offline_checks.ps1` 通过，语法 302 个文件、mypy 279 个文件、Black 285 个文件及数据访问/字典同步/canonical/registry 闸门均通过，离线测试 1,715 通过、1 跳过、52 个 `real_network` 用例按默认规则排除，12 个 subtests 通过。
