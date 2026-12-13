# 未知字段轮转第 181 轮：定案东财 IPO 市场分类代码

日期：2026-12-13。基线版本：17.9.51；本轮版本：17.9.52。范围仅为 `东财-event_dc(IPO发行记录)` 的 `ipo_calendar[].SECURITY_TYPE_CODE` 与 `ipo_calendar[].TRADE_MARKET_CODE`。只确认东财该接口的字段角色与本批实际观察值，不创建跨来源映射，也不声称已穷尽全部代码枚举。

## 路径与第一方实现证据

项目适配器 `stock_common/sc_datasource/_events.py::ipo_calendar_recent()` 请求东方财富数据中心 `reportName=RPTA_APP_IPOAPPLY`，把响应 `data[*]` 原键保存在 `raw_event_dc.ipo_calendar[]`。留存样本为 [`20261208/raw_event_dc.json`](../20261208/raw_event_dc.json)，SHA-256：`87f30513c4a9133dbb7ae518b0a142188304723c757a7a259f642981102de614`。两条目标路径均在 20 条响应记录中存在。

东方财富新股页实际加载的第一方脚本 [`xglist.js`](https://data.eastmoney.com/newstatic/js/xg/xglist.js) 在新股查询中请求这两个字段。2026-12-13 下载版本 SHA-256 为 `001cbfe510009984c8b28151d34c2034f0880335ae154a814c12d70a41a69d78`；脚本没有可见版本号，因此本轮以 URL、抓取日和内容哈希固定证据版本。

- `SECURITY_TYPE_CODE` 被页面用于证券类别筛选，筛选分支包含沪深 A/B 股及北交所类别。这确认它是证券类型/类别代码。留存 20/20 行都为 `058001001`；本轮不据单一取值推导未观察的完整类型表。
- `TRADE_MARKET_CODE` 被页面用于市场与板块筛选；`datatoquotecode()` 还将它与 `SECURITY_CODE` 组合成带市场前缀的行情代码。留存 20/20 行均显示 `TRADE_MARKET=深圳证券交易所`；其中 `069001002001` 为 19 条，`069001002005` 为 1 条。后者所在行的 `MARKET` 为“深交所风险警示板”，与脚本单列的 `stb` 筛选一致。该证据确认字段是交易市场/板块分类代码，但不补造完整代码表。

仅保留本批代码相关列的逐行表见[样本表](20261213_eventdc_ipo_market_code_samples_round181.csv)，SHA-256：`85cb19a9486699b9e4b233e1ccc1eba458f8dd1118321d942eacf4c7517bf2be`。样本列中的 `MARKET`、`MARKET_TYPE` 与 `MARKET_TYPE_NEW` 是同一响应的旁证，本轮没有把它们的值移用为目标字段释义。

## 裁决

两字段的角色有第一方页面脚本直接使用，且项目采集路径精确对应同一官方 `RPTA_APP_IPOAPPLY` 响应键，满足单源上游契约核验。现已登记为 `verified_by_source_contract`：

| 字段路径 | 定案范围 | 未延伸的结论 |
|:--|:--|:--|
| `ipo_calendar[].SECURITY_TYPE_CODE` | 证券类型/类别代码；留存样本 20/20 为 `058001001` | 未观察类型的代码含义与完整枚举 |
| `ipo_calendar[].TRADE_MARKET_CODE` | 交易市场/板块分类代码；本批深市样本与官方前端筛选及证券行情代码转换逻辑相符 | 未观察市场/板块的完整枚举；不建立与 `MARKET_TYPE`、`MARKET_TYPE_NEW` 的字段等价关系 |

本轮日常未知字段由 354 条降至 352 条；东财 IPO 路径由 42 条降至 40 条。其他未决代码字段仍按其各自缺口保留，不因为同一响应中的旁证而批量释义。

## 轮动与采集边界

另沿第 174 轮的 KPL W8 线索只读尝试一次官方 `PaiHangBangOption/GetUserOptionB` 配置查询；官方服务返回 HTTP 200、`errcode=1020`（参数错误），未取得 `Bind`。第二次按项目通用 KPL 请求结构补齐空 `UserID` / `Token` 后结果相同。没有继续改域名、穷举参数或使用账户凭据；这不证明字段不存在或被封禁，因此 KPL 未知字段保持原状态，待出现可复核的第一方映射证据再重开。

本轮没有运行正式采集，没有发现目标路径缺样本，也没有补采；盘前/盘后补采授权未触发，盘中没有启动采集。

## 验收与版本

注册表裁决后重建生成视图。全量离线验收通过：Python 语法 337 文件、mypy 306 文件、Black 318 文件；AxData 摘要、数据访问收口（26 个生产脚本，0 hard fail / 0 warn）、字典同步、canonical contract（114 attributes / 82 report consumers）及 registry parity 均通过；pytest 为 1,987 passed、1 skipped、52 deselected、12 subtests passed（766.44 秒）。真实联网测试按默认规则排除。

回归时更新了两条新增路径的 parity 数量和精确路径基线。测试还发现 CLS `int`、`list` 搁置记录引用的整份 registry 哈希因本轮字段增加而过期；将这两个精确记录与提交前基线逐字段比较，确认完全一致后刷新哈希，未改变状态或搁置结论。版本由 `17.9.51` 升至 `17.9.52`。本轮只提交本地，不推送远端。
