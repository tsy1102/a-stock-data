# 东财 IPO `BOARD_CODE` 来源内定案证据（第 189 轮）

复核日期：2026-12-14。目标仅限 `东财-event_dc(IPO发行记录)::ipo_calendar[].BOARD_CODE`；不建立跨提供方映射，也不把同一 Eastmoney 提供方族内的另一接口计为独立来源。

## 路径和样本

项目 `stock_common/sc_datasource/_events.py::ipo_calendar_recent()` 请求东方财富数据中心 `RPTA_APP_IPOAPPLY`，原样保留响应字段到 `raw_event_dc.ipo_calendar[]`。字段身份及提供方以 `field_registry.json` 和 `source_lineage.json` 中的完整来源路径为准。

保留样本为 [`20261208/raw_event_dc.json`](../20261208/raw_event_dc.json)，SHA-256：`87F30513C4A9133DBB7AE518B0A142188304723C757A7A259F642981102DE614`。对应目录 `data_date=20261208`，来源级采集时间 `2026-12-09 00:54:01`，`data_market_phase=closed`；event_dc 返回 20 行、无失败或缺失证券。该字段是板块代码标识，本轮不据目录日期推断其代表实时/历史行业归属。逐行原值、归一化代码、官方页标题、文件哈希和同提供方路线佐证见[20 条样本审计表](../research/20261214_eventdc_board_code_samples_round189.csv)。

20 条原始 `BOARD_CODE` 均为 1–4 位数字字符串；共 14 个不同值。对每个值左补零至 4 位并加 `BK` 前缀，得到东财官方行情中心的板块页代码；14 个代码均有对应官方板块页，20/20 行均可映射到已访问的官方页。这个观测支持该字段是 `BKxxxx` 板块代码的数字后缀，不证明全部代码目录或全部股票行业归属永远不变。

## 官方板块页面

| 原始值 | 官方代码 | 官方页标题 |
|:--|:--|:--|
| `1037` | `BK1037` | 消费电子 |
| `1038` | `BK1038` | 光学光电子 |
| `1042` | `BK1042` | 医药商业 |
| `1236` | `BK1236` | 轨交设备Ⅱ |
| `1247` | `BK1247` | 基础建设 |
| `1256` | `BK1256` | 农产品加工 |
| `428` | `BK0428` | 电力 |
| `451` | `BK0451` | 房地产开发 |
| `475` | `BK0475` | 银行Ⅱ |
| `481` | `BK0481` | 汽车零部件 |
| `482` | `BK0482` | 一般零售 |
| `539` | `BK0539` | 综合Ⅱ |
| `546` | `BK0546` | 玻璃玻纤 |
| `734` | `BK0734` | 饰品 |

上述页面均在 `quote.eastmoney.com` 官方主机上。代表性页面：[银行Ⅱ（BK0475）](https://quote.eastmoney.com/bk/90.BK0475.html)、[房地产开发（BK0451）](https://quote.eastmoney.com/bk/90.BK0451.html)、[一般零售（BK0482）](https://quote.eastmoney.com/bk/90.BK0482.html)、[轨交设备Ⅱ（BK1236）](https://quote.eastmoney.com/bk/90.BK1236.html)。其余逐行链接见 CSV。

## 同一提供方族的路线复核

保存的另一条 Eastmoney reportapi 响应 [`20261113_ulist239_rpt_lico_fn_cpd_response.json`](20261113_ulist239_rpt_lico_fn_cpd_response.json)，SHA-256：`1A2702A10E4E2793E06860DF65BA3C1B11F0DE19A104B3D08C38039324BA6DD2`，含 20 个证券代码及完整 `BOARD_CODE`、`BOARD_NAME`。与 event_dc 样本按完整 `SECURITY_CODE` 对齐后，有两只股票重合：

| 证券 | event_dc 原始 `BOARD_CODE` | 转换结果 | reportapi `BOARD_CODE` / `BOARD_NAME` | 结果 |
|:--|--:|:--|:--|:--|
| 全新好 `000007` | `482` | `BK0482` | `BK0482` / 一般零售 | 精确吻合 |
| 深物业A `000011` | `451` | `BK0451` | `BK0451` / 房地产开发 | 精确吻合 |

这是同一 Eastmoney 提供方族内的异路由佐证，非独立来源计数。由于两份样本不是同一采集日，这里只核验标识格式与名称对应，不用于动态板块成员、变更时间或日期继承判断。

## 定案范围

**定案含义：** 在本项目的 Eastmoney IPO `RPTA_APP_IPOAPPLY` 响应中，`BOARD_CODE` 是东方财富板块行情代码 `BKxxxx` 的数字后缀。原始单位/值为代码字符串，例如 `451`；按十进制文本左补零至四位并加 `BK` 得到 `BK0451`。

本结论确认字段角色和本轮观察到的代码格式，不确认完整代码表、代码永久不变性、股票在所有时点的行业归属，也不将其等同于 `TRADE_MARKET`、`TRADE_MARKET_CODE`、`TRADE_MARKET_CST`、`MARKET`、`MARKET_TYPE`、`MARKET_TYPE_NEW` 或 `INDUSTRY_CODE`。没有因本轮证据运行采集或补采；没有使用盘中数据。字段只在该精确 event_dc 路径定案，不创建映射。
