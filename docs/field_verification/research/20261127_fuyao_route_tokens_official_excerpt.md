# Fuyao 路由 token 官方目录核验

- 核验日期：2026-11-27
- 官方公开文档：<https://fuyao.aicubes.cn/llms-full.txt>
- 获取结果：HTTP 200；文档未给出可固定的版本号，本记录按当日在线目录登记。

以下注册表 token 在官方文档中是 REST 路由标识：

| 注册表路径 | 官方 REST 路由 |
|---|---|
| `calendar` | `GET /api/a-share/calendar/trading-days` |
| `catalog` | `GET /api/a-share-index/catalog/ths-index-list` |
| `constituents` | `GET /api/a-share-index/constituents/ths-stock-list` |
| `dump` | `GET /api/dump/market-dumps/daily-k/download-url`、`GET /api/dump/market-dumps/daily-k-10d/download-url`、`GET /api/dump/market-dumps/adjustment-factors/download-url` |
| `fund/market/snapshot` | `GET /api/fund/market/snapshot` |
| `list` | `GET /api/meta/tickers/list` |
| `search` | `GET /api/meta/tickers/search` |
| `valuations` | `GET /api/a-share/valuations/snapshot` |

这些字符串出现在接口标题或路由前缀位置。官方接口把请求路由与响应对象分开描述；列表/快照类响应使用 `data.item[]` 等业务记录容器，`dump` 路由返回下载信息。路由名本身不作为记录字段返回。本次只处置精确注册身份，不推断这些接口的业务响应字段。
