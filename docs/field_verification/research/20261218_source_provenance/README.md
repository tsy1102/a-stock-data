# 历史来源归属核查

本次以 2026-12-18 核查开始时的 214 条未验证身份为范围，其中 Levistock 111 条、KPL 103 条。`paths.csv` 枚举保留期内归档的同名键及其完整路径、阶段和出现次数；`manifest.json` 记录所读 raw 和 meta 的哈希。`document_candidates.csv` 列出历史文档中的候选接口及行号。三者均为本轮固定快照，后续注册表变化会改变重新生成的目标集合。

扫描只接受目录日与 `meta.data_date` 一致的归档；常规来源要求 `status=ok`，Levistock 探针要求 `status=observed`。这不是日频碰撞资格审查，`unknown` 阶段、无来源日期及探针日期均不得据此作为行情定案证据。`paths.csv` 的出现次数是键次数，日期数是归档目录数。探针只扫描响应 payload，排除请求元数据。历史文件仅在本机存在时可重跑。

文档候选来自历史字典 §12.17、§12.17.1、§12.21.1、Levistock 历史方法表及 FTShare 镜像。历史表的接口标签、第三方客户端归一化字段和官方原始键并不等价。共用名称可出现在多个提供方及接口；即使只找到一个候选，也需原始响应或固定版本源码确认。FTShare 镜像不能证明底层源。选用 `scripts/audit_historical_source_paths.py --output <目录>` 可重新生成清单。

## 已确认的历史身份

| 旧身份 | 实际角色 | 依据 |
| --- | --- | --- |
| `sector_ranking_kph` | 开盘红客户端方法，`RealRankingInfo / ZhiShuRanking` | [固定版本源码](https://github.com/fleetinglife/levistock/blob/808d8187a6dd2a781dc51efeb1581f35d68e66c7/levistock/sector/sector_ranking_kph.py)及项目探针路由 |
| `sector_stocks_his_kph` | 开盘红客户端方法，`ZhiShuStockList_W8 / ZhiShuRanking` | [固定版本源码](https://github.com/fleetinglife/levistock/blob/808d8187a6dd2a781dc51efeb1581f35d68e66c7/levistock/sector/sector_stocks_his_kph.py) |
| `market_index_all_em` | 东财客户端方法，`push2delay.eastmoney.com/api/qt/clist/get`，`fs=b:MK0010` | [固定版本源码](https://github.com/fleetinglife/levistock/blob/808d8187a6dd2a781dc51efeb1581f35d68e66c7/levistock/market/market_index_em.py) |
| `filter_st` | 东财客户端输入参数，控制过滤，非响应字段 | [固定版本源码](https://github.com/fleetinglife/levistock/blob/808d8187a6dd2a781dc51efeb1581f35d68e66c7/levistock/stock/stock_em.py)、[异动方法](https://github.com/fleetinglife/levistock/blob/808d8187a6dd2a781dc51efeb1581f35d68e66c7/levistock/stock/stock_changes_em.py)及历史字典 §12.10.1 |

以上四项是历史抽取误作字段的方法名或参数。仅退役其 `Levistock历史未归属` 字段身份，方法返回的实际字段及其他来源同名项保持独立。两个开盘红接口与开盘啦 KPL 身份分开。

## 仍待归属

`TTMPeRate` 等在历史 §12.17 明确列于开盘啦 `GetStockPanKou` 的 `real` 字段清单，可作为该接口的强路径线索；旧 `开盘啦(kpl)` 标签还指向复合容器，现存历史条目没有逐项原始响应绑定。`amount`、`name` 等跨接口重名，须结合记录的接口、字段位置和历史响应查证。`FAIL`、`ST` 等出现在描述或参数上下文时不视为字段。缺席不能证明接口不存在，也不能据此将同名字段升级为 verified。
