# 每日采集与字段核验运行卡

本页规定日常执行顺序；不重复维护阈值、接口限速、报告审阅细则或裁决门槛。对应真源：采集器和来源策略见 [`scripts/README.md`](../../scripts/README.md)，碰撞日期/时效见 `scripts/collision_dates.py`、`scripts/temporal_policy.py` 与 [`temporal_policy.json`](temporal_policy.json)，报告审阅见 [`COLLISION_REPORT_REVIEW.md`](COLLISION_REPORT_REVIEW.md)，网页核验见 [`PUBLIC_WEB_VERIFICATION.md`](PUBLIC_WEB_VERIFICATION.md)，注册表写回见 [`ADJUDICATION_WORKFLOW.md`](ADJUDICATION_WORKFLOW.md)。

## 日常顺序

富耀和 `market_sources` 为复合来源。其查询日期和单个端点返回日期不能作为整个来源的日期；按 `capture_units` 的响应证据或已验证的逐行日期核验。富耀短线基准和龙虎榜分别使用各自的响应日期，缺少日期证据时不计入已确认覆盖。被拒绝的响应日期只记录在 `last_attempt`，不代表已有 raw 的数据日。

1. **确定数据日。** 默认 `data_date` 为最近已完成的 A 股交易日：交易日 15:00 起包含当天，15:00 前取上一个交易日；休市日取最近已完成的交易日。采集目录使用 `docs/field_verification/<data_date>/`，同一数据日复用目录。`capture_date/run_date` 表示运行自然日，逐源 `source_capture_date/source_capture_started_at` 表示实际采集时间，`as_of_date` 表示来源数据日期。日期化 ZHB 包以 `zhb_YYYYMMDD.zip` 文件名作为 ZHB 数据日；它可以不同于项目采集目录日期。保留起点由 [`scripts/capture_retention.py`](../../scripts/capture_retention.py) 的 `MIN_CAPTURE_DATE` 定义；遵守根目录 [`AGENTS.md`](../../AGENTS.md) 的禁止绕过规则，不得回补或读取保留起点之前的 raw、ZHB 压缩包或解析缓存。

2. **运行字段采集。**

       .\scripts\run_with_system_python.ps1 scripts\capture_field_probe.py

   新数据日若 `pool.json` 的动态层日期与目标数据日不一致，须加 `--refresh-pool` 按目标日期刷新；刷新失败会停止采集，不以其他日期的动态名单冒充。首次采集将股票池、日期与摘要哈希冻结到该日 `meta.json`，同日补采自动复用，避免样本池漂移。需要龙虎榜/人气榜等市场上下文时加 `--include-context`，也可用 `--only exchange` 或 `--only em_hot` 单独选择。此命令只采集字段样本，不运行五大报告，也不启动碰撞。采集的日期参数、同日重跑行为和来源清单见 `scripts/README.md`。

   复合来源 `market_sources`、`fuyao` 与 `push2ex` 可用 `--only-unit '<unit-id,unit-id>'` 精确补采子接口；成功且质量未退化时只更新所选 raw 路径并保留同源其他路径，失败/空结果或质量退化时保留旧 raw 并记录本次证据，不支持与 `--overwrite` 同用。Fuyao 财务报表按 income/balance/cashflow API 分开，涨停/跌停/炸板池也分别记录；财务指标与 H1 摘要因共用同一接口而合并为一个单元。Push2EX 涨停、跌停、炸板和昨日涨停池按端点分别记录。例：`--date 20261113 --only-unit 'fuyao.income_statements,fuyao.limit_up_pool'` 或 `--date 20261116 --only push2ex --only-unit push2ex.yesterday_limit_pool`。2026-11-27 官方页面逐值核验确认当日归档的 `y_first_seal`/`y_limit_count` 显示的是 2026-11-26 的“昨日封板时间”/“昨日连板数”；仅适用于该接口单元的这两个字段和已审计批次，不把混合响应中的行情字段整体改记为 11-26，也不生成通用 `source_as_of_date`。其他批次仍须按各自证据核日期。

   **完整默认采集还会执行 AxData 与 efinance 的全接口参考采样。** AxData 固定交叉表中的 257 个接口逐项记录；适用于 A 股股票池的逐股接口覆盖当前完整 20 只股票，动态参数接口从这些股票的上游结果取样并去重，市场级接口按市场范围采样，非 A 股类别标为不适用，WebSocket 流标为不支持。若适配器实际下载全市场列表后再按代码筛选，应将股票池代码合并到一次批量筛选中；`stock_basic_info_exchange` 即按 20 只代码发起一次接口请求，避免重复下载三所名录。efinance 固定版本的 18 条东财路线逐条直采；逐股路线覆盖 20 只股票，批量/市场路线按接口自身范围采集并记录命中股票数。所有请求按各自源经项目限流器串行执行；参考采样器按 Eastmoney 接口范围记录失败，不把一个端点的本地冷却扩大成全 Eastmoney 源熔断；真实 HTTP 403/429 和共享风险组冷却仍由 `sc_network` 按端点/风险组执行。下次独立运行会重新核对持久冷却状态，已过期的本地 `provider_cooldown` 不会把来源永久停到数据日结束。请求结果写入 `reference_repository_capture.jsonl.gz`，接口状态写入 `reference_repository_capture_summary.json`。这会显著延长完整采集时间；不在 `--only`、`--only-unit` 或 `--dry-run` 下运行。未跟踪的新参考响应原包默认只保存在本机，摘要仍可入库；若裁决需要发布对应原包，按[证据存储清单](../EVIDENCE_STORAGE.md)核验并单独批准。它只用于接口和字段研究，不进入正式碰撞，也不据此确认来源日期、字段语义或停采关系。既有 Levistock 验证按原规则执行。

   定向续采 efinance 路线可使用固定仓库函数名或 `daily_sample` 名称；`market_realtime_quotes_page_N` 事件名会续采其父路线并复用已成功的分页。汇总中的 `provider_cooldown` 表示请求前被本地冷却拦截，不等同于 HTTP 403/429；单路线碰到冷却时记录缺口，待冷却到期后再按需续采，不立即循环重试。

