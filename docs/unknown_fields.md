# 未知字段与状态冲突队列

> 由 `field_registry.json.source_fields` 自动生成；每行身份是来源加完整 code path。
> 修改状态必须先核对 `reference_evidence` 与 `registry_aggregate`，并保留证据来源。
> 碰撞候选须人工复核后使用 `apply_collision_adjudications.py` 同步状态；流程见 `field_verification/ADJUDICATION_WORKFLOW.md`。
> 聚合层的同码异义与定义缺口见 [`field_aggregate_review.md`](field_aggregate_review.md)，不代表逐源记录状态冲突。

> 注册字段路径 3135；日常来源路径 2991：unverified 423、candidate 0、conflict 0、disproved 441；历史来源路径 144。
> 另有 137 条虽标 verified、但含义/单位元数据未达到碰撞锚条件；这些记录保留在元数据复核视图，不进入默认破解目标，详见 [字段元数据复核](field_metadata_gaps.md)。
> 以下两组未验证字段统计是不同维度，不能相加：含义栏文本只表示存在文字，不代表语义正确；状态判定反映旧字典状态证据能否映射到逐源身份。

## 未验证字段的复核分层

### 含义栏状态（仅表示文字是否存在）

| 分类 | 数量 |
|:--|--:|
| 含义栏为空/占位 | 394 |
| 含义栏有文本（仍未验证） | 29 |

### 历史状态证据的解析结果

| 状态判定 | 数量 | 说明 |
|:--|--:|:--|
| `aggregate_status_scope_unresolved` | 91 | 历史聚合状态尚不能可靠映射到逐源身份 |
| `historical_meaning_withdrawn_unresolved` | 4 | 按注册表原始状态判定代码保留 |
| `matched` | 19 | 历史逐源状态与聚合状态一致，但仍未定案 |
| `reference_status_missing` | 4 | 按注册表原始状态判定代码保留 |
| `registry_status_only_single_source` | 157 | 只有来源自身状态，历史聚合信息不足以进一步归属 |
| `runtime_path_unregistered` | 138 | 按注册表原始状态判定代码保留 |
| `source_scoped_reference_status` | 4 | 精确来源路径状态优先于多来源汇总状态；字段语义仍未验证 |
| `status_missing` | 6 | 缺少可用的历史状态记录 |

## 一、状态冲突（禁止作为锚点，优先复核）（0）

_无记录。_

## 二、候选字段（0）

_无记录。_

## 三、待破解字段（423）

