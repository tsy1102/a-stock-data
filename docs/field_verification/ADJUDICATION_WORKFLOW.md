# 碰撞候选人工定案与注册表同步

`collide.py` 只发现候选，不直接改变主字典。报告完整性与全量候选审阅按 [`COLLISION_REPORT_REVIEW.md`](COLLISION_REPORT_REVIEW.md) 执行。只有经过逐项证据复核的决定，才能通过此流程写入逐源字段注册表。数值命中本身不是语义定案。用户要求运行采集并碰撞时，授权包含对达到现行规则的候选完成本流程；执行者应自行完成预览、应用和验证，无需再次请求进入定案。未达到门槛的候选保持原状态，并记录证据缺口。

## 证据文本与规范哈希

需要为裁决证据文本计算 SHA-256 时，使用规范 LF 摘要，避免 PowerShell `Export-Csv` / `Set-Content` 行尾与 Git 规范化造成摘要差异：

```powershell
.\scripts\run_with_system_python.ps1 scripts\evidence_hash.py 'path\to\evidence.md'
```

Python 代码可调用 `canonical_text_file_sha256()`。读取既有证据时，校验器通过 `text_file_sha256_candidates()` 接受字节、LF 和 CRLF 表示；行尾差异不应单独作为改写或恢复原证据的理由。

## 先选择定案范围

- **确认单一来源字段语义**：使用“单源上游契约核验”或“单源实证定案”。该结论只确认精确 `(source, 完整 code path)` 的来源内含义；不要求 L1/L1-U、跨源独立性、重复数据日或跨源 `mappings`。达到相应证据门槛后，应直接定案，即使上游标签冲突的根因仍未查明，也应把根因单列为未决问题。
- **核查接口重复、替代或互补**：只在同一已确认数据提供方/产品族内比较不同客户端、接口或仓库实现，例如同属通达信协议的客户端。按接口契约、完整路径、参数、证券覆盖、数据日期、刷新时点、限流与逐样本结果判断；不要把字段同名或数值一致直接判成可替换。
- **不同提供方保持独立**：通达信、同花顺、东方财富是不同数据提供方；开盘红 KPH 与开盘啦 KPL 是不同产品和来源族。不得把它们的响应拼接成一个来源、据此宣布来源可替代，或仅凭跨源同值创建活动映射。每个精确来源路径分别核实。公开资料可以为某条精确路径提供语义旁证，但不能证明来源同一或可互换。
- **破解配对的来源范围**：数值碰撞和接口替代审查只在 `source_lineage.json` 已确认的同一提供方族内部开展。未确认提供方关系的运行源不自动配对；跨提供方的相同值不得进入自动候选、独立日期样本或来源等价证明。已确认同族的不同客户端/接口，先比较精确字段路径；路径命名不同的，可在同证券、同样本键、同来源日期和同采集阶段下寻找非日期、非零值的精确重叠，以发现待审的路线字段候选。来源日期未确认时，只能用同一采集目录、同一阶段且采集时间相差不超过 10 分钟的样本生成“同批次”路线线索；不得把它计作日期确认或语义定案。异名值重叠不能证明业务语义相同；仍须检查原始路径、单位、覆盖和日期资格。
- **字段语义映射不是来源关系**：只有报告消费者明确需要统一同一业务指标、且两端语义和单位分别有证据支持时，才进入下方映射流程。映射只表达字段语义关系，不合并提供方、接口或来源日期；未被明确需要的跨提供方映射不属于默认破解目标。

### 精确来源状态与多来源汇总状态

`field_registry.json.source_fields` 的 `(source, 完整 code path)` 是字段身份和状态的权威粒度。若精确来源参考状态为 `unverified`，而旧兼容聚合记录因其他来源共用短代码显示 `verified`，两者不构成该路径的语义冲突；应保留精确来源为 `unverified`，并将汇总状态差异作为审计证据记录。不得把聚合字段状态传给同号的其他来源路径。只有同一精确路径的多份状态证据互相冲突，或单来源记录与该路径明确的状态证据冲突时，才保留 `conflict`。

迁移后的状态范围复核使用 `scripts/reconcile_field_registry.py --resolve-aggregate-scope-conflicts`：先运行预览，确认目标仅为“精确来源参考为 `unverified`、汇总记录含多个来源、两边状态不同”的记录；应用时必须附仓库内 `--evidence-ref`。该操作只修正状态范围，不填写释义、单位或来源映射。生成 `field_dict.md`、`unknown_fields.md` 等视图前，仍须重建 aggregate projection 并运行 parity。

## 来源关系与比较范围

开始比较前先读取 [`source_lineage.json`](source_lineage.json)，按确认过的提供方、产品、运行别名和来源族分组。若来源身份尚未确认，不做“同源替代”结论；先查官方站点、接口主机、仓库/客户端及本项目实际路由，并把提供方身份与客户端实现分开记录。

AxData、efinance 一类汇总/客户端仓库必须按具体接口还原来源，不按仓库整体归类。沿仓库文档与实现记录接口 ID、底层提供方、完整 endpoint 或 reportName、参数、字段列表、日期域及本项目对应 raw 路径，再与该提供方的官方接口说明/协议和项目逐样本数据核对。仓库中文字段名只表示客户端映射；它能指出字段覆盖缺口或额外路线，但不能单独充当官方定义、独立来源或定案证据。相同 `fNN` 若属于不同 endpoint/reportName，身份不同；路线数值核对只在同一提供方且证券、参数、日期、阶段对齐时进入独立的仓库路线证据层，不参与跨提供方破解候选。当前汇总见碰撞报告“聚合/客户端仓库接口级核验”，完整字段映射分别见 [`axdata_interface_crosswalk.json`](../axdata_interface_crosswalk.json) 和 [`../efinance_eastmoney_review_20261105.md`](../efinance_eastmoney_review_20261105.md)。

同一提供方的多客户端/接口关系审计，应对齐相同证券、相同业务日期和兼容的采集时点，逐字段比较原始响应到适配输出的路径、覆盖、缺失、误差、单位、更新频率和失败行为。结论区分重复、可替代、互补与证据不足；只有覆盖和新鲜度均满足调用需求，才可建议停用重复采集，不能只按数值相等删源。

不同提供方之间的数值相等不是来源替代证据。独立公开数据只可用于核验某个精确字段的已知语义，并须说明日期、证券范围和口径；不得把多个提供方的样本合成一个来源样本或跨源字段配对。新生成的 `collide.py` 报告不再产生跨提供方字段值候选；同提供方的客户端关系进入单独的接口审阅，既比较同名完整路径，也可用同股票、样本键、来源日和阶段一致的异名精确值发现路线字段候选。异名候选不直接证明语义或可替代性。旧报告中已有的跨来源候选仅作为历史记录，不因数值相等而新增来源关系或活动映射。

## 碰撞候选审阅状态（schema 5 起）

当前新报告使用 `collision-candidate-v12`。本版按完整接口路径隔离 KPH、CLS 与 KPL 子接口，并仅依据精确裁决编号把历史裸字段投影到对应接口；无法唯一归属的市场字段不再进入锚或破解目标。KPL 历史来源别名只投影有接口裁决支持的字段。保留 Fuyao 龙虎榜、FTShare 昨日涨停池及 KPL 板块强度路径，排除无独立业务日期的 `stock_changes_8201`，并排除同次采集中由 `push2` 复用的资金流记录。历史 v1 至 v11 报告继续按原版本校验，旧审阅不附着到新身份。

schema 5 碰撞报告为完整方法候选、L1/L1-C、L4 和公式候选生成稳定 `candidate_id`；身份包含完整来源路径、方法/结果、日期与样本资格及其报告记录的候选方法版本。候选版本演进如下。v3 起保留精确匹配、独立近似层、日期值候选识别及关系/证据/进度分类轴；v4 修正 L4 的信息配对资格与命中率分母，v5 修正复合 ETF 来源的逐记录交易日资格，v6 保留复合 ETF 的完整分支字段路径，v7 为 KPH 涨停天梯按逐行 Unix 秒时间戳归日，v8 保留 `event_dc` 顶层 `ipo_calendar[]` 与 `convertible_bonds[]` 的完整字段路径，v9 要求深交所 ETF 当前规模记录具有列头日期口径元数据，未带该标记的历史快照不再作为日期合格碰撞样本，v10 将新数值候选限定在同一已确认提供方的官方契约锚范围，并把不同提供方排除出来源关系审阅。历史报告仍按报告内记录的版本校验和查询；旧审阅不会附着到新版本身份。报告另以 `match_class`、`evidence_basis`、`adjudication_progress` 分列值关系、证据来源和处理状态，兼容字段 `level` 不代表晋级顺序。若候选算法、归一化、精度、样本资格或字段身份语义发生变化，必须提升 `scripts/collision_candidate_reviews.py` 中的 `METHOD_VERSION`。`docs/field_verification/collision_candidate_reviews.json` 是独立追加式人工审阅台账；机器候选完整率、身份校验和人工审阅进度分别统计。`unreviewed` 是默认派生状态，不是人工处置。

