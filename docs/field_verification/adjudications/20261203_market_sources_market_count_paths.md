# 2026-12-03 复合市场源涨跌计数路径拆分

## 裁决范围与结果

本轮只处理 `市场源(market_sources)` 中未限定的 `rise_num`、`fall_num`、`flat`、`flat_num` 四条旧身份，以及保留期内 raw 实际产生的涨跌计数路径。它们不能作为四个根级字段继续混用：现存字典把前三项引用到开盘红 KPH 市场情绪章节，而 `market_sources` 当前保存的是 CLS 与 KPL 子接口的嵌套响应。

裁决如下：

1. 将 `市场源(market_sources)::rise_num`、`::fall_num`、`::flat`、`::flat_num` 四个无前缀身份标记为 `disproved / retired_legacy_path`。保留原状态快照与引用记录；不把 KPH 字段的释义投射给 CLS/KPL，也不把 CLS 的 `flat_num` 当成 KPH 的 `flat`。
2. 将 `市场源(market_sources)::kpl_up_down.rise_num`、`::kpl_up_down.fall_num` 定为 KPL 子接口的上涨/下跌家数输出，分别沿用已验证的 KPL `SZJS`、`XDJS` canonical。该结果只确认复合采集器中这两条精确输出路径，不建立跨源映射。
3. 将 `市场源(market_sources)::cls_market_emotion.up_down_dis.rise_num`、`::cls_market_emotion.up_down_dis.fall_num` 定为该响应中的上涨/下跌家数，canonical 独立于 KPL。保留期内 27 个实际采集成功的 CLS 子接口快照中，分别与其五个 `up_*` / `down_*` 数量分档的合计 27/27 相符；2026-12-02 样本的 3803/1598 与当日公开收市统计一致。此结论不确认证券全集、停牌筛选、具体涨跌阈值或通用来源日期。
4. 新增精确路径 `市场源(market_sources)::cls_market_emotion.up_down_dis.flat_num`，保持 `unverified / runtime_path_unregistered`。2026-12-02 的值为 174，另有 `suspend_num=7`；公开报道有将平盘记为 181 的口径。二者相加相等是调查线索，不足以证明 CLS 的平盘定义或是否把停牌计入，故不定案。

本轮没有修改 `开盘红(Levistock适配)::rise_num`、`::fall_num`、`::flat` 的状态，也未建立 CLS、KPL、KPH 之间的等价映射。开盘红的历史参考证据仍属于独立的 KPH 来源。

## 接口路径与适配器映射

