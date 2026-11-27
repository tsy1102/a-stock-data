# KPL MoodNumCount 成交金额字段实证

## 裁决范围

核验注册表中的精确身份 `市场源(market_sources)::total_amount_wan` 与 `市场源(market_sources)::prev_amount_wan`。项目适配器 `stock_common/sc_kpl.py::get_kpl_up_down()` 请求 KPL `MoodNumCount`，分别把 `__raw_response__.list.qscln` 映射到 `total_amount_wan`、把 `list.q_zrcs` 映射到 `prev_amount_wan`。公开的 [KPL 接口记录](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.md)展示了同一 `apphwshhq.longhuvip.com` / `MoodNumCount` 请求和相同响应键，并把 `qscln` 标作“全市场量能”；它是第三方接口记录，不视为开盘啦官方字段契约。没有使用开盘红 KPH 的接口、文档或数据。

## 样本范围与日期资格

`MIN_CAPTURE_DATE=2026-10-15` 之后至 2026-11-26 共检查 25 个归档目录。2026-10-15 只有旧格式归一化结果，没有 `kpl_up_down.__raw_response__`，排除出精确上游路径核验；其 `total_amount_wan=164605164` 与次日归档中的 `prev_amount_wan` 相等，只作辅助结构观察。2026-10-16 至 2026-11-26 有 24 个带成功 `MoodNumCount` 原始响应的归档批次。

7 个近期批次的 `rise_num` / `fall_num` 与各自收盘日公开报道中的上涨 / 下跌家数逐日完全相同，故这 7 个响应的市场数据日由值证据确认，不以文件夹名、运行自然日或采集阶段代替来源日期。其余 17 个原始批次的 `source_as_of_date` 未登记，本报告不拿它们与外部日行情对齐；它们只用于同响应关系检查。七个日期见证和成交额比对如下。金额均为亿元；KPL 原始整数按“万元”解释后除以 10,000 得到亿元。