新报告先展示通过官方契约核验的来源内锚路径结果，再列日期语义候选和其他方法线索。来源/接口重叠审阅只对已确认同一提供方的不同运行源；同名路径按来源实际日期对齐，异名路径只比较同证券、同样本键、同来源日期和同阶段的精确非零值，且排除日期字段。不同提供方与未确认来源族均排除。路径或值观测只能说明所见范围内的路由重叠，不自动证明语义相同或停用采集。恒空、恒零和当前恒定路径进入低信息队列；样本出现有效变化后再加入普通碰撞。日期值队列需继续核实业务日期角色，不把日期格式本身当作释义。

复制 [`review_templates/candidate_review_template.json`](review_templates/candidate_review_template.json) 后填写决定，先预览，再显式应用：

```powershell
$decision = 'docs\field_verification\adjudications\YYYYMMDD_candidate_review.json'
.\scripts\run_with_system_python.ps1 scripts\review_collision_candidates.py --decision $decision
.\scripts\run_with_system_python.ps1 scripts\review_collision_candidates.py --decision $decision --apply
```

每项决定必须引用至少一份包含该候选的碰撞 JSON；工具保存引用路径与 SHA-256，并验证候选身份。批量决定可用 `{"schema_version":1,"decisions":[...]}`，重复成员必须逐项指向同一个代表候选；代表和成员可以分别出现在不同的被引用报告中，台账和报告会保留代表/成员双向索引。合法处置为 `duplicate_grouped`、`insufficient_evidence`、`needs_external_evidence`、`accepted_for_adjudication`、`rejected`；每条记录都带审阅人、带时区时间、理由、证据引用和历史事件。

审阅台账不会写字段注册表。对于 schema 5 的 L1 注册表裁决，必须先将该候选置为 `accepted_for_adjudication`，再用更新后的碰撞报告运行现有 `apply_collision_adjudications.py` 预览/应用。老 schema 3/4 报告维持兼容；schema 5 的候选身份和审阅状态则由完整性闸门复核。

## 探索模式结果如何继承

`collide.py --exploratory` 保留来源内候选研究记录，但不跨提供方配对；新报告的字段值研究范围由 `comparison_scope_policy` 明示。FTShare REST 的 L1-C 契约锚只允许与同一运行源内的未知字段比较，不计作独立来源研究状态；它通过每天保存的 `raw_ftshare_rest.json` 在默认碰撞中重算，并在报告中单列。

同一数据日、报告路径、窗口和上下文范围的重跑视为同一次观察，会替换该次候选记录而不重复累计；不同上下文范围会使用独立报告目录并形成新的观察。该台账是探索研究记录，不会自动提升字段状态，也不会让 L4 或方法候选进入主字典。只有符合下方正式流程、人工确认语义并显式应用的决定才会更新注册表。

## 进入字段等价映射裁决的候选（非默认破解目标）

以下流程用于有明确消费者需求时记录字段语义映射，不用于判断客户端是否重复，也不证明提供方、接口或来源族可合并。不同公司/产品的来源关系保持独立；没有明确的统一字段需求时，不创建新的跨提供方活动映射。

- 报告必须是 `collision_mode: verified_anchor_only`，且 `exploratory_pair_count` 为 0。
- 只接受碰撞报告 schema 3、4 或 5，且 `report_completeness.status` 必须为 `complete`；schema 4 起还包含来源覆盖章节，schema 5 另校验候选身份与审阅摘要。应用器会复核方法候选总数、全量 inventory、目标覆盖计数和可裁决章节计数。缺清单或任一数量不一致时不得定案。旧版报告需先从原始归档重建为完整新报告。
- 仅接受报告 `actionable_L1` 中的 `L1` 或 `L1-U` 新候选；旧版报告没有该键时才回退读取 `L1`。schema 5 还要求该候选的审阅处置是 `accepted_for_adjudication`。已登记映射的当前窗口复验另列于 `mapped_pair_revalidations`，不是新候选；L4、方法候选和未知字段互撞结果不能直接晋级。
- FTShare REST 官方契约字段只与同一运行源内的未知字段参与默认碰撞，强匹配会显示在报告的 `L1-C` 中；`L1-C` 不作为独立来源证据、不进入 `actionable_L1`，也不会被普通 L1/L1-U 决策自动应用。它是有公开语义定义的来源内碰撞锚，不是跨提供方锚。
- `target` 与 `anchor` 必须各自精确对应报告中的一个端点，允许它们与报告 `left` / `right` 的顺序相反；运行时别名必须能唯一解析到注册表中的完整路径。若运行时别名映射到多个字典来源，决策文件必须明确指出正确的来源名。
- `action: verify` 只接受状态为 `unverified` 或 `candidate` 的目标字段，并将其升级为 `verified`。
- 当 `verify` 所选锚字段缺少规范名、含义或单位时，必须同时提供 `external_evidence` HTTPS 链接；碰撞证据只用于交叉确认数值对应，独立文档才用于确定字段语义。外部链接会写入定案记录和逐源 `reference_evidence`。
- `action: enrich_metadata` 用于主字典中已验证、但规范名/含义/单位有缺口的字段。决策必须提供 `previous` 元数据快照；当前值必须与该快照完全相同，且工具只允许补缺或替换占位规范名，不会覆盖已存在的有效语义。
- `action: link_verified` 用于两个已验证且元数据完整、并有明确统一字段需求的字段。它只写入 `same_number_same_meaning` 映射和审计证据，不改动任一字段的状态或元数据；该映射不表示两个提供方同源或数据可互换。
- 可选 `anchor_metadata_correction` 用于证据确认锚字段的现有元数据有误时。必须提交精确的 `previous` / `updated` 快照、理由及 HTTPS 上游证据；工具会同时保留锚字段的旧值、新值与修正记录。
- `conflict` 与 `disproved` 字段不能由这条流程覆盖；`verify` 也不能覆盖完整的 `verified` 字段。已验证字段只能按上述受限的 `enrich_metadata` 或 `link_verified` 操作处理。

## 单源上游契约核验（不要求跨源数值碰撞）

有些字段只由一个来源提供，或没有独立来源可作锚。若上游的正式接口/协议定义能解释该来源字段，可走单源契约核验；这条路径与 L1 数值碰撞并列，但结论范围不同：

- 上游契约可以确认一个精确 `(source, 完整 code path)` 的规范名、含义和已知单位；它**不证明**另一个来源的字段等价，也不创建 `mappings`。
- 必须核实项目中的运行字段如何映射到上游接口响应字段。仓库 README、相似字段名、变量名或通用注释本身不足以证明映射；客户端/聚合框架的文档也不能直接代表底层数据提供方契约。
- 决策文件需记录权威提供方与接口/协议、固定提交/版本或有日期的文档版本、上游路径、精确定位、HTTPS 链接、核验理由，以及目标当前的 `status`、`status_resolution` 和元数据快照。
- 常规核验接受 `unverified` / `candidate`。`conflict` 可由上游契约解除的形态有两类：① `status_resolution` 为 `status_conflict`，逐源参考状态只有 `verified`，`registry_aggregate_status` 为 `unverified`，状态证据值只有 `verified` 与 `unverified`，`attribute_conflicts` / `attribute_ambiguities` 为空，且非空 `reference_evidence.status` 全为 `verified`；② 短代码被多个来源复用，`registry_aggregate_status` 为 `conflict`，状态证据值只有 `verified` 与 `candidate` 或只有 `verified` 与 `conflict`，目标来源属于至少两个且唯一的聚合来源，内嵌聚合来源和状态与状态证据一致，并满足同样的逐源参考及属性条件。第二类只验证精确 `(source, code)` 路径，不会解除或覆盖其他来源的状态冲突。两类都不覆盖真实语义/属性冲突；`disproved` 不能走此路径。
- 已有有效元数据默认不能覆盖。`action: correct_verified_metadata` 专用于已经 `verified` 且 `status_resolution: matched` 的字段，必须附 `metadata_correction`，精确记录 `previous` / `updated` 三项快照并写明理由；快照须与决策的字段值完全一致。目标没有属性冲突时不得填写 `previous_attribute_conflicts`；若冲突已查明只是非字段级参考行造成的机械投影，且本次裁决能明确解释其来源，可提交完整冲突快照，应用器会把它保存在审计记录中并清除活动冲突。任何未解决的语义、单位或真实来源歧义都不能通过该例外覆盖。`correct_verified_metadata` 不能在同一决定内附带别名。常规 `verify_source_contract` 仍只接受未验证、候选或满足前述条件的可收敛状态冲突字段。核验通过后，逐源记录保持 `verified`，`status_resolution` 记为 `verified_by_source_contract`，完整保留契约与修正证据；该流程不创建跨源 `mappings`，来源锚资格由 `source_lineage.json` 独立决定。
- 工具只检查证据记录结构、版本定位和状态快照，不会替复核人访问链接或判断链接内容是否权威。必须先实际打开并核对契约，再填写决定。

### 登记尚未进入 registry 的运行路径