| 来源 | 完整 code path | 规范名 | 含义 | 单位 | 含义栏提示 | 状态判定 | 证据章节 |
|:--|:--|:--|:--|:--|:--|:--|:--|
| TDX-eltdx(适配层) | `Count` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| TDX-eltdx(适配层) | `key` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| TDX-eltdx(适配层) | `relatecolumn` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| TDX-eltdx(适配层) | `token` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| TDX-eltdx(适配层) | `value` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| ZHB-tipinfo | `[17]` | [17] | 业务语义未知（保留期样本恒空，低信息暂缓） | — | 含义栏有文本（仍未验证） | aggregate_status_scope_unresolved | 3. `tipinfo.dat` (财报日历与业绩快照，22 列，5,612 行) |
| ZHB-tipinfo | `[18]` | [18] | 业务语义未知（保留期样本恒空，低信息暂缓） | — | 含义栏有文本（仍未验证） | aggregate_status_scope_unresolved | 3. `tipinfo.dat` (财报日历与业绩快照，22 列，5,612 行) |
| reports | `emIndustryCode` | emIndustryCode | 东财行业码 | — | 含义栏有文本（仍未验证） | registry_status_only_single_source | 12.8.4.1 东财 reportapi 全量 51 字段表（V17.1.x 全量登记） |
| reports | `orgType` | orgType | 机构类型标记 | — | 含义栏有文本（仍未验证） | registry_status_only_single_source | 12.8.4.1 东财 reportapi 全量 51 字段表（V17.1.x 全量登记） |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].APPLY_AMT_UPPER` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].APPLY_DATE_NUM` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ASSIGN_DATE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].BALLOT_NUM` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].BOARD_CODE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].BVPS` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].CONTINUOUS_1WORD_PX` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].CONTINUOUS_N1WORD_NUM` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].CONTINUOUS_ONEWORD_NUM` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].CURRENT_ONEWORD_NUM` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ENQUIRY_SHARE_NUM` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].FREECAP_AVG_DATE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].FREECAP_AVG_LOWER` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].FREEZE_FUND` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].INDUSTRY_CODE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].INDUSTRY_NAME` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].INDUSTRY_PE_RATIO` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ISSUE_STATE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ISSUE_WAY` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].IS_1YEAR` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].IS_1YEAR_APPLY` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].IS_BALLOT_NUM` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].IS_BEIJING` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].IS_CALENDAR_DATA` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].IS_PROFIT` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].IS_REGISTRATION_NEW` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].IS_UNOPEN` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].IS_VALID` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].KB_TRADE_DATE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].MARKET` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].MARKET_TYPE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].MARKET_TYPE_NEW` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].NETFLOWIN` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].NEWEST_PRICE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].OFFFLINE_INITIAL_MULTIPLE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].OFFFLINE_INITIAL_MULTIPLE_BJ` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].OFFLINE_PLACING_NUM` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].OFFLINE_PLACING_UPPER` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].OFFLINE_PLACING__DATE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].OFFLINE_VAP_OBJECT` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].OFFLINE_VAP_RATIO` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].OFFLINE_VAS_MULTIPLE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].OFFLINE_VATS` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].OFFLINE_VATS_NONUNIT` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ONLINE_APPLY_LOWER` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ONLINE_ES_MULTIPLE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ONLINE_FUND_UPPER` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ONLINE_ISSUE_DATE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ONLINE_ISSUE_RATIO` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ONLINE_PAY_DATE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ONLINE_REFUND_DATE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ONLINE_VASHARES_NONUNIT` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ONLINE_VA_NUM` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ONLINE_VA_SHARES` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].OPEN_CHANGERATE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ORG_CODE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].ORIG_TRANSFER_NUM` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].PER_SHARES_INCOME` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].PE_TTM` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].PREDICT_ONFUND_UPPER` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].PRICE_WAY` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].REGISTERED_TYPE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].RESULT_NOTICE_DATE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].REVIEW_DATE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].SECUCODE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].SECURITY_CODE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].SECURITY_INNER_CODE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].SECURITY_NAME` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].SECURITY_NAME_ABBR` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].SECURITY_NAME_FULL` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].SECURITY_TYPE_CODE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].START_DATE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].STAR_SIGN` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].SUSPENSION_STATE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].TOTAL_APPLY_NUM` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].TRADE_MARKET` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].TRADE_MARKET_CODE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].TRADE_MARKET_CST` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(IPO发行记录) | `ipo_calendar[].TYPE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].BOND_COMBINE_CODE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].CASHFLOW_DATE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].CEASE_DATE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].CONVERT_STOCK_PRICEHQ` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].CORRECODE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].CORRECODEO` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].CORRECODE_NAME_ABBR` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].CORRECODE_NAME_ABBRO` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].EXPIRE_DATE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].IB_END_DATE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].IB_START_DATE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].INTEREST_RATE_EXPLAIN` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].ISSUE_OBJECT` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].ISSUE_PRICE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].IS_REDEEM` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].IS_SELLBACK` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].LISTING_DATE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].MARKET` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].NOTICE_DATE_HS` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].PARAM_NAME` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].PARTY_NAME` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].PAR_VALUE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].PAY_INTEREST_DAY` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].PUBLIC_START_DATE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].PUBLIC_START_DATE_HOURS` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].REDEEM_CLAUSE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].REMARK` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].RESALE_CLAUSE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].SECUCODE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].SECURITY_CODE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].SECURITY_NAME_ABBR` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].TRADE_MARKET` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].TRANSFER_END_DATE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].TRANSFER_START_DATE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-event_dc(可转债列表) | `convertible_bonds[].VALUE_DATE` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 东财-push2(stock/get) | `f1` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f10` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f100` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f102` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f106` | f106 | 待破解 | - | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.1 单股行情 `stock/get`（已由 get_em_quote_full 验证） |
| 东财-push2(stock/get) | `f114` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f115` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f123` | f123 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.1.2 push2 × ulist/tencent 全量对撞再确认（2026-09-04，修复锚池） |
| 东财-push2(stock/get) | `f124` | f124 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.1.2 push2 × ulist/tencent 全量对撞再确认（2026-09-04，修复锚池） |
| 东财-push2(stock/get) | `f125` | f125 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.1.2 push2 × ulist/tencent 全量对撞再确认（2026-09-04，修复锚池） |
| 东财-push2(stock/get) | `f134` | f134 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.1.2 push2 × ulist/tencent 全量对撞再确认（2026-09-04，修复锚池） |
| 东财-push2(stock/get) | `f150` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 东财-push2(stock/get) | `f151` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 东财-push2(stock/get) | `f153` | f153 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.1.2 push2 × ulist/tencent 全量对撞再确认（2026-09-04，修复锚池） |
| 东财-push2(stock/get) | `f154` | f154 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.1.2 push2 × ulist/tencent 全量对撞再确认（2026-09-04，修复锚池） |
| 东财-push2(stock/get) | `f155` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 东财-push2(stock/get) | `f157` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 东财-push2(stock/get) | `f199` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f2` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f216` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f23` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f24` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f25` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f26` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f27` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f29` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f3` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f4` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f41` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f53` | — | — | — | 含义栏为空/占位 | reference_status_missing | — |
| 东财-push2(stock/get) | `f54` | — | — | — | 含义栏为空/占位 | reference_status_missing | — |
| 东财-push2(stock/get) | `f56` | — | — | — | 含义栏为空/占位 | reference_status_missing | — |
| 东财-push2(stock/get) | `f64` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f65` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f66` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f69` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f7` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f70` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f72` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f73` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f74` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f75` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f76` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f77` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f8` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f81` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f82` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f83` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f87` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-push2(stock/get) | `f9` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 东财-ulist239(np/get) | `f104` | f104 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f105` | f105 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f106` | f106 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f107` | f107 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f108` | f108 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f116` | f116 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f117` | f117 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f118` | f118 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f119` | f119 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f120` | f120 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f121` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.2 板块/排行 `ulist.np/get`（本次联网新发现）；12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f122` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.2 板块/排行 `ulist.np/get`（本次联网新发现）；12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f123` | f123 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f125` | f125 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f126` | f126 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f128` | f128 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f134` | f134 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f136` | — | — | — | 含义栏为空/占位 | matched | 12.3.2 板块/排行 `ulist.np/get`（本次联网新发现）；12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f137` | f137 | — | — | 含义栏为空/占位 | source_scoped_reference_status | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f138` | — | — | — | 含义栏为空/占位 | matched | 12.3.2 板块/排行 `ulist.np/get`（本次联网新发现）；12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f140` | f140 | — | — | 含义栏为空/占位 | source_scoped_reference_status | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f141` | f141 | — | — | 含义栏为空/占位 | source_scoped_reference_status | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f145` | f145 | — | — | 含义栏为空/占位 | source_scoped_reference_status | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f154` | f154 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f194` | f194 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f204` | f204 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f205` | f205 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f206` | f206 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f207` | f207 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f208` | f208 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f209` | f209 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f210` | f210 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f213` | f213 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f214` | f214 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f215` | f215 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f216` | f216 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f217` | f217 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f218` | f218 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f219` | f219 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f220` | f220 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f222` | f222 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f223` | f223 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f227` | f227 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f235` | f235 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f236` | f236 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f237` | f237 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f238` | f238 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f239` | f239 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f240` | f240 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f241` | f241 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f242` | f242 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f243` | f243 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f244` | f244 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f245` | f245 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f246` | f246 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f247` | f247 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f248` | f248 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f249` | f249 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f250` | f250 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f28` | f28 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f63` | f63 | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 东财-ulist239(np/get) | `f93` | f93 | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.3.2.3 ulist239 全字段清单（np/get 真实返回 239 字段，V17.1.1 全量登记） |
| 同花顺-fuyao | `BPS` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 同花顺-fuyao | `amount_1d` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 同花顺-fuyao | `amount_2d` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 同花顺-fuyao | `amplitude` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 同花顺-fuyao | `date` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 同花顺-fuyao | `day` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 同花顺-fuyao | `fund_large_buy` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 同花顺-fuyao | `fund_large_sell` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 同花顺-fuyao | `fund_mid_buy` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 同花顺-fuyao | `fund_mid_sell` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 同花顺-fuyao | `fund_super_buy` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 同花顺-fuyao | `fund_super_sell` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 同花顺-fuyao | `high` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 同花顺-fuyao | `low` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 同花顺-fuyao | `main_net_buy_hands` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 同花顺-fuyao | `open` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 同花顺-fuyao | `zt_seal_amount_1d` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 同花顺-fuyao | `zt_seal_amount_2d` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 市场源(market_sources) | `cls_market_emotion.limit_up_board.高度板.continuous_rate` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 市场源(market_sources) | `cls_market_emotion.up_down_dis.status` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 市场源(market_sources) | `col_11` | — | — | — | 含义栏为空/占位 | reference_status_missing | — |
| 市场源(market_sources) | `kpl_broken_ratio.__raw_response__.ttag` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 市场源(market_sources) | `kpl_sentiment.__raw_response__.ttag` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 市场源(market_sources) | `kpl_up_down.__raw_response__.ttag` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | — |
| 开盘啦(kpl) | `Ad_x` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `BaceFaceList` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `BoomReason` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `Boom_ZS` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `BuyIn` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `CQ` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `CYWWZS` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `D3` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `DJI` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `DT` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `Date` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 开盘啦(kpl) | `DongXiang` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `FAIL` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `GNSM` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `ID` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `IncreaseAmount` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `IsBoom` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `Item` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `JoinNum` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `LBstatus` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `LZInfo` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `List` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `List_Special` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `Money` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `Name` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `OHLC` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `PidType` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `PlateID` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `QD` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `Reason` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `SCLT` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `ST` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `Special` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `TTMPeRate` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `Theme` | Theme/InfoBKR | — | — | 含义栏为空/占位 | registry_status_only_single_source | 12.17.1 kaipanla-data-parser 补充（2026-08-09 实测 10 接口 + 63 字段映射验证）🆕 |
| 开盘啦(kpl) | `Time` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `Title` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `Topic` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `Tur` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `Turnover` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `Vol` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `ZBL` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `ZT` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `ZTNum` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `actualcirculation_value` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `amount_in` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `apiv` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `avg_px` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `bal` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `bid` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 开盘啦(kpl) | `break_limit_up_times` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `buy_lock_volume_ratio` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `change_percent` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `circulation_amount` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `content` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 开盘啦(kpl) | `content2` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `cur_price` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `data` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `description` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `down_px` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `dyn_pb_rate` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `entrust_rate` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `fall_count` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `fields` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `hprice` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `institutionIncrease` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `jtPeRate` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `last_px` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 开盘啦(kpl) | `limit_down_count` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `limit_up_broken_count` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `limit_up_count` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 开盘啦(kpl) | `lprice` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `market_temperature` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `market_value` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `nums` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `out` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `pankou` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `pe_rate` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `phcj_volume` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `plate_type` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `preclose` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `prod_name` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `px_change` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `px_change_rate` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `real` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `rise_count` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `state` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `state1` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `stateZT` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `status_color` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `stock_name` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 开盘啦(kpl) | `stockid` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `total_amount` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `total_shares` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 开盘啦(kpl) | `total_turnover` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `trend` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `turnover_ratio` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `up_px` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `vol` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 开盘啦(kpl) | `volRatio` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `weituo` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `yestRase` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl) | `yesterday_limit_up_avg_pcp` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 开盘啦(kpl_limit_up_detail) | `max_seal` | — | — | — | 含义栏为空/占位 | historical_meaning_withdrawn_unresolved | 20261023/20261023_collision_report.json；KPH 与 KPL 涨停明细核验（2026-09-29/30 双交易日） |
| 开盘啦(kpl_limit_up_detail) | `turnover_real` | — | — | — | 含义栏为空/占位 | historical_meaning_withdrawn_unresolved | 20261023/20261023_collision_report.json；KPH 与 KPL 涨停明细核验（2026-09-29/30 双交易日） |
| 开盘啦(kpl_w8) | `big_order_net_3m` | big_order_net_3m | 300万以上大单净额 | 元 | 含义栏有文本（仍未验证） | registry_status_only_single_source | 12.21.1 ZhiShuStockList_W8 第三方字段位置映射（索引截至 [62]） |
| 开盘啦(kpl_w8) | `inst_increase_q1` | inst_increase_q1 | 机构增仓Q1金额 | 元 | 含义栏有文本（仍未验证） | registry_status_only_single_source | 12.21.1 ZhiShuStockList_W8 第三方字段位置映射（索引截至 [62]） |
| 开盘啦(kpl_w8) | `lead_count` | lead_count | 领涨次数 | 次 | 含义栏有文本（仍未验证） | registry_status_only_single_source | 12.21.1 ZhiShuStockList_W8 第三方字段位置映射（索引截至 [62]） |
| 开盘啦(kpl_w8) | `popularity_rank_chg` | popularity_rank_chg | 人气排名变化 | — | 含义栏有文本（仍未验证） | registry_status_only_single_source | 12.21.1 ZhiShuStockList_W8 第三方字段位置映射（索引截至 [62]） |
| 开盘啦(kpl_w8) | `popularity_value` | popularity_value | 人气值 | — | 含义栏有文本（仍未验证） | registry_status_only_single_source | 12.21.1 ZhiShuStockList_W8 第三方字段位置映射（索引截至 [62]） |
| 开盘啦(kpl_w8) | `speed` | speed | 涨速 | — | 含义栏有文本（仍未验证） | registry_status_only_single_source | 12.21.1 ZhiShuStockList_W8 第三方字段位置映射（索引截至 [62]） |
| 开盘红 | `industry_id` | — | — | — | 含义栏为空/占位 | status_missing | AxData KPH 涨停历史字段逆向与 KPL 对照（2026-11-05，8 个交易日）；KPH 本地字段释义复核（2026-12-11） |
| 开盘红 | `market_cap` | — | — | — | 含义栏为空/占位 | status_missing | AxData KPH 涨停历史字段逆向与 KPL 对照（2026-11-05，8 个交易日） |
| 开盘红 | `net_inflow` | — | — | — | 含义栏为空/占位 | status_missing | KPH 与 KPL 涨停明细核验（2026-09-29/30 双交易日） |
| 开盘红 | `open_time` | — | 开板时间；AxData 0.1.4 将原始 row[7] 映射为时间戳；370 组样本均为 0，暂无非零值核验 | — | 含义栏有文本（仍未验证） | registry_status_only_single_source | AxData KPH 涨停历史字段逆向与 KPL 对照（2026-11-05，8 个交易日） |
| 开盘红 | `seal_amount` | — | — | — | 含义栏为空/占位 | status_missing | KPH 与 KPL 涨停明细核验（2026-09-29/30 双交易日） |
| 开盘红 | `seal_money` | — | — | — | 含义栏为空/占位 | status_missing | KPH 与 KPL 涨停明细核验（2026-09-29/30 双交易日） |
| 开盘红 | `turnover_rate` | — | — | — | 含义栏为空/占位 | status_missing | KPH 与 KPL 涨停明细核验（2026-09-29/30 双交易日） |
| 开盘红(Levistock适配) | `GetPlateInfo_w38.HisLimitResumption.list[].StockList[][12]` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | 2026-12-10 KPH HisLimitResumption route slot audit round 142；2026-12-10 KPH HisLimitResumption 同提供方路线槽位核验 |
| 开盘红(Levistock适配) | `GetPlateInfo_w38.HisLimitResumption.list[].StockList[][13]` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | 2026-12-10 KPH HisLimitResumption route slot audit round 142；2026-12-10 KPH HisLimitResumption 同提供方路线槽位核验 |
| 开盘红(Levistock适配) | `GetPlateInfo_w38.HisLimitResumption.list[].StockList[][14]` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | 2026-12-10 KPH HisLimitResumption route slot audit round 142；2026-12-10 KPH HisLimitResumption 同提供方路线槽位核验 |
| 开盘红(Levistock适配) | `GetPlateInfo_w38.HisLimitResumption.list[].StockList[][15]` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | 2026-12-10 KPH HisLimitResumption route slot audit round 142；2026-12-10 KPH HisLimitResumption 同提供方路线槽位核验 |
| 开盘红(Levistock适配) | `GetPlateInfo_w38.HisLimitResumption.list[].StockList[][18]` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | 2026-12-10 KPH HisLimitResumption route slot audit round 142 |
| 开盘红(Levistock适配) | `GetPlateInfo_w38.HisLimitResumption.list[].StockList[][19]` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | 2026-12-10 KPH HisLimitResumption route slot audit round 142 |
| 开盘红(Levistock适配) | `GetPlateInfo_w38.HisLimitResumption.list[].StockList[][2]` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | 2026-12-10 KPH HisLimitResumption route slot audit round 142 |
| 开盘红(Levistock适配) | `GetPlateInfo_w38.HisLimitResumption.list[].StockList[][3]` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | 2026-12-10 KPH HisLimitResumption route slot audit round 142 |
| 开盘红(Levistock适配) | `GetPlateInfo_w38.HisLimitResumption.list[].StockList[][4]` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | 2026-12-10 KPH HisLimitResumption route slot audit round 142 |
| 开盘红(Levistock适配) | `GetPlateInfo_w38.HisLimitResumption.list[].StockList[][5]` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | 2026-12-10 KPH HisLimitResumption route slot audit round 142 |
| 开盘红(Levistock适配) | `GetPlateInfo_w38.HisLimitResumption.list[].StockList[][7]` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | 2026-12-10 KPH HisLimitResumption route slot audit round 142 |
| 开盘红(Levistock适配) | `GetPlateInfo_w38.HisLimitResumption.list[].StockList[][8]` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | 2026-12-10 KPH HisLimitResumption route slot audit round 142；2026-12-10 KPH HisLimitResumption 同提供方路线槽位核验 |
| 开盘红(Levistock适配) | `avg_change` | avg_change | 待破解 | — | 含义栏为空/占位 | registry_status_only_single_source | 12.10.7 开盘红板块排行（sector_ranking_kph）补充字段 |
| 开盘红(Levistock适配) | `buy_amount` | buy_amount / sell_amount | 待破解 | — | 含义栏为空/占位 | registry_status_only_single_source | 12.10.7 开盘红板块排行（sector_ranking_kph）补充字段 |
| 开盘红(Levistock适配) | `net_inflow_5d` | net_inflow_5d | 待破解 | — | 含义栏为空/占位 | registry_status_only_single_source | 12.10.7 开盘红板块排行（sector_ranking_kph）补充字段 |
| 开盘红(Levistock适配) | `sell_amount` | buy_amount / sell_amount | 待破解 | — | 含义栏为空/占位 | registry_status_only_single_source | 12.10.7 开盘红板块排行（sector_ranking_kph）补充字段 |
| 开盘红(Levistock适配) | `stock_count` | stock_count | — | — | 含义栏为空/占位 | historical_meaning_withdrawn_unresolved | 12.10.7 开盘红板块排行（sector_ranking_kph）补充字段 |
| 新浪(hq.sinajs) | `[33]` | [33] | — | — | 含义栏为空/占位 | historical_meaning_withdrawn_unresolved | 12.2 新浪 hq.sinajs.cn 行情字段（沪深常规槽与北交所扩展槽） |
| 新浪(hq.sinajs) | `[34]` | [34] | 待破解 | - | 含义栏为空/占位 | runtime_path_unregistered | 12.2 新浪 hq.sinajs.cn 行情字段（沪深常规槽与北交所扩展槽） |
| 新浪(hq.sinajs) | `[35]` | [35] | 待破解 | - | 含义栏为空/占位 | runtime_path_unregistered | 12.2 新浪 hq.sinajs.cn 行情字段（沪深常规槽与北交所扩展槽） |
| 新浪(hq.sinajs) | `[36]` | [36] | 待破解 | - | 含义栏为空/占位 | runtime_path_unregistered | 12.2 新浪 hq.sinajs.cn 行情字段（沪深常规槽与北交所扩展槽） |
| 新浪(hq.sinajs) | `[37]` | [37] | 待破解 | - | 含义栏为空/占位 | runtime_path_unregistered | 12.2 新浪 hq.sinajs.cn 行情字段（沪深常规槽与北交所扩展槽） |
| 新浪(hq.sinajs) | `[38]` | [38] | 待破解 | - | 含义栏为空/占位 | runtime_path_unregistered | 12.2 新浪 hq.sinajs.cn 行情字段（沪深常规槽与北交所扩展槽） |
| 新浪(扩展API) | `ask` | bid_vol/bid/last/ask/ask_vol | 五档价量 | — | 含义栏有文本（仍未验证） | matched | 12.8.14 新浪（行情/三表/期权/资金流备胎）✅/⏸️ |
| 新浪(扩展API) | `ask_vol` | bid_vol/bid/last/ask/ask_vol | 五档价量 | — | 含义栏有文本（仍未验证） | matched | 12.8.14 新浪（行情/三表/期权/资金流备胎）✅/⏸️ |
| 新浪(扩展API) | `bid` | bid_vol/bid/last/ask/ask_vol | 五档价量 | — | 含义栏有文本（仍未验证） | matched | 12.8.14 新浪（行情/三表/期权/资金流备胎）✅/⏸️ |
| 新浪(扩展API) | `bid_vol` | bid_vol/bid/last/ask/ask_vol | 五档价量 | — | 含义栏有文本（仍未验证） | matched | 12.8.14 新浪（行情/三表/期权/资金流备胎）✅/⏸️ |
| 新浪(扩展API) | `delta` | delta/gamma/theta/vega/iv | 希腊字母 + 隐含波动率（小数） | — | 含义栏有文本（仍未验证） | matched | 12.8.14 新浪（行情/三表/期权/资金流备胎）✅/⏸️ |
| 新浪(扩展API) | `gamma` | delta/gamma/theta/vega/iv | 希腊字母 + 隐含波动率（小数） | — | 含义栏有文本（仍未验证） | matched | 12.8.14 新浪（行情/三表/期权/资金流备胎）✅/⏸️ |
| 新浪(扩展API) | `iv` | delta/gamma/theta/vega/iv | 希腊字母 + 隐含波动率（小数） | — | 含义栏有文本（仍未验证） | matched | 12.8.14 新浪（行情/三表/期权/资金流备胎）✅/⏸️ |
| 新浪(扩展API) | `last` | bid_vol/bid/last/ask/ask_vol | 五档价量 | — | 含义栏有文本（仍未验证） | matched | 12.8.14 新浪（行情/三表/期权/资金流备胎）✅/⏸️ |
| 新浪(扩展API) | `limit_down` | limit_up / limit_down | 涨跌停价 | — | 含义栏有文本（仍未验证） | matched | 12.8.14 新浪（行情/三表/期权/资金流备胎）✅/⏸️ |
| 新浪(扩展API) | `limit_up` | limit_up / limit_down | 涨跌停价 | — | 含义栏有文本（仍未验证） | matched | 12.8.14 新浪（行情/三表/期权/资金流备胎）✅/⏸️ |
| 新浪(扩展API) | `open` | strike / prev_close / open | 行权价 / 昨收盘 / 开盘 | — | 含义栏有文本（仍未验证） | matched | 12.8.14 新浪（行情/三表/期权/资金流备胎）✅/⏸️ |
| 新浪(扩展API) | `open_interest` | open_interest | 持仓量 | — | 含义栏有文本（仍未验证） | matched | 12.8.14 新浪（行情/三表/期权/资金流备胎）✅/⏸️ |
| 新浪(扩展API) | `prev_close` | strike / prev_close / open | 行权价 / 昨收盘 / 开盘 | — | 含义栏有文本（仍未验证） | matched | 12.8.14 新浪（行情/三表/期权/资金流备胎）✅/⏸️ |
| 新浪(扩展API) | `strike` | strike / prev_close / open | 行权价 / 昨收盘 / 开盘 | — | 含义栏有文本（仍未验证） | matched | 12.8.14 新浪（行情/三表/期权/资金流备胎）✅/⏸️ |
| 新浪(扩展API) | `theory` | theory | 理论价值 | — | 含义栏有文本（仍未验证） | matched | 12.8.14 新浪（行情/三表/期权/资金流备胎）✅/⏸️ |
| 新浪(扩展API) | `theta` | delta/gamma/theta/vega/iv | 希腊字母 + 隐含波动率（小数） | — | 含义栏有文本（仍未验证） | matched | 12.8.14 新浪（行情/三表/期权/资金流备胎）✅/⏸️ |
| 新浪(扩展API) | `vega` | delta/gamma/theta/vega/iv | 希腊字母 + 隐含波动率（小数） | — | 含义栏有文本（仍未验证） | matched | 12.8.14 新浪（行情/三表/期权/资金流备胎）✅/⏸️ |
| 腾讯(qt.gtimg) | `[29]` | — | 最近逐笔成交 | - | 含义栏有文本（仍未验证） | aggregate_status_scope_unresolved | 12.1 腾讯 qt.gtimg.cn 完整字段字典（88 字段） |
| 腾讯(qt.gtimg) | `[55]` | — | — | — | 含义栏为空/占位 | registry_status_only_single_source | — |
| 财联社(cls) | `get_sector_heat[].is_new` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | 12.10.5 板块轮动、热度与风口（财联社） |
| 财联社(cls) | `get_sector_heat[].rank_change` | — | — | — | 含义栏为空/占位 | runtime_path_unregistered | 12.10.5 板块轮动、热度与风口（财联社） |
| 财联社(cls) | `int` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |
| 财联社(cls) | `list` | — | — | — | 含义栏为空/占位 | aggregate_status_scope_unresolved | — |

## 四、已证伪（默认不重复破解）（441）

| 来源 | 完整 code path | 规范名 | 含义 | 单位 | 含义栏提示 | 状态判定 | 证据章节 |
|:--|:--|:--|:--|:--|:--|:--|:--|
| TDX(双命名源) | `Date` | — | 日期键本身有效，但该旧 registry 身份未限定接口或父对象，无法唯一指向 K 线日、股本记录日、统计数据日或公式结果日。只退役裸路径身份；精确日期含义保存在接口级契约中。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `YYYYMMDD` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-10 TDX 类型/格式 token 路径裁决 |
| TDX(双命名源) | `amount_1d` | amount_1d | 旧版 tdx_get_quote_full() 返回键；2026-10-15 只见于 quote_full.amount_1d，20/20 同股值与 ZHB stat2.amount_1d 和合并对象 full.amount_1d 精确相同；同股 quote_raw 不含该键。当前 TDX 专用采集改用 tdx_get_quote_raw()，本审计仅撤销该历史样本对 TDX 原始字段归属的支持，不裁定业务语义；未来 raw 若出现该键须重新审查。 | — | 历史回退串源路径（不是该来源原始字段） | mixed_source_capture_passthrough | TDX 裸行情输出键回退来源审计（2026-11-21） |
| TDX(双命名源) | `amount_2d` | amount_2d | 旧版 tdx_get_quote_full() 返回键；2026-10-15 只见于 quote_full.amount_2d，20/20 同股值与 ZHB stat2.amount_2d 和合并对象 full.amount_2d 精确相同；同股 quote_raw 不含该键。当前 TDX 专用采集改用 tdx_get_quote_raw()，本审计仅撤销该历史样本对 TDX 原始字段归属的支持，不裁定业务语义；未来 raw 若出现该键须重新审查。 | — | 历史回退串源路径（不是该来源原始字段） | mixed_source_capture_passthrough | TDX 裸行情输出键回退来源审计（2026-11-21） |
| TDX(双命名源) | `bvps` | — | 旧英文别名登记，不是当前 TDX adapter 的原始响应路径；项目 0x0010 的 meigujingzichan 及 TQ FN4/J_mgjzc 是各自独立路径，本裁决不建立别名。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `byte` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-10 TDX 类型/格式 token 路径裁决 |
| TDX(双命名源) | `change_pct_1d` | change_pct_1d | 旧版 tdx_get_quote_full() 返回键；2026-10-15 只见于 quote_full.change_pct_1d，20/20 同股值与 ZHB stat.change_pct_1d 和合并对象 full.change_pct_1d 精确相同；同股 quote_raw 不含该键。当前 TDX 专用采集改用 tdx_get_quote_raw()，本审计仅撤销该历史样本对 TDX 原始字段归属的支持，不裁定业务语义；未来 raw 若出现该键须重新审查。 | — | 历史回退串源路径（不是该来源原始字段） | mixed_source_capture_passthrough | TDX 裸行情输出键回退来源审计（2026-11-21） |
| TDX(双命名源) | `change_pct_2d` | change_pct_2d | 旧版 tdx_get_quote_full() 返回键；2026-10-15 只见于 quote_full.change_pct_2d，20/20 同股值与 ZHB stat.change_pct_2d 和合并对象 full.change_pct_2d 精确相同；同股 quote_raw 不含该键。当前 TDX 专用采集改用 tdx_get_quote_raw()，本审计仅撤销该历史样本对 TDX 原始字段归属的支持，不裁定业务语义；未来 raw 若出现该键须重新审查。 | — | 历史回退串源路径（不是该来源原始字段） | mixed_source_capture_passthrough | TDX 裸行情输出键回退来源审计（2026-11-21） |
| TDX(双命名源) | `entrust_ratio` | tdx_get_quote_full.entrust_ratio | 统一行情包装层的委比值；当前 easy_tdx SecurityQuote 模型不含该字段，值只能来自包装层回退，不是本项目当前 TDX 原始快照字段。 | % | 历史回退串源路径（不是该来源原始字段） | mixed_source_capture_passthrough | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `float` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-10 TDX 类型/格式 token 路径裁决 |
| TDX(双命名源) | `float_capital` | reminders.latest_indicators.float_capital | 项目从 TDX F10「最新提示」中的“实际流通A股(万股)”文本解析并组装出的字段；不是 TDX 上游返回键。通达信 Quant 的 ActiveCapital 属于另一接口路径，不据名称相近建立别名。 | 万股 | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `float_mcap_yi` | tdx_get_quote_full.float_mcap_yi | 统一行情包装层的流通市值值（亿元）；来自 Tencent 行情回退，不是 TDX 原始快照字段。官方 TQ Ltsz 为另一接口路径，不自动映射。 | 亿元 | 历史回退串源路径（不是该来源原始字段） | mixed_source_capture_passthrough | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `gross_margin` | get_gross_margin_and_roe.gross_margin | 项目财务 helper 输出：优先解析 TDX F10“营业毛利率”，缺失时可按营业收入与营业成本计算或走新浪回退；不是单一 TDX 原始字段。官方 FN202“销售毛利率”是另一精确接口路径，未据此合并。 | % | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `gudongrenshu/zongzichan/liudongfuzhai/changqifuzhai/jingzichan/zhuyingshouru/jinglirun/jingyingxianjinliu/ipo_date/liutongguben/zongguben/meigujingzichan/cunhuo/yingshouzhangkuan/zibengongjijin/weifenpeilirun/updated_date/province/industry` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-16 TDX composite field-list identity audit |
| TDX(双命名源) | `huobi_zijin` | — | 旧文档伪字段名，不是当前 TDX 0x0010 或行情原始响应键；TQ CashZJ 是另一精确接口代码，不自动映射。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `latest_indicators` | reminders.latest_indicators | 项目从 TDX F10「最新提示」文本按标签和模式解析后组装的指标容器，不是上游独立响应字段；当前归档位置为 stocks.<code>.reminders.latest_indicators。此裁决只确认输出路径来源，不确认子项语义、报告期或单位。 | — | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | TDX F10 输出路径审计（2026-11-16） |
| TDX(双命名源) | `limit_down` | tdx_get_quote_full.limit_down | 项目行情包装层按昨收和证券价格限制规则计算的跌停价（元）；可能在缺值时再由其他行情回退补充，不是 TDX wire 字段。 | 元 | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `limit_down_price` | tdx_get_quote_full.limit_down_price | Tencent 行情槽位包装出的跌停价（元）；不是 TDX 原始响应字段。官方 TQ DTPrice 是另一接口的独立契约路径。 | 元 | 历史回退串源路径（不是该来源原始字段） | mixed_source_capture_passthrough | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `limit_up` | tdx_get_quote_full.limit_up | 项目行情包装层按昨收和证券价格限制规则计算的涨停价（元）；可能在缺值时再由其他行情回退补充，不是 TDX wire 字段。 | 元 | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `locked_amount` | — | TDX(双命名源) 的旧错误来源身份；项目已验证的 locked_amount 属于 TDX-eltdx(适配层) 的不同来源/完整路径，不移植到此身份。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `long_term_debt` | — | 旧文档伪路径；项目没有 TDX long_term_debt 原始字段。现存 changqifuzhai 等负债项不能改释为长期借款或长期债务。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `market/code/guojiagu/faqirenfarengu/farengu/bgu/hgu/zhigonggu/liudongzichan/gudingzichan/wuxingzichan/zhuyinglirun/yingyelirun/touzishouyu/zongxianjinliu/lirunzonghe/shuihoulirun/baoliu2` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-16 TDX composite field-list identity audit |
| TDX(双命名源) | `market_snapshot` | — | 当前 TDX registry 中的未限定名称不是响应字段；TDX Quant 文档中的 market snapshot 是接口/方法概念，其他来源出现的同名容器必须按其来源及父级路径登记。 | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `mcap_yi` | tdx_get_quote_full.mcap_yi | 统一行情包装层的总市值值（亿元）；来自 Tencent 行情回退，不是 TDX 原始快照字段。官方 TQ Zsz 为另一接口路径，不自动映射。 | 亿元 | 历史回退串源路径（不是该来源原始字段） | mixed_source_capture_passthrough | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `meigugongji` | — | 旧拼音伪路径，不是当前 TDX 0x0010 返回键；TQ J_mggjj 是另一接口精确字段，不证明本路径存在。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `meiguweifenpei` | — | 旧拼音伪路径，不是当前 TDX 0x0010 返回键；TQ J_mgwfp 是另一接口精确字段，不证明本路径存在。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `more_info` | — | 接口方法名的旧缩写 token，不是响应字段；官方接口名为 get_more_info_batch，返回键需逐个登记。 | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `name` | tdx_get_quote_full.name | 统一行情包装层中的证券名称字段；TDX 快照 SecurityQuote 不含名称，当前包装值来自回退上下文。raw_eltdx 中的 name 是 global_helpers.realtime_rank.rows[].name 的另一来源/完整路径。 | — | 历史回退串源路径（不是该来源原始字段） | mixed_source_capture_passthrough | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `net_profit` | finance_info.jinglirun | 旧统一层别名，不是独立 TDX 原始路径；当前原始路径为 finance_info.jinglirun | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| TDX(双命名源) | `pb` | tdx_get_quote_full.pb | 统一行情包装层的市净率值；当前 TDX 快照模型没有 PB 字段，包装层可由 ZHB/Tencent 回退填充。官方 TQ PB_MRQ 是另一接口路径，不自动映射。 | 倍 | 历史回退串源路径（不是该来源原始字段） | mixed_source_capture_passthrough | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `pe_lyr` | tdx_get_quote_full.pe_lyr | 统一行情包装层从 Tencent 静态 PE 槽位透传的值；当前 TDX 快照模型无该字段。官方 TQ MorePE 的口径按证券类型变化，不自动映射。 | 倍 | 历史回退串源路径（不是该来源原始字段） | mixed_source_capture_passthrough | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `pe_static` | — | 已删除的重复包装输出键；代码自 2026-09-04 起只保留 pe_lyr，当前 TDX adapter/raw 也没有 pe_static 原始路径。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `pe_ttm` | pe_ttm | 旧版 tdx_get_quote_full() 返回键；2026-10-15 只见于 quote_full.pe_ttm，20/20 同股值与 ZHB stat.pe_ttm 和合并对象 full.pe_ttm 精确相同；同股 quote_raw 不含该键。当前 TDX 专用采集改用 tdx_get_quote_raw()，本审计仅撤销该历史样本对 TDX 原始字段归属的支持，不裁定业务语义；未来 raw 若出现该键须重新审查。 | — | 历史回退串源路径（不是该来源原始字段） | mixed_source_capture_passthrough | TDX 裸行情输出键回退来源审计（2026-11-21） |
| TDX(双命名源) | `quote_full.amount_1d` | quote_full.amount_1d | 历史复合采集回退值；保留期仅在 2026-10-15 记录中出现，逐值来自 ZHB。该路径不是通达信行情适配器字段。 | 万元 | 历史回退串源路径（不是该来源原始字段） | mixed_source_capture_passthrough | 12.8.12j2 TDX tdx_quotes 行情快照字段契约（quote_full，20260918 对撞定案）🆕 |
| TDX(双命名源) | `quote_full.amount_2d` | quote_full.amount_2d | 历史复合采集回退值；保留期仅在 2026-10-15 记录中出现，逐值来自 ZHB。该路径不是通达信行情适配器字段。 | 万元 | 历史回退串源路径（不是该来源原始字段） | mixed_source_capture_passthrough | 12.8.12j2 TDX tdx_quotes 行情快照字段契约（quote_full，20260918 对撞定案）🆕 |
| TDX(双命名源) | `quote_full.change_pct` | quote_full.change_pct | 涨跌幅；当前字段探针按 (price - last_close) / last_close * 100 派生，并非通达信行情适配器原始键。2026-10-15 的历史复合采集值来自 ZHB 回退。 | % | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | 12.8.12j2 TDX tdx_quotes 行情快照字段契约（quote_full，20260918 对撞定案）🆕 |
| TDX(双命名源) | `quote_full.change_pct_1d` | quote_full.change_pct_1d | 该完整路径仅在 2026-10-15 历史记录中出现，值来自 ZHB 回退，不是 TDX 行情适配器原始字段。 | % | 历史回退串源路径（不是该来源原始字段） | mixed_source_capture_passthrough | 12.8.12j2 TDX tdx_quotes 行情快照字段契约（quote_full，20260918 对撞定案）🆕 |
| TDX(双命名源) | `quote_full.change_pct_2d` | quote_full.change_pct_2d | 该完整路径仅在 2026-10-15 历史记录中出现，值来自 ZHB 回退，不是 TDX 行情适配器原始字段。 | % | 历史回退串源路径（不是该来源原始字段） | mixed_source_capture_passthrough | 12.8.12j2 TDX tdx_quotes 行情快照字段契约（quote_full，20260918 对撞定案）🆕 |
| TDX(双命名源) | `quote_full.pe_ttm` | quote_full.pe_ttm | 历史复合采集回退值；保留期仅在 2026-10-15 记录中出现，逐值来自 ZHB。该路径不是通达信行情适配器字段。 | 倍 | 历史回退串源路径（不是该来源原始字段） | mixed_source_capture_passthrough | 12.8.12j2 TDX tdx_quotes 行情快照字段契约（quote_full，20260918 对撞定案）🆕 |
| TDX(双命名源) | `roe` | get_gross_margin_and_roe.roe | 项目财务 helper 输出：优先解析 TDX F10“加权净资产收益率”，缺失时可能经财务公式或新浪数据回退；不是单一 TDX 原始字段。官方 FN281/J_jyl 属于各自接口的独立路径，未建立别名。 | % | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `shiyebianma` | — | 旧拼音/错字伪路径，不是当前 TDX 返回键；项目中的 industry 字段为独立路径，不据此建立别名。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `short_term_debt` | — | 旧文档伪路径；项目没有 TDX short_term_debt 原始字段，liudongfuzhai 表示流动负债而非短期借款/短期债务。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `str` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-10 TDX 类型/格式 token 路径裁决 |
| TDX(双命名源) | `total_capital` | reminders.latest_indicators.total_capital | 项目从 TDX F10「最新提示」中的“总股本(万股)”文本解析并组装出的字段；不是 TDX 上游返回键。通达信 Quant 的 J_zgb 属于另一接口路径，不据名称相近建立别名。 | 万股 | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `turnover_pct` | tdx_get_quote_full.turnover_pct | 统一行情包装层的换手率值；当前 easy_tdx 快照模型不含该字段，值由 ZHB/Tencent 回退提供。官方 TQ fHSL 是另一接口路径，不自动映射。 | % | 历史回退串源路径（不是该来源原始字段） | mixed_source_capture_passthrough | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `uint` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-10 TDX 类型/格式 token 路径裁决 |
| TDX(双命名源) | `ushort` | — | 协议/编程类型 token，不是 JSON 响应字段或 TDX 采集路径。 | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | TDX unknown path batch audit (2026-11-22) |
| TDX(双命名源) | `vol_ratio` | tdx_get_quote_full.vol_ratio | 统一行情包装层从 Tencent 槽位透传的量比值；当前 TDX 快照模型不含该字段。其它来源的同名字段按其完整路径独立处理。 | — | 历史回退串源路径（不是该来源原始字段） | mixed_source_capture_passthrough | TDX unknown path batch audit (2026-11-22) |
| TDX-eltdx(适配层) | `bool` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-10 ELTDX 类型 token 非字段路径裁决 |
| TDX-eltdx(适配层) | `code` | shortline.code | 已退役的未限定旧路径身份 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 12.13.10 eltdx Helpers 净新增字段破解（V17.2.15 实测，collect_eltdx 采集 + 黄金锚对撞）；2026-11-15 ELTDX Helper 未限定字段路径退役核查 |
| TDX-eltdx(适配层) | `eltdx` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | docs/field_verification/adjudications/20261208_eltdx_scheme_token.md |
| TDX-eltdx(适配层) | `exchange` | shortline.exchange | 已退役的未限定旧路径身份 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 12.13.10 eltdx Helpers 净新增字段破解（V17.2.15 实测，collect_eltdx 采集 + 黄金锚对撞）；2026-11-15 ELTDX Helper 未限定字段路径退役核查 |
| TDX-eltdx(适配层) | `fa_qi_ren_fa_ren_gu_raw_float` | finance_batch[].fa_qi_ren_fa_ren_gu_raw_float | 未限定旧叶名；当前完整采集路径为 finance_batch[].fa_qi_ren_fa_ren_gu_raw_float，此无前缀身份不是独立输出字段。 | 千元 | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-11 ELTDX 无前缀候选路径退役审计 |
| TDX-eltdx(适配层) | `fa_ren_gu_raw_float` | finance_batch[].fa_ren_gu_raw_float | 未限定旧叶名；当前完整采集路径为 finance_batch[].fa_ren_gu_raw_float，此无前缀身份不是独立输出字段。 | 千元 | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-11 ELTDX 无前缀候选路径退役审计 |
| TDX-eltdx(适配层) | `float` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-10 ELTDX 类型 token 非字段路径裁决 |
| TDX-eltdx(适配层) | `full_code` | shortline.full_code | 已退役的未限定旧路径身份 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 12.13.10 eltdx Helpers 净新增字段破解（V17.2.15 实测，collect_eltdx 采集 + 黄金锚对撞）；2026-11-15 ELTDX Helper 未限定字段路径退役核查 |
| TDX-eltdx(适配层) | `int` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-10 ELTDX 类型 token 非字段路径裁决 |
| TDX-eltdx(适配层) | `kline_day` | — | 当前采集输出容器：stocks.<code>.kline_day 是 KlineSeries.bars 列表；完整性审计从容器内提取 kline_day[]. 子字段。容器自身不是业务叶字段。 | — | 采集器输出容器（不是字段路径） | collector_output_container | docs/field_verification/adjudications/20261128_eltdx_path_identity_audit.md |
| TDX-eltdx(适配层) | `market_id` | shortline.market_id | 已退役的未限定旧路径身份 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 12.13.10 eltdx Helpers 净新增字段破解（V17.2.15 实测，collect_eltdx 采集 + 黄金锚对撞）；2026-11-15 ELTDX Helper 未限定字段路径退役核查 |
| TDX-eltdx(适配层) | `pre_close` | shortline.pre_close | 已退役的未限定旧路径身份 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 12.13.10 eltdx Helpers 净新增字段破解（V17.2.15 实测，collect_eltdx 采集 + 黄金锚对撞）；2026-11-15 ELTDX Helper 未限定字段路径退役核查 |
| TDX-eltdx(适配层) | `raw_payload` | global_helpers.market_stat_880005.raw_payload | 已退役的未限定旧路径身份；当前精确路径为 global_helpers.market_stat_880005.raw_payload。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 12.13.10 eltdx Helpers 净新增字段破解（V17.2.15 实测，collect_eltdx 采集 + 黄金锚对撞）；docs/field_verification/adjudications/20261128_eltdx_market_stat_raw_payload_audit.md |
| TDX-eltdx(适配层) | `rows` | — | 当前/历史采集输出容器：列表容器出现在 global_helpers.limit_ladder.rows、global_helpers.theme_strength_rank.rows、global_helpers.realtime_rank.rows，以及历史别名 global_helpers.stock_theme_strength_rank.rows。各容器内子字段独立登记。 | — | 采集器输出容器（不是字段路径） | collector_output_container | docs/field_verification/adjudications/20261128_eltdx_path_identity_audit.md |
| TDX-eltdx(适配层) | `shortline_error` | — | 旧版项目探测器在 ELTDX 批量短线请求异常时，于采集输出根层根据本地异常生成的诊断字符串；不是 ELTDX 上游字段。当前逐股错误标记位于 stocks[*].shortline 子树。 | — | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | 第 102 轮 ELTDX 项目诊断路径纠正 |
| TDX-eltdx(适配层) | `snapshot_error` | — | 项目采集器在 ELTDX A 股批量快照请求异常时生成的错误诊断；标记转入逐股回退，不是 ELTDX 上游行情字段。 | — | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | 第 100 轮 ELTDX 项目诊断路径纠正 |
| TDX-eltdx(适配层) | `str` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-10 ELTDX 类型 token 非字段路径裁决 |
| TDX-eltdx(适配层) | `tail_raw` | — | 已退役的歧义旧裸路径身份；当前完整路径为 quote_snapshot.tail_raw 与 realtime_rank.rows[].raw.tail_raw。只退役裸身份，不合并两个完整路径。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | docs/field_verification/adjudications/20261128_eltdx_path_identity_audit.md |
| TDX-eltdx(适配层) | `time_raw` | quote_snapshot.time_raw | 已退役的未限定旧路径身份；当前精确路径为 quote_snapshot.time_raw。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | docs/field_verification/adjudications/20261128_eltdx_path_identity_audit.md |
| TDX-eltdx(适配层) | `unknown_after_outer_raw` | quote_snapshot.unknown_after_outer_raw | 已退役的未限定旧路径身份；当前精确路径为 quote_snapshot.unknown_after_outer_raw。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | docs/field_verification/adjudications/20261128_eltdx_path_identity_audit.md |
| TDX-eltdx(适配层) | `unknown_after_time_raw` | quote_snapshot.unknown_after_time_raw | 已退役的未限定旧路径身份；当前精确路径为 quote_snapshot.unknown_after_time_raw。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | docs/field_verification/adjudications/20261128_eltdx_path_identity_audit.md |
| TDX-eltdx(适配层) | `volume` | — | 已退役的歧义裸路径，不能唯一指向一个字段。当前快照路径已拆分为 quote_snapshot.buy_levels[].volume、quote_snapshot.sell_levels[].volume；TradeTick.volume 是未由本项目采集的独立客户端模型字段。只退役旧裸身份，不否定这些精确路径。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | docs/field_verification/adjudications/20261128_eltdx_volume_paths.md |
| ZHB-tdxstat | `YYYYMMDD` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-10 ZHB 格式/类型 token 与实际字段对应关系 |
| ZHB-tdxstat | `change_30d` | change_20d | 与同来源同路径 change_20d 完全重复的历史兼容键，不是独立的 30 日涨跌幅 | % | 已证伪记录（退出默认破解） | empirical_duplicate_alias | 2026-10-17 change_30d 纠错审计 |
| ZHB-tdxstat | `change_60d_alt` | change_60d | 历史解析键；当前解析器将 tdxstat.cfg 第[20]列输出为 change_60d，change_60d_alt 不再是独立输出路径。 | % | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-10 ZHB 历史解析路径退役审查 |
| ZHB-tdxstat | `float` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-10 ZHB 格式/类型 token 与实际字段对应关系 |
| ZHB-tdxstat | `int` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-10 ZHB 格式/类型 token 与实际字段对应关系 |
| ZHB-tdxstat | `stat.change_30d` | stat.change_20d | 与同来源同路径 stat.change_20d 完全重复的历史兼容键，不是独立的 30 日涨跌幅 | % | 已证伪记录（退出默认破解） | empirical_duplicate_alias | 2026-10-17 change_30d 纠错审计 |
| ZHB-tdxstat2 | `YYYYMMDD` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-10 ZHB 格式/类型 token 与实际字段对应关系 |
| ZHB-tdxstat2 | `float` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-10 ZHB 格式/类型 token 与实际字段对应关系 |
| ZHB-tipinfo | `YYYYMMDD` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-10 ZHB 格式/类型 token 与实际字段对应关系 |
| ZHB-tipinfo | `div_amount` | shareholder_change_shares_wan | 股东持股变动数量；正值为增持/转入，负值为减持/转出 | 万股 | 已证伪记录（退出默认破解） | manual_semantic_retraction | 2026-11-08 ZHB tipinfo shareholder change adjudication |
| ZHB-tipinfo | `div_date` | shareholder_change_date | 股东持股变动记录关联日期；可为交易日、区间截止日或权益变动协议签署日 | YYYYMMDD | 已证伪记录（退出默认破解） | manual_semantic_retraction | 2026-11-08 ZHB tipinfo shareholder change adjudication |
| ZHB-tipinfo | `tipinfo.div_amount` | tipinfo.shareholder_change_shares_wan | 股东持股变动数量；正值为增持/转入，负值为减持/转出 | 万股 | 已证伪记录（退出默认破解） | manual_semantic_retraction | 2026-11-08 ZHB tipinfo shareholder change adjudication |
| ZHB-tipinfo | `tipinfo.div_date` | tipinfo.shareholder_change_date | 股东持股变动记录关联日期；可为交易日、区间截止日或权益变动协议签署日 | YYYYMMDD | 已证伪记录（退出默认破解） | manual_semantic_retraction | 2026-11-08 ZHB tipinfo shareholder change adjudication |
| reports | `ACCUM_AMOUNT` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `AP202608211828244348` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-26 reports response-value path adjudication |
| reports | `BEIJING` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-26 reports response-value path adjudication |
| reports | `BUY_RATIO` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `BUY_SEAT` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `CHANGE_TYPE` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `DEAL_AMOUNT_RATIO` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `DEAL_NET_RATIO` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `EXPLAIN` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `FIN_BALANCE_GR` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `FREE_MARKET_CAP` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `NET_BS_AMT` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `OTHER` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-12-08 reports OTHER path adjudication |
| reports | `RQJMG` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `RQYL` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `RZJME` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `RZRQYECZ` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `RZYEZB` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `SELL_RATIO` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `SELL_SEAT` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `SH600519` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-12-08 reports stock-code token path adjudication |
| reports | `SHANGHAI` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-26 reports response-value path adjudication |
| reports | `SHENZHEN` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-26 reports response-value path adjudication |
| reports | `TRADE_MARKET` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `actualLastTwoYearEps` | actualLastYearEps | 保留期内全部非空样本与同条 actualLastYearEps 完全重复；不能作为独立的前两年实际 EPS 字段（当前接口响应行为） | 元/股 | 已证伪记录（退出默认破解） | empirical_duplicate_alias | 12.8.4.1 东财 reportapi 全量 51 字段表（V17.1.x 全量登记）；2026-11-13 reports actualLastTwoYearEps 重复输出裁定 |
| reports | `adjunctSize` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `adjunctType` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `adjunctUrl` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `amount` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `analyse` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `analyse_title` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `announcementType` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `audio_url` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `brief` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `get_industry_reports` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-12-08 reports method token path adjudication |
| reports | `get_reports` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-12-08 reports method token path adjudication |
| reports | `hot_rank_chg` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `level` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `orgId` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `reading_num` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `secName` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `share_num` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `shortTitle` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `stock_list` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `subject_name` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `subjects` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `topic` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `tshare` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 12.9.2 其他接口实测发现；2026-12-01 reports mixed-section path adjudication |
| reports | `white` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-26 reports response-value path adjudication |
| 东财-datacenter(英文键) | `HOLDER_NUM` | HOLDER_NUM | 股东户数 | 户 | 已退役路径身份（不进入默认破解） | retired_legacy_path | 12.8.3 东财 datacenter-web（龙虎榜/两融/大宗/股东/分红/解禁）✅ |
| 东财-datacenter(英文键) | `HOLDER_NUM_CHANGE` | HOLDER_NUM_CHANGE | 户数变化 | 户 | 已退役路径身份（不进入默认破解） | retired_legacy_path | 12.8.3 东财 datacenter-web（龙虎榜/两融/大宗/股东/分红/解禁）✅ |
| 东财-datacenter(英文键) | `HOLDER_NUM_RATIO` | HOLDER_NUM_RATIO | 环比变化率 | % | 已退役路径身份（不进入默认破解） | retired_legacy_path | 12.8.3 东财 datacenter-web（龙虎榜/两融/大宗/股东/分红/解禁）✅ |
| 东财-datacenter(英文键) | `able_shares` | lockup_expiry.able_shares | 旧未限定短路径已退役。解禁适配器归一输出；来源可能为 TDX F10 或 Eastmoney 回退。 完整路径：lockup_expiry.able_shares。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `amount` | block_trade.amount | 旧未限定短路径已退役。get_block_trade 的成交金额输出，单位元。 完整路径：block_trade.amount。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `avg_shares` | holder_fetch_em.avg_shares | 旧未限定短路径已退役。当前 Eastmoney fallback helper 的户均流通股数输出。 完整路径：holder_fetch_em.avg_shares。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `balance_gr` | margin_trading.balance_gr | 旧未限定短路径已退役。完整两融路径已通过 2026-11-22 保留期公式复核。 完整路径：margin_trading.balance_gr。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `block_trade.premium_pct` | block_trade_premium_pct | 项目计算折溢率 round((成交价/收盘价-1)*100, 2)；收盘价为 0 时返回 0。 这是项目归一化/计算的采集输出，不是提供方原始字段。 | % | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `bonus_ratio` | BONUS_RATIO | 旧未限定短路径已退役。旧 Eastmoney RPT_SHAREBONUS_DET 原始键；当前分红 getter 已切换 TDX，另见 TDX dividend_history.bonus_ratio，二者不映射。 完整路径：BONUS_RATIO。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `bonus_rmb` | PRETAX_BONUS_RMB | 旧未限定短路径已退役。旧 Eastmoney RPT_SHAREBONUS_DET 原始键；当前分红 getter 已切换 TDX，另见 TDX dividend_history.bonus_rmb，二者不映射。 完整路径：PRETAX_BONUS_RMB。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `buyer` | block_trade.buyer | 旧未限定短路径已退役。get_block_trade 的买方营业部输出。 完整路径：block_trade.buyer。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `change_num` | HOLDER_NUM_CHANGE | 旧未限定短路径已退役。旧 RPT_HOLDERNUMLATEST 上游列；当前 holder_change 的变化户数由相邻报告期项目计算。 完整路径：HOLDER_NUM_CHANGE。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `change_ratio` | change_ratio_legacy_flat_alias | 旧未限定短路径已退役。同名曾混合北向持仓行对应证券涨跌幅与旧股东户数环比字段，语义不同，分别保留。 完整路径：northbound_hold.change_ratio; HOLDER_NUM_RATIO。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `change_shares` | northbound_hold.change_shares | 旧未限定短路径已退役。该完整路径已证伪为项目占位输出，不是 Eastmoney 上游字段。 完整路径：northbound_hold.change_shares。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `chg_10d` | margin_trading.chg_10d | 旧未限定短路径已退役。完整两融路径已通过 2026-11-22 保留期公式复核。 完整路径：margin_trading.chg_10d。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `chg_5d` | margin_trading.chg_5d | 旧未限定短路径已退役。完整两融路径已通过 2026-11-22 保留期公式复核。 完整路径：margin_trading.chg_5d。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `close` | block_trade.close | 旧未限定短路径已退役。get_block_trade 的对应证券收盘价输出。 完整路径：block_trade.close。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `date` | date_legacy_flat_alias | 旧未限定短路径已退役。旧扁平日期短名混合交易日、持仓日、解禁事件日、股东报告截止日和旧分红事件日；不再作为单一字段身份。 完整路径：margin_trading.date; northbound_hold.date; lockup_expiry.date; block_trade.date; holder_fetch_em.date; EX_DIVIDEND_DATE。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `free_shares` | lockup_expiry.free_shares | 旧未限定短路径已退役。完整输出路径；由适配器将来源万股值换算为股，不是 Eastmoney 原始键。 完整路径：lockup_expiry.free_shares。多目标别名只用于说明路径拆分，不表示这些字段同义。 | 股（项目归一化输出） | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `hold_ratio` | northbound_hold.hold_ratio | 旧未限定短路径已退役。完整北向持股比例路径已按来源契约核验。 完整路径：northbound_hold.hold_ratio。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `hold_shares` | northbound_hold.hold_shares | 旧未限定短路径已退役。完整北向持股数量路径已按来源契约核验。 完整路径：northbound_hold.hold_shares。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `holder_num` | holder_num_legacy_flat_alias | 旧未限定短路径已退役。当前 RPT_F10_EH_HOLDERNUM 使用 HOLDER_TOTAL_NUM；旧 RPT_HOLDERNUMLATEST 原始键为 HOLDER_NUM。 完整路径：holder_fetch_em.holder_num; HOLDER_NUM。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `lockup_expiry` | lockup_expiry | collect_datacenter 在 stocks.<code>.lockup_expiry 写入统一适配器结果，是对象容器且底层路线可混合。 这是序列化对象边界，不是业务字段。 | — | 采集器输出容器（不是字段路径） | collector_output_container | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `lockup_expiry.able_shares` | lockup_actual_tradable_shares | 实际可流通解禁数量，Eastmoney 输入万股转股；来源或数值不可用时为空。 这是项目归一化/计算的采集输出，不是提供方原始字段。 | 股 | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `lockup_expiry.date` | lockup_event_date | 事件日期由 TDX F10/Eastmoney 字段解析并规范化；不等同采集日。 这是项目归一化/计算的采集输出，不是提供方原始字段。 | YYYY-MM-DD | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `lockup_expiry.free_shares` | lockup_total_shares | 报告解禁总量；统一适配器将来源万股转为股。 这是项目归一化/计算的采集输出，不是提供方原始字段。 | 股 | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `lockup_expiry.ratio` | lockup_ratio_pct | 解禁比例；0 到 1 的输入按小数转百分数，输出保留两位小数。 这是项目归一化/计算的采集输出，不是提供方原始字段。 | % | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `lockup_expiry.shares` | lockup_shares_selected | 适配器按 able_shares 可用性选择实际可流通解禁量，否则使用报告解禁总量；万股转股。 这是项目归一化/计算的采集输出，不是提供方原始字段。 | 股 | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `lockup_expiry.shares_is_actual` | lockup_shares_is_actual | 项目标记 shares 是否取实际可流通解禁量；不是上游原始字段。 这是项目归一化/计算的采集输出，不是提供方原始字段。 | 布尔 | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `lockup_expiry.type` | lockup_event_type | 解禁类型的统一适配器输出，输入可能来自 TDX F10 或 Eastmoney FREE_SHARES_TYPE。 这是项目归一化/计算的采集输出，不是提供方原始字段。 | - | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `margin_trading` | margin_trading | collect_datacenter 在 stocks.<code>.margin_trading 写入 list/dict，是对象容器。 这是序列化对象边界，不是业务字段。 | — | 采集器输出容器（不是字段路径） | collector_output_container | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `market_cap` | northbound_hold.market_cap | 旧未限定短路径已退役。完整北向持股市值路径已按来源契约核验。 完整路径：northbound_hold.market_cap。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `northbound_hold` | northbound_hold | collect_datacenter 在 stocks.<code>.northbound_hold 写入 list/dict，是对象容器。 这是序列化对象边界，不是业务字段。 | — | 采集器输出容器（不是字段路径） | collector_output_container | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `northbound_hold.change_shares` | northbound_hold.change_shares | 直接核验的 600519、601288 两条 2026-09-30 响应均未提供 CHANGE_SHARES；旧适配器将缺失填为 0，本路径是项目占位输出，不代表持股未变化。 | — | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | 12.8.3.1 datacenter 北向持股 + 两融衍生字段补录（V17.1.1 全量登记） |
| 东财-datacenter(英文键) | `plan` | ASSIGN_PROGRESS | 旧未限定短路径已退役。历史 RPT_SHAREBONUS_DET 字段；当前 getter 不再调用该端点。 完整路径：ASSIGN_PROGRESS。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `premium_pct` | premium_pct | 项目计算折溢率 round((成交价/收盘价-1)*100, 2)；收盘价为 0 时返回 0。 | % | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | — |
| 东财-datacenter(英文键) | `price` | block_trade.price | 旧未限定短路径已退役。get_block_trade 的大宗交易成交价输出。 完整路径：block_trade.price。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `ratio` | lockup_expiry.ratio | 旧未限定短路径已退役。解禁适配器将可能的小数比例规范为百分数。 完整路径：lockup_expiry.ratio。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `rqchl` | margin_trading.rqchl | 旧未限定短路径已退役。完整两融基础路径由 RPTA_WEB_RZRQ_GGMX 响应键映射。 完整路径：margin_trading.rqchl。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `rqjmg` | margin_trading.rqjmg | 旧未限定短路径已退役。完整两融路径已通过 2026-11-22 保留期公式复核。 完整路径：margin_trading.rqjmg。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `rqmcl` | margin_trading.rqmcl | 旧未限定短路径已退役。完整两融基础路径由 RPTA_WEB_RZRQ_GGMX 响应键映射。 完整路径：margin_trading.rqmcl。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `rqye` | margin_trading.rqye | 旧未限定短路径已退役。完整两融基础路径由 RPTA_WEB_RZRQ_GGMX 响应键映射。 完整路径：margin_trading.rqye。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `rzche` | margin_trading.rzche | 旧未限定短路径已退役。完整两融基础路径由 RPTA_WEB_RZRQ_GGMX 响应键映射。 完整路径：margin_trading.rzche。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `rzche_10d` | margin_trading.rzche_10d | 旧未限定短路径已退役。完整两融路径已通过 2026-11-22 保留期公式复核。 完整路径：margin_trading.rzche_10d。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `rzche_5d` | margin_trading.rzche_5d | 旧未限定短路径已退役。完整两融路径已通过 2026-11-22 保留期公式复核。 完整路径：margin_trading.rzche_5d。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `rzjme` | margin_trading.rzjme | 旧未限定短路径已退役。完整两融路径已通过 2026-11-22 保留期公式复核。 完整路径：margin_trading.rzjme。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `rzmre` | margin_trading.rzmre | 旧未限定短路径已退役。完整两融基础路径由 RPTA_WEB_RZRQ_GGMX 响应键映射。 完整路径：margin_trading.rzmre。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `rzmre_10d` | margin_trading.rzmre_10d | 旧未限定短路径已退役。完整两融路径已通过 2026-11-22 保留期公式复核。 完整路径：margin_trading.rzmre_10d。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `rzmre_5d` | margin_trading.rzmre_5d | 旧未限定短路径已退役。完整两融路径已通过 2026-11-22 保留期公式复核。 完整路径：margin_trading.rzmre_5d。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `rzrqye` | margin_trading.rzrqye | 旧未限定短路径已退役。完整两融基础路径由 RPTA_WEB_RZRQ_GGMX 响应键映射。 完整路径：margin_trading.rzrqye。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `rzye` | margin_trading.rzye | 旧未限定短路径已退役。完整两融基础路径由 RPTA_WEB_RZRQ_GGMX 响应键映射。 完整路径：margin_trading.rzye。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `seller` | block_trade.seller | 旧未限定短路径已退役。get_block_trade 的卖方营业部输出。 完整路径：block_trade.seller。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `shares` | lockup_expiry.shares | 旧未限定短路径已退役。根据实际可流通量是否可用选择实际解禁量或报告总量。 完整路径：lockup_expiry.shares。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `shares_is_actual` | lockup_expiry.shares_is_actual | 旧未限定短路径已退役。完整输出路径；适配器根据路线和 ABLE_FREE_SHARES 可用性生成的布尔标记。 完整路径：lockup_expiry.shares_is_actual。多目标别名只用于说明路径拆分，不表示这些字段同义。 | 布尔 | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `transfer_ratio` | TRANSFER_RATIO | 旧未限定短路径已退役。旧 Eastmoney RPT_SHAREBONUS_DET 原始键；当前 TDX 的送转值另登记为 TDX::dividend_history.transfer_ratio，不建立映射。 完整路径：TRANSFER_RATIO。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `type` | lockup_expiry.type | 旧未限定短路径已退役。解禁适配器的规范化类别文本。 完整路径：lockup_expiry.type。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-datacenter(英文键) | `vol` | block_trade.vol | 旧未限定短路径已退役。get_block_trade 的成交股数输出，单位股。 完整路径：block_trade.vol。多目标别名只用于说明路径拆分，不表示这些字段同义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-22 DataCenter path scope and adapter-output audit |
| 东财-em_kline_f61 | `n_klines` | n_klines | 项目派生的 K 线返回条目数：collect_em_kline_f61 对响应 data.klines 计算 len(klines) 后写入；不是 Eastmoney 响应字段。当前请求 lmt=150，完整成功样本均返回 150 条。 | 条 | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | 项目采集器派生输出（非上游字段） |
| 东财-push2ex | `HHMMSS` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-15 Push2EX HHMMSS token classification |
| 东财-push2ex | `limit_broken_pool` | — | — | — | 采集器输出容器（不是字段路径） | collector_output_container | 2026-11-15 Push2EX pool output containers are not field paths |
| 东财-push2ex | `limit_down_pool` | — | — | — | 采集器输出容器（不是字段路径） | collector_output_container | 2026-11-15 Push2EX pool output containers are not field paths |
| 东财-push2ex | `limit_up_pool` | — | — | — | 采集器输出容器（不是字段路径） | collector_output_container | 2026-11-15 Push2EX pool output containers are not field paths |
| 东财-push2ex | `yesterday_limit_pool` | — | — | — | 采集器输出容器（不是字段路径） | collector_output_container | 2026-11-16 Push2EX yesterday pool output container is not a field path |
| 东财-slist | `n_boards` | n_boards | 项目派生的板块列表条目数：collect_slist 读取 Eastmoney 响应 data.diff，并以 len(diff) 生成此键；不是提供方响应字段。 | 条 | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | 项目采集器派生输出（非上游字段） |
| 东财-热榜(em_hot) | `hot_rank` | — | 项目采集输出容器：collect_em_hot() 将 em_hot_rank() 返回的记录列表放在顶层 hot_rank 下；该根列表不是上游业务叶字段。列表项中的键仍按各自完整路径独立处理。本裁决只适用于东财-热榜(em_hot)，不影响同花顺-fuyao::hot_rank。 | — | 采集器输出容器（不是字段路径） | collector_output_container | docs/field_verification/adjudications/20261209_em_hot_hot_rank_container.md |
| 东财-资金流(em_fund_flow) | `f48` | — | f48 不是当前 东财-资金流(em_fund_flow) 采集器的字段路径；历史章节范围把 Push2 通用字段误归入本源。仅退役此来源身份，不影响其他接口下的同码字段。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | em_fund_flow 字段范围审计（2026-12-08） |
| 东财-资金流(em_fund_flow) | `f51` | — | f51 不是当前 东财-资金流(em_fund_flow) 采集器的字段路径；历史章节范围把 Push2 通用字段误归入本源。仅退役此来源身份，不影响其他接口下的同码字段。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | em_fund_flow 字段范围审计（2026-12-08） |
| 东财-资金流(em_fund_flow) | `f52` | — | f52 不是当前 东财-资金流(em_fund_flow) 采集器的字段路径；历史章节范围把 Push2 通用字段误归入本源。仅退役此来源身份，不影响其他接口下的同码字段。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | em_fund_flow 字段范围审计（2026-12-08） |
| 东财-资金流(em_fund_flow) | `f53` | — | f53 不是当前 东财-资金流(em_fund_flow) 采集器的字段路径；历史章节范围把 Push2 通用字段误归入本源。仅退役此来源身份，不影响其他接口下的同码字段。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | em_fund_flow 字段范围审计（2026-12-08） |
| 东财-资金流(em_fund_flow) | `f54` | — | f54 不是当前 东财-资金流(em_fund_flow) 采集器的字段路径；历史章节范围把 Push2 通用字段误归入本源。仅退役此来源身份，不影响其他接口下的同码字段。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | em_fund_flow 字段范围审计（2026-12-08） |
| 东财-资金流(em_fund_flow) | `f55` | — | f55 不是当前 东财-资金流(em_fund_flow) 采集器的字段路径；历史章节范围把 Push2 通用字段误归入本源。仅退役此来源身份，不影响其他接口下的同码字段。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | em_fund_flow 字段范围审计（2026-12-08） |
| 东财-资金流(em_fund_flow) | `f56` | — | f56 不是当前 东财-资金流(em_fund_flow) 采集器的字段路径；历史章节范围把 Push2 通用字段误归入本源。仅退役此来源身份，不影响其他接口下的同码字段。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | em_fund_flow 字段范围审计（2026-12-08） |
| 东财-资金流(em_fund_flow) | `f57` | — | f57 不是当前 东财-资金流(em_fund_flow) 采集器的字段路径；历史章节范围把 Push2 通用字段误归入本源。仅退役此来源身份，不影响其他接口下的同码字段。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | em_fund_flow 字段范围审计（2026-12-08） |
| 东财-资金流(em_fund_flow) | `f62` | — | f62 不是当前 东财-资金流(em_fund_flow) 采集器的字段路径；历史章节范围把 Push2 通用字段误归入本源。仅退役此来源身份，不影响其他接口下的同码字段。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | em_fund_flow 字段范围审计（2026-12-08） |
| 东财-资金流(em_fund_flow) | `f66` | — | f66 不是当前 东财-资金流(em_fund_flow) 采集器的字段路径；历史章节范围把 Push2 通用字段误归入本源。仅退役此来源身份，不影响其他接口下的同码字段。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | em_fund_flow 字段范围审计（2026-12-08） |
| 东财-资金流(em_fund_flow) | `f69` | — | f69 不是当前 东财-资金流(em_fund_flow) 采集器的字段路径；历史章节范围把 Push2 通用字段误归入本源。仅退役此来源身份，不影响其他接口下的同码字段。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | em_fund_flow 字段范围审计（2026-12-08） |
| 东财-资金流(em_fund_flow) | `f72` | — | f72 不是当前 东财-资金流(em_fund_flow) 采集器的字段路径；历史章节范围把 Push2 通用字段误归入本源。仅退役此来源身份，不影响其他接口下的同码字段。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | em_fund_flow 字段范围审计（2026-12-08） |
| 东财-资金流(em_fund_flow) | `f75` | — | f75 不是当前 东财-资金流(em_fund_flow) 采集器的字段路径；历史章节范围把 Push2 通用字段误归入本源。仅退役此来源身份，不影响其他接口下的同码字段。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | em_fund_flow 字段范围审计（2026-12-08） |
| 东财-资金流(em_fund_flow) | `f78` | — | f78 不是当前 东财-资金流(em_fund_flow) 采集器的字段路径；历史章节范围把 Push2 通用字段误归入本源。仅退役此来源身份，不影响其他接口下的同码字段。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | em_fund_flow 字段范围审计（2026-12-08） |
| 东财-资金流(em_fund_flow) | `f84` | — | f84 不是当前 东财-资金流(em_fund_flow) 采集器的字段路径；历史章节范围把 Push2 通用字段误归入本源。仅退役此来源身份，不影响其他接口下的同码字段。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | em_fund_flow 字段范围审计（2026-12-08） |
| 同花顺-fuyao | `anomaly_list` | market.anomaly_list | 项目列表容器：适配器从个股异动端点提取 data.item[]，采集器将记录列表写入 market.anomaly_list；该路径名不是独立的 Fuyao 上游字段。 | — | 采集器输出容器（不是字段路径） | collector_output_container | 2026-11-27 Fuyao active capture field-path review |
| 同花顺-fuyao | `assets_debt_ratio` | solvency.assets_debt_ratio | 旧无分组根路径身份；当前完整字段路径为 solvency.assets_debt_ratio，裸叶不是当前解析响应的根级独立字段。 | % | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 财务比率裸根路径身份退役（2026-11-14） |
| 同花顺-fuyao | `auction.auction_price` | auction_final.auction_price | 已退役的旧采集路径 auction.auction_price；当前完整运行路径为 auction_final.auction_price。旧“开盘价”释义已撤回；目标字段是竞价价格。本记录只处置路径身份，不创建跨源映射。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 竞价价与开盘价身份更正（2026-11-21） |
| 同花顺-fuyao | `auction_pct` | auction_final.auction_pct | 已退役的旧无分组来源路径；当前完整采集路径为 auction_final.auction_pct。本条只处置路径身份，不否定目标字段的语义或单位。 | % | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 行情、估值与竞价裸路径复核（2026-11-15） |
| 同花顺-fuyao | `calculate_operating_income_yoy_growth_ratio` | growth.calculate_operating_income_yoy_growth_ratio | 旧登记将 营业收入同比增长率 的 index_id 叶名当作来源根路径；当前响应中该根路径不存在，实际字段位于 growth.calculate_operating_income_yoy_growth_ratio。此记录仅退役旧路径身份，不改变嵌套字段的语义裁决。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 同比增长指标旧根路径退役（2026-11-14） |
| 同花顺-fuyao | `calculate_operating_profit_yoy_growth_ratio` | growth.calculate_operating_profit_yoy_growth_ratio | 旧登记把 index_id 叶名当作来源根字段；当前响应和解析器不输出 fin_indicators.calculate_operating_profit_yoy_growth_ratio 根路径。对应指标实际位于 growth.calculate_operating_profit_yoy_growth_ratio；此记录只退役旧路径身份，不否定嵌套字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-14 Fuyao 营业利润字段完整路径实证 |
| 同花顺-fuyao | `calculate_parent_holder_net_profit_yoy_growth_ratio` | growth.calculate_parent_holder_net_profit_yoy_growth_ratio | 旧登记将 归母净利润同比增长率 的 index_id 叶名当作来源根路径；当前响应中该根路径不存在，实际字段位于 growth.calculate_parent_holder_net_profit_yoy_growth_ratio。此记录仅退役旧路径身份，不改变嵌套字段的语义裁决。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 同比增长指标旧根路径退役（2026-11-14） |
| 同花顺-fuyao | `calendar` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao endpoint-route tokens are not response fields |
| 同花顺-fuyao | `cash_meet_invest_ratio` | cash-flow.cash_meet_invest_ratio | 旧登记的无分组叶名身份；当前完整路径为 cash-flow.cash_meet_invest_ratio。此记录只退役 fin_indicators.<leaf> 根路径，不否定分组路径。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 偿债、营运与现金流无分组根路径退役（2026-11-14） |
| 同花顺-fuyao | `cash_operating_index` | cash-flow.cash_operating_index | 旧登记的无分组叶名身份；当前完整路径为 cash-flow.cash_operating_index。此记录只退役 fin_indicators.<leaf> 根路径，不否定分组路径。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 偿债、营运与现金流无分组根路径退役（2026-11-14） |
| 同花顺-fuyao | `cash_ratio` | solvency.cash_ratio | 旧登记的无分组叶名身份；当前完整路径为 solvency.cash_ratio。此记录只退役 fin_indicators.<leaf> 根路径，不否定分组路径。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 偿债、营运与现金流无分组根路径退役（2026-11-14） |
| 同花顺-fuyao | `catalog` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao endpoint-route tokens are not response fields |
| 同花顺-fuyao | `companies` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao documentation route tokens are not response fields |
| 同花顺-fuyao | `constituents` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao endpoint-route tokens are not response fields |
| 同花顺-fuyao | `count_captured` | market.limit_*_pool.count_captured | 项目对当前响应页 item 数组求长度得到的采集条数；不等于提供方分页总条数，也不保证等于完整结果集。 | — | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | 2026-11-27 Fuyao active capture field-path review |
| 同花顺-fuyao | `current_assets_turnover_ratio` | operation.current_assets_turnover_ratio | 旧登记的无分组叶名身份；当前完整路径为 operation.current_assets_turnover_ratio。此记录只退役 fin_indicators.<leaf> 根路径，不否定分组路径。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 偿债、营运与现金流无分组根路径退役（2026-11-14） |
| 同花顺-fuyao | `current_ratio` | solvency.current_ratio | 旧登记的无分组叶名身份；当前完整路径为 solvency.current_ratio。此记录只退役 fin_indicators.<leaf> 根路径，不否定分组路径。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 偿债、营运与现金流无分组根路径退役（2026-11-14） |
| 同花顺-fuyao | `date_ms` | date_ms | 项目按 probe_trading_day 生成的 Asia/Shanghai 零点毫秒 Unix 时间戳，作为涨停、跌停及炸板池接口的 date_ms 请求参数；该根字段不是 Fuyao 响应字段，也不能代替来源实际数据日。 | 毫秒 Unix 时间戳（Asia/Shanghai 00:00） | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | — |
| 同花顺-fuyao | `ded_weighted_roe` | profitability.index_deduct_weighted_avg_roe | 项目生成的 H1 摘要别名：将 profitability.index_deduct_weighted_avg_roe 原值复制到 market.h1_indicators.<code>.ded_weighted_roe；不是 Fuyao 上游键。完整源字段释义为扣非加权净资产收益率，单位 %。 | % | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | Fuyao H1 摘要路径来源审计（2026-11-20） |
| 同花顺-fuyao | `diagnostics` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao documentation route tokens are not response fields |
| 同花顺-fuyao | `diagnostics/detail` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao nested endpoint-route tokens are not response fields |
| 同花顺-fuyao | `dividends` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao documentation route tokens are not response fields |
| 同花顺-fuyao | `dragon_tiger` | market.dragon_tiger | 项目输出容器：采集器将官方龙虎榜响应 data 对象写入 market.dragon_tiger；上游记录位于 stock_items[] 和 hot_money_items[]。该裸路径不是独立业务字段。 | — | 采集器输出容器（不是字段路径） | collector_output_container | 2026-12-04 Fuyao dragon-tiger capture path audit |
| 同花顺-fuyao | `drawdowns` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao documentation route tokens are not response fields |
| 同花顺-fuyao | `dump` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao endpoint-route tokens are not response fields |
| 同花顺-fuyao | `earned_interest_multiple` | solvency.earned_interest_multiple | 旧登记的无分组叶名身份；当前完整路径为 solvency.earned_interest_multiple。此记录只退役 fin_indicators.<leaf> 根路径，不否定分组路径。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 偿债、营运与现金流无分组根路径退役（2026-11-14） |
| 同花顺-fuyao | `experience` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao documentation route tokens are not response fields |
| 同花顺-fuyao | `fin_report` | fin_report | 项目财务指标采集器记录成功返回非空指标所用的 report 请求期标签；它不是指标响应中的独立上游字段，也不单独证明指标实际所属报告期。 | — | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | 2026-11-15 Fuyao financial indicator containers and request-period label |
| 同花顺-fuyao | `financials` | stocks.<ticker>.financials | 采集器按股票归并 income_q、income_a、balance_q、cashflow_q 四个报表输出数组的对象容器；不是可独立解释或赋予单一单位的财务指标。叶路径语义按各自接口字段维护。 | — | 采集器输出容器（不是字段路径） | collector_output_container | 12.8.12c THS 官方金融数据 REST API（fuyao.aicubes.cn，2026-08-10 实测 7 接口 → V17.0.5 契约全量镜像 62 端点）🆕 |
| 同花顺-fuyao | `fixed_asset_invest_expansion_ratio` | growth.fixed_asset_invest_expansion_ratio | 旧登记将 ability/index_id 叶名误作 fin_indicators 根级路径；当前响应与解析器不输出该无分组根键，实际路径为 fin_indicators.growth.fixed_asset_invest_expansion_ratio。此记录只退役旧路径身份，不否定嵌套字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-14 Fuyao 固定资产投资扩张率完整路径与实证 |
| 同花顺-fuyao | `fund` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao REST route-component tokens are not response fields |
| 同花顺-fuyao | `fund/companies/detail` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-26 Fuyao endpoint-route tokens are not response fields |
| 同花顺-fuyao | `fund/holders/top` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-26 Fuyao endpoint-route tokens are not response fields |
| 同花顺-fuyao | `fund/managers/detail` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-26 Fuyao endpoint-route tokens are not response fields |
| 同花顺-fuyao | `fund/market/snapshot` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao endpoint-route tokens are not response fields |
| 同花顺-fuyao | `fund/performance/nav` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-26 Fuyao endpoint-route tokens are not response fields |
| 同花顺-fuyao | `fund/profile/detail` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-26 Fuyao endpoint-route tokens are not response fields |
| 同花顺-fuyao | `growth` | — | — | — | 采集器输出容器（不是字段路径） | collector_output_container | 2026-11-15 Fuyao financial indicator containers and request-period label |
| 同花顺-fuyao | `h1_indicators` | market.h1_indicators | 项目按股票代码组装的 H1 指标摘要对象容器；不是 Fuyao 响应中的单一业务字段。 | — | 采集器输出容器（不是字段路径） | collector_output_container | Fuyao H1 摘要路径来源审计（2026-11-20） |
| 同花顺-fuyao | `h1_indicators_ready` | market.h1_indicators_ready | 项目生成的 H1 可用性哨兵；取首只股票的当年中报指标请求是否返回，不是 Fuyao 原始字段，也不保证每只股票都完整返回。 | — | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | Fuyao H1 摘要路径来源审计（2026-11-20） |
| 同花顺-fuyao | `high_price` | snapshot.high_price | 旧无分组根路径身份；当前完整采集路径为 snapshot.high_price。官方接口将 high_price 列在 data.item[]，项目采集输出将 item 保存在 stocks.<代码>.snapshot。本记录只退役裸叶来源路径。 | 元 | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 行情快照裸根路径身份退役（2026-11-15） |
| 同花顺-fuyao | `historical` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao REST route-component tokens are not response fields |
| 同花顺-fuyao | `holders` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao documentation route tokens are not response fields |
| 同花顺-fuyao | `holders/detail` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao nested endpoint-route tokens are not response fields |
| 同花顺-fuyao | `index_deduct_weighted_avg_roe` | profitability.index_deduct_weighted_avg_roe | 旧登记的无分组叶名身份；当前完整路径为 profitability.index_deduct_weighted_avg_roe。此记录只退役 fin_indicators.<leaf> 根路径，不否定分组路径。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 财务指标无分组根路径退役（2026-11-14） |
| 同花顺-fuyao | `index_weighted_avg_roe` | profitability.index_weighted_avg_roe | 旧无分组根路径身份；当前完整字段路径为 profitability.index_weighted_avg_roe，裸叶不是当前解析响应的根级独立字段。 | % | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 财务比率裸根路径身份退役（2026-11-14） |
| 同花顺-fuyao | `inventory_turnover_ratio` | operation.inventory_turnover_ratio | 旧登记的无分组叶名身份；当前完整路径为 operation.inventory_turnover_ratio。此记录只退役 fin_indicators.<leaf> 根路径，不否定分组路径。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 偿债、营运与现金流无分组根路径退役（2026-11-14） |
| 同花顺-fuyao | `last_price` | snapshot.last_price | 旧无分组根路径身份；当前完整采集路径为 snapshot.last_price。官方接口将 last_price 列在 data.item[]，项目采集输出将 item 保存在 stocks.<代码>.snapshot。本记录只退役裸叶来源路径。 | 元 | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 行情快照裸根路径身份退役（2026-11-15） |
| 同花顺-fuyao | `list` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao endpoint-route tokens are not response fields |
| 同花顺-fuyao | `long_term_debt_equity_ratio` | operation.long_term_debt_equity_ratio | 旧登记的无分组叶名身份；当前完整路径为 operation.long_term_debt_equity_ratio。此记录只退役 fin_indicators.<leaf> 根路径，不否定分组路径。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 偿债、营运与现金流无分组根路径退役（2026-11-14） |
| 同花顺-fuyao | `low_price` | snapshot.low_price | 旧无分组根路径身份；当前完整采集路径为 snapshot.low_price。官方接口将 low_price 列在 data.item[]，项目采集输出将 item 保存在 stocks.<代码>.snapshot。本记录只退役裸叶来源路径。 | 元 | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 行情快照裸根路径身份退役（2026-11-15） |
| 同花顺-fuyao | `managers` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao REST route-component tokens are not response fields |
| 同花顺-fuyao | `market` | market | Fuyao 采集器保存市场级结果的顶层对象容器，包含基准、涨跌停池和异动等独立输出路径；不是单一市场业务指标。各子路径按对应采集单元维护。 | — | 采集器输出容器（不是字段路径） | collector_output_container | 12.8.12c THS 官方金融数据 REST API（fuyao.aicubes.cn，2026-08-10 实测 7 接口 → V17.0.5 契约全量镜像 62 端点）🆕 |
| 同花顺-fuyao | `meta` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao documentation route tokens are not response fields |
| 同花顺-fuyao | `meta/tickers/list` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao nested endpoint-route tokens are not response fields |
| 同花顺-fuyao | `meta/tickers/search` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao nested endpoint-route tokens are not response fields |
| 同花顺-fuyao | `nav` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao documentation route tokens are not response fields |
| 同花顺-fuyao | `net_profit_cash_content` | cash-flow.net_profit_cash_content | 旧登记的无分组叶名身份；当前完整路径为 cash-flow.net_profit_cash_content。此记录只退役 fin_indicators.<leaf> 根路径，不否定分组路径。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 偿债、营运与现金流无分组根路径退役（2026-11-14） |
| 同花顺-fuyao | `news` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao REST route-component tokens are not response fields |
| 同花顺-fuyao | `offerings` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao documentation route tokens are not response fields |
| 同花顺-fuyao | `offerings/list` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao nested endpoint-route tokens are not response fields |
| 同花顺-fuyao | `open_price` | snapshot.open_price | 旧无分组根路径身份；当前完整采集路径为 snapshot.open_price。官方接口将 open_price 列在 data.item[]，项目采集输出将 item 保存在 stocks.<代码>.snapshot。本记录只退役裸叶来源路径。 | 元 | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 行情快照裸根路径身份退役（2026-11-15） |
| 同花顺-fuyao | `operating_cash_flow_net_divide_income` | cash-flow.operating_cash_flow_net_divide_income | 旧登记的无分组叶名身份；当前完整路径为 cash-flow.operating_cash_flow_net_divide_income。此记录只退役 fin_indicators.<leaf> 根路径，不否定分组路径。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 偿债、营运与现金流无分组根路径退役（2026-11-14） |
| 同花顺-fuyao | `operation` | — | — | — | 采集器输出容器（不是字段路径） | collector_output_container | 2026-11-15 Fuyao financial indicator containers and request-period label |
| 同花顺-fuyao | `pb_mrq` | valuation.pb_mrq | 已退役的旧无分组来源路径；当前完整采集路径为 valuation.pb_mrq。本条只处置路径身份，不否定目标字段的语义或单位。 | 倍 | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 行情、估值与竞价裸路径复核（2026-11-15） |
| 同花顺-fuyao | `pcf_ttm` | valuation.pcf_ttm | 已退役的旧无分组来源路径；当前完整采集路径为 valuation.pcf_ttm。本条只处置路径身份，不否定目标字段的语义或单位。 | 倍 | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 行情、估值与竞价裸路径复核（2026-11-15） |
| 同花顺-fuyao | `pe_mrq` | valuation.pe_mrq | 旧无分组根路径身份；当前完整采集路径为 valuation.pe_mrq。接口响应把该叶字段放在 data.item[]，项目采集输出则将 item 保存在 stocks.<代码>.valuation。本记录只退役裸叶来源路径。 | 倍 | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 估值字段裸根路径身份退役（2026-11-15） |
| 同花顺-fuyao | `pe_ttm` | valuation.pe_ttm | 旧无分组根路径身份；当前完整采集路径为 valuation.pe_ttm。接口响应把该叶字段放在 data.item[]，项目采集输出则将 item 保存在 stocks.<代码>.valuation。本记录只退役裸叶来源路径。 | 倍 | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 估值字段裸根路径身份退役（2026-11-15） |
| 同花顺-fuyao | `performance` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao documentation route tokens are not response fields |
| 同花顺-fuyao | `prev_price` | snapshot.prev_price | 旧无分组根路径身份；当前完整采集路径为 snapshot.prev_price。官方接口将 prev_price 列在 data.item[]，项目采集输出将 item 保存在 stocks.<代码>.snapshot。本记录只退役裸叶来源路径。 | 元 | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 行情快照裸根路径身份退役（2026-11-15） |
| 同花顺-fuyao | `price_change` | snapshot.price_change | 已退役的旧无分组来源路径；当前完整采集路径为 snapshot.price_change。本条只处置路径身份，不否定目标字段的语义或单位。 | 元 | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 行情、估值与竞价裸路径复核（2026-11-15） |
| 同花顺-fuyao | `price_change_ratio_pct` | snapshot.price_change_ratio_pct | 已退役的旧无分组来源路径；当前完整采集路径为 snapshot.price_change_ratio_pct。本条只处置路径身份，不否定目标字段的语义或单位。 | % | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 行情、估值与竞价裸路径复核（2026-11-15） |
| 同花顺-fuyao | `prices` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao REST route-component tokens are not response fields |
| 同花顺-fuyao | `probe_trading_day` | probe_trading_day | 项目调用 last_completed_trading_day() 后生成的请求日期标签，并用于构造 date_ms；不是 Fuyao 响应字段，也不单独证明响应的实际数据日期。 | 日期（YYYY-MM-DD） | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | — |
| 同花顺-fuyao | `profile` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao documentation route tokens are not response fields |
| 同花顺-fuyao | `profitability` | — | — | — | 采集器输出容器（不是字段路径） | collector_output_container | 2026-11-15 Fuyao financial indicator containers and request-period label |
| 同花顺-fuyao | `ps_ttm` | valuation.ps_ttm | 已退役的旧无分组来源路径；当前完整采集路径为 valuation.ps_ttm。本条只处置路径身份，不否定目标字段的语义或单位。 | 倍 | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 行情、估值与竞价裸路径复核（2026-11-15） |
| 同花顺-fuyao | `quick_ratio` | solvency.quick_ratio | 旧登记的无分组叶名身份；当前完整路径为 solvency.quick_ratio。此记录只退役 fin_indicators.<leaf> 根路径，不否定分组路径。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 偿债、营运与现金流无分组根路径退役（2026-11-14） |
| 同花顺-fuyao | `receive_account_turnover_ratio` | operation.receive_account_turnover_ratio | 旧登记的无分组叶名身份；当前完整路径为 operation.receive_account_turnover_ratio。此记录只退役 fin_indicators.<leaf> 根路径，不否定分组路径。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 偿债、营运与现金流无分组根路径退役（2026-11-14） |
| 同花顺-fuyao | `returns` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao documentation route tokens are not response fields |
| 同花顺-fuyao | `revenue_ttm` | revenue_ttm | 项目回算的营业收入 TTM 近似兜底值：最近上一年度 Q4 累计 operating_income + 本期累计 operating_income − 上年同期累计 operating_income。不是 Fuyao 原始响应字段；与东财 Push2 f104 的营业总收入 TTM 口径不同，仅在统一输出缺少值时填入。 | 元 | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | 12.8.12c THS 官方金融数据 REST API（fuyao.aicubes.cn，2026-08-10 实测 7 接口 → V17.0.5 契约全量镜像 62 端点）🆕；12.8.12d THS 族替代 push 域能力矩阵（V17.0.7，2026-08-25 实测定案）🆕 |
| 同花顺-fuyao | `roa` | profitability.total_assets_net_ratio | 项目生成的 H1 摘要别名，将 profitability.total_assets_net_ratio 原值复制到 market.h1_indicators.<code>.roa，不是 Fuyao 上游键。完整源字段释义为总资产收益率，单位 %。 | % | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | Fuyao H1 摘要路径来源审计（2026-11-27） |
| 同花顺-fuyao | `sale_gross_margin` | profitability.sale_gross_margin | 旧无分组根路径身份；当前完整字段路径为 profitability.sale_gross_margin，裸叶不是当前解析响应的根级独立字段。 | % | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 财务比率裸根路径身份退役（2026-11-14） |
| 同花顺-fuyao | `sale_net_interest_ratio` | profitability.sale_net_interest_ratio | 旧无分组根路径身份；当前完整字段路径为 profitability.sale_net_interest_ratio，裸叶不是当前解析响应的根级独立字段。 | % | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 财务比率裸根路径身份退役（2026-11-14） |
| 同花顺-fuyao | `search` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao endpoint-route tokens are not response fields |
| 同花顺-fuyao | `snake_case` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao documentation route tokens are not response fields |
| 同花顺-fuyao | `solvency` | — | — | — | 采集器输出容器（不是字段路径） | collector_output_container | 2026-11-15 Fuyao financial indicator containers and request-period label |
| 同花顺-fuyao | `tickers` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao documentation route tokens are not response fields |
| 同花顺-fuyao | `total_assets_growth_ratio` | growth.total_assets_growth_ratio | 旧登记的无分组叶名身份；当前完整路径为 growth.total_assets_growth_ratio。此记录只退役 fin_indicators.<leaf> 根路径，不否定分组路径。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 财务指标无分组根路径退役（2026-11-14） |
| 同花顺-fuyao | `total_assets_net_ratio` | profitability.total_assets_net_ratio | 旧登记的无分组叶名身份；当前完整路径为 profitability.total_assets_net_ratio。此记录只退役 fin_indicators.<leaf> 根路径，不否定分组路径。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 财务指标无分组根路径退役（2026-11-14） |
| 同花顺-fuyao | `total_assets_turnover_ratio` | operation.total_assets_turnover_ratio | 旧登记的无分组叶名身份；当前完整路径为 operation.total_assets_turnover_ratio。此记录只退役 fin_indicators.<leaf> 根路径，不否定分组路径。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 偿债、营运与现金流无分组根路径退役（2026-11-14） |
| 同花顺-fuyao | `turnover` | snapshot.turnover | 已退役的旧无分组来源路径；当前完整采集路径为 snapshot.turnover。本条只处置路径身份，不否定目标字段的语义或单位。 | 元 | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 行情、估值与竞价裸路径复核（2026-11-15） |
| 同花顺-fuyao | `valuations` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-11-27 Fuyao endpoint-route tokens are not response fields |
| 同花顺-fuyao | `volume` | snapshot.volume | 已退役的旧无分组来源路径；当前完整采集路径为 snapshot.volume。本条只处置路径身份，不否定目标字段的语义或单位。 | 股 | 已退役路径身份（不进入默认破解） | retired_legacy_path | Fuyao 行情、估值与竞价裸路径复核（2026-11-15） |
| 同花顺-fuyao | `weighted_roe` | profitability.index_weighted_avg_roe | 项目生成的 H1 摘要别名：将 profitability.index_weighted_avg_roe 原值复制到 market.h1_indicators.<code>.weighted_roe；不是 Fuyao 上游键。完整源字段释义为加权平均净资产收益率，单位 %。 | % | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | Fuyao H1 摘要路径来源审计（2026-11-20） |
| 巨潮(cninfo) | `url` | announcement_id | 旧字段参考将公告 ID 误列为 url 的历史项目别名；当前解析器将同一官方 announcementId 输出到 announcement_id，附件相对路径另输出为 adjunct_url。此精确 url 路径已退出当前输出。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 巨潮公告输出路径身份退役（2026-11-24） |
| 市场源(market_sources) | `ACCUM_AMOUNT` | dragon_tiger_today[].ACCUM_AMOUNT | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].ACCUM_AMOUNT`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `BILLBOARD_BUY_AMT` | dragon_tiger_today[].BILLBOARD_BUY_AMT | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].BILLBOARD_BUY_AMT`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `BILLBOARD_DEAL_AMT` | dragon_tiger_today[].BILLBOARD_DEAL_AMT | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].BILLBOARD_DEAL_AMT`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `BILLBOARD_NET_AMT` | dragon_tiger_today[].BILLBOARD_NET_AMT | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].BILLBOARD_NET_AMT`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `BILLBOARD_SELL_AMT` | dragon_tiger_today[].BILLBOARD_SELL_AMT | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].BILLBOARD_SELL_AMT`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `BUY_RATIO` | dragon_tiger_today[].BUY_RATIO | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].BUY_RATIO`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `BUY_SEAT` | dragon_tiger_today[].BUY_SEAT | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].BUY_SEAT`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `BUY_SEAT_NEW` | dragon_tiger_today[].BUY_SEAT_NEW | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].BUY_SEAT_NEW`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `CHANGE_RATE` | dragon_tiger_today[].CHANGE_RATE | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].CHANGE_RATE`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `CHANGE_TYPE` | dragon_tiger_today[].CHANGE_TYPE | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].CHANGE_TYPE`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `CLOSE_PRICE` | dragon_tiger_today[].CLOSE_PRICE | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].CLOSE_PRICE`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `D10_CLOSE_ADJCHRATE` | dragon_tiger_today[].D10_CLOSE_ADJCHRATE | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].D10_CLOSE_ADJCHRATE`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `D1_CLOSE_ADJCHRATE` | dragon_tiger_today[].D1_CLOSE_ADJCHRATE | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].D1_CLOSE_ADJCHRATE`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `D20_CLOSE_ADJCHRATE` | dragon_tiger_today[].D20_CLOSE_ADJCHRATE | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].D20_CLOSE_ADJCHRATE`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `D2_CLOSE_ADJCHRATE` | dragon_tiger_today[].D2_CLOSE_ADJCHRATE | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].D2_CLOSE_ADJCHRATE`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `D30_CLOSE_ADJCHRATE` | dragon_tiger_today[].D30_CLOSE_ADJCHRATE | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].D30_CLOSE_ADJCHRATE`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `D5_CLOSE_ADJCHRATE` | dragon_tiger_today[].D5_CLOSE_ADJCHRATE | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].D5_CLOSE_ADJCHRATE`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `DEAL_AMOUNT_RATIO` | dragon_tiger_today[].DEAL_AMOUNT_RATIO | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].DEAL_AMOUNT_RATIO`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `DEAL_NET_RATIO` | dragon_tiger_today[].DEAL_NET_RATIO | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].DEAL_NET_RATIO`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `EXPLAIN` | dragon_tiger_today[].EXPLAIN | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].EXPLAIN`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `EXPLANATION` | dragon_tiger_today[].EXPLANATION | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].EXPLANATION`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `FREE_MARKET_CAP` | dragon_tiger_today[].FREE_MARKET_CAP | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].FREE_MARKET_CAP`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `MARKET` | dragon_tiger_today[].MARKET | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].MARKET`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `NET_BS_AMT` | dragon_tiger_today[].NET_BS_AMT | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].NET_BS_AMT`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `SECUCODE` | dragon_tiger_today[].SECUCODE | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].SECUCODE`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `SECURITY_CODE` | dragon_tiger_today[].SECURITY_CODE | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].SECURITY_CODE`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `SECURITY_INNER_CODE` | dragon_tiger_today[].SECURITY_INNER_CODE | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].SECURITY_INNER_CODE`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `SECURITY_NAME_ABBR` | dragon_tiger_today[].SECURITY_NAME_ABBR | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].SECURITY_NAME_ABBR`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `SECURITY_TYPE_CODE` | dragon_tiger_today[].SECURITY_TYPE_CODE | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].SECURITY_TYPE_CODE`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `SELL_RATIO` | dragon_tiger_today[].SELL_RATIO | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].SELL_RATIO`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `SELL_SEAT` | dragon_tiger_today[].SELL_SEAT | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].SELL_SEAT`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `SELL_SEAT_NEW` | dragon_tiger_today[].SELL_SEAT_NEW | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].SELL_SEAT_NEW`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `SUM_BUY_AMT` | dragon_tiger_today[].SUM_BUY_AMT | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].SUM_BUY_AMT`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `SUM_SELL_AMT` | dragon_tiger_today[].SUM_SELL_AMT | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].SUM_SELL_AMT`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `TRADE_DATE` | dragon_tiger_today[].TRADE_DATE | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].TRADE_DATE`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `TRADE_ID` | dragon_tiger_today[].TRADE_ID | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].TRADE_ID`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `TRADE_MARKET` | dragon_tiger_today[].TRADE_MARKET | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].TRADE_MARKET`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `TRADE_MARKET_CODE` | dragon_tiger_today[].TRADE_MARKET_CODE | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].TRADE_MARKET_CODE`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `TURNOVERRATE` | dragon_tiger_today[].TURNOVERRATE | 旧的未限定叶字段身份；当前实际响应路径为 `dragon_tiger_today[].TURNOVERRATE`。旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `amplitude` | — | 已退役的未限定 market_sources 聚合根路径身份；保留期内完整 raw 树没有此字段路径。FTShare、KPL 等来源的同名字段各自独立，本裁决不向它们建立别名或迁移语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-12 market_sources 未限定根路径身份裁决 |
| 市场源(market_sources) | `broken_ratio` | — | 历史未限定叶名，已拆分为两个不同端点的完整路径：kpl_broken_ratio.broken_ratio（RiseFallAnalysis，已定案为涨停破板率）和 kpl_up_down.broken_ratio（MoodNumCount.list.bl，仍待核）。该裸身份不代表任一条路径，已退出默认破解。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `color` | — | 历史未限定叶名 color 在保留期 13 个合格盘后 raw 中没有根路径实例；实际完整路径分别为 kpl_up_down.__raw_response__.list.color、plate_rotation_matrix.plates[].cells[].color、plate_rotation_top[].color。该身份无法唯一指向任一完整字段，已退役；三个完整路径独立管理。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-08 市场源 color 裸路径歧义审计 |
| 市场源(market_sources) | `continuous_rate` | — | 旧的未限定叶名身份，保留期路径审计发现它对应 CLS limit_up_board 下四条不同完整路径，无法唯一指向某一梯队字段，故退役该裸路径身份；不表示四条完整路径的数据被证伪。完整路径分别为：cls_market_emotion.limit_up_board.一板.continuous_rate；cls_market_emotion.limit_up_board.二板.continuous_rate；cls_market_emotion.limit_up_board.三板.continuous_rate；cls_market_emotion.limit_up_board.高度板.continuous_rate | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | CLS 连板率歧义裸路径退役审计（2026-12-05） |
| 市场源(market_sources) | `count` | — | 旧的未限定叶名 count 在保留期 raw 中对应 CLS limit_up_board 下四条不同完整路径，无法唯一归属，已退役；不表示四条完整路径的数据被证伪。拆分路径：cls_market_emotion.limit_up_board.一板.count；cls_market_emotion.limit_up_board.二板.count；cls_market_emotion.limit_up_board.三板.count；cls_market_emotion.limit_up_board.高度板.count | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-08 CLS 涨停梯队 count 路径定案与旧裸身份退役 |
| 市场源(market_sources) | `down_10` | cls_market_emotion_fall_8_10_pct_including_limit_count | 旧未限定叶路径，已退役；保留期完整响应树未发现裸路径，该叶名只出现在精确路径 cls_market_emotion.up_down_dis.down_10。当前字段身份为 市场源(market_sources)::cls_market_emotion.up_down_dis.down_10。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-05 CLS 涨跌幅分布完整路径审计 |
| 市场源(market_sources) | `down_2` | cls_market_emotion_fall_0_2_pct_count | 旧未限定叶路径，已退役；保留期完整响应树未发现裸路径，该叶名只出现在精确路径 cls_market_emotion.up_down_dis.down_2。当前字段身份为 市场源(market_sources)::cls_market_emotion.up_down_dis.down_2。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-05 CLS 涨跌幅分布完整路径审计 |
| 市场源(market_sources) | `down_4` | cls_market_emotion_fall_2_4_pct_count | 旧未限定叶路径，已退役；保留期完整响应树未发现裸路径，该叶名只出现在精确路径 cls_market_emotion.up_down_dis.down_4。当前字段身份为 市场源(market_sources)::cls_market_emotion.up_down_dis.down_4。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-05 CLS 涨跌幅分布完整路径审计 |
| 市场源(market_sources) | `down_6` | cls_market_emotion_fall_4_6_pct_count | 旧未限定叶路径，已退役；保留期完整响应树未发现裸路径，该叶名只出现在精确路径 cls_market_emotion.up_down_dis.down_6。当前字段身份为 市场源(market_sources)::cls_market_emotion.up_down_dis.down_6。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-05 CLS 涨跌幅分布完整路径审计 |
| 市场源(market_sources) | `down_8` | cls_market_emotion_fall_6_8_pct_count | 旧未限定叶路径，已退役；保留期完整响应树未发现裸路径，该叶名只出现在精确路径 cls_market_emotion.up_down_dis.down_8。当前字段身份为 市场源(market_sources)::cls_market_emotion.up_down_dis.down_8。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-05 CLS 涨跌幅分布完整路径审计 |
| 市场源(market_sources) | `down_num` | — | 未限定的 down_num 旧身份；保留期 raw 中不存在 market_sources 根级路径。实际字段仅出现在 CLS 子接口 cls_market_emotion.up_down_dis.down_num。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-05 CLS 涨跌停与停牌计数路径核验 |
| 市场源(market_sources) | `dragon_tiger_today` | dragon_tiger_today | 项目采集器保存 Eastmoney 龙虎榜响应记录的列表容器；业务键在其每条记录内，完整路径形式为 dragon_tiger_today[].FIELD。 | — | 采集器输出容器（不是字段路径） | collector_output_container | — |
| 市场源(market_sources) | `fall_dist` | — | 该旧的未限定 市场源(market_sources) 生产路径身份已退役。当前采集未在 raw_market_sources 中产生 `fall_dist` 路径；同名数据仅作为独立 KPH `market_emotion_kph` 研究候选保存在 `levistock_candidate_raw.json`，不属于该生产来源路径。本决定只否定此精确身份，不否定开盘红 KPH 的独立字段或既有定案；不转移释义，不创建别名或跨源映射。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-07 市场源 KPH 候选路径身份退役与 KPL 章节校正 |
| 市场源(market_sources) | `fall_num` | — | 未限定的 fall_num 旧身份；保留期 raw 没有根级路径。当前同名叶值分别位于 cls_market_emotion.up_down_dis.fall_num 和 kpl_up_down.fall_num，属于不同子接口；KPH 的开盘红定义保留在 开盘红(Levistock适配)::fall_num。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 12.10.3 开盘红市场情绪（market_emotion_kph，**含历史**）🆕；2026-12-03 复合市场源涨跌计数路径拆分 |
| 市场源(market_sources) | `flat` | — | 未限定的 flat 旧身份；其历史字典引用来自开盘红 KPH，但该路径应留在 开盘红(Levistock适配)::flat。保留期 market_sources raw 没有根级 flat；CLS 输出 flat_num 与本路径是否同义仍未确认。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 12.10.3 开盘红市场情绪（market_emotion_kph，**含历史**）🆕；2026-12-03 复合市场源涨跌计数路径拆分 |
| 市场源(market_sources) | `flat_num` | — | 未限定的 flat_num 旧身份；保留期 raw 实际路径为 cls_market_emotion.up_down_dis.flat_num。该完整路径另行登记并保持待核；根级旧身份不作为它的字段别名。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-03 复合市场源涨跌计数路径拆分 |
| 市场源(market_sources) | `kpl_error` | — | 旧版项目采集器在开盘啦市场源子接口调用抛出异常时，将本地捕获的异常转换为字符串并截取前 200 字符，写为聚合输出根层诊断；不是上游业务字段。 | — | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | 第 123 轮市场源项目诊断路径纠正 |
| 市场源(market_sources) | `max_seal` | — | 已退役的 market_sources 根级 max_seal 旧路径身份。保留期 32 份完整 raw_market_sources 对象树均未出现此键，生产采集不嵌入 KPL 涨停明细。同名字段登记在独立完整身份 开盘啦(kpl_limit_up_detail)::max_seal；本裁决不建立别名、不迁移语义，也不创建跨源映射。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-09 市场源旧 KPL 相关路径身份退役 |
| 市场源(market_sources) | `plate_rotation_top` | — | 项目采集输出容器：plate_rotation_top 是 collect_market_sources() 根据 plate_rotation_matrix.plates[].cells[0] 组装的列表投影，仅保留前 10 个板块的 rank/code/name/value/color，不是开盘啦上游独立字段。容器内路径仍按各自完整身份独立核验；本裁决不解释 value 等叶字段含义，也不改变来源或采集路由。 | — | 采集器输出容器（不是字段路径） | collector_output_container | docs/field_verification/adjudications/20261129_market_sources_plate_rotation_top_container.md |
| 市场源(market_sources) | `plate_rotation_top[].color` | plate_rotation_matrix.plates[].cells[].color | 项目派生的板块 Top10 投影颜色：采集器逐行复制plate_rotation_matrix.plates[].cells[0].color；不是独立上游字段。 | — | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | docs/field_verification/adjudications/20261208_market_sources_color_paths.md |
| 市场源(market_sources) | `plate_rotation_top[].value` | plate_rotation_matrix.plates[].cells[].value | 项目派生的板块 Top10 投影值：采集器从 plate_rotation_matrix.plates[rank].cells[0].value 复制；不是独立上游字段。此路径只说明投影血缘，不定义矩阵 value 的业务含义、单位或算法。 | — | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | docs/field_verification/adjudications/20261129_market_sources_plate_rotation_top_value_provenance.md；docs/field_verification/research/20261129_unknown_field_rotation_round48.md |
| 市场源(market_sources) | `plates` | — | 项目适配器从响应 HTML 解析并组装的板块行列表容器，精确路径为 plate_rotation_matrix.plates；不是独立业务指标。保留期 13 个合格盘后样本均为数组。此结论仅限市场源(market_sources)::plates，不影响其他来源同名路径或容器内子字段。 | — | 采集器输出容器（不是字段路径） | collector_output_container | docs/field_verification/adjudications/20261208_market_sources_container_paths.md |
| 市场源(market_sources) | `reason` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-12-11 market_sources 非字段路径裁决 |
| 市场源(market_sources) | `rise_dist` | — | 该旧的未限定 市场源(market_sources) 生产路径身份已退役。当前采集未在 raw_market_sources 中产生 `rise_dist` 路径；同名数据仅作为独立 KPH `market_emotion_kph` 研究候选保存在 `levistock_candidate_raw.json`，不属于该生产来源路径。本决定只否定此精确身份，不否定开盘红 KPH 的独立字段或既有定案；不转移释义，不创建别名或跨源映射。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-07 市场源 KPH 候选路径身份退役与 KPL 章节校正 |
| 市场源(market_sources) | `rise_num` | — | 未限定的 rise_num 旧身份；保留期 raw 没有根级路径。当前同名叶值分别位于 cls_market_emotion.up_down_dis.rise_num 和 kpl_up_down.rise_num，属于不同子接口；KPH 的开盘红定义保留在 开盘红(Levistock适配)::rise_num。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 12.10.3 开盘红市场情绪（market_emotion_kph，**含历史**）🆕；2026-12-03 复合市场源涨跌计数路径拆分 |
| 市场源(market_sources) | `s_zrcs` | — | 该旧的未限定 市场源(market_sources) 生产路径身份已退役。当前采集未在 raw_market_sources 中产生 `s_zrcs` 路径；同名数据仅作为独立 KPH `market_emotion_kph` 研究候选保存在 `levistock_candidate_raw.json`，不属于该生产来源路径。本决定只否定此精确身份，不否定开盘红 KPH 的独立字段或既有定案；不转移释义，不创建别名或跨源映射。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-07 市场源 KPH 候选路径身份退役与 KPL 章节校正 |
| 市场源(market_sources) | `seal_amount` | — | 已退役的 market_sources 根级 seal_amount 旧路径身份。保留期 32 份完整 raw_market_sources 对象树均未出现此键，生产采集不嵌入 KPL 涨停明细。同名字段登记在独立完整身份 开盘啦(kpl_limit_up_detail)::seal_amount；本裁决不建立别名、不迁移语义，也不创建跨源映射。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-09 市场源旧 KPL 相关路径身份退役 |
| 市场源(market_sources) | `sector` | — | 已退役的未限定 market_sources 聚合根路径身份；保留期内完整 raw 树没有此字段路径。东财 Push2EX 等来源的同名字段各自独立，本裁决不向它们建立别名或迁移语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-12 market_sources 未限定根路径身份裁决 |
| 市场源(market_sources) | `sector_code` | sector_code | 已退役的旧 market_sources 聚合采集身份。旧采集器中的 KPL DailyLimitPerformance 明细已由 开盘啦(kpl_limit_up_detail)::sector_code 承接；原始 row[19] 同时记录为 raw_columns.col_19。此旧路径状态不表示当前 KPL 字段被证伪。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-11 KPL 旧聚合路径退役 |
| 市场源(market_sources) | `sign` | — | 该旧的未限定 market_sources 生产路径身份已退役。当前 raw_market_sources 中不存在 `sign` 键；同名数据仅出现在独立 KPH `market_emotion_kph` 候选 payload，不属于该生产来源路径。本决定只否定此精确身份，不否定开盘红 KPH 的独立字段或既有定案；不转移释义，不创建别名或跨源映射。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-07 市场源 KPH sign 候选路径身份退役 |
| 市场源(market_sources) | `sjdt` | — | 该旧的未限定 市场源(market_sources) 生产路径身份已退役。当前采集未在 raw_market_sources 中产生 `sjdt` 路径；同名数据仅作为独立 KPH `market_emotion_kph` 研究候选保存在 `levistock_candidate_raw.json`，不属于该生产来源路径。本决定只否定此精确身份，不否定开盘红 KPH 的独立字段或既有定案；不转移释义，不创建别名或跨源映射。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-07 市场源 KPH 候选路径身份退役与 KPL 章节校正 |
| 市场源(market_sources) | `sjzt` | — | 该旧的未限定 市场源(market_sources) 生产路径身份已退役。当前采集未在 raw_market_sources 中产生 `sjzt` 路径；同名数据仅作为独立 KPH `market_emotion_kph` 研究候选保存在 `levistock_candidate_raw.json`，不属于该生产来源路径。本决定只否定此精确身份，不否定开盘红 KPH 的独立字段或既有定案；不转移释义，不创建别名或跨源映射。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-07 市场源 KPH 候选路径身份退役与 KPL 章节校正 |
| 市场源(market_sources) | `source` | plate_rotation_matrix.source | 项目适配器生成的来源模式标签。get_plate_rotation_matrix(source=...) 将参数 source 原样写入 plate_rotation_matrix.source，并将同一值作为 HTTP 参数 from 发送；不是上游独立字段。保留期 13 个合格盘后样本均为 kaipan。此结论仅限市场源(market_sources)::source，不影响其他来源同名路径。 | — | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | docs/field_verification/adjudications/20261208_market_sources_container_paths.md |
| 市场源(market_sources) | `status` | — | 已退役的未限定旧路径身份。它不能唯一表示字段：实际响应路径是 cls_market_emotion.up_down_dis.status；项目元数据路径是 __source_meta__.levistock_daily_candidate.status（不是上游字段）。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-11 market_sources::status 裸路径身份退役与完整路径补录 |
| 市场源(market_sources) | `stdt` | — | 该旧的未限定 市场源(market_sources) 生产路径身份已退役。当前采集未在 raw_market_sources 中产生 `stdt` 路径；同名数据仅作为独立 KPH `market_emotion_kph` 研究候选保存在 `levistock_candidate_raw.json`，不属于该生产来源路径。本决定只否定此精确身份，不否定开盘红 KPH 的独立字段或既有定案；不转移释义，不创建别名或跨源映射。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-07 市场源 KPH 候选路径身份退役与 KPL 章节校正 |
| 市场源(market_sources) | `stock_changes_8201` | — | 项目采集输出容器：stock_changes_8201 是 stock_common.get_stock_changes('8201') 返回的记录列表。采集完整性审计将其子项登记为 stock_changes_8201.[].<field>；容器根本身不是上游业务字段。各子字段仍按自身来源路径独立管理。本裁决不解释子字段语义，不推断来源实际数据日，也不改变来源路由或采集行为。 | — | 采集器输出容器（不是字段路径） | collector_output_container | docs/field_verification/adjudications/20261208_market_sources_stock_changes_8201_container.md |
| 市场源(market_sources) | `stzt` | — | 该旧的未限定 市场源(market_sources) 生产路径身份已退役。当前采集未在 raw_market_sources 中产生 `stzt` 路径；同名数据仅作为独立 KPH `market_emotion_kph` 研究候选保存在 `levistock_candidate_raw.json`，不属于该生产来源路径。本决定只否定此精确身份，不否定开盘红 KPH 的独立字段或既有定案；不转移释义，不创建别名或跨源映射。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-07 市场源 KPH 候选路径身份退役与 KPL 章节校正 |
| 市场源(market_sources) | `suspend_num` | — | 未限定的 suspend_num 旧身份；保留期 raw 中不存在 market_sources 根级路径。实际字段仅出现在 CLS 子接口 cls_market_emotion.up_down_dis.suspend_num。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-05 CLS 涨跌停与停牌计数路径核验 |
| 市场源(market_sources) | `szln` | — | 该旧的未限定 市场源(market_sources) 生产路径身份已退役。当前采集未在 raw_market_sources 中产生 `szln` 路径；同名数据仅作为独立 KPH `market_emotion_kph` 研究候选保存在 `levistock_candidate_raw.json`，不属于该生产来源路径。本决定只否定此精确身份，不否定开盘红 KPH 的独立字段或既有定案；不转移释义，不创建别名或跨源映射。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-07 市场源 KPH 候选路径身份退役与 KPL 章节校正 |
| 市场源(market_sources) | `trade_date` | project_derived_request_trade_date | 项目请求日期输出，由 _last_completed_trading_day() 生成并写入 raw 根级 trade_date；它不是 Eastmoney 响应字段，也不能代替行级 TRADE_DATE。 | — | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | — |
| 市场源(market_sources) | `ttag` | — | 历史未限定叶名，已拆分为三个不同端点的响应封套完整路径：kpl_sentiment.__raw_response__.ttag（ChangeStatistics）、kpl_up_down.__raw_response__.ttag（MoodNumCount）和 kpl_broken_ratio.__raw_response__.ttag（RiseFallAnalysis）。旧裸身份无法唯一指向其中一条路径，仅作退役记录；不定义业务或协议语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 市场源(market_sources) | `turnover_real` | — | 已退役的 market_sources 根级 turnover_real 旧路径身份。保留期 32 份完整 raw_market_sources 对象树均未出现此键，生产采集不嵌入 KPL 涨停明细。同名字段登记在独立完整身份 开盘啦(kpl_limit_up_detail)::turnover_real；本裁决不建立别名、不迁移语义，也不创建跨源映射。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-09 市场源旧 KPL 相关路径身份退役 |
| 市场源(market_sources) | `up_10` | cls_market_emotion_rise_8_10_pct_including_limit_count | 旧未限定叶路径，已退役；保留期完整响应树未发现裸路径，该叶名只出现在精确路径 cls_market_emotion.up_down_dis.up_10。当前字段身份为 市场源(market_sources)::cls_market_emotion.up_down_dis.up_10。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-05 CLS 涨跌幅分布完整路径审计 |
| 市场源(market_sources) | `up_2` | cls_market_emotion_rise_0_2_pct_count | 旧未限定叶路径，已退役；保留期完整响应树未发现裸路径，该叶名只出现在精确路径 cls_market_emotion.up_down_dis.up_2。当前字段身份为 市场源(market_sources)::cls_market_emotion.up_down_dis.up_2。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-05 CLS 涨跌幅分布完整路径审计 |
| 市场源(market_sources) | `up_4` | cls_market_emotion_rise_2_4_pct_count | 旧未限定叶路径，已退役；保留期完整响应树未发现裸路径，该叶名只出现在精确路径 cls_market_emotion.up_down_dis.up_4。当前字段身份为 市场源(market_sources)::cls_market_emotion.up_down_dis.up_4。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-05 CLS 涨跌幅分布完整路径审计 |
| 市场源(market_sources) | `up_6` | cls_market_emotion_rise_4_6_pct_count | 旧未限定叶路径，已退役；保留期完整响应树未发现裸路径，该叶名只出现在精确路径 cls_market_emotion.up_down_dis.up_6。当前字段身份为 市场源(market_sources)::cls_market_emotion.up_down_dis.up_6。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-05 CLS 涨跌幅分布完整路径审计 |
| 市场源(market_sources) | `up_8` | cls_market_emotion_rise_6_8_pct_count | 旧未限定叶路径，已退役；保留期完整响应树未发现裸路径，该叶名只出现在精确路径 cls_market_emotion.up_down_dis.up_8。当前字段身份为 市场源(market_sources)::cls_market_emotion.up_down_dis.up_8。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-05 CLS 涨跌幅分布完整路径审计 |
| 市场源(market_sources) | `up_down_dis` | cls_market_emotion.up_down_dis | 旧的未限定容器路径身份；当前唯一完整 raw 路径为 `cls_market_emotion.up_down_dis`。该路径是 CLS 响应的嵌套对象，不是独立标量字段；对象内子字段按完整路径单独登记。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 12.10.2 财联社市场情绪（market_emotion_cls）🆕 |
| 市场源(market_sources) | `up_num` | — | 未限定的 up_num 旧身份；保留期 raw 中不存在 market_sources 根级路径。实际字段仅出现在 CLS 子接口 cls_market_emotion.up_down_dis.up_num。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-05 CLS 涨跌停与停牌计数路径核验 |
| 市场源(market_sources) | `value` | — | 历史未限定叶字段身份；保留期 raw 样本显示该叶名出现在 plate_rotation_matrix.plates[].cells[].value 与 plate_rotation_top[].value。此旧身份不承担字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | docs/field_verification/adjudications/20261129_market_sources_value_path_identity.md |
| 市场源(market_sources) | `zt_time` | — | 已退役的 market_sources 根级 `zt_time` 旧路径身份。保留期 31 份完整 raw_market_sources 对象树均未出现此键，当前 market_sources 采集目录也不输出该路径。同名涨停时间字段登记在独立完整身份 `开盘啦(kpl_limit_up_detail)::zt_time`；本裁决不建立别名、不迁移语义，也不创建跨源映射。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-08 市场源 zt_time 旧路径身份退役 |
| 开盘啦(kpl) | `DTJS` | 市场源(market_sources)::DTJS | 已退役的未限定历史来源身份：开盘啦(kpl) 运行时只映射到复合 market_sources，保留期完整响应将该键唯一定位到 市场源(market_sources)::DTJS；当前精确记录已在 市场源(market_sources)::DTJS 管理，规范语义为 kpl_rise_fall_limit_down_stock_count。该旧标签不是独立采集路径，不新增 mappings，也不改变目标精确记录。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-10 KPL 旧字段身份与复合采集路径收敛 |
| 开盘啦(kpl) | `SZJS` | 市场源(market_sources)::SZJS | 已退役的未限定历史来源身份：开盘啦(kpl) 运行时只映射到复合 market_sources，保留期完整响应将该键唯一定位到 市场源(market_sources)::SZJS；当前精确记录已在 市场源(market_sources)::SZJS 管理，规范语义为 kpl_market_rise_stock_count。该旧标签不是独立采集路径，不新增 mappings，也不改变目标精确记录。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-10 KPL 旧字段身份与复合采集路径收敛 |
| 开盘啦(kpl) | `XDJS` | 市场源(market_sources)::XDJS | 已退役的未限定历史来源身份：开盘啦(kpl) 运行时只映射到复合 market_sources，保留期完整响应将该键唯一定位到 市场源(market_sources)::XDJS；当前精确记录已在 市场源(market_sources)::XDJS 管理，规范语义为 kpl_market_fall_stock_count。该旧标签不是独立采集路径，不新增 mappings，也不改变目标精确记录。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-10 KPL 旧字段身份与复合采集路径收敛 |
| 开盘啦(kpl) | `amplitude` | — | 已退役的未限定历史来源身份：旧标签映射到复合容器 market_sources，不能唯一指向接口。振幅同名精确身份包括开盘啦(kpl_limit_up_detail)::amplitude 和研究路径 开盘啦(kpl_w8)::amplitude；均不得据此映射到本旧身份。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-11-18 KPL DailyLimitPerformance amplitude 来源内实证裁决；2026-11-18 KPL 来源身份归属更正；2026-12-09 KPL amplitude 历史裸路径身份退役 |
| 开盘啦(kpl) | `bl` | 市场源(market_sources)::bl | 已退役的未限定历史来源身份：开盘啦(kpl) 运行时只映射到复合 market_sources，保留期完整响应将该键唯一定位到 市场源(market_sources)::bl；当前精确记录已在 市场源(market_sources)::bl 管理，规范语义为 kpl_market_total_turnover_change_pct。该旧标签不是独立采集路径，不新增 mappings，也不改变目标精确记录。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-10 KPL 旧字段身份与复合采集路径收敛 |
| 开盘啦(kpl) | `circulation_value` | 市场源(market_sources)::circulation_value | 已退役的未限定历史来源身份：开盘啦(kpl) 运行时只映射到复合 market_sources，保留期完整响应将该键唯一定位到 市场源(market_sources)::circulation_value；当前精确记录已在 市场源(market_sources)::circulation_value 管理，规范语义为 kpl_sector_circulation_value。该旧标签不是独立采集路径，不新增 mappings，也不改变目标精确记录。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-10 KPL 旧字段身份与复合采集路径收敛 |
| 开盘啦(kpl) | `code` | — | 已退役的歧义历史身份：开盘啦(kpl) 是映射到 market_sources 的聚合标签；其 code 叶值分散在五条完整响应路径，并含 KPH 路径。当前 DailyLimitPerformance 与 W8 身份均独立，不是该旧路径的唯一承接项。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-10 KPL 历史歧义路径身份退役 |
| 开盘啦(kpl) | `color` | — | 已退役的歧义历史身份：保留期成功归档中 color 出现在 KPL 涨跌统计、板块轮动矩阵和由矩阵生成的 Top 投影三条完整路径；不选择单一接口或字段语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-10 KPL 未限定旧字段身份路径审计 |
| 开盘啦(kpl) | `errcode` | — | 已退役的歧义历史身份：裸 errcode 出现在 kpl_up_down、kpl_sentiment、kpl_broken_ratio 三个 KPL 响应封套；具体端点身份未限定，既有市场源精确路径裁决保持不变。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-10 KPL 未限定旧字段身份路径审计 |
| 开盘啦(kpl) | `info` | — | 已退役的歧义历史身份：裸 info 出现在 kpl_sentiment 与 kpl_broken_ratio 两个不同 KPL 响应封套；无法由旧身份确定载荷路径。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-10 KPL 未限定旧字段身份路径审计 |
| 开盘啦(kpl) | `list` | — | 已退役的历史容器身份：MoodNumCount 响应中的 list 是 kpl_up_down.__raw_response__.list 对象，不是独立标量指标；子键逐项登记并保持各自状态。该旧身份不创建别名或字段映射。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-10 KPL 旧字段身份与复合采集路径收敛 |
| 开盘啦(kpl) | `q_zrcs` | 市场源(market_sources)::q_zrcs | 已退役的未限定历史来源身份：开盘啦(kpl) 运行时只映射到复合 market_sources，保留期完整响应将该键唯一定位到 市场源(market_sources)::q_zrcs；当前精确记录已在 市场源(market_sources)::q_zrcs 管理，规范语义为 kpl_previous_session_market_total_turnover_amount。该旧标签不是独立采集路径，不新增 mappings，也不改变目标精确记录。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-10 KPL 旧字段身份与复合采集路径收敛 |
| 开盘啦(kpl) | `qscln` | 市场源(market_sources)::qscln | 已退役的未限定历史来源身份：开盘啦(kpl) 运行时只映射到复合 market_sources，保留期完整响应将该键唯一定位到 市场源(market_sources)::qscln；当前精确记录已在 市场源(market_sources)::qscln 管理，规范语义为 kpl_market_total_turnover_amount。该旧标签不是独立采集路径，不新增 mappings，也不改变目标精确记录。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-10 KPL 旧字段身份与复合采集路径收敛 |
| 开盘啦(kpl) | `status` | — | 已退役的歧义历史身份：成功归档中的 status 分别是项目生成的 KPH 探测元数据和 CLS 响应字段；没有唯一 KPL 业务路径。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-10 KPL 未限定旧字段身份路径审计 |
| 开盘啦(kpl) | `time` | — | 已退役的错误 KPL 来源身份：time 仅定位到 market_sources.stock_changes_8201[].time；采集代码直接请求 Eastmoney Push2EX getAllStockChanges 并把 tm 归一为 time。它不是 KPL 字段；不创建跨来源映射。项目生成的 date 仍非来源日期证据。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-10 KPL 旧字段身份与复合采集路径收敛 |
| 开盘啦(kpl) | `turnover` | — | 已退役的歧义历史身份：完整路径审计仅在独立 raw_kph.json 的 KPH 个股记录中观察到 turnover；KPL 与 market_sources 成功归档没有该字段，不将 KPH 同名值映射给 KPL。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-10 KPL 未限定旧字段身份路径审计 |
| 开盘啦(kpl) | `value` | — | 已退役的歧义历史身份：裸 value 出现在板块轮动矩阵单元和采集器从矩阵生成的 Top 投影；旧身份无法唯一指向具体路径。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-10 KPL 未限定旧字段身份路径审计 |
| 开盘啦(kpl) | `vol_ratio` | — | 已退役的歧义历史身份：开盘啦(kpl) 是映射到 market_sources 的聚合标签；vol_ratio 可能对应已单独定案的精选板块路径，也可能被误用于独立的 W8 个股路径。两者范围不同；不选择任何承接路径，也不否定其各自语义。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-10 KPL 历史歧义路径身份退役 |
| 开盘红(Levistock适配) | `net_inflow` | — | 已退役的歧义裸路径；KPH HisLimitResumption 的 net_inflow 与 market_cap 分别位于 GetPlateInfo_w38.HisLimitResumption.list[].StockList[][12] 和 [][15]。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 12.10.4 开盘红复盘（get_zttt 涨停天梯 / get_pmsl 盘面梳理 / get_his_limit_resumption 历史涨停复盘）🆕 |
| 开盘红(Levistock适配) | `open_time` | — | 已退役的歧义裸路径；不能区分 KPH HisLimitResumption 的 GetPlateInfo_w38.HisLimitResumption.list[].StockList[][6] 与 [][7]。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 12.10.4 开盘红复盘（get_zttt 涨停天梯 / get_pmsl 盘面梳理 / get_his_limit_resumption 历史涨停复盘）🆕 |
| 开盘红(Levistock适配) | `reason` | — | 已退役的歧义裸路径；KPH GetPlateInfo_w38/HisLimitResumption 的涨停原因拆分为 GetPlateInfo_w38.HisLimitResumption.list[].StockList[][16]（reason_short）和 GetPlateInfo_w38.HisLimitResumption.list[].StockList[][17]（reason_detail）。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 12.10.4 开盘红复盘（get_zttt 涨停天梯 / get_pmsl 盘面梳理 / get_his_limit_resumption 历史涨停复盘）🆕 |
| 开盘红(Levistock适配) | `seal_amount` | — | 已退役的歧义裸路径；KPH HisLimitResumption 的封单候选精确路径为 GetPlateInfo_w38.HisLimitResumption.list[].StockList[][8]；其他 KPH 路线的 seal_money 不转移到该路径。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 12.10.4 开盘红复盘（get_zttt 涨停天梯 / get_pmsl 盘面梳理 / get_his_limit_resumption 历史涨停复盘）🆕 |
| 开盘红(Levistock适配) | `seal_money` | — | 已退役的歧义裸路径；KPH HisLimitResumption 20 槽位行中没有独立的 seal_money 对象字段；不能把其他 KPH 路线的 seal_money 值归给该旧身份。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 12.10.4 开盘红复盘（get_zttt 涨停天梯 / get_pmsl 盘面梳理 / get_his_limit_resumption 历史涨停复盘）🆕 |
| 开盘红(Levistock适配) | `turnover` | — | 已退役的歧义裸路径；KPH HisLimitResumption 的 turnover 与 turnover_rate 分别位于 GetPlateInfo_w38.HisLimitResumption.list[].StockList[][13] 和 [][14]。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 12.10.4 开盘红复盘（get_zttt 涨停天梯 / get_pmsl 盘面梳理 / get_his_limit_resumption 历史涨停复盘）🆕 |
| 新浪(hq.sinajs) | `[58]` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-12-11 新浪 hq.sinajs.cn 槽位范围纠正（第 156 轮） |
| 新浪(hq.sinajs) | `[59]` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-12-11 新浪 hq.sinajs.cn 槽位范围纠正（第 156 轮） |
| 新浪(扩展API) | `close` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-12-05 Sina 扩展 API close/date 非字段路径审计 |
| 新浪(扩展API) | `date` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-12-05 Sina 扩展 API close/date 非字段路径审计 |
| 新浪(扩展API) | `net_amount` | — | — | — | 非字段标记或清单（不是字段路径） | not_field_schema_token | 2026-12-05 Sina 扩展 API net_amount 非字段路径审计 |
| 新浪(扩展API) | `report_type` | report_type | 项目采集器回显的请求类别，不是新浪原始报表字段：适配器把请求参数 report_type 写入返回包装对象，提供方报表数据位于 report_list。fzb 表示资产负债表请求，lrb 表示利润表请求，llb 表示现金流量表请求。 | — | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | 12.8.14 新浪（行情/三表/期权/资金流备胎）✅/⏸️ |
| 沪深交易所 | `sse_raw` | — | 项目在 raw_exchange.sse_raw 写入的文本包装值：将上交所 showTradePublicFile.do 响应 fileContents 列表用换行符拼接；不是上游响应中的独立键。保留期内唯一成功样本为空字符串，非空正文的内容语义未核。 | — | 项目派生采集值（不是上游原始字段） | project_derived_capture_output | 2026-12-11 SSE fileContents 项目输出路径身份审查 |
| 财联社(cls) | `catalyst` | market_wind_cls[].catalyst | 已退役的未限定旧身份；当前唯一对应路径为 market_wind_cls[].catalyst。释义应以完整路径的新登记为准。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-11 CLS板块接口路径拆分第154轮 |
| 财联社(cls) | `code` | telegraph.[*].stock_list.[*].code | 保留期财联社电报中，该裸身份不在根级输出；实际完整路径为 telegraph.[*].stock_list.[*].code。只退役旧身份；按各自精确路径使用证据。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 财联社(cls) | `cur_heat` | get_sector_heat[].cur_heat | 已退役的未限定旧身份；当前唯一对应路径为 get_sector_heat[].cur_heat。释义应以完整路径的新登记为准。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-11 CLS板块接口路径拆分第154轮 |
| 财联社(cls) | `id` | telegraph.[*].subjects.[*].id | 保留期财联社电报中，该裸身份不在根级输出；实际完整路径为 telegraph.[*].subjects.[*].id。只退役旧身份；按各自精确路径使用证据。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 财联社(cls) | `is_new` | get_sector_heat[].is_new | 已退役的未限定旧身份；当前唯一对应路径为 get_sector_heat[].is_new。释义应以完整路径的新登记为准。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-11 CLS板块接口路径拆分第154轮 |
| 财联社(cls) | `name` | — | 保留期财联社电报中，该裸身份不在根级输出；实际完整路径为 telegraph.[*].subjects.[*].name、telegraph.[*].stock_list.[*].name。只退役旧身份；按各自精确路径使用证据。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | — |
| 财联社(cls) | `plate_code` | — | 已退役的未限定歧义身份；不得把同名字段视作同一字段。当前拆分路径：market_wind_cls[].plate_code；get_sector_heat[].plate_code；get_sector_rotation[].plates[].plate_code。释义分别以完整路径登记为准。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-11 CLS板块接口路径拆分第154轮 |
| 财联社(cls) | `plate_name` | — | 已退役的未限定歧义身份；不得把同名字段视作同一字段。当前拆分路径：market_wind_cls[].plate_name；get_sector_heat[].plate_name；get_sector_rotation[].plates[].plate_name。释义分别以完整路径登记为准。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-11 CLS板块接口路径拆分第154轮 |
| 财联社(cls) | `plates` | get_sector_rotation[].plates | 已退役的未限定旧身份；当前唯一对应路径为 get_sector_rotation[].plates。释义应以完整路径的新登记为准。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-11 CLS板块接口路径拆分第154轮 |
| 财联社(cls) | `rank` | get_sector_heat[].rank | 已退役的未限定旧身份；当前唯一对应路径为 get_sector_heat[].rank。释义应以完整路径的新登记为准。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-11 CLS板块接口路径拆分第154轮 |
| 财联社(cls) | `rank_change` | get_sector_heat[].rank_change | 已退役的未限定旧身份；当前唯一对应路径为 get_sector_heat[].rank_change。释义应以完整路径的新登记为准。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-11 CLS板块接口路径拆分第154轮 |
| 财联社(cls) | `trade_date` | get_sector_rotation[].trade_date | 已退役的未限定旧身份；当前唯一对应路径为 get_sector_rotation[].trade_date。释义应以完整路径的新登记为准。 | — | 已退役路径身份（不进入默认破解） | retired_legacy_path | 2026-12-11 CLS板块接口路径拆分第154轮 |

## 已退出来源字段（仅历史证据，不进入默认破解）

| 来源 | 路径数 | verified | unverified | candidate | conflict | disproved |
|:--|--:|--:|--:|--:|--:|--:|
| FTShare | 15 | 6 | 9 | 0 | 0 | 0 |
| Levistock历史未归属 | 129 | 18 | 111 | 0 | 0 | 0 |