3. **核对采集归档。** 检查 `docs/field_verification/<data_date>/meta.json` 中的 `data_date`、运行时间、市场阶段、逐源采集时间、`as_of_date`、ZHB 日期、来源状态、失败/deferred 和 raw 覆盖。目录名与 `meta.data_date` 不一致的行情快照会被碰撞器拒绝。盘前采集上一交易日时，来源日期早于采集自然日仍可能是已收盘样本；以来源级资格和报告诊断为准。

   `etf` 是复合来源：`raw_etf.json` 中 `etf_sh[].date` 是上交所按日归档日期，当前采集器的 `etf_sz[].date` 是深交所“当前规模”列的统计日期；两者可不同，碰撞和覆盖按每条记录的 `date` 归日，不用目录名或单个来源级日期替代。2026-11-20 日期修正前的 SZ 行取页面 `metadata.subname`，缺少列头日期依据，不能作为 `shares_10k` 的来源日期；只有带 `__source_meta__.date_basis=szse_current_scale_column_header` 的 SZ 行才进入日期碰撞，详情见[裁决](adjudications/20261120_szse_etf_scale_data_date.md)。

   **补采前先按时段判断可获得的数据日，并保持与盘后样本同口径。** 对日频行情，交易日盘前补采预期只能获得前一个已完成交易日；盘后补采预期获得补采日的收盘数据；非交易日补采预期获得前一个已完成交易日。盘中行情可能仍在变化，收盘碰撞任务不得在盘中向行情源发起补采、健康探测、接口试探或重试；只用离线证据，确实缺样本时等到盘后再按原 `data_date` 补采。不得把盘中值与盘后样本混算。只有用户明确另行授权独立盘中诊断时，才可发送盘中请求；须保留逐源精确时刻并隔离保存，不覆盖盘后样本，也不得进入日频收盘碰撞输入。碰撞器以逐源实际采集时刻判定交易时段；即使响应标注的是更早的 `as_of_date`，盘中获取的行情仍从收盘碰撞输入排除。AxData 主动验证和 Levistock 每日候选探测都必须按实际请求时钟复核，只有交易日收盘后才能联网；`meta.market_phase` 表示数据快照阶段，不能替代实际采集时段作为请求许可。以上是补采的日期/口径预期，不是来源成功或日期确认：每个来源仍须核对逐源采集时间、`as_of_date`、原始日期字段及状态；不符合预期的样本标为旧值、未确认或待查，不得按运行日/目标目录日改写。休市日按最近已完成交易日归档，不新建自然日数据目录。不得用全局 `run_datetime` 推断未更新来源的精确采集时点。

   **历史破解/碰撞任务的采集授权。** 用户将任务限定为分析现有采集历史、ZHB 归档或本地碰撞材料时，默认只读这些已留存材料；缺口本身不授权全量采集。若当前任务明确允许针对破解发现的缺口补采，只可在盘前或盘后按原 `data_date` 对缺失来源单源补采，并遵守上文逐源日期、请求次数、失败保护和备份规则；盘中不得随意启动补采、健康检查、行情接口试探或缓存刷新。只有用户另行明确授权独立盘中诊断时，才可发出盘中请求，并按上文隔离保存，不覆盖或混入盘后样本。没有当前请求或仍有效的明确授权时，不启动采集器、健康检查、行情接口试探或缓存刷新；可继续查阅静态官方定义、历史公告和已归档网页证据。无法在合格归档中验证时，记录缺口并等待合适的盘前/盘后补采授权。

   新浪行情批次的来源日期从每条证券记录的 `[30]` 日期推得，腾讯行情批次从 `[30]` 时间戳推得；只有全部记录解析合法且批次日期唯一时才生成来源级 `as_of_date`。Fuyao `auction_final` 另有一项受限历史规则：仅当逐批 `raw_fuyao.json`、`raw_sina.json`、`meta.json` 哈希均与审计清单一致，且完整 20 股开盘价锚及全批唯一日期检查通过时，才为精确的 `auction_final` 子树继承观测日期；其他子接口、未来批次和财报/事件日期不适用。证据见[新浪日期锚审计](research/20261122_sina_batch_date_anchor_audit.md)、[腾讯日期锚审计](research/20261122_tencent_batch_date_anchor_audit.md)和[Fuyao 竞价日期审计](research/20261123_fuyao_auction_batch_date_witness.md)。

   同一数据日重跑默认跳过完整来源，只补采缺失或不完整来源并保留既有成功样本。`--only <source>` 会重新请求指定来源；若本次结果被判为失败且质量低于已有快照，保留旧 raw 并在 `meta.json` 记录失败尝试。`--overwrite` 强制重新请求所选来源，不等于无条件替换旧证据。失败、不完整、空结果、明确错日，或会丢失已证实目标日时，保留旧 raw 和来源元数据，将本次尝试记在 `last_attempt`；盘中批次收盘后刷新使用同一保护。重采前仍应备份该来源 raw 和 `meta.json`。旧 `meta.json` 缺少逐源时间时，按 `legacy_global_metadata` 处理，不推断精确请求时刻。需要检查历史来源日期对应关系时运行：

       .\scripts\run_with_system_python.ps1 scripts\audit_source_date_mapping.py

   复合接口子单元的覆盖和长期变化证据记在 `meta.json.capture_units`，包括路径/结构和值指纹、响应日期候选、采集器调用时间、逻辑适配器调用数和状态；指纹不复制原始值。此层不观测缓存命中、合并或底层重试，因此逻辑调用数不是实际 HTTP 请求数；适配器也可能把传输失败归一为空结果，`empty` 不证明上游正常返回空数据。用下列只读审计命令汇总保留起点之后的数据日记录：

       .\scripts\run_with_system_python.ps1 scripts\audit_capture_unit_history.py

   审计把请求数据日与来源实际数据日分开；如来源日期未由接口契约或响应字段明确确认，会标作未确认，不将重复请求或同一来源数据日算作独立日期。审计的 catalog 路径出现情况不等于注册表字段全集覆盖；审计结果仅积累证据，不自动降频、停采或退役。后续作此决定前还需核实完整字段覆盖、同日替代关系、独有路径、更新策略、备用源和失败回退行为；判断网络压力或上游空数据时还需要底层 HTTP 请求和状态计数。

   该接口级元数据从修改后的后续采集开始累积。既有归档缺少子接口调用、缓存和错误记录；可另行从保留期 raw 做历史值比较，但不得把推导结果写成真实请求或上游状态。

   ZHB 通常在北京时间 08:00 后才更新到最近交易日。08:00 前的默认采集会跳过 ZHB；显式 `--only zhb` 会在发出请求前拒绝执行。08:00 后可用同一数据日单独补采并归并进原目录，例如：

       .\scripts\run_with_system_python.ps1 scripts\capture_field_probe.py --date 20261109 --only zhb

   将示例日期替换为目标 `data_date`，不要换成运行自然日。日期化归档 `zhb_YYYYMMDD.zip` 的文件名是 ZHB 数据日依据；`raw_zhb.json` 的 `zhb_date` 和 `meta.json` 中该来源的 `as_of_date` 是解析后的副本，应与归档文件名核对。若归档文件名、解析副本或上游日期互相冲突，先查明并记录日期来源，不得静默选取一个日期定案。若上游仍返回旧日期，保留并标记为过期，碰撞按来源实际日期归位，不当作目标数据日的新样本。