- [`scripts/capture_catalog.py`](../../../scripts/capture_catalog.py) 将 `market_sources.cls_market_emotion` 标为 `levistock.market_emotion_cls`，provider hint 为 `CLS`，`identity_status` 为 `unconfirmed`。因此报告只称 CLS-mapped 响应，不将未确认的 provider hint 写成已核实的来源谱系。
- [`scripts/capture_field_probe.py`](../../../scripts/capture_field_probe.py) 将 CLS 响应保存在 `cls_market_emotion` 下，将 KPL 上涨/下跌响应保存在 `kpl_up_down` 下；两个子接口是不同路径与接口身份。
- [`stock_common/sc_kpl.py`](../../../stock_common/sc_kpl.py) 的 `get_kpl_up_down()` 将 `MoodNumCount.list.SZJS` 转为 `rise_num`、将 `list.XDJS` 转为 `fall_num`，并保留同响应原值。逐字段含义沿用注册表中已验证的 `市场源(market_sources)::SZJS` 与 `::XDJS` 裁决及 [`2026-11-28 KPL 涨跌计数核验`](20261128_kpl_moodnumcount_counts_evidence.md)。
- 上游 SDK 的 [Levistock 接口说明](https://github.com/fleetinglife/levistock/blob/main/README.md)将 `market_emotion_cls`（财联社）和 `market_emotion_kph`（开盘红）列为两个独立接口，并将 CLS 的 `up_down_dis` 描述为涨跌分布。它是包装仓库的接口说明，不是 CLS 提供方的底层字段契约；本裁决仍以项目实际原始路径和留存样本为准。

当前 `market_sources` 是复合采集容器，不能把同名叶字段视作同一字段。路径登记和裁决都使用完整子接口路径；没有由同日数值相等推导 CLS 与 KPL 同源或同义。

## 保留期样本审计

样本下限取 [`scripts/capture_retention.py`](../../../scripts/capture_retention.py) 的 `MIN_CAPTURE_DATE=2026-10-15`。递归审查 29 个同时有 `meta.json` 与 `raw_market_sources.json` 的保留期目录；所有目录名均与 `meta.data_date` 相同。完整路径、值、采集单元状态、目录日期及逐文件 SHA-256 见：

- [逐目录路径和值审计](../research/20261203_market_sources_count_path_audit.csv)
- [所有命中叶字段的精确路径清单](../research/20261203_market_sources_count_path_occurrences.csv)
- [2026-12-02 闭市采集的原始响应](../20261202/raw_market_sources.json)（对应元数据的 `market_phase=closed`；CLS `source_as_of_date` 仍为空）

两份样本审计文件的 SHA-256：

- `20261203_market_sources_count_path_audit.csv`：`cef8789e1b32439f563d47c1ec9485b0e86c35aea86a2b228a4e5be40145346c`
- `20261203_market_sources_count_path_occurrences.csv`：`67928b877fb72598d09f3ba291b3039265b2958f866d86517b785c5f00e8d3d7`

结果：

| 精确路径 | 合格响应快照 | 核验 | 反例 |
| --- | ---: | --- | ---: |
| `cls_market_emotion.up_down_dis.rise_num` | 27 | `rise_num` 等于同响应 `up_2 + up_4 + up_6 + up_8 + up_10` | 0 |
| `cls_market_emotion.up_down_dis.fall_num` | 27 | `fall_num` 等于同响应 `down_2 + down_4 + down_6 + down_8 + down_10` | 0 |
| `cls_market_emotion.up_down_dis.flat_num` | 27 | 仅记录值与路径；平盘/停牌是否合并尚未证明 | — |
| `kpl_up_down.rise_num` | 26 | 同响应 `__raw_response__.list.SZJS` → 适配值完全相等 | 0 |
| `kpl_up_down.fall_num` | 26 | 同响应 `__raw_response__.list.XDJS` → 适配值完全相等 | 0 |

29 个 raw 的完整路径扫描只发现上表五种嵌套叶路径；根级 `rise_num`、`fall_num`、`flat`、`flat_num` 均未出现。扫描的 29 个 raw 中有两个目录是 `selected_units` 补采，所选单元分别为 `dragon_tiger_today` 与 `kpl_plate_strength`；它们保留的 CLS/KPL 兄弟分支是旧数据，不算该次采集的新观测。故从 CLS 样本中排除这两个目录；KPL 映射另排除 2026-10-15 仅有适配值、没有可核验 `list.SZJS/XDJS` 原始路径的记录。CSV 保留这些排除样本和状态，未将其算作成功观测。

这些计数均按原始响应快照数报告，不代表 27/26 个已证明的来源实际数据日。元数据没有为 CLS 或 KPL 这些响应提供通用 `source_as_of_date`；`data_date` 仅用于定位归档，不据此作日期继承。

## 独立公开数据核对与边界

2026-12-02 保留样本在闭市后采集，CLS 路径给出 `rise_num=3803`、`fall_num=1598`。界面新闻 2026-12-02 16:47 发布的市场复盘明确注明数据来源 Wind、截至 2026-12-02，并列出上涨 3803 只、下跌 1598 只；这是一个来源日期明确的独立收市核对，支持这两个字段的基本角色，不证明 CLS 在其他日期的实际数据日期或整个证券范围。[界面新闻：2026-12-02 博时市场点评](https://www.jiemian.com/article/15400906.html)

另一份标注 Wind 统计的公开收盘摘要称“两市及北交所”上涨 3801、下跌 1598、平盘 181；本项目 CLS 响应则为上涨 3803、下跌 1598、`flat_num=174`、`suspend_num=7`。虽然 `174 + 7 = 181`，上涨数又相差 2，说明统计证券全集或分类口径并未对齐；不能仅凭加和把 `flat_num` 认定为含/不含停牌的平盘家数，因此继续待核。[澎湃新闻：2026-12-02 A 股收评](https://m.thepaper.cn/newsDetail_forward_34607569)

12-02 的 CLS `source_as_of_date` 仍为 null；公开数值匹配只支持这一条收市快照，不把采集目录日期外推为其他快照的来源日期。项目没有对 CLS/KPL/KPH 创建 `mappings`，也没有因同名计数修改限流、采集路由或报告逻辑。
