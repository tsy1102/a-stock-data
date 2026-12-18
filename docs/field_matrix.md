# 字段×源矩阵

> 本文件由 `scripts/gen_field_matrix.py` 从字段登记表生成；请修改 registry 后重生成。

<!-- GEN:field-matrix -->

### 零·B 字段×源总表（自动生成，勿手改）

> 生成：`scripts/gen_field_matrix.py`（Phase 2 起从 field_registry.json 单一真相源读取，不再解析 field_dict.md 体积）。共 2386 个字段 / 2663 条字段×源记录（去重配对口径，取代旧版按行出现的 1412 重复计数）。

> 来源展示顺序为易→难的风险参考，不代表运行时调用优先级；TDX-0x0010/F10 与 TDX-eltdx 属同一来源族，不能按独立来源计证据。（V17.0.7 层级定案；2026-09-07 thsdk 已退役，不再列为活体源）：ZHB（离线零网络）→ TDX TCP（0x0010/F10/eltdx）→ 腾讯（不封 IP）→ **同花顺-fuyao（官方 REST，盘后可查+独立风控域，V17.0.7 升为财务 TTM 族主源）** → 新浪 → 巨潮 → 东财（限流最严）→ 其他。

> 字段名基于章节标题分类推断，精确接口见各节；正文修改后重跑本脚本即同步。

**B.1 多来源字段（214 个；表示登记了多个来源标签，不等同于独立来源，也不是运行时 fallback 表）**

