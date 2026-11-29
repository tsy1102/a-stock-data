# 未知字段轮动第 42 轮：东方财富龙虎榜路径与后续表现

## 本轮范围

复核 2026-11-29 一次性采集中的 Eastmoney 龙虎榜上下文单元，修正未限定响应容器的旧字段身份；按官方页面和留存响应核验字段。采集目标数据日为 2026-11-27，运行日为 2026-11-29（非交易日）。东财 `market_sources.dragon_tiger_today` 成功返回 50 条记录，0 错误、0 跳过；原采集元数据没有统计网络请求次数，本文不推断线端请求数。

龙虎榜上下文在 2026-11-27 之前没有可用的已登记采集单元样本。本轮盘点 26 个保留期采集目录：1 个单元有效响应（50 行）、7 个明确跳过、18 个没有该单元证据。跳过或未登记均不当作空响应。

## 路径身份修复与定案

扫描原始响应确认，39 个原来以裸字段名登记的键均位于完整路径 `dragon_tiger_today[].FIELD`。根级 `dragon_tiger_today` 是项目采集器保存的列表容器，根级 `trade_date` 是项目按最近已完成交易日派生并用于请求过滤的值；只有每条响应记录中的 `TRADE_DATE` 才是 Eastmoney 龙虎榜上榜/事件日期。故退役 39 个裸键并分别登记 39 个完整路径；容器与项目派生日期标为非上游字段。`market_sources` 是混合采集来源，未把这个单元的身份结论外推到整个来源族。

本轮有直接页面标签、采集样本和源内关系证据的 31 个字段已按完整路径写入主注册表：16 个官网页面可见列、3 个同响应金额别名、8 个有界定的来源内角色，以及后续表现的 D1/D2/D5/D10。官方龙虎榜详情页列出净买/买入/卖出/成交金额、市场总成交额、比例、换手率、流通市值、上榜原因，并在扩展表头列出“上榜后1日/2日/5日/10日”；[字段证据](../adjudications/20261129_eastmoney_lhb_field_semantics_evidence.md)保留了页面样本和 50 行接口审计。

31 个定案路径的字段名分组如下：`TRADE_DATE`、`SECURITY_CODE`、`SECURITY_NAME_ABBR`、`CLOSE_PRICE`、`CHANGE_RATE`、`BILLBOARD_NET_AMT`、`BILLBOARD_BUY_AMT`、`BILLBOARD_SELL_AMT`、`BILLBOARD_DEAL_AMT`、`ACCUM_AMOUNT`、`DEAL_NET_RATIO`、`DEAL_AMOUNT_RATIO`、`TURNOVERRATE`、`FREE_MARKET_CAP`、`EXPLAIN`、`EXPLANATION`；`SUM_BUY_AMT`、`SUM_SELL_AMT`、`NET_BS_AMT`；`MARKET`、`SECUCODE`、`SECURITY_INNER_CODE`、`TRADE_ID`、`TRADE_MARKET`、`TRADE_MARKET_CODE`、`SECURITY_TYPE_CODE`、`CHANGE_TYPE`；以及 `D1_CLOSE_ADJCHRATE`、`D2_CLOSE_ADJCHRATE`、`D5_CLOSE_ADJCHRATE`、`D10_CLOSE_ADJCHRATE`。所有身份均带 `dragon_tiger_today[]` 完整路径前缀。

对后续表现补采一段保留期内历史：通过项目 Eastmoney 适配器查询 2026-10-15 至 2026-10-20，返回 294 行、四个来源交易日，覆盖 66、66、80、82 行。D1、D2、D5 分别有 286 个非空值，D10 有 279 个。按官方页面期限列与接口中的 `CLOSE_ADJCHRATE` 字段登记为“上榜后第 N 日收盘复权涨跌幅表现值”，单位 `%`；证据不宣称独立复算精确复权基准。历史原文见[接口补样](20261129_eastmoney_lhb_followup_rows_20261015_20261020.json)及[字段裁决](../adjudications/20261129_eastmoney_lhb_forward_returns_evidence.md)。