碰撞报告或原始采集发现精确运行路径，但 `field_registry.json.source_fields` 尚无该来源字段时，可用 `action: register_source_contract_field` 在来源契约裁决中登记并定案。该操作只允许来源本身已存在于 registry 的路径，不新增来源族；决策需填写 `previous_status: "unverified"`、`previous_status_resolution: "runtime_path_unregistered"`，并将 `previous` 三项留空。`target.path` 必须填写完整规范来源路径；若该字段是历史基线中的唯一叶名，可保留基线 `target.code`，但须以保留期 raw 路径审计证明叶名只对应这一完整路径。没有既存基线身份时，`target.code` 与 `target.path` 均使用完整规范路径。契约路径必须说明运行时响应到该完整路径的精确映射。工具会创建逐源记录、更新兼容聚合和字段矩阵，再按来源契约核验；重复应用幂等。该操作不创建跨源映射，也不替代对上游契约和运行路径的人工核验。

若路径拆分已将旧未限定身份登记为 `disproved / retired_legacy_path`，而旧身份仍残留在字段矩阵投影，可用 `action: reconcile_source_contract_matrix` 单独清理该投影。目标必须是已有 `verified_by_source_contract` 的精确来源路径，且 `previous` 与新元数据必须完全一致；`matrix_projection_removals` 只能引用同一来源下有完整审计快照的退役旧代码，并使用字段矩阵显示来源名。此操作只同步投影，不改变字段状态、含义、canonical 或跨源映射；工具与 parity 会验证被移除身份已退役且不存在活动字段支持，并按裁决文件重放结果。

若路径已经由保留期内 raw 样本精确观测到、但语义仍未知，不得用上面的定案动作填入猜测释义。应在 `source_fields` 为该完整路径登记 `status: "unverified"`、`status_resolution: "runtime_path_unregistered"` 和空语义元数据，保留采集文件/路径证据，再依次运行 `scripts/refresh_field_registry_projection.py --apply`、`scripts/gen_field_dict.py` 和 `scripts/registry_parity.py`。Parity 将此类逐源新增路径作为未验证候选核验，要求它在 `unknown_fields.md` 中恰好出现一次；它不计入历史基线，也不宣称字段语义已定案。若旧的裸叶名同时指向多条运行路径，应保留旧基线身份并以 `retired_legacy_path` 记录退役理由和原状态快照，再分别登记新完整路径。

### 单源实证定案（不要求 L1 或重复数据日）

- 若提供方官方接口/协议明确给出字段释义，且精确采集路径已映射到该官方字段，可直接按来源契约核验；公开财报或官方页面逐值吻合可作为增强证据，不再要求固定股票数、采集日数或第二个报告期。
- 对需要发行人财报实证的字段，若精确采集路径已与原始响应字段对应，官方财报明确列出待核指标，且同一报告期内全部已采集、具有可比正式报告的样本在报告期、主体口径和单位对齐后均吻合、无反例，可直接用 `empirical_source_semantics` 定案来源内语义。样本数不设机械下限；应记录样本全集、未匹配/缺失项、换算公式、精度依据和逐样本误差，并说明证据能区分哪些候选。数值可精确吻合，也可在不同公司/金额量级上稳定贴合唯一官方项目且残差相对很小；后者须保留差值和最大相对误差，不得把未证实的残差归因于舍入。该路径不要求 `actionable_L1`、跨源独立性或另一个报告期；它只确认该来源路径的语义，不写 `mappings`。历史注册表中的 E3 是该路径的兼容标记，不是额外晋级步骤。
- 来源内实证不限于财务数值。对评级、枚举、日期或其他字段，如果官方接口在原始记录中明确提供字段标签、配套名称/代码/单位，且项目采集路径精确映射到该响应键，可用完整的全部可比留存记录、缺失项说明和官方详情页/公告抽核建立来源内实证；全部可比样本支持同一解释且没有反例时即可定案。记录样本全集、排除理由和观察范围，不外推未观察到的枚举值。不得因为该字段不是财报行项目而误套 L1 多日门槛，也不得把单条页面命中当作完整证据。E3 仅为旧记录兼容标记。
- 对按报告期更新的静态财务项目，同一报告期内的横向样本可以完成语义核验。仅当需要判断跨期变化、日期/刷新规则，或存在仍无法区分的替代解释时，才要求第二个报告期/交易日。记录样本全集、未匹配/缺失项、换算公式、精度依据和逐样本误差；不得只呈现命中样本。
- 第三方客户端、SDK 或包装仓库的字段表只证明该层文档如何命名字段，不等同底层官方契约。若它的标签与发行人正式财报实测含义冲突，完成路径/解析核对且全部可比正式报告样本吻合后，按实测语义定案，冲突标签留作 `reference_evidence` 或裁决记录；追查标签冲突根因不是阻止语义定案的理由。
- 若存在不贴合目标项目的反例、字段路径无法追到实际响应值，或有区分力的替代项目同样贴合，继续列明具体缺口；只有具体说明样本不足以区分某个候选时，才因样本覆盖不足暂缓定案。不得用近似筛查窗口本身代替实证。
- **拆开语义与算法的裁决范围。** 证据足以确认字段的项目/角色、报告期或日期语义、主体口径和单位时，应把这些已确认属性写入主字典；精确分母、刷新时点、服务端回填规则或微小残差另列为“计算口径未决”，除非它们会改变字段指向的项目或已构成实际反例。不得把“尚未还原每一层计算细节”升级成语义否决条件，也不得把未解释的差值擅自称为舍入误差。
- **官方释义加全样本验证即应落库。** 上游官方资料明确字段释义、采集路径可精确映射，且保留期内全部可比样本按对应报告/事件日期、主体和单位核验后均支持该释义、没有反例时，必须完成定案与注册表更新。无须再要求字段同时匹配另一来源、固定股票数、多日重复或所有潜在边界均已解释；确有区分力的反例或替代语义除外。结论须明确写出已证实范围和未证实范围。
- 达到来源契约或来源内实证条件后，必须在本轮用对应流程完成注册表裁决并重生成主字典视图；不得只写研究报告或以“再观察/等更多样本”延期。未定案项须写明仍不能区分的具体假设、缺少的证据和满足什么条件即可退出待核。

复制 [`source_contract_template.json`](adjudications/source_contract_template.json) 到同目录，完成逐字段核验后先预览：

```powershell
.\scripts\run_with_system_python.ps1 scripts\apply_collision_adjudications.py --decisions docs\field_verification\adjudications\YYYYMMDD_source_contract.json
```

检查输出和证据内容后，才显式应用：

```powershell
.\scripts\run_with_system_python.ps1 scripts\apply_collision_adjudications.py --decisions docs\field_verification\adjudications\YYYYMMDD_source_contract.json --apply
```

该决策文件使用顶层 `evidence_basis: "source_contract"`，不填写碰撞报告；不可把它与 L1 候选决定混在同一文件。应用仍以事务方式更新注册表并重生成字段治理文档。

来源内实证决定（包括财报项目及官方接口带明确标签的评级/枚举字段）使用 [`empirical_source_semantics_template.json`](adjudications/empirical_source_semantics_template.json)，避免把单源释义塞进跨源 L1 候选流程。决策必须引用仓库内证据文件及其 SHA-256；`sample` 逐项报告完整比较数、吻合数、反例数及可选的发行人报告数、排除数和股票数。该工具没有固定样本数门槛，但要求每个已纳入比较的样本均按字段适用的日期、口径、单位与精度规则判定为吻合，且反例为零。注册表现有 E3 状态作为历史兼容标记。已验证字段需补充新证据、但不改变规范名/含义/单位时，可使用 `append_empirical_source_evidence`；它要求目标已由该来源内实证流程验证，保留原 `status_resolution`，并把最新证据写入状态快照，不重新定案、不建立映射。若新增证据要求修订已有 E3 字段的规范名、含义或单位，可使用 `revise_empirical_source_semantics`；此动作只接受当前仍由有效 E3 裁决验证的精确来源路径，要求保存修订前元数据、修订后定义和新证据 SHA-256，并追加历史记录及替换活动证据快照。它不改变 verified 状态、不创建映射，也不能修订普通契约验证、未验证或已证伪字段。先预览，再显式应用：

```powershell
.\scripts\run_with_system_python.ps1 scripts\apply_collision_adjudications.py --decisions docs\field_verification\adjudications\YYYYMMDD_empirical_source_semantics.json
.\scripts\run_with_system_python.ps1 scripts\apply_collision_adjudications.py --decisions docs\field_verification\adjudications\YYYYMMDD_empirical_source_semantics.json --apply
```

`verify_empirical_source_semantics` 只更新精确 `(source, 完整 code path)` 的来源内含义、单位和证据，不生成跨源 `mappings`。该实证流程可将 `reference_status_conflict`、`reference_semantic_attribute_conflict` 或 `status_conflict` 收敛为来源内定案，但决策必须记录原状态、元数据及完整的 `previous_attribute_conflicts` 快照；应用器会保留这些旧冲突作为审计证据。若同一裁决还要清理已核实的旧矩阵错投影，可提供 `matrix_projection_removals` 列表；应用器只会移除不存在对应活动来源字段记录的精确 `(canonical, source)` 投影，并将移除清单写入裁决历史。`append_empirical_source_evidence` 只允许为已有来源内定案追加证据并保留原元数据。来源身份仍不明确、来源路径无法映射或已证伪的字段不得借此覆盖。`source_field_addenda` 仍仅用于注册表 parity 所需的基线外字段投影，不是字段定案命令。

