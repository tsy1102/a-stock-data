# 未知字段轮转第 195 轮：东财 IPO 三字段定案与两项暂缓

日期：2026-12-14。基线版本：17.9.65；本轮版本：17.9.66。对象为第192轮重开后仍活跃的东财 IPO 字段。本轮没有运行项目采集或补采；只使用保留的 `RPTA_APP_IPOAPPLY` 响应和东方财富公开页面/发行公告。

## 本轮结论

- 定案 `ipo_calendar[].TYPE`：保存响应100/100条均非空，`001` 对应沪深交易所47条，`002` 对应北交所53条；不推断未出现代码，也不解释为具体板块。
- 定案 `ipo_calendar[].NETFLOWIN`：限定为该 IPO 记录证券上市日的主力资金净流入，原始单位元。猎奇智能与粤芯半导体两条上市日历史资金流页面值均在亿元显示舍入范围内命中，日期分别与记录 `LISTING_DATE` 一致；其余43条非空记录未宣称已逐一外查。
- 定案 `ipo_calendar[].OFFLINE_PLACING_UPPER`：网下初始发行股数，单位股。两份发行公告揭示它保留初始战略配售计划下的网下初始量；战略配售差额回拨后，该值不等于调整后的网下初始量，更不等于网上网下回拨后的最终网下配售量。
- `ipo_calendar[].START_DATE` 保持未知并暂缓：47/47条值同时等于 `BALLOT_NUM_DATE` 与 `BALLOT_PAY_DATE`，现有样本无法区分其事件含义。
- `ipo_calendar[].CONTINUOUS_N1WORD_NUM` 保持未知并暂缓：33条非空记录全部为注册制 IPO；现有类别和邻近字段不足以区分语义。两条暂缓记录都附有具体重开条件。

## 证据范围

第191轮保存的东方财富响应有100条记录、100个唯一证券代码，SHA-256 为 `6b2cc1f946a6bb8c7e108c17581b46069333ccaa8f7460cdb8adc6a2d9248e32`。逐行筛选与字段分布见[候选清单](20261214_eventdc_ipo_candidate_inventory_round195.csv)。三个已定案字段的完整比较分别见 [TYPE 审计](20261214_eventdc_ipo_type_audit_round195.csv)、[网下发行量审计](20261214_eventdc_ipo_offline_placing_audit_round195.csv)与[上市日资金流审计](20261214_eventdc_ipo_listing_netflow_audit_round195.csv)；公开网页和逐项推理见[裁决证据](../adjudications/20261214_eventdc_ipo_round195_evidence.md)。

没有可用 HTTP `Date` 或 IPO 列表统一 `as_of_date`。本轮对照的是发行阶段、已完成的上市事件日和公开历史资金流；没有把文件日期当来源日期，也没有将盘中行情混入对照。保存响应中目标键均存在，空值是接口记录中的字段值，不构成采集路径缺失，因此没有补采。

## 主字典与队列变化

- 三条完整来源路径登记为 `verified_by_empirical_addendum`；不创建跨来源 `mappings`。
- 日常来源未验证字段：339 → 336；完整注册表未验证字段：459 → 456。东财 IPO 未登记路径：27 → 24；已登记路径：165 → 168。
- `collision_target_reviews.json` 中 `START_DATE`、`CONTINUOUS_N1WORD_NUM` 转为 `deferred`；本轮之后还有7条有效活动审阅目标。其余未研究未知字段继续留在后续轮转队列。
- 版本升级至 17.9.66。完整验收通过后在本地提交，不推送远端。

## 回归结果

第二次完整离线验收通过：

- Python 语法检查：337个文件通过。
- Mypy：306个源文件无问题；Black：318个文件无需格式化。
- AxData 摘要、数据访问边界、主字典同步、canonical contract 与 registry 双重 parity 均通过。
- 离线 pytest：1990 passed、1 skipped、52 deselected，12个子测试通过。
- `git diff --check` 通过。

首次完整验收暴露了目标审阅测试仍将第192轮重开的两字段固定视为活动目标，与本轮明确暂缓状态不一致。已更新测试，使它分别验证历史暂缓、后续重开以及第195轮再次暂缓；目标审阅模块18项定向测试和随后完整离线验收均通过。
