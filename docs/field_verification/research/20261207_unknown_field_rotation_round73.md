# 第 73 轮未知字段轮换：开盘红 KPH 板块排行（2026-12-07）

## 本轮结论

复核开盘红 Levistock 适配器的 `sector_ranking_kph` 五批保留样本，共 250 行。数据日字段是 `requested_trade_date`，因此只用来检验同一响应内的字段关系和语义反例，不作为来源实际数据日或跨源正式碰撞证据。

| 检查 | 结果 | 解释 |
|:--|--:|:--|
| `amount == stock_count` | 250/250 | 两个输出位置始终相等，不能单靠字段名认定是成分股数量 |
| `stock_count < 0` | 120/250 | 与非负计数定义矛盾，足以撤回“成分股数量”猜测 |
| `stock_count > 5000` | 13/250 | 数值范围需上游定义解释；不单独据此作语义判断 |
| `change_pct == change_pct2` | 250/250 | Levistock 固定版将其标为与前者相同；是适配器输出别名关系，不代表已确认官方 KPH 字段语义 |
| `buy_amount + sell_amount == net_inflow_5d` | 250/250 | 可见同响应代数关系；净流入/买卖量的业务口径仍需独立字段定义，暂不定案 |

本轮只撤回精确来源路径 `开盘红(Levistock适配)::stock_count` 的未证实释义，字段仍真实存在并保留在未知队列；其 `meaning` 和 `unit` 已清空，状态为 `unverified` / `historical_meaning_withdrawn_unresolved`。没有加入主字典的新释义或跨源映射。Levistock 分发包元数据为项目锁定的 `0.1.8`；模块级 `__version__` 字符串显示旧值 `0.1.0`，项目探针依据分发元数据校验，样本版本匹配项目要求。

研究数据见[逐行关系审计 CSV](20261207_kph_sector_rank_relations.csv)（SHA-256 `5a3fde385a12f767ee373c65e49cb2d500cd6892288eed64e5993a8a0011a3e9`），撤回记录见[结构化更正记录](../adjudications/20261207_kph_stock_count_claim_withdrawal.json)（SHA-256 `037f1f5ea55d8a6dd5280eeb53f53225d9f097dbacd94a73f5290c4051b034cb`）。五个原始文件的哈希与日期范围均在结构化记录中列出。当前日常未验证字段仍为 **380**；本轮没有语义定案。

## 东财冷却复核结论

东财 5 分钟无状态断连保护不是所有接口共用一个熔断：主 Push2/Push2His、Push2Delay、Push2EX 分组和限速独立；同一主机的不同 URL 路径共享固定 5 分钟冷却。历史接口成功只证明接口并非永久不可用，不能证明它们在同一活跃冷却窗口内仍可用。Push2Delay 的 `/stock/get`、`/ulist.np/get`、`/clist/get` 都有冷却自然到期后真实首请求仍断连的记录；没有 403/429，也没有同窗兄弟 URL 成功反例。因此本轮不改冷却时长或范围，不追加相同目标数据日的重复补采。详细依据见[东财冷却范围复核](20261207_eastmoney_cooldown_scope_review.md)。

## 轮换与后续条件

- `stock_count`：暂缓重猜；等到官方 KPH schema、独立原始响应、或可验证其上游位置的新资料后再开。
- `change_pct2`：不作为独立未知字段重复轮换；当前证据仅支持固定版适配器将其复制为 `change_pct`。
- `buy_amount`、`sell_amount`、`net_inflow_5d`、`avg_change`：保留未验证；当前只有同响应关系/取值范围，没有足以确定业务定义的官方解释。
- `open_time`：历史样本恒空，保持低信息搁置，等非空变化后再复核。
