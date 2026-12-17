# 东财 IPO 老股转让数量核验

目标为 `东财-event_dc(IPO发行记录)::ipo_calendar[].ORIG_TRANSFER_NUM`。项目原样透传 RPTA_APP_IPOAPPLY。保留的近期 IPO 样本中该列为空，不能视为零。

[东财新股详情脚本](https://data.eastmoney.com/newstatic/js/xg/xgdetail.js) 在 RPT_IPO_OTHERDETAILS 请求的同名键旁标注“老股转让数量”。本次对东财 RPTA_APP_IPOAPPLY 筛选 ORIG_TRANSFER_NUM > 0，获得全部 62 个证券；按代码查询同一提供方详情报告，62/62 值一致。三份发行人披露分别确认 002952 为 302 万股、603156 为 1075.50 万股、002860 为 379.467 万股，原始数分别为 3020000、10755000、3794670，换算为股。

[逐证券响应与查询条件](20261217_eventdc_ipo_old_shares_evidence.json)记录了范围及发行人文件。发行人依据分别为[亚世光电年报](https://static.cninfo.com.cn/finalpage/2020-04-27/1207605422.PDF)、[养元饮品年报](https://static.cninfo.com.cn/finalpage/2024-04-24/1219766073.PDF)、[星帅尔公告](https://static.cninfo.com.cn/finalpage/2023-07-11/1217265267.PDF)。其余 59 条只有同提供方两份报告的对应证据，未逐一核对发行人披露。确认原值为 IPO 老股转让数量，单位为股，不推断现行发行制度下的覆盖率。