4. **按故障类型处置网络错误。** 项目采集 HTTP 请求遵守直连策略；不要为排障改动 TUN、VPN 或系统代理设置。Google Drive 上传按其独立配置处理。网络限速数值、风险组和请求层重试次数以 `scripts/README.md` 与适配器实现为准，本页不复制易变参数。

   此处的“直连”表示项目 HTTP 客户端不设置应用层代理，不代表流量绕过 Windows TUN/VPN、系统路由或 DNS 配置。DNS 解析失败说明 HTTP 请求未发出；`RemoteDisconnected` 表示传输层没有收到 HTTP 响应，可能由远端或中间链路关闭，不能单独确认 IP 封禁。HTTP 429 是明确的限频响应，但服务端也可能不返回 429；因此没有 429 不能排除上游限流，也不能将无响应断连直接定性为限流。具体公开证据见[东财断连冷却策略复核](research/20261127_eastmoney_disconnect_cooldown_review.md)。

   | 证据/状态 | 处理方式 |
   |---|---|
   | DNS `dns_resolution_failure` / `not_attempted`、TLS 错误、普通超时或连接错误 | 这些情况本身不能证明请求到达东财或被 IP 封禁；按请求层有限重试策略记录并继续其他来源。仅当错误明确为 DNS 预检失败且 `attempts=0` 时，允许已登记的 Push2 镜像路由向另一个未冷却主机回退一次；DNS 不增加 Push2 冷却或采集器连续失败计数。远端断连、403/429 和本地冷却不跨主机回退。 |
   | 东财 HTTP 429 | 429 明确表示该请求端点受限；新状态按规范化主机组独立冷却：Push2 主域、历史域及编号别名共组，Push2Delay、Push2EX 各自独立。带 `Retry-After` 时遵从服务端提示（本地上限 20 小时）；无提示时首次暂停 5 分钟，同一主机组 24 小时内重复信号按 3 倍退避、最高 20 小时。各端点仍共用东财全局请求间隔；并发请求不重复延长活动冷却，除非响应明确给出更晚的 `Retry-After`。旧版 `eastmoney_push2` 共享冷却状态仅在自然到期前作为兼容保护。 |
   | 无 HTTP 响应的 Push2 远端断连（如 `RemoteDisconnected`） | 无法单凭断连确认 IP 封禁。仅对对应主机组短暂停顿，时长由 `sc_network.py` 的 `_EM_DISCONNECT_PAUSE` 控制，等待结束后仍核对共享状态及请求时隙。批量采集连续三次传输失败后等待 45 秒，允许继续一次；恢复后再次连续三次失败则停止该批次。明确拒绝和本地保护状态立即停止。 |
   | 东财 HTTP 567 | 作为异常拒绝响应停止对应主机组，保留服务端 `Retry-After`；不自动重试。 |
   | 东财 HTTP 403 | 首次明确拒绝即按端点组冷却并保留 `Retry-After`；不要将它自动解释为全 Push2 IP 封禁。继续其他未受限端点或独立来源。 |
   | 本地 `provider_cooldown` / 旧版 `ip_banned`、`circuit_open`、`blocked_until_manual_review` | 这是本地保护器跳过或持久状态，不等同于本次 HTTP 收到封禁响应；按记录中的 `cooldown_scope` 识别影响范围，不叠加采集器级重试。独立 DataCenter、Tencent、Sina 等来源可以继续。 |
   | HTTP 408/5xx | 先让请求层按适配器策略完成有限重试；采集结束后仅在来源策略允许时考虑单源补采。 |
   | HTTP 400/401/404、参数或稳定契约错误 | 不补采，定位请求参数、接口或代码问题。 |

   `error_diagnostics` 和 `retryable_hint` 用于诊断，不替代来源重试策略。人工单源补采每来源、每数据日最多一次是**操作规约**，采集器不强制计数；仅对允许重试的瞬时故障使用同一 `--date` 和 `--only <source>`。先把 raw 与 `meta.json` 备份到 `.tmp/capture_retry/<data_date>/`，补采后比较来源日期、必需路径、成功样本覆盖和错误数；无改善或丢失既有成功样本时恢复备份。HTTP 403/429/567、仍在有效期内的端点 `provider_cooldown`、熔断和稳定契约错误不对同一受限端点人工补采；其他独立主机组只按正常采集顺序或有证据的单源补采继续，不得作为即时探测或绕过冷却的回退通道。无 HTTP 响应的短暂断连可在局部等待结束后由采集器有限恢复。

   东方财富健康检查默认每个选中端点单次请求，受本地熔断或空样本影响的退出码 `2` 不代表接口实测失败：

       .\scripts\run_with_system_python.ps1 scripts\check_em_health.py
       .\scripts\run_with_system_python.ps1 scripts\check_em_health.py --probe push2his

   该工具只诊断端点，不改变采集路由或重试策略。采集器实际限流、风险组停止和来源复验条件见 [`scripts/README.md`](../../scripts/README.md)。

