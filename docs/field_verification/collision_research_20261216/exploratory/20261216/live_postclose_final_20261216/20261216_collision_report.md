# 全源对撞报告（20261216）

> 交易数据窗口配置：近 7 个交易日（`--window`），行情数据截至 20261216
> 行情窗口：20261208 ~ 20261216（7 个不同交易日）｜字段 1314 个｜样本值 237525 条
> 新闻/公告自然日窗口：20261210 ~ 20261216
> 主攻目标（unverified）=0｜可审定新候选=0｜首次发现新候选对=0｜已登记关系复验=0｜异号同义 0 / 同号镜像 0

> **规则**：L1 每日需≥18 组有效配对，并至少有5 组信息配对；双方同时为 0 或同时缺失不计命中率，一侧为 0、另一侧非 0 按失配计。信息配对命中率≥90%，且覆盖至少 3 个独立交易日/自然事件日；同提供方不同路线的对照不增加独立提供方证据；盘中行情快照按实际来源采集时刻从收盘碰撞输入整体排除；采集时段未知的快照不计入 L1。JSON `daily_sample_counts` 与 `daily_informative_sample_counts`分别保留每日有效配对数和 L1 信息配对数。（详见 `COLLISION_RULES.md`）。本引擎只发现、不写字典；新定案须按裁决工作流写入 field_registry.json，再重生成视图并验证 parity；不得编辑生成的 field_dict.md。

---

## 一、L1 / L1-U 新候选 — 异号同义（跨编号，高价值）(0)

_本轮无异号同义候选。_


## 二、L1 / L1-U 新候选 — 同号镜像（同编号，低优先级）(0)

_本轮无同号镜像候选。_


## 三、已登记映射的本窗口复验（0）

_这些关系已在主注册表登记，只用于观察当前样本是否仍支持既有映射；它们不是新的未知字段候选，也不能再次提交为新定案。_

_本轮没有已登记关系进入复验窗口。_


## 四、L4 存疑候选（0）

_本轮无 L4 候选。_


## 五、已证伪护栏命中（被拦截的伪结论候选）（0）

_本轮无护栏命中（未产出与已证伪结论冲突的候选）。_


## 六、主动方法候选（不直接定案）（0）

_候选可能来自稳健相关、仿射公式、逐股时间序列或字段标签线索；每项保留样本日期和来源，仍需人工复核并以独立证据终判。_

_本轮无达到门槛的主动方法候选。_


## 七、日期与数据质量告警（152）

- 20261017: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261018: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261031: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261101: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261107: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261114: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261121: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261122: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261123: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261128: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261129: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261205: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261206: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261207: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261210: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 行情窗口交易日 20261209 无对应采集目录；不会用更早交易日补位，需结合其他采集目录的来源日期检查实际覆盖
- 行情窗口交易日 20261210 无对应采集目录；不会用更早交易日补位，需结合其他采集目录的来源日期检查实际覆盖
- 20261208/push2: 采集状态 failed
- 20261208/axdata: 采集状态 failed
- 20261208/em_kline_f61: 采集状态 partial
- 20261208/em_fund_flow: 采集状态 partial
- 20261208/push2ex: 采集状态 partial
- 20261208/clist: 采集状态 partial
- 20261208/st_list: 采集状态 partial
- 20261208/zhb: 采集状态 partial
- 20261208/axdata: 来源状态为 failed，快照跳过
- 20261208/clist: 来源状态为 partial，样本按部分快照参与
- 20261208/clist: 没有可用记录，快照跳过
- 20261208/em_fund_flow: 来源状态为 partial，样本按部分快照参与
- 20261208/em_fund_flow: 没有可用记录，快照跳过
- 20261208/em_kline_f61: 来源状态为 partial，样本按部分快照参与
- 20261208/em_kline_f61: 没有可用记录，快照跳过
- 20261208/push2: 来源状态为 failed，快照跳过
- 20261208/push2ex: 来源状态为 partial，样本按部分快照参与
- 20261208/st_list: 来源状态为 partial，样本按部分快照参与
- 20261208/st_list: 没有可用记录，快照跳过
- 20261208/tdx_f10: 没有可用记录，快照跳过
- 20261208/tdx_f10_more: 没有可用记录，快照跳过
- 20261208/zhb: 来源状态为 partial，样本按部分快照参与
- 20261208/zhb: 来源有效交易日 20261207 不在本轮行情交易日窗口，快照跳过
- 20261214/push2: 采集状态 partial
- 20261214/axdata: 采集状态 failed
- 20261214/market_sources: 采集状态 partial
- 20261214/em_kline_f61: 采集状态 partial
- 20261214/em_fund_flow: 采集状态 partial
- 20261214/ulist239: 采集状态 failed
- 20261214/push2ex: 采集状态 partial
- 20261214/clist: 采集状态 partial
- 20261214/slist: 采集状态 failed
- 20261214/axdata: 来源状态为 failed，快照跳过
- 20261214/clist: 来源状态为 partial，样本按部分快照参与
- 20261214/clist: 没有可用记录，快照跳过
- 20261214/em_fund_flow: 来源状态为 partial，样本按部分快照参与
- 20261214/em_fund_flow: 没有可用记录，快照跳过
- 20261214/em_kline_f61: 来源状态为 partial，样本按部分快照参与
- 20261214/market_sources: 来源状态为 partial，样本按部分快照参与
- 20261214/push2: 来源状态为 partial，样本按部分快照参与
- 20261214/push2ex: 来源状态为 partial，样本按部分快照参与
- 20261214/slist: 来源状态为 failed，快照跳过
- 20261214/tdx_f10: 没有可用记录，快照跳过
- 20261214/tdx_f10_more: 没有可用记录，快照跳过
- 20261214/ulist239: 来源状态为 failed，快照跳过
- 20261215/zhb: 采集状态 partial
- 20261215/push2: 采集状态 partial
- 20261215/market_sources: 采集状态 partial
- 20261215/em_kline_f61: 采集状态 partial
- 20261215/em_fund_flow: 采集状态 partial
- 20261215/ulist239: 采集状态 failed
- 20261215/push2ex: 采集状态 partial
- 20261215/clist: 采集状态 partial
- 20261215/slist: 采集状态 failed
- 20261215/st_list: 采集状态 partial
- 20261215/clist: 来源状态为 partial，样本按部分快照参与
- 20261215/clist: 没有可用记录，快照跳过
- 20261215/em_fund_flow: 来源状态为 partial，样本按部分快照参与
- 20261215/em_kline_f61: 来源状态为 partial，样本按部分快照参与
- 20261215/market_sources: 来源状态为 partial，样本按部分快照参与
- 20261215/push2: 来源状态为 partial，样本按部分快照参与
- 20261215/push2ex: 来源状态为 partial，样本按部分快照参与
- 20261215/slist: 来源状态为 failed，快照跳过
- 20261215/st_list: 来源状态为 partial，样本按部分快照参与
- 20261215/st_list: 没有可用记录，快照跳过
- 20261215/tdx_f10: 没有可用记录，快照跳过
- 20261215/tdx_f10_more: 没有可用记录，快照跳过
- 20261215/ulist239: 来源状态为 failed，快照跳过
- 20261215/zhb: 来源状态为 partial，样本按部分快照参与
- 20261216/zhb: 采集状态 partial
- 20261216/zhb: meta 标记 partial 但 raw 文件缺失
- 20261216/push2: 采集状态 partial
- 20261216/market_sources: 采集状态 partial
- 20261216/em_kline_f61: 采集状态 partial
- 20261216/em_kline_f61: meta 标记 partial 但 raw 文件缺失
- 20261216/em_fund_flow: 采集状态 partial
- 20261216/ulist239: 采集状态 failed
- 20261216/push2ex: 采集状态 partial
- 20261216/clist: 采集状态 partial
- 20261216/slist: 采集状态 failed
- 20261216/st_list: 采集状态 partial
- 20261216/clist: 来源状态为 partial，样本按部分快照参与
- 20261216/clist: 没有可用记录，快照跳过
- 另有 52 条告警，详见同名 JSON 报告。

---

> 数据来源：通达信 / 项目字段对撞体系。以上为方法论梳理，不构成投资建议。

## 来源身份状态（不参与字段语义定案）

