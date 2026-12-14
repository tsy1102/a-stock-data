# 2026-12-14 官方网页研究记录

## 东财 IPO：`CONTINUOUS_N1WORD_NUM`

- 精确字段身份：`东财-event_dc(IPO发行记录)::ipo_calendar[].CONTINUOUS_N1WORD_NUM`。
- 运行映射：`stock_common/sc_datasource/_events.py::ipo_calendar_recent()` 请求东方财富 `RPTA_APP_IPOAPPLY`，读取 `columns=ALL` 并将记录原键保存在 `raw_event_dc.ipo_calendar[]`。接口没有公开版本化字段 schema。
- 访问方式与时间：使用用户授权的 Chrome；2026-12-14 21:20–21:27（Asia/Shanghai，本轮公开网页核验时段）。只读取公开的新股详情和第一方前端脚本。

### 第一方页面与脚本

1. [东方财富永顺泰（001338）新股详情](https://data.eastmoney.com/xg/xg/detail/001338.html)：页面 `首日表现` 区显示“开板日期”2022-11-25、“连续一字板数”7。对应接口记录 `LISTING_DATE=2022-11-16`、`CONTINUOUS_N1WORD_NUM=7`、`CONTINUOUS_1WORD_NUM=7`。该记录只能证明两条 API 路径在这个样本同值，无法区分哪个路径供页面展示。
2. [东方财富纳百川（301667）新股详情](https://data.eastmoney.com/xg/xg/detail/301667.html)：当前页面未显示“开板日期”或“连续一字板数”行；同接口记录 `IS_REGISTRATION=1`、`CONTINUOUS_N1WORD_NUM=5`、`CONTINUOUS_1WORD_NUM` 为空。页面没有显示该指标不等于指标值为零，也不能单独说明 N1 路径含义。
3. 东方财富第一方 [`xglist.js`](https://data.eastmoney.com/newstatic/js/xg/xglist.js) 在 `RPTA_APP_IPOAPPLY` 列表字段清单中包含 `CONTINUOUS_1WORD_NUM`，未包含 `CONTINUOUS_N1WORD_NUM`；2026-12-14 下载字节数 80,213，SHA-256 `001cbfe510009984c8b28151d34c2034f0880335ae154a814c12d70a41a69d78`。
4. 东方财富第一方 [`xgdetail.js`](https://data.eastmoney.com/newstatic/js/xg/xgdetail.js) 只为 `CONTINUOUS_1WORD_NUM` 定义详情页格式化；其逻辑在 `IS_REGISTRATION == "1"` 或该值为空时显示 `-`，注释说明注册制不统计连续一字板。该脚本未引用 `CONTINUOUS_N1WORD_NUM` 或 `CONTINUOUS_ONEWORD_NUM`。2026-12-14 下载字节数 79,518，SHA-256 `043adfb417b8919ad6a75dff6b4677783d2005eaebfe984112eeea30cb873336`。

因此，第一方网页路径只确认为 `CONTINUOUS_1WORD_NUM` 的展示映射。它没有把 `CONTINUOUS_N1WORD_NUM` 绑定到网页指标；同页面展示值吻合不构成 N1 路径定案。

### 交易规则线索与反例

- [深交所关于全面注册制新股上市首五日机制的问答](https://www.szse.cn/www/investor/knowledge/t20230509_600303.html)说明，首次公开发行上市后的前五个交易日不实行价格涨跌幅限制。
- [上交所《股票交易规则（2026年修订）》](https://www.sse.com.cn/lawandrules/sselawsrules2025/stocks/exchange/c/c_20260424_10816482.shtml)也列明 IPO 上市后前五个交易日不实行价格涨跌幅限制。
- 300 条 `RPTA_APP_IPOAPPLY` 保存响应按代码去重后仍为 300 只。N1 非空共 132 条：值 `5` 为 117 条、`1` 为 8 条、`4` 为 3 条、`3` 和 `7` 各 1 条，“待上市”“未开板”各 1 条。批次逐行值与哈希见 [`n1word_value_audit_round200.csv`](../../research/20261214_eventdc_n1word_value_audit_round200.csv)。
- 新增的2022样本中，注册制创业板 26 条 N1 非空记录有25条为5、1条为1；2025样本中，注册制沪深主板和创业板61条 N1 非空记录有60条为5、1条为1。规则使“5与前五个无涨跌幅交易日有关”成为合理候选，但不能证明接口字段就是该规则计数。
- 明确反例之一为江顺科技（001400）：`LISTING_DATE=2025-04-24`、`IS_REGISTRATION=1`、N1 为1；东财历史日 K 线显示上市后的前五个交易日按规则仍属无涨跌幅限制阶段。故 N1 不能直接定为“注册制上市前五个无涨跌幅日数”。同期 N1=5也不等于 N1 具有该业务含义。
- 2022批次中 N1 与官方展示字段 C1 同时非空的9条记录为9/9精确相同；但是2022及2025注册制记录大量出现 N1 非空而 C1 为空，另有欧克科技（001223）N1=1、C1为空。对应历史日 K 线以及原始接口值见 [`n1word_kline_audit_round200.csv`](../../research/20261214_eventdc_n1word_kline_audit_round200.csv) 与原始响应文件。

### 结论

结果为 `inconclusive`。N1 与 C1 在有限的重叠样本中同值，但官方脚本只把 C1 用作页面展示；新股注册制下 N1 的大量值为5，且有 N1=1 的反例。当前没有第一方接口定义、脚本映射或能排除替代解释的逐值页面证据。保持精确路径 `unverified`，不把 N1 改名为连续一字板数、首五日无涨跌幅日数或状态码，不建立跨来源映射，不据此调整采集。
