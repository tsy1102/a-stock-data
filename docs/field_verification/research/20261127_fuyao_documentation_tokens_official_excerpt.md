# Fuyao 官方文档词项与 REST 路由核验

- 核验日期：2026-11-27（Asia/Shanghai）
- 权威目录：[Fuyao 完整 API 契约](https://fuyao.aicubes.cn/llms-full.txt)
- 核对页面：基金公司、基金诊断、基金分红、基金经理、基金持有人、标的检索/列表、基金募集、基金基本资料、基金净值与业绩、项目介绍。

以下注册表身份是文档导航或说明用词，而不是当前项目 raw 响应的根级字段路径。表内 URL 指向字段分类依据：官方文档把这些词放在 REST 路径中，或明确当作命名约定说明。

| 注册表 code path | 官方路由/文档上下文 | 官方依据 |
|:--|:--|:--|
| `companies` | `/api/fund/companies/detail` | [基金公司详情](https://fuyao.aicubes.cn/docs/api-reference/fund-company/) |
| `diagnostics` | `/api/fund/diagnostics/detail` | [基金诊断详情](https://fuyao.aicubes.cn/docs/api-reference/fund-diagnostics/) |
| `dividends` | `/api/fund/corporate-actions/dividends` | [基金分红记录](https://fuyao.aicubes.cn/docs/api-reference/fund-corporate-actions/) |
| `drawdowns` | `/api/fund/performance/drawdowns` | [基金净值与业绩](https://fuyao.aicubes.cn/docs/api-reference/fund-performance/) |
| `experience` | `/api/fund/managers/experience` | [基金经理数据](https://fuyao.aicubes.cn/docs/api-reference/fund-managers/) |
| `holders` | `/api/fund/holders/detail`、`/api/fund/holders/top` | [基金持有人数据](https://fuyao.aicubes.cn/docs/api-reference/fund-holders/) |
| `meta` | `/api/meta/tickers/search`、`/api/meta/tickers/list` 的 URL 前缀 | [标的检索](https://fuyao.aicubes.cn/docs/api-reference/ticker-search/)、[标的列表获取](https://fuyao.aicubes.cn/docs/api-reference/ticker-list/) |
| `nav` | `/api/fund/performance/nav`、`/api/fund/performance/nav-snapshot` | [基金净值与业绩](https://fuyao.aicubes.cn/docs/api-reference/fund-performance/) |
| `offerings` | `/api/fund/offerings/list` | [基金募集列表](https://fuyao.aicubes.cn/docs/api-reference/fund-offerings/) |
| `performance` | `/api/fund/performance/` 路由组 | [基金净值与业绩](https://fuyao.aicubes.cn/docs/api-reference/fund-performance/) |
| `profile` | `/api/fund/profile/detail` | [基金基本资料](https://fuyao.aicubes.cn/docs/api-reference/fund-profile/) |
| `returns` | `/api/fund/performance/returns` | [基金净值与业绩](https://fuyao.aicubes.cn/docs/api-reference/fund-performance/) |
| `tickers` | `/api/meta/tickers/search`、`/api/meta/tickers/list` 的 URL 路径组件 | [标的检索](https://fuyao.aicubes.cn/docs/api-reference/ticker-search/)、[标的列表获取](https://fuyao.aicubes.cn/docs/api-reference/ticker-list/) |
| `snake_case` | 项目介绍中“字段统一使用 snake_case”的命名风格说明 | [项目介绍](https://fuyao.aicubes.cn/docs/introduction/) |

对 2026-10-15 起保留的 25 个 Fuyao 成功批次、500 条股票记录所对应的完整 `raw_fuyao.json` 树逐批递归检查：14 个精确 token 均未作为对象键或字符串值出现。这里只处置这些精确根路径身份；不推断相关端点的响应字段，也不登记未由项目采集的嵌套基金字段。逐批 raw/meta 规范 LF SHA-256 和结果见[审计 CSV](20261127_fuyao_documentation_token_audit.csv)及[机器清单](20261127_fuyao_documentation_token_audit.json)。
