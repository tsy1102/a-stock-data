# 新浪期权参考字段契约核验

2026-12-18 核对[新浪期权页面](https://stock.finance.sina.com.cn/option/quotes.html)加载的[官方脚本](https://n.sinaimg.cn/finance/20161129zhaiquan/optionCommon20191223.js)，SHA-256 `17c16f9abe8d5eea30294c2b7b6f229641a0a7b95fe5ab7070ee707658d15019`。页面配置 `index_option` 指向该脚本。项目保存的 `_upstream_SKILL_v310.md` §9.1 明确给出参考字段与原始列的映射。两者相互核对如下，数组下标从 0 开始。

| 参考字段 | 官方原始列 | 官方展示角色 |
|---|---|---|
| `bid_vol` | `CON_OP[0]` | 买一量 |
| `bid` | `CON_OP[1]` | 买一价 |
| `last` | `CON_OP[2]` | 最新价 |
| `ask` | `CON_OP[3]` | 卖一价 |
| `ask_vol` | `CON_OP[4]` | 卖一量 |
| `open_interest` | `CON_OP[5]` | 持仓量 |
| `strike` | `CON_OP[7]` | 行权价 |
| `prev_close` | `CON_OP[8]` | 昨收价 |
| `open` | `CON_OP[9]` | 开盘价 |
| `limit_up` | `CON_OP[10]` | 涨停价 |
| `limit_down` | `CON_OP[11]` | 跌停价 |
| `delta` | `CON_SO[5]` | Delta |
| `gamma` | `CON_SO[6]` | Gamma |
| `theta` | `CON_SO[7]` | Theta |
| `vega` | `CON_SO[8]` | Vega |
| `iv` | `CON_SO[9]` | 隐含波动率 |
| `theory` | `CON_SO[15]` | 理论价值 |

`CON_OP` 的盘口表函数直接取第 0–5 列，官方脚本注释列明前 12 列，五档函数再次使用第 8–11 列。`CON_SO` 请求后由 `r01_table_dom` 直接读取第 5–9、15 列，并在同一函数展示指标。参考解析跳过原始第 1–3 空列，其归一化下标已还原为原始列号。

本次确认参考字段的来源内角色。项目当前只有股票池，未采集期权原始响应，不能据此认定股票采集覆盖或数据日期。官网脚本未明确全部原始单位，单位保持空白。此前原始查询返回 Forbidden，本轮未重试，也未改变采集范围。