来源目录校验中，39 个已登记裸键均在唯一有效响应批次里出现；逐路径频次和文件哈希见[路径清单](20261129_market_sources_lhb_registry_path_occurrences.csv)、[保留目录盘点](20261129_market_sources_lhb_path_inventory.csv)及[路径身份审定](../adjudications/20261129_eastmoney_lhb_path_identity.md)。

11 月 29 日的一次性补采将 `dragon_tiger_today[]` 与项目派生的 `trade_date` 追加到 11/27 目标数据目录；因此目录原始文件和运行侧车元数据哈希均更新。追加审计清单[market_sources 原始文件追加审计](20261129_market_sources_raw_append_audit.json)记录前后文件摘要、50 行新增响应、运行元数据和 10 个既有来源数据分支的规范 JSON 摘要；逐分支复核证明旧业务数据未变。11/28 产生的 CLS 审计仍保留其当时的 raw/meta 摘要与元数据，测试按该审计时点核验，再独立核对当前侧车，避免把历史证据改写成新采集状态。

## 尚未破解的字段

以下 8 个龙虎榜完整路径继续标记为未知，不用推测填字典：

- `BUY_RATIO`、`SELL_RATIO`：294 行历史样本中，分别只有 133/294、143/294 行与买/卖金额除以 `ACCUM_AMOUNT` 的朴素比例在 0.02 个百分点内吻合；该关系不具备全样本一致性，且不是官网所示的龙虎榜成交额占比字段。
- `BUY_SEAT`、`SELL_SEAT`、`BUY_SEAT_NEW`、`SELL_SEAT_NEW`：旧键与 `_NEW` 文本化后在 294/294 行相等，但值形如 `13131`、`33131` 的多位编码没有找到官方位定义；相等只证明本批响应中的同值关系，不代表已破解编码。
- `D20_CLOSE_ADJCHRATE`、`D30_CLOSE_ADJCHRATE`：历史样本分别有 279/294、126/294 个非空值，但东方财富页面可见表头只明确列 1/2/5/10 日。尚未取得能将 D20/D30 与官方展示字段绑定的一手证据，暂不定案。

当前 2026-11-27 样本的六个后续表现列全为空，是因采集时后续日期尚未发生，不能判成恒空字段。行级日期及日期域规则仍以 `TRADE_DATE` 为准。

## 碰撞与回归

7 日报告按交易日只加载 6 个有采集资料的日期目录，覆盖 7 个行情交易日；对撞主攻目标 14，L1/L1-C/L4 与首次新候选均为 0。单一有效龙虎榜日期不满足多日碰撞门槛，因此本轮语义裁决使用官网定义与接口样本，不宣称多日数值碰撞。最终快照见[本轮碰撞报告](../20261129/round42_eastmoney_lhb/20261129_collision_report.md)。

修复了候选字段类别误用来源名子串的缺陷：`market_sources` 不再令所有字段误判为标识符；日期类型仅根据末级完整路径 token 精确判断，`market_sources` 下的日期字段可以进入日期语义检查。龙虎榜数组记录保留完整路径并从行级 `TRADE_DATE` 取日期；不再把数组字段扁平化成与其他接口路径混淆的裸键。

## 轮次结果

- 完整路径字段：39 条新增；39 条裸路径退役；容器与派生日期各 1 条重分类。
- 语义定案：31 条字段路径（本轮主字典 verified 增加 31）；未创建跨源映射。
- 未破解龙虎榜字段：12 降至 8。
- 主字典默认待破解：较第 41 轮的日常来源路径 544 降至 511，全部来源路径 664 降至 631；净减少 33 条（31 个完整路径定案及容器/派生字段重分类）。
- 证据日期：最新有效日 2026-11-27；今天（2026-11-29）无需再次运行采集。

## 下一轮线索

先为 BUY/SELL_RATIO 找到其生产接口和分母，再使用买卖席位明细接口对照席位编码；若无法找到官方代码表，保留未知。D20/D30 应等待官方页面、官方客户端或同一数据契约的明确列定义；出现非空样本本身不足以定案。
