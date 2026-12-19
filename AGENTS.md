# AGENTS.md — 仓库执行规约

适用范围：仓库根目录及全部子目录。使用 Windows 原生 PowerShell 7，不要求 PowerShell 5.1 兼容。

## 1. 任务范围与权威来源

- 按 [`docs/PROJECT_CONTEXT.md`](docs/PROJECT_CONTEXT.md) §1 路由任务；采集与碰撞遵循 [`docs/field_verification/DAILY_RUNBOOK.md`](docs/field_verification/DAILY_RUNBOOK.md)。
- 用户当前要求决定任务范围；涉及字段、日期、架构或运行行为时，以相应真源、代码、配置和测试核实。只读取完成任务所需材料；大体积 registry、raw 和历史报告按需查询，但不得以缩小阅读范围为由跳过受影响契约检查。只处理影响本次结论或操作的冲突；无关冲突记录后继续。
- 字段身份与状态以 [`field_registry.json`](docs/field_verification/field_registry.json) 为真源；动态碰撞和候选状态按需读取当前 [`collision_state.json`](docs/field_verification/collision_state.json)、[`collision_research_state.json.gz`](docs/field_verification/collision_research_state.json.gz)、[`collision_candidate_reviews.json`](docs/field_verification/collision_candidate_reviews.json) 及对应研究记录。[字段验证索引](docs/field_verification/README.md)不复制逐轮结论；不得从旧报告推断当前状态。
- 样本保留边界以 [`scripts/capture_retention.py`](scripts/capture_retention.py) 的 `MIN_CAPTURE_DATE` 为准。边界前 raw、ZHB 压缩包和解析缓存不得作为当前样本；裁决材料引用的报告与元数据按其规则保留。操作细节见每日运行卡。

### 自主执行与任务收尾

- 在当前请求及仍有效的明确授权范围内，直接完成可逆的本地分析、修改和验证；不因可推断细节或非关键偏好缺失而额外确认。假设会影响结论时说明依据；只有缺失信息会实质改变结果或触及批准边界时才询问，并继续独立可做事项。
- 用户要求先审阅或提交方案时，确认前保持只读；收到确认后按确认方案实施，不重复请求授权。失败只暂停受影响步骤；仅当核心目标依赖缺失输入或外部状态且没有替代路径时才报告受阻。
- 不超出用户要求或授权范围；不得擅自修改永久配置、凭据或样本保留边界。真实联网测试授权规则见 §3。

## 2. 日期与证据资格

- 破解和接口关系审查先按 [`source_lineage.json`](docs/field_verification/source_lineage.json) 划分已确认的上游提供方族；数值候选、路线重叠和日期见证只在同一提供方族内进行。路线审查可对齐同名路径，也可在同股票、样本键、来源日和阶段下比较异名路径精确值。通达信、同花顺、东财及 KPH/KPL 等不同来源不得互相聚合或作为自动碰撞配对；未确认血缘的路线保持隔离。数值一致仅是同族路线线索，不证明字段语义或接口可替代，须另核接口覆盖、日期、更新频率和失败行为。
- AxData、efinance 等汇总/客户端仓库按具体接口、底层提供方、endpoint/reportName、参数和日期阶段拆分；仓库不是独立数据源，仓库字段映射不是官方定义。其路线值与字段覆盖在单独证据层对照对应官方来源和项目 raw，不加入跨提供方碰撞、独立来源计数、主字典定案或自动停采；完整规则见 [`COLLISION_RULES.md`](docs/field_verification/COLLISION_RULES.md) 与 [`ADJUDICATION_WORKFLOW.md`](docs/field_verification/ADJUDICATION_WORKFLOW.md)。
- 分别识别运行自然日（`run_date` / `capture_date`）、A 股交易日、目录目标数据日（`data_date`）和来源实际数据日（`as_of_date` 或来源契约指定日期）；不得相互替代。
- 日期相差一天本身不表示采集错误或数据过期。结合交易日历、运行时点、来源日期规则和原始证据判断样本资格；补采时段细则见 [`DAILY_RUNBOOK.md`](docs/field_verification/DAILY_RUNBOOK.md)。
- 日期继承仅适用于精确登记且通过证据校验的同记录、同一提供方族内审计过的响应批次或审计批次范围。不得用不同提供方的数值推断目标来源日期。须确认日期唯一、覆盖范围充分且无锚冲突；来源名、目录名和运行时间本身不足以继承日期。具体生效范围以 [`temporal_policy.json`](docs/field_verification/temporal_policy.json)、裁决证据及对应代码为准。
- 行情按交易日序列比较；新闻、公告、分红和财报按事件日、生效日或报告期判断。来源日期未确认的样本不得作为正式碰撞输入或定案证据；同一来源数据日的重复采集不算独立日期样本。观测日期不得替代业务日期。

