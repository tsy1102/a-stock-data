# 未知字段轮转第 160 轮：复核 ELTDX 五个裸字段

日期：2026-12-12。基线：17.9.30（`6d86412b`）；本轮版本：17.9.31。本轮提交到本地分支，不推送远端。

## 结论

- 复核 `TDX-eltdx(适配层)::Count`、`::key`、`::relatecolumn`、`::token`、`::value`。五项均保持 `unverified`，主字典释义和字段映射不变；本轮为五项登记 evidence-linked deferred。
- 主字典未知字段总数仍为 **311**。不报告 active/deferred 总数：`unknown_fields.md` 包含研究型及无运行时路径身份，不能直接等同于碰撞器运行时目标集合。
- 唯一新增语义线索是 `relatecolumn`：一个盘后/休市时段的 ELTDX F10 新闻响应中，该字段是空字符串或数字 ID 字符串，部分值由逗号分隔。可暂作“关联栏目 ID 列表”候选，但上游没有给出这些 ID 的栏目映射，故不写入主字典。

## 历史 raw 路径审计

- 按 `scripts.capture_retention.MIN_CAPTURE_DATE`、`scripts.collision_dates.discover_capture_folders()` 和 `select_snapshots(..., sources={"eltdx"})` 扫描当前工作区保留边界后的 ELTDX 原始文件。当前选择器返回 31 个 raw 快照候选；只遍历 JSON 对象键并记录完整路径，不输出或解释任一字段值。五个目标键在 31 个文件中均无精确命中。
- 31 个候选中，17 批有逐源采集时间和来源阶段：15 批为交易日 15:00 后采集，1 批为非交易日离线采集，1 批为 2026-12-09 00:50 的开盘前采集。另 14 批只有全局 `market_phase=closed`，没有逐源采集时间或 `data_market_phase`；它们只用于 JSON 路径结构旁证，不作为来源日期或数值碰撞证据。
- 31 批的逐源 `as_of_date` 均为空。目录目标日、`source_capture_date` 和运行日均未替代来源实际数据日；本轮没有对这些样本作数值碰撞或日期继承。
- 2026-12-01 的 ELTDX 状态为 failed；2026-12-10 没有采集 raw/meta；2026-12-11 归档无 ELTDX 来源记录，未将其计入 31 批。逐批来源时间、日期资格、raw/meta SHA-256 和键路径见[第 160 轮结构审计清单](20261212_eltdx_bare_path_coverage_round160.csv)。
- 第 107、124 轮记录了 4 份合格 raw；本轮当前工作区扫描为 31 个候选，其中 17 批带逐源时间。`raw_*.json` 与 `meta.json` 按 `.gitignore` 规则属于本地忽略材料，Git 历史不能重建先前每轮实际可见的完整文件集。因此本轮不改写历史报告，也不把两轮计数差异误判为字段值变化；新增带哈希的当前清单作为本轮可复核基线。

## 官方契约与单股补证

- ELTDX v3.3.8 的 [F10 新闻/公告/路演文档](https://github.com/electkismet/eltdx/blob/v3.3.8/docs/methods/F10-%E6%96%B0%E9%97%BB%E5%85%AC%E5%91%8A%E8%B7%AF%E6%BC%94.md)把 `relatecolumn` 列为新闻行常见字段，但没有定义字段含义或数字 ID；文档中的 `key` 是请求体路由参数，例如 `xw:1_000034`，不是 ELTDX 响应行 `key` 的证据。
- 在周六休市时段 **2026-12-12 15:20:19 +08:00**，对单只沪市证券 `600519` 通过 `F10Client.news()` 发出一次直接请求，入口为 `CWSearch.tzx_rcache`，返回 `error_code=0`、100 行。100 行均含 `relatecolumn`；首 10 行中 6 行非空，观察到 `3008009`、`3008011`、`3000205`、`3000203` 及逗号分隔的 `9101003,...` 等值。没有重试，也没有保存进每日 raw 或正式收盘碰撞输入。
- 通达信官网[资讯中心](https://www.tdx.com.cn/info_center.html)可见“财经、股票、新股、港股、基金”等栏目。ELTDX 包内公布的资讯频道枚举使用 200、300 等频道号，与样本里的 7 位 `relatecolumn` 值不能直接相等或映射。现有资料只能说明此字段承载关联 ID 候选，不能解释每个 ID 对应的栏目、标签或关联对象。

| 字段 | 本轮边界 | 状态与重开条件 |
|---|---|---|
| `Count` | 31 个当前 raw 中没有精确键；上游 F10 文档未给出其响应路径或业务含义。 | 保持未验证；出现可定位的响应路径和官方字段契约或可复核样本后重开。 |
| `key` | 31 个 raw 中没有精确键。文档中的 `request_body.key` 是请求路由参数，不能转用于响应字段。 | 保持未验证；仅在上游响应模型/原始返回明确出现该路径后重开。 |
| `relatecolumn` | 官方文档确认它是新闻行字段；单股响应证明值形态为空串或逗号分隔数字 ID，但没有 ID 字典或对应页面映射。 | 保持未验证；获得官方 ID 对照表，或多个可逐条匹配的官方栏目页面/响应样本后重开。 |
| `token` | 31 个 raw 中没有精确键；历史提取器可从 Markdown 表头复现该裸名，但无法建立上游响应路径。未读取任何 token 值。 | 保持未验证；出现带来源和完整路径的原始响应证据后重开。 |
| `value` | 31 个 raw 中没有精确键；字段名过于通用，缺少所属模型、字段路径和值域。 | 保持未验证；出现精确模型路径和可复核上游定义后重开。 |

## 采集依赖调整

- 将 `requirements.txt` 的 ELTDX 固定版本由 3.3.2 升为 3.3.8。官方 [v3.3.8 发布说明](https://github.com/electkismet/eltdx/releases/tag/v3.3.8)说明：完全重复的服务器统计记录会去重；同一证券冲突记录会隔离在受影响的统计表并提供诊断，其他证券与独立统计继续返回。
- 项目在 [`capture_tcp_collectors.py`](../../../scripts/capture_tcp_collectors.py) 中逐股调用 `shortline_indicators([code])`，所以本项目收益范围是单股/单表容错和诊断，不宣称缩短全量采集时间。3.3.8 的 Windows `cp310-abi3` wheel 已在项目 Python 3.12 环境安装；无接口路由、限流、采集日期或缓存键变更。

## 补采边界

- 本轮没有启动每日采集、行情补采、健康探测或接口重试。原始采集器未采 ELTDX F10 新闻路由，因此现存 daily raw 缺少 `relatecolumn` 不是某次失败采集；仅为研究本字段，单独取了一次休市时段 F10 新闻样本。
- 后续破解若发现确需补齐的日频样本，只在盘后或盘前补采；盘中不启动补采。现行规则见[每日运行卡 §3 的时段与日期资格规则](../DAILY_RUNBOOK.md)。

## 回归结果

- `.\scripts\run_offline_checks.ps1`：通过。Python 语法 336 个文件、mypy 305 个文件、Black 317 个文件均通过；AxData crosswalk、数据访问、字段同步、规范契约和 Registry parity 闸门全部通过，HARD FAIL 0、WARN 0。
- 离线测试：**1972 passed，1 skipped，52 deselected，12 subtests passed**，用时 697.86 秒；完整离线维护验收通过。
- 本轮涉及依赖版本、字段审阅状态和文档；没有改动主字典释义或生产采集路由。测试通过后仅补录验收结果和对应证据哈希。
