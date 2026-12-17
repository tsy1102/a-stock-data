# KPL 涨停明细最大封单来源内核验

目标 `开盘啦(kpl_limit_up_detail)::max_seal`。此前跨提供方匹配不足以定案，且第三方历史页面的最大封单仅 239/704 条与项目显示精度相容。该差异不能用舍入解释，第三方页面的来源及统计时窗不明。

[KPL 历史接口公开逆向资料](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.md#l1398-l1449)将 `DailyLimitPerformance`、`c=HisHomeDingPan` 的 `row[7]` 标为最大封单。项目现已修正历史请求控制器；[实际路由审计](20261217_kpl_historical_route_evidence.md)验证三日 103 条同股记录的历史返回与保留数据六项完全一致，排除了此前历史路由身份不明的问题。实时请求仍用 HomeDingPan，未宣称两种路由整体等价。

保留期 32 个来源日 2456 条涨停记录中，`max_seal >= seal_amount` 全部成立。2026-12-04 长华集团的同提供方 W8 `row[29]` 与历史明细 `row[7]` 均为 162139904 元，`row[28]` 与 `row[6]` 均为 13241534 元，支持金额单位及字段角色。见[历史封单对照](20261210_kpl_w8_seal_fields_round139.csv)。[Tushare 开盘啦榜单说明](https://tushare.pro/document/2?doc_id=347)也列出最大封单，作为术语旁证。

结论仅为 KPL 历史明细最大封单金额角色。具体统计窗口、实时与历史是否完全一致尚未证实。第三方资料及同提供方 W8 不计独立来源；不建立跨提供方映射。
