# 2026-11-27 未知字段轮动第 4 轮：目标范围校准

## 本轮结论

- 本轮不运行采集；依据当前注册表、生成的未知字段队列、2026-11-26 保留批次、相关采集代码和公开资料复核破解目标范围。
- 当前[未知字段队列](../../unknown_fields.md)统计的日常来源未验证字段为 **661**，另有 **5** 条状态冲突。注册表元数据的 781 条 `unverified` 是更宽的逐源记录范围，不能替代日常破解队列计数。
- 上一轮列出的 10 个焦点中，只有两个是未验证主字典路径：`东财-ulist239(np/get)::f63`、`东财-push2(stock/get)::f131`。`东财-ulist239(np/get)::f145` 也是真实注册路径，但当前状态属于 5 条冲突之一，不计入 661 条未验证字段。三条均无足以定案的新证据，本轮不改注册表；日常未知数仍为 661。
- 其余焦点属于未注册的运行样本路径、项目派生输出或扩展线索。它们可帮助定位采集血缘，但不应和主字典未验证字段混计。

## 上轮焦点身份复核

| 既有焦点 | 注册表/代码核对 | 本轮处理 |
|:--|:--|:--|
| `ulist239.f63` | 精确身份 `东财-ulist239(np/get)::f63`，在未知字段队列中为 `unverified`。 | 保持未知；沿用 180 条公式审计未命中的结论，不把弱相关当作字段定义。 |
| `ulist239.f145` | 精确身份 `东财-ulist239(np/get)::f145`，在未知字段队列的状态冲突区，而非未验证区；近期按官方证券层级码进行的反证仍有效。 | 保留冲突并单独追查冲突根因；不计入 661。 |
| `push2.f131` | 精确身份 `东财-push2(stock/get)::f131`，当前为 `unverified`。保留期内已排除直接映射到市现率 TTM、做市商数等候选。 | 保持未知；[2026-11-26 Push2 raw](../20261126/raw_push2.json) 的个股项记录 `provider_cooldown`，没有新增字段观测，不能把失败解释为空值或恒值。 |
| `kpl.raw_columns.col_02` | 这是 `raw_kpl.json` 的运行样本路径，不是注册表中的精确 `开盘啦(kpl)::col_02` 未验证身份。注册表另有 `市场源(market_sources)::col_02`，已验证为项目的 KPL 板块强度值；两条身份不同，不转移释义。 | 不计为主字典未知字段；只保留作原始列线索。 |
| `st_list.price`、`st_list.pct_change` | [`_st_list.py`](../../../stock_common/sc_datasource/_st_list.py) 明确将 Eastmoney `clist/get` 的 `f2/f3` 映射到这两个项目输出；Baostock 回退路径将它们置空。采集元数据记录路由，而这两个输出不是独立上游字段身份。 | 作为来源路由/输出血缘审计，不进入主字典字段破解队列。 |
| `st_list.st_type` | 代码根据 `name` 是否以 `*` 开头派生 `*ST` 或 `ST`。 | 项目派生字段，不作为上游未知字段。 |
| `event_dc.ipo_calendar[].CURRENT_ONEWORD_NUM`、`PE_TTM` | 这些键出现在[保留的事件采集 raw](../20261126/raw_event_dc.json)中，但不是当前[逐源注册表](../field_registry.json)的注册路径。官方新股页展示“发行市盈率”等业务列，未提供这两个原始键的逐键映射。 | 作为未注册运行字段线索，不计入 661；不凭页面字段近名映射定案。东方财富[新股申购页面](https://data.eastmoney.com/xg/xg/?mkt=zh)提供页面列名边界。 |
| `sina[36]` | 新浪扩展响应数组索引未形成主字典完整路径；此前研究已记录它不在当前主字典注册范围。 | 作为扩展响应线索，不计入 661。 |

## 采集覆盖对破解的影响

1. `2026-11-26/raw_push2.json` 中 Push2 请求失败状态为 `provider_cooldown`，因此该日不能补强 `f131`。失败状态不等同于字段恒空、恒零或未命中。
2. [`_events.py`](../../../stock_common/sc_datasource/_events.py) 中 `ipo_calendar()` 只设置 `page_size`，未指定排序；[`collect_event_dc()`](../../../scripts/capture_context_collectors.py) 当前调用前者。同批 2026-11-26 raw 的 20 条记录按证券代码递增，首行申购日期为 1989-03-10；`ipo_calendar_recent()` 则显式按 `APPLY_DATE` 倒序。采集器当前拿到的是历史靠前页，不适合持续观测近期 IPO 的动态字段。这个采样差异解释了为何现有 `CURRENT_ONEWORD_NUM` 样本信息量低，但本轮不改变生产采集行为。
3. 事件字段目前不在主字典注册队列。若后续研究决定将它们纳入正式字段范围，应先定义完整字段身份，并评估采集器是否需使用近期排序；不得把新增运行路径直接算成已有主字典字段被破解。

## 新公开线索：KPL `LBstatus`

- `开盘啦(kpl)::LBstatus` 是主字典中真实的未验证注册路径，旧来源参考把它放在 `Radar` 返回列表字段中。
- 公开的第三方逆向资料 [LowellLee/kpl：`KPL接口.tables.md`](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.tables.md#L1144-L1159) 给出的个股异动记录包含 `time/status/stock_name/plate_type/status_color/content/content2/stockid/LBstatus`，样例值为“首板”；另一份 [开盘啦 API 研究记录](https://github.com/Rainynitesky/kaipanla-data-parser/blob/main/README.md#L309-L313) 将相关的 `GetBaseFaceListZDEvnArtNew` 接口描述为返回当日爆发原因。
- 这组公开材料使“连板状态文本”成为可检验候选，但不是开盘啦官方 schema，且当前保留期 `raw_kpl.json` 未出现该完整记录结构。本轮只登记为下一轮候选，不更新注册表释义或状态。

## 本轮回归与范围

本轮新增审计记录，并修正 `_events.py` 中关于 IPO 默认排序的代码注释；未改字段注册表、采集路由或原始数据。主字典未验证字段数仍为 **661**；冲突数仍为 **5**。第三轮报告的历史结果保留，本轮补充其目标范围校准，避免将运行样本探针计入主字典破解进度。完整离线验收结果记于本轮提交记录。
