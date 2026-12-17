# 东财 IPO 连续一字板数量数值字段核验

目标为 `东财-event_dc(IPO发行记录)::ipo_calendar[].CONTINUOUS_ONEWORD_NUM`，项目从 RPTA_APP_IPOAPPLY 原样透传。已核验的 `CONTINUOUS_1WORD_NUM` 在[东财新股页](https://data.eastmoney.com/xg/xg/default.html)的注释表头标为连续一字板数量，[第一方脚本](https://data.eastmoney.com/newstatic/js/xg/xglist.js)处理该字段。页面脚本 SHA-256 001cbfe510009984c8b28151d34c2034f0880335ae154a814c12d70a41a69d78。

2026-12-17 从东财数据中心按 `CONTINUOUS_1WORD_NUM>0`、证券代码升序、每页 500 条遍历全部 3845 个证券。两键均有值的 1527 条中，1527/1527 的数值相同，另 2318 条目标键为 null。目标键非空查询的 1527 个证券与本次非空集合一致。原始目标为整数，页面字段常为文本；不将空值当作零。目标存在于非注册制记录，样本未证明所有记录都提供数值。只确认数值型数量角色，未推断完整计数算法。

[逐证券审计](20261217_eventdc_ipo_oneword_numeric_audit.csv) SHA-256 为 24c4c681e28051831669b2c0ee554cdd89ca6e3721793d918e6bb7f8e9c9d3c0。查询入口为 https://datacenter-web.eastmoney.com/api/data/v1/get，报告 RPTA_APP_IPOAPPLY，筛选与排序如上。研究查询日期不代表 IPO 事件日期。