_FTShare 公共 REST 接口已进入日常采集；官方字段契约仅与同一运行源内的目标作语义锚，底层数据提供方仍未确认。强匹配列在 L1-C，不混入独立来源 L1。_
_旧私有托管 MCP 采集器已退役，历史样本仅供 `--all` / `--exploratory` 追溯。_

## 官方契约锚候选 L1-C（0）

_L1-C 使用逐字段审定的同提供方官方接口契约语义作锚，并满足多日数值匹配门槛；该配对不作为独立来源证据，也不自动定案。_

_本轮无达到多日门槛的官方契约锚候选。_

## 字段时效与来源日期证据

_字段语义关系和来源日期可信度分开记录。`source_dates_confirmed` 表示两侧入选样本都有来源或记录级日期；`semantic_only_date_unconfirmed` 只支持缓变/静态字段的语义关系，不证明数据新鲜度或具体有效日期；`same_source_dates_inferred` 表示字段通过同一来源、同一证券行内已验证日期锚继承日期，不能外推到其他响应或来源；`same_provider_route_dates_inferred` 表示日期仅在已确认同一提供方族的两条路线之间，按同股同日精确值推断；不代表目标接口自身提供了日期，也不能外推到其他提供方。未分类字段按来源日期严格门控。_

策略状态：`ok`；逐源分类字段 80，保守默认未分类字段 1234。L1/L1-C 日期证据：来源日期已确认 0 条，同源行日期见证推断 0 条，同提供方路线值见证推断 0 条，仅语义证据且日期未确认 0 条，其他日期未确认 0 条。

| 同源行日期锚 | 来源 | 证据范围 | 行数 | 确认 | 冲突 | 无效锚 | 覆盖字段样本 |
|:--|:--|:--|--:|--:|--:|--:|--:|
| `row_date_witnesses` | `东财-ulist239(np/get)` | `verified_field_semantics` | 20 | 20 | 0 | 0 | 4800 |
| `row_timestamp_witnesses` | `东财-push2(stock/get)` | `verified_field_semantics` | 37 | 37 | 0 | 0 | 4218 |
| `row_timestamp_witnesses` | `东财-ulist239(np/get)` | `verified_field_semantics` | 20 | 20 | 0 | 0 | 4800 |
| `row_timestamp_witnesses` | `开盘啦(kpl_limit_up_detail)` | `verified_field_semantics` | 230 | 230 | 0 | 0 | 7820 |

_本轮 L1/L1-C 没有仅凭静态或缓变字段、且来源日期未确认的关系。_

## 来源字段覆盖与碰撞参与

_窗口字段值样本是经日期筛选、重复折叠和快照择优后载入的非空值；数值对照只允许同提供方的官方契约锚，跨提供方字段对已排除。官方契约字段须有逐字段审定证据；契约语义本身不证明数据源独立。_

| 来源 | 已确认字段 | 契约已确认 | 契约锚 | 独立锚 | L1-C 锚 | 窗口字段 / 字段值样本 / 交易日 |
|:--|--:|--:|--:|--:|--:|--:|
| axdata | 34 | 0 | 0 | 0 | 0 | 34 / 1067 / 2 |
| baidu | 3 | 0 | 0 | 3 | 0 | 0 / 0 / 0 |
| clist | 30 | 9 | 9 | 30 | 0 | 0 / 0 / 0 |
| cls | 26 | 14 | 14 | 26 | 0 | 5 / 500 / 0 |
| cninfo | 11 | 5 | 5 | 11 | 0 | 0 / 0 / 0 |
| datacenter | 71 | 24 | 24 | 71 | 0 | 0 / 0 / 0 |
| eltdx | 315 | 241 | 241 | 315 | 0 | 116 / 4491 / 4 |
| em_fund_flow | 15 | 0 | 0 | 15 | 0 | 0 / 0 / 0 |
| em_hot | 39 | 0 | 0 | 39 | 0 | 0 / 0 / 0 |
| em_kline_f61 | 12 | 1 | 1 | 12 | 0 | 2 / 16 / 2 |
| etf | 16 | 11 | 11 | 16 | 0 | 14 / 35720 / 3 |
| event_dc | 203 | 186 | 186 | 203 | 0 | 207 / 125895 / 4 |
| exchange | 16 | 11 | 11 | 16 | 0 | 0 / 0 / 0 |
| ftshare | 6 | 0 | 0 | 0 | 0 | 0 / 0 / 0 |
| ftshare_rest | 32 | 31 | 31 | 0 | 31 | 32 / 2538 / 4 |
| fuyao | 149 | 132 | 132 | 149 | 0 | 20 / 1600 / 4 |
| kph | 31 | 0 | 0 | 31 | 0 | 15 / 3060 / 3 |
| kpl | 19 | 1 | 1 | 19 | 0 | 28 / 7820 / 4 |
| market_sources | 127 | 1 | 0 | 0 | 0 | 99 / 2912 / 4 |
| news_wscn_cctv | 1 | 1 | 0 | 0 | 0 | 2 / 62 / 0 |
| push2 | 90 | 17 | 17 | 90 | 0 | 114 / 4218 / 3 |
| push2ex | 41 | 3 | 3 | 41 | 0 | 44 / 7912 / 4 |
| reports | 43 | 0 | 0 | 43 | 0 | 0 / 0 / 0 |
| research_sina | 3 | 3 | 0 | 0 | 0 | 6 / 480 / 0 |
| sina | 33 | 0 | 0 | 33 | 0 | 39 / 3450 / 5 |
| sina_extended | 6 | 3 | 3 | 6 | 0 | 4 / 320 / 4 |
| slist | 6 | 0 | 0 | 6 | 0 | 1 / 20 / 1 |
| sse_e_interaction | 16 | 11 | 11 | 16 | 0 | 8 / 160 / 0 |
| st_list | 0 | 0 | 0 | 0 | 0 | 6 / 1898 / 1 |
| tdx | 299 | 165 | 165 | 299 | 0 | 58 / 5120 / 4 |
| tencent | 84 | 0 | 0 | 84 | 0 | 88 / 7032 / 4 |
| ulist239 | 85 | 4 | 4 | 85 | 0 | 240 / 4800 / 1 |
| zhb | 246 | 26 | 26 | 246 | 0 | 120 / 4510 / 2 |

| 来源 | 破解目标 | 比较字段 | 作目标比较 | 作右侧比较 | L1-C 锚比较 | L1 / L1-C / L4 关系 | 方法候选涉及 |
|:--|--:|--:|--:|--:|--:|--:|--:|
| axdata | 0 | 31 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| baidu | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| clist | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| cls | 0 | 2 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| cninfo | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| datacenter | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| eltdx | 0 | 90 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| em_fund_flow | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| em_hot | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| em_kline_f61 | 0 | 1 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| etf | 0 | 7 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| event_dc | 0 | 134 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| exchange | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| ftshare | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| ftshare_rest | 0 | 28 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| fuyao | 0 | 15 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| kph | 0 | 10 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| kpl | 0 | 21 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| market_sources | 0 | 85 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| news_wscn_cctv | 0 | 2 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| push2 | 0 | 91 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| push2ex | 0 | 31 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| reports | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| research_sina | 0 | 2 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| sina | 0 | 32 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| sina_extended | 0 | 4 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| slist | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| sse_e_interaction | 0 | 6 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| st_list | 0 | 4 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| tdx | 0 | 55 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| tencent | 0 | 77 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| ulist239 | 0 | 172 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| zhb | 0 | 102 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |

## 同提供方接口/字段路径重叠审阅（不自动停采）

此处只比较来源谱系已确认属于同一提供方的不同运行源。先对齐同名完整路径；另将同股票、同样本键、同来源日期和同阶段下不同字段名的精确非零值作为异名路线候选。异名候选排除日期值、空值和零值，避免把常见占位或同值异义误认为字段映射。跨提供方和血缘未确认的来源对已排除。来源日期未确认时，仅同一采集目录、同一阶段且采集时间相差不超过阈值的结果可显示为同批次线索，不计为日期确认。样本值相等只说明观测范围内的路线重叠，不证明字段语义相同或整条路由可删除。只有接口字段覆盖、唯一字段、备用关系和复验策略均核实后，才可调整采集路由。
同提供方可比较来源对 23 组；排除不同提供方 168 组；排除血缘未确认 86 组；有路径重叠的来源对 2 组；保留详情 2 组；路径身份歧义 0 项；异名路径精确值候选 2 组、强样本匹配 0 组，其中无多重映射歧义 0 组；另有同批次但来源日期未确认的全等样本 1 组；因计算预算未评估 0 组、候选匹配记录截断 0 条；采集自动停用：否。

