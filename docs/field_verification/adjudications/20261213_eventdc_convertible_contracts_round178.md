# 东方财富可转债列表字段来源契约核验（第 178 轮）

核验日期：2026-12-13。范围：`东财-event_dc(可转债列表)` 的五条完整字段路径。本轮只确认精确字段与东方财富官方可转债表格列之间的对应关系，不创建跨来源映射。

## 路由与页面证据

项目 [`_convertible.py`](../../../stock_common/sc_datasource/_convertible.py) 的 `convertible_bonds()` 调用 `eastmoney_datacenter()`，使用 `reportName=RPT_BOND_CB_LIST`，`columns` 默认为 `ALL`；项目采集将响应行原键保留在 `raw_event_dc.convertible_bonds[]`。留存 raw 文件中这五条完整路径均已存在，未把别的 `reportName` 或其他来源的同名键拿来解释。

在 2026-12-13 02:28 UTC（北京时间 10:28）通过 Chrome 查看了东方财富[新股申购/可转债官方页](https://data.eastmoney.com/xg/xg/default.html)，选择页面内“可转债”分类。当前表头的 `data-field` 属性直接给出以下键与中文列名：

| 完整 raw 路径 | 页面 `data-field` | 官方列名 | 定义范围 |
| --- | --- | --- | --- |
| `convertible_bonds[].SECURITY_CODE` | `SECURITY_CODE` | 债券代码 | 可转债自身的证券代码，不是正股代码 |
| `convertible_bonds[].SECURITY_NAME_ABBR` | `SECURITY_NAME_ABBR` | 债券简称 | 可转债自身的简称，不是正股简称 |
| `convertible_bonds[].PUBLIC_START_DATE` | `PUBLIC_START_DATE` | 申购日期 | 该可转债公开申购日期；不是采集日期或行情数据日 |
| `convertible_bonds[].CORRECODE` | `CORRECODE` | 申购代码 | 该可转债发行申购使用的代码；不是债券交易代码，也不是正股代码 |
| `convertible_bonds[].LISTING_DATE` | `LISTING_DATE` | 上市时间 | 该可转债的上市日期；不代表接口/行情的来源实际数据日 |

页面当时展示的首条记录为 `113712 圣晖转债`：申购日期 `2026-11-23`、申购代码 `754163`、上市时间 `12-14`。这是核对当时页面的当前展示记录，不作为 2026-12-08 历史采集行，也不推断其余日期字段的来源实际数据日。

页面引用的第一方脚本为 [`xglist.js`](https://data.eastmoney.com/newstatic/js/xg/xglist.js)。脚本的 `loadKzzTable()` 使用 `RPT_BOND_CB_LIST` / `columns=ALL`，与项目适配器一致。该脚本在本项目第 177 轮已保存同日快照（2026-12-13 00:39:03 UTC，80,213 字节，SHA-256 `001cbfe510009984c8b28151d34c2034f0880335ae154a814c12d70a41a69d78`）；本轮 Chrome 直接打开脚本资源被 `ERR_BLOCKED_BY_CLIENT` 阻止，因此没有把它记作本轮重新下载。本轮页面列键和值来自成功加载的官方网页 DOM。

## 留存响应抽样

对保留期内 [`20261208/raw_event_dc.json`](../20261208/raw_event_dc.json) 中的 500 条 `convertible_bonds[]` 记录逐行检查，生成[五字段完整样本摘录](../research/20261213_eventdc_convertible_contract_samples_round178.csv)。原始文件 SHA-256：`87f30513c4a9133dbb7ae518b0a142188304723c757a7a259f642981102de614`；样本摘录 SHA-256：`30bcdf776ae8bf8b38a8cf37d5d817de55b34ff975ac365eff38403d686985e2`。

| 路径叶名 | 非空记录 | 不同值数 | 样例 |
| --- | ---: | ---: | --- |
| `SECURITY_CODE` | 500/500 | 500 | `110002` |
| `SECURITY_NAME_ABBR` | 500/500 | 490 | `南山转债` |
| `PUBLIC_START_DATE` | 500/500 | 441 | `2008-04-18` |
| `CORRECODE` | 500/500 | 443 | `733219` |
| `LISTING_DATE` | 499/500 | 429 | `2008-05-13` |

样例行 `110002 / 南山转债 / 2008-04-18 / 733219 / 2008-05-13` 与上述列定义相容。`LISTING_DATE` 有一条空值，按原样保留；不从其他日期推填。目录目标日、采集时间与这两个业务事件日期各自独立；本裁决不为该历史批次推断行情 `as_of_date`。

## 裁决边界

五项都由东方财富同一可转债列表页面的精确 `data-field` 标签定义，并可追溯至项目相同 `RPT_BOND_CB_LIST` 响应路径，因此按来源契约核实。字段状态变化仅确认这五条 `(source, 完整 code path)` 的含义；不与 `SECUCODE`、`CONVERT_STOCK_CODE`、`SECURITY_SHORT_NAME`、IPO 列表或任何其他来源字段合并，也不判断接口可替代性。未核实的其余可转债路径继续保留未知。
