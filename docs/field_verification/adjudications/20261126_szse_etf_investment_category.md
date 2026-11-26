# 深交所 ETF 投资类别字段定案（2026-11-26）

## 裁决

将 `沪深交易所::etf_sz.fund_category` 定案为**深交所基金列表中 ETF 记录的投资类别**，上游原字段为 `tzlb`；保留交易所返回的分类文本，单位为分类文本。该字段不同于同一响应中的 `jjlb`（基金类别），也不同于上交所 `ETF_TYPE`（ETF 细分类型）。本裁决只确认深交所这条完整来源路径，不建立与上交所或其他来源的映射。

## 证据

1. **官方字段标签和接口响应。** 2026-11-26 直接读取深圳证券交易所基金列表接口 `https://www.szse.cn/api/report/ShowReport/data`，请求 `CATALOGID=1000_lf`, `TABKEY=tab1`, `selectJjlb=ETF`。HTTP 状态为 200；响应元数据为 `name=基金列表`、`subname=2026-11-26`、`recordcount=782`。`metadata.cols.tzlb` 明确标为“投资类别”，同一响应将 `metadata.cols.jjlb` 标为“基金类别”。首屏记录中的 `tzlb` 值直接提供了对应类别。
2. **采集路径。** 当前代码 `stock_common/sc_datasource/_etf.py::_etf_shares_szse_host` 将接口 `data[]` 每行的 `rec.get("tzlb")` 原值写入 `etf_sz[].fund_category`；`scripts/source_lineage_api.py` 对 `etf` 不改写该路径，注册来源身份为 `沪深交易所::etf_sz.fund_category`。
3. **保留期完整样本。** 2026-11-26 采集目录的 `raw_etf.json` 来源状态为 `ok`，`etf_sz` 共 782 条、`fund_category` 782/782 非空。类别分布为 `股票基金` 712、`其它基金` 48、`债券基金` 19、`货币市场基金` 3。逐行值、采集目录、原始文件 SHA-256 见[完整样本审计](../research/20261126_szse_etf_category_sample_audit.csv)；接口元数据摘录见[官方响应记录](../research/20261126_szse_etf_category_official_response.json)；计数和哈希摘要见[审计摘要](../research/20261126_szse_etf_category_audit.json)。

## 边界

- 官方响应中的 `selectTzlb` 是查询筛选项，不是声明穷尽所有数据值的枚举。留存响应含 48 条 `其它基金`，但该文本未出现在当前筛选选项中；这不否定 `tzlb` 的官方“投资类别”标签。裁决保留源值，不补造封闭枚举或投资范围规则。
- `etf_sz[].date` 是同一记录中“当前规模”列的统计日期，只证明规模数据日期；不把它继承为投资类别的历史生效日期。此裁决不声明类别历史变更时点或刷新频率。
- `etf_sh.etf_type` 是上交所另一字段路径，具有自己的官方分类语义；两者不合并。

原始采集样本 `docs/field_verification/20261126/raw_etf.json` SHA-256：`6564280ff814b15898ac69bad3986f1b1fde69fdb914facd03adb480d01412c4`。