| 字段 | 登记来源标签数 | 来源标签（按风险参考顺序） |
|:---|:---:|:---|
| amount | 10 | TDX-0x0010/F10、TDX-eltdx、开盘啦(kpl_w8)、开盘红、AxData、东财、TDX(双命名源)、ZHB-tdxstat2、市场源(market_sources)、开盘啦(kpl_limit_up_detail) |
| change_pct | 8 | TDX-0x0010/F10、TDX-eltdx、开盘啦(kpl_w8)、AxData、ZHB-tdxstat、东财-push2ex、市场源(market_sources)、开盘啦(kpl_limit_up_detail) |
| name | 7 | TDX-0x0010/F10、TDX-eltdx、FTShare REST、同花顺-fuyao、开盘啦(kpl_w8)、AxData、东财 |
| price | 7 | TDX-0x0010/F10、TDX-eltdx、开盘啦(kpl_w8)、东财、TDX(双命名源)、东财-push2ex、开盘啦(kpl_limit_up_detail) |
| open | 5 | TDX-eltdx、FTShare REST、新浪、AxData、TDX(双命名源) |
| code | 4 | TDX-0x0010/F10、TDX-eltdx、开盘啦(kpl_w8)、东财 |
| date | 4 | TDX-0x0010/F10、TDX-eltdx、AxData、东财 |
| high | 4 | TDX-eltdx、FTShare REST、AxData、TDX(双命名源) |
| limit_time | 4 | TDX-0x0010/F10、开盘红、市场源(market_sources)、开盘红(Levistock适配) |
| low | 4 | TDX-eltdx、FTShare REST、AxData、TDX(双命名源) |
| pe_ttm | 4 | TDX-eltdx、FTShare REST、开盘啦(kpl_w8)、ZHB-tdxstat |
| seal_amount | 4 | TDX-eltdx、开盘红、AxData、东财-push2ex |
| turnover | 4 | FTShare REST、新浪、开盘红、新浪(扩展API) |
| [14] | 3 | ZHB-tdxstat、ZHB-tipinfo、新浪(hq.sinajs) |
| [24] | 3 | ZHB-tdxstat、新浪(hq.sinajs)、腾讯(qt.gtimg) |
| amplitude | 3 | FTShare REST、开盘啦(kpl_w8)、开盘啦(kpl_limit_up_detail) |
| change | 3 | TDX-eltdx、FTShare REST、AxData |
| change_type | 3 | TDX-0x0010/F10、东财、市场源(market_sources) |
| close | 3 | TDX-eltdx、FTShare REST、东财 |
| eps_annual(f160) | 3 | 同花顺-fuyao、东财、东财-push2(stock/get) |
| fund_mid_buy | 3 | 东财-push2(stock/get)、东财-ulist239(np/get)、东财-资金流(em_fund_flow) |
| fund_mid_sell | 3 | 东财-push2(stock/get)、东财-ulist239(np/get)、东财-资金流(em_fund_flow) |
| fund_mid_today | 3 | 东财-push2(stock/get)、东财-ulist239(np/get)、东财-资金流(em_fund_flow) |
| limit_count | 3 | TDX-0x0010/F10、开盘红、开盘红(Levistock适配) |
| net_profit_annual(f109) | 3 | 同花顺-fuyao、东财、东财-push2(stock/get) |
| ocf_ttm(f103) | 3 | 同花顺-fuyao、东财、东财-push2(stock/get) |
| open_amount | 3 | TDX-eltdx、AxData、TDX(双命名源) |
| rank | 3 | TDX-0x0010/F10、TDX-eltdx、东财 |
| rise_speed | 3 | TDX-eltdx、AxData、TDX(双命名源) |
| stock_name | 3 | 同花顺-fuyao、AxData、东财-push2ex |
| time | 3 | TDX-0x0010/F10、TDX-eltdx、东财 |
| turnover_rate | 3 | FTShare REST、开盘红、东财 |
| 行情 | 3 | TDX-0x0010/F10、同花顺-fuyao、东财 |
| ChangeStatistics | 2 | TDX-0x0010/F10、开盘啦(kpl) |
| DailyLimitPerformance | 2 | TDX-0x0010/F10、开盘啦(kpl) |
| GetPlate_Info_QJ | 2 | TDX-0x0010/F10、开盘啦(kpl) |
| H 股上一香港交易日收盘价 | 2 | 东财-push2(stock/get)、东财-ulist239(np/get) |
| RQJMG | 2 | akshare、东财 |
| RealRankingInfo | 2 | TDX-0x0010/F10、开盘啦(kpl) |
| RiseFallAnalysis | 2 | TDX-0x0010/F10、开盘啦(kpl) |
| ZhiShuStockList_W8 | 2 | TDX-0x0010/F10、开盘啦(kpl) |
| [16] | 2 | ZHB-tdxstat、新浪(hq.sinajs) |
| [22] | 2 | 新浪(hq.sinajs)、腾讯(qt.gtimg) |
| [26] | 2 | 新浪(hq.sinajs)、腾讯(qt.gtimg) |
| [28] | 2 | 新浪(hq.sinajs)、腾讯(qt.gtimg) |
| actual_float_mv | 2 | 开盘啦(kpl_w8)、开盘啦(kpl_limit_up_detail) |
| amplitude_pct | 2 | AxData、东财-push2ex |
| auction_prev_volume_ratio | 2 | TDX-eltdx、AxData |
| category_name | 2 | TDX-eltdx、TDX(双命名源) |
| change_rate | 2 | FTShare REST、东财 |
| changqifuzhai | 2 | TDX-0x0010/F10、TDX(双命名源) |
| circulating_shares | 2 | TDX-eltdx、TDX(双命名源) |
| emRatingCode | 2 | 东财、reports |
| emRatingValue | 2 | 东财、reports |
| eps_raw | 2 | TDX-eltdx、TDX(双命名源) |
| exchange | 2 | TDX-eltdx、AxData |
| f13 | 2 | 东财-clist、东财-push2(stock/get) |
| fenhong | 2 | TDX-eltdx、TDX(双命名源) |
| float_market_value | 2 | TDX-eltdx、AxData |
| float_shares | 2 | TDX-eltdx、AxData |
| free_float_market_value | 2 | TDX-eltdx、AxData |
| free_float_shares | 2 | TDX-eltdx、AxData |
| fund_large_buy | 2 | 东财-push2(stock/get)、东财-资金流(em_fund_flow) |
| fund_large_sell | 2 | 东财-push2(stock/get)、东财-资金流(em_fund_flow) |
| fund_large_today | 2 | 东财-push2(stock/get)、东财-资金流(em_fund_flow) |
| fund_main_buy | 2 | 东财-push2(stock/get)、东财-资金流(em_fund_flow) |
| fund_main_sell | 2 | 东财-push2(stock/get)、东财-资金流(em_fund_flow) |
| fund_main_today | 2 | 东财-push2(stock/get)、东财-资金流(em_fund_flow) |
| fund_small_buy | 2 | 东财-push2(stock/get)、东财-资金流(em_fund_flow) |
| fund_small_sell | 2 | 东财-push2(stock/get)、东财-资金流(em_fund_flow) |
| fund_small_today | 2 | 东财-push2(stock/get)、东财-资金流(em_fund_flow) |
| fund_super_buy | 2 | 东财-push2(stock/get)、东财-资金流(em_fund_flow) |
| fund_super_sell | 2 | 东财-push2(stock/get)、东财-资金流(em_fund_flow) |
| fund_super_today | 2 | 东财-push2(stock/get)、东财-资金流(em_fund_flow) |
| gudongrenshu | 2 | TDX-0x0010/F10、TDX(双命名源) |
| industry_id | 2 | 开盘红、开盘红(Levistock适配) |
| ipo_date | 2 | TDX-0x0010/F10、TDX-eltdx |
| item_tongbi | 2 | 新浪、新浪(扩展API) |
| item_value | 2 | 新浪、新浪(扩展API) |
| jing_li_run_raw_float | 2 | TDX-eltdx、TDX(双命名源) |
| jingyingxianjinliu | 2 | TDX-0x0010/F10、TDX(双命名源) |
| jingzichan | 2 | TDX-0x0010/F10、TDX(双命名源) |
| kph_industry_limit_up_count | 2 | 开盘红、开盘红(Levistock适配) |
| kpl_market_highest_consecutive_limit_up_board_count | 2 | 开盘啦(kpl)、市场源(market_sources) |
| kpl_market_large_drawdown_stock_count | 2 | 开盘啦(kpl)、市场源(market_sources) |
| kpl_market_limit_up_count | 2 | 开盘啦(kpl)、市场源(market_sources) |
| kpl_market_sentiment_guidance_text | 2 | 开盘啦(kpl)、市场源(market_sources) |
| kpl_market_sentiment_response_date | 2 | 开盘啦(kpl)、市场源(market_sources) |
| kpl_market_sentiment_score | 2 | 开盘啦(kpl)、市场源(market_sources) |
| lastEmRatingName | 2 | 东财、reports |
| last_price | 2 | TDX-eltdx、AxData |
| limit_board_text | 2 | TDX-eltdx、AxData |
| limit_down_price | 2 | TDX-eltdx、AxData |
| limit_stat_days | 2 | TDX-eltdx、AxData |
| limit_status | 2 | TDX-eltdx、AxData |
| limit_tag | 2 | 开盘红、开盘红(Levistock适配) |
| limit_up_count_in_stat_days | 2 | TDX-eltdx、AxData |
| limit_up_price | 2 | TDX-eltdx、AxData |
| limit_up_streak_count | 2 | 东财-push2ex、开盘啦(kpl_limit_up_detail) |
| limit_up_streak_days | 2 | TDX-eltdx、AxData |
| liu_tong_gu_ben_raw_float | 2 | TDX-eltdx、TDX(双命名源) |
| liudongfuzhai | 2 | TDX-0x0010/F10、TDX(双命名源) |
| liutongguben | 2 | TDX-0x0010/F10、TDX(双命名源) |
| locked_amount | 2 | TDX-eltdx、AxData |
| main_buy | 2 | 开盘啦(kpl_w8)、开盘啦(kpl_limit_up_detail) |
| main_sell | 2 | 开盘啦(kpl_w8)、开盘啦(kpl_limit_up_detail) |
| margin_trading.balance_gr | 2 | 东财、东财-datacenter(英文键) |
| margin_trading.chg_5d | 2 | 东财、东财-datacenter(英文键) |
| margin_trading.rqjmg | 2 | 东财、东财-datacenter(英文键) |
| margin_trading.rzche_10d | 2 | 东财、东财-datacenter(英文键) |
| margin_trading.rzche_5d | 2 | 东财、东财-datacenter(英文键) |
| margin_trading.rzjme | 2 | 东财、东财-datacenter(英文键) |
| market | 2 | TDX-0x0010/F10、东财 |
| market_cap | 2 | FTShare REST、开盘红 |
| meigujingzichan | 2 | TDX-0x0010/F10、TDX(双命名源) |
| min2_amount | 2 | TDX-eltdx、AxData |
| net_profit_period(f105) | 2 | 同花顺-fuyao、东财 |
| net_profit_yuan | 2 | TDX-eltdx、TDX(双命名源) |
| netamount | 2 | 新浪、新浪(扩展API) |
| northbound_hold.change_ratio | 2 | 东财、东财-datacenter(英文键) |
| northbound_hold.date | 2 | 东财、东财-datacenter(英文键) |
| northbound_hold.hold_ratio | 2 | 东财、东财-datacenter(英文键) |
| northbound_hold.hold_shares | 2 | 东财、东财-datacenter(英文键) |
| northbound_hold.market_cap | 2 | 东财、东财-datacenter(英文键) |
| one_word | 2 | TDX-0x0010/F10、市场源(market_sources) |
| open_change_pct | 2 | TDX-eltdx、AxData |
| open_prev_amount_ratio | 2 | TDX-eltdx、AxData |
| open_prev_seal_ratio | 2 | TDX-eltdx、AxData |
| open_price | 2 | TDX-eltdx、AxData |
| open_turnover_z | 2 | TDX-eltdx、AxData |
| open_volume_hand | 2 | TDX-eltdx、AxData |
| open_volume_ratio | 2 | TDX-eltdx、AxData |
| opendate | 2 | 新浪、新浪(扩展API) |
| opening_rush | 2 | TDX-eltdx、AxData |
| peigu | 2 | TDX-eltdx、TDX(双命名源) |
| peigujia | 2 | TDX-eltdx、TDX(双命名源) |
| period | 2 | TDX-eltdx、同花顺-fuyao |
| popular | 2 | TDX-0x0010/F10、市场源(market_sources) |
| pre_close | 2 | TDX-eltdx、AxData |
| predictNextTwoYearPe | 2 | 东财、reports |
| predictNextYearPe | 2 | 东财、reports |
| predictThisYearPe | 2 | 东财、reports |
| prev2_seal_amount | 2 | TDX-eltdx、AxData |
| prev_amount | 2 | TDX-eltdx、AxData |
| prev_close | 2 | FTShare REST、新浪 |
| prev_open_amount | 2 | TDX-eltdx、AxData |
| prev_open_volume_hand | 2 | TDX-eltdx、AxData |
| prev_seal_amount | 2 | TDX-eltdx、AxData |
| quote_price_precision_digits | 2 | 东财-push2(stock/get)、东财-ulist239(np/get) |
| reading_num | 2 | 东财、财联社(cls) |
| revenue_ttm(f104) | 2 | 同花顺-fuyao、东财 |
| seal_prev_ratio | 2 | TDX-eltdx、AxData |
| seal_to_amount_ratio | 2 | TDX-eltdx、AxData |
| seal_to_float_ratio | 2 | TDX-eltdx、AxData |
| short_turnover | 2 | TDX-eltdx、AxData |
| songzhuangu | 2 | TDX-eltdx、TDX(双命名源) |
| stat.cash_reserve_wan | 2 | ZHB、ZHB-tdxstat |
| stat.change_20k_bar | 2 | ZHB、ZHB-tdxstat |
| stat.change_60k_bar | 2 | ZHB、ZHB-tdxstat |
| stat.change_pct | 2 | ZHB、ZHB-tdxstat |
| stat.change_pct_1d | 2 | ZHB、ZHB-tdxstat |
| stat.change_pct_2d | 2 | ZHB、ZHB-tdxstat |
| stat.net_profit_kcf | 2 | ZHB、ZHB-tdxstat |
| stat.other_qy_jzc | 2 | ZHB、ZHB-tdxstat |
| stat.pre_receive_zj | 2 | ZHB、ZHB-tdxstat |
| stat.rd_input_fee | 2 | ZHB、ZHB-tdxstat |
| stat2.high_52w | 2 | ZHB、ZHB-tdxstat2 |
| stats_date | 2 | TDX-eltdx、AxData |
| symbol | 2 | FTShare REST、AxData |
| themes | 2 | 开盘红、开盘红(Levistock适配) |
| total_assets_yuan | 2 | TDX-eltdx、TDX(双命名源) |
| total_shares | 2 | TDX-eltdx、TDX(双命名源) |
| trade | 2 | 新浪、新浪(扩展API) |
| updated_date | 2 | TDX-0x0010/F10、TDX-eltdx |
| vol_rise_speed | 2 | TDX-eltdx、AxData |
| volume | 2 | FTShare REST、AxData |
| year_limit_up_days | 2 | TDX-eltdx、AxData |
| yingshouzhangkuan | 2 | TDX-0x0010/F10、TDX(双命名源) |
| zhuyingshouru | 2 | TDX-0x0010/F10、TDX(双命名源) |
| zibengongjijin | 2 | TDX-0x0010/F10、TDX(双命名源) |
| zong_gu_ben_raw_float | 2 | TDX-eltdx、TDX(双命名源) |
| zong_zi_chan_raw_float | 2 | TDX-eltdx、TDX(双命名源) |
| zongguben | 2 | TDX-0x0010/F10、TDX(双命名源) |
| zongzichan | 2 | TDX-0x0010/F10、TDX(双命名源) |
| 上市日期 | 2 | 东财、reports |
| 买一量 | 2 | 东财、东财-ulist239(np/get) |
| 价值 | 2 | 腾讯、新浪 |
| 全市场快照 | 2 | TDX-0x0010/F10、同花顺-fuyao |
| 卖一量 | 2 | 东财、东财-ulist239(np/get) |
| 封单额 | 2 | 同花顺-fuyao、东财 |
| 市净率 | 2 | 同花顺-fuyao、东财 |
| 市场情绪 | 2 | TDX-0x0010/F10、同花顺-fuyao |
| 市现率 | 2 | 同花顺-fuyao、东财 |
| 市盈率(TTM) | 2 | 同花顺-fuyao、东财 |
| 市销率 | 2 | 同花顺-fuyao、东财 |
| 开盘价 | 2 | 同花顺-fuyao、东财 |
| 成交量 | 2 | 同花顺-fuyao、东财 |
| 成交额 | 2 | 同花顺-fuyao、东财 |
| 最低价 | 2 | 同花顺-fuyao、东财 |
| 最高价 | 2 | 同花顺-fuyao、东财 |
| 板块强度 | 2 | TDX-0x0010/F10、同花顺-fuyao |
| 板块轮动 | 2 | TDX-0x0010/F10、同花顺-fuyao |
| 流通市值 | 2 | 同花顺-fuyao、东财 |
| 涨停池 | 2 | TDX-0x0010/F10、同花顺-fuyao |
| 涨跌幅 | 2 | TDX-0x0010/F10、东财 |
| 涨跌额 | 2 | 同花顺-fuyao、东财 |
| 现价 | 2 | 同花顺-fuyao、东财 |
| 股东户数 | 2 | TDX-0x0010/F10、akshare |
| 行业 | 2 | TDX-0x0010/F10、东财 |
| 行情百分比/比例缩放位数 | 2 | 东财-push2(stock/get)、东财-ulist239(np/get) |
| 资金 | 2 | TDX-0x0010/F10、东财 |
| 资金流 | 2 | TDX-0x0010/F10、akshare |
| 返回 | 2 | 腾讯、新浪 |
| 连板天数 | 2 | 同花顺-fuyao、东财 |

