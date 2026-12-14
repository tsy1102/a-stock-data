# 未知字段轮转第 193 轮：东财 IPO 行业码、注册板块码与反证

日期：2026-12-14。基线版本：17.9.63；本轮版本：17.9.64。对象为东财 `RPTA_APP_IPOAPPLY` 的已保存响应与尚未定案的 IPO 字段。本轮没有运行项目正式采集或补采；没有使用盘中行情样本。

## 结论

- 定案 `ipo_calendar[].INDUSTRY_CODE`：本批观察到的值是所属行业大类代码的两位数字部分，与同记录 `INDUSTRY_NAME` 和国家统计局 GB/T 4754—2017 一致。46 条非空记录、15 组代码/行业名全部吻合。只登记东财此完整来源路径，不推断未出现代码或其他分类版本。
- 定案 `ipo_calendar[].REGISTERED_TYPE`：本批观察到 `1=科创板`、`2=创业板`。33 条非空记录逐行与同记录 `MARKET` 比较，14/14 条 `1` 对应上交所科创板、19/19 条 `2` 对应深交所创业板；四份交易所正式发行/上市材料覆盖代表性样本。仅登记这两个已观察代码，不推断完整枚举。
- `ipo_calendar[].IS_PROFIT` 的 `1` 被三份发行人正式文件反证为不能直译“当前盈利”：燧原科技、泰诺麦博和粤芯半导体都存在持续/预期亏损或尚未盈利披露。字段保持 `unverified`，从活动破解目标暂缓；重开条件要求东财第一方字段定义，或能覆盖区分值并逐样本验证的官方证据。没有把它猜成审核标准、历史盈利或指标有效性标记。
- 本轮之外的未知路径没有因字段名、相邻字段或同一响应中的其他键而自动定案或退役；其 active/deferred 状态沿用目标审阅台账，等待各自可区分候选的新证据。

## 样本与边界

使用 2026-12-14 之前保存的东方财富 `RPTA_APP_IPOAPPLY` 100 行只读响应，100 个证券代码均唯一；目标原键在 100/100 行出现。`INDUSTRY_CODE` 46 行非空，`REGISTERED_TYPE` 33 行非空。逐行结果见[行业码审计](20261214_eventdc_ipo_industry_code_audit_round193.csv)、[注册板块码审计](20261214_eventdc_ipo_registered_type_audit_round193.csv)和[`IS_PROFIT`反例](20261214_eventdc_ipo_is_profit_counterexamples_round193.csv)。

该接口响应没有保留 HTTP `Date`，响应文件写入时刻不作为来源日期；行内 `APPLY_DATE` 是 IPO 事件字段，也不代表整个响应的统一 `as_of_date`。本轮做的是 IPO 稳定类别字段的来源内语义审计，不拿运行日推断数据日，不把同一响应中其他不同提供方的数据作为碰撞配对。没有发现这些目标字段的原始行缺失，因此未补采。

## 注册表与待核队列

两条运行时发现路径先按项目裁决工具的来源路径流程登记，再以同一证据文件执行 `empirical_source_field_semantics` 定案。最终注册表状态为 `verified_by_empirical_addendum`，没有增加跨来源 `mappings`。`IS_PROFIT` 仍为逐源 `unverified`，目标审阅表状态为 `deferred`，两种状态均已由回归覆盖。

日常未知字段由 342 降至 340，完整注册表未知字段由 462 降至 460；东财 IPO 捕获路径中 `runtime_path_unregistered` 由 30 降至 28，已注册路径由 162 增至 164。暂缓 `IS_PROFIT` 不会减少未知字段总数。

## 可复核资料

- [第 191 轮保存的官方 `RPTA_APP_IPOAPPLY` 响应](20261214_eventdc_ipo_market_types_response_round191.json)，SHA-256：`6b2cc1f946a6bb8c7e108c17581b46069333ccaa8f7460cdb8adc6a2d9248e32`。
- [本轮裁决证据](../adjudications/20261214_eventdc_ipo_industry_registered_type_evidence_round193.md)，SHA-256：`f5ac034775060f18f7ddf642135001a1d491fce87354ca9f247f7e2474915e82`。
- [来源路径登记决定](../adjudications/20261214_eventdc_ipo_industry_registered_type_registration_round193.json)与[来源内实证裁决](../adjudications/20261214_eventdc_ipo_industry_registered_type_round193.json)。
- 行业分类依据：[国家统计局 GB/T 4754—2017](https://www.stats.gov.cn/sj/tjbz/gmjjhyfl/202302/P020230213402699744172.pdf)。证券样本披露链接与结论边界见裁决证据文档。

## 回归与完成状态

- 完整离线验收通过：Python 语法 337 文件；mypy 306 文件无问题；Black 318 文件、0 项需格式化；AxData 摘要、数据访问收口、字典同步、canonical contract、registry 原生及投影双重 parity 均通过。pytest：1990 passed、1 skipped、52 deselected、12 subtests passed（803.11 秒）。
- 定向回归也通过：碰撞目标台账 18/18；最终裁决追踪测试 1/1。首轮 parity 暴露 CLS `int/list` 暂缓记录引用的完整注册表哈希陈旧；确认这两条 CLS 来源记录在本轮 diff 中未变后，仅刷新其快照哈希并重跑回归。
- 版本更新为 17.9.64。已完成本地提交，不推送远端；没有运行项目采集或补采。
