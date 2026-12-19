# Changelog

本文件提供近期版本摘要。逐项历史记录见[详细变更归档](docs/CHANGELOG_ARCHIVE.md)；字段释义与当前状态以字段注册表和对应裁决证据为准。

## [Unreleased]

## [17.11] - 2026-12-19

- 完善五类报告的日期、来源和财报指标展示，分列两套行业分类，补充封单覆盖与周期价格变化。
- 按报告期选择完整财报，保留来源边界；限定财报与指标缓存时效，按目标日隔离腾讯收盘快照和公告查询窗口。
- 修正市场报告中 ZHB 旧简称覆盖及已知上市不足 20 个交易日的新股趋势筛选，修正个股名称预取计数。

## [17.10.2] - 2026-12-19

- 订正此前误升的中间版本号；本次报告与统一取数改进按明确要求升级至 17.11。

- 东财无状态码断连采用短时主机组冷却，批量采集允许一次有界恢复；明确拒绝及限流继续按主机组保护，记录 HTTP 567。

- 隔离复合来源的查询日期与逐接口数据日期，避免富耀和市场汇总的兄弟字段继承错误日期。

- 核实东财可转债组合标识与保留证券的一一对应关系，限定编码语义范围。

- 根据新浪官方期权脚本核实 17 个参考字段的原始列角色，保留未采集及单位边界。

- 核实东财行情中心 ADR 链接市场标识与价格展示精度字段，限定适用场景。

- 核实东财个股七个深度盘口字段的官方展示角色，保留缺失与单位边界。

- 核实东财行情中心板块领涨股涨跌幅，保留历史合写标签冲突快照。

- 核实东财行情中心昨结字段的展示角色，限定适用证券范围。

- 校验东财个股研报证券代码，过滤缺失或不匹配记录，缓存读取也执行校验。

- 校验 eltdx 批量行情证券身份，缺少代码或身份冲突时逐股重试，避免按位置错配。

- 补齐东财 IPO 最新价的行情请求参数，核实并更新主字典；缺少报价交易日的值不进入正式碰撞。

- 按 ZHB 统计记录自身日期隔离与包日期不符的字段，避免混入当日碰撞和覆盖统计。

- ZHB 解析缓存绑定原始成员摘要，防止同日归档更新后复用旧数据，并隔离并发临时文件。

- 修复 ZHB 磁盘空间不足时自动删除历史归档的问题，低空间时仅使用已有缓存。

- 标记参考仓库东财与腾讯市盈率标签冲突，避免将数值一致误作语义一致。

- 核实东财新股科创成长层分类标志，按存量、新注册与调出样本更新主字典。

- 校验新浪与腾讯行情响应的证券身份、字段长度和来源时间，隔离空响应与错配记录。

- 修正开盘红 920 号段北交所证券身份，防止采集误标为沪市。

- 隔离开盘红板块排行的异常列映射，停止相关探针和 AxData 请求并排除历史比较。

- 校验东财涨停池复用所需的价格、市场及连板元数据，拒绝空值和非法值。

- 退役 6 个开盘啦请求参数与 1 条失败说明的历史误登记。

- 纠正 10 条选股宝字段及 1 条查询参数误归开盘啦的历史身份。

- 补充 44 条历史字段的 FTShare 官方服务契约候选，保留底层来源未确认状态。

- 核实并退役 3 条东财涨停池旧别名，保留精确来源身份；采集时保留缺失与无效值，隔离旧缓存。

- 为 24 条开盘啦旧字段补充历史接口与固定响应路径一致的文档证据，保留语义未验证状态。

- 复核开盘红复盘与板块排行及开盘啦题材接口的旧裸字段范围，退役三条歧义身份。

- 新增历史接口归属清单，按固定版本源码及 KPL 响应示例区分候选来源和歧义。

- 历史来源审计区分方法、输入参数和响应字段；退役四条误登记的 Levistock 字段身份，保留来源证据。

- 修复 KPL 涨停明细历史请求的控制器参数，按日期查询使用 `HisHomeDingPan`。

- 采集错误诊断识别 urllib 的 `HTTP Error` 和 HTTP 协议状态行，准确标记 403/429，避免误判为可补采的未知错误。
- Fuyao 采集日志仅报告指标样本，不再将采集成功表述为其他来源字段已完成定案。
- 全接口参考采样定期输出接口进度，并提示进入 efinance 阶段。
- 研究报告使用已披露报告期的官方扣非 ROE，避免将腾讯行情槽位误作扣非指标；行业归属覆盖通达信与申万行业代码。
- 短线报告独立展示目标日收盘涨跌停价对照，并标注异动快照的盘中或盘后时段。

## [17.10.1] - 2026-12-16

### 复核补充
- 采集跨时段时停止后续请求；历史 K 线逐股验证目标日。来源原始日期优先于目录元数据，目录日期不作为来源日期证据。
- 参考归档续跑排除交叉表版本不一致的请求，覆盖索引避免因自身派生元数据反复失效。

完整处理范围及保留依据见[项目审查处理记录](docs/PROJECT_REVIEW_20261216.md)。

### 审查补充
- 碰撞报告、状态和探索台账按同一批次暂存发布；失败回滚，异常中断保留恢复清单。历史发现移至只读区，未登记的旧确认不再视为当前确认。
- 复合来源按接口单元核对采集时刻与来源日，缺少单元证据的兄弟路径不继承补采时间。元数据缺口和规范名复核分别列队。
- SQLite 按有效载荷限制空间并回收不再使用的单飞锁；参考接口摘要记录缺失股票、尝试状态及最后成功日。

### 采集与缓存可靠性
- 普通补采、指定来源补采和覆盖运行统一执行日期、阶段、响应覆盖和旧样本质量门槛；拒绝不合格结果时保留旧 raw，并分别记录旧样本状态与本次失败。
- AxData/efinance 参考采集摘要绑定压缩包 SHA-256、股票池摘要和交叉表版本；续跑保留并合并当前范围的旧请求与 partial 记录。仅选 AxData 接口不再隐式调用 efinance。
- SQLite 缓存读取的命中统计改为批量短事务；批量行情序列化失败会整批回滚。
- 碰撞排序先比较日期证据等级，再比较覆盖量；复合来源子接口保留自己的采集时刻和阶段。
- 报告与 collision_state 同批暂存发布；失败回滚，中断后可预览并恢复上一版。

### 报告与字段队列
- `--mak` 帮助和调度标签改为与实际生成的“全市场收盘观察”一致。
- Fuyao 财报只有覆盖该报表全部所需指标时才作为完整序列，否则整组回退新浪，避免单项记录阻断回退。
- 公告按接口报告的总量最多翻 3 页；报告注明实际来源、读取量和完整性，超过预算或缺少总量时不再暗示覆盖完整。通达信 F10 回退使用同一查询窗口。
- 滚动公告列表缓存缩短到一小时并取消公告软过期；策略样本为零时明确标为“未评价”。
- TDX bars 熔断仅阻止网络访问，保留合格内存和磁盘缓存读取。
- 字段覆盖摘要把未解释字段、已验证元数据缺口和复合文本复核分开计数；“4天3板”解析连续板数为 3。

### 同步与恢复状态
- Google Drive 连通性失败、报告上传失败会保留失败/待重试状态，不再打印成功或以零退出码掩盖同步失败。

