# Levistock 东财涨停池旧字段归属复核

固定版本 [Levistock 涨停池源码](https://github.com/fleetinglife/levistock/blob/808d8187a6dd2a781dc51efeb1581f35d68e66c7/levistock/stock/stock_ztdt_em.py#L110) 将 `getTopicZTPool` 的 `fbt`、`lbt`、`zbc` 分别转换为 `first_zt_time`、`last_zt_time`、`open_times`。历史方法表也将这三个名称列在 `stock_zt_pool_em`。项目 [Push2EX 解析器](../../../stock_common/sc_datasource/_pools.py) 对同一个接口分别输出 `first_limit_time`、`last_limit_time`、`broken_count`。

逐项证据见[归属清单](../research/20261218_interface_attribution/eastmoney_pool_documented_bindings.csv)。现有精确身份已有[官方页面值核验](public_web/20261114_public_web_research.md)。本轮只退役未归属的包装库别名，保留东财精确身份的已有状态，不创建跨源映射。旧别名没有独立采集路径。

## 采集保护

采集证据模式将缺失、非有限数字和无效时间保留为 `null`，并在 `missing_route_fields` 中记录原始键，防止缺失被数值化成零后误作有效证据。普通报告调用维持原有返回格式。该保护同时覆盖涨停、跌停和炸板池的共享解析器；不据请求日期推断来源实际数据日。