| 来源 A / 仓库 | 来源 B / 仓库 | 血缘关系 | 同名路径观测 | 共同/强路径 | 失配路径/失配样本/近似样本/未对齐样本 | 异名值观测 | 候选/强值/无歧义强匹配 | 异名路径样例 | A/B 独有路径 | 强匹配完整路径样例 |
|:--|:--|:--|:--|--:|--:|:--|--:|:--|:--|:--|
| `eltdx` / https://github.com/electkismet/eltdx | `tdx` / https://github.com/yanwei99521/easy-tdx, https://github.com/electkismet/eltdx | same_confirmed_provider_family | insufficient_aligned_evidence | 1/0 | 0/0/0/0 | capture_batch_exact_values | 2/0/0 | `quote_snapshot.amount` ↔ `amount` (同批全等/日期未确认 80/80, 25 股); `shortline.float_shares` ↔ `liutongguben` (候选 72/80, 25 股) | 115/57 | — |
| `kph` / https://github.com/electkismet/AxData, https://github.com/fleetinglife/levistock | `kph_get_zttt` / https://github.com/electkismet/AxData, https://github.com/fleetinglife/levistock | same_confirmed_provider_family | observed_value_differences | 3/0 | 1/9/0/0 | none | 0/0/0 | — | 12/8 | — |

同名路径强匹配不得有值失配、未对齐样本或低信息常量，并达到每条路径至少 5 个信息样本、3 个不同样本日期、3 只证券；异名路径强匹配还须有来源日期确认，至少满足同样本数、3 个数据日期和 3 只证券，且所有可比信息样本完全相等。近似舍入只作为独立线索，不计强匹配；该筛选只产生路由复核候选，不取代现有接口专用退出和复验规则。来源上下文上限 50000，每路值索引上限 150000；未确认日期的同批次比较要求采集时间间隔 ≤600 秒。达到预算上限的来源对会明确标为未评估，不能据此认定无重叠。

## 聚合/客户端仓库接口级核验（单独证据层）

AxData 与 efinance 是多接口客户端/汇总仓库，不作为独立行情来源。下表先按接口、底层提供方和项目路线归属，再显示项目已保存的路线观测；其内容不会加入跨提供方字段候选、主字典定案或自动停采。

AxData 固定快照 `f8ce3cee989717d79c7ad8f73b42f93c6dbd87e8`：接口 257 个、字段位置 3343 个；交叉表状态 `ok`。来源代码分布：
`cls` 12, `cninfo` 32, `eastmoney` 13, `exchange` 3, `kph` 9, `sina` 60, `tdx` 91, `tdx_ext` 31, `tencent` 6

最近全接口参考采样：`20261216` （closed），状态 `partial`；AxData 257 个接口，efinance 18 条路由。
请求数是项目网关可观测调用；不包含 TDX 适配器内部 socket 调用和提供方内部重试。

| 仓库接口 | 仓库声明的提供方 | 项目对应路线 | 静态接口关系 | 每日采样 / 已存路线观测 |
|:--|:--|:--|:--|:--|
| `stock_shortline_indicators_tdx` | `tdx` | TDX-eltdx(适配层)::shortline | `direct_call` (EE1) | 采样 `collected` (20/20 请求)；20261216 `observing`; endpoint `AxData request_interface('stock_shortline_indicators_tdx') over TDX; stats_root supplied from project ZHB ZIP` → `Direct AxData interface call; request params include code and newest project ZHB ZIP path` |
| `tencent_realtime_snapshot` | `tencent` | 腾讯(qt.gtimg)::raw_tencent.json | `same_endpoint_candidate` (EE1) | 采样 `collected` (20/20 请求)；20261216 `observing`; endpoint `https://qt.gtimg.cn/q=` → `https://qt.gtimg.cn/q=` |
| `eastmoney_stock_realtime_snapshot` | `eastmoney` | 东财-ulist239(np/get)::raw_ulist239.json | `same_endpoint_candidate` (EE1) | 采样 `blocked_interface` (0/1 请求)；无该接口的逐日数值证据; endpoint `https://push2.eastmoney.com/api/qt/ulist.np/get` → `https://push2delay.eastmoney.com/api/qt/ulist.np/get` |

efinance 固定快照 `c8fd370a3109b2d14a121e3a32a86e9c8354b01b` 将下列接口归到东方财富；这是客户端对响应的解析，不是东财官方字段字典。接口清单见 `docs/efinance_eastmoney_review_20261105.md`。

| efinance 函数 / 接口 | 项目对应路线 | 每日采样 / 核验说明 |
|:--|:--|:--|
| `get_realtime_quotes_by_fs` · `/api/qt/clist/get` | direct pinned-route sample | `partial`; 匹配 2/20 股；Market-scope clist route; page through the pinned A-share fs filter until all target codes are found or the result set is exhausted. |
| `get_quote_history_single` · `/api/qt/stock/kline/get` | direct pinned-route sample | `provider_cooldown`; 匹配 0/20 股；Directly sample a bounded 90-day daily-adjusted history window per stock. |
| `get_history_bill` · `/api/qt/stock/fflow/daykline/get` | direct pinned-route sample | `provider_cooldown`; 匹配 0/20 股；Directly sample the latest 100 daily money-flow rows per stock. |
| `get_today_bill` · `/api/qt/stock/fflow/kline/get` | direct pinned-route sample | `provider_cooldown`; 匹配 0/20 股；Directly sample the pinned latest-session minute money-flow route; retain capture phase and verify its actual date before collision use. |
| `get_base_info` · `/api/qt/stock/get` | direct pinned-route sample | `provider_cooldown`; 匹配 0/20 股；Directly sample the pinned stock/get field set per stock; preserve endpoint-scoped fNN identity. |
| `get_deal_detail` · `/api/qt/stock/details/get` | direct project-limited sample | `provider_cooldown`; 匹配 0/20 股；Sample the latest 100 detail rows per stock, not efinance's unbounded million-row request. |
| `get_latest_quote` · `/api/qt/ulist.np/get` | direct pinned-route sample | `provider_cooldown`; 匹配 0/20 股；Directly sample one Ulist request containing the complete 20-stock pool; fNN remains Ulist-specific. |
| `get_latest_ndays_quote` · `/api/qt/stock/trends2/get` | direct project-limited sample | `provider_cooldown`; 匹配 0/20 股；Use the pinned efinance 1-minute route with ndays=1; preserve raw trend tuples. |
| `get_top10_stock_holder_info` · `emh5.eastmoney.com/api/GuBenGuDong/GetFirstRequest2Data + GetShiDaLiuTongGuDong` | direct project-limited sample | `sampled`; 匹配 0/20 股；Fetch available report dates, then the latest report-period detail per stock. |
| `get_all_report_dates` · `datacenter.eastmoney.com/securities/api/data/get (RPT_LICO_FN_CPD_BBBQ)` | direct project-limited market sample | `sampled`; 匹配 0/0 股；Market-level report-period catalogue; used as the pinned performance route's date dependency. |
| `get_all_company_performance` · `datacenter-web.eastmoney.com/api/data/get (RPT_LICO_FN_CPD)` | direct project-limited sample | `sampled`; 匹配 20/20 股；Latest published report period, filtered to the complete 20-stock pool. |
| `get_latest_holder_number` · `datacenter-web.eastmoney.com/api/data/v1/get (RPT_HOLDERNUMLATEST)` | direct project-limited sample | `sampled`; 匹配 20/20 股；Latest holder-number records filtered to the complete 20-stock pool. |
| `get_daily_billboard` · `datacenter-web.eastmoney.com/api/data/v1/get (RPT_DAILYBILLBOARD_DETAILS)` | direct project-limited sample | `sampled`; 匹配 3/20 股；Request the directory data date for all 20 stocks; empty rows are a valid observation. |
| `get_members` · `fundztapi.eastmoney.com/FundSpecialApiNew/FundSpecialZSB30ZSCFG` | direct market-index member samples | `sampled`; 匹配 10/20 股；Index-scoped, not stock-scoped; sample Shanghai, Shenzhen, and Beijing broad index member lists and report pool-code coverage. |
| `get_latest_ipo_info` · `datacenter-web.eastmoney.com/api/data/get (RPT_REGISTERED_INFO)` | direct project-limited market sample | `sampled`; 匹配 0/0 股；Market-level registration list; not represented as per-pool stock data. |
| `get_quote_snapshot` · `hsmarketwg.eastmoney.com/api/SHSZQuoteSnapshot` | direct project-limited sample | `sampled`; 匹配 20/20 股；Named quote and five-level book route; not interchangeable with Ulist fNN fields. |
| `get_belong_board` · `/api/qt/slist/get` | direct pinned-route sample | `provider_cooldown`; 匹配 0/20 股；Directly sample the pinned Slist route per stock; preserve its exact secid and spt values. |
| `search_quote` · `search-codetable.eastmoney.com/codetable/search/web` | direct project-limited sample | `sampled`; 匹配 20/20 股；Exact code lookup for every pool stock; not used as a separate quote source. |

