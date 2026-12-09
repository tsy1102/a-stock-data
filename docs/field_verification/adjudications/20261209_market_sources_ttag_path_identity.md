# KPL `ttag` 完整路径身份裁决（2026-12-09）

## 裁决

仅退役未限定身份 `市场源(market_sources)::ttag`，状态设为 `disproved / retired_legacy_path`。该结论只表示旧裸叶名不能唯一对应一条字段路径，不否定任何响应值，也不定义 `ttag` 的业务或协议语义。

将实际观察到的三个响应封套路径分别登记为独立的 `unverified / runtime_path_unregistered` 身份，规范名、含义和单位保持空白：

- `kpl_sentiment.__raw_response__.ttag`：`ChangeStatistics`
- `kpl_up_down.__raw_response__.ttag`：`MoodNumCount`
- `kpl_broken_ratio.__raw_response__.ttag`：`RiseFallAnalysis`

这些是同一 KPL 提供方族的不同接口路径。路径身份拆分不表示三条路径字段同义，也不表示它们具有相同刷新、日期或单位契约。

## 路径证据

对保留边界 `MIN_CAPTURE_DATE=2026-10-15` 之后、同时具备 `meta.json` 和 `raw_market_sources.json` 的 32 个归档逐树扫描。31 个归档观察到至少一条嵌套 `ttag`；只发现上述三条完整路径：

| 完整路径 | 出现归档数 / 32 |
|:--|--:|
| `kpl_sentiment.__raw_response__.ttag` | 30 |
| `kpl_up_down.__raw_response__.ttag` | 31 |
| `kpl_broken_ratio.__raw_response__.ttag` | 31 |

逐归档目录日期、目标数据日、采集阶段、来源状态、逐条值及 raw/meta SHA-256 见[完整路径审计表](../research/20261209_market_sources_ttag_path_audit.csv)，文件 SHA-256 为 `DB73A8AA3C596812F4B1222A87F7C88770BD5676FD576F08432EBADD89011BFF`。扫描只证明序列化位置及出现范围；目录日期、运行时刻和同日其他 KPL 端点的日期字段不被用来给 `ttag` 赋予业务日期。

[`capture_catalog.py`](../../../scripts/capture_catalog.py) 将三个输出分别登记到对应子接口；[`sc_kpl.py`](../../../stock_common/sc_kpl.py) 分别调用 `ChangeStatistics`、`MoodNumCount` 和 `RiseFallAnalysis`，并将各自原始响应保存在对应 `__raw_response__` 对象中。保留期样本没有证明这三个响应封套键是同一个业务字段。

## 语义与日期边界

公开的[第三方 KPL 接口样例](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.md)在多个响应封套中展示 `ttag`，通常与 `errcode` 并列，但没有给出该键的释义、单位或官方字段契约。项目 raw 中的小数值和封套位置不足以区分服务端耗时、请求标记或其他协议元数据，故不将其猜定为耗时，也不登记单位。

`ChangeStatistics` 与 `RiseFallAnalysis` 响应内分别带有日期标签；既有裁决已明确它们只表示各自响应日期文本，不自动成为 `as_of_date`，也不向其他端点继承日期。`MoodNumCount` 不带同路径日期。本次不修改 `temporal_policy.json`，不把同提供方不同端点的日期标签传给三个 `ttag` 身份。

本次只修正注册身份，不改变采集路由、缓存、限流、来源谱系、日期策略、字段语义或跨源映射。三条完整路径独立留在未知字段队列；只有精确接口契约或能区分候选含义的来源内证据，才可进一步定案。
