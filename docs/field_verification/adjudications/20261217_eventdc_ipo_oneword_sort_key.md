# 东财 IPO 连续一字板数量排序键核验

核验日期 2026-12-17。目标为 `东财-event_dc(IPO发行记录)::ipo_calendar[].CONTINUOUS_1WORD_PX`。

[东财新股页面](https://data.eastmoney.com/xg/xg/default.html) 的注释表头同时给出 `data-field="CONTINUOUS_1WORD_NUM"` 和 `data-sortname="CONTINUOUS_1WORD_PX,SECURITY_CODE"`，列名为连续一字板数量。页面所载[官方表格组件](https://data.eastmoney.com/newstatic/js/common/emdataview.js) 将 data-sortname 用作排序键。该表头位于 HTML 注释中，不能据此断言当前页面提供可点击排序。页面 HTML SHA-256 为 d1a98f96e83a28bdeafd623b5cacb32ea480df9e504aa9c94306962a2fc302ed，表格组件 SHA-256 为 0e936f9b3de2bf9771c89071dd893a57919c59d7901a986b19d065d9f54cfa32。页面[请求脚本](https://data.eastmoney.com/newstatic/js/xg/xglist.js) 请求 RPTA_APP_IPOAPPLY；其 SHA-256 为 001cbfe510009984c8b28151d34c2034f0880335ae154a814c12d70a41a69d78。

项目 `ipo_calendar_recent()` 的 RPTA_APP_IPOAPPLY 响应原键保存在 `ipo_calendar[]`。保留期 34 个目录的 760 行中，排序键 600 行为整数 1，均与同一行数量文本 `1` 一致；160 行为空，其中数量 148 行为空、12 行为“待上市”。重复目录不作为独立样本。确认该键在页面模板中被指定为连续一字板数量列排序键，单位为板。未核实其他排序值、连续板计算细节或空值排序行为。