撤回后取得新证据并重新验证同一来源路径时，注册表保留原撤回记录。矩阵检查仅在后续活动定案与其证据一致、且重新支持同一投影时恢复该投影；旧撤回不能覆盖后续定案。

全样本发行人报告实证也可纠正先前由来源契约确认的错误释义或单位。此时使用 `verify_empirical_source_semantics`，提交原 `verified_by_source_contract` 状态、完整原元数据和可复核的逐样本证据；应用后由实证证据作为当前定义，旧来源契约裁决继续留在历史记录中。

注册表 parity 对这类历史来源契约记录仍核对决策文件、精确来源身份和持久化历史内容；当活动 E3 裁决已接管当前状态时，不再将旧契约决定重放到可能已变化的前置冲突/聚合状态。当前 E3 状态和证据仍须单独通过实证裁决重放验证。

## 同源同记录的日期继承

同一来源、同一请求批次、同一证券记录中的已验证日期锚，可以为该记录的其他字段提供共同的**观测日期**。日期锚必须对应精确 `(source, 完整 code path)`，在逐源注册表中为 `verified`，且其格式、单位和含义与时效策略配置一致。碰撞择优后还必须确认日期锚与目标字段来自同一个采集批次；当前逐行实现以相同来源运行时别名、同一证券/交易日键和同一 `capture_folder` 限定。若同一证券/日期的重复快照使两字段来自不同采集目录，就不继承。当前已配置的 `push2`、`ulist239` 是独立 raw 来源文件；聚合了多个端点的来源尚未建立请求单元隔离，不能新增其日期见证配置。日期/时间戳只能沿同一原始响应记录传播；同一个采集文件若合并了多个端点、多个来源或不同日期域，不能仅因它们位于同一文件而共享日期。

时间戳锚还必须标明它的日期语义：接口刷新/行情时间记为 `record.timestamp`，事件发生时间记为 `record.event_date`。事件时间只证明该记录所属的事件日期，不得描述成接口最后更新时间；两者都只在精确同记录、同采集目录范围内继承。含报告期、披露日或独立事件有效日的字段仍按字段自身的日期域处理，不能仅凭同一行时间戳覆盖。

字段语义状态与日期证据分开管理。业务释义仍为 `unverified` 的字段不得成为语义锚或字段碰撞配对；只有 `temporal_policy.json` 中单独登记、以哈希绑定审计材料和精确来源路径的 `date_only_evidence`，才可把该原始值的日期部分用于同一行、同一采集目录的观测日期见证。此例外只授予已审计的日期用途，不推断字段业务含义、单位、更新时间或来源替代关系；注册状态、证据哈希、样本门槛或采集目录任一不符都必须拒绝日期继承。

### 批次级观测日期推断

可以把一个已核实字段的日期推广为同一接口批次的共同观测日期，但这是一项需要单独审计的批次结论，不能只凭来源名相同或一只股票的日期成立。日期锚可以是响应内明确的交易日/时间戳，也可以是能与官方历史行情按股票和日期唯一匹配的收盘价等字段。使用价格作锚时，证据须排除同值跨日造成的歧义；报告命中与总记录数、证券数、交易日数、异常/缺失/停牌记录及是否存在其他同样匹配日期。采用的覆盖门槛须在该批审计中说明并能复算。

只有证据确认字段来自同一个请求单元/端点和同一响应批次，且锚覆盖范围足以证明批次日期统一时，才可将该批次观测日期赋给同批其他记录的行情字段。每条记录有自己的锚时按记录继承；只有接口契约明确批次共享单一数据日，或跨证券样本审计证明整个批次日期一致时，才可从批次锚推广至未逐条带日期的记录。若锚只覆盖部分证券，只能给已覆盖记录继承日期。不同端点、混合响应子树、独立更新单元或不同日期域必须分开；冲突日期、未解释的异常值、覆盖不足时保持日期未确认。

推断出的日期必须通过交易日历和采集时点校验，通常应为该时点的有效行情日或最近一个已完成交易日。这个时点关系只能检查结论是否合理，不能单独证明日期。跨过休市日时按最近已完成交易日判断，不能用自然日差值判断过期。若来源字段日期早于预期最近有效交易日，应进一步核实源延迟或历史值，不得作为该批次最新行情日期。

批次审计若证明同一接口的锚字段在各有效交易日稳定对应当日或最近一个已完成交易日，且覆盖与冲突门槛均通过，可将日期关系登记为该来源/接口范围的批次规则，供同批字段继承观测日期。配置须记录锚路径、接口/请求单元、继承字段范围、目标交易日关系、样本覆盖、反例及证据文件；某批日期恰好落在合理交易日只能作一致性检查，不能替代锚值核实。历史边界示例见[深交所 ETF 当前规模数据日期裁决](adjudications/20261120_szse_etf_scale_data_date.md)：旧版 `etf_sz.date` 取页面日期 `metadata.subname`，与“当前规模”列对应的统计日期可相差一个交易日；旧样本未保存该列头日期依据，也没有其他逐行锚证明份额统计日，因此不能用页面日推断整批字段日期。

**已核实的运行时实例：新浪与腾讯行情批次日期。** `capture_diagnostics._quote_records_as_of_date` 对每条新浪证券记录严格解析 `fields[30]` 日期（同记录 `[31]` 为行情时间，注册身份 `新浪(hq.sinajs)::[30]`），对每条腾讯证券记录严格解析 `fields[30]` 时间戳（注册身份 `腾讯(qt.gtimg)::[30]`）；全部返回记录均须合法且日期集合唯一，才写入来源级 `as_of_date`。两源保留期内各覆盖 22 个数据日、440 条记录；原始锚值均与目录目标数据日、批次元数据和 A 股交易日历一致，无缺失、非法或冲突。`as_of_date` 由原始锚值派生，只用于实现一致性检查，不算独立证据。逐日 raw 哈希和逐行样本见[新浪审计](research/20261122_sina_batch_date_anchor_audit.md)与[腾讯审计](research/20261122_tencent_batch_date_anchor_audit.md)。规则只适用于各自行情请求批次及同批行情记录，不推广至其他端点或财报/事件业务日期。腾讯 2026-11-06 批次于周日 11-08 采集但记录日期仍为 11-06，说明应按交易日而非自然日判断。

**已核实的数值锚实例：Fuyao 终态竞价批次。** Fuyao 官方契约把 `auction_final.open_price` 定义为当日开盘价；独立的新浪行情 `[1]` 同记录带已验证日期 `[30]`。保留期内 22 个 Fuyao 目录中，19 个批次满足 `requested_stage=final`、`data_status=final`、20 条完整证券记录及交易日历/运行时点校验。每批 20/20 个开盘价与同目录新浪 `[1]` 精确一致；单用该已验证开盘价在保留期新浪历史中做全批候选日期共识，19/19 批次唯一落到最近已完成交易日。其余 3 个目录因无数据、`not_ready` 或旧结构被排除。两批响应组装时间戳落在目标交易日之后，故明确不把 `data.timestamp` 当来源日期。碰撞器只对逐批 raw 文件和 `meta.json` 哈希与审计清单完全一致的 `auction_final` 子树应用日期见证；同响应的其他 Fuyao 字段仍用原来源日期规则，未来/未审计批次不会自动纳入。逐行证据及哈希清单见[批次日期审计](research/20261123_fuyao_auction_batch_date_witness.md)、[CSV](research/20261123_fuyao_auction_batch_date_witness.csv)和[结构化记录](research/20261123_fuyao_auction_batch_date_witness.json)。此规则只证明观测日期，不证明字段语义或财报/事件日期；碰撞的阶段门槛仍单独执行。

**已核实的来源响应记录实例：东方财富 IPO 行情字段。** 2026-11-22 04:56:40 查询的 `RPTA_APP_IPOAPPLY` 500 行响应中，抽核的 6 只股票 `TNEW_PRICE + CHANGE + CHANGE_RATE` 均唯一匹配东方财富日 K 线的 2026-11-20 收盘记录；其中一只股票的价格单值跨日重复，联合使用涨跌额和涨跌幅后才唯一。相同记录的 `UP_DATE` 原值为 11-22，而 `AMPLITUDE` 与各自 `LISTING_DATE` 当日振幅数值相符，显示同一行可能含不同日期域；本审计不单独裁定 `UP_DATE` 的精确含义。该结果只确认被抽核的六条记录及三项行情字段日期，不是对 500 行全量覆盖，不形成 `event_dc` 或该接口的自动批次规则。详见[日期锚唯一性审计](research/20261122_eventdc_ipo_quote_date_anchor_uniqueness.md)及[逐行 CSV](research/20261122_eventdc_ipo_quote_date_anchor_uniqueness.csv)。

逐行继承前，先用交易日历和运行时点确定应对齐的交易日，再核对锚值、碰撞交易日键、样本来源日期及同记录其他日期锚。时间戳须按来源契约换算时区；日期值须严格解析且为有效交易日。任一日期非法、与碰撞键不符，或与同记录其他已验证锚冲突，该记录的继承日期不合格；目标字段缺少来源日期时，可由通过验证的锚补齐其 `as_of_date`。批次级见证只有在原始证据哈希、逐批 raw/meta 哈希、完整记录数、全批值匹配、唯一候选日期和交易日时点均通过时才自动执行，且只开放精确登记的响应子树。其余批次级推广在完成对应证据审计和运行时范围建模前不自动应用。若来源值对应其他交易日，不得静默改写目录日或将该值归入当前交易日，应先按其真实来源日期建立可审计的记录日期索引。

