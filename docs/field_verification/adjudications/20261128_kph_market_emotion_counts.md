# 开盘红 KPH market_emotion_kph 市场计数字段来源内实证

核验日期：2026-11-28。目标为 开盘红(Levistock适配) 的五条精确来源路径：rise_num、fall_num、zt、dt、sjzt。机器决定见同目录 JSON，逐批证据见[三批审计 CSV](../research/20261128_kph_market_emotion_counts_audit.csv)，规范 LF SHA-256：a4dd4a0e8ae362b3ee2d8edb2185b1cc0dfedc86d92c5f669d14803e71cec210。公开网页实际访问记录见[网页核验表](public_web/20261128_kph_market_emotion_counts.md)。

## 定案结论

| 完整来源路径 | 定案含义 | 单位 |
|---|---|---|
| 开盘红(Levistock适配)::rise_num | KPH market_emotion_kph 按请求交易日返回的上涨股票计数。该含义只描述 KPH 路径，不定义其他来源的上涨家数统计范围。 | 只 |
| 开盘红(Levistock适配)::fall_num | KPH market_emotion_kph 按请求交易日返回的下跌股票计数。 | 只 |
| 开盘红(Levistock适配)::zt | KPH market_emotion_kph 返回的涨停股票总数；留存响应满足 zt = sjzt + stzt。 | 只 |
| 开盘红(Levistock适配)::dt | KPH market_emotion_kph 返回的跌停股票总数；留存响应满足 dt = sjdt + stdt。 | 只 |
| 开盘红(Levistock适配)::sjzt | KPH market_emotion_kph 返回的非 ST 涨停股票数；留存响应中 zt - sjzt = stzt。 | 只 |

这是来源内语义定案，不建立 mappings，不把 Levistock 当作独立数据源，也不修改 市场源(market_sources) 或开盘啦 KPL 的同名路径。

## 精确请求与响应映射

- requirements.txt 固定 levistock==0.1.8。项目候选适配器 stock_common/sc_datasource/_misc.py::get_levistock_candidate_sample 将 kph_market_emotion 映射到 levistock.market.market_emotion_kph.market_emotion_kph(date=data_date)，归入 KPH 源族并经 KPH 限流器；探针原始响应独立保存在 levistock_candidate_raw.json，没有并入生产碰撞锚。
- 本机已安装的 Levistock 0.1.8 文件 levistock/market/market_emotion_kph.py 的 SHA-256 为 61374A7D68F057C59DD16F5B66D9055348C8622CF8676F03C4301AD81A8820B6。该包装层把 KPH info.ZT、info.DT、info.SJZT、info.SZJS、info.XDJS 分别映射到 zt、dt、sjzt、rise_num、fall_num；历史请求使用 KPH 主机 apphis.kaipanhong.com 与 HisZhangFuDetail/HisHomeDingPan，Day 参数取请求数据日。包装层文档不是 KPH 官方 API schema。
- 项目保留期 MIN_CAPTURE_DATE=2026-10-15 后，该候选路径共有 3 个成功请求样本（2026-10-23、2026-11-04、2026-11-17），各一次请求，包版本均为 0.1.8。每批 raw、validation、meta 原始 SHA-256 均在审计 CSV。未使用保留边界前样本。

## 样本与公开核对

| 请求日期 | rise_num | fall_num | zt | dt | sjzt | 已打开页面比较 |
|---|---:|---:|---:|---:|---:|---|
| 2026-10-23 | 4526 | 907 | 84 | 7 | 82 | 东方财富新闻：上涨 4526、下跌 909、涨停 84、跌停 7。上涨、涨停、跌停逐值吻合；下跌数相差 2。 |
| 2026-11-04 | 4667 | 779 | 121 | 10 | 118 | 东方财富新闻：上涨 4667、涨停 121、下跌 779；财富号复盘另报平盘 125、非 ST 涨停 118、跌停 10。核对字段逐值吻合。 |
| 2026-11-17 | 1326 | 4119 | 37 | 77 | 37 | 财富号复盘：上涨 1326、下跌 4119、涨停 37、跌停 77。核对字段逐值吻合；页面没有明确标注非 ST 涨停数。 |

另有两组内部一致性：

- zt = sjzt + stzt：84=82+2、121=118+3、37=37+0，三批全部成立。
- dt = sjdt + stdt：7=6+1、10=10+0、77=67+10，三批全部成立。

10 月 23 日公开报道的下跌家数为 909，KPH 响应为 907。两者差值保留为未解释口径差异，不归因于舍入、ST 处理或北交所范围。对 fall_num 的定案限于“KPH 返回的下跌股票计数”这一字段角色，不声明与其他平台的数值等价或统一统计全集。涨停/跌停页面统计也存在市场范围和“当日涨停”口径不明的边界；内部拆分关系只支持 KPH 自身字段角色。

## 日期与未决范围

- 三个 levistock_validation.json 均记录 date_status=request_parameter_match、eligible_for_request_aligned_comparison=true、eligible_for_date_comparison=false。KPH 候选响应没有回显 as_of_date；因此公开样本按显式请求日期对齐，仅用于本次字段角色核验，不取得正式来源日期资格，不加入行情碰撞日期锚，也不继承其他 KPH 端点的日期。
- 统计证券全集、停牌和零涨跌处理、交易板块范围、ST 识别规则、涨跌停判定条件及统计时点均未公开。字段角色已足以定案；这些边界不得反向作为跨源映射或精确公式已证实的依据。
- flat、sjdt、stdt、stzt、涨跌幅分布、金额及情绪文字不在本轮五路径范围，状态不变。

## 证据文件

- [Chrome 实际访问的公开页面与不可达页面记录](public_web/20261128_kph_market_emotion_counts.md)
- [保留期逐批 raw/meta 与公开数字审计](../research/20261128_kph_market_emotion_counts_audit.csv)
- [固定 Levistock 版本文档](https://pypi.org/project/levistock/0.1.8/)
- [开盘红官网](https://kaipanhong.com/)（仅确认产品身份，不提供本 API 字段契约）
