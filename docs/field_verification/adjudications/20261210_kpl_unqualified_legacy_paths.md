# KPL 未限定旧字段身份复核（2026-12-10）

## 裁决

将 `开盘啦(kpl)::color`、`errcode`、`info`、`status`、`turnover`、`value` 标记为 `disproved / retired_legacy_path`，退出默认破解队列。裁决针对旧的“来源标签 + 裸叶名”身份，不否定任何精确接口路径、原始值或已验证语义，也不把其他来源的同名字段映射给 KPL。

`开盘啦(kpl)` 在 [`source_lineage.json`](../source_lineage.json) 中只是 `market_sources` 多源聚合容器的历史标签。当前容器同时包含多条 KPL 接口、KPH 路径、CLS 路径和项目生成的元数据。因此，裸叶名不能代替完整 `(来源, 接口路径)`。

## 归档范围与资格

- 扫描保留边界 `2026-10-15` 至 `2026-12-08` 的 49 个日期目录，其中 32 个目录存在本次检查的 raw 文件；每个有 raw 的目录均有 `meta.json`，且 `meta.data_date` 与目录日期一致。
- 共核对 96 份 raw/meta 来源归档。按 `source_status=ok` 且 `data_market_phase=closed` 筛选后，94 份可用于结构路径审计：`raw_market_sources.json` 30 份、`raw_kpl.json` 32 份、`raw_kph.json` 32 份；另有 2 份 `raw_market_sources.json` 为 `partial`，不用于完整路径集合判断。
- 采集时段包括盘前、盘中、盘后及非交易日运行，但本裁决只检查成功归档中的 JSON 结构，不比较字段值、不推断来源数据日，也不将这些批次用于行情碰撞。
- 每份 raw 与 meta 的 SHA-256、数据目录日、来源状态及采集阶段见[归档清单](../research/20261210_kpl_legacy_field_archive_manifest.csv)，SHA-256：`1655F0113C76A86EB9D78DBC5C749236100CF5B0691A6A979C77567565DF8195`。仅成功且 `closed` 的结构路径见[完整路径审计表](../research/20261210_kpl_legacy_field_path_audit.csv)，SHA-256：`EDC6F6AA8476B67E617D4CA61A6A80C0DD94FD7EFF0306D44DE874775D539E4E`。

## 路径证据

完整路径表逐层扫描三个 raw 文件中的对象和数组，保留所有出现的精确路径。没有任何一条旧裸身份在 JSON 根层作为对应字段输出。

| 旧身份 | 成功归档中的实际路径 | 结论 |
| --- | --- | --- |
| `开盘啦(kpl)::color` | `kpl_up_down.__raw_response__.list.color`（29 份）；`plate_rotation_matrix.plates[].cells[].color`（28 份）；`plate_rotation_top[].color`（28 份） | 三条完整路径；涨跌统计响应与板块轮动响应不是同一个字段身份。`plate_rotation_top` 是采集器从矩阵前十行派生的投影。 |
| `开盘啦(kpl)::errcode` | `kpl_up_down.__raw_response__.errcode`、`kpl_sentiment.__raw_response__.errcode`、`kpl_broken_ratio.__raw_response__.errcode`（各 29 份） | 三个 KPL 接口响应封套中的同名键；旧身份不能指明具体接口。`市场源(market_sources)::errcode` 的既有裁决保持不变。 |
| `开盘啦(kpl)::info` | `kpl_sentiment.__raw_response__.info`、`kpl_broken_ratio.__raw_response__.info`（各 29 份） | 两个接口响应封套中的同名键，不能据裸名选择一种载荷结构。 |
| `开盘啦(kpl)::status` | `__source_meta__.levistock_daily_candidate.status`（30 份）；`cls_market_emotion.up_down_dis.status`（30 份） | 前者是项目探测元数据，后者属于 CLS 响应；没有 KPL 业务字段路径。 |
| `开盘啦(kpl)::turnover` | `raw_kph.json#/stocks/{stock_code}/turnover`（31 份、1,977 个值、1,111 只股票） | 留存样本中的同名值只出现在独立的 KPH 文件中；KPL 与 `market_sources` 成功归档未观察到该字段。不得把 KPH 值归到 KPL。 |
| `开盘啦(kpl)::value` | `plate_rotation_matrix.plates[].cells[].value`（28 份）；`plate_rotation_top[].value`（28 份） | 矩阵单元和采集器生成的 Top 投影都含同名叶；裸身份无法唯一指向接口结构。 |

当前路由由 [`capture_catalog.py`](../../../scripts/capture_catalog.py) 和 [`capture_field_probe.py`](../../../scripts/capture_field_probe.py) 明确拆分：KPL 的 `kpl_sentiment`、`kpl_up_down`、`kpl_broken_ratio`、`plate_rotation_matrix` 是各自的采集单元；`plate_rotation_top` 在本地从 `plate_rotation_matrix` 生成。来源血缘将 CLS 与 KPH 分开，KPH 的运行时根为 `kph`。以上代码路径用于解释 JSON 结构，不把接口调用成功推断为字段语义。

## 外部资料边界

- [LowellLee 的 KPL API 参考文档](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.md)是非官方、版本化的接口整理，其中将 `MoodNumCount` 作为独立端点，并给出 `list`、`DTJS`、`color`、`errcode` 等键；同一文档也记录其他端点中的 `info`。它只作端点线索，版本与项目当前接口参数不完全相同，不用于把裸叶名直接定案。
- [AxData 的 KPH 历史涨停接口目录](https://electkismet.github.io/AxData/interfaces/kph_limit_up_history.html)明示 provider/source 为 KPH，并列出该接口的 `turnover` 字段。该私有汇总仓库作为来源和接口线索，不是 KPL 官方定义，也不用于把字段跨来源映射。

## 状态边界

六条旧记录此前均为 `unverified`。保留每条记录的旧状态、元数据、引用证据及聚合快照到 `superseded_status_evidence`；新路径的语义和状态不变。本裁决不新增 `mappings`，不修改 `市场源(market_sources)`、KPH、CLS 或板块矩阵的精确路径，不改 raw/ZHB 样本，不运行采集。