**B.2 单来源关系字段（2172 个；仅登记一个来源标签）**

- **ZHB（77）**：A 实时、B 准实时、C 日频、D 静态、PE TTM、shareholder_change_date、shareholder_change_shares_wan、stat.board_count、stat.change_10d、stat.change_10k_bar、stat.change_20d、stat.change_30d、stat.change_30k_bar、stat.change_5d、stat.change_5k_bar、stat.change_60d、stat.change_ytd、stat.code、stat.date、stat.dividend_yield、stat.employee_count、stat.free_ltgb、stat.market、stat.pe_dynamic、stat.pe_ttm、stat.shape_value、stat.streak_days、stat.unknown_2、stat.unknown_26、stat.unseal_date、stat.zt_count、stat.zt_lianban、stat.zt_streak_cycle、stat.zt_type_code、stat2.amount、stat2.amount_1d、stat2.amount_2d、stat2.change_250k_bar、stat2.change_30k_bar、stat2.change_30k_bar_ref、stat2.change_mtd、stat2.code、stat2.date、stat2.industry_code、stat2.ipo_price、stat2.low_52w、stat2.main_net_buy_amount、stat2.main_net_buy_amount_1d、stat2.main_net_buy_hands、stat2.main_net_buy_hands_1d、stat2.market、stat2.zt_seal_amount、stat2.zt_seal_amount_1d、stat2.zt_seal_amount_2d、tipinfo.code、tipinfo.disclose_date、tipinfo.div_amount、tipinfo.div_date、tipinfo.eps、tipinfo.equity_incentive_date
  - … 其余 17 个见正文
