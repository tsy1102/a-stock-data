# 财联社板块轮动、热度与风口字段复核（第 154 轮）

日期：2026-12-11。本轮只处理 CLS 同一提供方的三条接口身份，不做跨提供方聚合。项目版本升至 `17.9.25`，复核起始未知路径队列为 317 条。

## 复核范围与样本资格

保留期从 2026-10-15 起。本轮读取 9 份 Levistock 0.1.8 候选归档：板块热度 4 份、轮动 5 份。热度共有 80 行，四份快照各 20 行，`rank` 从 1 连续编号且 `cur_heat` 单调降序；其 `date_status=not_exposed`，因此全部排除来源日期比较。轮动样本含 18 个响应内 `trade_date`、160 条板块记录、54 个唯一代码；代码映射名称无冲突。每个日期返回 5–10 条，18/18 份日期列表均按 `change` 降序。轮动日期只使用响应的 `trade_date`，不按运行自然日、目录或 meta 日期推断。逐批哈希及逐行值见[样本清单](20261211_cls_sector_routes_manifest_round154.csv)、[热度样本](20261211_cls_sector_heat_samples_round154.csv)与[轮动样本](20261211_cls_sector_rotation_samples_round154.csv)。

## 官方接口核验

2026-12-11 盘后 16:41（北京时间）对财联社官方接口进行只读字段核验；不是项目采集，也没有写入采集目录。请求应用层直连（`requests.Session.trust_env=False`），并在每次请求前经项目 CLS 跨进程限流器预约时隙；系统代理环境变量未参与请求。

