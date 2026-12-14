# 东财 IPO `MARKET_TYPE` 与 `MARKET_TYPE_NEW` 来源内实证（第 191 轮）

复核日期：2026-12-14。范围仅限 `东财-event_dc(IPO发行记录)` 的 `ipo_calendar[].MARKET_TYPE` 与 `ipo_calendar[].MARKET_TYPE_NEW`。本轮未执行项目正式采集或补采；盘中未启动补采。所用数据是只读查询东方财富公开接口所得，不加入每日采集目录或日频碰撞样本。

## 来源和样本

项目适配器 [`_events.py`](../../../stock_common/sc_datasource/_events.py) 的 `ipo_calendar_recent()` 请求东方财富数据中心 `RPTA_APP_IPOAPPLY`，将响应行写入 `raw_event_dc.ipo_calendar[]`。本轮对同一官方接口执行只读查询，过滤 `APPLY_DATE > 2010-01-01`，按 `APPLY_DATE` 倒序读取 100 行，并保留全部响应字段。公开页面为[东方财富新股申购与中签查询](https://data.eastmoney.com/xg/xg/)。页面列出的板块筛选包括沪市主板、科创板、深市主板、创业板、北交所；页面声明数据来源为东方财富 Choice 数据，并提示数据可能不完整或不准确。因此该页面用于核对东财自己的展示分类，不代表交易所字段规范，也没有直接发布这两个接口键的字段说明。

- 完整响应：[只读 API 响应](../research/20261214_eventdc_ipo_market_types_response_round191.json)，SHA-256：`6B2CC1F946A6BB8C7E108C17581B46069333CCAA8F7460CDB8ADC6A2D9248E32`。
- 逐行审计表：[100 行分类交叉表](../research/20261214_eventdc_ipo_market_types_round191.csv)，SHA-256：`6271E2BCA813E8D7264197DCBDD15D7C3D2B3B1871FBA6C147E3A33E8BE18673`。
- 接口：`https://datacenter-web.eastmoney.com/api/data/v1/get`，参数为 `reportName=RPTA_APP_IPOAPPLY`、`columns=ALL`、`filter=(APPLY_DATE>'2010-01-01')`、`pageNumber=1`、`pageSize=100`、`sortColumns=APPLY_DATE`、`sortTypes=-1`、`source=WEB`、`client=WEB`。本机记录的响应文件写入时刻为北京时间 2026-12-14 06:55:17；原请求没有保留 HTTP `Date` 响应头，因此不以文件写入时刻推断服务端数据日。
- 100 行包含 100 个唯一证券代码；两个目标路径均为 100/100 非空。它们是 IPO 记录分类属性，不是日频行情值；`APPLY_DATE` 是每条记录自己的申购日期，不能当作采集目录日期或统一来源数据日。

第 184 轮曾因保留期内 26 个合格采集目录的 500/500 条记录分别呈现单一常量 `MARKET_TYPE=非科创板`、`MARKET_TYPE_NEW=深交所其他` 而搁置。新保存的同一 `RPTA_APP_IPOAPPLY` 响应两字段均出现多个值，符合原暂缓记录的重开条件；该旧样本和新响应均保留作审计依据。

## 逐行分类结果

### `ipo_calendar[].MARKET_TYPE`

100 行的分布如下：

| 原始值 | 行数 | 同记录市场核对 |
|:--|--:|:--|
| `北交所` | 53 | `TRADE_MARKET=北京证券交易所`；`MARKET` 为空 |
| `科创板` | 14 | `MARKET=上交所科创板`；`TRADE_MARKET=上海证券交易所` |
| `非科创板` | 33 | 由上海主板 6 条、深圳主板 8 条、创业板 19 条组成 |

**定案含义：** 东方财富 IPO 记录中的粗粒度市场分类标签。它在本批样本中分别保留北交所、科创板，并把其余沪深主板/创业板记录归入 `非科创板`。它不是精确交易所/板块名称；不等同于 `MARKET`、`TRADE_MARKET`、`TRADE_MARKET_CODE` 或其他来源的同名字段。样本没有证明完整未来/历史枚举。

### `ipo_calendar[].MARKET_TYPE_NEW`

100 行的分布及同记录的 `MARKET` 交叉如下：

| 原始值 | `MARKET` | `TRADE_MARKET` | 行数 |
|:--|:--|:--|--:|
| `北交所` | 空 | 北京证券交易所 | 53 |
| `创业板注册制` | 深交所创业板 | 深圳证券交易所 | 18 |
| `科创板` | 上交所科创板 | 上海证券交易所 | 14 |
| `上交所其他` | 上交所主板 | 上海证券交易所 | 6 |
| `深交所其他` | 深交所创业板 | 深圳证券交易所 | 1 |
| `深交所其他` | 深交所主板 | 深圳证券交易所 | 8 |

**定案含义：** 东方财富 IPO 记录中的来源内市场类别标签。观察到的 5 个标签如表所列。尤其 `深交所其他` 同时出现在深交所创业板与深交所主板记录中，故它不能作为具体板块名称；`MARKET_TYPE_NEW` 与 `MARKET` 也不是一一对应的同义字段。本轮只确认其为东财接口给出的分类字符串，不推断 `其他` 的生成条件、完整枚举或与注册制/上市板块的完整分类算法。

## 适用边界

这两项定义只覆盖精确接口路径 `RPTA_APP_IPOAPPLY`。同条响应的 `MARKET`、`TRADE_MARKET`、`TRADE_MARKET_CODE` 只作东财来源内的分类交叉核验，不建立字段映射或把不同提供方聚合为同源。分类标签应原样保留；如业务需要精确板块，应优先使用已验证的精确板块字段，并另行核对其空值和代码规则。其他来源的市场字段仍需独立核验。
