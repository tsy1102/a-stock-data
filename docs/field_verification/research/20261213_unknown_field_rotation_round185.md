# 未知字段轮转第 185 轮：东财 IPO 公司全称

日期：2026-12-13。基线版本：17.9.55；本轮版本：17.9.56。

## 定案

定案精确路径 `东财-event_dc(IPO发行记录)::ipo_calendar[].SECURITY_NAME_FULL`：对应证券的中文公司全称，和同记录的 IPO 证券简称字段 `SECURITY_NAME`、`SECURITY_NAME_ABBR` 区分。主字典状态为 `verified_by_public_web_observation`；未建立跨源映射。

## 证据与覆盖

- 项目路径来自 [`_events.py`](../../../stock_common/sc_datasource/_events.py) 的 Eastmoney Data Center IPO 响应，原样保存在 `raw_event_dc.json` 的 `ipo_calendar[]`。来源身份由 [`source_lineage.json`](../source_lineage.json) 确认为 Eastmoney。
- 以 2026-12-08 归档 [`raw_event_dc.json`](../20261208/raw_event_dc.json) 的20条记录为样本；20个不同 `SECURITY_CODE` 均有非空 `SECURITY_NAME_FULL`。这些是按代码顺序返回的历史上市证券，不是近期 IPO 样本。
- 使用授权 Chrome 会话逐股核对东方财富官方个股资料页的“公司概况 > 基本资料 > 公司名称”。20/20 页面值与同代码 raw 字段逐字相同；逐股结构化观测及页面链接见[正式裁决文件](../adjudications/public_web/20261213_eventdc_ipo_security_name_full.json)和[证据记录](../adjudications/public_web/20261213_eventdc_ipo_security_name_full_evidence.md)。
- 对保留期的盘后、盘前和非交易日归档做值稳定性检查：25个含 IPO 记录的目录、500行、21个不同代码。本轮20个证券在出现的归档行中均未发现 `SECURITY_NAME_FULL` 与2026-12-08样本不同的值。重复归档不算独立数据日期；另一个代码未纳入本轮网页观测范围。
- 归档目录为 `20261208`，顶层采集日期为2026-12-09、阶段为盘前；`event_dc` 没有 `as_of_date`。这些元数据只用于定位原始样本，不作为名称字段的业务日期证据。

## 结论边界

官网当前资料页提供“公司名称”标签，逐股值匹配可确认该 raw 字段表示对应上市公司的中文全称；同记录的 `SECURITY_NAME` 与 `SECURITY_NAME_ABBR` 提供了清晰的简称对照。此结论适用于本轮观察的20个深圳证券，不把当前页面当成接口字段字典，不声称该名称是 IPO 发生时的历史名称，也不推断历史更名时间。字段本身不用于行情日期继承。

未发现需要补采的字段缺口。本轮没有运行采集或补采，不使用盘中数据。

## 队列变化

- 日常来源路径的 `unverified`：350 → 349。
- 东财 IPO 发行记录未知路径：38 → 37。
- 完整注册表逐源路径中 `unverified`：470 → 469；此总数包含历史来源路径，与每日未知队列口径不同。
- 未知字段主字典由注册表工具自动重生成；该字段从未知队列退出。其余 IPO 目标仍按轮转继续。

## 实现与回归

为保证公开网页裁决能精确回溯 `event_dc` 原始样本，`public_web_adjudications.py` 新增对 `ipo_calendar[].FIELD`、`SECURITY_CODE` 和 `raw_event_dc.json` 的严格绑定，并将东方财富 HSF10 官方资料页主机加入白名单；新增路径回归测试。注册表 parity 基线同步更新。

补齐公开网页裁决的 `field_matrix` 投影闭环：裁决应用器现会在新应用及幂等重放时同步有效 canonical/source 投影；registry parity 将通过校验的公开网页裁决同时纳入原生路径和矩阵预期。重放现存公开网页裁决后，修复了14个遗漏的矩阵映射（含本轮新增项）；逐源字段身份和状态没有因此改变。完整 offline checks 全部通过：语法337文件、mypy 306文件、Black 318文件且无需重排；AxData 摘要、数据访问、同步、canonical contract 和 registry 双重 parity 均通过。离线测试为1,990 passed、1 skipped、52 deselected、12 subtests passed（814.91秒）。`git diff --check` 与本地 Markdown 链接检查均通过；未推送远端。