已有单次 Ulist 主机对照（2026-11-05、股票 `600000`）：字段 `f12`, `f14`, `f2`, `f3`, `f297` 相同，`f124` 相差 30 秒。这只证明该次响应的有限主机路线重叠；不证明长期时效、完整字段覆盖或独立数据来源。

字段映射必须绑定完整接口身份：例如 efinance 的 `f63` 在 `/api/qt/stock/fflow/daykline/get` 中被映射为涨跌幅，不能据此推断 Ulist `f63`。路线一致性由同接口、同参数、同股票、同日期/阶段的原始值比较；覆盖差异由接口字段清单和项目实际 raw 路径比对；业务释义仍须回到对应提供方的官方定义或官网数据核实。

本层仅提供路线/覆盖研究证据，不加入碰撞配对、注册表状态或采集抑制。

## AxData 每日接口核验

> 此处汇总采集目录已保存的本地证据，不发起网络请求、不改变注册表状态；AxData 是多源框架，不作为独立字段锚。

### AxData

窗口内有 5 个唯一数据日的轮验记录；重复目录合并 0 条。
静态接口队列：257 个接口，3343 个字段出现项，低于 E3 的字段出现项 3343；当前主动探针白名单 `tencent_realtime_snapshot`。
静态候选策略：static review only until route, parameters, date basis, and request safety are approved。

| 数据日 | 轮验状态 | 探针状态 / 请求数 | 来源身份状态 | 短线配对 | 证据文件 |
|:--|:--|:--|:--|--:|:--|
| 20261208 | probe_skipped | endpoint_redundant_until_scheduled_recheck / 0 (字段相同/不同 0/0) | stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: partially_redundant（12 个数据日后复验）；待核 1 字段 | — | full |
| 20261211 | not_eligible | not_run / 0 (字段相同/不同 0/0) | stock_shortline_indicators_tdx: observing | — | meta_summary |
| 20261214 | not_eligible | not_run / 0 (字段相同/不同 0/0) | stock_shortline_indicators_tdx: observing | — | meta_summary |
| 20261215 | sampled | sampled / 1 (字段相同/不同 18/0) | stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | 20 | full |
| 20261216 | sampled | sampled / 1 (字段相同/不同 18/0) | stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | 20 | full |

### AxData 与 efinance 全接口参考采样

> 逐接口响应保存在各采集日的 `reference_repository_capture.jsonl.gz`；以下只汇总采样完整度。此证据层不创建跨源碰撞、不确认字段语义，也不改变主字典或日常采集开关。

| 数据日 | 阶段 | 总状态 | AxData 接口状态 | efinance 路由状态 | 网关可观测调用 | 摘要文件 |
|:--|:--|:--|:--|:--|--:|:--|
| 20261208 | closed | partial | 257 / blocked_interface: 3, blocked_missing_parameters: 3, blocked_source: 63, collected: 74, failed: 2, not_applicable_to_stock_pool: 102, partial: 9, unsupported_stream: 1 | 18 / failed: 1, partial: 1, provider_cooldown: 8, sampled: 8 | 897 | `reference_repository_capture_summary.json` |
| 20261214 | closed | partial | 257 / blocked_interface: 2, blocked_missing_parameters: 3, blocked_source: 63, collected: 74, failed: 3, not_applicable_to_stock_pool: 102, partial: 9, unsupported_stream: 1 | 18 / failed: 1, provider_cooldown: 8, sampled: 9 | 754 | `reference_repository_capture_summary.json` |
| 20261215 | closed | partial | 257 / blocked_interface: 3, blocked_missing_parameters: 3, blocked_source: 8, collected: 121, covered_by_project_raw: 1, failed: 5, not_applicable_to_stock_pool: 102, partial: 13, unsupported_stream: 1 | 18 / partial: 2, provider_cooldown: 8, sampled: 8 | 901 | `reference_repository_capture_summary.json` |
| 20261216 | closed | partial | 257 / blocked_interface: 3, blocked_missing_parameters: 3, blocked_source: 8, collected: 120, covered_by_project_raw: 1, failed: 5, not_applicable_to_stock_pool: 102, partial: 14, unsupported_stream: 1 | 18 / partial: 1, provider_cooldown: 8, sampled: 9 | 903 | `reference_repository_capture_summary.json` |

被动逐字段比较中的差异计数（跨本窗口唯一数据日累加，不含原始值）：

| 比较路径 | 相同 | 不同 | 缺失/双方空值 |
|:--|--:|--:|--:|
| `axdata_shortline_vs_eltdx:alignment_status` | 0 | 40 | 0 |
| `axdata_shortline_vs_eltdx:beta_60d` | 0 | 40 | 0 |
| `axdata_shortline_vs_eltdx:code` | 0 | 40 | 0 |
| `axdata_shortline_vs_eltdx:diagnostics` | 0 | 40 | 0 |
| `axdata_shortline_vs_eltdx:full_code` | 0 | 40 | 0 |
| `axdata_shortline_vs_eltdx:instrument_id` | 0 | 40 | 0 |
| `axdata_shortline_vs_eltdx:limit_status` | 0 | 40 | 0 |
| `axdata_shortline_vs_eltdx:market_id` | 0 | 40 | 0 |
| `axdata_shortline_vs_eltdx:opening_rush` | 0 | 40 | 0 |
| `axdata_shortline_vs_eltdx:pe_ttm` | 0 | 40 | 0 |
| `axdata_shortline_vs_eltdx:previous_trade_date` | 0 | 40 | 0 |
| `axdata_shortline_vs_eltdx:symbol` | 0 | 40 | 0 |
| `axdata_shortline_vs_eltdx:target_trade_date` | 0 | 40 | 0 |
| `axdata_shortline_vs_eltdx:tdx_code` | 0 | 40 | 0 |
| `axdata_shortline_vs_eltdx:open_amount` | 11 | 29 | 0 |
| `axdata_shortline_vs_eltdx:open_prev_amount_ratio` | 11 | 29 | 0 |
| `axdata_shortline_vs_eltdx:open_volume_hand` | 11 | 29 | 0 |
| `axdata_shortline_vs_eltdx:open_volume_ratio` | 11 | 29 | 0 |
| `axdata_shortline_vs_eltdx:auction_prev_volume_ratio` | 13 | 26 | 1 |
| `axdata_shortline_vs_eltdx:open_turnover_z` | 24 | 16 | 0 |
| `axdata_shortline_vs_eltdx:ladder_level` | 0 | 5 | 35 |
| `axdata_shortline_vs_eltdx:limit_board_text` | 0 | 5 | 35 |
| `axdata_shortline_vs_eltdx:open_prev_seal_ratio` | 0 | 2 | 38 |

### FTShare 退役来源历史记录（显式历史研究）

窗口内保留 0 个唯一数据日的旧元数据；重复目录合并 0 条。

| 数据日 | 历史状态 | 旧接口状态计数 |
|:--|:--|:--|
| — | 所选历史窗口没有 FTShare 旧元数据 | — |

## 字母字段名语义提示（仅候选）

窗口内观察到 75 条需审阅的字母字段路径：含词义线索 3 条，仅拆词 72 条。
完整逐条记录保存在碰撞 JSON；名称线索清单：`docs/field_verification/20261014/20261014_alphabetic_field_name_inventory.csv`。
> 拼音、英文、缩写和混合拆词只用于检索候选；必须结合原始值、精确接口定义或同提供方路线证据，不得据此定案或改写主字典。

