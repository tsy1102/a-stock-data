# Fuyao API 路由名误登记为字段路径（2026-11-26）

## 裁决范围

只审查 `同花顺-fuyao` 下 5 个无业务释义、状态为 `unverified` 的路径：`fund/companies/detail`、`fund/holders/top`、`fund/managers/detail`、`fund/profile/detail`、`fund/performance/nav`。本次判定它们是否为响应字段路径，不破解这些端点各自返回的基金业务字段，也不据此认定任何字段值或跨源关系。

## 官方接口目录核验

同花顺当前官方聚合文档将这五个字符串逐项列为 REST **端点路径**，并分别标注为基金公司详情、基金前十大持有人、基金经理详情、基金基本资料和基金净值。文档统一将接口参数、`ApiResponse` 信封和 `data.item[]` 业务对象分层说明。因此注册表中的这些裸端点后缀是 API 路由标识，不是响应对象字段。完整官方目录：[同花顺金融数据 API 全量文档](https://fuyao.aicubes.cn/llms-full.txt)。

| 注册身份后缀 | 官方 REST 端点 | 官方接口名称 |
|---|---|---|
| `fund/companies/detail` | `/api/fund/companies/detail` | 基金公司详情 |
| `fund/holders/top` | `/api/fund/holders/top` | 基金前十大持有人 |
| `fund/managers/detail` | `/api/fund/managers/detail` | 基金经理详情 |
| `fund/profile/detail` | `/api/fund/profile/detail` | 基金基本资料 |
| `fund/performance/nav` | `/api/fund/performance/nav` | 基金净值 |

## 项目归档结构审计

审计只使用 `MIN_CAPTURE_DATE=2026-10-15` 之后的 Fuyao 原始归档。逐批校验目录日期与 `meta.data_date` 一致、`meta.sources.fuyao.ok=true`、登记文件名为 `raw_fuyao.json` 且 raw 含有效 `stocks` 对象。共 25 个批次、500 条股票记录全部符合；无排除批次。对每个合格 `raw_fuyao.json` 的完整 JSON 树递归扫描对象键和字符串值，五个端点后缀的对象键和值出现次数均为 0。

逐批 `raw_fuyao.json` / `meta.json` 规范 LF SHA-256、日期与结构检查见[批次清单](../research/20261126_fuyao_endpoint_tokens_manifest.csv)；逐路径键/值计数见[审计表](../research/20261126_fuyao_endpoint_tokens_audit.csv)和[机器可读摘要及原状态快照](../research/20261126_fuyao_endpoint_tokens_audit.json)。扫描范围限于项目实际归档的 Fuyao 采集输出，不声称覆盖未由项目采集的基金端点 HTTP 响应。

项目适配器 [`sc_fuyao.py`](../../../stock_common/sc_fuyao.py) 将基金 API URL 用作请求端点；采集器 [`capture_verified_collectors.py`](../../../scripts/capture_verified_collectors.py) 未将这些 URL 路径作为字段写入 `raw_fuyao.json`。完整身份仍按注册表中的精确 `(source, code path)` 处置。

## 注册表处置

将上述 5 个精确身份设为 `disproved`、`status_resolution: not_field_schema_token`，退出默认未知字段队列；保留原 `unverified` 状态快照和逐批证据。不为端点本身创建字段释义、单位或 `mappings`。未来若项目采集这些基金端点，应把响应中的真实字段按完整响应路径单独登记和核验；本次不影响该工作。
