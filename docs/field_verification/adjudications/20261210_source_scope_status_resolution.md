# 2026-12-10 东财 Ulist 状态范围纠正

## 裁决范围

仅处理以下精确路径：

- `东财-ulist239(np/get)::f137`
- `东财-ulist239(np/get)::f140`
- `东财-ulist239(np/get)::f141`
- `东财-ulist239(np/get)::f145`

旧注册表把四条记录标成 `conflict / status_conflict`：逐源快照列出 `unverified`，但兼容聚合状态为 `verified`，且聚合来源数组包含多个 Eastmoney endpoint。该状态并非同一完整来源路径的两份相反定义。

当前主字段参考表 [`field_source_reference.md`](../../field_source_reference.md) §12.3.2.3 将四项均标为 `⚠️`。注册表提取器过去没有将 `⚠` 纳入状态标记，因此重提取时状态证据丢失，旧 `source_fields.reference_evidence` 又保留了已不在当前字段表中的历史分组记录。补上 `⚠` 状态识别后，四条当前参考记录均明确提取为 `reference_statuses=["unverified"]`，原始标记为 `⚠️`。

## 证据快照

修改前完整文件 SHA-256：

- `docs/field_verification/field_registry.json`: `24e291bfe6abe7ddb491f265e7a495bf07f987abed171df5acda0726cf1909ce`
- `docs/field_source_reference.md`: `41a4ec3a23b73d5004d3afa16777fcb0edec614deb2ea5e24ebd15c18b268b9c`

| 路径 | 旧逐源状态 | 旧汇总状态 | 汇总中同码来源数 | 当前参考状态 |
|:--|:--|:--|--:|:--|
| `ulist239::f137` | `conflict`，参考状态 `unverified` | `verified` | 3 | `unverified` |
| `ulist239::f140` | `conflict`，参考状态 `unverified` | `verified` | 5 | `unverified` |
| `ulist239::f141` | `conflict`，参考状态 `unverified` | `verified` | 4 | `unverified` |
| `ulist239::f145` | `conflict`，参考状态 `unverified` | `verified` | 3 | `unverified` |

完整来源仍是 `东财-ulist239(np/get)`；表中简称仅为阅读方便。原始 `field_registry.json.source_fields` 中的 source、完整路径、汇总来源数组和状态证据均可逐项核对。

## 处置与边界

- 将精确逐源状态恢复为 `unverified`，`status_resolution` 记为 `source_scoped_reference_status`；旧参考投影和状态差异保存在 `status_evidence.source_reference_refresh`，本记录路径及 SHA-256 同时写入状态范围审计信息。
- 重提取当前来源表中的规范占位、章节、状态和参考证据；不把任何跨 endpoint 同号字段赋予相同语义。
- 不修改 `meaning`、`unit`、来源血缘或字段映射，不把这些字段当作已破解。`f140`、`f141` 的历史恒空观察以及 `f145` 的异索引提示仍是未解决线索，不构成语义结论。
- 汇总字段继续由所有精确来源路径聚合生成；此修正不声明聚合路径具有单一业务含义。

该操作由 `scripts/reconcile_field_registry.py --resolve-aggregate-scope-conflicts` 预览并应用，输入限定为当前提取状态明确为 `unverified`、旧状态为 `status_conflict` 且旧聚合至少有两个来源的记录。