| 已核数据日 | KPL 涨/跌家数 | KPL `qscln` 原始值（万元） | KPL 折算（亿元） | 沪深成交额（亿元） | 北交所成交额（亿元） | 公开合计（亿元） | KPL - 合计（亿元） | 相对差异 | 日期/公开金额证据 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 2026-11-16 | 1136 / 4344 | 149432578 | 14943.2578 | 14844.90 | 98.35 | 14943.25 | +0.0078 | +0.00005% | [收盘涨跌家数](https://finance.sina.com.cn/stock/marketresearch/2026-11-16/doc-iniyxirc2435139.shtml)；[沪深成交额](https://cj.sina.com.cn/articles/view/5835524730/15bd30a7a02002cqu6)；[北交所成交额](https://stock.finance.sina.com.cn/stock/go.php/vReport_Show/kind/lastest/rptid/848239520453/index.phtml) |
| 2026-11-17 | 1326 / 4119 | 146768677 | 14676.8677 | 14576.95 | 99.92 | 14676.87 | -0.0023 | -0.00002% | [收盘涨跌家数](https://stock.10jqka.com.cn/20261117/c681901819.shtml)；[沪深成交额](https://www.tekstocks.cn/morning/observations/2026-11-17)；[北交所成交额](https://stock.finance.sina.com.cn/stock/go.php/vReport_Show/kind/lastest/rptid/848331862198/index.phtml) |
| 2026-11-18 | 1318 / 4133 | 138015667 | 13801.5667 | 13695.63 | 104.54 | 13800.17 | +1.3967 | +0.01012% | [收盘涨跌家数](https://finance.sina.com.cn/stock/marketresearch/2026-11-18/doc-inizcvvf1657317.shtml)；[沪深成交额](https://m.cls.cn/detail/2537783)；[北交所成交额](https://stock.finance.sina.com.cn/stock/go.php/vReport_Show/kind/lastest/rptid/848406840157/index.phtml) |
| 2026-11-19 | 649 / 4876 | 131478273 | 13147.8273 | 13051.47 | 96.35 | 13147.82 | +0.0073 | +0.00006% | [收盘涨跌家数](https://finance.sina.com.cn/stock/marketresearch/2026-11-19/doc-inizhfac6226268.shtml)；[沪深成交额分项](https://www.jiuyangongshe.com/a/k09h6ce0xx)；[北交所成交额](https://stock.finance.sina.com.cn/stock/go.php/vReport_Show/kind/search/rptid/848498068657/index.phtml) |
| 2026-11-24 | 1952 / 3498 | 166802474 | 16680.2474 | 16550.86 | 129.39 | 16680.25 | -0.0026 | -0.00002% | [收盘涨跌家数及沪深成交额](https://api3.cls.cn/share/article/2544046?app=&os=android&sv=839)；[北交所成交额](https://finance.eastmoney.com/a/202611243938405622.html) |
| 2026-11-25 | 586 / 4926 | 139283044 | 13928.3044 | 13830.97 | 97.33 | 13928.30 | +0.0044 | +0.00003% | [收盘涨跌家数](https://finance.sina.com.cn/jjxw/2026-11-25/doc-inizxtsc9479161.shtml)；[沪深成交额分项](https://m.nbd.com.cn/articles/2026-11-25/4658324.html)；[北交所成交额](https://stock.finance.sina.com.cn/stock/go.php/vReport_Show/kind/search/rptid/849010191132/index.phtml) |
| 2026-11-26 | 1766 / 3642 | 132614638 | 13261.4638 | 13173.77 | 87.69 | 13261.46 | +0.0038 | +0.00003% | [收盘涨跌家数](https://finance.sina.com.cn/jjxw/2026-11-26/doc-inkaapnv8820831.shtml)；[沪深成交额分项](https://m.nbd.com.cn/articles/2026-11-26/4659714.html)；[北交所成交额](https://stock.finance.sina.com.cn/stock/go.php/vReport_Show/kind/search/rptid/849083251083/index.phtml) |

七组的 KPL 折算金额都贴合“沪深 + 北交所”收盘成交额合计，最大相对差异为 0.01012%（2026-11-18，差 1.3967 亿元）。该差值保留为未解释的来源口径/精度残差；没有将其称为舍入误差。样本支持字段表示全市场成交金额且当前响应数值单位为万元；没有据此推断基金、B 股、大宗交易等更细的证券类别范围。

## `q_zrcs` 前一交易日核验

7 个已确认数据日的 `prev_amount_wan` 全部可与前一交易日的公开市场总成交额或相邻 KPL `qscln` 对应：

| 当前批次数据日 | `q_zrcs`（万元） | 对照依据 | 结果 |
| --- | ---: | --- | --- |
| 2026-11-16 | 166722579 | 2026-11-13 公开全市场成交额 16672 亿元；KPL 折算 16672.2579 亿元 | 差 0.2579 亿元，保留原差值 |
| 2026-11-17 | 149432578 | 2026-11-16 KPL `qscln` | 完全相等 |
| 2026-11-18 | 146768677 | 2026-11-17 KPL `qscln` | 完全相等 |
| 2026-11-19 | 138015667 | 2026-11-18 KPL `qscln` | 完全相等 |
| 2026-11-24 | 156417916 | 2026-11-23 公开全市场成交额 15640 亿元；KPL 折算 15641.7916 亿元 | 差 1.7916 亿元，保留原差值 |
| 2026-11-25 | 166802474 | 2026-11-24 KPL `qscln` | 完全相等 |
| 2026-11-26 | 139283044 | 2026-11-25 KPL `qscln` | 完全相等 |

2026-11-13 的公开成交额由[终端全市场收盘汇总](https://caifuhao.eastmoney.com/news/20261113181102782934480?from=guba&gubaurl=aHR0cDovL2d1YmFwb3N0LmVhc3Rtb25leS5jb20vbGlzdC8sMzAwNTI4Lmh0bWw%3D&name=5bm456aP6JOd5rW35Cn)列为 16672 亿元；2026-11-23 的[收盘报道](https://finance.sina.com.cn/jjxw/2026-11-23/doc-iniztmue0594351.shtml)列 A 股市场合计成交额 15640 亿元。7/7 结果支持 `q_zrcs` 是前一交易日全市场成交额；两个公开整数金额与 KPL 原值之间的差异如实保留，未推断其原因。

另对 24 个原始响应做了结构复核。相邻归档批次之间有 18 组 `q_zrcs == 前一归档 qscln`，18/18 完全相等；其余 5 个间隔没有前一交易日响应可逐值对照，未计作反例。归档顺序关系仅作旁证，不用于推断来源数据日。

## 全部 24 个原始批次审计索引

日期列仅为归档定位符，不是来源数据日声明。每个哈希分别对应该目录中的 `raw_market_sources.json` 和 `meta.json`；逐批内容可由这些文件复核。`bl` 列保留原始归一化值。

| 归档定位 | `qscln` | `q_zrcs` | `bl` | raw SHA-256 | meta SHA-256 |
| --- | ---: | ---: | --- | --- | --- |
| 20261016 | 156922589 | 164605164 | -4.67 | `bdfd31b107d4eb1822cb8ea650a5b20d35a81dbea04bb42dc2932776224d65a3` | `7d4adb5550fa4a6bc9a51b3e88eadec0d072b87fe35bfeaf144e846b31132918` |
| 20261019 | 144896036 | 156922589 | -7.66 | `9479131a534becdd1e6dfba0570b03cc1bf65f96cdd551666ee1905e1b0ce461` | `c27ee14b9ae41a52510bdf533863f60ce5880118418a995897b3f8990e431850` |
| 20261020 | 147163780 | 144896036 | 1.57 | `31a2dce2c85441972214d2c838ddf38e8bab908cd877675442333407306928ed` | `e12d2b7395ba912fa621ad9afc356d36d2a8207df9057515edacfd489ef7962d` |
| 20261021 | 144222841 | 147163780 | -2.00 | `9928b574824904342c7795fb1f6dabbd1dbe115f0b329ac5e425112e48a0200d` | `a708b9fc57db23204914b1ca3334d28151676d4a5485f3ec1088c9d52090d56f` |
| 20261023 | 197318786 | 154224072 | 27.94 | `f5dea603aae3e60ca3d844eaa96fdbaafbab8ff7c7a982bd248e041c2951b10d` | `f1bf7e57dc0600220b554a04e40df6a83c10cd44123a691229587b594bcc6f7c` |
| 20261026 | 162321533 | 197318786 | -17.74 | `f6513429033ee0aa8a442a1b8263f43027fd7367a50605a216a9c206a98d998e` | `2c4a6f7c62ff6d7ef9cd00ea2d3b64eba80ca007fdabbe562df7a104c027d355` |
| 20261028 | 164233583 | 147301706 | 11.49 | `59e6d4260a8043c180fab4bfa8b6859e05d4bd7a2e3962dfd46a49c58ffe8ceb` | `89d97e3e6cbf132df725719f2a20cb71c400fb98abc826a2fd112922dc7eb145` |
| 20261029 | 157100469 | 164233583 | -4.34 | `ae65a6bccbc25527280febca54e31b440b8a5cf1fe405659f0b5b273e02acff9` | `faa7863ec4e75e764c5c56850e181f815744f9ea44430e2f4768aa7f2d9e4002` |
| 20261030 | 168797091 | 157100469 | 7.45 | `bb8800f8aff614e637ae2f1bdde07f37e35a85f93baf3bbc28e2f9f92ea78967` | `d522ae4528286a616b15df0b3094dd40c08a71ff619466295e89f413c9e11f21` |
| 20261102 | 179563222 | 168797091 | 6.38 | `07abd7dbb5cef08ff2ac8d7e0deec5ed0c51c969420b7d94d32add16f11181cd` | `569955a6f0388bc0be8329d88d56f2d1d7aec366dbc3a12f79cd6619c6cd5b8b` |
| 20261103 | 171561126 | 179563222 | -4.46 | `87db9857e93d9b2dd0b19c2a57113087c73d5314643e0aaed353cb42025457a4` | `6dd7808d6d62454c1a78d0298dbd233920733d9ccf6ee04c3b5396a4f903452d` |
| 20261104 | 205219175 | 171561126 | 19.62 | `e6e256b54c1c3504bc30d9ba5d9326693928c95af261888f426e5822e87862e5` | `219e56df06512482208f262d30a6f79b7f5799bfaf8e5a3ab87c978668c50b45` |
| 20261105 | 213532259 | 205219175 | 4.05 | `f3b25d8a2829472c2cd253368169b550b42fb5ae30a8c24fa7efa075083cf5ef` | `3530efbb830252640474890a991c2b4d63b7fddd4593f75a03914bd155536616` |
| 20261106 | 167179373 | 213532259 | -21.71 | `35aaa6b640280c38a7338dbf5a887c44859472131735c739613c14213cde73aa` | `30e26e64e400f79338a694530d04031f2f7694e7ad57deb0c46b454c8b6e1c00` |
| 20261109 | 149472483 | 167179373 | -10.59 | `72e42df5b65b74eaab6a4537dd60fdc27c8447e1fb30080db94f51af34a2bbfc` | `53a85f72981f520355ed4713e7e6965bb177fe777163d14cdadc3625d3458945` |
| 20261110 | 151696699 | 149472483 | 1.49 | `9bab344978c8d33f12c1886ffc4b786238df668f52e16b3d34808e45468efd9a` | `904a33f00bb0a672d0f1f316835af8d4597cff23857e0d25e40d8959ea5cfa58` |
| 20261112 | 194603817 | 168889613 | 15.23 | `98cb472a3f2ff1beddf229868ec0cce8090999c1293d6dd2688d94dcdc633c64` | `661247674e17f5f69917b8d4424304d01f328b24e830ab0c3a86d336574c90f1` |
| 20261116 | 149432578 | 166722579 | -10.37 | `9aea7ab90ee8bd806b2f02a4f41e692f593e92b8950f5fdd1c5928a4ad83bd4a` | `720411ce4f47dcdb0a317ba1b9f8ae8ab0c3e919131962625fd7ab6ede2fe788` |
| 20261117 | 146768677 | 149432578 | -1.78 | `e24107af74640a2731dca87c7a4c40b5638e5b63fc3123f2141b4e7d50e302f5` | `0660a582d15965fe342d562bdd09fe5f8010c023546caafb075d57969ae4e037` |
| 20261118 | 138015667 | 146768677 | -5.96 | `b3f11928136622b4dc3aef81735216f02eba899ace37c709ddec81d688e09f93` | `445a8339654ea7b01d83a28e159663c2656622a24a3305176be657e3c167f9b0` |
| 20261119 | 131478273 | 138015667 | -4.74 | `db0c148f4107b7ea56fb07de5cf5bb1abd94cdb640132cf4cf2822cf473fe402` | `c33dd40b7f340d0009987b4889f421c6bef8cf543f91b5caff0ce3501f07fe7f` |
| 20261124 | 166802474 | 156417916 | 6.64 | `000a44ab566013f770a9a2987f63cb797cb3eb1367ff32d6ee1447ecfee1ca7f` | `01b70b731c686be722703dd6e198502c34178069436307e5ce26b637af02eaf4` |
| 20261125 | 139283044 | 166802474 | -16.50 | `9da27aed9fa57df511b69dc4b98de9be37f75193bf3c2447d282bf547a480991` | `bf663406c0b458a59e3674fd22a390dac02a7127c184037e30562b5c2bdb323a` |
| 20261126 | 132614638 | 139283044 | -4.79 | `3cb20d1981a4fde97a55be4043aaab8716d966eb6e1731661c975c443c1bbd64` | `3c0cb251534bc38efe501965f39cb6107c477c6ac6b09a46e10ffea51d093425` |

## 未决相邻路径 `bl`

24 个 KPL `MoodNumCount.list.bl` 样本逐个满足 `round((qscln / q_zrcs - 1) × 100, 2)`，这是当前保留数据的观察关系，但不在本次两个金额字段裁决中登记。第三方 KPL 接口记录的单个示例 `qscln=137018971`、`q_zrcs=130451698`、`bl=7.65` 与该公式不符；其版本/数据日未标明。更关键的是，项目适配器另一个 `RiseFallAnalysis` 响应也输出名为 `broken_ratio` 的真实封板破板率，而注册表当前只有 `市场源(market_sources)::broken_ratio` 裸身份，不能区分两个端点。故不把 `bl` 直接定为普遍成交额涨跌公式，也不把 `MoodNumCount` 的该值误写成封板率；待按精确响应路径拆分后再核验。参见 [KPL 接口样例](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.tables.md#%E8%A1%A8%E6%A0%BC-10%EF%BC%881-%E8%A1%8Cx1%E5%88%97%EF%BC%89) 与 [项目 RiseFallAnalysis 适配器说明](../../../stock_common/sc_kpl.py)。