这个规则只证明同一记录或经审计批次字段的观测日期，不证明字段具有相同业务周期、有效日期、刷新策略或语义。财报报告期、事件日、预约披露日等字段仍须使用字段自身的有效日期证据。日期继承在报告中单独标为推断日期，不得描述成来源为每个字段单独返回了日期。现行锚点及解析门槛见 [`temporal_policy.json`](temporal_policy.json)；现有 Ulist239 `f297` 日期字段和 `f124` 行时间戳证据见 [`20261114_ulist239_f297_empirical_semantics_evidence.md`](adjudications/20261114_ulist239_f297_empirical_semantics_evidence.md) 与 [`20261105_ulist_f124_timestamp_correction.md`](adjudications/20261105_ulist_f124_timestamp_correction.md)。

## 官方来源网站的标签与数值核验

先按 `source_lineage.json` 确认字段所属的实际数据提供方，再访问该提供方的官方接口/协议文档、字段字典和官网股票查询页面。比较前按字段时间语义对齐：日快照匹配来源日期和交易阶段，财报值匹配报告期及披露版本，已完成历史事件匹配同一事件身份/状态/日期/数量，不要求事件日期等于采集日。每日采集与碰撞完整审阅后执行此项核验；样本、留证和访问规则见 [`PUBLIC_WEB_VERIFICATION.md`](PUBLIC_WEB_VERIFICATION.md)。

- 产品页面是外部佐证，不自动等同于数据提供方契约。只有上游正式接口/协议定义及项目适配器映射能精确解释来源路径时，才走“单源上游契约核验”；不能把网页展示名冒充为原始字段路径定义。
- 页面值吻合可以支持已有碰撞候选或公式假设，但不会提高碰撞等级、增加独立来源数或单独创建 `mappings`。来源谱系未知时，网页数据也不作为独立来源锚。
- `candidate_triage.approximate_matches` 仅用于独立研究线索排序；其宽容差近似命中不属于 L1/L1-U，也不会生成正式 `candidate_id` 或审阅台账项。只有另行满足现有碰撞、契约、公式或下方官方页面观测路径，并有可核对的单位、显示精度、日期及反例记录，才可进入注册表流程。
- 如果提供方官网无法提供历史值或字段标签，再用新浪、同花顺等第三方页面作次级佐证；若它们本身就是注册表登记来源，则按对应来源逐路径核验。需要记录回退原因，不能把第三方显示口径冒充该字段提供方的官方定义。
- 若来源谱系仍未确认，不得仅根据客户端仓库、SDK 名称或登录域名猜测实际数据提供方；将提供方身份缺口记为待核，并继续核实来源映射。
- 每条证据要保存精确 HTTPS 链接、访问时间、页面标签和值、单位、有效日期/报告期、股票代码、原始来源日期、阶段、换算依据和不匹配样本。搜索摘要、论坛转载或脱离字段路径、报告期和替代解释核对的单条吻合只能作为线索；有效样本数量按证据能区分的候选判断，不另设通用股票数/日期数下限。
- 日期比较按字段时间域处理：历史事件须核对同股、事件类型/状态、事件日期、数值/数量和单位，并确认其在原始样本截止时已发生或公开、未被更正/撤销；“最近/下一项”等选择语义还须匹配当时的选择范围。当前网页可佐证稳定事件的语义，但不能单独证明历史采集时的可用状态。
- 若网页证据仍未解决项目 raw 路径到展示指标的映射，候选保持 `needs_external_evidence`，在候选审阅记录中引用网页核验备忘录和相关链接。若没有可用于跨源定案的候选，但满足下方“官方页面精确观测裁决”的逐值门槛，可只登记来源内语义；否则继续保留未决状态。
- 公开网页研究备忘录只记录证据，不等于候选审阅或注册表裁决。对用于跨源映射且已有 `candidate_id` 的研究对象，仍须通过候选审阅流程记录正式处置并引用碰撞报告、研究备忘录和相关网页；来源内语义按下方单独路径裁决。已验证字段的补充佐证不要求重写注册表，也不自动创建映射。

## 官方页面精确观测裁决（不等同上游接口契约）

当官方产品页直接显示某个有标签的指标，而项目保留的原始响应没有字段说明时，可用页面的同日逐值对照登记**该来源内部**的字段含义。此路径记录实际观测，不声称页面是 API 契约，也不确认分类算法代表真实投资者身份。

- 必须逐字段核实精确 `(source, 完整 code path)`；页面须属于已确认的实际提供方，记录至少两个不同股票代码、同一个数据日的原始字段值、页面标签、显示值和页面标注单位/精度（页面未标注时如实留空）。应用器同时核验 `source_lineage.json` 中的提供方身份及代码维护的官方主机名白名单；Eastmoney 仅允许精确主机 `data.eastmoney.com` 和 `quote.eastmoney.com`。普通数值观测应在页面显示精度的半个最小刻度内；整数分数组件使用显式变换精确核验。原始值单位与页面单位不同时，观测必须显式填写 `raw_to_display_factor`，按 `raw_value × raw_to_display_factor` 换算后再与页面值比较；该因子也会写入结构化证据和注册表审计记录。字段 `unit` 记录已证实的原始字段单位，`display_unit` 记录页面实际显示单位。
- 页面观测支持完整注册字段路径，不限于 `fNN`。Push2EX 观测必须同时指定 `raw_collection`；该值须对应 [`scripts/capture_catalog.py`](../../scripts/capture_catalog.py) 中登记的 Push2EX 输出路径，并由应用器在对应归档池内按股票代码唯一定位原始记录。若裁决目标是上游键而 raw 仅保留规范采集键，可额外填写 `capture_field_code`；该别名必须与 catalog 中该 Push2EX 单元精确登记的 `field_aliases` 及对应 `raw_collection` 完全一致，不能临时指定。`data_date` 对应归档目录；页面指标自身日期不同，可用可选的 `page_data_date` 单独保存并在理由中解释日期关系。数值观测保留页面显示精度比较；文本观测仅接受精确文本或 `hhmmss` 变换。无量纲的精确文本字段可以留空单位，时间编码仍应登记其原始格式单位。`hhmmss` 只将 1–6 位数字左补零并格式化成 `HH:MM:SS`，同时校验时分秒范围，不提供舍入容差。对于页面显示为整数 `X/Y`、原始字段各自对应单个分量的情形，可用 `fraction_numerator` 或 `fraction_denominator`；应用器会要求页面文本严格符合整数对格式，并要求对应分量与归档值精确相等。页面未显示单位时，`display_unit` 留空；决定中的 `unit` 仅记录经证据支持的字段单位。
- 原始值为 `"-"` 时，只有同日官方页面明确显示零，才能在该观测中按零比较。原始采集值仍保留 `"-"`，不得据此把解析器的缺失值通用转成零。
- 若语义依赖公式，附带保留期原始文件列表并重算；至少 10 个数值样本、3 个数据日、3 只股票，且数值样本和明确标注的缺失值哨兵样本均无反例。每个目标字段可登记一条公式；同一决策文件可用 `formula_validations` 数组验证多个目标，目标码不得重复且各自必须对应唯一决定。旧版单项 `formula_validation` 继续兼容。公式只佐证字段语义，不代替页面标签到原始路径的逐值对应。
- 默认只允许填写空白或占位元数据。目标已有完整定义、但来源状态仍为 `unverified` / `candidate` 时，可显式设 `verification_mode: "confirm_existing"`；此模式要求 `canonical`、`meaning`、`unit` 与先前快照完全相同，且没有属性冲突，只确认状态并记录观测，不改写元数据。对于仍是 `unverified`、`status_resolution: registry_status_only_single_source`、无属性冲突且先前三项元数据完整的单源字段，如官方逐值证据证明原有合并或错义元数据不正确，可显式使用 `verification_mode: "correct_existing_unverified"`；必须保留精确的旧元数据快照并提供完整的新定义。此窄模式不接受已验证、候选、聚合状态冲突或任何属性冲突字段。其他 `conflict` 仍仅可在状态冲突确为 registry 聚合范围导致、含义与单位无冲突、`attribute_conflicts` 为空或仅含合法的 canonical 冲突，并完整保存原快照时处理。Eastmoney 研报作者字段有单独的窄范围记录裁决模式，见下文。
- 决策使用 [`public_web_observation_template.json`](adjudications/public_web_observation_template.json)，顶层为 `evidence_basis: "public_web_observation"`。证据备忘录须逐行保存决策中每条观测的规范化 `[observation]` JSON 记录；工具核验原始样本、日期、值、舍入刻度、提供方主机、决定快照和证据路径，parity 再逐项比较裁决快照与原决定。网页内容由复核人先实际访问核实。定案记录标记 `verified_by_public_web_observation`，不新增 `mappings`，也不把网页计为独立来源。

先预览，再检查每只股票、页面标签和显示刻度后显式应用：