- **TDX-0x0010/F10（164）**：*ST湘邮、BKFenShiZhiBo、C中芯、DR 茅台、GetBaseFaceListZDEvnArtNew、GetDayBaseFaceListZDEvnArt、GetDayNewHigh_W28、GetGPCPHBTS_Tag、GetInfo、GetPanKou、GetStockList、GetYTFP_BKHX、GetYTFP_SCTD、Index、InfoBKR、MarketStockZDNum、NewGetList、N百花医药、ST百花医药、SharpWithdrawal、SonPlate_Info、Theme、XD、XR、[..、[verify、all、api、axdata_verify.md)、axdata_verify.md](verify、balance_sheet` 资产负债表、belong、cash_flow` 现金流量表、client_fields_enum.md)、client_fields_enum.md](verify、color、comment_desire、comment_focus、comment_org、comment_score、cunhuo、dates、em_indicators.md)、em_indicators.md](verify、em_tableheader_ids.md)、em_tableheader_ids.md](verify、field_verification、ft_daec_market_snapshot、ft_daec_prev_closes、ft_daec_stocks_all、ft_limit_event_timeline_3s、ft_limit_up_pool_yesterday、ft_stock_comment_em、ft_stock_comment_score_em、ftshare_fields_mirror.md)、ftshare_fields_mirror.md](verify、fuyao_api_full.md)、fuyao_api_full.md](verify、getLongByPlate、getPlateDayChart
  - … 其余 104 个见正文
- **TDX-eltdx（227）**：AuctionPoint.index、AuctionPoint.matched_volume、AuctionPoint.minute_of_day_raw、AuctionPoint.price、AuctionPoint.price_milli、AuctionPoint.record_hex、AuctionPoint.reserved_zero_0e、AuctionPoint.second_raw、AuctionPoint.time_label、AuctionPoint.time_seconds、AuctionPoint.unmatched_direction_raw、AuctionPoint.unmatched_volume、Enum `Market、FinanceInfo`（财务）、FundFlow、HistoricalFundFlow、KlineCategory、MarketStat、SecurityBar`（K 线）、SecurityInfo`（证券列表）、SecurityQuote`（五档）、XdxrRecord`（除权除息）、absolute_index、active1、active2、adjust、adjust_mode、adjust_mode_raw、after_outer_raw、alignment_status、amount_raw、auction_matched_volume、auction_unmatched_signed_volume、auctions.series（0x056a）、beta_60d、business_composition、buy1_vol、buy_levels、c1_value~c4_value、category、current_hand、dividend_financing、down_count、eltdx_auction_prev_volume_ratio、eltdx_f10_cache_list_request_action、eltdx_f10_cache_list_request_bin、eltdx_f10_cache_list_request_qsid、eltdx_f10_mg_hk_page2_cache_marker、eltdx_f10_news_announcement_issue_date、eltdx_f10_news_announcement_source_label、eltdx_f10_news_announcement_title、eltdx_f10_news_distribution_time、eltdx_f10_news_record_id、eltdx_f10_news_source_table_id、eltdx_f10_raw_column_names、eltdx_f10_raw_error_code、eltdx_f10_raw_result_rows、eltdx_f10_response_entry、eltdx_f10_response_error_code、eltdx_f10_result_set_columns
  - … 其余 167 个见正文
- **腾讯（19）**：[0] 市场标识、[29][54][55][77][78] 占位符、[31]、[32]、[36]、[40] 停牌标记、[4]、[56] Beta 族、[6]、[76] A股流通股本、[7]、[85] 收盘参考基准价（L2 机制确认）、[86] 竞价失衡方向信号、[87] 科创板标记、[87] 科创板相关标记、[8]、分钟 K线、实测、月 K线
- **FTShare REST（17）**：avg、bid_ask_ratio、board、change_rate_day10、change_rate_day120、change_rate_day20、change_rate_day5、change_rate_day60、change_rate_ytd、float_a_shares、listing_date、shares、st、status、symbol_id、tradable_a_market_cap、ts_millis
- **同花顺-fuyao（182）**：K线、PB、ROA、`big_order_flow(ths_code)`、a-share、a-share-index、a-share/financials/indicators、accounts_receivable、adjustment-factors、anomaly-analysis-list、anomaly-analysis-stock、auction、auction.auction_price、auction.float_market_cap、auction_final.auction_amount、auction_final.auction_pct、auction_final.auction_price、auction_final.auction_turnover_pct、auction_final.auction_unmatched、auction_final.auction_volume、auction_final.auction_volume_ratio、auction_final.auction_yesterday_ratio_pct、auction_final.float_market_cap、auction_final.last_price、auction_final.open_price、auction_final.pre_close_price、balance-sheets、calendar、cash-flow、cash-flow-statements、cash-flow.cash_meet_invest_ratio、cash-flow.cash_operating_index、cash-flow.net_profit_cash_content、cash-flow.operating_cash_flow_net_divide_income、cash_equivalents_net_addition、catalog、close_price、constituents、corporate-actions、currency、download-url、dragon-tiger-list、dragon_tiger.board_type、dragon_tiger.count、dragon_tiger.hot_money_items、dragon_tiger.stock_count、dragon_tiger.stock_items[].concept_list、dragon_tiger.stock_items[].hot_money_net_value、dragon_tiger.stock_items[].org_net_value、dragon_tiger.timestamp、dragon_tiger.trade_date、dump、fflow 历史资金流窗口、financials、fuyao.hot_list_hour.rank、fuyao_meta_ticker_asset_type、fuyao_meta_ticker_exchange_suffix、get 财务 TTM 族、growth、growth.calculate_operating_income_yoy_growth_ratio
  - … 其余 122 个见正文
- **新浪（19）**：URL、ask、ask_vol、bid、bid_vol、delta、gamma、iv、last、limit_down、limit_up、open_interest、report_list.{期次}.data[].item_title、report_type、strike、theory、theta、vega、参数
- **财联社（11）**：limit_up_board、market_degree、performance、profit_ratio、shsz_balance、shsz_balance_change_px、up_down_dis、up_open_num、up_open_ratio、up_ratio、up_ratio_num
- **开盘啦(kpl)（82）**：AI解读、DailyLimitPerformance2、GetHotPHB、GetKLineDay_W14、GetKLineZhangTing、GetMainMonitor_w30、GetPlateInfo_w38、GetStockBid、GetStockList（龙虎榜）、GetStockPanKou、GetStockTrendIncremental、GetWeiTuo_W14、GlobalCommon、GroupCount_w28、MoodNumCount、MorningBiddingList、Radar、fupanwang、kpl、kpl_market_broken_ratio_response_date、line、market_indicator、stocks+plates、surge_stock、zhibo、上证、主要指标、今日涨停破板率、估值（市盈率 TTM）、全球指数、全部、公司资料、公告详情、内容详情、列表、创业板、北证、历史涨停破板率、同上成交量、大幅回撤、快讯头条、快讯重要、按个股、按板块、搜索、新高趋势、明天炒什么、明天炒什么搜索、昨日涨停、最强风口、机构增仓（未过滤、权重表现、概念题材、沪深、沪深京、消息速递、涨价榜、涨停、涨停原因（个股）、涨停天梯
  - … 其余 22 个见正文
- **开盘啦(kpl_w8)（17）**：board_tag、circ_mv、close_seal_amount、limit_pattern_text、main_net、max_seal_amount、net_flow_ratio、pb、pe_dynamic、pe_static、period_change、real_turnover_rate、sell_flow_ratio、total_mv、turnover_pct、vol_ratio、w8_response_data_date
- **开盘红（34）**：Detail、StockList、TagID、TagName、TagShuXing、ZSCode、ZSName、avg_change、buy_amount、dt、fall_dist、fall_num、flat、industry_zt、kph_limit_up_float_market_value、kph_limit_up_turnover_rate_pct、net_inflow、net_inflow_5d、open_time、q_zrcs、qscln、rise_dist、rise_num、s_zrcs、seal_money、sell_amount、sign、sjdt、sjzt、stdt、stock_count、stzt、szln、zt
- **akshare（13）**：BPS、EPS、PE 历史百分位、push2 f137、push2 f51、push2 f55、两融 RZJME、历史分红、扣非净利、板块资金流 f62、涨跌停价、股息率、龙虎榜 EXPLAIN
- **沪深交易所（12）**：sse_e_interaction_answer_time、sse_e_interaction_company_reply_text、sse_e_interaction_item_id、sse_e_interaction_question_text、sse_e_interaction_questioner_display_name、sse_etf_scale_statistics_date、sse_etf_subcategory、sse_etf_total_shares_10k、szse_etf_current_scale_measurement_date、szse_etf_current_scale_shares_10k、szse_etf_investment_category、szse_etf_listing_date
- **AxData（64）**：activity、ask1_price、ask1_volume、attack_pct、average_change_pct、average_price、bid1_ask1_balance_pct、bid1_ask1_volume_diff、bid1_price、bid1_volume、capital_score、concept_capital_flow_tdx（题材资金走势）、cost70_concentration、cost70_range、cost90_concentration、cost90_range、current_volume、drawdown_pct、entrust_ratio、finance_updated_date、float_share、free_float_share_z、fundamental_score、high_change_pct、industry_name、industry_rank、industry_rank_total、inside_outside_ratio、inside_volume、instrument_id、limit_ratio_pct、limit_rule、low_change_pct、market_rank、market_rank_total、market_win_pct、name_flag、news_score、open_amount_ratio_pct、option_chain_tdx（期权T型）、outside_volume、pre_close_source、pre_close_trade_date、profit_ratio_pct、score、share_source、stock_allotment_cninfo（配股）、stock_financial_diagnosis_tdx（财务诊断）、stock_forecast_consensus_tdx（盈利预测）、stock_realtime_rank_tdx（实时榜单）、stock_share_change_cninfo（股本变动）、stock_theme_strength_rank_tdx（题材强度排行）、tdx_code、theme_score、total_share、trade_date、事件流、华证、开盘红复盘 ×3（天梯、新浪 ESG ×5（MSCI
  - … 其余 4 个见正文
- **东财（470）**：ABLE_FREE_SHARES、ACCUM_AMOUNT、ASSIGN_PROGRESS、AVG_FREE_SHARES、BILLBOARD_BUY_AMT、BILLBOARD_NET_AMT、BONUS_RATIO、BUY、BUYER_NAME、BUY_RATIO、BUY_SEAT、CHANGE_RATE、CHANGE_TYPE、CLOSE_PRICE、CPFZ、D1~D30_CLOSE_ADJCHRATE、DATE、DCP、DEAL_AMOUNT_RATIO、DEAL_AMT、DEAL_NET_RATIO、DEAL_PRICE、DEAL_VOLUME、END_DATE、EXPLAIN、EXPLANATION、EX_DIVIDEND_DATE、FIN_BALANCE_GR、FREE_DATE、FREE_MARKET_CAP、FREE_RATIO、FREE_SHARES、FREE_SHARES_TYPE、HOLDER_TOTAL_NUM、JLY、JZC、LDFZ、LINK_URL、LYZE、MARKET、NET、NET_BS_AMT、NextTwoYear、NextYear、OPERATEDEPT_CODE、OPERATEDEPT_NAME、PRETAX_BONUS_RMB、RCHANGE3D、RPTA_WEB_RZRQ_GGMX（两融）、RPT_DAILYBILLBOARD_DETAILSNEW（龙虎榜）、RPT_HOLDERNUMLATEST（旧股东户数接口）、RPT_LIFT_STAGE（解禁）、RPT_SHAREBONUS_DET（分红）、RQCHL、RQMCL、RQYE、RQYL、RZCHE、RZCHE10D、RZJME
  - … 其余 410 个见正文
- **TDX(双命名源)（188）**：ActiveCapital、Amount、Average、BCancel、Before5MinNow、BetaValue、CJJEPre1、CJJEPre3、CashZJ、ConZAFDateNum、DTDate_Recent、DTPrice、DYRatio、DownHome、DynaPE、ErrorId、EverZTCount、FCAmo、FCb、FDEPre1、FDEPre2、FN202、FN281、FN4、FN8、FreeLtgb、FzAmo、Fzhsl、HisHigh、HisLow、HqDate、IPO_Price、InOutFlag、Inside、IsKzz、IsT0Fund、IsZCZGP、ItemNum、J_mggjj、J_mgjzc、J_mgwfp、J_zgb、Jjjz、KfEarnMoney、Kzz_HSCode、L2OrderNum、L2TicNum、LastClose、LastStartZT、LastZTHzNum、Ltgb、Ltsz、MA5Value、MainBusiness、Max、Min、MorePE、More_YJL、Name、NoticeDate_Recent
  - … 其余 128 个见正文
- **ZHB-tdxstat（8）**：change_10d、change_20d、change_5d、change_60d、change_pct_1d、change_pct_2d、change_ytd、pe_lyr
- **ZHB-tdxstat2（1）**：low_52w
- **ZHB-tipinfo（5）**：[13]、equity_incentive_date、forecast_date_recent、forecast_type、suspend_major_event_date
- **reports（14）**：column、indvIsNew、report_author_id_name_list、report_researcher_name_list、sRatingCode、上一年度实际每股收益、研报 PDF 附件大小、研报 PDF 附件页数、研报目标价区间上限、研报目标价区间下限、研报详情页路由参数值、研报附件类型代码、首次公开发行价格、首次公开发行市盈率
- **东财-clist（9）**：clist.f257、clist.f258、clist_associated_security_market_id、clist_board_change_amount、clist_board_current_index_value、clist_leader_stock_market_id、clist_loser_stock_code、clist_loser_stock_market_id、clist_loser_stock_name
- **东财-datacenter(英文键)（21）**：average_free_shares_per_account、block_trade_amount、block_trade_buyer_department、block_trade_close_price、block_trade_date、block_trade_price、block_trade_seller_department、block_trade_volume、holder_report_date、margin_financing_balance、margin_financing_buy_amount、margin_financing_repayment_amount、margin_short_balance、margin_short_repayment_volume、margin_short_sell_volume、margin_total_balance、margin_trade_date、margin_trading.chg_10d、margin_trading.rzmre_10d、margin_trading.rzmre_5d、shareholder_account_count
- **东财-em_kline_f61（2）**：daily_kline_record_count、f59
- **东财-event_dc(IPO发行记录)（138）**：IPO上市日期近一年标志、IPO发行注册制标志、IPO申购日期近一年标志、eastmoney_board_code_suffix、eastmoney_ipo_apply_date_relative_day_code、eastmoney_ipo_consecutive_one_word_board_count_numeric、eastmoney_ipo_consecutive_one_word_board_count_sort_key、eastmoney_ipo_exchange_board_label、eastmoney_ipo_existing_shares_transferred、eastmoney_ipo_first_price_limit_trade_date、eastmoney_ipo_has_published_ballot_numbers、eastmoney_ipo_industry_classification_code、eastmoney_ipo_industry_name、eastmoney_ipo_industry_pe_ratio、eastmoney_ipo_internal_security_code、eastmoney_ipo_is_beijing_market、eastmoney_ipo_issue_methods、eastmoney_ipo_issue_result_announcement_date、eastmoney_ipo_issuer_full_company_name、eastmoney_ipo_latest_price、eastmoney_ipo_listing_day_main_net_inflow_yuan、eastmoney_ipo_listing_venue、eastmoney_ipo_market_group_code、eastmoney_ipo_market_qualified_security_code、eastmoney_ipo_market_type_coarse_label、eastmoney_ipo_market_type_new_label、eastmoney_ipo_offline_market_value_confirmation_date、eastmoney_ipo_offline_min_market_value、eastmoney_ipo_offline_placed_shares、eastmoney_ipo_offline_placement_date、eastmoney_ipo_offline_placement_ratio、eastmoney_ipo_offline_pre_subscription_effective_multiple、eastmoney_ipo_offline_subscription_multiple、eastmoney_ipo_offline_valid_applicant_count、eastmoney_ipo_offline_valid_shares、eastmoney_ipo_offline_valid_shares_10k、eastmoney_ipo_online_application_price_after_inquiry、eastmoney_ipo_online_effective_subscription_multiple、eastmoney_ipo_online_max_subscription_funds、eastmoney_ipo_online_max_subscription_funds_10k、eastmoney_ipo_online_min_subscription_shares、eastmoney_ipo_online_payment_date、eastmoney_ipo_online_placement_ratio、eastmoney_ipo_online_placement_ratio_notice_date、eastmoney_ipo_online_refund_date、eastmoney_ipo_online_subscription_date、eastmoney_ipo_online_subscription_payment_date、eastmoney_ipo_online_valid_applicant_count、eastmoney_ipo_online_valid_shares、eastmoney_ipo_online_valid_shares_board_unit、eastmoney_ipo_organization_code、eastmoney_ipo_page_predicted_issue_pe_1、eastmoney_ipo_page_predicted_issue_pe_2、eastmoney_ipo_page_predicted_issue_pe_3、eastmoney_ipo_page_predicted_issue_price_1、eastmoney_ipo_page_predicted_issue_price_2、eastmoney_ipo_page_predicted_issue_price_3、eastmoney_ipo_pre_adjustment_offline_initial_shares、eastmoney_ipo_pre_open_board_cumulative_return、eastmoney_ipo_predicted_issue_pe_candidate_1
  - … 其余 78 个见正文
- **东财-event_dc(可转债列表)（67）**：bond_coupon_rate_current_interest_year_pct、convertible_bond_annual_coupon_payment_month_day、convertible_bond_approval_year、convertible_bond_conversion_end_date、convertible_bond_conversion_premium_ratio、convertible_bond_conversion_start_date、convertible_bond_conversion_status、convertible_bond_conversion_value、convertible_bond_coupon_rate_schedule_description、convertible_bond_credit_rating、convertible_bond_current_accrual_period_end_date、convertible_bond_current_accrual_period_start_date、convertible_bond_current_conversion_price、convertible_bond_current_market_price、convertible_bond_equity_registration_date、convertible_bond_execution_reason_code、convertible_bond_face_value_yuan_per_bond、convertible_bond_initial_conversion_price、convertible_bond_interest_cease_date、convertible_bond_issue_distribution_method_description、convertible_bond_issue_interest_start_date、convertible_bond_issue_investor_eligibility_description、convertible_bond_issue_price_yuan_per_bond、convertible_bond_issue_remark、convertible_bond_issue_scale、convertible_bond_issue_type_code_set、convertible_bond_latest_resale_notice_date、convertible_bond_listing_date、convertible_bond_lottery_number_publication_date、convertible_bond_maturity_date、convertible_bond_next_coupon_payment_date、convertible_bond_online_lottery_win_rate_pct、convertible_bond_online_subscription_limit_thousand_yuan、convertible_bond_payday_signed_day_code、convertible_bond_priority_placement_amount_yuan_per_share、convertible_bond_priority_placement_short_name、convertible_bond_priority_placement_subscription_code、convertible_bond_profit_per_lot_yuan、convertible_bond_put_application_end_date、convertible_bond_put_application_start_date、convertible_bond_put_execution_price_yuan_per_bond、convertible_bond_rating_agency_name、convertible_bond_redemption_clause_presence_flag、convertible_bond_redemption_clause_text、convertible_bond_redemption_execution_date、convertible_bond_redemption_execution_price_yuan_per_bond、convertible_bond_redemption_trigger_price、convertible_bond_resale_clause_presence_flag、convertible_bond_resale_clause_text、convertible_bond_resale_trigger_price、convertible_bond_security_code、convertible_bond_short_name、convertible_bond_subscription_code、convertible_bond_subscription_cutoff_datetime、convertible_bond_subscription_date、convertible_bond_subscription_short_name、convertible_bond_term_years、convertible_bond_underlying_stock_pb_ratio、convertible_bond_underlying_stock_price、eastmoney_cb_delisting_date
  - … 其余 7 个见正文
- **东财-push2(stock/get)（55）**：dividend_yield、eastmoney_quote_concept_theme_labels、eastmoney_stock_get_dividend_yield、eastmoney_stock_get_f1、eastmoney_stock_get_f10、eastmoney_stock_get_f106、eastmoney_stock_get_f114、eastmoney_stock_get_f115、eastmoney_stock_get_f123、eastmoney_stock_get_f124、eastmoney_stock_get_f125、eastmoney_stock_get_f134、eastmoney_stock_get_f199、eastmoney_stock_get_f2、eastmoney_stock_get_f23、eastmoney_stock_get_f24、eastmoney_stock_get_f25、eastmoney_stock_get_f26、eastmoney_stock_get_f27、eastmoney_stock_get_f29、eastmoney_stock_get_f3、eastmoney_stock_get_f4、eastmoney_stock_get_f66、eastmoney_stock_get_f69、eastmoney_stock_get_f7、eastmoney_stock_get_f72、eastmoney_stock_get_f75、eastmoney_stock_get_f8、eastmoney_stock_get_f81、eastmoney_stock_get_f87、eastmoney_stock_get_f9、eastmoney_stock_get_inner_volume、eastmoney_stock_get_outer_volume、eps_ttm(f108)、f12、f131、f15、f163、f17、f176、f18、f19、f190、f37、f38、f39、f40、f55、f92、fund_main_flow_daily_history_5d、net_assets_per_share、price_to_sales_ttm、small_order_net_amount_5d、stock_trading_session_intervals、total_operating_revenue_ttm
- **东财-push2ex（13）**：limit_pool_broken_count、limit_pool_first_seal_time、limit_pool_last_seal_time、limit_pool_turnover_rate、limit_up_stat_count、limit_up_stat_days、push2ex.total_market_value、push2ex.tradable_a_market_value、sector、speed、stock_code、yesterday_consecutive_limit_up_count、yesterday_seal_time
- **东财-slist（1）**：f141
- **东财-ulist239(np/get)（62）**：3分钟涨速、5分钟涨跌幅、H 股当日涨跌幅、H 股最新价、H股关联A股价格缩放位数、change_3d、current_trade_hand_count、dividend_yield_lfy_observed、eastmoney_ulist_adr_f214、eastmoney_ulist_adr_f216、eastmoney_ulist_board_f128、eastmoney_ulist_board_f140、eastmoney_ulist_board_f141、eastmoney_ulist_board_f204、eastmoney_ulist_board_f205、eastmoney_ulist_board_f206、eastmoney_ulist_board_f207、eastmoney_ulist_board_f208、eastmoney_ulist_board_f209、eastmoney_ulist_f104、eastmoney_ulist_f105、eastmoney_ulist_f106、eastmoney_ulist_f136、eastmoney_ulist_f28、eastmoney_ulist_instrument_f108、eastmoney_ulist_instrument_f213、eastmoney_ulist_instrument_f217、eastmoney_ulist_instrument_f218、eastmoney_ulist_instrument_f219、eastmoney_ulist_instrument_f220、eastmoney_ulist_instrument_f222、eastmoney_ulist_instrument_f227、eastmoney_ulist_instrument_f235、eastmoney_ulist_instrument_f236、eastmoney_ulist_instrument_f237、eastmoney_ulist_instrument_f238、eastmoney_ulist_instrument_f239、eastmoney_ulist_instrument_f240、eastmoney_ulist_instrument_f241、eastmoney_ulist_instrument_f242、eastmoney_ulist_instrument_f243、eastmoney_ulist_instrument_f249、eastmoney_ulist_instrument_f250、f153、f88_positive_days_10d、f88_positive_days_5d、f88_positive_streak_days、h_share_code、h_share_market_code、h_share_name、latest_report_parent_net_profit_ytd、listing_board_type、order_imbalance_ratio、parent_equity_to_total_assets_ratio、registration_system_listing_bitmask、report_period_end_date、security_eligibility_bitmask、ulist239_change_6_intervals_pct、ulist239_parent_net_profit_yoy_growth_pct、ulist239_quote_data_date
  - … 其余 2 个见正文
- **央视网(新闻联播)（1）**：cctv_news_broadcast_edition_date
- **巨潮(cninfo)（5）**：announcement_attachment_path、announcement_id、announcement_publish_date、announcement_title、announcement_type_name
- **市场源(market_sources)（99）**：cls_market_emotion_down_limit_count、cls_market_emotion_fall_0_2_pct_count、cls_market_emotion_fall_2_4_pct_count、cls_market_emotion_fall_4_6_pct_count、cls_market_emotion_fall_6_8_pct_count、cls_market_emotion_fall_8_10_pct_including_limit_count、cls_market_emotion_fall_stock_count、cls_market_emotion_flat_stock_count、cls_market_emotion_heat_score、cls_market_emotion_rise_0_2_pct_count、cls_market_emotion_rise_2_4_pct_count、cls_market_emotion_rise_4_6_pct_count、cls_market_emotion_rise_6_8_pct_count、cls_market_emotion_rise_8_10_pct_including_limit_count、cls_market_emotion_rise_stock_count、cls_market_emotion_suspended_stock_count、cls_market_emotion_up_limit_count、cls_market_failed_seal_stock_count、cls_market_limit_up_ladder、cls_market_limit_up_ladder_height_board_group_stock_count、cls_market_limit_up_ladder_one_board_group_stock_count、cls_market_limit_up_ladder_one_board_promotion_rate、cls_market_limit_up_ladder_three_board_group_stock_count、cls_market_limit_up_ladder_three_plus_promotion_rate、cls_market_limit_up_ladder_two_board_group_stock_count、cls_market_limit_up_ladder_two_board_promotion_rate、cls_market_limit_up_stock_count、cls_market_seal_rate_pct、cls_prev_limit_up_next_day_avg_return、cls_prev_limit_up_next_day_high_open_ratio、cls_prev_limit_up_next_day_positive_close_ratio、cls_shsz_forecast_turnover_amount、cls_shsz_forecast_turnover_change_amount、cls_shsz_turnover_amount、cls_shsz_turnover_change_amount、duanxianxia_kaipan_plate_strength_display_color、duanxianxia_kaipan_plate_strength_score、eastmoney_lhb_analysis_text、eastmoney_lhb_buy_amount、eastmoney_lhb_change_rate_pct、eastmoney_lhb_close_price、eastmoney_lhb_deal_amount、eastmoney_lhb_deal_amount_to_market_turnover_pct、eastmoney_lhb_float_market_cap、eastmoney_lhb_internal_security_code、eastmoney_lhb_listing_date、eastmoney_lhb_listing_reason_category_code、eastmoney_lhb_listing_reason_text、eastmoney_lhb_market_abbreviation、eastmoney_lhb_market_segment_code、eastmoney_lhb_market_segment_name、eastmoney_lhb_market_suffixed_security_code、eastmoney_lhb_net_amount_to_market_turnover_pct、eastmoney_lhb_net_buy_amount、eastmoney_lhb_post_listing_day_10_adjusted_close_change_rate、eastmoney_lhb_post_listing_day_1_adjusted_close_change_rate、eastmoney_lhb_post_listing_day_20_adjusted_close_change_rate、eastmoney_lhb_post_listing_day_2_adjusted_close_change_rate、eastmoney_lhb_post_listing_day_30_adjusted_close_change_rate、eastmoney_lhb_post_listing_day_5_adjusted_close_change_rate
  - … 其余 39 个见正文
- **开盘啦(kpl_limit_up_detail)（9）**：has_intraday_limit_up_break、kpl_category_limit_up_stock_count、kpl_limit_up_event_time、kpl_limit_up_max_seal_amount、kpl_limit_up_seal_amount、kpl_limit_up_sequence_label、kpl_limit_up_stock_net_inflow、kpl_limit_up_turnover_rate_pct、sector_code
- **开盘红(Levistock适配)（18）**：kph_market_fall_interval_stock_count_distribution、kph_market_fall_stock_count、kph_market_flat_stock_count、kph_market_limit_down_stock_count、kph_market_limit_up_stock_count、kph_market_non_st_limit_down_stock_count、kph_market_non_st_limit_up_stock_count、kph_market_popularity_assessment_text、kph_market_rise_interval_stock_count_distribution、kph_market_rise_stock_count、kph_market_st_limit_down_stock_count、kph_market_st_limit_up_stock_count、reason_detail、reason_short、前一交易日沪市成交额、前一交易日沪深两市合计成交额、沪市成交额、沪深两市合计成交额
- **新浪(hq.sinajs)（4）**：[12]、[18]、[2]、quote_trading_status_code
- **新浪(扩展API)（17）**：sina_option_ask、sina_option_ask_vol、sina_option_bid、sina_option_bid_vol、sina_option_delta、sina_option_gamma、sina_option_iv、sina_option_last、sina_option_limit_down、sina_option_limit_up、sina_option_open、sina_option_open_interest、sina_option_prev_close、sina_option_strike、sina_option_theory、sina_option_theta、sina_option_vega
- **新浪(研报列表)（3）**：sina_research_report_category、sina_research_report_id、sina_research_report_publication_date
- **百度(baidu)（3）**：close_sma_10d、close_sma_20d、close_sma_5d
- **财联社(cls)（21）**：cls_telegraph_display_level_code、cls_telegraph_publish_time、cls_telegraph_related_security_change_pct、cls_telegraph_related_stock_code、cls_telegraph_related_stock_name、cls_telegraph_related_stocks、cls_telegraph_subject_id、cls_telegraph_subject_name、cls_telegraph_subjects、get_sector_heat[].cur_heat、get_sector_heat[].plate_code、get_sector_heat[].plate_name、get_sector_heat[].rank、get_sector_rotation[].plates、get_sector_rotation[].plates[].change、get_sector_rotation[].plates[].plate_code、get_sector_rotation[].plates[].plate_name、get_sector_rotation[].trade_date、market_wind_cls[].catalyst、market_wind_cls[].plate_code、market_wind_cls[].plate_name

<!-- /GEN:field-matrix -->
