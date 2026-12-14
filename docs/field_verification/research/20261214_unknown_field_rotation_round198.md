# 未知字段轮转第 198 轮：复核东财 IPO `IS_CALENDAR_DATA`

日期：2026-12-14。基线版本：17.9.68；本轮版本：17.9.69。目标为 `东财-event_dc(IPO发行记录)::ipo_calendar[].IS_CALENDAR_DATA`。只复核已保存的东方财富 `RPTA_APP_IPOAPPLY` 响应，并检查东财第一方新股申购页面及其脚本；没有运行项目采集、补采或行情请求。

## 结论

- 目标键在保存响应 100/100 行均存在；47 行非空（45 个 `0`、2 个 `1`），53 行为空。逐行原值和同记录 IPO 日期/分类字段见[审计 CSV](20261214_eventdc_ipo_is_calendar_data_audit_round198.csv)。
- 47 条非空值都属于同响应的 `TYPE=001` 记录；45 条 `0` 的 `LISTING_DATE` 均非空，2 条 `1` 的 `LISTING_DATE` 均为空。另有 53 条 `TYPE=002` 记录全为空，其中 920097 泓毅股份同时没有 `LISTING_DATE`。因此样本只显示“已观察的沪深记录中，两个 1 值对应未填上市日期、45 个 0 值对应已填上市日期”的关联；它不能证明字段普遍等于“是否已上市”，也没有说明为什么北交所记录全为空。
- 东财第一方[新股申购页面](https://data.eastmoney.com/xg/xg/default.html)展示申购日、中签号公布日、缴款日和上市日。页面所用[第一方脚本](https://data.eastmoney.com/newstatic/js/xg/xglist.js)请求同一 `RPTA_APP_IPOAPPLY`，但没有请求或引用 `IS_CALENDAR_DATA`；脚本只用 `APPLY_DATE`、`LISTING_DATE`、`SELECT_LISTING_DATE` 展示/标记对应日期。因此当前官方页面不能把该原始键精确映射到“日历记录标记”或其他中文业务定义。
- 结论：字段继续保持 `unverified`，本轮将重复候选暂缓；不将词面翻译或两条正值与两个未上市记录的关联提升为主字典释义。下一步只在获得东财对精确键的第一方定义/使用规则，或取得能解释市场适用范围并区分状态解释的新增来源内证据后重开。

## 证据范围

使用第191轮保存的[东方财富 IPO 响应](20261214_eventdc_ipo_market_types_response_round191.json)，SHA-256 `6b2cc1f946a6bb8c7e108c17581b46069333ccaa8f7460cdb8adc6a2d9248e32`。响应本身没有可用 HTTP `Date`；本轮只比较同一记录中的 IPO 事件/上市日期和类别，不把文件名、保存时间或目录日当成响应数据日，也不把事件字段日期当作统一来源 `as_of_date`。

第一方页面脚本于 2026-12-14 18:07:34 +08:00 读取，HTTP 200；解码后 SHA-256 为 `001cbfe510009984c8b28151d34c2034f0880335ae154a814c12d70a41a69d78`，内容长度 77,193 字符。它明确请求 `RPTA_APP_IPOAPPLY`，但其页面字段列表不含 `IS_CALENDAR_DATA`。这一点只证明该页面/脚本没有提供目标键到展示标签的直接映射，不证明东方财富其他页面或服务端没有该字段定义。

## 暂缓条件

`collision_target_reviews.json` 将该精确路径设为 `deferred`。以下任一证据出现后再重开：

1. 东方财富第一方接口说明、页面脚本或数据字典明确解释 `IS_CALENDAR_DATA`，并说明适用的 `TYPE`/市场范围及 0、1、空值的含义；或
2. 新的同源样本覆盖 IPO 申购、缴款、上市等不同阶段及沪深/北交所记录，且与第一方规则对照后能区分“是否属于日历数据”“是否尚未上市”等仍可行解释。不得仅因新增数值继续重复同一相关性检查。

本轮没有字段注册表或生成字典变化。日常未知字段保持 334，完整注册表未知字段保持 454；东财 IPO 未登记路径保持 22。没有缺失的响应路径需要补采。

## 验收

本轮变更限于研究证据、目标暂缓台账、对应测试、版本和 changelog。定向测试 `tests/test_collision_target_reviews.py`：18 passed。完整 `scripts/run_offline_checks.ps1` 通过：语法 337 文件、mypy 306 文件无问题、Black 318 文件且无格式改动，AxData 摘要、数据访问边界、字典同步、canonical contract、registry 双重 parity 全通过；离线测试 1990 passed、1 skipped、52 deselected、12 subtests（853.37 秒）。仓库没有独立 Python 包构建目标。只做本地提交，不推送远端。
