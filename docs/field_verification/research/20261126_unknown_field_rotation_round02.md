# 2026-11-26 未知字段轮动第 2 轮：Sina 北交所扩展与 Eastmoney Ulist `f63`

## 范围

今天的一次性项目采集已完成。本轮没有重跑采集器，也没有把公开网页响应写入采集目录；只核查保留期内历史证据，并对两个证券发起单次公开接口查询，检验 Sina 北交所原始扩展列 `[36]`。Eastmoney 页面脚本仅作字段来源核查。

## Sina 北交所原始行情 `[36]`

2026-11-26 盘后读取 [`hq.sinajs.cn` 个股行情接口](https://hq.sinajs.cn/list=bj920118,bj920508)，HTTP 200。`bj920118`（太湖远大）和 `bj920508`（殷图网联）均返回 39 列，尾部原始值如下：

| 代码 | `[30]` 日期 | `[31]` 时间 | `[32]` | `[33]` | `[34]` | `[35]` | `[36]` | `[37]` | `[38]` |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| 920118 | 2026-11-26 | 15:30:01 | 00 | 29.6080 | 0.0000 | 0 | 8,300,000 | B | T |
| 920508 | 2026-11-26 | 15:30:01 | 00 | 308.2621 | 0.0000 | 0 | 8,300,000 | B | T |

Sina 行情中心的命名字段接口 [`Market_Center.getHQNodeData`](https://vip.stock.finance.sina.com.cn/quotes_service/api/json_v2.php/Market_Center.getHQNodeData?node=hs_bjs&sort=symbol&asc=1&page=1&num=100)可按 `node=hs_bjs` 查询北交所列表，返回 `symbol`、`code`、`name`、`trade`、`volume`、`amount`、`per`、`pb`、`mktcap`、`nmc`、`turnoverratio` 等命名键；太湖远大从第 1 页取得，殷图网联从[第 3 页](https://vip.stock.finance.sina.com.cn/quotes_service/api/json_v2.php/Market_Center.getHQNodeData?node=hs_bjs&sort=symbol&asc=1&page=3&num=100)取得。响应没有对应到行情字符串 `[36]` 的字段。该接口与逗号数组属于不同响应结构，不能按列序强行对应。

两只股票当日的 `[36]` 都是 8,300,000。可查到的正式披露中，太湖远大 2026 年三季报普通股总股本为 51,711,000 股，殷图网联 2025 年年报普通股总股本为 60,000,000 股，均不等于 8,300,000；因此现有证据不支持将 `[36]` 解释为这两只股票披露的总股本。该比较只排除当前可查报告值，不能据此命名 `[36]`，也不能排除报告日之后发生过的股本变化。

北交所交易支持规范虽列有总股本、非限售股本及市场层级等证券主数据，但没有给出 Sina `hq_str_bj...` 数组到该规范列号的映射。不能按字段序号或尾部代码值推导 Sina 字段身份。结论：`sina[36]` 继续作为未映射的原始行情线索，不登记为主字典字段，也不定案。

## Eastmoney Ulist `f63`

东方财富资金流页面 [`zjlx/list.html`](https://data.eastmoney.com/zjlx/list.html)加载的官方脚本 [`zjlx/list.js`](https://data.eastmoney.com/newstatic/js/zjlx/list.js)将页面的主力净流入映射到 `f62`、主力净占比映射到 `f184`，并使用 `f66/f69`、`f72/f75`、`f78/f81`、`f84/f87` 展示其他资金分项。该页面请求的是 `clist/get`，不是待破解的 `ulist.np/get`；脚本出现的 `f63` 在 K 线字段列表中，不能移作 Ulist 路径的定义。

因此，官方页面脚本没有给出 `东财-ulist239(np/get)::f63` 的精确字段映射。它仅进一步确认该页面把 `f184` 用作主力净占比；不能据此推定 Ulist `f63` 的含义。此前与 Fuyao 竞价金额的直接相等和固定倍率关系已在[专项审计](20261123_ulist239_f63_fuyao_auction_contract_audit.md)中排除，本轮没有新字段身份或新公式证据。`f63` 继续未知。

## 本轮结论

- 未更新 `field_registry.json`、主字典或跨源映射。
- 主字典默认待破解数保持 661；`sina[36]` 未注册在该计数内。
- 后续只有在取得 Sina 精确列映射、Eastmoney Ulist 精确字段定义，或出现能区分候选的日期合格证据时，才重开对应字段；不重复旧相关性与倍率检查。

## 来源

- [Sina 个股行情响应](https://hq.sinajs.cn/list=bj920118,bj920508)
- [Sina 行情中心命名字段列表接口（第 1 页）](https://vip.stock.finance.sina.com.cn/quotes_service/api/json_v2.php/Market_Center.getHQNodeData?node=hs_bjs&sort=symbol&asc=1&page=1&num=100)及[第 3 页](https://vip.stock.finance.sina.com.cn/quotes_service/api/json_v2.php/Market_Center.getHQNodeData?node=hs_bjs&sort=symbol&asc=1&page=3&num=100)
- [太湖远大 2026 年三季报（新浪财经公告镜像）](https://money.finance.sina.com.cn/corp/view/vCB_AllBulletinDetail.php?id=12674129&stockid=920118)
- [太湖远大 2026 年半年度报告（北交所）](https://www.bse.cn/disclosure/2026/2026-08-20/787057eacc95436483d7fa5c01598a6c.pdf)
- [殷图网联 2025 年年度报告（北交所）](https://www.bse.cn/disclosure/2026/2026-04-27/a297163854cc46779a40e20cbb8f753f.pdf)
- [北交所交易支持平台数据接口规范](https://www.bse.cn/uploads/6/file/public/202508/20250812183245_xqwk5kggpj.pdf)
- [东方财富资金流页面](https://data.eastmoney.com/zjlx/list.html)及[页面脚本](https://data.eastmoney.com/newstatic/js/zjlx/list.js)
