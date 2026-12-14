# 东财 IPO `INDUSTRY_CODE` 与 `REGISTERED_TYPE` 来源内实证定案（第 193 轮）

复核日期：2026-12-14。范围仅限 `东财-event_dc(IPO发行记录)` 下 `ipo_calendar[].INDUSTRY_CODE` 与 `ipo_calendar[].REGISTERED_TYPE`。本轮没有运行项目采集或补采；没有把盘中数据用于破解。

## 来源和数据完整性

项目适配器 [`_events.py`](../../../stock_common/sc_datasource/_events.py) 将东方财富数据中心 `RPTA_APP_IPOAPPLY` 响应行的原键透传至 `raw_event_dc.ipo_calendar[]`。本轮使用第 191 轮保存的同一份只读接口响应：100 行、100 个唯一证券代码。两个目标键均在 100/100 行中存在；`INDUSTRY_CODE` 46 行非空，`REGISTERED_TYPE` 33 行非空。空值保留为空值，不解释为代码 0，也没有发现需要补采的字段缺口。

接口归属由[东方财富新股申购页](https://data.eastmoney.com/xg/xg/default.html)及其第一方脚本 [`xglist.js`](https://data.eastmoney.com/newstatic/js/xg/xglist.js)确认；脚本于 2026-12-13 留存，SHA-256 为 `001cbfe510009984c8b28151d34c2034f0880335ae154a814c12d70a41a69d78`。该脚本请求 `RPTA_APP_IPOAPPLY`；项目 `_events.py::ipo_calendar_recent()` 通过 `columns=ALL` 读取响应并保留 `data[*]` 原键。此次裁决只记录精确运行时路径与上游接口的对应关系；没有把接口未公开的完整字段 schema 冒充为官方定义，两个字段的语义按下文实证范围限定。

响应文件：[第 191 轮 `RPTA_APP_IPOAPPLY` 原始响应](20261214_eventdc_ipo_market_types_response_round191.json)，SHA-256 `6b2cc1f946a6bb8c7e108c17581b46069333ccaa8f7460cdb8adc6a2d9248e32`。该请求没有保留 HTTP `Date` 响应头；响应文件写入时刻不作为数据日期，IPO 各行的 `APPLY_DATE` 也不构成统一 `as_of_date`。

## `ipo_calendar[].INDUSTRY_CODE`

46 条非空样本归为 15 种二位代码。逐码审计见[行业代码对照表](20261214_eventdc_ipo_industry_code_audit_round193.csv)：所有观察到的代码/名称组合均与国家统计局《国民经济行业分类》（GB/T 4754—2017）的大类相符，未发现冲突。该国家标准按门类字母加数字代码组织大类；东财响应在本路径中只返回数字部分。

对照表中有三个可直接复核的发行人文件：

- 臻宝科技（688797）：东财值 `39`、同记录行业名“计算机、通信和其他电子设备制造业”；发行人披露所属行业代码 `C39`。
- 燧原科技（688801）：东财值 `65`、同记录行业名“软件和信息技术服务业”；发行人依据 GB/T 4754—2017 披露代码 `I65`。
- 泰诺麦博（688806）：东财值 `27`、同记录行业名“医药制造业”；发行人披露代码 `C27`。

国家统计局的[GB/T 4754—2017 正式标准](https://www.stats.gov.cn/sj/tjbz/gmjjhyfl/202302/P020230213402699744172.pdf)列出这些二位大类代码及名称。臻宝科技的[发行披露](https://static.cninfo.com.cn/finalpage/2026-06-04/1225350096.PDF#page=2)、燧原科技的[招股说明书](https://static.cninfo.com.cn/finalpage/2026-08-25/1225500103.PDF#page=9)和泰诺麦博的[发行披露](https://static.cninfo.com.cn/finalpage/2026-07-02/1225404195.PDF#page=2)分别把证券代码、行业名称和带门类前缀的代码放在同一文件中；其数字部分与对应东财原始值逐条一致。

**定案含义：** 在已观察路径中，`INDUSTRY_CODE` 是 IPO 记录所属行业的大类代码数字部分，以两位字符串返回；配合同记录行业名，可对应到 GB/T 4754—2017 的行业大类。单位为“二位分类代码文本”，不是数值指标。结论覆盖本批观察到的 15 种代码，不声称东财所有历史接口版本都使用同一分类版本，也不将该字段映射到其他数据源的行业代码。

## `ipo_calendar[].REGISTERED_TYPE`

33 条非空样本中仅观察到代码 `1` 和 `2`：`1` 共 14 条，`2` 共 19 条。与东财同一响应的精确板块字段交叉后，14 条 `1` 均为上交所科创板；19 条 `2` 均为深交所创业板。`MARKET_TYPE_NEW` 的文字标签有 18 条“创业板注册制”和 1 条“深交所其他”，因此不能把 `REGISTERED_TYPE=2` 简化为与某一个 `MARKET_TYPE_NEW` 文本完全相同；精确的 `MARKET` 与发行人上市披露显示这 19 条均对应创业板。

[逐行对照表](20261214_eventdc_ipo_registered_type_audit_round193.csv)保留 33 条记录及证券代码、两个东财类别字段和交易所/板块信息。代表性官方披露与东财原始值为：

| 证券 | 东财 `REGISTERED_TYPE` | 官方上市板块 |
|:--|--:|:--|
| 傲拓科技（688845） | `1` | 上交所科创板；[上市公告书](https://static.cninfo.com.cn/finalpage/2026-12-01/1225697680.PDF#page=10) |
| 臻宝科技（688797） | `1` | 上交所科创板；[发行披露](https://static.cninfo.com.cn/finalpage/2026-06-04/1225350096.PDF#page=2) |
| 猎奇智能（301661） | `2` | 深交所创业板；[上市公告书](https://static.cninfo.com.cn/finalpage/2026-12-07/1225710231.PDF#page=1) |
| 粤芯半导体（301660） | `2` | 深交所创业板；[招股说明书](https://static.cninfo.com.cn/finalpage/2026-10-08/1225590835.PDF#page=47) |

**定案含义：** `REGISTERED_TYPE` 是东财 `RPTA_APP_IPOAPPLY` IPO 记录中的注册板块类别代码；本批已观察到 `1=科创板`、`2=创业板`。单位为分类代码文本。该结论只覆盖这 33 条非空记录和两个已见代码；不推断缺失值含义、其他潜在代码、分类算法或未来完整枚举。它不是可跨提供方复用的通用代码，也不创建跨字段映射。

## 反证记录：`ipo_calendar[].IS_PROFIT`

核查这一轮重新激活的 `IS_PROFIT` 时，发现原始值 `1` 不能按拼写直译为“发行人当前盈利”：燧原科技（688801）和泰诺麦博（688806）的东财行均为 `IS_PROFIT=1`，但各自发行文件明确披露尚未盈利/报告期净亏损；粤芯半导体（301660）的原始值也是 `1`，其招股说明书披露 2026 年 1—9 月预计归母净亏损。逐条原始值与官方反证样本见[反例表](../research/20261214_eventdc_ipo_is_profit_counterexamples_round193.csv)。

因此不将 `IS_PROFIT` 释义为“当前是否盈利”，也不反向猜成某种上市标准标记。东方财富公开页面和可检索接口材料没有给出与该完整原始路径绑定的字段定义；当前证据只能排除过于直白的盈利布尔解释。字段继续 `unverified`，并在目标台账暂缓，等待第一方代码/字段定义，或能区分其他明确候选规则的逐样本官方材料。

反证资料：[燧原科技招股说明书](https://static.cninfo.com.cn/finalpage/2026-09-08/1225552227.PDF#page=26)披露报告期持续净亏损；[泰诺麦博发行文件](https://static.cninfo.com.cn/finalpage/2026-07-02/1225404195.PDF#page=2)明确称尚未盈利；[粤芯半导体招股说明书](https://static.cninfo.com.cn/finalpage/2026-10-08/1225590835.PDF#page=47)披露 2026 年 1—9 月预计归母净亏损。

## 可复核的本轮文件

- [行业代码 15 类、46 条记录审计](../research/20261214_eventdc_ipo_industry_code_audit_round193.csv)
- [注册板块类别 33 条记录审计](../research/20261214_eventdc_ipo_registered_type_audit_round193.csv)
- [IS_PROFIT 反例样本](../research/20261214_eventdc_ipo_is_profit_counterexamples_round193.csv)
- [机器可读裁决](20261214_eventdc_ipo_industry_registered_type_round193.json)
