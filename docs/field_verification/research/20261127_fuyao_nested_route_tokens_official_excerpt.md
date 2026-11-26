# Fuyao 深层端点路径官方目录核验

- 核验日期：2026-11-27
- 官方公开目录：<https://fuyao.aicubes.cn/llms-full.txt>
- 获取结果：HTTP 200；目录随站点文档自动更新，无固定版本号。

以下注册表身份出现在官方 REST API 目录的端点路径位置。`diagnostics/detail`、`holders/detail`、`offerings/list` 是基金域路径尾段，按官方端点的 `/api/fund/` 前缀补全；`meta/tickers/list` 与 `meta/tickers/search` 是元信息域的完整路径尾段。

| 注册表路径 | 官方 REST 端点 | 官方端点名称 |
|---|---|---|
| `diagnostics/detail` | `GET /api/fund/diagnostics/detail` | 基金诊断详情 |
| `holders/detail` | `GET /api/fund/holders/detail` | 基金持有人结构 |
| `meta/tickers/list` | `GET /api/meta/tickers/list` | 标的目录 |
| `meta/tickers/search` | `GET /api/meta/tickers/search` | 标的检索 |
| `offerings/list` | `GET /api/fund/offerings/list` | 基金募集列表 |

官方文档将 REST 路由及对应 MCP 工具列于接口目录；端点说明再列业务响应字段。路由尾段不是响应记录字段。本次只核实这五个精确路径身份，不判定对应端点的任何业务字段。
