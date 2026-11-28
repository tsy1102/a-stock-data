# KPL `MoodNumCount` 涨跌与跌停计数来源内核验

## 裁决范围

本次处理逐源注册项 `市场源(market_sources)::SZJS`、`::XDJS`、`::DTJS`。其 `capture_evidence` 均指向 `raw_market_sources.json` 的 `kpl_up_down.__raw_response__.list` 对应键。项目适配器 `stock_common/sc_kpl.py::get_kpl_up_down()` 请求 `a=MoodNumCount`、`c=MarketMood`，并分别将三个整数原样映射到 `rise_num`、`fall_num`、`dt_num`。裁决范围限于这三个精确 raw 键及当前项目的 KPL 适配路径；不扩大到同名其他接口，不新增跨源映射，也不确认 `market_sources` 的整体来源谱系。

## 公开说明与接口路径

- 开盘啦官方“市场情绪”介绍把“涨跌家数”列为功能维度，但不公开 `MoodNumCount` 的 API 键级 schema 或证券筛选规则：[官方市场情绪说明](https://www.kaipanla.com/article/39873)。开盘啦另一篇官方说明把“跌停”列为情绪股票列表类别，并举例比较涨停、跌停和炸板数：[官方异动分类说明](https://www.kaipanla.com/article/37451)。
- 社区维护的 [KPL 接口说明](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.md)在 `MoodNumCount` 示例中将 `list.SZJS` 标作上涨家数、`list.XDJS` 标作下跌家数、`list.DTJS` 标作跌停家数。该文档展示的是旧版 `w43` / `5.22.0.2`，仅作为接口键与中文标签的辅助线索，不视为开盘啦官方契约。项目当前适配器固定发送 `apiv=w44` / `VerSion=5.23.0.4`；逐批 raw 不保存请求参数快照，因此本结论只适用于项目登记的当前适配器路径和本项目保留样本，不外推所有 KPL 版本。
- 本次核对的适配器文件 `stock_common/sc_kpl.py` SHA-256：`5d1d1e8c161ab9534cb66b08e0ae8a938531e28ec1017600661dc12712445b7b`。精确请求参数、raw 路径和归一化映射均可在该文件的 `_base()` 与 `get_kpl_up_down()` 复核。
- 中国证券报 2026-11-28 对 2026-11-27 收盘报道：上涨股票 5382 只、下跌股票 181 只：[当日公开报道](https://epaper.cs.com.cn/zgzqb/html/2026-11/28/nw.D110000zgzqb_20261128_1-A03.htm)。本项目最新 `MoodNumCount` raw 响应的 `SZJS` / `XDJS` 也为 5382 / 181，是一次独立的逐值一致性核对。该报道同时给出 426 只涨停，而 KPL 同响应 `ZTJS` 为 417；这说明不能据这一次匹配推断两套数据的完整证券范围或所有计数口径完全一致。

网页于 2026-11-28（Asia/Shanghai）实际打开核验。官方页面支持产品层含义；键到标签的逐字段映射来自社区说明和项目路径/样本，不能表述成开盘啦官方 API 字段字典。

## 保留样本审计

按 `scripts/capture_retention.py::MIN_CAPTURE_DATE=2026-10-15` 扫描全部 26 个含 `raw_market_sources.json` 与 `meta.json` 的保留目录。2026-10-15 旧归档只有适配后的数值、没有 `MoodNumCount` raw 响应键，排除；其余 25 批（2026-10-16 至 2026-11-27）均有 `errcode=0` 且三个 raw 键齐全。每批 raw/meta SHA-256、目标数据日、采集自然日、raw 值、适配值及同批 KPL 日期标签见[逐批审计 CSV](../research/20261128_kpl_moodnumcount_counts_audit.csv)，规范 LF SHA-256：`d67cd907d869fcbd9e046c081fe2d076090ab3bcd8c1f2dbe9832f39f53b93c7`。

结果如下：

| 路径 | 25 批 raw 到适配字段 | 独立语义核对 | 裁决 |
| --- | ---: | --- | --- |
| `list.SZJS` → `rise_num` | 25/25 完全相等 | 2026-11-27 raw 值 5382，与中国证券报当日公开上涨股票数 5382 相同；官方功能说明明确涵盖涨跌家数 | 市场上涨股票家数 |
| `list.XDJS` → `fall_num` | 25/25 完全相等 | 2026-11-27 raw 值 181，与中国证券报当日公开下跌股票数 181 相同；官方功能说明明确涵盖涨跌家数 | 市场下跌股票家数 |
| `list.DTJS` → `dt_num` | 25/25 完全相等 | 25 个同次采集批次均与已定案的 KPL `RiseFallAnalysis.info[0][1]` / `kpl_broken_ratio.dt` 相等；官方功能说明明确将跌停作为独立类别 | 市场跌停股票家数 |

`RiseFallAnalysis` 的响应日期标签在 25/25 批次与归档 `meta.data_date` 相同；但 `MoodNumCount.list` 本身没有日期字段，因此这些配对不被登记为该端点的 `as_of_date`，也不允许用于通用日期继承。`ChangeStatistics.Day` 在有标签的 24 批中与 `meta.data_date` 一致；2026-10-26 缺少该端点可比日期，不影响 `MoodNumCount` raw 字段本身的成功响应。目录名和运行日均不替代 `MoodNumCount` 自身的来源日期证据。

## 定案边界

将三个 raw 键的单位登记为“只”，只说明它们是股票家数，不定义 KPL 所统计证券全集。未公开且本次未确认的边界包括沪深/北交所纳入范围、停牌/平盘及特殊证券处理、涨跌幅规则、精确刷新时点和 `MoodNumCount` 自身的数据日期。不同公开来源的涨停数存在差异，不能把 5382/181 的一次精确吻合外推为完整市场口径相同。

`DTJS` 与已经验证的 KPL `dt` 复用同一 canonical（`kpl_rise_fall_limit_down_stock_count`），但不写跨源 `mappings`；`SZJS`、`XDJS` 各自使用明确的 KPL 市场上涨/下跌家数 canonical。来源身份、接口版本或字段路径改变，或未来出现同日期反例时，重新核验。当前不修改采集路由、报告口径、限流、缓存或日期策略。
