# 东财 IPO `APPLY_DATE_NUM` 与 `MARKET` 来源内定案证据（第 186 轮）

复核日期：2026-12-14。范围仅限 `东财-event_dc(IPO发行记录)` 下的两个完整来源路径；不建立跨来源或跨字段映射。

## 来源与证据文件

项目适配器 [`_events.py`](../../../stock_common/sc_datasource/_events.py) 的 `ipo_calendar_recent()` 请求东方财富数据中心 `RPTA_APP_IPOAPPLY`，将响应行原样写入 `raw_event_dc.ipo_calendar[]`，并在每行附加适配器抓取时间 `fetched_at`。本次不运行正式采集或补采。

历史样本表 [`APPLY_DATE_NUM 归档样本`](../research/20261214_eventdc_ipo_apply_date_num_samples_round186.csv)，SHA-256：`14181b3ff5abb7f820b91e91f260720af84f43ccd66e8b7f418a107313537caa`。它逐行记录原始文件 SHA、来源行、采集阶段、北京时间抓取日期及公式结果。

只读实时请求使用 `reportName=RPTA_APP_IPOAPPLY`、`filter=(APPLY_DATE>'2010-01-01')`、按 `APPLY_DATE` 倒序、`pageSize=100`，并显式请求 `APPLY_DATE_NUM`、`MARKET`、`KB_TRADE_DATE` 和官方详情页实际使用的 `OPEN_DATE`。请求于北京时间 `2026-12-14 00:34:04` 完成，响应 `Date` 为 `Sun, 13 Dec 2026 16:34:04 GMT`。逐行数据保存在 [`实时 100 行交叉核对表`](../research/20261214_eventdc_ipo_live_date_crosscheck_round186.csv)，SHA-256：`d2bd2814c94f6c626cbdc3b3dee67cc2ba0f023683498f1d46d01c04d67547a9`；未经删行的官方 API 响应保存在 [`实时 API 响应`](../research/20261214_eventdc_ipo_live_date_crosscheck_response_round186.json)，SHA-256：`86cab7b48eec3c49a9f7d2c68d85f1af6b2395031f169a169163e4977c895660`。

请求地址：<https://datacenter-web.eastmoney.com/api/data/v1/get?reportName=RPTA_APP_IPOAPPLY&columns=SECURITY_CODE,SECURITY_NAME,APPLY_DATE,APPLY_DATE_NUM,LISTING_DATE,KB_TRADE_DATE,OPEN_DATE,MARKET,TRADE_MARKET,TRADE_MARKET_CODE&filter=(APPLY_DATE%3E%272010-01-01%27)&pageNumber=1&pageSize=100&sortColumns=APPLY_DATE&sortTypes=-1&source=WEB&client=WEB>。

## `ipo_calendar[].APPLY_DATE_NUM`：相对申购日期编码

对每条记录，令 `delta = APPLY_DATE - 该响应对应的中国自然日`，单位为自然日。合格归档样本以同条记录 `fetched_at` 转为北京时间后的日期作为观测参照日；实时样本以请求观测日 `2026-12-14` 为参照：

- `delta > 0`（申购日尚未来到）时，`APPLY_DATE_NUM = delta`；
- `delta <= 0`（申购日为当天或已过去）时，`APPLY_DATE_NUM = 10000 - delta`。

留存历史中，31 个目录的原始 IPO 响应被审计；排除 5 个盘中目录的 100 行后，25 个有记录的盘前、盘后或非交易日目录共 500 行，21 个不同证券代码，公式逐行吻合 **500/500**。不得把同一证券同一目录的重复行算作额外独立数据日。实时官方接口 100 行也逐行吻合中国自然日公式 **100/100**；合计验证 600/600 个值、121 个证券代码。盘中归档未作为样本。

**定案含义：** 东方财富 IPO 接口按响应参照日计算的申购日期相对天数编码。它不是日期值，不代表业务数据日、来源实际数据日或抓取新鲜度；由于其随响应参照日变化，禁止用于日期继承或作为来源日期见证。接口在自然日切换附近可能存在缓存滞后，因此具体参照日应以同响应/观测证据为准，不能仅由运行时钟臆定。

## `ipo_calendar[].MARKET`：交易所与板块名称标签

东方财富官方[新股申购页面](https://data.eastmoney.com/xg/xg/)公开的板块筛选类别包括“沪市主板、科创板、深市主板、创业板、北交所”。实时 API 100 行中，`MARKET` 有值 47 行、空值 53 行；47 个非空值全部落在以下四种文字标签：

| 原始值 | 数量 |
| --- | ---: |
| `深交所创业板` | 19 |
| `上交所科创板` | 14 |
| `深交所主板` | 8 |
| `上交所主板` | 6 |

**定案含义：** 东方财富该 IPO 记录给出的交易所及板块名称字符串。空值仍为空；本次样本没有证明完整板块枚举、空值原因或代码规则。它不等同于只表示交易所的 `TRADE_MARKET`，也不等同于 `TRADE_MARKET_CODE`、`TRADE_MARKET_CST`、`MARKET_TYPE`、`MARKET_TYPE_NEW` 或 `BOARD_CODE`；不据此创建任何字段映射。

## 日期候选边界：`KB_TRADE_DATE` 仍不定案

这次对同一官方响应额外检查了 `KB_TRADE_DATE` 和 `OPEN_DATE`。100 行里 `KB_TRADE_DATE` 非空 44 行，而 `OPEN_DATE` 全部为空；没有一行能支持二者等同。东方财富新股详情页第一方脚本将 `RPTA_APP_IPOAPPLY` 的 `OPEN_DATE` 展示为“开板日期”，但脚本没有把 `KB_TRADE_DATE` 放入该详情字段列表。东方财富[详情页](https://emdata.eastmoney.com/xgsg/detail.html?fc=301718.SZ)的声明说明数据来自 Choice 数据，并提示以交易所发布数据为准。

6 个近期样本的 `KB_TRADE_DATE` 恰为上市后第六个交易日；上交所和深交所官方规则均规定注册制新股上市后前五个交易日不设价格涨跌幅限制。这是“首个正常涨跌幅限制交易日”的线索，但尚未找到将精确字段 `KB_TRADE_DATE` 明确标注为该业务含义的官方字段说明。旧样本曾大量与 `LISTING_DATE` 相同，亦不能把新样本规律推广到全部历史 IPO。故本轮**不**将其定为“开板日期”或“首个涨跌幅限制日”，保留 `unverified`，后续需查字段实际生成/使用逻辑或找到逐条标注该路径的权威接口说明。

对应的交易规则：上交所[现行交易规则](https://www.sse.com.cn/lawandrules/sselawsrules2025/stocks/exchange/c/c_20260424_10816482.shtml)；深交所[现行交易规则 PDF](https://docs.static.szse.cn/www/lawrules/rule/stock/trade/W020260424690713155663.pdf)。上交所公告确认傲拓科技 `688845` 于 2026-12-02 上市，见[上市交易公告](https://www.sse.com.cn/disclosure/announcement/listing/ipo/c/c_20261201_10839592.shtml)。

本证据只解释上述两个东财 IPO 完整来源路径，不创建 `mappings`，也不推断其他来源的同名字段。
