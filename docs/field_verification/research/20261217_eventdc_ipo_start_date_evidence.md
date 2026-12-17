# 东财 IPO 日程开始日期核验

目标 `东财-event_dc(IPO发行记录)::ipo_calendar[].START_DATE`。对同源 `RPTA_APP_IPOAPPLY` 筛选 2010 年起有此日期的全部 3,469 条，`START_DATE` 均等于 `BALLOT_PAY_DATE`。两日期相同不能区分含义，因此另选 `BALLOT_NUM_DATE` 与 `BALLOT_PAY_DATE` 不同的 829 条，核对同源 `RPTA_APP_IPODATE` 的“网上申购缴款日”事件，829 条均一致。此结果适用于该报告的 IPO 日程，不可推广到其他报告的通用 START_DATE。

[统计及可复查样例](20261217_eventdc_ipo_start_date_audit.json)记录了筛选范围、计数和区分性样例。[东财个股新股资料](https://data.eastmoney.com/xg/xg/detail/601021.html)也展示中签缴款日期。历史发行制度与今日缴款安排可能不同，使用时保留记录原日期及制度背景。
