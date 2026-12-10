# KPH 路线证据复核与 R142 更正

复核日期：2026-12-11。R142 初稿、逐行样本和结构化摘要保留作历史证据；本记录说明当前有效状态。

## R142 五个槽位的状态

R142 的 58/58 配对来自同一 KPH 提供方、同一数据日的两条不同接口路线。它证明这些记录存在路线对应关系，但不能单独证明以下路径的业务释义、单位、计算口径或接口可替代性。按项目当前方法，这五条恢复为 unverified / runtime_path_unregistered，规范名、释义和单位清空；58/58 比较保留为路线线索。

| 完整路径 | 同提供方路线吻合 | 当前处理 |
|:--|--:|:--|
| 开盘红(Levistock适配)::GetPlateInfo_w38.HisLimitResumption.list[].StockList[][8] | 58/58 | 未验证 |
| 开盘红(Levistock适配)::GetPlateInfo_w38.HisLimitResumption.list[].StockList[][12] | 58/58 | 未验证 |
| 开盘红(Levistock适配)::GetPlateInfo_w38.HisLimitResumption.list[].StockList[][13] | 58/58 | 未验证 |
| 开盘红(Levistock适配)::GetPlateInfo_w38.HisLimitResumption.list[].StockList[][14] | 58/58 | 未验证 |
| 开盘红(Levistock适配)::GetPlateInfo_w38.HisLimitResumption.list[].StockList[][15] | 58/58 | 未验证 |

## 撤回跨提供方活动映射

开盘红 KPH、开盘啦 KPL 与东财属于不同提供方族。8 条基于数值关系的 KPH-KPL / Eastmoney-KPL 活动映射已从 registry 移除，精确端点、旧关系、证据路径和原字段状态均保存在同目录结构化更正记录中。这表示这些数值关系不再驱动自动碰撞跳过，不表示字段释义必然不同。对应历史对照文档和样本继续保留。

历史字段矩阵也曾把已撤回语义挂在 `float_market_value`、`main_inflow`、`seal_amount`、`amount`、`max_seal` 和 `turnover_real` 下。本次在结构化更正中逐项登记并移除 9 条过时的 KPH 矩阵配对；原始字段路径仍留在 registry 和未知队列，其他来源及 KPL 的矩阵关系保留。

## 旧 KPH 字段语义

开盘红::market_cap、net_inflow、seal_amount、seal_money、turnover_rate 的原释义只依赖与 KPL 的数值对照。五条记录恢复为 unverified / status_missing，不是判为错误字段；旧元数据和样本统计保存在结构化快照中。出现 KPH 官方定义或来源内可区分证据后再重开。

六条 KPH 直接字段继续保留，但释义收窄为来源本地定义：limit_tag、limit_count、limit_time、reason、themes、turnover。`limit_tag` / `limit_count` 使用 KPH 自有 HisDaBanList 的完整历史样本；`limit_time`、`reason`、`themes` 指向 KPH 本地样本和产品说明；`turnover` 使用独立通达信官方 Amount 锚核验，不据此建立 KPH 与其他来源的活动映射。

`开盘红::industry_id` 的旧 E3 证据只有与 KPL 分类代码的数值对照，没有 KPH 自有字段契约或其他来源内证据。417/420 的吻合与 3 个差异能说明两组代码不能合并，却不足以单独确认 KPH 字段含义。本轮撤回其 E3 定案，恢复为未验证并登记重开条件；旧样本和定义保留在状态快照中。

2026-11-26 KPH HisDaBanList 的 58 条记录中，reason 与 themes 均非空，分别有 21 种与 50 种不同文本；45 条的原因文本与题材列表成员精确重合。这支持二者是不同粒度的 KPH 来源内文本字段，不支持合并。开盘红官方[复盘啦功能介绍](https://www.kaipanhong.com/article/40387)说明产品包含涨停原因、题材与利好语境，但没有公开本 API 的键级 schema。

本次只复核历史归档，不发起生产采集或补采。十一个恢复为未验证的路径已登记暂缓；出现 KPH 官方精确路径定义，或有可区分候选解释的合格 KPH 多日样本时再重开。
