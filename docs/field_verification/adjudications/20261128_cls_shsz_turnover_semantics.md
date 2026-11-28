# 2026-11-28 CLS 两市成交额字段来源内实证证据

复核人：Codex evidence review；复核日期：2026-11-28；网页核查时间：2026-11-28 15:34 Asia/Shanghai。

## 核验范围与来源路径

`市场源(market_sources)` 是项目中的复合采集容器。本裁决只指向其 CLS 子响应 `raw_market_sources.json → cls_market_emotion`，不把同容器的 KPL、KPH 等分支视为同一接口。`stock_common/sc_datasource/_misc.py:get_cls_market_emotion()` 调用 `levistock.market_emotion_cls()` 并返回非空结果；保留期验证摘要将接口登记为 `provider_family=cls`，原始落点为 `cls_market_emotion`。上游 Levistock 源码将方法对应到 `https://x-quote.cls.cn/v2/quote/a/stock/emotion`，并说明 `shsz_balance` 为两市成交额、`shsz_balance_change_px` 为较上日成交额变化；该仓库属于客户端包装层，不当作 CLS 官方 API 契约。

被审路径及原注册状态：

- `市场源(market_sources)::shsz_balance`：当前释义“两市成交额”，状态 `unverified`，`registry_status_only_single_source`。
- `市场源(market_sources)::shsz_balance_change_px`：当前释义“较上日成交额变化”，状态 `unverified`，`registry_status_only_single_source`。

## 保留样本与官方页面逐日核对

按 `MIN_CAPTURE_DATE=2026-10-15` 扫描，得到 26 个非空 `cls_market_emotion` 收盘响应批次。26 个 raw 子树均包含两个目标字段。父 `market_sources` 汇总状态为：`ok` 25 批, `partial` 1 批；唯一 `partial` 批次的错误路径是 `kpl_sentiment.__error__`，CLS 子响应和两个目标值仍存在，因此未将 KPL 的失败记作 CLS 字段缺失。所有样本的批次阶段记录为 `closed`。

每批均链接到财联社公开收盘报道，逐条检查文章正文中明示的报告日期、沪深两市成交额及较上一交易日放量/缩量金额。完整逐批值、原始显示单位、官方显示值、精度残差、报告标题/URL、采集元数据和 raw/meta SHA-256 见[逐批审计表](../research/20261128_cls_shsz_turnover_sample_audit.csv)；其规范 LF SHA-256 为 `ba9c6cb48548795bc83df3d788099a370b146303c75ae33cc27dc82414264bc5`。以下为几条直接页面示例：

- [11月12日每日收评](https://api3.cls.cn/share/article/2532758?app=&os=ios&sv=869)：沪深两市成交额 `1.93万亿`，较上一交易日放量 `2558亿`。
- [11月16日收评](https://m.cls.cn/detail/2535338)：成交额 `1.48万亿`，较上一交易日缩量 `1712亿`。
- [11月25日每日收评](https://api3.cls.cn/share/article/2544171?app=&os=android&sv=819)：成交额 `1.38万亿`，较上一交易日缩量 `2720亿`。
- [11月27日收盘报道](https://api3.cls.cn/share/article/2546762?app=&os=android&sv=825)：成交额 `2.0万亿`，较上一交易日放量 `6824亿`。

比较结果：成交额 `shsz_balance` 26/26 落在 CLS 同日收盘报道的原始显示精度内，其中 24 个样本与官方精确金额换算后数值相等，2 个样本按接口显示精度兼容：11月10日 raw `1.5万亿` 对 CLS `1.49万亿`，残差 `+100亿元`，raw 一位小数的半显示步长为 `500亿元`；11月18日 raw `1.37万亿` 对文章精确值 `13695.63亿元`，残差 `+4.37亿元`，raw 两位小数的半显示步长为 `50亿元`。这两项仅称精度兼容，不误报为精确相等，也不推导服务端舍入算法。

成交额变化 `shsz_balance_change_px` 26/26 与 CLS 报道逐项同方向、同金额：接口文本 `+N亿` 对应“放量 N 亿”，`-N亿` 对应“缩量 N 亿”。`px` 后缀不表示价格或百分比；本样本中的值是以亿元文本表示的成交额差额。比较按官方正文的上一交易日表述进行，未将自然日当成前一交易日。

## 字段结论与边界

- `shsz_balance`：CLS 市场情绪响应中的沪深两市成交额字段，值为保留原貌的金额文本（本样本以“万亿”表示）。全部 26 个收盘样本与财联社同日收盘报道相符。
- `shsz_balance_change_px`：CLS 市场情绪响应中的沪深两市成交额相对上一交易日的有符号变化金额文本；正号表示放量、负号表示缩量，样本单位为亿元。26/26 与官方报道的方向和数额相符。
- 不把新闻报道当作 CLS API 字段合同；本裁决是精确路径的来源内实证语义，不建立跨源映射，不推断计算公式、计量的交易所清单细节或盘中刷新策略。
- `market_emotion_cls` 未提供可用来源日期，样本 `source_as_of_date` 均为空。官方文章的报告日期和值匹配只用作各条样本的人工见证；不凭目录名、采集运行日或市场阶段为 CLS 建立自动日期规则，也不推广到其他端点或 CLS 子字段。
- 同一 26 批中 `preview_balance` 与 `shsz_balance`、`preview_balance_change_px` 与 `shsz_balance_change_px` 分别 26/26 同值；上游 Levistock 文档将前两者称为“今日预测量能/预测量能较上日变化”。现有样本全部为收盘阶段，无法区分预测与收盘实值，不在本次裁决中合并这四条路径，也不让两个 preview 字段退出未知队列。
- 每份原始响应与 `meta.json` 的逐批 SHA-256、父源成功状态和唯一 partial 原因记录在审计 CSV 中；不使用 `MIN_CAPTURE_DATE` 之前的样本。

本裁决仅确认两个精确 CLS 路径的语义与其样本显示单位，不更改 `市场源(market_sources)` 复合来源身份。