```powershell
.\scripts\run_with_system_python.ps1 scripts\apply_collision_adjudications.py --decisions docs\field_verification\adjudications\public_web\YYYYMMDD_decisions.json
.\scripts\run_with_system_python.ps1 scripts\apply_collision_adjudications.py --decisions docs\field_verification\adjudications\public_web\YYYYMMDD_decisions.json --apply
```

跨源候选审阅仍使用现有候选审阅台账和 adjudication 文件保存证据引用；官方页面精确观测使用上方已实现并纳入 parity 的 `public_web_observation` 专用路径。研究、候选人工处置、注册表应用是不同步骤；只有达到相应路径的完整门槛且字段状态/元数据/映射确需变化时才应用。应用工具不会打开网页核验内容，执行者必须先实际访问链接、比较样本并保存书面结果。

### Eastmoney 研报记录字段的记录级冲突裁决

`resolve_report_record_conflict` 仅用于 `reports::author`、`reports::researcher`、`reports::lastEmRatingName` 与 `reports::emRatingCode`。每个目标至少核对三只不同股票，所有观测使用同一个保留期采集日；每条网页记录都要通过 `infoCode`、标题和发布日期与 `raw_reports.json` 中唯一记录绑定。`author` 逐项比较页面作者链接的 ID/姓名与原始 `ID.姓名` 数组，并核对 `authorID`；`researcher` 比较页面作者顺序与原始逗号分隔姓名串。`lastEmRatingName` 只允许用“评级变动”为“维持”的记录：原始 `ratingChange` 必须为已验证的 `3`，网页当前“东财评级”须与原始 `emRatingName`、`lastEmRatingName` 全部相等。`emRatingCode` 的代码本身不在官网列表页显示：按同一记录核对网页“东财评级”与原始 `emRatingName`，并检查该采集日完整归档中每个已观测代码是否只对应一个名称；这只能支持已观察到的分类代码含义，不是完整代码表。此模式不覆盖未观察代码，不将网页观察升级为 API 契约，不建立字段映射，单位保持空值。其他 `reports` 字段不得使用此模式。

`reports::sRatingCode` 使用独立裁决模式 `verify_report_source_rating_code`，只接受当前为 `unverified`、无元数据冲突的字段。每个裁决至少绑定三只不同股票的研报详情页，详情 URL 必须包含记录 `infoCode`；页面标题、发布日期和原始归档行也须一致。网页正文中的原始评级文字与同记录 `sRatingName` 至少两条精确匹配；允许登记特定近似命中（当前只支持 `买入` 对 `买入(Buy)`），但近似项单独计数且不得充作精确命中。完整同日归档须满足每个 `orgSName + sRatingCode` 只对应一种 `sRatingName`，并显示相同代码跨机构有多种名称。结论只确认“机构原始评级类别代码”这一字段角色，不发布代码表、不建立跨源映射，单位为空。作者/研究员模板见 [`public_web_report_record_template.json`](adjudications/public_web_report_record_template.json)，前次评级模板见 [`public_web_report_last_rating_template.json`](adjudications/public_web_report_last_rating_template.json)，东财评级码模板见 [`public_web_report_em_rating_code_template.json`](adjudications/public_web_report_em_rating_code_template.json)，机构原始评级码模板见 [`public_web_report_s_rating_code_template.json`](adjudications/public_web_report_s_rating_code_template.json)，逐条证据和记录识别要求见 [`PUBLIC_WEB_VERIFICATION.md`](PUBLIC_WEB_VERIFICATION.md)。

## 源内语义与跨源映射分开裁决

高命中率但存在少量反例时，不要把整个字段对压成“全部定案”或“全部不定案”两种结论。分别判断并记录：

- **来源内语义**：官方字段契约与项目解析器的精确路径映射，可直接确认该来源字段；对契约标签冲突或需要财报实证的字段，官方报告列项、全部可比采集样本、单位/报告期/主体口径及可区分的替代解释形成闭环后，按 `empirical_source_semantics` 定案（历史注册表 E3 标记仅作兼容）。重复日期、跨源独立性或第二个报告期只有在识别时序语义或排除仍可行的替代假设时才需要。分类体系、层级或口径未证实的部分仍须明确保留未知。使用 `source_contract` 或 `empirical_source_semantics` 决策入口登记，不创建跨源映射。
- **跨源关系**：只有双方语义、单位、来源日期和精度对齐后，才能登记逐值同义映射。少数反例若超出已证实的舍入/精度边界，应保留或拒绝这条映射；它本身不自动推翻字段来源内较宽的语义结论。
- **近似证据**：近似命中率只用于定位线索，不能代替字段定义或直接生成映射。必须逐项核对反例、单位、展示精度和有效日期；不得为了达到命中率而放宽整数或精确匹配阈值。

因此，注册表可先确认来源内语义，同时把跨源等价关系留在待补证状态；只有关系本身得到证实时，才写入 `mappings`。

## 公式/恒等关系实证定案（没有同字段锚时）

没有已验证的同义字段作为锚，并不意味着目标字段永远无法确认。若一个未确认字段能由已有已验证字段和独立来源数据通过公开定义的公式复算，可使用 `derived_relation` 路径确认目标字段本身。它与跨源碰撞、上游契约各自解决不同问题：碰撞确认两个字段是否同义；上游契约解释一个来源路径；公式证据验证目标值是否符合一个可复现关系。

- 每个输入必须是注册表中状态为 `verified`、元数据完整且无属性冲突的精确 `(source, 完整 code path)`；声明单位必须与注册表逐字一致。目标来源族必须已在 `source_lineage.json` 确认为独立，且不能与任何输入的来源族相同。
- 决策需提供目标当前的 `status`、`status_resolution` 和完整元数据快照，以及新的规范名、含义、单位和解释。只接受 `unverified` / `candidate`；已定义元数据不会被静默覆盖；`conflict`、`disproved` 和已验证字段须走其他处置路径。
- 公式只允许变量、数字常量、括号、`+`、`-`、`*`、`/` 和一元正负号；程序用 Decimal 逐行复算 CSV，不执行任意代码。单位量纲无法由程序通用推断，复核人必须在公式中写明换算常数，并用权威引用证明输入单位、输出单位与换算关系。
- CSV 必须保存在 `docs/field_verification/derived_evidence/`，不超过 10 MB / 50,000 行。每行需有股票代码、目标值、目标日期和各输入值/日期；日期列可以共用，目标与所有输入日期必须完全相同。`trading_day` 按项目交易日历校验，`report_period` 要求至少两个不同报告期，其他日期域按自然日处理。公式样本不得晚于复核日。
- 最低覆盖为 10 行、5 行非全零信息样本、3 只股票；行情/自然日样本至少 3 个不同日期，财报样本至少 2 个报告期。至少 95% 的信息样本须在容差内；相对容差不得高于 1%，绝对容差不得高于信息样本典型值的 1%，避免用过宽绝对误差掩盖不匹配。阈值只判断数值关系，不替代对字段含义和来源独立性的人工判断。
- `references` 必须包含带固定版本/日期、定位和具体主张的 HTTPS `formula_definition`，并至少包含 `target_source_path` 或 `official_data`。工具不联网打开链接；复核人需先实际核对引用内容。数据日相同不保证盘中时点相同：若字段可能盘中变化，只有能确认相同阶段/时点时才能使用；否则限制为收盘或同一报告期样本。
- 公式证据只确认目标路径的定义，不意味着它与输入字段含义相同，因此不会创建 `mappings`。应用后记录 `status_resolution: verified_by_derived_relation`、输入身份、公式、引用、样本覆盖和误差摘要；目标在来源质量和谱系规则允许时可成为后续碰撞锚。字段状态变化只影响破解队列，不会停止采集。

例如，若总市值单位为“亿元”、股价为“元”、目标总股本单位为“万股”，关系可写为 `market_value * 10000 / price`。这只有在目标总股本、总市值和股价来自足够独立的来源、使用同一有效日期/阶段且不存在循环复用时，才是有效交叉验证。**股价加流通股本不能单独推出总股本**；还需要总市值、总股本比例等额外独立信息。公式结果与目标数值吻合，只证明关系和观测值相容；上游路径、单位和来源独立性仍须由引用与样本证据支持。

复制 [`derived_relation_template.json`](adjudications/derived_relation_template.json) 填写决定，并将 CSV 样本放在 `derived_evidence/` 下。先预览，再检查输出和引用：

```powershell
.\scripts\run_with_system_python.ps1 scripts\apply_collision_adjudications.py --decisions docs\field_verification\adjudications\YYYYMMDD_derived_relation.json
```

检查无误后显式应用：

```powershell
.\scripts\run_with_system_python.ps1 scripts\apply_collision_adjudications.py --decisions docs\field_verification\adjudications\YYYYMMDD_derived_relation.json --apply
```

顶层使用 `evidence_basis: "derived_relation"`，不填写碰撞报告，也不能与其他证据路径混在一个决策文件中。每日采集与碰撞不会自动访问网络或运行这些公式；它们读取人工核验后留档的定义和 CSV，避免将临时网页、未核验语义或重复请求自动升级为主字典结论。

## 准备决策文件

