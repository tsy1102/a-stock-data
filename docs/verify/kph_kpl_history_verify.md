# KPH 与 KPL 涨停明细核验

> **2026-12-11 来源隔离复核**：下表是历史 KPH/KPL 数值比较，不再表示活动字段映射；六条旧 KPH-KPL 关系已撤回。KPL 的 `zt_time`、`max_seal`、`seal_amount`、`main_inflow`、`turnover_real` 释义也因原证据依赖 KPH 同值而恢复待验证；KPL `amount` 只保留独立 TDX Amount 锚支持的成交额释义。样本保留作审计线索，不能用于自动碰撞配对或候选抑制。详见[KPH 更正](../field_verification/adjudications/20261211_kph_route_evidence_correction.md)和[KPL 更正](../field_verification/adjudications/20261211_kpl_cross_provider_semantics_correction.md)。

> **封单映射更正（2026-10-22）**：下方 2026-09-29/30 表格记录的是当时的解释，其中 `seal_amount` / `seal_money` 与 `max_seal` / `seal_amount` 两组关系发生了对调。三日原始样本、原因、修正后的定义和证据见[纠错定案记录](../field_verification/adjudications/20261022_kph_kpl_seal_mapping_correction.md)；当前主字典以该记录和 `field_registry.json` 为准。

> **来源身份说明（2026-11-21）**：KPH（开盘红）与 KPL（开盘啦）是不同产品，各有官网：[开盘红](https://www.kaipanhong.com/)和[开盘啦](https://www.kaipanla.com/)。两站页脚列出同一运营公司，不改变产品、接口和项目来源族的独立身份。下表只比较各自原始记录中按来源交易日及证券代码对齐的具体字段；逐值相同仅支持表列字段关系，不证明同源，也不授权合并来源或退役任一产品。项目将两者分别记为 `kph` 与 `kpl`，原始文件和运行来源也分别保存。

核验日期：2026-10-10
证据来源：`docs/axdata_field_reconciliation_20261010.md` 的双交易日实测、AxData 0.1.4 本地接口目录、项目归档的 KPL 原始采集文件。

## 来源身份和采集边界

- `kph_limit_up_history` 是 AxData 目录中的历史接口，目录将提供方标为 KPH/开盘红。AxData 在本项目中只是调用框架；当前没有证据确认 KPH 上游服务自身的 GitHub 仓库。
- 项目 KPL 明细由 `stock_common.get_kpl_limit_up_detail()` 提供。采集器将原有响应从混合 `market_sources` 输出中另存为 `raw_kpl.json`，不重复请求。
- KPH 明细单独保存为 `raw_kph.json`。每个交易日最多发出一次 AxData 历史批量请求，`persist=False`，不重试。若同次采集的 KPH 天梯返回 403、429、封禁或限流标志，则跳过历史请求。
- 本功能不调用 Eastmoney push2，也不要求使用 `--all`。

## 历史逐股数值比较（不作语义证明）

| 交易日 | KPH 返回 | 项目 KPL 明细 | 重叠证券 | 六字段逐值相同 | KPH 多出 | KPL 多出 |
|---|---:|---:|---:|---:|---:|---:|
| 2026-09-29 | 50 | 47 | 45 | 45/45 × 6 | 5 | 2 |
| 2026-09-30 | 47 | 40 | 40 | 40/40 × 6 | 7 | 0 |

六个字段在 85 个重叠证券样本上逐项精确相同。两日 KPH 与 KPL 各有来源独有证券：合并两份独立产品的样本后分别覆盖 52/57 和 47/52 只市场涨停证券。这只说明该两日样本的覆盖互补；任一来源都不能代表另一来源，也都不是完整涨停名单。

| KPH 原始路径 | KPL 原始路径 | 历史释义猜测（已撤回） | 单位/约束 |
|---|---|---|---|
| `limit_time` | `zt_time` | 涨停时间 | Unix 秒时间戳；KPL 释义已撤回 |
| `seal_amount` | `seal_amount` | 封单量 | 两日值精确匹配；数量单位未确认，KPL 释义已撤回 |
| `seal_money` | `max_seal` | 封单金额/最大封单 | 元；KPL 释义已撤回 |
| `net_inflow` | `main_inflow` | 主力净流入 | 元；KPL 释义已撤回 |
| `turnover` | `amount` | 成交额 | 元；KPL `amount` 另由 TDX 官方 Amount 锚独立支持 |
| `turnover_rate` | `turnover_real` | 实际换手率 | 百分比候选；KPL 释义已撤回 |

这六项关系曾依据历史样本登记，现已从活动映射撤回。表格继续作为历史逐值比较记录，不能代表字段等价、同源或可替代；KPH 与 KPL 的其他响应叶字段仍按来源分别登记。

## 日期、证券身份与碰撞约束

- KPL 的 `trade_date` 从每条记录的 `zt_time` 时间戳按上海时区推导；若一个响应无法确认唯一交易日，采集器不写入可碰撞的逐股记录。
- AxData KPH 历史接口要求请求日早于自然日“今天”。采集器按 ZHB 补充交易日历选择不晚于采集目标日、且严格早于自然今天的最近有效交易日；实际日期写入 raw 顶层 `trade_date` 和 `meta.source_as_of_dates.kph`。采集目录日期仍记录在 `capture_date`。
- KPH 曾将 `920779`/`920202` 报为 `.SH`/`SSE`。采集器以六位数值代码作为股票键，不将交易所字段并入碰撞值；异常原始标识写入 `identity_observations` 并产生告警，等待上游修正后再确认交易所归属。
- 交易日和来源族分别记录为 `kph` 与 `kpl`。表中逐值对照属于历史比较记录，不建立活动 registry 映射；KPL 五条释义已恢复待验证，KPH 的活动字段状态以逐源注册表为准。

## 延后事项

KPH 涨停明细覆盖率和交易所标识仍需继续观察；KPH 跌停明细、1% 涨跌分布、市场情绪、封单量单位以及其余 AxData 接口仍按后续报告中的候选等级验证。本核验不把这些候选升级为主字典字段。
