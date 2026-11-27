# Fuyao 官方路由组件目录核验

- 核验日期：2026-11-27
- 实际核对时段：2026-11-27 08:02–08:04（Asia/Shanghai，Chrome）
- 官方页面：<https://fuyao.aicubes.cn/llms-full.txt>
- 页面标题：`fuyao.aicubes.cn/llms-full.txt`

官方完整 API 目录将下列精确字符串列在 REST 路由中：

| 注册表身份 | 官方 REST 路由示例 |
|---|---|
| `fund` | `/api/fund/corporate-actions/dividends`、`/api/fund/managers/detail`、`/api/fund/news/article-list` |
| `historical` | `/api/a-share/prices/historical`、`/api/a-share/prices/historical-batch` |
| `managers` | `/api/fund/managers/investment-style`、`/api/fund/managers/performance`、`/api/fund/managers/experience`、`/api/fund/managers/detail` |
| `news` | `/api/fund/news/article-list` |
| `prices` | `/api/a-share/prices/snapshot`、`/api/a-share/prices/historical`、`/api/a-share/prices/historical-batch` |

页面目录也列出对应的股票行情、基金经理和基金资讯 REST 端点。这里引用的是路由位置，不是响应模式；不据此推断响应业务字段。