### 日历覆盖
- 不从 2027 年民用节假日推定 A 股交易日。上交所年度休市页目前列示 2026 年安排；超出项目已核实日历范围继续 fail closed，待交易所发布后再扩展。[上交所休市安排](https://www.sse.com.cn/disclosure/dealinstruc/closed/)

## [17.10.0] - 2026-12-16

### 五类报告退役旧入口
- 默认调度研究版短线、中线、长线、策略和市场报告，移除旧版脚本及专用测试。
- 修正财报来源日期标注、报告简称和估值筛选名称。新旧实测及覆盖差异见[退役审查](docs/REPORT_RETIREMENT_REVIEW.md)。

### 来源路径与采集路线审查
- 按精确接口路径隔离复合市场字段，并按当前裁决限定历史裸字段映射；碰撞方法升至 v12，覆盖索引算法升至 v5。
- 保留 Fuyao、FTShare 和市场汇总的接口路径，排除无独立业务日期的异动记录及复用资金流记录的独立碰撞资格。
- 同次东财 `stock/get` 资金流复用完整的 `push2delay` 字段；完整涨停池复用项目 Push2EX 原始数据，缺失时保留原采集路线。修正腾讯市值位置映射。详见[来源路线审查](docs/field_verification/SOURCE_ROUTE_AUDIT.md)。
- 排除旧提取器未识别为显式同义的历史映射的正向资格，避免未确认关系被误当成已定案。

## [17.9.81] - 2026-12-15

### 字段轮转第210轮：核验东财 IPO 机构标识
- 用 20 个重叠证券的东财估值响应和一条带公司全称的机构调研响应，核验 IPO `ORG_CODE` 的机构标识角色。41 个证券没有估值交集。
- 仅确认来源内角色，未推断编码规则；未执行补采。见[第210轮记录](docs/field_verification/research/20261215_unknown_field_rotation_round210.md)。

## [17.9.80] - 2026-12-15

### 字段轮转第209轮：核验东财 IPO 证券内部标识
- 使用保留期内 IPO 与龙虎榜响应核对 `SECURITY_INNER_CODE`；7 个重叠证券的内部码和市场代码一致，54 个 IPO 证券没有龙虎榜样本。`ORG_CODE` 仍待区分机构与证券标识。
- 仅定案该来源的内部标识角色，不声明编码生成规则或接口可替换。未执行补采。见[第209轮记录](docs/field_verification/research/20261215_unknown_field_rotation_round209.md)。

## [17.9.79] - 2026-12-15

### 字段轮转第208轮：核验 KPL 涨停明细换手率
- 定案 `turnover_real` 的来源内换手率角色；704 条同股同日记录中 703 条与公开显示一致，保留一条 0.04 个百分点差异及分母未决说明。
- `max_seal` 的公开对照存在明显差异，继续保留待核。未补采或改变采集规则。见[第208轮记录](docs/field_verification/research/20261215_unknown_field_rotation_round208.md)。

## [17.9.78] - 2026-12-15

### 字段轮转第207轮：核验 KPH 市值、换手率与成交额
- 用8个交易日239组收盘记录及公开资料定案 `market_cap` 和 `turnover_rate`，保留股本口径未确认的限制。
- 用1,051组同股同日 ZHB 数据复核 `turnover`，撤销对残差原因的无依据归因。未调整采集和限流；未执行补采。
- 证据及逐行对照见[第207轮记录](docs/field_verification/research/20261215_unknown_field_rotation_round207.md)。

## [17.9.77] - 2026-12-15

### 字段轮转第206轮：定案 KPH 封单金额
- 按保留期内 11 个来源日、1,051 组同股同日样本，核验 KPH `seal_amount` 对通达信官方封单额的金额角色，写回主字典。保留逐行误差；`seal_money` 仍未验证。
- 不建立跨提供方映射，不改变采集、限流或来源替代策略。证据见[第206轮记录](docs/field_verification/research/20261215_unknown_field_rotation_round206.md)。
- 修正矩阵一致性检查对历史撤回后重新验证字段的处理，并保留原撤回记录。

## [17.9.76] - 2026-12-15

### 字段轮转第205轮：定案 KPH `industry_id` 的来源内分类角色
- 用项目正式碰撞加载器复核 KPH `industry_id` 与 `get_zttt.plate_code`：11个来源日、781只证券、1003组记录中994组相同、9组不同；保留两条路径，不认定逐条等价。
- 盘前按项目 KPH 限流器查询精选板块目录，九组差异代码均映射到KPH板块/题材名称；按证据范围将 `开盘红::industry_id` 定案为KPH内部分类/板块ID，并同步修订Levistock别名释义。完整分类体系仍未知。
- 未运行生产采集或补采；未更改采集路由、频率或限流。
- 研究、代码值目录与逐项差异：[第205轮研究记录](docs/field_verification/research/20261215_unknown_field_rotation_round205.md)。

## [17.9.75] - 2026-12-15

### 字段轮转第204轮：核查 KPH 分类代码目录
- 将 KPH `industry_id` 与 `plate_code` 的新路线线索对照 KPH 自身分类目录；`zs_type=4` 返回104个 `881…` 编码，不包含第203轮反例涉及的7个 `801…/803…` 编码。
- 该结果不足以解释 `industry_id` 的具体分类名称或层级，字段继续保持未知；没有改动主字典、采集器或生产采集数据。
- 记录了官方网页核验边界与字段状态：[第204轮报告](docs/field_verification/research/20261215_unknown_field_rotation_round204.md)。
- 完整离线验收还发现并修正了 `开盘红::market_cap` 第203轮报告的过期证据哈希；核对后保留原报告内容与字段裁决。

## [17.9.74] - 2026-12-15

### 字段轮转第 203 轮：恢复 KPH 子接口路线证据
- 将 `market_sources.kph_limit_ladder` 以独立路线别名纳入 KPH 同提供方关系审阅，保留复合来源和主字典原身份，避免将路径重叠误作字段定案。
- 将已通过 2026-11-19 KPH 裁决核实的 Unix 秒事件日期标记加入来源确认日期规则；全历史路线比较不再因该标记缺失而跳过 3009 个同键样本。
- 全历史比较显示 KPH 两路线字段覆盖和取值存在差异，未证明整体可替代；未知字段保持暂缓，未改主字典。
- 完整研究记录：[第203轮报告](docs/field_verification/research/20261215_unknown_field_rotation_round203.md)。

## [17.9.73] - 2026-12-15

### 字段轮转第202轮：隔离退役与未归属历史路径
- 审计实际未知目标过滤队列，将9条已退役 FTShare MCP 涨停池路径与111条缺少精确方法/endpoint 的 Levistock 历史路径逐字段暂缓，保留 `unverified` 语义状态。
- FTShare 保留期三次来源记录均失败且涨停池无行；Levistock 是多源客户端包装库，未归属路径不能按仓库名映射到底层来源。今天盘后无可补采的同一活跃路由，未启动采集。
- 完整注册表未验证字段451、日常未验证字段331不变；开放轮转目标120→0。此状态仅表示当前无可执行目标，不代表语义破解完成；新精确接口和合格样本到来后按证据重开。
- 2026-12-15完整离线验收通过：语法337文件、mypy306文件、Black318文件且无需格式化；数据访问、字典同步、canonical contract、registry 双重 parity 均通过；测试1992 passed、1 skipped、52 deselected、12 subtests（857.64秒）。项目无独立 Python 包构建目标。

## [17.9.72] - 2026-12-14

### 字段轮转第201轮：复核东财事件接口身份与占位路径
- 对 IPO `ORG_CODE`、`SECURITY_INNER_CODE` 及可转债 `BOND_COMBINE_CODE`、`MARKET`、`CONVERT_STOCK_PRICEHQ` 五条新活跃路径，核对官方页面/脚本与完整留存原始记录。
- IPO 两标识在20条样本中均为唯一值，但第一方资料未定义对象或命名空间；可转债组合码500/500唯一、另两路径500/500为空，页面未将其绑定到标签。五项保持未知并按具体证据条件暂缓。
- 日常未知字段331、完整注册表未验证字段451不变；复核条目328→333。未发现采集缺口，不运行采集或补采；未修改主字典、来源映射或采集代码。
- 完整离线验收通过：语法337文件、mypy 306文件、Black 318文件且无需格式化；AxData 摘要、数据访问、字典同步、canonical contract、registry 双重 parity 均通过；测试1991 passed、1 skipped、52 deselected、12 subtests（855.52秒）。项目无独立 Python 包构建目标。

## [17.9.71] - 2026-12-14

### 字段轮转第 200 轮：重审东财 IPO 连续一字板候选
- 按重开条件补入2022年非注册制 IPO 样本，结合三组共300个唯一代码的 `RPTA_APP_IPOAPPLY` 响应、东财第一方列表/详情脚本、公开详情页与历史日 K 线，复核 `CONTINUOUS_N1WORD_NUM`。
- 官网脚本只将 `CONTINUOUS_1WORD_NUM` 映射到展示页；N1与C1在9条共同非空样本相同，但注册制样本的N1多为5且C1为空。5日无涨跌幅规则是线索，江顺科技N1=1构成反例，故仍未知并暂缓，不改主字典或采集。
- 日常来源未知字段331、完整注册表未验证字段451，均未变化。没有运行项目日常采集或补采；历史 K 线仅用于研究，不进入采集目录。
- 公开页面、原始响应、逐行值表及 K 线核对见[网页研究](docs/field_verification/adjudications/public_web/20261214_public_web_research.md)和[第200轮记录](docs/field_verification/research/20261214_unknown_field_rotation_round200.md)。完整离线验收通过：语法337文件、mypy306文件、Black318文件且无需格式化；AxData摘要、数据访问、字典同步、canonical contract、registry双重parity均通过；测试1991 passed、1 skipped、52 deselected、12 subtests（864.30秒）。仓库没有独立 Python 包构建目标。

## [17.9.70] - 2026-12-14

### 字段轮转第 199 轮：定案东财 IPO 日期窗口与注册制标志
- 基于东财 `RPTA_APP_IPOAPPLY` 的2022、2025、2026三组共300条同源样本，将 `IS_1YEAR`、`IS_1YEAR_APPLY` 和 `IS_REGISTRATION_NEW` 的来源内语义写入主字典；近一年窗口的精确边界保留未决，两个窗口标志不建立别名。
- `IS_CALENDAR_DATA` 因跨期样本仍无法区分日历归属与发行阶段状态而暂缓；`STAR_SIGN` 因代码3跨板块且代码2仅见于科创板子集而暂缓，并新增具体重开条件。
- 队列审计另清除11条仍标为 `active`、但注册表已为 `verified` 的历史 IPO 路径；增加回归，防止已定案字段留在活动目标中。
- 日常未知字段334→331，完整注册表未验证字段454→451；没有采集行情或补采，不新增跨源映射。样本日期资格、逐行审计和裁决边界见[第199轮研究记录](docs/field_verification/research/20261214_unknown_field_rotation_round199.md)。
- 完整离线验收通过：语法337文件、mypy306文件、Black318文件且无需格式化；AxData摘要、数据访问、字典同步、canonical contract、registry双重parity均通过；测试1991 passed、1 skipped、52 deselected、12 subtests（845.20秒）。仓库没有独立 Python 包构建目标。

## [17.9.69] - 2026-12-14

### 字段轮转第 198 轮：暂缓东财 IPO `IS_CALENDAR_DATA`
- 对保存的100行 `RPTA_APP_IPOAPPLY` 响应逐行审计：47条非空值中45条为0、2条为1；53条为空。两个1值对应的记录没有上市日期，但北交所样本也有无上市日期且目标字段为空，不能把该字段直接释为上市状态。
- 核查东财第一方新股页面及其脚本：页面脚本使用同一reportName，但未请求或引用 `IS_CALENDAR_DATA`，故没有将样本关联升级为字段定义。目标仍未知并暂缓，明确后续重开证据条件。
- 日常未知字段数保持334，完整注册表未知字段数保持454；不改注册表/主字典，不运行项目采集或补采。详见[第198轮研究记录](docs/field_verification/research/20261214_unknown_field_rotation_round198.md)。
- 验收通过：语法337文件、mypy306文件、Black318文件（0项需格式化），AxData 摘要、数据访问、字典同步、canonical contract、registry 双重 parity 全通过；离线测试1990 passed、1 skipped、52 deselected、12 subtests（853.37秒）。仓库没有独立 Python 包构建目标。

## [17.9.68] - 2026-12-14

### 字段轮转第 197 轮：定案东财 IPO 网下申购倍数阶段字段
- 基于已保存的 100 行东方财富 `RPTA_APP_IPOAPPLY` 响应和三只北交所 IPO 的发行公告，来源内定案 `OFFFLINE_INITIAL_MULTIPLE` 为正式申购前的网下有效申购倍数，`OFFFLINE_INITIAL_MULTIPLE_BJ` 为网下发行申购倍数（回拨后）；各自 3/3 精确匹配，无反例。
- 两条路径均限定为东财精确字段身份，未建立跨来源映射、未修改采集代码，也未运行项目采集或补采。空值保持缺失，不计为零。
- 日常未知字段 336→334，完整注册表未知字段 456→454；东财 IPO 未登记路径 24→22、已登记路径 168→170。逐事件证据见[第197轮研究记录](docs/field_verification/research/20261214_unknown_field_rotation_round197.md)。
- 首次全量回归发现两条 CLS 暂缓记录的注册表快照哈希过期，以及 parity 测试仍使用旧 IPO 计数；核对源记录未变后刷新证据哈希并同步测试基线。提交钩子又发现证据 Markdown 尾部格式清理导致 SHA 不一致，遂通过正式管线追加两条只更新哈希绑定的 E3 审计记录，并扩展 parity 测试期望，字段语义和样本不变。
- 最终完整离线验收通过：语法337文件、mypy306文件、Black318文件（0项需格式化），AxData摘要、数据访问、字典同步、canonical contract、registry双重parity全通过；测试1990 passed、1 skipped、52 deselected、12 subtests passed（840.63秒）。

## [17.9.67] - 2026-12-14

### 字段轮转第 196 轮：排除东财 IPO 两路径的直接同值猜测
- 基于保留期内30个采集快照、600条同记录审计，拒绝 `CURRENT_ONEWORD_NUM = ISSUE_NUM`、`PE_TTM = INDUSTRY_PE_NEW/INDUSTRY_PE/AFTER_ISSUE_PE` 四个直接同值候选；四组配对命中均为0。
- `CURRENT_ONEWORD_NUM`、`PE_TTM` 仍未知并按新证据重开条件暂缓；未改注册表语义、未建立映射，日常未知字段数仍为336，完整注册表未知字段数仍为456。
- 补存 R196 样本审计、碰撞候选人工审阅和暂缓台账；无项目采集或补采。一次盘中公开接口结构核对未写入采集目录，也未用其行情值参与碰撞。完整记录见[第196轮研究记录](docs/field_verification/research/20261214_unknown_field_rotation_round196.md)。

## [17.9.66] - 2026-12-14

### 字段轮转第 195 轮：定案东财 IPO 市场组、上市日资金流与网下初始发行量
- 以第191轮保存的100条 `RPTA_APP_IPOAPPLY` 响应和东方财富公开页面/发行公告，来源内定案 `TYPE`、`NETFLOWIN`、`OFFLINE_PLACING_UPPER`；分别限定已观察市场组代码、上市日主力净流入（元）及初始战略配售调整前的网下初始发行股数。
- `START_DATE` 因同一批47条值同时等于中签号日和缴款日而暂缓；`CONTINUOUS_N1WORD_NUM` 因33条样本全属注册制且无第一方精确定义而暂缓，两者均写入明确重开条件。
- 日常未知字段 339→336，完整注册表未知字段 459→456；东财 IPO 未登记路径 27→24、已登记路径 165→168。未运行采集或补采，不建立跨来源映射。
- 完整审计表和证据见[第195轮研究记录](docs/field_verification/research/20261214_unknown_field_rotation_round195.md)。

## [17.9.65] - 2026-12-14

### 字段轮转第 194 轮：定案东财 IPO 预测顶格申购市值
- 根据东方财富第一方新股页 `xglist.js` 的 `TOP_APPLY_MARKETCAP` 回退逻辑，确认 `PREDICT_ONFUND_UPPER` 是网上顶格申购需配市值的预测金额；对保存响应47条非空记录逐行核验，全部等于预测申购上限股数×10元，原始单位定为元。
- 记录第一方页面将元值直接用于“万元”列、未进行单位缩放的显示不一致；项目主字典保留源原值，展示万元时需除以10,000。预测与实际可不同，不覆盖实际值。
- 日常未知字段 340→339，完整注册表未知字段 460→459；东财 IPO 未登记路径 28→27、已登记路径 164→165。未运行采集或补采；不建立跨源映射、不改采集代码。
- 回归发现 CLS `int`/`list` 暂缓审查引用的整份注册表哈希因新增 IPO 裁决失效；逐项确认 CLS 源记录与聚合条目未变后，仅刷新两条整表哈希，定向回归通过。
- 完整离线验收通过：语法337文件、mypy 306文件、Black 318文件（0项需格式化）；AxData摘要、数据访问、字典同步、canonical contract、registry双重parity全通过；测试1990 passed、1 skipped、52 deselected、12 subtests passed（802.44秒）。
- 逐行审计、第一方页面映射、交易所规则核对和定案边界见[第194轮研究记录](docs/field_verification/research/20261214_unknown_field_rotation_round194.md)。

## [17.9.64] - 2026-12-14

### 字段轮转第 193 轮：定案东财 IPO 行业码与注册板块码
- 以已保存的 100 行 `RPTA_APP_IPOAPPLY` 响应及国家统计局行业分类、发行人正式披露，来源内定案 `INDUSTRY_CODE`（46/46）和 `REGISTERED_TYPE`（33/33）；限定已观察代码，不建立跨来源映射。
- 三份发行披露反证 `IS_PROFIT=1` 不等于“当前盈利”；字段仍未知但暂缓重复破解，写入明确重开证据条件。
- 日常未知字段 342→340，完整注册表未知字段 462→460；东财 IPO 未登记路径 30→28、已登记路径 162→164。无采集或补采。
- 逐行审计、反例、裁决和剩余边界见[第193轮研究记录](docs/field_verification/research/20261214_unknown_field_rotation_round193.md)。
- 完整离线验收通过：语法337文件、mypy306文件、Black318文件（0项需格式化）；AxData摘要、数据访问、字典同步、canonical contract、registry原生与投影双重parity全通过；pytest 1990 passed、1 skipped、52 deselected、12 subtests passed（803.11秒）。

## [17.9.63] - 2026-12-14

### 字段轮转第 192 轮：定案东财 IPO `BVPS` 并重开低信息目标
- 以两只发行人的上交所招股书核验东财 `BVPS`：钶锐锶 15.99 元与招股书发行前每股净资产精确一致；傲拓科技 2026-09-30 归母权益除以发行前股本后四位小数为 6.0155。仅登记该东财路径，不建立跨来源映射。
- 对第184轮暂缓的27条路径逐项比对已保存的100条 `RPTA_APP_IPOAPPLY` 响应，17条出现此前未见值而重开；定案 BVPS 后其余16条进入活动破解队列，10条仍暂缓。重开审计中补发现上一轮摘要漏列的 `TYPE`。
- 日常未知字段 343→342，完整注册表未知字段 463→462，东财 IPO 未登记路径 31→30、已登记路径 161→162。未运行项目采集或补采；响应用于事件/财报语义核验，不视为统一数据日，也没有使用盘中样本。
- 正式证据、逐股计算和全部低信息路径分布见[第192轮研究记录](docs/field_verification/research/20261214_unknown_field_rotation_round192.md)。完整离线验收通过：语法337文件、mypy 306文件、Black 318文件无待格式化项；数据访问、同步、canonical contract 与 registry 双重 parity 均通过；测试1990 passed、1 skipped、52 deselected、12 subtests passed（804.87秒）。

## [17.9.62] - 2026-12-14

### 字段轮转第 191 轮：定案东财 IPO 市场分类标签
- 用同一 `RPTA_APP_IPOAPPLY` 官方响应对 `MARKET_TYPE`、`MARKET_TYPE_NEW` 做 100 条逐行交叉审计；依据同记录 `MARKET`、`TRADE_MARKET` 观察分类关系，限定登记为东财来源内分类标签。
- `MARKET_TYPE_NEW=深交所其他` 同时出现在深圳主板与创业板记录中，明确保留“不是精确板块名”的边界；不建立字段映射、不跨源聚合，也不修改采集代码。
- 新响应出现多类别，满足第 184 轮恒值暂缓项的重开条件；日常未知字段 345→343，完整注册表未知字段 465→463，东财 IPO 未登记路径 33→31。
- 未运行项目采集或补采；查询仅作为静态分类语义研究，不作为日频碰撞样本。逐行数据、重开依据与证据范围见[第 191 轮研究记录](docs/field_verification/research/20261214_unknown_field_rotation_round191.md)。
- 完整离线验收通过：语法 337 文件、mypy 306 文件、Black 318 文件（0 项需格式化）；数据访问、同步、canonical contract 和 registry 双重 parity 均通过；pytest 1,990 passed、1 skipped、52 deselected、12 subtests passed（809.93 秒）。

## [17.9.61] - 2026-12-14

### 字段轮转第 190 轮：定案东财 IPO `KB_TRADE_DATE`
- 对东方财富官方 `RPTA_APP_IPOAPPLY` 实时响应中的 44 条非空记录，逐行按 A 股交易日历复算上市日后第 5 个交易日，44/44 完全吻合；沪深主板、创业板和科创板均有样本。
- 结合沪深交易所样本期适用的新股前五个交易日无涨跌幅限制规则，将该字段限定解释为该制度下首个适用涨跌幅限制的交易日。区别于第一方页面明确标作“开板日期”的 `OPEN_DATE`；1991—1995 年留存样本的旧制度语义仍未解释，不外推本轮结论。
- 主字典未知字段：日常 346→345，完整注册表 466→465；新增来源内语义定案，不创建跨来源映射，不修改采集逻辑。
- 未运行采集或补采，未使用盘中样本。逐行结果、官方规则及边界见[第 190 轮研究记录](docs/field_verification/research/20261214_unknown_field_rotation_round190.md)。
- 完整离线验收通过：语法 337 文件、mypy 306 文件、Black 318 文件（0 项需格式化）；AxData 摘要、数据访问收口、字典同步、canonical contract、registry 双重 parity 全通过；测试 1,990 passed、1 skipped、52 deselected、12 subtests passed（818.77 秒）。

## [17.9.60] - 2026-12-14

### 字段轮转第 189 轮：定案东财 IPO `BOARD_CODE` 数字后缀
- 依据 2026-12-08 留存的 20 条 event_dc 原始响应及东财官方板块行情页，确认 `ipo_calendar[].BOARD_CODE` 是 `BKxxxx` 板块代码的十进制数字后缀；20/20 可对应到 14 个已观察的官方板块代码和页面标题。
- 同东财提供方族 reportapi 路线有 2 条证券重叠，代码及板块名称均精确吻合；该路线仅作接口内佐证，不计为独立来源或日期继承证据。
- 主字典由 1 条未知路径转为已验证；日常未知字段 347→346，完整注册表未知字段 467→466。结论不扩展为完整代码目录、永久板块归属或其他市场/行业字段等价关系。
- 更新 registry parity 对东财 IPO 未登记/已登记路径的历史计数；核对 CLS `int/list` 逐源记录未变后，刷新其暂缓证据所引用的完整注册表快照哈希。
- 本轮没有运行采集或补采，未使用盘中样本。证据和逐行审计见[第 189 轮研究记录](docs/field_verification/research/20261214_unknown_field_rotation_round189.md)。

## [17.9.59] - 2026-12-14

### 字段轮转第 188 轮：复核 KPL `turnover_real`
- 按 KPL 单一提供方审查 `kpl_limit_up_detail::turnover_real`；KPL 官方产品与盘后教程介绍涨停梯队、封单和成交额等分析维度，但没有将 `turnover_real` 绑定到接口响应槽位或给出单位/公式。
- 用保留期 32 个来源日的 KPL 样本检验“`amount / col_13 × 100`”简单换手率假设；2,426 条可核验原始行中，仅 168 条落在 0.005 个百分点以内，最大偏差 8.3415 个百分点。该公式不成立为全样本解释，`col_13` 的具体业务含义也未据此推定。
- 字段继续保持 `unverified` 并轮换，未改注册表或采集逻辑。没有发现需补采的样本缺口；未运行采集，未使用盘中数据。未知队列保持日常 347 条、完整注册表 467 条。
- 官方页面与样本审计边界见[第 188 轮研究记录](docs/field_verification/research/20261214_unknown_field_rotation_round188.md)。

## [17.9.58] - 2026-12-14

### 字段轮转第 187 轮：东财 Push2EX 封单金额独立复核
- 撤回 `东财-push2ex::limit_fund` 依赖 KPL 数值碰撞的旧证据资格，保留旧裁决历史；没有恢复 KPL 映射。
- 盘前仅补采 2026-11-26 的 Push2EX 涨停池，65 条记录与同日公开收盘表按“元→万元”及两位显示精度 65/65 吻合；逐单元确认来源数据日为 2026-11-26。
- 依据东方财富客户端封单额说明和同日公开值，将该东财精确路径重新定案为封单金额、单位元；不扩展到盘中刷新算法，不新增跨提供方映射。
- 更正 Push2EX 三类涨跌停池的采集证据说明，明确其响应信封与 `data.tc` 均经适配器校验；原历史空列表缺少 HTTP 原始证据，保留为原因未明的 `empty` 观测。
- 同步 CLS 暂缓证据对注册表变更的哈希；修正审计测试，使独立子接口补采更新目录运行时间时仍以具体来源的采集时间判断样本。
- 日常未知字段保持 347，全量注册表未知字段保持 467。逐行样本和证据边界见[第 187 轮研究记录](docs/field_verification/research/20261214_unknown_field_rotation_round187.md)。
- 完整离线验收通过：语法 337 文件、mypy 306 文件、Black 318 文件（0 项需格式化），registry 双重 parity 全通过；测试 1,990 passed、1 skipped、52 deselected、12 subtests passed。

## [17.9.57] - 2026-12-14

### 字段轮转第 186 轮：定案东财 IPO 日期编码与市场标签
- 以500条合格历史记录和100条官方实时响应定案 `APPLY_DATE_NUM` 的动态相对日期编码；100条实时记录支持将 `MARKET` 限定为交易所/板块名称标签。无跨源或跨字段映射。
- 东财 IPO 未知路径由37条减至35条，日常未知字段由349条减至347条，完整注册表未知路径由469条减至467条。
- `KB_TRADE_DATE` 保持未知：实时100行中其44行非空，而官方详情页明示的 `OPEN_DATE` 全空；未把它误定为开板日期。未运行采集或补采，未使用盘中样本。
- 证据和剩余边界见[第186轮研究记录](docs/field_verification/research/20261214_unknown_field_rotation_round186.md)。
- 完整离线验收通过：语法337文件、mypy 306文件、Black 318文件（0项需格式化），AxData摘要、数据访问收口、字典同步、canonical contract、注册表双重 parity 全通过；测试1990 passed、1 skipped、52 deselected、12 subtests passed（801.38秒）。

## [17.9.56] - 2026-12-13

### 字段轮转第 185 轮：核验东财 IPO 公司全称
- 通过官方个股资料页“公司概况 > 基本资料 > 公司名称”逐股核对留存 `SECURITY_NAME_FULL`；20/20 不同证券逐字匹配，和同记录的 `SECURITY_NAME`、`SECURITY_NAME_ABBR` 简称字段区分。
- 保留期盘后、盘前及非交易日样本复核覆盖 25 个有记录目录、500 行；20 个本轮证券代码的已观察值与 2026-12-08 样本一致。重复归档仅为稳定性线索，不计独立日期。
- 主字典定案范围限定为“对应上市公司的当前中文全称”；不推断 IPO 发生时历史名称或更名日期。event_dc 无 `as_of_date`，未建立日期规则或跨源映射。未知日常字段 350→349，东财 IPO 路径 38→37。
- 为 `event_dc::ipo_calendar[].FIELD` 增加严格原始路径与 `SECURITY_CODE` 绑定的官网观测校验，并登记官方 HSF10 页面主机；未运行正式采集或补采。
- 修复公开网页裁决的字段矩阵投影闭环，registry parity 现会重放校验通过的公开网页裁决。重放现存裁决并补齐14项遗漏矩阵映射；逐源字段状态不变。完整离线验收通过：语法337文件、mypy 306文件、Black 318文件，AxData 摘要/数据访问/同步/canonical contract/registry 双重 parity 全部通过；测试1,990 passed、1 skipped、52 deselected、12 subtests passed（814.91秒）。

## [17.9.55] - 2026-12-13

### 字段轮转第 184 轮：搁置东财 IPO 低信息路径
- 汇总留存期内31个 event_dc 原始目录，排除5个盘中样本后，对26个盘前/盘后/非交易日目录的500条 IPO 记录审计38条未知路径；所有路径均完整存在。
- 29条恒空、恒零、单一类别或仅零/空值路径按证据写入暂缓台账，保持主字典 `unverified`；9条有变化路径继续轮转。`CURRENT_ONEWORD_NUM` 的3个非零值保留为变化证据。后续新样本须重跑完整分布审计并更新证据哈希，利用台账失效检测自动重新开放目标。
- 记录2026-10-15目录 IPO 子数组为空但缺乏子接口状态的历史可观测性限制；未运行采集或补采，未使用盘中样本。
- 新增逐目录 raw 清单、字段分布审计和暂缓目标回归。完整离线验收通过：语法337文件、mypy 306文件、Black 318文件（0项需格式化），同步/canonical contract/注册表双重 parity 通过；测试1,988 passed、1 skipped、52 deselected、12 subtests passed（780.17秒）。

## [17.9.54] - 2026-12-13

### 字段轮转第 183 轮：定案东财 IPO 带市场后缀证券代码
- 依据东方财富新股页第一方链接格式化器与 2026-12-08 留存的20条原始响应，确认 `SECUCODE` 是该页面生成证券行情链接所用的带市场后缀证券代码；20/20与同记录 `SECURITY_CODE` 数字段一致，样本只观察到 `.SZ`。
- 东财 IPO 未知路径由39条减至38条，全库未知字段由351条减至350条。不扩展未观察市场后缀，不与 `TRADE_MARKET_CODE` 建立映射。
- 20/20 样本路径完整，本轮未运行正式采集或补采；缺口不成立，不触发盘前/盘后补采，盘中未启动采集。
- 完整离线验收通过：语法337文件、mypy 306文件、Black 318文件（0项需格式化），AxData 摘要、数据访问、同步、canonical contract 与 registry 双重 parity 闸门均通过；测试1,987 passed、1 skipped、52 deselected、12 subtests passed（770.25秒）。

## [17.9.53] - 2026-12-13

### 字段轮转第 182 轮：定案东财 IPO 板块筛选代码
- 依据东方财富新股页第一方 `xglist.js` 的 `mkt` 筛选条件与 20 条留存原始响应，确认 `TRADE_MARKET_CST` 用于沪市主板、科创板、深市主板和创业板分类；样本 20/20 为深市主板筛选码 `0201`，但其中一条属于风险警示板，故不与 `TRADE_MARKET_CODE` 或 `MARKET` 等同。
- 东财 IPO 未知路径由 40 条减至 39 条，全库未知字段由 352 条减至 351 条。不扩展完整代码表，不新增跨字段映射。
- 20/20 样本路径完整，本轮未运行正式采集或补采；没有缺口触发盘前/盘后补采，盘中未启动采集。`MARKET_TYPE`、`MARKET_TYPE_NEW`、`BOARD_CODE` 等继续未决。
- 完整离线验收通过：语法 337 文件、mypy 306 文件、Black 318 文件（0 项需格式化），AxData 摘要、数据访问、同步、canonical contract 与 registry 双重 parity 闸门均通过；测试 1,987 passed、1 skipped、52 deselected、12 subtests passed（765.64 秒）。

## [17.9.52] - 2026-12-13

### 字段轮转第 181 轮：定案东财 IPO 市场分类代码
- 依据东方财富新股页第一方 `xglist.js` 对 `SECURITY_TYPE_CODE`、`TRADE_MARKET_CODE` 的筛选和行情代码转换逻辑，以及 2026-12-08 留存的 20 条同接口 raw 样本，确认两条完整来源路径的字段角色；只解释样本已观察取值，不扩展完整代码枚举，不新增跨来源映射。
- 东财 IPO 未知路径由 42 条减至 40 条，全库未知字段由 354 条减至 352 条。KPL `GetUserOptionB` 匿名只读查询仍返回参数错误；未继续探测，KPL 字段保持未决。
- 本轮没有运行正式采集或补采，未触发盘前/盘后补采授权；盘中没有启动采集。
- 回归中更新了两条字段的 parity 数量/路径基线。注册表变化导致两条 CLS 搁置记录所引用的全文件哈希失效；逐项确认 CLS `int`、`list` 记录与基线相同后刷新证据哈希，没有改变其状态。完整离线验收通过：语法 337 文件、mypy 306 文件、Black 318 文件，AxData 摘要、数据访问、同步、canonical contract 与 registry parity 闸门均通过；pytest 为 1,987 passed、1 skipped、52 deselected、12 subtests passed（766.44 秒）。

## [17.9.51] - 2026-12-13

### 字段轮转第 180 轮：核验东方财富 IPO 发行字段
- 以东方财富 IPO 官方页面、第一方字段标签、同提供方详情/日程/中签接口和 2026-12-08 留存 raw 路径审计，定案 37 条 IPO 完整来源路径。该来源未知路径由 79 降至 42，全库未知字段由 391 降至 354；不新增跨来源映射。
- 明确申购审核日期、网上/网下有效申购、配售、公告、中签号码与标志、北交所申购单位及每100股获利；注明元/万元、股/万股、百分数百分点及板块单位差异。APPLY_DATE_NUM、日期多义路径、仅有单例的倍数字段和分类码表缺失路径继续保持未知。
- 没有发现采集路径缺口。本轮仅进行只读 IPO 字段研究，没有运行正式采集或补采；盘中未启动补采。证据与逐项覆盖见[第 180 轮研究记录](docs/field_verification/research/20261213_unknown_field_rotation_round180.md)、[来源契约](docs/field_verification/adjudications/20261213_eventdc_ipo_semantics_round180.md)及样本交叉核对表。
- 更新每日运行卡：破解任务仅在当前指令明确允许时，才可于盘前/盘后针对缺口按原数据日单源补采；缺口不触发全量采集，盘中不得随意补采。
- 完整离线验收通过：语法 337 文件、mypy 306 文件、Black 318 文件，AxData/数据访问/字典同步/canonical contract/registry parity 闸门全部通过；pytest 为 1,987 passed、1 skipped、52 deselected、12 subtests passed（738.96 秒）。定向回归 12/12 通过；真实联网测试按默认规约排除。

## [17.9.50] - 2026-12-13

### 字段轮转第 179 轮：定案东方财富可转债详情字段
- 依据东方财富 110003/113712 可转债官方详情页、发行人公告和 2026-12-08 留存的 500 条原始记录，确认 27 条精确路径。主未知队列由 418 降至 391，可转债列表未知路径由 30 降至 3；不新增跨来源映射。
- 明确起息日、止息日、到期日、转股期、年度付息日、下一付息日和当前计息区间的区别；发行价与面值仍分开登记。全空的 `MARKET`、`CONVERT_STOCK_PRICEHQ` 和官方编码含义未明的 `BOND_COMBINE_CODE` 保持未知。
- 未运行采集或补采；归档响应路径完整，剩余三条是空值或未释义值，不是采集缺口。时段规则见[第 179 轮研究记录](docs/field_verification/research/20261213_unknown_field_rotation_round179.md)及[来源契约证据](docs/field_verification/adjudications/20261213_eventdc_convertible_detail_contracts_round179.md)。
- 完整离线验收通过：337 个文件语法检查、306 个源文件 mypy、318 个文件 Black、注册表双重 parity；离线测试 1987 passed、1 skipped、12 个子测试通过，52 个 `real_network` 用例按规约排除。首次验收发现 CLS `int`/`list` 搁置记录引用的整份注册表哈希因本轮新增路径而过期；逐项确认字段行未变后更新证据哈希，17 项目标审查测试及完整验收复跑通过。`git diff --check` 通过。

## [17.9.49] - 2026-12-13

### 字段轮转第 178 轮：定案东方财富可转债列表五条字段
- 通过东方财富可转债官方表格的精确 `data-field` 标签与项目 `RPT_BOND_CB_LIST` 原始路径对应，定案债券代码、债券简称、申购日期、申购代码和上市时间；不与正股字段、其他接口或来源建立映射。
- 审计 2026-12-08 留存的 500 条响应：前四项各 500 条非空，上市日期 499 条非空；保留一条空上市日期，不用其他日期填补。业务申购/上市日期不作为采集或行情数据日。
- 未知字段总数从 423 降至 418，其中 event_dc IPO 路径 79 条、可转债路径 30 条；其他未决字段继续留在队列。
- 注册表扩展改变了 CLS `int/list` 暂缓审阅引用的整文件哈希；逐项确认字段记录与其他证据未变后刷新哈希，保留原暂缓裁决和证据失效重开规则。
- 本轮证据、完整样本摘录和裁决见[第 178 轮报告](docs/field_verification/research/20261213_unknown_field_rotation_round178.md)、[来源契约记录](docs/field_verification/adjudications/20261213_eventdc_convertible_contracts_round178.md)及[500 条样本摘录](docs/field_verification/research/20261213_eventdc_convertible_contract_samples_round178.csv)。

## [17.9.48] - 2026-12-13

### 字段轮转第 177 轮：修复 event_dc IPO 采样范围并补齐字段登记
- `collect_event_dc()` 改用已存在的 `ipo_calendar_recent(40)`，并让该函数匹配东方财富官方页面的 `APPLY_DATE > 2010-01-01` 过滤和日期倒序。原例行采集按证券代码返回 20 条 1988–1993 年记录，近期 IPO 动态字段长期缺少有效值；本次不增加请求数，原始集合名和字段路径不变。
- 完整性审计新增独立的 IPO 与可转债数组路径抽取。2026-12-08 留存响应中 IPO 151 条路径、可转债 72 条路径；此前登记分别为 57 和 31。按精确 raw 路径补齐 135 条登记，其中 21 条依据东方财富官方页面/第一方脚本定案，另外 114 条保留 `unverified` 并附 raw 证据。未知队列从 309 增至 423，这是补齐真实响应路径后的准确覆盖数变化，不表示本轮破解倒退。
- 近期 IPO 样本和 `xglist.js` 核对确认预测价格/市盈率三档、网上申购上限预测、网上申报价格、北交所选定上市日期等第一方字段映射；可转债对应正股代码/简称、摘牌日、赎回公告日、登记日和赎回类型按页面/脚本映射定案。不建立跨来源映射。
- `PREDICT_ONFUND_UPPER` 暂不定案：页面将其用作顶格申购市值的预测补位，但原值与已公布市值存在量纲或刷新差异，尚不足以确认单位和计算规则。
- 复核 CLS `int/list` 两条暂缓目标的字段行、原始扫描及审计范围未受 event_dc 改动影响，刷新对应证据哈希；为新发现的 IPO `PE_TTM` 路径增加碰撞目标回归覆盖。
- 本轮研究见[第 177 轮记录](docs/field_verification/research/20261213_unknown_field_rotation_round177.md)、[来源契约裁决](docs/field_verification/adjudications/20261213_eventdc_ipo_recent_field_contracts.md)及[40 条近期 IPO 样本](docs/field_verification/research/20261213_eventdc_ipo_recent_sample_round177.csv)。
- 完整离线验收通过：语法 337 文件、mypy 306 文件、Black 318 文件；AxData、数据访问、字典同步、canonical contract、registry parity 闸门通过；pytest 为 1,987 passed、1 skipped、52 deselected、12 subtests passed（728.94 秒）。真实联网测试未运行。

## [17.9.47] - 2026-12-13

### 字段轮转第 176 轮：复核当前有效破解目标与重开证据
- 按碰撞器当前全历史筛选复核 36 个有效行情交易日、1,392 个字段和 2,233,446 个样本值。注册表投射身份中包括退役历史路径和恒空低信息列；完成样本及信息量筛选后，仅有 12 个数值型目标，其中全部已有有效暂缓审阅，当前活动目标为 0。
- 语义复核队列有 122 条低信息路径（30 条恒零、5 条恒空、87 条恒值），日期值候选为 0。未知字段主字典数量保持 309；未发现需更正的来源归属、日期资格或采集状态。
- 补充检索没有找到 KPH `HisDaBanList` 原始路径与官方字段的精确契约；仅见通用第三方涨停字段说明，不能解锁当前字段映射。最新合格来源样本数据日为 2026-12-11，相关 KPH、Sina 和 ZHB 证据已在此前轮次复核。
- 本轮没有可区分性采集缺口，因此不启动盘前/盘后补采；盘中不采集。详情见[第 176 轮审阅](docs/field_verification/research/20261213_unknown_field_rotation_round176.md)。

## [17.9.46] - 2026-12-13

### 字段轮转第 175 轮：隔离东财研报 qType 请求范围
- 针对东财 `report/list` 的 `qType=1` 风电设备样本进行只读定向核查：87 条记录的 `industryCode=1032`、`industryName=风电设备`；`emIndustryCode` 分布为 `101011` 86 条、`101009001001` 1 条，`orgType` 均为 `white`。
- 通过东财行业研报页确认 `hyid=1032` 对应风电设备；该页面分类不构成 `emIndustryCode` 的字段契约。`qType=1` 与项目历史采集的个股 `qType=0` 参数范围不同，不跨范围定案。两个 qType=0 字段继续暂缓，主字典和注册表不变，未知字段仍为 309。
- 记录定向样本与接口范围审查；未运行正式采集、健康检查或补采。详见[第 175 轮研究记录](docs/field_verification/research/20261213_unknown_field_rotation_round175.md)及[qType=1 样本表](docs/field_verification/research/20261213_reports_qtype1_industrycode_1032_round175.csv)。

## [17.9.45] - 2026-12-13

### 字段轮转第 174 轮：复核 KPL W8 `[50]` 大单净额线索
- 官方产品文章确认 KPL 大单净额随筛选门槛变化；固定版本第三方仓库把 W8 `[50]` 标为 300 万以上，但未提供其所称 `GetUserOptionB/Bind` 原始映射回包，无法独立复核。
- 审计两份历史 W8 回包共 50 行，全部为数值（26 非零、24 为零），每行宽 70；旧参考仅列至 `[62]`，`[63]`–`[69]` 尚未映射。更正旧报告将非零计数误称为“非空”，字段仍 `unverified / deferred`，日常未知队列保持 309。
- 同步修正 33 条 W8 路径的章节引用并重生成字段导航，避免主字典来源章节、来源参考和未知字段视图继续保留旧的“完整 63 字段”标题。
- 注册表文件哈希随章节索引更新而变化；确认差异只涉及 W8 section 标签后，刷新 2 条财联社暂缓记录的注册表证据哈希，避免无关目标因整文件哈希失配而重新进入碰撞。
- 未运行采集或补采；没有跨来源碰撞或主字典语义变更。详见[第 174 轮报告](docs/field_verification/research/20261213_unknown_field_rotation_round174.md)和[逐行样本表](docs/field_verification/research/20261213_kpl_w8_big_order_net_3m_samples_round174.csv)。
- 完整离线验收通过：语法 336 文件、mypy 305 文件、Black 317 文件；AxData、数据访问、字典同步、canonical contract、registry parity 闸门通过；pytest 为 1,985 passed、1 skipped、52 deselected、12 subtests passed（702.52 秒）。

## [17.9.44] - 2026-12-13

### 字段轮转第 173 轮：核验 KPH 板块排行原始槽与成分接口
- 经 KPH 限流器对开盘红历史接口执行 14 个只读查询；未运行项目采集器或补采。五个请求日的 250 条未包装排行行中，`[2]==[17]`、`[6]==[7]+[8]`、`[3]==[18]` 均逐行成立。第三方 `stock_count` 标签不能直接作为成分股数，资金字段的方向、单位和时间窗口仍未证实。
- 同提供方成分接口两板块返回数据的成交额合计与排行 `[5]` 只差 127/135 元，但接口没有可核验的实际数据日和服务端总数；同日历史重放的部分字段也与归档样本不一致。因此不将请求日期当来源日、不跨源聚合、不更新主字典。未知字段保持 309。
- 更新 KPH 字段目标审阅台账及 §12.10.7 证据提示；并刷新 12 条新浪期权审阅记录对共享字段参考文件的哈希，避免无关目标误重开。台账 311 条记录有效、0 条警告，未知队列 309/309 匹配暂缓记录。详见[第 173 轮研究记录](docs/field_verification/research/20261213_unknown_field_rotation_round173.md)及三份样本核对表。
- 完整离线验收通过：语法检查 336 个文件、mypy 305 个文件、Black 317 个文件；数据访问、字典同步、canonical contract 和 registry parity 闸门通过；pytest 为 1,985 passed、1 skipped、52 deselected、12 subtests passed。未运行真实联网测试。

## [17.9.43] - 2026-12-13

### 字段轮转第 172 轮：收敛当前活动目标
- 逐项复核 17 条活动未知路径：新浪期权缺项目 raw 路由、CLS 板块热度和新浪 `[33]` 缺能区分候选的新证据，CLS `int/list` 缺来源专属路径证据。保留 309 条字段为 `unverified`，不更新主字典释义；证据不足项均有明确重开条件，活动目标由 17 条降至 0。
- 对保留期 32 份 CLS raw/meta 递归核查 `int`、`list` 键和值；所有 CLS 来源状态为 `ok`、错误为 0，未发现命中。因采集只覆盖当前 CLS 路由，不将其标为 `disproved`。
- 未运行采集或补采。完整离线验收通过：语法 336 文件、mypy 305 文件、Black 317 文件、各架构/同步/registry 闸门通过；离线 pytest 为 1,985 passed、1 skipped、52 deselected、12 subtests passed。详见[第 172 轮研究记录](docs/field_verification/research/20261213_unknown_field_rotation_round172.md)和[CLS 路径扫描表](docs/field_verification/research/20261213_cls_schema_token_scan_round172.csv)。

## [17.9.42] - 2026-12-13

### 字段轮转第 171 轮：分解新浪 `[33]` 复合值
- 审核保留期内 33 份新浪收盘样本（660 条响应）；沪深 536 条 `D/H|数量|金额` 复合值均满足第二段 × 已验证当前价 `[3]` = 第三段，北交所另有 66 条数值型响应。该关系只约束数值结构，不足以定义字段业务范围或 `D/H` 标记；主字典未知字段保持 309。
- 新增逐条可复核的 [新浪 `[33]` 组件检查表](docs/field_verification/research/20261213_sina_hq33_components_round171.csv) 和[第 171 轮研究记录](docs/field_verification/research/20261213_unknown_field_rotation_round171.md)。未采集或补采。

## [17.9.41] - 2026-12-13

### 字段轮转第 170 轮：全历史碰撞并修复 KPL 暂缓路径映射
- 全历史复核覆盖 36 个行情交易日、1,392 个字段和 2,233,446 条样本值；无符合碰撞门槛的新候选，主字典未知字段保持 309。新浪 `[33]` 的沪深字符串与北交所数值结构不同，现有证据不足以定案。
- 修复 `市场源(market_sources)::col_11` 的暂缓审阅未匹配运行时 `market_sources.raw_columns.col_11` 的问题，并增加精确路径回归；未采集或补采。
- 详见[第 170 轮总结](docs/field_verification/research/20261213_unknown_field_rotation_round170.md)及[全历史碰撞报告](docs/field_verification/collision_research_20261213/exploratory/20261213/round170_final/20261213_collision_report.md)。

## [17.9.40] - 2026-12-12

### 字段轮转第 169 轮：复核 KPH HisDaBanList 五字段并修复碰撞资格边界
- KPH 五字段在 11 个合格收盘数据日、1,014 个唯一股票日上均无可区分的语义候选；保持 `unverified`，按证据条件暂缓重复碰撞，未知字段仍为 309。未进行盘中补采或跨提供方碰撞。
- 修复退役路径别名对当前身份/覆盖的误抑制、KPH 不完整分页快照进入覆盖统计、目标与候选来源谱系诊断混淆三处问题。补充回归并将覆盖算法版本升级到 3。
- 记录见[第 169 轮总结](docs/field_verification/research/20261212_unknown_field_rotation_round169.md)及[碰撞报告](docs/field_verification/collision_research_20261212/exploratory/20261212/round169_reopened_final/20261212_collision_report.md)。

## [17.9.39] - 2026-12-12

### 字段轮转第 168 轮：补采并复核最新 ZHB tipinfo 空列
- 发现 12-08 采集目录中的 ZHB 实际日期为 12-07；按周六休市数据日规则，仅补采 ZHB 最新有效包，目标日和来源日均为 12-11，20/20 样本成功。没有将最新包倒填到 12-08。
- 新 ZHB 包共 5,660 条 tipinfo 记录，`[17]`、`[18]` 仍全空；两字段保持 `unverified` 和 `deferred`，未知字段仍为 309。12-08 至 12-10 的 ZHB 日期包仍缺失，未声称历史缺口已补齐。
- 增加回归检查，核对补采日期、来源状态、文件结构和字段空值。详见[第 168 轮记录](docs/field_verification/research/20261212_unknown_field_rotation_round168.md)。

## [17.9.38] - 2026-12-12

### 字段轮转第 167 轮：复核 ZHB tipinfo 两个恒空列
- 对保留期全部 36 份本地 ZHB 原始包逐行检查 `tipinfo.dat`，覆盖 203,625 条记录；`[17]`、`[18]` 均全空，且未找到能对应原始列号的官方契约。两字段保持 `unverified`，证据化暂缓重复猜测，未知字段仍为 309。
- 结论不外推至 2026-12-07 之后的样本，也不把恒空解释为永久保留列。本轮未采集或补采；后续补采仅在盘前或盘后进行。详见[第 167 轮记录](docs/field_verification/research/20261212_unknown_field_rotation_round167.md)。
- 新增回归检查，验证逐包计数、列结构、空值状态和目标审阅闭环。

## [17.9.37] - 2026-12-12

### 字段轮转第 166 轮：核验新浪期权报价字段路径
- 新浪官方期权页显示买量、买价、最新价、卖价和卖量及 2026-12-11 收盘样本；但项目没有对应期权 raw 路径，生产代码也未接入期权采集，单次原始行情查询返回 Forbidden，故无法把页面值绑定到注册表路径。
- 五个字段继续保持 `unverified`，目标暂缓等待官方路径契约或可合规获取的同合约 raw 样本；不修改主字典或采集路由。未知字段仍为 309。本轮不进行采集或补采。
- 增加回归检查，防止页面标签被误当作项目 raw 映射或定案。详见[第 166 轮记录](docs/field_verification/research/20261212_unknown_field_rotation_round166.md)。

## [17.9.36] - 2026-12-12

### 字段轮转第 165 轮：核验新浪北交所 `[36]` 的股本候选
- 将 2026-12-11 新浪收盘 `[36]` 值与两家公司 2026-09-30 三季报的总股本、无限售股份数作候选对照，未发现直接数值匹配。季报与行情日不同且未核对期间股份变动，因此只作候选筛查，不作为排除或语义定案。
- 更新既有目标审阅证据，字段仍为 `unverified` 且继续暂缓；不修改主字典、不采集或补采。未知字段仍为 309。详见[第 165 轮记录](docs/field_verification/research/20261212_unknown_field_rotation_round165.md)。
- 增加回归检查，确认该字段继续受最新有效审阅证据约束。

## [17.9.35] - 2026-12-12

### 字段轮转第 164 轮：暂缓无保留期路径命中的 KPL 历史身份
- 将 103 条未验证的 `开盘啦(kpl)` 历史身份加入目标暂缓台账，逐项核对当前状态与既有路径扫描结果；保留字典身份和 `unverified` 状态，不作语义定案或退役。未知字段仍为 309。
- 没有运行采集或补采。缺失样本只有在确有必要时才安排盘前或盘后补采，盘中不启动。详见[第 164 轮记录](docs/field_verification/research/20261212_unknown_field_rotation_round164.md)。
- 增加回归检查，确认 103 条记录均有效暂缓且身份无遗漏或重复。

## [17.9.34] - 2026-12-12

### 字段轮转第 163 轮：清理 market_sources 未限定根路径身份
- 对保留期 32 份 `raw_market_sources.json` 做完整键路径扫描；29 份来源成功且错误数为零的完整归档中，`amplitude` 与 `sector` 均没有根键或任何响应键路径。另 3 份因缺少错误计数或采集不完整而不纳入完整样本结论。
- 将仅限 `市场源(market_sources)::amplitude` 和 `::sector` 的历史未限定身份标为 `disproved / retired_legacy_path`，未知字段由 311 降至 309。没有将 FTShare、KPL、同花顺或东财的同名字段映射到这两条聚合路径。
- 只审计本地 raw/meta 结构；没有采集、补采、数值碰撞或来源数据日推断。详见[第 163 轮记录](docs/field_verification/research/20261212_unknown_field_rotation_round163.md)与[裁决证据](docs/field_verification/adjudications/20261212_market_sources_legacy_root_paths.md)。

## [17.9.33] - 2026-12-12

### 字段轮转第 162 轮：修正 CLS 样本时点并保留定案门槛
- 将 R154 九条 CLS 候选样本的捕获时刻统一改用各自 raw 的 `evaluated_at`，修正四条被后续目录级采集时间误标的阶段；澄清 manifest 日期列来自候选封装而非 CLS 响应，并修正 R154 官方响应的记录时点。
- 对四份留存候选快照和一份已归档的官方 CLS 响应进行 22 组板块排名稀疏对照。第三方客户端说明提供待检验假设，但官方页面针对个股热榜，无法证明板块热度接口的字段口径；`rank_change`、`is_new` 继续未知。未知字段仍为 311。
- 未运行采集或补采；更新研究记录与审计表。[第 162 轮记录](docs/field_verification/research/20261212_unknown_field_rotation_round162.md)

## [17.9.32] - 2026-12-12

### 字段轮转第 161 轮：修正研究型字段的暂缓身份
- 将六条 KPL W8 暂缓记录统一为主字典完整身份 `开盘啦(kpl_w8)::字段路径`。该研究路由没有生产运行时别名，旧的 `kpl_w8.*` 审阅键无法匹配全量字典盘点 helper 中的字典身份；不新增运行时来源别名、不改变 KPL 来源边界。详见[第 161 轮研究记录](docs/field_verification/research/20261212_unknown_field_rotation_round161.md)。
- 纠正第 159、160 轮报告及摘要中由全量字典表解析产生的 active/deferred 数字；该表含研究型和无运行时路径身份，不能代表碰撞器运行时目标。未知字段总数仍为 311；不改变任何释义或状态。
- 添加回归检查，确认六条 W8 暂缓记录均匹配对应的完整字典身份。未运行采集或补采。

## [17.9.31] - 2026-12-12

### 字段轮转第 160 轮：审计 ELTDX 裸字段路径
- 按保留期边界扫描当前工作区 31 份 ELTDX raw：`Count`、`key`、`relatecolumn`、`token`、`value` 均无精确键路径；五项继续保持未验证并转入证据链接暂缓。未知总数仍为 311。
- 通过 ELTDX F10 新闻单股休市样本观察到 `relatecolumn` 为空或承载逗号分隔数字 ID；缺少官方 ID 映射，未写入主字典。逐批 raw/meta 哈希与日期资格见[结构审计清单](docs/field_verification/research/20261212_eltdx_bare_path_coverage_round160.csv)及[第 160 轮研究记录](docs/field_verification/research/20261212_unknown_field_rotation_round160.md)。
- 将 ELTDX 依赖由 3.3.2 升至 3.3.8，以获得服务器统计重复记录去重、冲突行隔离和诊断；本项目逐股采集，预期改善单股/单表容错，不宣称缩短总采集时间。未调整采集路由、限流、日期或缓存契约。
- 没有运行每日采集或行情补采；后续缺失样本仅在盘前或盘后补采，盘中不启动。
- 完整离线验收通过：语法、mypy、Black、各同步/契约闸门通过；离线测试 1972 passed、1 skipped、52 deselected、12 subtests passed。

## [17.9.30] - 2026-12-12

### 字段轮转第 159 轮：复核新浪北交所扩展槽
- 仅在周末非交易时段补采新浪，取得 2026-12-11 数据日 20/20 完整样本；将 32 个既有合格批次与新批次合并审计为 66 条北交所行。
- 新浪 `[33]` 对照官网 TTM 市盈率后出现同日反例，保持未验证且不猜测其他含义；四个恒定扩展槽 `[34]`、`[35]`、`[37]`、`[38]` 暂缓重复破解。主字典仍为 311 个未知字段。
- 逐批 raw/meta 哈希见[轮转审计表](docs/field_verification/research/20261212_sina_extension_slots_round159.csv)，官网观察与样本日期见[公开网页核验记录](docs/field_verification/adjudications/public_web/20261212_public_web_research.md)，方法与目标处置见[第 159 轮研究记录](docs/field_verification/research/20261212_unknown_field_rotation_round159.md)。

## [17.9.29] - 2026-12-12

### 字段轮转第 158 轮：补齐 Fuyao 竞价基准来源日期
- 竞价基准适配器新增完整信封接口，旧列表返回保持兼容；采集单元仅在响应 `data.date` 与请求交易日完全一致时记录来源日期，避免把竞价响应组装时间或其他 Fuyao 路由日期误作数据日。
- 对保留期 32 批 Fuyao raw 全树审计后，将 18 个无精确路径证据的未知身份转为证据链接暂缓；不改主字典，未知队列仍为 311 项。
- 逐批 raw/meta 哈希、候选键值命中和接口日期元数据审计见[第 158 轮研究记录](docs/field_verification/research/20261212_fuyao_unknown_path_coverage_round158.md)。

## [17.9.28] - 2026-12-11

### 字段轮转第 157 轮：修复目标筛选与覆盖缓存失效
- 目标审阅现在按已确认来源别名和规范化完整路径匹配注册表身份与运行时字段；更新日期较新的 `active` 审阅可重新开放目标，避免已搁置字段因命名差异反复进入主攻。
- 字段覆盖缓存加入注册表、来源谱系、日期策略、保留边界及算法版本指纹。对撞前自动从保留期 raw/meta 重建缺失或过期缓存；刷新失败时跳过旧缓存并明确告警。
- 全历史对撞刷新 35 个缓存，失败 0、过期注册表状态 0。新浪北交所 `[36]` 覆盖 32 个来源日期、两只证券；每个日期两证券的值均相同，且仅有 3 组官方契约锚对照、无匹配。没有足够独立证券样本或精确官方槽位定义，保持未验证并登记重开条件；主字典未知数不变。
- 证据及 SHA-256 见[第 157 轮研究记录](docs/field_verification/research/20261211_collision_target_alias_cache_round157.md)。

## [17.9.27] - 2026-12-11

### 字段轮转第 156 轮：纠正新浪北交所槽位与字段身份范围
- 审计 32 个成功批次、640 条新浪行情记录：沪深常规响应 34 槽，北交所 920 代码响应 39 槽。登记新浪 `[34]`–`[38]` 为未验证字段；恒定/恒零槽暂缓破解，变化槽 `[36]` 留作后续分析。
- 修正位置型字段提取只读取表格首列，避免新浪说明文字中的腾讯 `[58]/[59]` 进入新浪字段清单；撤销两条误登记新浪路径，保留腾讯原字段。
- 撤回新浪 `[33]` 的无市场限定“逐笔成交串”释义，保留沪深历史证据并将同号北交所数值列为未解路由变体；未创建新映射或猜测定义。
- 让字段注册视图和完整性审计跳过已裁定非字段身份，同时保留 `source_fields` 历史审计与 parity 记录。日常待破解队列由 307 调整为 311。
- 研究证据与逐批 SHA-256 清单见[第 156 轮审计](docs/field_verification/research/20261211_sina_quote_schema_boundary_round156.md)。

## [17.9.26] - 2026-12-11

### 字段轮转第 155 轮：定案百度日 K 收盘均线
- 以 600519 的 2,001 条百度日 K 响应复算 `ma5avgprice`、`ma10avgprice`、`ma20avgprice`；1,997、1,992、1,982 个有效窗口全部吻合，未知字段由 310 降至 307。结论仅确认百度来源内的 N 日 `close` 简单移动平均，不创建跨源映射。
- 固化逐日审计 CSV、压缩公式账本和裁决记录；记录原始 HTTP 正文未保留及后续响应未通过解析的限制。
- 保持百度源 `pending_validation` 且不加入日常采集；将探测代码和说明中的“字段待破解”改为“语义已确认、接口仍只作研究探测”。
- 完整回归发现注册表重复投影会把财联社来源显示名恢复成旧简称；修正映射并加回归断言，保留第 154 轮的矩阵身份。

## [17.9.25] - 2026-12-11

### 字段轮转第 154 轮：拆分 CLS 板块路径并校正矩阵投影
- 按完整接口路径拆分 CLS 风口、热度和轮动字段。14 条精确路径中 12 条经官方响应映射及同源样本核验后定案；`get_sector_heat[].rank_change`、`get_sector_heat[].is_new` 保留未知。日常未知路径由 317 降至 310。
- 明确轮动 `change` 按百分数表示；`cur_heat` 仅确认是 CLS 热度值，未推测公式；`catalyst` 为 CLS 编辑解读文本，不当作已证实因果。
- 为 `retired_legacy_path` 后遗留的字段矩阵映射增加来源契约投影对齐裁决，并统一 `财联社(cls)` 的矩阵显示名。将 E3 证据重放与独立字段矩阵 parity 分开校验，避免投影变动误报为 155 条历史定案损坏。
- 未调整采集、缓存或报告消费者。证据和逐字段边界见[第 154 轮复核](docs/field_verification/research/20261211_cls_sector_routes_round154.md)。

## [17.9.24] - 2026-12-11

### 字段轮转第 153 轮：补查 Push2 `f2` 的官方请求上下文
- 下载东方财富官网生产 `vendor.js` 并验证其普通行情项 4 将 `f2` 映射为“最新价”，请求形态为 `stock/get?invt=2&fltt=1`；此定义不能直接证明项目 `fltt=2` 全字段响应中未出现的 `f2`。
- 官方脚本未给出十档上下文的 `f1/f2` 直接映射；第三方逆向资料提出买十价量解释，但不作为官方契约。保留 `东财-push2(stock/get)::f2` 未验证，记录精确请求上下文重开条件；未知字段数量保持 317。
- 未请求东财行情接口，未修改采集、限流和主字典。证据见[第 153 轮复核](docs/field_verification/research/20261211_push2_f2_official_context_round153.md)。

## [17.9.23] - 2026-12-11

### 字段轮转第 152 轮：核实 Push2 `f2` 缺席与十档请求范围
- 审计保留期内 30 个 `stock/get` 归档，11 批完整成功样本的 220 条记录均由同记录 `f86` 确认来源数据日；当前 `fltt=2` 响应没有 `data.f2`。
- 公开逆向资料提示 `f1/f2` 可能属于 `fltt=1` 十档盘口扩展，但不是东财字段合同。保留 `东财-push2(stock/get)::f2` 为未验证，不错误退役或沿用其他接口的 `f2` 释义；暂缓重复分析当前样本。
- 未运行东财接口请求，未修改采集参数、限流或主字典；日常未知路径保持 317。证据见[第 152 轮研究](docs/field_verification/research/20261211_push2_f2_l2_capture_scope_round152.md)、[逐批清单](docs/field_verification/research/20261211_push2_f2_manifest_round152.csv)及[逐股样本](docs/field_verification/research/20261211_push2_f2_samples_round152.csv)。

## [17.9.22] - 2026-12-11

### 字段轮转第 151 轮：将 SSE `sse_raw` 归类为项目输出
- 沿调用链确认 `沪深交易所::sse_raw` 由项目把上交所响应的 `fileContents` 列表以换行符拼接生成；它不是上游响应中的独立业务字段。将该精确路径移出未知字段队列，原始输出仍保留。
- 保留期内仅有 1 个合格 `raw_exchange` 样本（2026-12-04，收盘、成功、零错误），其中 `sse_raw` 为空字符串；不对非空正文内容作语义推断。日常未知字段数由 318 降至 317。
- 未改采集、限流、来源日期或其他来源字段。证据见[第 151 轮审计](docs/field_verification/research/20261211_exchange_sse_raw_round151.md)、[样本清单](docs/field_verification/research/20261211_exchange_sse_raw_manifest_round151.csv)和[路径裁决](docs/field_verification/adjudications/20261211_exchange_sse_raw_project_output.md)。

## [17.9.21] - 2026-12-11

### 字段轮转第 150 轮：核定 KPL 板块代码并清理旧聚合路径
- 基于保留期内 32 个 KPL 成功批次，确认 `raw_columns.col_19` 是 `DailyLimitPerformance` 的板块代码；2,426 条非空值与同一响应行的 `sector_code` 完全一致。公开逆向文档提供 row[19] 标签，官方页面仅佐证板块/题材语境；未推断分类体系，也未使用 KPH 值。
- 退役不再生产的 `市场源(market_sources)::sector_code` 旧身份，保留原状态快照；当前数据继续由独立 KPL 路由采集。日常未知字段数由 319 降至 318，无采集器或限流改动。
- 修正 E3 释义修订后旧 `source_field_addenda` 投影未同步的问题，避免注册表 parity 仍引用修订前定义。
- 证据见[第 150 轮研究](docs/field_verification/research/20261211_market_sources_sector_code_round150.md)、[逐批清单](docs/field_verification/research/20261211_market_sources_sector_code_manifest_round150.csv)、[结构审计](docs/field_verification/research/20261211_market_sources_sector_code_audit_round150.json)及[旧路径裁决](docs/field_verification/adjudications/20261211_market_sources_sector_code_legacy_path.json)。

## [17.9.20] - 2026-12-11

### 字段轮转第 149 轮：校正 `market_sources::status` 路径身份
- 全树扫描保留期内 32 批 `raw_market_sources`：精确业务响应路径为 `cls_market_emotion.up_down_dis.status`，同名 `status` 还出现在项目生成的候选探测元数据中；旧的未限定路径无法唯一表示字段。
- 将旧 `市场源(market_sources)::status` 退役为 `disproved / retired_legacy_path`，保留原状态快照；把精确响应路径作为 `unverified / runtime_path_unregistered` 加入主字典。30 个合格采集批次全部为布尔 `true`，公开文档未定义该子键，故维持未知并暂缓重复猜测；日常未知路径数仍为 319。
- 证据见[第 149 轮研究](docs/field_verification/research/20261211_market_sources_status_round149.md)、[逐批清单](docs/field_verification/research/20261211_market_sources_status_manifest_round149.csv)、[结构审计](docs/field_verification/research/20261211_market_sources_status_audit_round149.json)和[路径裁决](docs/field_verification/adjudications/20261211_market_sources_status_legacy_path.json)。本轮没有采集或推断来源数据日。

## [17.9.19] - 2026-12-11

### 字段轮转第 148 轮：排除 `market_sources::reason` 元数据路径
- 审计保留期内 32 批 `raw_market_sources`，其中 29 批满足成功、零错误及目录日期一致条件；完整响应树中 `reason` 响应键和精确字符串值均为零命中。5 次同名键命中仅位于采集器自写的 `__source_meta__.levistock_daily_candidate.reason`。
- 仅将 `市场源(market_sources)::reason` 从 `unverified` 裁定为 `disproved / not_field_schema_token`；其他来源的同名字段保持不变，日常未知字段数由 320 降至 319。本轮不采集、不补采，也不推断来源数据日期。
- 证据见[第 148 轮报告](docs/field_verification/research/20261211_market_sources_reason_round148.md)、[逐批清单](docs/field_verification/research/20261211_market_sources_reason_manifest_round148.csv)、[结构审计](docs/field_verification/research/20261211_market_sources_reason_audit_round148.json)及[裁决记录](docs/field_verification/adjudications/20261211_market_sources_reason_nonfield_path.json)。

## [17.9.18] - 2026-12-11

### 字段轮转第 147 轮：审查 KPL 板块 `col_11`
- 将 25 批 Type=1 实时响应与 5 批日期确认的 Type=5 历史响应分开检查；保留 600 行槽位核对和逐批 raw/meta 哈希。Type=1 样本来源日期未确认，Type=5 按项目规则不继承 Type=1 字段裁决。
- `市场源(market_sources)::col_11` 缺少官方精确列义；第三方解析器也标为待定，直接“大单净额/成交额”候选未通过同路由样本检查。保持未验证并登记暂缓，未知路径总数仍为 320；本轮未采集数据。
- 证据见[第 147 轮研究](docs/field_verification/research/20261211_kpl_col11_round147.md)、[采集清单](docs/field_verification/research/20261211_kpl_col11_manifest_round147.csv)和[逐行样本](docs/field_verification/research/20261211_kpl_col11_samples_round147.csv)。

## [17.9.17] - 2026-12-11

### 字段轮转第 146 轮：复核 KPL 最大封单路由
- 公共 KPL 逆向文档把 `a=DailyLimitPerformance` 的 row[7] 标为“最大封单”，但其历史请求使用 `c=HisHomeDingPan`；项目历史采集代码使用 `host=his`、`c=HomeDingPan`。虽然留存的 2,426 条 raw 行副本均与项目 row[7]/col_07 提取相符，仍缺路由契约等价证据，不能直接定案。
- `开盘啦(kpl_limit_up_detail)::max_seal` 保持未验证；日常未知路径仍为 320。本轮不改采集代码或样本，不运行采集；将路由等价列为继续核验条件。
- 证据见[第 146 轮研究](docs/field_verification/research/20261211_kpl_max_seal_round146.md)。

## [17.9.16] - 2026-12-11

### 字段轮转第 145 轮：来源内定案 KPL `seal_amount`
- 开盘啦官方产品说明将连板梯队“封单金额”明确作为涨停强度观察项。保留期 32 个合格 KPL 来源日、2,456 条 `DailyLimitPerformance` 记录中，`seal_amount` 全部为正且不超过同一行 `max_seal`；2,426 条有原始位置副本的记录与 `row[6]` / `col_06` 逐值对应。2026-12-04 长华集团一条同产品 KPL W8 路线值与已核定封单金额精确匹配。
- 将 `开盘啦(kpl_limit_up_detail)::seal_amount` 定义为 KPL 涨停明细封单金额，单位元；不推断采样时点/计算口径，也不创建跨来源映射。日常未验证路径由 321 降至 320；`max_seal` 保持未知。
- 同批复核修正 R144 的旧版 metadata 描述：2026-10-19 缺少 `n_error` 键，但 `status=ok`、`ok=true` 且数据日字段一致；已在 KPL `zt_time` 当前 E3 证据中补记，不改变其定义或日期见证范围。未运行采集。
- 证据与边界见[第 145 轮研究](docs/field_verification/research/20261211_kpl_seal_amount_round145.md)、[采集清单](docs/field_verification/research/20261211_kpl_seal_amount_capture_manifest_round145.csv)、[逐条样本](docs/field_verification/research/20261211_kpl_seal_amount_samples_round145.csv)和[裁决记录](docs/field_verification/adjudications/20261211_kpl_seal_amount_round145.json)。

## [17.9.15] - 2026-12-11

### 字段轮转第 144 轮：来源内定案 KPL `zt_time`
- 开盘啦官方复盘说明列出“涨停时间”要素；保留期内 32 个来源日的 2,456 条 KPL `DailyLimitPerformance` 样本均为 Unix 秒，转换后的北京时间日期与逐批确认的来源日一致，且落在 A 股交易时段；有原始位置副本的 2,426 条均逐值对应 `row[4]` / `raw_columns.col_04`。
- 将 `开盘啦(kpl_limit_up_detail)::zt_time` 定义为 KPL 涨停时间戳（Unix 秒，UTC+8 显示），不推断首次/末次触板口径，不与 KPH 或其他来源建立映射。日常未验证路径从 322 降至 321；未运行采集。
- 同步将该时间戳的同记录日期见证从旧的“仅日期证据”切换为注册表已验证语义，并调整相应回归，继续限定同证券、同交易日键和同采集目录。
- 证据及边界见[第 144 轮研究](docs/field_verification/research/20261211_kpl_zt_time_round144.md)、[采集清单](docs/field_verification/research/20261211_kpl_zt_time_capture_manifest_round144.csv)、[逐条样本](docs/field_verification/research/20261211_kpl_zt_time_samples_round144.csv)和[裁决记录](docs/field_verification/adjudications/20261211_kpl_zt_time_round144.json)。

## [17.9.14] - 2026-12-11

### 字段轮转第 143 轮：来源内定案 KPL `main_inflow`
- 以 KPL `DailyLimitPerformance` 同接口、日期合格的 32 个采集日和 2,456 条记录，确认 `开盘啦(kpl_limit_up_detail)::main_inflow` 为个股主力净额、单位元；全部记录满足净额等于主力买入额与主力卖出额之和，2,430 条非零记录无反例，2,426 条保留原始行的样本逐值对应 `row[8]` / `raw_columns.col_08`。
- 定案限定于 KPL 精确来源路径，不使用 KPH、东财或第三方仓库作语义证据，不推断 KPL 主力分类算法。日常未验证路径从 323 降至 322；未运行采集。
- 证据与逐条样本见[第 143 轮研究](docs/field_verification/research/20261211_kpl_main_inflow_round143.md)、[采集清单](docs/field_verification/research/20261211_kpl_main_inflow_capture_manifest_round143.csv)和[裁决记录](docs/field_verification/adjudications/20261211_kpl_main_inflow_round143.json)。
- 修复 registry parity 对“撤回旧释义后再以新来源内证据重新定案”的历史状态校验：保留原撤回快照，并仅在当前有效的后续裁决证据明确关联时允许其覆盖；新增回归测试。

## [17.9.13] - 2026-12-11

### 字段轮转第 142 轮复核：撤回过度定案并隔离跨提供方映射
- 复核发现 58/58 的 KPH 同日异路吻合只能证明路线对应线索，不能证明业务释义、单位或接口可替代。`HisLimitResumption` 的 `[8]`、`[12]`–`[15]` 恢复为未验证；原始配对表和摘要保留为审计材料。
- 撤回 8 条以数值对照建立的 KPH–KPL / 东财–KPL 活动映射；另将仅由跨来源对照支持的 5 条 KPH 裸路径释义、1 条 `industry_id` E3 定案和 5 条 KPL 字段释义恢复为未验证。5 条 KPL 路径是 `zt_time`、`max_seal`、`seal_amount`、`main_inflow`、`turnover_real`；其完整采集身份保留，当前语义和单位清空并重新进入破解目标。6 条有来源内或官方锚点支撑的 KPH 定义改为来源本地表述。详见[KPH 更正记录](docs/field_verification/adjudications/20261211_kph_route_evidence_correction.md)和[KPL 更正记录](docs/field_verification/adjudications/20261211_kpl_cross_provider_semantics_correction.md)。
- KPL `amount` 仍由 TDX/ZHB Amount 官方定义锚的 12 组同日样本支持；仅将当前释义收窄为 KPL `DailyLimitPerformance` 当日成交额，保留人民币元单位，不据此建立来源替代关系。KPL `zt_time` 业务释义保持未验证；单独保留 22 个归档日、1,259/1,259 行与目录目标数据日吻合的日期部分证据，明确响应 `trade_date` 是由 `zt_time` 派生、不能重复计为独立印证，并把同一行日期继承绑定到本轮更正记录哈希。为待重验路径登记重开条件，并从矩阵移除 9 条 KPH、4 条 KPL 过时语义配对；另退回一条误投影为矩阵 `zt_time` 的旧 KPL 补录。字段矩阵为 2,153 个字段 / 2,423 条配对 / 209 个多源字段。
- 当前日常未验证路径为 323；本轮未运行采集。历史 KPH/KPL 数值相等仅作为路线研究线索，不参与跨来源碰撞或字段语义定案。

## [17.9.12] - 2026-12-10

### 字段轮转第 141 轮：暂缓 KPL W8 `speed` 路径
- 复核 2026-10-15 至 2026-12-08 的 35 个交易日全历史碰撞；当前自动候选为 0。随后独立审查 KPL W8 `speed`：两份历史响应共 50 行均有变化值，但官网没有 W8 `[9]` 的字段路径、公式、单位或窗口定义；第三方槽位表仅作定位线索。
- `开盘啦(kpl_w8)::speed` 保持 `unverified` 并按可重开条件暂缓；没有更新主字典。日常未验证路径仍为 305。详见[第 141 轮研究](docs/field_verification/research/20261210_unknown_field_rotation_round141.md)及[逐行样本表](docs/field_verification/research/20261210_kpl_w8_speed_samples_round141.csv)。

## [17.9.11] - 2026-12-10

### 字段轮转第 140 轮：暂缓 KPL 三条响应封套 `ttag` 路径
- 复核保留期 31 个目录的三个 KPL 精确响应路径：93 个路径/目录检查单元中 92 个返回数值 `ttag`。公开示例未定义其语义或单位；14 组逐接口耗时配对也不能证明它等于客户端总耗时，因此三条路径保持未验证并登记暂缓。
- 主字典未验证路径仍为 305；本轮不减少未验证字段数，三条精确路径新增暂缓记录。补全逐接口时间与 raw/meta 哈希审计表，详见[第 140 轮记录](docs/field_verification/research/20261210_kpl_ttag_response_envelope_round140.md)。

## [17.9.10] - 2026-12-10

### 字段轮转第 139 轮：定案 KPL W8 两个封单路径
- 对开盘啦 W8 `row[][28]` 与 `row[][29]` 定案为收盘封单金额和日内最大封单金额（单位元）。两批历史 Type=0 响应共 50 行、27 只股票，与逐日公开 OHLC 全量配对；字段的零值/正值状态各自与收盘封板、日内触板模式 50/50 相符。适用范围仅限该历史请求路径，不外推其他 Type 或采样时点，也不新增字段映射。
- 修正 W8 适配器注释：参考表列 63 项，留存原始响应每行有 70 个槽位。日常待破解队列由 307 降至 305。详见[第 139 轮记录](docs/field_verification/research/20261210_unknown_field_rotation_round139.md)及[逐行审计表](docs/field_verification/research/20261210_kpl_w8_seal_fields_round139.csv)。

## [17.9.9] - 2026-12-10

### 字段轮转第 138 轮：定案 KPH 历史涨停时间路径
- 为 KPH `GetPlateInfo_w38/HisLimitResumption` 的完整路径 `StockList[][6]` 定案“涨停时间 / Unix 秒”。归档完整响应 68/68 行日期符合，和项目自身 KPH 历史路径的 58 组同股同日样本 58/58 精确一致；不推断首次/末次封板口径，不使用 KPL 数据。其余近邻字段仍待 KPH 精确字段证据。
- 逐行样本和边界见[第 138 轮记录](docs/field_verification/research/20261210_unknown_field_rotation_round138.md)及[样本审计表](docs/field_verification/research/20261210_kph_his_limit_resumption_limit_time_samples_round138.csv)。未验证总数维持 427，日常待破解队列 307。

## [17.9.8] - 2026-12-10

### 字段轮转第 137 轮：补充复核 ZHB `tipinfo.dat` 恒空列
- 按文件名数据日扫描保留期内 36 个 ZHB 压缩包、203,625 条 `tipinfo.dat` 记录；原始列 `[17]`、`[18]` 均无非空值。两字段保持 `unverified` 和低信息暂缓，不推测含义、不改变采集或注册表状态。
- 逐包日期、行宽、行数及 SHA-256 见[归档审计表](docs/field_verification/research/20261210_zhb_tipinfo_17_18_current_archive_audit_round137.csv)，结论见[第 137 轮记录](docs/field_verification/research/20261210_unknown_field_rotation_round137.md)。

## [17.9.7] - 2026-12-10

### 字段轮转第 136 轮：暂缓无 raw 观测的 Push2 字段
- 按 7 个日期合格、20 股/批的 Push2 raw 记录复核 50 条未知路径；40 条在 140 个证券日记录中无响应键，保持 `unverified` 并加入有重开条件的目标搁置台账。
- 另 10 条为恒定值且已在此前搁置；本轮未猜测含义，也未改变采集逻辑。日常未验证总数保持 307。
- 详见[第 136 轮记录](docs/field_verification/research/20261210_unknown_field_rotation_round136.md)。

## [17.9.6] - 2026-12-10

### 字段轮转第 135 轮：收敛 KPL 旧标签与复合采集路径
- 将 7 条 `开盘啦(kpl)` 裸字段身份收敛到唯一的 `market_sources` KPL 精确路径；另退役 `list` 响应容器身份，并纠正 `time` 的旧 KPL 归属。既有精确字段定义保留，不新增跨来源映射。
- 明确 `stock_changes_8201` 子接口来自 Eastmoney Push2EX；适配器生成的 `date` 仍不作为来源日期证据。
- 日常未验证路径由 316 条降至 307 条；其余 103 条 KPL 历史候选无保留期 raw 命中，继续待新证据。详见[第 135 轮记录](docs/field_verification/research/20261210_unknown_field_rotation_round135.md)。

## [17.9.5] - 2026-12-10

### 字段轮转第 134 轮：退役六条未限定 KPL 旧身份
- 复核 32 个保留期采集批次的 raw 路径与来源状态，确认 `color`、`errcode`、`info`、`status`、`turnover`、`value` 六条旧身份不能唯一归属到 KPL 精确业务路径；将旧身份退出默认破解队列，不改精确路径的语义，也不跨来源映射。
- 日常未验证路径从 322 条降至 316 条。路径清单、归档哈希与裁决依据见[身份裁决](docs/field_verification/adjudications/20261210_kpl_unqualified_legacy_paths.md)及[第 134 轮记录](docs/field_verification/research/20261210_unknown_field_rotation_round134.md)。

## [17.9.4] - 2026-12-10

### 字段轮转第 133 轮：退役歧义 KPL 历史身份
- 审计保留期内的 KPL/市场聚合响应路径，确认旧 `开盘啦(kpl)::code` 与 `vol_ratio` 无法唯一映射到单一业务接口；将两条旧身份从默认破解队列退役，不转移或否定具体路径的语义。
- 补记曾误归属到旧 `kpl::code` 的 W8 证据撤回；保留独立 W8、KPL 明细和精选板块身份。`kpl_w8.lead_count` 仍未验证，并登记新证据重启条件。
- 日常未验证路径由 324 条降为 322 条。详见[第 133 轮记录](docs/field_verification/research/20261210_unknown_field_rotation_round133.md)。

## [17.9.3] - 2026-12-10

### 字段轮转第 132 轮：修正来源状态误冲突
- 修复 `⚠️` 待破解标记未被注册表提取器识别的问题；按完整来源路径纠正 4 条东财 Ulist 字段的多来源汇总状态冲突，恢复为 `unverified` 并暂缓重复扫描直至出现新证据，不新增字段释义或映射。
- 增加受证据记录约束的状态范围修复入口、保留旧投影证据，并补充单来源真实冲突与多来源同码场景回归。
- 详见[状态范围裁决记录](docs/field_verification/adjudications/20261210_source_scope_status_resolution.md)和[第 132 轮记录](docs/field_verification/research/20261210_unknown_field_rotation_round132.md)。

## [17.9.2] - 2026-12-10

### 字段轮转第 131 轮：KPL W8 公开资料复核
- 复核 W8 大单净额、机构增仓 Q1、人气值和人气排名变化 4 条路径；官方产品资料提供标签和季度更新线索，但未精确映射到 W8 原始槽位，主字典仍有 320 条日常未验证路径。
- 登记 KPH 开盘红与 KPL 开盘啦的网页产品边界，4 条路径保持 `unverified` 并按明确的新证据条件暂缓重复破解；不改采集与来源路由。
- 详见[第 131 轮记录](docs/field_verification/research/20261210_unknown_field_rotation_round131.md)和[公开网页研究](docs/field_verification/adjudications/public_web/20261210_public_web_research.md)。

## [17.9.1] - 2026-12-10

### 字段轮转第 130 轮与证据复验
- 复核 2026-10-15 至 2026-12-08 的保留期历史：35 个交易日、1,392 个字段、2,229,649 条观测；本轮未产生新的未知字段语义定案。当前日常未验证路径 320 条、状态冲突 4 条。
- 复验 9 条市场字段定义，并以 18 股、130 个采集文件和 44,666 条公开行情对照；修正新浪/腾讯前收基准价及腾讯成交量单位边界，未解释差异继续保留。
- 以 1,492 个独立证券日对照补证两条 ZHB 涨幅别名；澄清五条 ZHB 涨幅字段以 `stat.date` 记录行情日为日期锚，不改变样本或数值结论。
- 依据两家银行 2026H1/Q3 的四份财报和 36 个 ZHB 包、72 条原始记录，补全 `[24]` 两个已验证路径的银行合并口径定义。
- 将 KPL `ttag` 的三个响应封套完整路径分开登记，退役含义不唯一的旧裸名；修正裁决证据相对路径解析和历史源契约 parity 的同路径比较。
- 详见[第 130 轮记录](docs/field_verification/research/20261210_unknown_field_rotation_round130.md)。

### 市场字段与 ZHB 路径复验
- 依据交易所历史行情和现金分红公告复核 9 条新浪、腾讯及 ZHB 市场字段；补全两条 ZHB 涨幅别名的除息参考价语义，分别覆盖 503、485 组股票日样本且无反例。
- 将 `market_sources::ttag` 拆分为三个 KPL 响应封套完整路径并退役歧义裸名；协议语义仍保持未验证。统一裁决证据的仓库根/验证目录相对路径解析，并让历史源契约 parity 识别两种等价写法，不改写历史裁决文件。
- 澄清五条 ZHB 涨跌幅路径以 `stat.date` 记录行情日为相对日期锚，归档包日期与来源日期继续独立保留；样本和匹配结果不变。

### 主字段字典质量复核
- 核对 2,121 条已验证逐源记录，修正新浪买二档数量及 ZHB 原始列和活动别名的会计含义、单位；保留历史版本、原有运行时接口和证据。精简字典入口，修正元数据阻断说明。详见[复核记录](docs/FIELD_DICTIONARY_AUDIT_20261209.md)。

### 字段轮转第 128 轮
- 分离财联社电报的专题编号和专题名称、关联证券代码和证券名称，定案四个精确输出路径并退役三个歧义旧裸名。详见[结构及公开样本核验](docs/field_verification/adjudications/20261209_cls_telegraph_nested_identity.md)。

### 字段轮转第 127 轮
- 用 8 个具有来源日期见证的 ZHB 批次补强已定案的财联社涨停、跌停和停牌统计。保留精确统计范围的限制，不改释义或建立跨源映射。详见[补充证据](docs/field_verification/adjudications/20261209_cls_market_distribution_zhb_followup.md)。

### 字段轮转第 126 轮
- 以 50 行已留存 W8 响应、日期化公开收盘行情和 ZHB 复核区间涨幅、振幅、两种换手率和量比。五项定案均不依赖先前撤回的盘中支撑材料。详见[第 126 轮证据](docs/field_verification/adjudications/20261209_kpl_w8_historical_public_ohlc.md)。

### 字段轮转第 124 轮
- 按来源与实际日期重查全保留期证据，登记 329 个日常待核身份的覆盖；只退役市场源三个未限定的旧输出路径，不迁移 KPL 封单和换手字段语义。
- 36 份 ZHB 归档中两项待核列仍恒空；东财研报枚举与行业码继续待精确证据。详见[第 124 轮记录](docs/field_verification/research/20261209_unknown_field_rotation_round124.md)。

## [17.9.0] - 2026-12-09

### 归档和跨时区
- 强制补采保留原有效归档，只有合格新结果才替换；先暂存再发布，失败时保留恢复清单。统一采集判定为北京时间，离线碰撞与盘前预检不为查日历而下载行情，离线股票简称查询不刷新 ZHB。
- 来源日审计跳过无效编码和目标日不符的元数据，并分别报告审查窗口与硬保留边界。历史证据保留原路径和内容，新增大文件引用与校验和清单。

### 运行入口、缓存和工具
- 修正并发缓存命中、最近观测的交叉验证、精确到期和失效范围。限制市场回退所用旧股票池，并收紧来源日期格式。
- 报告退出和取消回收更可靠；无输出监视改用单调时钟及分块读取，支持超长日志行。POSIX 子线程使用 TDX 超时回退。
- Windows 批处理与 PowerShell 共用 Python 启动器；离线测试不会继承联网开关，Drive 预览不联网，缓存预览不清理。将个人 OpenCode 备份脚本移出项目，取消跟踪本地同步工具状态。
- 年份边界明确提示，不自行下载日历依赖。估值报告在无法核实下一交易日时保留日常信号；2027 年休市数据待沪深北交易所正式公告，不使用民用调休代填。

### 运行正确性与离线审查
- 修正缓存重复观测的验证基准和 L1/L2 到期一致性，修正 POSIX 工作线程的 TDX 超时路径；估值报告在日历边界保留日常信号并标注无法判断周末榜。
- 采集、验证与碰撞的时段判定不再为判定日期而刷新 ZHB；明确来源日期审计的归档目录一致性、字符编码容错和保留边界。
- 修复测试启动器的离线隔离、无效 CLI 成功退出及取消后子进程回收；上传和缓存清理的预览不执行对应写操作。
- 日历更新保留历史年份，只追加显式确认年份的数据；不在运行报告时自动升级日历依赖。2027 年交易所正式休市表仍待核。
- 修复定案流程的相对链接。仓库级修复范围、待审核事项及验收见 [全库审查记录](docs/PROJECT_AUDIT_20261209.md)。

## [17.8.100] - 2026-12-09

### 排除市场源历史诊断键
- `market_sources::kpl_error` 是旧版采集器把本地异常转换、截断后产生的根层诊断，不是上游业务字段。仅排除该精确身份，不改采集器和原始数据。
- 日常未验证字段 330 → 329；业务语义新确认 0。详见[第 123 轮记录](docs/field_verification/research/20261209_unknown_field_rotation_round123.md)。

## [17.8.99] - 2026-12-09

### 暂缓重复碰撞 KPL W8 收盘封单额
- 官方产品说明与一条合格同源正值样本支持“封单金额”候选，但无法精确确认 W8 路径、单位和历史日期契约；保持主字典原状态并记录明确重开条件。
- 日常未验证字段仍为 330；本轮未采集或补采。详见[第 122 轮记录](docs/field_verification/research/20261209_unknown_field_rotation_round122.md)。

## [17.8.98] - 2026-12-09

### 从未知队列中排除东财热榜容器路径
- 将 `东财-热榜(em_hot)::hot_rank` 登记为采集器输出容器；列表项字段仍按完整路径独立处理，不影响 Fuyao 的同名字段。
- 日常待破解字段由 331 条降至 330 条；生成的同码聚合视图恢复为 Fuyao 独立已验证字段。本轮没有新增业务语义定案。
- 仅核对本地代码与留存归档，未采集、补采、探测或请求实时接口。详见[第 121 轮记录](docs/field_verification/research/20261209_unknown_field_rotation_round121.md)。

## [17.8.97] - 2026-12-09

### 阻止盘前/盘中运行触发收盘验证探测
- 修复 AxData 和 Levistock 验证探测误用数据快照 `market_phase` 放行网络请求的问题；按实际采集时钟判断，只允许交易日收盘后请求。
- AxData 验证证据将数据阶段与实际采集阶段分开记录；增加时段分类及盘前、盘中跳过测试。
- 每日运行卡明确数据阶段不能代替实际请求时段。
- 本轮未采集、补采或发起实时行情请求；日常待破解字段仍为 331 条。
- 详见[第 120 轮记录](docs/field_verification/research/20261209_unknown_field_rotation_round120.md)。

## [17.8.96] - 2026-12-09

### 退役来源不明的 KPL amplitude 历史路径
- 将 `开盘啦(kpl)::amplitude` 作为未限定接口的旧身份退役；保留 `kpl_limit_up_detail` 与 `kpl_w8` 的独立状态，不转移语义或建立映射。
- 待破解字段由 332 条降至 331 条。详见[第 119 轮记录](docs/field_verification/research/20261209_unknown_field_rotation_round119.md)。

## [17.8.95] - 2026-12-09

### 暂缓缺少响应值的 Ulist 字段
- 对 `ulist239::f93` 复核近期 6 个日期合格的收盘批次，共 120 个股票日；采集器请求范围包含 f93，但所有响应都没有该路径。保留未验证状态，将其从本轮碰撞目标暂缓，等待出现合格非空响应或精确字段契约。
- 未改变主字典语义，待破解字段数仍为 332。详见[第 118 轮记录](docs/field_verification/research/20261209_unknown_field_rotation_round118.md)。

## [17.8.94] - 2026-12-09

### 记录 KPL Date 的接口范围缺口
- 静态接口文档显示 `Date` 在 KPL 不同接口中既可能是请求参数，也可能出现在嵌套新闻响应路径；现有注册身份缺少接口与父路径，不能据此定案或退役。
- 保留 `开盘啦(kpl)::Date` 为未验证，待破解字段数维持 332；本轮不以盘前样本做数值定案。详见[第 117 轮记录](docs/field_verification/research/20261209_unknown_field_rotation_round117.md)及[响应路径审计](docs/field_verification/research/20261209_kpl_date_response_path_audit.csv)。

## [17.8.93] - 2026-12-08

### 退役过期的市场源涨停时间路径
- 将 `市场源(market_sources)::zt_time` 标为退役旧路径：保留期 31 份 `raw_market_sources` 完整对象树均无此键，当前采集目录也不再输出该身份。
- 保留独立 `开盘啦(kpl_limit_up_detail)::zt_time` 身份，不转移语义、不建立跨源映射；日常未知字段由 333 条降至 332 条。详见[第 116 轮记录](docs/field_verification/research/20261208_unknown_field_rotation_round116.md)和[路径审计](docs/field_verification/research/20261208_market_sources_zt_time_identity_audit.csv)。

## [17.8.92] - 2026-12-08

### 排除市场异动输出容器
- 将 `stock_changes_8201` 根路径标记为采集输出容器；仅退出容器身份，不修改其八个已登记子字段。
- 结论依据 9 份盘后/休市成功的非空留存样本，共 24,348 条记录；不推断来源实际数据日，不使用盘中数据，也未执行采集或探测。
- 日常待破解字段由 334 条降至 333 条。详见[第 115 轮记录](docs/field_verification/research/20261208_unknown_field_rotation_round115.md)、[裁决证据](docs/field_verification/adjudications/20261208_market_sources_stock_changes_8201_container.md)和[逐批审计清单](docs/field_verification/research/20261208_r115_stock_changes_8201_container_audit.csv)。

## [17.8.91] - 2026-12-08

### 定案 CLS 涨停梯队分组计数
- 扫描 31 份保留期 `market_sources` raw，确认裸 `count` 只对应 CLS 梯队四条完整路径；将歧义旧身份退役，并分别登记一板、二板、三板和高度板分组股票家数。
- 语义证据仅用 7 个逐接口时间明确、15:00 后成功的样本；四组计数合计与 CLS 同日涨停数逐批相符，排除一板后的合计与同日连板数逐批相符。未推断通用来源日期、分组边界或跨源映射。
- 未采集、补采、探测行情接口或刷新缓存；日常待破解字段由 335 条降至 334 条。
- 详见[第 114 轮记录](docs/field_verification/research/20261208_unknown_field_rotation_round114.md)与[裁决证据](docs/field_verification/adjudications/20261208_market_sources_cls_ladder_counts.md)。

## [17.8.90] - 2026-12-08

### 补齐 KPL 涨跌计数归一化字段释义
- 将已核验的 KPL `ZTJS`、`DTJS` 计数语义同步到 `zt_num`、`dt_num` 归一化输出字段，8 个有精确逐接口时刻的盘后样本均逐值一致。
- 17 个缺少逐接口时刻的历史响应未纳入比较；未推断来源数据日期，未补采、探测或创建跨源映射。未知字段由 337 条降至 335 条。
- 详见[第 113 轮记录](docs/field_verification/research/20261208_unknown_field_rotation_round113.md)及[裁决证据](docs/field_verification/adjudications/20261208_kpl_up_down_normalized_outputs.md)。

## [17.8.89] - 2026-12-08

### 修复 CLS 市场情绪嵌套字段漏入碰撞索引
- `market_sources` 下的 `cls_market_emotion` 现在按完整多层路径展开；修复器此前没有为该对象建立记录容器，且只展开一层，导致 `limit_up_board.*` 等精确字段未进入运行字段索引。
- 新增回归覆盖字段原值与完整路径。历史 `高度板.continuous_rate` 仍为占位值 `-`，没有新增语义定案；未采集、补采或探测行情接口。
- 详见[第 112 轮记录](docs/field_verification/research/20261208_unknown_field_rotation_round112.md)。

## [17.8.88] - 2026-12-08

### 记录第 111 轮全历史离线字段轮验
- 用保留期 34 个交易日的归档运行同提供方探索碰撞；1,356 条运行字段、2,141,122 个观测值中没有形成新的字段候选，未修改主字典，日常待破解队列仍为 337 条。
- 335 个当前未验证运行身份中，257 个无运行样本、68 个恒定、6 个为已验证别名、1 个标识字段、2 个低信息字段；唯一有变化值的 `ulist239.f63` 仍处于既有暂缓状态，没有重复破解。
- 扫描 331 份保留期碰撞报告，`market_sources` 复合路径没有进入 L1/L4、公式或定案候选。仅查阅静态公开资料；未运行采集、补采、健康探测或行情接口请求。
- 详见[第 111 轮记录](docs/field_verification/research/20261208_unknown_field_rotation_round111.md)及[探索报告](docs/field_verification/collision_research_20261208/exploratory/20261208/round111_offline_all_sources/20261208_collision_report.md)。

## [17.8.87] - 2026-12-08

### 收窄东财资金流字段归属
- 将 `em_fund_flow` 下 15 个由 Push2 通用章节误归属的字段路径退役；同编号的其他来源路径保持不变，默认待破解队列从 352 条降至 337 条。
- 资金流请求字段与完整性审计共用 `f135`–`f149` 范围；4 份合格盘后存档中的 80 条记录结构一致。本轮没有采集、补采或接口探测。
- 详见[第 109 轮记录](docs/field_verification/research/20261208_unknown_field_rotation_round109.md)和[来源范围裁决](docs/field_verification/adjudications/20261208_em_fund_flow_scope_correction.md)。

## [17.8.86] - 2026-12-08

### 暂缓低信息 ZHB-tipinfo 字段
- `[17]`、`[18]` 在 35 个保留期 ZHB 归档、197,966 行中均为空；保持 `unverified`，明确标记为低信息暂缓，出现非空样本后再恢复分析，不猜测业务语义。
- 本轮未做数据采集、补采、健康探测或盘中请求；待破解字段数保持 352。详见[第 108 轮记录](docs/field_verification/research/20261208_unknown_field_rotation_round108.md)。

## [17.8.85] - 2026-12-08

### 清理 ELTDX 项目 scheme 标记
- 将 `TDX-eltdx(适配层)::eltdx` 从未知字段队列移除：四份合格盘后 raw 中该词只出现在项目写入的 `$.scheme` 值，不是来源响应路径。
- 未运行采集、补采、健康检查或行情请求；没有把 `as_of_date` 未确认的样本作为数值碰撞证据。日常未知字段由 353 条降至 352 条。
- 详见[第 107 轮记录](docs/field_verification/research/20261208_unknown_field_rotation_round107.md)和[路径裁决](docs/field_verification/adjudications/20261208_eltdx_scheme_token.md)。

## [17.8.84] - 2026-12-08

### 拆分并核验市场源 color 路径
- 退役歧义裸路径 `市场源(market_sources)::color`；将 KPL 响应码和板块矩阵颜色按完整路径分别登记，Top10 复制值标为项目派生输出。
- 12 个合格盘后 KPL 响应中 `color` 与同响应 `bl` 的正负方向 12/12 一致；矩阵颜色在 521 个唯一日期×板块坐标中均与数值正负一致。未知字段由 354 条降至 353 条。
- 未运行采集或补采；盘前、盘中、非交易日和失败样本不进入语义证据。详见[第 106 轮记录](docs/field_verification/research/20261208_unknown_field_rotation_round106.md)与[路径裁决](docs/field_verification/adjudications/20261208_market_sources_color_paths.md)。

## [17.8.83] - 2026-12-08

### 排除市场源包装路径与请求参数回显
- 基于保留期 13 个盘后、来源成功、目录日期匹配的样本和适配器代码，将 `市场源(market_sources)::plates` 认定为输出列表容器、`::source` 认定为请求参数回显；不影响其他来源同名路径或容器子字段。
- 盘前、盘中、非交易日和 partial 的 18 个目录不用于裁决；未运行采集、补采或行情请求。日常未知字段由 356 条降至 354 条。
- 详见[第 105 轮记录](docs/field_verification/research/20261208_unknown_field_rotation_round105.md)及[路径裁决](docs/field_verification/adjudications/20261208_market_sources_container_paths.md)。

## [17.8.82] - 2026-12-08

### 定义巨潮公告类型名称字段
- 依据巨潮官方公告响应 `announcementTypeName` 与项目精确映射，将 `巨潮(cninfo)::type` 定案为公告类型名称；30 条历史响应均为 `null`，因此没有推断 `announcementType` 编码含义。
- 日常未知字段由 357 条降至 356 条；未运行采集、补采或行情请求。详见[第 104 轮记录](docs/field_verification/research/20261208_unknown_field_rotation_round104.md)和[来源契约裁决](docs/field_verification/adjudications/20261208_cninfo_announcement_type_source_contract.md)。

## [17.8.81] - 2026-12-08

### 撤回 KPL W8 `amplitude` 的盘中辅助证据
- 完整时点审计发现，12 月 7 日 11:45 获取的 TDX 日 K 支撑了 W8 `amplitude` 公式裁决；27 个对应缓存均在交易时段写入。将该路径恢复为未验证，公式保留为待复核假设。
- 移除这 27 个盘中缓存，防止后续审阅把缓存命中误认为盘后取数；逐文件哈希和时点见[第 103 轮审计](docs/field_verification/research/20261208_unknown_field_rotation_round103.md)。未改写原始采集样本，也未运行网络请求。
- 日常未知字段由 356 条回到 357 条。

## [17.8.80] - 2026-12-08

### 排除 ELTDX 历史探测器诊断路径
- 追溯 `shortline_error` 到旧版项目探测脚本：它由本地批量请求异常拼装，不是 ELTDX 响应字段；当前逐股错误仍保留在各股票的 `shortline.__error__` 下。
- 依据锁定的保留期结构审计将精确根路径登记为 `disproved / project_derived_capture_output`；不影响嵌套短线数据或其他来源同名字段。未知字段由 357 条降至 356 条。
- 详见[第 102 轮记录](docs/field_verification/research/20261208_unknown_field_rotation_round102.md)与[`shortline_error` 路径裁决](docs/field_verification/adjudications/20261208_eltdx_shortline_error_capture_diagnostic.md)。

## [17.8.79] - 2026-12-08

### 登记 ELTDX TradeTick 协议尾部字段契约
- 根据锁定的 `eltdx==3.3.2` 文档，将 `unknown_tail_raw`、`reserved_zero` 的含义限定为 TradeTick 协议尾部字段；文档未说明原始内容和值域，不推断 `reserved_zero` 恒为零。
- 该接口模型不在项目留存日频采集样本中，本轮只确认客户端契约，没有进行行情数值碰撞、补采或跨源映射。未知字段由 359 条降至 357 条。
- 详见[第 101 轮记录](docs/field_verification/research/20261208_unknown_field_rotation_round101.md)与[来源契约裁决](docs/field_verification/adjudications/20261208_eltdx_trade_tick_tail_fields_source_contract.json)。

## [17.8.78] - 2026-12-08

### 排除 ELTDX 项目生成的快照错误诊断
- 代码追踪确认 `snapshot_error` 由项目采集器在批量快照异常时拼装，是回退诊断而非 ELTDX 上游字段；审计 30 个成功保留批次，未见该键进入来源响应结构。
- 将该精确身份标记为 `disproved / project_derived_capture_output`，日常未知字段从 360 条降至 359 条；不删除 raw 中的排障诊断，也不外推到 `shortline_error` 或其他 ELTDX 路径。
- 同步明确采集器生成的根层诊断字段的识别边界。详见[第 100 轮记录](docs/field_verification/research/20261208_unknown_field_rotation_round100.md)与[路径裁决](docs/field_verification/adjudications/20261208_eltdx_snapshot_error_capture_diagnostic.md)。

## [17.8.77] - 2026-12-08

### 复核收盘样本边界并轮查 ZHB 空白列
- 明确记录盘中探测不属于收盘碰撞证据；本轮仅使用留存归档，没有发起补采。12 月 7 日盘前失败/部分响应缺少来源日期，不作为新增有效样本。
- 对保留期 35 个 ZHB 包、197,966 条 `tipinfo.dat` 记录复核 `[17]`、`[18]`：两列均恒空；只确认当前样本状态，不臆定字段语义，待新归档出现非空值后再研究。
- 本轮碰撞无活动数值目标；主注册表仍有 480 条 `unverified` 字段和 4 条 `conflict`，不得把活动候选数 0 解读为未知字段清零。详见[第 99 轮记录](docs/field_verification/research/20261208_unknown_field_rotation_round99.md)。

## [17.8.76] - 2026-12-08

### 排除误登记的研报证券代码格式
- 对保留期内 30 个完整成功批次、12,001 条研报记录扫描 `reports::SH600519`：完整响应树中该字符串对象键与精确字符串值均为 0；`600519` 出现在 `stocks` 容器键及记录的 `stockCode` 值位置。
- 项目保存的接口说明指出 reportapi 的 `code` 请求参数使用纯六位代码；采集器将股票池代码作为参数传入，再把响应行直接放入 `stocks.<code>`。将精确路径标记为 `disproved / not_field_schema_token`，保留状态快照，日常未知字段从 361 条降至 360 条。
- 仅作归档结构路径判断，重复 raw 不视为独立证据；没有补采、盘中探测或动态请求，也不推断来源数据日。详见[第 98 轮记录](docs/field_verification/research/20261208_unknown_field_rotation_round98.md)与[路径裁决](docs/field_verification/adjudications/20261208_reports_stock_code_nonfield_path.md)。

## [17.8.75] - 2026-12-08

### 排除研报路径中的标量枚举值
- 对保留期内 30 个成功 `reports` 归档的完整 JSON 树扫描 12,001 条研报记录：`OTHER` 未作为对象键出现；58 次精确值命中均在 `reports.market`。重复 raw 哈希不作为独立日期或语义证据。
- 将精确路径 `reports::OTHER` 标记为 `disproved / not_field_schema_token`，保留原状态快照与逐批哈希；日常未知字段从 362 条降至 361 条。不据此定义 `market` 或 `OTHER` 的含义。
- 本轮仅使用本地归档作结构路径判断，没有补采或动态接口请求；旧批次缺少逐源时点的记录不用于盘后行情碰撞或来源日期结论。详见[第 97 轮记录](docs/field_verification/research/20261208_unknown_field_rotation_round97.md)与[路径裁决](docs/field_verification/adjudications/20261208_reports_other_nonfield_path.md)。

## [17.8.74] - 2026-12-08

### 剔除研报方法名误登记的字段路径
- 对保留期内 30 个成功 `reports` 归档、12,001 条研报记录做完整对象树扫描；`get_reports` 与 `get_industry_reports` 均未作为字段键或精确字符串值出现。源码确认二者是适配器方法名，不是本采集结果的字段路径。
- 保留注册表中的原身份快照和裁决证据，将两条误登记路径标记为 `disproved / not_field_schema_token`；日常未知字段从 364 条降至 362 条。适配器方法、qType=1 未来接入和其他 `reports` 字段均不受此裁决影响。
- 详见[第 96 轮记录](docs/field_verification/research/20261208_unknown_field_rotation_round96.md)与[路径审计](docs/field_verification/adjudications/20261208_reports_method_path_tokens.md)。本轮无采集、补采或动态接口请求。

## [17.8.73] - 2026-12-08

### 撤回时点溯源不足的 KPL W8 定案
- 12 月 7 日 12:47 生成的 TDX 历史日 K 审计被用于 `vol_ratio` 公式验证，但缺少逐证券缓存/网络来源记录；撤回该路径的定案证据资格，恢复为未验证，保留原释义“量比”。第 90 轮的撤回记录此前遗漏了这条同样依赖该文件的定案。
- 12 月 7 日 09:13 续采为盘前目标日 12 月 4 日，符合时点规则但未取得可用东财样本；12:47 历史 K 线审计与 13:09 Push2Delay 探测发生在盘中，后者无有效响应。后续字段破解不因缺口自动补采。
- 主字典日常未知字段从 363 条恢复为 364 条。详见[第 95 轮复核](docs/field_verification/research/20261208_capture_timing_evidence_review_round95.md)与[证据资格撤回记录](docs/field_verification/adjudications/20261208_kpl_w8_vol_ratio_evidence_eligibility_withdrawal.md)。

## [17.8.72] - 2026-12-08

### 轮动东财恒值低信息目标
- 按六个日期锚定的非盘中交易日样本，分别审阅 Push2 与 Ulist239 的字段值；65 条 120/120 恒值路径登记为暂缓，保留 `unverified`，不建立同号映射。
- 目标审阅台账从 14 条增至 79 条。缺键路径不视为 0 或恒值；主字典未知字段数仍为 363。详见[第 94 轮记录](docs/field_verification/research/20261208_unknown_field_rotation_round94.md)和[结构化审计](docs/field_verification/research/20261208_eastmoney_low_information_audit.json)。

## [17.8.71] - 2026-12-07

### 排除盘中补采对收盘碰撞的污染
- 碰撞器按逐源实际采集时刻判定阶段；交易时段取得的行情样本即使标注为更早的数据日，也不进入收盘碰撞。缺少逐源时段证据时不再仅凭旧 `as_of_date` 推断为盘后。
- 补充盘中历史数据、盘前前一交易日数据和旧数据缺采集时刻的回归用例，并同步运行规约、碰撞规则与报告说明。没有修改字段注册表，日常未知字段仍为 363 条。
- 详见[第 93 轮时段资格修正](docs/field_verification/research/20261207_unknown_field_rotation_round93.md)。

## [17.8.70] - 2026-12-07

### 退役未限定的 KPH `sign` 生产路径别名
- `market_sources::sign` 仅出现在独立 KPH 候选归档，不是当前 `raw_market_sources` 生产路径；退役该精确身份并保留 `开盘红(Levistock适配)::sign` 原定案。
- 日常未知字段由 364 条降至 363 条。详见[第 92 轮路径核验](docs/field_verification/research/20261207_unknown_field_rotation_round92.md)。

## [17.8.69] - 2026-12-07

### 校正市场源 KPH/KPL 路径归属
- 退役 8 条 KPH 候选字段被误挂的 `market_sources` 历史裸路径，保留 KPH 精确来源字段及原定案，不创建跨源映射。
- 将已定案的 KPL `zt`、`dt`、`q_zrcs`、`qscln` 章节指向修正为 KPL 文档，消除误指向 KPH 的来源冲突。
- 重算注册表状态统计；日常未知字段由 372 条降至 364 条。详见[第 91 轮来源路径审计](docs/field_verification/research/20261207_unknown_field_rotation_round91.md)。

## [17.8.68] - 2026-12-07

### 撤回未满足收盘证据资格的 KPL W8 定案
- 第 88、89 轮复用的 TDX 历史日 K 文件虽只含截至 12 月 4 日的已完成交易日，但文件于 12:47 生成，且没有逐代码缓存命中/联网请求凭据；按收盘碰撞规约撤回其对 `turnover_pct`、`real_turnover_rate` 的定案效力，恢复为未验证。该处理不表示字段释义已被证伪。
- 日常未验证路径由 370 恢复为 372，KPL W8 未验证路径由 9 恢复为 11，状态冲突仍为 4；两轮计算仅保留为探索记录，不再写入当前主字典。
- 破解/碰撞仅授权使用归档样本时，不因样本缺口自动启动采集、健康探测或行情接口请求；缺少可资格化的收盘证据时先记录缺口。
- 详见[第 90 轮更正](docs/field_verification/research/20261207_unknown_field_rotation_round90.md)及[证据资格撤回记录](docs/field_verification/adjudications/20261207_kpl_w8_intraday_evidence_eligibility_withdrawal.md)。

## [17.8.67] - 2026-12-07

### KPL W8 实际换手率定案
- 将 `开盘啦(kpl_w8)::real_turnover_rate` 确认为按 W8 自身实际流通股本口径计算的日股本换手率；股东筛选和股本更新规则仍未确认。
- 两个历史数据日共 50 行：49 行在 ±0.005 个百分点内，605018 的一行以独立近似证据保留；没有新增跨来源映射。日常未验证路径由 371 降至 370。
- 本轮未发起行情请求。复用的 TDX 历史审计文件生成于 12:47，但硬截止到 2026-12-04；时间戳与数据日期分别披露，未纳入 12 月 7 日盘中行情。
- 详见[第 89 轮记录](docs/field_verification/research/20261207_unknown_field_rotation_round89.md)、[来源内裁决](docs/field_verification/adjudications/20261207_kpl_w8_real_turnover_rate_empirical_semantics.md)和[逐值审计](docs/field_verification/research/20261207_kpl_w8_real_turnover_rate_audit.csv)。

## [17.8.66] - 2026-12-07

### KPL W8 股本换手率定案
- 依据上交所股本换手率定义和两个历史 W8 数据日的 TDX 收盘日 K 线，确认 `开盘啦(kpl_w8)::turnover_pct` 按 W8 `circ_mv` 所隐含流通股本计算；50/50 条记录按两位小数吻合，未舍入最大残差 0.004963316865 个百分点。
- `real_turnover_rate` 继续独立待核；未建立跨来源映射。日常未验证路径从 372 降至 371，KPL W8 从 11 降至 10，状态冲突仍为 4。
- 本轮只读取已有证据，没有运行采集或行情接口请求；TDX 历史 bar 文件有 `closed_through=2026-12-04`，其既有生成时间为 12:47，已在裁决中单独披露，不作为盘中行情样本。
- 详见[第 88 轮记录](docs/field_verification/research/20261207_unknown_field_rotation_round88.md)、[来源内裁决](docs/field_verification/adjudications/20261207_kpl_w8_turnover_pct_empirical_semantics.md)和[逐值审计](docs/field_verification/research/20261207_kpl_w8_turnover_pct_audit.csv)。

## [17.8.65] - 2026-12-07

### KPL W8 实际流通市值定案
- 依据日发精机两日的发行人股本披露与 W8 留存样本，确认 `开盘啦(kpl_w8)::actual_float_mv` 为来源自身口径的实际流通市值，单位元；两条独立复算均吻合到 1 元以内。
- 五洲新春样本发现 W8 隐含股数可能纳入一致行动基金，故不将其精确筛选规则等同于中证自由流通量口径；股东资格和刷新时点保留未决，不新增映射。
- 日常未验证路径由 373 降至 372，KPL W8 未验证路径由 12 降至 11，状态冲突仍为 4。没有运行行情采集或盘中探测。
- 详见[第 87 轮记录](docs/field_verification/research/20261207_unknown_field_rotation_round87.md)和[KPL W8 裁决](docs/field_verification/adjudications/20261207_kpl_w8_actual_float_mv_empirical_semantics.md)。

## [17.8.64] - 2026-12-07

### KPL W8 流通市值定案与采集时段复核
- 依据交易所流通市值定义、光洋股份限售股解禁披露和两个历史 W8 数据日，确认 `开盘啦(kpl_w8)::circ_mv` 为收盘价乘以当日非限售普通股数量，单位元；亚元处理规则不确定，不新增映射。
- 日常未验证路径由 374 降至 373，KPL W8 未验证路径由 13 降至 12，状态冲突仍为 4。本轮无采集、补采、健康探测或行情接口请求。
- 复核 12 月 7 日：09:13 的定向续采在开盘前，目标数据日为 12 月 4 日；13:09 的 Push2Delay 健康探测则是一次不应发生的盘中请求，未写入碰撞样本。详见第 86 轮及东财冷却范围复核。
- 详见[第 86 轮记录](docs/field_verification/research/20261207_unknown_field_rotation_round86.md)、[KPL W8 `circ_mv` 裁决](docs/field_verification/adjudications/20261207_kpl_w8_circ_mv_empirical_semantics.md)和[逐值审计](docs/field_verification/research/20261207_kpl_w8_circ_mv_audit.csv)。

## [17.8.63] - 2026-12-07

### KPL W8 市净率语义定案
- 依据上交所定义、两家公司三季报和 KPL W8 留存样本，确认 `开盘啦(kpl_w8)::pb` 为市净率、单位倍；3 条严格复算记录全部吻合到两位小数。
- 单独披露汇川技术 2026-12-04 样本的分红相关计算异常：扣除公告分红后数值吻合，但除权日尚未到且同股另一日期未按该调整命中；仅确认语义，分母调整规则/时点保持未决，不新增映射。
- parity 发现并清除 `field_matrix` 中无活动字段支持的同花顺-fuyao 小写 `pb` 旧投影；保留该源 `valuation.pb_mrq` 路径，并将 KPL W8 `pb` 独立投影。
- 日常未验证路径由 375 降至 374，KPL W8 未验证路径由 14 降至 13，状态冲突仍为 4。本轮没有运行采集或补采。
- 详见[第 85 轮记录](docs/field_verification/research/20261207_unknown_field_rotation_round85.md)、[KPL W8 `pb` 裁决](docs/field_verification/adjudications/20261207_kpl_w8_pb_empirical_semantics.md)和[逐值审计](docs/field_verification/research/20261207_kpl_w8_pb_audit.csv)。

## [17.8.62] - 2026-12-07

### KPL W8 总市值定案与盘中请求边界
- 依据交易所总市值口径、发行人股本公告及 2026-12-04 留存样本，将 `开盘啦(kpl_w8)::total_mv` 定案为收盘价乘以已发行总股本，单位元；仅确认该来源路径，未新增映射。整数尾数和盘中算法保持未确认。
- 日常未验证路径由 376 降至 375，KPL W8 未验证路径由 15 降至 14，状态冲突仍为 4。
- 收盘碰撞期间禁止盘中补采、健康探测、接口试探和重试；仅用户另行授权时允许独立诊断，并须与收盘样本隔离。
- 详见[第 84 轮记录](docs/field_verification/research/20261207_unknown_field_rotation_round84.md)、[KPL W8 `total_mv` 裁决](docs/field_verification/adjudications/20261207_kpl_w8_total_mv_empirical_semantics.md)和[逐值审计](docs/field_verification/research/20261207_kpl_w8_total_mv_audit.csv)。

## [17.8.61] - 2026-12-07

### KPL W8 量比定案与东财冷却复核
- 对 `开盘啦(kpl_w8)::vol_ratio` 完成来源内定案：两个 W8 数据日、50 条记录均与收盘成交量除以前 5 个交易日平均成交量在 0.000005 内吻合；49/50 按五位小数相同，余下 1 条按六位小数相同。仅确认盘后口径，不推断盘中算法，不新增来源映射。
- 复核 Eastmoney Push2、Push2Delay、Push2EX 风险组及逐请求证据：当前并非一个全东财熔断；同主机 URL 共享短暂断连保护，但没有活动冷却期间兄弟 URL 成功的证据。09:13 已运行当日盘前采集，东财部分路线失败或跳过；13:09 误发的一次盘中 Push2Delay 健康探测无 HTTP 响应，未写入采集 raw 或碰撞样本。该请求违反时段规约，之后未再请求；不据此改冷却代码。
- 主字典日常未验证路径从 377 降至 376，KPL W8 未验证路径从 16 降至 15，状态冲突 4 条不变。
- 详见[第 83 轮记录](docs/field_verification/research/20261207_unknown_field_rotation_round83.md)、[W8 `vol_ratio` 裁决](docs/field_verification/adjudications/20261207_kpl_w8_vol_ratio_empirical_semantics.md)及[东财冷却范围复核](docs/field_verification/research/20261207_eastmoney_cooldown_scope_review.md)。

## [17.8.60] - 2026-12-07

### KPL W8 振幅公式定案
- 按 2026-11-20、2026-12-04 两个 W8 数据日的 50 条样本和 TDX 历史日 K，确认 `开盘啦(kpl_w8)::amplitude` 是以前收盘价为分母的日振幅，单位 `%`；最低价分母公式 0/50 命中。
- 只验证该精确来源路径，不新增跨来源映射。日常未验证路径由 378 降至 377，状态冲突仍为 4。
- 详见[第 82 轮记录](docs/field_verification/research/20261207_unknown_field_rotation_round82.md)和[KPL W8 `amplitude` 裁决证据](docs/field_verification/adjudications/20261207_kpl_w8_amplitude_empirical_semantics.md)。

## [17.8.59] - 2026-12-07

### KPL W8 成交额语义定案
- 对 `开盘啦(kpl_w8)::amount` 完成来源内定案：按 2026-11-20、2026-12-04 两个数据日的 50 条 W8 原始样本，与同日全市场 ZHB/TDX `stat2.amount` 核对，全部落在 TDX 单个 100 元记录步进内；确认释义为请求数据日的个股成交额，单位元。
- 保留开盘啦 KPL、开盘红 KPH 与通达信来源边界；不新增跨来源映射或接口替代关系。日常未验证路径从 379 减至 378，状态冲突仍为 4。
- 详见[第 81 轮记录](docs/field_verification/research/20261207_unknown_field_rotation_round81.md)和[KPL W8 `amount` 裁决证据](docs/field_verification/adjudications/20261207_kpl_w8_amount_empirical_semantics.md)。

## [17.8.58] - 2026-12-07

### KPL W8 窄语义定案与东财冷却复核
- 依据 KPL W8 历史回包与开盘啦官方产品术语，确认 `limit_pattern_text` 表示涨停板阶段/梯队文本标签；只确认样本“首板”，不推断完整枚举或 N 日算法。主字典日常未验证路径从 380 减为 379，状态冲突仍为 4。
- 复核今日完整采集与一次受限补采：Push2Delay、Push2His 自然等待后仍发生无状态断连；没有 403/429。保留 5 分钟本地保护、风险组与限速，不再重复请求同一来源/数据日。
- 修正无状态远端断连日志误称“上游风控冷却”的问题，按实际错误类别记录；新增回归覆盖。重新生成 7 日和 34 日全保留期碰撞报告，均完整且无候选。
- 详见[第 80 轮记录](docs/field_verification/research/20261207_unknown_field_rotation_round80.md)、[东财冷却复核](docs/field_verification/research/20261207_eastmoney_cooldown_scope_review.md)及[KPL W8 定案证据](docs/field_verification/adjudications/20261207_kpl_w8_limit_pattern_text_evidence.md)。

## [17.8.57] - 2026-12-07

### 全保留期碰撞轮动与东财冷却复核
- 对最新 7 个交易日与 34 个保留交易日分别重跑完整碰撞；两份 Schema 5 报告完整、无候选、无 L1/L1-C/L4 或公式结果。未知日常路径仍为 380，状态冲突 4。
- 审阅来源日期、失败/跳过和 667 条全历史诊断；它们由空归档、来源失败/部分快照和资格排除组成，报告结构完整，没有被误作语义反例。
- 按逐请求日志再次区分真实断连和冷却前跳过：Push2Delay `stock/get` 1 次断连、19 次请求前跳过；同数据日 Ulist 20/20 成功，参考仓库样本的资金流路线也曾 20/20 成功。冷却到期复验仍断连，故不重复补采、不改限流策略。
- 详见[第 79 轮记录](docs/field_verification/research/20261207_unknown_field_rotation_round79.md)、[7 日碰撞报告](docs/field_verification/20261207/post_capture_round79/20261207_collision_report.md)和[全保留期碰撞报告](docs/field_verification/20261207/post_capture_all_round79/20261207_collision_report.md)。

## [17.8.56] - 2026-12-07

### 研报低信息字段目标轮动
- 对保留期 30 份来源状态合格的研报归档（其中 29 份含记录）复核 12,001 条记录、447 个去重报告身份：`reports::orgType` 恒为 `white`，`reports::emIndustryCode` 恒为空；两者仍未验证，加入有哈希证据和明确重开条件的暂缓台账，避免重复空值碰撞。
- 主字典未变，未验证路径 380、状态冲突 4；东财冷却规则与不重复补采结论维持原状。
- 详见[第 78 轮记录](docs/field_verification/research/20261207_unknown_field_rotation_round78.md)及[研报低信息审计](docs/field_verification/research/20261207_reports_low_information_audit.csv)。

## [17.8.55] - 2026-12-07

### KPH 字段映射边界与未知目标轮动
- 复核五批 KPH 板块排行参考响应共 250 行；`stock_count` 负值与 `amount` 同值反例继续排除“成分股数量”释义，资金字段恒等关系仍无法确定统计窗口或官方含义。
- 区分 KPH 与 Levistock 包装输出，将 6 个反复无新语义证据的精确路径加入暂缓台账并保留重开条件；主字典语义不变，日常未验证路径 380、状态冲突 4。
- 重新核对东财主机组、错误类别冷却、目标日自然到期复验和公开限流资料；5 分钟同主机保护没有过严证据，不单独补采，也不绕过冷却制造对照。
- 详见[第 77 轮记录](docs/field_verification/research/20261207_unknown_field_rotation_round77.md)和[KPH 逐行关系审计](docs/field_verification/research/20261207_kph_sector_rank_relations.csv)。

## [17.8.54] - 2026-12-07

### Ulist 低信息字段轮动与东财冷却复核
- 按 Ulist 同行 `f124`/`f297` 日期锚复核 9 个来源数据日、180 条股票记录；`ulist239.f154` 均为 4，且既有跨市场常量证据无法区分语义，故仅暂缓该精确破解目标，注册表保持 `unverified`。
- 再审冷却代码、接口粒度测试、既有逐请求记录和本机状态：Push2、Push2Delay、Push2EX 风险组彼此隔离，同一 Push2Delay 主机的不同 URL 共用 5 分钟无状态断连暂停；当前冷却已过期，没有同一活动窗口内兄弟路径成功证据，未拆分规则或重复补采。
- 详见[第 76 轮记录](docs/field_verification/research/20261207_unknown_field_rotation_round76.md)和[Ulist `f154` 审计表](docs/field_verification/research/20261207_ulist_f154_audit.csv)。

## [17.8.53] - 2026-12-07

### KPH 低信息字段轮动与东财冷却状态复核
- 按来源实际日期复核保留期 `开盘红::open_time`：30 份合格采集文件、25 个来源数据日、1,871 条记录全部为 0。排除目录 `20261015` 下来源日期为 10 月 14 日的样本；同一来源日期与股票的重复记录去重且无值冲突。因无区分力，暂缓精确目标 `kph.open_time`，主字典仍保持未验证，等待非零样本或精确权威定义。未知路径 380、状态冲突 4 均未变。
- 再读本机跨进程熔断状态，Push2、Push2Delay 与旧共享状态均已过期；既有逐 URL 冷却到期后复验不支持当前单独补采或拆分 URL 级冷却。本轮没有发起 Eastmoney 请求。
- 详见[第 75 轮记录](docs/field_verification/research/20261207_unknown_field_rotation_round75.md)、[KPH `open_time` 审计表](docs/field_verification/research/20261207_kph_open_time_audit.csv)和[东财冷却范围复核](docs/field_verification/research/20261207_eastmoney_cooldown_scope_review.md)。

## [17.8.52] - 2026-12-07

### KPH/KPL 成交额锚点复核与东财冷却范围再审
- 分别以已验证通达信成交额锚核验开盘红 `turnover`（7 组、6 个交易日）与开盘啦 `amount`（12 组、9 个交易日）。数值在单位换算后高度接近，但保留近似而非精确相等的结论；不新增 KPH↔KPL 映射，字段状态和主字典释义未变。
- 修复追加 E3 证据时沿用旧 `sample_trade_dates/overlap_counts` 的摘要错配；新摘要现在与当前证据文件和样本一致，并增加日期/逐日计数校验。
- 再核对东财主机风险组、实际断连与自然冷却后复验。不同时间的接口成功不证明同一活动冷却窗口内兄弟路径可用；现有证据不支持缩短 5 分钟断连暂停或追加同目标日补采。
- 全量碰撞未发现新候选；日常未知队列为 380，状态冲突为 4。详见[第 74 轮记录](docs/field_verification/research/20261207_unknown_field_rotation_round74.md)、[成交额锚点复核](docs/field_verification/adjudications/20261207_kph_kpl_turnover_tdx_anchor.md)和[东财冷却复核](docs/field_verification/research/20261207_eastmoney_cooldown_scope_review.md)。

## [17.8.51] - 2026-12-07

### KPH 猜测撤回与东财冷却复核
- 五批开盘红 `sector_ranking_kph` 样本共 250 行，发现 `amount == stock_count`、`change_pct == change_pct2`、`buy_amount + sell_amount == net_inflow_5d` 均逐行成立。负值反例推翻 `stock_count` 的“成分股数量”候选，但真实语义仍未知；未新增主字典定案，日常未知字段维持 380。
- 复核东财主机分组、5 分钟无状态断连暂停和冷却到期后的 Push2Delay 路径记录。无活动冷却期间兄弟接口成功的证据，不改冷却或追加 12-04 目标日重复补采。
- 详见[第 73 轮复核](docs/field_verification/research/20261207_unknown_field_rotation_round73.md)、[结构化更正](docs/field_verification/adjudications/20261207_kph_stock_count_claim_withdrawal.json)和[东财冷却复核](docs/field_verification/research/20261207_eastmoney_cooldown_scope_review.md)。

## [17.8.50] - 2026-12-06

### 开盘红 KPH 涨跌停拆分字段定案
- 基于锁定版 `levistock==0.1.8` 的 KPH 响应键映射和 3 个保留历史样本，来源内定案 `sjdt` 为非 ST 跌停数、`stzt` 为 ST 涨停数、`stdt` 为 ST 跌停数；三批均满足 KPH 自身涨跌停总数拆分关系。不开盘红官方 API schema 与独立 ST 名单复算仍缺失，故不推断具体证券全集、ST 识别规则或其他来源等价关系，也不新增 KPL/其他源映射。日常未验证路径从 383 降至 380，状态冲突仍为 4。
- 按同数据日真实请求记录再次复核东财冷却：Push2、Push2Delay、Push2EX 仍为独立主机组；同一 Push2Delay 主机不同 URL 共用 5 分钟无状态断连暂停。三条 Push2Delay URL 都有冷却自然到期后的真实首请求断连证据，没有发现冷却窗口内兄弟 URL 成功的反例；因此本轮不缩短冷却、不追加 2026-12-04 单接口补采。
- 详见[第 72 轮记录](docs/field_verification/research/20261206_unknown_field_rotation_round72.md)、[KPH 字段裁决](docs/field_verification/adjudications/20261206_kph_market_emotion_st_limit_counts.md)和[东财冷却复核](docs/field_verification/research/20261206_eastmoney_cooldown_review.md)。

## [17.8.49] - 2026-12-06

### 财联社预测量能字段定案与东财冷却复核
- 依据锁定版 Levistock 的精确响应映射、31 个收盘样本及 31 篇财联社同日收评，定案 `preview_balance` 为当日预测量能文本、`preview_balance_change_px` 为预测量能较上一交易日的变化额文本；两字段收盘样本均与已验证实际字段逐字相同。原“盘前余额/变化价”释义已修正。盘前/盘中预测表现、公式、刷新频率及收盘前收敛时点仍未验证，不合并字段或建立跨源映射。日常未验证路径从 385 降为 383，状态冲突仍为 4。
- 按用户指出的历史接口差异，重新核查 Push2、Push2Delay、Push2EX 分组及真实请求/本地拦截记录。未发现同一活动冷却窗口内兄弟接口可用的证据；冷却自然到期后的 Push2Delay `/stock/get`、`/ulist.np/get`、`/clist/get` 首请求均真实断连，因此不缩短 5 分钟主机组保护，也不对 12 月 4 日数据日再做单接口补采。
- 详见[第 71 轮记录](docs/field_verification/research/20261206_unknown_field_rotation_round71.md)、[CLS 预测量能裁决](docs/field_verification/adjudications/20261206_cls_preview_balance_semantics.md)和[东财冷却复核](docs/field_verification/research/20261206_eastmoney_cooldown_review.md)。

## [17.8.48] - 2026-12-06

### 财联社市场热度定案与东财冷却复核
- 以保留期 31 个 CLS `market_degree` 观察和 3 个由同响应统计锚定的官方日期样本，来源内确认其为市场热度/情绪评分；公式、正式量表边界和阈值仍未知，不创建跨源映射。日常未验证路径由 386 降至 385，状态冲突仍为 4。
- 复核 12 月 6 日默认补缺采集与全历史碰撞：34 个交易日、1,356 条路径、2,185,941 个样本值，本轮无新碰撞候选。Push2、Push2Delay、Push2EX 维持分组与错误类型对应的冷却；Push2Delay 三条路径冷却到期后均有真实首请求断连，因此不缩短 5 分钟保护，也不对 12 月 4 日目标日追加请求。
- 详见[第 70 轮记录](docs/field_verification/research/20261206_unknown_field_rotation_round70.md)、[CLS 裁决证据](docs/field_verification/adjudications/20261206_cls_market_degree.md)和[东财冷却复核](docs/field_verification/research/20261206_eastmoney_cooldown_review.md)。

## [17.8.47] - 2026-12-06

### 未知字段低信息轮换与东财冷却复核
- 按保留边界复核腾讯 `[29]`、`[55]` 的 31 个有效来源日、620 条原始记录；两字段均全空。保留未验证状态，不将空样本解释为字段无意义或占位符，并按证据哈希和重开条件暂缓重复碰撞。日常未知字段仍为 386 条。
- 近 7 日及全保留期碰撞都没有新候选；重新核对 Push2Delay 历史成功与当日三条 URL 冷却到期后的断连记录，不改 5 分钟主机组保护、不再补采 2026-12-04 数据日。详见[第 69 轮记录](docs/field_verification/research/20261206_unknown_field_rotation_round69.md)和[东财冷却复核](docs/field_verification/research/20261206_eastmoney_cooldown_review.md)。

## [17.8.46] - 2026-12-06

### 东财冷却复核与 KPL W8 换手率研究
- 复核 Push2、Push2Delay、Push2EX 的主机组、每组节奏和不同错误信号的冷却策略。Push2Delay 冷却自然到期后的 `/ulist.np/get` 仍收到无状态断连；没有同一冷却窗口内兄弟路径可用的证据，因此保留 5 分钟主机组保护，不继续对 2026-12-04 数据日补采。
- 对两份 KPL W8 原始响应共 50 行建立两种换手率与两种市值的关系审计；结果支持配对关系，但不能区分唯一的业务公式。W8 四项仍未定案，日常未知字段数维持 386、W8 未验证路径维持 19。
- 详见[第 68 轮研究记录](docs/field_verification/research/20261206_unknown_field_rotation_round68.md)和[东财冷却复核](docs/field_verification/research/20261206_eastmoney_cooldown_review.md)。

## [17.8.45] - 2026-12-06

### 开盘啦 W8 比例公式定案与 TDX 参考采集修复
- 以 2026-11-20、2026-12-04 两份 `开盘啦(kpl_w8)` 原始响应（50 行、27 只股票、0 反例）确认 `sell_flow_ratio` 与 `net_flow_ratio` 的精确计算公式；只确认分母关系，不外推 `actual_float_mv` 的业务口径。W8 未验证字段由 21 降为 19，主字典日常未验证路径由 388 降为 386，状态冲突仍为 4。
- 修复 AxData TDX K 线参考采样把 `anchor_date` 错用于非 `fixed_qfq` 区间的问题，并将参数/解析错误的熔断范围收窄到接口；真实 HTTP 限流仍保留来源级保护。续采后 61 条 TDX 接口完整、12 条接口级部分、17 条不适用、1 条不支持流式，消除了 34 条 `blocked_source` 假性漏采。
- 复核东财 Push2、Push2Delay 与 Push2EX 冷却组，保持主机组级 5 分钟无状态断连暂停与 429 退避规则；未发现支持按 URL 路径拆分或继续请求的证据，也未追加东财请求。
- 详见[第 66 轮记录](docs/field_verification/research/20261206_unknown_field_rotation_round66.md)、[W8 公式裁决](docs/field_verification/adjudications/20261206_kpl_w8_flow_ratio_formulas.md)和[东财冷却复核](docs/field_verification/research/20261206_eastmoney_cooldown_review.md)。

## [17.8.44] - 2026-12-06

### 字段路径审计与 Fuyao 元数据契约
- 核验并定案 `同花顺-fuyao::asset_type`、`exchange` 两条标的元数据响应路径；仅依据官方 `TickerItem` 契约确认，不新增跨源映射。主字典日常未验证路径由 390 降至 388，状态冲突仍为 4。
- 修复 Fuyao 与东财 datacenter 完整性审计将嵌套 endpoint 路径压成末级键的问题，并新增回归用例。按 2026-12-04 样本，Fuyao 完整路径审计发现 103 条 raw 路径未登记、237 条已登记路径本次未观察；datacenter 发现 33 条匹配、97 条本次未观察。详见[第 65 轮记录](docs/field_verification/research/20261206_unknown_field_rotation_round65.md)。
- 34 个保留交易日、2,185,941 条样本值的碰撞没有可执行目标：78 个未验证路径在 raw 中出现，其中恒定/低信息或标识符 72 个、与已验证运行路径重叠 5 个、`ulist239.f63` 暂缓 1 个。未知字段仍有 388 条；不得将零候选解读为未知字段清空。

## [17.8.43] - 2026-12-06

### ELTDX F10 请求参数与新闻字段契约核验
- 按锁定的 ELTDX v3.3.2 文档/源码核验 `bin`、`qsid`、`title`、`source`、`hitCache` 五条精确来源路径。请求参数未公开的后端含义保持未知；`hitCache` 限定于美股/港股 page2 网关，不外推至 A 股；不建立跨来源映射，日常采集未覆盖相关接口。
- 主字典日常未验证路径由 395 降至 390，状态冲突仍为 4。7 日及全保留期碰撞均无新候选；ZHB tipinfo [17]/[18] 最新保留样本仍恒空。东财 Push2Delay 09:39 单接口首请求获准后收到远端断连，19 个样本本地跳过，无 403/429；不调整冷却或限流。详情见[第 64 轮记录](docs/field_verification/research/20261206_unknown_field_rotation_round64.md)和[东财冷却复核](docs/field_verification/research/20261206_eastmoney_cooldown_review.md)。

## [17.8.42] - 2026-12-06

### ELTDX F10 响应与新闻记录来源契约核验
- 按锁定的 ELTDX v3.3.2 文档和解析器，确认 13 个 F10 结果表、新闻/公告请求与记录字段；限定为适配器客户端契约，不推断 TDX 原生 wire 定义或每日 raw 覆盖，不建立跨源映射。
- 主字典日常未验证字段由 408 降至 395，状态冲突仍为 4。详情见[第 63 轮研究记录](docs/field_verification/research/20261206_unknown_field_rotation_round63.md)和[来源契约裁决](docs/field_verification/adjudications/20261206_eltdx_f10_response_contract.json)。
- 复核东财冷却后，对此前未实际请求的 Push2 `/stock/get` 路线仅续采一次：首请求收到无状态断连，剩余 19 个样本被 5 分钟主机组保护跳过；无 403/429，因此保留现有分组和冷却；09:39 后续单路线复验见 17.8.43。08:00 后 ZHB 单源补采从现有 `zhb_20261204.zip` 生成当前日期样本，未重新下载上游文件。

## [17.8.41] - 2026-12-06

### ELTDX 集合竞价请求元数据契约核验
- 按固定版 ELTDX v3.3.2 `AuctionSeries` 返回模型契约核验 `mode_or_selector_raw`、`start_raw`、`limit_or_count_raw`；枚举、单位和未公开的参数边界保持未定义，不声称日常 raw 已采集这些字段，不建立跨源映射。
- 主字典日常未验证字段由 411 降至 408，状态冲突仍为 4；全保留期碰撞没有产生新的可审定数值候选。详见[第 62 轮研究记录](docs/field_verification/research/20261206_unknown_field_rotation_round62.md)和[来源契约裁决](docs/field_verification/adjudications/20261206_eltdx_auction_request_metadata_source_contract.json)。

## [17.8.40] - 2026-12-06

### 东方财富 clist 板块路由字段定案
- 将 `东财-clist::f13` 定义为板块行情路由前缀：与 `f12` 组成官方行情页路径；10 个保留采集目录的 2,310 条板块记录及官网 `90.BK0420` 页面核验支持此用途。`f259` 关联证券市场编号、push2/ulist 的同号 `f13` 保持独立释义，不新增跨源映射。
- 主字典未验证字段由 412 降至 411；证据见[clist f13 来源契约](docs/field_verification/adjudications/20261206_eastmoney_clist_f13_source_contract.md)。

## [17.8.39] - 2026-12-06

### 东财参考快照批量采样
- AxData 东财实时快照由逐股请求改为一条批量请求覆盖 20 股；按响应中的证券代码核实覆盖，部分响应列出缺失代码并标为 `partial`。保留现有 Push2Delay 限速与冷却范围，本批剩余样本不重试。

## [17.8.38] - 2026-12-06

### KPL W8 来源身份与字段定案闭环
- 将 W8 精确登记为 `开盘啦(kpl_w8)`，与 KPL 聚合容器和 `DailyLimitPerformance` 明细路径分开；修正 29 条路径迁移、3 条同名路径并存、顶层 `Day` 日期字段归属及矩阵来源显示，删除误录的东财 `f162/f163`。矩阵不再展示 21 条未验证 W8 映射，并修正 KPL-post 历史章节误标为 TDX 的来源归类。
- 按精确接口路径核验 W8 12 项字段：7 项核心字段、3 项 PE、现价和响应目标日期 `Day`；其余 21 项保持未验证。运行时碰撞目标不因研究接口身份而新增。
- 将 `开盘啦(kpl_w8)` 来源生命周期登记为 `research_only`，明确它只用于来源内研究，不进入每日运行采集；来源覆盖测试以该状态显式豁免其 33 条参考字段，防止以后误接入采集。
- 全保留期碰撞覆盖 34 个有效交易日、1,356 个观测字段和 2,183,656 条样本值；无可审定新数值候选。东财冷却复核不调整限流或冷却，也不对 12-04 数据日追加单接口请求；证据见[东财冷却复核](docs/field_verification/research/20261206_eastmoney_cooldown_review.md)。

## [17.8.37] - 2026-12-05

### KPL W8 核心字段定案
- 将 `开盘啦(kpl)` 的 `code`、`name`、`board_tag`、`change_pct`、`main_buy`、`main_sell`、`main_net` 七条精确路径定为 verified；官网字段标签与 12 月 4 日 KPL W8 响应、同日 DailyLimitPerformance 样本支持字段角色，主力净额在 W8 27/27 行精确等于买入额加负值卖出额。
- 未建立 KPL 与 KPH、东财或其他来源的映射或替代关系。未知字段由 418 降至 411；状态冲突仍为 4。
- 保留未决差异：605018 的 W8/明细成交额差 1 元、实际流通市值差 79,512 元；W8 位置 `[49]` 在 50 条样本固定为 `2022-03-31`，但其绑定字段仍待查。证据见[裁决](docs/field_verification/adjudications/20261205_kpl_w8_core_fields.md)、[同源字段审计](docs/field_verification/research/20261205_kpl_w8_20261204_field_audit.csv)及[日期区间审计](docs/field_verification/research/20261205_kpl_w8_pos49_period_probe.csv)。

## [17.8.36] - 2026-12-05

### 东方财富 Ulist239 字段释义更正
- 将 `东财-ulist239(np/get)::f184` 从错误的换手率释义更正为主力净占比（官方页面称“主力净比”），单位仍为 `%`；40 个跨两日股票样本与日资金流 `f57` 精确一致，与换手率 `f8` 全部不同。
- 修复东财分钟资金流适配器与实回包不符的问题：请求和解析改为实测 6 列，保留完整 `YYYY-MM-DD HH:MM` 时间戳；旧的 11 列门槛会把成功响应全部丢弃。
- 记录东财冷却边界复核：保留单次无状态断连 5 分钟冷却；现有证据不足以按 URL 拆分同一主机组。本数据日已完成允许的单源补采，不重复探测。
- 未知字段数量保持 418；本轮是已验证元数据纠正，不把其他接口的同号字段扩展为同一语义。

## [17.8.35] - 2026-12-05

### 东财资金流跨主机失败保护
- `_em_fflow_request` 仅在首主机 DNS 预检失败时允许一次备用主机；本地冷却、403/429、远端断连和其他传输错误不再触发即时跨主机重试，避免同一采集批次扩大请求。
- 回归覆盖非 DNS 失败停止、冷却返回停止、DNS 单次回退及备用域名失败停止。

## [17.8.34] - 2026-12-05

### CLS 涨跌幅分布十档字段定案
- 审计保留期 31 份完整响应树，29 个合格 CLS 响应的十档字段均只出现在 `cls_market_emotion.up_down_dis.<field>`；五档上涨/下跌计数分别 29/29 精确合计 `rise_num`/`fall_num`，最高档分别 29/29 不小于涨停/跌停计数。
- 退役 10 个未限定裸叶名身份，登记并定案 10 个 CLS 精确路径；定义为包装层标签对应的涨跌幅分档证券家数，单位“只”。保留区间边界、特殊板块阈值、筛选全集及底层官方契约未确认的限制，不新增跨源映射。
- 未知字段由 428 条降至 418 条，状态冲突仍为 4。证据见[本轮裁决](docs/field_verification/adjudications/20261205_cls_market_distribution_bins.md)、[分布值审计](docs/field_verification/research/20261205_cls_market_distribution_bins_audit.csv)及[完整路径审计](docs/field_verification/research/20261205_cls_market_distribution_path_audit.csv)。

## [17.8.33] - 2026-12-05

### CLS `down_num` 来源内语义定案
- 将精确路径 `market_sources.cls_market_emotion.up_down_dis.down_num` 定义为 CLS 映射响应报告的跌停证券家数，单位“只”。29 个实际成功保留期样本均为非负整数；多个日期的财联社文章计数支持该角色。
- 12/04 raw 为 62、财联社文章为 60；中新经纬转载及两家盘后统计报 62。记录为统计范围差异，未按舍入处理，也未推定筛选条件或底层官方 API 身份。未知字段由 429 条降至 428 条，冲突仍为 4；不建立跨源映射。
- 详见[本轮裁决证据](docs/field_verification/adjudications/20261205_cls_market_down_num.md)及[保留期路径审计表](docs/field_verification/research/20261205_market_sources_up_down_dis_leaf_audit.csv)。

## [17.8.32] - 2026-12-05

### CLS `up_num` 来源内语义定案
- 将精确路径 `market_sources.cls_market_emotion.up_down_dis.up_num` 定义为 CLS 映射响应中的涨停证券家数，单位“只”。29/29 条实际成功历史响应均不小于同响应 `up_ratio_num`；11 个同日财联社文章锚定样本中，`up_ratio_num` 与公开数 11/11 相等，而 `up_num` 与文章数相等 1 次、高 1–9 只 10 次，故保留为不同字段并注明范围未明。
- `down_num` 暂不定案：11/24 与 12/1 的两个公开计数吻合，但 12/4 raw 为 62、文章为 60，范围差异尚未查明。未知字段由 430 条降至 429 条，冲突仍为 4；未建立跨源映射。
- 详见[裁决证据](docs/field_verification/adjudications/20261205_cls_market_limit_counts.md)及[保留期路径审计表](docs/field_verification/research/20261205_market_sources_up_down_dis_leaf_audit.csv)。

## [17.8.31] - 2026-12-05

### CLS 连板梯队晋级率路径定案
- 退役无法唯一识别数据的 `market_sources::continuous_rate` 裸叶路径，登记 CLS 连板梯队四条完整路径；一板、二板、三板晋级率以 7 组日期合格的相邻交易日样本定案，最大差异为 0.5 个百分点，不外推过滤和取整算法。
- 高度板率在 28 个保留期原始目录均为 `-`，按证据暂缓目标轮动，出现日期合格的非占位样本后重开。未验证字段仍为 430，冲突仍为 4。
- 详见[裁决证据](docs/field_verification/adjudications/20261205_cls_continuous_rate_path_evidence.md)。

## [17.8.30] - 2026-12-05

### 东财 Push2 镜像请求边界
- `push2 stock/get`、`clist/get`、`slist/get` 仅在 DNS 预检明确失败且 HTTP 未发出时，允许向另一个未冷却主机回退一次；DNS 不累计采集器连续失败熔断。远端断连、403/429、其他传输错误和本地冷却不触发跨组回退。保留各组现有限流与冷却。
- 12 月 5 日 `clist` 定向补采在冷却自然到期后分别向 Push2Delay 与 Push2 主域发出一次请求，均无 HTTP 响应并断连；正式 raw/meta 已恢复，失败与请求数保存在[证据记录](docs/field_verification/20261204/eastmoney_cooldown_20261204/20261205_push2delay_clist_retry.json)。
- 详见[冷却复核](docs/field_verification/research/20261205_eastmoney_cooldown_resume_probe.md)。

## [17.8.29] - 2026-12-05

### CLS `suspend_num` 停牌家数定案
- 将精确路径 `市场源(market_sources)::cls_market_emotion.up_down_dis.suspend_num` 定案为 CLS 市场情绪响应中的停牌证券家数，单位“只”。唯一日期合格的 2026-12-04 响应值为 4，与当日公开停牌清单和四份发行人公告相符；未知统计范围、盘中临停处理与一般日期规则仍保留边界。
- 其他 28 条成功历史响应没有足够的逐源日期锚，不计作逐日对照；不新增跨源映射。日常未验证字段由 431 条降至 430 条，冲突仍为 4。详见[裁决证据](docs/field_verification/adjudications/20261205_market_sources_suspend_num_evidence.md)。

## [17.8.28] - 2026-12-05

### KPL W8 历史回包复核
- 单次历史 W8 请求返回 23 行、每行 70 个槽位；既有注册表说明为 63 项。尾部 63–67 在样本中恒为 0，68–69 非零但尚无一手名称，不进行猜名写回。
- 同为 `Day=2026-11-20` 的 23 只股票价格与 11/22 留存 KPL 样本完全相同，但位置 60–62 的 PE 值各有 22/23 只发生变化；PE 语义状态保留，逐字段日期资格不再由 `Day` 或价格一致性代推。项目未知字段仍为 431，冲突 4。
- 详见[W8 回包与日期复核](docs/field_verification/research/20261205_kpl_w8_historical_schema_recheck.md)及原始样本。
- 再核对东财主机组隔离、冷却到期状态及 12/05 后续请求：当前冷却已过期，冷却后首请求仍断连；没有 403/429，不缩短保护或重复补采。详见[冷却复核追加记录](docs/field_verification/research/20261205_eastmoney_cooldown_resume_probe.md)。定向冷却回归 6 项通过。

## [17.8.27] - 2026-12-05

### CLS 路径与东财冷却复核
- 将 `market_sources` 的 `up_num`、`down_num`、`suspend_num` 裸叶名退役，登记 `cls_market_emotion.up_down_dis.*` 完整路径；公开计数与采集值有口径差异，三项语义均保留未验证，默认未验证数仍为 431。
- 归档东财 5 分钟弱断连冷却复核及 Push2Delay、Push2His 单源补采证据。冷却过期后首个请求仍 `RemoteDisconnected`，无 403/429；不调整速率或冷却策略。

## [17.8.26] - 2026-12-05

### 收敛 CLS 涨跌分布旧路径
- 对保留期内 31 份合格 CLS raw/meta 递归核对：旧根级 `up_down_dis` 不存在，当前唯一完整路径为 `cls_market_emotion.up_down_dis`。将旧的未限定身份退役，不改其子字段语义、单位或来源映射。
- 重算字段注册表投影与状态计数；修正 Sina `close`/`date` 在 17.8.24 退役后遗留的 2 条计数偏差。日常未知字段由 432 条降至 431 条。

## [17.8.25] - 2026-12-05

### 东财冷却补采诊断修正
- 冷却跳过复用上次断连文本时，诊断器曾把 `attempts=0` 误报为新一次远端断连；现优先按明确请求次数分类，并增加混合回退错误的回归覆盖。
- 12/05 01:38 对 Push2His 日 K 与 Push2Delay `clist/get` 进行冷却过期后的单次独立复验；两条路径首个真实请求仍被远端断开，后续请求按风险组冷却跳过。未观察到 403/429，也未获取新字段值。详见[冷却复核](docs/field_verification/research/20261205_eastmoney_cooldown_resume_probe.md)。
- `VERSION` 原为 17.8.22，与近期变更记录 17.8.24 不一致；本次同步至 17.8.25。

## [17.8.24] - 2026-12-05

### 排除 Sina `close` / `date` 占位路径
- 递归审计保留期内 29 份 Sina 扩展 raw/meta：20 只股票、财报和资金流记录完整且无错误标记；`close` 与 `date` 零次作为响应键出现，所有值命中仅来自项目写入的未决登记元数据。
- 将精确身份 `新浪(扩展API)::close`、`::date` 标记为 `disproved / not_field_schema_token` 并移出未知队列；采集器不再输出这两个待核占位码。未知字段由 434 条降至 432 条。
- 修正 Sina 字段参考表中过时的 `trade → close / 收盘价` 标签，按已核验的官方帮助页契约改为行情价格快照（不能默认视为收盘价）；未变更 `opendate`、`netamount` 及其现有参考映射。证据见[裁决记录](docs/field_verification/adjudications/20261205_sina_close_date_not_field.md)。
- 12/05 01:16 在既有冷却期后对 Eastmoney 失败接口做一次限量补采：Push2Delay 与 Push2 首次请求仍被远端断连，之后同风险组请求才按 5 分钟冷却跳过；Push2EX 分页仍为 0/57。没有 HTTP 403/429 证据，保留现有限流/熔断策略、不继续重试；详见[冷却复核](docs/field_verification/research/20261205_eastmoney_cooldown_resume_probe.md)。

## [17.8.23] - 2026-12-05

### 清除 Sina `net_amount` 非字段路径
- 递归审计保留期内 29 份 Sina 扩展 raw/meta：20 只股票/批次、三类财报容器与资金流记录完整且无错误标记；`net_amount` 零次作为响应键出现，29 次命中均来自项目写入的未决登记元数据。实际响应键 `netamount` 共出现 1,160 次。
- 将精确身份 `新浪(扩展API)::net_amount` 标记为 `disproved / not_field_schema_token`，保留原状态快照和逐批哈希；从采集器未决码列表移除，不改变接口请求、`netamount` 定义或项目映射文档。
- 未知字段由 435 条降至 434 条；证据见[裁决记录](docs/field_verification/adjudications/20261205_sina_net_amount_not_field.md)。

## [17.8.22] - 2026-12-04

### 东财 `slist` 龙头市场字段与冷却复核
- 复核确认 Push2、Push2Delay、Push2EX、DataCenter 的请求节奏与冷却组分别管理；弱断连仍按规范化主机组冷却 5 分钟，HTTP 429 按组遵从 `Retry-After`，连续 403 阈值也按组独立。现有证据不足以把冷却进一步拆到 URL 路径或缩短时长。
- 冷却到期后对 `slist` 做一次 20/20 定向补采，全部成功；该结果不证明 5 分钟冷却过严，也不确认实际命中的主机组。资金流、clist 等路径失败与此成功并存，说明端点可用性有差异，但未证明短冷却窗口内可安全互相绕过。
- 基于 11 个保留快照的 4,568 条同记录关系，定案精确路径 `东财-slist::f141` 为板块龙头股的东财 `secid` 市场前缀，与 `f140` 配套；零反例，4 条无龙头记录排除。明确请求该字段并增加回归，未创建跨源映射；该结论不确认来源实际数据日。证据见 [裁决记录](docs/field_verification/adjudications/20261204_slist_f141_evidence.md)。
- 新发现的 `slist::f141` 已验证，未知字段总数仍为 435；不把同名的其他东财接口字段语义合并。

## [17.8.21] - 2026-12-04

### ELTDX 客户端模型字段定案
- 按锁定版 ELTDX v3.3.2 官方字段/方法契约核验 `TradeTick.price_acc_raw` 的可转债毫元编码范围，以及 `AuctionSeries.points` 的竞价过程列表语义；不外推到未覆盖品种或当前未采集接口。
- 更新旧来源参考表中易误读的 `price_acc_raw` 标签，保留范围限制；全量保留期 raw/meta 路径扫描未发现这两类模型，未扩大日常采集。
- 未知字段从 437 条降至 435 条；其余 TDX 未验证路径保持待核，不创建跨源映射。

## [17.8.20] - 2026-12-04

### 东财接口轮换与 Fuyao 字段路径修复
- 修复 Eastmoney 资金流适配器对主机列表切片执行随机打乱但未写回的问题，使 Push2Delay 与 Push2His 的既定首选轮换实际生效；不改变主机组限速或冷却。
- 收盘后对 `em_fund_flow` 做一次授权单源补采：Push2Delay 首条请求真实远端断连，其余 19 股按组冷却跳过；不再重试。复核确认断连冷却不跨主机组，5 分钟策略保持不变。
- 修正 Fuyao 龙虎榜采集参数与响应数组提取，保留完整记录并使用响应 `trade_date`；定案小时热榜 `rank` 的来源语义，并将裸 `dragon_tiger` 输出容器移出未知字段。
- 依据官方龙虎榜契约与保留期原始路径审计，登记并核验九个完整字段路径（榜单类型、响应计数、记录数组、去重股票数、时间戳、交易日、概念列表、机构净买入和游资净买入）。未知字段从 439 条降至 437 条；`ulist239.f63` 维持未验证并暂缓重复破解。
- 来源契约注册支持为历史基线叶名保存精确 `path`，并兼容现有尖括号路径占位符；保持已有基线身份和注册表回放兼容。

## [17.8.19] - 2026-12-04

### KPH 成交额字段定案与东财冷却复核
- 基于 4 个保留请求日期和公开收盘资料，定案 KPH `szln`、`qscln`、`s_zrcs`、`q_zrcs` 的成交额角色与原始单位万元；保留 11/04 公开口径残差，不建立跨源映射，也不授予来源日期锚。未知字段从 443 条降至 439 条。
- 复核确认不同 Push2 主机组保持独立节奏/冷却，同一主机下各路径共用主机组冷却；12/04 资金流失败发生于冷却到期后的真实请求，不额外补采或放宽限流。更正过时注释，本次不改网络行为。

## [17.8.18] - 2026-12-04

### KPH 市场人气文字标签定案
- 审计保留期内全部 5 份 `market_emotion_kph` 响应，将 `开盘红(Levistock适配)::sign` 确认为市场人气判断文字标签；结论不外推官方 API schema、来源实际日期、标签阈值或算法，也不创建跨源映射。

## [17.8.17] - 2026-12-04

### 东财冷却边界说明
- 修正网络层和数据源注释，明确 Push2 主域别名共组，Push2Delay 与 Push2EX 独立；HTTP 429 与无状态断连均按规范化主机组处理，429 遵循 `Retry-After`。本次不改变运行策略。

## [17.8.16] - 2026-12-04

### 东财端点冷却范围与 KPH `flat` 定案
- 明确 HTTP 429 改为按规范化主机组隔离：Push2 主域别名共组，Push2Delay 与 Push2EX 独立；保留东财全局节流、`Retry-After`、同组退避和旧共享状态到期兼容。
- 根据固定 Levistock 适配器和三组请求日期对齐的公开平盘统计，将 `开盘红(Levistock适配)::flat` 定案为该精确路径的平盘股票计数；不建立跨源映射，不确认 KPH 来源实际日期或统计总体。
- 补采目标日 2026-12-03 的东财日 K 线：20/20 股票均返回 150 条记录且最后日期为 2026-12-03。

## [17.8.15] - 2026-12-04

### KPH 涨停原因字段拆分
- 基于 KPH `HisLimitResumption` 完整样本，将历史裸 `reason` 拆为 `[16]` 简短标签和 `[17]` 详细说明两个精确字段并分别定案；旧歧义身份退出破解队列，不建立跨源映射。
- 字段路径审计现在识别嵌套位置数组的数字索引，避免将不同槽位折叠成同一列表容器。

## [17.8.14] - 2026-12-04

### 东财冷却复核与补采保护
- 复核确认单个 `RemoteDisconnected` 只冷却对应 Push2 主机组 5 分钟；明确 HTTP 429 才共享 Push2 家族冷却。冷却到期后的 `em_fund_flow` 单源补采仍遭远端无状态断连，因此不放宽此退避，也不继续重复请求。
- 修复 `--only` 单源刷新失败且质量低于旧样本时覆盖旧成功 raw 的问题；保留质量更好的既有快照并记录本次失败。同步更正过时的冷却范围说明。

## [17.8.13] - 2026-12-04

### Ulist f63 最新样本复核
- 核验 2026-12-03 的 Ulist239 样本 20/20 条均由 `f297` 与同记录 `f124` 确认交易日期；样本日期确认不等于字段语义确认。
- 复核 AxData TDX 竞价参考路由的来源日期资格，并在 08:00 后单独补采 ZHB；来源日期未确认或仍滞后的材料不用于定案。
- `ulist239.f63` 保持未验证并暂缓；本轮没有新字段定案或注册表改动。

## [17.8.12] - 2026-12-04

### 东财冷却范围校准
- 无 HTTP 状态的 Push2 远端断连只冷却故障主机组 5 分钟，不再因跨主机弱断连触发家族级熔断；未冷却的备用主机可继续。
- 保留明确 HTTP 429 对 Push2、Push2Delay、Push2EX 的共享冷却及 `Retry-After`，并保留分主机请求节奏与全局低速限制。
- 更新补采回退测试、每日运行规约和东财冷却复核结论。

## [17.8.11] - 2026-12-04

### 东财参考路线续采与限流状态
- 修复 efinance 定向续采路由名不匹配：现在识别仓库函数名、`daily_sample` 名称及 clist 分页事件名。
- 参考路线汇总区分本地 `provider_cooldown` 预拦截与真实上游 403/429；补采实测 Push2 仍发生无 HTTP 状态的远端断连，因此保留 5 分钟端点冷却，不放宽速率。

## [17.8.10] - 2026-12-04

### 全保留历史目标轮动
- 对 33 个有效交易日的保留采集历史完成未知字段资格轮动；本地碰撞合格但未暂缓的目标为 0，未更新主字典。
- 区分 373 条无可绑定运行时样本路径、69 条恒定路径、2 条低信息路径及其他排除项，避免把无样本或无信息误报为已破解。

## [17.8.9] - 2026-12-04

### 碰撞目标轮动
- 新增带证据哈希的字段级暂缓台账，执行已审阅的无进展目标轮出决定；相同证券仅增加采集日期不会自动重开。
- 报告明确列出暂缓目标及重开条件；暂缓目标不会作为锚，显式探索时仍可作为比较字段。
- 离线测试禁用绕过 Python socket mock 的 Rust TDX 客户端，避免测试连接通达信公网服务器。

## [17.8.8] - 2026-12-04

### 碰撞候选与破解
- 数值方法候选至少覆盖 3 只不同证券，并在报告中呈现独立证券数，避免把少数股票的跨日重复观察误当成独立样本。
- 候选诊断优先显示独立证券样本不足；部分未知血缘路径跳过不再掩盖已有同提供方对照的主要缺口。
- 复核 `ulist239.f63` 的 20 条 IPO 日历相关性线索：只涉及 2 只股票及其 1992 年上市事件指标；不据此定案，字段继续保持未知。

## [17.8.7] - 2026-12-04

### 字段破解与证据
- 登记并定案 `market_sources.plate_rotation_matrix.plates[].cells[].date` 为矩阵列日期标签的逐单元重复值；27 个完整矩阵批次、5,400 组配对零差异。明确不将其解释为目录日或通用来源实际数据日，来源身份仍未确认。

## [17.8.6] - 2026-12-03

### 字段破解与证据
- 定案 `market_sources.cls_market_emotion.up_down_dis.flat_num` 为 CLS 映射响应中的平盘证券计数（只）。依据包括 Levistock 0.1.8 的精确路径说明、28 个成功响应快照，以及财联社 2026-11-04 收市报道的一次同日逐值核对；不外推来源身份、统计范围、停牌口径或普遍来源日期。

## [17.8.5] - 2026-12-03

### 字段破解与证据整理
- 定案 `market_sources::day` 为 KPL `ChangeStatistics` 响应日期标签，核实原始 `Day` 到归一化 `kpl_sentiment.day` 的映射；明确该标签不是来源实际数据日或日期继承锚。
- 审阅并搁置 `ulist239.f63` 的 20 条低覆盖相关性线索，保存审计证据，避免重复破解；等待更广证券样本或新的独立证据。

## [17.8.4] - 2026-12-03

### 参考采样与风控
- 修正 efinance 全市场行情采样的 A 股 `fs` 过滤串，避免深市股票漏出目标池；分页固定按代码排序，并支持只续采指定 efinance 路线。
- 将 efinance 续采缓存绑定到完整请求身份，参数变更后不会复用旧 URL/筛选结果。
- 核对东财节奏与冷却范围：Push2 主组 0.25 RPS、Push2Delay 1.0 RPS、Push2EX 0.6 RPS 分组限流；单次无响应仅端点暂停 5 分钟，两组独立断连才共享固定 5 分钟，HTTP 429 单独退避，DataCenter 不纳入家族暂停。

## [17.8.3] - 2026-12-03

### 字段破解与日期规则
- 复核 `market_sources` 根级涨跌计数字段身份：退役四条无效旧路径，定案 CLS 与 KPL 两组精确嵌套路径；CLS 平盘计数保留为未验证。

### 采集与网络安全
- 新增 `main.py --research`，按短线收盘、中线业绩和长线企业质量生成三份新版个股报告。报告标明各数据域的来源、日期与缺失，并支持与原报告并行对照。
- 将新版策略与市场报告接入 `--val --mak --research`。两者使用日期验收一致的股票池和收盘行情，展示策略覆盖、市场广度、成交与行业分布。ZHB 覆盖不足时复用独立缓存内的腾讯收盘行情。
- 调整新版策略报告，按日期合格成交记录筛查异常放量、相对趋势和质量估值。分别列出简称风险、可比估值进出、已披露业绩与同日连板质量。
- 修复 ZHB 简称兼容属性重复声明导致的读取异常。报告上传统一从仓库根目录解析凭据，支持定义在公共模块中的新版运行器。
- 修正字段采集 `--dry-run` 会触达 TDX、腾讯和东财网络的行为；预览现在只读本地状态，并拒绝与会联网或写入的股票池刷新选项组合。
- 修复 AxData 全接口参考采样误把 `request` 适配器包装为不兼容的 `call` 协议，并避免把普通连续失败或已过期的本地冷却误恢复成持续源熔断；真实 HTTP 403/429 仍会阻止断点重试。
- 将交易所全市场列表接口的 20 股筛选合并为一次批量请求，避免每只股票重复下载三所完整上市名录；东财无状态断连的端点/家族暂停固定 5 分钟，不沿用历史弱信号等级；HTTP 429 继续按独立强信号退避。
- 将参考采样器的东财熔断从全源缩小到接口级，避免 Push2Delay 冷却阻断独立东财接口或 efinance 路线；支持限定来源续采并保留完整日汇总。网络层补齐 CNInfo 详情检查所需的 HEAD 请求，并修正交易所历史列表和通达信定点复权参数。

## [17.8.2] - 2026-12-03

### 破解范围与日期证据
- 将破解配对、路线关系审查和跨字段日期见证统一限定在已确认的同一上游提供方族内；通达信、同花顺、东财以及 KPH/KPL 等不同来源保持隔离。
- 路线审查除同名完整路径外，增加同股票、同样本键、同来源日和同阶段的异名精确值线索；日期值、零值和缺失值不作异名匹配，结果不自动证明字段语义或停采。
- 撤下依赖跨提供方数值的活动批次/日期见证配置，保留原研究和历史报告；同族路线值相等只作关系线索，不单独证明完整接口可替代。
- 补充跨提供方批次日期见证拒绝回归，避免异源数值进入日期资格判定。
- 在碰撞报告中新增 AxData/efinance 接口级参考证据层；完整默认采集逐项采样 AxData 257 个接口和固定版本 efinance 18 条东财路线。逐股接口覆盖当前 20 股池，市场、批量和动态接口按各自参数范围记录；请求经项目限流串行执行，响应与逐接口状态单独归档。参考数据不作为独立来源、不进入正式碰撞，也不自动改变主字典或停采策略。
- 对同日增量采集只保留白名单内的活动被动路线比较；旧 KPH/KPL 被动键移入历史区，避免重新进入活动证据汇总。

## [17.8.1] - 2026-12-03

### 字段破解与证据
- 将复合市场源未限定的涨跌计数旧路径退役，登记 CLS、KPL 的精确嵌套路径；来源内确认四条上涨/下跌计数，保留 CLS 平盘计数待核，并记录保留期样本及公开收盘核对。
- 将数值候选限定在同一提供方的官方契约锚范围；排除跨提供方字段配对。接口替代审计只比较已确认同族的运行源，KPH/KPL 等不同来源族保持隔离。
- 停止每日 AxData 验证与碰撞报告中的 KPH/KPL 跨产品被动比较；历史对照保留归档，当前汇总仅纳入通达信内部路线证据。
- 将候选算法版本升至 `collision-candidate-v10`，避免旧跨提供方候选审阅误附着到新范围。

## [17.8.0] - 2026-12-02

### 采集与数据质量
- 明确来源日期、补采时点和碰撞资格的边界，修复历史采集、子接口续采及来源元数据处理问题。
- 加固东方财富接口响应完整性、失败诊断和冷却处理；不以空响应代替采集成功。

### 碰撞与字段治理
- 隔离 KPL Type=1 实时字段与 Type=5 历史原始列，避免把一种接口模式的释义套用到另一种模式。
- 修正字段完整路径、候选筛选和注册表 parity；碰撞报告查询与候选证据读取支持 gzip 报告。
- 按保留期样本和公开资料更新字段裁决与研究证据；详细结论见字段验证目录中的逐轮记录。

### 报告与统一层
- 报告改用统一连板信息入口；统一明确来源类别和兼容时间标签不代表实际观测日期。
- 更新缓存时效说明，使文档与现有 TTL 实现一致；未改变缓存策略。

## [17.7.0] - 2026-11-25

- 强化五大报告的行情日期筛选、评估覆盖说明和缺失数据提示。
- 补充官方字段契约、行情日期锚及来源内核验，修正若干历史字段映射与日期解释。
- 调整采集、数据路由和碰撞证据处理；逐项范围与证据见[详细变更归档](docs/CHANGELOG_ARCHIVE.md)。

## 更早版本

17.6.3 及更早版本的逐项记录均保留在[详细变更归档](docs/CHANGELOG_ARCHIVE.md)。
