# 文档索引

按任务从 [项目上下文](PROJECT_CONTEXT.md) 选择权威材料；历史报告和路线图不代表当前状态。

## 项目与开发

| 主题 | 入口 |
|:---|:---|
| 任务路由与真源 | [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md)、[仓库规约](../AGENTS.md) |
| 架构原则与实现 | [ARCHITECTURE_THEORY.md](ARCHITECTURE_THEORY.md)、[architecture.md](architecture.md)、[DEBT_LEDGER.md](DEBT_LEDGER.md) |
| 报告字段与来源 | [script_data_dict.md](script_data_dict.md) |
| 上游与依赖 | [UPSTREAM_COMPATIBILITY.md](UPSTREAM_COMPATIBILITY.md)、[source_repository_map.md](source_repository_map.md) |
| 版本摘要与详细历史 | [CHANGELOG.md](../CHANGELOG.md)、[详细变更归档](CHANGELOG_ARCHIVE.md) |

## 字段采集与裁决

| 主题 | 权威入口 |
|:---|:---|
| 每日采集、碰撞和报告复核 | [每日运行卡](field_verification/DAILY_RUNBOOK.md) |
| 字段身份与状态 | [field_registry.json](field_verification/field_registry.json)；[field_dict.md](field_dict.md) 是生成视图 |
| 碰撞阈值 | scripts/collision_rules.py；[COLLISION_RULES.md](field_verification/COLLISION_RULES.md) 是生成镜像 |
| 日期与样本资格 | scripts/collision_dates.py、[temporal_policy.json](field_verification/temporal_policy.json)、[EVIDENCE_COVERAGE.md](field_verification/EVIDENCE_COVERAGE.md) |
| 方法与证据写回 | [CRACKING_METHODOLOGY.md](field_verification/CRACKING_METHODOLOGY.md)、[ADJUDICATION_WORKFLOW.md](field_verification/ADJUDICATION_WORKFLOW.md) |
| 公开网页核验 | [PUBLIC_WEB_VERIFICATION.md](field_verification/PUBLIC_WEB_VERIFICATION.md) |

大文件保留、历史字节校验与未跟踪参考包的引用规则见[证据存储清单](EVIDENCE_STORAGE.md)。

## 历史与样本

- [field_verification/](field_verification/README.md)：保留期内采集、研究与裁决证据的入口。
- [verify/](verify/README.md)：来源契约和历史样本。
- [field_source_reference.md](field_source_reference.md)：重整前字段原文，只读归档。
- [session_notes/](session_notes/README.md)：仅记录尚未固化到项目文件的会话决策。
- [roadmap.md](roadmap.md)：历史路线图与已结项决策。
- 日期命名的研究、审计和模块拆分文档是历史快照；核对当前状态时回到代码、注册表和现行规约。

生成的字典和矩阵视图应由对应工具更新；不要以历史计数替代当前状态。