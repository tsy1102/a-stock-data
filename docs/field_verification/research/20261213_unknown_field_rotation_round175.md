# 未知字段轮转第 175 轮：隔离东财研报 qType 请求范围

日期：2026-12-13。基线版本：17.9.45；本轮版本：17.9.46。复核未验证路径 `reports::emIndustryCode` 与 `reports::orgType`。本轮只研究东财 `report/list`，不运行正式采集器、健康检查或补采；不写入主字典语义。

## 结论

- 东财个股研报 `qType=0` 与行业研报 `qType=1` 使用相同 URL，但请求参数改变了记录范围。项目 `get_reports()` 使用 `qType=0`，`get_industry_reports()` 使用 `qType=1`。`qType` 是请求身份的一部分，不能把行业研报响应直接并入历史个股研报碰撞样本。
- 对行业研报发出一条限流的只读请求（2026-12-13 06:45:18+08）：筛选 `industryCode=1032`、报告发布时间范围 2026-01-01 至 2026-12-13、每页 100 条。接口返回 87 条、1 页。逐行样本保存于[本轮 qType=1 样本表](20261213_reports_qtype1_industrycode_1032_round175.csv)。原始响应未保存，仅记录 SHA-256 `2fa48ee7a656b817e382d0ddc0db23e4b91a64489552dd07586e42aab08309f6`（106,603 字节）；可复核明细以保存的 87 行 CSV 为准。
- 87 行的 `industryCode` 均为 `1032`，`industryName` 均为“风电设备”。[东财行业研报页面](https://data.eastmoney.com/report/industry.jshtml?hyid=1032)也显示该行业名称，支持 `industryCode=1032` 与当前页面筛选类别相符；这不定义 `emIndustryCode` 的语义。
- `emIndustryCode` 在 87 行中有 86 行为 `101011`、1 行为 `101009001001`。这两个值不同于筛选参数 `1032`，但本轮没有找到能将此字段精确映射到官方编码表、适用对象和业务含义的接口契约。不能因字段名或数值形态而定案。
- `orgType` 在 87 行中均为 `white`。这是一个 qType=1 样本内的恒定值，仍无法区分业务分类、展示标记或其他用途，不能定案。
- 原 qType=0 留存样本审计仍是当前注册路径的直接证据：30 个合格归档、12,001 次观测、447 个去重报告中，`emIndustryCode` 全为空、`orgType` 全为 `white`。本轮没有新 qType=0 样本，也没有对该结论进行反向外推。
- 注册表和主字典均不变，日常未知字段仍为 309。两个 qType=0 目标继续 `deferred`；qType=1 结果不能用于解除 qType=0 暂缓，也不能作为其释义证据。

## 采集范围审查

项目已有 `get_industry_reports()`，但日常 `collect_reports()` 只调用个股研报 `get_reports()`，即 qType=0。行业研报是不同请求范围，不是另一家提供方。当前字段注册身份没有把请求参数编码进字段路径，因此本轮不将 qType=1 自动登记为现有 `reports::*` 身份，也不改日常采集器。若后续要把 qType=1 纳入常规采集，应先建立独立的请求范围/样本身份，记录 qType、行业代码、分页和发布时间范围，并单独保存其 raw/meta；行业接口按行业筛选，不应简单复制个股 20 只股票池的采集语义。

首次宽范围探索请求的响应未持久化，本轮不把它作为证据或统计。正式样本只采用上述保存的 87 行定向查询。搜索结果未能为 `101009001001` 提供可核验的官方定义；搜索无结果不是字段不存在的证明。

## 证据与复核条件

- [本轮 qType=1 样本表](20261213_reports_qtype1_industrycode_1032_round175.csv)，SHA-256：`3b48d3d67d28d3861cb6f5ff74b6fd97dcc658d612d76c7f0e7155957a3a6d6a`。
- [第 78 轮 qType=0 历史低信息审计](20261207_unknown_field_rotation_round78.md)及该轮归档清单、机器可读汇总。
- 项目请求实现：`stock_common/sc_datasource/_financials.py::get_reports()`（qType=0）、`stock_common/sc_datasource/_industry.py::get_industry_reports()`（qType=1）；日常入口：`scripts/capture_context_collectors.py::collect_reports()`。
- `reports::emIndustryCode` 仅在合格 qType=0 样本出现非空值并可对照精确官方定义，或官方契约精确映射当前 qType=0 路径后，重开语义裁决。`reports::orgType` 仅在 qType=0 出现可区分的新值及来源内/官方结构证据，或官方契约精确解释其当前路径后重开。若研究 qType=1，应先建立独立路径身份，不与这两条 qType=0 目标混用。

本轮没有字段定案、没有正式采集或补采，也没有因自然日与报告发布时间差异判定数据过期。
