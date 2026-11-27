# 未知字段轮动第 19 轮：TDX 0x0010 聚合规范名元数据纠正

审计日：2026-11-28。本轮追查七条 TDX 0x0010 字段为何被聚合到规范名缺口。结论是历史清单污染了聚合元数据，不是发现了七个新的字段语义。本轮只修正已验证字段的规范名镜像，不改变字段语义、来源状态或跨源映射。

## 1. 当日采集状态

目标数据日为 2026-11-27。今日一次性完整采集入口已运行；采集器检查到该目标目录已有本轮所需的来源归档后幂等跳过，不重复请求已完成来源。目录含 32 个 `raw_*.json` 文件，`meta.json` 的 `data_date` 为 `2026-11-27`、市场阶段为 `closed`。检查时为北京时间 06:40，ZHB 归档日期为 2026-11-26 且来源状态为 `partial`；按 ZHB 08:00 更新规则暂不补采，08:00 后再按文件名检查是否需仅补 `20261127`。这不把 ZHB 的旧日期伪装成目标日数据。

## 2. 根因

[`field_source_reference.md` §2.1](../../field_source_reference.md) 对 0x0010 的 37 个槽位逐项列出了精确字段代码、中文含义和单位。§2.6 则明确说明旧清单只核对覆盖范围，不声明字段的规范名、含义或单位；其 19 项与 18 项代码斜杠清单是历史覆盖记录，不是字段定义。

注册表聚合时，旧斜杠清单仍被误读为规范名证据，给七条逐源状态已为 `verified`、处置已为 `matched` 的路径附加了过时 `canonical` 冲突。新鲜的注册表提取结果以 §2.1 的字段代码作为各自规范名，冲突消失；因此应恢复其自身代码作为规范名，而不是重新猜测含义或升级语义状态。

## 3. 修正与证据边界

通过裁决工具修正 `TDX(双命名源)` 下的七条精确路径：

| 路径 | 保留的已验证含义 | 保留单位 |
|---|---|---|
| `cunhuo` | 存货 | 角 |
| `industry` | 通达信行业编码 | 编码值（需查表） |
| `liudongfuzhai` | 流动负债 | 角 |
| `province` | 省份编码 | 编码值（需查表） |
| `weifenpeilirun` | 未分配利润 | 角 |
| `zibengongjijin` | 资本公积金 | 角 |
| `zongzichan` | 总资产 | 角（→元需角除以 10） |

清除的是误导性的聚合规范名冲突；对每个字段仅令 `canonical` 等于其完整路径代码，含义、单位和逐源 `verified` 状态保持不变。证据处置由 `matched` 细化为 `verified_by_source_contract`，并记录本次裁决 ID。第三方固定版本 [easy_tdx 字段映射](https://github.com/clong365/easy_tdx/blob/4820b4a0496899ece0b8ca4d7f4d66a5159da7f8/docs/field_mapping.md)只用于接口字段角色交叉佐证，不作为官方定义，也不用于改写单位。行业和省份编码表仍未确认，继续标为“需查表”。没有新增别名、跨源映射或字段日期规则。

裁决 [20261128_tdx_0x0010_canonical_gap_corrections.json](../adjudications/20261128_tdx_0x0010_canonical_gap_corrections.json) 记录每条路径修正前后的元数据、冲突快照及依据。应用前预览结果为 `metadata_corrected=7`、`mappings_added=0`；应用后同样为 7 条元数据修正、0 条映射新增。

## 4. 队列变化

- `field_registry.json.fields` 聚合状态的 `unverified` 从 625 降至 618；七条变化仅是聚合规范名元数据恢复。
- `field_registry.json.source_fields` 的 `unverified` 保持 696；这七条逐源路径原本已验证，未改变来源状态。
- 七条证据处置从 `matched` 改为 `verified_by_source_contract`，因此注册表相应依据计数由 732/714 调整为 725/721；这记录的是证据类型补齐，不代表新增七个字段语义。
- 默认日常未知来源路径仍为 576，状态冲突仍为 5；本轮没有新增来源语义定案。
- 已验证字段的规范名缺口从 31 降至 24。字段含义/单位缺口没有因本轮而减少。

## 5. 结论

根因是历史覆盖清单被误解析为规范名证据。将斜杠清单压缩为计数和覆盖结论后，避免再次生成复合“字段名”；权威逐字段表仍保留完整 37 槽信息。`industry` 和 `province` 的代码值对照表以及其他真实未知字段继续留在破解队列。本轮属于注册表一致性修复，不计作七个新破解字段。

## 6. 回归

`scripts/run_offline_checks.ps1` 完整通过：Python 语法 302 个文件、mypy 279 个源文件、Black 285 个文件、同步/边界/canonical contract 和 registry 双重 parity 全部通过；离线 pytest 为 **1,714 passed、1 skipped、52 deselected、12 subtests passed**。52 个 `real_network` 用例按离线入口策略排除。
