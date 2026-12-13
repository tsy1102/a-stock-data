# 未知字段轮转第 178 轮：定案东方财富可转债列表字段

日期：2026-12-13。基线版本：17.9.48；本轮版本：17.9.49。范围：东方财富 `event_dc` 可转债列表中 5 条已采集、未定案的完整字段路径。

## 本轮结果

依据东方财富可转债官方页面表头的精确 `data-field` 属性，结合项目实际 `RPT_BOND_CB_LIST` 路由与留存原始响应，完成 5 条来源契约裁决：

| 字段 | 官方列名 | 原始值样例 | 2026-12-08 留存覆盖 |
| --- | --- | --- | ---: |
| `convertible_bonds[].SECURITY_CODE` | 债券代码 | `110002` | 500/500 非空，500 个不同值 |
| `convertible_bonds[].SECURITY_NAME_ABBR` | 债券简称 | `南山转债` | 500/500 非空，490 个不同值 |
| `convertible_bonds[].PUBLIC_START_DATE` | 申购日期 | `2008-04-18` | 500/500 非空，441 个不同日期 |
| `convertible_bonds[].CORRECODE` | 申购代码 | `733219` | 500/500 非空，443 个不同值 |
| `convertible_bonds[].LISTING_DATE` | 上市时间 | `2008-05-13` | 499/500 非空，429 个不同日期 |

因此 `CORRECODE` 在此精确接口中是申购代码，而非由英文缩写推测的转股代码；`PUBLIC_START_DATE` 是申购事件日期，和此前已定案的中签号发布日 `BOND_START_DATE`、股权登记日 `SECURITY_START_DATE`、上市时间 `LISTING_DATE` 各自分开。`SECURITY_CODE` / `SECURITY_NAME_ABBR` 是债券自身代码和简称，不是正股字段。五项只更新各自来源路径，不新增映射，不合并其他来源。

`LISTING_DATE` 有一条缺失，保留为空；没有从申购或中签日期推填。本轮确认的是事件日期的字段角色，不推断 2026-12-08 归档的来源行情实际数据日，也不把页面当前数据作为历史样本。

## 样本与网页核验

读取保留期内 `docs/field_verification/20261208/raw_event_dc.json` 的 500 条 `convertible_bonds[]` 记录，并生成[五字段完整样本摘录](20261213_eventdc_convertible_contract_samples_round178.csv)。原始文件 SHA-256 为 `87f30513c4a9133dbb7ae518b0a142188304723c757a7a259f642981102de614`；样本摘录 SHA-256 为 `30bcdf776ae8bf8b38a8cf37d5d817de55b34ff975ac365eff38403d686985e2`。

2026-12-13 02:28 UTC（北京时间 10:28）使用 Chrome 查看[东方财富新股申购/可转债页面](https://data.eastmoney.com/xg/xg/default.html)，选择页面内“可转债”分类。当前表头 DOM 的 `data-field` 逐项显示上述键与标签；首条当前页面记录为 `113712 圣晖转债`，展示申购日期 `2026-11-23`、申购代码 `754163`、上市时间 `12-14`。该观察只用于核验页面的字段绑定，不写入正式采集目录，也不充当历史数据日或行情日期证据。

项目 [`_convertible.py`](../../../stock_common/sc_datasource/_convertible.py) 的 `convertible_bonds()` 请求 `RPT_BOND_CB_LIST` 且以原始字段名返回；它与官方第一方 `xglist.js` 的 `loadKzzTable()` 路由一致。第一方脚本同日既有快照为 80,213 字节，SHA-256 `001cbfe510009984c8b28151d34c2034f0880335ae154a814c12d70a41a69d78`。本轮浏览器直接打开脚本资源受到 `ERR_BLOCKED_BY_CLIENT` 阻止；没有绕过限制或声称重新下载，依据是本轮成功读取的官方页面 DOM 与先前保留的同日脚本快照。

完整逐项裁决与原始样本哈希见[来源契约证据](../adjudications/20261213_eventdc_convertible_contracts_round178.md)和[结构化裁决](../adjudications/20261213_eventdc_convertible_contracts_round178.json)。

## 队列变化与后续位置

- 主未知队列由 423 条降至 418 条，减少 5 条；当前日常来源路径为 2,991 条。
- event_dc IPO 未知路径 79 条；可转债未知路径由 35 条降至 30 条。其他来源未知路径共 309 条，仍按原状态保留。
- 主字典、来源矩阵、未知队列和聚合复核视图已由裁决工具重生成；已验证的五条精确路径退出默认破解目标。
- 下一轮可继续可转债剩余字段，优先检查同一官方页面已有精确 `data-field` 的字段；字段标签未覆盖或接口路径不能精确对应时，继续留作未知，不从相似名称推断。
- 未运行正式采集、补采或日频碰撞。本轮为周日只读网页核验和历史归档分析，没有触发盘中采集。

## 验收

来源契约决定预览和应用均通过；注册表 parity 通过，源契约裁决计数为 330，147 条未验证候选与字段矩阵投影一致。主未知队列为 418 条，新增的五条路径已退出默认破解队列。

首次全量回归发现三类基线未同步：CLS `int/list` 暂缓审阅引用整个注册表的旧哈希；两项源契约计数仍为 325；已定案 capture evidence 集合未列入本轮五字段。逐项比对发现 CLS 两条字段记录与轮次基线一致，所引扫描 CSV 和审计脚本哈希也未变，因此仅刷新这两条注册表文件哈希并记录复核依据，保留其暂缓状态；测试期望同步改为源契约 330 条、可转债未登记 30 条及 verified 集合新增的五条路径。严格证据失效重开逻辑未放宽。

最终 `scripts/run_offline_checks.ps1` 全部通过：Python 语法 337 个文件、mypy 306 个源文件、Black 318 个文件；AxData 摘要、数据访问边界、字典与附录同步、canonical contract、registry 双重 parity 均通过；离线 pytest 为 1,987 passed、1 skipped、52 deselected、12 subtests passed（721.68 秒）。真实联网测试未运行。`git diff --check` 通过。仓库没有独立发行包构建目标；项目的完整离线维护验收由上述脚本覆盖。
