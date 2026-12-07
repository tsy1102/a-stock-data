# 2026-12-08 `reports::OTHER` 路径核验

- 审计日期：2026-12-08
- 精确来源路径：`reports::OTHER`
- 保留边界：`2026-10-15`
- 本轮类型：响应结构路径审计，不做字段数值或业务语义定案

## 结论

`OTHER` 不是 `reports` 响应字段键。保留期内 30 个成功且覆盖 20/20 股票的 `raw_reports.json` 批次中，完整对象树没有任何 `OTHER` 对象键；精确字符串值出现 58 次，全部位于记录的 `market` 属性：`stocks.920508[1].market` 29 次、`stocks.920508[2].market` 29 次。两条记录在 29 个归档批次中重复出现；raw 哈希只有 22 种，因此次数不被当作独立语义样本或独立日期证据。

依照路径身份规约，精确身份 `reports::OTHER` 标记为 `disproved / not_field_schema_token`，保留注册表中的原状态快照。此裁决只说明 `OTHER` 是另一个字段 `market` 的标量值，不定义 `market` 或 `OTHER` 的业务含义，也不创建映射。

## 采集代码与扫描资格

`collect_reports()` 将 `get_reports()` 返回的研报记录放入 `stocks.<code>`；`get_reports()` 透传 Eastmoney `report/list` 的 `qType=0` 数据行。没有代码将 `market` 的值提取、改名为 `OTHER` 或将其变成独立对象键。逐批目录名、`meta.data_date`、`reports` 成功状态、20/20 覆盖、错误状态及 raw/meta SHA-256 见[批次清单](../research/20261208_reports_other_path_manifest.csv)；完整递归扫描结果和裁决前状态见[机器可读审计](../research/20261208_reports_other_path_audit.json)。

旧批次部分缺少逐源采集时间。本轮只作结构路径核验，不据此判断研报数据日、时效或数值关系；没有把这些样本用于盘后行情碰撞。全程离线，没有采集、补采、健康探测或动态接口请求。

## 边界

- `reports::SH600519` 在同一批归档中既未作为对象键也未作为精确字符串值出现。单纯未观察到不能证明它是误登记路径，因此维持未验证。
- `reports::orgType` 在扫描样本中 12,001/12,001 为 `white`，`reports::emIndustryCode` 为 12,001/12,001 空值；这些是低信息观测，不能仅凭恒值或字段名解释语义，本轮不改状态。
- 其他来源中相同的 `OTHER` 字符串不受本次来源限定裁决影响。