对于跨源碰撞决定，复制 `docs/field_verification/adjudications/template.json` 到同目录的新文件。填写碰撞报告路径、复核人、复核日期和决定。报告路径相对于 `docs/field_verification/`；`target` / `anchor` 的 `code` 使用注册表中的完整路径。单源上游契约核验使用上节的独立模板和证据路径。

`verify` / `enrich_metadata` 必须填写稳定的 `canonical`、明确的 `meaning` 和复核理由；`unit` 可为空，但不能猜测。`enrich_metadata` 还必须填写定案前的 `previous` 快照。`link_verified` 不需要新的字段定义，但理由必须解释数值比例、单位换算以及为什么已有语义确实等价。只有确认目标与锚字段语义等价后才提交决定。无法证明等价时，不提交定案；目标字段保持原状态。单个碰撞对不等价不代表目标字段本身已被证伪。

## 排除非字段标记与清单残留路径

若注册表的 `code path` 是 `float`、`int`、`YYYYMMDD` 等类型/日期格式记号，或是文档中把多个字段用斜杠连写后误录为一个完整路径，不能仅凭词面判断它不是字段。类型/格式记号须确认只出现在类型/格式位置；合并清单须确认每个分项分别对应独立字段，且完整合并字符串不是来源响应键。两类情况都要检查对应来源文档、当前解析器和测试；使用历史样本时，先按保留边界筛选并校验目录名与 `meta.data_date`，再扫描 raw 对象键。结构审计只证明路径形状，不推断来源实际日期或字段值含义；数值核验仍须按来源日期规则筛选。重复采集按实际来源数据日去重，保留起点前样本不得读取。

若候选路径可能是响应值而非字段键，须在同一保留期边界内扫描完整响应树中的对象键和值，并记录值出现的精确父键路径、逐批 raw/meta 哈希和来源成功状态；同时追踪采集器是否直接保留适配器记录，确认该字符串没有在项目转换中成为字段键。只有证据证明它仅作为其他字段的标量值（如枚举值、证券/公告代码），且在合格响应中从未作为对象键出现，才可将该精确 `(source, code path)` 标为 `disproved`、`status_resolution: not_field_schema_token`。这只排除该字符串作为独立字段路径，不推断承载它的父字段语义；没有保留期内证据的相似路径继续待核。

若候选码来自采集器自写的 `__source_meta__` 登记/待核列表，该处的字符串只是项目元数据，不能算作上游响应字段值。须追踪常量定义和写入位置，对保留期内成功且相关端点完整的样本递归扫描整个 raw（包括项目元数据）及其键和值，记录精确命中路径、raw/meta 哈希、目录与 `meta.data_date` 一致性、来源成功状态和端点错误标记。只有 token 从未作为响应对象键出现，且所有值命中都仅位于已定位的项目元数据列表时，才可将该精确身份标为 `disproved`、`status_resolution: not_field_schema_token`。这只否定其作为该来源响应路径，不否定文档中的项目映射名、其他来源路径或字段语义；不得据此新增或撤销别名/跨源映射。

满足上述条件后，留存逐来源的审计记录，仅将对应精确身份标为 `disproved`、`status_resolution: not_field_schema_token`，并说明它是格式/类型标记或文档清单残留而非数据路径；合并清单中的分项仍按各自完整路径管理。不创建字段映射，不把同名 token 批量套到其他来源。若该身份属于只读历史 parity 基线，仍须保留其逐源记录和原状态快照以维持基线对照，只从未知字段队列移除；parity 要求该基线路径有可复核的裁决、证据文件和原状态快照。若修正来源范围后该精确身份已不属于历史基线，但仍保留在 registry 作为误归属审计记录，parity 同样要求完整裁决、证据文件和原状态快照，并将其从字段配对统计中排除。若该字符串确实是接口响应键，则继续按普通来源字段核验。

## 排除采集器输出容器路径

注册表路径若对应 CAPTURE_UNIT_CATALOG.output_paths 中的列表/对象输出容器，不应作为上游业务字段破解。先逐条追踪目录项、调用的采集器函数和适配器返回结构，再核对字段完整性审计是否只从容器内记录提取字段键。未纳入该目录的独立采集器也可按同一标准处理，但必须同时具备：采集器中的精确赋值/序列化路径、完整性审计对容器内记录的递归提取，以及保留期内经来源成功状态筛选的 raw/meta 路径清单。可用保留期归档验证容器形状，但须先核对目录名与 meta.data_date；缺少来源 as_of_date 时，归档只支持结构判断，不作数值碰撞或来源日期推断。空列表不证明接口失败或字段无效。

留存精确 (source, code path)、代码与结构审计证据、原状态快照，并将其标为 disproved、status_resolution: collector_output_container。这与类型/格式 token (not_field_schema_token) 和曾经存在但已退役的字段路径 (retired_legacy_path) 分开记录；不得把容器下的记录字段一并排除。直接采集器的例外不允许凭变量名或单份样本排除字段；仍须提供可复核的路径清单和原始样本哈希，并按来源成功元数据排除不合格批次。

## 退出当前解析器中的历史来源路径

当注册表仍列出一个旧来源路径，但当前解析器和测试均不再输出该路径时，先按完整 `(source, code path)` 检查它是否只是同一来源中已由新路径承接的历史键。普通同列别名必须有旧协议/说明明确旧键指向的来源列、当前解析器把同一列映射到新键、测试覆盖当前映射，并检查保留期内按来源实际数据日去重后的样本未出现旧键；不得把目录自然日当成来源日期，也不得读取保留起点之前的 raw、ZHB 包或解析缓存。

若旧身份是未限定的叶名，且当前采集把它拆到两个或更多不同端点/容器路径，不能任意挑一个作为唯一替代。应逐批扫描完整响应树，证明所有精确路径和旧裸路径的缺席/歧义；沿采集器分别追踪每条完整路径，并列明其接口身份。满足后可将旧裸身份标为 `disproved`、`status_resolution: retired_legacy_path`，在含义中说明它是已退役的歧义身份并列出拆分后的路径；每个新完整路径分别登记、独立定案或保留待核。旧身份只保留历史 parity，不创建别名或跨源映射；不得把其中一个新路径的释义转移给其他路径。

确认普通旧路径与当前路径为同源同列别名，或确认旧身份是上述无法唯一归属的裸叶名后，留存带日期的路径审计记录，仅将旧身份标为 `disproved`、`status_resolution: retired_legacy_path`。普通别名在 `canonical` 和 `meaning` 中指向唯一承接路径；歧义裸叶名不指定单一 canonical，必须在 `meaning` 和证据中逐一列出拆分后的完整路径。保留原 `reference_evidence` 与旧状态快照；不改新路径状态，不新增跨源 `mappings`，也不修改只读历史档案。无法证明旧身份已退出或无法列清全部新路径时，继续保持待核，不以字段名相似为依据退役。

此操作表示“该精确代码路径不再由当前解析器生产”，不表示当前承接路径的语义被证伪。手工更新 `source_fields` 后，重建聚合视图和字典，运行 parity、同步校验及相应回归。

对基线外的历史无前缀叶名，还须核对实际序列化位置，证明它只作为某个完整对象路径的叶字段输出，且没有同名独立顶层路径；满足后可按 `retired_legacy_path` 退役旧的未限定身份，并链接当前完整路径。parity 只排除带有退役决定、证据文件和原状态快照的基线外旧路径；原本属于基线的真实历史路径仍计入历史 parity。

## 区分项目派生值与混合来源回退

采集归档中的字段可能由项目计算，也可能由复合 accessor 的回退值填充。它们是真实 JSON 值，但不一定是登记来源的原始字段；不得把包装层字段名直接当作上游响应键。字段身份始终按完整 `(source, code path)` 处理：`quote_full.change_pct` 的证据不能直接定案或退役裸 `change_pct`，反之亦然。

- **项目派生采集值与诊断元数据**：沿采集入口追到确切上游响应键、规范化函数及公式；检查公式没有跨来源回退，并用同一原始记录复算全部可用的保留期样本。采集器在返回对象根层自行生成的错误/状态诊断标量也属于项目输出：只有精确代码证明它由本地异常或状态构造、不是从上游响应对象透传，且完整性审计不会把它提取为来源字段时，才可按 `disproved`、`status_resolution: project_derived_capture_output` 排除。不得仅凭 `*_error` 等命名判为诊断字段。对这两类项目输出，均须在 `meaning` 中明确写出公式或诊断生成方式；此处的 `disproved` 只表示“不是提供方原始字段”，不表示输出值错误或采集器行为错误。不得据此新增跨源映射；输出日期或来源实际数据日不完整时，结构审计只作路径归属核验，不作为行情碰撞证据。
- **混合来源回退透传**：证明历史输出属于哪条复合 accessor、该来源原始响应缺失/不含该键、同记录值实际来自哪个来源路径，并核查当前来源专属采集器是否仍会输出。相同数值只用于识别回退血缘；若来源实际日期不同或缺失，不得据此宣布字段等价或用作碰撞样本。将错误归属的精确身份记为 `disproved`、`status_resolution: mixed_source_capture_passthrough`，保留原状态快照和证据；不创建 `mappings`，也不修改实际提供值的来源字段。
- 两种处置均须提供日期化审计记录、结构化逐样本证据、当前调用链/适配器实现及原状态快照；若路径生产方式曾变化，明确记录各时期的血缘，不能把当前生成方式倒推到历史样本。`registry_parity.py` 对基线内外路径都要求这些证据。保留历史原始归档，不回写或重解释原始采集文件。它们与 `retired_legacy_path` 不同：前者说明输出如何产生，不能伪造同源新键承接关系。

