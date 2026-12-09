# 第 127 轮：CLS 涨跌分布的 ZHB 交叉复核

2026-12-09。只补充三项已有 CLS 字段的证据，不修改其语义、同源身份、单位或日期规则。

## 8 个数据日的交叉证据

- 前七日的 CLS 数据日以[既有财联社文章日期锚和 raw/meta 摘要](../research/20261208_cls_ladder_count_sample_audit.csv)核对。12 月 4 日原始市场文件与[前次审计](../research/20261205_market_sources_up_down_dis_leaf_audit.csv)的 SHA-256 相同，现行 meta 因其他来源追加更新，但市场源仍是 12 月 5 日 04:41:56 的盘后成功记录。响应中的 37、27、58% 对上[财联社 12 月 4 日涨停分析](https://m.cls.cn/detail/2553070)；同日[连板股分析](https://m.cls.cn/detail/2553133)另提到 60 只跌停。
- 对每个数据日，只使用日期化 ZHB ZIP。按 `(market,code)` 去重、筛选业务日期，分别按 `tdxstat2.cfg[4]` 的收盘封单额正负统计；再以同包 `tipinfo.dat[5]`、`[10]` 最近一次触及相应涨跌停日期独立计算证券集合。这是同一提供方的两份内部旁证，不作为两个独立提供方。
- 8/8 的 `up_num` 和 `down_num` 与相应的正、负收盘封单计数分别完全匹配；各日两种 ZHB 计算所得证券集合亦一致。以 12 月 4 日为例，独立收盘参照为 39/62，而不含 ST、退市股的财联社文章涨停数是 37。验证广义的收盘涨停/跌停计数角色，不据两方日总数相同推断完整证券名单、具体 ST 过滤或跨源可替代。
- 对同包 `tdxstat.cfg[4]`，按股票市场代码与前缀识别股票，统计最后行情日早于归档日的股票；8/8 与 `suspend_num` 一致。当日 `tdxstat2.cfg` 日期合格的记录中，0 成交额计数均为 0；`tipinfo.dat[7]` 重大事项停牌**起始日**的当日新增事件数也不能解释每日全部停牌数。2026-12-04 的四个代号为 002717、603213、688059、688496；其中[岭南生态停牌公告](https://static.cninfo.com.cn/finalpage/2026-10-13/1225602315.PDF#page=1)、[镇洋发展停牌安排](https://big5.sse.com.cn/site/cht/www.sse.com.cn/disclosure/listedinfo/announcement/c/new/2026-11-27/603213_20261127_8YMO.pdf#page=2)、[华锐精密停复牌公告](https://static.cninfo.com.cn/finalpage/2026-12-05/1225709863.PDF#page=1)及[清越光电停牌确认](https://star.sse.com.cn/disclosure/listedinfo/announcement/c/new/2026-10-15/688496_20261015_HGNX.pdf#page=1)逐只支持。其他阶段的变动也可见[天普停牌](https://static.cninfo.com.cn/finalpage/2026-11-14/1225671956.PDF#page=1)和[复牌](https://static.cninfo.com.cn/finalpage/2026-11-19/1225678240.PDF#page=1)、[大烨智能单日停牌公告](https://static.cninfo.com.cn/finalpage/2026-11-25/1225686832.PDF#page=1)。不把久未更新当作通用停牌判定规则，尤其不判断退市流程阶段和盘中临停是否计入。
- 逐日复算、对照范围、股票集合差及归档摘要见[补充审计 CSV](../research/20261209_round127_cls_zhb.csv)。只保存为附加研究证据，不改注册表原有证据链，不创建跨源映射、来源替代或日期继承。未实时采集或刷新。
