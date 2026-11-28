# 东方财富 `reports::encodeUrl` 研报详情页路由参数核验

## 裁决范围

核验注册表中的精确字段 `reports::encodeUrl`。它在历史参考材料中同时被称作“PDF 下载加密 URL 片段”和“编码 URL”，因此当前状态为 `conflict`。本轮只裁决项目 `report/list` 记录中该字段的来源内角色，不解释其编码算法，不把它当 PDF 文件标识，不创建跨源映射或日期锚。

## 项目路径

项目采集器 `scripts/capture_context_collectors.py::collect_reports()` 调用 `stock_common.get_reports(..., max_pages=1)`。`stock_common/sc_datasource/_financials.py::get_reports()` 请求东方财富 `https://reportapi.eastmoney.com/report/list`，并将 JSON `data` 中的记录原样追加到返回列表。因此 `reports::encodeUrl` 是该接口记录中的精确原始键，不是项目后续派生字段。

## 保留期归档扫描

扫描范围为 `MIN_CAPTURE_DATE` 之后现存的 25 个日期目录（2026-10-15 至 2026-11-27），每个日期目录的 `raw_reports.json` 与 `meta.json` 哈希、来源状态和字段计数均记录在[逐批审计 CSV](../research/20261128_reports_encodeurl_archive_audit.csv)。

- 24 个批次含研报记录，共 9,876 条记录；9,876/9,876 条都包含非空字符串 `encodeUrl`。
- 按每个批次内 `infoCode` 检查，未发现同一 `infoCode` 对应多个不同 `encodeUrl` 的情况。
- 2026-10-15 目录有 `raw_reports.json` 且元数据状态为 `ok`，但记录数为 0。该批次只能说明没有可审计记录，不计入字段覆盖或语义比较；其余 24 个非空批次覆盖不受影响。
- 所有非空归档记录的 `reportType` 均为 2（个股研报列表）；结论不外推到其他研报接口或其他 `reportType`。

## 官方详情页逐项核对

2026-11-28 18:27（Asia/Shanghai）在东方财富官方网站打开下列三条详情页。每条均按股票代码、`infoCode`、标题绑定至 `2026-11-27` 归档记录；详情页查询参数经 URL 解码后与 raw `encodeUrl` 完全相等，页面展示标题与归档 `title` 完全相等。页面 PDF 链接包含该记录的 `infoCode`，而不是使用 raw `encodeUrl` 作为 PDF 地址标识。

| 股票 | `infoCode` | 归档标题 | raw `encodeUrl` | 东方财富详情页 | 官方 PDF 链接 |
| --- | --- | --- | --- | --- | --- |
| 600519 贵州茅台 | `AP202611191831864270` | 利润略超预期，盈利筑底企稳 | `wEsqWOL04Jay2K6vXOdl32ie9DOw1NdyRjArcaR3RVI=` | [官方详情页](https://data.eastmoney.com/report/zw_industry.jshtml?encodeUrl=wEsqWOL04Jay2K6vXOdl32ie9DOw1NdyRjArcaR3RVI=) | [官方 PDF](https://pdf.dfcfw.com/pdf/H3_AP202611191831864270_1.pdf?1795110462000.pdf) |
| 601288 农业银行 | `AP202611011831293587` | 2026年三季报点评：营收利润增速回升 | `MhEjV7Nop/R9Q77hB74iT3M8vo+KH8ZtdxG03XByKAM=` | [官方详情页](https://data.eastmoney.com/report/zw_industry.jshtml?encodeUrl=MhEjV7Nop%2FR9Q77hB74iT3M8vo%2BKH8ZtdxG03XByKAM%3D) | [官方 PDF](https://pdf.dfcfw.com/pdf/H3_AP202611011831293587_1.pdf?1793542350000.pdf) |
| 600309 万华化学 | `AP202611041831396067` | 26Q3业绩超预期，新材料成长曲线加速成型 | `V76yVOakvkdcVTw+AIDy/Fuz8O1wUW0OLPeMIyPJGOk=` | [官方详情页](https://data.eastmoney.com/report/zw_industry.jshtml?encodeUrl=V76yVOakvkdcVTw%2BAIDy%2FFuz8O1wUW0OLPeMIyPJGOk%3D) | [官方 PDF](https://pdf.dfcfw.com/pdf/H3_AP202611041831396067_1.pdf?1793788900000.pdf) |

逐项页面标题、原始值、URL 参数等机器可复核结果见[官方页面观察 CSV](../research/20261128_reports_encodeurl_page_observations.csv)。其输入 `raw_reports.json` SHA-256 为 `488bccfee3b3f894cf5848cb8d7f48be3c34ea2e2eacaa13bce76ca0ac470abb`，对应 `meta.json` SHA-256 为 `080c8d6a0520191d5f15cdf5c6113a227bd6f0fb332d4718fa06b4a76522cf7d`。

## 结论与限制

将字段定为**研报详情页路由参数值**：东方财富 `report/list` 个股研报记录中，用于定位同一研报正文详情页、并与该官网详情页 URL 的 `encodeUrl` 查询参数逐值相同的字符串。

三条独立股票/研报记录均精确匹配（3/3），没有反例。该证据足以区分“详情页路由参数值”与“PDF 下载标识/片段”两种历史解释。它不揭示 token 内部编码方式、有效期或生成规则，不代表 PDF 下载 URL，不外推至其他端点；页面所用 `infoCode` 与研报发布日期也不因此成为该字段的语义。

## 证据文件

- [机器裁决](20261128_reports_encodeurl.json)
- [保留期归档审计](../research/20261128_reports_encodeurl_archive_audit.csv)
- [官方详情页观察](../research/20261128_reports_encodeurl_page_observations.csv)
- [官方东方财富研报中心](https://data.eastmoney.com/report/)