若某批次内残留 `.capture-publication.json`，说明 raw 和元数据发布尚未确认完成：不要据此作裁决，不要只删除标记。受保护的读取器会跳过该目录。先保全目录与 `.capture-recovery-*`，按标记中 `workspace/files/existing` 清单和备份核对原文件，验证 raw 与元数据属于同一版后再解除标记。多文件发布不等于一次文件系统原子操作。

5. **运行本地碰撞。**

       .\scripts\run_with_system_python.ps1 scripts\collide.py

   默认使用截至运行时最近已完成的 7 个交易日：交易日 15:00 后纳入当天，盘前或盘中不把当天算作已完成行情日。自然日新闻/公告窗口仍截至报告日期。碰撞不请求网络，按来源 `as_of_date` 和有效期筛选样本，且不读取保留起点之前的数据。`collide.py --all` 只扩大本地历史窗口；不要把 `main.py --all` 当作字段采集命令。仅需分析龙虎榜/人气榜上下文时才加 `--include-context`。同一报告日期已有报告或审阅材料时，用 `--run-tag <标签>` 写入独立目录；标签和目标目录规则见 `scripts/collide.py`。

6. **审阅碰撞报告。** 按 [`COLLISION_REPORT_REVIEW.md`](COLLISION_REPORT_REVIEW.md) 核对报告完整性、交易窗口、来源覆盖和全部候选明细。报告未通过完整性或日期资格检查时，暂停语义结论和主字典裁决；重建材料只能使用保留起点之后允许读取的归档。

