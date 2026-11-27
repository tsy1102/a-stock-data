# KPL RiseFallAnalysis `broken_ratio` 来源内实证

## 裁决范围

精确身份为 `市场源(market_sources)::kpl_broken_ratio.broken_ratio`，不是裸叶名 `broken_ratio`，也不包括 `市场源(market_sources)::kpl_up_down.broken_ratio`。前者来自 `RiseFallAnalysis` 响应 `info[0][4]`；后者来自 `MoodNumCount` 响应 `list.bl`。`scripts/capture_field_probe.py` 将这两个适配器结果存入不同的 `market_sources` 子对象，`stock_common/sc_kpl.py` 分别映射它们。两者不能互相定案或相互复用释义。

**决定：**将前者定案为开盘啦 RiseFallAnalysis 的“涨停破板率”，单位 `%`。保留样本中它逐批符合 `broken_num / (zt + broken_num) × 100`；该公式是对当前来源响应的经验归纳，不宣称开盘啦官方公开了该计算公式。结论只限于该完整端点路径，不建立跨源映射。

## 证据

1. 开盘啦官方文章把“今日涨停破板率”作为涨停情绪指标，并说明破板率高意味着打板容错率低：[跟“情绪大师”学看盘，精准拿捏市场节奏](https://www.kaipanla.com/article/39873)。另一篇官方文章将市场情绪功能中的涨停、炸板和跌停分类用于观察市场强弱：[判断市场情绪的指标股用法](https://www.kaipanla.com/article/37451)。官方资料支持指标的业务概念，但没有公布这个私有接口的键级 schema 或计算公式。
2. 社区维护的 [KPL 接口说明](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.md)列出对应端点 `a=RiseFallAnalysis&c=HomeDingPan`，将 `info[0][4]` 标为“破板率”、`info[0][5]` 标为“炸板”、`info[0][6]` 标为“日期”。这只是辅助的接口路径线索，不被当作官方契约；主证据是下面对项目自身原始响应的逐批复算。
3. 按项目保留边界 `2026-10-15` 逐个检查 25 个有完整响应的归档。每个 `raw_market_sources.json` 的 `kpl_broken_ratio.__raw_response__.info[0]` 都有涨停数、炸板数、比率和响应日期标签；25/25 的 `errcode` 为 `0`。每个比率按原始响应保留的小数位，与 `broken_num / (zt + broken_num) × 100` 四舍五入后完全一致（25/25；无反例）。归档的 `meta.data_date`、响应日期标签和目标文件夹日期相符，但这只描述这 25 个历史批次；未据此登记通用 `as_of_date` 规则，也未把文件夹日期当作来源日期锚。
4. 响应路径、归一化和代码映射在 [`stock_common/sc_kpl.py`](../../../stock_common/sc_kpl.py) 与 [`scripts/capture_field_probe.py`](../../../scripts/capture_field_probe.py) 可复核。原始响应与 `meta.json` 的逐批 SHA-256 见下表。2026-11-27 最新样本为 `zt=417`、`broken_num=41`、`broken_ratio=8.95197`，复算为 `41 / (417 + 41) × 100 = 8.951965...%`，按响应精度四舍五入为 `8.95197%`。

## 逐批复算索引

响应日期只作为响应内标签列示；它不是本裁决新增的来源日期锚。所有样本都是独立 raw/meta 快照；未将归档文件夹视为来源实际日期。

| 响应日期标签 | 涨停 `zt` | 炸板 `broken_num` | 响应值 | 公式按响应精度舍入 | raw SHA-256 | meta SHA-256 |
|---|---:|---:|---:|---:|---|---|
| 2026-10-16 | 61 | 49 | 44.5455 | 44.5455 | `bdfd31b107d4eb1822cb8ea650a5b20d35a81dbea04bb42dc2932776224d65a3` | `7d4adb5550fa4a6bc9a51b3e88eadec0d072b87fe35bfeaf144e846b31132918` |
| 2026-10-19 | 46 | 20 | 30.303 | 30.303 | `9479131a534becdd1e6dfba0570b03cc1bf65f96cdd551666ee1905e1b0ce461` | `c27ee14b9ae41a52510bdf533863f60ce5880118418a995897b3f8990e431850` |
| 2026-10-20 | 54 | 29 | 34.9398 | 34.9398 | `31a2dce2c85441972214d2c838ddf38e8bab908cd877675442333407306928ed` | `e12d2b7395ba912fa621ad9afc356d36d2a8207df9057515edacfd489ef7962d` |
| 2026-10-21 | 50 | 19 | 27.5362 | 27.5362 | `9928b574824904342c7795fb1f6dabbd1dbe115f0b329ac5e425112e48a0200d` | `a708b9fc57db23204914b1ca3334d28151676d4a5485f3ec1088c9d52090d56f` |
| 2026-10-23 | 82 | 12 | 12.766 | 12.766 | `f5dea603aae3e60ca3d844eaa96fdbaafbab8ff7c7a982bd248e041c2951b10d` | `f1bf7e57dc0600220b554a04e40df6a83c10cd44123a691229587b594bcc6f7c` |
| 2026-10-26 | 55 | 23 | 29.4872 | 29.4872 | `f6513429033ee0aa8a442a1b8263f43027fd7367a50605a216a9c206a98d998e` | `2c4a6f7c62ff6d7ef9cd00ea2d3b64eba80ca007fdabbe562df7a104c027d355` |
| 2026-10-28 | 71 | 69 | 49.2857 | 49.2857 | `59e6d4260a8043c180fab4bfa8b6859e05d4bd7a2e3962dfd46a49c58ffe8ceb` | `89d97e3e6cbf132df725719f2a20cb71c400fb98abc826a2fd112922dc7eb145` |
| 2026-10-29 | 39 | 25 | 39.0625 | 39.0625 | `ae65a6bccbc25527280febca54e31b440b8a5cf1fe405659f0b5b273e02acff9` | `faa7863ec4e75e764c5c56850e181f815744f9ea44430e2f4768aa7f2d9e4002` |
| 2026-10-30 | 47 | 31 | 39.7436 | 39.7436 | `bb8800f8aff614e637ae2f1bdde07f37e35a85f93baf3bbc28e2f9f92ea78967` | `d522ae4528286a616b15df0b3094dd40c08a71ff619466295e89f413c9e11f21` |
| 2026-11-02 | 125 | 28 | 18.3007 | 18.3007 | `07abd7dbb5cef08ff2ac8d7e0deec5ed0c51c969420b7d94d32add16f11181cd` | `569955a6f0388bc0be8329d88d56f2d1d7aec366dbc3a12f79cd6619c6cd5b8b` |
| 2026-11-03 | 48 | 34 | 41.4634 | 41.4634 | `87db9857e93d9b2dd0b19c2a57113087c73d5314643e0aaed353cb42025457a4` | `6dd7808d6d62454c1a78d0298dbd233920733d9ccf6ee04c3b5396a4f903452d` |
| 2026-11-04 | 118 | 33 | 21.8543 | 21.8543 | `e6e256b54c1c3504bc30d9ba5d9326693928c95af261888f426e5822e87862e5` | `219e56df06512482208f262d30a6f79b7f5799bfaf8e5a3ab87c978668c50b45` |
| 2026-11-05 | 84 | 48 | 36.3636 | 36.3636 | `f3b25d8a2829472c2cd253368169b550b42fb5ae30a8c24fa7efa075083cf5ef` | `3530efbb830252640474890a991c2b4d63b7fddd4593f75a03914bd155536616` |
| 2026-11-06 | 32 | 14 | 30.4348 | 30.4348 | `35aaa6b640280c38a7338dbf5a887c44859472131735c739613c14213cde73aa` | `30e26e64e400f79338a694530d04031f2f7694e7ad57deb0c46b454c8b6e1c00` |
| 2026-11-09 | 54 | 44 | 44.898 | 44.898 | `72e42df5b65b74eaab6a4537dd60fdc27c8447e1fb30080db94f51af34a2bbfc` | `53a85f72981f520355ed4713e7e6965bb177fe777163d14cdadc3625d3458945` |
| 2026-11-10 | 93 | 19 | 16.9643 | 16.9643 | `9bab344978c8d33f12c1886ffc4b786238df668f52e16b3d34808e45468efd9a` | `904a33f00bb0a672d0f1f316835af8d4597cff23857e0d25e40d8959ea5cfa58` |
| 2026-11-12 | 37 | 35 | 48.6111 | 48.6111 | `98cb472a3f2ff1beddf229868ec0cce8090999c1293d6dd2688d94dcdc633c64` | `661247674e17f5f69917b8d4424304d01f328b24e830ab0c3a86d336574c90f1` |
| 2026-11-16 | 32 | 16 | 33.3333 | 33.3333 | `9aea7ab90ee8bd806b2f02a4f41e692f593e92b8950f5fdd1c5928a4ad83bd4a` | `720411ce4f47dcdb0a317ba1b9f8ae8ab0c3e919131962625fd7ab6ede2fe788` |
| 2026-11-17 | 37 | 20 | 35.0877 | 35.0877 | `e24107af74640a2731dca87c7a4c40b5638e5b63fc3123f2141b4e7d50e302f5` | `0660a582d15965fe342d562bdd09fe5f8010c023546caafb075d57969ae4e037` |
| 2026-11-18 | 41 | 24 | 36.9231 | 36.9231 | `b3f11928136622b4dc3aef81735216f02eba899ace37c709ddec81d688e09f93` | `445a8339654ea7b01d83a28e159663c2656622a24a3305176be657e3c167f9b0` |
| 2026-11-19 | 23 | 24 | 51.0638 | 51.0638 | `db0c148f4107b7ea56fb07de5cf5bb1abd94cdb640132cf4cf2822cf473fe402` | `c33dd40b7f340d0009987b4889f421c6bef8cf543f91b5caff0ce3501f07fe7f` |
| 2026-11-24 | 55 | 68 | 55.2846 | 55.2846 | `000a44ab566013f770a9a2987f63cb797cb3eb1367ff32d6ee1447ecfee1ca7f` | `01b70b731c686be722703dd6e198502c34178069436307e5ce26b637af02eaf4` |
| 2026-11-25 | 51 | 30 | 37.037 | 37.037 | `9da27aed9fa57df511b69dc4b98de9be37f75193bf3c2447d282bf547a480991` | `bf663406c0b458a59e3674fd22a390dac02a7127c184037e30562b5c2bdb323a` |
| 2026-11-26 | 65 | 29 | 30.8511 | 30.8511 | `3cb20d1981a4fde97a55be4043aaab8716d966eb6e1731661c975c443c1bbd64` | `3c0cb251534bc38efe501965f39cb6107c477c6ac6b09a46e10ffea51d093425` |
| 2026-11-27 | 417 | 41 | 8.95197 | 8.95197 | `76aaaded01009ed7b2efa970fa7245eedd9320a03017c56aece2f5d4a86e4f89` | `07a186f33532d3b9522d85fdf3600734ed50e0a1f0bcda32871699e84f217493` |

## 同名 `MoodNumCount.bl` 的处置

25 个保留期 raw 快照中的 `kpl_up_down.__raw_response__.list.bl` 均等于 `(qscln / q_zrcs - 1) × 100` 按两位小数舍入；这是同一响应内部的数值关系，不声明 25 个独立来源交易日，也不建立其来源日期。

然而，社区接口文档的另一个无日期样例给出 `qscln=137018971`、`q_zrcs=130451698`、`bl=7.65`；前两数按同一公式得到约 `5.03%`，不能解释为四舍五入差异。该样例没有对应 raw/meta、明确日期或接口版本，既不足以否定本项目保留样本，也不足以安全消除冲突。因此不把 `MoodNumCount.bl` 定案为成交额变化率，也不把它称为破板率；完整路径 `kpl_up_down.broken_ratio` 仍保持未验证。

裸 `市场源(market_sources)::broken_ratio` 是旧的未限定字段身份；在当前原始采集中它分别出现于 `kpl_up_down` 和 `kpl_broken_ratio` 两条子路径，没有一个同名顶层字段。将该旧身份按 `retired_legacy_path` 退出默认破解，并分别登记完整路径；这不删除原始数据，也不把两个字段合并。

## 采集状态与边界

25 个样本的原始端点 payload 均含 `errcode=0` 和完整 `info[0]`。其中最近 8 个归档批次有 `capture_units` 子接口观测，8/8 为 `status=ok` 且已调用；更早批次没有该粒度的采集元数据，故不补写端点请求数或成功状态。个别批次的 `market_sources` 聚合状态可能因其他子接口而为 `partial`，不把聚合状态覆盖到此端点的完整响应上。