## 3. PowerShell、Python 与测试

- 仓库命令使用 PowerShell 7；不切换到 Bash、WSL 或嵌套 shell 拼接命令。路径拼接使用 `Join-Path`；涉及通配符、空格或用户输入的路径时使用 `-LiteralPath`。
- 多步逻辑、循环、复杂引号或需要稳定中文输出时，将脚本放在仓库根 `.tmp/`；不要清理其他任务创建的临时文件，也不要把临时产物放入项目数据目录。
- 环境变量仅在当前进程或会话设置；未经用户明确要求，不写入永久环境变量或凭据配置。调用外部程序时使用明确的可执行文件名和参数数组/splatting，立即检查 `$LASTEXITCODE` 并保留错误信息；不要全局放宽 `ExecutionPolicy`。
- 同一命令或失败路径在没有新证据时不要原样重试；转向替代诊断和其他独立工作。只有没有可行替代路径时才报告受阻，并给出命令和关键异常。
- Python 项目命令经 [`scripts/run_with_system_python.ps1`](scripts/run_with_system_python.ps1) 执行；它校验 Python 3.12 并将临时目录设为 `.tmp/`。mypy 静态目标以 `pyproject.toml` 配置为准。
- 测试经 [`scripts/run_tests.ps1`](scripts/run_tests.ps1) 执行，不直接调用 pytest。分区、模式和 marker 见 [`tests/README.md`](tests/README.md)；新增 marker 前先登记在 `pyproject.toml`。默认离线测试排除 `real_network`；运行真实联网测试须有当前请求或仍有效的明确授权。此限制仅针对测试套件，不限制另行授权的公开网页核查。

## 4. 架构、改动审查与验收

- 遵循 [`docs/ARCHITECTURE_THEORY.md`](docs/ARCHITECTURE_THEORY.md) 与 [`docs/architecture.md`](docs/architecture.md) 的数据访问和模块边界；生产采集、报告通过公开适配器取数，原始客户端限于适配器边界。
- 修改公共签名、返回字段、来源身份/路由、缓存、日期策略或 SQLite 契约时，按影响检查定义、调用方、消费者、相关测试及缓存键/失效规则。
- 字段注册表维护和写回遵循 [`docs/field_verification/ADJUDICATION_WORKFLOW.md`](docs/field_verification/ADJUDICATION_WORKFLOW.md)：以 [`field_registry.json`](docs/field_verification/field_registry.json) 的完整来源路径为准，使用注册表工具重生成视图并验证 parity；不得直接编辑生成视图。
- 字段或 API 契约变化时同步更新受影响的权威文档、Schema、消费者和测试。缓存键、值结构/有效性或时效契约改变时，核对是否需要调整缓存类别或版本；无关改动不机械升级缓存版本。架构原则过时则先修订原则和依赖闸门；实现偏离仍有效原则时登记至 [`docs/DEBT_LEDGER.md`](docs/DEBT_LEDGER.md)。
- 按改动范围检查凭据、SQL 参数绑定、异常处理、共享状态并发安全和新增行为覆盖。整个 `credentials/` 目录不得提交；检查本次变更、暂存区和新增文件，不假定仓库存在未配置的通用密钥扫描命令。对所有改动运行 `git diff --check`。安全漏洞、数据丢失风险或明确功能缺陷为阻塞问题；其他问题按影响说明。

### 验证

```powershell
.\scripts\run_offline_checks.ps1
```

- 代码改动在提交前运行完整离线验收；该入口包含语法、类型、格式、架构/同步/registry 闸门和离线测试，不启动真实网络测试。定向回归选项见 [`tests/README.md`](tests/README.md)。
- 必需检查失败时不得报告通过。先修复项目问题并重跑；若环境阻碍无法排除，完成其他独立检查，报告命令、证据和 `NOT READY`。只改文档时不运行代码测试，应核对链接、命令和规则一致性。
- 行为变更写入 [`CHANGELOG.md`](CHANGELOG.md)，避免在路线图、索引和多个历史说明中重复记录同一事实。
- 版本以 [`VERSION`](VERSION) 为准。默认只递增末段补丁号，保持前两段不变；仅在用户明确要求时升级中间段并重置补丁号。历史采集运行标识保留原值以维持证据链接。
- 汇报实际改动范围、执行过的验证及结果、重要证据和未解决限制；没有可靠基线时不编造指标。
