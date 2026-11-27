# 2026-11-27 复合市场采集器中的 KPL 子接口字段路径定案

## 裁决范围

本批只处理 `市场源(market_sources)` 中 `Day`、`ZTJS`、`ztjs`、`df_num`、`strong`、`lbgd`、`tip` 七个未验证字段。它们不是新的独立数据源语义：采集目录把 `market_sources` 定义为复合采集器；其中 `market_sources.kpl_sentiment` 的目录接口是 `stock_common.get_kpl_market_sentiment`，`market_sources.kpl_up_down` 的目录接口是 `stock_common.get_kpl_up_down`。`collect_market_sources()` 直接调用这两个函数并把返回对象原样放入相应子路径。

适配器在 `stock_common/sc_kpl.py` 中把 `ChangeStatistics` / `MoodNumCount` 的精确响应键保存在 `__raw_response__`，同时输出归一化叶字段。市场源字段的采集证据正好指向同一 raw 路径；其含义沿用 [2026-11-24 KPL 来源内裁决](20261124_kpl_market_sentiment_fields.md)，本次补齐的是复合采集器中的精确路径身份及归一化映射，不重新推导 KPL 字段定义。

## 历史样本与日期边界

样本只使用 `scripts/capture_retention.py::MIN_CAPTURE_DATE`（2026-10-15）及之后、同时具备 `meta.json` 和 `raw_market_sources.json` 的 26 个归档目录。目录名必须与 `meta.data_date` 一致；逐条 raw/meta SHA-256 和原始/归一化值见[逐字段审计表](../research/20261127_market_sources_kpl_mirror_samples.csv)。旧批次没有子接口级状态元数据时，要求对应原始响应路径和归一化路径均存在；新批次还要求对应 `capture_units` 状态为 `ok`。

采集目录的 `data_date` 在此仅用于定位和去重归档；不把运行自然日、目录名或 `Day` 文本解释为这些数值字段的来源实际日期。`Day` 仅沿用既有裁决的“响应日期标签”释义，不注册为 `as_of_date`，不用于日期继承，也不扩展到其他端点。

## 逐字段结果

| 字段 | 精确原始响应路径 → 归一化路径 | 有效观测 | 命中 | 排除 | 归一化 |
| --- | --- | ---: | ---: | ---: | --- |
| `Day` | `__raw_response__.info[0].Day` → `day` | 24 | 24 | 2 | identity |
| `ZTJS` | `__raw_response__.list.ZTJS` → `zt_num` | 25 | 25 | 1 | optional_int |
| `ztjs` | `__raw_response__.info[0].ztjs` → `ztjs` | 24 | 24 | 2 | optional_int |
| `df_num` | `__raw_response__.info[0].df_num` → `df_num` | 24 | 24 | 2 | optional_int |
| `strong` | `__raw_response__.info[0].strong` → `strong` | 24 | 24 | 2 | optional_int |
| `lbgd` | `__raw_response__.info[0].lbgd` → `lbgd` | 24 | 24 | 2 | optional_int |
| `tip` | `__raw_response__.tip` → `tip` | 24 | 24 | 2 | identity |

七个字段共 169 条逐批观测，raw 值到归一化值 169/169 相符，零反例。数值转换与适配器实现一致：`ZTJS` 由 `MoodNumCount.list.ZTJS` 以 `int(... or 0)` 归一化；`ztjs`、`df_num`、`strong`、`lbgd` 由 `ChangeStatistics.info[0]` 的整数解析器归一化；`Day` 与 `tip` 为原文复制。完整原值及转换结果留在 CSV，不以数字格式相似代替代码路径证据。

排除项按字段分别计数：10 月 15 日旧归档未保留 KPL 原始响应，故不参与 raw 到归一化核验；10 月 26 日 `ChangeStatistics` 请求失败，故该端点的五个字段及 `Day`/`tip` 排除，但同日 `MoodNumCount` 有有效响应，因此 `ZTJS` 纳入。其余未选择 `market_sources` 的归档没有原始文件，不作为失败或零值样本。

## 定案与边界

七个精确 `(source, code path)` 均使用对应 `开盘啦(kpl)` 已验证 canonical、释义和单位，按来源内实证流程定为 verified。它们只是复合采集器子接口的路径镜像；本决定不确认 `market_sources` 整体是独立提供方，不修改 `source_lineage.json` 或采集路由，不新增跨来源 `mappings`。`market_sources` 的合成来源身份仍按原状态处理。

后续只有适配器输出路径/转换改变、raw 与归一化出现反例，或 KPL 已定案语义被新证据修订时才重开。重复同一响应的每日采集不构成独立来源或新的数据日期证据。

## 复核路径

- [`scripts/capture_catalog.py`](../../../scripts/capture_catalog.py)：子接口目录与输出路径。
- [`scripts/capture_field_probe.py`](../../../scripts/capture_field_probe.py)：`collect_market_sources()` 的调用和结果保留逻辑。
- [`stock_common/sc_kpl.py`](../../../stock_common/sc_kpl.py)：KPL 原始响应、字段映射与转换。
- [逐批 raw/meta 哈希及值审计](../research/20261127_market_sources_kpl_mirror_samples.csv)。
- [KPL 源内释义裁决](20261124_kpl_market_sentiment_fields.md)。
