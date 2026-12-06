# 未知字段轮动第 78 轮：研报低信息路径复核

复核日期：2026-12-07。字段状态仅以来源和完整路径为单位。本轮没有写入字段注册表或改变主字典语义。

## 本轮结论

- 新增两条精确目标的低信息暂缓：`reports::orgType` 与 `reports::emIndustryCode`。它们仍是未验证字段，暂缓只控制重复破解轮动；出现可区分的新值或精确权威定义后再恢复。
- 新的语义定案：0。日常未验证字段仍为 380，状态冲突仍为 4。目标审阅台账由 12 条增至 14 条。
- 本轮提到的东财 `stock/get::f106` 已在[字段源参考 §12.3.1.1](../../field_source_reference.md)记为恒定 100、无信息量，不作为新破解目标重做。

## 研报路径全留存审计

审计边界按 `scripts/capture_retention.py::MIN_CAPTURE_DATE`（2026-10-15）执行。逐目录检查 `raw_reports.json` 与 `meta.json`，只纳入目录日期等于 `meta.data_date`、`meta.sources.reports.status=ok`、`ok=true` 且 raw 结构有效的归档。共检查 30 个合格归档，其中 29 个有研报记录；共 12,001 条记录，按 `(stock_code, infoCode)` 去重后为 447 条独立研报记录。逐目录运行时点、记录数量及 raw/meta SHA-256 见[审计清单](20261207_reports_low_information_audit.csv)，汇总见[机器可读审计](20261207_reports_low_information_audit.json)。

| 精确路径 | 有效记录观测 | 去重研报记录 | 值分布 | 跨归档冲突 | 本轮处理 |
|:--|--:|--:|:--|--:|:--|
| `reports::orgType` | 12,001 | 447 | `white`: 12,001；其他/空：0 | 0 | 恒定文本，暂缓语义破解 |
| `reports::emIndustryCode` | 12,001 | 447 | 空字符串：12,001；非空/缺失：0 | 0 | 当前无可比较代码值，暂缓语义破解 |

重复归档没有按 12,001 个独立样本或 30 个来源业务日计数；审计按报告 `infoCode` 去重，采集目录日不替代研报发布日期。12 月 3 日与 12 月 4 日各有 425 条记录，研报身份集合完全相同，没有新增或移除 `infoCode`。最新归档因此没有提供能区分字段含义的新变化样本。

这两项观察只说明项目保存的 Eastmoney `report/list` 适配器记录中，`orgType` 在现有记录上恒为 `"white"`、`emIndustryCode` 现为空。没有官方字段契约证明 `white` 是业务类别、展示样式或其他常量；也没有证据说明空的 `emIndustryCode` 是不支持、待填或其他特定含义。保留现有释义文本作为未验证提示，不把观察值当作字段定义，不将其标为已证伪或非字段路径。

## 目标轮动与重开条件

目标台账暂缓 `reports.orgType`，直到合格原始记录出现不同的非空值，或 Eastmoney 官方资料精确说明该字段的业务/展示含义并映射到当前路径。暂缓 `reports.emIndustryCode`，直到合格记录出现非空值且可与官方行业码定义核对，或官方契约直接定义该路径。只增加同一批股票和同一组报告 ID 的重复归档，不构成重开条件。

东财 Push2、Push2Delay、Push2EX 仍分别按主机组限速和熔断；同一 Push2Delay 主机不同 URL 共用固定 5 分钟无状态断连暂停。本轮没有发起东财请求，也没有单独补采 2026-12-04；原因与逐接口记录见[东财冷却范围复核](20261207_eastmoney_cooldown_scope_review.md)。

## 证据范围

- [研报归档逐目录清单和哈希](20261207_reports_low_information_audit.csv)
- [研报字段值与去重审计](20261207_reports_low_information_audit.json)
- [最新目标数据日研报 raw](../20261204/raw_reports.json)；对应来源状态及采集元数据在同目录 `meta.json`
- [此前非字段值路径审计](../adjudications/20261126_reports_nonfield_value_paths.md)，只用于确认这次核对对象是实际响应字段键，不用于解释 `orgType` 或 `emIndustryCode` 的语义
