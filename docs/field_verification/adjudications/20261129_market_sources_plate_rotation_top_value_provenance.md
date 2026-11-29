# `market_sources.plate_rotation_top[].value` 路径来源裁定

复核日期：2026-11-29。精确身份：`(市场源(market_sources), plate_rotation_top[].value)`。本裁定只判断该 JSON 路径是不是独立的上游字段；不解释矩阵数值的业务含义、单位或算法。

## 裁定

将该路径记为 `disproved` / `project_derived_capture_output`，从默认未知字段破解队列退出。这里的 `disproved` 只否定它是独立的上游响应字段，不表示采集数值错误，也不把完整矩阵路径 `plate_rotation_matrix.plates[].cells[].value` 一并移出队列。top 值是矩阵首个日期列的 Top10 投影；矩阵单元值的语义仍未知。

## 代码血缘

- `stock_common/sc_plate_rot.py::get_plate_rotation_matrix()` 调用短线侠 `/api/getPlateRotatData`，解析日期轴及每个排名行的单元格；每个单元格带自身 `date/code/name/value/color`。
- 旧采集实现中的 `get_plate_rotation_top()` 再调用同一个矩阵适配器，并只取每个排名行的 `cells[0]`，构造 `rank/code/name/value/color`。2026-11-08 提交 `a9852f4` 后，`collect_market_sources()` 改为只采一次矩阵，并从同一个矩阵对象构造前 10 行 top 输出；当前实现仍保持这条投影关系。
- 因而 top 的 `value` 是项目从矩阵首单元复制而来的输出路径，不是另一个由上游独立定义的字段。旧实现与新实现的请求次数和响应批次并不相同，不能把较新的同请求单元元数据倒推到历史批次。

## 保留期样本审计

依据 `MIN_CAPTURE_DATE=2026-10-15`，审查了有 `raw_market_sources.json` 和 `meta.json` 的 26 个保留期目录；其中 23 个目录同时有非空、无错误的矩阵与 10 行 top 数据。23 个目录的 `meta.data_date` 均与目录名一致，`sources.market_sources.status` 均为 `ok`。其中 8 批记录了成功的 `market_sources.plate_rotation_matrix` 采集单元，且该单元同时列出矩阵和 top 两个输出；另 15 批的旧元数据没有子接口状态，单元状态明确记为 `legacy_not_instrumented`，不把它们伪装成逐单元成功元数据。

- 23 批矩阵日期轴均有 20 个不重复日期，10 个排名行各有 20 个单元格，所有单元格日期与对应 `dates[i]` 一致。
- 230/230 top 行按 `rank` 对应矩阵排名行后，与 `cells[0]` 的 `code/name/value/color` 逐项精确一致。
- 每批 10 行完整向量在该矩阵的 20 个日期列中恰好只匹配一个日期，且唯一匹配均为 `dates[0]`；230/230 行的完整代码、名称、数值和颜色组合也只在该矩阵的一个日期中出现。

上述样本用于确认投影来源和路径重复，不作为跨源碰撞证据。矩阵日期轴可作矩阵单元自身的日期证据；本裁定不把单独 top 路径补写为 `as_of_date`。尤其是旧的双调用批次，即使 top 向量与矩阵日期列唯一相同，也不把独立请求时间或日期强行视作同一响应批次。

逐批原始文件与元数据 SHA-256 见[批次审计表](../research/20261129_r50_plate_rotation_top_value_batch_audit.csv)，逐条值与对应矩阵首单元见[230 行样本表](../research/20261129_r50_plate_rotation_top_value_samples.csv)。两表均以 UTF-8/LF 保存，规范 SHA-256：

- 批次审计：`451e52908c6fa6d517e453ffe2d06ed41df2eae4ce9237468831c0d90be410b2`
- 样本审计：`7aa775e674fd5aa63982331dde34281faebcbc4c13e589fcb707b328d954386c`

## 官方页面线索及边界

短线侠[官方首页](https://duanxianxia.com/)将相关展示表标为“板块强度”，页面能看到“板块—强度—流入”等标签；官方[通达信插件介绍](https://www.duanxianxia.com/web/tdx)也列有“板块轮动”和“实时板块强度”功能。此次公开页面核对没有找到 `/api/getPlateRotatData` 的正式字段表、算法或单位契约，也没有可据以逐值重建历史批次的固定日期页面快照。因此“板块强度”仍只是完整矩阵 `value` 的待核语义线索，不据此更新主字典。

## 注册表影响

仅将精确身份 `市场源(market_sources)::plate_rotation_top[].value` 标记为 `disproved` / `project_derived_capture_output`，含义说明该输出从矩阵首日期单元复制而来，并链接本审计和样本表。规范名指向 `plate_rotation_matrix.plates[].cells[].value` 以标明同源投影来源；不为矩阵值补写语义或单位，不新增跨源 `mappings`，不改采集接口、缓存、限流、日期策略或历史 raw/meta。历史状态快照保存在 registry 的 `superseded_status_evidence` 中。

## 代码与测试定位

| 文件 | SHA-256 | 定位 |
|:--|:--|:--|
| `scripts/capture_field_probe.py` | `3458775b6ce5352b8d679b080289dfa79e04dc0e7c6232d5887bf243cbe1b819` | `collect_market_sources()`，从矩阵构造 Top10 投影 |
| `stock_common/sc_plate_rot.py` | `e186672db7ac14d78327c3859c90f2a3a3bf66e831de48d9bd921ba12934d879` | 矩阵解析和 `get_plate_rotation_top()` |
| `scripts/capture_catalog.py` | `3ad6b79035c4e393cc6aacdc1f6acc4f4a295b7ee112e17009deb08c9f1ea6a3` | 两个输出路径归属同一采集单元 |
| `tests/test_capture_field_probe.py` | `3a9455184073512a50483ae49c83d3007e2eb452b38bb3f78062f93eed24bdb7` | 投影、错误传播和避免额外请求的回归覆盖 |

历史调用实现可由仓库提交 `7ee347f`、`a621035` 与 `a9852f4` 对照复核；其中 `a9852f4` 于 2026-11-08 将双调用改为单矩阵响应投影。此处不以当前代码哈希替代历史提交内容。
