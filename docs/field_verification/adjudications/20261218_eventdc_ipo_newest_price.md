# 东财 IPO 最新价核验

目标为 `东财-event_dc(IPO发行记录)::ipo_calendar[].NEWEST_PRICE`。2026-12-18 核查[东财新股页面](https://data.eastmoney.com/xg/xg/)的[页面脚本](https://data.eastmoney.com/newstatic/js/xg/xglist.js)。脚本使用 `RPTA_APP_IPOAPPLY`，以 `f2~01~SECURITY_CODE~NEWEST_PRICE` 补充报价；其最新价列对北交所使用 `NEWEST_PRICE`，其他市场使用 `LATELY_PRICE`。页面按两位小数展示。所取脚本 SHA-256 为 `001cbfe510009984c8b28151d34c2034f0880335ae154a814c12d70a41a69d78`。

项目 `ipo_calendar` 与 `ipo_calendar_recent` 直接返回数据中心行中的该键。原留存 760 条记录该键均为空，缺少页面使用的 `quoteColumns`。本次通过项目限流路径查询[数据中心接口](https://datacenter-web.eastmoney.com/api/data/v1/get)，报告名为 `RPTA_APP_IPOAPPLY`，过滤 `(APPLY_DATE>'2010-01-01')`，按 `APPLY_DATE` 降序取第 1 页 40 行，`quoteColumns=f2~01~SECURITY_CODE~NEWEST_PRICE`、`quoteType=0`。完整逐行投影见[核对表](../research/20261218_eventdc_ipo_newest_price_samples.csv)，SHA-256 为 `df5cdf904b73d32d3a306315bcab5b5e84d2e49226be2f0e8189fb0482d09b95`。

40 行中 36 行 `NEWEST_PRICE` 为数值，均与同一响应的 `LATELY_PRICE` 相等。其余 4 行为 `-`，`LATELY_PRICE` 为空，未作为数值比较。核对的是同一响应内的行情字段角色，单位元/股，未核实独立报价交易日；上市日与采集日均不能替代该日期。未上市或无行情时可缺失。该字段不得凭 IPO 事件日期进入正式行情碰撞；需要另取得报价自身日期证据后方可放行。
