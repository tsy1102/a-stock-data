# 2026-12-14 东财事件接口身份字段网页核验（第201轮）

## 核验范围

目标为精确路径 `东财-event_dc(IPO发行记录)::ipo_calendar[].ORG_CODE`、`...SECURITY_INNER_CODE`，以及 `东财-event_dc(可转债列表)::convertible_bonds[].BOND_COMBINE_CODE`、`...MARKET`、`...CONVERT_STOCK_PRICEHQ`。只读公开页面和第一方前端脚本，并核对项目保留 raw；没有运行日常采集或补采。

## 第一方页面与脚本

- [东方财富 IPO 永顺泰详情页](https://data.eastmoney.com/xg/xg/detail/001338.html)显示股票代码、股票简称、发行与上市信息；网页可见内容未给 `ORG_CODE` 或 `SECURITY_INNER_CODE` 的字段标签/用途。该页面不展示这些值，不能把它们当作零或据此判断字段不存在。
- [东方财富新股申购/可转债列表页](https://data.eastmoney.com/xg/xg/?mkt=kzz)列出债券代码/简称、正股代码/简称、正股价、转股价、转股价值等用户字段。
- [东方财富新钢转债（110003）详情页](https://data.eastmoney.com/kzz/detail/110003.html)的“债券转换信息”展示正股价、正股市净率、债券现价、转股价、转股价值、转股溢价率及触发价；“债券信息”展示债券代码、简称、发行总额、期限和交易日期。页面没有显示 `BOND_COMBINE_CODE`、`MARKET` 或 `CONVERT_STOCK_PRICEHQ` 的标签。
- 第一方 [`xglist.js`](https://data.eastmoney.com/newstatic/js/xg/xglist.js)于 2026-12-14 22:31（北京时间）读取，80,213 字节，SHA-256 `001cbfe510009984c8b28151d34c2034f0880335ae154a814c12d70a41a69d78`，与第200轮保存的脚本摘要一致。对五个精确 token（`ORG_CODE`、`SECURITY_INNER_CODE`、`BOND_COMBINE_CODE`、`MARKET`、`CONVERT_STOCK_PRICEHQ`）逐词扫描均为0处。脚本未将这些路径绑定到页面可见字段。

页面内容只能说明展示层当前列出的中文指标，不是 `RPTA_APP_IPOAPPLY` 或 `RPT_BOND_CB_LIST` 的完整字段字典。项目可转债适配器在行情请求中使用 `CONVERT_STOCK_PRICE`；页面“正股价”标签不能转移给不同键 `CONVERT_STOCK_PRICEHQ`。

## 裁决边界

第一方页面和脚本没有为上述五条精确路径给出可直接采用的字段定义。第三方库或仓库对这些名称的注释只作为检索线索，不作为东方财富官方契约；值唯一、数值形态和与邻近字段并列也不足以确认内部标识符命名空间。保留字段状态为未知，等待精确第一方映射或可复核的官方跨接口身份关系。