## 撤回错误的活动映射

`mappings` 表示当前仍成立的字段关系，不是只读历史清单。若后续证据证明某条已登记关系源于错误请求参数、字段路径混淆或不合格样本，应按完整 `(source, code path)` 核查，并只删除被证伪的精确映射；不要因此改写两端字段各自有效的来源语义或批量影响同短码路径。

更正记录需保留被撤映射的原始端点、relation、原引用证据、撤回理由、接口/样本边界和复核日期。当前没有自动撤回映射的裁决动作：在证据记录完成后，从 `field_registry.json.mappings` 和 [`docs/verify/cross_source_align.md`](../verify/cross_source_align.md) 的活动表中移除该精确关系，避免 `extract_registry.py` 再次导入；将更正记录保留在表头说明和当前索引中。随后重生成投影视图，并运行 registry parity、同步校验及受影响的碰撞回归。历史报告保留原样；后续报告不得继续把已撤关系当作活动映射。

若复核没有可用的非空可比样本，且当前证据只能说明关系尚未证实或证伪，则必须区分“未决”与“活动映射”：不据此把字段判为不等价或修改两端字段状态，但也不得让仅有旧数值碰撞依据的关系继续以已定案关系参与候选抑制。将精确关系和旧证据保留在日期化未决审计记录中，并从活动 registry 与对齐表移除；若 registry 双向存储，须同时移除两向。后续出现合格新候选时按现行跨源门槛复核，通过后才重新登记。

## 撤回不合格的定案证据

若复核发现既有定案依赖不满足日期、采集时段、来源身份、原始归档或可追溯性要求的证据，但尚无证据证明字段释义本身错误，应撤回该证据的定案资格，而不是将字段标为 `disproved` 或宣称语义被证伪。按精确 `(source, 完整 code path)` 建立日期化撤回记录，列明被撤回的裁决 ID、证据缺陷、原始数据日期与生成/采集时点，以及是否可能发生盘中值混入；保留旧裁决、报告和原始样本，不覆写历史文件。

字段当前状态恢复为被撤回裁决前最近一次可核验状态：恢复原 `status`、`status_resolution`、`canonical`、`meaning`、`unit` 和活动状态证据；若不能可靠恢复，则设为 `unverified / status_missing` 并清空未证实释义。活动 `reference_evidence` 中仅移除依赖不合格证据的项目，完整保留旧裁决于 `adjudications` 历史，并追加带撤回记录路径与摘要哈希的更正事件。不要复用 `historical_meaning_withdrawn_unresolved`，除非有数据反例或契约证据确实推翻了旧释义。此流程不自动删除映射；只在映射失去独立合格证据时单独核查其是否仍成立。

更新后重建注册表投影与生成字典视图，运行 registry parity、同步校验和受影响碰撞回归。历史报告保留原样；在当前轮次记录和 changelog 链接撤回文件，明确该语义仍未决。缺少合格证据时停止补采尝试，按对应来源的允许采集时段等待后续正式样本。

## 撤销错误的历史定义

当原始响应或跨日样本证明历史语义定义错误时，先区分“字段路径无效”和“路径真实、旧释义错误”。若精确 `(source, code)` 路径本身是清单残留、已退役别名或非字段输出，按对应的 `disproved` 处置记录替代路径与证据；若原始字段路径仍真实存在、但旧含义被推翻且新含义尚未确认，则将该路径设为 `unverified`、`status_resolution: historical_meaning_withdrawn_unresolved`，清空错误的规范语义和单位，保留旧 `reference_evidence` 并新增日期化纠错记录。该状态继续进入未知破解队列，不能因旧释义被推翻而把真实字段永久排除。若新含义已确认，则使用对应来源契约或来源内实证流程直接更新为 `verified`。三种处置均按完整来源路径进行；只撤销依赖错误旧释义的活动映射，不按短代码批量修改其他接口。更新后重建 `fields` 聚合视图和 `meta.source_field_stats`，生成字典视图并运行 registry parity、同步校验及相关回归。历史报告只保留为历史证据，并在当前索引中链接更正记录，不覆写原始样本或删除旧结论。

## 撤回错误的来源身份归属

当语义证据本身仍有效，但追踪发现它来自另一个运行别名、接口或完整字段路径时，撤回的是旧身份上的裁决效力，不是自动证伪该字段语义，也不是证明旧路径不存在。先按当前 `source_lineage.json`、采集元数据、适配器和 raw 路径确定证据实际所属的精确 `(source, 完整 code path)`；旧身份恢复到裁决前状态和 `status_resolution`，若原状态无法复原则保持 `unverified` 并记录具体归属缺口。保留旧裁决和证据作为历史，另建日期化更正记录，列出旧身份、新身份、来源链路、数据日期、被重用的样本及旧状态快照。若正确身份满足现行单源语义门槛，按对应正式流程定案；否则继续待核。只有被错误身份支持的活动 `mappings` 才移除；同一提供方的不同接口不自动建立映射。最后重建 registry 投影和生成视图、运行 parity 与同步校验，并按更正后的身份重跑受影响碰撞。

## 预览和应用

在仓库根目录运行：

```powershell
$decisions = 'docs\field_verification\adjudications\YYYYMMDD_review.json'
.\scripts\run_with_system_python.ps1 scripts\apply_collision_adjudications.py --decisions $decisions
```

预览会验证报告、完整字段身份、来源谱系和决定内容，不写文件。检查预览无误后，显式应用：

```powershell
$decisions = 'docs\field_verification\adjudications\YYYYMMDD_review.json'
.\scripts\run_with_system_python.ps1 scripts\apply_collision_adjudications.py --decisions $decisions --apply
```

应用会以事务式写入更新 `field_registry.json`、兼容聚合字段状态和 `meta.source_field_stats`，并重生成 `field_dict.md`、`unknown_fields.md`、`source_repository_map.md`、`field_metadata_gaps.md`、`field_aggregate_review.md`。验证记录会保留报告路径、样本日期、命中情况、复核人、决定理由、外部证据、变更前后值和唯一决定 ID。确认等价的字段对还会写入 `mappings`，供后续碰撞跳过已定案关系；使用现有关系值 `same_number_same_meaning`。兼容聚合视图仅在所有逐源记录对某元数据项均为相同非空值时才展示该项；数值代码相同但来源定义不同或任一来源缺少定义时，聚合语义留空，避免把某源的 `fNN` 含义误投射到另一源。

`field_matrix.md` 表达当前有效的字段/来源覆盖关系，是 registry 派生视图。普通状态或释义更新不改变覆盖；若裁决新增或撤回了仅由该裁决支持的矩阵投影，则须运行 `scripts/gen_field_matrix.py` 重建视图。应用后仍应运行 `registry_parity.py`、`verify_sync_check.py` 和对应测试。

### 东财行情中心历史合写标签

仅对 `东财-ulist239(np/get)` 中尚未验证、元数据为空且冲突仅由同一 fid 的合写标签与单独 fid 构成的字段，允许用官方契约核验。决策须附 `previous_attribute_conflicts` 精确快照；原冲突保存在裁决记录中。其他属性冲突或含义冲突仍需单独核实。

### 同源别名导致的历史状态冲突

少量历史字段可能因“本字段仍留有候选标记、同源注册表聚合已验证”而显示 `status_conflict`。只有当裁决显式提供 `same_source_alias`，并满足以下全部条件时，来源契约流程才允许收敛：别名身份与目标来源相同且路径不同；锚字段已验证、无属性冲突；裁决后的含义和单位与锚字段完全一致；证据文件位于 `docs/field_verification/` 内并存在；证据记录至少一个同日样本配对且差异数为零。决策会保存别名身份、证据路径与样本计数，不会创建跨源映射。

此例外仅针对上述候选/已验证同源别名形态。语义冲突、属性冲突、跨源别名、未验证锚字段、元数据不一致或缺失证据仍会被拒绝。常规 `verify_source_contract` 冲突限制保持不变。

### 短代码跨接口复用导致的聚合状态冲突

一个短代码可能在不同接口中分别代表不同字段。来源契约仅证明目标 `(source, code)` 时，可以按上面的第二类条件核验该精确路径；其余接口的状态仍保留在聚合视图中，除非各自取得独立证据并分别裁决。例：`东财-em_kline_f61::f59` 与实时行情接口中的 `f59` 属于不同字段命名空间，不得因聚合 `f59` 状态为 `conflict` 而阻止日 K `f59` 的来源内核验，也不得借此将其他接口 `f59` 一并标为已验证。

## GitHub 仓库确认状态

`source_lineage.json` 将本地项目证据状态 `repository_mapping_status` 与用户对话确认 `dialog_confirmation.status` 分开记录。用户确认某仓库是客户端、传输层或包装库，不会自动把它标成底层数据提供方，也不会改变独立来源族。来源映射页分别显示这两种状态；未确认条目保持 pending，取得候选仓库证据后再逐项与用户确认。
