# 字段采集与验证

本目录保存多源采集样本、来源元数据、碰撞报告、研究分析和字段裁决。此 README 是导航，不复制逐轮结论或动态计数。

## 工作流程

1. 按[每日运行卡](DAILY_RUNBOOK.md)核实自然日、交易日、目标数据日、运行时段和逐源实际日期。
2. 使用 scripts/capture_field_probe.py 保存采集样本；缺口补采仍遵循每日运行卡的时段和来源规则。
3. 使用 scripts/collide.py 分析本地证据，再按[碰撞报告复核流程](COLLISION_REPORT_REVIEW.md)审阅报告。
4. 候选研究遵循[破解方法论](CRACKING_METHODOLOGY.md)；需要写入主字典时遵循[裁决工作流](ADJUDICATION_WORKFLOW.md)。

## 权威材料

| 主题 | 真源或规则 |
|:---|:---|
| 字段身份与状态 | [field_registry.json](field_registry.json) |
| 生成的字段导航 | [field_dict.md](../field_dict.md)、[unknown_fields.md](../unknown_fields.md) |
| 碰撞阈值与状态机 | scripts/collision_rules.py；[COLLISION_RULES.md](COLLISION_RULES.md) 是生成镜像 |
| 日期与样本资格 | scripts/collision_dates.py、[temporal_policy.json](temporal_policy.json)、[EVIDENCE_COVERAGE.md](EVIDENCE_COVERAGE.md) |
| 候选历史与人工复核 | collision_research_state.json.gz、collision_candidate_reviews.json、collision_target_reviews.json |
| 官方网页证据 | [PUBLIC_WEB_VERIFICATION.md](PUBLIC_WEB_VERIFICATION.md) |

字段状态以注册表为准；候选和研究进度须读取当前台账及对应研究记录。历史报告只证明其生成时的观察，不代表当前状态。

## 目录与检索

- 日期目录保存对应批次的 raw、meta 和碰撞产物。目录日期是目标数据日，不自动等于运行日期或每个来源的实际数据日。
- 完整默认采集另保存 `reference_repository_capture.jsonl.gz` 与 `reference_repository_capture_summary.json`，记录 AxData/efinance 逐接口参考样本；它们不是正式来源 raw，也不自动进入碰撞定案。
- 参考采集摘要以压缩包 SHA-256、接口交叉表摘要、目标数据日、阶段和股票池摘要共同校验完整状态；只选 AxData 接口时不会隐式请求 efinance。摘要旧版本或压缩包校验失败会进入续采，不作为已完成证据。
- `field_evidence_coverage` 的 `pending_source_fields` 是队列总量；`target_queue_counts` 分别列出未知释义、语义元数据缺口、规范名和复合文本复核。`metadata_quality_identity_check` 按完整来源路径比较质量审计集合。
- `collision_state.json` 的 `historical_findings` 保留边界前的发现，不作为当前确认；当前登记关系以主字典为准。
- research/ 保存按日期或轮次组织的分析报告和审计表；adjudications/ 保存正式裁决及其证据引用。
- derived_evidence/ 保存可复算的公式关系 CSV。样本必须与裁决一起保留。
- 当前样本保留边界由仓库根目录 AGENTS.md 和 scripts/capture_retention.py 决定；不得将边界前样本当作当前碰撞输入。

按日期、轮次或完整来源路径检索专项文件；不要把研究报告摘要重复粘贴回本索引。