| 项目路线 | 官方端点 | HTTP / 行数 | 原始响应 SHA-256 |
|:---|:---|:---:|:---|
| `market_wind_cls` | [`todayTuyere`](https://api3.cls.cn/v2/todayTuyere) | 200 / 3 | `da87c03d79d064d0a6da8f4954151603861a4d61397d2feb90bfeb12beac8c36` |
| `get_sector_heat` | [`plate_heat_list`](https://x-quote.cls.cn/v2/quote/a/plate/plate_heat_list) | 200 / 20 | `2db0949631cd83094fa348e0cbb26028349a88be1b3f628ccb8d5fa98d41867a` |
| `get_sector_rotation` | [`rotation`](https://x-quote.cls.cn/v2/quote/a/plate/rotation) | 200 / 4 个日期 | `5b5ba141b5eff1cc817e902d270e2e1234bbc01039517a7db60e4d85be71554d` |
| CLS 行业行情核对 | [`plate_list`](https://x-quote.cls.cn/web_quote/plate/plate_list) | 200 / 54 | `c87feff788b7dc818eb082c11806779599158032832ac2bf2e94ab7ad39121fe` |

字段映射按官方响应与已固定版本 Levistock 0.1.8 的适配代码核对；不把第三方包装文档本身当作官方字段释义。`market_wind_cls` 的官方 `data.today_tuyere[].plate_code/title/interpret` 分别由适配器映射为输出 `plate_code/plate_name/catalyst`。财联社官方文章说明「风口」功能解读题材板块爆发的核心驱动逻辑，并整合行业数据、政策解读和企业动态；所以 `catalyst` 应读作财联社的驱动解释文本，不等同于独立验证的因果事实（[官方说明](https://www.cls.cn/detail/2076310)）。

热度接口的官方 `data[]` 包含 `plate_code`、`plate_name`、`rank`、`cur_heat`、`rank_change`、`is_new`。保留期四份热度快照及本轮官方响应均证实 `rank` 是当前列表序号，且与 `cur_heat` 降序一致；仅把 `cur_heat` 确认为财联社热度值，未推测公式或物理量纲。`rank_change` 与 `is_new` 保留为未验证：历史数据仅提供四个无来源日期的稀疏快照，官方公开资料没有找到板块热度这两个字段的明确定义。官方热股榜说明针对的是个股榜单，不移植到板块热度。

轮动接口直接返回 `data[].trade_date` 和 `data[].plates[]`，每条列表项包括 `plate_code`、`plate_name`、`change`。`plates` 是接口逐日返回的列表，保留期样本为 5–10 条，不是固定十条。字段 `change` 的单位通过同一 CLS 提供方当日另一路线核验：响应都标为 `2026-12-11` 的代码 `cls82353` / `公用事业`，轮动值为 `2.38`，官方行业行情值为 `0.0238`；两者相差 100 倍，确认轮动输出按百分数表示（`2.38` 表示 `2.38%`）。该对照限定在同一 CLS 提供方内部，不把它当作独立来源或跨源映射。

## 字典处置

按完整接口路径拆分旧的 9 个裸叶名。新路径共 14 条：12 条按官方响应、适配映射和同源核验定案；2 条保留未知：`get_sector_heat[].rank_change`、`get_sector_heat[].is_new`。对旧 `plate_code` / `plate_name` 不指定单一 canonical，因为各自分属三条 CLS 路线；其他旧裸叶名指向各自唯一完整路径。

这轮不修改采集器、缓存或报告消费者：现有候选采样对热度和轮动已按 CLS 限流串行执行；风口文本不纳入数值候选轮换，本次官方接口只读核验已提供准确来源映射与字段定义。

Parity 复核发现路径拆分后有 9 个退役裸叶名仍留在兼容矩阵投影。新增来源契约矩阵对齐裁决，只移除这些旧 CLS 映射；保留 TDX、东财、AxData 等其他来源的同名矩阵项。`财联社(cls)` 与矩阵显示名 `财联社` 现显式归一。E3 记录重放只比较字段证据，矩阵由独立 parity 闸门检查，避免把投影差异误报为历史字段定案变更。双重 registry parity 通过：40 条未验证候选全部在未知队列，304 条来源契约、421 条实证语义、158 条非字段路径和 2 条采集路径补充均通过。

## 2026-12-12 时点审计补充

轮转复核发现，R154 的 9 条候选样本曾沿用目录级 `meta.run_datetime`，而非子接口 raw 中 `evaluated_at` 所记录的请求启动时间。四条阶段标签因此错位：热度 `20261118` 候选实际于 `2026/11/18 16:57:28` 收盘后请求，目录后来于 `2026/11/19 10:30:55` 盘中补采 ZHB；轮动 `20261016`、`20261109`、`20261203` 候选也分别被目录后续非交易日、盘前和午间运行时间覆盖。现在 manifest、热度样本表和轮动样本表中的九条请求时刻均改用各自候选 raw 的 `evaluated_at`，阶段按 `scripts/capture_phase.py` 及项目交易日历重算。热度 `20261118` raw SHA-256 为 `45d277292c99160bd4734f5702b120c026f0ee791265a6869fcc42f25f4e64ff`；其他 raw、meta、validation 哈希均复核通过。

热度 `20261118` 候选仍因 CLS 响应未暴露来源日期而标记 `not_exposed`、不具备日期碰撞资格。轮动样本的业务日期仍只根据响应内 `trade_date` 处理；修正请求时点没有改变其来源日期判断。

清单原列名 `raw_data_date` 也已改为 `probe_declared_data_date`：该值来自候选封装记录，并非 CLS 响应字段，不能当作来源实际数据日。四份候选快照加一份官方直连响应的稀疏排名对照见[第 162 轮逐板块比较表](20261212_cls_heat_rank_change_sparse_comparison_round162.csv)。

此外，官方端点观察文件记录板块热度响应于 2026-12-11 16:41:03（北京时间）收到；原文中的 16:31 是笔误，已更正。此时点修正不改变字段状态、原始响应或 R154 的日期资格判断。

## 回归与验收

`scripts/run_offline_checks.ps1` 全部通过：Python 语法 336 个文件、mypy 305 个文件、Black 317 个文件、数据访问边界、字典同步、canonical contract 与 registry 双重 parity 均通过。离线测试为 1954 passed、1 skipped、52 deselected、12 subtests passed（725.22 秒）；本轮没有运行真实联网测试。

来源契约裁决见[结构化登记](../adjudications/20261211_cls_sector_routes_source_contract_round154.json)，旧身份拆分见[退役决定](../adjudications/20261211_cls_sector_routes_legacy_path_split_round154.md)和[机器可读裁决](../adjudications/20261211_cls_sector_routes_legacy_path_split_round154.json)，矩阵投影修复见[矩阵对齐裁决](../adjudications/20261211_cls_sector_routes_matrix_reconciliation_round154.json)。