7. **核验公开网页。** 报告审阅通过后，按 [`PUBLIC_WEB_VERIFICATION.md`](PUBLIC_WEB_VERIFICATION.md) 选择官方页面并留证。Chrome 网页核验依该文档执行，不以 TUN/直连状态预检作为启动条件；不要改变系统网络设置或绕过网站访问控制。

8. **完成候选审阅与正式裁决。** 候选审阅台账和注册表写回是分开的步骤。符合条件的候选按 [`ADJUDICATION_WORKFLOW.md`](ADJUDICATION_WORKFLOW.md) 预览、显式应用并检查 registry parity、字典同步和相关回归；未达到门槛的候选保留证据缺口，不直接改主字典。

9. **汇报结果。** 说明实际采集日和来源有效日、成功/失败/跳过、碰撞窗口、候选和证据状态、是否更新注册表/主字典、验证结果及未解决的证据缺口。

## 碰撞发布中断恢复

若发现 `docs/field_verification/.collision-publication.json`，先停止其他碰撞进程，检查清单并预览：

```powershell
.\scripts\run_with_system_python.ps1 -m scripts.collision_state docs/field_verification
```

确认清单对应本次中断后，使用同一命令加 `--restore` 恢复上一版。恢复保留备份目录供核查；清单或备份损坏时先人工核实，不要直接删除标记。恢复完成后重新运行碰撞。

采集目录出现 `.capture-publication.json` 时，先停止采集进程，使用 `-m scripts.capture_archive <采集目录>` 预览；确认后加 `--restore` 恢复。恢复同样保留备份。

参考仓库归档目录若出现 `.collision-publication.json`，先停止相关进程。使用上面的 `scripts.collision_state` 命令，将目录参数改为该归档所在的日期目录，预览后按需加 `--restore`。恢复后重跑参考采样。
