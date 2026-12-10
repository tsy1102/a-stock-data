# KPL 字段语义跨来源证据撤回

复核日期：2026-12-11。本记录修正对 KPL 的五条来源字段释义。KPH 与 KPL 是不同产品和来源族；历史逐值相同只保留为旧样本关系，不能单独解释 KPL 字段。

## 撤回范围

2026-10-23 的四条 `link_verified` 裁决把 KPL 路径与 KPH 字段配对；`seal_amount` 的早期记录也以 KPH/KPL 同值作为主要解释依据。它们证明了所选日期、证券和数值上的相等，未验证 KPL 精确路径自身的字段定义、单位或统计口径。按当前来源隔离规则，五条 KPL 字段恢复为 `unverified / historical_meaning_withdrawn_unresolved`，清空活动规范名、释义、单位和参考状态；原裁决和逐值样本保留在历史记录中。

| KPL 完整来源身份 | 旧解释 | 当前状态 | 重开条件 |
|:--|:--|:--|:--|
| `开盘啦(kpl_limit_up_detail)::zt_time` | 涨停时间，Unix 秒 | 未验证 | KPL 精确接口资料或来源内页面核对能解释此路径、时区和事件口径 |
| `开盘啦(kpl_limit_up_detail)::max_seal` | 最大封单金额，元 | 未验证 | KPL 精确路径与官方产品字段标签、单位和统计时点核实 |
| `开盘啦(kpl_limit_up_detail)::seal_amount` | 封单量，单位未确认 | 未验证 | KPL 精确路径与官方产品字段标签和数量单位核实 |
| `开盘啦(kpl_limit_up_detail)::main_inflow` | 主力净流入，元 | 未验证 | KPL 精确路径与官方产品字段标签、符号和计算期间核实 |
| `开盘啦(kpl_limit_up_detail)::turnover_real` | 实际换手率，百分比 | 未验证 | KPL 精确路径与官方产品字段标签、分母和更新时间核实 |

上述路径在项目采集与适配器中仍存在；本次只撤回语义定案，不删除 raw、解析器或采集单元。

## 保留的 KPL 来源内结论

`amount` 的成交额释义由 KPL 样本与 ZHB/TDX 官方 Amount 定义锚的 12 组同日对照支持，单位为元；其状态不撤回。为避免把历史 KPH 比较写成当前定义，本次将释义收窄为“KPL DailyLimitPerformance 当日成交额；与 TDX Amount 定义锚核验”，并保留精确残差与样本日期，不声称 KPL 与 TDX 来源可替代。

## `zt_time` 的日期证据与业务释义分离

`zt_time` 的涨停业务释义、精确事件口径和单位仍为未验证；旧同值对照不再作语义依据。单独保留 2026-11-23 的来源内日期审计：22 个归档数据日的 1,259 条 KPL 行中，Unix 秒换算后的北京时间日期与归档目录目标数据日 1,259/1,259 相同；项目写入的响应 `trade_date` 由同一 `zt_time` 计算，属于派生值，不计作独立印证。该结果只允许把 `zt_time` 的日期部分作为同一行的日期见证，不能把它提升为字段语义锚、涨停事件定义或更新时间定义。`temporal_policy.json` 以本记录哈希、精确路径和 1,259/1,259 样本门槛绑定这项日期证据；仅当 registry 状态仍是 `unverified`、且目标字段与见证字段来自同一个 `capture_folder` 时生效。

其他经过 KPL 原始路径、适配器映射或来源内样本复核的字段维持原状态。每个来源仍独立核验；本记录没有创建、恢复或启用 KPH-KPL 字段映射。

## 公开资料线索

[Tushare `kpl_list` 接口说明](https://tushare.pro/document/2?doc_id=347)列出 `lu_time`、`net_change`、`limit_order`、`amount`、`turnover_rate`、`free_float`、`lu_limit_order` 等字段及描述。这是第三方客户端文档提供的候选标签，不是 KPL 官方 API schema，也没有给出项目 `raw_columns` 到这些键的精确映射；因此本轮不以该文档恢复五项释义。它可用于下一轮按 KPL 独立路线寻找可核验的字段路径和官方产品标签。

## 矩阵和破解队列

从语义矩阵移除四条现存的 KPL 规范名配对（`main_inflow`、`max_seal`、`seal_amount`、`turnover_real`），并撤销一条 `source_field_addenda` 错把 KPL `zt_time` 投影到矩阵字段 `zt_time` 的历史增补。`limit_time`/KPL 规范配对原本不在当前矩阵中。五个旧 E3 补录退出活动增补；旧释义与状态快照仍保存在逐源裁决历史和本更正决策中。所有原始路径均保留并进入未知字段队列。Tushare 文档与旧 KPH/KPL 同值样本只作为研究线索，不能替代 KPL 精确路径核验。