| 逐源字段路径 | 状态/审阅范围 | 名称形式与拆词 | 词义线索（非释义） | 样本日期 |
|:--|:--|:--|:--|:--|
| `东财-push2ex::code` | verified / verified_metadata_gap | recognized_english_word_candidate: code | 代码 | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-push2ex::name` | verified / verified_metadata_gap | recognized_english_word_candidate: name | 名称 | T:20261208, T:20261214, T:20261215, T:20261216 |
| `同花顺-fuyao::snapshot.open_price` | verified / verified_metadata_gap | snake_case_or_mixed: snapshot open price | 开盘 + 价格 | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(可转债列表)::convertible_bonds[].BOND_COMBINE_CODE` | unverified / unverified_semantics | runtime_tokenization_only: BOND COMBINE CODE | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(可转债列表)::convertible_bonds[].CONVERT_STOCK_CODE` | verified / verified_metadata_gap | runtime_tokenization_only: CONVERT STOCK CODE | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(可转债列表)::convertible_bonds[].CORRECODE` | verified / verified_metadata_gap | runtime_tokenization_only: CORRECODE | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(可转债列表)::convertible_bonds[].CORRECODE_NAME_ABBR` | verified / verified_metadata_gap | runtime_tokenization_only: CORRECODE NAME ABBR | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(可转债列表)::convertible_bonds[].PBV_RATIO` | verified / verified_metadata_gap | runtime_tokenization_only: PBV RATIO | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(可转债列表)::convertible_bonds[].SECUCODE` | verified / verified_metadata_gap | runtime_tokenization_only: SECUCODE | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(可转债列表)::convertible_bonds[].SECURITY_CODE` | verified / verified_metadata_gap | runtime_tokenization_only: SECURITY CODE | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(可转债列表)::convertible_bonds[].SECURITY_NAME_ABBR` | verified / verified_metadata_gap | runtime_tokenization_only: SECURITY NAME ABBR | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(可转债列表)::convertible_bonds[].SECURITY_SHORT_NAME` | verified / verified_metadata_gap | runtime_tokenization_only: SECURITY SHORT NAME | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(可转债列表)::convertible_bonds[].CORRECODEO` | verified / verified_metadata_gap | runtime_tokenization_only: CORRECODEO | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(可转债列表)::convertible_bonds[].CORRECODE_NAME_ABBRO` | verified / verified_metadata_gap | runtime_tokenization_only: CORRECODE NAME ABBRO | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(可转债列表)::convertible_bonds[].IS_CONVERT_STOCK` | verified / verified_metadata_gap | runtime_tokenization_only: IS CONVERT STOCK | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(可转债列表)::convertible_bonds[].RATING` | verified / verified_metadata_gap | runtime_tokenization_only: RATING | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `开盘啦(kpl_limit_up_detail)::max_seal` | unverified / unverified_semantics | snake_case_or_mixed: max seal | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `开盘啦(kpl_limit_up_detail)::max_seal` | unverified / unverified_semantics | snake_case_or_mixed: max seal | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `开盘啦(kpl_limit_up_detail)::raw_columns.col_19` | verified / verified_metadata_gap | runtime_tokenization_only: col 19 | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].IS_REGISTRATION` | verified / verified_metadata_gap | runtime_tokenization_only: IS REGISTRATION | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].MAIN_BUSINESS` | verified / verified_metadata_gap | runtime_tokenization_only: MAIN BUSINESS | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].SECURITY_CODE` | verified / verified_metadata_gap | runtime_tokenization_only: SECURITY CODE | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].SECURITY_NAME` | verified / verified_metadata_gap | runtime_tokenization_only: SECURITY NAME | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].SECURITY_NAME_ABBR` | verified / verified_metadata_gap | runtime_tokenization_only: SECURITY NAME ABBR | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].TRADE_MARKET` | verified / verified_metadata_gap | runtime_tokenization_only: TRADE MARKET | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].INFO_CODE` | verified / verified_metadata_gap | runtime_tokenization_only: INFO CODE | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].CLOSE_PRICE` | verified / verified_metadata_gap | runtime_tokenization_only: CLOSE PRICE | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].LATELY_PRICE` | verified / verified_metadata_gap | runtime_tokenization_only: LATELY PRICE | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].APPLY_CODE` | verified / verified_metadata_gap | runtime_tokenization_only: APPLY CODE | — | T:20261214, T:20261215, T:20261216 |
| `财联社(cls)::content` | verified / verified_metadata_gap | unsegmented_latin_pinyin_or_word: content | — | C:20261215, C:20261216 |
| `财联社(cls)::reading_num` | verified / verified_metadata_gap | snake_case_or_mixed: reading num | — | C:20261215, C:20261216 |
| `财联社(cls)::title` | verified / verified_metadata_gap | unsegmented_latin_pinyin_or_word: title | — | C:20261215, C:20261216 |
| `FTShare REST::amplitude` | verified / verified_metadata_gap | runtime_tokenization_only: amplitude | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `FTShare REST::avg` | verified / verified_metadata_gap | runtime_tokenization_only: avg | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `FTShare REST::bid_ask_ratio` | verified / verified_metadata_gap | runtime_tokenization_only: bid ask ratio | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `FTShare REST::board` | verified / verified_metadata_gap | runtime_tokenization_only: board | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `FTShare REST::listing_date` | verified / verified_metadata_gap | runtime_tokenization_only: listing date | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `FTShare REST::name` | verified / verified_metadata_gap | runtime_tokenization_only: name | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `FTShare REST::st` | verified / verified_metadata_gap | runtime_tokenization_only: st | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `FTShare REST::status` | verified / verified_metadata_gap | runtime_tokenization_only: status | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `FTShare REST::symbol` | verified / verified_metadata_gap | runtime_tokenization_only: symbol | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `FTShare REST::symbol_id` | verified / verified_metadata_gap | runtime_tokenization_only: symbol id | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `FTShare REST::turnover_rate` | verified / verified_metadata_gap | runtime_tokenization_only: turnover rate | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `同花顺-fuyao::snapshot.prev_price` | verified / verified_metadata_gap | snake_case_or_mixed: snapshot prev price | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].ISSUE_STATE` | unverified / unverified_semantics | runtime_tokenization_only: ISSUE STATE | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].ISSUE_WAY` | verified / verified_metadata_gap | runtime_tokenization_only: ISSUE WAY | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].ISSUE_WAY_EXPLAIN` | verified / verified_metadata_gap | runtime_tokenization_only: ISSUE WAY EXPLAIN | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].IS_CALENDAR_DATA` | unverified / unverified_semantics | runtime_tokenization_only: IS CALENDAR DATA | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].IS_PROFIT` | unverified / unverified_semantics | runtime_tokenization_only: IS PROFIT | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].IS_UNOPEN` | unverified / unverified_semantics | runtime_tokenization_only: IS UNOPEN | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].IS_VALID` | unverified / unverified_semantics | runtime_tokenization_only: IS VALID | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].MARKET` | verified / verified_metadata_gap | runtime_tokenization_only: MARKET | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].SECURITY_NAME_FULL` | verified / verified_metadata_gap | runtime_tokenization_only: SECURITY NAME FULL | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].STAR_SIGN` | unverified / unverified_semantics | runtime_tokenization_only: STAR SIGN | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].PRICE_WAY` | verified / verified_metadata_gap | runtime_tokenization_only: PRICE WAY | — | T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].CONTINUOUS_N1WORD_NUM` | unverified / unverified_semantics | runtime_tokenization_only: CONTINUOUS N 1 WORD NUM | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `FTShare REST::pe_ttm` | verified / verified_metadata_gap | runtime_tokenization_only: pe ttm | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].START_DATE` | unverified / unverified_semantics | runtime_tokenization_only: START DATE | — | T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].INDUSTRY_NAME` | verified / verified_metadata_gap | runtime_tokenization_only: INDUSTRY NAME | — | T:20261214, T:20261215, T:20261216 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].BALLOT_NUM` | verified / verified_metadata_gap | runtime_tokenization_only: BALLOT NUM | — | T:20261214, T:20261215, T:20261216 |
| `ZHB-tdxstat::stat.unknown_2` | verified / verified_metadata_gap | snake_case_or_mixed: stat unknown 2 | — | T:20261211, T:20261214 |
| `ZHB-tdxstat::stat.unknown_26` | verified / verified_metadata_gap | snake_case_or_mixed: stat unknown 26 | — | T:20261211, T:20261214 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].CONTINUOUS_1WORD_PX` | unverified / unverified_semantics | runtime_tokenization_only: CONTINUOUS 1 WORD PX | — | T:20261208 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].CURRENT_ONEWORD_NUM` | unverified / unverified_semantics | runtime_tokenization_only: CURRENT ONEWORD NUM | — | T:20261208 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].OPEN_CHANGERATE` | unverified / unverified_semantics | runtime_tokenization_only: OPEN CHANGERATE | — | T:20261208 |
| `市场源(market_sources)::plate_rotation_matrix.plates[].cells[].color` | verified / verified_metadata_gap | runtime_tokenization_only: color | — | T:20261208 |
| `市场源(market_sources)::plate_rotation_matrix.plates[].cells[].value` | verified / verified_metadata_gap | runtime_tokenization_only: value | — | T:20261208 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].PE_TTM` | unverified / unverified_semantics | runtime_tokenization_only: PE TTM | — | T:20261208 |
| `TDX-eltdx(适配层)::adjust_mode` | verified / verified_metadata_gap | snake_case_or_mixed: adjust mode | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `TDX-eltdx(适配层)::anchor_date_raw` | verified / verified_metadata_gap | snake_case_or_mixed: anchor date raw | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `TDX-eltdx(适配层)::category` | verified / verified_metadata_gap | unsegmented_latin_pinyin_or_word: category | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `TDX-eltdx(适配层)::period_name` | verified / verified_metadata_gap | snake_case_or_mixed: period name | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `TDX-eltdx(适配层)::sort_by` | verified / verified_metadata_gap | snake_case_or_mixed: sort by | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `市场源(market_sources)::cls_market_emotion.limit_up_board.高度板.continuous_rate` | unverified / unverified_semantics | runtime_tokenization_only: continuous rate | — | T:20261208, T:20261214, T:20261215, T:20261216 |
| `市场源(market_sources)::cls_market_emotion.up_down_dis.status` | unverified / unverified_semantics | runtime_tokenization_only: status | — | T:20261208, T:20261214, T:20261215, T:20261216 |

## 探索候选持续跟踪

研究台账：`collision_research_state.json.gz`；累计历史跟踪候选对 5180，本报告候选对 0，历史复现 0，新发现 0。
台账保留报告引用、证据交易日、来源和碰撞指标；仅供后续研究回看，不会自动改变字段状态、碰撞锚或主字典。新报告只将 `actionable_L1`、L4 和主动方法候选写入待研究队列；已登记关系的复验单独展示，历史跟踪记录不会被删除。

## 候选覆盖、公式与下一步采样

本节用于定位证据缺口和安排后续取样。相关性、公式与样本优先级均为探索候选；不会改变 L1/L1-U 门槛、来源独立性或主字典。

- 未知目标 0 个；其中有方法候选 0 个、无候选 0 个；多候选目标 0 个；有官方契约锚强匹配 0 个、诊断命中 0 个，日期值候选 0 个；有证据依据的暂缓目标 11 个。

### 暂缓目标与重开条件

- `event_dc.ipo_calendar[].PE_TTM`（2026-12-14）：R196已排除PE_TTM与INDUSTRY_PE_NEW、INDUSTRY_PE、AFTER_ISSUE_PE的直接同值候选，但东方财富通用PE(TTM)公式没有精确映射该IPO接口键，也未说明其价格时点。当前证据不足以把名称写入主字典。 重开条件：取得东方财富第一方文档或页面脚本对RPTA_APP_IPOAPPLY.PE_TTM的中文列名映射。；或取得至少两个历史IPO事件日期、估值价格口径及最近四季度净利润，可按官方公式复算并区分发行价/首日价等候选。
- `东财-event_dc(IPO发行记录)::ipo_calendar[].CONTINUOUS_N1WORD_NUM`（2026-12-14）：第200轮按第195轮重开条件加入2022非注册样本，并审计三组东方财富 RPTA_APP_IPOAPPLY 响应共300个唯一证券代码。N1非空132条：5为117、1为8、4为3、3和7各1，另有待上市/未开板各1。2022样本 N1 与 C1 同时非空的9/9相同，但注册制样本大量N1非空而C1为空。第一方 xglist.js/xgdetail.js 仅将 CONTINUOUS_1WORD_NUM 映射到列表/详情页，详情脚本对注册制不显示该字段，且未引用完整路径 CONTINUOUS_N1WORD_NUM。N1=5与注册制新股前五个无涨跌幅交易日相关，但江顺科技（001400）为注册制深交所主板，同规则阶段下N1=1；欧克科技（001223）也有N1=1且C1为空。当前只能形成候选线索，无法判定N1是计数、状态、占位值或其他发行指标。接口路径存在且有值，不是采集缺口；保持unverified/deferred，不改主字典或来源采集。 重开条件：东方财富第一方字段字典或页面/接口脚本将完整路径 ipo_calendar[].CONTINUOUS_N1WORD_NUM 直接绑定到明确含义、单位和适用规则，并解释其与 CONTINUOUS_1WORD_NUM 的关系及已观察到的江顺科技、欧克科技等差异。；新增覆盖不同交易规则阶段的合格上市样本，结合官方页面和逐日历史行情能够稳定区分 N1 的候选含义并解释现有异常；核实后显式重开目标，重跑完整字段分布审计并更新证据文件哈希。
- `东财-event_dc(IPO发行记录)::ipo_calendar[].IS_CALENDAR_DATA`（2026-12-14）：第199轮补查2022、2025两批各100条同一 RPTA_APP_IPOAPPLY IPO记录后，IS_CALENDAR_DATA 在2022为0/58、空42；2025为0/76、空24；引用2026样本为1/2、0/45、空53。2026两个1值均为TYPE=001且LISTING_DATE为空，45个0均有上市日；TYPE=002的无上市日期记录920097也仍为空。跨期样本仍不能区分日历归属、发行阶段状态或特定TYPE标记，东方财富页面/脚本也未提供该精确键定义。保持unverified并暂缓，不用值1与空上市日的关联充当语义定案。 重开条件：东方财富第一方接口说明、页面脚本或数据字典精确定义 IS_CALENDAR_DATA，并说明适用 TYPE/市场范围及0、1、空值含义。；取得同一 RPTA_APP_IPOAPPLY 路径覆盖申购、缴款、上市等阶段及沪深、北交所记录的样本，并能与第一方规则对照，区分日历归属、发行阶段状态和 TYPE 专用标记；单纯增加同分布样本不触发重开。
- `东财-event_dc(IPO发行记录)::ipo_calendar[].IS_PROFIT`（2026-12-14）：第192轮重开后核验100条东财 RPTA_APP_IPOAPPLY 响应及官方发行披露。三家发行人（燧原科技688801、泰诺麦博688806、粤芯半导体301660）原值均为 IS_PROFIT=1，但官方文件分别显示报告期持续/预计亏损或尚未盈利，因此排除将该值直译为‘当前盈利’。现有证据不能区分该字段是否表示某种发行审核口径、历史期间盈利、指标可用状态或其他属性；不反向猜测，也不把字段名或单个近似口径当定义。字段维持 unverified 并暂缓，等待与精确路径绑定的东财第一方定义/前端规则，或能以官方样本区分候选解释的证据。 重开条件：取得与东财 event_dc 原始路径 ipo_calendar[].IS_PROFIT 精确绑定的第一方字段定义、页面绑定或前端计算/分支规则。；或提出可证伪的候选解释，并获得覆盖相关取值（至少含原始值1及用于区分候选的另一取值）的官方逐样本材料；核对原始响应、官方披露口径和全部留存值后，将目标显式设为 active，重跑完整字段分布审计并更新证据文件哈希，再继续破解。
- `东财-event_dc(IPO发行记录)::ipo_calendar[].STAR_SIGN`（2026-12-14）：第199轮跨2022、2025、2026共300条同源IPO样本，STAR_SIGN分布分别为2022：3/58、空42；2025：3/70、2/6、空24；2026：3/44、2/3、空53。观察到的9条值2均为科创板，但值3同时出现在科创板、创业板和沪深主板，且2022年全部20条科创板记录均为3。因此不能释为科创板标记，值2只限定为科创板子集线索。未发现东方财富第一方对精确键及代码2/3的解释，保持unverified并暂缓；不按名称推断星号、板块或上市状态。 重开条件：东方财富第一方数据字典、接口说明或页面脚本精确定义 STAR_SIGN，并说明代码2、3及适用范围。；获得能增加语义区分力的同源新值/类别，并有第一方标签或业务规则能排除市场分类候选；仅增加值2/3的同分布样本不重开。
- `东财-event_dc(IPO发行记录)::ipo_calendar[].START_DATE`（2026-12-14）：第195轮重新核对第191轮保存的同一东财 RPTA_APP_IPOAPPLY 100行响应。该路径47条非空、41个不同日期；47/47同时等于 BALLOT_NUM_DATE 与 BALLOT_PAY_DATE，且这两个事件日期在全部可比样本中相同。因此当前数据无法区分 START_DATE 专指中签号日期还是缴款日期；不凭日期格式或同日数值猜测。精确样本见第195轮候选清单与事件证据。 重开条件：东方财富第一方页面或接口字段定义将完整路径 ipo_calendar[].START_DATE 明确绑定到唯一发行事件。；同一东财接口出现 BALLOT_NUM_DATE 与 BALLOT_PAY_DATE 不同的合格记录，且 START_DATE 唯一匹配其中一个事件；先核验原始响应和事件公告，再将目标设为 active。
- `kph.net_inflow`（2026-12-13）：2026-12-13 同提供方历史成分查询中，华为概念和化工返回成员槽 [7] 合计与排行槽 [5] 分别相差 135/127 元；这与 Levistock 对排行槽 [5] 的 net_inflow 命名冲突，提供了其更像成交额聚合的线索。响应未回显实际日期，成员完整性也未证实；本项目对应歧义裸路径已退役，不用此结果复活或迁移到其他接口。保持 deferred。 重开条件：开盘红官方资料精确映射板块排行完整响应槽 [5] 并说明方向、统计窗口与单位。；精确接口路径重新登记后，取得实际数据日可核验且覆盖完整的同源排行及成分响应，能独立复算槽 [5]。
- `开盘红::seal_money`（2026-12-12）：第169轮全历史同源碰撞覆盖11个合格KPH收盘数据日、1,014个唯一股票日；本字段未产生L1、L1-C、L4或方法候选。客户端文档标注金额元与官方产品层封单指标描述相容，但没有证据把该接口索引与官方指标精确绑定；字段本身也未与同源金额锚形成可定案配对。保留unverified并暂缓重复碰撞，不引用KPL跨源数值。 重开条件：KPH第一方资料精确映射该索引并定义金额范围和单位。；获得可绑定到同股同日KPH官方页面封单金额的样本，足以区分字段所指金额。
- `开盘啦(kpl_limit_up_detail)::max_seal`（2026-12-11）：开盘啦公开逆向文档将 DailyLimitPerformance 的 row[7] 标为最大封单，但其历史请求使用 c=HisHomeDingPan；项目历史请求代码则使用 host=his、c=HomeDingPan。样本证明 row[7] 与项目 max_seal 提取一致，但尚未证明这两个路由的响应字段契约等价，因此维持未验证。 重开条件：取得针对项目实际 host=his、c=HomeDingPan 路由的字段标签，或有可审计证据证明其与 c=HisHomeDingPan 历史路由的 row[7] 契约一致。；取得同一 KPL 路由、同股票同来源日期的官方页面/接口标签与值，核对 row[7] 的最大封单含义和单位；采样时窗可明确保留未知，不要求强行补齐。
- `ulist239.f63`（2026-12-04）：新增 2026-12-04 收盘样本后，34 个保留目录、34 个有效交易日的全历史复核覆盖 10 个 f63 来源日期及 68 组同提供方官方契约锚对照；精确、诊断与方法候选均为 0。保留未验证状态并暂缓重复破解，按既定重开条件等待新证据。 重开条件：官方 Eastmoney 接口契约或精确 endpoint 字段表明确覆盖 /api/qt/ulist.np/get 的 f63，并能核对项目原始路径、含义和单位。；至少 3 个已确认来源日期、包含留出股票的样本产生可复现的同提供方锚、公式或同义字段候选。；找到精确到来源路径的独立权威定义或数据，并记录可证伪的逐值核验方案。
- `ulist239.f145`（2026-12-10）：Ulist 参考表明确标注该位置与 Push2 f145 属异索引；跨 endpoint 同号值不能形成命名锚。当前完整路径仍未验证，暂停重复扫描同一批无新证据材料。 重开条件：同一 Ulist endpoint 的官方字段契约给出 f145 含义，或一个日期合格的同 endpoint 配套命名值可逐值验证。；不得以 Push2 / stock/get::f145 的同号标签或数值作为 Ulist f145 的释义。
- 方法候选生成 0 条；全局详细项保留 0/500，另按目标字段保留 0 条；完整明细 0 条在 JSON `method_candidate_inventory`；未归档明细 0 条。
- 字段覆盖详情：available；覆盖身份 1509，读取 5 份本地索引。

### 优先处理字段

| 未知字段 | 核验入口 | 当前诊断 | 官方锚强/诊断 | 同提供方契约对照/候选数 | 本源日期 | 建议复核股票 | 最强候选线索 |
|:--|:--|:--|--:|--:|:--|:--|:--|

### 舍入近似数值线索（仅研究，不算 L1/L1-U；0 组）

近似窗口只用于提示复核：需核对双方原始单位、展示精度和来源口径；不得把该命中率当作字段语义结论或注册表写回依据。完整明细在 JSON `candidate_triage.approximate_matches`。

_本轮没有达到近似筛查门槛的关系。_


### 双输入公式候选
本轮未发现通过留出筛选的公式候选；测试组合 0 个。


### 已知映射与已证伪关系的候选校准

- 同提供方已登记正向对照：当前窗口有 31 组数值关系可评估，10 组被方法候选识别；样本不足 21 组，独立证券不足 0 组；跨提供方或血缘未确认的映射跳过 139 组。此计数仅检查方法覆盖，不是准确率。
- 已证伪负向对照：数值关系 0 组，其中仍有方法信号 0 组；这些信号被隔离，不进入普通候选。

### 采集覆盖异常源

- axdata: 20261208, 20261214 ({'failed': 2, 'ok': 2})
- baidu: 20261214, 20261215, 20261216 ({'pending_validation': 4})
- clist: 20261214, 20261215, 20261216 ({'partial': 4})
- em_fund_flow: 20261214, 20261215, 20261216 ({'partial': 4})
- em_hot: 20261214, 20261215, 20261216 ({'context_only': 4})
- em_kline_f61: 20261214, 20261215, 20261216 ({'partial': 4})
- exchange: 20261214, 20261215, 20261216 ({'context_only': 4})
- ftshare: 20261214, 20261215, 20261216 ({'deprecated': 4})
- kph: 20261216 ({'ok': 4, 'unknown': 1})
- market_sources: 20261214, 20261215, 20261216 ({'ok': 1, 'partial': 3})
- push2: 20261214, 20261215, 20261216 ({'failed': 1, 'partial': 3})
- push2ex: 20261214, 20261215, 20261216 ({'partial': 4})
- slist: 20261214, 20261215, 20261216 ({'failed': 3, 'ok': 1})
- st_list: 20261208, 20261215, 20261216 ({'ok': 1, 'partial': 3})
- ulist239: 20261214, 20261215, 20261216 ({'failed': 3, 'ok': 1})
- zhb: 20261208, 20261215, 20261216 ({'ok': 1, 'partial': 3})

## 低信息与日期语义专项队列

恒空、恒零或当前恒定字段不参与普通碰撞；状态表示当前样本没有区分力，新采样出现有效变化后重新纳入。日期形状只代表值可解析为日期，必须查清业务角色，不能拿字段值代替来源 `as_of_date`。
低信息未知路径 100 项，状态分布 `{'all_missing_or_blank': 5, 'constant_zero': 23, 'constant_value': 72}`。

### 等待新信息的字段

| 完整字段路径 | 状态 | 观测/非空/缺失或空白/不同值 | 样本日期数 | 示例值 |
|:--|:--|--:|--:|:--|
| `eltdx.raw_payload` | all_missing_or_blank | 4/0/4/0 | 4 | `` |
| `market_sources.kpl_broken_ratio.raw_response:errcode` | constant_zero | 4/4/0/1 | 4 | `0` |
| `market_sources.kpl_sentiment.raw_response:errcode` | constant_zero | 4/4/0/1 | 4 | `0` |
| `market_sources.kpl_up_down.raw_response:errcode` | constant_zero | 4/4/0/1 | 4 | `0` |
| `sina[34]` | constant_zero | 10/10/0/1 | 5 | `0.0000` |
| `sina[35]` | constant_zero | 10/10/0/1 | 5 | `0` |
| `event_dc.ipo_calendar[].CURRENT_ONEWORD_NUM` | constant_zero | 20/20/0/1 | 1 | `0` |
| `event_dc.ipo_calendar[].OPEN_CHANGERATE` | constant_zero | 20/20/0/1 | 1 | `0` |
| `ulist239.f120` | constant_zero | 20/20/0/1 | 1 | `0` |
| `ulist239.f125` | constant_zero | 20/20/0/1 | 1 | `0` |
| `ulist239.f126` | constant_zero | 20/20/0/1 | 1 | `0` |
| `ulist239.f137` | constant_zero | 20/20/0/1 | 1 | `0.0` |
| `ulist239.f138` | constant_zero | 20/20/0/1 | 1 | `0.0` |
| `ulist239.f194` | constant_zero | 20/20/0/1 | 1 | `0` |
| `ulist239.f216` | constant_zero | 20/20/0/1 | 1 | `0` |
| `ulist239.f223` | constant_zero | 20/20/0/1 | 1 | `0` |
| `push2.f123` | constant_zero | 37/37/0/1 | 3 | `0.0` |
| `push2.f124` | constant_zero | 37/37/0/1 | 3 | `0.0` |
| `push2.f125` | constant_zero | 37/37/0/1 | 3 | `0.0` |
| `push2.f134` | constant_zero | 37/37/0/1 | 3 | `0` |
| `event_dc.ipo_calendar[].IS_UNOPEN` | constant_zero | 77/77/0/1 | 4 | `0` |
| `tencent[29]` | all_missing_or_blank | 80/0/80/0 | 4 | `` |
| `tencent[55]` | all_missing_or_blank | 80/0/80/0 | 4 | `` |
| `push2ex.limit_broken_pool.last_limit_time` | all_missing_or_blank | 116/0/116/0 | 4 | `` |
| `push2ex.limit_broken_pool.limit_count` | constant_zero | 116/116/0/1 | 4 | `0.0` |
| `push2ex.limit_broken_pool.limit_fund` | constant_zero | 116/116/0/1 | 4 | `0.0` |
| `kph.open_time` | constant_zero | 204/204/0/1 | 3 | `0` |
| `kpl.raw_columns.col_03` | all_missing_or_blank | 230/0/230/0 | 4 | `` |
| `eltdx.code` | constant_value | 4/4/0/1 | 4 | `880005` |
| `eltdx.exchange` | constant_value | 4/4/0/1 | 4 | `sh` |
| `eltdx.market_id` | constant_value | 4/4/0/1 | 4 | `1` |
| `market_sources.cls_market_emotion.limit_up_board.高度板.continuous_rate` | constant_value | 4/4/0/1 | 4 | `-` |
| `market_sources.cls_market_emotion.up_down_dis.status` | constant_value | 4/4/0/1 | 4 | `true` |
| `market_sources.kpl_sentiment.raw_response:tip` | constant_value | 4/4/0/1 | 4 | `温馨提示：情绪指标过高（75），短期有释放亏钱效应的风险；情绪指标过低（25），短线有反弹回暖需求；提示仅供参考` |
| `eltdx.limit_ladder.limit_status` | constant_value | 6/6/0/1 | 2 | `sealed` |
| `sina[36]` | constant_value | 10/10/0/1 | 5 | `8300000` |
| `sina[37]` | constant_value | 10/10/0/1 | 5 | `B` |
| `sina[38]` | constant_value | 10/10/0/1 | 5 | `T` |
| `event_dc.ipo_calendar[].CONTINUOUS_1WORD_PX` | constant_value | 20/20/0/1 | 1 | `1` |
| `ulist239.f104` | constant_value | 20/20/0/1 | 1 | `-` |
| `ulist239.f105` | constant_value | 20/20/0/1 | 1 | `-` |
| `ulist239.f106` | constant_value | 20/20/0/1 | 1 | `-` |
| `ulist239.f107` | constant_value | 20/20/0/1 | 1 | `5` |
| `ulist239.f108` | constant_value | 20/20/0/1 | 1 | `-` |
| `ulist239.f116` | constant_value | 20/20/0/1 | 1 | `-` |
| `ulist239.f117` | constant_value | 20/20/0/1 | 1 | `-` |
| `ulist239.f118` | constant_value | 20/20/0/1 | 1 | `-` |
| `ulist239.f119` | constant_value | 20/20/0/1 | 1 | `-` |
| `ulist239.f121` | constant_value | 20/20/0/1 | 1 | `-` |
| `ulist239.f122` | constant_value | 20/20/0/1 | 1 | `-1` |

_显示前 50 / 共 100 项；完整清单在 JSON。_

日期值候选 2 项；应先查官方定义和完整路径，再确定上市日、记录更新日、报告期、公告/事件日、生效日或来源数据日。

### 日期形状字段待核业务含义

| 完整字段路径 | 日期样本比例 | 编码 | 样本键日期数 | 日期值/来源日/样本日/股票样例 |
|:--|--:|:--|--:|:--|
| `market_sources.kpl_broken_ratio.raw_response:info[0][6]` | 100.0% | YYYY-MM-DD | 4 | 2026-12-08(来源日=20261208;样本日=T:20261208;股票=__kpl_broken_ratio), 2026-12-14(来源日=20261214;样本日=T:20261214;股票=__kpl_broken_ratio), 2026-12-15(来源日=20261215;样本日=T:20261215;股票=__kpl_broken_ratio), 2026-12-16(来源日=20261216;样本日=T:20261216;股票=__kpl_broken_ratio) |
| `market_sources.kpl_sentiment.raw_response:info[0].Day` | 100.0% | YYYY-MM-DD | 4 | 2026-12-08(来源日=20261208;样本日=T:20261208;股票=__kpl_sentiment), 2026-12-14(来源日=20261214;样本日=T:20261214;股票=__kpl_sentiment), 2026-12-15(来源日=20261215;样本日=T:20261215;股票=__kpl_sentiment), 2026-12-16(来源日=20261216;样本日=T:20261216;股票=__kpl_sentiment) |

## 候选身份与人工审阅状态

- 候选身份：生成 0 条，唯一候选 0 个，重复身份 0，无效身份 0。
- 审阅台账：可用；当前状态 `no_candidates`；已审 0，待处理 0，覆盖率 N/A。
- 重复归并组：0；每个成员均保留到代表候选的反向追溯。
- 处置计数：`accepted_for_adjudication` 0；`duplicate_grouped` 0；`insufficient_evidence` 0；`needs_external_evidence` 0；`rejected` 0；`unreviewed` 0。
- `accepted_for_adjudication` 只表示可进入现有证据裁决流程；审阅台账不会修改主字典或字段注册表。

## 报告完整性与审阅范围

- 机器可读完整性：`complete`；方法候选生成 0 条，完整明细保存 0 条，缺失 0 条，多余 0 条，重复 0 条，身份无效 0 条。
- 全量方法候选位于同名 JSON 的 `method_candidate_inventory`；Markdown 的 Top-N 表格是导航摘要，不能代替全量 JSON 审阅。
- 候选审阅数据对账：`complete`；唯一候选 0 个，审阅 0 个，待处理 0 个；人工审阅进度与机器清单完整性分别统计。
- Markdown 未逐行展示、但 JSON 保留的部分：
  - `candidate_triage.low_information_fields`：展示 50 / 100，摘要省略 50 条。
  - `diagnostics`：展示 100 / 152，摘要省略 52 条。
- 完整性对账通过；逐目标复核仍须覆盖 JSON 的全部明细，并为每项记录已检查、重复归并、证据不足或需外部核验的处置。
