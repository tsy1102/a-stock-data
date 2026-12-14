# 未知字段轮转第 192 轮：东财 IPO `BVPS` 与暂缓目标重开

日期：2026-12-14。基线版本：17.9.62；本轮版本：17.9.63。范围为 `东财-event_dc(IPO发行记录)::ipo_calendar[]` 中此前被暂缓的低信息字段，以及 `BVPS` 的正式披露核验。本轮没有运行项目正式采集或补采；没有把盘中数据用于分析。

## 本轮结论

- 定案 `BVPS` 为发行人发行前每股净资产，单位元/股。两只股票的东财响应值均与交易所招股书中的定义/计算结果匹配：钶锐锶（688827）15.99 元；傲拓科技（688845）6.0155 元。后者按 2026-09-30 归母权益 68,140.76 万元除以发行前总股本 11,327.50 万股，得 6.01551622 元/股，保留四位小数为 6.0155。
- 发现并重新激活 17 条先前暂缓的 IPO 路径：`BVPS`、`CONTINUOUS_N1WORD_NUM`、`INDUSTRY_CODE`、`IS_1YEAR`、`IS_1YEAR_APPLY`、`IS_CALENDAR_DATA`、`IS_PROFIT`、`IS_REGISTRATION_NEW`、`NETFLOWIN`、`OFFFLINE_INITIAL_MULTIPLE`、`OFFFLINE_INITIAL_MULTIPLE_BJ`、`OFFLINE_PLACING_UPPER`、`PREDICT_ONFUND_UPPER`、`REGISTERED_TYPE`、`START_DATE`、`STAR_SIGN`、`TYPE`。逐路径的旧值与新值分布、非空数和重开判定见[重开审计表](20261214_eventdc_ipo_deferred_reopen_audit_round192.csv)。其中 `TYPE` 在上一轮人工摘要中漏列；本轮依据原暂缓条件逐项复核后纳入。
- 除已定案的 `BVPS` 外，其余 16 条只因保存响应出现此前未见的值而重开，字段意义仍未定案。不得把同一响应里其他键的值当作独立来源或直接创建映射。
- 另有 10 条仍是恒空、恒零或未出现新值，保持暂缓：`CONTINUOUS_1WORD_PX`、`CONTINUOUS_ONEWORD_NUM`、`FREEZE_FUND`、`IS_UNOPEN`、`IS_VALID`、`ISSUE_STATE`、`NEWEST_PRICE`、`OPEN_CHANGERATE`、`ORIG_TRANSFER_NUM`、`SUSPENSION_STATE`。
- 本轮对象是 IPO 事件/财务信息，不属于行情日频样本。`APPLY_DATE`、`REVIEW_DATE`、查询日期和文件写入时间各有各的含义；没有把任何一个日期误当作 `BVPS` 的报告期或整个响应统一数据日。

## 证据核查

第 184 轮在 26 个合格的盘前、盘后或非交易日采集目录中核查 500 条记录；暂缓目标的每个路径均存在，但多数是恒空、恒零或单一类别。每个暂缓条目要求同一东财 IPO 原始路径出现此前未见的非空值后，先核实原始响应，再完整重做分布审计并重新激活。

第 191 轮保存的东方财富 `RPTA_APP_IPOAPPLY` 响应共 100 条、100 个唯一证券代码。本轮逐条对照响应中的 27 条仍处于 `deferred` 的 IPO 路径与第 184 轮分布：17 条出现新值或新类别，10 条没有出现新的非空值。完整响应 SHA-256 为 `6b2cc1f946a6bb8c7e108c17581b46069333ccaa8f7460cdb8adc6a2d9248e32`；第 184 轮分布表 SHA-256 为 `0a9c2d5c2b61677abcc416b6cbb4041166c323798a29e37ef2ff901deb9d911e`；本轮逐字段重开表（按仓库 LF 换行保存）SHA-256 为 `a5ab3957878fad9315a3625f3db5b952b9b368fc413347c7ccd060045fc52d68`。

`BVPS` 两只证券的原始值与报告计算细节见[核对表](20261214_eventdc_ipo_bvps_official_crosscheck_round192.csv)及[正式证据记录](../adjudications/20261214_eventdc_ipo_bvps_evidence_round192.md)。钶锐锶招股书直接将 15.99 元标为发行前每股净资产，并列出经审计归母权益除以发行前总股本的计算口径；傲拓科技招股书提供 9 月末经审阅财务数据和发行前股本，独立复算后按东财四位小数精度精确命中。

## 主字典及队列变化

- 只有 `BVPS` 本轮进入已验证状态；唯一规范名为 `eastmoney_ipo_preissue_net_assets_per_share`，不复用其他数据提供方的规范名、不创建跨来源映射。
- 17 条重开路径中其余 16 条进入活动破解目标；10 条暂缓项保留原有证据和重开条件。
- 日常来源未验证字段：343 → 342；完整注册表未验证字段：463 → 462。东财 IPO 捕获路径中 `runtime_path_unregistered`：31 → 30；注册路径数：161 → 162。
- 版本由 17.9.62 升至 17.9.63。

## 自审与回归要求

- 两份上交所招股书是同一证券自身的官方财务披露，用于核对东财 `BVPS`；未把跨公司样本当作独立数据来源碰撞，也未把同一接口的不同字段拼接成来源替代证据。
- `REVIEW_DATE` 和 `APPLY_DATE` 均未用作财务报告期；第二个样本的报告期由招股书明确给出，使用单位一致的“万元 / 万股”计算。
- 只读接口响应已在研究目录中，不属于日频碰撞，不构成采集缺口。本轮没有补采，盘中没有启动采集。
- 首轮重开目标专项测试发现财联社 `int/list` 两条既有暂缓审阅记录引用旧注册表哈希。与 `HEAD` 逐条比较后确认这两条源字段记录完全未变，只刷新其注册表快照哈希；之后重开队列专项测试 18/18 通过。
- 首轮来源注册表 parity 测试为57/58：硬编码的已裁决采集路径全集遗漏新定案 `BVPS`。补入预期路径后，该项定向回归通过，随后完整 registry parity 门禁通过。
- 首次完整离线验收仅因新增测试文件有一处 Black 格式问题而停止；使用项目 Python 启动器格式化后重跑。最终完整离线验收通过：Python 语法337文件；mypy 306文件；Black 318文件，0项需格式化；AxData 摘要、数据访问收口、字典同步、canonical contract、registry 原生与投影双重 parity 均通过；pytest 1,990 passed、1 skipped、52 deselected、12 subtests passed（804.87秒）。

## 本轮完成状态

已定案 1 个字段，重新激活 16 个新近出现有效变化的目标；仍有 10 个 IPO 暂缓目标。本轮完整验收通过，已更新版本至 17.9.63；完成本地提交，不推送远端。
